"""Konoha eczane (16 x 10 x 7 m). Tarif (plan): beyaz sıva, adaçayı yeşili kepenk, geniş krem tente, cam ardında kavanoz
silueti, yanda gölgeli oturma.
Kaynak: refs/konoha_kat/shop_Yamanakas_flower_shop.PNG (Konoha dükkânı: düz sıva cephe, üstte yatay levha, geniş
vitrin pencereleri, önde saksı / tezgâh), refs/konoha/_sheet.jpg (hastane: beyaz sıva + mavi-yeşil çatı).
Eczanenin kendi dış görseli Narutopedia'da bulunamadı → tarif + bu ortak dil.
Orijin = kapı önü zemin ortası, giriş -Y.
"""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import asset_kit as K
import konoha_shop_parts as P
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import duz_cati

K.reset()
NAME = "konoha_pharmacy"
root = K.root(NAME)
m_wall = K.mat("M_plaster_white", (0.94, 0.93, 0.90))
m_wood = K.mat("M_wood", (0.52, 0.36, 0.23))
m_wood_d = K.mat("M_wood_dark", (0.30, 0.21, 0.14))
m_sage = K.mat("M_paint_sage", (0.56, 0.66, 0.52))
m_sage_d = K.mat("M_paint_sage_dark", (0.40, 0.50, 0.38))
m_dark = K.mat("M_interior_dark", (0.10, 0.10, 0.10))
m_tile = K.mat("M_roof_tile_blue", (0.30, 0.48, 0.66))
m_tile_r = K.mat("M_roof_tile_blue_dark", (0.22, 0.36, 0.52))
m_ridge = K.mat("M_roof_ridge_dark", (0.20, 0.24, 0.30))
m_soffit = K.mat("M_wood_soffit", (0.42, 0.30, 0.21))
m_canvas = K.mat("M_cloth_cream", (0.93, 0.88, 0.74))
m_canvas_s = K.mat("M_cloth_cream_stripe", (0.80, 0.70, 0.52))
m_board = K.mat("M_sign_board", (0.90, 0.86, 0.74))
m_ink = K.mat("M_ink", (0.16, 0.30, 0.20))
m_jar = K.mat("M_ceramic_jar", (0.78, 0.66, 0.46), rough=0.4)
m_jar2 = K.mat("M_glass_jar_green", (0.38, 0.58, 0.48), rough=0.2)
m_stone = K.mat("M_stone", (0.62, 0.60, 0.56))
m_slat = K.mat("M_bamboo", (0.74, 0.64, 0.40))
m_metal = K.mat("M_metal_dark", (0.22, 0.22, 0.24), rough=0.5, metal=0.6)

X0, X1, Y0, Y1 = -7.0, 7.0, 0.0, 9.0
H = 4.2
DX = 1.0
WIN = [(-6.0, -2.2), (2.2, 6.0)]
WZ = (0.9, 2.6)

P.body(root, "body", X0, X1, Y0, Y1, H, m_wall, m_dark,
       front=[(-DX, DX, 0, 2.4)] + [(a, b, WZ[0], WZ[1]) for a, b in WIN],
       left=[(2.0, 4.0, 1.0, 2.4)], right=[(2.5, 5.5, 1.0, 2.4)])
# beşik çatı (mavi kiremit), mahya X boyunca
duz_cati.kur(root, "roof", -8.00, 8.00, (Y0 + Y1) / 2 - 5.00, (Y0 + Y1) / 2 + 5.00, H, m_tile, m_tile_r, m_wall, tohum=14, esya=("klima", "kulube"), korkuluk=False)   # düz, yürünür çatı (sivri çatı yalnız önemli binada)

mb = P.MB()   # 0 ahşap 1 koyu ahşap 2 koyu 3 adaçayı 4 adaçayı koyu 5 kavanoz 6 yeşil cam 7 taş 8 levha 9 yazı 10 metal 11 sıva
# taş kaide + köşe dikmeleri + saçak altı kuşak
mb.box((0, Y1 + 0.05, 0.25), (X1 - X0 + 0.1, 0.1, 0.5), 7)
for xa, xb in ((X0 - 0.05, -DX - 0.12), (DX + 0.12, X1 + 0.05)):   # ön etek kapıda kesilir
    mb.box(((xa + xb) / 2, Y0 - 0.05, 0.25), (xb - xa, 0.1, 0.5), 7)
