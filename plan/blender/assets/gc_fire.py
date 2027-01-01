"""Ateş biyomu yer örtüsü (gc_*): MultiMesh ile on binlerce serpilecek, çok düşük üçgenli GERÇEK 3B öbekler (2B kart yok).
Görünüş: anime boyaması, köşe rengiyle 2-3 ton (dip koyu, uç açık), yaprak normalleri öbek merkezinden dışa + yukarı
(öbek "yumuşak top" gibi gölgelenir, tek tek parlayan plastik şerit gibi değil). Tek malzeme (köşe rengi x beyaz) -> tek yüzey.
Renkler _tmp/ground/fire_*.png zemin dokularından ölçüldü: çim dibi zeminden biraz koyu (gölge gibi çıkar), uç açık.
Salınım: kök kemiği + yer örtüsü salınım kemikleri (F.sway_bones / sway_w), 2 sn kusursuz döngü, aksiyon <ad>_loop.
Sabit (salınmaz): yosun, yaprak döküntüsü, çalı çırpı, mantar, bambu filizi.
UV.y = yaprak boyunca yükseklik oranı (0 dip, 1 uç) -> oyunda MultiMesh rüzgâr gölgelendiricisi ağırlığı olarak da kullanılabilir.
Kullanım: blender -b --python gc_fire.py -- <ad...|all>   (adlar: ALL listesinde, ör. gc_grass_short_a)"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from mathutils import Vector, Matrix, noise
import bpy
import asset_kit as K
import _prop_anim as A
import _nature as N
import _flora_kit as F

V = Vector
Z = V((0, 0, 1))
LOOP = 120
RESULTS = {}


def mix(a, b, t):
    return tuple(x + (y - x) * t for x, y in zip(a, b))


def mul(c, k):
    return tuple(min(1.0, x * k) for x in c)


# ------------------------------------------------------------------ çatı
class GC:
    def __init__(self, name, seed, n_bones=0, radius=0.3, h=0.5, centers=None):
        self.name = name
        self.rnd = random.Random(seed)
        K.reset()
        self.root = K.root(name)
        self.mb = N.MB()
        self.rig = None
        self.bones = []
        if n_bones or centers:
            self.rig = A.Rig(self.root, name)
            self.rig.bone("root", (0, 0, -0.1), (0, 0, 0.0))
            cs = centers or [(math.cos(2 * math.pi * i / n_bones + 0.4) * radius * 0.5,
                              math.sin(2 * math.pi * i / n_bones + 0.4) * radius * 0.5) for i in range(n_bones)]
            self.bones = F.sway_bones(self.rig, cs, h)
        self.mat = N.vc_mat("M_gc_" + name[3:], (1, 1, 1))
        try:
            self.mat.node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0.15
        except Exception:
            pass

    def w(self, p, t):
        if not self.bones:
            return {}
        return F.sway_w(self.bones, p, t)

    def finish(self, amp=6.0, pose=None):
        if self.rig:
            self.rig.done()
        o = self.mb.build(self.root, self.name + "_mesh", [self.mat])
        tris = self.mb.tris()
        if self.rig:
            self.rig._attach(o)
            names = [b for b, _ in self.bones]
            fn = pose or (lambda f, p: {b: N.wind_rot(p, amp, i * 1.3, 1, 2, 0.35) for i, b in enumerate(names)})
            self.rig.animate(LOOP, fn)
            A.finish_anim(self.root, self.name, self.rig, LOOP)
        else:
            K.finish(self.root, self.name)
        RESULTS[self.name] = (tris, (self.name + "_loop") if self.rig else "-")
        print("GC_RESULT", self.name, "tris=%d" % tris, RESULTS[self.name][1], flush=True)
        return tris


# ------------------------------------------------------------------ yapı taşları
def blade(g, base, d, h, w, bend, c_lo, c_hi, segs=1, center=V((0, 0, 0)), out_k=0.7, wbone=None, taper=0.6):
    """ot yaprağı: segs dörtgen + uç üçgeni (2*segs+1 üçgen). Normal = yukarı + öbek merkezinden dışa (uca doğru artar)."""
    mb = g.mb
    base = V(base); d = V(d).normalized()
    side = d.cross(Z).normalized()
    out = V((base.x - center.x, base.y - center.y, 0))
    out = out.normalized() if out.length > 1e-3 else d
    wf = wbone or (lambda p, t: g.w(p, t))
    prev = None
    n = segs + 1
    for k in range(n):
        t = k / n
        p = base + Z * (h * t * (1 - 0.3 * bend * t)) + d * (bend * h * t * t)
        ww = w * (1 - taper * t) * (0.85 if k == 0 else 1.0)
        c = mix(c_lo, c_hi, t ** 0.8)
        nr = (Z + out * out_k * (0.3 + t)).normalized()
        a = mb.vert(p - side * ww / 2, wf(p, t), cn=nr, col=c)
        b = mb.vert(p + side * ww / 2, wf(p, t), cn=nr, col=c)
        if prev:
            mb.face((prev[0], prev[1], b, a), [(0, (k - 1) / n), (1, (k - 1) / n), (1, t), (0, t)], 0)
        prev = (a, b)
    tip = base + Z * (h * (1 - 0.3 * bend)) + d * (bend * h)
    nr = (Z + out * out_k * 1.3).normalized()
    tv = mb.vert(tip, wf(tip, 1.0), cn=nr, col=c_hi)
    mb.face((prev[0], prev[1], tv), [(0, (n - 1) / n), (1, (n - 1) / n), (0.5, 1)], 0)
    return tip


def stem(g, pts, r, col_lo, col_hi, sides=3, wfn=None, cap=False):
    """ince sap / dal: 3-5 kenarlı boru, köşe renkli; wfn(p, t)."""
    mb = g.mb
    rings = []
    for i, p in enumerate(pts):
        p = V(p)
        d = V(pts[min(i + 1, len(pts) - 1)]) - V(pts[max(i - 1, 0)])
        a, b = N._frame(d)
        t = i / (len(pts) - 1)
        rr = r[i] if isinstance(r, (list, tuple)) else r
        wd = wfn(p, t) if wfn else g.w(p, t)
        c = mix(col_lo, col_hi, t)
        ring = []
        for k in range(sides):
            ang = 2 * math.pi * k / sides
            o = a * math.cos(ang) + b * math.sin(ang)
            ring.append(mb.vert(p + o * rr, wd, cn=o, col=c))
        rings.append(ring)
    for i in range(len(rings) - 1):
        for k in range(sides):
            k1 = (k + 1) % sides
            mb.face((rings[i][k], rings[i][k1], rings[i + 1][k1], rings[i + 1][k]),
                    [(0, i / len(rings)), (1, i / len(rings)), (1, (i + 1) / len(rings)), (0, (i + 1) / len(rings))], 0)
    if cap:
        p = V(pts[-1]); c = mb.vert(p, wfn(p, 1.0) if wfn else g.w(p, 1.0), cn=(V(pts[-1]) - V(pts[-2])).normalized(), col=col_hi)
        for k in range(sides):
            mb.face((rings[-1][k], rings[-1][(k + 1) % sides], c), [(0, 0.9), (1, 0.9), (0.5, 1)], 0)


def petal_head(g, top, n, r, col_out, col_in, center_col, wd, rnd, cup=0.25, tilt=None, two=True):
    """çiçek başı: n taç yaprak (her biri 2 üçgen, yuvarlak uç), ortada göbek köşesi."""
    mb = g.mb
    nrm = (tilt or Z).normalized()
    a1, a2 = N._frame(nrm)
    cv = mb.vert(top + nrm * 0.004, wd, cn=nrm, col=center_col)
    rot = rnd.uniform(0, 6.28)
    for k in range(n):
        a = rot + 2 * math.pi * k / n
        hw = math.pi / n * 0.9

        def P(ang, rr, up):
            return top + (a1 * math.cos(ang) + a2 * math.sin(ang)) * rr + nrm * up
        if two:
            l = mb.vert(P(a - hw, r * 0.6, r * cup * 0.4), wd, cn=nrm, col=mix(col_in, col_out, 0.5))
            t = mb.vert(P(a, r, r * cup), wd, cn=nrm, col=col_out)
            rr_ = mb.vert(P(a + hw, r * 0.6, r * cup * 0.4), wd, cn=nrm, col=mix(col_in, col_out, 0.5))
            mb.face((cv, l, t), [(0.5, 0.5), (0, 1), (0.5, 1)], 0)
            mb.face((cv, t, rr_), [(0.5, 0.5), (0.5, 1), (1, 1)], 0)
        else:
            l = mb.vert(P(a - hw, r, r * cup), wd, cn=nrm, col=col_out)
            rr_ = mb.vert(P(a + hw, r, r * cup), wd, cn=nrm, col=col_out)
            mb.face((cv, l, rr_), [(0.5, 0.5), (0, 1), (1, 1)], 0)


def flat_leaf(g, c, ang, L, W, col_mid, col_edge, z=0.01, fold=0.25, curl=0.0, tilt=(0.0, 0.0), wd=None):
    """yere düşmüş yaprak: oval (sap ucu, iki yanda 2'şer kenar köşesi, uç) = 4 üçgen; orta damar boyunca katlı,
    uç hafif kalkık. tilt = (x, y) eğim."""
    mb = g.mb
    d = V((math.cos(ang), math.sin(ang), 0)); s = V((-d.y, d.x, 0))
    fz = W * fold * 0.5
    spec = [("b", -0.5, 0.0, fz, col_mid), ("l1", -0.18, 0.5, 0.0, col_edge), ("l2", 0.22, 0.42, 0.0, col_edge),
            ("t", 0.5, 0.0, fz + curl, col_mid), ("r2", 0.22, -0.42, 0.0, col_edge), ("r1", -0.18, -0.5, 0.0, col_edge)]
    vs = {}
    for k, u, v, dz, cc in spec:
        p = c + d * (L * u) + s * (W * v)
        hz = z + dz + (p.x - c.x) * tilt[0] + (p.y - c.y) * tilt[1]
        nr = (Z + s * (0.3 * (1 if v > 0 else -1 if v < 0 else 0))).normalized()
        vs[k] = mb.vert(V((p.x, p.y, hz)), wd or {}, cn=nr, col=cc)
    mb.face((vs["b"], vs["t"], vs["l2"], vs["l1"]), [(0.5, 0), (0.5, 1), (0, 0.7), (0, 0.3)], 0)
    mb.face((vs["b"], vs["r1"], vs["r2"], vs["t"]), [(0.5, 0), (1, 0.3), (1, 0.7), (0.5, 1)], 0)


def disc_pts(rnd, n, R, min_d=0.0):
    pts = []
    tries = 0
    while len(pts) < n and tries < n * 60:
        tries += 1
        a = rnd.uniform(0, 6.28); r = R * math.sqrt(rnd.random())
        p = V((math.cos(a) * r, math.sin(a) * r, 0))
        if all((p - q).length >= min_d for q in pts):
            pts.append(p)
    return pts


# ------------------------------------------------------------------ çim paletleri (sRGB; zemin fire_grass ort. 0.37,0.55,0.20)
G_DARK = (0.26, 0.44, 0.13)
G_MID = (0.40, 0.62, 0.20)
G_TIP = (0.62, 0.84, 0.30)
G_TIP_Y = (0.74, 0.86, 0.32)
G_TIP_B = (0.54, 0.78, 0.30)


def grass_clump(g, n, R, hmin, hmax, wmin, wmax, bend, segs, tips, lo=G_DARK, tone=(0.92, 1.06), lean=None, out_k=0.4):
    rnd = g.rnd
    for i in range(n):
        a = rnd.uniform(0, 6.28); r = R * math.sqrt(rnd.random())
        base = V((math.cos(a) * r, math.sin(a) * r, -0.02))
        d = V((math.cos(a), math.sin(a), 0)) if r > 0.02 else V((1, 0, 0))
        d = (d + V((rnd.uniform(-0.6, 0.6), rnd.uniform(-0.6, 0.6), 0))).normalized()
        if lean is not None:
            d = (d * 0.45 + lean).normalized()
        h = rnd.uniform(hmin, hmax) * (1.0 - 0.35 * r / R)
        tn = rnd.uniform(*tone)
        hi = mul(rnd.choice(tips), tn)
        blade(g, base, d, h, rnd.uniform(wmin, wmax), rnd.uniform(*bend), mul(lo, tn), hi, segs=segs, out_k=out_k)


# ------------------------------------------------------------------ çimler
def gc_grass_short_a():
    g = GC("gc_grass_short_a", 101, 4, 0.24, 0.45)
    grass_clump(g, 46, 0.22, 0.24, 0.44, 0.04, 0.055, (0.25, 0.6), 1, (G_TIP, G_TIP, G_TIP_B))
    return g.finish(6.0)


def gc_grass_short_b():
    """yumuşak anime öbeği: az ama geniş, dışa kavisli yaprak; uçlar sarımsı açık."""
    g = GC("gc_grass_short_b", 202, 4, 0.26, 0.5)
    grass_clump(g, 42, 0.22, 0.28, 0.5, 0.055, 0.075, (0.35, 0.75), 1, (G_TIP_Y, G_TIP, G_TIP_Y), lo=(0.28, 0.46, 0.14))
    return g.finish(6.5)


def gc_grass_short_c():
    """alçak yaygın çim yaması (yol kenarı / ayak basılan): 0,6 m çap, 15-30 cm, birkaç uzun yaprak."""
    g = GC("gc_grass_short_c", 303, 5, 0.32, 0.32)
    grass_clump(g, 44, 0.32, 0.13, 0.27, 0.045, 0.06, (0.35, 0.6), 1, (G_TIP, G_TIP_B, (0.56, 0.76, 0.26)), lo=(0.26, 0.44, 0.13))
    grass_clump(g, 6, 0.12, 0.32, 0.42, 0.03, 0.04, (0.2, 0.4), 1, (G_TIP,))
    return g.finish(5.0)


def gc_grass_dry_a():
    """kuru ot öbeği: saman sarısı, dibi soluk yeşil; birkaç kırık yatık yaprak + 4 salkım başı."""
    g = GC("gc_grass_dry_a", 404, 4, 0.26, 0.5)
    rnd = g.rnd
    lo = (0.42, 0.50, 0.20)
    tips = ((0.90, 0.80, 0.46), (0.86, 0.74, 0.40), (0.80, 0.78, 0.42))
    for i in range(34):
        a = rnd.uniform(0, 6.28); r = 0.22 * math.sqrt(rnd.random())
        base = V((math.cos(a) * r, math.sin(a) * r, -0.02))
        d = (V((math.cos(a), math.sin(a), 0)) + V((rnd.uniform(-0.6, 0.6), rnd.uniform(-0.6, 0.6), 0))).normalized()
        h = rnd.uniform(0.25, 0.5); bd = rnd.uniform(0.3, 0.7)
        if rnd.random() < 0.12:
            h *= 0.8; bd = 1.0
        tn = rnd.uniform(0.92, 1.05)
        blade(g, base, d, h, rnd.uniform(0.035, 0.05), bd, mul(lo, tn), mul(rnd.choice(tips), tn), segs=1, out_k=0.4)
    for i in range(5):           # eğik salkım: kavisli sap ucunda sarkan iğ biçimli tohum başı (çapraz 2 yüz)
        a = rnd.uniform(0, 6.28); base = V((math.cos(a) * 0.06, math.sin(a) * 0.06, -0.02))
        dv = V((math.cos(a), math.sin(a), 0))
        H = rnd.uniform(0.5, 0.62)
        top = base + dv * 0.14 + V((0, 0, H))
        stem(g, [base, base + dv * 0.03 + V((0, 0, H * 0.55)), top], 0.005, lo, (0.80, 0.70, 0.44))
        wd = g.w(top, 1.0)
        hd = (dv * 0.8 - Z * 0.6).normalized()           # baş aşağı sarkar
        sd = hd.cross(Z).normalized(); up2 = sd.cross(hd).normalized()
        hc0 = (0.78, 0.66, 0.40); hc1 = (0.94, 0.84, 0.56)
        for ax in (sd, up2):
            q = [g.mb.vert(top, wd, cn=Z, col=hc0), g.mb.vert(top + hd * 0.06 + ax * 0.016, wd, cn=Z, col=hc1),
                 g.mb.vert(top + hd * 0.14, wd, cn=Z, col=hc1), g.mb.vert(top + hd * 0.06 - ax * 0.016, wd, cn=Z, col=hc1)]
            g.mb.face((q[0], q[1], q[2]), [(0.5, 0.9), (1, 0.95), (0.5, 1)], 0)
            g.mb.face((q[0], q[2], q[3]), [(0.5, 0.9), (0.5, 1), (0, 0.95)], 0)
    return g.finish(5.5)


def gc_grass_tall(name, seed, lean, tips, n, heads, R=0.5):
    """Çimen Ülkesi uzun otu: 1-1,6 m, 3 dörtgen + uç (7 üçgen) eğri yapraklar; çömelen insanı (≈1 m) saklar."""
    g = GC(name, seed, 5, R + 0.1, 1.5)
    rnd = g.rnd
    lo = (0.20, 0.34, 0.10)
    for i in range(n):
        a = rnd.uniform(0, 6.28); r = R * math.sqrt(rnd.random())
        base = V((math.cos(a) * r, math.sin(a) * r, -0.03))
        d = (V((math.cos(a), math.sin(a), 0)) * 0.6 + V((rnd.uniform(-0.5, 0.5), rnd.uniform(-0.5, 0.5), 0))).normalized()
        if lean is not None:
            d = (d * 0.4 + lean).normalized()
        h = rnd.uniform(1.0, 1.6) * (1 - 0.25 * r / R)
        bd = rnd.uniform(0.15, 0.4) if lean is None else rnd.uniform(0.3, 0.55)
        if rnd.random() < 0.25:               # dış halkada yaşlı sarkık yaprak
            h *= 0.6; bd = rnd.uniform(0.8, 1.2)
        tn = rnd.uniform(0.88, 1.06)
        blade(g, base, d, h, rnd.uniform(0.045, 0.065), bd, mul(lo, tn), mul(rnd.choice(tips), tn), segs=2, taper=0.5, out_k=0.6)
    for i in range(heads):       # tohum başakları (ince sap + sivri salkım)
        a = rnd.uniform(0, 6.28); r = R * 0.6 * math.sqrt(rnd.random())
        base = V((math.cos(a) * r, math.sin(a) * r, -0.03))
        hh = rnd.uniform(1.45, 1.8)
        off = V((math.cos(a), math.sin(a), 0)) * 0.12 + ((lean or V((0, 0, 0))) * hh * 0.18)
        top = base + off + V((0, 0, hh))
        mid = base.lerp(top, 0.5) - off * 0.3
        stem(g, [base, mid, top], 0.006, lo, (0.62, 0.66, 0.30))
        hc = (0.80, 0.72, 0.42) if lean is not None else (0.70, 0.70, 0.36)
        dd = (top - mid).normalized()
        sd = dd.cross(Z).normalized()
        wd = g.w(top, 1.0); wl = g.w(top - dd * 0.14, 0.92)
        ids = [g.mb.vert(top - dd * 0.16, wl, cn=sd.cross(dd), col=mul(hc, 0.85)),
               g.mb.vert(top - dd * 0.07 + sd * 0.018, wl, cn=sd.cross(dd), col=hc),
               g.mb.vert(top + dd * 0.05, wd, cn=sd.cross(dd), col=mul(hc, 1.1)),
               g.mb.vert(top - dd * 0.07 - sd * 0.018, wl, cn=sd.cross(dd), col=hc)]
        g.mb.face((ids[0], ids[1], ids[2]), [(0.5, 0.8), (1, 0.9), (0.5, 1)], 0)
        g.mb.face((ids[0], ids[2], ids[3]), [(0.5, 0.8), (0.5, 1), (0, 0.9)], 0)
    return g.finish(5.0)


def gc_grass_tall_a():
    return gc_grass_tall("gc_grass_tall_a", 505, None, ((0.56, 0.74, 0.26), (0.62, 0.78, 0.30), (0.50, 0.70, 0.28)), 52, 8)


def gc_grass_tall_b():
    return gc_grass_tall("gc_grass_tall_b", 606, V((0.9, 0.3, 0)).normalized(),
                         ((0.74, 0.78, 0.34), (0.66, 0.74, 0.30), (0.80, 0.76, 0.40)), 48, 12, R=0.45)


# ------------------------------------------------------------------ eğrelti
def fern(name, seed, nf, Lr, up_r, pairs, leaflet, spread=1.0, fiddle=0, cols=None):
    """eğrelti: rozet, her yaprak (frond) kendi kemiğinde; ince sap şeridi + karşılıklı yaprakçıklar (her biri 2 üçgen,
    uca doğru kısalır). Üst yüz açık, dip koyu. Kendi kemikleri olduğu için GC'nin dairesel kemiklerini kullanmaz."""
    g = GC(name, seed)
    rnd = g.rnd
    g.rig = A.Rig(g.root, name)
    g.rig.bone("root", (0, 0, -0.1), (0, 0, 0.0))
    g_lo, g_mid, g_hi = cols or ((0.15, 0.28, 0.09), (0.27, 0.46, 0.14), (0.44, 0.64, 0.22))
    fronds = []
    for i in range(nf):
        a = 2 * math.pi * i / nf + rnd.uniform(-0.25, 0.25)
        d = V((math.cos(a), math.sin(a), 0))
        L = rnd.uniform(*Lr); up = rnd.uniform(*up_r)
        base = d * 0.03 + V((0, 0, -0.03))
        mid = base + d * L * 0.45 * spread + Z * L * up
        tip = base + d * L * spread + Z * L * up * 0.5
        bn = "f%d" % i
        g.rig.bone(bn, tuple(base), tuple(mid), "root")
        fronds.append((bn, base, mid, tip, d))
    for bn, base, mid, tip, d in fronds:
        wf = lambda t, bn=bn: {bn: min(1.0, t * 1.6), "root": max(0.0, 1 - t * 1.6)}
        n = pairs + 2
        sp = N.curve(base, tip, bend=(mid - (base + tip) / 2) * 1.6, n=n)
        side = d.cross(Z).normalized()
        # sap: tek ince şerit (her 2 noktada bir)
        prev = None
        for k in range(0, n, 2):
            t = k / (n - 1); p = sp[k]
            a_ = g.mb.vert(p - side * 0.005, wf(t), cn=Z, col=g_lo); b_ = g.mb.vert(p + side * 0.005, wf(t), cn=Z, col=g_lo)
            if prev:
                g.mb.face((prev[0], prev[1], b_, a_), [(0, 0), (1, 0), (1, t), (0, t)], 0)
            prev = (a_, b_)
        for k in range(1, n - 1):
            t = k / (n - 1)
            p = sp[k]
            tang = (sp[k + 1] - sp[k - 1]).normalized()
            sd = tang.cross(Z).normalized()
            Lp = leaflet * math.sin(math.pi * min(1.0, t * 1.15 + 0.12)) ** 0.8 + 0.02
            for sg in (-1, 1):           # yaprakçık: uca doğru hafif öne kıvrık şerit (dörtgen = 2 üçgen), komşusuna değer
                wq = Lp * 0.42
                q0 = p - tang * wq * 0.5; q1 = p + tang * wq * 0.5
                e0 = q0 + sd * sg * Lp + tang * Lp * 0.38 - Z * Lp * 0.18
                e1 = q1 + sd * sg * Lp * 0.85 + tang * Lp * 0.22 - Z * Lp * 0.16
                nrm = (Z * 1.0 + sd * sg * 0.3 + d * 0.2).normalized()
                c0 = mix(g_lo, g_mid, 0.4 + 0.6 * t)
                ce = mix(g_mid, g_hi, 0.3 + 0.7 * t)
                ids = [g.mb.vert(q0, wf(t), cn=nrm, col=c0), g.mb.vert(e0, wf(t), cn=nrm, col=ce),
                       g.mb.vert(e1, wf(t), cn=nrm, col=ce), g.mb.vert(q1, wf(t), cn=nrm, col=c0)]
                if sg < 0:
                    ids = ids[::-1]
                g.mb.face(ids, [(0, t), (1, t), (1, t), (0, t)], 0)
    for j in range(fiddle):       # kıvrık genç sürgün
        a = rnd.uniform(0, 6.28)
        b0 = V((math.cos(a) * 0.05, math.sin(a) * 0.05, -0.02))
        pts = [b0, b0 + V((0, 0, 0.16))]
        for k in range(4):
            ang = k * 1.1
            pts.append(b0 + V((math.cos(a) * 0.04 * math.sin(ang), math.sin(a) * 0.04 * math.sin(ang), 0.2 + 0.04 * math.cos(ang))))
        stem(g, pts, [0.01, 0.01, 0.009, 0.008, 0.007, 0.004], (0.30, 0.46, 0.18), (0.52, 0.66, 0.30), sides=3,
             wfn=lambda p, t: {"root": 1.0})
    g.bones = [(bn, None) for bn, *_ in fronds]
    names = [bn for bn, *_ in fronds]
    return g.finish(pose=lambda f, p: {b: N.wind_rot(p, 4.5, i * 1.1, 1, 2, 0.35) for i, b in enumerate(names)})


def gc_fern_a():
    """yayvan Konoha orman eğreltisi: 8 kavisli yaprak, 0,5-0,8 m."""
    return fern("gc_fern_a", 707, 7, (0.55, 0.85), (0.3, 0.55), 11, 0.11, spread=1.05)


def gc_fern_b():
    """dik huni eğrelti (kogomi tipi): 6 dik, dar yaprak, 0,7-0,95 m; daha koyu, gölge seven."""
    return fern("gc_fern_b", 808, 7, (0.7, 0.95), (0.85, 1.15), 11, 0.085, spread=0.6,
                cols=((0.13, 0.26, 0.09), (0.24, 0.42, 0.14), (0.40, 0.60, 0.22)))


# ------------------------------------------------------------------ yonca
def gc_clover_patch():
    """yonca yaması: 0,5 m çapta 28 üç yapraklı yonca (kalp yaprakçık, ortada açık V izi), 3 beyaz top çiçek."""
    g = GC("gc_clover_patch", 909, 4, 0.4, 0.15)
    rnd = g.rnd
    pts = disc_pts(rnd, 28, 0.28, 0.05)
    for p in pts:
        h = rnd.uniform(0.04, 0.11)
        top = p + V((rnd.uniform(-0.02, 0.02), rnd.uniform(-0.02, 0.02), h))
        base = p + V((0, 0, -0.01))
        w = g.w(top, 1.0)
        sd = V((0.004, 0, 0))
        g.mb.face((g.mb.vert(base - sd, g.w(base, 0), col=(0.30, 0.42, 0.18)), g.mb.vert(base + sd, g.w(base, 0), col=(0.30, 0.42, 0.18)),
                   g.mb.vert(top, w, col=(0.40, 0.56, 0.22))), [(0, 0), (1, 0), (0.5, 1)], 0)
        r = rnd.uniform(0.022, 0.034)
        rot = rnd.uniform(0, 6.28)
        tn = rnd.uniform(0.9, 1.08)
        edge = mul((0.24, 0.46, 0.15), tn); inner = mul((0.36, 0.58, 0.22), tn); mark = mul((0.58, 0.74, 0.36), tn)
        nt = V((rnd.uniform(-0.2, 0.2), rnd.uniform(-0.2, 0.2), 1)).normalized()
        cv = g.mb.vert(top, w, cn=nt, col=inner)
        for k in range(3):
            a = rot + k * 2.094
            def P(ang, rr, dz=0.0):
                return top + V((math.cos(ang) * rr, math.sin(ang) * rr, dz + rr * (nt.x * math.cos(ang) + nt.y * math.sin(ang)) * -1))
            l = g.mb.vert(P(a - 0.5, r), w, cn=nt, col=edge)
            nn = g.mb.vert(P(a, r * 0.62, 0.003), w, cn=nt, col=mark)
            rr_ = g.mb.vert(P(a + 0.5, r), w, cn=nt, col=edge)
            g.mb.face((cv, l, nn), [(0.5, 0.5), (0, 1), (0.5, 1)], 0)
            g.mb.face((cv, nn, rr_), [(0.5, 0.5), (0.5, 1), (1, 1)], 0)
    for j in range(3):            # beyaz yonca çiçeği: sap + küçük top (sekizyüzlü)
        p = pts[j * 7 % len(pts)] + V((0.02, 0.01, 0))
        top = p + V((0, 0, rnd.uniform(0.13, 0.17)))
        stem(g, [p - V((0, 0, 0.01)), top], 0.004, (0.32, 0.44, 0.2), (0.45, 0.58, 0.28))
        w = g.w(top, 1.0)
        rr = 0.016
        c = top + V((0, 0, rr * 0.6))
        ax = [V((rr, 0, 0)), V((0, rr, 0)), V((-rr, 0, 0)), V((0, -rr, 0))]
        tv = g.mb.vert(c + V((0, 0, rr)), w, cn=Z, col=(1.0, 0.98, 0.94))
        bv = g.mb.vert(c - V((0, 0, rr * 0.8)), w, cn=-Z, col=(0.86, 0.82, 0.74))
        ring = [g.mb.vert(c + a, w, cn=a.normalized(), col=(0.96, 0.94, 0.90)) for a in ax]
        for k in range(4):
            g.mb.face((ring[k], ring[(k + 1) % 4], tv), [(0, 0), (1, 0), (0.5, 1)], 0)
            g.mb.face((ring[(k + 1) % 4], ring[k], bv), [(0, 0), (1, 0), (0.5, 1)], 0)
    return g.finish(3.0)


# ------------------------------------------------------------------ yosun
def moss_blob(g, c, rx, ry, h, seed, subdiv=1, cols=((0.12, 0.19, 0.07), (0.18, 0.28, 0.09), (0.27, 0.37, 0.12))):
    import bmesh
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=subdiv + 1, radius=1.0)   # 4.2: 1 = 20 yüz, 2 = 80 yüz
    bm.verts.index_update()
    idx = {}
    for v in bm.verts:
        n = v.co.normalized()
        k = 1 + 0.30 * noise.noise(n * 2.6 + V((seed, 0, 0)))
        zz = n.z
        if zz < 0:
            zz *= 0.15
        p = V((c.x + n.x * rx * k, c.y + n.y * ry * k, c.z + zz * h * k - 0.02))
        up = max(0.0, min(1.0, (n.z + 0.1) / 0.9))
        nv = (noise.noise(p * 6.0 + V((seed, 1, 0))) + 1) / 2
        col = mix(cols[0], cols[1], min(1, up * 1.6)) if up < 0.55 else mix(cols[1], cols[2], (up - 0.55) / 0.45)
        col = mul(col, 0.92 + 0.16 * nv)
        nr = V((n.x / rx, n.y / ry, n.z / h)).normalized()
        nr = (nr + Z * 0.6).normalized()
        idx[v.index] = g.mb.vert(p, {}, cn=nr, col=col)
    bm.verts.index_update()
    for f in bm.faces:
        vs = [idx[v.index] for v in f.verts]
        g.mb.face(vs, [(0, 0), (1, 0), (0.5, 1)][:len(vs)], 0)
    bm.free()


