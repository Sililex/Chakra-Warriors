"""Konoha ormanı genç ağaçları (01_HARITA §4 Ateş/1, dev ağaçların arasını dolduran 10-14 m çeşit). Kurucu: _giant.py.
A: 12 m, 1,3 m çap, iki alçak ninja dalı (üstünde durulur) + yuvarlak taç.
B: 13,5 m, hafif eğik, tek uzun yatay dal + yukarı açılan iki kol, yassı taç.
Kullanım: blender -b --python tree_konoha_young.py -- [a b]"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import _giant as Gt
from tree_konoha_giant import KON

SPECS = {
    "a": dict(KON, seed=51, tr=0.65, flare=1.7, ridges=(5, 0.08, 0.3), taper=0.45, card=1.5, tile=1.6, tsegs=14,
              trunk=[(0, 0, -0.6), (0, 0, 3), (0.15, 0.1, 6), (0.1, -0.1, 8.5)],
              roots=[(1.8, 1.1, 0.55)] * 5, surf_roots=2,
              branches=[dict(z=3.6, az=0.6, L=5.5, r=0.32, rise=0.12, tip=2.2, segs=10),
                        dict(z=5.0, az=3.4, L=5.0, r=0.3, rise=0.14, tip=2.1, segs=10)],
              leaders=[dict(z=6.5, to=(1.8, 1.0, 9.6), r=0.3, R=2.6), dict(z=7.0, to=(-1.6, 0.8, 9.9), r=0.28, R=2.5),
                       dict(z=7.2, to=(0.3, -1.8, 9.4), r=0.27, R=2.4), dict(z=8.0, to=(0.1, 0.0, 11.2), r=0.3, R=2.7)]),
    "b": dict(KON, seed=63, tr=0.75, flare=1.7, ridges=(6, 0.09, 1.0), taper=0.5, card=1.5, tile=1.6, tsegs=14, flat=0.62,
              trunk=[(0, 0, -0.6), (0, 0, 3), (0.5, 0.2, 6.5), (1.1, 0.4, 9)],
              roots=[(2.0, 1.2, 0.55)] * 6, surf_roots=2,
              branches=[dict(z=4.2, az=4.0, L=7.0, r=0.38, rise=0.08, tip=2.5, segs=10, side=[(0.55, 0.9, 0.6, 1.8)])],
              leaders=[dict(z=6.0, to=(3.6, 1.8, 10.4), r=0.34, R=2.8), dict(z=6.8, to=(-2.0, 2.4, 11.0), r=0.32, R=2.8),
                       dict(z=7.5, to=(1.2, -2.6, 10.6), r=0.3, R=2.6), dict(z=9.0, to=(1.1, 0.4, 12.0), r=0.32, R=3.0)]),
}


def build(v):
    name = "tree_konoha_young_" + v
    sp = SPECS[v]
    t = Gt.Tree(name, sp)
    t.trunk(); t.roots()
    for bi, b in enumerate(sp["branches"]):
        t.branch(bi, b)
    for li, l in enumerate(sp["leaders"]):
        t.leader(li, l)
    return t.finish(amp={"trunk": 0.25, "branch": 0.3, "leader": 0.6, "mass": 1.4})


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    for v in (argv or ["a", "b"]):
        build(v)
