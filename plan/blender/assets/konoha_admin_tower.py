"""Konoha yönetim kulesi (Hokage binasının yanındaki yüksek bina, 02_KONOHA §4 / K3 yönetim avlusu).
Kaynak: refs/konoha/_sheet.jpg + _tmp/plan_ref/konoha.jpg (Hokage binasının yanında yükselen bej / krem sıvalı çok katlı
kule: düzenli kare pencere dizileri, kat bantları, tepede kırmızı-turuncu 火 bandı, çatıda su deposu), onaylı konoha_*
paleti (krem sıva, koyu ahşap çerçeve, turuncu kiremit sundurma, beton çatı + tank).
Yapı: 16 x 16 m taban, 7 kat x 3,2 m (22,7 m) + 1,8 m kırmızı-turuncu çatı bandı (korkuluk duvarı: beyaz daire içinde 火,
ön ve arka). Zemin katta camlı çift kanat giriş + basamak + saçak, birinci kat üstünde dört yönlü turuncu kiremit sundurma,
köşelerde koyu sıva payandalar, köşeden inen yağmur borusu. Yürünür düz çatı: iki su deposu (borusu çatıya iner),
merdiven kulübesi (kapısı çatıya açılır), anten direği.
Orijin = giriş önü zemin, giriş -Y. Çarpışma: duvarlar, çatı, band, depo, kulübe görselin kendisi; basamak altında rampa.
"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _konoha_new_kit as KN
import asset_kit as K
from mathutils import Vector

NAME = "konoha_admin_tower"
ctx = KN.Ctx(NAME, "orange")
G, p, m = ctx.G, ctx.p, ctx.m
red = K.mat("M_paint_red_orange", (0.82, 0.36, 0.20))
red_d = K.mat("M_paint_red_dark", (0.56, 0.17, 0.13))
X0, X1, Y0, Y1 = -8.0, 8.0, 1.6, 17.6
Z0, FH, NF = 0.35, 3.2, 7
ZT = Z0 + NF * FH
KN.plinth(G, p, X0, X1, Y0, Y1, Z0)
KN.body(G, p, X0, X1, Y0, Y1, Z0, ZT, m=p["plaster"])
G.box(m["dark"], (0, (Y0 + Y1) / 2, (Z0 + ZT) / 2), (X1 - X0 - 0.6, Y1 - Y0 - 0.6, ZT - Z0 - 0.05), col=True)
for k in range(1, NF):
    KN.band(G, p["plaster_dk"], X0, X1, Y0, Y1, Z0 + k * FH, h=0.18, out=0.07)
# köşe payandaları
for xx in (X0, X1):
    for yy in (Y0, Y1):
        G.box(p["plaster_dk"], (xx, yy, (Z0 + ZT) / 2), (0.7, 0.7, ZT - Z0), col=True)
# giriş: camlı çift kanat + 3 basamak + saçak
KN.door(G, p, (0.0, Y0, Z0), '-Y', 2.4, 2.6, kind="glass", double=True, step=False)
for i in range(3):
    zt = Z0 * (3 - i) / 3
    G.box(m["step"], (0, Y0 - 0.35 - i * 0.4, zt / 2), (4.6 + i * 0.6, 0.4 if i else 0.7, zt), col=True)
KN.colonly_box(G.root, "stepsRamp", (0, Y0 - 0.9, Z0 / 2 - 0.12), (1, 0, 0), (4.6, 1.4, Z0 - 0.2))
KN.shed_hood(G, Vector((0, Y0, Z0 + 3.0)), Vector((1, 0, 0)), Vector((0, -1, 0)), 4.4, 1.4, 0.35, (ctx.tile, ctx.rib))
# levha (giriş üstü)
G.box(p["wood_dk"], (0, Y0 - 0.06, Z0 + 3.75), (3.2, 0.1, 0.62))
G.box(m["sign"], (0, Y0 - 0.12, Z0 + 3.75), (3.0, 0.04, 0.5))
KN.text(ctx.root, "sign", "行政棟", (0, Y0 - 0.14, Z0 + 3.75), 0.36, m["ink"], face='-Y', spacing=1.2)
# pencereler: her yüzde 4 sütun kare pencere
cols = (-5.4, -1.8, 1.8, 5.4)
for k in range(NF):
    zc = Z0 + k * FH + 1.65
    for x in cols:
        if k == 0 and abs(x) < 2:
            continue
        KN.win(G, p, (x, Y0, zc), '-Y', 1.3, 1.3, grid=(2, 2))
        KN.win(G, p, (x, Y1, zc), '+Y', 1.3, 1.3, grid=(2, 2))
    for y in (Y0 + 2.6, Y0 + 6.2, Y0 + 9.8, Y0 + 13.4):
        KN.win(G, p, (X0, y, zc), '-X', 1.3, 1.3, grid=(2, 2))
        KN.win(G, p, (X1, y, zc), '+X', 1.3, 1.3, grid=(2, 2))
KN.door(G, p, (4.5, Y1, Z0), '+Y', 1.0, 2.2, kind="wood")
# birinci kat üstünde sundurma saçak
KN.pent_eave(G, ctx.tile, ctx.rib, X0 - 0.35, X1 + 0.35, Y0 - 0.35, Y1 + 0.35, Z0 + FH + 0.05, d=1.0, rise=0.5, p=p, ribs=0.42)
# yağmur borusu (köşe)
G.tube(p["metal"], [(X1 + 0.45, Y1 - 0.45, ZT + 0.2), (X1 + 0.45, Y1 - 0.45, 0.2), (X1 + 0.75, Y1 - 0.45, 0.08)], 0.07, segs=6)
for k in range(1, NF):
    G.box(p["metal"], (X1 + 0.38, Y1 - 0.45, Z0 + k * FH - 0.4), (0.2, 0.06, 0.06))
# çatı + kırmızı-turuncu 火 bandı (korkuluk duvarı)
BH = 1.8
G.box(p["concrete"], (0, (Y0 + Y1) / 2, ZT - 0.1), (X1 - X0, Y1 - Y0, 0.2), col=True)
for (a, b, c_, d) in ((X0 - 0.1, X1 + 0.1, Y0 - 0.1, Y0 + 0.25), (X0 - 0.1, X1 + 0.1, Y1 - 0.25, Y1 + 0.1),
                      (X0 - 0.1, X0 + 0.25, Y0 + 0.25, Y1 - 0.25), (X1 - 0.25, X1 + 0.1, Y0 + 0.25, Y1 - 0.25)):
    KN.wall_box(G, red, a, b, c_, d, ZT, ZT + BH)
    G.box(red_d, ((a + b) / 2, (c_ + d) / 2, ZT + BH + 0.06), (b - a + 0.1, d - c_ + 0.1, 0.12))
    G.box(red_d, ((a + b) / 2, (c_ + d) / 2, ZT + 0.08), (b - a + 0.12, d - c_ + 0.12, 0.16))
for (yy, face) in ((Y0 - 0.1, '-Y'), (Y1 + 0.1, '+Y')):
    sg = -1 if face == '-Y' else 1
    G.cyl(m["crest_white"], (0, yy + sg * 0.03, ZT + BH / 2), 0.78, 0.06, segs=28, axis='Y')
    G.cyl(m["crest_line"], (0, yy + sg * 0.01, ZT + BH / 2), 0.84, 0.04, segs=28, axis='Y')
    KN.text(ctx.root, "hi" + face, "火", (0, yy + sg * 0.065, ZT + BH / 2), 0.95, m["crest_line"], face=face, depth=0.03)
# merdiven kulübesi
SX, SY = -4.5, 13.0
KN.body(G, p, SX - 1.6, SX + 1.6, SY - 1.6, SY + 1.6, ZT, ZT + 2.6, m=p["plaster"])
G.box(p["concrete"], (SX, SY, ZT + 2.7), (3.6, 3.6, 0.2), col=True)
KN.door(G, p, (SX, SY - 1.6, ZT), '-Y', 0.9, 2.1, kind="wood", step=False)
# su depoları
KN.water_tank(G, p, 3.8, 12.0, ZT, r=1.3, h=2.0, legs=0.8, pipe_to=(3.0, 10.8, ZT))
KN.water_tank(G, p, 5.6, 7.0, ZT, r=0.9, h=1.4, legs=0.6, pipe_to=(4.9, 6.2, ZT))
# anten direği
G.cyl(p["metal"], (-5.5, 6.0, ZT + 2.5), 0.06, 5.0, segs=6)
for k in range(3):
    G.box(p["metal"], (-5.5, 6.0, ZT + 2.8 + k * 0.7), (1.0 - k * 0.25, 0.04, 0.04))
G.box(p["concrete"], (-5.5, 6.0, ZT + 0.1), (0.5, 0.5, 0.2))
KN.finish(ctx, anim=False, closeups=[((0, 0.0, ZT), 22.0, 20, 12)])
