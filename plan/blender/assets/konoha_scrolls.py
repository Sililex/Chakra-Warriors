"""Konoha parşömen dükkânı (16 x 12 x 9 m). Tarif (plan): uzun dar kafes, üstte üç silindir biçimli tabela, kâğıt paneller.
Kaynak: refs/konoha_kat/shop_Dango_Shop.png (Konoha dükkân cephesi: kat arası sundurma, cephede yuvarlak üç parçalı
tabela dizisi, sağdaki dikey çıtalı kafes pencere), refs/konoha/_sheet.jpg (çatı / sıva renkleri).
Parşömen dükkânının kendi görseli Narutopedia'da yok → tarif + bu dil. Silindir tabelalar = dürülmüş parşömen
biçimi, iple asılı, hafif sallanır.
Orijin = kapı önü zemin ortası, giriş -Y.
"""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import asset_kit as K
import konoha_shop_parts as P
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import duz_cati

K.reset()
NAME = "konoha_scrolls"
root = K.root(NAME)
m_wall = K.mat("M_plaster", (0.88, 0.82, 0.70))
m_wood = K.mat("M_wood", (0.50, 0.34, 0.21))
m_wood_d = K.mat("M_wood_dark", (0.29, 0.20, 0.13))
m_dark = K.mat("M_interior_dark", (0.09, 0.08, 0.07))
m_paper = K.mat("M_paper_shoji", (0.95, 0.93, 0.86))
m_tile = K.mat("M_roof_tile_green", (0.33, 0.56, 0.36))
m_tile_r = K.mat("M_roof_tile_green_dark", (0.24, 0.42, 0.27))
m_ridge = K.mat("M_roof_ridge_dark", (0.20, 0.24, 0.20))
m_soffit = K.mat("M_wood_soffit", (0.42, 0.30, 0.21))
m_scroll = K.mat("M_scroll_paper", (0.92, 0.86, 0.70))
m_scroll_end = K.mat("M_scroll_rod", (0.55, 0.18, 0.12))
m_ink = K.mat("M_ink", (0.12, 0.10, 0.09))
m_stone = K.mat("M_stone", (0.55, 0.52, 0.48))
m_rope = K.mat("M_rope", (0.70, 0.58, 0.38))

X0, X1, Y0, Y1 = -7.2, 7.2, 0.0, 10.8
H1 = 3.5
H = 6.0
DX = 1.0
UP = (4.2, 5.6)

P.body(root, "body", X0, X1, Y0, Y1, H, m_wall, m_dark,
       front=[(-DX, DX, 0, 2.5), (X0 + 0.5, -DX - 0.3, 0.45, 3.1), (DX + 0.3, X1 - 0.5, 0.45, 3.1), (X0 + 0.6, X1 - 0.6, UP[0], UP[1])],
       left=[(3.0, 7.0, UP[0], UP[1])], right=[(3.0, 7.0, UP[0], UP[1])])

mb = P.MB()   # 0 ahşap 1 koyu ahşap 2 koyu 3 kâğıt 4 taş
mb.box((0, Y1 + 0.05, 0.2), (X1 - X0 + 0.1, 0.1, 0.4), 4)
for xa, xb in ((X0 - 0.05, -DX - 0.12), (DX + 0.12, X1 + 0.05)):   # ön etek kapıda kesilir
    mb.box(((xa + xb) / 2, Y0 - 0.05, 0.2), (xb - xa, 0.1, 0.4), 4)
for x in (X0 - 0.05, X1 + 0.05):
    mb.box((x, (Y0 + Y1) / 2, 0.2), (0.1, Y1 - Y0 + 0.1, 0.4), 4)
for x in (X0, -DX - 0.15, DX + 0.15, X1):
    mb.box((x, Y0 - 0.02, H / 2), (0.26, 0.28, H), 1)
for x in (X0, X1):
    mb.box((x, Y1, H / 2), (0.26, 0.26, H), 1)
for z in (H1, H - 0.12):
    mb.box((0, Y0 - 0.06, z), (X1 - X0 + 0.2, 0.14, 0.22), 1)
    mb.box((X0 - 0.06, (Y0 + Y1) / 2, z), (0.14, Y1 - Y0 + 0.2, 0.22), 1)
    mb.box((X1 + 0.06, (Y0 + Y1) / 2, z), (0.14, Y1 - Y0 + 0.2, 0.22), 1)
# zemin kat: uzun dar kafes (sık dikey çıtalar, boydan) + arkasında kâğıt panel
for a, b in ((X0 + 0.5, -DX - 0.3), (DX + 0.3, X1 - 0.5)):
    P.opening_frame(mb, 'X', Y0, a, b, 0.45, 3.1, 1, 2, depth=0.4)
    mb.box(((a + b) / 2, Y0 + 0.18, 1.78), (b - a, 0.03, 2.65), 3)          # kâğıt arka panel
    n = int((b - a) / 0.09)
    for k in range(n + 1):
        x = a + (b - a) * k / n
        w = 0.055 if k % 4 else 0.08
        mb.box((x, Y0 + 0.02, 1.78), (w, 0.07, 2.65), 1)
    for z in (0.75, 2.85):
        mb.box(((a + b) / 2, Y0 + 0.0, z), (b - a, 0.08, 0.06), 1)
