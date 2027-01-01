"""Akademi salıncaklı ağacı (tek başına asset; 02_KONOHA §3 "Akademi semti: akademi + salıncaklı ağaç").
Kaynak: refs/konoha_kat/Ninja_Academy.png + Kawaki_Enters_the_Ninja_Academy_.png (akademi bahçesinde geniş taçlı yaprak
ağacı, alçak kalın yatay dalına iki iple asılı tahta oturaklı salıncak), konoha_academy.py içindeki onaylı salıncak kurgusu
(aynı yöntem: doğa ajanının hareketli tree_broadleaf_a ağacı, ip dalın kemiğine bağlı -> dal sallanınca salıncak da gider).
Mantık: iki ip dala sarılı halkadan iner (dal eğimi boyunca iki asma noktası), oturak iki kat tahta; salıncak dal ekseninde
hafif sallanır (rüzgâr / az önce kalkan çocuk), ağaç kendi rüzgâr döngüsünde. Salıncak altında ayakla aşınmış çıplak toprak
lekesi + ağaç dibinde köke yaslanmış kısa tahta bank. Ağaç 1,25 ölçekli (geniş gölge ağacı).
Orijin = gövde dibi, z=0. Çarpışma: ağaç gövdesi (ağaç glb'sinin kendi -col'u), bank; ip / oturak yok.
"""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Vector
import asset_kit as K
import big_kit as BK

K.reset()
NAME = "konoha_academy_swing_tree"
root = K.root(NAME)
G = BK.Geo(root)
m_rope = K.mat("M_rope", (0.58, 0.49, 0.35))
m_wood = K.mat("M_wood", (0.55, 0.36, 0.22))
m_wood_dk = K.mat("M_wood_dark", (0.33, 0.21, 0.13))
m_dirt = K.mat("M_soil_worn", (0.58, 0.47, 0.33))
SC = 1.25
TREE = os.path.join(K.ROOT_DIR, "_tmp", "assets", "glb", "tree_broadleaf_a.glb")
tree, rig = BK.import_tree(root, NAME, TREE, (0.0, 0.0, 0.0), rot_z=0.0, scale=SC)
bl = rig.data.bones["low"]
dvec = bl.tail_local - bl.head_local
tree.rotation_euler = (0, 0, -math.atan2(dvec.y, dvec.x))       # alçak dal +X'e
bpy.context.view_layer.update()
hp = BK.bone_point(rig, "low", 0.72)
w0 = (rig.matrix_world.to_3x3() @ dvec)
slope = w0.z / math.hypot(w0.x, w0.y)
pv = BK.hang_from_bone(root, rig, "low", "swing_pivot", hp)
SEAT = 0.55
GS = BK.Geo(pv)
for dx in (-0.5, 0.5):
    top = dx * slope
    L = hp.z + top - SEAT
    GS.cyl(m_rope, (dx, 0, top - L / 2), 0.03, L, segs=6)
    GS.cyl(m_rope, (dx, 0, top), 0.13 * SC, 0.12, segs=10, axis='X')
    GS.cyl(m_rope, (dx, 0, SEAT - hp.z + 0.02), 0.045, 0.1, segs=6)          # oturak altı düğüm
GS.box(m_wood, (0, 0, SEAT - hp.z), (1.4, 0.45, 0.07))
GS.box(m_wood_dk, (0, 0, SEAT - hp.z - 0.07), (1.2, 0.35, 0.07))
GS.flush()
# aşınmış toprak (salıncak altı, salınım yönünde uzun) + ağaç dibinde bank
G.cyl(m_dirt, (hp.x, hp.y, 0.01), 1.0, 0.02, segs=14)
for k, dy in enumerate((-1.1, 1.1)):
    G.cyl(m_dirt, (hp.x, hp.y + dy, 0.012), 0.55, 0.02, segs=10)
BX, BY = -1.9, -1.2
G.box(m_wood, (BX, BY, 0.42), (1.6, 0.38, 0.06), rot=(0, 0, 0.5), col=True)
for sx in (-0.6, 0.6):
    c = Vector((BX, BY, 0)) + Vector((math.cos(0.5), math.sin(0.5), 0)) * sx
    G.box(m_wood_dk, (c.x, c.y, 0.2), (0.08, 0.32, 0.4), rot=(0, 0, 0.5))
G.flush()
BK.loop_anim(NAME, [(pv, 'X', 7.0, 1, 0.0)], seconds=3.0)
BK.bevel_big(root, 0.03)
BK.eval_tris(root)
K.finish(root, NAME, video=False)
BK.export_loop(root, NAME)
