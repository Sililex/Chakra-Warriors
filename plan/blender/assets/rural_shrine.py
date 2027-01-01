"""Kırsal kit: SHRINE (yol kenarı tapınağı) — kit.csv: kotlar 0 / 0,96 / 2,56; "Ön eşik, 6 rıhtla dua alanı, yandan arka manzara
sekisi." Model: "5x4x5 çift saçak; üst yüzeyi oksitli, ön yüz ahşap, çift küçük taş fener."
Kot noktaları: L0 (0, -7, 0) ön eşik; L1 (0, 0, 0,96) dua alanı (6 rıht, 0,16); L2 (-6, 6,1, 2,56) arka manzara sekisi (10 rıht).
Düzen: önde taş döşeli eşik + küçük torii; 6 rıhtla 0,96'daki dua alanına; iki yanda küçük taş fener (stone_toro, 0,7 ölçek);
arkada 5x4x5 türbe: ön yüz ahşap kafes kapılı, alt saçak (mokoshi) + üst beşik çatı = çift saçak, çatı yüzeyi oksitli bakır
yeşili; önde bağış sandığı ve çanı (suzu) çalan halat; dua alanının solundan 10 rıhtlı merdivenle türbenin arkasındaki
2,56 manzara sekisine (korkuluk 1,05 + bank). Hareket: çan halatı + çan sallanır, şimenava şideleri dalgalanır.
Varyant: orman (temel) / kaya (taş gövdeli türbe, alçak çatı) / kiyi (tuzla ağarmış ahşap, kazık ayaklı manzara sekisi).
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
NAME = RK.asset_name("shrine", V, 'orman')
K.reset()
root = K.root(NAME)
P = RK.pal(V)
P['roof'] = P['oxide']
P['roof_rib'] = K.mat("M_copper_oxide_dark", (0.24, 0.46, 0.40), rough=0.6, metal=0.2)
an = KK.Anim(root, NAME)
cx = RK.ctx(NAME)
ROCK, COAST = V == 'kaya', V == 'kiyi'
Z1, Z2 = 0.96, 2.56

# ---------------------------------------------------------------- ön eşik (0) + torii
RK.block(root, "thresh", -2.2, 2.2, -8.6, -3.04 - 0.0, 0.0, 0.04, P['stone'])
for i in range(6):
    K.box(root, "path%d" % i, (0, -8.2 + i * 0.85, 0.05), (1.6, 0.7, 0.03), P['stone_dk'])
TY = -7.6
for s in (-1, 1):
    K.cyl(root, "torii_p%d" % s, (s * 1.35, TY, 1.6), 0.13, 3.2, P['red'] if not ROCK else P['stone_dk'], segs=10, col=True, r2=0.11)
    K.cyl(root, "torii_f%d" % s, (s * 1.35, TY, 0.12), 0.18, 0.24, P['black'], segs=10)
K.box(root, "torii_kasagi", (0, TY, 3.3), (3.9, 0.3, 0.22), P['black'], col=True)
K.box(root, "torii_kasagi2", (0, TY, 3.15), (3.6, 0.26, 0.14), P['red'] if not ROCK else P['stone_dk'])
K.box(root, "torii_nuki", (0, TY, 2.65), (3.3, 0.16, 0.16), P['red'] if not ROCK else P['stone_dk'])
K.box(root, "torii_gakuzuka", (0, TY, 2.9), (0.16, 0.14, 0.36), P['red'] if not ROCK else P['stone_dk'])

# ---------------------------------------------------------------- dua alanı (0,96) + 6 rıht
PX0, PX1, PY0, PY1 = -6.0, 4.0, -3.04, 5.0
RK.block(root, "plat", PX0, PX1, PY0, PY1, 0.0, Z1, P['stone'])
RK.stone_face(root, "pf", (PX0, PY0), (PX1, PY0), 0.0, Z1, P['stone'], P['stone_dk'], out=(0, -1), seed=1, bw=1.0, bh=0.48)
RK.stone_face(root, "pfr", (PX1, PY0), (PX1, PY1), 0.0, Z1, P['stone'], P['stone_dk'], out=(1, 0), seed=2, bw=1.0, bh=0.48)
RK.stairs(root, "st_front", (0.0, PY0 - 6 * 0.34), 0, 2.4, 0.0, Z1, P, kind='stone', rails=(True, True))
# çift küçük taş fener (bitmiş prop, 0,7 ölçek)
for s in (-1, 1):
    RK.import_prop(root, NAME, "stone_toro", (s * 2.3, -1.6, Z1), scale=0.7)

# ---------------------------------------------------------------- türbe 5 x 4 x 5
SX0, SX1, SY0, SY1 = -2.5, 2.5, 0.6, 4.6
FZ = Z1 + 0.45                      # türbe döşemesi (yükseltilmiş, önde basamak)
if COAST:
    for i, (x, y) in enumerate(((SX0 + 0.2, SY0 + 0.2), (SX1 - 0.2, SY0 + 0.2), (SX0 + 0.2, SY1 - 0.2), (SX1 - 0.2, SY1 - 0.2))):
        K.box(root, "stilt%d" % i, (x, y, (Z1 + FZ) / 2), (0.22, 0.22, FZ - Z1), P['wood_dk'], col=True)
    RK.block(root, "sfloor", SX0 - 0.4, SX1 + 0.4, SY0 - 0.6, SY1, FZ - 0.12, FZ, P['wood'])
else:
    RK.block(root, "sbase", SX0 - 0.4, SX1 + 0.4, SY0 - 0.6, SY1, Z1, FZ, P['stone_dk'])
for j in range(2):
    K.box(root, "sstep%d" % j, (0, SY0 - 0.6 - 0.17 - 0.34 * (1 - j), Z1 + 0.075 * (j + 1)), (1.6, 0.34, 0.15 * (j + 1)), P['stone'])
K.ramp_col(root, "sstep_r", -0.8, 0.8, SY0 - 0.6 - 0.68, SY0 - 0.6, Z1, FZ, thick=0.3)
WH = 2.6
body = P['stone'] if ROCK else P['wood']
RK.block(root, "s_back", SX0, SX1, SY1 - 0.15, SY1, FZ, FZ + WH, body)
RK.block(root, "s_l", SX0, SX0 + 0.15, SY0, SY1, FZ, FZ + WH, body)
RK.block(root, "s_r", SX1 - 0.15, SX1, SY0, SY1, FZ, FZ + WH, body)
# ön yüz ahşap: dikmeler + kafes kapılar (koşi) + üst kiriş
for i, x in enumerate((SX0, -0.85, 0.85, SX1)):
    RK.frame_post(root, "sfp%d" % i, x, SY0, FZ, FZ + WH + 0.2, P, s=0.22, m=P['wood_dk'] if not COAST else P['wood_dk'])
for k, (a, b) in enumerate(((SX0 + 0.11, -0.96), (-0.74, 0.74), (0.96, SX1 - 0.11))):
    K.box(root, "door%d" % k, ((a + b) / 2, SY0 + 0.06, FZ + 1.05), (b - a, 0.06, 2.1), P['black'], col=True)
    nv = int((b - a) / 0.16)
    for q in range(nv):
        K.box(root, "dv%d_%d" % (k, q), (a + (b - a) * (q + 0.5) / nv, SY0 - 0.01, FZ + 1.05), (0.035, 0.05, 2.1), P['wood_lt'])
    for q in range(8):
        K.box(root, "dh%d_%d" % (k, q), ((a + b) / 2, SY0 - 0.02, FZ + 0.15 + q * 0.27), (b - a, 0.05, 0.035), P['wood_lt'])
PH.beam(root, "s_nageshi", (SX0, SY0 - 0.12, FZ + 2.25), (SX1, SY0 - 0.12, FZ + 2.25), 0.12, 0.2, P['wood_dk'])
# çift saçak: alt saçak (mokoshi, dört yanda tek eğim) + üst beşik çatı
LZ = FZ + WH
ov = 0.9
for i, (x0, x1, y0, y1, rx, ry) in enumerate(((SX0 - ov, SX1 + ov, SY0 - ov, SY0, 1, 0), (SX0 - ov, SX1 + ov, SY1, SY1 + ov, -1, 0),
                                               (SX0 - ov, SX0, SY0, SY1, 0, 1), (SX1, SX1 + ov, SY0, SY1, 0, -1))):
    ang = math.radians(22 if not ROCK else 16)
    w, d = x1 - x0, y1 - y0
    c = ((x0 + x1) / 2, (y0 + y1) / 2, LZ - ov * math.tan(ang) / 2)
    K.box(root, "mokoshi%d" % i, c, (w, d + 0.2 if rx else d, 0.12) if rx else (w + 0.2 if ry else w, d, 0.12), P['roof'], col=True,
          rot=(rx * ang, -ry * ang, 0))
UZ = LZ + 0.9
for i, (x, y) in enumerate(((SX0 + 0.3, SY0 + 0.3), (SX1 - 0.3, SY0 + 0.3), (SX0 + 0.3, SY1 - 0.3), (SX1 - 0.3, SY1 - 0.3))):
    K.box(root, "upost%d" % i, (x, y, (LZ + UZ) / 2), (0.2, 0.2, UZ - LZ + 0.1), P['wood_dk'])
RK.block(root, "uwall", SX0 + 0.3, SX1 - 0.3, SY0 + 0.3, SY1 - 0.3, LZ, UZ, P['plaster'] if not ROCK else P['stone'])
pitch = 30 if ROCK else 42
zr = RK.roof(root, "uroof", SX0 + 0.3, SX1 - 0.3, SY0 + 0.3, SY1 - 0.3, UZ, P, axis='Y', pitch=pitch, ov=0.9, kind='tile')
rise = ((SX1 - SX0 - 0.6) / 2) * math.tan(math.radians(pitch))
for ye in (SY0 + 0.3, SY1 - 0.3):
    RK.gable_wall(root, "ugab%d" % int(ye * 10), SX0 + 0.3, SX1 - 0.3, ye, UZ, rise, P['plaster'] if not ROCK else P['stone'], t=0.16, axis='X')
# mahya süsleri (chigi + katsuogi)
for s in (-1, 1):
    PH.beam(root, "chigi%d" % s, (s * 0.35, SY0 - 0.3, UZ + rise - 0.2), (-s * 0.3, SY0 - 0.5, UZ + rise + 0.75), 0.12, 0.06, P['wood_dk'])
for i in range(3):
    K.cyl(root, "katsuogi%d" % i, (0, SY0 + 0.7 + i * 1.2, UZ + rise + 0.32), 0.09, 0.8, P['wood_dk'], segs=8, axis='X')

# ---------------------------------------------------------------- bağış sandığı + suzu çanı ve halatı (sallanır) + şimenava
K.box(root, "saisen", (0, SY0 - 1.9, Z1 + 0.35), (1.3, 0.6, 0.7), P['wood'], col=True)
for q in range(6):
    K.box(root, "saisen_s%d" % q, (-0.55 + q * 0.22, SY0 - 1.9, Z1 + 0.72), (0.06, 0.6, 0.04), P['wood_dk'])
hang = Vector((0.0, SY0 - 0.55, FZ + 2.15))
K.box(root, "bell_bracket", (0.0, SY0 - 0.33, FZ + 2.2), (0.12, 0.5, 0.1), P['wood_dk'])
bell = A.lathe(root, "suzu", [(0.0, -0.22), (0.12, -0.2), (0.18, -0.1), (0.16, 0.02), (0.06, 0.08), (0.03, 0.12)], P['bronze'], segs=12,
               center=(hang.x, hang.y, hang.z - 0.1))
rope = A.tube(root, "suzu_rope", [hang + Vector((0, 0, -0.3 - 0.3 * i)) for i in range(6)], 0.035, P['red'], segs=6)
cloth_b = A.cloth(root, "suzu_cloth", 0.18, 0.5, 1, 4, [P['paper']], origin=(hang.x + 0.06, hang.y - 0.02, hang.z - 0.5), thick=0.004)
an.sway("suzu", hang, [bell, rope, cloth_b], amp=(6.0, 4.0), k=(1, 1), phase=(0.0, 1.0), length=1.5)
pts = [Vector((x, SY0 - 0.25, FZ + 2.45 - 0.18 * math.sin(math.pi * (x - SX0) / (SX1 - SX0)))) for x in [SX0 + (SX1 - SX0) * i / 12 for i in range(13)]]
A.tube(root, "shimenawa", pts, 0.06, P['thatch'], segs=6)
for j, x in enumerate((-1.4, 1.4)):
    zt = FZ + 2.45 - 0.18 * math.sin(math.pi * (x - SX0) / (SX1 - SX0)) - 0.05
    sh = A.cloth(root, "shide%d" % j, 0.14, 0.5, 2, 4, [P['paper']], origin=(x, SY0 - 0.26, zt), thick=0.004)
    for v in sh.data.vertices:
        k = int(round((zt - v.co.z) / 0.125))
        v.co.x += 0.05 * (1 if k % 2 else -1) * (1 if k > 0 else 0)
    an.sheet("shide%d" % j, sh, (x - 0.07, SY0 - 0.26, zt), (x + 0.07, SY0 - 0.26, zt), 0.5, cols=2, nseg=3, amp=10.0, k=1, lag=0.6, col_lag=0.5 + j)

# ---------------------------------------------------------------- yandan arka manzara sekisi (2,56) + 10 rıht
VX0, VX1, VY0, VY1 = -8.4, -3.2, 4.2, 8.0
if COAST:
    for i, (x, y) in enumerate(((VX0 + 0.2, VY0 + 0.2), (VX1 - 0.2, VY0 + 0.2), (VX0 + 0.2, VY1 - 0.2), (VX1 - 0.2, VY1 - 0.2), ((VX0 + VX1) / 2, VY1 - 0.2))):
        K.box(root, "vleg%d" % i, (x, y, Z2 / 2), (0.24, 0.24, Z2), P['wood_dk'], col=True)
    RK.block(root, "view", VX0, VX1, VY0, VY1, Z2 - 0.14, Z2, P['wood'])
    for s in (-1, 1):
        PH.beam(root, "vbr%d" % s, (VX0 + 0.2, VY1 - 0.2 if s > 0 else VY0 + 0.2, 0.3), (VX1 - 0.2, VY1 - 0.2 if s > 0 else VY0 + 0.2, Z2 - 0.4), 0.1, 0.1, P['wood_dk'])
else:
    RK.block(root, "view", VX0, VX1, VY0, VY1, 0.0, Z2, P['stone'])
    RK.stone_face(root, "vf", (VX0, VY1), (VX1, VY1), 0.0, Z2, P['stone'], P['stone_dk'], out=(0, 1), seed=5, bw=1.1, bh=0.52)
    RK.stone_face(root, "vfl", (VX0, VY0), (VX0, VY1), 0.0, Z2, P['stone'], P['stone_dk'], out=(-1, 0), seed=6, bw=1.1, bh=0.52)
RK.stairs(root, "st_view", (-5.0, VY0 - 10 * 0.34), 0, 1.4, Z1, Z2, P, kind='stone' if not COAST else 'wood', fill=0.0 if not COAST else Z1, rails=(True, True))
RK.rail(root, "v_rl", [(-5.75, VY0 + 0.06, Z2), (VX0 + 0.06, VY0 + 0.06, Z2), (VX0 + 0.06, VY1 - 0.06, Z2), (VX1 - 0.06, VY1 - 0.06, Z2),
                       (VX1 - 0.06, VY0 + 0.06, Z2), (-4.25, VY0 + 0.06, Z2)], P)
K.box(root, "vbench", (-5.8, VY1 - 0.7, Z2 + 0.42), (2.0, 0.45, 0.08), P['wood'], col=True)
for s in (-1, 1):
    K.box(root, "vbench_l%d" % s, (-5.8 + s * 0.85, VY1 - 0.7, Z2 + 0.2), (0.08, 0.4, 0.4), P['wood_dk'])
if V == 'orman':
    RK.bush(root, "bush0", (3.3, 4.2, Z1), 0.8, P, seed=1)
    K.cyl(root, "cedar_t", (6.0, 6.0, 3.0), 0.35, 6.0, P['wood_dk'], segs=8, col=True)
    for i in range(3):
        K.cyl(root, "cedar_c%d" % i, (6.0, 6.0, 4.2 + i * 1.5), 1.9 - i * 0.45, 1.8, P['leaf'], segs=10, r2=0.4)
elif ROCK:
    for i in range(5):
        RK.rock(root, "boulder%d" % i, (5.2 + (i % 2) * 1.2, -2.0 + i * 1.6, 0.0), 0.6 + 0.1 * (i % 3), P['stone_dk'], seed=40 + i, flat=0.75)

RK.figure(cx, "fig_th", 1.0, -7.0, 0.0)
RK.figure(cx, "fig_pray", 0.6, -0.6, Z1)
RK.figure(cx, "fig_view", -6.0, 6.1, Z2)
RK.finish(root, NAME, an, view=(30, 22), zoom=0.8, details=(
    ("detail_front", (3.0, -6.5, 2.8), (0.0, 1.0, 2.2), 30),
    ("detail_view", (-12.0, -1.0, 6.0), (-5.5, 5.0, 2.6), 30),
))
