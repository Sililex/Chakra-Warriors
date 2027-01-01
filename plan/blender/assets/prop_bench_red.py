"""Çay evi bankı (shōgi) + nodate-gasa şemsiyesi: ahşap bank (4 ayak, alt kuşaklar), üstüne serili kırmızı mōsen örtü
(yanlardan sarkar), üstünde tepsi + 2 çay fincanı + dango tabağı; yanında ağırlıklı ayağa dikili büyük kırmızı şemsiye
(24 tel, alt yüzde beyaz halka, tepe başlığı). Kaynak: refs/konoha_kat/shop_Dango_Shop.png (dango dükkânı önü bankları),
Japon çay evi düzeni. Orijin = bank ortası zemin. Çarpışma: bank kutusu + şemsiye direği ve ayağı (-col); kanopi yok.
"""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import asset_kit as K
import _prop_anim as A

NAME = "bench_red"
K.reset()
root = K.root(NAME)
m_wood = K.mat("M_wood_mid", (0.48, 0.34, 0.22))
m_dark = K.mat("M_wood_dark", (0.36, 0.24, 0.15))
m_felt = K.mat("M_felt_red", (0.80, 0.10, 0.08), rough=0.95)
m_paper = K.mat("M_umbrella_red", (0.82, 0.12, 0.10), rough=0.7)
m_white = K.mat("M_cloth_white", (0.93, 0.92, 0.88), rough=0.9)
m_bamboo = K.mat("M_bamboo_dark", (0.45, 0.36, 0.22), rough=0.6)
m_cup = K.mat("M_ceramic_green", (0.45, 0.58, 0.45), rough=0.3)
m_stone = K.mat("M_stone", (0.52, 0.49, 0.45))
m_pink = K.mat("M_dango_pink", (0.93, 0.62, 0.68), rough=0.6)
m_green = K.mat("M_dango_green", (0.55, 0.72, 0.42), rough=0.6)
m_rice = K.mat("M_dango_white", (0.96, 0.94, 0.88), rough=0.6)

BL, BW, BH = 1.8, 0.62, 0.44
K.box(root, "top", (0, 0, BH - 0.025), (BL, BW, 0.05), m_wood, col=True)
for sx in (-1, 1):
    for sy in (-1, 1):
        K.box(root, "leg%d%d" % (sx, sy), (sx * (BL / 2 - 0.1), sy * (BW / 2 - 0.07), (BH - 0.05) / 2), (0.07, 0.07, BH - 0.05), m_dark)
    K.box(root, "rail_y%d" % sx, (sx * (BL / 2 - 0.1), 0, 0.12), (0.05, BW - 0.14, 0.05), m_dark)
K.box(root, "rail_x", (0, 0, 0.12), (BL - 0.2, 0.05, 0.05), m_dark)
K.box(root, "apron_f", (0, -(BW / 2 - 0.07), BH - 0.09), (BL - 0.2, 0.03, 0.07), m_dark)
K.box(root, "apron_b", (0, (BW / 2 - 0.07), BH - 0.09), (BL - 0.2, 0.03, 0.07), m_dark)
# mōsen: üst + iki uzun kenardan 0,14 sarkan kırmızı örtü (kalınlıklı, kenarda kıvrım)
K.box(root, "felt_top", (0, 0, BH + 0.006), (BL - 0.1, BW + 0.02, 0.012), m_felt)
for sy in (-1, 1):
    K.box(root, "felt_drop%d" % sy, (0, sy * (BW / 2 + 0.016), BH - 0.07), (BL - 0.1, 0.012, 0.15), m_felt, rot=(sy * 0.08, 0, 0))
# tepsi + fincanlar + dango tabağı
K.box(root, "tray", (0.45, 0.02, BH + 0.025), (0.42, 0.28, 0.025), m_dark)
for k, dx in enumerate((-0.08, 0.08)):
    A.lathe(root, "cup%d" % k, [(0.035, 0.0), (0.042, 0.01), (0.048, 0.08), (0.044, 0.08), (0.038, 0.015), (0.0, 0.015)], m_cup, segs=12, center=(0.45 + dx, -0.04, BH + 0.038))
A.lathe(root, "plate", [(0.0, 0.0), (0.09, 0.0), (0.11, 0.015), (0.105, 0.018), (0.0, 0.008)], m_white, segs=14, center=(0.45, 0.08, BH + 0.038))
for j in range(2):   # iki şiş hanami dango
    y = 0.06 + j * 0.05
    A.pipe(root, "skewer%d" % j, (0.36, y, BH + 0.07), (0.56, y, BH + 0.07), 0.003, m_bamboo, segs=4)
    for k, mm in enumerate((m_pink, m_rice, m_green)):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=10, ring_count=6, radius=0.022, location=(0.4 + k * 0.047, y, BH + 0.07))
        o = bpy.context.object
        for c_ in o.users_collection:
            c_.objects.unlink(o)
        o.name = "dango%d%d" % (j, k); o.data.materials.append(mm); K._link(o, root)
# şemsiye: ağırlıklı taş ayak + bambu direk + kanopi
UX, UY = 0.0, 0.62
K.cyl(root, "u_stand", (UX, UY, 0.09), 0.2, 0.18, m_stone, segs=12, col=True)
K.cyl(root, "u_pole", (UX, UY, 1.25), 0.022, 2.3, m_bamboo, segs=8, col=True)
CR, CZ = 1.2, 2.35
A.lathe(root, "canopy", [(0.0, CZ + 0.32), (0.12, CZ + 0.3), (CR * 0.55, CZ + 0.15), (CR, CZ - 0.02), (CR, CZ - 0.035), (CR * 0.55, CZ + 0.13), (0.12, CZ + 0.28), (0.0, CZ + 0.29)], m_paper, segs=24, center=(UX, UY, 0))
A.lathe(root, "ring_under", [(CR * 0.38, CZ + 0.185), (CR * 0.5, CZ + 0.145)], m_white, segs=24, center=(UX, UY, -0.003), cap=False)
A.lathe(root, "cap", [(0.07, CZ + 0.3), (0.06, CZ + 0.38), (0.0, CZ + 0.4)], m_dark, segs=12, center=(UX, UY, 0))
for k in range(24):   # teller (alt yüzde ana teller + orta yükseklikte dikme teller)
    a = 2 * math.pi * k / 24
    c, s = math.cos(a), math.sin(a)
    A.pipe(root, "rib%d" % k, (UX + c * 0.12, UY + s * 0.12, CZ + 0.27), (UX + c * (CR - 0.02), UY + s * (CR - 0.02), CZ - 0.04), 0.006, m_bamboo, segs=4)
    A.pipe(root, "strut%d" % k, (UX + c * 0.03, UY + s * 0.03, CZ - 0.25), (UX + c * CR * 0.45, UY + s * CR * 0.45, CZ + 0.15), 0.004, m_bamboo, segs=3)
K.cyl(root, "runner", (UX, UY, CZ - 0.25), 0.04, 0.08, m_dark, segs=10)
K.bevel_all(0.006)
K.finish(root, NAME)
