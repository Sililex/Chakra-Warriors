"""Kırsal kit: TOWER (gözetleme kulesi) — kit.csv: kotlar 0 / 4,8 / 12,8; "Altta depo -> ilk vardiya -> üst seyir. 5 dönüş çifti, iç U
kol. Güvenli iniş aynı yol." Model: "7x7x15 çapraz kafes; 1,5 m kol, 1,1 m kenarlık. Görüş tarafında direk yok."
Kot noktaları: L0 (0, -5, 0) kule önü (kaide üstü 0); L1 (0, 0, 4,8) ilk vardiya katı (30 rıht); L2 (0, 0, 12,8) üst seyir (50 rıht).
Düzen: 7x7 dört köşe dikmeli, dört yüzü çapraz (X) kafesli kule. İçte sol yarıda 1,5 m kollu U merdiven: 8 kol x 10 rıht (0,16),
kollar arası 1,5 m derin U sahanlıklar (3,15 m genişlik); 0 -> 4,8 üç kol, 4,8'de vardiya katı (sağ yarı oda + arka sahanlık),
4,8 -> 12,8 beş kol (dört U sahanlık + varış = 5 dönüş çifti). Altta sağ yarıda kapılı depo. 12,8'de tam seyir katı (1,1 m
kenarlık), çatı yalnız arka köşe dikmelerine ve yan orta dikmelere oturur: ön (görüş) yüzde dikme yok. Çatının ön saçağı
altında asılı çan (sallanır) + çan ipi; çatı tepesinde flama (dalgalanır). İniş aynı merdivenden.
Varyant: orman (temel) / kaya (taş depo katı) / sicak (kırmızı vernikli ahşap, beyaz taş kaide, koyu kiremit).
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
NAME = RK.asset_name("tower", V, 'orman')
K.reset()
root = K.root(NAME)
P = RK.pal(V)
an = KK.Anim(root, NAME)
cx = RK.ctx(NAME)
ROCK, HOT = V == 'kaya', V == 'sicak'
Z1, Z2 = 4.8, 12.8
H = 7.0 / 2
mw, mwd = P['wood'], P['wood_dk']
frame_m = P['wood'] if HOT else mwd

# ---------------------------------------------------------------- kaide + köşe dikmeleri + X kafes
RK.block(root, "base", -H - 0.3, H + 0.3, -H - 0.3, H + 0.3, -0.3, 0.0, P['stone'] if not HOT else P['lime'])
for i, (x, y) in enumerate(((-H, -H), (H, -H), (-H, H), (H, H))):
    K.box(root, "post%d" % i, (x, y, (Z2 + 0.1) / 2), (0.32, 0.32, Z2 + 0.1), frame_m, col=True)
    K.box(root, "foot%d" % i, (x, y, 0.2), (0.6, 0.6, 0.4), P['stone_dk'], col=True)
LV = [0.0, Z1, 8.8, Z2]
for k, z in enumerate(LV[1:]):
    for j, (a, b) in enumerate((((-H, -H), (H, -H)), ((H, -H), (H, H)), ((H, H), (-H, H)), ((-H, H), (-H, -H)))):
        PH.beam(root, "ring%d_%d" % (k, j), (a[0], a[1], z - 0.15), (b[0], b[1], z - 0.15), 0.22, 0.3, frame_m)
faces = (((-H, -H), (H, -H), 'f'), ((H, -H), (H, H), 'r'), ((H, H), (-H, H), 'b'), ((-H, H), (-H, -H), 'l'))
for k in range(3):
    z0, z1 = LV[k] + 0.2, LV[k + 1] - 0.3
    for a, b, f in faces:
        if k == 0 and f == 'f':
            continue          # ön alt bölme: merdiven girişi + depo kapısı açık
        if ROCK and k == 0:
            continue          # taş depo katı
        a3 = Vector((a[0], a[1], 0)); b3 = Vector((b[0], b[1], 0))
        PH.beam(root, "x%d%s_a" % (k, f), a3 + Vector((0, 0, z0)), b3 + Vector((0, 0, z1)), 0.14, 0.16, frame_m)
        PH.beam(root, "x%d%s_b" % (k, f), a3 + Vector((0, 0, z1)), b3 + Vector((0, 0, z0)), 0.14, 0.16, frame_m)

# ---------------------------------------------------------------- iç U merdiven (sol yarı): 0 -> 4,8 (3 kol), 4,8 -> 12,8 (5 kol)
W = 1.5
XA = -H + 0.2 + W / 2          # +Y yönündeki kollar
YS = -1.95                     # kolların ön ucu
s1 = RK.stairs(root, "st1", (XA, YS), 0, W, 0.0, Z1, P, kind='wood', turn='U', rails=(True, True), gap=0.15, max_n=10)
e1 = s1['end']
s2 = RK.stairs(root, "st2", (XA + W + 0.15, e1[1]), 180, W, Z1, Z2, P, kind='wood', turn='U', rails=(True, True), gap=0.15, max_n=10)
e2 = s2['end']
SX1 = XA + W + 0.15 + W / 2    # merdiven boşluğu sağ kenarı (-0,05)
# ---------------------------------------------------------------- depo (altta sağ yarı)
DX0, DX1, DY0, DY1 = SX1 + 0.2, H - 0.2, -H + 0.2, H - 0.2
dm = P['stone'] if ROCK else (P['plaster'] if HOT else P['wood'])
RK.wall(root, "dep_f", DX0, DX1, DY0, DY0 + 0.15, 0.0, 3.0, dm, holes=[(1.1, 2.3, 0.0, 2.1)])
RK.block(root, "dep_b", DX0, DX1, DY1 - 0.15, DY1, 0.0, 3.0, dm)
RK.block(root, "dep_l", DX0, DX0 + 0.15, DY0, DY1, 0.0, 3.0, dm)
RK.block(root, "dep_r", DX1 - 0.15, DX1, DY0, DY1, 0.0, 3.0, dm)
RK.block(root, "dep_roof", DX0 - 0.1, DX1 + 0.1, DY0 - 0.1, DY1 + 0.1, 3.0, 3.15, mwd)
RK.door_frame(root, "dep_door", DX0 + 1.7, DY0 + 0.07, 0.0, 1.2, 2.1, P)
for i in range(3):
    K.box(root, "dep_crate%d" % i, (DX0 + 0.6 + i * 0.75, DY1 - 0.55, 0.6), (0.7, 0.7, 0.7), P['wood_lt'], col=True)
if ROCK:
    # taş depo katı: sol yarı da taş duvar (merdiven girişi önde açık)
    RK.block(root, "rk_l", -H, -H + 0.2, -H, H, 0.0, Z1 - 0.3, P['stone'])
    RK.block(root, "rk_b", -H, H, H - 0.2, H, 0.0, Z1 - 0.3, P['stone'])
    RK.block(root, "rk_r", H - 0.2, H, -H, H, 0.0, Z1 - 0.3, P['stone'])
    RK.block(root, "rk_f", 0.0, H, -H, -H + 0.2, 0.0, Z1 - 0.3, P['stone'])
    for nm, a, b, o, sd in (("rkf_l", (-H, -H), (-H, H), (-1, 0), 1), ("rkf_b", (-H, H), (H, H), (0, 1), 2), ("rkf_r", (H, -H), (H, H), (1, 0), 3)):
        RK.stone_face(root, nm, a, b, 0.0, Z1 - 0.3, P['stone'], P['stone_dk'], out=o, seed=sd, bw=1.3, bh=0.6)

# ---------------------------------------------------------------- ilk vardiya katı (4,8): sağ yarı oda + arka sahanlık
FT = 0.18
RK.block(root, "f1_room", SX1, H + 0.1, -H - 0.1, H + 0.1, Z1 - FT, Z1, mw)
RK.block(root, "f1_back", -H - 0.1, SX1, e1[1], H + 0.1, Z1 - FT, Z1, mw)
RK.rail(root, "f1_rl_well", [(SX1 + 0.06, -H + 0.2, Z1), (SX1 + 0.06, e1[1] - 0.05, Z1)], P, h=1.1)
RK.rail(root, "f1_rl_out", [(-H + 0.05, H - 0.05, Z1), (H - 0.05, H - 0.05, Z1), (H - 0.05, -H + 0.05, Z1), (SX1, -H + 0.05, Z1)], P, h=1.1)
RK.rail(root, "f1_rl_l", [(-H + 0.05, e1[1], Z1), (-H + 0.05, H - 0.05, Z1)], P, h=1.1)
# vardiya eşyası: tabure + sandık + sinyal fenerleri rafı
K.cyl(root, "f1_stool", (2.0, 0.5, Z1 + 0.22), 0.18, 0.44, P['wood_lt'], segs=8, col=True)
K.box(root, "f1_chest", (2.6, 2.4, Z1 + 0.3), (1.0, 0.6, 0.6), P['wood'], col=True)

# ---------------------------------------------------------------- üst seyir (12,8): tam döşeme, merdiven boşluğu korkuluklu
HY1 = e2[1] + 0.0
RK.block(root, "top_f", -H - 0.2, SX1, -H - 0.2, YS, Z2 - FT, Z2, mw)
RK.block(root, "top_r", SX1, H + 0.2, -H - 0.2, H + 0.2, Z2 - FT, Z2, mw)
RK.block(root, "top_b", -H - 0.2, SX1, YS + 10 * 0.34 + W, H + 0.2, Z2 - FT, Z2, mw)
YB = YS + 10 * 0.34 + W
RK.rail(root, "top_rl_well", [(-H + 0.2, YS + 0.06, Z2), (XA + W / 2 + 0.05, YS + 0.06, Z2)], P, h=1.1)
RK.rail(root, "top_rl_well2", [(-H + 0.2, YB - 0.06, Z2), (SX1 - 0.06, YB - 0.06, Z2), (SX1 - 0.06, YS + 0.1, Z2)], P, h=1.1)
RK.rail(root, "top_rl_out", [(-H - 0.12, -H - 0.12, Z2), (H + 0.12, -H - 0.12, Z2), (H + 0.12, H + 0.12, Z2), (-H - 0.12, H + 0.12, Z2), (-H - 0.12, -H - 0.12, Z2)], P, h=1.1, spacing=1.0)
# çatı: arka köşe + yan orta dikmeler (ön görüş yüzü dikmesiz), ön saçak konsollu
RZ = 15.1
for i, (x, y) in enumerate(((-H, H), (H, H), (-H, 0.0), (H, 0.0))):
    K.box(root, "rpost%d" % i, (x, y, (Z2 + RZ) / 2), (0.22, 0.22, RZ - Z2), frame_m, col=True)
for s in (-1, 1):
    PH.beam(root, "rbeam%d" % s, (s * H, H, RZ - 0.1), (s * H, -H - 0.4, RZ - 0.1), 0.2, 0.24, frame_m)
    PH.beam(root, "rstrut%d" % s, (s * H, 0.0, RZ - 1.2), (s * H, -H + 0.2, RZ - 0.15), 0.14, 0.14, frame_m)
PH.beam(root, "rbeam_f", (-H, -H - 0.3, RZ - 0.1), (H, -H - 0.3, RZ - 0.1), 0.2, 0.24, frame_m)
PH.beam(root, "rbeam_b", (-H, H, RZ - 0.1), (H, H, RZ - 0.1), 0.2, 0.24, frame_m)
pitch = 18 if ROCK else 24
RK.roof(root, "roof", -H, H, -H - 0.3, H, RZ, P, axis='X', pitch=pitch, ov=0.6, kind='slate' if ROCK else ('tile' if HOT else 'thatch'))
# çan: ön saçak kirişinden asılı (görüş yüzünün sol köşesinde), ip korkuluğa bağlı
hang = Vector((-H + 0.9, -H - 0.3, RZ - 0.22))
K.box(root, "bell_yoke", tuple(hang + Vector((0, 0, 0.06))), (0.5, 0.16, 0.1), mwd)
bell = A.lathe(root, "bell", [(0.0, -0.55), (0.34, -0.55), (0.3, -0.45), (0.26, -0.2), (0.24, 0.0), (0.14, 0.08), (0.05, 0.12)], P['bronze'], segs=14,
               center=(hang.x, hang.y, hang.z - 0.05))
clap = K.cyl(root, "bell_clapper", (hang.x, hang.y, hang.z - 0.58), 0.05, 0.12, P['iron'], segs=6)
brope = A.tube(root, "bell_rope", [hang + Vector((0, 0, -0.6 - 0.12 * i)) + Vector((0.02 * i, 0.0, 0)) for i in range(5)], 0.015, P['rope'], segs=4)
an.sway("bell", hang, [bell, clap, brope], amp=(4.0, 3.0), k=(1, 1), phase=(0.0, 1.2), length=0.6)
# flama (çatı tepesinde direk)
fz = RZ + (H + 0.3) * math.tan(math.radians(pitch)) + 0.4
K.cyl(root, "flag_pole", (H - 0.6, 0.0, fz + 0.8), 0.04, 2.0, mwd, segs=6, col=False)
fl = A.cloth(root, "flag", 1.2, 0.5, 5, 2, [P['red'] if not ROCK else P['cloth_b']], origin=(0, 0, 0), thick=0.005)
fl = A.cloth(root, "flag", 1.2, 0.5, 6, 2, [P['red'] if not ROCK else P['cloth_b']], origin=(H - 0.56 + 0.6, 0.0, fz + 1.75), thick=0.005)
fpts = [Vector((H - 0.56 + 1.2 * i / 4, 0.0, fz + 1.5)) for i in range(5)]
an.strand("flg", fl, fpts, nb=3, amp=12.0, k=2, lag=0.9, axis_mix=0.2)
# zemin: önde basamaksız giriş (taban 0,25 rampa)
if HOT:
    m_maple = K.mat("M_foliage_maple", (0.82, 0.32, 0.14), rough=0.95)
    K.cyl(root, "maple_t", (5.6, 3.0, 1.4), 0.16, 2.8, mwd, segs=8, col=True)
    RK.rock(root, "maple_c", (5.6, 3.0, 2.9), 1.5, m_maple, seed=3, flat=0.7, col=False)

RK.figure(cx, "fig_l0", 0.0, -5.0, 0.0)
RK.figure(cx, "fig_l1", 1.8, -1.0, Z1)
RK.figure(cx, "fig_l2", 0.5, -2.8, Z2)
RK.finish(root, NAME, an, view=(32, 16), zoom=0.85, details=(
    ("detail_stair", (7.5, -9.0, 7.5), (-1.8, 0.0, 6.5), 30),
    ("detail_top", (6.0, -9.0, 15.5), (0.0, -1.0, 13.2), 30),
))
