"""TETSU — karlı gözcü kulesi (görev tarifi: "kar gözcü kulesi"; granit taban + kömür karası kiriş + kalın kar çatı dili).
Düzen: yuvarlak granit gövde r 1,8 (0 -> 7,2), dışında duvara gömülü granit konsol helezon merdiven (r 1,8..2,9; rıht <=0,16,
12 rıhtta 2,4 m sahanlık, dış korkuluk); tepede 7,2'de gövdeden taşan konsollu ahşap gözcü köşkü (5×5 döşeme, dört köşe
direği, 1,1 m korkuluk, merdiven ağzı açık), üstünde köşeleri kalkık kalça kar çatı; çatı mahyasından asılı uyarı çanı
(bronz, tokmaklı), köşkte mangal (ışıklı kor), sancak direği + uzun bayrak. Gövdenin rüzgâraltı (+Y) dibinde kar yığını,
saçakta buz sarkıtları.
Hareket: çan sallanır, bayrak dalgalanır.
"""
import sys, os, math, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh
from mathutils import Vector, Matrix
import asset_kit as K
import _prop_anim as A
import _pass_helpers as PH
import _kiri_kit as KK
import _rural_kit as RK
import _small_kit2 as S

NAME = "tetsu_watch_tower"
root, P, an, cx = S.setup(NAME, 'kar')
S.village(P, 'tetsu')
RT = 1.8
FZ = 7.2
H2 = 2.5
a_end, n, R = S.helix_stair(root, "hx", 0, 0, RT, RT + 1.1, 0.0, FZ, math.radians(-90), P, m=P['granite'], m_side=P['granite_dk'], post_m=P['beam'])
KK.drum(root, "core", 0, 0, RT, -0.3, FZ - 0.3, P['granite'], segs=20, col=True)
for k in range(8):
    K.cyl(root, "band%d" % k, (0, 0, 0.45 + k * 0.85), RT + 0.02, 0.05, P['granite_dk'], segs=20, cap=False)
K.cyl(root, "plinth", (0, 0, 0.15), RT + 0.25, 0.3, P['granite_dk'], segs=20)
# ---------------------------------------------------------------- köşk: çekirdek tepesi + konsollu döşeme halkası (merdiven kuyusu açık)
HB = 2.3
SPAN = 3.0                      # merdivenin son kolu + sahanlığı üstünde döşeme yok (baş yüksekliği)
h0, h1 = a_end - SPAN, a_end    # kuyu açısı aralığı


def in_well(a):
    d = (a - h0) % (2 * math.pi)
    return d < SPAN


K.cyl(root, "core_top", (0, 0, FZ - 0.15), RT, 0.3, P['granite_dk'], segs=20, col=True)
S.broken_ring(root, "floor", 0, 0, RT, 2.95, FZ - 0.12, lambda a: -1.0 if in_well(a) else FZ, P['beam2'], segs=36, bot_fn=lambda a: FZ - 0.12)
for k in range(12):
    a = 2 * math.pi * k / 12
    if in_well(a):
        continue
    PH.beam(root, "cons%d" % k, (RT * math.cos(a), RT * math.sin(a), FZ - 1.3), (2.8 * math.cos(a), 2.8 * math.sin(a), FZ - 0.14), 0.2, 0.24, P['beam'])
# direkler: halka üstünde (kuyu dışı) + çekirdek kenarında (kuyu tarafı)
posts = []
for k in range(8):
    a = 2 * math.pi * k / 8 + 0.2
    r = 2.75 if not in_well(a) else 1.55
    posts.append((r * math.cos(a), r * math.sin(a)))
    K.box(root, "cpost%d" % k, (r * math.cos(a), r * math.sin(a), FZ + H2 / 2), (0.2, 0.2, H2), P['beam'], col=True)
for i in range(8):
    a, b = posts[i], posts[(i + 1) % 8]
    PH.beam(root, "top%d" % i, (a[0], a[1], FZ + H2 - 0.1), (b[0], b[1], FZ + H2 - 0.1), 0.18, 0.22, P['beam'])
# korkuluklar: halka dış kenarı (kuyu dışı yay), kuyunun karşı radyal kenarı, çekirdek kenarı (kuyu üstü yay)
arc = []
N = 48
for k in range(N + 1):
    a = h1 + 0.12 + (2 * math.pi - SPAN - 0.12) * k / N
    arc.append((2.88 * math.cos(a), 2.88 * math.sin(a), FZ))
