"""YU yönetim binası (jenerik köy yönetimi; kanon kişi yok). Kaynak: refs/villages_small/yu — Yugakure.PNG (yeşil çatılar,
vermilyon korkuluklar, kırmızı köprüler), Mori_No_Yu (koyu ahşap cephe, büyük tabela, perde). cities2: koyu sedir kafes,
kırmızı perde, açık taş oluk.
Düzen: 14 x 10 iki katlı koyu sedir yapı, 0,96 m taş kaide (6 rıhtlı ön merdiven, 1,1 m vermilyon korkuluk). Zemin katı
çevreleyen 1,5 m vermilyon korkuluklu veranda (engawa). İki kademeli yeşil kırma çatı: alt saçak birinci kat üstünde,
üst kat geri çekilmiş, üst kırma çatı. Önde yeşil çatılı giriş sundurması, büyük "ゆ" tabelası, kırmızı perde, fenerler.
İkinci katta ön balkon (ayrı yürüme çarpışması, 1,1 m korkuluk). Kapı yanında el yıkama taşı (chōzubachi): bambu oluktan
su dolar, taşar, açık taş oluktan yan gidere akar.
Hareket: perde, fenerler, iki sancak, akan su.
"""
import sys, os, math, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh
from mathutils import Vector
import asset_kit as K
import _prop_anim as A
import _pass_helpers as PH
import _kiri_kit as KK
import _rural_kit as RK
import _small_kit as S

NAME = "yu_leader_hall"
K.reset()
root = K.root(NAME)
P = S.pal('yu')
an = KK.Anim(root, NAME)
cx = RK.ctx(NAME)

X0, X1, Y0, Y1 = -7.0, 7.0, 0.0, 10.0
ZP = 0.96
FL = 3.2
Z2 = ZP + FL
ZW = Z2 + 3.0
T = 0.2
VE = 1.5          # veranda
# ---------------------------------------------------------------- kaide + veranda
RK.block(root, "plinth", X0 - VE, X1 + VE, Y0 - VE, Y1 + VE, 0.0, ZP - 0.12, P['stone'])
RK.stone_face(root, "pf", (X0 - VE, Y0 - VE), (X1 + VE, Y0 - VE), 0.0, ZP - 0.12, P['stone_dk'], out=(0, -1), seed=3)
RK.block(root, "veranda", X0 - VE, X1 + VE, Y0 - VE, Y1 + VE, ZP - 0.12, ZP, P['cedar_lt'])
st = RK.stairs(root, "st", (0.0, Y0 - VE - 6 * 0.34), 0, 2.4, 0.0, ZP, P, kind='stone', rails=(True, True), m_side=P['stone'])
print("ST", st['end'])
SO = 1.4
RK.rail(root, "vr_fl", [(X0 - VE + 0.1, Y0 - VE + 0.1, ZP), (-SO, Y0 - VE + 0.1, ZP)], P, h=1.1, m=P['vermil'])
RK.rail(root, "vr_fr", [(SO, Y0 - VE + 0.1, ZP), (X1 + VE - 0.1, Y0 - VE + 0.1, ZP), (X1 + VE - 0.1, Y1 + VE - 0.1, ZP),
                        (X0 - VE + 0.1, Y1 + VE - 0.1, ZP), (X0 - VE + 0.1, Y0 - VE + 0.1, ZP)], P, h=1.1, m=P['vermil'])
# ---------------------------------------------------------------- zemin kat
door = (-1.2, 1.2, ZP, ZP + 2.4)
wins = [(-5.6, -3.0, ZP + 0.6, ZP + 2.4), (3.0, 5.6, ZP + 0.6, ZP + 2.4)]
RK.wall(root, "wf", X0, X1, Y0, Y0 + T, ZP, Z2, P['cedar'], holes=[door] + wins)
RK.wall(root, "wb", X0, X1, Y1 - T, Y1, ZP, Z2, P['cedar'], holes=[(-1.0, 1.0, ZP + 0.8, ZP + 2.2)])
for s, xx in ((-1, X0), (1, X1)):
    RK.wall(root, "ws%d" % s, xx - T / 2, xx + T / 2, Y0, Y1, ZP, Z2, P['cedar'], holes=[(3.0, 7.0, ZP + 0.8, ZP + 2.2)])
    S.window(root, "sw%d" % s, 'Y', 5.0, xx, ZP + 0.8, 4.0, 1.4, P, out=s, bars=8, hbars=2, frame=P['cedar'])
for i, (a, b, _, _) in enumerate(wins):      # koyu sedir kafes
    K.box(root, "kp%d" % i, ((a + b) / 2, Y0 + 0.12, ZP + 1.5), (b - a, 0.03, 1.8), P['paper'])
    n = int((b - a) / 0.09)
    for j in range(n + 1):
        K.box(root, "ko%d_%d" % (i, j), (a + j * (b - a) / n, Y0 - 0.02, ZP + 1.5), (0.035, 0.07, 1.8), P['cedar'])
