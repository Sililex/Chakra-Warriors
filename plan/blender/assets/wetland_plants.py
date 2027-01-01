"""Sulak alan bitki şeritleri (01_HARITA §4 Su/1 kıyı sazlığı, Ateş/3 çeltik ovası).
Var olan flora_saz / flora_kamis (1-2 m'lik tek öbekler) ile aynı değil: bunlar yerleştiricinin kıyı / tarla boyunca dizdiği
geniş şerit ve yamalar.
reed_bed_strip: 10 m x 2,4 m kıyı sazlığı. Kaynak: gerçek Phragmites + Typha kıyı şeridi; anime kıyı sahnelerinde (Nami / Kiri
kıyıları) koyu yeşil dik yaprak öbekleri, arada kahverengi su kamışı başakları ve açık bej sorgum gibi tüylü tepe salkımları.
Su tarafı (+Y) alçak, kara tarafı yüksek ve sık; uçlarda incelir. Yapraklar 1,4-2,8 m, rüzgâra hafif eğik.
rice_paddy_plants: 6 x 6 m çeltik yaması: sıralı (0,4 m x 0,3 m) dikilmiş fide öbekleri, her öbek 6-8 yaprak, 0,6-0,9 m,
dipleri suyun içinde (z 0 = su yüzü, gövde -0,15'ten başlar). Açık sarı-yeşil, uçlar daha açık.
İkisi de geçilebilir (çarpışma yok); kemik ızgarası (rüzgâr dalgası fazlı) ile sallanır: aksiyon <ad>_loop.
Kullanım: blender -b --python wetland_plants.py -- [reed rice]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from mathutils import Vector as V, noise
import asset_kit as K
import _flora_kit as F
import _nature as N
import _biome_kit as B
from flora_ortu import blade, mix


def grid_bones(P, nx, ny, x0, x1, y0, y1, h, kind):
    bones = []
    for i in range(nx):
        for j in range(ny):
            x = x0 + (x1 - x0) * (i + 0.5) / nx; y = y0 + (y1 - y0) * (j + 0.5) / ny
            nm = "g%d_%d" % (i, j)
            P.bone(nm, (x, y, 0.0), (x, y, h), "root", kind)
            bones.append((nm, x, y))
    return bones


def wfn_for(bones):
    def near(p):
        best = min(bones, key=lambda b: (b[1] - p.x) ** 2 + (b[2] - p.y) ** 2)
        return best[0]

    def make(base):
        nm = near(V(base))
        return lambda p, t, nm=nm: {nm: min(1.0, t * 1.3), "root": max(0.0, 1 - t * 1.3)}
    return make


def spike(mb, base, d, L, r, wd, col, mat, segs=5):
    """su kamışı başağı: kısa kalın silindir + uçta ince sivri."""
    base = V(base); d = V(d).normalized()
    side = d.cross(V((1, 0, 0)))
    if side.length < 0.1:
        side = d.cross(V((0, 1, 0)))
    side.normalize(); s2 = d.cross(side)
    rings = []
    for k, (t, rr) in enumerate(((0, r * 0.8), (0.1, r), (0.9, r), (1.0, r * 0.6))):
        ring = []
        for s in range(segs):
            a = 2 * math.pi * s / segs
            nn = side * math.cos(a) + s2 * math.sin(a)
            ring.append(mb.vert(base + d * (L * t) + nn * rr, wd, cn=nn, col=col))
        rings.append(ring)
    for i in range(len(rings) - 1):
        for s in range(segs):
            s1 = (s + 1) % segs
            mb.face((rings[i][s], rings[i][s1], rings[i + 1][s1], rings[i + 1][s]), [(0, 0), (1, 0), (1, 1), (0, 1)], mat)
    tip = mb.vert(base + d * (L * 1.35), wd, cn=d, col=col)
    for s in range(segs):
        mb.face((rings[-1][s], rings[-1][(s + 1) % segs], tip), [(0, 0), (1, 0), (0.5, 1)], mat)


def plume(mb, base, d, L, w, wd, col, mat):
    """kamış (Phragmites) tüylü tepe salkımı: sarkık, açık bej iki çapraz şerit."""
    base = V(base); d = V(d).normalized()
    for ang in (0.0, 1.57):
        side = V((math.cos(ang), math.sin(ang), 0))
        prev = None
        for k in range(4):
            t = k / 3
            p = base + d * (L * t) + V((0, 0, -L * 0.25 * t * t))
            ww = w * math.sin(math.pi * min(0.95, 0.15 + t * 0.85))
            a = mb.vert(p - side * ww / 2, wd, col=col); b = mb.vert(p + side * ww / 2, wd, col=col)
            if prev:
                mb.face((prev[0], prev[1], b, a), [(0, 0), (1, 0), (1, 1), (0, 1)], mat)
            prev = (a, b)


def reed():
    name = "reed_bed_strip"
    P = B.Plant(name, 1501)
    rnd = P.rnd
    m = N.vc_mat("M_reed", (1, 1, 1), two_sided=True)
    m_head = N.vc_mat("M_reed_head", (1, 1, 1), two_sided=False)
    bones = grid_bones(P, 6, 2, -5.0, 5.0, -1.2, 1.2, 2.2, "grass")
    mk = wfn_for(bones)
    C_LO = (0.16, 0.26, 0.12); C_HI = (0.46, 0.62, 0.24); C_DRY = (0.70, 0.64, 0.40)
    wind = V((0.35, 0.25, 0)).normalized()
    n_clumps = 150
    for ci in range(n_clumps):
        x = rnd.uniform(-5.0, 5.0)
        edge = 1 - (abs(x) / 5.0) ** 3                          # uçlarda incelir
        y = rnd.uniform(-1.2, 1.2) * (0.5 + 0.5 * edge)
        land = (1.2 - y) / 2.4                                   # -Y kara tarafı: yüksek
        if rnd.random() > 0.35 + 0.65 * edge:
            continue
        base = V((x, y, -0.25))
        H = (1.3 + 1.4 * land) * rnd.uniform(0.8, 1.15) * (0.6 + 0.4 * edge)
        wf = mk(base)
        nb = rnd.randint(6, 9)
        for k in range(nb):
            a = rnd.uniform(0, 6.28)
            d = (V((math.cos(a), math.sin(a), 0)) * 0.6 + wind * 0.5).normalized()
            h = H * rnd.uniform(0.6, 1.0)
            dry = rnd.random() < 0.15
            hi = C_DRY if dry else mix(C_HI, (0.55, 0.66, 0.30), rnd.random() * 0.5)
            b0 = base + V((rnd.uniform(-0.12, 0.12), rnd.uniform(-0.12, 0.12), 0))
            blade(P.g.m0, b0, d, h, rnd.uniform(0.035, 0.06), rnd.uniform(0.15, 0.45), wf, C_LO, hi, 0, segs=2)
            if k % 3 == 0:
                blade(P.g.m1, b0, d, h, 0.09, 0.3, wf, C_LO, hi, 0, segs=1)
        # gövde + tepe: su kamışı başağı ya da kamış salkımı
        for s in range(rnd.randint(0, 1) + (1 if rnd.random() < 0.3 else 0)):
            b0 = base + V((rnd.uniform(-0.1, 0.1), rnd.uniform(-0.1, 0.1), 0))
            top = b0 + V((wind.x * 0.15, wind.y * 0.15, H * rnd.uniform(1.0, 1.2)))
            d = (top - b0)
            blade(P.g.m0, b0, d.normalized() * 0.01 + V((0.001, 0, 0)), d.length, 0.025, 0.05, wf, C_LO, (0.40, 0.50, 0.22), 0, segs=2)
            if rnd.random() < 0.7:
                spike(P.g.m0, top - d.normalized() * 0.32, d, 0.30, 0.045, wf(top, 1.0), (0.36, 0.22, 0.12), 1)
            else:
                plume(P.g.m0, top - d.normalized() * 0.05, (wind * 0.4 + V((0, 0, 1.0))), 0.40, 0.09, wf(top, 1.0), (0.58, 0.48, 0.36), 0)
    return P.finish([m, m_head], {"grass": 1.0, "root": 0.0}, closeups=[((0, 0, 1.0), (2.5, -3.5, 0.3), "close", 30)])


def rice():
    name = "rice_paddy_plants"
    P = B.Plant(name, 1511)
    rnd = P.rnd
    m = N.vc_mat("M_rice", (1, 1, 1), two_sided=True)
    bones = grid_bones(P, 4, 4, -3.0, 3.0, -3.0, 3.0, 0.8, "grass")
    mk = wfn_for(bones)
    C_LO = (0.22, 0.36, 0.12); C_HI = (0.60, 0.78, 0.30)
    rows = 15; per = 20
    wind = V((0.2, 0.3, 0)).normalized()
    for r in range(rows):
        y = -3.0 + 6.0 * (r + 0.5) / rows
        for c in range(per):
            x = -3.0 + 6.0 * (c + 0.5) / per + rnd.uniform(-0.04, 0.04)
            if rnd.random() < 0.04:
                continue                                         # eksik fide
            base = V((x, y + rnd.uniform(-0.03, 0.03), -0.15))
            wf = mk(base)
            H = rnd.uniform(0.6, 0.9)
            nb = rnd.randint(6, 8)
            hi = mix(C_HI, (0.72, 0.80, 0.36), rnd.random() * 0.5)
            for k in range(nb):
                a = 2 * math.pi * k / nb + rnd.uniform(-0.3, 0.3)
                d = (V((math.cos(a), math.sin(a), 0)) + wind * 0.3).normalized()
                blade(P.g.m0, base, d, H * rnd.uniform(0.75, 1.0), rnd.uniform(0.018, 0.028), rnd.uniform(0.3, 0.6), wf, C_LO, hi, 0,
                      segs=2)
            if (r + c) % 2 == 0:
                for k in range(3):
                    a = 2 * math.pi * k / 3
                    blade(P.g.m1, base, V((math.cos(a), math.sin(a), 0)), H * 0.9, 0.06, 0.4, wf, C_LO, hi, 0, segs=1)
    return P.finish([m], {"grass": 0.8, "root": 0.0}, closeups=[((0, 0, 0.4), (1.4, -2.0, 0.4), "close", 30)])


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    for v in (argv or ["reed", "rice"]):
        {"reed": reed, "rice": rice}[v]()