RK.rail(root, "rl_out", arc, P, m=P['beam'], spacing=1.2)
RK.rail(root, "rl_rad", [(RT * math.cos(h0), RT * math.sin(h0), FZ), (2.9 * math.cos(h0), 2.9 * math.sin(h0), FZ)], P, m=P['beam'])
arc2 = [((RT - 0.06) * math.cos(h0 + SPAN * k / 16), (RT - 0.06) * math.sin(h0 + SPAN * k / 16), FZ) for k in range(17)]
RK.rail(root, "rl_well", arc2, P, m=P['beam'], spacing=1.0)
print("A_END_DEG", math.degrees(a_end) % 360)
zr, hfn = S.curl_roof(root, "roof", -HB, HB, -HB, HB, FZ + H2 + 0.05, 36, 0.8, P, curl=0.7, cz=1.8, thick=0.3, kind='hip', snow=0.3, lee=0.28, nx=16, ny=16)
# mangal (kor ışığı) + çan (çatı altı merkez kirişinden)
K.cyl(root, "brazier", (0.0, 0.0, FZ + 0.45), 0.35, 0.3, P['bronze'], segs=10, r2=0.42)
K.cyl(root, "brazier_leg", (0.0, 0.0, FZ + 0.15), 0.1, 0.3, P['beam'], segs=6)
ember = K.mat("M_tetsu_ember", (1.0, 0.45, 0.15), emit=(1.0, 0.4, 0.1))
ember.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 3.0
K.cyl(root, "ember", (0.0, 0.0, FZ + 0.6), 0.3, 0.04, ember, segs=10)
PH.beam(root, "bell_beam", (-HB, 0, FZ + H2 - 0.1), (HB, 0, FZ + H2 - 0.1), 0.2, 0.24, P['beam'])
bt = Vector((-1.0, 0, FZ + H2 - 0.22))
bell = [A.lathe(root, "bell", [(0.0, 0.0), (0.1, -0.06), (0.24, -0.3), (0.34, -0.72), (0.38, -0.8), (0.3, -0.8), (0.0, -0.75)], P['bronze'], segs=12, center=tuple(bt)),
        K.cyl(root, "clapper", tuple(bt - Vector((0, 0, 0.7))), 0.05, 0.25, P['beam'], segs=6)]
an.sway("bell", tuple(bt), bell, amp=(3.0, 5.0), k=(1, 1), phase=(0.2, 1.0), length=0.8)
A.sag_rope(root, "bell_rope", tuple(bt - Vector((0, 0, 0.8))), (-1.0, -0.9, FZ + 1.2), 0.1, 0.012, P['beam2'], n=6)
# bayrak direği (köşk köşesinden yukarı)
FPX, FPY = posts[0]
K.box(root, "flag_pole", (FPX, FPY, FZ + H2 + 1.8), (0.08, 0.08, 3.6), P['beam'])
PH.beam(root, "flag_arm", (FPX, FPY, FZ + H2 + 3.5), (FPX + 0.9, FPY, FZ + H2 + 3.5), 0.04, 0.04, P['beam'])
fl = A.cloth(root, "flag", 0.6, 1.8, 3, 6, [P['banner2']], origin=(FPX + 0.47, FPY, FZ + H2 + 3.48), thick=0.008)
an.sheet("flag", fl, (FPX + 0.17, FPY, FZ + H2 + 3.48), (FPX + 0.77, FPY, FZ + H2 + 3.48), 1.8, cols=2, nseg=4, amp=14.0, k=1, lag=0.8, col_lag=0.5)
# buz sarkıtları (köşk saçağı +Y ve -Y)
bm = bmesh.new()
r_ = random.Random(2)
for sy in (-1, 1):
    for k in range(10):
        x = -HB - 0.5 + (2 * HB + 1.0) * (k + r_.uniform(0.2, 0.8)) / 10
        L = r_.uniform(0.2, 0.5)
        bmesh.ops.create_cone(bm, cap_ends=True, segments=4, radius1=0.035, radius2=0.002, depth=L,
                              matrix=Matrix.Translation((x, sy * (HB + 0.75), FZ + H2 + 0.05 - 0.9 * math.tan(math.radians(36)) - L / 2)) @ Matrix.Rotation(math.pi, 4, 'X'))
S.obj_from_bm(root, "icicles", bm, P['ice'])
S.snow_drift(root, "drift", (-2.6, RT + 1.2), (2.6, RT + 1.2), 0.0, 2.2, 0.9, P['snow'], out=(0, 1), seed=3)
K.box(cx, "ground_snow", (0, 0, -0.1), (40, 40, 0.2), P['snow'])
RK.figure(cx, "fig_top", 2.3 * math.cos(a_end + 1.0), 2.3 * math.sin(a_end + 1.0), FZ)
RK.figure(cx, "fig_gr", 4.0, -4.0, 0.0)
RK.finish(root, NAME, an, view=(-30, 14), zoom=0.85, details=(
    ("detail_top", (6.0, -8.0, FZ + 3.0), (0.0, 0.0, FZ + 1.2), 32),
))
