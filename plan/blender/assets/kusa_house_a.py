"""KUSA ev tipi A — cities2 mimari tarifi: "8×8 alçak sıva ev, şapka gibi iki katmanlı saz çatı, sarı kil kenar."
Düzen: 8 x 8 m sıva gövde (duvar 2,6 m, alçak), dipte sarı kil kuşak (0,5 m), köşe + ara ahşap dikmeler. Çatı iki katman:
alt geniş saz kanat (24°, 1,1 m saçak) + üstte 1,7 m içeriden yükselen dik saz başlık (42°); iki katman arasında sarı kil
"şapka bandı". Ön kapı ortada (eşik 0,45 + 2 basamak 0,15), iki yanda kafesli kâğıt pencere; sağ pencerede bambu sudare.
Ocak evin ortasında, tam üstünde kil baca mahyayı geçer. Saçak altında kurutulan ot demetleri.
Hareket: kapı perdesi (noren), sudare, 3 ot demeti, saz kümesi (içe aktarılan flora).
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

NAME = "kusa_house_a"
K.reset()
root = K.root(NAME)
P = S.pal('kusa')
an = KK.Anim(root, NAME)
cx = RK.ctx(NAME)

X0, X1, Y0, Y1 = -4.0, 4.0, 1.0, 9.0
ZF = 0.45            # iç döşeme / kapı eşiği
ZW = 2.6             # duvar üstü (alçak)
T = 0.24
# ---------------------------------------------------------------- gövde
RK.block(root, "floor", X0, X1, Y0, Y1, 0.0, ZF, P['wood'])
wm = P['plaster']
door = (-0.6, 0.6, ZF, ZF + 1.95)
wins_f = [(-3.0, -1.8, 1.25, 2.05), (1.8, 3.0, 1.25, 2.05)]
RK.wall(root, "wf", X0, X1, Y0 - T / 2, Y0 + T / 2, 0.0, ZW, wm, holes=[door] + wins_f)
RK.wall(root, "wb", X0, X1, Y1 - T / 2, Y1 + T / 2, 0.0, ZW, wm, holes=[(-0.6, 0.6, 1.3, 2.0)])
RK.wall(root, "wl", X0 - T / 2, X0 + T / 2, Y0, Y1, 0.0, ZW, wm, holes=[(4.4, 5.6, 1.25, 2.05)])
RK.wall(root, "wr", X1 - T / 2, X1 + T / 2, Y0, Y1, 0.0, ZW, wm, holes=[(4.2, 5.8, 1.15, 2.05)])
# sarı kil kuşak (dipte, sıvadan 4 cm taşkın) — kapı boşluğunda kesik
kb = P['kil']
K.box(root, "kil_fl", (-2.3 - 0.075, Y0 - T / 2 - 0.03, 0.25), (3.55, 0.08, 0.5), kb)
K.box(root, "kil_fr", (2.3 + 0.075, Y0 - T / 2 - 0.03, 0.25), (3.55, 0.08, 0.5), kb)
K.box(root, "kil_b", (0, Y1 + T / 2 + 0.03, 0.25), (X1 - X0 + 0.3, 0.08, 0.5), kb)
for s, xx in ((-1, X0), (1, X1)):
    K.box(root, "kil_s%d" % s, (xx + s * (T / 2 + 0.03), (Y0 + Y1) / 2, 0.25), (0.08, Y1 - Y0 + 0.3, 0.5), kb)
# ahşap dikmeler (köşe + ara) ve üst kuşak kirişi
for i, (x, y) in enumerate(((X0, Y0), (X1, Y0), (X0, Y1), (X1, Y1))):
    K.box(root, "cp%d" % i, (x, y, ZW / 2 + 0.25), (0.3, 0.3, ZW - 0.5), P['wood_dk'], col=True)
for i, x in enumerate((-1.2, 1.2)):
    K.box(root, "mp%d" % i, (x, Y0 - T / 2 - 0.02, ZW / 2 + 0.25), (0.18, 0.06, ZW - 0.5), P['wood_dk'])
for nm, a, b in (("bf", (X0, Y0 - 0.16, ZW - 0.12), (X1, Y0 - 0.16, ZW - 0.12)), ("bb", (X0, Y1 + 0.16, ZW - 0.12), (X1, Y1 + 0.16, ZW - 0.12)),
                 ("bl", (X0 - 0.16, Y0, ZW - 0.12), (X0 - 0.16, Y1, ZW - 0.12)), ("br", (X1 + 0.16, Y0, ZW - 0.12), (X1 + 0.16, Y1, ZW - 0.12))):
    PH.beam(root, "belt_" + nm, a, b, 0.12, 0.2, P['wood_dk'])
# kapı: kasa + aralık sürgülü kapı + eşik + 2 basamak taşı
RK.door_frame(root, "df", 0.0, Y0, ZF, 1.2, 1.95, P)
K.box(root, "door_l", (-0.32, Y0 + 0.05, ZF + 0.97), (0.62, 0.05, 1.92), P['wood'])
for j in range(4):
    K.box(root, "door_l_r%d" % j, (-0.32, Y0 - 0.0, ZF + 0.3 + j * 0.45), (0.6, 0.03, 0.03), P['wood_dk'])
S.threshold(root, "thr", 0.0, Y0 - T / 2 - 0.14, ZF, 1.2, P, axis='X', out=-1)
# pencereler (kâğıt + kafes)
for i, (a, b, c_, d_) in enumerate(wins_f):
    S.window(root, "wf%d" % i, 'X', (a + b) / 2, Y0 - T / 2, c_, b - a, d_ - c_, P, bars=3, hbars=2)
S.window(root, "wb0", 'X', 0.0, Y1 + T / 2, 1.3, 1.2, 0.7, P, out=1, bars=2, hbars=1)
S.window(root, "wl0", 'Y', 5.0, X0 - T / 2, 1.25, 1.2, 0.8, P, bars=3, hbars=2)
S.window(root, "wr0", 'Y', 5.0, X1 + T / 2, 1.15, 1.6, 0.9, P, out=1, bars=4, hbars=2)
# ---------------------------------------------------------------- iki katmanlı saz çatı + kil bant
P1, OV1, TH1 = 24.0, 1.1, 0.42
ZR1 = ZW + TH1 / math.cos(math.radians(P1))
zr1, ze1 = S.hip_roof(root, "roof1", X0, X1, Y0, Y1, ZR1, P1, OV1, P['thatch'], th=TH1)
S.hip_roof(root, "roof1_edge", X0 - 0.06, X1 + 0.06, Y0 - 0.06, Y1 + 0.06, ZR1 - 0.12, P1, OV1, P['thatch_dk'], th=0.1, col=False)
IN = 1.7
t1 = math.tan(math.radians(P1))
zb0 = ZR1 + IN * t1 - 0.05
S.thatch_courses(root, "roof1_c", X0, X1, Y0, Y1, ZR1, P1, OV1, P['thatch_dk'], n=2, d0=0.4)                 # alt katmanın içeri 1,7 m'deki üst yüzü
BX0, BX1, BY0, BY1 = X0 + IN, X1 - IN, Y0 + IN + 0.5, Y1 - IN - 0.5
ZB = zb0 + 0.9                                 # kil bant üstü = üst katman duvar çizgisi
for nm, a0, a1, b0, b1 in (("f", BX0, BX1, BY0, BY0 + 0.2), ("b", BX0, BX1, BY1 - 0.2, BY1), ("l", BX0, BX0 + 0.2, BY0, BY1), ("r", BX1 - 0.2, BX1, BY0, BY1)):
    RK.block(root, "band_" + nm, a0, a1, b0, b1, zb0 - 0.35, ZB, P['kil'], col=False)
P2, OV2, TH2 = 42.0, 0.6, 0.4
zr2, ze2 = S.hip_roof(root, "roof2", BX0, BX1, BY0, BY1, ZB, P2, OV2, P['thatch'], th=TH2)
S.hip_roof(root, "roof2_edge", BX0 - 0.05, BX1 + 0.05, BY0 - 0.05, BY1 + 0.05, ZB - 0.1, P2, OV2, P['thatch_dk'], th=0.1, col=False)
S.thatch_courses(root, "roof2_c", BX0, BX1, BY0, BY1, ZB, P2, OV2, P['thatch_dk'], n=3, d0=0.35)
zr2c = S.hip_ridges(root, "roof2_r", BX0, BX1, BY0, BY1, ZB, P2, OV2, P['kil'], th=TH2, w=0.32)
# ocak (evin ortası) + üstünde kil baca mahyayı geçer
HX, HY = 0.0, 5.6
S.hearth_chimney(root, "hearth", HX, HY, ZF, zr2c + 0.55, P, m_stack=P['kil'], r=0.26)
# ---------------------------------------------------------------- hareketli: noren, sudare, ot demetleri
cur = A.cloth(root, "noren", 1.15, 0.7, 4, 3, [P['cloth_b']], origin=(0.0, Y0 - T / 2 - 0.08, ZF + 1.92), thick=0.006)
an.sheet("nor", cur, (-0.575, Y0 - T / 2 - 0.08, ZF + 1.92), (0.575, Y0 - T / 2 - 0.08, ZF + 1.92), 0.7, cols=2, nseg=2, amp=8.0, k=1, lag=0.5)
K.box(root, "nor_rod", (0.0, Y0 - T / 2 - 0.08, ZF + 1.94), (1.3, 0.04, 0.04), P['wood_dk'])
S.sudare(an, root, "sud", (X1 + T / 2 + 0.12, 4.05, 2.25), (X1 + T / 2 + 0.12, 5.95, 2.25), 1.05, P, phase=1.0)
for s in (-1, 1):
    PH.beam(root, "sud_hook%d" % s, (X1 + T / 2, 5.0 + s * 0.95, 2.28), (X1 + T / 2 + 0.16, 5.0 + s * 0.95, 2.28), 0.03, 0.03, P['iron'])
# saçak altında kuruyan otlar: ön saçağın altına çakılı çıta
PH.beam(root, "herb_bar", (-3.6, Y0 - 0.55, 2.35), (-1.4, Y0 - 0.55, 2.35), 0.05, 0.05, P['wood_dk'])
for s in (-3.6, -1.4):
    PH.beam(root, "herb_bk%d" % int(-s * 10), (s, Y0 - 0.15, 2.35), (s, Y0 - 0.6, 2.35), 0.05, 0.05, P['wood_dk'])
for i, x in enumerate((-3.2, -2.5, -1.8)):
    hb = S.herb_bundle(root, "herb%d" % i, (x, Y0 - 0.55, 2.33), P, m=P['herb'] if i != 1 else P['herb2'])
    an.sway("herb%d" % i, (x, Y0 - 0.55, 2.33), [hb], amp=(6.0, 4.0), k=(1, 1), phase=(i * 1.7, i * 0.9), length=0.3)
# ---------------------------------------------------------------- avlu: yağmur fıçısı (saçak damlası altında), saz kümesi
K.cyl(root, "barrel", (X1 + 0.9, Y0 + 0.6, 0.42), 0.34, 0.84, P['wood'], segs=12, col=True)
for zz in (0.18, 0.68):
    K.cyl(root, "barrel_h%d" % int(zz * 100), (X1 + 0.9, Y0 + 0.6, zz), 0.355, 0.05, P['iron'], segs=12)
K.cyl(root, "barrel_w", (X1 + 0.9, Y0 + 0.6, 0.8), 0.31, 0.02, P['water'], segs=12)
S.plant(root, NAME, "flora_saz_A", (X0 - 1.0, Y0 + 1.6, 0.0), rot=0.4, scale=0.9)
# basamak taşları yolu (kapıya)
rnd = random.Random(4)
for i in range(4):
    K.box(root, "path%d" % i, (rnd.uniform(-0.2, 0.2), Y0 - 1.6 - i * 0.75, 0.03), (0.7, 0.5, 0.06), P['stone'], rot=(0, 0, rnd.uniform(-0.3, 0.3)))

RK.figure(cx, "fig_door", 1.2, Y0 - 1.0, 0.0)
RK.finish(root, NAME, an, view=(30, 18), zoom=0.85, details=(
    ("detail_door", (3.2, -5.5, 2.2), (0.0, Y0, 1.4), 32),
    ("detail_roof", (9.0, -6.0, 7.5), (0.0, 5.0, 4.4), 30),
))
