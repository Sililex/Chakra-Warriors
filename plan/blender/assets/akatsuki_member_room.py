"""Akatsuki üye odası (iç mekân modülü): kayaya oyulmuş 5 x 6 x 3 m oda; kapı ön duvarda (1,6 x 2,4) — koridor modülünün yan
kapısına oturur. Kaynak: refs/akatsuki/hideout (kaba kaya, karanlık, mum) + üye görselleri (siyah pelerin kırmızı bulut, hasır
kasa şapka beyaz şeritli + çan). Hikâye köşesi: askıda pelerin + şapka, hasır üstünde yatak, alçak masada açık rulo + mum,
sandık, duvarda kunai / shuriken asılı, köşede sake testisi ve devrik bardak.
"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _vbld as V
from _vbld import K, A, PH, RK, S2
import _int_kit as I
import _aka_kit as AK

NAME = "akatsuki_member_room"
I.reset(); V.shots("akatsuki")
root = K.root(NAME)
P = AK.mats()
W, D, H = 5.0, 6.0, 3.0
ow, oc = AK.rough_room(root, "room", W, D, H, P['rock2'], door=(1.6, 2.4))
I.HIDE_TOP.extend([oc])
RK.block(root, "floor", -W / 2 - 0.3, W / 2 + 0.3, -0.3, D + 0.3, -0.3, 0.0, P['floor'])
for s in (-1, 1):
    I.HIDE_TOP.append(K.box(root, "dj%d" % s, (s * 0.86, 0.0, 1.2), (0.14, 0.5, 2.4), P['wood']))
I.HIDE_TOP.append(K.box(root, "dh", (0, 0.0, 2.47), (1.9, 0.5, 0.16), P['wood']))
I.colonly(root, "door_gap", (0, -0.15, 1.2), (1.6, 0.3, 2.4))
o = K.box(root, "door_outside", (0, -0.5, 1.2), (2.0, 0.02, 2.6), K.mat("M_outside_dim", (0.25, 0.26, 0.32), emit=(0.25, 0.26, 0.32)))
I.HIDE_TOP.append(o)
# yatak: hasır + futon (sol arka köşe)
K.box(root, "mat", (-1.6, 4.6, 0.03), (1.4, 2.3, 0.06), P['tatami'], col=True)
K.box(root, "futon", (-1.6, 4.7, 0.11), (1.1, 2.0, 0.12), P['futon'])
K.box(root, "blanket", (-1.6, 5.05, 0.19), (1.12, 1.2, 0.05), P['black'])
K.cyl(root, "pillow", (-1.6, 3.85, 0.22), 0.09, 0.5, P['white'], segs=10, axis='X')
# alçak masa + rulo + mum
K.box(root, "table", (0.6, 4.4, 0.33), (1.2, 0.7, 0.06), P['wood_l'], col=True)
for sx in (-1, 1):
    for sy in (-1, 1):
        K.box(root, "tleg%d%d" % (sx, sy), (0.6 + sx * 0.52, 4.4 + sy * 0.28, 0.15), (0.06, 0.06, 0.3), P['wood'])
RK.colonly_box(root, "table_c", (0.6, 4.4, 0.18), (1.2, 0.7, 0.36))
K.box(root, "scroll_open", (0.5, 4.35, 0.365), (0.7, 0.32, 0.005), P['paper'])
for s in (-1, 1):
    K.cyl(root, "scroll_rod%d" % s, (0.5 + s * 0.36, 4.35, 0.38), 0.025, 0.36, P['wood'], segs=8, axis='Y')
AK.candle(root, "cand_t", (1.05, 4.55, 0.36), P)
K.box(root, "cushion", (0.6, 3.6, 0.05), (0.55, 0.55, 0.1), P['red'])
# askı: pelerin + şapka (sağ duvar)
K.box(root, "peg_board", (W / 2 - 0.3, 2.6, 2.05), (0.1, 1.6, 0.14), P['wood'])
for k, y in enumerate((2.1, 3.0)):
    PH.beam(root, "peg%d" % k, (W / 2 - 0.3, y, 2.0), (W / 2 - 0.55, y, 2.05), 0.04, 0.04, P['wood'])
cl = AK.cloak(root, "cloak", (W / 2 - 0.5, 2.1, 1.98), P, w=0.9, h=1.3)
import bpy
from mathutils import Matrix
piv = (W / 2 - 0.5, 2.1, 1.98)
for o in cl:                      # askıya yandan: pelerini pivot çevresinde 90 derece döndür (yüzü odaya bakar)
    mw = o.matrix_world.copy()
    o.matrix_world = Matrix.Translation(piv) @ Matrix.Rotation(-math.pi / 2, 4, 'Z') @ Matrix.Translation((-piv[0], -piv[1], -piv[2])) @ mw
hat, strips, bell = AK.kasa_hat(root, "hat", (W / 2 - 0.62, 3.0, 2.08), P)
# sandık + silah askısı + sake
K.box(root, "chest", (-1.9, 1.4, 0.3), (0.9, 0.55, 0.6), P['wood_l'], col=True)
for k in range(2):
    K.box(root, "chest_b%d" % k, (-1.9, 1.4, 0.1 + k * 0.4), (0.92, 0.57, 0.05), P['iron'])
K.box(root, "rack", (-W / 2 + 0.1, 2.6, 1.6), (0.05, 1.2, 0.5), P['wood'])
for k in range(4):
    K.box(root, "kunai%d" % k, (-W / 2 + 0.15, 2.2 + k * 0.25, 1.55), (0.03, 0.04, 0.3), P['iron'])
A.lathe(root, "sake", [(0.0, 0.0), (0.09, 0.0), (0.11, 0.12), (0.05, 0.25), (0.03, 0.32), (0.0, 0.32)], K.mat("M_ceramic_white", (0.88, 0.86, 0.80), rough=0.4),
        segs=10, center=(1.9, 5.5, 0.0))
o = K.cyl(root, "cup", (1.65, 5.3, 0.03), 0.04, 0.05, K.mat("M_ceramic_white", (0.88, 0.86, 0.80)), segs=10, axis='X')
# duvar mum oyuğu
K.box(root, "niche", (0.0, D - 0.15, 1.5), (0.5, 0.3, 0.05), P['rock3'])
AK.candle(root, "cand_n", (0.0, D - 0.2, 1.53), P)
cams = [((0.0, 0.4, 1.6), (0.0, 5.0, 0.8), 18), ((-1.8, 5.4, 1.7), (1.8, 2.0, 1.0), 18), ((1.6, 1.0, 1.6), (-1.6, 4.6, 0.4), 18)]
lights = [((1.0, 4.5, 0.8), 30, (1.0, 0.7, 0.4)), ((0.0, D - 0.5, 1.8), 25, (1.0, 0.7, 0.4)), ((0, 2.5, 2.5), 40, (0.7, 0.75, 0.9))]
I.finish_interior(root, NAME, W, D, H, None, cams=cams, lights=lights, ambient=(0.55, 0.58, 0.7), amb_strength=0.7, res=(1280, 720))
V.info(root, NAME, (0.0, 0.0, 0.0), "oda %.0fx%.0fx%.0f kapi=esik ortasi" % (W, D, H))
