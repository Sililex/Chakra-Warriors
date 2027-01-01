"""Naka Tapınağı (Uchiha mahallesi).
Kaynak: refs/konoha/Naka_Shrine.png: önde kırmızı-kahve torii (iki kiriş, ortada Uchiha yelpazeli levha, direk diplerinde
gri kılıf), taş blok seki duvarı, arkada ana salon: geniş kırma-beşik gri-yeşil kiremit çatı, mahyada boylamasına
kiriş + 5 katsuogi kütüğü, önde küçük alınlık (yelpaze levhası) + kavisli kapı saçağı, kafesli çift kapı, kapı
önünde zincir ve ortada asılı çan ipi, yanlarda kafesli alçak galeriler, iki taş fener.
Görevin istediği plan: iki taş seki, dış dua alanı, ayrı iç kapı (çitli), torii.
Orijin = torii önü zemin; giriş -Y. Çan ipi ve kağıt şeritler salınır (60 FPS döngü).
"""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import asset_kit as K
import big_kit as BK
from mathutils import Vector

NAME = "konoha_naka_shrine"
K.reset()
root = K.root(NAME)
G = BK.Geo(root)
m_wood = K.mat("M_wood_red", (0.64, 0.30, 0.26))
m_wood_d = K.mat("M_wood_red_dark", (0.45, 0.20, 0.18))
m_sleeve = K.mat("M_metal_sleeve", (0.80, 0.81, 0.82), rough=0.5, metal=0.2)
m_plaster = K.mat("M_plaster_beige", (0.89, 0.85, 0.73))
m_roof = K.mat("M_roof_tile_greygreen", (0.57, 0.58, 0.49))
m_rib = K.mat("M_roof_tile_greygreen_rib", (0.44, 0.45, 0.38))
m_stone = K.mat("M_stone", (0.67, 0.67, 0.63))
m_stone_d = K.mat("M_stone_dark", (0.52, 0.52, 0.49))
m_board = K.mat("M_wood_plank", (0.72, 0.64, 0.50))
m_fanr = K.mat("M_paint_red", (0.80, 0.22, 0.18))
m_fanw = K.mat("M_trim_white", (0.94, 0.93, 0.90))
m_metal = K.mat("M_metal_dark", (0.30, 0.30, 0.32), rough=0.5, metal=0.6)
m_gold = K.mat("M_metal_gold", (0.85, 0.68, 0.30), rough=0.4, metal=0.8)
m_rope = K.mat("M_rope_red_white", (0.84, 0.80, 0.72))
m_paper = K.mat("M_paper", (0.97, 0.97, 0.95))

def fan(c, s=1.0, n=(0, -1, 0)):
    """Uchiha yelpazesi kabartması: kırmızı üst yarım daire + beyaz alt + sap (n yüze bakar)."""
    c = Vector(c)
    G.cyl(m_fanr, c + Vector((0, -0.03, 0.08 * s)), 0.42 * s, 0.06, segs=20, axis='Y')
    G.cyl(m_fanw, c + Vector((0, -0.07, -0.06 * s)), 0.32 * s, 0.05, segs=20, axis='Y')
    G.box(m_fanr, c + Vector((0, -0.09, 0.18 * s)), (0.8 * s, 0.03, 0.36 * s))
    G.box(m_fanw, c + Vector((0, -0.09, -0.42 * s)), (0.08 * s, 0.05, 0.36 * s))

def lantern(x, y, z0):
    G.box(m_stone, (x, y, z0 + 0.12), (0.8, 0.8, 0.24), col=True)
    G.cyl(m_stone, (x, y, z0 + 0.75), 0.14, 1.0, segs=8, col=True)
    G.box(m_stone, (x, y, z0 + 1.32), (0.6, 0.6, 0.16))
    G.box(m_stone_d, (x, y, z0 + 1.62), (0.42, 0.42, 0.44))
    G.box(m_fanw, (x, y - 0.22, z0 + 1.62), (0.2, 0.02, 0.24))   # ışık penceresi
    G.hull(m_stone, [(x + dx * 0.55, y + dy * 0.55, z0 + 1.84) for dx in (-1, 1) for dy in (-1, 1)] + [(x, y, z0 + 2.25)], col=True)
    G.sphere(m_stone, (x, y, z0 + 2.3), 0.09, segs=8, rings=5)

