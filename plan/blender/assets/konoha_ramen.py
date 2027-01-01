"""Konoha Ichiraku Ramen (13 x 8 x 5 m). KAYNAK: refs/konoha/Ramen_Ichiraku.png (+ refs/konoha_kat/shop_Ichiraku_Ramen.png).
Kaynaktaki düzen: solda yarı açık tezgâh bölümü (cephenin ~%60'ı), önde ön saçaktan sarkan krem noren şeritleri (yazılı),
içeride tezgâha dönük sıra tabureler, yeşil zemin; sağda kapalı bölüm: alt kısım dikey tahta kaplama, küçük saçaklı pencere,
duvara yapışık kâğıt ilanlar, önünde iki gaz tüpü; sol köşede asılı kâğıt fener; üstte alçak kalça çatı + tezgâh üstünde
öne eğik, ucu kıvrık saçak. Orijin = tezgâh önü zemin ortası, giriş -Y.
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import asset_kit as K
import konoha_shop_parts as P

K.reset()
NAME = "konoha_ramen"
root = K.root(NAME)
m_wall = K.mat("M_plaster", (0.86, 0.79, 0.66))
m_wood = K.mat("M_wood", (0.55, 0.38, 0.24))
m_wood_d = K.mat("M_wood_dark", (0.34, 0.23, 0.15))
m_board = K.mat("M_wood_board", (0.66, 0.58, 0.44))
m_roof = K.mat("M_roof_metal_slate", (0.44, 0.45, 0.52), rough=0.6, metal=0.2)
m_roof_r = K.mat("M_roof_metal_slate_dark", (0.33, 0.34, 0.40), rough=0.6, metal=0.2)
m_soffit = K.mat("M_wood_soffit", (0.42, 0.30, 0.21))
m_dark = K.mat("M_interior_dark", (0.10, 0.08, 0.07))
m_cloth = K.mat("M_cloth_cream", (0.93, 0.89, 0.78))
m_ink = K.mat("M_ink", (0.35, 0.12, 0.08))
m_mat = K.mat("M_floor_green", (0.30, 0.48, 0.28))
m_counter = K.mat("M_counter_white", (0.90, 0.88, 0.82))
m_metal = K.mat("M_metal_dark", (0.22, 0.22, 0.24), rough=0.5, metal=0.6)
m_gas = K.mat("M_gas_tank", (0.45, 0.28, 0.20), rough=0.5, metal=0.3)
m_paper = K.mat("M_paper_lantern_glow", (0.95, 0.90, 0.78), emit=(1.0, 0.78, 0.45))
m_ember = K.mat("M_ember_glow", (0.9, 0.35, 0.1), emit=(1.0, 0.42, 0.12))
m_glass = K.mat("M_glass_dark", (0.16, 0.20, 0.26), rough=0.2)
m_poster = K.mat("M_paper", (0.92, 0.90, 0.84))
m_stone = K.mat("M_stone", (0.55, 0.52, 0.48))

X0, X1 = -6.0, 6.0          # gövde
YF, YB = 0.0, 6.9           # ön / arka duvar
WALL_H = 3.0
XS = 1.0                    # tezgâh bölümü x0..XS, kapalı bölüm XS..X1
T = 0.2

# --- gövde duvarları
# ön duvar: tezgâh bölümü tamamen açık (0..2.75), sağ bölüm pencereli
P.wall(root, "front_wall", 'X', YF + T / 2, X0, X1, 0, WALL_H, T, m_wall,
       openings=[(X0 + T, XS, 0, 2.62), (2.4, 4.6, 1.25, 2.25)])
P.wall(root, "back_wall", 'X', YB - T / 2, X0, X1, 0, WALL_H, T, m_wall, openings=[(-4.2, -3.2, 0, 2.2)])
P.wall(root, "left_wall", 'Y', X0 + T / 2, YF, YB, 0, WALL_H, T, m_wall)
P.wall(root, "right_wall", 'Y', X1 - T / 2, YF, YB, 0, WALL_H, T, m_wall, openings=[(2.5, 4.0, 1.25, 2.1)])
# iç dolgu (tezgâh arkası mutfak + kapalı bölüm): katı kütle, oyuncu içeri girmez (iç mekân ayrı)
KY = 4.6   # mutfak (satıcı alanı + ocak) 2,6..KY arası açık; arkası koyu katı kütle (iç mekân ayrı)
K.box(root, "core_kitchen", ((X0 + XS) / 2, (KY + YB - T) / 2, WALL_H / 2), (XS - X0 - 2 * T, YB - T - KY, WALL_H), m_dark, col=True)
K.box(root, "core_right", ((XS + X1) / 2, (YF + T + YB - T) / 2, WALL_H / 2), (X1 - XS - T, YB - YF - 2 * T - 0.4, WALL_H - 0.05), m_dark, col=True)

mb = P.MB()   # 0 ahşap, 1 koyu ahşap, 2 tahta, 3 koyu iç, 4 bez, 5 mürekkep, 6 yeşil, 7 tezgâh, 8 metal, 9 cam, 10 kâğıt, 11 taş, 12 sıva
# taş kaide şeridi (tüm çevre)
mb.box(((XS + X1) / 2 + 0.03, YF - 0.06, 0.12), (X1 - XS + 0.06, 0.14, 0.24), 11)
mb.box((X1 + 0.06, (YF + YB) / 2, 0.12), (0.14, YB - YF + 0.12, 0.24), 11)
mb.box((X0 - 0.06, (YF + YB) / 2, 0.12), (0.14, YB - YF + 0.12, 0.24), 11)
for xa, xb in ((X0 - 0.06, -4.32), (-3.08, X1 + 0.06)):   # arka etek mutfak kapısında kesilir
    mb.box(((xa + xb) / 2, YB + 0.06, 0.12), (xb - xa, 0.14, 0.24), 11)
# köşe dikmeleri + üst kuşak kirişi
for x in (X0, XS, X1):
    mb.box((x, YF - 0.05, WALL_H / 2), (0.24, 0.24, WALL_H), 0)
mb.box((0, YF - 0.08, WALL_H - 0.12), (X1 - X0 + 0.3, 0.2, 0.24), 1)
# tezgâh bölümü: yeşil zemin, tezgâh, koyu mutfak, tabureler
mb.box(((X0 + XS) / 2, 1.3, 0.02), (XS - X0 - 2 * T, 2.6, 0.04), 6)
mb.box(((X0 + XS) / 2, 2.35, 0.5), (XS - X0 - 2 * T, 0.5, 1.0), 2)            # tezgâh gövdesi
mb.box(((X0 + XS) / 2, 2.3, 1.03), (XS - X0 - 2 * T, 0.66, 0.06), 7)         # tezgâh tablası (1,06 m)
mb.box(((X0 + XS) / 2, 2.62, 1.2), (XS - X0 - 2 * T, 0.14, 0.28), 7)         # tezgâh üstü servis rafı (kaynaktaki beyaz bant)
# mutfak: satıcı alanı (2,7..3,5 boş), ahşap zemin, tuğla ocak + iki kazan, arka raf + kâseler, tavanda koyu kiriş
mb.box(((X0 + XS) / 2, (2.6 + KY) / 2, 0.02), (XS - X0 - 2 * T, KY - 2.6, 0.04), 2)
mb.box((X0 + 2.2, 3.95, 0.43), (3.0, 0.7, 0.86), 11)                          # tuğla / taş ocak gövdesi
mb.box((X0 + 2.2, 3.95, 0.88), (3.1, 0.78, 0.05), 7)                           # ocak tablası
for ox in (X0 + 1.4, X0 + 3.0):
    mb.box((ox, 3.58, 0.42), (0.55, 0.05, 0.32), 14)                          # ateş ağzı (içi kor ışıklı)
    mb.tube((ox, 3.95, 0.9), (ox, 3.95, 1.45), 0.32, 8, segs=14)               # kazan (et suyu / haşlama)
    mb.tube((ox, 3.95, 1.45), (ox, 3.95, 1.5), 0.35, 8, segs=14)               # kazan ağzı kenarı
    mb.tube((ox + 0.25, 3.95, 1.52), (ox + 0.25, 3.95, 1.95), 0.02, 1, segs=4)  # kepçe sapı
mb.box((X0 + 2.2, 4.25, 2.05), (3.0, 0.05, 1.3), 1)                            # ocak arkası sıçrama tahtası
mb.box((X0 + 4.6, 4.3, 1.55), (1.6, 0.3, 0.04), 0)                             # kâse rafı
for k in range(5):
    mb.ball((X0 + 3.95 + k * 0.32, 4.3, 1.62), 0.12, (1, 1, 0.5), 7, segs=10, rings=4)
mb.box((X0 + 4.6, 3.95, 0.45), (1.6, 0.6, 0.9), 0)                             # hazırlık tezgâhı
mb.box(((X0 + XS) / 2, 2.62, 2.35), (XS - X0 - 2 * T, 0.1, 0.5), 1)          # üst koyu kuşak
mb.box((X0 + T + 0.02, 1.3, 1.3), (0.04, 2.6, 2.6), 12)                     # sol iç yan yüz
for k in range(6):
    x = X0 + 0.95 + k * 1.0
    P.stool(mb, (x, 1.55, 0.04), 1, 8, h=0.72)
# pencere (sağ bölüm, ön): pervaz + kafes + koyu cam + küçük saçak
P.opening_frame(mb, 'X', YF, 2.4, 4.6, 1.25, 2.25, 1, 9, depth=0.18)
P.lattice(mb, 'X', YF + 0.05, 2.4, 4.6, 1.25, 2.25, 1, n=5, bar=0.05, face=-1, horiz=1)
P.opening_frame(mb, 'Y', X1, 2.5, 4.0, 1.25, 2.1, 1, 9, depth=-0.18, face=1)
P.lattice(mb, 'Y', X1 - 0.05, 2.5, 4.0, 1.25, 2.1, 1, n=4, bar=0.05, face=1, horiz=1)
# sağ bölüm alt tahta kaplama (dikey tahtalar 1,2 m)
x = XS + 0.2
while x < X1 - 0.1:
    mb.box((x, YF - 0.03, 0.72), (0.19, 0.05, 1.0), 2)
    x += 0.21
mb.box(((XS + X1) / 2, YF - 0.06, 1.24), (X1 - XS, 0.08, 0.06), 1)
y = YF + 0.2
while y < YB - 0.1:
    mb.box((X1 + 0.03, y, 0.72), (0.05, 0.19, 1.0), 2)
    y += 0.21
# duvara yapışık ilan kâğıtları (ince 3B kâğıt, üzerinde kabarık çizgi)
for i, (px, pz, rz) in enumerate([(1.55, 2.35, 0.12), (2.0, 1.7, -0.08), (4.95, 2.45, 0.1), (5.4, 1.85, -0.06)]):
    mb.box((px, YF - 0.015, pz), (0.32, 0.01, 0.5), 10, rot=(0, rz, 0))
    P.glyphs(mb, (px, YF - 0.02, pz), 0.12, 3, 5, 'X', True, '-Y', seed=20 + i, depth=0.008)
# gaz tüpleri (kaynaktaki iki tüp) + duvar borusu
for gx in (1.55, 2.05):
    mb.tube((gx, YF - 0.35, 0.0), (gx, YF - 0.35, 1.25), 0.2, 13, segs=14)
    mb.ball((gx, YF - 0.35, 1.25), 0.2, (1, 1, 0.55), 13, segs=14, rings=6)
    mb.tube((gx, YF - 0.35, 1.3), (gx, YF - 0.35, 1.42), 0.05, 8, segs=8)
mb.tube((1.8, YF - 0.12, 1.53), (1.8, YF - 0.12, 2.05), 0.03, 8, segs=6)
mb.tube((1.8, YF - 0.12, 2.05), (1.8, YF + 0.15, 2.05), 0.03, 8, segs=6)         # gaz hattı duvardan içeri (ocağa)
mb.box((1.8, YF - 0.06, 2.05), (0.12, 0.08, 0.12), 8)                           # duvar geçiş flanşı
for gx in (1.55, 2.05):
    mb.tube((gx, YF - 0.35, 1.42), (1.8, YF - 0.12, 1.55), 0.025, 8, segs=6)
# sol köşe: kollu fener (kaynakta solda asılı uzun kâğıt fener, üstünde yazı)
mb.box((X0 - 0.35, YF - 0.25, 2.62), (0.8, 0.07, 0.07), 1)
for hx in (X0 + 0.3, (X0 + XS) / 2, XS - 0.15):   # noren çubuğu askıları (saçak altına)
    mb.tube((hx, YF - 0.22, 2.64), (hx, YF - 0.22, 2.86), 0.015, 8, segs=4)
P.opening_frame(mb, 'X', YB, -4.2, -3.2, 0, 2.2, 1, 3, depth=-0.3, face=1, sill=False)   # arka (mutfak) kapısı
mb.box((-3.7, YB + 0.25, 0.07), (1.3, 0.45, 0.14), 11)                          # arka kapı eşik taşı
mb.obj(root, "details", [m_wood, m_wood_d, m_board, m_dark, m_cloth, m_ink, m_mat, m_counter, m_metal, m_glass, m_poster, m_stone, m_wall, m_gas, m_ember])

# tezgâh çarpışması (oturma tezgâhı katı)
K.box(root, "counter_c", ((X0 + XS) / 2, 2.35, 0.53), (XS - X0 - 2 * T, 0.66, 1.06), m_board).name = "counter-colonly"

# --- noren: tezgâh açıklığı boyunca 6 krem şerit, her birinde tek karakter (kabarık koyu çizgi); rüzgârda salınır
P.noren_strips(root, "noren", X0 + 0.25, XS - 0.1, 2.62, 0.78, YF - 0.22, 6, [m_cloth, m_ink, m_wood_d], gap=0.06,
               glyph_seed=100, amp=0.09)

# --- çatı: alçak kalça çatı (sac, koyu gri-mor) + tezgâh üstünde ucu kıvrık öne saçak
P.roof(root, "roof_main", 0, (YF + YB) / 2, 13.0, 7.9, WALL_H, 1.55,
       [m_roof, m_wood_d, m_soffit, m_wall, m_roof_r, m_roof_r], rib_pitch=0.36, rib_r=0.04, ridge_r=0.12)
P.shed(root, "front_eave", X0 - 0.5, XS + 0.25, YF - 1.05, YF + 0.05, 2.62, 2.98, [m_roof, m_wood_d, m_roof_r],
       thick=0.1, curve=0.16, nseg=5, rib_pitch=0.36, rib_r=0.04)
# sağ pencere küçük saçağı
P.shed(root, "win_awning", 2.2, 4.8, YF - 0.6, YF, 2.35, 2.6, [m_roof, m_wood_d, m_roof_r], thick=0.06, rib_pitch=0.3,
       rib_r=0.03, col=False, fascia=0.08)

K.bevel_all(0.012)
P.hanging_lantern(root, "lantern", (X0 - 0.62, YF - 0.25, 1.95), 0.28, 0.85, [m_paper, m_wood_d, m_ink], hang=0.25, seed=7)
P.bake_loop(NAME)
P.clear_outputs(NAME)
K.finish(root, NAME)
P.check_glb(NAME)
P.closeup(NAME, (-1.0, 0.5, 1.6), 9.5, 18, 8)
P.closeup(NAME, (-2.5, 1.0, 1.2), 4.5, -25, 4, tag="counter")
