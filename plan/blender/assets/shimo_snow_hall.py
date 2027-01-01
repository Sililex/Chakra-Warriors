"""SHIMO yönetim binası = KAPALI KAR HOLÜ (köy meclisi) — cities2 Shimo: "0 kapalı kar holü" (köyün 0 noktası), "8×10 katranlı
ahşap, 49° çatı, ikili giriş, amber pencere. Rüzgâr sesi duvar ardında kesilir". Jenerik köy yönetimi; kanon kişi yok;
kanon Shimo görseli yok -> tarif + DUNYA_PLANI 8.5 / A-R6.
Düzen: 16 x 11 tek büyük salon (duvar 5,2 m, kış boyunca meclis / pazar içeride toplanır), 0,48 taş temel; 52° dik çatı,
üstünde kar kütlesi; çatı ortasında ocak üstü duman fenerliği (küçük çatılı havalandırma — ocağın tam üstünde).
Kuzey duvarı kör (rüzgâr), güneyde üst sıra amber pencereler (ışık alır, rüzgâr almaz). Güneyde İKİLİ GİRİŞ: 3,4 x 3 büyük
rüzgârlık (dış çift kapı -> ara hol -> iç kapı), kendi dik çatısı, alnında meclis arması (kar kristali dairesi).
Doğuda 6 x 6 yönetim kanadı (oda + kendi bacası ve ocağı), batıda saçak altı geçiş başlangıcı (köyün gangi ağı buradan çıkar).
Kar rüzgâraltında, rüzgârlığın iki YANINDA birikir; rüzgârlık önü açık. Saçaklarda buz sarkıtları.
Hareket: rüzgârlık yanındaki iki meclis sancağı, iki fener, mahya flaması.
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

NAME = "shimo_snow_hall"
K.reset()
root = K.root(NAME)
P = S.pal('shimo')
an = KK.Anim(root, NAME)
cx = RK.ctx(NAME)

X0, X1, Y0, Y1 = -8.0, 8.0, 0.0, 11.0
ZF = 0.48
ZW = ZF + 5.2
T = 0.3
PITCH = 52
RK.block(root, "found", X0 - 0.2, X1 + 0.2, Y0 - 0.2, Y1 + 0.2, 0.0, ZF, P['stone'])
RK.stone_face(root, "ff", (X0 - 0.2, Y0 - 0.2), (X1 + 0.2, Y0 - 0.2), 0.0, ZF, P['stone_dk'], out=(0, -1), seed=2, bh=0.24)
up_w = [(-7.0, -5.0), (-4.0, -2.2), (2.2, 4.0), (5.0, 7.0)]
holes = [(-1.0, 1.0, ZF, ZF + 2.6)] + [(a, b, ZF + 3.0, ZF + 4.4) for a, b in up_w]
RK.wall(root, "wf", X0, X1, Y0, Y0 + T, ZF, ZW, P['tar'], holes=holes)
for i, (a, b) in enumerate(up_w):
    S.window(root, "uw%d" % i, 'X', (a + b) / 2, Y0, ZF + 3.0, b - a, 1.4, P, glass=P['amber'], bars=3, hbars=1, frame=P['tar_lt'])
RK.block(root, "wb", X0, X1, Y1 - T, Y1, ZF, ZW, P['tar'])
RK.wall(root, "wl", X0 - T / 2, X0 + T / 2, Y0, Y1, ZF, ZW, P['tar'], holes=[(4.5, 6.5, ZF + 3.0, ZF + 4.4)])
S.window(root, "lw", 'Y', 5.5, X0, ZF + 3.0, 2.0, 1.4, P, glass=P['amber'], out=-1, bars=3, hbars=1, frame=P['tar_lt'])
RK.block(root, "wr", X1 - T / 2, X1 + T / 2, Y0, Y1, ZF, ZW, P['tar'])
for k in range(15):
    z = ZF + 0.34 * (k + 1)
    PH.beam(root, "lap_b%d" % k, (X0, Y1 + 0.02, z), (X1, Y1 + 0.02, z), 0.02, 0.03, P['tar_lt'])
for i in range(7):            # cephe dikmeleri
    x = X0 + 0.1 + i * (X1 - X0 - 0.2) / 6
    K.box(root, "pil%d" % i, (x, Y0 - 0.06, (ZF + ZW) / 2), (0.28, 0.14, ZW - ZF), P['tar_lt'])
zr = RK.roof(root, "roof", X0, X1, Y0, Y1, ZW, P, axis='X', pitch=PITCH, ov=0.7)
rise = (Y1 - Y0) / 2 * math.tan(math.radians(PITCH))
for xx in (X0, X1):
    RK.gable_wall(root, "gab%d" % int(xx), Y0, Y1, xx, ZW, rise, P['tar'], t=T, axis='Y')
# ocak (salon ortası) + tam üstünde duman fenerliği
HX, HY = 0.0, (Y0 + Y1) / 2
K.box(root, "irori", (HX, HY, ZF + 0.1), (1.8, 1.8, 0.2), P['stone_dk'])
K.box(root, "irori_e", (HX, HY, ZF + 0.22), (0.6, 0.5, 0.06), P['ember'])
lz = zr + 0.1
for s in (-1, 1):
    K.box(root, "lan_post%d" % s, (s * 1.0, HY, lz + 0.5), (0.16, 1.6, 1.0), P['tar'])
    for k in range(4):
        K.box(root, "louv%d_%d" % (s, k), (0.0, HY + s * 0.75, lz + 0.2 + k * 0.22), (2.0, 0.04, 0.14), P['tar_lt'], rot=(s * math.radians(35), 0, 0))
RK.roof(root, "lroof", -1.2, 1.2, HY - 0.9, HY + 0.9, lz + 1.0, P, axis='X', pitch=PITCH, ov=0.3)
# ---------------------------------------------------------------- rüzgârlık (ikili giriş)
VX0, VX1, VY0, VY1 = -1.7, 1.7, Y0 - 3.0, Y0
VW = 3.4
RK.block(root, "v_found", VX0 - 0.15, VX1 + 0.15, VY0 - 0.15, VY1, 0.0, ZF, P['stone'])
RK.wall(root, "v_f", VX0, VX1, VY0, VY0 + 0.2, ZF, ZF + VW, P['tar'], holes=[(-0.9, 0.9, ZF, ZF + 2.4)])
for s, xx in ((-1, VX0), (1, VX1)):
    RK.wall(root, "v_s%d" % s, xx - 0.1, xx + 0.1, VY0, VY1, ZF, ZF + VW, P['tar'], holes=[(VY0 + 1.0, VY0 + 2.0, ZF + 1.4, ZF + 2.3)])
    S.window(root, "v_w%d" % s, 'Y', VY0 + 1.5, xx, ZF + 1.4, 1.0, 0.9, P, glass=P['amber'], out=s, bars=2, hbars=1, frame=P['tar_lt'])
RK.door_frame(root, "v_df", 0.0, VY0 + 0.1, ZF, 1.8, 2.4, P, m=P['tar_lt'])
for s in (-1, 1):
    K.box(root, "v_door%d" % s, (s * 1.25, VY0 - 0.35, ZF + 1.2), (0.05, 0.85, 2.35), P['tar_lt'], rot=(0, 0, s * math.radians(25)))
RK.door_frame(root, "in_df", 0.0, Y0 + 0.15, ZF, 2.0, 2.6, P, m=P['tar_lt'])
for s in (-1, 1):
    K.box(root, "in_door%d" % s, (s * 0.5, Y0 + 0.2, ZF + 1.3), (0.95, 0.05, 2.58), P['tar_lt'])
S.threshold(root, "v_thr", 0.0, VY0 - 0.1, ZF, 1.8, P, ground=0.0)
RK.roof(root, "v_roof", VX0, VX1, VY0, VY1 + 0.4, ZF + VW, P, axis='Y', pitch=PITCH, ov=0.4)
vr = 1.7 * math.tan(math.radians(PITCH))
RK.gable_wall(root, "v_gab", VX0, VX1, VY0, ZF + VW, vr, P['tar'], t=0.2, axis='X')
# meclis arması: kar kristali (altı kollu) daire
EC = Vector((0.0, VY0 - 0.12, ZF + VW + 0.75))
K.cyl(root, "emb_disc", tuple(EC + Vector((0, 0.04, 0))), 0.55, 0.06, P['tar_lt'], segs=16, axis='Y')
for k in range(6):
    a = k * math.pi / 3
    d = Vector((math.cos(a), 0, math.sin(a)))
    PH.beam(root, "emb_arm%d" % k, tuple(EC), tuple(EC + d * 0.45), 0.06, 0.03, P['ice'])
    for sgn in (-1, 1):
        b = Vector((math.cos(a + sgn * 0.6), 0, math.sin(a + sgn * 0.6)))
        PH.beam(root, "emb_tw%d_%d" % (k, sgn), tuple(EC + d * 0.28), tuple(EC + d * 0.28 + b * 0.13), 0.04, 0.03, P['ice'])
for i, x in enumerate((VX0 - 0.6, VX1 + 0.6)):
    K.cyl(root, "bpole%d" % i, (x, VY0 + 0.2, 2.4), 0.06, 4.8, P['tar'], segs=8, col=True)
    PH.beam(root, "brod%d" % i, (x, VY0 + 0.2, 4.6), (x, VY0 - 0.6, 4.6), 0.04, 0.04, P['tar'])
    bn = A.cloth(root, "ban%d" % i, 0.7, 2.4, 2, 5, [P['red']], origin=(x, VY0 - 0.2, 4.58), thick=0.005)
    bn.data.transform(Matrix.Translation((x, VY0 - 0.2, 4.58)) @ Matrix.Rotation(math.radians(90), 4, 'Z') @ Matrix.Translation((-x, -(VY0 - 0.2), -4.58)))
    an.sheet("ban%d" % i, bn, (x, VY0 + 0.15, 4.58), (x, VY0 - 0.55, 4.58), 2.4, cols=2, nseg=4, amp=7.0, k=1, lag=0.5, col_lag=i * 1.2)
    KK.hang_lantern(an, root, "lan%d" % i, (x + (0.5 if i else -0.5), VY0 - 0.2, ZF + 2.6), P, r=0.16, h=0.42, phase=i * 1.5)
    PH.beam(root, "larm%d" % i, (VX0 if i == 0 else VX1, VY0 - 0.2, ZF + 2.65), (x + (0.5 if i else -0.5), VY0 - 0.2, ZF + 2.65), 0.05, 0.05, P['tar_lt'])
# ---------------------------------------------------------------- doğu yönetim kanadı
EX0, EX1, EY0, EY1 = X1, X1 + 6.0, 2.0, 8.0
EZW = ZF + 2.8
RK.block(root, "e_found", EX0, EX1 + 0.15, EY0 - 0.15, EY1 + 0.15, 0.0, ZF, P['stone'])
RK.wall(root, "e_f", EX0, EX1, EY0, EY0 + T, ZF, EZW, P['tar'], holes=[(EX0 + 1.0, EX0 + 2.0, ZF, ZF + 2.0), (EX0 + 3.0, EX0 + 5.0, ZF + 0.9, ZF + 1.9)])
S.window(root, "e_w", 'X', EX0 + 4.0, EY0, ZF + 0.9, 2.0, 1.0, P, glass=P['amber'], bars=3, hbars=1, frame=P['tar_lt'])
RK.door_frame(root, "e_df", EX0 + 1.5, EY0 + 0.15, ZF, 1.0, 2.0, P, m=P['tar_lt'])
K.box(root, "e_door", (EX0 + 1.5, EY0 + 0.2, ZF + 1.0), (0.95, 0.05, 1.98), P['tar_lt'])
S.threshold(root, "e_thr", EX0 + 1.5, EY0 - 0.05, ZF, 1.0, P, ground=0.0)
RK.block(root, "e_b", EX0, EX1, EY1 - T, EY1, ZF, EZW, P['tar'])
RK.block(root, "e_r", EX1 - T, EX1, EY0, EY1, ZF, EZW, P['tar'])
ezr = RK.roof(root, "e_roof", EX0 - 0.2, EX1, EY0, EY1, EZW, P, axis='X', pitch=PITCH, ov=0.5)
RK.gable_wall(root, "e_gab", EY0, EY1, EX1, EZW, 3.0 * math.tan(math.radians(PITCH)), P['tar'], t=T, axis='Y')
S.hearth_chimney(root, "e_hearth", EX1 - 1.6, EY0 + 3.0, ZF, ezr + 0.7, P, r=0.28)
# ---------------------------------------------------------------- batı: saçak altı geçiş başlangıcı
GD = 2.2
RK.block(root, "g_deck", X0 - 5.0, X0, Y0 + 1.0, Y0 + 1.0 + GD, 0.0, 0.32, P['tar_lt'])
S.walk_col(root, "g_deck", X0 - 5.0, X0, Y0 + 1.0, Y0 + 1.0 + GD, 0.32)
for i in range(3):
    x = X0 - 1.6 - i * 1.7
    for yy in (Y0 + 1.1, Y0 + 0.9 + GD):
        K.box(root, "g_post%d_%d" % (i, int(yy * 10)), (x, yy, 1.4), (0.18, 0.18, 2.8), P['tar'], col=True)
K.box(root, "g_roof", (X0 - 2.5, Y0 + 1.0 + GD / 2, 2.9), (5.3, GD + 0.8, 0.14), P['roof'], col=True)
K.box(root, "g_snow", (X0 - 2.5, Y0 + 1.0 + GD / 2, 3.1), (5.1, GD + 0.6, 0.26), P['snow'])
S.icicles(root, "g_ice", (X0 - 5.1, Y0 + 0.6, 2.8), (X0 - 0.2, Y0 + 0.6, 2.8), 9, P['ice'], seed=13)
K.box(root, "g_step", (X0 - 5.17, Y0 + 1.0 + GD / 2, 0.08), (0.34, GD, 0.16), P['stone'], col=True)
# ---------------------------------------------------------------- buz + kar
t = math.tan(math.radians(PITCH))
ze = ZW - 0.7 * t
for s, yy in ((-1, Y0 - 0.7), (1, Y1 + 0.7)):
    for seg, (a, b) in enumerate(((X0 - 0.6, VX0 - 0.6), (VX1 + 0.6, X1 + 0.6))):
        if s > 0 and seg == 1:
            a, b = X0 - 0.6, X1 + 0.6
        if s > 0 and seg == 0:
            continue
        S.icicles(root, "ice%d_%d" % (s, seg), (a, yy, ze - 0.12), (b, yy, ze - 0.12), 12, P['ice'], seed=4 + s + seg)
S.snow_drift(root, "drift_vl", (VX0 - 2.6, VY0 + 0.6, 0.0), 3.0, 3.0, 0.9, P['snow'], yaw=math.pi, seed=3, skew=0.3)
S.snow_drift(root, "drift_vr", (VX1 + 2.8, VY0 + 0.4, 0.0), 3.2, 3.2, 1.0, P['snow'], yaw=math.pi, seed=5, skew=0.3)
S.snow_drift(root, "drift_n", (0.0, Y1 + 0.7, 0.0), 16.0, 1.2, 0.4, P['snow'], seed=7, col=False)
S.snow_drift(root, "drift_e", (EX1 + 1.2, EY0 - 0.6, 0.0), 2.0, 2.6, 0.7, P['snow'], yaw=math.pi, seed=9, skew=0.3)
# mahya flaması
K.cyl(root, "fpole", (X0 + 0.6, (Y0 + Y1) / 2, zr + 0.9), 0.05, 1.8, P['tar_lt'], segs=6)
fl = A.cloth(root, "flag", 1.1, 0.3, 4, 1, [P['red']], origin=(X0 + 0.6, (Y0 + Y1) / 2 - 0.55, zr + 1.65), thick=0.004)
fl.data.transform(Matrix.Translation((X0 + 0.6, (Y0 + Y1) / 2 - 0.55, zr + 1.65)) @ Matrix.Rotation(math.radians(90), 4, 'Z') @ Matrix.Translation((-(X0 + 0.6), -((Y0 + Y1) / 2 - 0.55), -(zr + 1.65))))
an.strand("flag", fl, [(X0 + 0.6, (Y0 + Y1) / 2, zr + 1.65), (X0 + 0.6, (Y0 + Y1) / 2 - 0.55, zr + 1.65), (X0 + 0.6, (Y0 + Y1) / 2 - 1.1, zr + 1.65)], 3, amp=14.0, k=2)

RK.figure(cx, "fig", 2.6, VY0 - 2.0, 0.0)
RK.finish(root, NAME, an, view=(28, 20), zoom=0.85, details=(
    ("detail_entry", (5.5, -9.5, 2.4), (0.0, -2.0, 2.6), 32),
))
