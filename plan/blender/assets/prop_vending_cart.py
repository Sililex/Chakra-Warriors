"""Yatai (seyyar yemek arabası): iki büyük tahta tekerlek tek dingilde (dingil gövde altındaki yataklardan geçer),
itme kolları (iki sap + tutma çubuğu) + sap ucunda katlanır destek ayağı (araba durunca düz durur), tezgâh, dört dikme
üstünde kiremit renkli tente çatı, önde noren, köşede fener, içte kömür ocağı (shichirin) üstünde kapaklı et suyu tenceresi,
ikinci tencere, üst üste kâseler, kepçe. Kaynak: refs/konoha_kat/shop_Ichiraku_Ramen.png (tezgâh, noren, fener),
Japon yatai düzeni. Orijin = araba ortası zemin. Çarpışma: gövde + tekerlekler sade kutu (-colonly).
"""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import asset_kit as K
import _prop_anim as A
from mathutils import Vector

NAME = "vending_cart"
K.reset()
root = K.root(NAME)
m_wood = K.mat("M_wood_mid", (0.48, 0.34, 0.22))
m_dark = K.mat("M_wood_dark", (0.36, 0.24, 0.15))
m_light = K.mat("M_wood_light", (0.70, 0.55, 0.36))
m_roof = K.mat("M_roof_tile", (0.72, 0.38, 0.22))
m_iron = K.mat("M_metal_dark", (0.22, 0.22, 0.24), rough=0.5, metal=0.6)
m_pot = K.mat("M_metal_pot", (0.62, 0.62, 0.60), rough=0.3, metal=0.8)
m_cloth = K.mat("M_cloth_cream", (0.94, 0.90, 0.80), rough=0.95)
m_red = K.mat("M_cloth_red", (0.78, 0.12, 0.10), rough=0.95)
m_paper = K.mat("M_paper_red_glow", (0.78, 0.07, 0.05), rough=0.7, emit=(0.62, 0.10, 0.04))
m_cap = K.mat("M_lacquer_black", (0.08, 0.07, 0.07), rough=0.4)
m_bowl = K.mat("M_ceramic_white", (0.92, 0.90, 0.85), rough=0.3)
m_coal = K.mat("M_coal_glow", (0.30, 0.10, 0.05), emit=(0.8, 0.25, 0.05))
m_clay = K.mat("M_clay", (0.62, 0.45, 0.32))

L, Wd = 1.7, 0.85
WR = 0.42                       # tekerlek yarıçapı
BZ0 = WR + 0.02                 # gövde altı
CZ = 0.95                       # tezgâh yüksekliği
# gövde (kasa): taban + yanlar
K.box(root, "body", (0, 0, (BZ0 + CZ) / 2), (L, Wd, CZ - BZ0), m_wood)
for k in range(5):   # yan tahta çıtaları
    z = BZ0 + 0.05 + k * (CZ - BZ0 - 0.1) / 4
    for sy in (-1, 1):
        K.box(root, "plank%d%d" % (k, sy), (0, sy * (Wd / 2 + 0.006), z), (L - 0.04, 0.012, 0.015), m_dark)
K.box(root, "counter", (0, -0.08, CZ + 0.02), (L + 0.1, Wd + 0.25, 0.04), m_light)
# dingil yatakları + dingil + tekerlekler (tekerlek gövdenin yanında, dingil gövde altından geçer)
AXZ = WR
for sx in (-1, 1):
    K.box(root, "bearing%d" % sx, (0.1, sx * (Wd / 2 - 0.05), BZ0 - 0.04), (0.14, 0.12, 0.1), m_dark)
K.cyl(root, "axle", (0.1, 0, AXZ), 0.035, Wd + 0.36, m_iron, segs=10, axis='Y')
for sy in (-1, 1):
    y = sy * (Wd / 2 + 0.12)
    import bmesh
    def wring(name, r0, r1, hw, mat):
        bm = bmesh.new(); seg = 20; ring = []
        for rr, dy in ((r0, -hw), (r1, -hw), (r1, hw), (r0, hw)):
            ring.append([bm.verts.new((0.1 + rr * math.cos(2 * math.pi * k / seg), y + dy, AXZ + rr * math.sin(2 * math.pi * k / seg))) for k in range(seg)])
        for k in range(seg):
            for q in range(4):
                bm.faces.new([ring[q][k], ring[q][(k + 1) % seg], ring[(q + 1) % 4][(k + 1) % seg], ring[(q + 1) % 4][k]])
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        K.mesh_obj(root, name, bm, mat)
    wring("rim%d" % sy, WR - 0.07, WR - 0.004, 0.035, m_dark)
    wring("tire%d" % sy, WR - 0.006, WR + 0.012, 0.03, m_iron)   # demir şerit lastik
    K.cyl(root, "hub%d" % sy, (0.1, y, AXZ), 0.07, 0.14, m_dark, segs=10, axis='Y')
    K.cyl(root, "pin%d" % sy, (0.1, y + sy * 0.08, AXZ), 0.025, 0.04, m_iron, segs=8, axis='Y')
    for k in range(8):
        a = 2 * math.pi * k / 8
        K.box(root, "spoke%d_%d" % (sy, k), (0.1 + math.cos(a) * WR / 2, y, AXZ + math.sin(a) * WR / 2), (WR - 0.06, 0.04, 0.035), m_wood, rot=(0, -a, 0))
# itme kolları (-X ucunda) + tutma çubuğu + destek ayağı
for sy in (-1, 1):
    A.pipe(root, "shaft%d" % sy, (L / 2 - 0.1, sy * 0.33, BZ0 + 0.05), (-L / 2 - 0.85, sy * 0.33, 0.78), 0.03, m_dark, segs=6)