def stone_wall(x0, x1, y_face, z0, z1, rows, seed):
    import random
    rnd = random.Random(seed)
    G.box(m_stone_d, ((x0 + x1) / 2, y_face + 0.2, (z0 + z1) / 2), (x1 - x0, 0.4, z1 - z0))
    bh = (z1 - z0) / rows
    for r in range(rows):
        x = x0 - (0.6 if r % 2 else 0.0)
        while x < x1:
            w = rnd.uniform(1.1, 1.8)
            a = max(x, x0); b = min(x + w, x1)
            if b - a > 0.15:
                G.box(m_stone, ((a + b) / 2, y_face - 0.04 * rnd.uniform(0.5, 1.0), z0 + bh * (r + 0.5)), (b - a - 0.05, 0.12, bh - 0.05))
            x += w

# ------------------------------------------------------------------ alt seki (dış dua alanı)
Z1 = 0.9
G.box(m_stone_d, (0, 14.5, Z1 / 2), (30.0, 21.0, Z1), col=True)
stone_wall(-15.0, -2.1, 4.0, 0, Z1, 2, 1)
stone_wall(2.1, 15.0, 4.0, 0, Z1, 2, 2)
G.box(m_stone, (0, 14.5, Z1 + 0.04), (29.8, 20.8, 0.08))
for i in range(6):   # basamaklar
    G.box(m_stone, (0, 4.0 - 0.3 * (6 - i) + 0.15, 0.15 * (i + 1) / 2), (4.0, 0.3, 0.15 * (i + 1)))
for sx in (-2.15, 2.15):
    G.xprism(m_stone_d, [(2.2, 0.0), (2.2, 0.25), (4.0, Z1 + 0.25), (4.0, 0.0)], sx - 0.15, sx + 0.15, col=True)
K.ramp_col(root, "steps1_ramp", -2.0, 2.0, 2.2, 4.0, 0.0, Z1)
# kaldırım şeridi + dış alanda fenerler, adak sandığı
G.box(m_stone_d, (0, 8.0, Z1 + 0.1), (3.4, 8.0, 0.06))
for x in (-4.5, 4.5):
    lantern(x, 6.5, Z1 + 0.08)

# ------------------------------------------------------------------ ayrı iç kapı + çit
GY = 11.8
for x0, x1 in ((-14.8, -2.0), (2.0, 14.8)):                                 # kafesli çit (tamagaki)
    G.box(m_wood, ((x0 + x1) / 2, GY, Z1 + 1.35), (x1 - x0, 0.12, 0.1))
    G.box(m_wood, ((x0 + x1) / 2, GY, Z1 + 0.25), (x1 - x0, 0.12, 0.1))
    n = int((x1 - x0) / 0.25)
    for k in range(n + 1):
        G.box(m_wood_d, (x0 + k * (x1 - x0) / n, GY, Z1 + 0.75), (0.06, 0.06, 1.3))
    K.box(root, "fence_c", ((x0 + x1) / 2, GY, Z1 + 0.75), (x1 - x0, 0.1, 1.4), m_wood).name = "fence_c%d-colonly" % int(x0)
for x in (-14.8, 14.8):
    G.box(m_wood, (x, 14.0 + 3.0, Z1 + 0.75), (0.1, 10.4, 1.4), col=True)
for dx in (-1.9, 1.9):                                                       # kapı direkleri + arka destek
    for dy in (-0.6, 0.6):
        G.box(m_wood, (dx, GY + dy, Z1 + 1.6), (0.3, 0.3, 3.2), col=True)
G.box(m_wood_d, (0, GY, Z1 + 3.05), (4.2, 1.6, 0.25))
G.roof(m_roof, m_rib, 0, GY, Z1 + 3.2, 4.4, 1.8, 1.2, ov=0.6, kind='gable', rib=0.32, rib_w=0.1, rib_h=0.06, ridge_m=m_rib)
for sx in (-1, 1):   # alınlık
    G.xprism(m_wood_d, [(GY - 0.9, Z1 + 3.2), (GY + 0.9, Z1 + 3.2), (GY, Z1 + 4.35)], sx * 2.2 - 0.05, sx * 2.2 + 0.05)
for dx in (-1.0, 1.0):                                                        # açık kanatlar
    G.box(m_wood_d, (dx * 1.75, GY - 0.55, Z1 + 1.3), (0.08, 1.0, 2.5))
