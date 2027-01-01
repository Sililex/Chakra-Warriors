"""YU ev tipi B: YAMACA BASAMAKLI HAN — cities2 Yu: "6×15 dar hanlar; koyu sedir kafes, kırmızı perde, açık taş oluklar;
merdiven yüzeyi kuru." DUNYA_PLANI 8: Yu yamaçta kurulu kaplıca kasabası. A tipinden farkı: aynı 6 m cephe ama yamaca
iki kademe basamaklanır — alt blok (6 x 7, iki kat, sokak kotunda) ve üst blok (6 x 8, tek kat + çatı arası, +1,92 sekide).
Yan sokakta 12 rıhtlı taş merdiven (0,16 / 0,34, 1,1 m vermilyon korkuluk) üst bloğun kendi kapısına çıkar; merdivenin
yanında açık taş olukta yukarıdaki kaynaktan gelen su basamak basamak iner ve sokak oluğuna dökülür (merdiven kuru).
Alt bloğun çatısı üst bloğun duvarına dayanır (sundurma hattında su yalağı). Cephede koyu sedir kafes, kırmızı perde,
sarkan kâğıt fener; üst blokta kağıt pencereli çıkma.
Hareket: iki perde, fener, oluk suyu.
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

NAME = "yu_inn_b"
K.reset()
root = K.root(NAME)
P = S.pal('yu')
an = KK.Anim(root, NAME)
cx = RK.ctx(NAME)

X0, X1 = -3.0, 3.0
T = 0.18
ZT = 1.92                          # üst seki kotu
YA0, YA1 = 1.0, 8.0                # alt blok
YB0, YB1 = YA1, YA1 + 8.0          # üst blok
ZA = 0.32
ZA2 = ZA + 2.8
ZAW = ZA2
ZBF = ZT + 0.16
ZBW = ZBF + 5.6
# ---------------------------------------------------------------- yamaç sekisi (taş istinat)
RK.block(root, "terrace", X0 - 0.6, X1 + 3.4, YA1 - 0.2, YB1 + 1.2, 0.0, ZT, P['stone_dk'])
RK.stone_face(root, "tf", (X1 + 0.1, YA1 - 0.2), (X1 + 3.4, YA1 - 0.2), 0.0, ZT, P['stone'], out=(0, -1), seed=6)
S.walk_col(root, "terr", X1, X1 + 3.4, YA1 - 0.2, YB1 + 1.2, ZT)
# ---------------------------------------------------------------- alt blok
RK.block(root, "plinth_a", X0 - 0.15, X1 + 0.15, YA0 - 0.15, YA1, 0.0, ZA, P['stone'])
K.box(root, "st_a", (0.0, YA0 - 0.32, 0.08), (1.8, 0.34, 0.16), P['stone'], col=True)
door = (-0.7, 0.7, ZA, ZA + 2.1)
RK.wall(root, "af1", X0, X1, YA0, YA0 + T, ZA, ZA2, P['cedar'], holes=[door, (-2.6, -1.0, ZA + 0.4, ZA + 2.2), (1.0, 2.6, ZA + 0.4, ZA + 2.2)])
for s, xx in ((-1, X0), (1, X1)):
    RK.block(root, "as%d" % s, xx - T / 2, xx + T / 2, YA0, YA1, ZA, ZAW, P['cedar'])
for a, b in ((-2.6, -1.0), (1.0, 2.6)):
    K.box(root, "kp%d" % int(a * 10), ((a + b) / 2, YA0 + 0.12, ZA + 1.3), (b - a, 0.03, 1.8), P['paper'])
    n = int((b - a) / 0.09)
    for i in range(n + 1):
        K.box(root, "ko%d_%d" % (int(a * 10), i), (a + i * (b - a) / n, YA0 - 0.02, ZA + 1.3), (0.035, 0.07, 1.8), P['cedar'])
RK.door_frame(root, "adf", 0.0, YA0 + 0.09, ZA, 1.4, 2.1, P, m=P['cedar'])
S.threshold(root, "athr", 0.0, YA0 - 0.06, ZA, 1.4, P, ground=ZA)
cur = A.cloth(root, "noren_a", 1.4, 1.0, 6, 3, [P['curtain']], origin=(0.0, YA0 - 0.12, ZA + 2.08), thick=0.006)
an.sheet("nora", cur, (-0.7, YA0 - 0.12, ZA + 2.08), (0.7, YA0 - 0.12, ZA + 2.08), 1.0, cols=3, nseg=3, amp=7.0, k=1, lag=0.5)
PH.beam(root, "lan_arm", (X1 - 0.3, YA0 + 0.1, ZA2 - 0.3), (X1 - 0.3, YA0 - 0.6, ZA2 - 0.3), 0.05, 0.05, P['cedar'])
KK.hang_lantern(an, root, "lan", (X1 - 0.3, YA0 - 0.58, ZA2 - 0.33), P, r=0.17, h=0.48, phase=0.6)
# alt blok çatısı: tek eğim, üst bloğun duvarına dayanır (sundurma), dibinde yalak
PA = 15
L_ = YA1 - YA0 + 0.6
tA = math.tan(math.radians(PA))
PH.beam(root, "roof_a", (0.0, YA0 - 0.6, ZAW - 0.6 * tA + 0.02), (0.0, YA1, ZAW + (YA1 - YA0) * tA + 0.02), X1 - X0 + 0.8, 0.16, P['roof'], col=True)
for i in range(14):
    x = X0 - 0.3 + i * (X1 - X0 + 0.6) / 13
    PH.beam(root, "ra_rib%d" % i, (x, YA0 - 0.6, ZAW - 0.6 * math.tan(math.radians(PA)) + 0.1), (x, YA1, ZAW + (YA1 - YA0) * math.tan(math.radians(PA)) + 0.1), 0.07, 0.05, P['roof_rib'])
for s, xx in ((-1, X0), (1, X1)):
    K.side_prism(root, "agab%d" % s, [(YA0, ZAW), (YA1, ZAW), (YA1, ZAW + (YA1 - YA0) * math.tan(math.radians(PA)))], xx - T / 2, xx + T / 2, P['cedar'], col=True)
# ---------------------------------------------------------------- üst blok (+1,92 sekide)
RK.block(root, "plinth_b", X0 - 0.15, X1 + 0.15, YB0, YB1 + 0.15, ZT, ZBF, P['stone'])
RK.wall(root, "bf", X0, X1, YB0, YB0 + T, ZBF, ZBW, P['cedar'], holes=[(-2.4, -0.4, ZBF + 3.4, ZBF + 4.8), (0.4, 2.4, ZBF + 3.4, ZBF + 4.8)])
for i, (a, b) in enumerate(((-2.4, -0.4), (0.4, 2.4))):
    S.window(root, "bfw%d" % i, 'X', (a + b) / 2, YB0, ZBF + 3.4, b - a, 1.4, P, bars=4, hbars=2, frame=P['cedar'])
RK.block(root, "bb", X0, X1, YB1 - T, YB1, ZBF, ZBW, P['cedar'])
RK.block(root, "bl", X0 - T / 2, X0 + T / 2, YB0, YB1, ZBF, ZBW, P['cedar'])
RK.wall(root, "br", X1 - T / 2, X1 + T / 2, YB0, YB1, ZBF, ZBW, P['cedar'], holes=[(YB0 + 4.6, YB0 + 5.8, ZBF, ZBF + 2.1), (YB0 + 1.4, YB0 + 3.6, ZBF + 0.8, ZBF + 2.0)])
S.window(root, "bw", 'Y', YB0 + 2.5, X1, ZBF + 0.8, 2.2, 1.2, P, out=1, bars=5, hbars=2, frame=P['cedar'])
RK.door_frame(root, "bdf", X1, YB0 + 5.2, ZBF, 1.2, 2.1, P, axis='Y', m=P['cedar'])
S.threshold(root, "bthr", X1 + 0.06, YB0 + 5.2, ZBF, 1.2, P, axis='Y', out=1, ground=ZT)
cur2 = A.cloth(root, "noren_b", 1.2, 0.9, 5, 3, [P['curtain']], origin=(X1 + 0.13, YB0 + 5.2, ZBF + 2.08), thick=0.006)
from mathutils import Matrix as _M
cur2.data.transform(_M.Translation((X1 + 0.13, YB0 + 5.2, ZBF + 2.08)) @ _M.Rotation(math.radians(90), 4, 'Z') @ _M.Translation((-(X1 + 0.13), -(YB0 + 5.2), -(ZBF + 2.08))))
an.sheet("norb", cur2, (X1 + 0.13, YB0 + 4.6, ZBF + 2.08), (X1 + 0.13, YB0 + 5.8, ZBF + 2.08), 0.9, cols=2, nseg=3, amp=7.0, k=1, lag=0.5, col_lag=1.0)
PB = 32
RK.roof(root, "roof_b", X0, X1, YB0, YB1, ZBW, P, axis='Y', pitch=PB, ov=0.6)
riseb = 3.0 * math.tan(math.radians(PB))
for yy in (YB0, YB1):
    RK.gable_wall(root, "bgab%d" % int(yy), X0, X1, yy, ZBW, riseb, P['plaster'], t=0.16, axis='X')
# ---------------------------------------------------------------- yan merdiven (doğu sokak) + su oluğu
SX = X1 + 1.3
SY0 = YA1 - 0.2 - 12 * 0.34
st = RK.stairs(root, "st", (SX, SY0), 0, 1.4, 0.0, ZT, P, kind='stone', rails=(False, True), fill=0.0, m_side=P['stone'])
print("ST", st['end'])
RK.rail(root, "st_rl", [(SX - 0.85, SY0, 0.0), (SX - 0.85, YA1 - 0.2, ZT)], P, h=1.1, m=P['vermil'])
CHX = SX + 1.1
S.channel(root, "ch_top", [(CHX, YB1 + 1.0, ZT + 0.02), (CHX, YA1 - 0.2, ZT)], P, w=0.28, d=0.16)
K.side_prism(root, "ch_wall", [(SY0, 0.0), (YA1 - 0.2, 0.0), (YA1 - 0.2, ZT - 0.16), (SY0, -0.16 + 0.0)], CHX - 0.3, CHX + 0.3, P['stone'], col=True)
S.channel(root, "ch_st", [(CHX, YA1 - 0.2, ZT), (CHX, SY0, 0.02)], P, w=0.28, d=0.16)
S.channel(root, "ch_low", [(CHX, SY0, 0.02), (CHX, YA0 - 1.0, 0.0), (X0 - 1.5, YA0 - 1.0, -0.06)], P, w=0.28, d=0.16)
K.box(root, "ch_cover", (0.0, YA0 - 1.0, 0.06), (1.8, 0.55, 0.12), P['stone_dk'], col=True)
S.flow(an, "fl", [(CHX, YB1 + 0.9, ZT - 0.02), (CHX, YA1 - 0.2, ZT - 0.04), (CHX, SY0, -0.02), (CHX, YA0 - 1.0, -0.04), (X0 - 1.4, YA0 - 1.0, -0.1)],
       P, w=0.22, lanes=(-0.35, 0.35), per_lane=8, k=2, side=(0, 0, 1), th=0.03, m_body=P['hotw'])
A.lathe(root, "src_pipe", [(0.0, 0.0), (0.12, 0.0), (0.12, 0.5), (0.0, 0.5)], P['wood_lt'], segs=8, center=(CHX, YB1 + 1.05, ZT))
S.plant(root, NAME, "flora_egrelti_A", (X1 + 2.8, YB1 - 1.0, ZT), scale=0.7)

RK.figure(cx, "fig_door", 1.2, YA0 - 1.8, 0.0)
RK.figure(cx, "fig_top", X1 + 2.0, YB0 + 4.0, ZT)
RK.finish(root, NAME, an, view=(35, 18), zoom=0.85, details=(
    ("detail_stair", (SX + 4.5, SY0 - 3.5, 2.6), (SX, SY0 + 2.5, 1.0), 34),
))
