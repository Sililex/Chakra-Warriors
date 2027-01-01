"""Akatsuki sığınağı koridor modülü (iç mekân, modüler): 10 m kaba oyma kaya tünel (3,6 x 3,6 m), iki ucu açık (modüller uç uca
eklenir: orijin = başlangıç ucu ortası, +Y boyunca 10 m). Ortada sağ (+X) duvarda üye odası kapısı (1,6 x 2,4, ahşap kasa) —
akatsuki_member_room'un kapısı buraya oturur. Kaynak: refs/akatsuki/hideout (koyu mavi-gri doğal kaya, karanlık, mum ışığı).
Ayrıntı: 2 ahşap tahkimat çerçevesi (direk + başlık kirişi), duvar oyuklarında mumlar, aşınmış döşeme taşları, duvar dibinde su izi.
"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _vbld as V
from _vbld import K, A, PH, RK, S2
import _int_kit as I
import _aka_kit as AK

NAME = "akatsuki_corridor"
I.reset(); V.shots("akatsuki")
root = K.root(NAME)
P = AK.mats()
L, TW, TH = 10.0, 1.8, 3.6
DY = 5.0
rnd = random.Random(5)
t = AK.tunnel(root, "tun", 0.0, L, TW, TH, P['rock2'], holes=[(1, DY, 1.7, 2.5)], seed=4.0)
I.HIDE_TOP.append(t)
RK.block(root, "floor", -TW - 0.3, TW + 0.3, 0.0, L, -0.3, 0.0, P['floor'])
for i in range(14):
    K.box(root, "flag%d" % i, (rnd.uniform(-0.9, 0.9), 0.4 + i * 0.68, 0.02), (rnd.uniform(0.7, 1.2), 0.55, 0.04), P['rock3'],
          rot=(0, 0, rnd.uniform(-0.3, 0.3)))
# yan kapı kasası (+X duvarda)
for s in (-1, 1):
    K.box(root, "dj%d" % s, (TW - 0.05, DY + s * 0.85, 1.2), (0.6, 0.14, 2.4), P['wood'], col=True)
K.box(root, "dh", (TW - 0.05, DY, 2.47), (0.6, 1.9, 0.16), P['wood'], col=True)
K.box(root, "dsill", (TW - 0.05, DY, 0.03), (0.6, 1.7, 0.06), P['wood'])
# tahkimat çerçeveleri
for k, y in enumerate((1.6, 8.4)):
    for s in (-1, 1):
        K.box(root, "fr%d_%d" % (k, s), (s * (TW - 0.25), y, 1.45), (0.22, 0.22, 2.9), P['wood'], col=True)
    K.box(root, "fr%d_h" % k, (0, y, 2.98), (2 * TW - 0.2, 0.24, 0.22), P['wood'])
    for s in (-1, 1):
        PH.beam(root, "fr%d_b%d" % (k, s), (s * (TW - 0.25), y, 2.4), (s * (TW - 0.8), y, 2.92), 0.12, 0.12, P['wood'])
# mum oyukları (sol duvar 3, sağ 1)
for k, (x, y) in enumerate(((-TW + 0.15, 3.2), (-TW + 0.15, 6.8), (TW - 0.15, 8.0), (-TW + 0.15, 9.6))):
    K.box(root, "ledge%d" % k, (x, y, 1.55), (0.36, 0.5, 0.06), P['rock3'])
    AK.candle(root, "cand%d" % k, (x + (0.04 if x < 0 else -0.04), y, 1.58), P)
# su izi + damla birikintisi
K.box(root, "wet", (-TW + 0.2, 5.5, 0.01), (0.4, 3.0, 0.01), K.mat("M_water_cave", (0.20, 0.28, 0.34), rough=0.05))
cams = [((0.0, 0.3, 1.6), (0.0, 9.0, 1.2), 18), ((0.6, 9.6, 1.7), (0.4, 2.0, 1.0), 18), ((-1.0, 3.0, 1.6), (TW, DY, 1.2), 18)]
lights = [((-1.2, 3.2, 1.8), 25, (1.0, 0.7, 0.4)), ((-1.2, 6.8, 1.8), 25, (1.0, 0.7, 0.4)), ((1.2, 8.0, 1.8), 25, (1.0, 0.7, 0.4))]
I.finish_interior(root, NAME, 2 * TW, L, TH, None, cams=cams, lights=lights, ambient=(0.5, 0.55, 0.7), amb_strength=0.55, res=(1280, 720))
V.info(root, NAME, (0.0, 0.0, 0.0), "uclar_acik y0=0 y1=%.0f (glb z 0..-%.0f) yan_kapi_glb=(%.1f,0,%.1f) +X duvari" % (L, L, TW, -DY))
