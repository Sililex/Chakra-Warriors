"""TETSU — granit taban + kömür karası kirişler + kalın kar çatı (köşeleri kalkık) ev / samuray koğuşu (görev tarifi;
DUNYA_PLANI Demir Ülkesi: karlı dağlar, samuraylar). Kanon: refs/villages_small/tetsu (LandofIron.png karlı tepeler,
Samurai.png karda beyaz zırhlı samuraylar) — köy yapısının kanon görseli yok, tarif + Japon dağ evi (kar ülkesi) mantığı.
Rüzgâr -Y'den eser: kar çatıda ve duvar dibinde rüzgâraltında (+Y) kalınlaşır.
Varyant a (ev): 8×10, granit taban 1,12 (karın üstünde döşeme), 7 rıhtlı granit merdiven + kar kalkanlı giriş sundurması
  (kendi küçük kıvrık çatısı), sıvalı dolgu + kömür karası iskelet, sıcak ışıklı shoji pencereler, kalça (hip) kar çatı;
  arka (+Y) duvar dibinde kar yığını, saçakta buz sarkıtları, kapıda noren, sundurmada fener.
Varyant b (koğuş): 8×16 iki katlı uzun yapı, irimoya çatı, ön cephe boyunca kar örtülü saçak altı geçit (engawa) + iki giriş,
  yan duvarda üst kata çıkan dış ahşap merdiven (kar saçağı altında, 12 + sahanlık), üst kat kapısı; koğuş sancağı.
Hareket: noren / sancak rüzgârla dalgalanır, fener sallanır.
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

V = RK.variant('a')
NAME = "tetsu_house_" + V
root, P, an, cx = S.setup(NAME, 'kar')
S.village(P, 'tetsu')
G = 1.12
rnd = random.Random(3 if V == 'a' else 7)


def granite_base(x0, x1, y0, y1):
    RK.block(root, "base", x0 - 0.3, x1 + 0.3, y0 - 0.3, y1 + 0.3, -0.4, G, P['granite'])
    for (p0, p1, o) in (((x0 - 0.3, y0 - 0.3), (x1 + 0.3, y0 - 0.3), (0, -1)), ((x1 + 0.3, y0 - 0.3), (x1 + 0.3, y1 + 0.3), (1, 0)),
                        ((x0 - 0.3, y1 + 0.3), (x1 + 0.3, y1 + 0.3), (0, 1)), ((x0 - 0.3, y0 - 0.3), (x0 - 0.3, y1 + 0.3), (-1, 0))):
        S.coursed(root, "base_c%d%d" % (o[0] + 1, o[1] + 1), p0, p1, -0.3, G, P['granite'], P['granite_dk'], out=o, bw=2.0, bh=0.5, seed=o[0] * 3 + o[1] + 5)
    K.box(root, "base_cap", ((x0 + x1) / 2, (y0 + y1) / 2, G + 0.03), (x1 - x0 + 0.7, y1 - y0 + 0.7, 0.06), P['granite_dk'])


def icicles(x0, x1, y, z, n, seed):
    r = random.Random(seed)
    bm = bmesh.new()
    for k in range(n):
        x = x0 + (x1 - x0) * (k + r.uniform(0.2, 0.8)) / n
        L = r.uniform(0.2, 0.6)
        bmesh.ops.create_cone(bm, cap_ends=True, segments=4, radius1=0.04, radius2=0.002, depth=L,
                              matrix=Matrix.Translation((x, y, z - L / 2)) @ Matrix.Rotation(math.pi, 4, 'X'))
    S.obj_from_bm(root, "icicles%d" % seed, bm, P['ice'])


if V == 'a':
    X0, X1, Y0, Y1 = -4.0, 4.0, -5.0, 5.0
    granite_base(X0, X1, Y0, Y1)
    FZ = G + 0.06
    ZE = FZ + 3.0
    S.deck(root, "floor", X0 + 0.2, X1 - 0.2, Y0 + 0.2, Y1 - 0.2, FZ, [P['beam2'], P['beam']], along='X', step=0.4, seed=2, col=True)
    S.tetsu_wall(root, "wf", X0, X1, Y0 - 0.1, Y0 + 0.1, FZ, ZE, P, holes=[(-0.6, 0.6, FZ, FZ + 2.1)], wins=[(-3.2, -1.6, FZ + 1.0, FZ + 2.1), (1.6, 3.2, FZ + 1.0, FZ + 2.1)])
    S.tetsu_wall(root, "wb", X0, X1, Y1 - 0.1, Y1 + 0.1, FZ, ZE, P, wins=[(-1.0, 1.0, FZ + 1.2, FZ + 2.1)])
    S.tetsu_wall(root, "wl", X0 - 0.1, X0 + 0.1, Y0, Y1, FZ, ZE, P, wins=[(-2.8, -1.0, FZ + 1.0, FZ + 2.1), (1.0, 2.8, FZ + 1.0, FZ + 2.1)])
    S.tetsu_wall(root, "wr", X1 - 0.1, X1 + 0.1, Y0, Y1, FZ, ZE, P, wins=[(-0.9, 0.9, FZ + 1.0, FZ + 2.1)])
    S.door(root, "door", (0.0, Y0 - 0.1, FZ), 1.2, 2.1, '-Y', P, leaf_m=P['beam2'], frame_m=P['beam'])
    zr, hfn = S.curl_roof(root, "roof", X0, X1, Y0, Y1, ZE + 0.1, 30, 1.2, P, curl=0.6, cz=2.4, thick=0.34, kind='hip', snow=0.32, lee=0.3)
    # giriş sundurması: 7 rıht merdiven + iki direk + küçük kıvrık çatı
    s = RK.stairs(root, "st", (0.0, Y0 - 0.3 - 7 * 0.34 - 1.2), 0, 2.0, 0.0, G, P, kind='stone', rails=(False, False), fill=-0.4, m=P['granite'], m_side=P['granite_dk'])
    RK.block(root, "porch", -1.3, 1.3, Y0 - 1.5, Y0 - 0.3, -0.4, G, P['granite'])
    for sd in (-1, 1):
        K.box(root, "pp%d" % sd, (sd * 1.15, Y0 - 1.35, G + 1.25), (0.2, 0.2, 2.5), P['beam'], col=True)
    PH.beam(root, "pbeam", (-1.4, Y0 - 1.35, G + 2.55), (1.4, Y0 - 1.35, G + 2.55), 0.2, 0.24, P['beam'])
    S.curl_roof(root, "proof", -1.3, 1.3, Y0 - 1.6, Y0 - 0.2, G + 2.75, 28, 0.45, P, curl=0.3, cz=0.9, thick=0.2, kind='hip', snow=0.18, lee=0.0, nx=10, ny=6, col=False)
    nr = A.cloth(root, "noren", 1.2, 0.7, 6, 3, [P['banner2']], origin=(0.0, Y0 - 0.2, FZ + 2.1), thick=0.008)
    an.sheet("noren", nr, (-0.6, Y0 - 0.2, FZ + 2.1), (0.6, Y0 - 0.2, FZ + 2.1), 0.7, cols=3, nseg=2, amp=10.0, k=1, lag=0.6, col_lag=0.6)
    S.lantern(an, root, "lan", (0.95, Y0 - 1.35, G + 2.42), P, r=0.15, h=0.38)
    for (a, b, y, z) in ((X0 - 1.0, X1 + 1.0, Y0 - 1.15, ZE - 0.35), (X0 - 1.0, X1 + 1.0, Y1 + 1.15, ZE - 0.35)):
        icicles(a + 0.4, b - 0.4, y, z, 16, int(y * 10) % 97 + 3)
    S.snow_drift(root, "drift_b", (X0 - 0.3, Y1 + 0.32), (X1 + 0.3, Y1 + 0.32), 0.0, 2.4, 1.0, P['snow'], out=(0, 1), seed=2, n=8)
    S.snow_drift(root, "drift_r", (X1 + 0.32, Y0 + 2.0), (X1 + 0.32, Y1 + 0.3), 0.0, 1.2, 0.5, P['snow'], out=(1, 0), seed=4)
    RK.figure(cx, "fig_door", 0.0, Y0 - 1.0, G)
    RK.figure(cx, "fig_in", 1.5, 0.0, FZ)
    view = (-30, 16)
    dets = (("detail_porch", (3.5, -12.0, 3.0), (0.0, Y0 - 1.0, 2.2), 30), ("detail_lee", (8.0, 12.0, 4.0), (0.0, Y1, 2.5), 30))
else:
    X0, X1, Y0, Y1 = -8.0, 8.0, -4.0, 4.0
    granite_base(X0, X1, Y0 - 1.6, Y1)
    FZ = G + 0.06
    Z2 = FZ + 3.0
    ZE = Z2 + 2.9
    S.deck(root, "floor", X0 + 0.2, X1 - 0.2, Y0 - 1.5, Y1 - 0.2, FZ, [P['beam2'], P['beam']], along='Y', step=0.6, seed=3, col=True)
    for lvl, (za, zb) in enumerate(((FZ, Z2), (Z2, ZE))):
        hf = [(-5.6, -4.4, za, za + 2.1), (4.4, 5.6, za, za + 2.1)] if lvl == 0 else []
        wf = [(-7.0, -5.8, za + 1.0, za + 2.0), (-3.6, -0.6, za + 1.0, za + 2.0), (0.6, 3.6, za + 1.0, za + 2.0), (5.8, 7.0, za + 1.0, za + 2.0)] if lvl == 0 else \
             [(-7.0, -4.2, za + 0.9, za + 1.9), (-2.4, 2.4, za + 0.9, za + 1.9), (4.2, 7.0, za + 0.9, za + 1.9)]
        S.tetsu_wall(root, "wf%d" % lvl, X0, X1, Y0 - 0.1, Y0 + 0.1, za, zb, P, holes=hf, wins=wf, step=2.7)
        S.tetsu_wall(root, "wb%d" % lvl, X0, X1, Y1 - 0.1, Y1 + 0.1, za, zb, P, wins=[(-5.0, -2.0, za + 1.2, za + 2.0), (2.0, 5.0, za + 1.2, za + 2.0)] if lvl == 0 else [], step=2.7)
        S.tetsu_wall(root, "wl%d" % lvl, X0 - 0.1, X0 + 0.1, Y0, Y1, za, zb, P, wins=[(-1.0, 1.0, za + 1.0, za + 2.0)], step=2.7)
        hr = [(2.5, 3.5, za, za + 2.1)] if lvl == 1 else []
        S.tetsu_wall(root, "wr%d" % lvl, X1 - 0.1, X1 + 0.1, Y0, Y1, za, zb, P, holes=hr, wins=[] if lvl == 1 else [(-1.0, 1.0, za + 1.0, za + 2.0)], step=2.7)
        K.box(root, "band%d" % lvl, (0, Y0 - 0.15, zb), (X1 - X0 + 0.2, 0.12, 0.26), P['beam'])
    for x in (-5.0, 5.0):
        S.door(root, "door%d" % int(x), (x, Y0 - 0.1, FZ), 1.2, 2.1, '-Y', P, leaf_m=P['beam2'], frame_m=P['beam'])
    S.door(root, "door_up", (X1 + 0.1, 3.0, Z2), 1.0, 2.1, '+X', P, leaf_m=P['beam2'], frame_m=P['beam'])
    zr, hfn = S.curl_roof(root, "roof", X0, X1, Y0, Y1, ZE + 0.1, 32, 1.2, P, curl=0.65, cz=2.6, thick=0.36, kind='hip', snow=0.34, lee=0.32, gable_frac=0.55, nx=30, ny=14)
    # engawa saçağı (ön cephe boyunca, tek eğimli kar örtülü)
    for k in range(5):
        x = X0 + 0.3 + k * (X1 - X0 - 0.6) / 4
        K.box(root, "eng_p%d" % k, (x, Y0 - 1.45, FZ + 1.3), (0.2, 0.2, 2.6), P['beam'], col=True)
    PH.beam(root, "eng_beam", (X0, Y0 - 1.45, FZ + 2.62), (X1, Y0 - 1.45, FZ + 2.62), 0.2, 0.24, P['beam'])
    sl = math.atan(0.5 / 1.6)
    K.box(root, "eng_roof", (0, Y0 - 0.85, FZ + 2.95), (X1 - X0 + 0.6, 1.9, 0.18), P['roof'], rot=(sl, 0, 0), col=True)
    K.box(root, "eng_snow", (0, Y0 - 0.82, FZ + 3.12), (X1 - X0 + 0.4, 1.8, 0.2), P['snow'], rot=(sl, 0, 0))
    for x in (-5.0, 5.0):
        s = RK.stairs(root, "st%d" % int(x), (x, Y0 - 1.9 - 7 * 0.34), 0, 1.8, 0.0, G, P, kind='stone', rails=(False, False), fill=-0.4, m=P['granite'], m_side=P['granite_dk'])
    # sağ yan dış ahşap merdiven: granit taban uzantısı (G) -> üst kat kapısı (Z2), 12 + 2,4 m sahanlık + 8, saçak altında
    RK.block(root, "base_ext", X1 + 0.3, X1 + 2.1, Y0 - 1.9, Y1 + 0.3, -0.4, G, P['granite'])
    K.box(root, "base_ext_cap", (X1 + 1.2, (Y0 - 1.9 + Y1 + 0.3) / 2, G + 0.03), (1.86, Y1 - Y0 + 2.26, 0.06), P['granite_dk'])
    s2 = RK.stairs(root, "ext", (X1 + 1.2, Y0 - 1.6), 0, 1.4, G, Z2, P, kind='wood', rails=(True, False), fill=None, m=P['beam2'], m_side=P['beam'])
    print("EXT_END", s2['end'])
    zl = G + 10 * s2['R']            # ara sahanlık kotu (10 rıhttan sonra)
    yl0 = Y0 - 1.6 + 10 * 0.34
    for (x, y) in ((X1 + 0.6, yl0 + 0.1), (X1 + 1.8, yl0 + 0.1), (X1 + 0.6, yl0 + 2.3), (X1 + 1.8, yl0 + 2.3)):
        K.box(root, "mlp%d_%d" % (int(x * 10), int(y * 10)), (x, y, (G + zl) / 2), (0.14, 0.14, zl - G), P['beam'], col=True)
    ey = s2['end'][1]
    S.deck(root, "ext_land", X1 + 0.3, X1 + 2.1, ey, Y1 + 0.3, Z2, [P['beam2']], along='X', step=0.3, seed=6)
    for (x, y) in ((X1 + 2.0, ey + 0.1), (X1 + 2.0, Y1 + 0.2)):
        K.box(root, "elp%d" % int(y * 10), (x, y, (G + Z2) / 2), (0.16, 0.16, Z2 - G), P['beam'], col=True)
    RK.rail(root, "ext_rl", [(X1 + 2.05, ey + 0.05, Z2), (X1 + 2.05, Y1 + 0.25, Z2), (X1 + 0.35, Y1 + 0.25, Z2)], P, m=P['beam'])
    # koğuş sancağı (yan direkte, dikey nobori)
    K.box(root, "flag_pole", (X0 - 1.2, Y0 - 2.0, G + 2.6), (0.1, 0.1, 5.2), P['beam'], col=True)
    PH.beam(root, "flag_arm", (X0 - 1.2, Y0 - 2.0, G + 5.0), (X0 - 0.3, Y0 - 2.0, G + 5.0), 0.05, 0.05, P['beam'])
    fl = A.cloth(root, "nobori", 0.8, 2.6, 3, 7, [P['banner']], origin=(X0 - 0.75, Y0 - 2.0, G + 4.98), thick=0.008)
    an.sheet("nobori", fl, (X0 - 1.15, Y0 - 2.0, G + 4.98), (X0 - 0.35, Y0 - 2.0, G + 4.98), 2.6, cols=2, nseg=4, amp=12.0, k=1, lag=0.8, col_lag=0.5)
    for x in (-5.0, 5.0):
        S.lantern(an, root, "lan%d" % int(x), (x + 1.0, Y0 - 1.45, FZ + 2.5), P, r=0.15, h=0.38, phase=x, segs=8, ribs=4)
    icicles(X0 - 0.6, X1 + 0.6, Y1 + 1.15, ZE - 0.38, 14, 5)
    icicles(X0, X1, Y0 - 1.9, FZ + 2.55, 10, 9)
    S.snow_drift(root, "drift_b", (X0 - 0.3, Y1 + 0.32), (X1 + 0.3, Y1 + 0.32), 0.0, 2.6, 1.1, P['snow'], out=(0, 1), seed=3, n=10)
    RK.figure(cx, "fig_eng", -2.0, Y0 - 1.0, FZ)
    RK.figure(cx, "fig_up", X1 + 1.2, 3.6, Z2)
    view = (-30, 16)
    dets = (("detail_front", (-4.0, -14.0, 3.5), (-2.0, Y0, 2.5), 30), ("detail_stair", (16.0, 6.0, 5.0), (X1 + 1.0, 1.0, 3.0), 30))
K.box(cx, "ground_snow", (0, 0, -0.1), (60, 60, 0.2), P['snow'])
RK.finish(root, NAME, an, view=view, zoom=0.85, details=dets)