def gc_moss_mound_a():
    """yuvarlak yosun tümseği (kök / taş dibi): 0,7 m, 12 cm, üstünde 2 küçük kabarık yastık. Sabit."""
    g = GC("gc_moss_mound_a", 1001)
    moss_blob(g, V((0, 0, 0)), 0.36, 0.32, 0.16, 1.0)
    moss_blob(g, V((-0.2, -0.12, 0.02)), 0.14, 0.11, 0.07, 3.0, subdiv=0)
    moss_blob(g, V((0.33, -0.2, 0.0)), 0.1, 0.09, 0.05, 4.0, subdiv=0)
    return g.finish()


def gc_moss_mound_b():
    """uzun yosun yatağı: 1,1 m boyunca 4 basık yastık + üstünde 14 ince spor sapı (kızıl uçlu). Sabit."""
    g = GC("gc_moss_mound_b", 1102)
    rnd = g.rnd
    cs = [V((-0.42, 0.02, 0)), V((-0.12, -0.06, 0)), V((0.18, 0.05, 0)), V((0.45, -0.03, 0))]
    for i, c in enumerate(cs):
        moss_blob(g, c, rnd.uniform(0.17, 0.24), rnd.uniform(0.15, 0.2), rnd.uniform(0.06, 0.1), 10.0 + i, subdiv=1 if i % 2 == 0 else 0,
                  cols=((0.11, 0.18, 0.06), (0.17, 0.27, 0.08), (0.28, 0.38, 0.12)))
    for j in range(14):
        c = cs[j % 4] + V((rnd.uniform(-0.1, 0.1), rnd.uniform(-0.08, 0.08), 0.05))
        top = c + V((rnd.uniform(-0.01, 0.01), 0, rnd.uniform(0.05, 0.08)))
        sd = V((0.0025, 0.0, 0))
        g.mb.face((g.mb.vert(c - sd, {}, col=(0.44, 0.40, 0.20)), g.mb.vert(c + sd, {}, col=(0.44, 0.40, 0.20)),
                   g.mb.vert(top, {}, col=(0.62, 0.32, 0.18))), [(0, 0), (1, 0), (0.5, 1)], 0)
    return g.finish()


