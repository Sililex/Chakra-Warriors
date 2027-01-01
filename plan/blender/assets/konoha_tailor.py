"""Konoha terzi (16 x 12 x 8 m). Tarif (plan): öne taşan kumaş rayı, yamalı kısa tente, yan yüzde ahşap kurutma çerçevesi.
Kaynak: refs/konoha_kat/shop_Yamanakas_flower_shop.PNG (Konoha dükkânı: sıva cephe, kiremit saçak, cephe levhası,
dükkân önüne taşan mal sergisi), refs/konoha/_sheet.jpg (renkler). Terzinin kendi görseli Narutopedia'da yok.
Asılı kumaşlar (raydaki ve kurutma çerçevesindeki) rüzgârda salınır.
Orijin = kapı önü zemin ortası, giriş -Y.
"""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import asset_kit as K
import konoha_shop_parts as P
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import duz_cati

K.reset()
NAME = "konoha_tailor"
root = K.root(NAME)
m_wall = K.mat("M_plaster", (0.89, 0.83, 0.71))
m_wood = K.mat("M_wood", (0.52, 0.36, 0.22))
m_wood_d = K.mat("M_wood_dark", (0.30, 0.21, 0.14))
m_dark = K.mat("M_interior_dark", (0.09, 0.08, 0.08))
m_tile = K.mat("M_roof_tile_red", (0.70, 0.24, 0.18))
m_tile_r = K.mat("M_roof_tile_red_dark", (0.54, 0.17, 0.13))
m_ridge = K.mat("M_roof_ridge_dark", (0.28, 0.16, 0.12))
m_soffit = K.mat("M_wood_soffit", (0.42, 0.30, 0.21))
m_stone = K.mat("M_stone", (0.58, 0.55, 0.50))
m_board = K.mat("M_sign_board", (0.80, 0.68, 0.46))
m_ink = K.mat("M_ink", (0.12, 0.10, 0.09))
m_metal = K.mat("M_metal_dark", (0.22, 0.22, 0.24), rough=0.5, metal=0.6)
CL = [K.mat("M_cloth_indigo", (0.17, 0.22, 0.45)), K.mat("M_cloth_red", (0.74, 0.20, 0.18)),
      K.mat("M_cloth_ochre", (0.86, 0.66, 0.26)), K.mat("M_cloth_green", (0.30, 0.55, 0.38)),
      K.mat("M_cloth_white", (0.93, 0.92, 0.88)), K.mat("M_cloth_purple", (0.48, 0.30, 0.55)),
      K.mat("M_cloth_teal", (0.22, 0.52, 0.56))]

X0, X1, Y0, Y1 = -7.2, 7.2, 0.0, 11.0
H = 5.2
DOOR = (0.6, 2.6)
WIN = (-5.8, -0.6)

P.body(root, "body", X0, X1, Y0, Y1, H, m_wall, m_dark,
       front=[(DOOR[0], DOOR[1], 0, 2.4), (WIN[0], WIN[1], 0.8, 2.5), (3.6, 6.2, 1.2, 2.4), (-5.0, -1.5, 3.4, 4.4), (3.4, 6.0, 3.4, 4.4)],
       right=[(2.5, 5.0, 1.2, 2.4), (6.5, 9.0, 3.4, 4.4)], left=[(3.0, 8.0, 3.4, 4.4)])
duz_cati.kur(root, "roof", -8.00, 8.00, (Y0 + Y1) / 2 - 6.00, (Y0 + Y1) / 2 + 6.00, H, m_tile, m_tile_r, m_wall, tohum=12, esya=("kulube", "ip"))   # düz, yürünür çatı (sivri çatı yalnız önemli binada)

mb = P.MB()   # 0 ahşap 1 koyu ahşap 2 koyu 3 taş 4 levha 5 yazı 6 metal, 7.. kumaşlar
mb.box((0, Y1 + 0.05, 0.25), (X1 - X0 + 0.1, 0.1, 0.5), 3)
for xa, xb in ((X0 - 0.05, DOOR[0] - 0.12), (DOOR[1] + 0.12, X1 + 0.05)):   # ön etek kapıda kesilir
    mb.box(((xa + xb) / 2, Y0 - 0.05, 0.25), (xb - xa, 0.1, 0.5), 3)
for x in (X0 - 0.05, X1 + 0.05):
    mb.box((x, (Y0 + Y1) / 2, 0.25), (0.1, Y1 - Y0 + 0.1, 0.5), 3)
for x in (X0, X1):
    for y in (Y0, Y1):
        mb.box((x, y, H / 2), (0.26, 0.26, H), 1)
