"""Köy dışı yer örtüsü (CW04 kume.csv): yosun, eğrelti, saz, kamış, tuz otu, kuru ot, sarı ot, başak, turba, tarla seti.
Her tür 3 varyant (A tam, B eğik/asimetrik, C kırık/yaşlı). Bütçe <= 800 üçgen; küçük öbek (düzlüğü kaplamaz, §7).
Mantık: yapraklar / saplar zeminin 2-5 cm altından çıkar, dipte koyu uçta açık (köşe rengi, cel 2-3 ton). Ot, saz, kamış,
başak, eğrelti, tuz otu rüzgârda salınır (2 sn kusursuz döngü, aksiyon <ad>_loop); yosun sabit, turba ve tarla setinde
yalnız üstündeki ot salınır. Yosun kayanın / kütüğün kuzey (+Y) ve üst yüzünde. Saz ve kamış katalogda su kenarında.
Kaynak: refs/cw04/flora/_sheet.jpg (Ses ülkesi kamışlık, Ot ülkesi çayırı, Son Vadi yosunu) + kume.csv bölge atmosferi.
Kullanım: blender -b --python flora_ortu.py -- <tur...|all>   (yosun egrelti saz kamis tuz_otu kuru_ot sari_ot basak turba tarla_seti)"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from mathutils import Vector, Matrix, noise
import bpy, bmesh
import asset_kit as K
import _prop_anim as A
import _nature as N
import _flora_kit as F

V = Vector
LOOP = F.LOOP_G


def mix(a, b, t):
    return tuple(x + (y - x) * t for x, y in zip(a, b))


def blade(mb, base, d, h, w, bend, wfn, c_lo, c_hi, mat=0, segs=2):
    """ot yaprağı (eğri şerit + uç üçgen); wfn(p, t)."""
    base = V(base); d = V(d).normalized()
    side = d.cross(V((0, 0, 1))).normalized()
    if side.length < 0.5:
        side = V((1, 0, 0))
    prev = None
    for k in range(segs + 1):
        t = k / (segs + 1)
        p = base + V((0, 0, h * t * (1 - 0.35 * bend * t))) + d * (bend * h * t * t)
        ww = w * (1 - 0.55 * t)
        c = mix(c_lo, c_hi, t)
        a = mb.vert(p - side * ww / 2, wfn(p, t), col=c); b = mb.vert(p + side * ww / 2, wfn(p, t), col=c)
        if prev:
            mb.face((prev[0], prev[1], b, a), [(0, 0), (1, 0), (1, 1), (0, 1)], mat)
        prev = (a, b)
    tip = base + V((0, 0, h * (1 - 0.35 * bend))) + d * (bend * h)
    tv = mb.vert(tip, wfn(tip, 1.0), col=c_hi)
    mb.face((prev[0], prev[1], tv), [(0, 0), (1, 0), (0.5, 1)], mat)
    return tip


class Cover:
    def __init__(self, name, n_bones, radius, h, seed):
        self.name = name
        self.rnd = random.Random(seed)
        K.reset()
        self.root = K.root(name)
        self.mb = N.MB()
        self.rig = A.Rig(self.root, name)
        self.rig.bone("root", (0, 0, -0.1), (0, 0, 0.0))
        cs = [(math.cos(2 * math.pi * i / n_bones + 0.4) * radius * 0.5, math.sin(2 * math.pi * i / n_bones + 0.4) * radius * 0.5) for i in range(n_bones)]
        self.bones = F.sway_bones(self.rig, cs, h)

    def w(self, p, t):
        return F.sway_w(self.bones, p, t)

    def finish(self, mats, amp=6.0, static=()):
        self.rig.done()
        o = self.mb.build(self.root, self.name + "_mesh", mats)
        self.rig._attach(o)
        names = [b for b, _ in self.bones]
        self.rig.animate(LOOP, lambda f, p: {b: N.wind_rot(p, amp, i * 1.3, 1, 2, 0.35) for i, b in enumerate(names)})
        return F.report(self.name, self.root, self.rig, LOOP)


# ---------------------------------------------------------------------------------------------------- otlar
def grass_type(name, var, seed, n, R, hmin, hmax, c_lo, c_hi, c_dry, width=(0.02, 0.035), bend=(0.2, 0.5), heads=None,
               lean=None, amp=6.0, mat_rgb=(1, 1, 1)):
    """genel ot öbeği. heads: 'pan' (salkım tohum), 'ear' (başak), 'spike' (saz başağı), 'plume' (kamış püskülü)."""
    c = Cover(name, 5, R, hmax, seed + ord(var))
    rnd = c.rnd
    m = N.vc_mat("M_" + name.rsplit("_", 1)[0], mat_rgb)
    dry = var == "C"
    if var == "B" and lean is None:
        lean = V((1, 0.2, 0)).normalized()
    for i in range(n):
        a = rnd.uniform(0, 6.28); r = R * math.sqrt(rnd.random())
        base = V((math.cos(a) * r, math.sin(a) * r, -0.03))
        d = V((math.cos(a), math.sin(a), 0)) if r > 0.02 else V((1, 0, 0))
        d = (d + V((rnd.uniform(-0.5, 0.5), rnd.uniform(-0.5, 0.5), 0))).normalized()
        if lean is not None:
            d = (d * 0.35 + lean).normalized()
        h = rnd.uniform(hmin, hmax) * (1.0 - 0.3 * r / R)
        bd = rnd.uniform(*bend) * (1.4 if lean is not None else 1.0)
        hi = c_hi
        if dry and rnd.random() < 0.6:
            hi = c_dry
        lo = mix(c_lo, hi, 0.0)
        if dry and rnd.random() < 0.22:      # kırık / yatmış yaprak
            h *= 0.7; bd = 1.6
        tn = rnd.choice((1.0, 0.9, 0.8))
        blade(c.mb, base, d, h, rnd.uniform(*width), bd, c.w, tuple(x * tn for x in lo), tuple(x * tn for x in hi))
    if heads:
        nh = {"pan": 14, "ear": 20, "spike": 10, "plume": 0}[heads]
        for i in range(nh):
            a = rnd.uniform(0, 6.28); r = R * 0.8 * math.sqrt(rnd.random())
            base = V((math.cos(a) * r, math.sin(a) * r, -0.03))
            hh = rnd.uniform(hmax * 0.95, hmax * 1.3)
            d = (V((math.cos(a), math.sin(a), 0)) * 0.3 + (lean if lean is not None else V((0, 0, 0)))) * 0.25
            top = base + V((d.x * hh, d.y * hh, hh))
            col_s = mix(c_lo, c_dry if dry else c_hi, 0.6)
            # sap (iki dörtgen ince şerit)
            sd = V((0.006, 0, 0)); prev = None
            for k in range(3):
                t = k / 2; p = base.lerp(top, t)
                pa = c.mb.vert(p - sd, c.w(p, t), col=mix(c_lo, col_s, t)); pb = c.mb.vert(p + sd, c.w(p, t), col=mix(c_lo, col_s, t))
                if prev:
                    c.mb.face((prev[0], prev[1], pb, pa), [(0, 0), (1, 0), (1, 1), (0, 1)], 0)
                prev = (pa, pb)
            wd = c.w(top, 1.0)
            hc = (0.86, 0.72, 0.42) if heads in ("ear", "pan") else (0.42, 0.33, 0.22)
            if dry:
                hc = (0.78, 0.66, 0.44)
            if heads == "ear":      # başak: tane çiftleri + kılçık
                for g in range(5):
                    q = top + V((0, 0, -0.012 - g * 0.022))
                    for sg in (-1, 1):
                        ax = V((sg * 0.014, 0, 0.006)); ay = V((0, 0.006 * sg, 0.02))
                        ids = [c.mb.vert(q, wd, col=hc), c.mb.vert(q + ax + ay * 0.5, wd, col=hc), c.mb.vert(q + ay * 1.4, wd, col=hc),
                               c.mb.vert(q - ax * 0.2 + ay * 0.5, wd, col=hc)]
                        c.mb.face(ids, [(0, 0), (1, 0), (1, 1), (0, 1)], 0)
                aw = c.mb.vert(top + V((0.02, 0.0, 0.12)), wd, col=hc)
                c.mb.face((c.mb.vert(top + V((-0.004, 0, 0)), wd, col=hc), c.mb.vert(top + V((0.004, 0, 0)), wd, col=hc), aw), [(0, 0), (1, 0), (0.5, 1)], 0)
            elif heads == "pan":    # salkım: tepeden açılan 5 ince tohum dalı
                for g in range(5):
                    a2 = g * 1.256 + rnd.uniform(-0.3, 0.3)
                    e = top + V((math.cos(a2) * 0.07, math.sin(a2) * 0.07, -0.05))
                    c.mb.face((c.mb.vert(top, wd, col=hc), c.mb.vert(top + V((0, 0, -0.03)), wd, col=hc), c.mb.vert(e, wd, col=hc)),
                              [(0, 0), (1, 0), (0.5, 1)], 0)
            else:                   # saz başağı: koyu küçük mızrak
                ids = [c.mb.vert(top + V((-0.012, 0, -0.07)), wd, col=hc), c.mb.vert(top + V((0.012, 0, -0.07)), wd, col=hc),
                       c.mb.vert(top + V((0.0, 0, 0.03)), wd, col=hc)]
                c.mb.face(ids, [(0, 0), (1, 0), (0.5, 1)], 0)
    return c, m, amp


def build_grass(t, var):
    name = "flora_%s_%s" % (t, var)
    if t == "kuru_ot":
        c, m, amp = grass_type(name, var, 11, 130, 0.45, 0.25, 0.5, (0.50, 0.44, 0.30), (0.86, 0.76, 0.52), (0.74, 0.62, 0.42), heads="pan")
    elif t == "sari_ot":
        c, m, amp = grass_type(name, var, 21, 124, 0.5, 0.45, 0.85, (0.55, 0.52, 0.26), (0.98, 0.84, 0.36), (0.86, 0.70, 0.40), heads="pan")
    elif t == "basak":
        c, m, amp = grass_type(name, var, 31, 50, 0.4, 0.3, 0.55, (0.40, 0.48, 0.24), (0.80, 0.80, 0.42), (0.86, 0.74, 0.46), heads="ear", amp=7.0)
        # başak sapları ayrıca boyda (yukarıda heads hmax*1.3 ile)
    elif t == "saz":
        c, m, amp = grass_type(name, var, 41, 130, 0.42, 0.55, 1.1, (0.26, 0.38, 0.22), (0.56, 0.72, 0.36), (0.80, 0.72, 0.44),
                               width=(0.018, 0.028), bend=(0.25, 0.6), heads="spike", lean=V((0, 1, 0)) if var == "B" else None)
    elif t == "tuz_otu":
        return tuz_otu(name, var)
    elif t == "kamis":
        return kamis(name, var)
    return c.finish([m], amp)


def kamis(name, var):
    """kamış (Ses ülkesi tünel ağzı: kuru kamışlık): 1,8-2,6 m sap, sapta 3 şerit yaprak, tepede tüylü püskül."""
    c = Cover(name, 5, 0.6, 2.4, 51 + ord(var))
    rnd = c.rnd
    m = N.vc_mat("M_kamis", (1, 1, 1))
    dry = var == "C" or True       # kamışlık bölgede kuru (atmosfer: "Kuru kamışlar"); C daha kırık
    n = 18
    lean = V((0.0, 1.0, 0.0)) if var == "B" else None
    for i in range(n):
        a = rnd.uniform(0, 6.28); r = 0.6 * math.sqrt(rnd.random())
        base = V((math.cos(a) * r, math.sin(a) * r, -0.05))
        H = rnd.uniform(1.8, 2.6)
        tipoff = V((rnd.uniform(-0.15, 0.15), rnd.uniform(-0.15, 0.15), 0))
        if lean is not None:
            tipoff += lean * H * 0.28
        broken = var == "C" and i % 3 == 0
        top = base + V((0, 0, H)) + tipoff
        green = 0.35 if var != "C" else 0.1
        c_lo = mix((0.46, 0.50, 0.30), (0.52, 0.44, 0.30), 1 - green)
        c_hi = mix((0.70, 0.74, 0.44), (0.86, 0.76, 0.54), 1 - green)
        pts = [base, base.lerp(top, 0.5) + tipoff * -0.15, top]
        if broken:     # kırık sap: üst yarı kırılıp aşağı sarkar
            kb = base.lerp(top, 0.55)
            pts = [base, base.lerp(kb, 0.5), kb, kb + V((0.35, 0.1, -0.55))]
        prev = None
        for k, p in enumerate(pts):
            t = (p.z - base.z) / H if not broken else k / 4
            col = mix(c_lo, c_hi, k / (len(pts) - 1))
            q = [c.mb.vert(p + V((math.cos(j * 2.094) * 0.012, math.sin(j * 2.094) * 0.012, 0)), c.w(p, t), col=col) for j in range(3)]
            if prev:
                for j in range(3):
                    c.mb.face((prev[j], prev[(j + 1) % 3], q[(j + 1) % 3], q[j]), [(0, 0), (1, 0), (1, 1), (0, 1)], 0)
            prev = q
        for j in range(3):          # şerit yapraklar sapın düğümlerinden
            hz = rnd.uniform(0.25, 0.7)
            s = base.lerp(top if not broken else pts[2], hz)
            a2 = rnd.uniform(0, 6.28)
            d = V((math.cos(a2), math.sin(a2), 0))
            blade(c.mb, s, d, rnd.uniform(0.5, 0.8), 0.035, 0.9, lambda p, t, hz=hz: c.w(p, hz + 0.3 * t), c_lo, c_hi, segs=1)
        if not broken:              # püskül: tepeden yelpaze gibi açılan 7 tüy
            wd = c.w(top, 1.0)
            pc = (0.62, 0.50, 0.44) if var != "C" else (0.80, 0.72, 0.60)
            for g in range(7):
                a2 = g * 0.9 + rnd.uniform(-0.2, 0.2)
                e = top + V((math.cos(a2) * 0.09, math.sin(a2) * 0.09, 0.22)) + (lean * 0.08 if lean is not None else V((0, 0, 0)))
                c.mb.face((c.mb.vert(top + V((0, 0, -0.06)), wd, col=pc), c.mb.vert(top + V((0.02, 0, 0.0)), wd, col=pc),
                           c.mb.vert(e, wd, col=tuple(min(1, x * 1.2) for x in pc))), [(0, 0), (1, 0), (0.5, 1)], 0)
    return c.finish([m], 4.5)


def tuz_otu(name, var):
    """tuz otu (Dalgalar / Girdap kıyısı): 20-35 cm boğumlu etli saplar, dipte yeşil uçta kırmızı (tuzlu toprak)."""
    c = Cover(name, 4, 0.4, 0.35, 61 + ord(var))
    rnd = c.rnd
    m = N.vc_mat("M_tuz_otu", (1, 1, 1))
    n = 22 if var != "C" else 16
    for i in range(n):
        a = rnd.uniform(0, 6.28); r = 0.4 * math.sqrt(rnd.random())
        base = V((math.cos(a) * r, math.sin(a) * r, -0.02))
        out = V((math.cos(a), math.sin(a), 0))
        if var == "B":
            out = (out * 0.3 + V((1, 0, 0))).normalized()
        H = rnd.uniform(0.18, 0.35) * (1 - 0.3 * r / 0.4)
        pts = [base]
        for k in range(3):
            pts.append(pts[-1] + V((0, 0, H / 3)) + out * H * 0.12 * (k + 1) * (1.6 if var == "B" else 1.0))
        if var == "C" and i % 3 == 0:          # yaşlı: kurumuş, yatık
            pts = [base, base + out * 0.12 + V((0, 0, 0.05)), base + out * 0.25 + V((0, 0, 0.02))]
        g = (0.42, 0.58, 0.30); rcol = (0.78, 0.30, 0.24) if var != "C" else (0.62, 0.42, 0.30)
        prev = None
        for k, p in enumerate(pts):
            t = k / (len(pts) - 1)
            col = mix(g, rcol, t ** 1.3)
            rr = 0.022 * (1 - 0.3 * t)
            q = [c.mb.vert(p + V((math.cos(j * 2.094) * rr, math.sin(j * 2.094) * rr, 0)), c.w(p, t * 0.8), col=col) for j in range(3)]
            if prev:
                for j in range(3):
                    c.mb.face((prev[j], prev[(j + 1) % 3], q[(j + 1) % 3], q[j]), [(0, 0), (1, 0), (1, 1), (0, 1)], 0)
            prev = q
        tp = pts[-1]
        tv = c.mb.vert(tp + V((0, 0, 0.03)), c.w(tp, 0.85), col=rcol)
        for j in range(3):
            c.mb.face((prev[j], prev[(j + 1) % 3], tv), [(0, 0), (1, 0), (0.5, 1)], 0)
    return c.finish([m], 3.0)


def egrelti(name, var):
    """eğrelti (Ateş / Yağmur ormanı tabanı): rozet halinde kavisli yapraklar (frond), her biri ana sap + karşılıklı
    yaprakçıklar; A'da 2 kıvrık genç sürgün, B taş kenarından tek yana açılır, C yaşlı: yarısı kahverengi, kırık / yere yatmış."""
    rnd = random.Random(71 + ord(var))
    K.reset()
    root = K.root(name)
    mb = N.MB()
    rig = A.Rig(root, name)
    rig.bone("root", (0, 0, -0.1), (0, 0, 0.0))
    m = N.vc_mat("M_egrelti", (1, 1, 1))
    m_r = F.tex_vc_mat("M_egrelti_tas", "flora_rock", (0.85, 0.83, 0.8), normal=False)
    nf = 11
    bones = []
    g_lo = (0.20, 0.34, 0.16); g_hi = (0.48, 0.70, 0.30); br_hi = (0.66, 0.46, 0.24)
    for i in range(nf):
        a = 2 * math.pi * i / nf + rnd.uniform(-0.2, 0.2)
        if var == "B":
            a = rnd.uniform(-1.2, 1.2)          # yalnız +X yanı (taşın önü)
        d = V((math.cos(a), math.sin(a), 0))
        L = rnd.uniform(0.6, 0.95)
        up = rnd.uniform(0.55, 0.9)
        base = d * 0.05 + V((0, 0, -0.03))
        mid = base + d * L * 0.45 + V((0, 0, L * up))
        tip = base + d * L + V((0, 0, L * up * 0.55))
        brown = var == "C" and i % 2 == 0
        broken = var == "C" and i % 4 == 1
        if broken:
            tip = base + d * L * 0.9 + V((0, 0, 0.03))      # yere yatmış
            mid = base + d * L * 0.4 + V((0, 0, L * 0.35))
        bn = "f%d" % i
        rig.bone(bn, tuple(base), tuple(mid), "root")
        bones.append(bn)
        sp = N.curve(base, tip, bend=(mid - (base + tip) / 2) * 1.6, n=7)
        side = d.cross(V((0, 0, 1))).normalized()
        hi = br_hi if brown else g_hi
        lo = mix(g_lo, br_hi, 0.6) if brown else g_lo
        wf = lambda t, bn=bn: {bn: min(1.0, t * 1.5), "root": max(0.0, 1 - t * 1.5)}
        # ana sap şeridi
        prev = None
        for k, p in enumerate(sp):
            t = k / 6
            a_ = mb.vert(p - side * 0.006, wf(t), col=lo); b_ = mb.vert(p + side * 0.006, wf(t), col=lo)
            if prev:
                mb.face((prev[0], prev[1], b_, a_), [(0, 0), (1, 0), (1, 1), (0, 1)], 0)
            prev = (a_, b_)
        # yaprakçıklar (karşılıklı, uca doğru kısalır); üst yüz açık, alt koyu (cel)
        fine = N.curve(base, tip, bend=(mid - (base + tip) / 2) * 1.6, n=12)
        for k in range(1, 11):
            t = k / 11.0
            p = fine[k]
            tang = (fine[k + 1] - fine[k - 1]).normalized()
            sd = tang.cross(V((0, 0, 1))).normalized()
            Lp = 0.2 * math.sin(math.pi * min(1.0, t * 1.25 + 0.1)) ** 0.7 + 0.025
            for sg in (-1, 1):
                e = p + sd * sg * Lp + tang * Lp * 0.45 + V((0, 0, -Lp * 0.3))
                q0 = p - tang * 0.03; q1 = p + tang * 0.035
                m_ = p.lerp(e, 0.5) + tang * 0.03
                nrm = tang.cross(sd * sg).normalized()
                if nrm.z < 0:
                    nrm = -nrm
                col = mix(lo, hi, 0.5 + 0.5 * t)
                ids = [mb.vert(q0, wf(t), cn=nrm, col=col), mb.vert(e, wf(t), cn=nrm, col=mix(col, hi, 0.5)),
                       mb.vert(q1, wf(t), cn=nrm, col=col), mb.vert(m_, wf(t), cn=nrm, col=mix(col, hi, 0.3))]
                mb.face((ids[0], ids[3], ids[1]), [(0, 0), (0.5, 0.7), (1, 0.5)], 0)
                mb.face((ids[3], ids[2], ids[1]), [(0.5, 0.7), (0, 1), (1, 0.5)], 0)
    if var == "A":       # 2 kıvrık genç sürgün (fiddlehead)
        for j in range(2):
            a = rnd.uniform(0, 6.28)
            b0 = V((math.cos(a) * 0.08, math.sin(a) * 0.08, -0.02))
            pts = [b0, b0 + V((0, 0, 0.2))]
            for k in range(6):
                ang = k * 0.9
                pts.append(b0 + V((math.cos(a) * 0.05 * math.sin(ang), math.sin(a) * 0.05 * math.sin(ang), 0.24 + 0.05 * math.cos(ang) * (1 - k / 6))))
            F.tube(mb, pts, [0.012 * (1 - 0.6 * k / 7) for k in range(8)], 0, 4, 1, 1, lambda i_, t, p: {"root": 1.0},
                   lambda q, o, t: (0.45, 0.62, 0.30))
    rig.done()
    o = mb.build(root, name + "_mesh", [m])
    rig._attach(o)
    if var == "B":       # eğreltinin altından çıktığı taş (bağlam + mantık: gölgede nemli dip)
        bm = F.rock_bm((0.9, 0.8, 0.55), 7, cuts=6, sub=1)
        F.bm_obj(root, name + "_stone", bm, [m_r], lambda c, n: (0, (0.8, 0.8, 0.78) if n.z < 0.6 else (0.5, 0.62, 0.36)), tile=1.0,
                 suffix="-col", loc=(-0.45, 0.0, 0.0))
    rig.animate(LOOP, lambda f, p: {b: N.wind_rot(p, 5.0, i * 1.1, 1, 2, 0.35) for i, b in enumerate(bones)})
    return F.report(name, root, rig, LOOP)