# ------------------------------------------------------------------ kır çiçekleri
def wild_flowers(name, seed, heads, n_grass=14):
    """çiçek öbeği: birkaç çim yaprağı + saplı çiçek başları. heads: [(adet, n_taç, r, dış renk, iç renk, göbek, boy, cup)]"""
    g = GC(name, seed, 4, 0.3, 0.45)
    rnd = g.rnd
    grass_clump(g, n_grass, 0.2, 0.14, 0.3, 0.035, 0.05, (0.3, 0.7), 1, (G_TIP, G_TIP_B))
    for cnt, np_, r, co, ci, cc, hr, cup in heads:
        for i in range(cnt):
            a = rnd.uniform(0, 6.28); rr = 0.2 * math.sqrt(rnd.random())
            base = V((math.cos(a) * rr, math.sin(a) * rr, -0.02))
            h = rnd.uniform(*hr)
            top = base + V((math.cos(a) * 0.05 + rnd.uniform(-0.03, 0.03), math.sin(a) * 0.05 + rnd.uniform(-0.03, 0.03), h))
            mid = base.lerp(top, 0.5) + V((rnd.uniform(-0.02, 0.02), rnd.uniform(-0.02, 0.02), 0))
            stem(g, [base, top], 0.004, (0.28, 0.42, 0.16), (0.42, 0.58, 0.24), sides=3)
            # sapta tek küçük yaprak
            dl = V((math.cos(a + 1.5), math.sin(a + 1.5), 0))
            blade(g, mid - V((0, 0, h * 0.15)), dl, 0.07, 0.03, 0.8, (0.30, 0.48, 0.18), (0.46, 0.66, 0.26), segs=0)
            tilt = (V((top.x - base.x, top.y - base.y, 0)) * 3 + Z).normalized()
            petal_head(g, top, np_, r * 1.35 * rnd.uniform(0.85, 1.15), co, ci, cc, g.w(top, 1.0), rnd, cup=cup, tilt=tilt)
    return g.finish(5.5)


