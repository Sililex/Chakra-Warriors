"""TAKI ev tipi A — cities2: "İki gövdeli kök üstüne oturan 7×10 teraslar, çatal kirişler, gül kiremit."
Kaynak: refs/villages_small/taki (Takigakure Head Residence: gül / pembe kiremitli dik beşik çatı, üçgen çatı penceresi,
ahşap veranda korkuluğu, saçakta yeşil halat süsü; Takigakure.png: köy dev ağaç kökleri üstünde).
Düzen: iki dev kök gövdesi (içe aktarılan flora_dev_kok A + B, Y boyunca kemerli, x = -2,2 / +2,2) -> her kökün sırtına
ışınla ölçülmüş noktalarda dikme (ayağı köke oturur) -> dikme başında ÇATAL (V) kiriş -> dört boylama kiriş -> 7 x 10
teras (+4,6). Teras üstünde 6 x 6 ahşap ev (duvar 2,7), 52° gül kiremit beşik çatı, önde üçgen çatı penceresi; terasın önü
1,8 m açık veranda. Çıkış: doğuda U dönüşlü 3 kollu ahşap merdiven (29 rıht 0,159; kollar 10/10/9, sahanlıklar dikmeli)
+ 4,6 m bağlantı sahanlığı. Tüm teras kenarında 1,1 m korkuluk; teras ayrı yürüme çarpışması.
Hareket: saçakta yeşil halat (iki kol), kapı perdesi, veranda feneri.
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

NAME = "taki_root_house_a"
K.reset()
root = K.root(NAME)
P = S.pal('taki')
an = KK.Anim(root, NAME)
cx = RK.ctx(NAME)

# ---------------------------------------------------------------- iki kök gövdesi
roots = []
for i, (x, prop) in enumerate(((-2.2, "flora_dev_kok_A"), (2.2, "flora_dev_kok_B"))):
    h, objs = RK.import_prop(root, NAME, prop, (x, 0.0, 0.0), rot_z=math.pi / 2 + (0.05 if i else -0.04), scale=0.62, drop=(prop + "_lod1",))
    roots += [o for o in objs if o.type == 'MESH' and not o.name.endswith("colonly")]
bpy.context.view_layer.update()
DZ = 5.0
DX0, DX1, DY0, DY1 = -3.5, 3.5, -5.0, 5.0
# ---------------------------------------------------------------- dikmeler köke oturur + çatal kirişler
GX = (-3.2, -1.2, 1.2, 3.2)       # boylama kirişleri
for i, x in enumerate((-2.2, 2.2)):
    for j, y in enumerate((-3.6, -1.2, 1.2, 3.6)):
        zr = S.ray_down(roots, x, y)
        if zr is None:
            continue
        if zr > DZ - 1.0:      # kök sırtı yüksek: kirişler doğrudan köke oturur (semer takozu)
            for gx in (GX[0], GX[1]) if x < 0 else (GX[2], GX[3]):
                zg = S.ray_down(roots, gx, y) or zr
                zg = min(zg, zr)
                K.box(root, "saddle%d_%d_%d" % (i, j, int(gx * 10)), (gx, y, (zg - 0.15 + DZ - 0.48) / 2), (0.3, 0.5, DZ - 0.48 - zg + 0.15), P['wood_dk'], col=True)
            print("SADDLE", x, y, round(zr, 2)); continue
        print("POST", x, y, round(zr, 2))
        top = DZ - 1.25
        K.box(root, "post%d_%d" % (i, j), (x, y, (zr - 0.25 + top) / 2), (0.3, 0.3, top - zr + 0.25), P['wood_dk'], col=True)
        K.box(root, "shoe%d_%d" % (i, j), (x, y, zr + 0.05), (0.5, 0.5, 0.2), P['wood_dk'])
        for gx in (GX[0], GX[1]) if x < 0 else (GX[2], GX[3]):
            PH.beam(root, "fork%d_%d_%d" % (i, j, int(gx * 10)), (x, y, top - 0.05), (gx, y, DZ - 0.42), 0.2, 0.22, P['wood_dk'], col=True)
for k, gx in enumerate(GX):
    PH.beam(root, "girder%d" % k, (gx, DY0, DZ - 0.33), (gx, DY1, DZ - 0.33), 0.22, 0.3, P['wood_dk'])
# döşeme: enine kalaslar
for i in range(int((DY1 - DY0) / 0.3)):
    y = DY0 + 0.15 + i * 0.3
    K.box(root, "deck%d" % i, (0.0, y, DZ - 0.06), (DX1 - DX0, 0.28, 0.12), P['wood'] if i % 2 else P['wood_lt'])
S.walk_col(root, "deck", DX0, DX1, DY0, DY1, DZ)
# ---------------------------------------------------------------- ev 6 x 6 (terasın arkası), veranda önde
HX0, HX1, HY0, HY1 = -3.0, 3.0, -1.2, 4.8
ZW = DZ + 2.7
T = 0.18
door = (-0.55, 0.55, DZ, DZ + 2.0)
wins = [(-2.3, -1.2, DZ + 0.9, DZ + 1.9), (1.2, 2.3, DZ + 0.9, DZ + 1.9)]
RK.wall(root, "wf", HX0, HX1, HY0 - T / 2, HY0 + T / 2, DZ, ZW, P['wood'], holes=[door] + wins)
RK.wall(root, "wb", HX0, HX1, HY1 - T / 2, HY1 + T / 2, DZ, ZW, P['wood'], holes=[(-0.6, 0.6, DZ + 1.0, DZ + 1.8)])
RK.wall(root, "wl", HX0 - T / 2, HX0 + T / 2, HY0, HY1, DZ, ZW, P['wood'], holes=[(1.2, 2.4, DZ + 0.9, DZ + 1.9)])
RK.wall(root, "wr", HX1 - T / 2, HX1 + T / 2, HY0, HY1, DZ, ZW, P['wood'], holes=[(1.2, 2.4, DZ + 0.9, DZ + 1.9)])
for i in range(8):     # dikey tahta derz çıtaları
    x = HX0 + 0.4 + i * 0.75
    if -0.7 < x < 0.7:
        continue
    K.box(root, "batten%d" % i, (x, HY0 - T / 2 - 0.02, (DZ + ZW) / 2), (0.06, 0.04, ZW - DZ), P['wood_dk'])
for i, (x, y) in enumerate(((HX0, HY0), (HX1, HY0), (HX0, HY1), (HX1, HY1))):
    K.box(root, "cp%d" % i, (x, y, (DZ + ZW) / 2), (0.24, 0.24, ZW - DZ), P['wood_dk'])
RK.door_frame(root, "df", 0.0, HY0, DZ, 1.1, 2.0, P)
K.box(root, "door", (0.0, HY0 + 0.03, DZ + 1.0), (1.05, 0.05, 1.98), P['wood_dk'])
S.threshold(root, "thr", 0.0, HY0 - T / 2 - 0.12, DZ, 1.1, P, ground=DZ)
for i, (a, b, c_, d_) in enumerate(wins):
    S.window(root, "wf%d" % i, 'X', (a + b) / 2, HY0 - T / 2, c_, b - a, d_ - c_, P, bars=2, hbars=1)
S.window(root, "wb0", 'X', 0.0, HY1 + T / 2, DZ + 1.0, 1.2, 0.8, P, out=1, bars=2)
S.window(root, "wl0", 'Y', 1.8, HX0 - T / 2, DZ + 0.9, 1.2, 1.0, P, bars=2, hbars=1)
S.window(root, "wr0", 'Y', 1.8, HX1 + T / 2, DZ + 0.9, 1.2, 1.0, P, out=1, bars=2, hbars=1)
# gül kiremit beşik çatı (mahya Y boyunca: alınlar önde / arkada) + üçgen çatı penceresi
PITCH = 52
zr = RK.roof(root, "roof", HX0, HX1, HY0, HY1, ZW, P, axis='Y', pitch=PITCH, ov=0.7)
rise = ((HX1 - HX0) / 2) * math.tan(math.radians(PITCH))
for yy in (HY0, HY1):
    RK.gable_wall(root, "gab%d" % int(yy * 10), HX0, HX1, yy, ZW, rise, P['wood_lt'], t=0.18, axis='X')
K.box(root, "gwin_g", (0.0, HY0 - 0.12, ZW + rise * 0.4), (0.9, 0.04, 0.9), P['paper'], rot=(0, math.radians(45), 0))
K.box(root, "gwin_f", (0.0, HY0 - 0.1, ZW + rise * 0.4), (1.15, 0.06, 1.15), P['wood_dk'], rot=(0, math.radians(45), 0))
# saçakta yeşil halat süsü (ref): iki kol, sarkık, salınır
t = math.tan(math.radians(PITCH))
for s in (-1, 1):
    xe = s * ((HX1 - HX0) / 2 + 0.7)
    ze = ZW - 0.7 * t - 0.1
    a = Vector((xe, HY0 - 0.7, ze)); b = Vector((xe, HY1 + 0.7, ze))
    rope, pts = A.sag_rope(root, "grope%d" % s, a, b, 0.45, 0.06, P['rope_g'], n=14, segs=6)
    an.strand("grope%d" % s, rope, pts, nb=4, amp=3.0, k=1, lag=0.6, phase=s * 0.8, axis_mix=0.3)
cur = A.cloth(root, "noren", 1.05, 0.6, 4, 2, [P['cloth_b']], origin=(0.0, HY0 - T / 2 - 0.07, DZ + 1.98), thick=0.006)
an.sheet("nor", cur, (-0.525, HY0 - T / 2 - 0.07, DZ + 1.98), (0.525, HY0 - T / 2 - 0.07, DZ + 1.98), 0.6, cols=2, nseg=2, amp=8.0, k=1, lag=0.5)
KK.hang_lantern(an, root, "lan", (2.4, HY0 - 0.55, ZW - 0.35), P, r=0.15, h=0.4, phase=0.4)
PH.beam(root, "lan_arm", (2.4, HY0, ZW - 0.3), (2.4, HY0 - 0.6, ZW - 0.3), 0.05, 0.05, P['wood_dk'])
# ---------------------------------------------------------------- merdiven (doğu, U dönüş) + bağlantı sahanlığı
SX, SY, SW = 4.35, -4.6, 1.2
st = RK.stairs(root, "st", (SX, SY), 0, SW, 0.0, DZ, P, kind='wood', turn='U', rails=(True, True), max_n=11)
ex, ey, ez = st['end']
print("STAIR_END", st['end'])
PX0, PX1, PY0, PY1 = DX1, ex + SW / 2, ey, ey + 1.8
RK.block(root, "plat", PX0, PX1, PY0, PY1, DZ - 0.14, DZ, P['wood'], col=True)
S.walk_col(root, "plat", PX0, PX1, PY0, PY1, DZ)
for i, (x, y) in enumerate(((PX1 - 0.1, PY1 - 0.1), (PX1 - 0.1, PY0 + 0.1), (DX1 + 0.6, PY1 - 0.1))):
    K.box(root, "pl_post%d" % i, (x, y, DZ / 2), (0.2, 0.2, DZ), P['wood_dk'], col=True)
# sahanlık dikmeleri (U sahanlıkları havada kalmasın)
for i, r in enumerate(st['runs'][:-1]):
    o = Vector(r['origin']); yw = r['yaw']
    fwd = Vector((-math.sin(yw), math.cos(yw), 0)); rgt = Vector((math.cos(yw), math.sin(yw), 0))
    endp = o + fwd * r['run'] + Vector((0, 0, r['rise']))
    for q in (endp + fwd * (SW - 0.1) + rgt * (-SW / 2 + 0.1), endp + fwd * (SW - 0.1) + rgt * (SW * 1.5 + 0.05)):
        K.box(root, "ld_post%d_%d" % (i, int(q.x * 10)), (q.x, q.y, endp.z / 2), (0.16, 0.16, endp.z), P['wood_dk'], col=True)
RK.rail(root, "pl_rl", [(DX1 + 0.05, PY1 - 0.05, DZ), (PX1 - 0.05, PY1 - 0.05, DZ), (PX1 - 0.05, PY0 + 0.05, DZ)], P, h=1.1)
# teras korkulukları (merdiven bağlantısı açık)
RK.rail(root, "rl_a", [(DX1 - 0.05, PY0, DZ), (DX1 - 0.05, DY0 + 0.05, DZ), (DX0 + 0.05, DY0 + 0.05, DZ), (DX0 + 0.05, DY1 - 0.05, DZ),
                       (DX1 - 0.05, DY1 - 0.05, DZ), (DX1 - 0.05, PY1, DZ)], P, h=1.1)
S.plant(root, NAME, "flora_egrelti_A", (-4.5, -3.0, 0.0), scale=0.9)
S.plant(root, NAME, "flora_yosun_A", (0.0, -6.5, 0.0), scale=1.0)

RK.figure(cx, "fig_gnd", 3.3, -6.0, 0.0)
RK.figure(cx, "fig_deck", -1.8, -3.6, DZ)
RK.finish(root, NAME, an, view=(30, 16), zoom=0.85, details=(
    ("detail_roots", (-9.0, -9.0, 3.0), (0.0, 0.0, 3.0), 28),
    ("detail_stairs", (12.0, -9.0, 4.0), (5.5, -2.5, 2.5), 30),
))
