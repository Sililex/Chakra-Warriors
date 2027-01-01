"""TETSU — misafir köşkü (görev tarifi: "misafir köşkü"; zirveye gelen konuklar için; Tetsu dili: granit + kömür karası
kiriş + kalın kar çatı, sıcak ışıklı shoji).
Düzen: granit ayaklar üstünde 0,8 yükseltilmiş döşeme (kar üstünde), 7×7 iç oda + çevresinde 1,2 m engawa (saçak altı
veranda, 1,1 m korkuluk, önde 5 rıhtlı granit basamak); oda: ön ve sol cephe sürgülü shoji (sıcak ışık), sağ ve arka sıvalı
duvar (kömür karası iskelet); içeride alçak masa, minderler, tokonoma nişi (asılı tomar + vazo), mangal (kor). Kalça-irimoya
kar çatı (köşeleri kalkık, rüzgâraltı +Y'de kar kalın), saçakta buz sarkıtları. Bahçe: taş fener (ışıklı), karla örtülü taş
basamak yolu, donmuş küçük gölet (buz), karlı çam (gövde + kar yüklü katlar).
Hareket: saçaktan asılı rüzgâr çanı (fūrin) ve dili sallanır, girişteki noren dalgalanır, asılı fener sallanır.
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

NAME = "tetsu_guest_pavilion"
root, P, an, cx = S.setup(NAME, 'kar')
S.village(P, 'tetsu')
FZ = 0.8
X0, X1, Y0, Y1 = -3.5, 3.5, -3.5, 3.5
E = 1.2
ZE = FZ + 2.8
tat = K.mat("M_tetsu_tatami", (0.74, 0.70, 0.50), rough=0.9)
# ---------------------------------------------------------------- granit ayaklar + döşeme + engawa + basamak
for i in range(4):
    for j in range(4):
        x = X0 - E + 0.2 + i * (X1 - X0 + 2 * E - 0.4) / 3
        y = Y0 - E + 0.2 + j * (Y1 - Y0 + 2 * E - 0.4) / 3
        K.box(root, "pier%d_%d" % (i, j), (x, y, (FZ - 0.2) / 2 - 0.1), (0.5, 0.5, FZ - 0.0), P['granite'], col=True)
for j in range(4):
    y = Y0 - E + 0.2 + j * (Y1 - Y0 + 2 * E - 0.4) / 3
    PH.beam(root, "sill%d" % j, (X0 - E, y, FZ - 0.2), (X1 + E, y, FZ - 0.2), 0.22, 0.24, P['beam'])
S.deck(root, "engawa", X0 - E, X1 + E, Y0 - E, Y1 + E, FZ, [P['beam2'], P['beam']], along='X', step=0.3, seed=3)
for i in range(4):
    for j in range(4):
        K.box(root, "tat%d_%d" % (i, j), (X0 + 0.875 + i * 1.75, Y0 + 0.875 + j * 1.75, FZ + 0.05), (1.7, 1.7, 0.04), tat)
RK.rail(root, "rail", [(-1.0, Y0 - E + 0.05, FZ), (X0 - E + 0.05, Y0 - E + 0.05, FZ), (X0 - E + 0.05, Y1 + E - 0.05, FZ), (X1 + E - 0.05, Y1 + E - 0.05, FZ),
                       (X1 + E - 0.05, Y0 - E + 0.05, FZ), (1.0, Y0 - E + 0.05, FZ)], P, m=P['beam'])
s = RK.stairs(root, "st", (0.0, Y0 - E - 5 * 0.34), 0, 1.9, 0.0, FZ, P, kind='stone', rails=(False, False), fill=-0.3, m=P['granite'], m_side=P['granite_dk'])
# ---------------------------------------------------------------- oda: ön + sol shoji, sağ + arka sıvalı duvar
for (a, b, face) in (((X0, Y0), (X1, Y0), '-Y'), ((X0, Y0), (X0, Y1), '-X')):
    along_x = a[1] == b[1]
    L = (b[0] - a[0]) if along_x else (b[1] - a[1])
    for k in range(4):
        u = (a[0] if along_x else a[1]) + L * (k + 0.5) / 4
        opened = along_x and k == 1
        uu = u + (L / 4 * 0.9 if opened else 0.0)
        c = (uu, a[1], FZ + 1.05) if along_x else (a[0], uu, FZ + 1.05)
        sz = (L / 4 - 0.04, 0.06, 2.0) if along_x else (0.06, L / 4 - 0.04, 2.0)
        K.box(root, "shoji_%s%d" % (face, k), c, sz, P['shoji'], col=not opened)
        nb = 4
        for q in range(1, nb):
            uq = uu - L / 8 + L / 4 * q / nb
            cq = (uq, a[1] - 0.04, FZ + 1.05) if along_x else (a[0] - 0.04, uq, FZ + 1.05)
            K.box(root, "sh_b%s%d_%d" % (face, k, q), cq, (0.03, 0.03, 2.0) if along_x else (0.03, 0.03, 2.0), P['beam'])
        for zq in (0.5, 1.0, 1.5):
            cq = (uu, a[1] - 0.04, FZ + 0.05 + zq * 1.33) if along_x else (a[0] - 0.04, uu, FZ + 0.05 + zq * 1.33)
            K.box(root, "sh_h%s%d_%d" % (face, k, int(zq * 10)), cq, (L / 4 - 0.04, 0.03, 0.03) if along_x else (0.03, L / 4 - 0.04, 0.03), P['beam'])
    PH.beam(root, "lintel%s" % face, (a[0], a[1], FZ + 2.12), (b[0], b[1], FZ + 2.12), 0.14, 0.14, P['beam'])
    if along_x:
        K.box(root, "ranma%s" % face, ((a[0] + b[0]) / 2, a[1], (FZ + 2.2 + ZE) / 2), (L, 0.12, ZE - FZ - 2.2), P['plaster'])
    else:
        K.box(root, "ranma%s" % face, (a[0], (a[1] + b[1]) / 2, (FZ + 2.2 + ZE) / 2), (0.12, L, ZE - FZ - 2.2), P['plaster'])
S.tetsu_wall(root, "w_r", X1 - 0.08, X1 + 0.08, Y0, Y1, FZ, ZE, P, wins=[(-0.8, 0.8, FZ + 1.0, FZ + 1.9)], step=1.75)
S.tetsu_wall(root, "w_b", X0, X1, Y1 - 0.08, Y1 + 0.08, FZ, ZE, P, step=1.75)
for (x, y) in ((X0, Y0), (X1, Y0), (X0, Y1), (X1, Y1)):
    K.box(root, "cpost%d%d" % (int(x), int(y)), (x, y, (FZ + ZE) / 2), (0.2, 0.2, ZE - FZ), P['beam'], col=True)
for (x, y) in ((X0 - E + 0.15, Y0 - E + 0.15), (X1 + E - 0.15, Y0 - E + 0.15), (X0 - E + 0.15, Y1 + E - 0.15), (X1 + E - 0.15, Y1 + E - 0.15)):
    K.box(root, "epost%d%d" % (int(x * 10), int(y * 10)), (x, y, (FZ + ZE) / 2), (0.18, 0.18, ZE - FZ), P['beam'], col=True)
# tokonoma (arka duvar, sağ yarı) + tomar + vazo; masa, minderler, mangal
K.box(root, "toko", (1.75, Y1 - 0.5, FZ + 0.12), (1.7, 0.8, 0.16), P['beam2'], col=True)
K.box(root, "scroll", (1.75, Y1 - 0.12, FZ + 1.5), (0.6, 0.02, 1.4), P['banner'])
K.box(root, "scroll_ink", (1.75, Y1 - 0.14, FZ + 1.6), (0.1, 0.01, 0.8), P['beam'])
A.lathe(root, "vase", [(0.0, 0.0), (0.1, 0.0), (0.14, 0.15), (0.06, 0.35), (0.08, 0.45), (0.0, 0.45)], P['bronze'], segs=10, center=(1.2, Y1 - 0.5, FZ + 0.2))
K.box(root, "table", (-0.5, 0.0, FZ + 0.36), (1.6, 1.0, 0.06), P['beam2'], col=True)
for sd in (-1, 1):
    K.box(root, "tleg%d" % sd, (-0.5 + sd * 0.7, 0.0, FZ + 0.2), (0.08, 0.9, 0.3), P['beam'])
    K.box(root, "zabuton%d" % sd, (-0.5, sd * 0.95, FZ + 0.1), (0.6, 0.6, 0.08), P['banner2'])
K.cyl(root, "hibachi", (-2.4, 2.2, FZ + 0.25), 0.3, 0.4, P['bronze'], segs=10)
emb = K.mat("M_tetsu_ember", (1.0, 0.45, 0.15), emit=(1.0, 0.4, 0.1))
emb.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 3.0
K.cyl(root, "hib_ember", (-2.4, 2.2, FZ + 0.44), 0.24, 0.03, emb, segs=10)
# ---------------------------------------------------------------- çatı + buz + canlı parçalar
zr, hfn = S.curl_roof(root, "roof", X0 - E, X1 + E, Y0 - E, Y1 + E, ZE + 0.1, 32, 0.8, P, curl=0.75, cz=2.2, thick=0.3, kind='hip', snow=0.32, lee=0.3,
                      gable_frac=0.5, nx=22, ny=22)
bm = bmesh.new(); r_ = random.Random(4)
for sy in (-1, 1):
    for k in range(12):
        x = X0 - E - 0.4 + (X1 - X0 + 2 * E + 0.8) * (k + r_.uniform(0.2, 0.8)) / 12
        L = r_.uniform(0.18, 0.5)
        bmesh.ops.create_cone(bm, cap_ends=True, segments=4, radius1=0.035, radius2=0.002, depth=L,
                              matrix=Matrix.Translation((x, sy * (Y1 + E + 0.6), ZE + 0.1 - 0.8 * math.tan(math.radians(32)) - L / 2)) @ Matrix.Rotation(math.pi, 4, 'X'))
S.obj_from_bm(root, "icicles", bm, P['ice'])
ft = Vector((1.6, Y0 - E + 0.3, ZE - 0.15))
glass_b = K.mat("M_tetsu_furin", (0.72, 0.86, 0.95), rough=0.1)
fur = [A.lathe(root, "furin", [(0.0, 0.0), (0.06, -0.02), (0.1, -0.12), (0.11, -0.16), (0.0, -0.12)], glass_b, segs=10, center=tuple(ft)),
       PH.pipe(root, "furin_str", ft - Vector((0, 0, 0.1)), ft - Vector((0, 0, 0.42)), 0.004, P['beam'], segs=4),
       K.box(root, "tanzaku", tuple(ft - Vector((0, 0, 0.55))), (0.07, 0.005, 0.22), P['banner'])]
an.sway("furin", tuple(ft), fur, amp=(10.0, 7.0), k=(2, 1), phase=(0.1, 1.2), length=0.6)
nr = A.cloth(root, "noren", 1.6, 0.8, 6, 3, [P['banner2']], origin=(-0.875, Y0 - 0.12, FZ + 2.12), thick=0.008)
an.sheet("noren", nr, (-1.675, Y0 - 0.12, FZ + 2.12), (-0.075, Y0 - 0.12, FZ + 2.12), 0.8, cols=3, nseg=2, amp=10.0, k=1, lag=0.6, col_lag=0.6)
S.lantern(an, root, "lan", (-2.6, Y0 - E + 0.3, ZE - 0.2), P, r=0.15, h=0.38, phase=0.8)
# ---------------------------------------------------------------- bahçe: taş fener, basamak taşları, buz gölet, karlı çam
gx, gy = 4.0, -7.5
K.box(root, "tl_base", (gx, gy, 0.35), (0.5, 0.5, 0.7), P['granite_dk'], col=True)
K.box(root, "tl_fire", (gx, gy, 0.95), (0.5, 0.5, 0.5), P['shoji'])
K.box(root, "tl_roof", (gx, gy, 1.3), (0.9, 0.9, 0.2), P['granite'])
K.box(root, "tl_snow", (gx, gy + 0.03, 1.45), (0.8, 0.84, 0.1), P['snow'])
for k in range(6):
    K.cyl(root, "stone%d" % k, (0.3 * math.sin(k), Y0 - E - 2.2 - k * 0.8, 0.03), 0.32, 0.08, P['granite'], segs=8)
pond = K.cyl(root, "pond", (-4.5, -7.0, 0.01), 1.6, 0.03, P['ice'], segs=16)
pond.scale = (1.3, 0.8, 1)
for k in range(7):
    a = k * 2 * math.pi / 7
    RK.rock(root, "pr%d" % k, (-4.5 + 2.1 * math.cos(a), -7.0 + 1.3 * math.sin(a), 0.0), 0.3, P['granite_dk'], seed=k, flat=0.6, col=False)
tx, ty = 6.5, 3.0
K.cyl(root, "pine_trunk", (tx, ty, 2.2), 0.22, 4.4, P['beam2'], segs=8, r2=0.12, col=True)
pine = K.mat("M_tetsu_pine", (0.16, 0.26, 0.20), rough=0.9)
for k in range(4):
    z = 1.4 + k * 0.85
    r = 1.6 - k * 0.32
    K.cyl(root, "pine_t%d" % k, (tx, ty, z), r, 0.5, pine, segs=8, r2=r * 0.35)
    K.cyl(root, "pine_s%d" % k, (tx + 0.04, ty + 0.06, z + 0.22), r * 0.8, 0.12, P['snow'], segs=8, r2=r * 0.3)
S.snow_drift(root, "drift_b", (X0 - E, Y1 + E + 0.05), (X1 + E, Y1 + E + 0.05), 0.0, 2.0, 0.6, P['snow'], out=(0, 1), seed=5)
K.box(cx, "ground_snow", (0, 0, -0.1), (40, 40, 0.2), P['snow'])
RK.figure(cx, "fig_eng", 2.5, Y0 - 0.6, FZ)
RK.figure(cx, "fig_in", 0.8, 1.0, FZ + 0.07)
RK.finish(root, NAME, an, view=(-30, 20), zoom=0.85, details=(
    ("detail_front", (3.5, -12.0, 2.5), (0.0, Y0, 1.6), 30),
    ("detail_inside", (-1.8, -1.7, FZ + 1.5), (0.8, 2.5, FZ + 0.6), 50),
))
