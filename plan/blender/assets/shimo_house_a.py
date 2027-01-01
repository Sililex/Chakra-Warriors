"""SHIMO ev tipi A: KATRANLI AHŞAP EV — cities2: "8×10 katranlı ahşap, 49° çatı, ikili giriş, amber pencere. Rüzgâr sesi duvar
ardında kesilir; kar kapı önünden yana birikir." DUNYA_PLANI 8.5 / A-R6: dik kar çatısı, üstünde kar kütlesi, taş temel,
saçakta buz sarkıtı. Kanon Shimo köy görseli YOK (yalnız Don Ülkesi daimyō görseli) -> tarif + plan.
Mantık: kuzey rüzgârı (+Y'den esiyor) -> kuzey duvarı penceresiz, kapı güneyde (rüzgâraltı). İKİLİ GİRİŞ: dış kapı ->
1,8 x 1,6 rüzgârlık (genkan, kendi küçük kar çatısı) -> iç kapı; ısı kaçmaz. Kar rüzgâraltında, kapının YANINDA birikir
(rüzgârlık kapıyı korur, önü açık). Taş temel 0,48 (3 rıht). İçeride ortada ocak, bacası tam üstünde mahyanın yanından çıkar;
ocağın sıcağı yüzünden baca çevresinde çatı karı erimiş (baca dibinde kar yok), saçakta buz sarkıtları; sıcak tarafta
sarkıtlardan su damlar. Batı saçak altında odun yığını (kuru kalır).
Hareket: rüzgârlık feneri sallanır, mahyadaki rüzgâr flaması dalgalanır, sarkıt damlaları.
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
import _small_kit as S

NAME = "shimo_house_a"
K.reset()
root = K.root(NAME)
P = S.pal('shimo')
P['drop'] = K.mat("M_water_drop_cold", (0.80, 0.92, 0.98), rough=0.05)
an = KK.Anim(root, NAME)
cx = RK.ctx(NAME)

X0, X1, Y0, Y1 = -5.0, 5.0, 0.0, 8.0          # 10 (cephe) x 8 (derin), mahya X
ZF = 0.48
ZW = ZF + 2.7
T = 0.22
PITCH = 49
# ---------------------------------------------------------------- taş temel + gövde
RK.block(root, "found", X0 - 0.15, X1 + 0.15, Y0 - 0.15, Y1 + 0.15, 0.0, ZF, P['stone'])
RK.stone_face(root, "ff", (X0 - 0.15, Y0 - 0.15), (X1 + 0.15, Y0 - 0.15), 0.0, ZF, P['stone_dk'], out=(0, -1), seed=2, bh=0.24)
door_in = (-0.5, 0.5, ZF, ZF + 2.0)
wins = [(-3.8, -2.4, ZF + 0.9, ZF + 1.9), (2.4, 3.8, ZF + 0.9, ZF + 1.9)]
RK.wall(root, "wf", X0, X1, Y0, Y0 + T, ZF, ZW, P['tar'], holes=[door_in] + wins)
RK.block(root, "wb", X0, X1, Y1 - T, Y1, ZF, ZW, P['tar'])                      # kuzey: penceresiz (rüzgâr)
for s, xx in ((-1, X0), (1, X1)):
    RK.wall(root, "ws%d" % s, xx - T / 2, xx + T / 2, Y0, Y1, ZF, ZW, P['tar'], holes=[(2.2, 3.4, ZF + 0.9, ZF + 1.9)])
    S.window(root, "sw%d" % s, 'Y', 2.8, xx, ZF + 0.9, 1.2, 1.0, P, glass=P['amber'], out=s, bars=2, hbars=1, frame=P['tar_lt'])
for i, (a, b, z0, z1) in enumerate(wins):
    S.window(root, "fw%d" % i, 'X', (a + b) / 2, Y0, z0, b - a, z1 - z0, P, glass=P['amber'], bars=3, hbars=1, frame=P['tar_lt'])
    K.box(root, "fw_shut%d" % i, (a - 0.4, Y0 - 0.06, (z0 + z1) / 2), (0.7, 0.05, z1 - z0 + 0.1), P['tar_lt'])   # açık panjur
# yatay bindirme tahta çizgileri (katranlı kaplama)
for k in range(8):
    z = ZF + 0.33 * (k + 1)
    for nm, a, b in (("f", (X0, Y0 - 0.02), (X1, Y0 - 0.02)), ("b", (X0, Y1 + 0.02), (X1, Y1 + 0.02))):
        PH.beam(root, "lap_%s%d" % (nm, k), (a[0], a[1], z), (b[0], b[1], z), 0.02, 0.03, P['tar_lt'])
# ---------------------------------------------------------------- çatı 49° + alınlar
zr = RK.roof(root, "roof", X0, X1, Y0, Y1, ZW, P, axis='X', pitch=PITCH, ov=0.6)
rise = (Y1 - Y0) / 2 * math.tan(math.radians(PITCH))
for xx in (X0, X1):
    RK.gable_wall(root, "gab%d" % int(xx), Y0, Y1, xx, ZW, rise, P['tar'], t=T, axis='Y')
# ---------------------------------------------------------------- ocak + baca (mahyanın güney yanı), baca dibinde kar erimiş
HX, HY = 1.6, Y0 + 3.4
t = math.tan(math.radians(PITCH))
z_roof_here = ZW + (HY - Y0) * t
S.hearth_chimney(root, "hearth", HX, HY, ZF, zr + 0.9, P, m_stack=P['stone'], r=0.32)
# erimiş halka: baca çevresinde kar yerine koyu çatı yaması (kar levhasının üstüne değil, kesik görünümü için koyu kare)
ang = math.atan2(rise, (Y1 - Y0) / 2)
K.box(root, "melt", (HX, HY + 0.0, z_roof_here + 0.5), (1.5, 1.7, 0.03), P['roof'], rot=(-ang, 0, 0))
# ---------------------------------------------------------------- ikili giriş: rüzgârlık (genkan)
VX0, VX1, VY0, VY1 = -0.9, 0.9, Y0 - 1.6, Y0
RK.block(root, "v_found", VX0 - 0.1, VX1 + 0.1, VY0 - 0.1, VY1, 0.0, ZF, P['stone'])
VW = 2.3
RK.wall(root, "v_f", VX0, VX1, VY0, VY0 + 0.15, ZF, ZF + VW, P['tar'], holes=[(-0.45, 0.45, ZF, ZF + 1.95)])
RK.block(root, "v_l", VX0, VX0 + 0.15, VY0, VY1, ZF, ZF + VW, P['tar'])
RK.wall(root, "v_r", VX1 - 0.15, VX1, VY0, VY1, ZF, ZF + VW, P['tar'], holes=[(VY0 + 0.5, VY0 + 1.1, ZF + 1.1, ZF + 1.7)])
S.window(root, "v_w", 'Y', VY0 + 0.8, VX1, ZF + 1.1, 0.6, 0.6, P, glass=P['amber'], out=1, bars=1, hbars=1, frame=P['tar_lt'])
RK.door_frame(root, "v_df", 0.0, VY0 + 0.07, ZF, 0.9, 1.95, P, m=P['tar_lt'])
K.box(root, "v_door", (-0.38, VY0 - 0.25, ZF + 0.97), (0.05, 0.85, 1.9), P['tar_lt'], rot=(0, 0, math.radians(-20)))   # açık dış kapı
RK.door_frame(root, "in_df", 0.0, Y0 + 0.1, ZF, 1.0, 2.0, P, m=P['tar_lt'])
K.box(root, "in_door", (0.0, Y0 + 0.14, ZF + 1.0), (0.95, 0.05, 1.98), P['tar_lt'])
S.threshold(root, "v_thr", 0.0, VY0 - 0.08, ZF, 0.9, P, ground=0.0)
RK.roof(root, "v_roof", VX0, VX1, VY0, VY1 + 0.3, ZF + VW, P, axis='Y', pitch=PITCH, ov=0.35)
for yy in (VY0,):
    RK.gable_wall(root, "v_gab", VX0, VX1, yy, ZF + VW, 0.9 * math.tan(math.radians(PITCH)), P['tar'], t=0.15, axis='X')
KK.hang_lantern(an, root, "lan", (0.75, VY0 - 0.5, ZF + VW - 0.15), P, r=0.15, h=0.4, phase=0.4)
PH.beam(root, "lan_arm", (0.75, VY0 + 0.05, ZF + VW - 0.1), (0.75, VY0 - 0.55, ZF + VW - 0.1), 0.05, 0.05, P['tar_lt'])
# ---------------------------------------------------------------- buz sarkıtları + damla (sıcak taraf: baca altı saçak)
ze = ZW - 0.6 * t
for s, yy in ((-1, Y0 - 0.6), (1, Y1 + 0.6)):
    S.icicles(root, "ice%d" % s, (X0 - 0.5, yy, ze - 0.12), (X1 + 0.5, yy, ze - 0.12), 18, P['ice'], seed=4 + s)
dr = KK.Drips(an, P, name="drip")
for i, x in enumerate((1.0, 1.9, 2.6)):
    dr.add((x, Y0 - 0.6, ze - 0.5), 0.0, n=1, k=1 + i % 2, phase=i * 0.33, r=0.025)
# ---------------------------------------------------------------- kar: rüzgâraltında kapının YANINDA (önü açık), kuzeyde ince
S.snow_drift(root, "drift_e", (2.6, Y0 - 1.0, 0.0), 2.8, 2.4, 0.75, P['snow'], yaw=math.pi, seed=3, skew=0.3)
S.snow_drift(root, "drift_w", (-2.9, Y0 - 0.9, 0.0), 2.2, 1.8, 0.55, P['snow'], yaw=math.pi, seed=5, skew=0.3)
S.snow_drift(root, "drift_n", (0.0, Y1 + 0.5, 0.0), 10.0, 1.0, 0.25, P['snow'], yaw=0.0, seed=7, col=False)
# ---------------------------------------------------------------- batı saçak altı odun yığını
for r_ in range(4):
    for c in range(9):
        K.cyl(root, "log%d_%d" % (r_, c), (X0 - 0.45, 1.0 + c * 0.6 + (0.3 if r_ % 2 else 0.0), 0.12 + r_ * 0.2), 0.1, 0.55, P['wood'], segs=5, axis='X')
K.box(root, "logs_col", (X0 - 0.45, 3.6, 0.45), (0.55, 5.6, 0.9), P['wood_dk'], col=True)
# mahya flaması (rüzgâr yönünü gösterir)
K.cyl(root, "fpole", (X1 - 0.4, (Y0 + Y1) / 2, zr + 0.8), 0.04, 1.6, P['tar_lt'], segs=6)
fl = A.cloth(root, "flag", 0.9, 0.25, 4, 1, [P['red']], origin=(X1 - 0.4, (Y0 + Y1) / 2 - 0.45, zr + 1.45), thick=0.004)
from mathutils import Matrix as _M
fl.data.transform(_M.Translation((X1 - 0.4, (Y0 + Y1) / 2 - 0.45, zr + 1.45)) @ _M.Rotation(math.radians(90), 4, 'Z') @ _M.Translation((-(X1 - 0.4), -((Y0 + Y1) / 2 - 0.45), -(zr + 1.45))))
an.strand("flag", fl, [(X1 - 0.4, (Y0 + Y1) / 2, zr + 1.45), (X1 - 0.4, (Y0 + Y1) / 2 - 0.45, zr + 1.45), (X1 - 0.4, (Y0 + Y1) / 2 - 0.9, zr + 1.45)], 3,
          amp=14.0, k=2) if hasattr(an, "strand") else None
S.plant(root, NAME, "flora_kar_cebi_A", (X1 + 2.0, Y0 - 2.0, 0.0), scale=0.9)

RK.figure(cx, "fig", 1.2, VY0 - 2.2, 0.0)
RK.finish(root, NAME, an, view=(30, 20), zoom=0.85, details=(
    ("detail_entry", (3.6, -6.5, 1.8), (0.0, -1.0, 1.4), 32),
))