# ---------------------------------------------------------------------------------------------------- sabit / yarı sabit
def moss_cushions(pts, rnd, r0, n):
    """yosun yastıkları: seçili yüz noktalarına (alanla ağırlıklı) basık yarım kubbeler, yüz normaline hizalı, yarısı
    yüzeyin içinde (gerçek kalınlık 3-6 cm, kenarları yüzeye iner)."""
    bm = bmesh.new()
    if not pts:
        return bm
    tot = sum(p[2] for p in pts)
    for i in range(n):
        x = rnd.uniform(0, tot); acc = 0
        for c, nr, ar in pts:
            acc += ar
            if acc >= x:
                break
        r = r0 * rnd.uniform(0.7, 1.4)
        t1, t2 = F._frame(nr)
        c = c + t1 * rnd.uniform(-0.15, 0.15) + t2 * rnd.uniform(-0.15, 0.15)
        res = bmesh.ops.create_icosphere(bm, subdivisions=0, radius=1.0)
        for v in res["verts"]:
            q = v.co
            v.co = c + t1 * q.x * r + t2 * q.y * r + nr * (q.z * r * 0.45 - r * 0.12)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def yosun(name, var):
    """yosun (Şelale dibi, Sıcak su, Su ülkesi): A nemli kaya, B devrik kütük, C yarık kaya; yosun yalnız kuzey (+Y) ve üst
    yüzde, ayrıca kayanın kuzey dibinde 3 yastık. Yosun = alttaki yüzün 3-4 cm kabarık kopyası (boya değil). Sabit."""
    rnd = random.Random(81 + ord(var))
    K.reset()
    root = K.root(name)
    m_r = F.tex_vc_mat("M_yosun_tas", "flora_rock", (0.82, 0.82, 0.8), normal=False)
    m_b = F.tex_vc_mat("M_yosun_kutuk", "bark_broadleaf", (0.75, 0.68, 0.6), normal=False)
    m_m = N.vc_mat("M_yosun", (1, 1, 1), two_sided=False)

    def mossy(c, n):
        return n.z > 0.35 or (n.y > 0.35 and n.z > -0.2)

    def moss_col(cm):
        v = (noise.noise(cm * 3.0) + 1) / 2
        return mix((0.30, 0.46, 0.18), (0.52, 0.68, 0.28), v)
    if var == "A" or var == "C":
        bm = F.rock_bm((1.2, 1.0, 0.85), 31 + ord(var), cuts=7, sub=2, amp=0.18)
        if var == "C":     # yarık: ortadan dikey kesilip iki yarı aralanır
            bm2 = bm.copy()
            r1 = bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, 0), plane_no=(1, 0.2, 0), clear_outer=True)
            bmesh.ops.holes_fill(bm, edges=[e for e in r1["geom_cut"] if isinstance(e, bmesh.types.BMEdge)])
            r2 = bmesh.ops.bisect_plane(bm2, geom=bm2.verts[:] + bm2.edges[:] + bm2.faces[:], plane_co=(0, 0, 0), plane_no=(1, 0.2, 0), clear_inner=True)
            bmesh.ops.holes_fill(bm2, edges=[e for e in r2["geom_cut"] if isinstance(e, bmesh.types.BMEdge)])
            bmesh.ops.translate(bm2, vec=(0.18, 0, 0), verts=bm2.verts)
            bmesh.ops.rotate(bm2, cent=(0.2, 0, 0), matrix=Matrix.Rotation(-0.12, 3, 'Y'), verts=bm2.verts)
            parts = [bm, bm2]
        else:
            parts = [bm]
        for pi_, b in enumerate(parts):
            bmesh.ops.triangulate(b, faces=b.faces)
            b.normal_update()
            pts = []
            for f in b.faces:
                cm = f.calc_center_median()
                if mossy(cm, f.normal) and noise.noise(cm * 1.6 + V((pi_, 0, 0))) > -0.35:
                    pts.append((cm, f.normal.copy(), f.calc_area()))
            cush = moss_cushions(pts, rnd, 0.12, 24 if var == "A" else 12)
            F.bm_obj(root, name + "_moss%d" % pi_, cush, [m_m], lambda c, n: (0, moss_col(c)), smooth=True)
            F.bm_obj(root, name + "_rock%d" % pi_, b, [m_r],
                     lambda c, n: (0, mix((0.9, 0.9, 0.88), (0.55, 0.68, 0.36), 0.55) if mossy(c, n) else ((0.72, 0.72, 0.70) if n.z < -0.2 else (0.9, 0.9, 0.88))),
                     tile=1.0, suffix="-col")
        base_y = 0.55
    else:
        # B: devrik kütük (yarı gömülü), uçları kırık; yosun üst + kuzey
        mb0 = N.MB()
        pts = [V((-1.3, 0, 0.12)), V((0, 0.05, 0.2)), V((1.3, -0.05, 0.14))]
        pts = N.curve(pts[0], pts[2], bend=(0, 0.1, 0.08), n=6)

        def colf(q, o, t):
            if o.z > 0.25 or (o.y > 0.3 and o.z > -0.3):
                return moss_col(q)
            return (0.85, 0.85, 0.85)
        F.tube(mb0, pts, [0.32, 0.33, 0.31, 0.30, 0.29, 0.28], 0, 10, 2, 1.2, None, colf, cap_end=False)
        F.broken_cap(mb0, pts[-1], pts[-1] - pts[-2], 0.28, 0, None, rnd, col=(0.95, 0.80, 0.58), segs=10)
        F.broken_cap(mb0, pts[0], pts[0] - pts[1], 0.32, 0, None, rnd, col=(0.95, 0.80, 0.58), segs=10)
        o = mb0.build(root, name + "_log-col", [m_b])
        lp = []
        for k in range(40):
            t = rnd.uniform(0.05, 0.95); a_ = rnd.uniform(-0.3, 1.9)       # üst + kuzey (+Y) yanı
            c0 = N.curve(pts[0], pts[-1], n=2)[0].lerp(pts[-1], t)
            nn = V((0, math.cos(a_ - 0.0) * 0.0 + math.sin(a_) * 0.0, 0))
            nrm = V((0, math.sin(a_ * 0.8), math.cos(a_ * 0.8))).normalized()
            lp.append((c0 + nrm * 0.30, nrm, 0.05))
        F.bm_obj(root, name + "_moss", moss_cushions(lp, rnd, 0.13, 26), [m_m], lambda c, n: (0, moss_col(c)), smooth=True)
        base_y = 0.45
    # kuzey dibinde yosun yastıkları (zemine yarı gömülü basık kubbeler)
    bmm = bmesh.new()
    for j in range(3):
        cx = rnd.uniform(-0.5, 0.5); cy = base_y + rnd.uniform(0.05, 0.3)
        r = rnd.uniform(0.14, 0.24)
        res = bmesh.ops.create_icosphere(bmm, subdivisions=0, radius=1.0)
        for v in res["verts"]:
            v.co = V((cx + v.co.x * r, cy + v.co.y * r * 1.2, max(-0.02, v.co.z * r * 0.35) - 0.01))
    F.bm_obj(root, name + "_cushion", bmm, [m_m], lambda c, n: (0, moss_col(c * 2)), smooth=True)
    return F.report(name, root)


