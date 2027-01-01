"""Konoha ormanı dev ağaçları (01_HARITA §4 Ateş/1): 25-35 m, gövde 3-5 m çap, 3-5 kalın yatay ninja dalı (üstünde
koşulur, çarpışmalı), yuvarlak yumru taç kütleleri. Kurucu ve kaynak: _giant.py.
A: 32 m dik gövde, sarmal dizilmiş 4 ninja dalı, kubbe taç.
B: 27 m eğik kalın gövde, çok uzun alçak dal + 5 dal, geniş yassı şemsiye taç.
C: 35 m ince-uzun, 10 m'de ayrılan ikiz gövde, katlı (kat kat kütle) taç.
Kullanım: blender -b --python tree_konoha_giant.py -- [a b c]"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import _giant as Gt

KON = dict(key="konoha", bark="flora_bark_smooth", btint=(0.74, 0.62, 0.52), card=2.8, card_f=0.5, leaf="leaf_broadleaf", ltone=(0.92, 1.0, 0.86),
           moss=(0.42, 0.55, 0.26), moss_amt=0.18, moss_rgb=(0.42, 0.58, 0.25), flat=0.72, dens=2.4,
           tones=(1.0, 0.72, 0.5), dark_lo=0.8)

SPECS = {
    "a": dict(KON, seed=11, tr=2.0, flare=1.9, ridges=(6, 0.10, 0.4), taper=0.45,
              trunk=[(0, 0, -1), (0, 0, 6), (0.3, 0.2, 14), (0.2, -0.2, 20), (0.6, 0.1, 25)],
              roots=[(5.5, 3.2, 0.5)] * 6, surf_roots=3,
              branches=[dict(z=9.0, az=0.3, L=13, r=0.85, rise=0.10, tip=4.6, side=[(0.55, 0.9, 1.6, 3.2)]),
                        dict(z=12.5, az=2.0, L=12, r=0.8, rise=0.12, tip=4.3, side=[(0.5, -0.9, 1.4, 3.0)]),
                        dict(z=15.5, az=3.6, L=11, r=0.75, rise=0.12, tip=4.1),
                        dict(z=18.0, az=5.0, L=10, r=0.72, rise=0.14, tip=4.0, side=[(0.55, 0.8, 1.2, 2.8)])],
              leaders=[dict(z=21, to=(4.5, 3.0, 27.0), r=0.8, R=5.2), dict(z=22, to=(-4.2, 1.4, 27.6), r=0.8, R=5.0),
                       dict(z=22.5, to=(0.8, -4.4, 26.6), r=0.75, R=4.8), dict(z=24, to=(0.4, 0.2, 30.2), r=0.8, R=5.6)]),
    "b": dict(KON, seed=23, tr=2.4, flare=1.8, ridges=(7, 0.12, 1.1), taper=0.5, flat=0.6,
              trunk=[(0, 0, -1), (0, 0, 5), (0.8, 0.3, 11), (1.8, 0.6, 16), (2.3, 0.8, 20)],
              roots=[(6.0, 3.6, 0.5)] * 7, surf_roots=4,
              branches=[dict(z=7.0, az=4.0, L=17, r=1.05, rise=0.06, droop=0.05, tip=4.6, side=[(0.5, 0.8, 1.2, 3.4), (0.7, -0.9, 1.0, 3.2)]),
                        dict(z=10.5, az=0.7, L=14, r=0.92, rise=0.08, tip=4.4, side=[(0.55, -0.8, 1.2, 3.2)]),
                        dict(z=13.5, az=2.3, L=12.5, r=0.85, rise=0.10, tip=4.2),
                        dict(z=16.0, az=5.5, L=11, r=0.78, rise=0.1, tip=4.0),
                        dict(z=18.0, az=1.6, L=9, r=0.7, rise=0.12, tip=3.8)],
              leaders=[dict(z=18, to=(8.0, 2.5, 22.5), r=0.8, R=5.2), dict(z=18.5, to=(-3.5, 5.0, 23.5), r=0.8, R=5.2),
                       dict(z=19, to=(3.5, -4.5, 23.0), r=0.8, R=5.0), dict(z=19.5, to=(-2.5, -3.0, 22.5), r=0.75, R=4.8),
                       dict(z=20, to=(2.4, 0.8, 24.5), r=0.85, R=5.8)]),
    "c": dict(KON, seed=37, tr=1.75, flare=2.0, ridges=(5, 0.11, 2.0), taper=0.5, flat=0.78,
              trunk=[(0, 0, -1), (0, 0, 7), (-0.3, 0.3, 16), (0.2, 0.1, 24), (0.3, -0.2, 30)],
              roots=[(5.0, 3.0, 0.5)] * 5, surf_roots=3,
              branches=[dict(z=8.0, az=5.5, L=12, r=0.78, rise=0.10, tip=4.0, side=[(0.55, 0.9, 1.2, 2.8)]),
                        dict(z=14.0, az=0.5, L=10.5, r=0.72, rise=0.12, tip=3.8),
                        dict(z=19.5, az=4.1, L=9, r=0.66, rise=0.14, tip=3.6)],
              leaders=[dict(z=10, to=(-6.5, 3.2, 26.0), r=1.25, R=4.8, walk=True, lumps=4),     # ikiz gövde
                       dict(z=25, to=(3.6, -2.2, 29.0), r=0.7, R=4.4),
                       dict(z=27, to=(-2.0, -2.6, 31.0), r=0.65, R=4.2),
                       dict(z=29, to=(0.3, 0.0, 33.5), r=0.6, R=4.8)]),
}


def build(v):
    name = "tree_konoha_giant_" + v
    sp = SPECS[v]
    t = Gt.Tree(name, sp)
    t.trunk(); t.roots()
    for bi, b in enumerate(sp["branches"]):
        t.branch(bi, b)
    for li, l in enumerate(sp["leaders"]):
        t.leader(li, l)
    return t.finish()


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    for v in (argv or ["a", "b", "c"]):
        build(v)
