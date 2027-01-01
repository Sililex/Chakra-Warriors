"""Dev orman kurucuları (Ateş: Konoha ormanı + Ölüm Ormanı). Çağıranlar: tree_konoha_giant.py, tree_konoha_young.py,
tree_deathforest_giant.py, root_deathforest_arch.py, log_fallen_giant.py.

Kaynak: refs/konoha_kat/forest/_sheet.jpg + refs/cw04/flora/Forest_of_Death__*.png (anime Konoha ormanı / Ölüm Ormanı):
- Konoha dev ağacı: çok kalın gri-kahve gövde, dipte oluklu payanda kökleri; gövdeden neredeyse YATAY çıkan kalın
  "ninja dalları" (ninjalar üstünde koşar / zıplar); taç = birbirine bindiren yuvarlak yumru kütleler (üst açık, yan orta,
  alt koyu = cel ışık/gölge); kütlelerin arasından dallar görünür.
- Ölüm Ormanı: 40-50 m dev gövde, kat kat yosun, devasa payanda kökler (insan boyunun 3-4 katı), sarkan sarmaşıklar,
  karanlık koyu yeşil taç, yerde kemer yapan dev kökler ve devrik dev gövdeler.

Yapı kuralı (onaylı ağaç hattı _trees.py / flora_agac.py ile aynı): tek mesh (+ _lod1), kemikli; yaprak = iç dolgusuz
kabuk kartları (_flora_kit.clump), kart normali kütle elipsoidi; komşu kütle içinde kalan kart üretilmez. Her dal gövdeden
çıkar, ucu bir kütlenin içinde biter. Çarpışma: gövde, ninja dallarının yürünür kısmı, kemer kökler ve devrik gövde
şekli izleyen silindir parçaları (-colonly); yaprak ve ince dalda fizik yok. Hareket: kütleler hafif, sarmaşıklar
zincir kemikle sallanır; dal kemikleri neredeyse sabit (üstünde durulur). Aksiyon <ad>_loop, 3 sn @ 60 FPS."""
import math, random, os
import bpy
from mathutils import Vector, noise
import asset_kit as K
import _prop_anim as A
import _nature as N
import _flora_kit as F

V = Vector
LOOP = 180


def _frame(d):
    d = V(d).normalized()
    up = V((0, 0, 1)) if abs(d.z) < 0.95 else V((1, 0, 0))
    a = d.cross(up).normalized(); b = d.cross(a).normalized()
    return a, b


def catmull(ctrl, per):
    P = [V(p) for p in ctrl]
    P = [P[0] + (P[0] - P[1])] + P + [P[-1] + (P[-1] - P[-2])]
    out = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        for k in range(per):
            t = k / per
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
    out.append(V(ctrl[-1]))
    return out


def tube(mb, pts, rfn, mat, segs, u_rep=1.0, v_len=1.0, wfn=None, colfn=None, cap_end=True):
    """boru; rfn(i, t, o) -> yarıçap (o = dünya dış yönü: oluk / payanda sırtı yöne göre)."""
    rings = []; L = 0.0; prev_a = None
    pts = [V(p) for p in pts]
    for i, p in enumerate(pts):
        d = pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]
        a, b = _frame(d)
        if prev_a is not None and a.dot(prev_a) < 0:
            a, b = -a, -b
        prev_a = a
        if i:
            L += (p - pts[i - 1]).length
        t = i / (len(pts) - 1)
        wd = wfn(i, t, p) if wfn else None
        ring = []
        for k in range(segs):
            ang = 2 * math.pi * k / segs
            o = a * math.cos(ang) + b * math.sin(ang)
            q = p + o * rfn(i, t, o)
            ring.append(mb.vert(q, wd, col=colfn(q, o, t) if colfn else None))
        rings.append((ring, L))
    for i in range(len(rings) - 1):
        r0, l0 = rings[i]; r1, l1 = rings[i + 1]
        for k in range(segs):
            k1 = (k + 1) % segs
            u0 = k / segs * u_rep; u1 = (k + 1) / segs * u_rep
            mb.face((r0[k], r0[k1], r1[k1], r1[k]), [(u0, l0 / v_len), (u1, l0 / v_len), (u1, l1 / v_len), (u0, l1 / v_len)], mat)
    if cap_end:
        r, l = rings[-1]; p = pts[-1]
        c = mb.vert(p, wfn(len(pts) - 1, 1.0, p) if wfn else None, col=colfn(p, V((0, 0, 1)), 1.0) if colfn else None)
        for k in range(segs):
            mb.face((r[k], r[(k + 1) % segs], c), [(0, 0), (0.1, 0), (0.05, 0.1)], mat)
    return L


