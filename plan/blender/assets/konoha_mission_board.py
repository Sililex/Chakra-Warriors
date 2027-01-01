"""Konoha görev meydanı (14 x 8 x 6 m): önde açık taş döşeli toplanma yüzeyi; arkada dört dikmeli yağmur çatısı
(beşik, turuncu kiremit) altında uzun görevli masası (önü panelli, üstünde kâğıt yığınları, tomarlar, mürekkep taşı),
masanın arkasında tabureler ve tomar gözlü arka raf (ahşap bölmeler + tomarlar). Ön saçakta iki kırmızı fener ve
üç boş ahşap asma levha (hafif sallanır, 4 sn döngü).
Kaynak: refs/konoha/_sheet (Ichiraku: tezgâh + üstte saçak + kırmızı fener), refs/konoha_kat/Konoha_New_Era
(turuncu kiremit). Masa + raf düzeni görev tarifinden.
Orijin = ön kenar ortası zemin, giriş -Y.
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import asset_kit as K
import _konoha_house_kit as H

NAME = "konoha_mission_board"
K.reset()
root = K.root(NAME)
p = H.P()
PZ = 0.15
ro, rr = H.roof_mats("orange")

# toplanma yüzeyi: taş döşeme + kenar bordürü
K.box(root, "base", (0, 4.0, PZ / 2 - 0.02), (14.0, 8.0, PZ - 0.04), p["stone_dk"], col=True)
for i in range(10):
    for j in range(6):
        K.box(root, "pave%d_%d" % (i, j), (-6.3 + i * 1.4, 0.65 + j * 1.3, PZ - 0.02), (1.35, 1.25, 0.04), p["stone"] if (i + j) % 3 else p["concrete"])
K.box(root, "curbF", (0, 0.08, PZ / 2 + 0.03), (14.0, 0.16, PZ + 0.06), p["stone_dk"])

# yağmur çatısı: dikmeler + kirişler + beşik çatı
PY0, PY1 = 3.9, 7.6
posts = [(x, y) for x in (-6.0, -2.0, 2.0, 6.0) for y in (PY0, PY1)]
EZ = 3.5
for i, (x, y) in enumerate(posts):
    K.box(root, "post%d" % i, (x, y, (PZ + EZ) / 2), (0.24, 0.24, EZ - PZ), p["wood"], col=True)
    K.box(root, "postFoot%d" % i, (x, y, PZ + 0.1), (0.4, 0.4, 0.2), p["stone"])
for y in (PY0, PY1):
    K.box(root, "beam%d" % int(y * 10), (0, y, EZ - 0.15), (12.6, 0.26, 0.3), p["wood_dk"])
for x in (-6.0, -2.0, 2.0, 6.0):
    K.box(root, "tbeam%d" % int(x * 10), (x, (PY0 + PY1) / 2, EZ + 0.05), (0.2, PY1 - PY0 + 0.4, 0.2), p["wood_dk"])
    H.beam(root, "brace%d" % int(x * 10), (x, PY0, EZ - 0.9), (x, PY0 + 0.7, EZ - 0.25), 0.12, 0.12, p["wood_dk"])
    H.beam(root, "braceB%d" % int(x * 10), (x, PY1, EZ - 0.9), (x, PY1 - 0.7, EZ - 0.25), 0.12, 0.12, p["wood_dk"])
H.gable_roof(root, "roof", -6.9, 6.9, PY0 - 0.8, PY1 + 0.4, EZ + 0.15, 1.85, kind="orange", pal=p, axis='X', spacing=0.32)
# alın üçgenleri: ahşap kafes
for s in (-1, 1):
    x = s * 6.0
    H.mesh(root, "gable%d" % s, [(x - 0.06, PY0 - 0.3, EZ + 0.15), (x - 0.06, PY1 + 0.05, EZ + 0.15), (x - 0.06, (PY0 + PY1) / 2 - 0.2, EZ + 1.6),
                                 (x + 0.06, PY0 - 0.3, EZ + 0.15), (x + 0.06, PY1 + 0.05, EZ + 0.15), (x + 0.06, (PY0 + PY1) / 2 - 0.2, EZ + 1.6)],
           [(0, 1, 2), (5, 4, 3), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)], p["wood"], col=True)

# görevli masası
DY = 4.9
K.box(root, "deskTop", (0, DY, PZ + 0.85), (8.4, 0.9, 0.08), p["wood_lt"], col=True)
K.box(root, "deskFront", (0, DY - 0.38, PZ + 0.42), (8.3, 0.08, 0.82), p["wood"], col=True)
for i in range(6):
    K.box(root, "deskPanel%d" % i, (-3.5 + i * 1.4, DY - 0.44, PZ + 0.42), (1.2, 0.04, 0.6), p["wood_dk"])
for s in (-1, 1):
    K.box(root, "deskSide%d" % s, (s * 4.15, DY, PZ + 0.42), (0.08, 0.86, 0.82), p["wood"], col=True)
# masa üstü: kâğıt yığınları, tomarlar, mürekkep taşı
import random
rnd = random.Random(3)
for i in range(7):
    x = -3.6 + i * 1.2 + rnd.uniform(-0.15, 0.15)
    hh = rnd.uniform(0.04, 0.16)
    K.box(root, "papers%d" % i, (x, DY + rnd.uniform(-0.15, 0.15), PZ + 0.89 + hh / 2), (0.32, 0.24, hh), p["paper"], rot=(0, 0, rnd.uniform(-0.2, 0.2)))
for i in range(4):
    K.cyl(root, "dscroll%d" % i, (-2.9 + i * 1.9, DY + 0.25, PZ + 0.95), 0.06, 0.5, p["paper"], segs=8, axis='X')
    K.box(root, "ink%d" % i, (-2.3 + i * 1.9, DY + 0.15, PZ + 0.92), (0.16, 0.1, 0.04), p["stone_dk"])
# tabureler
for i in range(4):
    x = -3.0 + i * 2.0
    K.cyl(root, "stool%d" % i, (x, DY + 0.85, PZ + 0.23), 0.22, 0.46, p["wood"], segs=10, col=True)
    K.cyl(root, "stoolTop%d" % i, (x, DY + 0.85, PZ + 0.48), 0.25, 0.05, p["wood_lt"], segs=10)
# arka raf (tomar gözleri)
RY = PY1 - 0.1
K.box(root, "rackBack", (0, RY + 0.18, PZ + 1.25), (7.8, 0.05, 2.2), p["wood_dk"], col=True)
for i in range(9):
    K.box(root, "rackV%d" % i, (-3.85 + i * 0.9625, RY, PZ + 1.25), (0.06, 0.4, 2.2), p["wood"])
for j in range(5):
    K.box(root, "rackH%d" % j, (0, RY, PZ + 0.15 + j * 0.55), (7.8, 0.4, 0.05), p["wood"])
for i in range(8):
    for j in range(4):
        n = rnd.randint(2, 5)
        for k in range(n):
            K.cyl(root, "rs%d_%d_%d" % (i, j, k), (-3.65 + i * 0.9625 + k * 0.16, RY - 0.02, PZ + 0.26 + j * 0.55), 0.065, 0.32, p["paper"] if (i + j + k) % 4 else p["cloth_red"], segs=6, axis='Y')

# ön saçak: iki fener + üç boş asma levha
for i, x in enumerate((-4.0, 4.0)):
    H.lantern(root, "lantern%d" % i, (x, PY0, EZ - 0.98), p, r=0.24, h=0.55, red=True, hang=0.3, phase=i * 1.9)
for i, x in enumerate((-1.3, 0.0, 1.3)):
    ob = [K.box(root, "plq%d_b" % i, (x, PY0, EZ - 0.95), (0.9, 0.05, 0.55), p["wood_lt"]),
          K.box(root, "plq%d_f" % i, (x, PY0, EZ - 0.95), (0.98, 0.03, 0.63), p["wood_dk"])]
    for s in (-1, 1):
        ob.append(K.cyl(root, "plq%d_c%d" % (i, s), (x + s * 0.35, PY0, EZ - 0.48), 0.01, 0.4, p["wood_dk"], segs=4))
    o = H.join(ob, "plaque%d_lantern" % i)
    H.sway(o, (x, PY0, EZ - 0.28), amp_deg=(5.0, 0.0, 1.5), periods=(1, 1, 2), phase=i * 1.4)
# meydanda ilan duran sandık + kova (dolgu)
K.box(root, "crate", (5.6, 2.0, PZ + 0.3), (0.7, 0.6, 0.6), p["wood"], col=True)
K.cyl(root, "bucket", (6.2, 2.2, PZ + 0.18), 0.18, 0.36, p["wood"], segs=10, r2=0.21)

H.finalize_anim(NAME)
H.bevel_some(0.015)
K.finish(root, NAME, video="--novideo" not in sys.argv)
H.report_tris(root)