def turba(name, var):
    """turba (Yağmur ülkesi bataklığı): koyu turba tümseği, üstte kızıl-yeşil sfagnum lekeleri, saz öbekleri (salınır).
    B uzun sırt tümsek, C kesilmiş turba: bir yanı dik kesik, kesitte koyu katmanlar."""
    c = Cover(name, 4, 0.8, 0.6, 91 + ord(var))
    rnd = c.rnd
    m = N.vc_mat("M_turba_ot", (1, 1, 1))
    m_p = N.vc_mat("M_turba", (1, 1, 1), two_sided=False)
    sx, sy = (1.4, 1.1) if var != "B" else (2.4, 0.9)
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0)
    for v in bm.verts:
        n = v.co.normalized()
        h = 0.38 * (1 + 0.25 * noise.noise(n * 2.3 + V((var == "B", 0, 0))))
        v.co = V((n.x * sx / 2, n.y * sy / 2, n.z * h))
    res = bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, -0.05), plane_no=(0, 0, -1), clear_outer=True)
    if var == "C":
        r2 = bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0.28, 0, 0), plane_no=(1, 0, 0), clear_outer=True)
        cut = [e for e in bm.edges if e.is_boundary and all(abs(v.co.x - 0.28) < 1e-3 for v in e.verts)]
        if cut:
            vs = list({v for e in cut for v in e.verts})
            cc = sum((v.co for v in vs), V()) / len(vs)
            cv = bm.verts.new(cc)
            for e in cut:
                try:
                    bm.faces.new((e.verts[0], e.verts[1], cv))
                except ValueError:
                    pass
            bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bmesh.ops.triangulate(bm, faces=bm.faces)

    def pcol(cm, n):
        if var == "C" and n.x > 0.8:        # kesit: koyu katman bantları
            k = int((cm.z + 0.05) / 0.07) % 2
            return (0, (0.26, 0.18, 0.12) if k else (0.36, 0.25, 0.16))
        base = (0.40, 0.31, 0.22)
        up = max(0.0, min(1.0, (n.z - 0.1) / 0.6))
        v = noise.noise(cm * 1.6)
        top = mix((0.46, 0.52, 0.28), (0.56, 0.40, 0.30), max(0.0, min(1.0, v * 1.5 + 0.5)))
        return (0, mix(base, top, up * 0.85))
    o = F.bm_obj(c.root, name + "_mound", bm, [m_p], pcol, smooth=True, suffix="-col")
    for j in range(3 if var != "B" else 4):
        cx = rnd.uniform(-sx * 0.3, sx * 0.3 if var != "C" else 0.1); cy = rnd.uniform(-sy * 0.25, sy * 0.25)
        zc = 0.33 * max(0.0, 1 - (cx / (sx / 2)) ** 2 - (cy / (sy / 2)) ** 2) ** 0.5
        for i in range(28):
            a = rnd.uniform(0, 6.28); r = 0.16 * math.sqrt(rnd.random())
            base = V((cx + math.cos(a) * r, cy + math.sin(a) * r, zc - 0.03))
            d = V((math.cos(a), math.sin(a), 0))
            tn = rnd.choice((1.0, 0.85))
            blade(c.mb, base, d, rnd.uniform(0.3, 0.55), 0.018, rnd.uniform(0.3, 0.6),
                  lambda p, t, zc=zc: c.w(p, t), (0.30 * tn, 0.36 * tn, 0.20 * tn), (0.70 * tn, 0.68 * tn, 0.38 * tn), segs=1)
    return c.finish([m, m_p], 5.0)