for x in (X0 - 0.05, X1 + 0.05):
    mb.box((x, (Y0 + Y1) / 2, 0.25), (0.1, Y1 - Y0 + 0.1, 0.5), 7)
for x in (X0, X1):
    for y in (Y0, Y1):
        mb.box((x, y, H / 2), (0.26, 0.26, H), 1)
mb.box((0, Y0 - 0.06, H - 0.1), (X1 - X0 + 0.2, 0.12, 0.2), 1)
# kapı: pervaz + koyu derinlik + iki kanatlı sürgülü kapı (açık, kenara itilmiş çıtalı kanat)
P.opening_frame(mb, 'X', Y0, -DX, DX, 0, 2.4, 1, 2, depth=0.85, sill=False)
mb.box((0, Y0 - 0.22, 0.06), (2 * DX + 0.4, 0.44, 0.12), 7)   # kapı eşik taşı
mb.box((DX - 0.25, Y0 + 0.12, 1.2), (0.5, 0.05, 2.38), 0)   # açık kanat (duvar içine kayıyor)
for z in (0.6, 1.2, 1.8):
    mb.box((DX - 0.25, Y0 + 0.09, z), (0.5, 0.03, 0.04), 1)
# vitrinler: pervaz, ince kayıt, arkada raf + kavanoz siluetleri, iki yanda açık adaçayı kepenk (çıtalı panjur)
for a, b in WIN:
    P.opening_frame(mb, 'X', Y0, a, b, WZ[0], WZ[1], 1, 2, depth=0.7)
    for k in range(1, 4):   # cam kayıtları (dikey)
        x = a + (b - a) * k / 4
        mb.box((x, Y0 + 0.03, (WZ[0] + WZ[1]) / 2), (0.05, 0.05, WZ[1] - WZ[0]), 1)
    mb.box(((a + b) / 2, Y0 + 0.03, 2.0), (b - a, 0.05, 0.05), 1)
    for zs in (1.05, 1.62):   # raflar
        mb.box(((a + b) / 2, Y0 + 0.45, zs), (b - a - 0.1, 0.5, 0.04), 0)   # raf duvar içinden koyu arka panele
        x = a + 0.25
        i = 0
        while x < b - 0.2:
            h = 0.22 + 0.12 * ((i * 7) % 3) / 2
            r = 0.09 + 0.03 * (i % 2)
            mi = 5 if i % 3 else 6
            mb.tube((x, Y0 + 0.4, zs + 0.02), (x, Y0 + 0.4, zs + 0.02 + h), r, mi, segs=10)
            mb.ball((x, Y0 + 0.4, zs + 0.02 + h), r, (1, 1, 0.4), mi, segs=10, rings=4)
            mb.tube((x, Y0 + 0.4, zs + 0.02 + h + 0.02), (x, Y0 + 0.4, zs + 0.02 + h + 0.07), r * 0.55, 1, segs=8)
            x += 0.32
            i += 1
    for side, ax in ((-1, a), (1, b)):   # açık kepenk kanadı: duvara katlanmış
        cx = ax + side * 0.55
        mb.box((cx, Y0 - 0.05, (WZ[0] + WZ[1]) / 2), (0.9, 0.06, WZ[1] - WZ[0] + 0.1), 3)
        for z in [WZ[0] + 0.12 + j * 0.13 for j in range(int((WZ[1] - WZ[0]) / 0.13))]:
            mb.box((cx, Y0 - 0.09, z), (0.8, 0.03, 0.05), 4, rot=(0.5, 0, 0))
        mb.box((cx, Y0 - 0.09, (WZ[0] + WZ[1]) / 2), (0.9, 0.04, 0.05), 4)
# yan pencereler
for x, (ya, yb) in ((X0, (2.0, 4.0)), (X1, (2.5, 5.5))):
    s = -1 if x < 0 else 1
    P.opening_frame(mb, 'Y', x, ya, yb, 1.0, 2.4, 1, 2, depth=-s * 0.3, face=s)
    P.lattice(mb, 'Y', x + s * 0.02, ya, yb, 1.0, 2.4, 1, n=6, bar=0.05, face=s, horiz=1)
