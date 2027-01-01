"""Büyük momiji (kızıl Japon akçaağacı) - 01_HARITA §4 Sıcak Su/1 "Momiji tepeleri". Var olan flora_akcaagac (9 m, sıradan
akçaağaç, flora_leaf_maple) ile aynı değil: bu, ince parmaklı 7 loblu momiji yaprağı (bio_leaf_momiji), ince koyu gri
gövdeden yelpaze gibi açılan çok kollu yapı ve KAT KAT yatay yayılan taç.
Kaynak: gerçek Japon akçaağacı (Acer palmatum) biçimi + onaylı anime ağaç hattı (_giant.Tree); refs/villages_small/yu
görsellerinde momiji yok (yeşil orman), renk 01_HARITA §4 "kızıl akçaağaç" tarifinden.
momiji_big_a: 12 m, dik gövde, 3 katlı kubbe taç, koyu kızıl.
momiji_big_b: 9 m, alçak geniş, yatay kollu bahçe momijisi (şemsiye), kızıl-turuncu.
momiji_big_c: 15 m, çatallı uzun gövde, altın-turuncu (bio_leaf_momiji_gold).
Kullanım: blender -b --python momiji_big.py -- [a b c]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from mathutils import Vector as V
import _giant as Gt
import asset_kit as K
import _cliff_kit as CK
K._cam = CK._cam_fit      # görüntü sayfası: dikey sığdırma

MOM = dict(key="momiji", bark="bark_broadleaf", btint=(0.50, 0.46, 0.44), leaf="bio_leaf_momiji", ltone=(1.0, 1.0, 1.0),
           moss=(0.42, 0.50, 0.30), moss_amt=0.12, moss_rgb=(0.42, 0.52, 0.28), flat=0.5, dens=1.6, card=2.0, card_f=0.5,
           tones=(1.0, 0.74, 0.50), dark_lo=0.78, streak=0.12, tile=1.6)

SPECS = {
    "a": dict(MOM, seed=701, tr=0.42, flare=1.6, ridges=(5, 0.12, 0.2), taper=0.5, tsegs=12,
              trunk=[(0, 0, -0.6), (0.1, 0, 2.5), (0.3, 0.2, 5.0), (0.2, 0.1, 7.5)],
              roots=[(1.4, 0.8, 0.55)] * 5, surf_roots=2, col_top=6.0,
              branches=[dict(z=3.2, az=0.4, L=5.0, r=0.22, rise=0.30, droop=0.03, tip=2.4, segs=8, lumps=3, walk=0.4),
                        dict(z=3.6, az=2.5, L=4.6, r=0.21, rise=0.32, droop=0.03, tip=2.3, segs=8, lumps=3, walk=0.4),
                        dict(z=4.0, az=4.4, L=4.8, r=0.2, rise=0.30, droop=0.03, tip=2.3, segs=8, lumps=3, walk=0.4),
                        dict(z=5.4, az=1.5, L=3.8, r=0.18, rise=0.4, tip=2.2, segs=8, lumps=2, walk=0.3),
                        dict(z=5.8, az=5.6, L=3.6, r=0.18, rise=0.4, tip=2.2, segs=8, lumps=2, walk=0.3)],
              leaders=[dict(z=6.5, to=(1.6, 1.2, 10.0), r=0.17, R=2.6, lumps=3), dict(z=6.8, to=(-1.4, -0.8, 10.3), r=0.17, R=2.5, lumps=3),
                       dict(z=7.2, to=(0.3, 0.2, 11.2), r=0.16, R=2.4, lumps=2)]),
    "b": dict(MOM, seed=711, tr=0.5, flare=1.8, ridges=(6, 0.16, 1.0), taper=0.45, tsegs=12, flat=0.42, ltone=(1.0, 0.96, 0.92),
              leaf="bio_leaf_momiji",
              trunk=[(0, 0, -0.6), (0.2, 0.1, 1.2), (0.6, 0.0, 2.4)],
              roots=[(1.6, 0.9, 0.55)] * 6, surf_roots=3, col_top=2.2,
              branches=[dict(z=1.8, az=0.2, L=6.2, r=0.26, rise=0.18, droop=0.06, wig=0.12, tip=2.6, segs=9, lumps=3,
                             side=[(0.55, 0.9, 0.6, 2.0)]),
                        dict(z=2.0, az=2.1, L=5.8, r=0.25, rise=0.20, droop=0.06, wig=0.12, tip=2.5, segs=9, lumps=3,
                             side=[(0.55, -0.9, 0.6, 2.0)]),
                        dict(z=2.1, az=4.0, L=6.0, r=0.25, rise=0.18, droop=0.06, wig=0.12, tip=2.5, segs=9, lumps=3,
                             side=[(0.55, 0.9, 0.6, 2.0)]),
                        dict(z=2.3, az=5.3, L=5.2, r=0.22, rise=0.24, droop=0.05, tip=2.4, segs=9, lumps=3)],
              leaders=[dict(z=2.3, to=(1.4, 0.8, 6.8), r=0.25, R=2.8, lumps=3), dict(z=2.35, to=(-1.0, -0.6, 7.2), r=0.24, R=2.6, lumps=3)]),
    "c": dict(MOM, seed=721, tr=0.5, flare=1.7, ridges=(5, 0.14, 2.0), taper=0.5, tsegs=12, leaf="bio_leaf_momiji_gold", flat=0.58,
              trunk=[(0, 0, -0.6), (0, 0, 2.5), (-0.3, 0.3, 6.0), (0.1, 0.4, 10.0)],
              roots=[(1.6, 0.9, 0.55)] * 5, surf_roots=2, col_top=8.0,
              branches=[dict(z=4.5, az=5.5, L=5.0, r=0.24, rise=0.32, tip=2.6, segs=8, lumps=3, walk=0.4),
                        dict(z=6.0, az=0.8, L=4.6, r=0.22, rise=0.34, tip=2.5, segs=8, lumps=3, walk=0.4),
                        dict(z=7.5, az=3.3, L=4.2, r=0.2, rise=0.36, tip=2.4, segs=8, lumps=3, walk=0.3)],
              leaders=[dict(z=3.0, to=(-3.6, 1.8, 11.5), r=0.32, R=2.8, lumps=3, walk=True),       # çatal kol
                       dict(z=9.0, to=(1.4, -1.2, 13.4), r=0.18, R=2.6, lumps=3),
                       dict(z=9.6, to=(0.2, 0.8, 14.6), r=0.18, R=2.6, lumps=2)]),
}


def build(v):
    name = "momiji_big_" + v
    sp = SPECS[v]
    t = Gt.Tree(name, sp)
    t.trunk(); t.roots()
    for bi, b in enumerate(sp["branches"]):
        t.branch(bi, b)
    for li, l in enumerate(sp["leaders"]):
        t.leader(li, l)
    return t.finish(amp={"mass": 1.6, "leader": 0.5, "branch": 0.3})


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    for v in (argv or ["a", "b", "c"]):
        build(v)