def moss_pad(mb, c, n, r, h, mat, wd, rnd, col, segs=11):
    """yosun yastığı: yüzeye oturan alçak yumru (kenarı yüzeyin içine gömülü)."""
    n = V(n).normalized(); a, b = _frame(n)
    c = V(c)
    top = mb.vert(c + n * h, wd, cn=n, col=col)
    r1 = []; r2 = []
    dk = tuple(x * 0.9 for x in col)
    for k in range(segs):
        ang = 2 * math.pi * k / segs
        o = a * math.cos(ang) + b * math.sin(ang)
        j = rnd.uniform(0.8, 1.2)
        r1.append(mb.vert(c + o * r * 0.55 * j + n * h * 0.78, wd, cn=(o * 0.45 + n).normalized(), col=col))
        r2.append(mb.vert(c + o * r * j * rnd.uniform(0.9, 1.2) - n * h * 0.35, wd, cn=(o + n * 0.4).normalized(), col=dk))
    for k in range(segs):
        k1 = (k + 1) % segs
        mb.face((top, r1[k], r1[k1]), [(0.5, 0.5), (0, 0), (1, 0)], mat)
        mb.face((r1[k], r2[k], r2[k1], r1[k1]), [(0, 0), (0, 1), (1, 1), (1, 0)], mat)


def moss_mantle(mb, pts, radf, mat, wdf, seed, theta=(0.5, 1.25), across=8, lift=0.07, col=(1, 1, 1), i0=0, i1=None):
    """yosun örtüsü: borunun üst sırtını saran, kenarı dalgalı (gürültüyle genişleyip daralan) ince kabuk; kenarlar kabuğa
    gömülür. radf(i) -> o halkadaki boru yarıçapı; wdf(i) -> ağırlık."""
    pts = [V(p) for p in pts]
    i1 = len(pts) if i1 is None else i1
    rows = []
    for i in range(i0, i1):
        d = pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]
        d.normalize()
        if abs(d.z) > 0.88:
            rows.append(None); continue
        side = d.cross(V((0, 0, 1))).normalized(); up = side.cross(d).normalized()
        if up.z < 0:
            up = -up
        th = theta[0] + (theta[1] - theta[0]) * (noise.noise(V((i * 0.45, seed * 1.3, 0))) * 0.5 + 0.5)
        th2 = theta[0] + (theta[1] - theta[0]) * (noise.noise(V((i * 0.45, seed * 1.3 + 7, 0))) * 0.5 + 0.5)
        r = radf(i)
        row = []
        for k in range(across + 1):
            u = k / across
            a = -th + (th + th2) * u
            edge = min(u, 1 - u)
            lf = lift * min(1.0, edge * 4) + (-0.04 if edge < 0.01 else 0)
            bump = 1 + 0.25 * noise.noise(V((i * 0.9, k * 0.7, seed)))
            o = up * math.cos(a) + side * math.sin(a)
            q = pts[i] + o * (r + lf * bump)
            tone = 0.88 + 0.12 * math.cos(a)
            row.append(mb.vert(q, wdf(i), cn=o, col=tuple(x * tone for x in col)))
        rows.append(row)
    for j in range(len(rows) - 1):
        r0 = rows[j]; r1 = rows[j + 1]
        if r0 is None or r1 is None:
            continue
        for k in range(across):
            mb.face((r0[k], r0[k + 1], r1[k + 1], r1[k]), [(0, 0), (1, 0), (1, 1), (0, 1)], mat)


class G:
    """LOD0 + LOD1 birlikte (aynı kemik ağırlıkları)."""
    def __init__(self):
        self.m0 = N.MB(); self.m1 = N.MB()

    def tube(self, pts, rfn, mat, segs0, segs1, wfn=None, colfn=None, u_rep=1.0, v_len=1.0, lod1=True, step1=2, cap=True):
        tube(self.m0, pts, rfn, mat, segs0, u_rep, v_len, wfn, colfn, cap)
        if lod1:
            idx = list(range(0, len(pts), step1))
            if idx[-1] != len(pts) - 1:
                idx.append(len(pts) - 1)
            n = len(pts)
            tube(self.m1, [pts[i] for i in idx], lambda i, t, o: rfn(idx[i], idx[i] / (n - 1), o), mat, segs1, u_rep, v_len,
                 (lambda i, t, p: wfn(idx[i], idx[i] / (n - 1), p)) if wfn else None, colfn, cap)

    def clump(self, c, r, n, size, mat, wd, rnd, n1, **kw):
        F.clump(self.m0, c, r, n, size, mat, wd, rnd, **kw)
        k1 = dict(kw); k1["shells"] = ((1.0, 0.8), (0.66, 0.2))
        F.clump(self.m1, c, r, n1, size * 1.8, mat, wd, random.Random(rnd.random()), **k1)


