"""Konoha silah dükkânı (18 x 12 x 8 m). Tarif (plan): koyu taş kaide, iki kalın ahşap dikme, indigo yarım perde (noren),
dış köşede altıgen dükkân levhası; kapı açık okunur.
Kaynak: refs/konoha_kat/shop_Dango_Shop.png (Konoha dükkân cephesi dili: dikmeli açık giriş, üstünde kuşak kirişi, çatı
altı ikinci sundurma, kapı üstü noren), refs/konoha/_sheet.jpg (krem sıva, turuncu kiremit). Silah dükkânının dış
cephe görseli Narutopedia'da yok (yalnız iç: shop_Naruto_and_Tenten.png) → cephe tarifin kendisinden.
Orijin = kapı önü zemin ortası, giriş -Y.
"""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import asset_kit as K
import konoha_shop_parts as P
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import duz_cati

K.reset()
NAME = "konoha_weapon_shop"
root = K.root(NAME)
m_wall = K.mat("M_plaster", (0.88, 0.82, 0.70))
m_stone = K.mat("M_stone_dark", (0.30, 0.29, 0.30))
m_mortar = K.mat("M_mortar_dark", (0.20, 0.19, 0.20))
m_wood = K.mat("M_wood", (0.50, 0.33, 0.20))
m_wood_d = K.mat("M_wood_dark", (0.30, 0.20, 0.13))
m_dark = K.mat("M_interior_dark", (0.08, 0.07, 0.07))
m_tile = K.mat("M_roof_tile_orange", (0.86, 0.45, 0.20))
m_tile_r = K.mat("M_roof_tile_orange_dark", (0.70, 0.33, 0.15))
m_ridge = K.mat("M_roof_ridge_dark", (0.35, 0.22, 0.16))
m_soffit = K.mat("M_wood_soffit", (0.42, 0.30, 0.21))
m_indigo = K.mat("M_cloth_indigo", (0.17, 0.20, 0.42))
m_white = K.mat("M_cloth_white", (0.93, 0.92, 0.88))
m_board = K.mat("M_sign_board", (0.78, 0.66, 0.44))
m_ink = K.mat("M_ink", (0.12, 0.10, 0.09))
m_metal = K.mat("M_metal_steel", (0.62, 0.64, 0.68), rough=0.35, metal=0.8)
m_glass = K.mat("M_glass_dark", (0.16, 0.20, 0.26), rough=0.2)

X0, X1, Y0, Y1 = -8.4, 8.4, 0.0, 11.2
H1 = 3.6          # zemin kat
H = 5.3           # saçak altı
DX = 1.55         # kapı yarı genişliği
DZ = 2.6
WIN = [(-6.9, -3.4), (3.4, 6.9)]
UPW = [(-6.2, -4.2), (-1.0, 1.0), (4.2, 6.2)]

P.body(root, "body", X0, X1, Y0, Y1, H, m_wall, m_dark,
       front=[(-DX, DX, 0, DZ)] + [(a, b, 1.3, 2.8) for a, b in WIN] + [(a, b, 4.3, 4.95) for a, b in UPW],
       left=[(3.0, 6.0, 1.4, 2.8)], right=[(3.0, 6.0, 1.4, 2.8)])

mb = P.MB()   # 0 ahşap 1 koyu ahşap 2 koyu iç 3 cam 4 metal 5 sıva
# köşe dikmeleri + katlar arası kuşak
for x in (X0, X1):
    for y in (Y0, Y1):
        mb.box((x, y, H / 2), (0.3, 0.3, H), 1)
for y in (Y0 - 0.06, Y1 + 0.06):
    mb.box((0, y, H1), (X1 - X0 + 0.2, 0.12, 0.22), 1)
    mb.box((0, y, H - 0.12), (X1 - X0 + 0.2, 0.14, 0.24), 1)
for x in (X0 - 0.06, X1 + 0.06):
    mb.box((x, (Y0 + Y1) / 2, H1), (0.12, Y1 - Y0 + 0.2, 0.22), 1)
    mb.box((x, (Y0 + Y1) / 2, H - 0.12), (0.14, Y1 - Y0 + 0.2, 0.24), 1)
