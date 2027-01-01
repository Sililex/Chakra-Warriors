"""UZUSHIO — yıkık nöbet kulesi (cities2.txt uzushio: "6 nöbet kulesi"; tarif: koyu taş çekirdek, kireç dış kat, kiremit kırığı).
Düzen: yuvarlak taş kule, dış r 2,4, duvar 0,7, gövde 9 m; tepe kırık (7,8..9,6 dişli). Dışında duvara gömülü konsol taş helezon
merdiven (r 2,4..3,5; rıht <=0,16, 12 rıhtta 2,4 m sahanlık, dış korkuluk) 7,2'deki nöbet döşemesine çıkar; merdivenin bittiği
yerde duvar döşeme kotuna kadar yıkık (gedik = giriş). İç döşeme ahşap kirişler üstünde (kırık kenarı sarkar). Dış yüzde kireç
sıva parçaları, mazgal pencereler. Tepede eğik sancak direği + yırtık sancak, kırık çan askısında çan (sallanır). Dipte moloz.
Hareket: yırtık sancak dalgalanır, çan sallanır, sarmaşıklar salınır.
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

NAME = "uzushio_watch_tower"
root, P, an, cx = S.setup(NAME, 'kiyi')
S.village(P, 'uzushio')
RO, RI = 2.4, 1.7
FZ = 7.2
rnd = random.Random(3)
A0 = math.radians(-90)
# helezon merdiven önce (bitiş açısı gedik yerini belirler)
a_end, n, R = S.helix_stair(root, "hx", 0, 0, RO, RO + 1.1, 0.0, FZ, A0, P, m=P['core2'], m_side=P['core'], post_m=P['wood_dk'])
BRE = a_end + 0.35       # gedik merkezi (merdiven bitişinin hemen önünde)


def top(a):
    d = math.atan2(math.sin(a - BRE), math.cos(a - BRE))
    if abs(d) < 0.28:
        return FZ + 0.05
    base = 8.6 + 0.7 * math.sin(a * 3 + 1.0) + 0.3 * math.sin(a * 11)
    if abs(d) < 0.8:
        t = (abs(d) - 0.28) / 0.52
        return FZ + 0.05 + (base - FZ - 0.05) * t
    return base


S.broken_ring(root, "body", 0, 0, RI, RO, 0.0, top, P['core'], segs=36)
K.cyl(root, "plinth", (0, 0, 0.3), RO + 0.2, 0.6, P['core2'], segs=24)
# kireç sıva bantları
for i in range(18):
    a0 = 2 * math.pi * i / 18; a1 = 2 * math.pi * (i + 1) / 18
    if rnd.random() < 0.35:
        continue
    zt = min(top((a0 + a1) / 2) - 0.6, rnd.uniform(4.0, 7.4))
    if zt < 1.5:
        continue
    S.broken_ring(root, "coat%d" % i, 0, 0, RO, RO + 0.06, rnd.uniform(0.7, 1.6), lambda a, zt=zt: zt, P['lime'] if i % 3 else P['lime2'], segs=3,
                  a0=a0 + 0.01, a1=a1 - 0.01, col=False)
# mazgallar
for i, (a, z) in enumerate(((0.4, 3.0), (2.5, 5.2), (4.4, 2.2), (1.5, 6.4))):
    K.box(root, "slit%d" % i, ((RO + 0.07) * math.cos(a), (RO + 0.07) * math.sin(a), z), (0.06, 0.2, 0.9), P['mask_dk'], rot=(0, 0, a))
# nöbet döşemesi: kirişler + tahtalar (iç), çarpışma
for k in range(4):
    x = -1.2 + k * 0.8
    PH.beam(root, "fj%d" % k, (x, -math.sqrt(max(0.1, RI ** 2 - x * x)) - 0.25, FZ - 0.12), (x, math.sqrt(max(0.1, RI ** 2 - x * x)) + 0.25, FZ - 0.12), 0.18, 0.22, P['wood_dk'])
K.cyl(root, "floor", (0, 0, FZ + 0.0), RI + 0.02, 0.08, P['wood'], segs=20, col=True)
for k in range(3):   # kırık döşeme tahtası sarkar (gediğin karşısı)
    a = BRE + math.pi + (k - 1) * 0.3
    K.box(root, "fdang%d" % k, (1.2 * math.cos(a), 1.2 * math.sin(a), FZ - 0.4), (0.25, 0.9, 0.04), P['wood'], rot=(0.8, 0, a))
# gedik eşiği: döşemeden merdivene kesintisiz (taş eşik)
K.box(root, "sill", ((RI + RO) / 2 * math.cos(BRE), (RI + RO) / 2 * math.sin(BRE), FZ + 0.0), (0.8, 1.2, 0.12), P['core2'], rot=(0, 0, BRE), col=True)
# ---------------------------------------------------------------- tepe: sancak direği + yırtık sancak + çan askısı
pa = BRE + math.pi * 0.7
px, py = (RI + 0.35) * math.cos(pa), (RI + 0.35) * math.sin(pa)
pz0 = top(pa)
pole_top = Vector((px * 1.1, py * 1.1, pz0 + 3.4))
PH.beam(root, "pole", (px, py, pz0 - 0.4), tuple(pole_top), 0.09, 0.09, P['wood_dk'])
PH.beam(root, "pole_arm", tuple(pole_top - Vector((0, 0, 0.15))), tuple(pole_top + Vector((0.9, 0, -0.15))), 0.05, 0.05, P['wood_dk'])
bn = S.torn_cloth(root, "banner", 0.8, 1.8, 4, 7, P['cloth_t'], origin=tuple(pole_top + Vector((0.45, 0, -0.18))), seed=5, tear=0.5)
an.sheet("banner", bn, pole_top + Vector((0.05, 0, -0.18)), pole_top + Vector((0.85, 0, -0.18)), 1.8, cols=2, nseg=4, amp=18.0, k=1, lag=0.8, col_lag=0.5)
# çan askısı (iç döşemede iki dikme + kiriş, çan asılı)
ba = BRE + math.pi * 1.25
bx, by = 0.6 * math.cos(ba), 0.6 * math.sin(ba)
for sd in (-1, 1):
    K.box(root, "bf_leg%d" % sd, (bx + sd * 0.7 * math.sin(ba), by - sd * 0.7 * math.cos(ba), FZ + 1.1), (0.14, 0.14, 2.2), P['wood_dk'], col=True)
PH.beam(root, "bf_top", (bx + 0.75 * math.sin(ba), by - 0.75 * math.cos(ba), FZ + 2.2), (bx - 0.75 * math.sin(ba), by + 0.75 * math.cos(ba), FZ + 2.2), 0.14, 0.16, P['wood_dk'])
bt = Vector((bx, by, FZ + 2.12))
bell = [A.lathe(root, "bell", [(0.0, -0.05), (0.32, -0.62), (0.3, -0.55), (0.22, -0.2), (0.14, -0.05), (0.0, 0.0)], K.mat("M_uzu_bronze", (0.36, 0.42, 0.34), rough=0.5, metal=0.6),
                segs=12, center=tuple(bt))]
an.sway("bell", tuple(bt), bell, amp=(4.0, 2.5), k=(1, 1), phase=(0.3, 1.1), length=0.6)
# ---------------------------------------------------------------- dipte moloz + sarmaşık
S.rubble(root, "rub", (math.cos(BRE) * 4.6, math.sin(BRE) * 4.6), (2.2, 2.2), 20, 4, [P['core'], P['core2'], P['lime']], shards=[P['tile']], nshard=10, size=(0.2, 0.5))
for i, a in enumerate((BRE + 2.0, BRE + 3.3)):
    o = (round(math.cos(a)), 0) if abs(math.cos(a)) > abs(math.sin(a)) else (0, round(math.sin(a)))
    S.ivy(root, an, "ivy%d" % i, ((RO + 0.08) * math.cos(a), (RO + 0.08) * math.sin(a), top(a) - 0.2), P, n=7, drop=0.55, out=o, phase=i)
K.box(cx, "ground", (0, 0, -0.1), (40, 40, 0.2), K.mat("_ctx_uzu_ground", (0.55, 0.52, 0.40)))
RK.figure(cx, "fig_top", -0.5 * math.cos(BRE), -0.5 * math.sin(BRE), FZ + 0.04)
RK.figure(cx, "fig_gr", 5.0, -4.0, 0.0)
RK.finish(root, NAME, an, view=(-30, 15), zoom=0.85, details=(
    ("detail_top", tuple(Vector((math.cos(BRE), math.sin(BRE), 0)) * 8.0 + Vector((0, 0, FZ + 4.0))), (0.0, 0.0, FZ + 1.0), 32),
))
