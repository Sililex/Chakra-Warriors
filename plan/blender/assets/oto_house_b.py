"""OTO ev tipi B: YARI GÖMÜLÜ KERPİÇ KONUT — cities2: "Soluk kerpiç ... bakır menfez. Altta ... mor bez, duvar dibinde ince
ışık." DUNYA_PLANI 8.3: yüzeyde az bina, tarlalar arasında saklı. Değirmenden (A) farkı: ev yarı yarıya toprağa gömülü —
döşeme -1,2; duvarın yalnız 1,7 m'si toprak üstünde, üç yanda toprak şev (çim örtülü) duvara yaslanır, uzaktan tarla tümseği
gibi görünür. Önde batık giriş avlusu: 8 rıht (0,15 / 0,34) iner, iki yanında kerpiç istinat ve 1,1 m korkuluk. Duvar üstü
yüksek dar ışık pencereleri (şev üstünden ışık alır). Alçak saz beşik çatı. İçeride ocak; tam üstünde BAKIR menfez (baca)
çatıyı geçer, şapkalı. Kapıda mor perde, iç duvar dibinde ince ışık şeridi (kapıdan görünür).
Hareket: mor perde, saçakta kurutulan biber dizisi, şevdeki otlar (flora).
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

NAME = "oto_house_b"
K.reset()
root = K.root(NAME)
P = S.pal('oto')
an = KK.Anim(root, NAME)
cx = RK.ctx(NAME)

X0, X1, Y0, Y1 = -4.0, 4.0, 3.0, 9.0
T = 0.4
ZF = -1.2
ZW = 1.7
# ---------------------------------------------------------------- gövde (döşeme -1,2)
RK.block(root, "floor", X0, X1, Y0, Y1, ZF - 0.3, ZF, P['adobe_dk'])
door = (-0.6, 0.6, ZF, ZF + 2.0)
RK.wall(root, "wf", X0, X1, Y0 - T / 2, Y0 + T / 2, ZF, ZW, P['adobe'], holes=[door])
RK.wall(root, "wb", X0, X1, Y1 - T / 2, Y1 + T / 2, ZF, ZW, P['adobe'], holes=[(-1.5, 1.5, 0.9, 1.3)])
RK.wall(root, "wl", X0 - T / 2, X0 + T / 2, Y0, Y1, ZF, ZW, P['adobe'], holes=[(4.0, 8.0, 0.9, 1.3)])
RK.wall(root, "wr", X1 - T / 2, X1 + T / 2, Y0, Y1, ZF, ZW, P['adobe'], holes=[(4.0, 8.0, 0.9, 1.3)])
for nm, a, b, ax, f, o in (("b", 0.0, 3.0, 'X', Y1 + T / 2, 1), ("l", 6.0, 4.0, 'Y', X0 - T / 2, -1), ("r", 6.0, 4.0, 'Y', X1 + T / 2, 1)):
    S.window(root, "hw" + nm, ax, a, f, 0.9, b, 0.4, P, glass=P['wood_dk'], bars=int(b / 0.3), out=o)
RK.door_frame(root, "df", 0.0, Y0, ZF, 1.2, 2.0, P, t=0.4)
S.threshold(root, "thr", 0.0, Y0 - T / 2 - 0.1, ZF + 0.08, 1.2, P, ground=ZF + 0.08)
RK.block(root, "thr_base", -0.8, 0.8, Y0 - 0.35, Y0 + 0.2, ZF, ZF + 0.04, P['stone'])
cur = A.cloth(root, "noren", 1.15, 1.2, 4, 3, [P['purple']], origin=(0.0, Y0 - T / 2 - 0.06, ZF + 1.98), thick=0.006)
an.sheet("nor", cur, (-0.575, Y0 - T / 2 - 0.06, ZF + 1.98), (0.575, Y0 - T / 2 - 0.06, ZF + 1.98), 1.2, cols=2, nseg=3, amp=7.0, k=1, lag=0.5)
for nm, a, b in (("b", (X0 + 0.3, Y1 - T / 2 - 0.03), (X1 - 0.3, Y1 - T / 2 - 0.03)), ("l", (X0 + T / 2 + 0.03, Y0 + 0.3), (X0 + T / 2 + 0.03, Y1 - 0.3)),
                 ("r", (X1 - T / 2 - 0.03, Y0 + 0.3), (X1 - T / 2 - 0.03, Y1 - 0.3))):
    PH.beam(root, "glow_" + nm, (a[0], a[1], ZF + 0.05), (b[0], b[1], ZF + 0.05), 0.03, 0.03, P['glow_low'])
c2 = A.cloth(root, "wallcloth", 1.8, 1.4, 4, 3, [P['purple']], origin=(0.0, Y1 - T / 2 - 0.05, ZF + 2.2), thick=0.006)
an.sheet("wc", c2, (-0.9, Y1 - T / 2 - 0.05, ZF + 2.2), (0.9, Y1 - T / 2 - 0.05, ZF + 2.2), 1.4, cols=2, nseg=2, amp=2.5, k=1, lag=0.5)
# ---------------------------------------------------------------- toprak şev (üç yan) — duvara yaslanan eğik kütle
BW = 2.4      # şev genişliği
for nm, prof_axis in (("l", -1), ("r", 1)):
    xw = X0 - T / 2 if prof_axis < 0 else X1 + T / 2
    xo = xw + prof_axis * BW
    pts = [(xw, 0.0), (xw, 1.05), (xw + prof_axis * 0.4, 1.05), (xo, 0.0)]
    if prof_axis < 0:
        pts = pts[::-1]
    PH.front_prism(root, "berm_" + nm, pts, Y0 - 0.3, Y1 + T / 2 + BW, P['grass'], col=True)
K.side_prism(root, "berm_b", [(Y1 + T / 2, 0.0), (Y1 + T / 2 + BW, 0.0), (Y1 + T / 2 + 0.4, 1.05), (Y1 + T / 2, 1.05)], X0 - T / 2, X1 + T / 2, P['grass'], col=True)
# ---------------------------------------------------------------- batık giriş avlusu + 8 rıht
CW = 3.0
RK.block(root, "court", -CW / 2, CW / 2, Y0 - 3.0, Y0 - T / 2, ZF - 0.3, ZF, P['stone'])
# iniş: kuzeye doğru iner -> yaw 180, dipten başlat (kuzeyde) güneye çıkar
st = RK.stairs(root, "st", (0.0, Y0 - 3.0 + 0.0), 180, 1.4, ZF, 0.0, P, kind='stone', rails=(False, False), m=P['adobe_dk'], m_side=P['adobe'])
print("STAIR", st['end'])
for s in (-1, 1):
    RK.block(root, "cwall%d" % s, s * CW / 2 - (0.35 if s < 0 else 0.0), s * CW / 2 + (0.0 if s > 0 else 0.0) + (0.35 if s > 0 else 0.0),
             Y0 - 3.0 - 8 * 0.34, Y0 - T / 2, ZF - 0.3, 0.15, P['adobe'])
    RK.rail(root, "crl%d" % s, [(s * (CW / 2 + 0.17), Y0 - 3.0 - 8 * 0.34, 0.15), (s * (CW / 2 + 0.17), Y0 - T / 2 - 0.1, 0.15)], P, h=0.95)
# ---------------------------------------------------------------- çatı + bakır menfez (ocak üstü)
P1 = 24
RK.roof(root, "roof", X0 - 0.2, X1 + 0.2, Y0 - 0.2, Y1 + 0.2, ZW, P, axis='X', pitch=P1, ov=0.7, kind='thatch')
rise = ((Y1 - Y0) / 2 + 0.2) * math.tan(math.radians(P1))
for xx in (X0, X1):
    RK.gable_wall(root, "gab%d" % int(xx), Y0 - 0.2, Y1 + 0.2, xx, ZW, rise, P['adobe'], t=T, axis='Y')
HX, HY = 1.8, 6.0
K.box(root, "hearth", (HX, HY, ZF + 0.12), (1.0, 1.0, 0.24), P['stone_dk'])
K.box(root, "hearth_e", (HX, HY, ZF + 0.26), (0.36, 0.3, 0.06), P['ember'])
PH.pipe(root, "flue", (HX, HY, ZF + 1.6), (HX, HY, ZW + rise + 0.9), 0.15, P['copper'], segs=10)
A.lathe(root, "flue_hood", [(0.0, 0.0), (0.55, 0.0), (0.2, 0.35), (0.15, 0.45)], P['copper'], segs=10, center=(HX, HY, ZF + 1.4))
A.lathe(root, "flue_cap", [(0.0, 0.0), (0.38, 0.0), (0.25, 0.12), (0.03, 0.26), (0.0, 0.27)], P['copper'], segs=10, center=(HX, HY, ZW + rise + 1.0))
K.cyl(root, "flue_ox", (HX, HY, ZW + rise + 0.6), 0.16, 0.18, P['oxide'], segs=10)
# saçakta biber dizisi (ön saçak) — salınır
t1 = math.tan(math.radians(P1))
for i, x in enumerate((-2.6, 2.4)):
    top = (x, Y0 - 0.75, ZW - 0.7 * t1 - 0.05)
    objs = [PH.pipe(root, "pep_c%d" % i, top, (top[0], top[1], top[2] - 0.9), 0.008, P['rope'], segs=4)]
    for k in range(7):
        objs.append(K.cyl(root, "pep%d_%d" % (i, k), (top[0] + (0.04 if k % 2 else -0.04), top[1], top[2] - 0.15 - k * 0.11), 0.035, 0.14, P['red'], segs=5, r2=0.01))
    g = A.merge(root, "pepper%d" % i, objs)
    an.sway("pep%d" % i, top, [g], amp=(6.0, 4.0), k=(1, 1), phase=(i * 1.5, i * 0.7), length=0.3)
S.plant(root, NAME, "flora_sari_ot_A", (X0 - 1.4, 6.0, 0.55), scale=0.8)
S.plant(root, NAME, "flora_kuru_ot_A", (X1 + 1.4, 4.5, 0.55), scale=0.8)

PH.ground_at(-1.6)
S.ctx_ground(cx, -40, 40, -40, 40, [(-CW / 2 - 0.35, CW / 2 + 0.35, Y0 - 3.0 - 8 * 0.34, Y0 - T / 2), (X0 - T / 2, X1 + T / 2, Y0 - T / 2, Y1 + T / 2)])
RK.figure(cx, "fig_top", 2.5, -1.5, 0.0)
RK.figure(cx, "fig_court", -0.8, Y0 - 1.0, ZF)
RK.finish(root, NAME, an, view=(30, 22), zoom=0.85, details=(
    ("detail_court", (2.5, -6.0, 2.6), (0.0, 1.8, -0.4), 32),
))
