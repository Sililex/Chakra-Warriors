"""SHIMO ev tipi B: UZUN AMBAR-EV + SAÇAK ALTI GEÇİŞ — cities2 Shimo: "Kuzey rüzgârına arkasını dönen uzun ambarlar ... 1–5
saçak altı geçiş." + "8×10 katranlı ahşap, 49° çatı, amber pencere". Gerçek karşılığı: kar ülkesindeki gangi (saçak altı
yürüme yolu) — kar yağarken komşular örtülü tahta yoldan geçer.
Düzen: 7 x 18 katranlı ahşap uzun yapı (doğu yarısı ambar, batı yarısı konut), taş temel 0,32. Kuzey duvarı tamamen kör
(rüzgâr), kuzey çatısı neredeyse yere iner gibi uzun saçaklı. Güney cephe boyunca 2,4 m derin SAÇAK ALTI GEÇİŞ: tek eğimli
çatı + 9 direk + yerden 0,32 tahta döşeme (2 rıhtlı uçlar, ayrı yürüme çarpışması); geçiş bitişik evlere devam etmek için
iki ucu açık. Ambar kanadında çift sürgülü kapı + üst alında saman kapağı, mahya kirişinden sarkan makara ve kanca (sallanır).
Konut kanadında amber pencereler, kapı, baca (ocak altında). Kar: güney (rüzgâraltı) çatıda kalın, geçişin önünde döşeme
kenarı boyunca kürenmiş kar seddi (geçiş içi temiz), doğu ucunda savrulma birikintisi; kuzeyde ince.
Hareket: makara kancası ve ipi, iki fener, geçişteki kurutma bezleri.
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
import _small_kit as S

NAME = "shimo_barn_long"
K.reset()
root = K.root(NAME)
P = S.pal('shimo')
an = KK.Anim(root, NAME)
cx = RK.ctx(NAME)

X0, X1, Y0, Y1 = -9.0, 9.0, 0.0, 7.0
ZF = 0.32
ZW = ZF + 3.2
T = 0.22
PITCH = 49
RK.block(root, "found", X0 - 0.15, X1 + 0.15, Y0 - 0.15, Y1 + 0.15, 0.0, ZF, P['stone'])
# güney cephe: batı konut (kapı + 2 pencere), doğu ambar (çift sürgülü kapı)
hol = [(-6.2, -5.2, ZF, ZF + 2.0), (-8.0, -6.8, ZF + 0.9, ZF + 1.9), (-4.4, -2.6, ZF + 0.9, ZF + 1.9), (2.0, 5.6, ZF, ZF + 2.8)]
RK.wall(root, "wf", X0, X1, Y0, Y0 + T, ZF, ZW, P['tar'], holes=hol)
RK.block(root, "wb", X0, X1, Y1 - T, Y1, ZF, ZW, P['tar'])
RK.block(root, "wl", X0 - T / 2, X0 + T / 2, Y0, Y1, ZF, ZW, P['tar'])
RK.block(root, "wr", X1 - T / 2, X1 + T / 2, Y0, Y1, ZF, ZW, P['tar'])
RK.block(root, "wmid", -1.0 - T / 2, -1.0 + T / 2, Y0, Y1, ZF, ZW, P['tar_lt'])          # ambar / konut ara duvarı
for i, (a, b) in enumerate(((-8.0, -6.8), (-4.4, -2.6))):
    S.window(root, "fw%d" % i, 'X', (a + b) / 2, Y0, ZF + 0.9, b - a, 1.0, P, glass=P['amber'], bars=2, hbars=1, frame=P['tar_lt'])
RK.door_frame(root, "df", -5.7, Y0 + 0.1, ZF, 1.0, 2.0, P, m=P['tar_lt'])
K.box(root, "door", (-5.7, Y0 + 0.14, ZF + 1.0), (0.95, 0.05, 1.98), P['tar_lt'])
for i, x in enumerate((2.95, 4.65)):
    K.box(root, "bdoor%d" % i, (x + (0.5 if i else -0.3), Y0 - 0.06, ZF + 1.4), (1.8, 0.08, 2.8), P['tar_lt'])
    for k in range(3):
        PH.beam(root, "bd_x%d_%d" % (i, k), (x + (0.5 if i else -0.3) - 0.85, Y0 - 0.11, ZF + 0.3 + k * 1.1), (x + (0.5 if i else -0.3) + 0.85, Y0 - 0.11, ZF + 0.3 + k * 1.1), 0.08, 0.04, P['tar'])
PH.beam(root, "bd_rail", (1.6, Y0 - 0.12, ZF + 2.9), (7.4, Y0 - 0.12, ZF + 2.9), 0.1, 0.08, P['iron'])
for k in range(10):
    z = ZF + 0.32 * (k + 1)
    PH.beam(root, "lap_b%d" % k, (X0, Y1 + 0.02, z), (X1, Y1 + 0.02, z), 0.02, 0.03, P['tar_lt'])
# ---------------------------------------------------------------- çatı + alınlar (doğu alnında saman kapağı)
zr = RK.roof(root, "roof", X0, X1, Y0, Y1, ZW, P, axis='X', pitch=PITCH, ov=0.6)
rise = (Y1 - Y0) / 2 * math.tan(math.radians(PITCH))
for xx in (X0, X1):
    RK.gable_wall(root, "gab%d" % int(xx), Y0, Y1, xx, ZW, rise, P['tar'], t=T, axis='Y')
K.box(root, "loft_door", (X1 + 0.13, (Y0 + Y1) / 2, ZW + 1.0), (0.06, 1.3, 1.4), P['tar_lt'])
HB = Vector((X1 + 1.3, (Y0 + Y1) / 2, ZW + 2.3))
PH.beam(root, "hoist", (X1 - 0.5, (Y0 + Y1) / 2, ZW + 2.3), tuple(HB), 0.2, 0.2, P['wood_dk'])
hk = [K.cyl(root, "pulley", tuple(HB + Vector((0, 0, -0.18))), 0.13, 0.06, P['wood'], segs=10, axis='Y'),
      PH.pipe(root, "hrope", tuple(HB + Vector((0.12, 0, -0.2))), tuple(HB + Vector((0.12, 0, -2.0))), 0.015, P['rope'], segs=4),
      K.cyl(root, "hhook", tuple(HB + Vector((0.12, 0, -2.08))), 0.03, 0.18, P['iron'], segs=6)]
hg = A.merge(root, "hoist_hook", hk)
an.sway("hook", tuple(HB + Vector((0, 0, -0.18))), [hg], amp=(5.0, 3.0), k=(1, 1), phase=(0.0, 1.1), length=0.4)
S.hearth_chimney(root, "hearth", -5.0, Y0 + 4.0, ZF, zr + 0.8, P, r=0.3)
# ---------------------------------------------------------------- saçak altı geçiş (gangi)
GD = 2.4
GZ = ZF                                   # döşeme kotu
zg_in = 2.75
zg_out = 2.3
RK.block(root, "g_deck", X0 - 0.4, X1 + 0.4, Y0 - GD, Y0 - 0.15, 0.0, GZ, P['tar_lt'])
for i in range(int((X1 - X0 + 0.8) / 0.3)):
    x = X0 - 0.4 + i * 0.3
    PH.beam(root, "g_board%d" % i, (x, Y0 - GD + 0.02, GZ + 0.005), (x, Y0 - 0.17, GZ + 0.005), 0.02, 0.01, P['tar'])
S.walk_col(root, "g_deck", X0 - 0.4, X1 + 0.4, Y0 - GD, Y0 - 0.15, GZ)
for s, xx in ((-1, X0 - 0.4), (1, X1 + 0.4)):
    K.box(root, "g_step%d" % s, (xx + s * 0.17, Y0 - GD / 2, 0.08), (0.34, GD - 0.3, 0.16), P['stone'], col=True)
for i in range(9):
    x = X0 - 0.2 + i * (X1 - X0 + 0.4) / 8
    K.box(root, "g_post%d" % i, (x, Y0 - GD + 0.15, (GZ + zg_out) / 2), (0.18, 0.18, zg_out - GZ), P['tar'], col=True)
    PH.beam(root, "g_brace%d" % i, (x, Y0 - GD + 0.15, zg_out - 0.6), (x, Y0 - GD + 0.75, zg_out - 0.05), 0.08, 0.08, P['tar'])
PH.beam(root, "g_beam", (X0 - 0.4, Y0 - GD + 0.15, zg_out), (X1 + 0.4, Y0 - GD + 0.15, zg_out), 0.2, 0.22, P['tar'])
PH.beam(root, "g_roof", (0.0, Y0 - GD - 0.4, zg_out + 0.05 - 0.4 * (zg_in - zg_out) / GD), (0.0, Y0 + 0.02, zg_in + 0.12), X1 - X0 + 1.2, 0.12, P['roof'], col=True)
PH.beam(root, "g_snow", (0.0, Y0 - GD - 0.3, zg_out + 0.28 - 0.4 * (zg_in - zg_out) / GD), (0.0, Y0 - 0.85, zg_out + 0.28 + (GD - 0.85) / GD * (zg_in - zg_out)), X1 - X0 + 1.0, 0.22, P['snow'])
S.icicles(root, "g_ice", (X0 - 0.6, Y0 - GD - 0.4, zg_out - 0.35), (X1 + 0.6, Y0 - GD - 0.4, zg_out - 0.35), 22, P['ice'], seed=9)
ze = ZW - 0.6 * math.tan(math.radians(PITCH))
S.icicles(root, "n_ice", (X0 - 0.5, Y1 + 0.6, ze - 0.12), (X1 + 0.5, Y1 + 0.6, ze - 0.12), 16, P['ice'], seed=11, lmax=0.3)
for i, x in enumerate((-5.7, 3.8)):
    KK.hang_lantern(an, root, "lan%d" % i, (x, Y0 - GD + 0.5, zg_out - 0.05), P, r=0.15, h=0.4, phase=i * 1.4)
# geçişte kurutma ipi + bezler (konut önü)
rp0 = (-8.4, Y0 - GD + 0.35, zg_out - 0.25); rp1 = (-2.6, Y0 - GD + 0.35, zg_out - 0.25)
PH.pipe(root, "dry_rope", rp0, rp1, 0.01, P['rope'], segs=4)
for i in range(3):
    x = -7.6 + i * 1.8
    c = A.cloth(root, "towel%d" % i, 0.6, 0.8, 2, 3, [P['cloth_a'] if i % 2 else P['red']], origin=(x, rp0[1], rp0[2]), thick=0.004)
    an.sheet("tw%d" % i, c, (x - 0.3, rp0[1], rp0[2]), (x + 0.3, rp0[1], rp0[2]), 0.8, cols=2, nseg=3, amp=6.0, k=1, lag=0.5, col_lag=i * 1.1)
# ---------------------------------------------------------------- kar: geçiş önünde kürenmiş sed, doğu ucunda birikinti
for i in range(5):
    x = X0 + 1.5 + i * 3.6
    if 2.0 < x < 5.6:
        continue                      # ambar kapısı önü kürenmiş
    S.snow_drift(root, "bank%d" % i, (x, Y0 - GD - 0.7, 0.0), 3.0, 0.9, 0.55, P['snow'], yaw=0.0, seed=20 + i)
S.snow_drift(root, "drift_e", (X1 + 1.8, Y0 - 1.0, 0.0), 2.6, 3.4, 0.9, P['snow'], yaw=math.pi, seed=31, skew=0.3)
S.snow_drift(root, "drift_n", (0.0, Y1 + 0.6, 0.0), 18.0, 1.0, 0.3, P['snow'], seed=33, col=False)
S.plant(root, NAME, "flora_kar_cebi_B", (X0 - 2.0, Y1 + 1.5, 0.0), scale=0.9)

RK.figure(cx, "fig_g", -4.0, Y0 - 1.2, GZ)
RK.figure(cx, "fig_o", 0.5, Y0 - GD - 2.0, 0.0)
RK.finish(root, NAME, an, view=(28, 18), zoom=0.85, details=(
    ("detail_gangi", (-10.5, -6.0, 1.9), (-4.0, -1.0, 1.4), 30),
))
