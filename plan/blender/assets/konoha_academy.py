"""Konoha Ninja Akademisi.
Kaynak: refs/konoha_kat/Ninja_Academy.png (ana açı: köşede beyaz tambur, pembe kat bantları, turuncu kiremit saçaklar,
önde pembe giriş bloğu + iki yana inen turuncu çatı, üstte kemerli yaprak levhası + kırmızı 忍 dairesi, kırmızı çift kapı;
sağa uzanan 3 katlı beyaz sınıf kanadı, her katta pembe bant + turuncu saçak, çatıda su tankları + korkuluk; solda
salıncaklı büyük ağaç ve arkasında yüksek duvar), refs/konoha/Academy.png (arka plan kule).
Plan: L kanat (sağa sınıf kanadı, arkaya ikinci kanat), sınıf kanadı önünde revak, solda ders bahçesi + salıncaklı ağaç.
Orijin = giriş kapısı önü zemin; giriş -Y.
"""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import asset_kit as K
import big_kit as BK
from mathutils import Vector

NAME = "konoha_academy"
K.reset()
root = K.root(NAME)
G = BK.Geo(root)
m_white = K.mat("M_plaster_white", (0.93, 0.93, 0.91))
m_pink = K.mat("M_plaster_pink", (0.86, 0.50, 0.55))
m_pink_d = K.mat("M_plaster_pink_dark", (0.66, 0.34, 0.40))
m_tile = K.mat("M_roof_tile_orange", (0.97, 0.60, 0.20))
m_rib = K.mat("M_roof_tile_orange_rib", (0.82, 0.43, 0.13))
m_red = K.mat("M_paint_red", (0.86, 0.20, 0.22))
m_green = K.mat("M_paint_green", (0.22, 0.62, 0.30))
m_glass = K.mat("M_glass_blue", (0.45, 0.70, 0.86), rough=0.3)
m_frame = K.mat("M_trim_grey", (0.70, 0.72, 0.75))
m_ink = K.mat("M_ink", (0.15, 0.10, 0.10))
m_sign = K.mat("M_sign_pale", (0.80, 0.88, 0.92))
m_metal = K.mat("M_metal_pipe", (0.70, 0.71, 0.74), rough=0.5, metal=0.3)
m_sand = K.mat("M_ground_sand", (0.86, 0.76, 0.52))
m_wallb = K.mat("M_plaster_brown", (0.66, 0.45, 0.30))
m_bark = K.mat("M_bark", (0.36, 0.25, 0.17))
m_leaf = K.mat("M_leaf", (0.25, 0.52, 0.22))
m_leaf2 = K.mat("M_leaf_light", (0.36, 0.64, 0.28))
m_wood = K.mat("M_wood", (0.45, 0.33, 0.22))
m_rope = K.mat("M_rope", (0.30, 0.25, 0.20))

# ------------------------------------------------------------------ köşe tamburu
CX, CY = 0.0, 9.5
G.lathe(m_white, CX, CY, [(0, 0), (7.5, 0), (7.5, 5.6), (0, 5.6)], segs=48, col=True)
G.lathe(m_tile, CX, CY, [(7.0, 6.2), (9.2, 5.45), (9.2, 5.2), (7.0, 5.2)], segs=56, col=True)
G.skirt_ribs(m_rib, CX, CY, 7.4, 6.05, 9.2, 5.45, 80, w=0.15, h=0.08)
G.lathe(m_pink, CX, CY, [(0, 6.0), (8.4, 6.0), (8.4, 8.4), (0, 8.4)], segs=48, col=True)   # pembe bant (dikey tahta)
for i in range(72):
    a = 2 * math.pi * i / 72
    G.obox(m_pink_d, (CX + 8.43 * math.cos(a), CY + 8.43 * math.sin(a), 7.2), (-math.sin(a), math.cos(a), 0), (0, 0, 1), (0.08, 2.3, 0.06))
