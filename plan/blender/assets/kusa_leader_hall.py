"""KUSA yönetim binası (jenerik lider konağı, kanon kişi yok). Kaynak: refs/villages_small/kusa/Kusagakure.png (Kusa hastane
kompleksi: düz sıva/beton bloklar, kırmızı-kahve kiremitli alçak kırma çatılar, ortada üstünde yuvarlak amblem taşıyan dar
kule, bloklar arası kapalı köprü). Köy tarifi (cities2): alçak sıva + sarı kil kenar -> dipte kil kuşak burada da var.
Düzen: 14 x 10 iki katlı ana blok (kat 3,2 m), önde ortada 4 x 4 dört katlı kule (amblem: yuvarlak levha üstünde 3B çimen
yaprakları — köyün işareti), sağda 6 x 6 tek katlı yan blok, ana bloktan yan bloğa ikinci kat kapalı köprü. Giriş kulenin
altında: 3 rıht (0,15) + eşik + çift kanat kapı + sundurma. Ana blok ikinci kat önünde balkon (1,1 m korkuluk, ayrı yürüme
çarpışması). Kule tepesinde kâğıt fenerler, cephede iki dikey köy bayrağı.
Hareket: iki dikey bayrak, iki fener, kapı perdesi.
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

NAME = "kusa_leader_hall"
K.reset()
root = K.root(NAME)
P = S.pal('kusa')
an = KK.Anim(root, NAME)
cx = RK.ctx(NAME)
conc = K.mat("M_plaster_kusa_hall", (0.80, 0.80, 0.72), rough=0.95)
conc_dk = K.mat("M_plaster_kusa_hall_dark", (0.66, 0.66, 0.60), rough=0.95)
glass = K.mat("M_window_blue", (0.52, 0.64, 0.72), rough=0.2)

FL = 3.2
ZG = 0.45   # zemin kat döşemesi
# ---------------------------------------------------------------- ana blok 14 x 10
MX0, MX1, MY0, MY1 = -7.0, 7.0, 3.0, 13.0
RK.block(root, "m_body", MX0, MX1, MY0, MY1, 0.0, ZG + 2 * FL, conc)
K.box(root, "m_kil", (0, (MY0 + MY1) / 2, 0.3), (MX1 - MX0 + 0.12, MY1 - MY0 + 0.12, 0.6), P['kil'])
K.box(root, "m_band", (0, (MY0 + MY1) / 2, ZG + FL), (MX1 - MX0 + 0.1, MY1 - MY0 + 0.1, 0.18), conc_dk)
for fl in range(2):
    z = ZG + fl * FL + 1.0
    for x in (-5.6, -3.8, 3.8, 5.6):
        S.window(root, "mw%d_%d" % (fl, int(x * 10)), 'X', x, MY0, z, 1.3, 1.4, P, glass=glass, bars=1, hbars=1, frame=conc_dk, depth=-0.03)
    for y in (5.0, 8.0, 11.0):
        for s, xx in ((-1, MX0), (1, MX1)):
            S.window(root, "mws%d_%d_%d" % (fl, int(y), s), 'Y', y, xx, z, 1.3, 1.4, P, glass=glass, bars=1, hbars=1, frame=conc_dk, out=s, depth=-0.03)
    for x in (-4.5, -1.5, 1.5, 4.5):
        S.window(root, "mwb%d_%d" % (fl, int(x * 10)), 'X', x, MY1, z, 1.3, 1.4, P, glass=glass, bars=1, hbars=1, frame=conc_dk, out=1, depth=-0.03)
PR, OVR = 22.0, 0.7
ZR = ZG + 2 * FL + 0.2
S.hip_roof(root, "m_roof", MX0, MX1, MY0, MY1, ZR, PR, OVR, P['roof'], th=0.25)
S.tile_rows(root, "m_tr", MX0, MX1, MY0, MY1, ZR, PR, OVR, P['roof_rib'], th=0.25, step=0.5)
S.hip_ridges(root, "m_rg", MX0, MX1, MY0, MY1, ZR, PR, OVR, P['roof_rib'], th=0.25, w=0.3)
# balkon (2. kat önü, kule iki yanında)
for s in (-1, 1):
    bx0, bx1 = (MX0, -2.2) if s < 0 else (2.2, MX1)
    RK.block(root, "balc%d" % s, bx0, bx1, MY0 - 1.4, MY0, ZG + FL - 0.2, ZG + FL, conc_dk, col=True)
    S.walk_col(root, "balc%d" % s, bx0, bx1, MY0 - 1.4, MY0, ZG + FL)
    xe = bx0 if s < 0 else bx1
    xi = bx1 if s < 0 else bx0
    RK.rail(root, "brl%d" % s, [(xi, MY0 - 1.32, ZG + FL), (xe, MY0 - 1.32, ZG + FL), (xe, MY0 - 0.05, ZG + FL)], P, h=1.1, m=P['wood_dk'])
    for k in range(3):
        x = (bx0 + bx1) / 2 + (k - 1) * 1.4
        K.box(root, "bbr%d_%d" % (s, k), (x, MY0 - 0.7, ZG + FL - 0.45), (0.14, 1.3, 0.3), conc_dk)
    # balkona çıkış kapısı
    S.window(root, "bdoor%d" % s, 'X', (bx0 + bx1) / 2, MY0, ZG + FL, 1.0, 2.1, P, glass=P['wood'], bars=0, frame=conc_dk, depth=-0.03)
# ---------------------------------------------------------------- kule 4 x 4, 4 kat
TX0, TX1, TY0, TY1 = -2.0, 2.0, 1.0, 5.0
ZT = ZG + 4 * FL
RK.block(root, "t_body", TX0, TX1, TY0, TY1, 0.0, ZT, conc)
K.box(root, "t_kil", (0, TY0 - 0.03, 0.3), (4.12, 0.08, 0.6), P['kil'])
for fl in range(1, 4):
    S.window(root, "tw%d" % fl, 'X', 0.0, TY0, ZG + fl * FL + 1.0, 0.9, 1.3, P, glass=glass, bars=1, frame=conc_dk, depth=-0.03)
    for s, xx in ((-1, TX0), (1, TX1)):
        S.window(root, "tws%d_%d" % (fl, s), 'Y', 3.0, xx, ZG + fl * FL + 1.0, 0.7, 1.2, P, glass=glass, bars=0, frame=conc_dk, out=s, depth=-0.03)
# dikey şerit (refteki kule ön yüzü): kapı üstünden amblem altına koyu sıva pilaster
K.box(root, "t_strip", (0, TY0 - 0.06, ZG + 2.6 + (3 * FL - 2.6) / 2 - 0.6), (1.3, 0.12, 3 * FL - 3.8), conc_dk)
# amblem: yuvarlak levha + kalın halka + 3B çimen yaprakları
EZ = ZG + 3 * FL + 1.6
K.cyl(root, "emb_ring", (0, TY0 - 0.12, EZ), 1.25, 0.22, P['roof'], segs=24, axis='Y')
K.cyl(root, "emb_disc", (0, TY0 - 0.2, EZ), 1.0, 0.1, P['paper'], segs=24, axis='Y')
for i, (dx, ang, L) in enumerate(((-0.35, 0.35, 1.1), (0.0, 0.0, 1.4), (0.35, -0.35, 1.1), (-0.15, 0.7, 0.8), (0.15, -0.7, 0.8))):
    PH.beam(root, "emb_leaf%d" % i, (dx * 0.5, TY0 - 0.28, EZ - 0.6), (dx * 0.5 - math.sin(ang) * L, TY0 - 0.28, EZ - 0.6 + math.cos(ang) * L), 0.14, 0.05, P['moss'])
S.hip_roof(root, "t_roof", TX0, TX1, TY0, TY1, ZT + 0.2, 34.0, 0.6, P['roof'], th=0.22)
S.hip_ridges(root, "t_rg", TX0, TX1, TY0, TY1, ZT + 0.2, 34.0, 0.6, P['roof_rib'], th=0.22, w=0.26)
for i, (x, y) in enumerate(((TX0 - 0.45, TY0 - 0.45), (TX1 + 0.45, TY0 - 0.45))):
    KK.hang_lantern(an, root, "lan%d" % i, (x, y, ZT - 0.05), P, r=0.17, h=0.45, phase=i * 1.7)
    PH.beam(root, "lan_arm%d" % i, (x * 0.8, TY0, ZT - 0.02), (x, y, ZT - 0.02), 0.05, 0.05, P['wood_dk'])
# giriş: sundurma + çift kanat kapı + eşik + 3 rıht
RK.block(root, "porch", -2.6, 2.6, -1.2, TY0, 0.0, ZG, P['stone'], col=True)
for i in range(2):
    K.box(root, "pst%d" % i, (0, -1.2 - 0.17 - i * 0.34, (ZG - 0.15 * (i + 1)) / 2), (5.2 + 0.3 * i, 0.36, ZG - 0.15 * (i + 1)), P['stone'], col=True)
for s in (-1, 1):
    RK.frame_post(root, "pp%d" % s, s * 2.3, -0.9, ZG, ZG + 3.0, P, s=0.22)
K.box(root, "porch_roof", (0, 0.0, ZG + 3.15), (5.6, 2.8, 0.25), P['roof'], col=True, rot=(math.radians(-8), 0, 0))
RK.door_frame(root, "door", 0.0, TY0, ZG, 1.8, 2.4, P)
for s in (-1, 1):
    K.box(root, "door_leaf%d" % s, (s * 0.45, TY0 - 0.05, ZG + 1.2), (0.88, 0.07, 2.38), P['wood'])
S.threshold(root, "thr", 0.0, TY0 - 0.14, ZG, 1.8, P, axis='X', ground=ZG)
cur = A.cloth(root, "noren", 1.8, 0.7, 6, 2, [P['cloth_b']], origin=(0, TY0 - 0.2, ZG + 2.4), thick=0.006)
an.sheet("nor", cur, (-0.9, TY0 - 0.2, ZG + 2.4), (0.9, TY0 - 0.2, ZG + 2.4), 0.7, cols=3, nseg=2, amp=7.0, k=1, lag=0.5)
# ---------------------------------------------------------------- yan blok 6 x 6 + kapalı köprü
AX0, AX1, AY0, AY1 = 10.0, 16.0, 5.0, 11.0
RK.block(root, "a_body", AX0, AX1, AY0, AY1, 0.0, ZG + 2 * FL, conc)
K.box(root, "a_kil", ((AX0 + AX1) / 2, (AY0 + AY1) / 2, 0.3), (6.12, 6.12, 0.6), P['kil'])
for fl in range(2):
    for x in (11.5, 14.5):
        S.window(root, "aw%d_%d" % (fl, int(x)), 'X', x, AY0, ZG + fl * FL + 1.0, 1.3, 1.4, P, glass=glass, bars=1, hbars=1, frame=conc_dk, depth=-0.03)
RK.door_frame(root, "a_door", 13.0, AY0, 0.0, 1.1, 2.1, P)
K.box(root, "a_door_l", (13.0, AY0 - 0.04, 1.05), (1.05, 0.05, 2.08), P['wood'])
S.hip_roof(root, "a_roof", AX0, AX1, AY0, AY1, ZG + 2 * FL + 0.2, PR, 0.6, P['roof'], th=0.22)
S.hip_ridges(root, "a_rg", AX0, AX1, AY0, AY1, ZG + 2 * FL + 0.2, PR, 0.6, P['roof_rib'], th=0.22, w=0.26)
BZ = ZG + FL
RK.block(root, "bridge", MX1, AX0, 7.0, 9.4, BZ - 0.3, BZ, conc_dk, col=True)
S.walk_col(root, "bridge", MX1, AX0, 7.0, 9.4, BZ)
for s, yy in ((-1, 7.0), (1, 9.4)):
    RK.block(root, "br_w%d" % s, MX1, AX0, yy - 0.1, yy + 0.1, BZ, BZ + 1.0, conc, col=True)
    K.box(root, "br_g%d" % s, ((MX1 + AX0) / 2, yy, BZ + 1.6), (AX0 - MX1 - 0.2, 0.06, 1.1), glass)
    for k in range(4):
        K.box(root, "br_m%d_%d" % (s, k), (MX1 + 0.1 + k * 0.95, yy, BZ + 1.6), (0.08, 0.12, 1.2), conc_dk)
RK.block(root, "br_top", MX1, AX0, 6.8, 9.6, BZ + 2.2, BZ + 2.45, conc_dk, col=True)
# ---------------------------------------------------------------- dikey köy bayrakları (cephe, kule iki yanı)
for i, x in enumerate((-3.0, 3.0)):
    PH.beam(root, "fl_bar%d" % i, (x - 0.45, MY0 - 0.3, ZG + 2 * FL - 0.3), (x + 0.45, MY0 - 0.3, ZG + 2 * FL - 0.3), 0.05, 0.05, P['wood_dk'])
    for s in (-1, 1):
        PH.beam(root, "fl_arm%d_%d" % (i, s), (x + s * 0.4, MY0, ZG + 2 * FL - 0.3), (x + s * 0.4, MY0 - 0.3, ZG + 2 * FL - 0.3), 0.04, 0.04, P['wood_dk'])
    fl = A.cloth(root, "flag%d" % i, 0.8, 2.6, 2, 6, [P['cloth_b']], origin=(x, MY0 - 0.32, ZG + 2 * FL - 0.33), thick=0.006)
    an.sheet("flag%d" % i, fl, (x - 0.4, MY0 - 0.32, ZG + 2 * FL - 0.33), (x + 0.4, MY0 - 0.32, ZG + 2 * FL - 0.33), 2.6, cols=2, nseg=4, amp=5.0, k=1, lag=0.45, col_lag=0.7 + i)
    K.box(root, "flag_mark%d" % i, (x, MY0 - 0.34, ZG + 2 * FL - 1.2), (0.4, 0.008, 0.4), P['paper'])
S.plant(root, NAME, "flora_egrelti_A", (-5.0, 1.8, 0.0), scale=0.9)
S.plant(root, NAME, "flora_sari_ot_A", (5.2, 1.8, 0.0), scale=0.9)

RK.figure(cx, "fig_door", 1.5, -2.5, 0.0)
RK.figure(cx, "fig_balc", -4.0, MY0 - 0.7, ZG + FL)
RK.finish(root, NAME, an, view=(30, 16), zoom=0.85, details=(
    ("detail_entry", (6.0, -10.0, 4.0), (0.0, 2.0, 4.5), 30),
))