def tarla_seti(name, var):
    """tarla seti (Ses ülkesi tarlası): 4 m toprak set, kesit yamuk (0,45 m yüksek, 0,9 m taban); tepede ot sırası (salınır).
    B kıvrık set, C aşınmış: ortası yarılmış, kopan toprak topakları yanda. Set üstünde yürünür (görsel = çarpışma)."""
    c = Cover(name, 6, 3.5, 0.5, 101 + ord(var))
    for i, (nm, cc) in enumerate(c.bones):
        pass
    rnd = c.rnd
    m = N.vc_mat("M_set_ot", (1, 1, 1))
    m_e = N.vc_mat("M_set_toprak", (1, 1, 1), two_sided=False)
    L = 4.0; ns = 16
    path = []
    for i in range(ns + 1):
        t = i / ns
        x = -L / 2 + L * t
        y = 0.0 if var != "B" else 0.6 * math.sin(t * math.pi * 1.5)
        path.append(V((x, y, 0)))
    gap = (7, 10) if var == "C" else None
    prof = [(-0.48, -0.08), (-0.45, 0.0), (-0.22, 0.42), (0.22, 0.42), (0.45, 0.0), (0.48, -0.08)]
    bm = bmesh.new()
    rings = []
    for i, p in enumerate(path):
        if gap and gap[0] < i < gap[1]:
            rings.append(None); continue
        d = (path[min(i + 1, ns)] - path[max(i - 1, 0)]).normalized()
        sd = V((-d.y, d.x, 0))
        hk = 1.0 + 0.08 * noise.noise(p * 2.0)
        if gap and (i == gap[0] or i == gap[1]):
            hk *= 0.75
        rings.append([bm.verts.new(p + sd * u + V((0, 0, h * hk))) for u, h in prof])
    for i in range(ns):
        if rings[i] is None or rings[i + 1] is None:
            continue
        for k in range(len(prof) - 1):
            bm.faces.new((rings[i][k], rings[i][k + 1], rings[i + 1][k + 1], rings[i + 1][k]))
    for i in range(ns + 1):    # uç kapakları (parça uçları)
        if rings[i] is None:
            continue
        if i == 0 or i == ns or rings[i - 1] is None or rings[min(i + 1, ns)] is None:
            r = rings[i]
            try:
                f = bm.faces.new(r if (i == 0 or rings[min(i + 1, ns)] is None) else list(reversed(r)))
            except ValueError:
                pass
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bmesh.ops.triangulate(bm, faces=bm.faces)

    def ecol(cm, n):
        if n.z > 0.85:
            return (0, (0.52, 0.56, 0.30))      # tepe: ot kökü arası toprak-yeşil
        return (0, (0.55, 0.42, 0.30) if n.z > 0.2 else (0.42, 0.32, 0.23))
    F.bm_obj(c.root, name + "_bund", bm, [m_e], ecol, smooth=False, suffix="-col")
    if var == "C":   # kopan topaklar
        bmc = bmesh.new()
        for j in range(3):
            res = bmesh.ops.create_icosphere(bmc, subdivisions=1, radius=1.0)
            cx = path[8].x + rnd.uniform(-0.3, 0.3); cy = rnd.choice((-1, 1)) * rnd.uniform(0.5, 0.8); r = rnd.uniform(0.12, 0.2)
            for v in res["verts"]:
                v.co = V((cx + v.co.x * r, cy + v.co.y * r, max(-0.03, v.co.z * r * 0.7)))
        F.bm_obj(c.root, name + "_clods", bmc, [m_e], lambda cm, n: (0, (0.50, 0.38, 0.27)), smooth=False)
    # tepe ot sırası
    for i, p in enumerate(path):
        if gap and gap[0] - 1 <= i <= gap[1] + 1:
            continue
        for j in range(9):
            d = (path[min(i + 1, ns)] - path[max(i - 1, 0)]).normalized(); sd = V((-d.y, d.x, 0))
            base = p + d * rnd.uniform(-0.12, 0.12) + sd * rnd.uniform(-0.18, 0.18) + V((0, 0, 0.40))
            a = rnd.uniform(0, 6.28)
            tn = rnd.choice((1.0, 0.85))
            blade(c.mb, base, V((math.cos(a), math.sin(a), 0)), rnd.uniform(0.18, 0.4), 0.022, rnd.uniform(0.2, 0.5),
                  lambda pp, t: c.w(pp, t), (0.32 * tn, 0.42 * tn, 0.20 * tn), (0.66 * tn, 0.78 * tn, 0.36 * tn), segs=1)
    return c.finish([m, m_e], 5.0)


def _cover_bones_fix(c, L):
    pass


TYPES = ["yosun", "egrelti", "saz", "kamis", "tuz_otu", "kuru_ot", "sari_ot", "basak", "turba", "tarla_seti"]


def build_type(t):
    glbs = []
    for var in "ABC":
        name = "flora_%s_%s" % (t, var)
        if t == "yosun":
            yosun(name, var)
        elif t == "egrelti":
            egrelti(name, var)
        elif t == "turba":
            turba(name, var)
        elif t == "tarla_seti":
            tarla_seti(name, var)
        else:
            build_grass(t, var)
        glbs.append(os.path.join(K.OUT_GLB, name + ".glb"))
    ground = {"turba": (0.38, 0.40, 0.26), "tuz_otu": (0.78, 0.74, 0.62), "kuru_ot": (0.66, 0.58, 0.40), "tarla_seti": (0.55, 0.50, 0.32)}.get(t, (0.45, 0.55, 0.32))
    F.catalog("flora_" + t, glbs, ["A", "B", "C"], ground=ground, water=t in ("saz", "kamis"), views=((18, 12), (30, 40)), frame=0)


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    types = TYPES if (not argv or argv == ["all"]) else argv
    for t in types:
        build_type(t)