G.lathe(m_tile, CX, CY, [(6.4, 9.3), (9.0, 8.45), (9.0, 8.2), (6.4, 8.2)], segs=56, col=True)
G.skirt_ribs(m_rib, CX, CY, 6.8, 9.15, 9.0, 8.45, 80, w=0.15, h=0.08)
G.lathe(m_white, CX, CY, [(0, 8.3), (6.6, 8.3), (6.6, 12.6), (0, 12.6)], segs=48, col=True)
G.lathe(m_pink, CX, CY, [(0, 12.4), (7.1, 12.4), (7.1, 13.7), (0, 13.7)], segs=48, col=True)
for i in range(60):
    a = 2 * math.pi * i / 60
    G.obox(m_pink_d, (CX + 7.13 * math.cos(a), CY + 7.13 * math.sin(a), 13.05), (-math.sin(a), math.cos(a), 0), (0, 0, 1), (0.08, 1.2, 0.06))
G.lathe(m_tile, CX, CY, [(5.6, 14.7), (7.8, 13.75), (7.8, 13.5), (5.6, 13.5)], segs=56, col=True)
G.skirt_ribs(m_rib, CX, CY, 6.0, 14.5, 7.8, 13.75, 70, w=0.15, h=0.08)
G.lathe(m_white, CX, CY, [(0, 13.6), (5.7, 13.6), (5.7, 15.2), (0, 15.2)], segs=40, col=True)
G.lathe(m_pink_d, CX, CY, [(5.2, 15.1), (5.8, 15.1), (5.8, 15.5), (5.2, 15.5)], segs=40, col=True)
for i in range(18):
    a = 2 * math.pi * (i + 0.25) / 18
    if math.sin(a) > -0.3 or True:
        G.curved_window(m_glass, None, CX, CY, 7.5, a, 3.6, 0.45, 0.45)
    G.curved_window(m_glass, None, CX, CY, 6.6, a + 0.1, 10.6, 0.45, 0.45)
    if i % 2:
        G.curved_window(m_glass, None, CX, CY, 6.6, a - 0.08, 11.3, 0.45, 0.45)
# tambur üstünde kıvrılan pembe borular (kaynakta duvardan sarkan borular)
for a0, x_off in ((-1.15, 0.0), (-0.35, 0.0)):
    pts = []
    for k in range(9):
        z = 8.3 - k * 1.0
        a = a0 + 0.05 * math.sin(k * 1.3)
        pts.append((CX + 7.66 * math.cos(a), CY + 7.66 * math.sin(a), max(z, 0.1)))
    G.tube(m_pink_d, pts, 0.11, segs=6)

# ------------------------------------------------------------------ giriş bloğu (pembe) + levhalar
EY0, EY1 = 0.6, 4.6
G.box(m_pink, (0, (EY0 + EY1) / 2, 2.2), (7.6, EY1 - EY0, 4.4), col=True)
G.roof(m_tile, m_rib, 0, (EY0 + EY1) / 2, 4.4, 7.6, EY1 - EY0, 1.3, ov=0.5, kind='gable', axis='Y', rib=0.45, rib_w=0.15, rib_h=0.08)
G.box(m_red, (0, EY0 - 0.02, 1.5), (2.3, 0.12, 3.0))                      # kırmızı çift kapı
G.box(m_pink_d, (0, EY0 - 0.09, 1.5), (0.06, 0.06, 3.0))
for dx in (-1.25, 1.25):
    G.box(m_pink_d, (dx, EY0 - 0.08, 1.6), (0.18, 0.2, 3.2))
G.box(m_pink_d, (0, EY0 - 0.08, 3.25), (2.7, 0.2, 0.2))
G.box(m_pink_d, (0, EY0 - 0.06, 3.9), (1.0, 0.12, 0.6))                    # kapı üstü küçük pano
for dx in (-2.8, -2.2, 2.2, 2.8):
    G.box(m_ink, (dx, EY0 - 0.02, 3.3), (0.22, 0.08, 0.22))                # küçük delik pencereler
