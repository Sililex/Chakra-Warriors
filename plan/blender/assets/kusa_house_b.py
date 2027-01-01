"""KUSA ev tipi B — cities2: "8×8 alçak sıva ev, şapka gibi iki katmanlı saz çatı, sarı kil kenar."
A'dan farkı: 8 x 8 çatının altında önde 2 m açık sundurma (engawa: ahşap döşeme 0,45, üç dikme, iki bambu sudare),
kapalı oda 8 x 6. Üst saz katmanı beşik (irimoya başlık), iki alnı sarı kil; mahya ortasında küçük duman başlığı ve
tam altında iç ocak. Arkada odun sundurması (eğik saz damı), yan duvarda ot kurutma çıtası.
Hareket: iki sudare, 4 ot demeti, kapı perdesi.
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

NAME = "kusa_house_b"
K.reset()
root = K.root(NAME)
P = S.pal('kusa')
an = KK.Anim(root, NAME)
cx = RK.ctx(NAME)

X0, X1, Y0, Y1 = -4.0, 4.0, 1.0, 9.0      # çatı altı 8 x 8
YW = 3.0                                   # kapalı odanın ön duvarı (önü 2 m sundurma)
ZF, ZW, T = 0.45, 2.6, 0.24
# ---------------------------------------------------------------- döşeme + sundurma
RK.block(root, "floor", X0, X1, YW, Y1, 0.0, ZF, P['wood'])
RK.block(root, "porch_base", X0, X1, Y0, YW, 0.0, ZF - 0.08, P['kil'])
for i in range(int((X1 - X0) / 0.3)):
    K.box(root, "deck%d" % i, (X0 + 0.15 + i * 0.3, (Y0 + YW) / 2, ZF - 0.04), (0.27, YW - Y0, 0.08), P['wood_lt'] if i % 2 else P['wood'])
S.walk_col(root, "porch", X0, X1, Y0, YW, ZF)
for i, x in enumerate((X0 + 0.15, 0.0, X1 - 0.15)):
    RK.frame_post(root, "pp%d" % i, x, Y0 + 0.15, ZF, ZW, P, s=0.2)
PH.beam(root, "porch_beam", (X0, Y0 + 0.15, ZW - 0.1), (X1, Y0 + 0.15, ZW - 0.1), 0.18, 0.22, P['wood_dk'])
# sundurmaya çıkış: ortada iki taş basamak (0,15)
for i in range(2):
    K.box(root, "pst%d" % i, (-2.0, Y0 - 0.2 - i * 0.36, (ZF - 0.15 * (i + 1)) / 2), (1.6 + i * 0.2, 0.38, ZF - 0.15 * (i + 1)), P['stone'], col=True)
# ---------------------------------------------------------------- oda duvarları
wm = P['plaster']
door = (-2.6, -1.4, ZF, ZF + 1.95)
shoji = (0.2, 3.2, ZF + 0.1, ZF + 1.9)
RK.wall(root, "wf", X0, X1, YW - T / 2, YW + T / 2, ZF, ZW, wm, holes=[door, shoji])
RK.wall(root, "wb", X0, X1, Y1 - T / 2, Y1 + T / 2, 0.0, ZW, wm, holes=[(1.0, 2.0, 1.3, 2.0)])
RK.wall(root, "wl", X0 - T / 2, X0 + T / 2, YW, Y1, 0.0, ZW, wm, holes=[(5.2, 6.4, 1.2, 2.0)])
RK.wall(root, "wr", X1 - T / 2, X1 + T / 2, YW, Y1, 0.0, ZW, wm)
kb = P['kil']
K.box(root, "kil_b", (0, Y1 + T / 2 + 0.03, 0.25), (X1 - X0 + 0.3, 0.08, 0.5), kb)
for s, xx in ((-1, X0), (1, X1)):
    K.box(root, "kil_s%d" % s, (xx + s * (T / 2 + 0.03), (YW + Y1) / 2, 0.25), (0.08, Y1 - YW + 0.3, 0.5), kb)
for i, (x, y) in enumerate(((X0, YW), (X1, YW), (X0, Y1), (X1, Y1))):
    K.box(root, "cp%d" % i, (x, y, ZW / 2), (0.28, 0.28, ZW), P['wood_dk'], col=True)
RK.door_frame(root, "df", -2.0, YW, ZF, 1.2, 1.95, P)
K.box(root, "door", (-2.0, YW + 0.04, ZF + 0.97), (1.15, 0.05, 1.92), P['wood'])
S.threshold(root, "thr", -2.0, YW - T / 2 - 0.12, ZF, 1.2, P, axis='X', out=-1, ground=ZF)
# shoji sürgü duvarı (kâğıt + ızgara)
S.window(root, "shoji", 'X', 1.7, YW - T / 2, ZF + 0.1, 3.0, 1.8, P, bars=5, hbars=4)
S.window(root, "wl0", 'Y', 5.8, X0 - T / 2, 1.2, 1.2, 0.8, P, bars=3, hbars=2)
S.window(root, "wb0", 'X', 1.5, Y1 + T / 2, 1.3, 1.0, 0.7, P, out=1, bars=2, hbars=1)
# ---------------------------------------------------------------- çatı: alt saz kanat (kırma) + üst beşik saz + kil alınlar
P1, OV1, TH1 = 24.0, 1.0, 0.42
ZR1 = ZW + TH1 / math.cos(math.radians(P1))
S.hip_roof(root, "roof1", X0, X1, Y0, Y1, ZR1, P1, OV1, P['thatch'], th=TH1)
S.hip_roof(root, "roof1_edge", X0 - 0.06, X1 + 0.06, Y0 - 0.06, Y1 + 0.06, ZR1 - 0.12, P1, OV1, P['thatch_dk'], th=0.1, col=False)
S.thatch_courses(root, "roof1_c", X0, X1, Y0, Y1, ZR1, P1, OV1, P['thatch_dk'], n=2, d0=0.4)
IN = 1.5
zb0 = ZR1 + IN * math.tan(math.radians(P1)) - 0.05
BX0, BX1, BY0, BY1 = X0 + IN, X1 - IN, Y0 + IN, Y1 - IN
ZB = zb0 + 0.8
for nm, a0, a1, b0, b1 in (("f", BX0, BX1, BY0, BY0 + 0.2), ("b", BX0, BX1, BY1 - 0.2, BY1), ("l", BX0, BX0 + 0.2, BY0, BY1), ("r", BX1 - 0.2, BX1, BY0, BY1)):
    RK.block(root, "band_" + nm, a0, a1, b0, b1, zb0 - 0.35, ZB, kb, col=False)
P2 = 46.0
zr2 = RK.roof(root, "roof2", BX0, BX1, BY0, BY1, ZB, P, axis='Y', pitch=P2, ov=0.55, kind='thatch')
rise = ((BX1 - BX0) / 2) * math.tan(math.radians(P2))
for yy in (BY0, BY1):
    RK.gable_wall(root, "gab%d" % int(yy), BX0, BX1, yy, ZB, rise, kb, t=0.22, axis='X')
    # alın havalandırma yarığı (koyu ızgara)
    K.box(root, "gvent%d" % int(yy), (0.0, yy + (-0.12 if yy == BY0 else 0.12), ZB + rise * 0.55), (0.9, 0.04, 0.35), P['wood_dk'])
# mahya ortasında duman başlığı (kemuri-dashi) + tam altında ocak
HX, HY = 0.0, 6.0
S.hearth_chimney(root, "hearth", HX, HY, ZF, zr2 + 0.25, P, m_stack=kb, r=0.22)
RK.roof(root, "smoke_hood", HX - 0.45, HX + 0.45, HY - 0.5, HY + 0.5, zr2 + 0.45, P, axis='Y', pitch=35, ov=0.2, kind='thatch', ridge_h=0.15)
for s in (-1, 1):
    K.box(root, "hood_p%d" % s, (HX + s * 0.4, HY, zr2 + 0.25), (0.08, 0.08, 0.45), P['wood_dk'])
# ---------------------------------------------------------------- hareketli
for i, (a, b) in enumerate(((X0 + 0.3, -0.15), (0.15, X1 - 0.3))):
    S.sudare(an, root, "sud%d" % i, (a, Y0 + 0.02, ZW - 0.24), (b, Y0 + 0.02, ZW - 0.24), 1.1 + 0.25 * i, P, phase=i * 1.4)
cur = A.cloth(root, "noren", 1.1, 0.6, 4, 2, [P['cloth_c']], origin=(-2.0, YW - T / 2 - 0.08, ZF + 1.92), thick=0.006)
an.sheet("nor", cur, (-2.55, YW - T / 2 - 0.08, ZF + 1.92), (-1.45, YW - T / 2 - 0.08, ZF + 1.92), 0.6, cols=2, nseg=2, amp=8.0, k=1, lag=0.5)
# sağ duvarda kurutma çıtası (saçak altında, 4 demet)
for s in (-1, 1):
    PH.beam(root, "dry_bk%d" % s, (X1 + 0.12, 6.0 + s * 1.6, 2.3), (X1 + 0.6, 6.0 + s * 1.6, 2.3), 0.05, 0.05, P['wood_dk'])
PH.beam(root, "dry_bar", (X1 + 0.6, 4.3, 2.3), (X1 + 0.6, 7.7, 2.3), 0.05, 0.05, P['bamboo'])
for i in range(4):
    y = 4.7 + i * 0.85
    hb = S.herb_bundle(root, "herb%d" % i, (X1 + 0.6, y, 2.28), P, m=P['herb'] if i % 2 == 0 else P['herb2'], L=0.55)
    an.sway("herb%d" % i, (X1 + 0.6, y, 2.28), [hb], amp=(5.0, 6.0), k=(1, 1), phase=(i * 1.3, i * 0.6), length=0.3)
# ---------------------------------------------------------------- arka odun sundurması
WX0, WX1, WY0, WY1 = -3.0, 1.0, Y1 + 0.2, Y1 + 1.6
for i, x in enumerate((WX0, WX1)):
    RK.frame_post(root, "wsp%d" % i, x, WY1, 0.0, 1.9, P, s=0.14)
PH.beam(root, "ws_rafter", (WX0, WY1, 1.9), (WX1, WY1, 1.9), 0.12, 0.14, P['wood_dk'])
K.box(root, "ws_roof", ((WX0 + WX1) / 2, (WY0 + WY1) / 2 + 0.2, 2.05), (WX1 - WX0 + 0.6, WY1 - WY0 + 0.8, 0.28), P['thatch'], col=True, rot=(math.radians(-14), 0, 0))
for r_ in range(3):
    for c_ in range(9):
        K.cyl(root, "log%d_%d" % (r_, c_), (WX0 + 0.3 + c_ * 0.42, (WY0 + WY1) / 2, 0.2 + r_ * 0.36), 0.17, 1.0, P['wood'] if (r_ + c_) % 3 else P['wood_lt'], segs=7, axis='Y')
RK.colonly_box(root, "logs_c", ((WX0 + WX1) / 2, (WY0 + WY1) / 2, 0.55), (WX1 - WX0, 1.1, 1.1))
S.plant(root, NAME, "flora_egrelti_A", (X0 - 0.9, 7.5, 0.0), rot=1.0, scale=0.8)

RK.figure(cx, "fig_porch", 2.0, 2.0, ZF)
RK.figure(cx, "fig_front", -3.5, -0.5, 0.0)
RK.finish(root, NAME, an, view=(32, 18), zoom=0.85, details=(
    ("detail_porch", (-3.5, -5.5, 2.0), (0.0, 2.0, 1.5), 30),
    ("detail_side", (10.0, 3.0, 3.5), (X1, 6.0, 2.0), 30),
))
