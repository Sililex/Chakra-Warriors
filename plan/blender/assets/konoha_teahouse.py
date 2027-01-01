"""Konoha çay / dango evi (16 x 12 x 7 m). Tarif (plan): alçak saçak, açık köşe, kırmızı oturma sekileri (kırmızı örtülü
bank), önünde şemsiye.
KAYNAK: refs/konoha_kat/shop_Dango_Shop.png (Konoha dango dükkânı): yeşil oluklu saç çatı + cephe boyu alçak yeşil
saçak, açık ön bölümde ahşap masa / banklar, kapı üstünde indigo noren (beyaz yuvarlak armalı), saçak üstünde üç büyük
yuvarlak beyaz tabela (mavi yazı), sağda küçük yeşil saçaklı çıtalı pencere, tahta kaplama cephe.
Mantık: açık köşede oturma sekileri + arkasında çay tezgâhı (satıcı alanı, mangal üstünde çaydanlık, kor ışıklı),
tezgâhın arkası rafa / iç kapıya açılır; şemsiye ağırlıklı taş ayaklıkta.
Orijin = kapı önü zemin ortası, giriş -Y.
"""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import asset_kit as K
import konoha_shop_parts as P

K.reset()
NAME = "konoha_teahouse"
root = K.root(NAME)
m_board_w = K.mat("M_wood_board", (0.84, 0.70, 0.50))
m_wall = K.mat("M_plaster", (0.88, 0.82, 0.70))
m_wood = K.mat("M_wood", (0.55, 0.38, 0.23))
m_wood_d = K.mat("M_wood_dark", (0.32, 0.22, 0.14))
m_dark = K.mat("M_interior_dark", (0.09, 0.08, 0.08))
m_roof = K.mat("M_roof_metal_green", (0.32, 0.56, 0.34), rough=0.6, metal=0.15)
m_roof_r = K.mat("M_roof_metal_green_dark", (0.22, 0.42, 0.25), rough=0.6, metal=0.15)
m_soffit = K.mat("M_wood_soffit", (0.42, 0.30, 0.21))
m_red = K.mat("M_cloth_red", (0.78, 0.16, 0.14))
m_indigo = K.mat("M_cloth_indigo", (0.20, 0.24, 0.52))
m_white = K.mat("M_cloth_white", (0.93, 0.92, 0.88))
m_disc = K.mat("M_sign_disc", (0.90, 0.93, 0.95))
m_ink = K.mat("M_ink_blue", (0.15, 0.30, 0.50))
m_stone = K.mat("M_stone", (0.58, 0.55, 0.50))
m_metal = K.mat("M_metal_dark", (0.22, 0.22, 0.24), rough=0.5, metal=0.6)
m_ember = K.mat("M_ember_glow", (0.9, 0.35, 0.1), emit=(1.0, 0.42, 0.12))
m_tatami = K.mat("M_floor_green", (0.45, 0.58, 0.36))
m_cer = K.mat("M_ceramic_jar", (0.78, 0.66, 0.46), rough=0.4)
m_umb = K.mat("M_umbrella_red", (0.82, 0.18, 0.15))

X0, X1, Y0, Y1 = -7.0, 7.0, 0.0, 8.0
H = 4.0           # duvar üstü
EZ = 2.75         # alçak saçak / açık köşe kiriş altı
OC = -1.5         # açık köşe x0..OC, y0..OY
OY = 4.0
DOOR = (1.0, 2.8)
WINR = (4.2, 6.2)
T = 0.2

P.wall(root, "front", 'X', Y0 + T / 2, X0, X1, 0, H, T, m_board_w,
       openings=[(X0, OC, 0, EZ), (DOOR[0], DOOR[1], 0, 2.4), (WINR[0], WINR[1], 1.2, 2.3)])