A.pipe(root, "grip", (-L / 2 - 0.82, -0.38, 0.775), (-L / 2 - 0.82, 0.38, 0.775), 0.025, m_light, segs=8)
for sy in (-1, 1):
    A.pipe(root, "stand%d" % sy, (-L / 2 - 0.35, sy * 0.33, 0.62), (-L / 2 - 0.4, sy * 0.33, 0.0), 0.025, m_dark, segs=6)
A.pipe(root, "stand_x", (-L / 2 - 0.39, -0.33, 0.1), (-L / 2 - 0.39, 0.33, 0.1), 0.02, m_dark, segs=6)
# tente çatı: 4 dikme + çatı tahtası + kenar bandı
RZ = 2.15
for sx in (-1, 1):
    for sy in (-1, 1):
        K.box(root, "rpost%d%d" % (sx, sy), (sx * (L / 2 - 0.05), sy * (Wd / 2 - 0.05), (CZ + RZ) / 2), (0.06, 0.06, RZ - CZ), m_dark)
K.box(root, "roof_l", (0, -0.32, RZ + 0.09), (L + 0.4, 0.75, 0.04), m_roof, rot=(0.22, 0, 0))
K.box(root, "roof_r", (0, 0.32, RZ + 0.09), (L + 0.4, 0.75, 0.04), m_roof, rot=(-0.22, 0, 0))
K.box(root, "ridge", (0, 0, RZ + 0.18), (L + 0.42, 0.08, 0.06), m_dark)
for k in range(9):
    x = -L / 2 - 0.15 + k * (L + 0.3) / 8
    for sy in (-1, 1):
        K.box(root, "seam%d%d" % (k, sy), (x, sy * 0.32, RZ + 0.115), (0.02, 0.75, 0.012), m_dark, rot=(-sy * 0.22, 0, 0))
K.box(root, "beam_f", (0, -(Wd / 2 - 0.05), RZ - 0.03), (L, 0.06, 0.06), m_dark)
# önde noren (4 şerit, sabit)
for k in range(4):
    x = -L / 2 + 0.1 + (k + 0.5) * (L - 0.2) / 4
    K.box(root, "noren%d" % k, (x, -(Wd / 2 - 0.01), RZ - 0.28), ((L - 0.2) / 4 - 0.02, 0.008, 0.46), m_cloth)
    K.box(root, "noren_band%d" % k, (x, -(Wd / 2 - 0.015), RZ - 0.1), ((L - 0.2) / 4 - 0.02, 0.01, 0.05), m_red)
# köşe feneri (kancalı)
lant = A.chochin(root, "lant", (L / 2 + 0.05, -(Wd / 2) - 0.02, RZ - 0.08), 0.36, 0.13, m_paper, m_cap, ribs=8, segs=14)
A.pipe(root, "lant_hook", (L / 2 - 0.05, -(Wd / 2 - 0.05), RZ - 0.03), (L / 2 + 0.05, -(Wd / 2) - 0.02, RZ - 0.08), 0.006, m_iron, segs=4)
# tezgâh içi: ocak (kil shichirin + kor), tencere, kâseler
PX = 0.35
A.lathe(root, "stove", [(0.16, CZ + 0.04), (0.18, CZ + 0.2), (0.15, CZ + 0.22), (0.13, CZ + 0.18), (0.0, CZ + 0.18)], m_clay, segs=14, center=(PX, 0.05, 0))
K.box(root, "stove_door", (PX, 0.05 - 0.165, CZ + 0.1), (0.1, 0.02, 0.07), m_coal)
A.lathe(root, "pot", [(0.0, CZ + 0.22), (0.2, CZ + 0.22), (0.21, CZ + 0.52), (0.19, CZ + 0.52), (0.19, CZ + 0.25), (0.0, CZ + 0.25)], m_pot, segs=18, center=(PX, 0.05, 0))
A.lathe(root, "pot_lid", [(0.21, CZ + 0.52), (0.15, CZ + 0.56), (0.0, CZ + 0.57)], m_pot, segs=18, center=(PX, 0.05, 0))
K.cyl(root, "lid_knob", (PX, 0.05, CZ + 0.59), 0.03, 0.04, m_dark, segs=8)
for sy in (-1, 1):
    K.box(root, "pot_handle%d" % sy, (PX, 0.05 + sy * 0.22, CZ + 0.47), (0.08, 0.03, 0.025), m_iron)
A.lathe(root, "pot2", [(0.0, CZ + 0.04), (0.14, CZ + 0.04), (0.15, CZ + 0.28), (0.13, CZ + 0.28), (0.13, CZ + 0.06), (0.0, CZ + 0.06)], m_pot, segs=16, center=(-0.25, 0.1, 0))
for k in range(4):
    A.lathe(root, "bowl%d" % k, [(0.0, 0.0), (0.05, 0.0), (0.09, 0.06), (0.085, 0.065), (0.0, 0.01)], m_bowl, segs=12, center=(-0.6, -0.3, CZ + 0.04 + k * 0.035))
A.pipe(root, "ladle", (-0.25, 0.1, CZ + 0.2), (-0.1, 0.25, CZ + 0.55), 0.008, m_dark, segs=5)
K.box(root, "body_c", (0.0, 0, (CZ + 0.1) / 2), (L + 0.2, Wd + 0.4, CZ + 0.1), m_wood).name = "body-colonly"
K.box(root, "shaft_c", (-L / 2 - 0.45, 0, 0.45), (0.9, 0.8, 0.9), m_wood).name = "shafts-colonly"
K.bevel_all(0.006)
K.finish(root, NAME)
