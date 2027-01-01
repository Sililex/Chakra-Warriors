"""TAKI ev tipi B — cities2: "İki gövdeli kök üstüne oturan 7×10 teraslar, çatal kirişler, gül kiremit."
A'dan farkı: iki kök gövdesi X biçiminde çaprazlanır (flora_dev_kok B, ±28°), teras kesişimin üstünde, daha alçak (+3,8);
teras üstünde 5 x 6 iki katlı dar ev (üst kat dar, sivri gül kiremit alın); ana çatı kırma-beşik (irimoya) 48°. Dikmeler
köklere ışınla oturur, başlarında çatal (Y) payandalar. Çıkış: güneyden düz iki kollu merdiven (24 rıht 0,158; 12 + 2,4 m
sahanlık + 12), sahanlık dikmeli, iki yanda 1,1 m korkuluk. Yağmur zinciri: saçak oluğundan zincir boyunca fıçıya su
damlar (kaynak = çatı oluğu, hedef = fıçı).
Hareket: zincirden damlalar, kapı perdesi, iki yeşil halat, fener.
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

NAME = "taki_root_house_b"
K.reset()
root = K.root(NAME)
P = S.pal('taki')
d = K.mat("M_water_drop", (0.62, 0.86, 0.94), rough=0.05)
d.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = 0.85
d.surface_render_method = 'BLENDED'
P['drop'] = d
an = KK.Anim(root, NAME)
cx = RK.ctx(NAME)

roots = []
for i, a in enumerate((0.49, -0.49)):
    h, objs = RK.import_prop(root, NAME, "flora_dev_kok_B", (0.0, 0.0, -0.5), rot_z=math.pi / 2 + a, scale=0.58, drop=("flora_dev_kok_B_lod1",))
    roots += [o for o in objs if o.type == 'MESH' and not o.name.endswith("colonly")]
bpy.context.view_layer.update()
DZ = 3.8
DX0, DX1, DY0, DY1 = -3.5, 3.5, -5.0, 5.0
GX = (-3.1, -1.0, 1.0, 3.1)
posts = 0
for x in (-2.6, -1.2, 1.2, 2.6):
    for y in (-4.2, -2.0, 0.0, 2.0, 4.2):
        zr = S.ray_down(roots, x, y)
        if zr is None or zr > DZ - 0.9 or zr < 0.6:
            continue
        top = DZ - 1.1
        K.box(root, "post%d_%d" % (int(x * 10), int(y * 10)), (x, y, (zr - 0.2 + top) / 2), (0.28, 0.28, top - zr + 0.2), P['wood_dk'], col=True)
        K.box(root, "shoe%d_%d" % (int(x * 10), int(y * 10)), (x, y, zr + 0.04), (0.46, 0.46, 0.18), P['wood_dk'])
        g = min(GX, key=lambda q: abs(q - x))
        for gy in (y - 0.9, y + 0.9):      # çatal: boylama kirişi boyunca iki kol (Y)
            PH.beam(root, "fork%d_%d_%d" % (int(x * 10), int(y * 10), int(gy * 10)), (x, y, top - 0.05), (g, max(DY0 + 0.2, min(DY1 - 0.2, gy)), DZ - 0.42), 0.18, 0.2, P['wood_dk'], col=True)
        posts += 1
print("POSTS", posts)
for k, gx in enumerate(GX):
    PH.beam(root, "girder%d" % k, (gx, DY0, DZ - 0.33), (gx, DY1, DZ - 0.33), 0.22, 0.3, P['wood_dk'])
for i in range(int((DY1 - DY0) / 0.3)):
    K.box(root, "deck%d" % i, (0.0, DY0 + 0.15 + i * 0.3, DZ - 0.06), (DX1 - DX0, 0.28, 0.12), P['wood'] if i % 2 else P['wood_lt'])
S.walk_col(root, "deck", DX0, DX1, DY0, DY1, DZ)
# ---------------------------------------------------------------- ev 5 x 6, iki kat (üst kat dar)
HX0, HX1, HY0, HY1 = -2.5, 2.5, -1.0, 5.0
Z2 = DZ + 2.8
ZW = Z2 + 2.4
T = 0.18
RK.wall(root, "wf", HX0, HX1, HY0 - T / 2, HY0 + T / 2, DZ, Z2, P['wood'], holes=[(-0.55, 0.55, DZ, DZ + 2.0), (1.0, 2.0, DZ + 0.9, DZ + 1.9)])
RK.wall(root, "wb", HX0, HX1, HY1 - T / 2, HY1 + T / 2, DZ, Z2, P['wood'])
RK.wall(root, "wl", HX0 - T / 2, HX0 + T / 2, HY0, HY1, DZ, Z2, P['wood'], holes=[(1.4, 2.6, DZ + 0.9, DZ + 1.9)])
RK.wall(root, "wr", HX1 - T / 2, HX1 + T / 2, HY0, HY1, DZ, Z2, P['wood'], holes=[(1.4, 2.6, DZ + 0.9, DZ + 1.9)])
S.window(root, "wf0", 'X', 1.5, HY0 - T / 2, DZ + 0.9, 1.0, 1.0, P, bars=2, hbars=1)
S.window(root, "wl0", 'Y', 2.0, HX0 - T / 2, DZ + 0.9, 1.2, 1.0, P, bars=2, hbars=1)
S.window(root, "wr0", 'Y', 2.0, HX1 + T / 2, DZ + 0.9, 1.2, 1.0, P, out=1, bars=2, hbars=1)
RK.door_frame(root, "df", 0.0, HY0, DZ, 1.1, 2.0, P)
K.box(root, "door", (0.0, HY0 + 0.03, DZ + 1.0), (1.05, 0.05, 1.98), P['wood_dk'])
S.threshold(root, "thr", 0.0, HY0 - T / 2 - 0.12, DZ, 1.1, P, ground=DZ)
for i, (x, y) in enumerate(((HX0, HY0), (HX1, HY0), (HX0, HY1), (HX1, HY1))):
    K.box(root, "cp%d" % i, (x, y, (DZ + Z2) / 2), (0.22, 0.22, Z2 - DZ), P['wood_dk'])
# birinci kat saçağı (gül kiremit kırma) + üst kat gövdesi
P1 = 30
S.hip_roof(root, "roof1", HX0, HX1, HY0, HY1, Z2 + 0.15, P1, 0.8, P['roof'], th=0.2)
S.tile_rows(root, "tr1", HX0, HX1, HY0, HY1, Z2 + 0.15, P1, 0.8, P['roof_rib'], th=0.2, step=0.45)
UX0, UX1, UY0, UY1 = -1.6, 1.6, 0.2, 3.8
RK.block(root, "upper", UX0, UX1, UY0, UY1, Z2, ZW, P['wood_lt'])
S.window(root, "uw0", 'X', 0.0, UY0, Z2 + 0.9, 1.4, 1.0, P, bars=3, hbars=1, depth=-0.03)
S.window(root, "uw1", 'Y', 2.0, UX1, Z2 + 0.9, 1.4, 1.0, P, out=1, bars=3, depth=-0.03)
PU = 58
zr = RK.roof(root, "roof2", UX0, UX1, UY0, UY1, ZW, P, axis='Y', pitch=PU, ov=0.6)
rise = 1.6 * math.tan(math.radians(PU))
for yy in (UY0, UY1):
    RK.gable_wall(root, "gab%d" % int(yy * 10), UX0, UX1, yy, ZW, rise, P['wood'], t=0.18, axis='X')
K.box(root, "gtri", (0.0, UY0 - 0.11, ZW + rise * 0.38), (0.6, 0.04, 0.6), P['paper'], rot=(0, math.radians(45), 0))
K.cyl(root, "fin", (0.0, UY0 - 0.5, zr + 0.3), 0.06, 0.7, P['wood_dk'], segs=6)
# ---------------------------------------------------------------- yağmur zinciri: saçak oluğu -> zincir -> fıçı
t1 = math.tan(math.radians(P1))
zg = Z2 + 0.15 - 0.8 * t1 - 0.05
PH.beam(root, "gutter", (HX1 + 0.8, HY0 - 0.85, zg), (HX1 + 0.8, HY1 + 0.6, zg), 0.16, 0.12, P['wood_dk'])
cz_top = zg - 0.06
A.chain_links(root, "rchain", (HX1 + 0.8, HY0 - 0.6, cz_top), (HX1 + 0.8, HY0 - 0.6, DZ + 0.85), P['bronze'], link=0.09, r=0.01)
K.cyl(root, "rbarrel", (HX1 + 0.8, HY0 - 0.6, DZ + 0.4), 0.3, 0.8, P['wood'], segs=12, col=True)
K.cyl(root, "rbarrel_w", (HX1 + 0.8, HY0 - 0.6, DZ + 0.76), 0.27, 0.02, P['water'], segs=12)
dr = KK.Drips(an, P, name="rdrip")
dr.add((HX1 + 0.83, HY0 - 0.6, cz_top - 0.6), DZ + 0.78, n=2, k=2, phase=0.2, r=0.03)
# yeşil halatlar (birinci kat saçağı, ön yüz) + fener + perde
ze1 = Z2 + 0.15 - 0.8 * t1 - 0.08
for i, (a, b) in enumerate((((HX0 - 0.8, HY0 - 0.8, ze1), (-0.7, HY0 - 0.8, ze1)), ((0.7, HY0 - 0.8, ze1), (HX1 + 0.6, HY0 - 0.8, ze1)))):
    rope, pts = A.sag_rope(root, "grope%d" % i, a, b, 0.35, 0.06, P['rope_g'], n=10, segs=6)
    an.strand("grope%d" % i, rope, pts, nb=3, amp=3.5, k=1, lag=0.6, phase=i * 1.2, axis_mix=0.3)
KK.hang_lantern(an, root, "lan", (-1.4, HY0 - 0.5, Z2 - 0.3), P, r=0.15, h=0.4, phase=0.7)
PH.beam(root, "lan_arm", (-1.4, HY0, Z2 - 0.25), (-1.4, HY0 - 0.55, Z2 - 0.25), 0.05, 0.05, P['wood_dk'])
cur = A.cloth(root, "noren", 1.05, 0.6, 4, 2, [P['cloth_c']], origin=(0.0, HY0 - T / 2 - 0.07, DZ + 1.98), thick=0.006)
an.sheet("nor", cur, (-0.525, HY0 - T / 2 - 0.07, DZ + 1.98), (0.525, HY0 - T / 2 - 0.07, DZ + 1.98), 0.6, cols=2, nseg=2, amp=8.0, k=1, lag=0.5)
# ---------------------------------------------------------------- merdiven (güney, düz, 12 + sahanlık + 12)
SW = 1.3
run = 24 * 0.34 + 2.4
st = RK.stairs(root, "st", (-1.5, DY0 - run), 0, SW, 0.0, DZ, P, kind='wood', rails=(True, True))
print("STAIR_END", st['end'])
lr = st['runs'][0]
lz = lr['rise']; ly0 = DY0 - run + lr['run']
for s in (-1, 1):
    for yy in (ly0 + 0.1, ly0 + 2.3):
        K.box(root, "lp%d_%d" % (s, int(yy * 10)), (-1.5 + s * (SW / 2 - 0.1), yy, lz / 2), (0.16, 0.16, lz), P['wood_dk'], col=True)
    K.box(root, "tp%d" % s, (-1.5 + s * (SW / 2 - 0.1), DY0 - 0.1, DZ / 2), (0.16, 0.16, DZ), P['wood_dk'], col=True)
RK.rail(root, "rl", [(-2.2, DY0 + 0.05, DZ), (DX0 + 0.05, DY0 + 0.05, DZ), (DX0 + 0.05, DY1 - 0.05, DZ), (DX1 - 0.05, DY1 - 0.05, DZ),
                     (DX1 - 0.05, DY0 + 0.05, DZ), (-0.8, DY0 + 0.05, DZ)], P, h=1.1)
S.plant(root, NAME, "flora_egrelti_B", (3.8, -6.0, 0.0), scale=0.9)

RK.figure(cx, "fig_gnd", 0.6, -10.0, 0.0)
RK.figure(cx, "fig_deck", 2.2, -3.5, DZ)
RK.finish(root, NAME, an, view=(35, 16), zoom=0.85, details=(
    ("detail_roots", (9.0, -7.0, 2.5), (0.0, 0.0, 2.6), 28),
    ("detail_chain", (6.5, -4.5, 5.0), (HX1 + 0.8, HY0 - 0.6, DZ + 1.5), 35),
))
