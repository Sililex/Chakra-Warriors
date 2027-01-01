"""NAMI — balık mezat sundurması (cities2.txt nami: "1 mezat"; kuzeyde köprü çıkışı yakını). Kanon: Dalga Ülkesi yoksul liman
kasabası (refs/villages_small/nami Land_of_Waves.png: ahşap direkli, kahve-kırmızı kiremitli yapılar).
Düzen: rıhtım kotu 0 (beton döşeme 0,3 kaldırımlı), 10 (x) × 14 (y) açık sundurma: 12 ahşap direk (3 × 4 aks), beşik çatı
(mahya Y, eski kahve kiremit + kırmızı yamalar), çatı altı makas kirişleri. İçeride: mezatçı kürsüsü (0,64; 4 rıhtlı
basamak, korkuluk), balık sandık sıraları, tuz tezgâhı, asılı kantar, fiyat tahtası, asılı lambalar. Denize bakan (-Y)
saçağa uzatılmış branda tente (iki direkle gerili). Döşemede deniz yönüne eğimli oluk + ızgara.
Hareket: asılı lambalar ve kantar sallanır, branda tente rüzgârla kabarır, fiyat tahtasının bez perdesi dalgalanır.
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

NAME = "nami_auction_shed"
root, P, an, cx = S.setup(NAME, 'kiyi')
S.village(P, 'nami')
X0, X1, Y0, Y1 = -5.0, 5.0, -7.0, 7.0
FZ = 0.3
ZE = FZ + 3.6
wd, wdd = P['wood'], P['wood_dk']

# ---------------------------------------------------------------- döşeme + kaldırım basamağı + oluk
RK.block(root, "slab", X0 - 0.6, X1 + 0.6, Y0 - 0.6, Y1 + 0.6, -0.3, FZ, P['concrete'])
K.box(root, "slab_edge", (0, Y0 - 0.62, FZ / 2 - 0.05), (X1 - X0 + 1.24, 0.06, FZ + 0.2), P['concrete_dk'])
K.box(root, "gutter", (0, Y0 + 0.2, FZ - 0.02), (X1 - X0, 0.3, 0.04), P['concrete_dk'])
for k in range(18):
    K.box(root, "grate%d" % k, (X0 + 0.3 + k * (X1 - X0 - 0.6) / 17, Y0 + 0.2, FZ + 0.0), (0.04, 0.3, 0.03), P['iron'])
# kaldırım kenarına iki yerde tek rıht basamak (0,3 -> 2 × 0,15)
for i, x in enumerate((-2.5, 2.5)):
    for j in range(2):
        K.box(root, "step%d_%d" % (i, j), (x, Y0 - 0.6 - 0.34 + 0.17 * j, 0.075 * (j + 1)), (2.0, 0.68 - 0.34 * j, 0.15 * (j + 1)), P['concrete_dk'], col=True)
    K.ramp_col(root, "step_r%d" % i, x - 1.0, x + 1.0, Y0 - 0.6 - 0.68, Y0 - 0.6, 0.0, FZ, thick=0.3)

# ---------------------------------------------------------------- direkler (taş kaide) + kirişler + makaslar
xs = (X0, 0.0, X1); ys = [Y0 + (Y1 - Y0) * j / 3 for j in range(4)]
for i, x in enumerate(xs):
    for j, y in enumerate(ys):
        K.box(root, "base%d_%d" % (i, j), (x, y, FZ + 0.12), (0.42, 0.42, 0.24), P['stone'])
        if i == 1 and 0 < j < 3:
            K.box(root, "post%d_%d" % (i, j), (x, y, (FZ + ZE + 0.9) / 2 + 0.12), (0.24, 0.24, ZE + 0.9 - FZ - 0.24), wdd, col=True)
        else:
            K.box(root, "post%d_%d" % (i, j), (x, y, (FZ + ZE) / 2 + 0.12), (0.24, 0.24, ZE - FZ - 0.24), wdd, col=True)
for x in (X0, X1):
    PH.beam(root, "plate%d" % int(x), (x, Y0 - 0.2, ZE - 0.12), (x, Y1 + 0.2, ZE - 0.12), 0.26, 0.26, wd)
rise = (X1 - X0) / 2 * math.tan(math.radians(24))
for j, y in enumerate(ys):
    PH.beam(root, "tie%d" % j, (X0 - 0.15, y, ZE - 0.02), (X1 + 0.15, y, ZE - 0.02), 0.22, 0.24, wd)
    for s_ in (-1, 1):   # makas: iki çatı kirişi + dikme
        PH.beam(root, "raf%d_%d" % (j, s_), (s_ * (X1 + 0.1), y, ZE + 0.05), (0, y, ZE + rise - 0.15), 0.16, 0.2, wdd)
        PH.beam(root, "strut%d_%d" % (j, s_), (s_ * 1.2, y, ZE + 0.1), (s_ * 2.3, y, ZE + rise * 0.52), 0.12, 0.12, wdd)
    PH.beam(root, "king%d" % j, (0, y, ZE + 0.1), (0, y, ZE + rise - 0.15), 0.16, 0.16, wdd)
PH.beam(root, "ridgebeam", (0, Y0 - 0.3, ZE + rise - 0.1), (0, Y1 + 0.3, ZE + rise - 0.1), 0.2, 0.24, wd)
zr = RK.roof(root, "roof", X0, X1, Y0, Y1, ZE + 0.15, P, axis='Y', pitch=24, ov=0.9, kind='tile')
S.roof_patches(root, "patch", 0.0, (X1 - X0) / 2, Y0 - 0.6, Y1 + 0.6, ZE + 0.15, 24, 0.9, 0.14, [P['patch'], P['patch2']], seed=11, n=6, axis='Y', rib_m=P['patch2'])

# ---------------------------------------------------------------- mezatçı kürsüsü (arka orta, 0,64) + basamak + korkuluk
KX0, KX1, KY0, KY1 = -1.6, 1.6, Y1 - 3.0, Y1 - 0.6
KZ = FZ + 0.64
RK.block(root, "podium", KX0, KX1, KY0, KY1, FZ, KZ, wd)
S.deck(root, "pod_top", KX0, KX1, KY0, KY1, KZ + 0.04, [wd, P['wood_lt']], along='X', step=0.3, seed=2)
RK.stairs(root, "pod_st", (0.0, KY0 - 4 * 0.34), 0, 1.2, FZ, KZ, P, kind='wood', rails=(False, False), fill=FZ)
RK.rail(root, "pod_rl", [(-0.65, KY0 + 0.05, KZ), (KX0 + 0.05, KY0 + 0.05, KZ), (KX0 + 0.05, KY1 - 0.05, KZ), (KX1 - 0.05, KY1 - 0.05, KZ),
                         (KX1 - 0.05, KY0 + 0.05, KZ), (0.65, KY0 + 0.05, KZ)], P, m=wdd)
K.box(root, "lectern", (0.9, KY1 - 0.9, KZ + 0.55), (0.6, 0.45, 1.1), wdd, col=True)
# fiyat tahtası (kürsü arkasındaki direk aksında) + üstünde bez perde (dalgalanır)
K.box(root, "board", (0, Y1 - 0.12, FZ + 2.6), (3.0, 0.08, 1.4), K.mat("M_nami_slate", (0.16, 0.20, 0.18), rough=0.8))
K.box(root, "board_fr", (0, Y1 - 0.08, FZ + 2.6), (3.2, 0.06, 1.6), wdd)
for k in range(5):
    K.box(root, "chalk%d" % k, (-1.0 + (k % 3) * 0.9, Y1 - 0.17, FZ + 3.0 - 0.25 * k), (0.6, 0.01, 0.06), P['white'])
cur = A.cloth(root, "curtain", 3.2, 0.5, 8, 3, [K.mat("M_nami_curtain", (0.24, 0.32, 0.52), rough=0.95)], origin=(0, Y1 - 0.25, FZ + 3.5), thick=0.008)
an.sheet("curtain", cur, (-1.6, Y1 - 0.25, FZ + 3.5), (1.6, Y1 - 0.25, FZ + 3.5), 0.5, cols=4, nseg=2, amp=8.0, k=1, lag=0.6, col_lag=0.6)

# ---------------------------------------------------------------- balık sandıkları (sıralar), tuz tezgâhı, buz küpü
rnd = random.Random(7)
crate_m = K.mat("M_nami_crate", (0.70, 0.62, 0.48))
for r, x in enumerate((-3.4, -2.2, 2.2, 3.4)):
    for j in range(6):
        y = Y0 + 1.4 + j * 1.25
        h = rnd.choice((1, 1, 2))
        for k in range(h):
            K.box(root, "crate%d_%d_%d" % (r, j, k), (x + rnd.uniform(-0.05, 0.05), y, FZ + 0.16 + 0.32 * k), (0.95, 0.65, 0.3), crate_m, rot=(0, 0, rnd.uniform(-0.06, 0.06)))
        if h == 1:
            for q in range(3):   # sandıkta balık
                K.cyl(root, "cfish%d_%d_%d" % (r, j, q), (x - 0.25 + 0.25 * q, y, FZ + 0.34), 0.06, 0.55, P['fish'], segs=6, axis='Y')
        S.colonly(root, "crate_c%d_%d" % (r, j), (x, y, FZ + 0.16 * h), (0.95, 0.65, 0.32 * h))
K.box(root, "salt_table", (0, Y0 + 2.2, FZ + 0.45), (2.4, 0.9, 0.9), wd, col=True)
for q in range(4):
    RK.rock(root, "salt%d" % q, (-0.8 + 0.5 * q, Y0 + 2.2, FZ + 0.92), 0.16, P['salt'], seed=q, flat=0.5, col=False)
K.box(root, "ice", (-1.2, Y1 - 1.6, FZ + 0.35), (0.9, 0.9, 0.7), K.mat("M_ice_block", (0.80, 0.90, 0.95), rough=0.2), col=True)

# ---------------------------------------------------------------- asılı kantar (orta aks kirişinden) + lambalar
sx, sy = 1.6, ys[1]
PH.beam(root, "scale_hook", (sx, sy, ZE - 0.14), (sx, sy, ZE - 0.4), 0.04, 0.04, P['iron'])
sc_objs = [PH.beam(root, "scale_rod", (sx, sy, ZE - 0.4), (sx, sy, ZE - 1.1), 0.03, 0.03, P['iron']),
           K.box(root, "scale_beam", (sx, sy, ZE - 1.1), (0.9, 0.04, 0.05), P['bronze']),
           K.cyl(root, "scale_pan", (sx - 0.38, sy, ZE - 1.65), 0.24, 0.05, P['bronze'], segs=10),
           K.cyl(root, "scale_wt", (sx + 0.42, sy, ZE - 1.35), 0.05, 0.12, P['iron'], segs=8)]
sc_objs.append(PH.pipe(root, "scale_ch", (sx - 0.38, sy, ZE - 1.1), (sx - 0.38, sy, ZE - 1.62), 0.008, P['iron'], segs=4))
an.sway("scale", (sx, sy, ZE - 0.4), sc_objs, amp=(3.0, 4.0), k=(1, 1), phase=(0.3, 1.0), length=0.7)
for i, (x, y) in enumerate(((-2.6, ys[1]), (2.6, ys[2]), (-2.6, ys[2]), (2.6, ys[1] - 0.0 + 2.2))):
    PH.pipe(root, "lamp_cord%d" % i, (x, y, ZE - 0.02), (x, y, ZE - 0.55), 0.01, P['rope'], segs=4)
    lamp = [K.cyl(root, "lamp_shade%d" % i, (x, y, ZE - 0.62), 0.24, 0.14, P['iron'], segs=10, r2=0.06),
            K.cyl(root, "lamp_bulb%d" % i, (x, y, ZE - 0.72), 0.08, 0.12, P['warm'], segs=8)]
    an.sway("lamp%d" % i, (x, y, ZE - 0.02), lamp, amp=(4.0, 3.0), k=(1, 1), phase=(i * 1.2, i), length=0.6)

# ---------------------------------------------------------------- deniz yönü (-Y) branda tente (iki direk + çatı saçağı)
TY = Y0 - 3.2
for s_ in (-1, 1):
    K.box(root, "awn_post%d" % s_, (s_ * 4.0, TY, FZ + 1.3 - 0.15), (0.14, 0.14, 2.6), wdd, col=True)
    A.sag_rope(root, "awn_guy%d" % s_, (s_ * 4.0, TY, FZ + 2.5), (s_ * 4.6, TY - 1.2, FZ - 0.3), 0.05, 0.012, P['rope'], n=6)
bm = bmesh.new()
nu, nv = 10, 5
z_in = ZE - 0.05; z_out = FZ + 2.45
vs = [[bm.verts.new((-4.0 + 8.0 * i / nu, Y0 - 0.9 + (TY - Y0 + 0.9) * j / nv, z_in + (z_out - z_in) * j / nv - 0.12 * math.sin(math.pi * j / nv)))
       for i in range(nu + 1)] for j in range(nv + 1)]
for j in range(nv):
    for i in range(nu):
        bm.faces.new([vs[j][i], vs[j][i + 1], vs[j + 1][i + 1], vs[j + 1][i]])
bmesh.ops.solidify(bm, geom=bm.faces[:], thickness=0.015)
awn = S.obj_from_bm(root, "awning", bm, K.mat("M_nami_awning", (0.84, 0.80, 0.70), rough=0.95))
PH.pipe(root, "awn_bar", (-4.1, TY, z_out), (4.1, TY, z_out), 0.04, wd, segs=6)
RK.billow(an, "awn", awn, [(-2.0, (Y0 + TY) / 2 - 0.5, (z_in + z_out) / 2), (2.0, (Y0 + TY) / 2 - 0.5, (z_in + z_out) / 2)], (0, 0, 1), 1.4,
          amp=0.12, k=1, edge_fn=lambda p: max(0.0, min(1.0, (p.y - TY) / 0.6, (Y0 - 0.9 - p.y) / 0.6, (4.0 - abs(p.x)) / 0.6)))
# tente altında kaldırım (tente alanı rıhtım düzlemi 0)

K.box(cx, "quay_ctx", (0, 0, -0.5), (40, 40, 1.0), K.mat("_ctx_quay", (0.62, 0.62, 0.58)))
RK.figure(cx, "fig_pod", 0.4, KY0 + 1.0, KZ + 0.04)
RK.figure(cx, "fig_floor", -1.0, -1.0, FZ)
RK.figure(cx, "fig_awn", 1.0, Y0 - 2.0, 0.0)
RK.finish(root, NAME, an, view=(35, 22), zoom=0.8, details=(
    ("detail_inside", (-3.5, -9.5, 2.4), (0.5, 2.0, 1.6), 28),
    ("detail_podium", (3.5, 1.0, 2.6), (0.0, Y1 - 1.5, 1.6), 30),
))