# giriş: pervaz + koyu derinlik + yarı açık kâğıt sürgü kapı
P.opening_frame(mb, 'X', Y0, -DX, DX, 0, 2.5, 1, 2, depth=0.85, sill=False)
mb.box((0, Y0 - 0.22, 0.06), (2 * DX + 0.4, 0.44, 0.12), 4)   # kapı eşik taşı
door_x = DX - 0.45
mb.box((door_x, Y0 + 0.12, 1.25), (0.9, 0.04, 2.48), 3)
for k in range(4):
    mb.box((door_x - 0.45 + 0.3 * k, Y0 + 0.09, 1.25), (0.04, 0.03, 2.48), 1)
for z in (0.02, 0.5, 1.0, 1.5, 2.0, 2.47):
    mb.box((door_x, Y0 + 0.09, z), (0.9, 0.03, 0.04), 1)
# üst kat: boydan kâğıt paneller (ince kafesli shōji) + alçak balkon korkuluğu
a, b = X0 + 0.6, X1 - 0.6
P.opening_frame(mb, 'X', Y0, a, b, UP[0], UP[1], 1, 2, depth=0.4)
mb.box(((a + b) / 2, Y0 + 0.1, (UP[0] + UP[1]) / 2), (b - a, 0.03, UP[1] - UP[0]), 3)
n = int((b - a) / 0.9)
for k in range(n + 1):
    mb.box((a + (b - a) * k / n, Y0 + 0.06, (UP[0] + UP[1]) / 2), (0.07, 0.06, UP[1] - UP[0]), 1)
for j in range(1, 4):
    mb.box(((a + b) / 2, Y0 + 0.07, UP[0] + (UP[1] - UP[0]) * j / 4), (b - a, 0.04, 0.035), 1)
for k in range(n * 3):
    x = a + (b - a) * (k + 0.5) / (n * 3)
    mb.box((x, Y0 + 0.07, (UP[0] + UP[1]) / 2), (0.03, 0.04, UP[1] - UP[0]), 1)
for x, s in ((X0, -1), (X1, 1)):
    P.opening_frame(mb, 'Y', x, 3.0, 7.0, UP[0], UP[1], 1, 2, depth=-s * 0.3, face=s)
    mb.box((x - s * 0.1, 5.0, (UP[0] + UP[1]) / 2), (0.03, 4.0, UP[1] - UP[0]), 3)
    for k in range(9):
        mb.box((x + s * 0.03, 3.0 + 4.0 * k / 8, (UP[0] + UP[1]) / 2), (0.05, 0.06, UP[1] - UP[0]), 1)
# levha kirişi: kat arası sundurmanın üstünde, silindir tabelaların asıldığı çıkma
mb.box((0, Y0 - 0.95, 5.55), (7.8, 0.16, 0.16), 1)
for sx in (-3.8, 3.8):
    mb.box((sx, Y0 - 0.5, 5.55), (0.16, 1.0, 0.16), 1)
    mb.box((sx, Y0 - 0.3, 5.25), (0.1, 0.1, 0.7), 1, rot=(0.7, 0, 0))
mb.obj(root, "details", [m_wood, m_wood_d, m_dark, m_paper, m_stone])

# kat arası sundurma + beşik çatı (yeşil kiremit)
P.shed(root, "pent", X0 - 0.3, X1 + 0.3, Y0 - 1.2, Y0, 3.55, 3.95, [m_tile, m_wood_d, m_tile_r], thick=0.12, curve=0.07,
       nseg=4, rib_pitch=0.34, rib_r=0.05)
duz_cati.kur(root, "roof", -8.00, 8.00, (Y0 + Y1) / 2 - 6.00, (Y0 + Y1) / 2 + 6.00, H, m_tile, m_tile_r, m_wall, tohum=15, esya=("depo", "ip"))   # düz, yürünür çatı (sivri çatı yalnız önemli binada)

# üç silindir tabela (dürülmüş parşömen): iki ipten asılı, her biri kendi fazıyla sallanır
for i, cx in enumerate((-2.45, 0.0, 2.45)):
    sc = P.MB()   # 0 kâğıt 1 uç topuz 2 yazı 3 ip
    cz = 4.75
    L = 1.6
    r = 0.36
    sc.tube((cx - L / 2, Y0 - 0.95, cz), (cx + L / 2, Y0 - 0.95, cz), r, 0, segs=16)
    for s in (-1, 1):
        sc.tube((cx + s * L / 2, Y0 - 0.95, cz), (cx + s * (L / 2 + 0.12), Y0 - 0.95, cz), r * 1.12, 1, segs=16)
        sc.tube((cx + s * (L / 2 + 0.12), Y0 - 0.95, cz), (cx + s * (L / 2 + 0.2), Y0 - 0.95, cz), r * 0.45, 1, segs=10)
        sc.tube((cx + s * 0.6, Y0 - 0.95, cz + r), (cx + s * 0.6, Y0 - 0.95, 5.47), 0.018, 3, segs=4)
    for s in (-1, 1):   # sargı bantları
        sc.tube((cx + s * 0.62, Y0 - 0.95, cz), (cx + s * 0.66, Y0 - 0.95, cz), r + 0.012, 1, segs=16, cap=False)
    P.glyphs(sc, (cx, Y0 - 0.95 - r + 0.03, cz), 0.5, 2, 2, 'X', False, '-Y', seed=80 + i, depth=0.03)
    o = P.pivot_obj(root, "scroll_sign_%d" % i, sc, [m_scroll, m_scroll_end, m_ink, m_rope], (cx, Y0 - 0.95, 5.47))
    P.swing(o, ax=0.05, ay=0.012, phase=i * 1.3)

K.bevel_all(0.012)
P.bake_loop(NAME)
P.clear_outputs(NAME)
K.finish(root, NAME)
P.check_glb(NAME)
P.closeup(NAME, (0.0, 0.0, 3.0), 14.0, 20, 6)