# iç seki basamakları
Z2 = 1.8
for i in range(5):
    G.box(m_stone, (0, GY + 0.9 + 0.25 * i + 0.125, Z1 + 0.18 * (i + 1) / 2), (3.6, 0.25, 0.18 * (i + 1)))
K.ramp_col(root, "steps2_ramp", -1.8, 1.8, GY + 0.9, GY + 2.15, Z1, Z2)

# ------------------------------------------------------------------ üst seki
G.box(m_stone_d, (0, 19.0, (Z1 + Z2) / 2), (26.0, 11.8, Z2 - Z1), col=True)
stone_wall(-13.0, -1.9, 13.1, Z1, Z2, 2, 3)
stone_wall(1.9, 13.0, 13.1, Z1, Z2, 2, 4)
G.box(m_stone, (0, 19.0, Z2 + 0.04), (25.8, 11.6, 0.08))

# ------------------------------------------------------------------ ana salon
HX0, HX1, HY0, HY1, HH = -6.0, 6.0, 16.0, 23.5, 4.4
ZB = Z2 + 0.08
G.box(m_plaster, (0, (HY0 + HY1) / 2, ZB + HH / 2), (HX1 - HX0, HY1 - HY0, HH), col=True)
G.box(m_wood_d, (0, (HY0 + HY1) / 2, ZB + 0.25), (HX1 - HX0 + 0.3, HY1 - HY0 + 0.3, 0.5))   # taban kirişi
for k in range(7):   # cephe dikmeleri
    x = HX0 + k * (HX1 - HX0) / 6
    G.box(m_wood, (x, HY0 - 0.12, ZB + HH / 2), (0.28, 0.28, HH))
for z in (ZB + 0.9, ZB + 3.0, ZB + HH - 0.2):
    G.box(m_wood, (0, HY0 - 0.12, z), (HX1 - HX0, 0.26, 0.2))
# kafesli kapılar
for dx in (-0.9, 0.9):
    G.box(m_wood_d, (dx, HY0 - 0.05, ZB + 1.6), (1.7, 0.1, 2.9))
    for k in range(9):
        G.box(m_wood, (dx - 0.8 + k * 0.2, HY0 - 0.13, ZB + 1.9), (0.04, 0.06, 1.9))
    for k in range(9):
        G.box(m_wood, (dx, HY0 - 0.13, ZB + 1.0 + k * 0.22), (1.7, 0.06, 0.04))
fan((0, HY0 - 0.2, ZB + 0.45), 0.35)   # kapı altı yelpaze levhası
G.box(m_board, (0, HY0 - 0.16, ZB + 0.45), (1.1, 0.04, 0.6))
# ana çatı (beşik, mahya X) + katsuogi + mahya kirişi
RZ = ZB + HH
G.roof(m_roof, m_rib, 0, (HY0 + HY1) / 2, RZ, HX1 - HX0, HY1 - HY0, 3.0, ov=1.6, kind='hip', hip_frac=0.72,
       rib=0.38, rib_w=0.12, rib_h=0.07, thick=0.35, ridge_m=m_rib)
RY = (HY0 + HY1) / 2
G.box(m_wood_d, (0, RY, RZ + 3.35), (17.5, 0.35, 0.35))                     # boylamasına mahya kirişi (uçlarda taşar)
for k in range(5):
    x = -4.4 + k * 2.2
    G.cyl(m_wood, (x, RY, RZ + 3.65), 0.2, 1.4, segs=10, axis='Y')          # katsuogi
    G.cyl(m_gold, (x, RY - 0.71, RZ + 3.65), 0.21, 0.04, segs=10, axis='Y')
for x in (-4.4, 4.4):
    G.cyl(m_gold, (x, RY - 4.8, RZ + 0.5), 0.12, 0.2, segs=8, axis='Y')
