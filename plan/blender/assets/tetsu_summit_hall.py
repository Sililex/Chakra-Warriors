"""TETSU — zirve salonu (görev tarifi: "genel Kage zirvesi tarzı"; kanon refs/villages_small/tetsu/Five_Kage_Summit.png — loş,
koyu salon, direkler, ortada sekizgen düzenli toplantı alanı). Köy simgesi yok (genel).
Düzen: granit kaide 20×24, üst 1,6 (önde 10 rıht granit merdiven 6 m geniş, iki yanında korkuluk duvarı); salon 14×18, duvar
yüksekliği 6,5, büyük irimoya kar çatı (köşeleri kalkık, rüzgâraltı +Y'de kar kalın). Ön cephede 4 kalın direkli giriş revakı
(kendi kıvrık çatısı) ve 3,2 m geniş açık çift kanat kapı. İçeride iki sıra 4'er direk, ortada 1 rıht (0,16) yükseltilmiş
sekizgen kürsü, üstünde yuvarlak masa + 5 koltuk (genel, simgesiz), çevrede kademeli seyirci sıraları (4 kademe, her biri 0,16), tavandan sarkan fenerler, arka duvarda büyük düz sancak. Dışta iki taş fener, kapının iki yanında nobori sancak.
Kar: kaidenin +Y dibinde ve revak çatısında; saçakta buz sarkıtları.
Hareket: fenerler sallanır, nobori sancaklar ve arka duvar sancağı dalgalanır.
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

NAME = "tetsu_summit_hall"
root, P, an, cx = S.setup(NAME, 'kar')
S.village(P, 'tetsu')
PZ = 1.6
X0, X1, Y0, Y1 = -7.0, 7.0, -9.0, 9.0
ZE = PZ + 6.5
dark_floor = K.mat("M_tetsu_hall_floor", (0.22, 0.21, 0.22), rough=0.4)
# ---------------------------------------------------------------- kaide + merdiven
RK.block(root, "podium", -10.0, 10.0, -12.0, 12.0, -0.4, PZ, P['granite'])
for (p0, p1, o) in (((-10, -12), (10, -12), (0, -1)), ((10, -12), (10, 12), (1, 0)), ((-10, 12), (10, 12), (0, 1)), ((-10, -12), (-10, 12), (-1, 0))):
    S.coursed(root, "pod_c%d%d" % (o[0] + 1, o[1] + 1), p0, p1, -0.3, PZ, P['granite'], P['granite_dk'], out=o, bw=1.6, bh=0.4, seed=o[0] * 3 + o[1] + 7)
K.box(root, "pod_cap", (0, 0, PZ + 0.03), (20.2, 24.2, 0.06), P['granite_dk'])
s = RK.stairs(root, "st", (0.0, -12.0 - 10 * 0.34), 0, 6.0, 0.0, PZ, P, kind='stone', rails=(False, False), fill=-0.4, m=P['granite'], m_side=P['granite_dk'])
for sd in (-1, 1):
    RK.block(root, "cheek%d" % sd, sd * 3.0 - 0.35, sd * 3.0 + 0.35, -12.0 - 3.4, -12.0, -0.4, PZ + 0.9, P['granite_dk'])
# ---------------------------------------------------------------- salon duvarları
S.tetsu_wall(root, "wf", X0, X1, Y0 - 0.15, Y0 + 0.15, PZ, ZE, P, holes=[(-1.6, 1.6, PZ, PZ + 3.6)],
             wins=[(-5.6, -3.2, PZ + 3.8, PZ + 5.2), (3.2, 5.6, PZ + 3.8, PZ + 5.2)], step=2.0)
S.tetsu_wall(root, "wb", X0, X1, Y1 - 0.15, Y1 + 0.15, PZ, ZE, P, wins=[(-5.0, -2.0, PZ + 4.4, PZ + 5.6), (2.0, 5.0, PZ + 4.4, PZ + 5.6)], step=2.0)
for sd in (-1, 1):
    x = sd * X1
    S.tetsu_wall(root, "ws%d" % sd, x - 0.15, x + 0.15, Y0, Y1, PZ, ZE, P,
                 wins=[(-7.0, -4.6, PZ + 3.8, PZ + 5.4), (-1.2, 1.2, PZ + 3.8, PZ + 5.4), (4.6, 7.0, PZ + 3.8, PZ + 5.4)], step=2.0)
K.box(root, "floor", (0, 0, PZ + 0.05), (X1 - X0 - 0.3, Y1 - Y0 - 0.3, 0.1), dark_floor)
# kapı kanatları (içeri açık)
for sd in (-1, 1):
    K.box(root, "leaf%d" % sd, (sd * 1.65, Y0 + 0.95, PZ + 1.8), (0.12, 1.55, 3.5), P['beam2'], col=True)
    for q in range(4):
        K.box(root, "stud%d_%d" % (sd, q), (sd * 1.58, Y0 + 0.95, PZ + 0.6 + q * 0.9), (0.03, 1.4, 0.08), P['bronze'])
# ---------------------------------------------------------------- iç: direkler, sekizgen kürsü, masa + koltuklar, sıralar
for i in range(4):
    for sd in (-1, 1):
        K.cyl(root, "col%d_%d" % (i, sd), (sd * 4.0, -5.4 + i * 3.6, (PZ + ZE) / 2), 0.32, ZE - PZ, P['beam'], segs=10, col=True)
        K.box(root, "colb%d_%d" % (i, sd), (sd * 4.0, -5.4 + i * 3.6, PZ + 0.2), (0.8, 0.8, 0.3), P['granite_dk'])
for i in range(3):
    PH.beam(root, "tie%d" % i, (-6.9, -5.4 + i * 5.4, ZE - 0.3), (6.9, -5.4 + i * 5.4, ZE - 0.3), 0.3, 0.4, P['beam'])
oct_pts = [(3.2 * math.cos(math.pi / 8 + k * math.pi / 4), 1.0 + 3.2 * math.sin(math.pi / 8 + k * math.pi / 4)) for k in range(8)]
K.poly_prism(root, "dais", oct_pts, PZ + 0.1, PZ + 0.26, P['beam2'], col=True)
K.poly_prism(root, "dais_in", [(x * 0.92, 1.0 + (y - 1.0) * 0.92) for x, y in oct_pts], PZ + 0.26, PZ + 0.28, dark_floor)
K.cyl(root, "table", (0, 1.0, PZ + 0.26 + 0.72), 1.3, 0.08, P['beam2'], segs=20, col=True)
K.cyl(root, "table_leg", (0, 1.0, PZ + 0.26 + 0.35), 0.35, 0.7, P['beam'], segs=10)
for k in range(5):
    a = -math.pi / 2 + k * 2 * math.pi / 5
    x, y = 2.0 * math.cos(a), 1.0 + 2.0 * math.sin(a)
    K.box(root, "seat%d" % k, (x, y, PZ + 0.26 + 0.25), (0.6, 0.6, 0.5), P['beam'], rot=(0, 0, a), col=True)
    K.box(root, "back%d" % k, (x + 0.32 * math.cos(a), y + 0.32 * math.sin(a), PZ + 0.26 + 0.75), (0.1, 0.62, 0.9), P['beam'], rot=(0, 0, a))
# seyirci sıraları: yanlarda (x ±5..6,6) iki kademe, uçta basamak
for sd in (-1, 1):
    for t_, (xa, xb, h) in enumerate(((4.6, 5.05, 0.16), (5.05, 5.5, 0.32), (5.5, 5.95, 0.48), (5.95, 6.8, 0.64))):
        x0, x1 = (xa, xb) if sd > 0 else (-xb, -xa)
        RK.block(root, "tier%d_%d" % (sd, t_), x0, x1, -6.0, 7.0, PZ + 0.1, PZ + 0.1 + h, P['beam2'])
# fenerler (tavandan) + arka duvar sancağı
for i, (x, y) in enumerate(((-2.0, -3.0), (2.0, -3.0), (-2.0, 5.0), (2.0, 5.0))):
    top = (x, y, ZE - 0.2)
    PH.pipe(root, "lcord%d" % i, top, (x, y, ZE - 1.6), 0.012, P['beam'], segs=4)
    S.lantern(an, root, "hlan%d" % i, (x, y, ZE - 1.6), P, r=0.24, h=0.6, phase=i * 1.3)
bn = A.cloth(root, "back_banner", 3.0, 4.2, 6, 8, [P['banner']], origin=(0, Y1 - 0.3, ZE - 0.6), thick=0.01)
an.sheet("back_banner", bn, (-1.5, Y1 - 0.3, ZE - 0.6), (1.5, Y1 - 0.3, ZE - 0.6), 4.2, cols=3, nseg=4, amp=3.0, k=1, lag=0.7, col_lag=0.5)
PH.beam(root, "bb_rod", (-1.7, Y1 - 0.3, ZE - 0.55), (1.7, Y1 - 0.3, ZE - 0.55), 0.08, 0.08, P['beam'])
# ---------------------------------------------------------------- çatı + revak
zr, hfn = S.curl_roof(root, "roof", X0, X1, Y0, Y1, ZE + 0.15, 34, 1.8, P, curl=0.9, cz=3.2, thick=0.45, kind='hip', snow=0.4, lee=0.4,
                      gable_frac=0.55, nx=30, ny=34)
RY0, RY1 = Y0 - 3.0, Y0
for sd in (-1, 1):
    for x in (sd * 1.6, sd * 4.0):
        K.cyl(root, "porch_c%d" % int(x * 10), (x, RY0 + 0.3, (PZ + PZ + 5.0) / 2), 0.3, 5.0, P['beam'], segs=10, col=True)
        K.box(root, "porch_b%d" % int(x * 10), (x, RY0 + 0.3, PZ + 0.18), (0.75, 0.75, 0.3), P['granite_dk'])
PH.beam(root, "porch_beam", (-5.0, RY0 + 0.3, PZ + 5.0), (5.0, RY0 + 0.3, PZ + 5.0), 0.34, 0.42, P['beam'])
S.curl_roof(root, "porch_roof", -4.6, 4.6, RY0, RY1, PZ + 5.3, 30, 0.9, P, curl=0.7, cz=2.0, thick=0.32, kind='hip', snow=0.28, lee=0.0,
            gable_frac=0.5, nx=18, ny=8, col=True)
K.box(root, "plaque", (0, RY0 + 0.1, PZ + 4.4), (2.6, 0.1, 0.9), P['beam2'])
K.box(root, "plaque_fr", (0, RY0 + 0.14, PZ + 4.4), (2.8, 0.06, 1.05), P['bronze'])
# dış taş fenerler + nobori
for sd in (-1, 1):
    x = sd * 7.6
    K.box(root, "tl_base%d" % sd, (x, -11.0, PZ + 0.4), (0.6, 0.6, 0.8), P['granite_dk'], col=True)
    K.box(root, "tl_fire%d" % sd, (x, -11.0, PZ + 1.05), (0.55, 0.55, 0.5), P['shoji'])
    K.box(root, "tl_roof%d" % sd, (x, -11.0, PZ + 1.42), (0.95, 0.95, 0.22), P['granite'])
    K.box(root, "tl_snow%d" % sd, (x, -11.0 + 0.04, PZ + 1.58), (0.85, 0.9, 0.12), P['snow'])
    xp = sd * 5.6
    K.cyl(root, "nb_pole%d" % sd, (xp, -11.0, PZ + 2.8), 0.07, 5.6, P['beam'], segs=8, col=True)
    PH.beam(root, "nb_arm%d" % sd, (xp, -11.0, PZ + 5.4), (xp + 0.8, -11.0, PZ + 5.4), 0.04, 0.04, P['beam'])
    fl = A.cloth(root, "nobori%d" % sd, 0.75, 3.0, 3, 8, [P['banner2']], origin=(xp + 0.4, -11.0, PZ + 5.38), thick=0.008)
    an.sheet("nobori%d" % sd, fl, (xp + 0.03, -11.0, PZ + 5.38), (xp + 0.78, -11.0, PZ + 5.38), 3.0, cols=2, nseg=4, amp=12.0, k=1, lag=0.8, col_lag=0.5 + sd)
S.snow_drift(root, "drift_b", (-10.0, 12.02), (10.0, 12.02), 0.0, 3.0, 1.3, P['snow'], out=(0, 1), seed=4, n=12)
S.snow_drift(root, "drift_hall", (X0 - 0.2, Y1 + 0.2), (X1 + 0.2, Y1 + 0.2), PZ + 0.06, 1.6, 0.6, P['snow'], out=(0, 1), seed=6, n=8)
K.box(cx, "ground_snow", (0, 0, -0.1), (70, 70, 0.2), P['snow'])
RK.figure(cx, "fig_st", 1.5, -14.0, 0.8)
RK.figure(cx, "fig_dais", 0.0, -1.6, PZ + 0.28)
RK.figure(cx, "fig_porch", -2.5, -10.0, PZ)
RK.finish(root, NAME, an, view=(-30, 18), zoom=0.85, details=(
    ("detail_inside", (0.0, Y0 - 1.0, PZ + 2.2), (0.0, 2.0, PZ + 1.2), 40),
    ("detail_front", (8.0, -24.0, 5.0), (0.0, -10.0, 4.0), 30),
))
