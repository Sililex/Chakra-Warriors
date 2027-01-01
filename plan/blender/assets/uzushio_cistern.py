"""UZUSHIO — kırık sarnıç (cities2.txt uzushio: "3 kırık sarnıç"; tarif: koyu taş çekirdek, kireç dış kat, açık kesit).
Düzen: yarı gömülü yuvarlak taş sarnıç, dış yarıçap 4,2, duvar 0,7; yer 0, duvar tepesi 2,4 (yürünür kemer taşı), iç taban -1,6,
durgun su 0,5 (gedik eşiğinin altında). Güneydoğu (-X+Y.. ) yanda duvar yarılmış: gedik 0,7'ye iner, kırık yüzler kapalı; gedik eşiğinin altındaki çatlaktan (0,42) sızan su dış yüzden
aşağı damlar ve yerde gölcük yapar (sarnıç suyu gediğin altında kalan çatlaktan sızar). Dışta kireç sıva bant bant, düşmüş
parçalar yerde. Kuzey yanda yerden duvar tepesine taş merdiven (15 rıht: 12 + 2,4 m sahanlık + 3); tepede ahşap kuyu çıkrığı
(iki ayak + makara), ipte kova sarkar. İçeride suya inen yarım dairesel taş basamaklar duvara gömülü (konsol).
Hareket: kova ve ip sallanır, gedikten damlalar akar, su yüzeyinde halkalar (yüzen yaprak sallanır).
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

NAME = "uzushio_cistern"
root, P, an, cx = S.setup(NAME, 'kiyi')
S.village(P, 'uzushio')
P['drop'] = K.mat("M_uzu_water_drop", (0.55, 0.70, 0.75), rough=0.1)
RO, RI = 4.2, 3.5
ZT = 2.4
BOT, WL = -1.6, 0.5
GAP = math.radians(-40)          # gedik açısı (merkezi)
rnd = random.Random(6)


def top(a):
    d = math.atan2(math.sin(a - GAP), math.cos(a - GAP))
    if abs(d) < 0.32:
        return 0.7 + 0.25 * math.sin(a * 13)
    if abs(d) < 0.7:
        t = (abs(d) - 0.32) / 0.38
        return 0.7 + (ZT - 0.7) * t + 0.18 * math.sin(a * 17) * (1 - t)
    return ZT


S.broken_ring(root, "wall", 0, 0, RI, RO, BOT, top, P['core'], segs=40)
S.broken_ring(root, "rim", 0, 0, RI - 0.05, RO + 0.05, ZT - 0.02, lambda a: ZT + 0.14 if top(a) >= ZT - 0.01 else 0, P['core2'], segs=40, bot_fn=lambda a: ZT - 0.02)
# dış kireç sıva bantları (bazı dilimler düşmüş, gedik yakını yok)
for i in range(20):
    a0 = 2 * math.pi * i / 20; a1 = 2 * math.pi * (i + 1) / 20
    am = (a0 + a1) / 2
    if top(am) < ZT - 0.05 or rnd.random() < 0.3:
        continue
    zt = rnd.uniform(1.6, 2.2)
    S.broken_ring(root, "coat%d" % i, 0, 0, RO, RO + 0.06, rnd.uniform(0.05, 0.4), lambda a, zt=zt: zt, P['lime'] if i % 3 else P['lime2'], segs=3,
                  a0=a0 + 0.01, a1=a1 - 0.01, col=False)
K.cyl(root, "floor", (0, 0, BOT - 0.15), RI + 0.05, 0.3, P['core2'], segs=24)
water_m = K.mat("M_uzu_cistern_water", (0.20, 0.32, 0.30), rough=0.05)
K.cyl(root, "water", (0, 0, WL - 0.01), RI - 0.01, 0.02, water_m, segs=24)
S.colonly(root, "rim_walk_n", (0, 3.85, ZT), (2.4, 0.7, 0.2))
# iç konsol basamaklar: kuzey duvardan suya (yay boyunca)
for k in range(10):
    a = math.radians(95) + k * 0.13
    z = ZT - 0.16 * (k + 1) - 0.12
    r = RI - 0.35
    K.box(root, "istep%d" % k, (r * math.cos(a), r * math.sin(a), z), (0.7, 0.4, 0.14), P['core2'], rot=(0, 0, a), col=True)
# ---------------------------------------------------------------- dış merdiven (kuzey): yerden tepeye
s = RK.stairs(root, "st", (-8.6, 4.75), -90, 1.6, 0.0, ZT, P, kind='stone', rails=(True, False), fill=0.0, m=P['core2'], m_side=P['core'])
print("STAIR_END", s['end'])
RK.block(root, "stair_head", -1.2, 1.2, 3.7, 5.55, 0.0, ZT, P['core'])
K.box(root, "stair_head_cap", (0, 4.62, ZT + 0.05), (2.5, 1.9, 0.1), P['core2'])
# ---------------------------------------------------------------- kuyu çıkrığı (kuzey kemer üstü)
for sd in (-1, 1):
    K.box(root, "wl_leg%d" % sd, (sd * 0.9, 3.85, ZT + 0.9), (0.14, 0.14, 1.8), P['wood_dk'], col=True)
PH.beam(root, "wl_axle", (-1.0, 3.85, ZT + 1.7), (1.0, 3.85, ZT + 1.7), 0.1, 0.1, P['wood'])
K.cyl(root, "wl_drum", (0, 3.85, ZT + 1.7), 0.16, 0.9, P['wood'], segs=10, axis='X')
PH.beam(root, "wl_arm", (0, 3.85, ZT + 1.7), (0, 3.2, ZT + 1.7), 0.08, 0.08, P['wood_dk'])
K.cyl(root, "wl_pulley", (0, 3.15, ZT + 1.62), 0.12, 0.06, P['iron'], segs=10, axis='X')
top_p = Vector((0, 3.05, ZT + 1.55))
rope = PH.pipe(root, "wl_rope", top_p, top_p - Vector((0, 0, 2.8)), 0.014, P['rope'] if 'rope' in P else P['wood'], segs=4)
bucket = A.lathe(root, "wl_bucket", [(0.15, 0.0), (0.18, 0.3), (0.19, 0.32), (0.0, 0.04)], P['wood_dk'], segs=10, center=tuple(top_p - Vector((0, 0, 3.12))))
an.sway("bucket", tuple(top_p), [rope, bucket], amp=(4.0, 5.0), k=(1, 1), phase=(0.2, 1.3), length=3.0)
# ---------------------------------------------------------------- gedikten sızıntı: damlalar + yerde gölcük + taş ıslaklığı
ga = GAP
mouth = Vector((RO * math.cos(ga), RO * math.sin(ga), 0.42))
KK.Drips(an, P, "seep").add(mouth + Vector((0.05 * math.cos(ga), 0.05 * math.sin(ga), 0)), 0.02, n=4, k=2) if hasattr(KK, "Drips") else None
wet = K.mat("M_uzu_wet_stone", (0.22, 0.22, 0.22), rough=0.2)
c = Vector(((RO + 0.04) * math.cos(ga), (RO + 0.04) * math.sin(ga), 0.21))
K.box(root, "wet_streak", tuple(c), (0.04, 0.5, 0.42), wet, rot=(0, 0, ga))
pc = Vector(((RO + 1.0) * math.cos(ga), (RO + 1.0) * math.sin(ga), 0.01))
pool = K.cyl(root, "pool", tuple(pc), 1.0, 0.02, water_m, segs=14)
pool.scale = (1.4, 0.9, 1)
pool.rotation_euler = (0, 0, ga)
# ---------------------------------------------------------------- moloz (gedik dışında yere yayılmış duvar taşları)
S.rubble(root, "rub_gap", ((RO + 2.2) * math.cos(ga + 0.25), (RO + 2.2) * math.sin(ga + 0.25)), (2.0, 2.0), 22, 3, [P['core'], P['core2'], P['lime']],
         shards=[P['tile']], nshard=6, size=(0.2, 0.55))
S.rubble(root, "rub_in", (2.0 * math.cos(ga), 2.0 * math.sin(ga)), (1.0, 1.0), 8, 4, [P['core']], z=BOT, size=(0.25, 0.5))
# yüzen yaprak/odun parçası (suda sallanır)
lf = K.box(root, "float_wood", (-1.0, -0.6, WL + 0.03), (0.9, 0.12, 0.08), P['wood'], rot=(0, 0, 0.6))
S.bob(an, "float", (-1.0, -0.6, WL), [lf], heave=0.03, roll=4.0, pitch=2.0, phase=0.4)
for i, a in enumerate((2.2, 3.4)):
    S.ivy(root, an, "ivy%d" % i, ((RO + 0.08) * math.cos(a), (RO + 0.08) * math.sin(a), ZT + 0.1), P, n=4, drop=0.5,
          out=(round(math.cos(a)), round(math.sin(a))) if abs(math.cos(a)) > 0.7 else (0, 1 if math.sin(a) > 0 else -1), phase=i)
S.broken_ring(cx, "ground", 0, 0, RI, 22.0, -0.2, lambda a: 0.0, K.mat("_ctx_uzu_ground", (0.55, 0.52, 0.40)), segs=40, col=False)
RK.figure(cx, "fig_rim", 0.4, 3.85, ZT + 0.14)
RK.figure(cx, "fig_gr", -6.0, -3.0, 0.0)
RK.finish(root, NAME, an, view=(-40, 25), zoom=0.85, details=(
    ("detail_gap", tuple(pc * 2.2 + Vector((0, 0, 2.0))), (pc.x * 0.8, pc.y * 0.8, 0.8), 30),
    ("detail_well", (-3.0, 9.0, ZT + 3.0), (0.0, 3.4, ZT + 0.8), 30),
))