RK.door_frame(root, "df", 0.0, Y0 + 0.1, ZP, 2.4, 2.4, P, m=P['cedar'])
for s in (-1, 1):
    K.box(root, "door%d" % s, (s * 0.9, Y0 + 0.14, ZP + 1.2), (0.6, 0.05, 2.38), P['cedar_lt'])
S.threshold(root, "thr", 0.0, Y0 - 0.06, ZP, 2.4, P, ground=ZP, m=P['stone'])
cur = A.cloth(root, "noren", 2.4, 1.1, 8, 3, [P['curtain']], origin=(0.0, Y0 - 0.15, ZP + 2.38), thick=0.006)
an.sheet("nor", cur, (-1.2, Y0 - 0.15, ZP + 2.38), (1.2, Y0 - 0.15, ZP + 2.38), 1.1, cols=4, nseg=3, amp=7.0, k=1, lag=0.5)
for i in range(13):        # veranda direkleri (alt saçağı taşır)
    x = X0 - VE + 0.2 + i * (X1 - X0 + 2 * VE - 0.4) / 12
    if abs(x) < 1.6:
        continue
    K.box(root, "vpost%d" % i, (x, Y0 - VE + 0.2, (ZP + Z2) / 2), (0.2, 0.2, Z2 - ZP), P['cedar'], col=True)
# alt saçak (yeşil, kırma, tüm katı çevreler)
P1 = 22
th = 0.16
UX0, UX1, UY0, UY1 = X0 + 1.5, X1 - 1.5, Y0 + 1.2, Y1 - 1.0
S.pent_roof(root, "roof1", X0 - VE, X1 + VE, UY0, Y1 + VE, UX0, UX1, UY0, UY1, Z2 + th / math.cos(math.radians(P1)), P1, 0.5, P['green_roof'], th=th, open_front=True)
for k in range(16):      # kiremit kaburgaları: arka yüz
    x = X0 - VE + 0.3 + k * (X1 - X0 + 2 * VE - 0.6) / 15
    PH.beam(root, "tr1_%d" % k, (x, Y1 + VE + 0.45, Z2 - 0.05), (x, UY1 + 0.1, Z2 + (Y1 + VE + 0.5 - UY1) * math.tan(math.radians(P1)) - 0.05), 0.07, 0.05, P['green_rib'])
# ---------------------------------------------------------------- üst kat (geri çekilmiş) + balkon
RK.wall(root, "uf", UX0, UX1, UY0, UY0 + T, Z2 - 0.1, ZW, P['cedar_lt'], holes=[(-3.6, -0.6, Z2 + 0.6, Z2 + 2.3), (0.6, 3.6, Z2 + 0.6, Z2 + 2.3)])
RK.block(root, "ub", UX0, UX1, UY1 - T, UY1, Z2 - 0.1, ZW, P['cedar'])
RK.block(root, "ul", UX0, UX0 + T, UY0, UY1, Z2 - 0.1, ZW, P['cedar'])
RK.block(root, "ur", UX1 - T, UX1, UY0, UY1, Z2 - 0.1, ZW, P['cedar'])
for i, (a, b) in enumerate(((-3.6, -0.6), (0.6, 3.6))):
    S.window(root, "uw%d" % i, 'X', (a + b) / 2, UY0, Z2 + 0.6, b - a, 1.7, P, bars=5, hbars=3, frame=P['cedar'])
RK.block(root, "balc", X0 - VE, X1 + VE, Y0 - VE, UY0, Z2 - 0.14, Z2 + 0.06, P['cedar_lt'])
S.walk_col(root, "balc", X0 - VE, X1 + VE, Y0 - VE, UY0, Z2 + 0.06)
RK.rail(root, "brl", [(X0 - VE + 0.1, UY0, Z2 + 0.06), (X0 - VE + 0.1, Y0 - VE + 0.1, Z2 + 0.06), (X1 + VE - 0.1, Y0 - VE + 0.1, Z2 + 0.06), (X1 + VE - 0.1, UY0, Z2 + 0.06)], P, h=1.1, m=P['vermil'])
P2 = 28
S.hip_roof(root, "roof2", UX0, UX1, UY0, UY1, ZW + th / math.cos(math.radians(P2)), P2, 1.0, P['green_roof'], th=th)
S.tile_rows(root, "tr2", UX0, UX1, UY0, UY1, ZW + th / math.cos(math.radians(P2)), P2, 1.0, P['green_rib'], th=th, step=0.55, w=0.06)
S.hip_ridges(root, "rg2", UX0, UX1, UY0, UY1, ZW + th / math.cos(math.radians(P2)), P2, 1.0, P['green_rib'], th=th, w=0.2)
# ---------------------------------------------------------------- giriş sundurması + tabela
QY0, QY1, QZ = Y0 - VE - 2.1, Y0 - VE - 0.4, 3.5
for s in (-1, 1):
    for j, yy in enumerate((QY0 + 0.15, QY1 - 0.15)):
        K.box(root, "porch_post%d_%d" % (s, j), (s * 1.6, yy, QZ / 2), (0.22, 0.22, QZ), P['vermil'], col=True)
    PH.beam(root, "porch_beam%d" % s, (s * 1.6, QY0, QZ - 0.1), (s * 1.6, QY1, QZ - 0.1), 0.2, 0.2, P['vermil'])
