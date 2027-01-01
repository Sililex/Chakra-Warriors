"""Ölüm Ormanı dev ağaçları (01_HARITA §4 Ateş/2; kaynak refs/cw04/flora/Forest_of_Death__*.png): 40-50 m, 5 m çaplı
yosunlu gövde, insan boyunun 3-4 katı payanda kökler (üstüne çıkılır), yüksekte kalın ninja dalları, koyu yeşil taç,
dallardan sarkan sallanan sarmaşıklar, gövdeye sarılan kalın sarmaşık, yosun yastıkları. Kurucu: _giant.py.
A: 46 m dik devasa gövde, 4 dal, kubbe taç.
B: 50 m eğri-büğrü gövde, 5 dal (biri alçak ve çok uzun), sarmaşık perdesi.
Kullanım: blender -b --python tree_deathforest_giant.py -- [a b]"""
import sys, os, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from mathutils import Vector as V
import _giant as Gt

DF = dict(key="deathforest", bark="flora_bark_smooth", btint=(0.62, 0.55, 0.46), leaf="flora_leaf_oak", ltone=(0.70, 0.86, 0.72),
          moss=(0.40, 0.60, 0.20), moss_amt=1.3, moss_hi=16.0, moss_rgb=(0.30, 0.46, 0.17), flat=0.7, dens=2.2, card=3.0,
          card_f=0.5, tones=(1.0, 0.66, 0.42), dark_lo=0.62, root_col=True, streak=0.18, tile=3.0)

SPECS = {
    "a": dict(DF, seed=71, tr=2.5, flare=2.5, ridges=(7, 0.17, 0.2), taper=0.5, tsegs=24,
              trunk=[(0, 0, -1), (0, 0, 8), (0.4, 0.3, 18), (0.2, 0.6, 28), (0.5, 0.4, 36)],
              roots=[(8.5, 3.3, 0.55), (7.0, 2.7, 0.55), (9.5, 3.6, 0.55), (6.5, 2.5, 0.55), (8.0, 3.0, 0.55), (7.5, 2.9, 0.55), (9.0, 3.4, 0.55)],
              surf_roots=4,
              branches=[dict(z=16, az=0.5, L=15, r=1.05, rise=0.08, tip=5.4, side=[(0.55, 0.9, 1.5, 3.8)]),
                        dict(z=21, az=2.3, L=14, r=1.0, rise=0.10, tip=5.2, side=[(0.5, -0.9, 1.5, 3.6)]),
                        dict(z=25.5, az=4.0, L=13, r=0.95, rise=0.10, tip=5.0),
                        dict(z=29.5, az=5.5, L=12, r=0.9, rise=0.12, tip=5.0)],
              leaders=[dict(z=31, to=(5.5, 3.5, 38.5), r=1.0, R=6.4), dict(z=32, to=(-5.0, 2.5, 39.0), r=1.0, R=6.2),
                       dict(z=33, to=(1.0, -5.5, 38.0), r=0.95, R=6.0), dict(z=35, to=(0.5, 0.4, 41.5), r=1.0, R=6.6)],
              vines_per=4, wraps=2),
    "b": dict(DF, seed=83, tr=2.3, flare=2.6, ridges=(6, 0.2, 1.3), taper=0.5, tsegs=24, flat=0.66,
              trunk=[(0, 0, -1), (0, 0, 6), (1.6, 0.2, 13), (0.6, 1.4, 21), (-1.0, 1.2, 30), (-0.6, 0.6, 38)],
              roots=[(10.0, 3.6, 0.55), (7.5, 2.8, 0.55), (8.5, 3.1, 0.55), (11.0, 3.8, 0.55), (7.0, 2.6, 0.55), (9.0, 3.2, 0.55)],
              surf_roots=5,
              branches=[dict(z=11, az=3.6, L=19, r=1.15, rise=0.06, droop=0.05, tip=5.4, side=[(0.45, 0.9, 1.2, 3.8), (0.7, -0.8, 1.2, 3.6)]),
                        dict(z=18, az=0.9, L=15, r=1.0, rise=0.08, tip=5.2, side=[(0.55, -0.9, 1.5, 3.6)]),
                        dict(z=23, az=2.2, L=13, r=0.95, rise=0.1, tip=5.0),
                        dict(z=27.5, az=5.0, L=13, r=0.9, rise=0.12, tip=5.0),
                        dict(z=32, az=0.0, L=10, r=0.85, rise=0.14, tip=4.8)],
              leaders=[dict(z=33, to=(4.0, 4.0, 41.5), r=0.95, R=6.0), dict(z=34, to=(-6.0, 3.0, 42.5), r=0.95, R=6.2),
                       dict(z=35, to=(-1.5, -4.5, 42.0), r=0.9, R=5.8), dict(z=37, to=(-0.6, 0.6, 45.0), r=0.95, R=6.4)],
              vines_per=5, wraps=3),
}


def build(v):
    name = "tree_deathforest_giant_" + v
    sp = SPECS[v]
    t = Gt.Tree(name, sp)
    rnd = random.Random(sp["seed"] + 3)
    t.trunk(); t.roots()
    anchors = []
    for bi, b in enumerate(sp["branches"]):
        pts = t.branch(bi, b)
        r0 = b["r"]
        for j in range(sp["vines_per"]):
            k = rnd.randint(2, 8)
            p = pts[k] - V((0, 0, r0 * (1 - 0.62 * k / 9) * 0.85)) + V((rnd.uniform(-0.3, 0.3), rnd.uniform(-0.3, 0.3), 0))
            Lv = min(p.z - 1.0, rnd.uniform(7, 17))
            anchors.append((p, "b%d" % bi, Lv))
        if bi < 2:   # dal ile gövde arası sarkık sarmaşık
            t.drape(pts[2] + V((0, 0, -0.4)), pts[6] + V((0, 0, -0.5)), rnd.uniform(1.5, 3.0), "b%d" % bi, r=0.09)
    for li, l in enumerate(sp["leaders"]):
        t.leader(li, l)
    t.vines(anchors, rnd)
    for k in range(sp["wraps"]):
        t.wrap(k, 0.5, rnd.uniform(14, 24), rnd.uniform(0.8, 1.4), 0.12, 0.28)
    t.pads(n_trunk=14, n_branch=3, z_max=14)
    return t.finish()


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    for v in (argv or ["a", "b"]):
        build(v)
