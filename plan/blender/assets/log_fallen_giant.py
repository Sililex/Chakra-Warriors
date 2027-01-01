"""Devrik dev gövde (Ölüm Ormanı / Konoha ormanı zemini; 01_HARITA §4 Ateş/1-2; kaynak refs/cw04/flora/Forest_of_Death__*.png).
20 m yatık gövde, toprağa 0,45 m gömülü; dip ucunda topraktan sökülmüş kök tablası (ışınsal kökler + toprak yumağı),
tepe ucunda dişli kırık ağız ve içi oyuk; üstte kırık dal kütükleri; üst ve kuzey yüz yosunlu (köşe rengi + yastıklar).
Üstünde yürünür / koşulur (gövde boyunca şekli izleyen çarpışma + kök tablası). Yapraksız ve sabit. Kurucu: _giant.py.
Kullanım: blender -b --python log_fallen_giant.py"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from mathutils import Vector as V, noise
import asset_kit as K
import _nature as N
import _flora_kit as F
import _giant as Gt


def hollow_end(mb, c, d, r, mat, rnd, segs=14):
    """kırık ağız: dişli dış kenar (açık odun rengi) -> içe kıvrılan kenar -> derinde koyu oyuk."""
    d = V(d).normalized(); a, b = Gt._frame(d)
    wood = (0.62, 0.48, 0.32); dark = (0.16, 0.11, 0.08)
    outer = []; inner = []
    for k in range(segs):
        ang = 2 * math.pi * k / segs
        o = a * math.cos(ang) + b * math.sin(ang)
        outer.append(mb.vert(c + o * r * 0.97 + d * rnd.uniform(0.0, 1.3) * r * (0.5 + 0.5 * (k % 2)), None, col=wood))
        inner.append(mb.vert(c + o * r * 0.62 - d * 0.3, None, col=tuple(x * 0.7 for x in wood)))
    deep = mb.vert(c - d * 2.2, None, col=dark)
    for k in range(segs):
        k1 = (k + 1) % segs
        mb.face((outer[k], inner[k], inner[k1], outer[k1]), [(0, 0), (0, 1), (1, 1), (1, 0)], mat)
        mb.face((inner[k], deep, inner[k1]), [(0, 0), (0.5, 1), (1, 0)], mat)


def build():
    name = "log_fallen_giant"
    rnd = random.Random(4242)
    K.reset()
    root = K.root(name)
    m_bark = F.tex_vc_mat("M_bark_deathforest", "flora_bark_smooth", (0.62, 0.55, 0.46))
    m_moss = F.vc_only_mat("M_moss_deathforest", (0.24, 0.37, 0.13))
    g = Gt.G()
    colf = Gt.bark_colfn((0.40, 0.60, 0.20), 2.0, base_dark=0.6, ground_z=0.5, streak=0.15)
    L = 20.0; n = 15
    r0, r1 = 1.6, 1.1
    pts = []
    for i in range(n):
        t = i / (n - 1)
        x = -L / 2 + L * t
        r = r0 + (r1 - r0) * t
        pts.append(V((x, 0.9 * math.sin(t * 2.4), r - 0.45 + 0.25 * math.sin(t * math.pi))))
    rads = [r0 + (r1 - r0) * i / (n - 1) for i in range(n)]

    def rfn(i, t, o):
        az = math.atan2(o.z, o.y)
        return rads[i] * (1 + 0.07 * math.cos(6 * az + i * 0.5)) * (1 + 0.05 * noise.noise(V((i * 0.5, az * 1.5, 0))))
    circ = 2 * math.pi * 1.35
    g.tube(pts, rfn, 0, 16, 8, None, colf, 3, circ / 3, cap=False)
    hollow_end(g.m0, pts[-1], pts[-1] - pts[-2], r1, 0, rnd)
    hollow_end(g.m1, pts[-1], pts[-1] - pts[-2], r1, 0, rnd, segs=8)
    cols = []
    for k in range(0, n - 1, 2):
        k2 = min(k + 2, n - 1)
        cols.append(("seg%d" % k, pts[k], pts[k2], min(rads[k], rads[k2]) * 0.96))
    # kök tablası: dip ucunda topraktan sökülmüş, kabarık toprak yumağı + kenarından çıkıp yere doğru sarkan, kıvrılan,
    # çatallanan kökler (eşit dağılmış düz diken değil)
    base = pts[0]
    dback = (pts[0] - pts[1]).normalized()
    soil = (1.0, 0.80, 0.58)
    plate = [base - dback * 0.3, base + dback * 0.5, base + dback * 1.1, base + dback * 1.7, base + dback * 2.0]
    g.tube(plate, lambda i, t, o: [2.7, 3.0, 2.5, 1.5, 0.5][i] * (1 + 0.16 * noise.noise(o * 2.5 + V((i, 0, 0)))), 0, 18, 9, None,
           lambda q, o, t: tuple(x * (0.75 + 0.25 * max(0, o.z)) for x in soil), 2, 3.0, step1=1)
    cols.append(("plate", base - dback * 0.3, base + dback * 1.3, 2.6))
    ax, ay = Gt._frame(dback)
    rootc = lambda q, o, t: (0.82 + 0.1 * t, 0.66 + 0.08 * t, 0.52)      # sökülmüş kök: toprak lekeli kahve, yosunsuz
    for k in range(26):
        ang = 2 * math.pi * k / 26 * 3.7 + rnd.uniform(-0.25, 0.25)
        o = ax * math.cos(ang) + ay * math.sin(ang)
        rim = rnd.uniform(0.35, 1.0)
        s = base + dback * (1.75 - 1.0 * rim) + o * 2.6 * rim
        Lr = rnd.uniform(1.2, 3.4) * (0.6 if o.z > 0.5 else 1.0)
        e = s + o * Lr * 0.6 * rim + dback * Lr * (0.9 - 0.5 * rim) + V((0, 0, -Lr * 0.6))     # ağırlıkla sarkar
        e.z = max(e.z, -0.4)
        m1 = s.lerp(e, 0.45) + o * 0.25 + V((rnd.uniform(-0.2, 0.2), rnd.uniform(-0.2, 0.2), Lr * 0.18))
        rp = Gt.catmull([s, m1, e], 4)
        rr = rnd.uniform(0.12, 0.28)
        g.tube(rp, lambda i, t, o_, rr=rr: rr * (1 - 0.85 * t) + 0.03, 0, 6, 4, None, rootc, 1, 2.0, lod1=k % 3 == 0)
        if k % 2 == 0:      # çatal
            q0 = rp[2]; q1 = q0 + V((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1.2, 0.2))).normalized() * rnd.uniform(0.8, 1.6)
            g.tube(Gt.catmull([q0, q0.lerp(q1, 0.5) + V((0, 0, 0.2)), q1], 2), lambda i, t, o_, rr=rr: rr * 0.5 * (1 - 0.85 * t) + 0.02,
                   0, 5, 3, None, rootc, 1, 2.0, lod1=False)
    # kırık dal kütükleri
    for k, (t, ang, Ls, rs) in enumerate([(0.3, 1.3, 2.6, 0.55), (0.48, 2.2, 1.6, 0.45), (0.62, 0.6, 2.2, 0.42),
                                          (0.78, 1.7, 1.4, 0.38), (0.4, -0.5, 1.2, 0.4)]):
        i = int(round(t * (n - 1)))
        c = pts[i]
        o = V((0, math.cos(ang), math.sin(ang)))
        s = c + o * rads[i] * 0.6
        e = s + (o + V((0.35, 0, 0))).normalized() * (Ls + rads[i] * 0.4)
        sp = N.curve(s, e, bend=V((0.2, 0, 0.1)), n=4)
        g.tube(sp, lambda ii, tt, o_, rs=rs: rs * (1.25 - 0.35 * tt), 0, 9, 5, None, colf, 1, 2.0, cap=False)
        F.broken_cap(g.m0, sp[-1], sp[-1] - sp[-2], rs * 0.95, 0, None, rnd, segs=9, jag=0.6)
        F.broken_cap(g.m1, sp[-1], sp[-1] - sp[-2], rs * 0.9, 0, None, rnd, segs=5, jag=1.0)
        if k == 0:
            cols.append(("stub0", s, e, rs * 0.95))
    # yosun örtüsü (üst sırt, kuzeye kayık)
    Gt.moss_mantle(g.m0, pts, lambda i: rads[i] * 1.0, 2, lambda i: None, 5, theta=(0.5, 1.35), across=10, lift=0.09, i0=0, i1=n)
    Gt.static_finish(root, name, g, [m_bark, m_bark, m_moss], cols,
                     closeups=[((L / 2 - 1, 0.5, 1.2), (5.0, -5.5, 1.5), "end", 28), ((-L / 2, 0, 1.5), (-6.0, -6.0, 1.0), "roots", 28),
                               ((0, 0, 2.5), (3.0, -6.0, 2.2), "top", 26)])


if __name__ == "__main__":
    build()