for z in (3.0, H - 0.12):
    mb.box((0, Y0 - 0.06, z), (X1 - X0 + 0.2, 0.12, 0.2), 1)
    mb.box((X1 + 0.06, (Y0 + Y1) / 2, z), (0.12, Y1 - Y0 + 0.2, 0.2), 1)
    mb.box((X0 - 0.06, (Y0 + Y1) / 2, z), (0.12, Y1 - Y0 + 0.2, 0.2), 1)
P.opening_frame(mb, 'X', Y0, DOOR[0], DOOR[1], 0, 2.4, 1, 2, depth=0.85, sill=False)
mb.box(((DOOR[0] + DOOR[1]) / 2, Y0 - 0.22, 0.06), (DOOR[1] - DOOR[0] + 0.4, 0.44, 0.12), 3)   # kapı eşik taşı
for sx in (0.3, 6.2):   # tente taşıyıcı demir kolları (duvardan tente ucuna)
    mb.tube((sx, Y0, 2.2), (sx, Y0 - 0.95, 2.73), 0.025, 6, segs=6)
# vitrin: ardında katlanmış kumaş topları (renkli silindir yığını) koyu derinlikte
P.opening_frame(mb, 'X', Y0, WIN[0], WIN[1], 0.8, 2.5, 1, 2, depth=0.6)
for k in range(1, 4):
    mb.box((WIN[0] + (WIN[1] - WIN[0]) * k / 4, Y0 + 0.03, 1.65), (0.05, 0.05, 1.7), 1)
mb.box(((WIN[0] + WIN[1]) / 2, Y0 + 0.41, 0.95), (WIN[1] - WIN[0] - 0.1, 0.4, 0.05), 0)
mb.box(((WIN[0] + WIN[1]) / 2, Y0 + 0.41, 1.65), (WIN[1] - WIN[0] - 0.1, 0.4, 0.05), 0)
i = 0
for zs in (0.97, 1.67):
    x = WIN[0] + 0.3
    while x < WIN[1] - 0.25:
        for j in range(2):
            mb.tube((x - 0.14, Y0 + 0.35, zs + 0.11 + j * 0.2), (x + 0.14, Y0 + 0.35, zs + 0.11 + j * 0.2), 0.1, 7 + (i + j * 3) % 7, segs=10)
        x += 0.36; i += 1
for a, b, z0, z1 in ((3.6, 6.2, 1.2, 2.4), (-5.0, -1.5, 3.4, 4.4), (3.4, 6.0, 3.4, 4.4)):
    P.opening_frame(mb, 'X', Y0, a, b, z0, z1, 1, 2, depth=0.3)
    P.lattice(mb, 'X', Y0 + 0.02, a, b, z0, z1, 1, n=int((b - a) / 0.3), bar=0.05, face=-1, horiz=1)
for a, b, z0, z1 in ((2.5, 5.0, 1.2, 2.4), (6.5, 9.0, 3.4, 4.4)):
    P.opening_frame(mb, 'Y', X1, a, b, z0, z1, 1, 2, depth=-0.3, face=1)
    P.lattice(mb, 'Y', X1 - 0.02, a, b, z0, z1, 1, n=8, bar=0.05, face=1, horiz=1)
P.opening_frame(mb, 'Y', X0, 3.0, 8.0, 3.4, 4.4, 1, 2, depth=0.3, face=-1)
P.lattice(mb, 'Y', X0 + 0.02, 3.0, 8.0, 3.4, 4.4, 1, n=14, bar=0.05, face=-1, horiz=1)
# cephe levhası (kapı üstü, kat kuşağının üstünde)
P.sign(mb, (1.6, Y0 - 0.1, 3.75), 2.4, 0.6, 4, 1, 5, 3, face='-Y', seed=33)
# öne taşan kumaş rayı: duvardan çıkan iki konsol + uzun yuvarlak ray (vitrin önünde)
RY, RZ = Y0 - 1.5, 2.75
for x in (WIN[0] - 0.2, WIN[1] + 0.2):
    mb.box((x, (Y0 + RY) / 2, RZ + 0.05), (0.12, abs(RY) + 0.1, 0.12), 1)
    mb.tube((x, Y0 - 0.05, RZ - 0.7), (x, RY + 0.5, RZ), 0.04, 1, segs=6)
mb.tube((WIN[0] - 0.35, RY, RZ), (WIN[1] + 0.35, RY, RZ), 0.045, 6, segs=8)
# yan yüz (sol, -X) ahşap kurutma çerçevesi: iki A ayak + üç yatay sırık
FX = X0 - 1.6
for fy in (2.0, 9.0):
    mb.tube((FX - 0.7, fy, 0), (FX, fy, 2.6), 0.06, 0, segs=6)
    mb.tube((FX + 0.7, fy, 0), (FX, fy, 2.6), 0.06, 0, segs=6)
    mb.tube((FX - 0.4, fy, 1.1), (FX + 0.4, fy, 1.1), 0.04, 0, segs=6)
