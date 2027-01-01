"""TANI — yarık duvarına teraslı iniş merdiveni (cities2.txt: "Yarıktaki uzun sokak", mahalleler 0..44 m kot farkı; DUNYA_PLANI
§8.6 "K-1 nehir kıyısı ... K0-K2 yamaç"). Alt sokak (0) ile yarık üstü yolu (11,52) bağlar.
Düzen: yarık duvarı y=0 düzleminde (kaya arkada, +Y), merdiven önünde iki şerit:
  alt kol (dış şerit, y -3,1..-1,5): 0 -> 5,76, +X yönünde 3 × 12 rıht (0,16 / 0,34), aralarında 2,4 m düz sahanlık;
  dönüş terası (x 17,0..20,2, iki şerit boyu) 5,76;
  üst kol (iç şerit, y -1,5..0, duvara yaslı): 5,76 -> 11,52, -X yönünde 3 × 12 rıht + 2,4 m sahanlıklar; tepe terası 11,52.
İç şeridin dolu taş kütlesi alt kolun iç yan duvarı olur; açık yanlarda 1,1 m korkuluk. Teraslarda saksı-çalı, sedir, duvar
konsollarında asılı fenerler; yarık ağzından sarkan sarmaşıklar.
Hareket: fenerler sallanır, sarmaşıklar sıcak rüzgârda salınır.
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

NAME = "tani_cliff_stair"
root, P, an, cx = S.setup(NAME, 'kaya')
S.village(P, 'tani')
st, sd = P['stone'], P['stone_dk']
ZM, ZT = 5.76, 11.52
WO, WI = 1.6, 1.5
YO, YI = -2.3 - 0.0, -0.75

# ---------------------------------------------------------------- alt kol (dış şerit) 0 -> 5,76, +X
s1 = RK.stairs(root, "low", (0.0, YO), -90, WO, 0.0, ZM, P, kind='stone', rails=(False, True), fill=0.0)
xe = s1['end'][0]
# dönüş terası (iki şerit) — alt kol bitişi ile üst kol başlangıcı
TX0, TX1 = xe, xe + 3.2
RK.block(root, "turn", TX0, TX1, YO - WO / 2, 0.0, 0.0, ZM, sd)
S.coursed(root, "turn_f", (TX0, YO - WO / 2), (TX1, YO - WO / 2), 0.0, ZM, st, sd, out=(0, -1), bw=1.1, bh=0.5, seed=3)
S.coursed(root, "turn_e", (TX1, YO - WO / 2), (TX1, 0.0), 0.0, ZM, st, sd, out=(1, 0), bw=1.1, bh=0.5, seed=4)
RK.rail(root, "turn_rl", [(TX0 + 0.06, YO - WO / 2 + 0.06, ZM), (TX1 - 0.06, YO - WO / 2 + 0.06, ZM), (TX1 - 0.06, -0.06, ZM)], P)
# ---------------------------------------------------------------- üst kol (iç şerit) 5,76 -> 11,52, -X
s2 = RK.stairs(root, "up", (TX0, YI), 90, WI, ZM, ZT, P, kind='stone', rails=(True, False), fill=0.0)
xs = s2['end'][0]
# iç şerit kütlesinin dış yüzü (alt kolun iç duvarı) kesme taş
S.coursed(root, "mid_wall", (xs, -WI - 0.0), (TX0, -WI), 0.0, ZM - 0.2, st, sd, out=(0, -1), bw=1.2, bh=0.5, seed=7)
# tepe terası (11,52) + yarık ağzı yolu
RK.block(root, "top", xs - 3.0, xs, -2.4, 0.0, 0.0, ZT, sd)
S.coursed(root, "top_f", (xs - 3.0, -2.4), (xs, -2.4), 0.0, ZT, st, sd, out=(0, -1), bw=1.2, bh=0.55, seed=8)
S.coursed(root, "top_w", (xs - 3.0, -2.4), (xs - 3.0, 0.0), 0.0, ZT, st, sd, out=(-1, 0), bw=1.2, bh=0.55, seed=9)
RK.rail(root, "top_rl", [(xs - 0.06, -2.34, ZT), (xs - 2.94, -2.34, ZT), (xs - 2.94, -0.06, ZT)], P)
RK.rail(root, "top_rl2", [(xs - 0.06, -1.56, ZT), (xs - 0.06, -2.34, ZT)], P)

# ---------------------------------------------------------------- yarık duvarı (kesilmiş kaya yüzü) + üstte kaya
CX0, CX1 = xs - 5.0, TX1 + 3.0
S.coursed(root, "cut_low", (CX0, 0.02), (CX1, 0.02), 0.0, 1.2, sd, None, out=(0, -1), bw=1.6, bh=0.6, seed=11)
K.box(root, "cliff_face", ((CX0 + CX1) / 2, 1.5, ZT / 2 + 0.5), (CX1 - CX0, 3.0, ZT + 1.0), P['rock'], col=True)
rnd = random.Random(5)
# yatay katmanlı kaya yüzü (yarık duvarı tabakaları; yüzeyden 0,1-0,25 taşar, merdiven kütlesine gömülür)
k = 0
for row in range(7):
    z = 1.2 + row * 1.6 + rnd.uniform(-0.2, 0.2)
    x = CX0 + rnd.uniform(-0.5, 0.5)
    while x < CX1 - 1.0:
        w = rnd.uniform(3.0, 6.0)
        S.rock_mass(root, "strata%d" % k, (x + w / 2, 0.12, z), (w, 0.5, rnd.uniform(1.1, 1.7)),
                    P['rock_dk'] if (row + k) % 3 == 0 else P['rock'], seed=30 + k, sub=1, rough=0.12, col=False)
        x += w * 0.92; k += 1
for i in range(6):
    x = CX0 + 2 + (CX1 - CX0 - 4) * i / 5
    S.rock_mass(root, "crown%d" % i, (x, 2.6, ZT + 0.2), (rnd.uniform(4.5, 6.0), 4.0, 1.8), P['rock'], seed=50 + i, sub=2, rough=0.15,
                flat_top=ZT + 0.35 if i % 2 else ZT + 0.8)
S.colonly(root, "cliff_top_walk", ((CX0 + CX1) / 2, 2.5, ZT - 0.1), (CX1 - CX0, 5.0, 0.2))

# ---------------------------------------------------------------- teras donatısı: saksılar, sedir, fenerler
for i, (x, y, z) in enumerate(((TX1 - 0.5, -0.5, ZM), (xs - 2.5, -0.5, ZT), (TX0 + 0.6, YO - 0.4, ZM))):
    K.box(root, "planter%d" % i, (x, y, z + 0.3), (0.7, 0.7, 0.6), st, col=True)
    RK.bush(root, "plant%d" % i, (x, y, z + 0.6), 0.38, P, seed=i, n=2)
K.box(root, "bench_seat", (TX0 + 1.9, -0.35, ZM + 0.45), (1.8, 0.45, 0.08), P['wood'], col=True)
for s_ in (-1, 1):
    K.box(root, "bench_leg%d" % s_, (TX0 + 1.9 + s_ * 0.75, -0.35, ZM + 0.21), (0.12, 0.4, 0.42), sd)
# duvar konsollu asılı fenerler (her sahanlık hizasında)
lan_pts = []
for r in s1['runs'][1:]:
    o = Vector(r['origin']); lan_pts.append((o.x - 1.2, -WI - 0.06, o.z + 2.4, -1))
for r in s2['runs'][1:]:
    o = Vector(r['origin']); lan_pts.append((o.x + 1.2, -0.0, o.z + 2.4, -1))
lan_pts.append((TX1 - 1.4, 0.0, ZM + 2.4, -1))
for i, (x, y, z, sgn) in enumerate(lan_pts):
    K.box(root, "lbr_plate%d" % i, (x, y - 0.03, z), (0.16, 0.06, 0.3), P['iron'])
    PH.beam(root, "lbr_arm%d" % i, (x, y - 0.03, z + 0.08), (x, y - 0.6, z + 0.08), 0.05, 0.05, P['iron'])
    S.lantern(an, root, "lan%d" % i, (x, y - 0.58, z + 0.05), P, r=0.14, h=0.36, phase=i * 0.8)
# sarmaşıklar (yarık ağzından sarkar)
ivy = K.mat("M_tani_ivy", (0.36, 0.48, 0.24), rough=0.95)
for i in range(6):
    x = CX0 + 3.0 + i * (CX1 - CX0 - 6) / 5
    top = Vector((x, -0.15, ZT + 0.2))
    pts = [top + Vector((0.08 * math.sin(k * 1.7 + i), -0.04 * k, -0.55 * k)) for k in range(7)]
    v = A.tube(root, "ivy%d" % i, pts, 0.05, ivy, segs=5)
    leaves = []
    for k in range(1, 7):
        leaves.append(K.box(root, "ivyl%d_%d" % (i, k), tuple(pts[k] + Vector((0.07 * (-1) ** k, -0.03, 0))), (0.16, 0.03, 0.12), ivy,
                            rot=(0, 0.5 * (-1) ** k, 0)))
    o = KK.merge(root, "ivy%d" % i, [v] + leaves)
    an.strand("ivy%d_" % i, o, pts, nb=3, amp=6.0, k=1, lag=0.7, phase=i * 0.9)

RK.figure(cx, "fig_bot", -0.6, YO, 0.0)
RK.figure(cx, "fig_turn", TX0 + 1.0, YO, ZM)
RK.figure(cx, "fig_top", xs - 1.5, -1.2, ZT)
RK.finish(root, NAME, an, view=(20, 15), zoom=0.85, details=(
    ("detail_turn", (TX1 + 5.0, -9.0, ZM + 3.0), (TX0 + 0.5, -1.5, ZM + 0.5), 32),
    ("detail_flight", (6.0, -9.0, 2.5), (6.0, -1.5, 2.5), 30),
))