# giriş: iki kalın ahşap dikme + ağır kiriş, eşik, koyu derinlik
for sx in (-1, 1):
    mb.box((sx * (DX + 0.25), Y0 - 0.22, 1.85), (0.48, 0.48, 3.7), 0)
    mb.box((sx * (DX + 0.25), Y0 - 0.22, 0.12), (0.6, 0.6, 0.24), 1)      # dikme ayağı
mb.box((0, Y0 - 0.22, 3.55), (2 * DX + 1.4, 0.52, 0.42), 1)              # kiriş
for sx in (-1, 1):                                                      # kiriş uçları (kibana)
    mb.box((sx * (DX + 1.0), Y0 - 0.22, 3.55), (0.3, 0.44, 0.3), 1)
mb.box((0, Y0 - 0.08, 0.04), (2 * DX, 0.5, 0.08), 1)                     # eşik
P.opening_frame(mb, 'X', Y0, -DX, DX, 0.0, DZ, 1, 2, depth=0.85, sill=False)
# vitrin pencereleri: kalın kafes + arkasında koyu cam + silah rafı silueti (yatay çubuklar, çapraz kılıçlar)
for a, b in WIN:
    P.opening_frame(mb, 'X', Y0, a, b, 1.3, 2.8, 1, 3, depth=0.3)
    P.lattice(mb, 'X', Y0 + 0.02, a, b, 1.3, 2.8, 1, n=8, bar=0.06, face=-1, horiz=1)
    mb.box(((a + b) / 2, Y0 + 0.24, 2.62), (b - a - 0.1, 0.06, 0.06), 0)   # silahların asıldığı askı çıtası
    for k in range(3):   # içerideki duvar rafına asılı kılıç / mızrak siluetleri (koyu camın ardında)
        cx = a + (b - a) * (k + 0.5) / 3
        mb.box((cx - 0.15, Y0 + 0.24, 2.05), (0.05, 0.03, 1.2), 4, rot=(0, 0.5, 0))
        mb.box((cx + 0.15, Y0 + 0.24, 2.05), (0.05, 0.03, 1.2), 4, rot=(0, -0.5, 0))
for x in (X0, X1):
    s = -1 if x < 0 else 1
    P.opening_frame(mb, 'Y', x, 3.0, 6.0, 1.4, 2.8, 1, 3, depth=-s * 0.3, face=s)
    P.lattice(mb, 'Y', x + s * 0.02, 3.0, 6.0, 1.4, 2.8, 1, n=10, bar=0.06, face=s, horiz=1)
for a, b in UPW:
    P.opening_frame(mb, 'X', Y0, a, b, 4.3, 4.95, 1, 3, depth=0.3)
    P.lattice(mb, 'X', Y0 + 0.02, a, b, 4.3, 4.95, 1, n=6, bar=0.05, face=-1, horiz=0)
mb.obj(root, "frames", [m_wood, m_wood_d, m_dark, m_glass, m_metal, m_wall])

# koyu taş kaide (1,0 m) — ön cephede kapı dışında, yanlarda ve arkada boydan
K.courses(root, "plinth_fl", ((X0 - 0.05 + (-DX - 0.55)) / 2, Y0 - 0.07, 0.5), ((-DX - 0.55) - X0 + 0.05, 0.14, 1.0), m_stone, m_mortar, block=(0.7, 0.33), axis='X', seed=2)
K.courses(root, "plinth_fr", (((DX + 0.55) + X1 + 0.05) / 2, Y0 - 0.07, 0.5), (X1 + 0.05 - (DX + 0.55), 0.14, 1.0), m_stone, m_mortar, block=(0.7, 0.33), axis='X', seed=3)
K.courses(root, "plinth_l", (X0 - 0.07, (Y0 + Y1) / 2, 0.5), (0.14, Y1 - Y0, 1.0), m_stone, m_mortar, block=(0.7, 0.33), axis='Y', seed=4)
K.courses(root, "plinth_r", (X1 + 0.07, (Y0 + Y1) / 2, 0.5), (0.14, Y1 - Y0, 1.0), m_stone, m_mortar, block=(0.7, 0.33), axis='Y', seed=5)
K.box(root, "plinth_b", (0, Y1 + 0.07, 0.5), (X1 - X0 + 0.28, 0.14, 1.0), m_stone)
for sx in (-1, 1):
    K.box(root, "plinth_cap_%d" % (sx + 1), (sx * (X1 + 0.15 + DX + 0.5) / 2, Y0 - 0.1, 1.02), (X1 + 0.15 - DX - 0.5, 0.2, 0.06), m_mortar)

