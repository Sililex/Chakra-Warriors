"""TANI — nehir üstü yüksek köprü ("6–4 yüksek köprü; nehir üstünde eklenen tüm bağlantılara ayak kontrolü", cities2.txt;
DUNYA_PLANI §8.6 "kanyonun iki tarafı köprülerle bağlı"). Kanon Tanigakure görseli yok -> vadi köprüsü tipi: dar yarıkta
iki kıyı kayasından kademeli konsol (hanegi) kirişlerle uzanan, ortası düz kiriş açıklıklı ahşap köprü (Japon kanyon köprüsü
yapısı; ayaklar suya inmez, iki ayağı kıyı kayasında).
Düzen (köprü ekseni X): su 0, taban -2. Kıyı kayaları x ±13..±25, üstü 14,0 düz (yamaç yolu). Kaya yüzünde kesme taş
mesnet duvarı (x ±13,6, kot 7,5..13,9). Her mesnetten 4 kat konsol kiriş (4'er kiriş, 0,36 kesit): alttan üste 1,5 / 3 / 4,5 / 6 m
taşar, kirişler mesnede 3 m gömülü; her katın ucu küçük kiremit saçakla korunur (kiriş başı çürümesin). Ortada 16 m iki ana
kiriş üst konsol uçlarına oturur; tabliye 2,4 m (14,0), korkuluk 1,1 m, köprü başlarında fener direkleri.
Hareket: köprü başı fenerleri sallanır, orta korkuluğa bağlı adak bez şeritleri dalgalanır, kaya diplerinde akıntı köpüğü.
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
import _small_kit2 as S

NAME = "tani_high_bridge"
root, P, an, cx = S.setup(NAME, 'kaya')
S.village(P, 'tani')
ZD = 14.0            # tabliye üstü
XF = 13.6            # mesnet yüzü
W = 2.4              # tabliye net genişlik
wd, wdd, st, sd = P['wood'], P['wood_dk'], P['stone'], P['stone_dk']

for sg in (-1, 1):
    # ---------------------------------------------------------------- kıyı kayası (tabana iner) + mesnet duvarı
    # kıyı yarı (yarık duvarı): nehir boyunca (Y) uzun, dik yüzlü kaya kütleleri; üstü yamaç yolu kotunda düz
    rx0, rx1 = (XF - 0.1, XF + 16.0) if sg > 0 else (-XF - 16.0, -XF + 0.1)
    S.strata_cliff(root, "cliff%d" % sg, rx0, rx1, -15.0, 15.0, -2.0, ZD - 0.05,
                   [P['rock'], P['rock_dk'], P['rock'], P['stone_dk']], seed=3 + sg, jag=(sg > 0, sg < 0, True, True), out=2.2, fallen=7)
    x_in = sg * XF; x_back = sg * (XF + 2.6)
    RK.block(root, "abut%d" % sg, min(x_in, x_back), max(x_in, x_back), -2.4, 2.4, 7.5, ZD - 0.1, sd)
    S.coursed(root, "abut_f%d" % sg, (x_in, 2.4), (x_in, -2.4), 7.5, ZD - 0.1, st, sd, out=(-sg, 0), bw=1.1, bh=0.5, seed=5 + sg,
              holes=[(0.4, 4.4, 11.3, 13.65)])
    for s2 in (-1, 1):
        S.coursed(root, "abut_s%d_%d" % (sg, s2), (x_in, s2 * 2.4), (x_back, s2 * 2.4), 7.5, ZD - 0.1, st, sd, out=(0, s2), bw=1.1, bh=0.5, seed=9 + sg + s2)
    # yamaç yolu döşemesi (kaya üstü) + çarpışma
    for i in range(8):
        x0 = sg * (XF + 0.0 + i * 1.3); x1 = sg * (XF + 1.3 + i * 1.3)
        K.box(root, "pave%d_%d" % (sg, i), ((x0 + x1) / 2, random.Random(i).uniform(-0.05, 0.05), ZD - 0.06), (1.24, 3.0, 0.12), st if i % 2 else sd)
    S.colonly(root, "path%d" % sg, (sg * (XF + 5.2), 0, ZD - 0.1), (10.4, 3.2, 0.2))
    # ---------------------------------------------------------------- konsol kiriş katları (alttan üste)
    for L in range(4):
        zc = ZD - 0.6 - 0.62 * (3 - L)
        proj = 1.5 * (L + 1)
        xt = sg * (XF - proj)
        for j, y in enumerate((-0.95, -0.32, 0.32, 0.95)):
            PH.beam(root, "hn%d_%d_%d" % (sg, L, j), (sg * (XF + 3.0), y, zc), (xt, y, zc), 0.36, 0.38, wdd if (L + j) % 2 else wd)
        # uçta enine bağ kirişi
        PH.beam(root, "hx%d_%d" % (sg, L), (xt + sg * 0.25, -1.3, zc + 0.02), (xt + sg * 0.25, 1.3, zc + 0.02), 0.22, 0.3, wdd)
        # kiriş başı saçağı (küçük beşik kiremit; ahşabı yağmurdan korur) — alt katlarda üst katın altında kalır
        if L < 3:
            xr0 = xt - sg * 0.15; xr1 = xt + sg * 0.95
            for s2 in (-1, 1):
                yy0, yy1 = s2 * 1.55, 0.0
                K.side_prism(root, "eave%d_%d_%d" % (sg, L, s2), [(yy0, zc + 0.24), (yy1, zc + 0.5), (yy1, zc + 0.58), (yy0, zc + 0.32)],
                             min(xr0, xr1), max(xr0, xr1), P['roof'])
        # yan kuyruk payandası (her kat ucunu alttaki kata bağlar)
        if L > 0:
            for y in (-0.95, 0.95):
                PH.beam(root, "hs%d_%d_%d" % (sg, L, int(y * 10)), (sg * (XF - 1.5 * L) + sg * 0.1, y, zc - 0.62 - 0.2), (xt + sg * 0.3, y, zc - 0.2), 0.14, 0.14, wdd)
    # konsol bloğu çarpışması (kademeli kütle)
    for L in range(4):
        zc = ZD - 0.6 - 0.62 * (3 - L); proj = 1.5 * (L + 1)
        S.colonly(root, "hcol%d_%d" % (sg, L), (sg * (XF - proj / 2), 0, zc), (proj, 2.3, 0.42))

# ---------------------------------------------------------------- orta açıklık: iki ana kiriş + tabliye + korkuluk
xe = XF - 6.0
for y in (-0.95, 0.95):
    PH.beam(root, "girder%d" % int(y * 10), (-xe - 0.6, y, ZD - 0.3), (xe + 0.6, y, ZD - 0.3), 0.36, 0.42, wdd)
# tabliye: mesnet arkasından mesnet arkasına (kaya üstündeki yola bağlanır)
S.deck(root, "deck", -XF - 0.2, XF + 0.2, -W / 2 - 0.1, W / 2 + 0.1, ZD, [wd, P['wood_lt'], wdd], along='Y', step=0.32, t=0.1, seed=3)
for s2 in (-1, 1):
    RK.block(root, "curb%d" % s2, -XF, XF, s2 * (W / 2 + 0.02) - 0.08, s2 * (W / 2 + 0.02) + 0.08, ZD - 0.1, ZD + 0.12, wdd, col=False)
    RK.rail(root, "rail%d" % s2, [(-XF - 0.6, s2 * (W / 2 + 0.02), ZD), (XF + 0.6, s2 * (W / 2 + 0.02), ZD)], P, h=1.1, spacing=1.8, m=wdd)
# köprü başı fener direkleri (4) + asılı fenerler
for i, (x, y) in enumerate(((-XF - 0.9, -1.6), (-XF - 0.9, 1.6), (XF + 0.9, -1.6), (XF + 0.9, 1.6))):
    K.box(root, "lpost%d" % i, (x, y, ZD + 1.25), (0.22, 0.22, 2.5), wdd, col=True)
    K.box(root, "lpost_base%d" % i, (x, y, ZD + 0.15), (0.45, 0.45, 0.3), st)
    ox = 0.55 if x < 0 else -0.55
    PH.beam(root, "larm%d" % i, (x, y, ZD + 2.35), (x + ox, y, ZD + 2.35), 0.08, 0.1, wdd)
    S.lantern(an, root, "lan%d" % i, (x + ox * 0.9, y, ZD + 2.3), P, r=0.15, h=0.38, phase=i * 0.9)
# orta korkuluğa bağlı adak bez şeritleri (iki yanda 3'er)
strip_m = [K.mat("M_tani_votive_white", (0.92, 0.90, 0.84), rough=0.95), K.mat("M_tani_votive_red", (0.72, 0.20, 0.16), rough=0.95)]
for s2 in (-1, 1):
    for k in range(3):
        x = -1.6 + 1.6 * k
        y = s2 * (W / 2 + 0.09)
        st_o = A.cloth(root, "votive%d_%d" % (s2, k), 0.14, 0.75, 1, 4, [strip_m[(k + (s2 > 0)) % 2]], origin=(x, y, ZD + 1.06), thick=0.006)
        an.sheet("votive%d_%d" % (s2, k), st_o, (x - 0.07, y, ZD + 1.06), (x + 0.07, y, ZD + 1.06), 0.75, cols=2, nseg=3, amp=14.0, k=1,
                 lag=0.8, col_lag=0.2 + k * 0.9, side=0.4)
        K.box(root, "votive_knot%d_%d" % (s2, k), (x, y, ZD + 1.1), (0.08, 0.06, 0.08), strip_m[(k + (s2 > 0)) % 2])
# kaya diplerinde akıntı köpüğü
for i, (x, y, r) in enumerate(((-12.6, -2.6, 1.3), (-13.4, 2.9, 1.5), (12.8, 2.4, 1.4), (13.3, -3.0, 1.2), (-11.9, 0.3, 0.9), (12.2, -0.6, 1.0))):
    S.foam_ring(root, an, "foam%d" % i, x, y, r, P, wl=0.0, k=2, phase=i * 1.3, amp=0.04)

RK.water_plane(cx, -40, 40, -30, 30, z=0.0, bed=-2.0)
for sg in (-1, 1):
    K.box(cx, 'bank%d' % sg, (sg * 40, 0, (ZD - 2) / 2), (28, 60, ZD + 2), K.mat('_ctx_bank', (0.62, 0.52, 0.42)))
RK.figure(cx, "fig_mid", 0.0, 0.5, ZD)
RK.figure(cx, "fig_bank", XF + 3.0, 0.0, ZD)
RK.finish(root, NAME, an, view=(30, 18), zoom=0.85, details=(
    ("detail_cantilever", (-6.0, -14.0, 9.0), (-10.0, 0.0, 12.5), 32),
    ("detail_deck", (-3.0, -3.5, ZD + 2.2), (4.0, 0.5, ZD + 0.8), 30),
))
