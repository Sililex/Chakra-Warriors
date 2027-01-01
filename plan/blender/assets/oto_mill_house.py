"""OTO ev tipi A: DEĞİRMEN EVİ — cities2: "Soluk kerpiç 10×6 değirmen, bakır menfez. Altta kemerli bazalt, mor bez, duvar
dibinde ince ışık. Yüzeyde su sesi; aşağıda kısa yankı." DUNYA_PLANI 8.3: yüzeyde az bina, pirinç tarlaları arasında saklı,
yer altı. Kaynak: refs/villages_small/oto (Otogakure_Hideout: toprağa gömülü giriş, Orochimaru sığınakları: taş koridor, loş).
Düzen: 10 x 6 soluk kerpiç değirmen (duvar 0,4, 3,2 m), alçak beşik çatı (28°). Doğu yanında tarla suyunu taşıyan taş kanal
(kuzeyden gelir, güneye akar) çarkı döndürür; çark mili duvardan içeri girer. Değirmenin ALTINDA kemerli bazalt oda
(8 x 5, döşeme -3,4; üç kuşak kemer; tavanı değirmen döşemesi + 0,5 m toprak), duvarlarda mor bez, duvar diplerinde ince ışık
şeridi. İniş: batı yanında açık toprak yarma içinde 22 rıhtlı taş merdiven (11 + 2,4 m sahanlık + 11; 0,155), yarma ağzında
1,1 m korkuluk; dipte sahanlıktan bazalt kemerli kapıyla odaya. İki bakır menfez (odanın havası) duvar dibinden çatı
saçağına çıkar, şapkalı.
Hareket: su çarkı döner, kanal suyu akar, mor bezler, kapı perdesi.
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

NAME = "oto_mill_house"
K.reset()
root = K.root(NAME)
P = S.pal('oto')
P['roof'] = K.mat("M_roof_oto", (0.38, 0.34, 0.33), rough=0.8)
P['roof_rib'] = K.mat("M_roof_oto_rib", (0.27, 0.24, 0.24), rough=0.8)
an = KK.Anim(root, NAME)
cx = RK.ctx(NAME)

X0, X1, Y0, Y1 = -5.0, 5.0, 1.0, 7.0
T = 0.4
ZF = 0.2
ZW = 3.2
ZB = -3.4           # oda döşemesi
ZC = -0.5           # oda tonozu tepesi (üstü toprak + döşeme)
# ---------------------------------------------------------------- yüzey: döşeme + kerpiç duvarlar
RK.block(root, "floor", X0, X1, Y0, Y1, ZC, ZF, P['earth'])
door = (-0.6, 0.6, ZF, ZF + 2.0)
RK.wall(root, "wf", X0, X1, Y0 - T / 2, Y0 + T / 2, 0.0, ZW, P['adobe'], holes=[door, (-3.6, -2.6, 1.3, 2.1), (2.6, 3.6, 1.3, 2.1)])
RK.wall(root, "wb", X0, X1, Y1 - T / 2, Y1 + T / 2, 0.0, ZW, P['adobe'], holes=[(-0.5, 0.5, 1.5, 2.2)])
RK.wall(root, "wl", X0 - T / 2, X0 + T / 2, Y0, Y1, 0.0, ZW, P['adobe'])
RK.wall(root, "wr", X1 - T / 2, X1 + T / 2, Y0, Y1, 0.0, ZW, P['adobe'], holes=[(3.4, 4.6, 1.4, 2.2)])
for nm, a0, a1, b0, b1 in (("f", X0 - 0.25, X1 + 0.25, Y0 - 0.25, Y0 - 0.15), ("b", X0 - 0.25, X1 + 0.25, Y1 + 0.15, Y1 + 0.25)):
    RK.block(root, "skirt_" + nm, a0, a1, b0, b1, 0.0, 0.55, P['adobe_dk'], col=False)
for nm, a0, a1 in (("l", X0 - 0.25, X0 - 0.15), ("r", X1 + 0.15, X1 + 0.25)):
    RK.block(root, "skirt_" + nm, a0, a1, Y0 - 0.25, Y1 + 0.25, 0.0, 0.55, P['adobe_dk'], col=False)
for i, x in enumerate((-3.1, 3.1)):
    S.window(root, "wf%d" % i, 'X', x, Y0 - T / 2, 1.3, 1.0, 0.8, P, glass=P['wood_dk'], bars=3, frame=P['wood_dk'])
S.window(root, "wr0", 'Y', 4.0, X1 + T / 2, 1.4, 1.2, 0.8, P, out=1, glass=P['wood_dk'], bars=3)
RK.door_frame(root, "df", 0.0, Y0, ZF, 1.2, 2.0, P, t=0.4)
K.box(root, "door", (0.3, Y0 + 0.1, ZF + 1.0), (0.6, 0.06, 1.98), P['wood'])
S.threshold(root, "thr", 0.0, Y0 - T / 2 - 0.12, ZF, 1.2, P, ground=0.0)
cur = A.cloth(root, "noren", 1.15, 0.65, 4, 2, [P['purple']], origin=(0.0, Y0 - T / 2 - 0.06, ZF + 1.98), thick=0.006)
an.sheet("nor", cur, (-0.575, Y0 - T / 2 - 0.06, ZF + 1.98), (0.575, Y0 - T / 2 - 0.06, ZF + 1.98), 0.65, cols=2, nseg=2, amp=8.0, k=1, lag=0.5)
PR = 28
zr = RK.roof(root, "roof", X0 - 0.2, X1 + 0.2, Y0 - 0.2, Y1 + 0.2, ZW, P, axis='X', pitch=PR, ov=0.6, kind='tile')
rise = ((Y1 - Y0) / 2 + 0.2) * math.tan(math.radians(PR))
for xx in (X0, X1):
    RK.gable_wall(root, "gab%d" % int(xx), Y0 - 0.2, Y1 + 0.2, xx, ZW, rise, P['adobe'], t=T, axis='Y')
# ---------------------------------------------------------------- bakır menfezler (oda havası -> saçak üstü)
for i, x in enumerate((-2.5, 2.5)):
    y = Y1 + T / 2 + 0.25
    PH.pipe(root, "vent%d" % i, (x, y, -0.2), (x, y, ZW + 0.9), 0.16, P['copper'], segs=10)
    for z in (0.8, 2.2):
        K.box(root, "vent_br%d_%d" % (i, int(z * 10)), (x, y - 0.18, z), (0.08, 0.36, 0.08), P['iron'])
    A.lathe(root, "vent_cap%d" % i, [(0.0, 0.0), (0.42, 0.0), (0.28, 0.14), (0.04, 0.3), (0.0, 0.32)], P['copper'], segs=10, center=(x, y, ZW + 1.0))
    K.cyl(root, "vent_ox%d" % i, (x, y, ZW + 0.93), 0.17, 0.1, P['oxide'], segs=10)
# ---------------------------------------------------------------- su kanalı (doğu) + çark
CX = X1 + 1.4
WZc = -0.15
RK.block(root, "ch_bed", CX - 0.7, CX + 0.7, -3.0, 9.5, -0.7, -0.5, P['stone_dk'])
for s in (-1, 1):
    RK.block(root, "ch_w%d" % s, CX + s * 0.7 - 0.15, CX + s * 0.7 + 0.15, -3.0, 9.5, -0.7, 0.15, P['stone'])
S.flow(an, "ch", [(CX, 9.4, WZc), (CX, -2.9, WZc - 0.05)], P, w=1.1, lanes=(-0.6, 0.0, 0.6), per_lane=5, k=2, side=(1, 0, 0), th=0.06)
WR = 1.5
WC = Vector((CX, 4.0, WZc + WR - 0.35))
wobj = []
for sx in (-0.32, 0.32):
    bm = bmesh.new()
    bmesh.ops.create_circle(bm, cap_ends=False, segments=20, radius=WR)
    r2 = bmesh.ops.create_circle(bm, cap_ends=False, segments=20, radius=WR - 0.12)
    o = K.cyl(root, "rim%d" % int(sx * 10), (WC.x + sx, WC.y, WC.z), WR, 0.06, P['wood_dk'], segs=20, axis='X', cap=False)
    bm.free()
    wobj.append(o)
    for k in range(6):
        a = math.pi * k / 6
        PH.beam(root, "spoke%d_%d" % (int(sx * 10), k), (WC.x + sx, WC.y - math.cos(a) * WR, WC.z - math.sin(a) * WR), (WC.x + sx, WC.y + math.cos(a) * WR, WC.z + math.sin(a) * WR), 0.06, 0.08, P['wood'])
        wobj.append(bpy.data.objects[-1] if False else None)
wobj = [o for o in wobj if o is not None]
spokes = [o for o in root.children if o.name.startswith("spoke")]
paddles = []
for k in range(12):
    a = 2 * math.pi * k / 12
    c = WC + Vector((0, math.cos(a) * (WR - 0.15), math.sin(a) * (WR - 0.15)))
    paddles.append(K.box(root, "paddle%d" % k, tuple(c), (0.7, 0.05, 0.4), P['wood'], rot=(a, 0, 0)))
hub = K.cyl(root, "hub", tuple(WC), 0.22, 0.75, P['wood_dk'], segs=10, axis='X')
wheel = A.merge(root, "wheel", wobj + spokes + paddles + [hub])
an.rigid("wheel", tuple(WC), [wheel], tail=tuple(WC + Vector((0.3, 0, 0))), roll=(0, 0, 1))
an.pose(lambda f, ph, out: out.__setitem__("wheel", (0.0, -ph, 0.0)))
PH.pipe(root, "axle", (X1 + T / 2, WC.y, WC.z), (WC.x + 0.45, WC.y, WC.z), 0.09, P['iron'], segs=8)
for s in (-1, 1):
    K.box(root, "bearing%d" % s, (CX + 0.8, WC.y + s * 0.0, (WC.z - 0.2) / 2 + 0.0), (0.2, 0.3, WC.z + 0.3), P['wood_dk'], col=True) if s > 0 else None
# tarla seti (kanalın kaynağı kuzeyde)
S.plant(root, NAME, "flora_tarla_seti_A", (CX + 3.2, 7.5, 0.0), rot=math.pi / 2, scale=1.0)
# ---------------------------------------------------------------- yer altı bazalt oda
RX0, RX1, RY0, RY1 = -4.0, 4.0, 1.5, 6.5
RK.block(root, "r_floor", RX0 - 0.5, RX1 + 0.5, RY0 - 0.5, RY1 + 0.5, ZB - 0.3, ZB, P['basalt'])
for nm, a0, a1, b0, b1 in (("f", RX0 - 0.5, RX1 + 0.5, RY0 - 0.5, RY0), ("b", RX0 - 0.5, RX1 + 0.5, RY1, RY1 + 0.5), ("r", RX1, RX1 + 0.5, RY0, RY1)):
    RK.block(root, "r_w" + nm, a0, a1, b0, b1, ZB, ZC, P['basalt'])
RK.wall(root, "r_wl", RX0 - 0.5, RX0, RY0, RY1, ZB, ZC, P['basalt'], holes=[(5.0, 6.2, ZB, ZB + 2.3)])
RK.block(root, "r_ceil", RX0 - 0.5, RX1 + 0.5, RY0 - 0.5, RY1 + 0.5, ZC - 0.3, ZC, P['basalt_lt'])
# kemer kuşakları (Y boyunca yarım daire profilleri, X'te üç kuşak)
ZS = ZB + 1.6
for i, x in enumerate((-2.4, 0.0, 2.4)):
    pts = []
    R = (RY1 - RY0) / 2; yc = (RY0 + RY1) / 2
    for k in range(9):
        a = math.pi * k / 8
        pts.append((yc + R * math.cos(a), ZS + (ZC - 0.3 - ZS) * math.sin(a)))
    outer = [(RY1, ZS), (RY1, ZC - 0.3), (RY0, ZC - 0.3), (RY0, ZS)]
    prof = [(RY1, ZS)] + pts[1:-1] + [(RY0, ZS), (RY0, ZC - 0.3), (RY1, ZC - 0.3)]
    K.side_prism(root, "arch%d" % i, prof, x - 0.25, x + 0.25, P['basalt_lt'])
    for s, yy in ((-1, RY0), (1, RY1)):
        K.box(root, "pier%d_%d" % (i, s), (x, yy - s * 0.15, (ZB + ZS) / 2), (0.55, 0.3, ZS - ZB), P['basalt_lt'], col=True)
# mor bezler (arka duvar, kemer araları) + duvar dibi ışık şeridi
for i, x in enumerate((-1.2, 1.2)):
    c = A.cloth(root, "pcloth%d" % i, 1.6, 1.9, 4, 4, [P['purple']], origin=(x, RY1 - 0.06, ZB + 2.6), thick=0.006)
    an.sheet("pc%d" % i, c, (x - 0.8, RY1 - 0.06, ZB + 2.6), (x + 0.8, RY1 - 0.06, ZB + 2.6), 1.9, cols=2, nseg=3, amp=3.0, k=1, lag=0.5, col_lag=0.6 + i)
    PH.beam(root, "pc_rod%d" % i, (x - 0.9, RY1 - 0.06, ZB + 2.62), (x + 0.9, RY1 - 0.06, ZB + 2.62), 0.04, 0.04, P['wood_dk'])
for nm, a, b in (("b", (RX0 + 0.1, RY1 - 0.04), (RX1 - 0.1, RY1 - 0.04)), ("f", (RX0 + 0.1, RY0 + 0.04), (RX1 - 0.1, RY0 + 0.04)),
                 ("r", (RX1 - 0.04, RY0 + 0.1), (RX1 - 0.04, RY1 - 0.1))):
    PH.beam(root, "glow_" + nm, (a[0], a[1], ZB + 0.06), (b[0], b[1], ZB + 0.06), 0.03, 0.03, P['glow_low'])
# oda içi: değirmen milinin taş yatağı + çuvallar
for i in range(4):
    K.box(root, "sack%d" % i, (2.8 - (i % 2) * 0.7, 2.2 + (i // 2) * 0.6, ZB + 0.3), (0.6, 0.5, 0.6), P['adobe_dk'], col=True)
# ---------------------------------------------------------------- batı yarma + merdiven (güneyden kuzeye iner)
SXc = -6.3
TW = 1.4
trench_y0 = 7.9 - (22 * 0.34 + 2.4)
st = RK.stairs(root, "st", (SXc, 7.9), 180, 1.2, ZB, 0.0, P, kind='stone', rails=(True, True), fill=ZB)
print("STAIR", st['end'], trench_y0)
LY0, LY1 = 7.9, 9.4
RK.block(root, "bot_land", -7.0, RX0, LY0 - 2.9, LY1, ZB - 0.3, ZB, P['basalt'], col=True)
for nm, a0, a1, b0, b1 in (("w", -7.4, -7.0, trench_y0 - 0.2, LY1 + 0.4), ("n", -7.4, RX0, LY1, LY1 + 0.4), ("e", -5.6, -5.2, trench_y0 - 0.2, LY0 - 2.9)):
    RK.block(root, "tr_" + nm, a0, a1, b0, b1, ZB, 0.0, P['basalt'])
RK.block(root, "tr_e2", -5.6, RX0 - 0.5, LY0 - 1.6, LY0 - 1.0, ZB, 0.0, P['basalt'])
RK.block(root, "corr_roof", -5.6, RX0 - 0.5, LY0 - 1.0, LY1, ZB + 2.5, 0.0, P['earth'])   # toprak tavan (geçit)
for k in range(9):      # bazalt kemer (kapı) taşları
    a = math.pi * k / 8
    K.box(root, "door_v%d" % k, (RX0 - 0.55, 5.6 + 0.75 * math.cos(a), ZB + 1.55 + 0.75 * math.sin(a)), (0.2, 0.28, 0.24), P['basalt_lt'], rot=(-a + math.pi / 2, 0, 0))
RK.rail(root, "tr_rl_w", [(-7.2, trench_y0, 0.0), (-7.2, LY1 + 0.2, 0.0), (RX0 - 0.5, LY1 + 0.2, 0.0)], P, h=1.1)
RK.rail(root, "tr_rl_e", [(-5.4, trench_y0, 0.0), (-5.4, LY0 - 1.3, 0.0)], P, h=1.1)
S.plant(root, NAME, "flora_saz_A", (-8.5, 3.0, 0.0), scale=0.9)

PH.ground_at(-3.8)
S.ctx_ground(cx, -40, 40, -40, 40, [(-7.4, -5.2, trench_y0 - 0.2, LY1 + 0.4), (X0 - T / 2, X1 + T / 2, Y0 - T / 2, Y1 + T / 2), (CX - 0.85, CX + 0.85, -3.0, 9.5)])
RK.figure(cx, "fig_door", 1.4, -0.8, 0.0)
RK.figure(cx, "fig_room", 0.0, 4.0, ZB)
RK.figure(cx, "fig_stair", -6.3, 5.0, -1.5)
RK.finish(root, NAME, an, view=(35, 22), zoom=0.85, details=(
    ("detail_wheel", (12.0, -2.0, 2.5), (CX, 4.0, 0.8), 32),
))
# kesit görüntüsü: zemin kaldırıldıktan sonra yer altı oda + merdiven
from mathutils import Vector as _V
for o in root.children_recursive:
    if o.type != 'MESH':
        continue
    zs = [(o.matrix_world @ _V(c)).z for c in o.bound_box]
    if min(zs) > -0.6 or o.name.startswith(("r_ceil", "floor", "r_wf", "corr_roof", "tr_e")):
        o.hide_render = True
for o in bpy.data.objects:
    if o.name.startswith("_ctx_g"):
        o.hide_render = True
RK.detail_shot(root, NAME, "cutaway", (6.0, -7.0, 3.0), (-2.0, 5.0, -2.6), lens=24)
