"""YU ev tipi A: DAR HAN (ryokan) — cities2: "6×15 dar hanlar; koyu sedir kafes, kırmızı perde, açık taş oluklar. Buhar suya
yakın kalır, merdiven yüzeyi kuru." Kaynak: refs/villages_small/yu (Mori_No_Yu: ahşap cephe, büyük tabela, saçak, kapı perdesi;
Yugakure: kırmızı korkuluklar, taş merdiven, ゆ işaretli tabela, kaplıca kasabası sokakları).
Düzen: 6 m cephe x 15 m derin iki katlı han (kat 3,0), taş kaide 0,32 (2 rıht). Cephe: koyu sedir ince çıtalı kafes (kōshi),
ortada giriş: kırmızı perde (noren) + eşik; üstte saçak + "ゆ" tabelası; ikinci katta kafes korkuluklu dar balkon (ayrı yürüme
çarpışması) ve kâğıt pencereler; iki yanda asılı kâğıt fener. Çatı koyu kiremit beşik (mahya Y, alın sokağa). Cephe önünde ve
sağ yanda AÇIK TAŞ OLUK: yamaçtan gelen kaynak suyu bambu borudan oluğa dökülür, cephe boyunca akar, yan sokaktan aşağı gider
(su oluğun içinde, yürüme yüzeyi kuru).
Hareket: kırmızı perde, iki fener, oluk suyu, borudan dökülen su.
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

NAME = "yu_inn_a"
K.reset()
root = K.root(NAME)
P = S.pal('yu')
an = KK.Anim(root, NAME)
cx = RK.ctx(NAME)

X0, X1, Y0, Y1 = -3.0, 3.0, 1.5, 16.5
ZP = 0.32
FL = 3.0
Z2 = ZP + FL
ZW = ZP + 2 * FL
T = 0.18
# ---------------------------------------------------------------- kaide + gövde
RK.block(root, "plinth", X0 - 0.2, X1 + 0.2, Y0 - 0.2, Y1 + 0.2, 0.0, ZP, P['stone'])
K.box(root, "fst", (0.0, Y0 - 0.37, 0.08), (2.0, 0.36, 0.16), P['stone'], col=True)
door = (-0.75, 0.75, ZP, ZP + 2.2)
RK.wall(root, "wf1", X0, X1, Y0, Y0 + T, ZP, Z2, P['cedar'], holes=[door, (-2.6, -1.1, ZP + 0.4, ZP + 2.3), (1.1, 2.6, ZP + 0.4, ZP + 2.3)])
RK.wall(root, "wf2", X0, X1, Y0 + 0.9, Y0 + 0.9 + T, Z2, ZW, P['cedar_lt'], holes=[(-2.4, -0.3, Z2 + 0.5, Z2 + 2.2), (0.3, 2.4, Z2 + 0.5, Z2 + 2.2)])
RK.block(root, "wb", X0, X1, Y1 - T, Y1, ZP, ZW, P['cedar'])
for s, xx in ((-1, X0), (1, X1)):
    RK.wall(root, "ws%d" % s, xx - T / 2, xx + T / 2, Y0, Y1, ZP, ZW, P['cedar'], holes=[(6.0, 7.2, ZP + 1.0, Z2 + 2.0), (11.0, 12.2, ZP + 1.0, Z2 + 2.0)])
    for a in (6.0, 11.0):
        RK.block(root, "wsf%d_%d" % (s, int(a)), xx - T / 2, xx + T / 2, a, a + 1.2, ZP + 2.0, Z2 + 0.9, P['cedar'])
    for yy in (6.6, 11.6):
        for zz in (ZP + 1.0, Z2 + 0.9):
            S.window(root, "sw%d_%d_%d" % (s, int(yy), int(zz)), 'Y', yy, xx, zz, 1.2, 1.0 if zz < Z2 else 1.1, P, out=s, bars=3, hbars=1, frame=P['cedar'])
# koyu sedir kafes (kōshi): giriş iki yanında, ince dikey çıtalar
for a, b in ((-2.6, -1.1), (1.1, 2.6)):
    K.box(root, "kpaper%d" % int(a * 10), ((a + b) / 2, Y0 + 0.12, ZP + 1.35), (b - a, 0.03, 1.9), P['paper'])
    n = int((b - a) / 0.09)
    for i in range(n + 1):
        K.box(root, "koshi%d_%d" % (int(a * 10), i), (a + i * (b - a) / n, Y0 - 0.02, ZP + 1.35), (0.035, 0.07, 1.9), P['cedar'])
    for zz in (ZP + 0.45, ZP + 2.25):
        K.box(root, "kbar%d_%d" % (int(a * 10), int(zz * 10)), ((a + b) / 2, Y0 - 0.04, zz), (b - a + 0.1, 0.09, 0.08), P['cedar'])
RK.door_frame(root, "df", 0.0, Y0 + 0.09, ZP, 1.5, 2.2, P, m=P['cedar'])
K.box(root, "door_l", (-0.4, Y0 + 0.12, ZP + 1.1), (0.72, 0.05, 2.18), P['cedar_lt'])
S.threshold(root, "thr", 0.0, Y0 - 0.06, ZP, 1.5, P, ground=ZP)
cur = A.cloth(root, "noren", 1.5, 1.05, 6, 3, [P['curtain']], origin=(0.0, Y0 - 0.12, ZP + 2.18), thick=0.006)
an.sheet("nor", cur, (-0.75, Y0 - 0.12, ZP + 2.18), (0.75, Y0 - 0.12, ZP + 2.18), 1.05, cols=3, nseg=3, amp=7.0, k=1, lag=0.5)
for s in (-1, 1):   # perde yırtmaçları: üç parça görünsün
    K.box(root, "nor_slit%d" % s, (s * 0.25, Y0 - 0.125, ZP + 1.9), (0.02, 0.008, 0.6), P['cedar'])
# zemin kat saçağı + tabela
K.box(root, "eave1", (0.0, Y0 - 0.55, Z2 - 0.05), (X1 - X0 + 0.6, 1.4, 0.12), P['roof'], col=True, rot=(math.radians(-18), 0, 0))
for i in range(12):
    PH.beam(root, "eave_rib%d" % i, (X0 - 0.25 + i * 0.57, Y0 - 1.2, Z2 - 0.2), (X0 - 0.25 + i * 0.57, Y0 + 0.1, Z2 + 0.22), 0.07, 0.05, P['roof_rib'])
K.box(root, "sign", (0.0, Y0 + 0.82, Z2 + 0.25), (2.2, 0.1, 0.55), P['cedar_lt'])
K.box(root, "sign_f", (0.0, Y0 + 0.85, Z2 + 0.25), (2.4, 0.06, 0.7), P['cedar'])
# "ゆ" karakteri: kalın kıvrık şerit (3B)
yu_pts = [(-0.18, 0.18), (-0.18, -0.12), (0.0, -0.18), (0.16, -0.08), (0.18, 0.12), (0.0, 0.18), (-0.04, 0.0), (0.06, -0.22)]
for i, ((ax, az), (bx, bz)) in enumerate(zip(yu_pts[:-1], yu_pts[1:])):
    PH.beam(root, "yu%d" % i, (ax, Y0 + 0.78, Z2 + 0.25 + az), (bx, Y0 + 0.78, Z2 + 0.25 + bz), 0.06, 0.03, P['curtain'])
# ikinci kat balkonu
RK.block(root, "balc", X0, X1, Y0, Y0 + 0.9, Z2 - 0.15, Z2, P['cedar_lt'], col=True)
S.walk_col(root, "balc", X0, X1, Y0, Y0 + 0.9, Z2)
for i in range(int((X1 - X0) / 0.12) + 1):
    K.box(root, "bal_k%d" % i, (X0 + 0.05 + i * 0.12, Y0 + 0.05, Z2 + 0.45), (0.03, 0.03, 0.8), P['cedar'])
PH.beam(root, "bal_top", (X0, Y0 + 0.05, Z2 + 0.9), (X1, Y0 + 0.05, Z2 + 0.9), 0.08, 0.08, P['cedar'])
PH.rail_col(root, "bal_c", [(X0, Y0 + 0.05, Z2), (X1, Y0 + 0.05, Z2)], h=1.1)
K.box(root, "bal_hi", ((X0 + X1) / 2, Y0 + 0.05, Z2 + 1.07), (X1 - X0, 0.05, 0.05), P['cedar'])
for i, (a, b) in enumerate(((-2.4, -0.3), (0.3, 2.4))):
    S.window(root, "uw%d" % i, 'X', (a + b) / 2, Y0 + 0.9, Z2 + 0.5, b - a, 1.7, P, bars=4, hbars=3, frame=P['cedar'])
# çatı: koyu kiremit beşik, mahya Y (alın sokağa)
zr = RK.roof(root, "roof", X0, X1, Y0 + 0.9, Y1, ZW, P, axis='Y', pitch=32, ov=0.7)
rise = 3.0 * math.tan(math.radians(32))
for yy in (Y0 + 0.9, Y1):
    RK.gable_wall(root, "gab%d" % int(yy), X0, X1, yy, ZW, rise, P['plaster'], t=0.16, axis='X')
PH.beam(root, "gab_beam", (X0, Y0 + 0.85, ZW + 0.5), (X1, Y0 + 0.85, ZW + 0.5), 0.1, 0.14, P['cedar'])
# fenerler
for i, x in enumerate((X0 - 0.15, X1 + 0.15)):
    PH.beam(root, "lan_arm%d" % i, (x, Y0 + 0.3, Z2 - 0.4), (x, Y0 - 0.4, Z2 - 0.4), 0.05, 0.05, P['cedar'])
    KK.hang_lantern(an, root, "lan%d" % i, (x, Y0 - 0.38, Z2 - 0.43), P, r=0.17, h=0.48, phase=i * 1.7)
# ---------------------------------------------------------------- açık taş oluk: bambu borudan -> cephe önü -> yan sokak
GY = Y0 - 1.15
GX0, GX1 = X0 - 1.2, X1 + 0.6
spout = Vector((GX0 + 0.1, GY, 0.95))
PH.pipe(root, "bamboo_pipe", (GX0 - 1.6, GY, 1.3), tuple(spout), 0.06, P['thatch'], segs=8)
K.box(root, "pipe_post", (GX0 - 0.8, GY, 0.55), (0.1, 0.1, 1.1), P['wood_dk'])
S.channel(root, "gut_a", [(GX0, GY, 0.02), (GX1 + 0.18, GY, 0.0)], P, w=0.3, d=0.18)
S.channel(root, "gut_b", [(GX1, GY - 0.15, 0.0), (GX1, Y1 + 1.5, -0.25)], P, w=0.3, d=0.18)
S.flow(an, "fall", [tuple(spout), tuple(spout + Vector((0.12, 0, -0.3))), (GX0 + 0.3, GY, 0.0)], P, w=0.08, lanes=(0.0,), per_lane=3, k=4, side=(0, 1, 0), th=0.03, m_body=P['hotw'], length=0.14)
S.flow(an, "gut", [(GX0 + 0.3, GY, -0.03), (GX1, GY, -0.04), (GX1, GY + 0.4, -0.05), (GX1, Y1 + 1.4, -0.3)], P, w=0.26, lanes=(-0.4, 0.4), per_lane=8, k=2, side=(0, 0, 1),
       th=0.03, m_body=P['hotw'])
# oluk kapak taşları (yürüme geçişi: kapı önünde kuru köprü taşı)
K.box(root, "gut_cover", (0.0, GY, 0.06), (2.0, 0.6, 0.12), P['stone_dk'], col=True)
S.plant(root, NAME, "flora_egrelti_A", (X1 + 1.6, 8.0, 0.0), scale=0.8)

RK.figure(cx, "fig_door", 1.2, Y0 - 2.0, 0.0)
RK.figure(cx, "fig_balc", -1.5, Y0 + 0.45, Z2)
RK.finish(root, NAME, an, view=(28, 16), zoom=0.85, details=(
    ("detail_front", (4.0, -6.5, 2.4), (0.0, Y0, 2.6), 30),
))
