"""Kırsal kit: ONSEN (kaplıca) — kit.csv: kotlar 0 / 0,96 / 3,36; "Alt taş giriş, orta örtülü seki, üstte kaynak. İki kademedeki su
ayrı düzlem." Model: "10x7 havuz; 5x4 değiştirme kulübesi, fırçalı döşeme, kireçli dış dudak."
Kot noktaları: L0 (0, -9, 0) taş giriş; L1 (6, 0, 0,96) örtülü seki (6 rıht, 0,16); L2 (-3, 6, 3,36) kaynak sekisi (15 rıht = 8 + 2,4 + 7).
Düzen: önde taş döşemeli giriş; 6 rıhtla 0,96 sekiye çıkılır; sağda saçakla örtülü fırçalı ahşap döşeme (bank, havlu askısı)
ve arkasında 5x4 değiştirme kulübesi (kapı perdeli); solda 10x7 havuz (su yüzeyi 0,71; kireçli beyaz dış dudak, içe inen
3 basamak); havuzun solundan 15 rıhtlı taş merdiven 3,36'daki kaynak sekisine; orada taşla çevrili kaynak gözü (ayrı su
düzlemi, 3,21) ve kaynaktan çıkan bambu oluk havuza damlatır. Buhar / duman yok.
Hareket: iki havuz yüzeyi ayrı ayrı hafif dalgalanır, oluktan damlalar düşer, kapı perdesi ve havlular dalgalanır, saçak feneri sallanır.
Varyant: orman (temel) / kaya (kaba kaya dudak, arduvaz, taş kulübe) / kiyi (tuzla ağarmış ahşap, mor kiremit).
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

V = RK.variant('orman')
NAME = RK.asset_name("onsen", V, 'orman')
K.reset()
root = K.root(NAME)
P = RK.pal(V)
d = K.mat("M_water_drop", (0.62, 0.86, 0.94), rough=0.05)
d.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = 0.85
d.surface_render_method = 'BLENDED'
P['drop'] = d
an = KK.Anim(root, NAME)
cx = RK.ctx(NAME)
ROCK, COAST = V == 'kaya', V == 'kiyi'
Z1, Z2 = 0.96, 3.36
WZ1, WZ2 = Z1 - 0.25, Z2 - 0.15

# ---------------------------------------------------------------- orta seki (0,96) havuz boşluklu
MX0, MX1, MY0, MY1 = -6.8, 11.8, -6.5, 3.5
PX0, PX1, PY0, PY1 = -4.0, 6.0, -5.2, 1.8          # havuz 10 x 7
tm = P['stone']
RK.block(root, "m_front", MX0, MX1, MY0, PY0, 0.0, Z1, tm)
RK.block(root, "m_back", MX0, MX1, PY1, MY1, 0.0, Z1, tm)
RK.block(root, "m_left", MX0, PX0, PY0, PY1, 0.0, Z1, tm)
RK.block(root, "m_right", PX1, MX1, PY0, PY1, 0.0, Z1, tm)
RK.block(root, "pool_floor", PX0, PX1, PY0, PY1, 0.0, 0.16, P['stone_dk'])
RK.stone_face(root, "mf", (MX0, MY0), (MX1, MY0), 0.0, Z1, P['stone'], P['stone_dk'], out=(0, -1), seed=1, bw=1.3, bh=0.48)
RK.stone_face(root, "mfl", (MX0, MY0), (MX0, MY1), 0.0, Z1, P['stone'], P['stone_dk'], out=(-1, 0), seed=2, bw=1.3, bh=0.48)
# kireçli dış dudak (havuz çevresinde beyaz, ıslak ince kenar) — kaya varyantında kaba kaya dudak
if ROCK:
    rnd = random.Random(3)
    k = 0
    for (a, b) in (((PX0, PY0), (PX1, PY0)), ((PX1, PY0), (PX1, PY1)), ((PX1, PY1), (PX0, PY1)), ((PX0, PY1), (PX0, PY0))):
        a = Vector(a); b = Vector(b); L = (b - a).length; n = int(L / 0.9)
        for i in range(n):
            p = a + (b - a) * ((i + 0.5) / n)
            RK.rock(root, "lip%d" % k, (p.x, p.y, Z1 - 0.05), rnd.uniform(0.35, 0.5), P['stone_dk'] if k % 3 else P['stone'], seed=k, flat=0.55)
            k += 1
else:
    for i, (x0, x1, y0, y1) in enumerate(((PX0 - 0.35, PX1 + 0.35, PY0 - 0.35, PY0), (PX0 - 0.35, PX1 + 0.35, PY1, PY1 + 0.35),
                                          (PX0 - 0.35, PX0, PY0, PY1), (PX1, PX1 + 0.35, PY0, PY1))):
        RK.block(root, "lip%d" % i, x0, x1, y0, y1, Z1 - 0.02, Z1 + 0.12, P['lime'])
    K.box(root, "lip_wet", ((PX0 + PX1) / 2, PY0 + 0.02, WZ1 + 0.1), (PX1 - PX0, 0.04, 0.16), P['stone_dk'])
# havuza inen 3 basamak (sağ ön köşe), havuz suyu (dalgalanır)
RK.stairs(root, "st_pool", (PX1 - 0.65, PY0 + 5 * 0.34), 180, 1.0, 0.16, Z1, P, kind='stone', fill=0.16, rails=(False, False))
for j in range(3):
    K.box(root, "seat_ledge%d" % j, (PX0 + 0.25, -3.5 + j * 1.8, 0.4), (0.5, 1.6, 0.48), P['stone'], col=True)
bm = bmesh.new()
nx, ny = 10, 7
vs = [[bm.verts.new((PX0 + (PX1 - PX0) * i / nx, PY0 + (PY1 - PY0) * j / ny, WZ1)) for i in range(nx + 1)] for j in range(ny + 1)]
for j in range(ny):
    for i in range(nx):
        bm.faces.new([vs[j][i], vs[j][i + 1], vs[j + 1][i + 1], vs[j + 1][i]])
water1 = K.mesh_obj(root, "water_main", bm, P['water'])
RK.ripple(an, "rp1", water1, PX0, PX1, PY0, PY1, WZ1, nx=3, ny=2, amp=0.018, k=1)

# ---------------------------------------------------------------- giriş (0) + 6 rıht
RK.block(root, "entry", 4.4, 11.4, -12.0, MY0 - 6 * 0.34, 0.0, 0.05, P['stone'])
rnd = random.Random(8)
for i in range(10):
    K.box(root, "flag%d" % i, (rnd.uniform(5.0, 10.8), rnd.uniform(-11.6, -9.0), 0.055), (rnd.uniform(0.5, 0.9), rnd.uniform(0.4, 0.7), 0.02), P['stone_dk'], rot=(0, 0, rnd.uniform(0, 1)))
RK.stairs(root, "st_in", (8.4, MY0 - 6 * 0.34), 0, 2.4, 0.0, Z1, P, kind='stone', rails=(True, True))
for s in (-1, 1):   # giriş kapı dikmeleri
    K.box(root, "gate_p%d" % s, (8.4 + s * 1.5, -11.0, 1.2), (0.2, 0.2, 2.4), P['wood_dk'], col=True)
PH.beam(root, "gate_b", (6.6, -11.0, 2.35), (10.2, -11.0, 2.35), 0.16, 0.2, P['wood_dk'])
K.box(root, "gate_sign", (8.4, -11.08, 2.05), (1.2, 0.06, 0.4), P['wood_lt'])
K.box(root, "gate_sign_i", (8.4, -11.12, 2.05), (0.7, 0.01, 0.18), P['black'])

# ---------------------------------------------------------------- örtülü seki (fırçalı döşeme) + değiştirme kulübesi 5 x 4
CX0, CX1 = 6.8, 11.8
HY0, HY1 = -0.5, 3.5
for i in range(int((HY0 - MY0) / 0.3)):
    y = MY0 + 0.15 + i * 0.3
    K.box(root, "deck%d" % i, ((CX0 + CX1) / 2, y, Z1 + 0.02), (CX1 - CX0, 0.27, 0.04), P['wood_lt'] if i % 2 else P['wood'])
for i, (x, y) in enumerate(((CX0, MY0 + 0.2), (CX1 - 0.1, MY0 + 0.2), (CX0, HY0 - 0.3), (CX1 - 0.1, HY0 - 0.3))):
    RK.frame_post(root, "cv_p%d" % i, x, y, Z1, Z1 + 2.7, P, s=0.18)
pitch = 18 if ROCK else 26
kind = 'slate' if ROCK else 'tile'
RK.roof(root, "cv_roof", CX0, CX1, MY0 + 0.2, HY1, Z1 + 2.7, P, axis='Y', pitch=pitch, ov=0.5, kind=kind)
# kulübe
hm = P['stone'] if ROCK else (P['wood'] if COAST else P['plaster'])
RK.wall(root, "hut_f", CX0, CX1, HY0 - 0.1, HY0 + 0.1, Z1, Z1 + 2.6, hm, holes=[(8.7, 9.9, Z1, Z1 + 2.0)])
RK.block(root, "hut_b", CX0, CX1, HY1 - 0.1, HY1 + 0.1, Z1, Z1 + 2.6, hm)
RK.block(root, "hut_l", CX0 - 0.1, CX0 + 0.1, HY0, HY1, Z1, Z1 + 2.6, hm)
RK.block(root, "hut_r", CX1 - 0.1, CX1 + 0.1, HY0, HY1, Z1, Z1 + 2.6, hm)
RK.door_frame(root, "hut_df", 9.3, HY0, Z1, 1.2, 2.0, P)
rise = ((CX1 - CX0) / 2) * math.tan(math.radians(pitch))
RK.gable_wall(root, "hut_gab", CX0, CX1, HY1, Z1 + 2.7, rise, hm, t=0.2, axis='X')
cur = A.cloth(root, "hut_noren", 1.15, 1.0, 4, 3, [P['cloth_b']], origin=(9.3, HY0 - 0.16, Z1 + 1.98), thick=0.006)
an.sheet("nor", cur, (8.725, HY0 - 0.16, Z1 + 1.98), (9.875, HY0 - 0.16, Z1 + 1.98), 1.0, cols=2, nseg=3, amp=7.0, k=1, lag=0.5)
K.box(root, "nor_mark", (9.3, HY0 - 0.17, Z1 + 1.55), (0.3, 0.008, 0.3), P['paper'])
# bank + havlu askısı (havlular dalgalanır) + saçak feneri
K.box(root, "bench", (CX1 - 0.5, -3.4, Z1 + 0.42), (0.45, 2.4, 0.08), P['wood'], col=True)
for s in (-1, 1):
    K.box(root, "bench_l%d" % s, (CX1 - 0.5, -3.4 + s * 1.0, Z1 + 0.2), (0.4, 0.08, 0.4), P['wood_dk'])
for s in (-1, 1):
    K.box(root, "tr_p%d" % s, (CX0 + 0.5 + s * 0.8, -5.6, Z1 + 0.75), (0.06, 0.06, 1.5), P['wood_dk'], col=True)
PH.beam(root, "tr_bar", (CX0 - 0.35, -5.6, Z1 + 1.45), (CX0 + 1.35, -5.6, Z1 + 1.45), 0.04, 0.04, P['wood_dk'])
for i, x in enumerate((CX0 + 0.1, CX0 + 0.85)):
    tw = A.cloth(root, "towel%d" % i, 0.5, 0.75, 2, 4, [P['cloth_a'] if i else P['cloth_c']], origin=(x, -5.6, Z1 + 1.42), thick=0.006)
    an.sheet("tw%d" % i, tw, (x - 0.25, -5.6, Z1 + 1.42), (x + 0.25, -5.6, Z1 + 1.42), 0.75, cols=2, nseg=3, amp=7.0, k=1, lag=0.6, col_lag=0.4 + i)
PH.beam(root, "cv_tie", (CX0, MY0 + 0.2, Z1 + 2.6), (CX1 - 0.1, MY0 + 0.2, Z1 + 2.6), 0.14, 0.16, P['wood_dk'])
KK.hang_lantern(an, root, "cv_lan", ((CX0 + CX1) / 2, MY0 + 0.2, Z1 + 2.52), P, r=0.16, h=0.42, phase=0.3)
# kova + tabure (yıkanma köşesi, havuz kenarı)
for i in range(2):
    K.cyl(root, "stool%d" % i, (6.4 + i * 0.0, -4.6 + i * 1.0, Z1 + 0.15), 0.16, 0.3, P['wood_lt'], segs=8, col=True)
    A.lathe(root, "pail%d" % i, [(0.1, 0.0), (0.13, 0.18), (0.0, 0.02)], P['wood'], segs=8, center=(6.4, -4.6 + i * 1.0 + 0.0, Z1 + 0.3))

# ---------------------------------------------------------------- kaynak sekisi (3,36) + 15 rıht (sol)
UX0, UX1, UY0, UY1 = -7.6, 1.2, MY1, 10.5
RK.block(root, "up", UX0, UX1, UY0, UY1, 0.0, Z2, P['stone_dk'])
RK.stone_face(root, "uf", (UX0, UY0), (UX1, UY0), Z1, Z2, P['stone'], P['stone_dk'], out=(0, -1), seed=4, bw=1.4, bh=0.6)
RK.stairs(root, "st_up", (-5.5, UY0 - (8 * 0.34 + 2.4 + 7 * 0.34)), 0, 1.6, Z1, Z2, P, kind='stone', fill=0.0, rails=(True, True))
RK.rail(root, "up_rl_a", [(UX0 + 0.08, UY0 + 0.08, Z2), (-6.35, UY0 + 0.08, Z2)], P)
RK.rail(root, "up_rl_b", [(-4.65, UY0 + 0.08, Z2), (UX1 - 0.08, UY0 + 0.08, Z2), (UX1 - 0.08, UY1 - 0.08, Z2)], P)
# kaynak gözü: kayalarla çevrili ayrı su düzlemi
SPX, SPY, SPR = -3.0, 7.2, 1.7
K.cyl(root, "spring_bed", (SPX, SPY, Z2 - 0.25), SPR, 0.2, P['stone_dk'], segs=16)
for i in range(11):
    a = 2 * math.pi * i / 11
    RK.rock(root, "srk%d" % i, (SPX + (SPR + 0.15) * math.cos(a), SPY + (SPR + 0.15) * math.sin(a), Z2 - 0.1), 0.38 + 0.08 * (i % 3), P['stone'] if i % 2 else P['stone_dk'], seed=50 + i, flat=0.6)
RK.rock(root, "src_rock", (SPX - 0.6, SPY + 1.9, Z2), 1.1, P['stone_dk'], seed=77, flat=0.9)
bm = bmesh.new()
bmesh.ops.create_circle(bm, cap_ends=True, segments=16, radius=SPR)
bmesh.ops.triangulate(bm, faces=bm.faces[:])
bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=1, use_grid_fill=False)
bmesh.ops.translate(bm, vec=(SPX, SPY, WZ2), verts=bm.verts)
water2 = K.mesh_obj(root, "water_spring", bm, P['water'])
RK.ripple(an, "rp2", water2, SPX - SPR, SPX + SPR, SPY - SPR, SPY + SPR, WZ2, nx=2, ny=2, amp=0.012, k=2)
# taş oluk kaynaktan seki kenarına, oradan bambu oluk havuzun üstüne
K.box(root, "chan", (-2.0, (SPY - SPR + UY0) / 2, Z2 - 0.05), (0.35, SPY - SPR - UY0 + 0.3, 0.12), P['stone'])
K.box(root, "chan_w", (-2.0, (SPY - SPR + UY0) / 2, Z2 + 0.02), (0.2, SPY - SPR - UY0 + 0.3, 0.02), P['water'])
mouth = Vector((-2.0, PY1 - 0.5, Z2 - 0.45))
PH.pipe(root, "kakei", (-2.0, UY0 + 0.3, Z2 - 0.05), tuple(mouth), 0.06, P['thatch'] if not COAST else P['wood_lt'], segs=8)
for s in (-1, 1):
    PH.pipe(root, "kakei_leg%d" % s, (-2.0 + s * 0.25, PY1 + 0.25, Z1 + 0.12), (-2.0, PY1 - 0.1, Z2 - 0.3), 0.03, P['wood_dk'], segs=5)
dr = KK.Drips(an, P, name="drip")
dr.add(tuple(mouth + Vector((0, -0.05, -0.05))), WZ1, n=2, k=2, phase=0.0, r=0.035)
# arka bambu çit (havuz ile seki arası mahremiyet) — seyrek, gerçek bambu sırıklar
for i in range(14):
    x = MX0 + 0.3 + i * 0.5
    if -6.3 < x < -4.6:
        continue
    K.cyl(root, "fence%d" % i, (x, MY0 + 0.15, Z1 + 0.9), 0.04, 1.8, P['thatch'], segs=6)
for z in (0.5, 1.5):
    PH.beam(root, "fence_r%d" % int(z * 10), (MX0 + 0.2, MY0 + 0.15, Z1 + z), (MX0 + 0.3 + 13 * 0.5, MY0 + 0.15, Z1 + z), 0.05, 0.05, P['wood_dk'])
RK.colonly_box(root, "fence_c", (MX0 + 0.3 + 3.25, MY0 + 0.15, Z1 + 0.9), (6.7, 0.12, 1.8))
if V == 'orman':
    RK.bush(root, "bush0", (0.0, 9.5, Z2), 0.9, P, seed=2)
    m_maple = K.mat("M_foliage_maple", (0.82, 0.32, 0.14), rough=0.95)
    K.cyl(root, "maple_t", (0.2, 8.8, Z2 + 1.3), 0.14, 2.6, P['wood_dk'], segs=8, col=True)
    RK.rock(root, "maple_c", (0.2, 8.8, Z2 + 2.6), 1.3, m_maple, seed=9, flat=0.7, col=False)

RK.figure(cx, "fig_entry", 6.0, -9.0, 0.0)
RK.figure(cx, "fig_cov", 8.0, -2.0, Z1)
RK.figure(cx, "fig_spring", -0.8, 5.0, Z2)
RK.figure(cx, "fig_pool", 3.5, -3.0, 0.16)
RK.finish(root, NAME, an, view=(32, 26), zoom=0.8, details=(
    ("detail_pool", (9.5, -11.0, 5.0), (0.5, -0.5, 1.0), 30),
    ("detail_spring", (6.0, 2.0, 7.0), (-3.0, 6.5, 3.3), 30),
))