def gc_flowers_wild_a():
    """beyaz papatya + sarı (Konoha çayırı)."""
    return wild_flowers("gc_flowers_wild_a", 1203, [
        (7, 8, 0.032, (1.0, 1.0, 0.97), (0.94, 0.94, 0.88), (1.0, 0.82, 0.22), (0.24, 0.40), 0.12),
        (5, 5, 0.026, (1.0, 0.86, 0.20), (1.0, 0.78, 0.16), (0.90, 0.56, 0.12), (0.2, 0.34), 0.3)])


def gc_flowers_wild_b():
    """pembe (nadeshiko tarzı) + beyaz küçük."""
    return wild_flowers("gc_flowers_wild_b", 1304, [
        (8, 5, 0.03, (1.0, 0.62, 0.78), (0.96, 0.78, 0.86), (1.0, 0.92, 0.94), (0.22, 0.42), 0.25),
        (4, 5, 0.018, (1.0, 1.0, 0.98), (0.95, 0.95, 0.92), (1.0, 0.86, 0.30), (0.16, 0.26), 0.2)])


def gc_flowers_wild_c():
    """mavi / mor küçük çiçek kümesi (kikyō tarzı çan + mavi yıldız)."""
    return wild_flowers("gc_flowers_wild_c", 1405, [
        (6, 5, 0.034, (0.52, 0.56, 1.0), (0.66, 0.66, 0.98), (0.92, 0.92, 1.0), (0.26, 0.44), 0.55),
        (6, 5, 0.018, (0.42, 0.66, 1.0), (0.62, 0.78, 1.0), (1.0, 0.92, 0.4), (0.14, 0.26), 0.15)], n_grass=16)