for dz, dx in ((2.55, 0.0),):
    mb.tube((FX + dx, 1.7, dz), (FX + dx, 9.3, dz), 0.05, 0, segs=6)
mb.obj(root, "details", [m_wood, m_wood_d, m_dark, m_stone, m_board, m_ink, m_metal] + CL)

# kurutma çerçevesi çarpışması (ince sırık hattı katı; ayaklar arası geçilmez)
K.box(root, "frame_c", (FX, 5.5, 1.3), (1.4, 7.2, 2.6), m_wood).name = "dry_frame-colonly"

# yamalı kısa tente: kapı + sağ pencere üstünde, farklı renk bez yamalar (kabarık), dikişli
AW = (DOOR[0] - 0.4, 6.6, Y0 - 1.1, Y0, 2.75, 3.05)
P.shed(root, "awning", AW[0], AW[1], AW[2], AW[3], AW[4], AW[5], [CL[2], m_wood_d, m_wood_d], thick=0.05, ribs=False, fascia=0.1)
pb = P.MB()
import random
rnd = random.Random(5)
ang = math.atan2(AW[5] - AW[4], AW[3] - AW[2])
x = AW[0] + 0.05
while x < AW[1] - 0.2:
    w = rnd.uniform(0.6, 1.1)
    w = min(w, AW[1] - 0.05 - x)
    for t0, t1 in ((0.05, 0.5), (0.5, 0.95)):
        if rnd.random() < 0.8:
            y0 = AW[2] + (AW[3] - AW[2]) * t0; y1 = AW[2] + (AW[3] - AW[2]) * t1
            z0 = AW[4] + (AW[5] - AW[4]) * t0; z1 = AW[4] + (AW[5] - AW[4]) * t1
            pb.box((x + w / 2, (y0 + y1) / 2, (z0 + z1) / 2 + 0.015), (w - 0.06, (y1 - y0) / math.cos(ang) - 0.04, 0.02),
                   rnd.randrange(len(CL)), rot=(ang, 0, 0))
    x += w
pb.obj(root, "awning_patches", CL)

# raydaki asılı kumaşlar (her biri ayrı, rüzgârda salınır) — çeşitli boy, renk
k = 0
x = WIN[0] - 0.1
while True:
    w = 0.55 + 0.15 * (k % 3)
    if x + w > WIN[1] + 0.3:
        break
    L = 1.3 + 0.25 * ((k * 5) % 3)
    cb = P.MB()
    cb.box((x + w / 2, RY, RZ - 0.05 - L / 2), (w - 0.06, 0.03, L), 0)
    cb.tube((x + 0.03, RY, RZ - 0.03), (x + w - 0.03, RY, RZ - 0.03), 0.06, 0, segs=8)   # ray üstüne katlanan kısım
    o = P.pivot_obj(root, "rail_cloth_%d" % k, cb, [CL[(k * 3 + 1) % len(CL)]], (x + w / 2, RY, RZ))
    P.swing(o, ax=0.09, ay=0.03, phase=k * 0.8)
    x += w + 0.04
    k += 1
# kurutma çerçevesindeki uzun kumaşlar (sırığa sarkıtılmış, iki yana iner)
fy = 2.1
j = 0
while fy < 8.9:
    w = 1.0 + 0.3 * (j % 2)
    cb = P.MB()
    L = 1.6 + 0.3 * (j % 3)
    cb.box((FX - 0.05, fy + w / 2, 2.55 - L / 2), (0.025, w - 0.08, L), 0)
    cb.box((FX + 0.05, fy + w / 2, 2.55 - L * 0.4), (0.025, w - 0.08, L * 0.8), 0)
    cb.tube((FX, fy + 0.04, 2.6), (FX, fy + w - 0.04, 2.6), 0.07, 0, segs=8)
    o = P.pivot_obj(root, "dry_cloth_%d" % j, cb, [CL[(j * 2 + 3) % len(CL)]], (FX, fy + w / 2, 2.6))
    P.swing(o, ay=0.07, ax=0.02, phase=j * 0.9 + 0.5)
    fy += w + 0.12
    j += 1

K.bevel_all(0.012)
P.bake_loop(NAME)
P.clear_outputs(NAME)
K.finish(root, NAME)
P.check_glb(NAME)
P.closeup(NAME, (-2.0, 0.0, 2.0), 13.0, -28, 8)