# önde küçük alınlık (chidori-hafu) + yelpaze levhası
FZ = RZ + 0.6
G.roof(m_roof, m_rib, 0, HY0 - 0.2, FZ, 4.6, 3.0, 1.6, ov=0.5, kind='gable', axis='Y', rib=0.32, rib_w=0.1, rib_h=0.06, ridge_m=m_rib)
G.yprism(m_plaster, [(-2.4, FZ - 0.1), (2.4, FZ - 0.1), (0, FZ + 1.45)], HY0 - 1.8, HY0 - 1.6)
G.box(m_board, (0, HY0 - 1.85, FZ + 0.45), (1.4, 0.08, 0.8))
fan((0, HY0 - 1.88, FZ + 0.45), 0.55)
G.yprism(m_wood, [(-2.6, FZ - 0.25), (-2.3, FZ - 0.25), (0, FZ + 1.6), (0, FZ + 1.95)], HY0 - 1.95, HY0 - 1.8)
G.yprism(m_wood, [(2.3, FZ - 0.25), (2.6, FZ - 0.25), (0, FZ + 1.95), (0, FZ + 1.6)], HY0 - 1.95, HY0 - 1.8)
G.hull(m_metal, [(0.4 * math.cos(a), HY0 - 1.98, FZ + 1.95 + 0.4 * math.sin(a)) for a in [0.2 * i for i in range(16)]] +
       [(0.4 * math.cos(a), HY0 - 1.9, FZ + 1.95 + 0.4 * math.sin(a)) for a in [0.2 * i for i in range(16)]])   # oni-ita süsü
# kavisli kapı saçağı (karahafu): eğri ön kenar + eğimli plaka
CZ = ZB + HH - 0.3
arc = [(x, HY0 - 1.7, CZ + 0.9 * math.cos(x / 2.6 * math.pi / 2) ** 1.5 - 0.15 * (abs(x) > 2.2)) for x in [-2.6 + 0.26 * i for i in range(21)]]
G.tube(m_wood, arc, 0.14, segs=6)
for i in range(20):
    x0 = -2.6 + 0.26 * i; x1 = x0 + 0.26
    za = CZ + 0.9 * math.cos(x0 / 2.6 * math.pi / 2) ** 1.5; zb = CZ + 0.9 * math.cos(min(x1, 2.6) / 2.6 * math.pi / 2) ** 1.5
    G.hull(m_roof, [(x0, HY0 - 1.7, za), (x1, HY0 - 1.7, zb), (x0, HY0 - 0.05, za + 0.6), (x1, HY0 - 0.05, zb + 0.6),
                    (x0, HY0 - 1.7, za + 0.15), (x1, HY0 - 1.7, zb + 0.15), (x0, HY0 - 0.05, za + 0.75), (x1, HY0 - 0.05, zb + 0.75)], col=True)
for dx in (-2.3, 2.3):
    G.box(m_wood, (dx, HY0 - 1.55, ZB + (CZ - ZB) / 2), (0.26, 0.26, CZ - ZB), col=True)
G.box(m_wood, (0, HY0 - 1.55, CZ - 0.1), (4.9, 0.26, 0.22))
# kapı önü zincir (sabit sarkma) — çan ipi ayrı ve salınır
chain = [(x, HY0 - 1.45, CZ - 0.35 - 0.35 * math.cos(x / 2.3 * math.pi / 2)) for x in [-2.3 + 0.23 * i for i in range(21)]]
G.tube(m_metal, chain, 0.04, segs=5)
# basamak (salon önü)
for i in range(2):
    G.box(m_wood_d, (0, HY0 - 1.0 - 0.35 * (1 - i), Z2 + 0.04 + 0.14 * (i + 1) / 2), (3.2, 0.35, 0.14 * (i + 1)))
# yan galeriler (kafesli, alçak)
for s in (-1, 1):
    gx0, gx1 = (6.0, 12.8) if s > 0 else (-12.8, -6.0)
    gy0, gy1 = 18.0, 23.5
    G.box(m_plaster, ((gx0 + gx1) / 2, (gy0 + gy1) / 2, ZB + 1.4), (gx1 - gx0, gy1 - gy0, 2.8), col=True)
    G.box(m_plaster, ((gx0 + gx1) / 2, gy0 - 0.06, ZB + 0.45), (gx1 - gx0, 0.12, 0.9))
    G.box(m_wood, ((gx0 + gx1) / 2, gy0 - 0.12, ZB + 0.95), (gx1 - gx0, 0.14, 0.12))
    G.box(m_wood, ((gx0 + gx1) / 2, gy0 - 0.12, ZB + 2.65), (gx1 - gx0, 0.14, 0.14))
    n = int((gx1 - gx0) / 0.18)
    for k in range(n + 1):
        G.box(m_wood_d, (gx0 + k * (gx1 - gx0) / n, gy0 - 0.12, ZB + 1.8), (0.05, 0.08, 1.7))
    for k in range(4):
        G.box(m_wood, (gx0 + k * (gx1 - gx0) / 3, gy0 - 0.15, ZB + 1.4), (0.22, 0.2, 2.8))
    G.roof(m_roof, m_rib, (gx0 + gx1) / 2 + s * 0.3, (gy0 + gy1) / 2, ZB + 2.8, gx1 - gx0 + 0.6, gy1 - gy0, 1.3, ov=0.9,
           kind='hip', hip_frac=0.85, rib=0.38, rib_w=0.11, rib_h=0.06, ridge_m=m_rib)