# ------------------------------------------------------------------ sazlık (nehir kıyısı)
def gc_reeds_a():
    """kuğu kamışı (gama): uzun şerit yapraklar + 4 kahverengi püro başak; 1,2-1,8 m."""
    g = GC("gc_reeds_a", 1506, 5, 0.4, 1.6)
    rnd = g.rnd
    lo = (0.20, 0.32, 0.12)
    tips = ((0.56, 0.68, 0.30), (0.62, 0.72, 0.34), (0.50, 0.66, 0.28))
    for i in range(22):
        a = rnd.uniform(0, 6.28); r = 0.25 * math.sqrt(rnd.random())
        base = V((math.cos(a) * r, math.sin(a) * r, -0.05))
        d = (V((math.cos(a), math.sin(a), 0)) * 0.6 + V((rnd.uniform(-0.5, 0.5), rnd.uniform(-0.5, 0.5), 0))).normalized()
        h = rnd.uniform(1.0, 1.7)
        bd = rnd.uniform(0.1, 0.35) if rnd.random() > 0.25 else rnd.uniform(0.7, 1.0)
        tn = rnd.uniform(0.9, 1.05)
        blade(g, base, d, h, rnd.uniform(0.035, 0.05), bd, mul(lo, tn), mul(rnd.choice(tips), tn), segs=2, taper=0.45, out_k=0.5)
    for j in range(4):
        a = rnd.uniform(0, 6.28); r = 0.12 * math.sqrt(rnd.random())
        base = V((math.cos(a) * r, math.sin(a) * r, -0.05))
        H = rnd.uniform(1.4, 1.85)
        top = base + V((math.cos(a) * 0.08, math.sin(a) * 0.08, H))
        sp0 = base.lerp(top, 0.72); sp1 = base.lerp(top, 0.9)
        stem(g, [base, base.lerp(top, 0.4), sp0], 0.008, (0.30, 0.42, 0.18), (0.48, 0.58, 0.28))
        stem(g, [sp0 - V((0, 0, 0.01)), sp0 + (sp1 - sp0) * 0.5, sp1], [0.022, 0.026, 0.022], (0.40, 0.25, 0.14), (0.48, 0.30, 0.17), sides=5, cap=False)
        stem(g, [sp1, top], [0.004, 0.002], (0.46, 0.40, 0.26), (0.6, 0.52, 0.34), sides=3)
    return g.finish(4.0)