# katlar arası öne sundurma (kiremit), giriş üstünde kesintisiz
P.shed(root, "pent", X0 - 0.3, X1 + 0.3, Y0 - 1.3, Y0, 3.72, 4.12, [m_tile, m_wood_d, m_tile_r], thick=0.14, curve=0.08,
       nseg=4, rib_pitch=0.34, rib_r=0.05)
# ana kalça çatı (turuncu kiremit)
duz_cati.kur(root, "roof", -9.00, 9.00, (Y0 + Y1) / 2 - 6.00, (Y0 + Y1) / 2 + 6.00, H, m_tile, m_tile_r, m_wall, tohum=11, esya=("depo", "kulube", "klima"))   # düz, yürünür çatı (sivri çatı yalnız önemli binada)

# indigo yarım noren (kirişten sarkar, beyaz kabarık yazı) — rüzgârda salınır
P.noren_strips(root, "noren", -DX + 0.05, DX - 0.05, 3.32, 1.05, Y0 - 0.5, 3, [m_indigo, m_white, m_wood_d], gap=0.06,
               glyph_seed=40, amp=0.08)

# dış köşe (ön sağ) altıgen levha: duvar dikmesinden öne uzanan kol + iki zincir + altıgen tabla (yanlara bakar)
arm = P.MB()
arm.box((X1 + 0.05, Y0 - 0.65, 3.25), (0.12, 1.4, 0.12), 0)
arm.box((X1 + 0.05, Y0 - 0.12, 2.95), (0.1, 0.1, 0.7), 0, rot=(0.75, 0, 0))
arm.obj(root, "sign_arm", [m_wood_d])
SC = (X1 + 0.05, Y0 - 0.9, 2.45)
sg = P.MB()   # 0 tabla 1 çerçeve 2 yazı 3 metal
R6 = 0.62
hexp = [(SC[1] + R6 * math.cos(math.radians(60 * i)), SC[2] + R6 * math.sin(math.radians(60 * i))) for i in range(6)]
sg.prism_x(hexp, SC[0] - 0.05, SC[0] + 0.05, 0)
hexo = [(SC[1] + (R6 + 0.06) * math.cos(math.radians(60 * i)), SC[2] + (R6 + 0.06) * math.sin(math.radians(60 * i))) for i in range(6)]
for i in range(6):   # çerçeve kenarları
    (ya, za), (yb, zb) = hexo[i], hexo[(i + 1) % 6]
    sg.tube((SC[0], ya, za), (SC[0], yb, zb), 0.05, 1, segs=6)
for side in ('-X', '+X'):
    s = -1 if side == '-X' else 1
    P.glyphs(sg, (SC[0] + s * 0.05, SC[1], SC[2]), 0.42, 2, 2, 'Y', True, side, seed=61, depth=0.025)
for dy in (-0.35, 0.35):
    sg.tube((SC[0], SC[1] + dy, SC[2] + R6 * 0.86), (SC[0], SC[1] + dy * 0.9, 3.2), 0.015, 3, segs=4)
sign = P.pivot_obj(root, "hex_sign", sg, [m_board, m_wood_d, m_ink, m_metal], (SC[0], SC[1], 3.2))
P.swing(sign, ax=0.0, ay=0.05, az=0.03, phase=0.4)

K.bevel_all(0.015)
P.bake_loop(NAME)
P.clear_outputs(NAME)
K.finish(root, NAME)
P.check_glb(NAME)
P.closeup(NAME, (2.0, 0.0, 2.6), 13.0, 22, 8)
