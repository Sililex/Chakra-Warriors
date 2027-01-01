"""Konoha dango dükkânı (sokak dükkânı; 02_KONOHA §3 "K1 çarşı: Ichiraku, dango ...").
Kaynak: refs/konoha_kat/shop_Dango_Shop.png birebir: iki katlı, cephe açık renk tahta pano kaplama (koyu derzli büyük
levhalar), en üstte yeşil oluklu saç beşik çatı + oluk, kat arasında cephe boyu yeşil oluklu saçak, üst katta yatay çubuğa
takılı üç büyük beyaz yuvarlak levha (mavi だ・ん・ご), solda açık dükkân bölümü (içeride tahta masa + banklar, açık zemin),
açıklığın üstünde beş indigo noren şeridi (beyaz daire içinde haç arma), sağda yeşil saçaklı çıtalı küçük pencere, iki
yağmur borusu, kaldırımda açık mavi menü tahtası. Eklenen (plan): önde kırmızı örtülü çay bankı + kırmızı nodate-gasa
şemsiye (taş ayaklıkta).
Not: konoha_teahouse aynı kaynaktan büyük köşe çay evi; bu dar (8 m) sokak cephesi sürümü.
Orijin = giriş önü zemin, giriş -Y. Hareket: noren şeritleri + bank örtüsünün sarkan uçları + şemsiye püskülü
(konoha_dango_shop_loop). Çarpışma: duvarlar, çatı, saçak, masa / bank, şemsiye direği.
"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _konoha_new_kit as KN
import duz_cati
import asset_kit as K
import big_kit as BK
import konoha_shop_parts as P
from mathutils import Vector

NAME = "konoha_dango_shop"
ctx = KN.Ctx(NAME, "green")
G, p, m = ctx.G, ctx.p, ctx.m
board = K.mat("M_wood_board_panel", (0.86, 0.72, 0.52))
board_d = K.mat("M_wood_board_joint", (0.62, 0.48, 0.32))
navy = K.mat("M_cloth_noren_indigo", (0.24, 0.30, 0.58))
disc_w = K.mat("M_sign_disc_white_paint", (0.90, 0.93, 0.95))
blue_ink = K.mat("M_ink_blue_paint", (0.20, 0.36, 0.62))
menu = K.mat("M_sign_menu_blue_paint", (0.62, 0.78, 0.86))
red = K.mat("M_cloth_mosen_red", (0.80, 0.14, 0.12))
red_p = K.mat("M_paper_wagasa_red", (0.82, 0.18, 0.14))
floor_m = K.mat("M_floor_green_mat", (0.55, 0.68, 0.48))
X0, X1, Y0, Y1 = -4.0, 4.0, 0.6, 6.6
Z0, F1, F2 = 0.15, 3.3, 2.9
ZM = Z0 + F1
ZT = ZM + F2
OX0, OX1 = -3.6, 0.5           # açık dükkân bölümü
G.box(p["stone_dk"], (0, (Y0 + Y1) / 2, Z0 / 2), (X1 - X0 + 0.2, Y1 - Y0 + 0.2, Z0), col=True)


def panels(face_y, x0, x1, z0, z1, seed, out=-1):
    """Tahta pano kaplama: düzensiz büyük levhalar + koyu derzler (kaynaktaki çizgili pano dokusu)."""
    r = random.Random(seed)
    G.box(board, ((x0 + x1) / 2, face_y + out * 0.02, (z0 + z1) / 2), (x1 - x0, 0.04, z1 - z0))
    rows = max(1, int(round((z1 - z0) / 0.75)))
    for j in range(rows + 1):
        z = z0 + (z1 - z0) * j / rows
        G.box(board_d, ((x0 + x1) / 2, face_y + out * 0.045, z), (x1 - x0, 0.015, 0.035))
        if j < rows:
            x = x0 + r.uniform(0.3, 1.2)
            while x < x1 - 0.3:
                G.box(board_d, (x, face_y + out * 0.045, z + (z1 - z0) / rows / 2), (0.035, 0.015, (z1 - z0) / rows))
                x += r.uniform(0.8, 1.9)


# gövde: yan + arka duvarlar sıva, ön cephe pano; içeride koyu kütle (dükkân bölümü hariç)
KN.wall_box(G, p["plaster"], X0, X1, Y1 - 0.22, Y1, Z0, ZT)
KN.wall_box(G, board, X0, X0 + 0.22, Y0, Y1, Z0, ZT)
KN.wall_box(G, board, X1 - 0.22, X1, Y0, Y1, Z0, ZT)
KN.wall_box(G, board, OX1, X1, Y0, Y0 + 0.22, Z0, ZM)
KN.wall_box(G, board, X0, X1, Y0, Y0 + 0.22, ZM, ZT)
G.box(m["dark"], (2.2, (Y0 + Y1) / 2 + 0.3, (Z0 + ZT) / 2), (3.3, Y1 - Y0 - 1.0, ZT - Z0 - 0.1), col=True)
G.box(p["wood_dk"], (-1.6, (Y0 + Y1) / 2, ZM + 0.05), (4.4, Y1 - Y0 - 0.4, 0.2), col=True)      # dükkân tavanı
# dükkân içi: açık yeşil hasır zemin, arka duvar açık, iki masa + dört bank
G.box(floor_m, ((OX0 + OX1) / 2, 2.8, Z0 + 0.01), (OX1 - OX0, 4.2, 0.02))
G.box(p["plaster_w"], ((OX0 + OX1) / 2, 4.85, (Z0 + ZM) / 2), (OX1 - OX0, 0.12, ZM - Z0), col=True)
G.box(p["plaster_w"], (OX1 + 0.06, 2.8, (Z0 + ZM) / 2), (0.12, 4.2, ZM - Z0), col=True)
for tx in (-2.6, -0.5):
    G.box(p["wood"], (tx, 2.6, Z0 + 0.72), (1.5, 0.7, 0.06), col=True)
    for ex in (-0.65, 0.65):
        G.box(p["wood_dk"], (tx + ex, 2.6, Z0 + 0.36), (0.07, 0.6, 0.7))
    for by in (1.95, 3.25):
        G.box(p["wood"], (tx, by, Z0 + 0.42), (1.4, 0.3, 0.05), col=True)
        for ex in (-0.6, 0.6):
            G.box(p["wood_dk"], (tx + ex, by, Z0 + 0.2), (0.06, 0.25, 0.4))
# açıklık çerçevesi + noren (5 indigo şerit, beyaz daire arma)
for x in (OX0 - 0.06, OX1 + 0.06):
    G.box(p["wood_lt"], (x, Y0 + 0.05, (Z0 + ZM) / 2), (0.2, 0.25, ZM - Z0), col=True)
G.box(p["wood_lt"], ((OX0 + OX1) / 2, Y0 + 0.05, ZM - 0.25), (OX1 - OX0 + 0.3, 0.25, 0.3))
KN.noren(ctx.root, "noren", OX0 + 0.15, OX1 - 0.15, ZM - 0.42, 0.75, Y0 - 0.06, 5, navy, m["crest_white"], p["wood_dk"], mark='disc')
# sağ cephe pano + yeşil saçaklı çıtalı pencere
panels(Y0, OX1 + 0.17, X1, Z0, ZM - 0.2, 3)
wx, wz = 2.3, Z0 + 1.75
G.box(p["glass"], (wx, Y0 - 0.02, wz), (2.2, 0.04, 0.9), col=True)
for k in range(12):
    G.box(p["wood_dk"], (wx - 1.05 + k * 0.19, Y0 - 0.07, wz), (0.04, 0.05, 0.9))
for dz in (-0.48, 0.48):
    G.box(p["wood_dk"], (wx, Y0 - 0.07, wz + dz), (2.35, 0.08, 0.07))
for dx in (-1.15, 1.15):
    G.box(p["wood_dk"], (wx + dx, Y0 - 0.07, wz), (0.07, 0.08, 1.0))
G.roof(ctx.tile, ctx.rib, wx, Y0 - 0.35, wz + 0.62, 2.4, 0.7, 0.28, ov=0.1, kind='shed', shed_dir='-Y', rib=0.16, rib_w=0.06, rib_h=0.035)
# kat arası yeşil oluklu saçak (cephe boyu)
G.roof(ctx.tile, ctx.rib, 0, Y0 - 0.55, ZM + 0.05, X1 - X0, 1.1, 0.42, ov=0.15, kind='shed', shed_dir='-Y', rib=0.17, rib_w=0.07, rib_h=0.045)
G.box(p["plaster_w"], (0, Y0 - 1.25, ZM - 0.02), (X1 - X0 + 0.3, 0.08, 0.1))
G.box(p["wood_dk"], (0, Y0 - 0.06, ZM + 0.55), (X1 - X0 + 0.2, 0.14, 0.14))
G.box(p["wood_dk"], (0, Y0 - 0.06, ZM + 0.75), (X1 - X0 + 0.2, 0.12, 0.12))
# üst kat pano + üç yuvarlak levha (だ ん ご) yatay çubukta
panels(Y0, X0 + 0.1, X1 - 0.1, ZM + 0.85, ZT - 0.05, 7)
G.box(p["metal"], (-0.6, Y0 - 0.12, ZM + 1.6), (6.4, 0.06, 0.08))
for xx in (-3.3, 2.1):
    G.box(p["metal"], (xx, Y0 - 0.08, ZM + 1.95), (0.07, 0.05, 1.3))
for k, (ch, xx) in enumerate((("だ", -2.6), ("ん", -1.1), ("ご", 0.4))):
    G.cyl(p["wood_dk"], (xx, Y0 - 0.18, ZM + 1.75), 0.74, 0.06, segs=24, axis='Y')
    G.cyl(disc_w, (xx, Y0 - 0.23, ZM + 1.75), 0.7, 0.06, segs=24, axis='Y')
    KN.text(ctx.root, "dango%d" % k, ch, (xx, Y0 - 0.265, ZM + 1.75), 0.78, blue_ink, face='-Y', depth=0.03)
# çatı: yeşil oluklu beşik (mahya X) + ön oluk + iki yağmur borusu
duz_cati.kur(ctx.root, "roof", X0 - 0.7, X1 + 0.7, Y0 - 0.7, Y1 + 0.7, ZT, ctx.tile, ctx.rib, p["plaster"], s=0.85, tohum=24, esya=("klima", "ip"), ara=.2)
G.box(p["plaster_w"], (0, Y0 - 0.62, ZT - 0.18), (X1 - X0 + 1.3, 0.1, 0.16))
G.cyl(p["metal_lt"], (0, Y0 - 0.7, ZT - 0.1), 0.09, X1 - X0 + 1.2, segs=8, axis='X')
for px in (X0 - 0.35, OX1 + 0.25):
    G.tube(p["metal_lt"], [(px, Y0 - 0.7, ZT - 0.12), (px, Y0 - 0.15, ZT - 0.5), (px, Y0 - 0.15, 0.25), (px, Y0 - 0.4, 0.1)], 0.06, segs=6)
# kaldırımda menü tahtası (A ayaklı)
G.box(p["wood_dk"], (X0 - 0.3, Y0 - 1.1, 0.62), (0.62, 0.05, 1.2), rot=(0.12, 0, 0), col=True)
G.box(menu, (X0 - 0.3, Y0 - 1.16, 0.66), (0.54, 0.02, 1.08), rot=(0.12, 0, 0))
KN.text(ctx.root, "menu", "団子", (X0 - 0.3, Y0 - 1.2, 0.95), 0.14, m["ink"], face='-Y', depth=0.01, vertical=True)
for k in range(4):
    G.box(m["ink"], (X0 - 0.3, Y0 - 1.19, 0.65 - k * 0.11), (0.36, 0.01, 0.02), rot=(0.12, 0, 0))
G.box(p["wood_dk"], (X0 - 0.3, Y0 - 0.85, 0.6), (0.6, 0.05, 1.15), rot=(-0.15, 0, 0))
# önde kırmızı örtülü çay bankı + kırmızı şemsiye
BX, BY = 1.9, Y0 - 1.5
G.box(p["wood"], (BX, BY, 0.43), (1.8, 0.6, 0.07), col=True)
for ex in (-0.8, 0.8):
    for ey in (-0.24, 0.24):
        G.box(p["wood_dk"], (BX + ex, BY + ey, 0.2), (0.07, 0.07, 0.4))
    G.box(p["wood_dk"], (BX + ex, BY, 0.12), (0.06, 0.5, 0.05))
G.box(red, (BX, BY, 0.475), (1.84, 0.64, 0.02))
for s in (-1, 1):            # sarkan örtü uçları (salınır)
    pv = BK.pivot(ctx.root, "mosen%d" % (s + 1), (BX, BY + s * 0.32, 0.47))
    gp = BK.Geo(pv)
    gp.box(red, (0, s * 0.012, -0.11), (1.84, 0.02, 0.22))
    gp.flush()
    P.swing(pv, ax=0.04 * s, phase=1.3 * (s + 1))
G.box(p["wood_lt"], (BX - 0.45, BY, 0.5), (0.35, 0.25, 0.03))                    # tepsi
for k in range(3):
    G.cyl(p["wood_lt"], (BX - 0.55 + k * 0.07, BY + 0.02, 0.56), 0.004, 0.18, segs=4, axis='X')
    for j, col in enumerate(((0.95, 0.70, 0.75), (0.97, 0.96, 0.92), (0.55, 0.72, 0.45))):
        G.sphere(K.mat("M_dango_%d" % j, col), (BX - 0.6 + k * 0.0 + j * 0.045, BY - 0.06 + k * 0.07, 0.56), 0.022, segs=8, rings=5)
G.cyl(K.mat("M_cup_tea", (0.85, 0.82, 0.74)), (BX - 0.2, BY + 0.05, 0.54), 0.04, 0.07, segs=10)
UX, UY = BX + 1.25, BY + 0.2
G.cyl(p["stone"], (UX, UY, 0.15), 0.22, 0.3, segs=10, col=True)
G.cyl(p["wood_lt"], (UX, UY, 1.25), 0.025, 2.4, segs=6, col=True)
ribs = 24
G.cyl(red_p, (UX, UY, 2.25), 1.35, 0.32, segs=ribs, r2=0.06, cap=False)
G.cyl(red_p, (UX, UY, 2.249), 1.34, 0.32, segs=ribs, r2=0.05, cap=False)
for k in range(ribs):
    a = 2 * math.pi * k / ribs
    G.seg_box(p["wood_lt"], (UX + math.cos(a) * 0.05, UY + math.sin(a) * 0.05, 2.4), (UX + math.cos(a) * 1.33, UY + math.sin(a) * 1.33, 2.09), 0.012, 0.012)
G.cyl(K.mat("M_paper_wagasa_white_band", (0.95, 0.93, 0.88)), (UX, UY, 2.2), 0.62, 0.02, segs=ribs, r2=0.55, cap=False)
G.cyl(p["wood_dk"], (UX, UY, 2.45), 0.08, 0.1, segs=8)
pv = BK.pivot(ctx.root, "tassel", (UX + 1.33, UY, 2.08))
gp = BK.Geo(pv)
gp.tube(red, [(0, 0, 0), (0, 0, -0.18)], 0.006, segs=4)
gp.cyl(red, (0, 0, -0.24), 0.02, 0.1, segs=6, r2=0.035)
gp.flush()
P.swing(pv, ax=0.18, ay=0.12, phase=0.4)
KN.door(G, p, (-2.0, Y1, Z0), '+Y', 0.9, 2.1, kind="wood")
for y in (2.5, 5.0):
    KN.win(G, p, (X1, y, ZM + 1.4), '+X', 1.0, 1.0, grid=(2, 2))
KN.finish(ctx, anim=True, closeups=[((-0.5, 0.0, 3.2), 9.0, 0, 4), ((2.5, -1.0, 1.0), 4.5, 30, 12)])