def gc_reeds_b():
    """yoshi sazı: 10 ince sap 1,6-2 m, sapta 4 dışa açılan yaprak, tepede mor-saman püskül; rüzgâra eğik."""
    g = GC("gc_reeds_b", 1607, 5, 0.45, 1.9)
    rnd = g.rnd
    lean = V((0.8, 0.3, 0)).normalized()
    for j in range(10):
        a = rnd.uniform(0, 6.28); r = 0.3 * math.sqrt(rnd.random())
        base = V((math.cos(a) * r, math.sin(a) * r, -0.05))
        H = rnd.uniform(1.5, 2.0)
        top = base + V((0, 0, H)) + lean * H * 0.12 + V((math.cos(a), math.sin(a), 0)) * 0.08
        mid = base.lerp(top, 0.5) - lean * 0.04
        stem(g, [base, mid, top], [0.009, 0.007, 0.004], (0.30, 0.40, 0.18), (0.62, 0.64, 0.34))
        for k in range(4):
            hz = 0.2 + 0.17 * k
            s = base.lerp(top, hz)
            a2 = a + k * 2.4 + rnd.uniform(-0.3, 0.3)
            d = (V((math.cos(a2), math.sin(a2), 0)) + lean * 0.6).normalized()
            blade(g, s, d, rnd.uniform(0.28, 0.42), 0.032, 1.1, (0.30, 0.44, 0.18), (0.60, 0.72, 0.32), segs=1,
                  wbone=lambda p, t, hz=hz: g.w(p, hz + (1 - hz) * 0.3 * t), out_k=0.3)
        wd = g.w(top, 1.0)
        pc = (0.62, 0.50, 0.46); pt = (0.86, 0.78, 0.62)
        dd = (lean * 0.5 + Z).normalized()
        for k in range(6):
            a2 = k * 1.05 + rnd.uniform(-0.2, 0.2)
            e = top + V((math.cos(a2) * 0.06, math.sin(a2) * 0.06, 0)) + dd * 0.22 + lean * 0.06
            g.mb.face((g.mb.vert(top - dd * 0.04, wd, cn=Z, col=pc), g.mb.vert(top + V((math.cos(a2 + 1.5) * 0.015, math.sin(a2 + 1.5) * 0.015, 0.02)), wd, cn=Z, col=pc),
                       g.mb.vert(e, wd, cn=Z, col=pt)), [(0, 0.9), (1, 0.9), (0.5, 1)], 0)
    return g.finish(4.5)


# ------------------------------------------------------------------ nilüfer
def gc_lily_pads():
    """su yüzeyi nilüfer yaprakları (kökeni = su yüzeyi, z 0): 7 çentikli disk + 1 pembe-beyaz çiçek; hafif inip kalkar."""
    name = "gc_lily_pads"
    g = GC(name, 1708)
    rnd = g.rnd
    pads = []
    for p in disc_pts(rnd, 7, 0.55, 0.22):
        pads.append((p, rnd.uniform(0.09, 0.16), rnd.uniform(0, 6.28)))
    g.rig = A.Rig(g.root, name)
    g.rig.bone("root", (0, 0, -0.1), (0, 0, 0.0))
    for i, (p, r, rot) in enumerate(pads):
        g.rig.bone("p%d" % i, tuple(p), tuple(p + V((0, 0, 0.05))), "root")
    fl_p = pads[0][0] + V((0.03, 0.02, 0))
    g.rig.bone("fl", tuple(fl_p), tuple(fl_p + V((0, 0, 0.1))), "root")
    for i, (p, r, rot) in enumerate(pads):
        wd = {"p%d" % i: 1.0}
        tn = rnd.uniform(0.9, 1.1)
        cin = mul((0.26, 0.44, 0.18), tn); cout = mul((0.42, 0.60, 0.24), tn)
        cv = g.mb.vert(p + V((0, 0, 0.006)), wd, cn=Z, col=cin)
        segs = 10
        ring = []
        for k in range(segs + 1):
            a = rot + 0.28 + (2 * math.pi - 0.56) * k / segs
            rr = r * (1 + 0.05 * math.sin(k * 2.3))
            q = p + V((math.cos(a) * rr, math.sin(a) * rr, 0.012 if k % 3 == 0 else 0.008))
            ring.append(g.mb.vert(q, wd, cn=Z, col=cout))
        for k in range(segs):
            g.mb.face((cv, ring[k], ring[k + 1]), [(0.5, 0.5), (0, 1), (1, 1)], 0)
    # çiçek: iki katlı sivri taç yaprak + sarı göbek
    w = {"fl": 1.0}
    top = fl_p + V((0, 0, 0.02))
    for layer, (n, r, up, co) in enumerate(((8, 0.075, 0.03, (1.0, 0.86, 0.90)), (7, 0.055, 0.05, (1.0, 0.94, 0.96)), (5, 0.03, 0.045, (1.0, 1.0, 1.0)))):
        rot = layer * 0.4
        for k in range(n):
            a = rot + 2 * math.pi * k / n
            dv = V((math.cos(a), math.sin(a), 0)); sd = V((-dv.y, dv.x, 0))
            b0 = g.mb.vert(top + dv * 0.01 - sd * r * 0.22, w, cn=(dv * 0.4 + Z).normalized(), col=mul(co, 0.92))
            b1 = g.mb.vert(top + dv * 0.01 + sd * r * 0.22, w, cn=(dv * 0.4 + Z).normalized(), col=mul(co, 0.92))
            tp = g.mb.vert(top + dv * r + Z * up, w, cn=(dv * 0.6 + Z).normalized(), col=co)
            md = g.mb.vert(top + dv * r * 0.55 + Z * up * 0.4, w, cn=(dv * 0.5 + Z).normalized(), col=co)
            g.mb.face((b0, md, tp), [(0, 0), (0.5, 0.5), (0.5, 1)], 0)
            g.mb.face((md, b1, tp), [(0.5, 0.5), (1, 0), (0.5, 1)], 0)
    cy = (1.0, 0.82, 0.24)
    cvt = g.mb.vert(top + Z * 0.035, w, cn=Z, col=cy)
    rg = [g.mb.vert(top + V((math.cos(k * 1.257) * 0.016, math.sin(k * 1.257) * 0.016, 0.02)), w, cn=Z, col=cy) for k in range(5)]
    for k in range(5):
        g.mb.face((rg[k], rg[(k + 1) % 5], cvt), [(0, 0), (1, 0), (0.5, 1)], 0)
    names = ["p%d" % i for i in range(len(pads))] + ["fl"]

    def pose(f, ph):
        out = {}
        for i, b in enumerate(names):
            ph2 = ph + i * 1.7
            out[b] = {"rot": (math.radians(1.5) * math.sin(ph2), math.radians(1.5) * math.cos(ph2), math.radians(2.0) * math.sin(ph + i)),
                      "loc": (0.0, 0.006 * math.sin(ph2), 0.0)}   # kemik uzayı Y = dünya Z (yukarı bakan kemik)
        return out
    return g.finish(pose=pose)


