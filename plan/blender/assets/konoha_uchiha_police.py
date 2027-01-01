"""Konoha askerî polis karakolu (Uchiha semti). KAYNAK: refs/konoha/Konoha_Military_Police_Force.png.
Kaynaktaki düzen birebir: önde geniş beton basamaklar, 4 yuvarlak ten rengi sütun, cephe boyunca bordo (kiremit-kırmızı
metal) eğik saçak; zemin katta alt bant mor-mavi dikey tahta kaplama, iki cam çift kanat kapı, ortada küçük saçaklı
pencere; üstte ikinci bordo saçak bandı, onun üstünde yarım daire (beşik tonoz) kütle + iki yuvarlak kabarık cam
pencere; ortada öne çıkan dikey kule: 3x5 kafes pencere, üstünde yazı (警務部隊) + dört kollu shuriken levha içinde
Uchiha yelpazesi (genel arma); arkada korkuluklu düz çatı terası.
Orijin = basamak önü ortası zemin, giriş -Y.
"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _konoha_new_kit as KN
import asset_kit as K
from mathutils import Vector

NAME = "konoha_uchiha_police"
ctx = KN.Ctx(NAME, "red")
G, p, m = ctx.G, ctx.p, ctx.m
tan = K.mat("M_plaster_tan", (0.86, 0.71, 0.54))
tan_lt = K.mat("M_plaster_tan_light", (0.93, 0.84, 0.64))
tan_dk = K.mat("M_plaster_tan_band", (0.74, 0.58, 0.43))
board = K.mat("M_wood_board_lilac", (0.56, 0.56, 0.80))
board_dk = K.mat("M_wood_board_lilac_dark", (0.44, 0.44, 0.66))
mar = K.mat("M_roof_metal_maroon", (0.58, 0.32, 0.31), rough=0.6, metal=0.15)
mar_r = K.mat("M_roof_metal_maroon_rib", (0.45, 0.24, 0.24), rough=0.6, metal=0.15)
frame_b = K.mat("M_frame_blue", (0.24, 0.42, 0.68), rough=0.5)
glass = K.mat("M_glass_police", (0.42, 0.62, 0.70), rough=0.15)
bubble = K.mat("M_glass_bubble", (0.40, 0.50, 0.56), rough=0.1)
teal = K.mat("M_crest_teal_paint", (0.18, 0.40, 0.42))
up = Vector((0, 0, 1))

XW = 7.5
ZP = 0.54                    # basamak üstü / zemin kat taban
YF, YB = 2.0, 14.0           # zemin kat ön / arka duvar
Z1 = 4.2                     # zemin kat üstü

# ---------------------------------------------------------------- basamaklar + platform
G.box(m["step"], (0, (YF + 0.3) / 2, ZP / 2), (19.0, YF + 0.3, ZP), col=True)
for i in (1, 2):
    G.box(m["step"], (0, -0.2 - (i - 1) * 0.4, ZP * (3 - i) / 6), (19.0, 0.4, ZP * (3 - i) / 3), col=True)
KN.colonly_box(G.root, "stepsRamp", (0, -0.4, ZP / 2 - 0.12), (1, 0, 0), (19.0, 0.8, ZP - 0.24))
G.box(p["stone_dk"], (0, (YF + YB) / 2 + 0.3, ZP / 2), (2 * XW + 0.3, YB - YF + 0.6, ZP), col=True)

# ---------------------------------------------------------------- zemin kat gövdesi
KN.body(G, p, -XW, XW, YF, YB, ZP, Z1, m=tan)
G.box(m["dark"], (0, (YF + YB) / 2, (ZP + Z1) / 2), (2 * XW - 0.6, YB - YF - 0.6, Z1 - ZP - 0.05))
# mor-mavi dikey tahta kaplama (ön + yanlar, 0,54..1,7)
x = -XW + 0.1
while x < XW - 0.05:
    G.box(board if int((x + 10) / 0.16) % 2 else board_dk, (x, YF - 0.04, ZP + 0.58), (0.15, 0.06, 1.16))
    x += 0.16
for sx in (-1, 1):
    y = YF + 0.1
    while y < YB - 0.05:
        G.box(board if int(y / 0.16) % 2 else board_dk, (sx * (XW + 0.04), y, ZP + 0.58), (0.06, 0.15, 1.16))
        y += 0.16
G.box(tan_dk, (0, YF - 0.08, ZP + 1.2), (2 * XW, 0.08, 0.08))
# cam çift kapılar (mavi çerçeve)
for (dx, w) in ((-4.3, 2.3), (3.9, 1.7)):
    c = Vector((dx, YF, ZP))
    G.obox(glass, c + up * 1.35 + Vector((0, -0.04, 0)), Vector((1, 0, 0)), up, (w, 2.7, 0.08), col=True)
    for u in (-w / 2, 0, w / 2):
        G.obox(frame_b, c + Vector((u, -0.1, 1.38)), Vector((1, 0, 0)), up, (0.09, 2.76, 0.1))
    for z in (0.06, 2.72, 1.2):
        G.obox(frame_b, c + Vector((0, -0.1, z)), Vector((1, 0, 0)), up, (w + 0.09, 0.08, 0.1))
    G.box(p["metal_lt"], (dx - 0.12, YF - 0.17, ZP + 1.1), (0.04, 0.05, 0.5))
    G.box(p["metal_lt"], (dx + 0.12, YF - 0.17, ZP + 1.1), (0.04, 0.05, 0.5))
# orta pencere + küçük saçak
KN.win(G, p, (0.0, YF, ZP + 2.1), '-Y', 2.6, 1.15, grid=(4, 1), frame=frame_b, glass=glass, sill=False)
KN.shed_hood(G, Vector((0.0, YF, ZP + 2.95)), Vector((1, 0, 0)), Vector((0, -1, 0)), 3.0, 0.7, 0.3, (mar, mar_r), ribs=0.16)
KN.win(G, p, (-1.95, YF, ZP + 2.0), '-Y', 0.55, 1.4, grid=(1, 2), frame=frame_b, glass=glass, sill=False)
# yan pencereler + arka kapı
for y in (5.0, 8.5, 12.0):
    for sx, f in ((-1, '-X'), (1, '+X')):
        KN.win(G, p, (sx * XW, y, ZP + 2.2), f, 1.4, 1.1, grid=(3, 1), frame=frame_b, glass=glass)
KN.door(G, p, (3.0, YB, ZP), '+Y', 1.0, 2.2, kind="wood", frame=frame_b)
# sütunlar
for x in (-6.6, -2.6, 2.9, 6.8):
    G.cyl(tan_lt, (x, 0.75, (ZP + 4.0) / 2), 0.34, 4.0 - ZP, segs=16, col=True)
    G.cyl(tan_dk, (x, 0.75, ZP + 0.08), 0.42, 0.16, segs=16)
    G.cyl(tan_dk, (x, 0.75, 3.96), 0.42, 0.12, segs=16)


def shed(x0, x1, y_in, z_in, y_out, z_out, mats, ribs=0.22, thick=0.14):
    """Ön cephe boyunca eğik metal saçak: levha (katı) + dikiş çıtaları + alın."""
    tile, rib = mats
    G.xprism(tile, [(y_out, z_out - thick), (y_out, z_out), (y_in, z_in), (y_in, z_in - thick)], x0, x1, col=True)
    n = int((x1 - x0) / ribs)
    for i in range(n + 1):
        x = x0 + 0.05 + (x1 - x0 - 0.1) * i / n
        G._rib(rib, Vector((x, y_in, z_in + 0.01)), Vector((x, y_out, z_out + 0.01)), 0.05, 0.04)
    G.box(rib, ((x0 + x1) / 2, y_out - 0.02, z_out - thick / 2 - 0.04), (x1 - x0, 0.08, thick + 0.1))
    # yan üçgen kapaklar
    for x in (x0, x1):
        G.xprism(tile, [(y_out, z_out - thick), (y_in, z_in - thick), (y_in, z_out - thick - 0.02)], x - 0.02, x + 0.02)


# alt saçak (sütunların üstü)
shed(-8.3, 8.6, YF, 4.75, -0.35, 4.0, (mar, mar_r))
G.box(tan_dk, (0, 0.75, 3.98), (2 * XW + 0.4, 0.5, 0.2))     # sütun başlık kirişi
# ---------------------------------------------------------------- üst gövde: kat bandı + ikinci saçak
YU = 1.6
G.box(tan, (0, (YU + YB) / 2, Z1 + 0.7), (2 * XW, YB - YU, 1.4), col=True)
shed(-7.6, 7.6, YU, 5.85, 0.6, 5.35, (mar, mar_r))
ZA = 5.6
# yarım daire tonoz kütle (XZ profil, Y boyunca)
AW, AH = 6.1, 4.6
arc = [(AW * math.cos(math.pi * i / 24), ZA + AH * math.sin(math.pi * i / 24)) for i in range(25)]
G.yprism(tan, arc, YU + 0.3, 9.8, col=True)
G.yprism(tan_dk, [(x * 1.012, ZA + (z - ZA) * 1.012) for x, z in arc], YU + 0.22, YU + 0.32)  # ön kenar silmesi
# yuvarlak kabarık pencereler
for sx in (-1, 1):
    cx, cz = sx * 3.55, ZA + 2.1
    G.cyl(tan_lt, (cx, YU + 0.22, cz), 0.98, 0.16, segs=24, axis='Y')
    G.cyl(m["dark"], (cx, YU + 0.12, cz), 0.82, 0.06, segs=24, axis='Y')
    G.sphere(bubble, (cx, YU + 0.14, cz), 0.8, segs=20, rings=10, scale=(1, 0.32, 1))
# ---------------------------------------------------------------- orta kule
TX0, TX1, TY0 = -1.45, 1.45, 0.95
TZ = 10.6
G.box(tan_lt, (0, (TY0 + 3.2) / 2, (Z1 + TZ) / 2), (TX1 - TX0, 3.2 - TY0, TZ - Z1), col=True)
cap = [(TX1 - (TX1 - TX0) * i / 12, TZ + 0.55 * math.sin(math.pi * i / 12)) for i in range(13)]
G.yprism(tan_lt, cap, TY0, 3.2, col=True)
G.box(tan_dk, (0, TY0 - 0.04, Z1 + 0.15), (TX1 - TX0 + 0.1, 0.1, 0.3))
# 3x5 kafes pencere
WX0, WX1, WZ0, WZ1 = -0.8, 0.8, 5.5, 9.2
G.box(glass, (0, TY0 - 0.01, (WZ0 + WZ1) / 2), (WX1 - WX0, 0.06, WZ1 - WZ0), col=True)
for i in range(4):
    G.box(tan_dk, (WX0 + (WX1 - WX0) * i / 3, TY0 - 0.06, (WZ0 + WZ1) / 2), (0.09, 0.1, WZ1 - WZ0 + 0.09))
for j in range(6):
    G.box(tan_dk, (0, TY0 - 0.06, WZ0 + (WZ1 - WZ0) * j / 5), (WX1 - WX0 + 0.09, 0.1, 0.09))
# yazı + arma
KN.text(ctx.root, "sign", "警務部隊", (0, TY0 - 0.005, 9.62), 0.3, m["ink"], face='-Y', depth=0.03, spacing=1.05)
cc = Vector((0, TY0 - 0.02, 10.45))
star = []
for i in range(8):
    a = math.pi / 2 + i * math.pi / 4
    rr = 0.62 if i % 2 == 0 else 0.26
    star.append((cc.x + rr * math.cos(a + math.pi / 4), cc.z + rr * math.sin(a + math.pi / 4)))
G.yprism(teal, star, TY0 - 0.06, TY0, col=False)
KN.fan_crest(G, m, cc + Vector((0, -0.065, 0.06)), (1, 0, 0), (0, -1, 0), 0.17, depth=0.025, outline=False, handle=True)
# ---------------------------------------------------------------- arka blok: düz çatı terası + korkuluk
RB0 = 9.8
RZ = 7.4
G.box(tan, (0, (RB0 + YB) / 2, (Z1 + RZ) / 2), (2 * XW, YB - RB0, RZ - Z1), col=True)
G.box(p["concrete"], (0, (RB0 + YB) / 2, RZ + 0.05), (2 * XW + 0.1, YB - RB0 + 0.1, 0.1), col=True)
G.box(tan_dk, (0, (RB0 + YB) / 2, RZ - 0.1), (2 * XW + 0.2, YB - RB0 + 0.2, 0.2))
for a_, b_ in (((-XW, YB), (3.6, YB)), ((4.9, YB), (XW, YB)), ((-XW, RB0), (-AW, RB0)), ((AW, RB0), (XW, RB0)), ((-XW, RB0), (-XW, YB)), ((XW, RB0), (XW, YB))):
    KN.rail(G, p["wood_dk"], (a_[0] * 0.99, a_[1] - 0.1 * (1 if a_[1] == YB else -1), RZ + 0.1), (b_[0] * 0.99, b_[1] - 0.1 * (1 if b_[1] == YB else -1), RZ + 0.1), h=1.0, step=1.4)
for y in (11.0, 12.8):
    for sx, f in ((-1, '-X'), (1, '+X')):
        KN.win(G, p, (sx * XW, y, Z1 + 1.7), f, 1.2, 1.0, grid=(2, 1), frame=frame_b, glass=glass)
for x in (-4.5, -1.5, 1.5, 4.5):
    KN.win(G, p, (x, YB, Z1 + 1.7), '+Y', 1.2, 1.0, grid=(2, 1), frame=frame_b, glass=glass)
# çatı tankı (terasta)
KN.water_tank(G, p, 4.8, 12.3, RZ + 0.1, r=0.8, h=1.1)
# arka çatıya dış merdiven (çelik, arka duvar boyunca)
KN.stair(G, p, (-6.6, YB + 0.7), (1, 0), 0.9, ZP, RZ + 0.1, m=p["metal"], rail_side=(-1,), rail_m=p["metal"])
G.box(p["metal"], (4.26, YB + 0.55, RZ + 0.05), (1.1, 1.3, 0.1), col=True)
for sx in (3.75, 4.8):
    G.box(p["metal"], (sx, YB + 1.15, (RZ + ZP) / 2), (0.1, 0.1, RZ - ZP))
# yağmur borusu
G.tube(p["metal"], [(XW - 0.3, YB + 0.12, RZ + 0.05), (XW - 0.3, YB + 0.12, ZP + 0.1), (XW - 0.3, YB + 0.4, ZP + 0.02)], 0.05, segs=6)
# giriş yanı ilan panosu
G.box(p["wood_dk"], (-1.95, YF - 0.06, ZP + 0.9), (0.9, 0.06, 0.6))
G.box(p["paper"], (-2.05, YF - 0.1, ZP + 0.92), (0.35, 0.02, 0.45))
G.box(p["paper"], (-1.75, YF - 0.1, ZP + 0.85), (0.3, 0.02, 0.38))

KN.finish(ctx, anim=False, closeups=[((0, 1.0, 5.5), 18.0, 15, 8), ((0, 0.9, 9.8), 4.5, 10, 4)])