for x in (-3.6, 3.6):
    lantern(x, HY0 - 2.6, Z2 + 0.08)
# saisen (adak) sandığı: salon basamağının önünde, çan ipinin altında
G.box(m_wood_d, (0, HY0 - 2.4, Z2 + 0.5), (2.0, 0.8, 0.85), col=True)
for k in range(6):
    G.box(m_wood, (-0.75 + k * 0.3, HY0 - 2.4, Z2 + 0.96), (0.12, 0.8, 0.06))

# ------------------------------------------------------------------ torii
TY = 0.9
for sx in (-3.3, 3.3):
    G.cyl(m_wood, (sx, TY, 4.0), 0.32, 8.0, segs=16, col=True, r2=0.28)
    G.cyl(m_sleeve, (sx, TY, 0.9), 0.4, 1.8, segs=16, col=True)                 # gri kılıf (kaynakta beyaz alt)
    G.cyl(m_sleeve, (sx, TY, 1.85), 0.43, 0.12, segs=16)
G.box(m_wood, (0, TY, 6.4), (9.4, 0.45, 0.45), col=True)                         # nuki
kas = [(-6.0, 8.25), (-3.0, 7.95), (0, 7.9), (3.0, 7.95), (6.0, 8.25)]
for (x0, z0), (x1, z1) in zip(kas[:-1], kas[1:]):
    G.seg_box(m_wood, (x0, TY, z0), (x1, TY, z1), 0.7, 0.55, up=(0, 0, 1), col=True)   # kasagi (uçlar kalkık)
G.box(m_wood_d, (0, TY, 7.5), (10.0, 0.55, 0.35))
G.box(m_wood, (0, TY, 7.0), (0.5, 0.35, 1.0))                                     # gakuzuka
G.box(m_board, (0, TY - 0.1, 7.05), (1.3, 0.12, 0.95))
fan((0, TY - 0.16, 7.05), 0.6)

# ------------------------------------------------------------------ salınan parçalar
items = []
pv = BK.pivot(root, "bell_rope_pivot", (0.0, HY0 - 1.45, CZ - 0.7))
GB = BK.Geo(pv)
GB.sphere(m_gold, (0, 0, -0.25), 0.25, segs=12, rings=8)                      # suzu çanı
GB.cyl(m_gold, (0, 0, 0.0), 0.05, 0.12, segs=6)
for k, (dx, ph) in enumerate(((-0.06, 0), (0.06, 0.6))):
    pts = [(dx + 0.03 * math.sin(t * 1.3 + ph), 0.0, -0.45 - t * 0.33) for t in range(8)]
    GB.tube(m_rope, pts, 0.05, segs=6)
GB.tube(m_fanr, [(0, 0, -2.7), (0, 0, -3.1)], 0.07, segs=6)
GB.flush()
items.append((pv, 'X', 6.0, 1, 0.0))
# zincirde iki kağıt şerit (shide) — her biri ayrı salınır
for k, x in enumerate((-1.3, 1.3)):
    zc = CZ - 0.35 - 0.35 * math.cos(x / 2.3 * math.pi / 2)
    p = BK.pivot(root, "shide_%d" % k, (x, HY0 - 1.45, zc))
    GP = BK.Geo(p)
    for j in range(4):
        GP.box(m_paper, ((0.06 if j % 2 else -0.06), 0, -0.12 - j * 0.16), (0.14, 0.015, 0.15), rot=(0, 0, 0))
    GP.flush()
    items.append((p, 'X', 9.0, 2, 0.3 * k))
G.flush()
BK.loop_anim(NAME, items, seconds=3.0)
BK.bevel_big(root, 0.03)
BK.eval_tris(root)
K.finish(root, NAME)
BK.export_loop(root, NAME)