# ------------------------------------------------------------------ orman tabanı (sabit)
LEAF_COLS = [((0.52, 0.38, 0.20), (0.44, 0.31, 0.17)), ((0.62, 0.48, 0.24), (0.52, 0.39, 0.19)),
             ((0.42, 0.30, 0.17), (0.35, 0.25, 0.14)), ((0.66, 0.56, 0.30), (0.56, 0.46, 0.24)),
             ((0.44, 0.44, 0.22), (0.37, 0.37, 0.18))]


def gc_leaf_litter_a():
    """geniş yaprak döküntüsü: 0,9 m yamada 46 düşmüş yaprak (ortası katlı, uçları kalkık), üst üste yığılır. Sabit."""
    g = GC("gc_leaf_litter_a", 1809)
    rnd = g.rnd
    for i in range(46):
        a = rnd.uniform(0, 6.28); r = 0.45 * math.sqrt(rnd.random()) ** 1.2
        c = V((math.cos(a) * r, math.sin(a) * r, 0))
        cm, ce = rnd.choice(LEAF_COLS)
        tn = rnd.uniform(0.88, 1.08)
        flat_leaf(g, c, rnd.uniform(0, 6.28), rnd.uniform(0.07, 0.12), rnd.uniform(0.035, 0.06), mul(cm, tn), mul(ce, tn),
                  z=0.006 + 0.03 * (1 - r / 0.45) * rnd.random(), fold=rnd.uniform(0.15, 0.4), curl=rnd.uniform(0, 0.025),
                  tilt=(rnd.uniform(-0.25, 0.25), rnd.uniform(-0.25, 0.25)))
    return g.finish()


def gc_leaf_litter_b():
    """karışık döküntü: kızıl-turuncu akçaağaç yıldızları + küçük oval yapraklar + birkaç yeşil taze yaprak. Sabit."""
    g = GC("gc_leaf_litter_b", 1910)
    rnd = g.rnd
    for i in range(14):           # akçaağaç: 5 loblu yıldız (5 üçgen)
        a = rnd.uniform(0, 6.28); r = 0.4 * math.sqrt(rnd.random())
        c = V((math.cos(a) * r, math.sin(a) * r, 0.008 + rnd.uniform(0, 0.02)))
        base = rnd.choice(((0.66, 0.34, 0.16), (0.72, 0.48, 0.20), (0.56, 0.30, 0.16), (0.70, 0.58, 0.28)))
        R = rnd.uniform(0.045, 0.065); rot = rnd.uniform(0, 6.28)
        cv = g.mb.vert(c, {}, cn=Z, col=mul(base, 0.82))
        for k in range(5):
            a0 = rot + k * 1.2566
            p0 = c + V((math.cos(a0 - 0.32) * R * 0.45, math.sin(a0 - 0.32) * R * 0.45, 0.004))
            pt = c + V((math.cos(a0) * R, math.sin(a0) * R, 0.012))
            p1 = c + V((math.cos(a0 + 0.32) * R * 0.45, math.sin(a0 + 0.32) * R * 0.45, 0.004))
            g.mb.face((cv, g.mb.vert(p0, {}, cn=Z, col=base), g.mb.vert(pt, {}, cn=Z, col=mul(base, 1.08))), [(0.5, 0.5), (0, 1), (0.5, 1)], 0)
            g.mb.face((cv, g.mb.vert(pt, {}, cn=Z, col=mul(base, 1.08)), g.mb.vert(p1, {}, cn=Z, col=base)), [(0.5, 0.5), (0.5, 1), (1, 1)], 0)
    for i in range(30):
        a = rnd.uniform(0, 6.28); r = 0.42 * math.sqrt(rnd.random())
        c = V((math.cos(a) * r, math.sin(a) * r, 0))
        cm, ce = rnd.choice(LEAF_COLS[:3] + [((0.44, 0.56, 0.22), (0.34, 0.46, 0.16))])
        flat_leaf(g, c, rnd.uniform(0, 6.28), rnd.uniform(0.05, 0.08), rnd.uniform(0.025, 0.04), cm, ce,
                  z=0.005 + rnd.uniform(0, 0.02), fold=0.3, curl=rnd.uniform(0, 0.02), tilt=(rnd.uniform(-0.2, 0.2), rnd.uniform(-0.2, 0.2)))
    return g.finish()


def gc_twigs_a():
    """çalı çırpı: 5 düşmüş kuru dal (3 kenarlı, çatallı), biri ötekinin üstüne yaslı; 2 kuru yaprak. Sabit."""
    g = GC("gc_twigs_a", 2011)
    rnd = g.rnd
    cl = (0.36, 0.26, 0.17); ch = (0.52, 0.40, 0.27)
    for i in range(5):
        a = rnd.uniform(0, 6.28)
        L = rnd.uniform(0.35, 0.8)
        c = V((rnd.uniform(-0.15, 0.15), rnd.uniform(-0.15, 0.15), 0))
        d = V((math.cos(a), math.sin(a), 0))
        p0 = c - d * L / 2 + V((0, 0, 0.012)); p1 = c + d * L / 2 + V((0, 0, 0.012 + (0.06 if i == 4 else 0.0)))
        mid = p0.lerp(p1, 0.5) + V((-d.y, d.x, 0)) * rnd.uniform(-0.04, 0.04) + V((0, 0, 0.01))
        r0 = rnd.uniform(0.009, 0.016)
        stem(g, [p0, mid, p1], [r0, r0 * 0.8, r0 * 0.45], cl, ch, wfn=lambda p, t: {})
        for k in range(2):        # çatal
            s = p0.lerp(p1, rnd.uniform(0.3, 0.7))
            ba = a + rnd.choice((-1, 1)) * rnd.uniform(0.4, 0.9)
            e = s + V((math.cos(ba), math.sin(ba), 0)) * rnd.uniform(0.1, 0.22) + V((0, 0, 0.01))
            stem(g, [s, e], [r0 * 0.5, r0 * 0.25], cl, ch, wfn=lambda p, t: {})
    for i in range(3):
        cm, ce = rnd.choice(LEAF_COLS)
        flat_leaf(g, V((rnd.uniform(-0.25, 0.25), rnd.uniform(-0.25, 0.25), 0)), rnd.uniform(0, 6.28), 0.09, 0.05, cm, ce, z=0.008)
    return g.finish()