# kırmızı 忍 dairesi (yeşil çember) + üstte kemerli yaprak levhası
fy = EY0 - 0.35
G.cyl(m_green, (0, fy, 5.5), 1.35, 0.3, segs=28, axis='Y', col=True)
G.cyl(m_red, (0, fy - 0.12, 5.5), 1.0, 0.2, segs=28, axis='Y')
for p0, p1, w in [((-0.05, 0.62), (0.35, 0.3), 0.14), ((-0.45, 0.25), (0.45, 0.25), 0.14), ((0.1, 0.4), (0.05, -0.05), 0.14),
                  ((-0.6, -0.55), (-0.45, -0.15), 0.12), ((-0.25, -0.2), (0.25, -0.6), 0.12), ((0.35, -0.2), (0.55, -0.45), 0.12)]:
    G.stroke(m_ink, (0, fy - 0.23, 5.5), (1, 0, 0), (0, 0, 1), (0, -1, 0), p0, p1, w, 0.05)
G.box(m_white, (0, fy - 0.05, 6.95), (2.3, 0.24, 0.55))                    # yazı şeridi
for k in range(6):
    G.box(m_red, (-0.85 + k * 0.34, fy - 0.19, 6.95), (0.2, 0.05, 0.3))
G.box(m_sign, (0, fy, 8.1), (2.0, 0.3, 1.8), col=True)
G.cyl(m_sign, (0, fy, 9.0), 1.0, 0.3, segs=20, axis='Y', col=True)
G.box(m_frame, (0, fy + 0.03, 8.4), (2.2, 0.3, 2.6))
sp = []
for k in range(30):                                                     # yaprak sarmalı (kabartma)
    t = k / 29
    ang = 0.6 + t * 2 * math.pi * 1.15
    r = 0.12 + 0.48 * t
    sp.append((0.05 * 0 + r * math.cos(ang), fy - 0.2, 8.55 + r * math.sin(ang)))
G.tube(m_ink, sp, 0.05, segs=5)
G.tube(m_ink, [sp[-1], (-0.75, fy - 0.2, 8.0)], 0.05, segs=5)
G.tube(m_ink, [(0.15, fy - 0.2, 9.15), (0.55, fy - 0.2, 9.35), (0.2, fy - 0.2, 8.7)], 0.05, segs=5)
G.box(m_pink_d, (0, fy + 0.35, 6.2), (0.4, 0.5, 3.6))                      # levha taşıyıcı

# ------------------------------------------------------------------ sınıf kanadı A (sağa), 3 kat + revak
AX0, AX1, AY0, AY1 = 6.5, 34.0, 3.2, 15.2
FH = 3.6
G.box(m_white, ((AX0 + AX1) / 2, (AY0 + AY1) / 2, 3 * FH / 2 + 0.3), (AX1 - AX0, AY1 - AY0, 3 * FH + 0.6), col=True)
for fl in range(3):
    zb = FH * (fl + 1)
    # kat bandı (pembe) + turuncu saçak
    G.box(m_pink, ((AX0 + AX1) / 2, AY0 - 0.25, zb - 0.1), (AX1 - AX0 + 0.4, 0.5, 0.8), col=True)
    G.box(m_pink, (AX1 + 0.25, (AY0 + AY1) / 2, zb - 0.1), (0.5, AY1 - AY0 + 0.5, 0.8))
    dep = 2.9 if fl == 0 else 1.3
    G.roof(m_tile, m_rib, (AX0 + AX1) / 2, AY0 - 0.5 - dep / 2, zb - 0.55, AX1 - AX0 + 0.6, dep, 0.55, ov=0.0, kind='shed',
           shed_dir='-Y', rib=0.5, rib_w=0.15, rib_h=0.08, thick=0.2)
    # pencereler (ön + arka)
    for k in range(10):
        x = AX0 + 1.6 + k * 2.7
        z = FH * fl + 1.9
        if fl == 0 and k in (4,):
            G.box(m_glass, (x, AY0 - 0.02, 1.35), (1.6, 0.1, 2.5))              # yan kapı
            continue
        G.flat_window(m_glass, m_frame, (x, AY0, z), 1.05, 0.95, '-Y', frame=0.08, mull=1)
        G.flat_window(m_glass, m_frame, (x, AY1, z), 1.05, 0.95, '+Y', frame=0.08, mull=1)
    for k in range(3):
        G.flat_window(m_glass, m_frame, (AX1, AY0 + 2.5 + k * 3.5, FH * fl + 1.9), 1.0, 0.9, '+X', frame=0.08)
