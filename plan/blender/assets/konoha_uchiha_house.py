"""Uchiha semti geleneksel evleri (02_KONOHA §4.4). a = tek katlı kırma çatı, b = iki katlı beşik çatı.
Kaynak: refs/konoha/Uchiha_Clan_massacre.png (semt sokağı: duvarlarda büyük yelpaze arması, koyu kiremit saçaklar,
ahşap kafes pencereler, sokak boyunca kapı önü saçakları), refs/konoha/Naka_Shrine.png (koyu gri kiremit, beyaz sıva +
koyu ahşap çatkı), Narutopedia "Uchiha Clan" semt sahneleri (beyaz sıvalı, koyu kiremitli geleneksel ev, arma duvarda).
Yapı: taş kaide üstünde yükseltilmiş taban, beyaz sıva duvar + koyu ahşap dikme / kuşak çatkısı, alt kısımda koyu
yakisugi tahta etek, önde engawa (ahşap veranda, saçak dikmeleri), shōji sürme kapılar, kafesli pencereler, koyu gri
kiremit çatı; yan duvarda kabartma Uchiha yelpazesi. b: kapıda armalı noren (salınır) + kancalı kâğıt fener (salınır).
Orijin = giriş basamağı önü zemin, giriş -Y. Kullanım: blender -b --python konoha_uchiha_house.py -- a|b
"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _konoha_new_kit as KN
import asset_kit as K
import konoha_shop_parts as P
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
V = argv[0] if argv else "a"
NAME = "konoha_uchiha_house_" + V
ctx = KN.Ctx(NAME, "dark")
G, p, m = ctx.G, ctx.p, ctx.m
sugi = K.mat("M_wood_charred", (0.22, 0.19, 0.17))
navy = K.mat("M_cloth_noren_navy", (0.17, 0.20, 0.30))
up = Vector((0, 0, 1))
pw = p["plaster_w"]

ZP = 0.6
if V == "a":
    X0, X1, Y0, Y1 = -4.5, 4.5, 1.2, 8.2
    floors = [(ZP, ZP + 2.9)]
else:
    X0, X1, Y0, Y1 = -5.0, 5.0, 1.2, 9.2
    floors = [(ZP, ZP + 2.9), (ZP + 3.1, ZP + 5.8)]
ZT = floors[-1][1]

# taş kaide (yükseltilmiş taban)
G.box(p["stone_dk"], ((X0 + X1) / 2, (Y0 + Y1) / 2, ZP / 2), (X1 - X0 + 0.3, Y1 - Y0 + 0.3, ZP), col=True)
G.box(p["stone"], ((X0 + X1) / 2, (Y0 + Y1) / 2, ZP - 0.03), (X1 - X0 + 0.4, Y1 - Y0 + 0.4, 0.06))
for fi, (za, zb) in enumerate(floors):
    KN.body(G, p, X0, X1, Y0, Y1, za, zb, m=pw)
    # koyu tahta etek (yalnız zemin kat)
    if fi == 0:
        for (a_, b_, fixed, ax, s) in ((X0, X1, Y0, 'X', -1), (X0, X1, Y1, 'X', 1), (Y0, Y1, X0, 'Y', -1), (Y0, Y1, X1, 'Y', 1)):
            u = a_ + 0.12
            while u < b_ - 0.06:
                if ax == 'X':
                    G.box(sugi, (u, fixed + s * 0.03, za + 0.5), (0.2, 0.05, 1.0))
                else:
                    G.box(sugi, (fixed + s * 0.03, u, za + 0.5), (0.05, 0.2, 1.0))
                u += 0.21
    # çatkı: köşe + ara dikmeler, kuşaklar (nageshi)
    for (a_, b_, fixed, ax, s) in ((X0, X1, Y0, 'X', -1), (X0, X1, Y1, 'X', 1), (Y0, Y1, X0, 'Y', -1), (Y0, Y1, X1, 'Y', 1)):
        n = max(2, int((b_ - a_) / 1.8))
        for i in range(n + 1):
            u = a_ + (b_ - a_) * i / n
            if ax == 'X':
                G.box(p["wood_dk"], (u, fixed + s * 0.05, (za + zb) / 2), (0.16, 0.08, zb - za))
            else:
                G.box(p["wood_dk"], (fixed + s * 0.05, u, (za + zb) / 2), (0.08, 0.16, zb - za))
        for z in (za + 1.0, zb - 0.55, zb - 0.08):
            if ax == 'X':
                G.box(p["wood_dk"], ((a_ + b_) / 2, fixed + s * 0.06, z), (b_ - a_ + 0.1, 0.08, 0.12))
            else:
                G.box(p["wood_dk"], (fixed + s * 0.06, (a_ + b_) / 2, z), (0.08, b_ - a_ + 0.1, 0.12))
G.box(m["dark"], ((X0 + X1) / 2, (Y0 + Y1) / 2, (ZP + ZT) / 2), (X1 - X0 - 0.6, Y1 - Y0 - 0.6, ZT - ZP - 0.05))


def lattice_win(c, face, w, h):
    """Kafesli (kōshi) pencere: koyu çerçeve + sık dikey çıtalar + arkada kâğıt."""
    xa, n = KN.FACES[face]
    c = Vector(c)
    G.obox(p["paper"], c - n * 0.0, xa, up, (w, h, 0.06), col=True)
    k = int(w / 0.09)
    for i in range(k + 1):
        G.obox(p["wood_dk"], c + xa * (-w / 2 + w * i / k) + n * 0.06, xa, up, (0.035, h, 0.05))
    for dz in (-h / 2, h / 2):
        G.obox(p["wood_dk"], c + up * dz + n * 0.06, xa, up, (w + 0.16, 0.08, 0.1))
    for dx in (-w / 2, w / 2):
        G.obox(p["wood_dk"], c + xa * dx + n * 0.06, xa, up, (0.08, h + 0.08, 0.1))


# ---------------------------------------------------------------- engawa (veranda) + ön cephe
EY0 = Y0 - 1.1
G.box(p["wood"], ((X0 + X1) / 2, (EY0 + Y0) / 2, ZP - 0.06), (X1 - X0, Y0 - EY0, 0.12), col=True)
k = int((X1 - X0) / 0.14)
for i in range(k):
    G.box(p["wood_lt"] if i % 2 else p["wood"], (X0 + 0.07 + i * (X1 - X0) / k, (EY0 + Y0) / 2, ZP + 0.005), (0.12, Y0 - EY0 - 0.02, 0.01))
for x in (X0 + 0.15, (X0 + X1) / 2 - 1.6, (X0 + X1) / 2 + 1.6, X1 - 0.15):
    G.box(p["wood_dk"], (x, EY0 + 0.12, (ZP + floors[0][1]) / 2), (0.16, 0.16, floors[0][1] - ZP + 0.1), col=True)
    G.box(p["stone"], (x, EY0 + 0.12, ZP / 2), (0.32, 0.32, ZP), col=True)
G.box(p["wood_dk"], ((X0 + X1) / 2, EY0 + 0.12, floors[0][1] + 0.02), (X1 - X0 + 0.1, 0.16, 0.2))
# basamak taşı (kutsuzuki ishi) + ramp
G.box(p["stone"], (0.0, EY0 - 0.35, 0.15), (1.6, 0.7, 0.3), col=True)
KN.colonly_box(G.root, "stepRamp", (0.0, EY0 - 0.35, 0.25), (1, 0, 0), (1.6, 0.8, 0.5))
# ön cephe: ortada giriş (shōji / ahşap sürme), yanlarda shōji çiftleri
KN.door(G, p, (0.0, Y0, ZP), '-Y', 1.7, 2.2, kind="slide", step=False)
for x in ((X0 + 0.5 * (-0.0) + (X0 + X1) / 2) / 2 - 0.7, ((X0 + X1) / 2 + X1) / 2 + 0.7):
    KN.door(G, p, (x, Y0, ZP), '-Y', 1.9, 2.0, kind="slide", step=False)
# yan / arka pencereler
for y in (Y0 + 2.0, Y1 - 2.0):
    lattice_win((X1, y, ZP + 1.75), '+X', 1.2, 0.9)
for x in (X0 + 2.0, X1 - 2.0):
    lattice_win((x, Y1, ZP + 1.75), '+Y', 1.4, 0.9)
lattice_win((X0, Y1 - 1.6, ZP + 1.75), '-X', 1.0, 0.9)
# yan duvarda büyük yelpaze arması (sokağa bakan -X yüzü)
KN.fan_crest(G, m, Vector((X0 - 0.07, (Y0 + Y1) / 2 - 0.6, ZP + (2.1 if V == "a" else 3.4))), (0, 1, 0), (-1, 0, 0), 0.62 if V == "a" else 0.85, depth=0.04)

if V == "a":
    # kırma çatı (koyu kiremit), saçak engawa'yı örter
    G.roof(ctx.tile, ctx.rib, (X0 + X1) / 2, (EY0 + 0.12 + Y1) / 2, ZT, X1 - X0, Y1 - EY0 - 0.12, 2.0, ov=0.8, kind='hip', rib=0.34, rib_w=0.1, rib_h=0.07)
    # engawa üstündeki boşluk: saçak altı kapama (ön)
    G.box(p["wood_dk"], ((X0 + X1) / 2, (EY0 + Y0) / 2, ZT - 0.05), (X1 - X0, Y0 - EY0 + 0.2, 0.1))
    # ön kapı yanı küçük taş fener (tōrō) — sabit, ışıklı ağız
    tx, ty = X1 + 0.9, EY0 - 0.6
    G.box(p["stone"], (tx, ty, 0.1), (0.6, 0.6, 0.2), col=True)
    G.cyl(p["stone"], (tx, ty, 0.6), 0.1, 0.8, segs=8, col=True)
    G.box(p["stone"], (tx, ty, 1.08), (0.5, 0.5, 0.16))
    G.box(p["lantern_w"], (tx, ty, 1.32), (0.32, 0.32, 0.32))
    for sx in (-1, 1):
        for sy in (-1, 1):
            G.box(p["stone"], (tx + sx * 0.15, ty + sy * 0.15, 1.32), (0.07, 0.07, 0.34))
    G.cyl(p["stone_dk"], (tx, ty, 1.62), 0.42, 0.28, segs=6, r2=0.05)
else:
    # 1. kat ile 2. kat arası saçak (engawa üstü ön saçak, kiremit) + beşik çatı
    za1 = floors[0][1]
    G.roof(ctx.tile, ctx.rib, (X0 + X1) / 2, (EY0 + Y0) / 2 - 0.1, za1 + 0.15, X1 - X0 + 0.4, Y0 - EY0 + 0.3, 0.55, ov=0.3, kind='shed', shed_dir='-Y', rib=0.3, rib_w=0.1, rib_h=0.06)
    G.box(pw, ((X0 + X1) / 2, (Y0 + Y1) / 2, za1 + 0.1), (X1 - X0, Y1 - Y0, 0.2), col=True)
    G.roof(ctx.tile, ctx.rib, (X0 + X1) / 2, (Y0 + Y1) / 2, ZT, X1 - X0, Y1 - Y0, 2.4, ov=0.75, kind='gable', rib=0.34, rib_w=0.1, rib_h=0.07)
    # beşik alınlıkları (beyaz sıva + koyu çatkı)
    for xe, s in ((X0, -1), (X1, 1)):
        hy = (Y1 - Y0) / 2; yc = (Y0 + Y1) / 2
        G.xprism(pw, [(Y0, ZT), (Y1, ZT), (yc, ZT + 2.4 * (hy) / (hy + 0.75) - 0.05)], xe - 0.12 * s - 0.12, xe - 0.12 * s + 0.12, col=True)
        G.box(p["wood_dk"], (xe + s * 0.03, yc, ZT + 0.8), (0.08, 0.16, 1.6))
    # üst kat pencereleri
    for x in (X0 + 2.2, (X0 + X1) / 2, X1 - 2.2):
        lattice_win((x, Y0, floors[1][0] + 1.4), '-Y', 1.4, 1.0)
    for x in (X0 + 2.5, X1 - 2.5):
        lattice_win((x, Y1, floors[1][0] + 1.4), '+Y', 1.2, 0.9)
    lattice_win((X1, (Y0 + Y1) / 2, floors[1][0] + 1.4), '+X', 1.2, 0.9)
    # ahşap balkon korkuluğu (üst kat ön, saçak üstünde dar çıkma)
    G.box(p["wood"], ((X0 + X1) / 2, Y0 - 0.35, floors[1][0] + 0.55), (4.2, 0.7, 0.1), col=True)
    for x in ((X0 + X1) / 2 - 2.05, (X0 + X1) / 2 + 2.05):
        G.box(p["wood_dk"], (x, Y0 - 0.6, floors[1][0] + 0.2), (0.1, 0.1, 0.8))
    KN.rail(G, p["wood_dk"], ((X0 + X1) / 2 - 2.05, Y0 - 0.65, floors[1][0] + 0.6), ((X0 + X1) / 2 + 2.05, Y0 - 0.65, floors[1][0] + 0.6), h=0.85, step=0.5)
    # armalı noren (kapı önünde, salınır) + kancalı fener
    KN.noren(ctx.root, "noren", -0.85, 0.85, ZP + 2.25, 0.85, Y0 - 0.22, 3, navy, m["crest_white"], p["wood_dk"], mark=None)
    hook = KN.lantern_hook(G, p, (1.35, EY0 + 0.12, ZP + 2.55), (0, -1, 0), arm=0.35)
    KN.hang_lantern(ctx.root, "lantern", hook, p, r=0.2, h=0.48, red=False, seed=9)
    # kalkan alnında ikinci arma (+X gable)
    KN.fan_crest(G, m, Vector((X1 + 0.02, (Y0 + Y1) / 2, ZT + 0.85)), (0, -1, 0), (1, 0, 0), 0.5, depth=0.04)

KN.finish(ctx, anim=(V == "b"), closeups=[((0.0, 0.0, 2.0), 11.0, -30, 10)])
