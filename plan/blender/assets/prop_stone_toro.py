"""Taş fener (kasuga tōrō): kaide + uzun gövde (sao) + orta kuşak (chūdai) + ışık odası (hibukuro: dört yanda pencere,
içte yağ çanağı + fitil alevi emissive, pencerelerde kâğıt çerçeve) + çatı (kasa, köşeleri kalkık) + tepe incisi (hōju).
Işık kaynağı = içteki yağ kandili (çanak + fitil); kapak pencere yağ doldurmak için açılır kapak olarak çerçeveli.
Kaynak: Konoha tapınak / Naka türbesi yolu taş fenerleri (refs/konoha/Naka_Shrine.png). Orijin = taban. Çarpışma: tüm gövde (-col).
"""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import asset_kit as K
import _prop_anim as A

NAME = "stone_toro"
K.reset()
root = K.root(NAME)
m_st = K.mat("M_stone", (0.58, 0.56, 0.52))
m_st2 = K.mat("M_stone_dark", (0.42, 0.40, 0.37))
m_moss = K.mat("M_moss", (0.38, 0.48, 0.28))
m_paper = K.mat("M_paper_white_glow", (0.95, 0.92, 0.84), rough=0.7, emit=(0.75, 0.62, 0.40))
m_flame = K.mat("M_flame_glow", (1.0, 0.75, 0.35), emit=(1.0, 0.6, 0.2))
m_dish = K.mat("M_ceramic_brown", (0.35, 0.25, 0.18), rough=0.4)
m_wood = K.mat("M_wood_dark", (0.36, 0.24, 0.15))

A.lathe(root, "kiso", [(0.42, 0.0), (0.42, 0.12), (0.34, 0.2), (0.2, 0.24), (0.0, 0.24)], m_st, segs=6, smooth=False)   # altıgen kaide
A.lathe(root, "moss", [(0.425, 0.0), (0.43, 0.05), (0.0, 0.05)], m_moss, segs=6, smooth=False)
A.lathe(root, "sao", [(0.12, 0.22), (0.1, 0.4), (0.1, 1.05), (0.13, 1.12), (0.0, 1.12)], m_st, segs=12)
for z in (0.62, 0.66):
    A.lathe(root, "fushi%d" % int(z * 100), [(0.115, z - 0.015), (0.115, z + 0.015)], m_st2, segs=12)
A.lathe(root, "chudai", [(0.13, 1.1), (0.3, 1.18), (0.3, 1.26), (0.24, 1.3), (0.0, 1.3)], m_st, segs=6, smooth=False)
# ışık odası: 4 köşe dikme + pencere üstü/altı + iç çanak + fitil
HB0, HB1, W = 1.3, 1.62, 0.22
for sx in (-1, 1):
    for sy in (-1, 1):
        K.box(root, "hpost%d%d" % (sx, sy), (sx * (W - 0.035), sy * (W - 0.035), (HB0 + HB1) / 2), (0.07, 0.07, HB1 - HB0), m_st)
K.box(root, "hfloor", (0, 0, HB0 + 0.02), (2 * W, 2 * W, 0.04), m_st)
K.box(root, "hlintel", (0, 0, HB1 - 0.03), (2 * W, 2 * W, 0.06), m_st)
for k, (sx, sy, rz) in enumerate(((0, -1, 0), (0, 1, 0), (-1, 0, math.pi / 2), (1, 0, math.pi / 2))):
    if k < 2:   # ön / arka: kâğıt kaplı ahşap çerçeveli pencere (ışığı süzer, yağ doldurmak için çıkar)
        K.box(root, "shoji%d" % k, (0, sy * (W - 0.04), (HB0 + HB1) / 2 + 0.01), (2 * W - 0.14, 0.012, HB1 - HB0 - 0.1), m_paper)
        K.box(root, "shoji_fr%d" % k, (0, sy * (W - 0.03), (HB0 + HB1) / 2 + 0.01), (0.02, 0.014, HB1 - HB0 - 0.1), m_wood)
        K.box(root, "shoji_fr_h%d" % k, (0, sy * (W - 0.03), (HB0 + HB1) / 2 + 0.01), (2 * W - 0.14, 0.014, 0.02), m_wood)
    else:       # yanlar: taşa oyulmuş ay ve güneş delikleri yerine dolu taş + yuvarlak delik (ışık çıkar)
        K.box(root, "hwall%d" % k, (sx * (W - 0.04), 0, (HB0 + HB1) / 2 + 0.01), (0.05, 2 * W - 0.14, HB1 - HB0 - 0.1), m_st)
        K.cyl(root, "hole_glow%d" % k, (sx * (W - 0.015), 0, (HB0 + HB1) / 2 + 0.01), 0.06, 0.012, m_paper, segs=12, axis='X')
A.lathe(root, "oil_dish", [(0.0, HB0 + 0.04), (0.06, HB0 + 0.045), (0.075, HB0 + 0.07), (0.065, HB0 + 0.07), (0.0, HB0 + 0.06)], m_dish, segs=12)
A.lathe(root, "flame", [(0.0, HB0 + 0.07), (0.014, HB0 + 0.09), (0.0, HB0 + 0.13)], m_flame, segs=8)
# çatı: altıgen değil kare kasa, köşeler kalkık (warabite): alt kat + üst eğim
A.lathe(root, "kasa", [(0.36, HB1), (0.5, HB1 + 0.05), (0.52, HB1 + 0.09), (0.3, HB1 + 0.2), (0.12, HB1 + 0.26), (0.0, HB1 + 0.27)], m_st, segs=4, smooth=False).rotation_euler = (0, 0, math.pi / 4)
for k in range(4):
    a = math.pi / 4 + k * math.pi / 2 + math.pi / 4
    c, s = math.cos(math.pi / 4 + k * math.pi / 2), math.sin(math.pi / 4 + k * math.pi / 2)
    K.box(root, "warabi%d" % k, (c * 0.5, s * 0.5, HB1 + 0.13), (0.08, 0.08, 0.1), m_st, rot=(0, 0, math.pi / 4 + k * math.pi / 2))
A.lathe(root, "ukebana", [(0.09, HB1 + 0.25), (0.11, HB1 + 0.3), (0.0, HB1 + 0.3)], m_st, segs=10)
A.lathe(root, "hoju", [(0.0, HB1 + 0.3), (0.07, HB1 + 0.34), (0.06, HB1 + 0.42), (0.0, HB1 + 0.5)], m_st, segs=10)
for o in list(root.children):
    pass
K.box(root, "toro_c", (0, 0, 0.9), (0.6, 0.6, 1.8), m_st).name = "toro-colonly"
K.box(root, "toro_base_c", (0, 0, 0.12), (0.84, 0.84, 0.24), m_st).name = "toro_base-colonly"
K.bevel_all(0.008)
K.finish(root, NAME)