RK.roof(root, "porch", -1.8, 1.8, QY0, QY1, QZ, P, axis='Y', pitch=30, ov=0.35)
for o in root.children:
    if o.name.startswith("porch") and o.type == 'MESH' and o.active_material is not None and "roof" in o.active_material.name.lower():
        o.active_material = P['green_roof']
RK.gable_wall(root, "porch_gab", -1.8, 1.8, QY0, QZ, 1.8 * math.tan(math.radians(30)), P['cedar_lt'], t=0.12, axis='X')
SY = QY0 - 0.1
K.box(root, "sign_bg", (0.0, SY, QZ + 0.45), (1.2, 0.08, 0.7), P['cedar'])
yu_pts = [(-0.2, 0.2), (-0.2, -0.12), (0.0, -0.2), (0.18, -0.09), (0.2, 0.12), (0.0, 0.2), (-0.05, 0.0), (0.06, -0.25)]
for i, ((ax, az), (bx, bz)) in enumerate(zip(yu_pts[:-1], yu_pts[1:])):
    PH.beam(root, "yu%d" % i, (ax, SY - 0.06, QZ + 0.45 + az), (bx, SY - 0.06, QZ + 0.45 + bz), 0.06, 0.03, P['curtain'])
for i, x in enumerate((-1.6, 1.6)):
    KK.hang_lantern(an, root, "lan%d" % i, (x, QY0 + 0.15, QZ - 0.25), P, r=0.18, h=0.5, phase=i * 1.6)
for i, x in enumerate((X0 - VE + 0.3, X1 + VE - 0.3)):
    K.cyl(root, "pole%d" % i, (x, Y0 - VE - 0.5, 2.6), 0.06, 5.2, P['cedar'], segs=8, col=True)
    fl = A.cloth(root, "ban%d" % i, 0.7, 2.6, 2, 5, [P['curtain']], origin=(x + 0.4, Y0 - VE - 0.5, 4.9), thick=0.005)
    an.sheet("ban%d" % i, fl, (x + 0.05, Y0 - VE - 0.5, 4.9), (x + 0.75, Y0 - VE - 0.5, 4.9), 2.6, cols=2, nseg=4, amp=8.0, k=1, lag=0.5, col_lag=i * 1.4)
    PH.beam(root, "ban_rod%d" % i, (x, Y0 - VE - 0.5, 4.92), (x + 0.8, Y0 - VE - 0.5, 4.92), 0.04, 0.04, P['cedar'])
# ---------------------------------------------------------------- el yıkama taşı (zeminde, merdiven batısında)
BX, BY = -4.0, Y0 - VE - 2.0
RK.block(root, "cz_base", BX - 0.6, BX + 0.6, BY - 0.4, BY + 0.4, 0.0, 0.6, P['stone_dk'])
RK.block(root, "cz_rim", BX - 0.55, BX + 0.55, BY - 0.35, BY + 0.35, 0.6, 0.75, P['stone'])
K.box(root, "cz_w", (BX, BY, 0.71), (0.9, 0.5, 0.02), P['hotw'])
K.box(root, "cz_post", (BX + 0.9, BY + 0.0, 0.6), (0.12, 0.12, 1.2), P['cedar'])
PH.pipe(root, "cz_bamboo", (BX + 0.9, BY, 1.15), (BX + 0.25, BY, 0.98), 0.05, P['wood_lt'], segs=8)
S.flow(an, "cz_fall", [(BX + 0.25, BY, 0.98), (BX + 0.18, BY, 0.86), (BX + 0.15, BY, 0.72)], P, w=0.05, lanes=(0.0,), per_lane=3, k=4, side=(0, 1, 0),
       th=0.02, m_body=P['hotw'], length=0.1)
S.channel(root, "cz_ch", [(BX - 0.6, BY, 0.0), (BX - 3.5, BY, -0.05)], P, w=0.22, d=0.15)
S.flow(an, "cz_over", [(BX - 0.55, BY, 0.72), (BX - 0.62, BY, 0.4), (BX - 0.65, BY, -0.03), (BX - 3.4, BY, -0.08)], P, w=0.16, lanes=(0.0,), per_lane=4, k=2,
       side=(0, 0, 1), th=0.02, m_body=P['hotw'])
K.box(root, "cz_ladle", (BX + 0.2, BY - 0.25, 0.8), (0.3, 0.03, 0.03), P['wood_lt'])
S.plant(root, NAME, "flora_egrelti_A", (X1 + VE + 1.0, 2.0, 0.0), scale=0.8)

RK.figure(cx, "fig_door", 1.5, Y0 - VE - 2.5, 0.0)
RK.figure(cx, "fig_balc", 2.0, Y0, Z2 + 0.06)
RK.finish(root, NAME, an, view=(25, 18), zoom=0.85, details=(
    ("detail_front", (6.0, -11.0, 2.6), (0.0, Y0 - 1.5, 3.0), 34),
))
