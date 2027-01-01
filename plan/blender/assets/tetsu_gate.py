"""TETSU — iç içe sur kapısı modülü (görev tarifi: "kapılar aynı eksende değil, yol geçer"; Japon kale masugata düzeni).
Düzen: dış sur (y 0) ve iç sur (y 9) arası 20×9 kapı avlusu, iki yan sur kapatır. Dış kapı x -5'te, iç kapı x +5'te (10 m
kaçık): yol dış kapıdan girer, avluda 90° döner, iç kapıdan çıkar (doğrudan hücum engellenir). Sur: 2,2 m eğimli granit
taban (şev) + 2,0 m sıvalı üst duvar (kömür karası iskelet), üstünde kar örtülü küçük beşik saçak. Kapılar: iki kalın direk +
kiriş + kıvrık köşeli kar çatı, kanatlar içeri açık (duvara yaslı). İç kapı daha büyük (çatı + yan nobori sancakları).
Kar: rüzgâr -Y'den; surların +Y (rüzgâraltı) diplerinde kar yığını. Yol: sıkışmış kar + tekerlek izleri.
Hareket: nobori sancakları dalgalanır, kapı fenerleri sallanır.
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

NAME = "tetsu_gate"
root, P, an, cx = S.setup(NAME, 'kar')
S.village(P, 'tetsu')
XW = 10.0
YO, YI = 0.0, 9.0
GB, GT = 2.2, 4.2          # granit üstü, duvar üstü
T = 1.0                    # duvar kalınlığı (üst)
GW = 4.0                   # kapı açıklığı
GXO, GXI = -5.0, 5.0


def wall_run(tag, a0, a1, fixed, along_x, lee):
    """Bir sur parçası (a0..a1 boyunca)."""
    if a1 - a0 < 0.2:
        return
    if along_x:
        bm = bmesh.new()
        prof = [(-T / 2 - 0.7, 0.0), (T / 2 + 0.7, 0.0), (T / 2, GB), (-T / 2, GB)]
        v0 = [bm.verts.new((a0, fixed + y, z)) for y, z in prof]
        v1 = [bm.verts.new((a1, fixed + y, z)) for y, z in prof]
    else:
        bm = bmesh.new()
        prof = [(-T / 2 - 0.7, 0.0), (T / 2 + 0.7, 0.0), (T / 2, GB), (-T / 2, GB)]
        v0 = [bm.verts.new((fixed + x, a0, z)) for x, z in prof]
        v1 = [bm.verts.new((fixed + x, a1, z)) for x, z in prof]
    bm.faces.new(v0[::-1]); bm.faces.new(v1)
    for i in range(4):
        j = (i + 1) % 4
        bm.faces.new([v0[i], v0[j], v1[j], v1[i]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    S.obj_from_bm(root, tag + "_bat", bm, P['granite'], col=True)
    # şev taş derzleri (yatay kuşaklar)
    for k in range(3):
        z = 0.55 * (k + 1)
        off = T / 2 + 0.7 * (1 - z / GB) + 0.02
        for sd in (-1, 1):
            if along_x:
                K.box(root, "%s_j%d_%d" % (tag, k, sd), ((a0 + a1) / 2, fixed + sd * off, z), (a1 - a0, 0.04, 0.05), P['granite_dk'])
            else:
                K.box(root, "%s_j%d_%d" % (tag, k, sd), (fixed + sd * off, (a0 + a1) / 2, z), (0.04, a1 - a0, 0.05), P['granite_dk'])
    if along_x:
        S.tetsu_wall(root, tag + "_w", a0, a1, fixed - T / 2 + 0.2, fixed + T / 2 - 0.2, GB, GT, P, step=1.5)
        S.curl_roof(root, tag + "_r", a0, a1, fixed - 0.3, fixed + 0.3, GT + 0.15, 30, 0.45, P, curl=0.0, cz=0.5, thick=0.16, kind='gable',
                    snow=0.18, lee=0.12, nx=max(4, int((a1 - a0) / 1.2)), ny=4, col=True)
        if lee:
            S.snow_drift(root, tag + "_drift", (a0 + 0.2, fixed + T / 2 + 0.7), (a1 - 0.2, fixed + T / 2 + 0.7), 0.0, 1.8, 0.8, P['snow'], out=(0, 1), seed=int(a0 + 20))
    else:
        S.tetsu_wall(root, tag + "_w", fixed - T / 2 + 0.2, fixed + T / 2 - 0.2, a0, a1, GB, GT, P, step=1.5)
        S.curl_roof(root, tag + "_r", fixed - 0.3, fixed + 0.3, a0, a1, GT + 0.15, 30, 0.45, P, curl=0.0, cz=0.5, thick=0.16, kind='gable',
                    snow=0.18, lee=0.12, nx=4, ny=max(4, int((a1 - a0) / 1.2)), col=True)


# dış sur (kapı x -5), iç sur (kapı x +5), yan surlar
wall_run("wo_l", -XW, GXO - GW / 2 - 0.4, YO, True, True)
wall_run("wo_r", GXO + GW / 2 + 0.4, XW, YO, True, True)
wall_run("wi_l", -XW, GXI - GW / 2 - 0.4, YI, True, True)
wall_run("wi_r", GXI + GW / 2 + 0.4, XW, YI, True, True)
for sd in (-1, 1):
    wall_run("ws%d" % sd, YO + T / 2 + 0.7, YI - T / 2 - 0.7, sd * XW, False, False)
    K.box(root, "corner_o%d" % sd, (sd * XW, YO, GT / 2), (T + 0.2, T + 0.2, GT), P['granite_dk'], col=True)
    K.box(root, "corner_i%d" % sd, (sd * XW, YI, GT / 2), (T + 0.2, T + 0.2, GT), P['granite_dk'], col=True)


def gate(tag, gx, gy, big):
    h = 4.6 if big else 3.8
    pw = 0.5 if big else 0.4
    for sd in (-1, 1):
        x = gx + sd * (GW / 2 + 0.2)
        K.box(root, "%s_post%d" % (tag, sd), (x, gy, h / 2), (pw, pw + 0.2, h), P['beam'], col=True)
        K.box(root, "%s_foot%d" % (tag, sd), (x, gy, 0.15), (pw + 0.2, pw + 0.4, 0.3), P['granite_dk'])
        # kanat: içeri açık, duvara yaslı (menteşe direkte)
        hy = gy + (pw + 0.2) / 2 + 0.05
        K.box(root, "%s_leaf%d" % (tag, sd), (x - sd * 0.12, hy + GW / 4, (h - 0.7) / 2 + 0.1), (0.1, GW / 2 - 0.1, h - 0.9), P['beam2'], col=True)
        for q in range(3):
            K.box(root, "%s_strap%d_%d" % (tag, sd, q), (x - sd * 0.18, hy + GW / 4, 0.6 + q * (h - 1.6) / 2), (0.03, GW / 2 - 0.2, 0.1), P['iron'] if 'iron' in P else P['beam'])
    PH.beam(root, tag + "_kasagi", (gx - GW / 2 - 0.8, gy, h - 0.3), (gx + GW / 2 + 0.8, gy, h - 0.3), 0.3, 0.36, P['beam'])
    PH.beam(root, tag + "_nuki", (gx - GW / 2 - 0.3, gy, h - 1.1), (gx + GW / 2 + 0.3, gy, h - 1.1), 0.2, 0.24, P['beam'])
    K.box(root, tag + "_plaque", (gx, gy - 0.2, h - 0.7), (1.2, 0.06, 0.5), P['beam2'])
    S.curl_roof(root, tag + "_roof", gx - GW / 2 - 0.6, gx + GW / 2 + 0.6, gy - 0.9, gy + 0.9, h + 0.05, 32, 0.7 if big else 0.55, P, curl=0.55 if big else 0.4,
                cz=1.6, thick=0.3, kind='hip', snow=0.26, lee=0.2, gable_frac=0.5, nx=16, ny=8, col=True)
    for sd in (-1, 1):
        S.lantern(an, root, "%s_lan%d" % (tag, sd), (gx + sd * 1.3, gy - 0.25, h - 0.48), P, r=0.15, h=0.38, phase=sd + gx)


gate("go", GXO, YO, False)
gate("gi", GXI, YI, True)
# iç kapı yanında nobori sancakları (avlu tarafında)
for i, x in enumerate((GXI - 3.4, GXI + 3.4)):
    y = YI - T / 2 - 1.2
    K.cyl(root, "nb_pole%d" % i, (x, y, 2.6), 0.06, 5.2, P['beam'], segs=8, col=True)
    PH.beam(root, "nb_arm%d" % i, (x, y, 5.0), (x + 0.75, y, 5.0), 0.04, 0.04, P['beam'])
    fl = A.cloth(root, "nobori%d" % i, 0.7, 2.6, 3, 7, [P['banner'] if i == 0 else P['banner2']], origin=(x + 0.38, y, 4.98), thick=0.008)
    an.sheet("nobori%d" % i, fl, (x + 0.03, y, 4.98), (x + 0.73, y, 4.98), 2.6, cols=2, nseg=4, amp=12.0, k=1, lag=0.8, col_lag=0.5 + i)
    K.box(root, "nb_base%d" % i, (x, y, 0.2), (0.6, 0.6, 0.4), P['granite_dk'], col=True)
# yol: dış kapı önünden avluya, dönüş, iç kapıdan dışarı (sıkışmış kar şeridi + izler)
road = K.mat("M_tetsu_road_snow", (0.80, 0.82, 0.86), rough=0.8)
rut = K.mat("M_tetsu_rut", (0.55, 0.56, 0.60), rough=0.8)
for (a, b) in (((GXO, -7.0), (GXO, YO + 4.5)), ((GXO, YO + 4.5), (GXI, YO + 4.5)), ((GXI, YO + 4.5), (GXI, YI + 7.0))):
    c = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
    sx = abs(b[0] - a[0]) + 3.2; sy = abs(b[1] - a[1]) + 3.2
    if a[0] == b[0]:
        sx = 3.2
    else:
        sy = 3.2
    K.box(root, "road%d" % int(a[1] * 10 + a[0]), (c[0], c[1], 0.015), (sx, sy, 0.03), road)
    for sd in (-1, 1):
        if a[0] == b[0]:
            K.box(root, "rut%d_%d" % (int(a[1] * 10 + a[0]), sd), (c[0] + sd * 0.75, c[1], 0.035), (0.18, sy - 0.6, 0.01), rut)
        else:
            K.box(root, "rut%d_%d" % (int(a[1] * 10 + a[0]), sd), (c[0], c[1] + sd * 0.75, 0.035), (sx - 0.6, 0.18, 0.01), rut)
K.box(cx, "ground_snow", (0, 4.5, -0.1), (60, 50, 0.2), P['snow'])
RK.figure(cx, "fig_go", GXO, -2.0, 0.0)
RK.figure(cx, "fig_court", 0.0, 4.5, 0.0)
RK.figure(cx, "fig_gi", GXI, YI + 2.0, 0.0)
RK.finish(root, NAME, an, view=(-30, 28), zoom=0.85, details=(
    ("detail_outer", (GXO + 6.0, -9.0, 3.0), (GXO, YO, 2.5), 30),
    ("detail_court", (-8.0, 4.0, 6.5), (GXI, YI, 2.8), 30),
))
