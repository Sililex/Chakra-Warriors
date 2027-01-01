"""Saksı + bonsai kümesi: sırlı dikdörtgen bonsai saksısı (ayaklı) içinde kıvrık gövdeli çam bonsai (dal + yaprak
yastıkları), yuvarlak toprak saksıda top çalı, uzun ahşap saksı kutusunda küçük çalılar, arkada bambu çit parçası
(3 kazık, 2 yatay kuşak, dikey bambular, siyah ip bağları; kazıklar yere gömülü). Her saksıda toprak yüzeyi + taban
delikli ayak (drenaj). Kaynak: refs/konoha_kat/shop_Yamanakas_flower_shop.PNG (dükkân önü saksılar), Konoha ev önleri.
Orijin = küme zemin ortası. Çarpışma: saksılar + çit (-col); yapraklar yok.
"""
import sys, os, math, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh
import asset_kit as K
import _prop_anim as A
from mathutils import Vector as V

NAME = "planter_bonsai"
K.reset()
root = K.root(NAME)
m_glaze = K.mat("M_ceramic_blue", (0.25, 0.38, 0.52), rough=0.25)
m_clay = K.mat("M_clay", (0.62, 0.45, 0.32))
m_soil = K.mat("M_soil", (0.25, 0.18, 0.12))
m_bark = K.mat("M_bark", (0.33, 0.25, 0.18))
m_pine = K.mat("M_leaf_pine", (0.22, 0.42, 0.25), rough=0.8)
m_leaf = K.mat("M_leaf_green", (0.35, 0.58, 0.28), rough=0.8)
m_wood = K.mat("M_wood_mid", (0.48, 0.34, 0.22))
m_bamboo = K.mat("M_bamboo", (0.72, 0.66, 0.40), rough=0.5)
m_rope = K.mat("M_rope_black", (0.08, 0.07, 0.07))
m_pebble = K.mat("M_stone", (0.58, 0.56, 0.52))

def blob(name, c, r, mat, squash=(1, 1, 1), seed=0, sub=1):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=sub, radius=r, location=(0, 0, 0))
    o = bpy.context.object
    rnd = random.Random(seed)
    for v in o.data.vertices:
        v.co = V((v.co.x * squash[0], v.co.y * squash[1], v.co.z * squash[2])) * rnd.uniform(0.85, 1.12)
    for c_ in o.users_collection:
        c_.objects.unlink(o)
    o.name = name; o.location = c; o.data.materials.append(mat); K._link(o, root)
    return o

# 1) bonsai saksısı (dikdörtgen, 4 küçük ayak) + toprak + çakıl
BX, BY = -0.45, -0.1
K.box(root, "bpot", (BX, BY, 0.16), (0.6, 0.4, 0.2), m_glaze, col=True)
K.box(root, "bpot_rim", (BX, BY, 0.265), (0.64, 0.44, 0.03), m_glaze)
for sx in (-1, 1):
    for sy in (-1, 1):
        K.box(root, "bfoot%d%d" % (sx, sy), (BX + sx * 0.24, BY + sy * 0.15, 0.03), (0.08, 0.06, 0.06), m_glaze)
K.box(root, "bsoil", (BX, BY, 0.27), (0.56, 0.36, 0.02), m_soil)
for k in range(6):
    rnd = random.Random(k)
    blob("pebble%d" % k, (BX + rnd.uniform(-0.2, 0.2), BY + rnd.uniform(-0.13, 0.13), 0.285), 0.018, m_pebble, (1, 1, 0.6), k)
# gövde (kıvrık, uca doğru incelen) + dallar + yaprak yastıkları
trunk = [V((BX + 0.05, BY, 0.27)), V((BX + 0.12, BY, 0.4)), V((BX + 0.02, BY + 0.03, 0.55)), V((BX - 0.1, BY, 0.66)), V((BX - 0.05, BY - 0.02, 0.8))]
for i in range(len(trunk) - 1):
    r0 = 0.05 * (1 - i / len(trunk)) + 0.012
    o = A.pipe(root, "trunk%d" % i, tuple(trunk[i]), tuple(trunk[i + 1]), r0, m_bark, segs=8)
    blob("knot%d" % i, tuple(trunk[i + 1]), r0 * 1.02, m_bark, seed=i, sub=1)