# revak direkleri (ön saçağın altı, gölgeli yol)
for k in range(9):
    x = AX0 + 1.0 + k * 3.3
    G.box(m_pink_d, (x, AY0 - 3.2, 1.6), (0.3, 0.3, 3.2), col=True)
G.box(m_pink_d, ((AX0 + AX1) / 2, AY0 - 3.2, 3.15), (AX1 - AX0, 0.3, 0.25))
G.box(m_frame, ((AX0 + AX1) / 2, AY0 - 1.5, 0.06), (AX1 - AX0, 3.8, 0.12), col=True)   # revak tabanı
# çatı: korkuluk + su tankları
ZR = 3 * FH + 0.6
G.box(m_pink_d, ((AX0 + AX1) / 2, AY0 + 0.1, ZR + 0.3), (AX1 - AX0, 0.2, 0.6), col=True)
G.box(m_pink_d, ((AX0 + AX1) / 2, AY1 - 0.1, ZR + 0.3), (AX1 - AX0, 0.2, 0.6), col=True)
G.box(m_pink_d, (AX1 - 0.1, (AY0 + AY1) / 2, ZR + 0.3), (0.2, AY1 - AY0, 0.6), col=True)
for k in range(11):
    x = AX0 + 4 + k * 2.6
    G.cyl(m_metal, (x, AY0 + 0.15, ZR + 1.1), 0.05, 1.0, segs=6)
G.tube(m_metal, [(AX0 + 4, AY0 + 0.15, ZR + 1.55), (AX1 - 0.4, AY0 + 0.15, ZR + 1.55)], 0.06, segs=6)
for x, y, r, h in ((26.0, 9.0, 1.8, 3.2), (30.5, 11.5, 1.5, 2.6), (13.0, 11.0, 1.4, 2.4)):
    G.cyl(m_white, (x, y, ZR + h / 2), r, h, segs=20, col=True)
    G.lathe(m_frame, x, y, [(0, ZR + h), (r + 0.05, ZR + h), (r * 0.5, ZR + h + 0.6), (0, ZR + h + 0.7)], segs=20, col=True)
    G.ring_band(m_frame, x, y, r, ZR + h * 0.5, ZR + h * 0.5 + 0.15, depth=0.06, segs=20)

# ------------------------------------------------------------------ kanat B (arkaya, avluya bakan), 2 kat
BX0, BX1, BY0, BY1 = -7.5, 4.5, 15.5, 36.0
G.box(m_white, ((BX0 + BX1) / 2, (BY0 + BY1) / 2, 2 * FH / 2 + 0.3), (BX1 - BX0, BY1 - BY0, 2 * FH + 0.6), col=True)
for fl in range(2):
    zb = FH * (fl + 1)
    G.box(m_pink, (BX0 - 0.25, (BY0 + BY1) / 2, zb - 0.1), (0.5, BY1 - BY0 + 0.4, 0.8), col=True)
    G.box(m_pink, ((BX0 + BX1) / 2, BY1 + 0.25, zb - 0.1), (BX1 - BX0 + 0.5, 0.5, 0.8))
    G.roof(m_tile, m_rib, BX0 - 0.5 - 0.65, (BY0 + BY1) / 2, zb - 0.55, 1.3, BY1 - BY0 + 0.6, 0.55, ov=0.0, kind='gable',
           axis='Y', rib=0.5, rib_w=0.15, rib_h=0.08, thick=0.2) if False else None
    # sol yüze tek eğimli saçak (X'e göre): ince kutu eğimli
    G.obox(m_tile, (BX0 - 0.75, (BY0 + BY1) / 2, zb - 0.3), (0, 1, 0), (-math.cos(0.4), 0, -math.sin(0.4)), (BY1 - BY0 + 0.6, 1.6, 0.2), col=True)
    for k in range(int((BY1 - BY0) / 0.5)):
        y = BY0 + 0.25 + k * 0.5
        G._rib(m_rib, Vector((BX0 - 0.05, y, zb - 0.3 + 0.78 * math.sin(0.4) + 0.1)), Vector((BX0 - 1.45, y, zb - 0.3 - 0.65 * math.sin(0.4) + 0.08)), 0.15, 0.08)
    for k in range(7):
        y = BY0 + 1.8 + k * 2.8
        if fl == 0 and k == 3:   # avluya açılan kapı
            G.box(m_glass, (BX0 - 0.02, y, 1.35), (0.1, 1.6, 2.5))
            G.box(m_pink_d, (BX0 - 0.08, y, 2.7), (0.2, 1.9, 0.2))
            continue
        G.flat_window(m_glass, m_frame, (BX0, y, FH * fl + 1.9), 1.05, 0.95, '-X', frame=0.08, mull=1)
        G.flat_window(m_glass, m_frame, (BX1, y, FH * fl + 1.9), 1.05, 0.95, '+X', frame=0.08, mull=1)