def chain_w(names, t):
    """zincir kemik ağırlığı: t (0 üst .. 1 alt) boyunca komşu iki kemik arasında doğrusal."""
    n = len(names)
    u = min(max(t * n - 0.5, 0.0), n - 1.0)
    k0 = int(math.floor(u)); k1 = min(k0 + 1, n - 1); f = u - k0
    out = {names[k0]: 1 - f}
    if f > 1e-3:
        out[names[k1]] = out.get(names[k1], 0) + f
    return out


def bark_colfn(moss, moss_amt, base_dark=0.55, ground_z=1.2, moss_hi=None, streak=0.0):
    """gövde köşe rengi: dipte koyu, kuzey (+Y) + üst yüz yosunlu; streak: anime gövdesindeki dikey açık-koyu şeritler."""
    def f(q, o, t):
        k = 1.0 if q.z > ground_z else base_dark + (1 - base_dark) * max(0.0, q.z) / ground_z
        if streak:
            k *= 1 - streak * (0.5 + 0.5 * math.sin(math.atan2(o.y, o.x) * 7 + noise.noise(q * 0.15) * 3))
        c = (k, k, k)
        m = max(0.0, o.y * 0.5 + o.z * 0.9) * moss_amt
        if moss_hi is not None:      # dikey yosun şeritleri (gövdenin her yanında, yukarı doğru seyrelir)
            az = math.atan2(o.y, o.x)
            st = noise.noise(V((math.cos(az) * 2.2, math.sin(az) * 2.2, q.z * 0.07)))
            m += moss_amt * max(0.0, st * 1.6 + 0.35) * max(0.15, 1 - max(0.0, q.z) / moss_hi)
        m *= 0.55 + 0.45 * (noise.noise(q * 0.6) + 1) / 2
        m = min(1.0, m)
        return tuple(c[i] * (1 - m) + moss[i] * m for i in range(3))
    return f