br = [((BX + 0.02, BY + 0.03, 0.55), (BX + 0.28, BY + 0.05, 0.6), (BX + 0.32, BY + 0.05, 0.62), 0.11),
      ((BX - 0.1, BY, 0.66), (BX - 0.3, BY - 0.04, 0.68), (BX - 0.33, BY - 0.04, 0.7), 0.1),
      ((BX + 0.12, BY, 0.4), (BX + 0.3, BY - 0.06, 0.42), (BX + 0.34, BY - 0.06, 0.45), 0.08),
      ((BX - 0.05, BY - 0.02, 0.8), (BX - 0.05, BY - 0.02, 0.86), (BX - 0.04, BY - 0.02, 0.88), 0.13)]
for k, (a, b, pad, r) in enumerate(br):
    A.pipe(root, "branch%d" % k, a, b, 0.014, m_bark, segs=6)
    blob("pad%d" % k, pad, r, m_pine, (1.0, 0.8, 0.45), seed=10 + k, sub=2)
# 2) yuvarlak toprak saksı + top çalı
RX, RY = 0.3, -0.25
A.lathe(root, "rpot", [(0.0, 0.0), (0.13, 0.0), (0.18, 0.32), (0.2, 0.33), (0.2, 0.36), (0.17, 0.36), (0.15, 0.3), (0.0, 0.3)], m_clay, segs=16, center=(RX, RY, 0)).name = "rpot-col"
K.cyl(root, "rsoil", (RX, RY, 0.33), 0.165, 0.02, m_soil, segs=14)
for k in range(5):
    rnd = random.Random(30 + k)
    blob("shrub%d" % k, (RX + rnd.uniform(-0.08, 0.08), RY + rnd.uniform(-0.08, 0.08), 0.48 + rnd.uniform(-0.03, 0.08)), 0.14, m_leaf, (1, 1, 0.85), seed=30 + k, sub=2)
A.pipe(root, "shrub_stem", (RX, RY, 0.33), (RX, RY, 0.42), 0.015, m_bark, segs=5)
# 3) uzun ahşap saksı kutusu + 3 küçük çalı
LX, LY = 0.0, 0.45
K.box(root, "lbox", (LX, LY, 0.18), (1.1, 0.3, 0.32), m_wood, col=True)
for k in range(4):
    K.box(root, "lslat%d" % k, (LX, LY - 0.152, 0.06 + k * 0.08), (1.1, 0.008, 0.012), m_bark)
K.box(root, "lsoil", (LX, LY, 0.33), (1.04, 0.25, 0.02), m_soil)
for k in range(3):
    blob("lb%d" % k, (LX - 0.35 + k * 0.35, LY, 0.43), 0.13, m_leaf, (1.1, 0.9, 0.8), seed=50 + k, sub=2)
# 4) bambu çit parçası (arka): kazıklar 0,3 m gömülü
FY = 0.8
for k, x in enumerate((-0.9, 0.0, 0.9)):
    K.cyl(root, "fpost%d" % k, (x, FY, 0.45), 0.04, 1.2, m_bark, segs=8).name = "fpost%d-col" % k
for z in (0.3, 0.75):
    A.pipe(root, "frail%d" % int(z * 100), (-0.95, FY - 0.05, z), (0.95, FY - 0.05, z), 0.022, m_bamboo, segs=8)
for k in range(19):
    x = -0.9 + k * 0.1
    K.cyl(root, "fb%d" % k, (x, FY - 0.09, 0.5), 0.02, 0.98, m_bamboo, segs=6)
    for z in (0.3, 0.75):
        if k % 3 == 0:
            K.box(root, "tie%d_%d" % (k, int(z * 100)), (x, FY - 0.08, z), (0.05, 0.07, 0.03), m_rope)
K.bevel_all(0.005)
K.finish(root, NAME)