G.box(m_pink_d, ((BX0 + BX1) / 2, (BY0 + BY1) / 2, 2 * FH + 0.9), (BX1 - BX0, BY1 - BY0, 0.6), col=True)
G.box(m_white, ((BX0 + BX1) / 2, (BY0 + BY1) / 2, 2 * FH + 0.95), (BX1 - BX0 - 0.4, BY1 - BY0 - 0.4, 0.6))

# ------------------------------------------------------------------ ders bahçesi + arka duvar + salıncaklı ağaç
G.box(m_sand, (-17.0, 18.0, 0.03), (18.0, 36.0, 0.06), col=True)
G.box(m_wallb, (-25.7, 18.0, 2.5), (0.6, 36.0, 5.0), col=True)               # kaynaktaki yüksek kahverengi duvar
G.box(m_pink_d, (-25.7, 18.0, 5.05), (0.8, 36.2, 0.15))
for k in range(12):
    G.box(m_pink_d, (-25.38, 1.5 + k * 3.0, 2.5), (0.06, 0.1, 5.0))
TXX, TYY = -20.5, 7.0
# salıncak ağacı: doğa ajanının hareketli ağacı (tree_broadleaf_a); alçak kalın dalı +X'e bakacak biçimde döndürülür
TREE = os.path.join(K.ROOT_DIR, "_tmp", "assets", "glb", "tree_broadleaf_a.glb")
tree, rig = BK.import_tree(root, NAME, TREE, (TXX, TYY, 0.0), rot_z=0.0)
bl = rig.data.bones["low"]
dvec = bl.tail_local - bl.head_local
tree.rotation_euler = (0, 0, -math.atan2(dvec.y, dvec.x))
import bpy
bpy.context.view_layer.update()
hp = BK.bone_point(rig, "low", 0.72)                       # ip üst ucu dalın içinde (dal ekseni üstünde)
slope = dvec.z / math.hypot(dvec.x, dvec.y)                 # dal eğimi: iki ipin üst ucu dal boyunca
pv = BK.hang_from_bone(root, rig, "low", "swing_pivot", hp)
SEAT = 0.55
GS = BK.Geo(pv)
for dx in (-0.5, 0.5):
    top = dx * slope
    L = hp.z + top - SEAT
    GS.cyl(m_rope, (dx, 0, top - L / 2), 0.03, L, segs=6)
    GS.cyl(m_rope, (dx, 0, top), 0.13, 0.12, segs=10, axis='X')   # dala sarılı ip halkası
GS.box(m_wood, (0, 0, SEAT - hp.z - 0.0), (1.4, 0.45, 0.07))
GS.box(m_wood, (0, 0, SEAT - hp.z - 0.07), (1.2, 0.35, 0.07))
GS.flush()
G.flush()
BK.loop_anim(NAME, [(pv, 'X', 7.0, 1, 0.0)], seconds=3.0)
BK.bevel_big(root, 0.03)
BK.eval_tris(root)
K.finish(root, NAME)
BK.export_loop(root, NAME)