# =====================================================================================================================
class Tree:
    """Dev ağaç. sp anahtarları: seed, tr, trunk (eksen kontrol noktaları), flare, ridges (n, amp, phase), roots,
    branches, crown, leaf, ltint, bark, btint, moss, moss_amt, card, dens, flat, vines, wraps, pads."""

    def __init__(self, name, sp):
        self.name = name; self.sp = sp
        self.rnd = random.Random(sp["seed"])
        K.reset()
        self.root = K.root(name)
        self.m_bark = F.tex_vc_mat("M_bark_" + sp.get("key", "giant"), sp.get("bark", "bark_broadleaf"), sp.get("btint", (1, 1, 1)))
        self.m_leaf = F.leaf_mat("M_leaf_" + sp.get("key", "giant"), sp.get("leaf", "leaf_broadleaf"), sp.get("ltint", (1, 1, 1)))
        self.m_moss = F.vc_only_mat("M_moss_" + sp.get("key", "giant"), sp.get("moss_rgb", (0.45, 0.60, 0.27)))
        self.g = G()
        self.rig = A.Rig(self.root, name)
        self.cols = []
        self.lumps = []          # (merkez, yarıçaplar, kemik, ton)
        self.walk = []           # (nokta, yukarı) - dal üstü yakın çekim için
        self.moss = sp.get("moss", (0.40, 0.55, 0.25))
        self.colf = bark_colfn(self.moss, sp.get("moss_amt", 0.25), moss_hi=sp.get("moss_hi"), streak=sp.get("streak", 0.12))
        self.v_len = 4.0
        self.bones_kind = {}

    # ---------------------------------------------------------------- gövde
    def trunk(self):
        sp = self.sp; tr = sp["tr"]
        self.tpts = catmull(sp["trunk"], 4)
        ztop = self.tpts[-1].z
        self.ztop = ztop
        flare = sp.get("flare", 1.8)
        nr, amp, ph = sp.get("ridges", (6, 0.10, 0.0))
        self.ridge = (nr, ph)
        taper = sp.get("taper", 0.5)

        def rad_z(z):
            base = tr * (1 - taper * max(0.0, min(1.0, z / ztop)) ** 1.1)
            return base + tr * (flare - 1) * math.exp(-max(z, 0.0) / (tr * 1.4))
        self.rad_z = rad_z

        def rfn(i, t, o):
            p = self.tpts[i]
            az = math.atan2(o.y, o.x)
            dz = math.exp(-max(p.z, 0.0) / (tr * 2.2))
            ridge = 1 + amp * (0.35 + 1.6 * dz) * max(-0.6, math.cos(nr * az + ph + p.z * 0.04))
            return rad_z(p.z) * ridge * (1 + 0.05 * noise.noise(V((az * 2, p.z * 0.3, 0))))

        def r_at(z, o):
            az = math.atan2(o.y, o.x)
            dz = math.exp(-max(z, 0.0) / (tr * 2.2))
            return rad_z(z) * (1 + amp * (0.35 + 1.6 * dz) * max(-0.6, math.cos(nr * az + ph + z * 0.04)))
        self.r_at = r_at
        rig = self.rig
        rig.bone("root", (0, 0, -1.0), (0, 0, 1.0))
        rig.bone("trunk", (0, 0, 1.0), tuple(self.tpts[-1]), "root")
        self.bones_kind["trunk"] = "trunk"

        def wfn(i, t, p):
            a = max(0.0, min(1.0, (p.z - 1.0) / (ztop - 1.0))) ** 1.5
            return {"trunk": a, "root": 1 - a}
        circ = 2 * math.pi * tr
        u_rep = max(2, round(circ / sp.get("tile", 2.5)))
        self.v_len = circ / u_rep
        self.g.tube(self.tpts, rfn, 0, sp.get("tsegs", 20), 10, wfn, self.colf, u_rep, self.v_len, step1=2, cap=True)
        # çarpışma: eksen boyunca parçalar
        tp = self.tpts
        for k in range(0, len(tp) - 1, 3):
            k2 = min(k + 3, len(tp) - 1)
            r = min(rad_z(tp[k].z), rad_z(tp[k2].z)) * 0.97 if tp[k].z > 0.5 else rad_z(1.0) * 0.95
            self.cols.append(("trunk%d" % k, tp[k] if k else tp[0] + V((0, 0, 0.8)), tp[k2], r))
            if tp[k2].z > sp.get("col_top", ztop * 0.8):
                break

    def trunk_at(self, z):
        tp = self.tpts
        for a, b in zip(tp[:-1], tp[1:]):
            if a.z <= z <= b.z:
                return a.lerp(b, (z - a.z) / max(1e-6, b.z - a.z))
        return tp[-1].copy()

    # ---------------------------------------------------------------- kökler
    def roots(self):
        sp = self.sp; tr = sp["tr"]; rnd = self.rnd
        nr, ph = self.ridge
        for k, (D, hb, thick) in enumerate(sp["roots"]):
            az = (2 * math.pi * k - ph) / nr + rnd.uniform(-0.08, 0.08)
            d = V((math.cos(az), math.sin(az), 0)); side = V((-d.y, d.x, 0))
            p0 = d * tr * 0.45 + V((0, 0, hb))
            p1 = d * (tr * 0.9 + D * 0.25) + V((0, 0, hb * 0.55))
            p2 = d * (tr + D * 0.7) + V((0, 0, hb * 0.12)) + side * rnd.uniform(-0.6, 0.6)
            p3 = d * (tr + D) + side * rnd.uniform(-1.0, 1.0) + V((0, 0, -0.6))
            pts = catmull([p0, p1, p2, p3], 3)
            n = len(pts)

            def rfn(i, t, o, hb=hb, side=side, thick=thick):
                r = hb * 0.55 * (1 - t) ** 1.2 + 0.2
                s = abs(o.dot(side))       # yana doğru ince (payanda levhası)
                return r * (1 - (1 - thick) * s ** 1.3)
            self.g.tube(pts, rfn, 0, 10, 6, lambda i, t, p: {"root": 1.0}, self.colf, 1, self.v_len, cap=True)
            if sp.get("root_col"):
                self.cols.append(("root%d" % k, pts[2], pts[-3], hb * 0.62 * 0.45 * thick * 1.6 + 0.2))
            tops = []
            for j in (3, 5):
                t_ = j / (n - 1)
                tops.append(pts[j] + V((0, 0, (hb * 0.55 * (1 - t_) ** 1.2 + 0.2) * 0.9)))
            self.root_tops = getattr(self, "root_tops", []) + [tuple(tops)]
        for k in range(sp.get("surf_roots", 0)):      # yüzeyde kıvrılan ince kökler
            az = rnd.uniform(0, 6.28); d = V((math.cos(az), math.sin(az), 0)); side = V((-d.y, d.x, 0))
            L = rnd.uniform(tr * 2.5, tr * 4.5)
            pts = [d * tr * 0.8 + V((0, 0, 0.5))]
            for j in range(1, 6):
                t = j / 5
                pts.append(d * (tr + L * t) + side * math.sin(t * 3 + k) * 0.8 + V((0, 0, 0.35 * (1 - t) - 0.75 * t ** 1.5)))
            self.g.tube(pts, lambda i, t, o: 0.42 * (1 - 0.8 * t) + 0.06, 0, 7, 4, lambda i, t, p: {"root": 1.0}, self.colf, 1,
                        self.v_len, lod1=k < 2)

    # ---------------------------------------------------------------- ninja dalları
    def branch(self, bi, b):
        """b: z, az, L, r, rise, droop, wig, tip (R), side ([(t, daz, up, R)]), walk (yürünür oran)."""
        rnd = self.rnd
        s = self.trunk_at(b["z"])
        az = b["az"]
        d = V((math.cos(az), math.sin(az), 0)); side = V((-d.y, d.x, 0))
        L = b["L"]; r0 = b["r"]
        pts = []
        for j in range(10):
            t = j / 9
            p = s + d * (L * t) + side * (b.get("wig", 0.06) * L * math.sin(math.pi * t * 1.5))
            p.z += -b.get("droop", 0.04) * L * math.sin(math.pi * t) + b.get("rise", 0.12) * L * t ** 2.6
            pts.append(p)
        bn = "b%d" % bi
        self.rig.bone(bn, tuple(s), tuple(pts[-1]), "trunk")
        self.bones_kind[bn] = "branch"

        def rfn(i, t, o):
            r = r0 * (1 - 0.62 * t) * (1 + 0.55 * max(0.0, 1 - t / 0.16))
            return r * (1 + 0.04 * noise.noise(o * 2 + V((i, bi, 0))))
        wfn = lambda i, t, p: {bn: t ** 1.5, "trunk": 1 - t ** 1.5}
        self.g.tube(pts, rfn, 0, b.get("segs", 12), 6, wfn, self.colf, 2, self.v_len)
        # yürünür kısım çarpışması (gövde yüzeyinden walk oranına)
        wk = b.get("walk", 0.72)
        last = max(2, int(round(wk * 9)))
        k = 1
        while k < last:
            k2 = min(k + 2, last)
            rr = r0 * (1 - 0.62 * (k2 / 9)) * 0.96
            self.cols.append(("%s_%d" % (bn, k), pts[k], pts[k2], rr))
            k = k2
        self.walk.append((pts[3] + V((0, 0, rfn(3, 3 / 9, V((0, 0, 1))))), pts[-1], d))
        self.bpts = getattr(self, "bpts", []) + [(bn, pts, rfn)]
        # uç kütlesi
        tip = pts[-1]
        R = b["tip"]
        self.mass(tip + V((0, 0, R * 0.25)) + d * R * 0.2, R, pts[-3], bn, b.get("lumps", 3))
        # yan dallar -> yan kütleler
        for si, (t, daz, up, R2) in enumerate(b.get("side", [])):
            j = int(round(t * 9))
            q0 = pts[j]
            a2 = az + daz
            d2 = V((math.cos(a2), math.sin(a2), 0))
            Ls = R2 * 1.4
            q1 = q0 + d2 * Ls + V((0, 0, up))
            sp_ = N.curve(q0, q1, bend=(0, 0, -0.1 * Ls), n=5)
            rr0 = r0 * (1 - 0.62 * t) * 0.55
            sb = "%s_s%d" % (bn, si)
            self.rig.bone(sb, tuple(q0), tuple(q1), bn)
            self.g.tube(sp_, lambda i, tt, o, rr0=rr0: rr0 * (1 - 0.7 * tt) + 0.04, 0, 7, 4,
                        lambda i, tt, p, sb=sb: {sb: tt, bn: 1 - tt}, self.colf, 1, self.v_len)
            self.mass(q1 + V((0, 0, R2 * 0.3)), R2, q0.lerp(q1, 0.5), sb, b.get("lumps", 3) - 1, parent_is_bone=True)
        return pts

    # ---------------------------------------------------------------- taç kolları
    def leader(self, li, l):
        """l: z (gövdeden çıkış), to (uç), r, R (kütle), lumps."""
        s = self.trunk_at(l["z"])
        e = V(l["to"])
        bn = "l%d" % li
        self.rig.bone(bn, tuple(s), tuple(e), "trunk")
        self.bones_kind[bn] = "leader"
        pts = N.curve(s, e, bend=V(l.get("bend", (0, 0, -0.08 * (e - s).length))), n=8)
        r0 = l["r"]
        self.g.tube(pts, lambda i, t, o: r0 * (1 - 0.65 * t) * (1 + 0.4 * max(0.0, 1 - t / 0.2)), 0, 10, 5,
                    lambda i, t, p: {bn: t ** 1.3, "trunk": 1 - t ** 1.3}, self.colf, 2, self.v_len)
        if l.get("walk"):
            self.cols.append(("%s_w" % bn, pts[1], pts[4], r0 * 0.75))
        self.mass(e + V((0, 0, l["R"] * 0.15)), l["R"], pts[-3], bn, l.get("lumps", 3))

    # ---------------------------------------------------------------- yaprak kütlesi
    def mass(self, c, R, head, parent, nl=3, parent_is_bone=True):
        rnd = self.rnd; flat = self.sp.get("flat", 0.72)
        mb = "m%d" % len(self.bones_kind)
        self.rig.bone(mb, tuple(head), tuple(c), parent)
        self.bones_kind[mb] = "mass"
        self.lumps.append((V(c), (R, R, R * flat), mb))
        a0 = rnd.uniform(0, 6.28)
        for j in range(nl):
            a = a0 + 2 * math.pi * j / max(1, nl) + rnd.uniform(-0.45, 0.45)
            rr = R * rnd.uniform(0.52, 0.7)
            off = V((math.cos(a), math.sin(a), 0)) * R * rnd.uniform(0.6, 0.85) + V((0, 0, R * flat * rnd.uniform(-0.05, 0.45)))
            self.lumps.append((V(c) + off, (rr, rr, rr * flat), mb))
        # kütle içi çatallar (boşluklardan görünen dallar)
        for j in range(2):
            e2 = V(c) + V((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-0.2, 0.4))) * R * 0.6
            q0 = V(head).lerp(V(c), 0.6)
            self.g.tube([q0, q0.lerp(e2, 0.5), e2], lambda i, t, o: R * 0.05 * (1 - 0.7 * t) + 0.03, 0, 5, 3,
                        lambda i, t, p, mb=mb: {mb: 1.0}, self.colf, 1, self.v_len, lod1=False)

    def leaves(self):
        sp = self.sp
        ells = [(c, r) for (c, r, _) in self.lumps]
        card_max = sp.get("card", 1.6); dens = sp.get("dens", 1.0)
        tint = sp.get("ltone", (1.0, 1.0, 1.0))
        zs = [c.z for c, _, _ in self.lumps]
        zlo, zhi = min(zs), max(zs)
        for li, (c, r, mb) in enumerate(self.lumps):
            ravg = (r[0] + r[2]) / 2
            s = max(0.9, min(card_max, ravg * sp.get("card_f", 0.5)))
            n = int(dens * 55 * ravg * ravg / (s * s))
            h = (c.z - zlo) / max(1.0, zhi - zlo)
            dk = sp.get("dark_lo", 0.82) + (1 - sp.get("dark_lo", 0.82)) * h      # alçak kütleler gölgede
            self.g.clump(c, r, n, s, 1, {mb: 1.0}, self.rnd, max(10, int(n * 0.13)), dark=dk, tint=tint,
                         tones=sp.get("tones", (1.0, 0.74, 0.52)), inner=(0.66, 0.5), up_tilt=0.12, flat_bottom=0.97,
                         exclude=[e for k, e in enumerate(ells) if k != li])

    # ---------------------------------------------------------------- sarmaşık / yosun
    def vines(self, anchors, rnd=None):
        """anchors: [(nokta, ebeveyn kemik, uzunluk)] - sarkan sarmaşık, 3 kemikli zincir, yaprak kartlı."""
        rnd = rnd or self.rnd
        base = getattr(self, "_vn", 0); self._vn = base + len(anchors)
        for vi, (p, pb, Lv) in enumerate(anchors, start=base):
            p = V(p)
            names = []
            for k in range(3):
                nm = "v%d_%d" % (vi, k)
                self.rig.bone(nm, tuple(p - V((0, 0, Lv * k / 3))), tuple(p - V((0, 0, Lv * (k + 1) / 3))), names[-1] if names else pb)
                names.append(nm)
                self.bones_kind[nm] = "vine%d" % k
            n = max(6, int(Lv / 1.2))
            sw = V((rnd.uniform(-1, 1), rnd.uniform(-1, 1), 0)) * 0.4
            pts = [p + V((0, 0, -Lv * j / n)) + sw * math.sin(math.pi * j / n) + V((0.15 * math.sin(j * 1.3 + vi), 0.12 * math.cos(j * 0.9 + vi), 0)) * min(1.0, Lv / 9)
                   for j in range(n + 1)]
            rv = rnd.uniform(0.06, 0.12)
            wfn = lambda i, t, q, names=names: chain_w(names, t)
            self.g.tube(pts, lambda i, t, o, rv=rv: rv * (1 - 0.4 * t) + 0.02, 0, 4, 3, wfn, lambda q, o, t: (0.55, 0.62, 0.42), 1, 2.0,
                        lod1=vi % 2 == 0, step1=3)
            # sarmaşık yaprakları
            nl = int(Lv / 0.7)
            for j in range(nl):
                t = (j + 0.5) / nl
                q = pts[0].lerp(pts[-1], t) + V((rnd.uniform(-0.25, 0.25), rnd.uniform(-0.25, 0.25), 0))
                d = V((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-0.3, 0.3))).normalized()
                ax, ay = _frame(d)
                sz = rnd.uniform(0.5, 0.8) * (1.0 if t < 0.85 else 0.7)
                wd = chain_w(names, t)
                tone = 0.75 - 0.2 * t
                col = tuple(min(1.0, tone * x) for x in self.sp.get("ltone", (1, 1, 1)))
                qs = [q - ax * sz / 2 - ay * sz / 2, q + ax * sz / 2 - ay * sz / 2, q + ax * sz / 2 + ay * sz / 2, q - ax * sz / 2 + ay * sz / 2]
                ids = [self.g.m0.vert(x, wd, cn=d, col=col) for x in qs]
                self.g.m0.face(ids, [(0, 0), (1, 0), (1, 1), (0, 1)], 1)

    def drape(self, p0, p1, sag, pb, r=0.1):
        """iki dal arası sarkık sarmaşık (dala bağlı, kemik zinciri yok)."""
        p0 = V(p0); p1 = V(p1)
        pts = [p0.lerp(p1, j / 8) + V((0, 0, -sag * math.sin(math.pi * j / 8))) for j in range(9)]
        self.g.tube(pts, lambda i, t, o: r, 0, 4, 3, lambda i, t, q: {pb: 1.0}, lambda q, o, t: (0.55, 0.62, 0.42), 1, 2.0, cap=False)

    def wrap(self, k, z0, z1, turns, r_off, rr):
        """gövdeye sarılan kalın sarmaşık (boğucu incir gibi)."""
        pts = []
        n = 24
        a0 = k * 2.1
        for j in range(n + 1):
            t = j / n
            z = z0 + (z1 - z0) * t
            c = self.trunk_at(z)
            a = a0 + turns * 2 * math.pi * t
            rr_ = self.rad_z(z) * (1 + self.sp["ridges"][1] * 0.3) + r_off
            pts.append(c + V((math.cos(a), math.sin(a), 0)) * rr_)
        self.g.tube(pts, lambda i, t, o: rr * (1 - 0.5 * t) + 0.04, 0, 6, 4,
                    lambda i, t, p: {"trunk": max(0.0, min(1.0, (p.z - 1) / (self.ztop - 1))) ** 1.5, "root": 1 - max(0.0, min(1.0, (p.z - 1) / (self.ztop - 1))) ** 1.5},
                    lambda q, o, t: tuple(x * 0.9 for x in self.moss), 1, 2.0, step1=3)

    def pads(self, n_trunk=10, n_branch=3, z_max=None, n_root=0):
        """yosun yastıkları: gövde dibi / payanda üstü / dal üstü."""
        rnd = self.rnd
        mc = self.sp.get("moss_rgb_vc", (1.0, 1.0, 1.0))
        z_max = z_max or self.ztop * 0.5
        nr, ph = self.ridge
        for k in range(0):          # gövde yanına yastık: raf mantarı gibi duruyor -> yok (yosun köşe renginde)
            z = rnd.uniform(0.6, z_max)
            az = rnd.uniform(-0.3, 3.4)        # kuzey (+Y) ağırlıklı
            o = V((math.cos(az), math.sin(az), 0))
            c = self.trunk_at(z) + o * self.r_at(z, o) * 0.97
            moss_pad(self.g.m0, c, o + V((0, 0, 0.5)), rnd.uniform(0.7, 1.4), rnd.uniform(0.3, 0.5), 2,
                     {"trunk": 0.2, "root": 0.8} if z < 5 else {"trunk": 1.0}, rnd, tuple(x * rnd.uniform(0.85, 1.05) for x in mc))
        for (a, b) in getattr(self, "root_tops", []):
            for j in range(n_root):
                c = a.lerp(b, rnd.uniform(0.1, 0.9))
                moss_pad(self.g.m0, c, V((0, 0, 1)), rnd.uniform(0.7, 1.3), rnd.uniform(0.25, 0.4), 2, {"root": 1.0}, rnd, mc)
        for (bn, pts, rfn) in (getattr(self, "bpts", []) if n_branch else []):     # dal sırtında yosun örtüsü
            moss_mantle(self.g.m0, pts, lambda i, rfn=rfn: rfn(i, i / 9, V((0, 0, 1))) * 0.97, 2,
                        lambda i, bn=bn: {bn: (i / 9) ** 1.5, "trunk": 1 - (i / 9) ** 1.5}, hash(bn) % 97, theta=(0.35, 1.0), i0=1, i1=8,
                        col=mc)
        for bi, (p, tip, d) in enumerate([]):
            for j in range(n_branch):
                c = p.lerp(tip, rnd.uniform(-0.1, 0.45)) - V((0, 0, 0.2))
                moss_pad(self.g.m0, c, V((0, 0, 1)), rnd.uniform(0.6, 1.0), 0.32, 2, {"b%d" % bi: 1.0} if self.rig.eb.get("b%d" % bi) else {"trunk": 1.0}, rnd, mc)

    # ---------------------------------------------------------------- bitiş
    def finish(self, amp=None, closeups=True):
        sp = self.sp; name = self.name
        self.leaves()
        rig = self.rig
        rig.done()
        mats = [self.m_bark, self.m_leaf, self.m_moss]
        o0 = self.g.m0.build(self.root, name + "_mesh", mats)
        o1 = self.g.m1.build(self.root, name + "_lod1", mats)
        rig._attach(o0); rig._attach(o1)
        o1.hide_render = True
        for (cn, p0, p1, r) in self.cols:
            F.col_cyl(self.root, name + "_" + cn, p0, p1, r, segs=10)
        amp = amp or {}
        A_ = {"trunk": 0.08, "branch": 0.10, "leader": 0.25, "mass": 0.9, "vine0": 2.2, "vine1": 3.0, "vine2": 4.0}
        A_.update(amp)
        names = [b.name for b in rig.obj.pose.bones if b.name != "root"]
        rnd2 = random.Random(sp["seed"] + 7)
        ph = {b: rnd2.uniform(0, 6.28) for b in names}

        def pose(f, p):
            return {b: N.wind_rot(p, A_.get(self.bones_kind.get(b, "mass"), 0.9), ph[b], 1, 2, 0.3) for b in names}
        rig.animate(LOOP, pose)
        t0 = self.g.m0.tris(); t1 = self.g.m1.tris()
        print("TRIS", name, t0, "lod1", t1, flush=True)
        A.finish_anim(self.root, name, rig, LOOP, check_frames=[0, 45, 90, 135] if os.environ.get("ASSET_NOVIDEO") != "1" else None)
        meshes, anims = F.glb_info(os.path.join(K.OUT_GLB, name + ".glb"))
        print("RESULT %s tris=%d lod1=%d cols=%d anims=%s" % (name, t0, t1, len(self.cols), anims), flush=True)
        if closeups:
            fm = K.mat("_figure", (0.85, 0.35, 0.2))
            if self.walk:   # dalda duran ninja boyu figür + dal boyunca bakış
                p, tip, d = self.walk[0]
                bpy.ops.mesh.primitive_cylinder_add(radius=0.22, depth=1.3, location=tuple(p + V((0, 0, 0.65))))
                bpy.context.object.data.materials.append(fm)
                bpy.ops.mesh.primitive_uv_sphere_add(radius=0.17, location=tuple(p + V((0, 0, 1.5))))
                bpy.context.object.data.materials.append(fm)
                side = V((-d.y, d.x, 0))
                N.closeup(name, p + V((0, 0, 1.0)) + d * 1.5, side * 9 + d * 1.0 + V((0, 0, 3.0)), "branch", lens=26)
            N.closeup(name, (0, 0, 3.0), (sp["tr"] * 6, -sp["tr"] * 7, 0.2), "base", lens=24)
            N.closeup(name, (0, 0, self.ztop * 0.6), (sp["tr"] * 4, -sp["tr"] * 5, -self.ztop * 0.6 + 1.7), "under", lens=18)
        return t0, t1


