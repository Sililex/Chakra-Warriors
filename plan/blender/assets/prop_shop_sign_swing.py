"""Asılı dükkân levhası: direk + kol, koldan iki zincirle asılı ahşap levha (çerçeveli, kâse + çubuk amblemi = yemek dükkânı).
Levha kol ekseni çevresinde sarkaç gibi salınır (zincir üst uçları kol ekseninde kalır -> kopma yok). 4 sn döngü.
Kaynak: refs/konoha_kat/shop_Ichiraku_Ramen.png (sağdaki kolla asılı tabela), shop_Dango_Shop.png (ahşap levhalar).
Orijin = direk dibi. Çarpışma: direk + ayak (-col); levha / zincir yok.
"""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh
import asset_kit as K
import _prop_anim as A
from mathutils import Vector

NAME = "shop_sign_swing"
N = 240
K.reset()
root = K.root(NAME)
m_wood = K.mat("M_wood_dark", (0.36, 0.24, 0.15))
m_board = K.mat("M_wood_light", (0.70, 0.55, 0.36))
m_paint = K.mat("M_paint_dark", (0.18, 0.14, 0.12), rough=0.6)
m_red = K.mat("M_paint_red", (0.80, 0.12, 0.10), rough=0.3)
m_iron = K.mat("M_metal_dark", (0.22, 0.22, 0.24), rough=0.5, metal=0.6)
m_stone = K.mat("M_stone", (0.52, 0.49, 0.45))

H = 2.9
K.box(root, "foot", (0, 0, 0.08), (0.34, 0.34, 0.16), m_stone, col=True)
K.box(root, "post", (0, 0, H / 2), (0.12, 0.12, H), m_wood, col=True)
K.box(root, "post_cap", (0, 0, H + 0.03), (0.16, 0.16, 0.05), m_wood)
ARM = 1.05
AZ = H - 0.12
K.box(root, "arm", (ARM / 2, 0, AZ + 0.05), (ARM + 0.06, 0.08, 0.1), m_wood)
A.pipe(root, "brace", (0.0, 0, AZ - 0.42), (0.42, 0, AZ), 0.025, m_wood, segs=6)
K.bevel_all(0.01)
EYE = [0.3, 0.9]
for x in EYE:   # kolun altında göz civatası
    bpy.ops.mesh.primitive_torus_add(major_radius=0.02, minor_radius=0.005, major_segments=8, minor_segments=4, location=(x, 0, AZ - 0.02), rotation=(math.pi / 2, 0, 0))
    t = bpy.context.object
    for c_ in t.users_collection:
        c_.objects.unlink(t)
    t.name = "eye%d" % int(x * 10); t.data.materials.append(m_iron); K._link(t, root)

BW, BH, BT = 0.8, 0.46, 0.045
BZ = AZ - 0.04 - 0.32 - BH / 2      # levha merkezi
BX = 0.6
parts = []
parts.append(K.box(root, "board", (BX, 0, BZ), (BW, BT, BH), m_board))
for (cx, cz, sx, sz) in ((BX, BZ + BH / 2 - 0.02, BW, 0.04), (BX, BZ - BH / 2 + 0.02, BW, 0.04), (BX - BW / 2 + 0.02, BZ, 0.04, BH), (BX + BW / 2 - 0.02, BZ, 0.04, BH)):
    parts.append(K.box(root, "frame%.2f%.2f" % (cx, cz), (cx, 0, cz), (sx, BT + 0.02, sz), m_wood))
for side in (-1, 1):   # iki yüzde amblem: kırmızı kâse + iki koyu çubuk
    y = side * (BT / 2 + 0.006)
    bowl = A.lathe(root, "bowl%d" % side, [(0.0, -0.09), (0.11, -0.07), (0.15, 0.0), (0.0, 0.0)], m_red, segs=16, smooth=False)
    bowl.scale = (1, 0.05, 1); bowl.location = (BX, y, BZ - 0.02)
    bpy.context.view_layer.update()
    parts.append(bowl)
    for k, ang in enumerate((0.5, 0.7)):
        parts.append(A.pipe(root, "stick%d%d" % (side, k), (BX - 0.02 + 0.04 * k, y, BZ - 0.01), (BX + 0.08 + 0.06 * k + 0.14 * math.cos(ang), y, BZ + 0.14 * math.sin(ang) + 0.08), 0.007, m_paint, segs=5))
for x in EYE:
    parts.append(A.chain_links(root, "chain%d" % int(x * 10), (x, 0, AZ - 0.04), (x, 0, BZ + BH / 2 + 0.01), m_iron, link=0.06, r=0.005))
    parts.append(K.box(root, "clip%d" % int(x * 10), (x, 0, BZ + BH / 2 + 0.02), (0.05, BT + 0.03, 0.03), m_iron))
sign = A.merge(root, "sign", parts)

rig = A.Rig(root, NAME)
rig.bone("swing", (0, 0, AZ - 0.02), (0.3, 0, AZ - 0.02), roll_z=(0, 0, 1))   # yerel Y = kol ekseni (X)
rig.done()
rig.bind_rigid(sign, "swing")

def pose(f, ph):
    ry = math.radians(5) * math.sin(ph) + math.radians(1.5) * math.sin(3 * ph + 0.6)
    return {"swing": (0, ry, 0)}

rig.animate(N, pose)
A.finish_anim(root, NAME, rig, N, check_frames=(0, 60, 120, 180, 240), view=(70, 8), zoom=0.7)