def gc_mushrooms_a():
    """orman mantarı kümesi (kütük / kök dibi): 6 şemsiyeli mantar, kahve-turuncu kubbe şapka, açık sap ve lamel. Sabit."""
    g = GC("gc_mushrooms_a", 2112)
    rnd = g.rnd
    pts = disc_pts(rnd, 6, 0.14, 0.07)
    for i, p in enumerate(pts):
        s = rnd.uniform(0.5, 1.0) if i else 1.15
        H = 0.11 * s; R = 0.055 * s
        lean = V((p.x, p.y, 0)) * 0.6
        top = p + V((0, 0, H)) + lean
        stem(g, [p - V((0, 0, 0.01)), p.lerp(top, 0.5) + lean * 0.2, top], [0.014 * s, 0.012 * s, 0.011 * s],
             (0.66, 0.60, 0.46), (0.82, 0.76, 0.62), sides=5, wfn=lambda q, t: {})
        up = (Z + lean * 2).normalized()
        a1, a2 = N._frame(up)
        cap_d = rnd.choice(((0.56, 0.32, 0.16), (0.66, 0.40, 0.18), (0.50, 0.30, 0.18)))
        cap_l = mix(cap_d, (0.92, 0.72, 0.46), 0.45)
        segs = 7
        rim = []; midr = []
        for k in range(segs):
            a = 2 * math.pi * k / segs
            o = a1 * math.cos(a) + a2 * math.sin(a)
            rim.append(g.mb.vert(top + o * R - up * R * 0.25, {}, cn=(o + up * 0.3).normalized(), col=cap_d))
            midr.append(g.mb.vert(top + o * R * 0.72 + up * R * 0.35, {}, cn=(o * 0.6 + up).normalized(), col=mix(cap_d, cap_l, 0.6)))
        tv = g.mb.vert(top + up * R * 0.55, {}, cn=up, col=cap_l)
        uv = g.mb.vert(top - up * R * 0.05, {}, cn=-up, col=(0.66, 0.56, 0.42))
        for k in range(segs):
            k1 = (k + 1) % segs
            g.mb.face((rim[k], rim[k1], midr[k1], midr[k]), [(0, 0), (1, 0), (1, 1), (0, 1)], 0)
            g.mb.face((midr[k], midr[k1], tv), [(0, 0), (1, 0), (0.5, 1)], 0)
        # alt yüz (lamel): ayrı köşeler, açık renk
        rl = [g.mb.vert(top + (a1 * math.cos(2 * math.pi * k / segs) + a2 * math.sin(2 * math.pi * k / segs)) * R * 0.97 - up * R * 0.24,
                        {}, cn=-up, col=(0.74, 0.64, 0.48)) for k in range(segs)]
        for k in range(segs):
            g.mb.face((rl[(k + 1) % segs], rl[k], uv), [(1, 0), (0, 0), (0.5, 1)], 0)
    return g.finish()


def gc_bamboo_shoots_a():
    """takenoko: 4 bambu filizi (10-50 cm), üst üste binen kahve-benekli kın yaprakları, uçta yeşilimsi sivri;
    dibinde birkaç kuru bambu yaprağı. Sabit."""
    g = GC("gc_bamboo_shoots_a", 2213)
    rnd = g.rnd
    shoots = [(V((0, 0, 0)), 0.5), (V((0.22, 0.1, 0)), 0.32), (V((-0.18, 0.16, 0)), 0.22), (V((0.05, -0.24, 0)), 0.13)]
    for c, H in shoots:
        R = H * 0.22
        lean = V((rnd.uniform(-0.05, 0.05), rnd.uniform(-0.05, 0.05), 0))
        layers = 4
        rot0 = rnd.uniform(0, 6.28)
        for L in range(layers):
            z0 = H * L / layers * 0.85 - 0.02; z1 = z0 + H * 0.42
            r0 = R * (1 - z0 / H) ** 0.8 * 1.08; r1 = max(0.004, R * (1 - min(z1, H) / H) ** 0.8 * 0.6)
            segs = 6
            cb = mix((0.34, 0.23, 0.13), (0.48, 0.35, 0.19), L / layers)
            ct = mix((0.50, 0.38, 0.21), (0.58, 0.54, 0.28), L / layers)
            bot = []; topr = []
            for k in range(segs):
                a = rot0 + L * 0.5 + 2 * math.pi * k / segs
                o = V((math.cos(a), math.sin(a), 0))
                spot = 0.7 if (k + L) % 3 == 0 else 1.0
                bot.append(g.mb.vert(c + o * r0 + V((0, 0, z0)) + lean * z0, {}, cn=(o + Z * 0.3).normalized(), col=mul(cb, spot)))
                topr.append(g.mb.vert(c + o * r1 + V((0, 0, z1)) + lean * z1, {}, cn=(o + Z * 0.5).normalized(), col=mul(ct, spot)))
            for k in range(segs):
                k1 = (k + 1) % segs
                g.mb.face((bot[k], bot[k1], topr[k1], topr[k]), [(0, 0), (1, 0), (1, 1), (0, 1)], 0)
        # uç: sivri yeşilimsi kın uçları (3 ince üçgen)
        tp = c + V((0, 0, H * 1.12)) + lean * H
        for k in range(3):
            a = rot0 + k * 2.1
            o = V((math.cos(a), math.sin(a), 0)) * R * 0.25
            b0 = c + V((0, 0, H * 0.8)) + lean * H * 0.8
            g.mb.face((g.mb.vert(b0 + o, {}, cn=o.normalized(), col=(0.60, 0.56, 0.28)),
                       g.mb.vert(b0 + o + V((-o.y, o.x, 0)) * 0.8, {}, cn=o.normalized(), col=(0.60, 0.56, 0.28)),
                       g.mb.vert(tp + o * 0.5, {}, cn=o.normalized(), col=(0.70, 0.70, 0.34))), [(0, 0), (1, 0), (0.5, 1)], 0)
    for i in range(10):
        a = rnd.uniform(0, 6.28); r = rnd.uniform(0.1, 0.45)
        flat_leaf(g, V((math.cos(a) * r, math.sin(a) * r, 0)), rnd.uniform(0, 6.28), rnd.uniform(0.12, 0.16), 0.022,
                  (0.74, 0.64, 0.36), (0.64, 0.54, 0.30), z=0.006, fold=0.2)
    return g.finish()


ALL = ["gc_grass_short_a", "gc_grass_short_b", "gc_grass_short_c", "gc_grass_tall_a", "gc_grass_tall_b", "gc_grass_dry_a",
       "gc_fern_a", "gc_fern_b", "gc_clover_patch", "gc_moss_mound_a", "gc_moss_mound_b",
       "gc_flowers_wild_a", "gc_flowers_wild_b", "gc_flowers_wild_c", "gc_reeds_a", "gc_reeds_b", "gc_lily_pads",
       "gc_leaf_litter_a", "gc_leaf_litter_b", "gc_twigs_a", "gc_mushrooms_a", "gc_bamboo_shoots_a"]

if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    names = ALL if (not argv or argv == ["all"]) else argv
    for n in names:
        globals()[n]()
    for n in names:
        if n in RESULTS:
            print("SUMMARY", n, "tris=%d" % RESULTS[n][0], RESULTS[n][1], flush=True)