# cephe levhası (tentenin üstünde, yeşil yazı)
P.sign(mb, (0, Y0 - 0.1, 3.55), 5.2, 0.8, 8, 1, 9, 4, face='-Y', seed=12)
# yanda gölgeli oturma: sol yan duvara bitişik bambu çıtalı çardak + bank + saksı
GX0, GX1 = X0 - 2.6, X0
for gx in (GX0 + 0.12, ):
    for gy in (0.8, 5.2):
        mb.box((gx, gy, 1.3), (0.16, 0.16, 2.6), 1)
for gy in (0.8, 5.2):
    mb.box(((GX0 + GX1) / 2, gy, 2.6), (GX1 - GX0, 0.16, 0.16), 1)
mb.box((GX0 + 0.12, 3.0, 2.6), (0.16, 4.6, 0.16), 1)
gy = 0.8
while gy < 5.25:
    mb.box(((GX0 + GX1) / 2, gy, 2.74), (GX1 - GX0 + 0.2, 0.07, 0.05), 12)
    gy += 0.15
P.bench(mb, 1.2, 4.8, X0 - 0.45, 0.5, 0.45, 0, 1, axis='Y')
P.bench(mb, 1.6, 4.4, X0 - 1.6, 0.8, 0.7, 0, 1, axis='Y')    # alçak masa
for gy in (0.4, 5.6):
    mb.tube((X0 - 0.5, gy, 0), (X0 - 0.5, gy, 0.5), 0.28, 5, segs=12, r2=0.34)
    mb.ball((X0 - 0.5, gy, 0.75), 0.36, (1, 1, 0.8), 6, segs=10, rings=6)
mb.obj(root, "details", [m_wood, m_wood_d, m_dark, m_sage, m_sage_d, m_jar, m_jar2, m_stone, m_board, m_ink, m_metal, m_wall, m_slat])
# çardak üstü çarpışma (üstüne çıkılabilir, kendi şekli: ince düz tabla)
K.box(root, "pergola_c", ((GX0 + GX1) / 2, 3.0, 2.72), (GX1 - GX0, 4.6, 0.2), m_slat).name = "pergola-colonly"

# geniş krem tente: tüm cephe boyunca, eğimli bez yüz, iki koyu demir destek kolu, ön saçağı sallanan bez dilimleri
AW = (X0 - 0.3, X1 + 0.3, Y0 - 2.3, Y0, 2.8, 3.2)
P.shed(root, "awning", AW[0], AW[1], AW[2], AW[3], AW[4], AW[5], [m_canvas, m_canvas_s, m_canvas_s], thick=0.06,
       nseg=1, ribs=False, fascia=0.12)
st = P.MB()
x = AW[0] + 0.5
i = 0
while x < AW[1] - 0.3:   # bez üstünde kabarık şerit çizgileri (dikiş / renk bandı)
    if i % 2 == 0:
        st.tube((x, AW[2] + 0.02, AW[4] + 0.03), (x, AW[3], AW[5] + 0.03), 0.03, 0, segs=4)
    x += 0.5; i += 1
for sx in (-6.6, -1.6, 1.6, 6.6):   # destek kolları (pencere / kapı aralarındaki duvara)
    st.tube((sx, Y0, 2.2), (sx, AW[2] + 0.2, AW[4] - 0.05), 0.03, 1, segs=6)
st.obj(root, "awning_detail", [m_canvas_s, m_metal])
P.noren_strips(root, "valance", AW[0] + 0.05, AW[1] - 0.05, AW[4] - 0.1, 0.32, AW[2] - 0.04, 20, [m_canvas, m_canvas_s, m_wood_d],
               gap=0.02, amp=0.07, rod=False)

K.bevel_all(0.012)
P.bake_loop(NAME)
P.clear_outputs(NAME)
K.finish(root, NAME)
P.check_glb(NAME)
P.closeup(NAME, (-1.5, 0.0, 2.2), 12.5, 25, 8)