P.wall(root, "left", 'Y', X0 + T / 2, Y0, Y1, 0, H, T, m_board_w, openings=[(Y0, OY, 0, EZ)])
P.wall(root, "right", 'Y', X1 - T / 2, Y0 + T, Y1 - T, 0, H, T, m_board_w, openings=[(3.0, 5.0, 1.2, 2.3)])
P.wall(root, "back", 'X', Y1 - T / 2, X0, X1, 0, H, T, m_board_w, openings=[(-4.0, -3.0, 0, 2.2)])
# açık köşenin iç duvarları (arka: iç kapı; yan: dükkâna geçiş)
P.wall(root, "nook_back", 'X', OY + T / 2, X0 + T, OC + T, 0, EZ, T, m_wall, openings=[(-4.9, -3.95, 0, 2.2)])
P.wall(root, "nook_side", 'Y', OC + T / 2, Y0 + T, OY, 0, EZ, T, m_wall)
K.box(root, "core_a", ((OC + T + X1 - T) / 2, (Y0 + 0.9 + Y1 - T) / 2, H / 2), (X1 - OC - 2 * T - 0.2, Y1 - T - Y0 - 0.9, H - 0.02), m_dark, col=True)
K.box(root, "core_b", ((X0 + T + OC + T) / 2, (OY + 0.9 + Y1 - T) / 2, H / 2), (OC - X0 - 0.1, Y1 - T - OY - 0.9, H - 0.02), m_dark, col=True)
K.box(root, "nook_ceiling", ((X0 + OC) / 2, OY / 2, EZ + 0.04), (OC - X0, OY, 0.08), m_soffit)
K.box(root, "lid", (0, Y1 / 2, H - 0.03), (X1 - X0 - 0.1, Y1 - 0.1, 0.06), m_dark)

mb = P.MB()   # 0 ahşap 1 koyu 2 koyu iç 3 kırmızı 4 taş 5 metal 6 kor 7 tatami 8 seramik 9 tahta 10 sıva
# tahta kaplama derzleri (ön ve sağ yüz, dikey levhalar) + köşe dikmeleri
x = X0 + 0.5
while x < X1:
    if not (X0 < x < OC):
        mb.box((x, Y0 - 0.012, H / 2 if x > OC else (EZ + H) / 2), (0.03, 0.025, H if x > OC else H - EZ), 1)
    x += 0.9
for (px, py) in ((X0, Y0), (OC, Y0), (X1, Y0), (X0, OY), (X0, Y1), (X1, Y1)):
    mb.box((px, py, H / 2), (0.26, 0.26, H), 1)
mb.box(((X0 + OC) / 2, Y0 - 0.02, EZ + 0.12), (OC - X0, 0.28, 0.24), 1)   # açık köşe kirişi
mb.box((X0 - 0.02, OY / 2, EZ + 0.12), (0.28, OY, 0.24), 1)
# açık köşe zemini (taş döşeme, 0,12 yükseltilmiş) + eşik
mb.box(((X0 + OC) / 2, OY / 2, 0.06), (OC - X0, OY, 0.12), 4)
# kırmızı örtülü sekiler: ahşap bank + üstünü örten, kenarlardan sarkan kırmızı keçe
def seki(x0, x1, y, d, along='X'):
    if along == 'X':
        P.bench(mb, x0, x1, y, d, 0.46, 0, 1, axis='X', z=0.12)
        mb.box(((x0 + x1) / 2, y, 0.12 + 0.475), (x1 - x0 + 0.06, d + 0.06, 0.03), 3)
        for s in (-1, 1):
            mb.box(((x0 + x1) / 2, y + s * (d / 2 + 0.03), 0.12 + 0.4), (x1 - x0 + 0.06, 0.02, 0.17), 3)
    else:
        P.bench(mb, x0, x1, y, d, 0.46, 0, 1, axis='Y', z=0.12)
        mb.box((y, (x0 + x1) / 2, 0.12 + 0.475), (d + 0.06, x1 - x0 + 0.06, 0.03), 3)
        for s in (-1, 1):
            mb.box((y + s * (d / 2 + 0.03), (x0 + x1) / 2, 0.12 + 0.4), (0.02, x1 - x0 + 0.06, 0.17), 3)
