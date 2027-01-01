"""UZUSHIO — ziyaretçi sığınağı (cities2.txt uzushio: "Sözleşme girişi korunacaksa dıştaki ziyaretçi sığınağına"; 0 = kıyı).
Harabenin dışında, kıyıda sonradan yapılmış yalın ahşap barınak (harabe değil, bakımlı): taş temel 5×4 (0,32; 2 rıht), dört
direk, tek eğimli çatı (arka yüksek, öne doğru alçalır, ahşap kaplama + çıta), arka ve sol yan tahta duvar, sağ yanda rüzgâr
perdesi (bez), içeride iki sıra, duvarda ilan tahtası + girdap mühürlü mühürlü sözleşme parşömeni kutusu, su küpü, asılı fener.
Önünde kıyıya inen taş yol + kazıklı küçük iskele; iskeleye bağlı sandal suda yüzer.
Hareket: rüzgâr perdesi dalgalanır, fener sallanır, sandal yüzer, iskele kazıklarında köpük.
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

NAME = "uzushio_shelter"
root, P, an, cx = S.setup(NAME, 'kiyi')
S.village(P, 'uzushio')
X0, X1, Y0, Y1 = -2.5, 2.5, -2.0, 2.0
FZ = 0.32
wd = K.mat("M_uzu_new_wood", (0.62, 0.50, 0.36)); wdd = K.mat("M_uzu_new_wood_dk", (0.42, 0.33, 0.24))
RK.block(root, "base", X0 - 0.3, X1 + 0.3, Y0 - 0.3, Y1 + 0.3, -0.3, FZ, P['core2'])
S.deck(root, "floor", X0, X1, Y0, Y1, FZ + 0.04, [wd, wdd], along='X', step=0.3, seed=3)
RK.stairs(root, "st", (0.0, Y0 - 0.3 - 2 * 0.34), 0, 2.0, 0.0, FZ, P, kind='stone', rails=(False, False), fill=-0.3, m=P['core2'], m_side=P['core'])
ZF, ZB = FZ + 2.4, FZ + 3.0   # ön / arka saçak altı
for i, (x, y) in enumerate(((X0, Y0), (X1, Y0), (X0, Y1), (X1, Y1))):
    h = (ZF if y < 0 else ZB) - FZ
    K.box(root, "post%d" % i, (x, y, FZ + h / 2), (0.18, 0.18, h), wdd, col=True)
for y, z in ((Y0, ZF), (Y1, ZB)):
    PH.beam(root, "beam%d" % int(y), (X0 - 0.2, y, z), (X1 + 0.2, y, z), 0.18, 0.22, wdd)
pitch = math.atan((ZB - ZF) / (Y1 - Y0))
for k in range(5):
    x = X0 + k * (X1 - X0) / 4
    PH.beam(root, "raf%d" % k, (x, Y0 - 0.7, ZF + 0.1 - 0.7 * math.tan(pitch)), (x, Y1 + 0.4, ZB + 0.1 + 0.4 * math.tan(pitch)), 0.1, 0.14, wd)
L = (Y1 - Y0 + 1.1) / math.cos(pitch)
yc = (Y0 - 0.7 + Y1 + 0.4) / 2
zc = ZF + 0.25 + (yc - Y0) * math.tan(pitch)
K.box(root, "roof", (0, yc, zc), (X1 - X0 + 1.0, L, 0.06), wdd, rot=(pitch, 0, 0), col=True)
for k in range(9):
    x = X0 - 0.4 + k * (X1 - X0 + 0.8) / 8
    K.box(root, "batten%d" % k, (x, yc, zc + 0.05), (0.06, L, 0.05), wd, rot=(pitch, 0, 0))
# duvarlar: arka + sol (tahta)
S.boards(root, "w_back", (X0, Y1), (X1, Y1), FZ + 0.05, ZB - 0.1, [wd, wdd], (0, 1), seed=2)
S.boards(root, "w_left", (X0, Y0 + 0.5), (X0, Y1), FZ + 0.05, ZF - 0.1, [wd, wdd], (-1, 0), seed=3)
S.colonly(root, "w_back_c", (0, Y1, (FZ + ZB) / 2), (X1 - X0, 0.12, ZB - FZ))
S.colonly(root, "w_left_c", (X0, 0.25, (FZ + ZF) / 2), (0.12, 3.5, ZF - FZ))
# sıralar
for i, y in enumerate((0.2, 1.45)):
    K.box(root, "bench%d" % i, (-0.4, y, FZ + 0.45), (3.2, 0.4, 0.07), wd, col=True)
    for sd in (-1, 1):
        K.box(root, "bleg%d_%d" % (i, sd), (-0.4 + sd * 1.4, y, FZ + 0.22), (0.08, 0.36, 0.44), wdd)
# ilan tahtası + sözleşme kutusu (arka duvar iç yüzü)
K.box(root, "notice", (1.6, Y1 - 0.08, FZ + 1.6), (1.2, 0.05, 0.9), wdd)
for k in range(3):
    K.box(root, "paper%d" % k, (1.3 + k * 0.32, Y1 - 0.12, FZ + 1.6 + 0.12 * (k % 2)), (0.26, 0.01, 0.36), P['mask'])
K.box(root, "scroll_box", (-1.6, Y1 - 0.3, FZ + 1.15), (0.7, 0.4, 0.4), wdd)
K.box(root, "scroll_shelf", (-1.6, Y1 - 0.3, FZ + 0.93), (0.9, 0.5, 0.05), wd)
S.spiral(root, "seal_sp", (-1.6, Y1 - 0.51, FZ + 1.15), (1, 0, 0), (0, 0, 1), (0, -1, 0), 0.14, 2.0, 0.025, 0.012, P['red'])
RK.jar(root, "jar", (2.0, 0.6, FZ + 0.04), P) if hasattr(RK, "jar") else None
# rüzgâr perdesi (sağ yan, beam'lerden asılı bez)
cur = A.cloth(root, "screen", 3.6, 1.8, 8, 4, [K.mat("M_uzu_screen", (0.56, 0.62, 0.66), rough=0.95)], origin=(X1 + 0.12, 0.0, ZF - 0.05), thick=0.008)
cur.rotation_euler = (0, 0, math.pi / 2)
bpy.context.view_layer.update()
cur.data.transform(cur.matrix_basis); cur.matrix_basis = Matrix.Identity(4)
an.sheet("screen", cur, (X1 + 0.12, -1.8, ZF - 0.05), (X1 + 0.12, 1.8, ZF - 0.05), 1.8, cols=4, nseg=3, amp=10.0, k=1, lag=0.7, col_lag=0.6)
S.lantern(an, root, "lan", (0.0, Y0 + 0.1, ZF - 0.1), P, r=0.16, h=0.4)
# ---------------------------------------------------------------- kıyıya yol + iskele + sandal (su -Y yönünde, kıyı çizgisi y -9)
for j in range(6):
    K.box(root, "path%d" % j, (0.15 * math.sin(j), Y0 - 1.4 - j * 1.1, 0.03), (1.2, 0.9, 0.06), P['core2'], rot=(0, 0, 0.1 * math.sin(j * 2)))
S.deck(root, "jetty", -0.8, 0.8, -15.0, -7.9, 0.0, [wd, wdd], along='X', step=0.3, seed=5)
for j in range(4):
    y = -8.6 - j * 2.0
    for sd in (-1, 1):
        S.pile(root, "jp%d_%d" % (j, sd), sd * 0.7, y, -0.08, -2.0, 0.11, wdd, wl=-0.6)
    S.foam_ring(root, an, "jf%d" % j, 0.7, y, 0.2, P, wl=-0.6, phase=j)
S.small_boat(root, an, "boat", (-2.0, -13.0), 0.1, P, length=4.0, wl=-0.6, phase=0.3)
A.sag_rope(root, "boat_rope", (-1.9, -11.2, -0.25), (-0.75, -11.0, -0.05), 0.2, 0.015, P['rope'] if 'rope' in P else wdd, n=8)
RK.water_plane(cx, -20, 20, -30, -8.0, z=-0.6, bed=-2.0)
K.box(cx, "ground", (0, 4.0, -0.1), (40, 24.0, 0.2), K.mat("_ctx_uzu_ground", (0.55, 0.52, 0.40)))
K.side_prism(cx, "beach", [(-8.0, 0.0), (-10.0, -0.9), (-8.0, -0.9)], -20, 20, K.mat("_ctx_uzu_sand", (0.72, 0.66, 0.52)))
RK.figure(cx, "fig_in", 1.2, 0.8, FZ + 0.04)
RK.figure(cx, "fig_j", 0.0, -12.0, 0.64)
RK.finish(root, NAME, an, view=(-30, 18), zoom=0.85, details=(
    ("detail_in", (4.0, -6.0, 2.5), (0.0, 0.5, 1.4), 30),
))