# =====================================================================================================================
def static_finish(root, name, g, mats, cols, rig=None, amp=None, kinds=None, closeups=()):
    """yapraksız parçalar (kök kemeri, devrik gövde): mesh + çarpışma + (sarmaşık varsa) döngü."""
    if rig is not None:
        rig.done()
    o0 = g.m0.build(root, name + "_mesh", mats)
    o1 = g.m1.build(root, name + "_lod1", mats)
    o1.hide_render = True
    for (cn, p0, p1, r) in cols:
        F.col_cyl(root, name + "_" + cn, p0, p1, r, segs=10)
    t0 = g.m0.tris(); t1 = g.m1.tris()
    print("TRIS", name, t0, "lod1", t1, flush=True)
    if rig is not None:
        rig._attach(o0); rig._attach(o1)
        A_ = {"vine0": 2.2, "vine1": 3.0, "vine2": 4.0}
        names = [b.name for b in rig.obj.pose.bones if b.name != "root"]
        rnd2 = random.Random(len(name))
        ph = {b: rnd2.uniform(0, 6.28) for b in names}
        rig.animate(LOOP, lambda f, p: {b: N.wind_rot(p, A_.get(kinds.get(b, "vine1"), 2.0), ph[b], 1, 2, 0.3) for b in names})
        A.finish_anim(root, name, rig, LOOP, check_frames=[0, 45, 90, 135] if os.environ.get("ASSET_NOVIDEO") != "1" else None)
    else:
        K.finish(root, name)
    meshes, anims = F.glb_info(os.path.join(K.OUT_GLB, name + ".glb"))
    print("RESULT %s tris=%d lod1=%d cols=%d anims=%s" % (name, t0, t1, len(cols), anims), flush=True)
    for (aim, off, tag, lens) in closeups:
        N.closeup(name, aim, off, tag, lens=lens)
    return t0, t1