seki(-5.9, -3.9, 0.75, 0.7)
seki(0.4, 2.0, X0 + 0.65, 0.7, along='Y')
# çay tezgâhı (açık köşenin arkasında, satıcı alanı tezgâh ile iç duvar arasında 0,9 m)
mb.box((-5.15, 2.75, 0.12 + 0.48), (2.9, 0.55, 0.96), 9)
mb.box((-5.15, 2.72, 0.12 + 0.99), (3.05, 0.7, 0.06), 0)
mb.box((-3.5, 3.3, 0.12 + 0.48), (0.55, 1.4, 0.96), 9)                          # tezgâh kanadı (L)
mb.box((-3.5, 3.3, 0.12 + 0.99), (0.7, 1.4, 0.06), 0)
# tezgâh üstü: kor ışıklı mangal + demir çaydanlık, dango tabağı, çay kâseleri
mb.box((-6.1, 2.75, 1.25), (0.42, 0.42, 0.22), 8)
mb.box((-6.1, 2.75, 1.365), (0.34, 0.34, 0.02), 6)
mb.ball((-6.1, 2.75, 1.5), 0.17, (1, 1, 0.75), 5, segs=12, rings=6)
mb.tube((-6.1, 2.75, 1.6), (-6.1, 2.75, 1.66), 0.05, 5, segs=8)
mb.tube((-5.95, 2.75, 1.52), (-5.82, 2.75, 1.6), 0.025, 5, segs=6)
for k in range(4):
    mb.tube((-5.4 + k * 0.22, 2.6, 1.17), (-5.4 + k * 0.22, 2.6, 1.26), 0.05, 8, segs=8)
mb.box((-4.4, 2.65, 1.18), (0.5, 0.22, 0.03), 0)
for k in range(3):   # dango şişleri (üçer top)
    for j in range(3):
        mb.ball((-4.55 + k * 0.15, 2.65, 1.23 + j * 0.0), 0.035, (1, 1, 1), [3, 10, 7][j], segs=6, rings=4)
# iç duvarda raf + çay kavanozları
mb.box((-5.9, OY - 0.12, 1.7), (1.6, 0.24, 0.04), 0)
for k in range(4):
    mb.tube((-6.5 + k * 0.4, OY - 0.12, 1.72), (-6.5 + k * 0.4, OY - 0.12, 1.95), 0.08, 8, segs=8)
P.opening_frame(mb, 'X', OY, -4.9, -3.95, 0, 2.2, 1, 2, depth=-0.85, face=-1, sill=False)
# ön kapı (dükkân içi satış) + eşik, sağ çıtalı pencere
P.opening_frame(mb, 'X', Y0, DOOR[0], DOOR[1], 0, 2.4, 1, 2, depth=0.85, sill=False)
mb.box(((DOOR[0] + DOOR[1]) / 2, Y0 - 0.22, 0.06), (DOOR[1] - DOOR[0] + 0.4, 0.44, 0.12), 4)
P.opening_frame(mb, 'X', Y0, WINR[0], WINR[1], 1.2, 2.3, 1, 2, depth=0.3)
P.lattice(mb, 'X', Y0 + 0.02, WINR[0], WINR[1], 1.2, 2.3, 1, n=12, bar=0.05, face=-1, horiz=0)
P.opening_frame(mb, 'Y', X1, 3.0, 5.0, 1.2, 2.3, 1, 2, depth=0.3, face=1)
P.lattice(mb, 'Y', X1 - 0.02, 3.0, 5.0, 1.2, 2.3, 1, n=10, bar=0.05, face=1, horiz=0)
P.opening_frame(mb, 'X', Y1, -4.0, -3.0, 0, 2.2, 1, 2, depth=0.3, face=1, sill=False)
mb.box((-3.5, Y1 + 0.25, 0.06), (1.3, 0.45, 0.12), 4)
# menü tahtası (ayaklı, kapı yanında; kaynaktaki gibi)
mb.box((3.3, Y0 - 0.5, 0.75), (0.55, 0.06, 0.9), 0)
mb.box((3.3, Y0 - 0.54, 0.8), (0.45, 0.02, 0.75), 10)
P.glyphs(mb, (3.3, Y0 - 0.55, 0.8), 0.14, 4, 1, 'X', True, '-Y', seed=5, depth=0.01)
for s in (-1, 1):
    mb.tube((3.3 + s * 0.25, Y0 - 0.5, 0), (3.3 + s * 0.25, Y0 - 0.5, 1.2), 0.025, 0, segs=4)
# önde: dış seki + büyük kırmızı şemsiye (nodate-gasa) — taş ayaklık, gövde, 16 tel, kumaş koni, uç topuz
seki(-5.3, -3.3, -1.85, 0.7)
UX, UY = -4.3, -2.3
UYC = -2.45
mb.tube((UX, UYC, 0), (UX, UYC, 0.25), 0.22, 4, segs=10)        # taş ayaklık (bankın arkasında)
mb.tube((UX, UYC, 0.25), (UX, UYC, 2.45), 0.03, 0, segs=6)
UR, UZ, UH = 1.3, 2.15, 0.5
n = 16
for k in range(n):
    a = 2 * math.pi * k / n
    mb.tube((UX, UYC, UZ + UH), (UX + UR * math.cos(a), UYC + UR * math.sin(a), UZ), 0.012, 1, segs=4)
    mb.tube((UX, UYC, 1.75), (UX + 0.6 * math.cos(a), UYC + 0.6 * math.sin(a), UZ + UH * 0.62), 0.008, 1, segs=3)
mb.obj(root, "details", [m_wood, m_wood_d, m_dark, m_red, m_stone, m_metal, m_ember, m_tatami, m_cer, m_board_w, m_wall])
um = P.MB()
um.tube((UX, UYC, UZ + 0.01), (UX, UYC, UZ + UH + 0.01), UR, 0, segs=16, r2=0.05, cap=False)
um.tube((UX, UYC, UZ + UH), (UX, UYC, UZ + UH + 0.08), 0.07, 1, segs=8)
um.obj(root, "umbrella", [m_umb, m_wood_d])

# alçak ön saçak (yeşil oluklu saç, kaynaktaki gibi cephe boyu) + sağ pencere saçağı + beşik ana çatı
P.shed(root, "low_eave", X0 - 0.35, X1 + 0.35, Y0 - 1.15, Y0, EZ, EZ + 0.4, [m_roof, m_wood_d, m_roof_r], thick=0.1,
       rib_pitch=0.3, rib_r=0.04)
P.roof(root, "roof", 0, Y1 / 2, 16.0, 9.6, H, 2.75, [m_roof, m_wood_d, m_soffit, m_board_w, m_roof_r, m_roof_r],
       gable=True, rib_pitch=0.32, rib_r=0.045, ridge_r=0.13)
# saçak üstünde üç yuvarlak tabela (dango): duvara iki çıta ile bağlı
sg = P.MB()
for i, sx in enumerate((1.0, 1.9, 2.8)):
    sg.tube((sx, Y0 - 0.12, 3.58), (sx, Y0 - 0.02, 3.58), 0.42, 0, segs=24)
    sg.tube((sx, Y0 - 0.14, 3.58), (sx, Y0 - 0.12, 3.58), 0.43, 2, segs=24, cap=False)
    P.glyphs(sg, (sx, Y0 - 0.14, 3.58), 0.5, 1, 1, 'X', False, '-Y', seed=90 + i, depth=0.03)
sg.box((1.9, Y0 - 0.03, 3.58), (2.6, 0.04, 0.08), 3)
sg.obj(root, "disc_signs", [m_disc, m_ink, m_wood_d, m_wood])

# indigo noren (beyaz yuvarlak armalı) kapı üstünde, rüzgârda salınır
P.noren_strips(root, "noren", DOOR[0] - 0.05, DOOR[1] + 0.05, EZ - 0.05, 0.75, Y0 - 0.3, 3, [m_indigo, m_white, m_wood_d],
               gap=0.05, mark='disc', amp=0.08)
nh = P.MB()
for hx in (DOOR[0] - 0.1, DOOR[1] + 0.1):
    nh.tube((hx, Y0 - 0.3, EZ - 0.02), (hx, Y0 - 0.3, EZ + 0.25), 0.015, 0, segs=4)
nh.obj(root, "noren_hooks", [m_metal])

K.bevel_all(0.012)
P.bake_loop(NAME)
P.clear_outputs(NAME)
K.finish(root, NAME)
P.check_glb(NAME)
P.closeup(NAME, (-2.0, 0.0, 1.8), 11.5, 30, 8)
