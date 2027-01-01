"""Adalar arası taş kemer köprü (Kiri K0, A-M7): 16 m açıklıklı basık kemer (yükseklik 4 m), kemer taşları iki yüzde
gerçek blok, yan (spandrel) duvarlar, kemer üzengileri su içindeki taş ayaklara oturur; köprü iki ucunda adaların taş
rıhtım kıyısına (ada üstü kot +4 m, çimen/yosun) bağlanır. Yol eğimi ≤ 10°, iki yanda 1,1 m taş korkuluk duvarı.
Korkuluktan kemerin üstüne sarmaşıklar sarkar (salınır); iki uçta direk fenerleri sallanır. Su çizgisinde ıslak bant.
Kaynak: köyler/Current_Kirigakure.webp + refs/kiri/Kirigakure.png (taş örgü, kemerli geçitler), DUNYA_PLANI §4.2 K0
(adalar arası A-M7 taş kemer). Orijin = açıklık ortası, su seviyesi z=0; köprü X boyunca.
"""
import sys, os, math, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import asset_kit as K
import _prop_anim as A
import _pass_helpers as PH
import _kiri_kit as KK
from mathutils import Vector

NAME = "kiri_stone_arch_bridge"
K.reset()
root = K.root(NAME)
p = KK.pal()
KK.lantern_mat_paper_glow(p)
an = KK.Anim(root, NAME)

BED = -2.5
HS = 8.0                      # kemer yarı açıklığı
SPR = 0.8                     # üzengi kotu
RISE = 4.0
RC = (HS * HS + RISE * RISE) / (2 * RISE)
ZC = SPR + RISE - RC          # kemer merkezi
IZ = 4.0                      # ada üstü kotu
XE = 11.0                     # köprü ucu (ada kıyısı)
W = 4.0
CROWN = SPR + RISE + 0.75     # yol kotu tepede
def deck_z(x):
    t = min(1.0, abs(x) / XE)
    return CROWN + (IZ - CROWN) * t * t
def intrados(x):
    return ZC + math.sqrt(max(0.0, RC * RC - x * x))
# ---------------- gövde: profil (alt kemer + üst yol) Y boyunca
prof = []
n = 24
for i in range(n + 1):
    x = -HS + 2 * HS * i / n
    prof.append((x, intrados(x)))
prof += [(HS, BED), (XE, BED), (XE, deck_z(XE))]
for i in range(n, -1, -1):
    x = -XE + 2 * XE * i / n
    prof.append((x, deck_z(x) - 0.2))
prof += [(-XE, BED), (-HS, BED)]
# yan yüz (köprü gövdesi), çarpışmalı
PH.front_prism(root, "body", prof, -W / 2, W / 2, p["stone"], col=True)
# yol döşemesi (yürünür, taş plak)
road = []
for i in range(n + 1):
    x = -XE + 2 * XE * i / n
    road.append((x, deck_z(x)))
rp = road + [(XE, deck_z(XE) - 0.2)] + [(x, z - 0.2) for x, z in reversed(road)][1:]
PH.front_prism(root, "road", road + [(x, z - 0.2) for x, z in reversed(road)], -W / 2 + 0.3, W / 2 - 0.3, p["stone_dk"], col=True)
# korkuluk duvarları (1,1 m) + başlık
for s in (-1, 1):
    par = [(x, z + 1.1) for x, z in road] + [(x, z - 0.05) for x, z in reversed(road)]
    PH.front_prism(root, "parapet%d" % s, par, s * W / 2 - (0.3 if s > 0 else 0), s * W / 2 + (0 if s > 0 else 0.3), p["stone"], col=True)
    cap = [(x, z + 1.18) for x, z in road] + [(x, z + 1.08) for x, z in reversed(road)]
    PH.front_prism(root, "pcap%d" % s, cap, s * W / 2 - (0.36 if s > 0 else -0.06), s * W / 2 + (0.06 if s > 0 else 0.36), p["stone_dk"])
# kemer taşları (iki yüzde, radyal bloklar) + kilit taşı
vs = []
nv = 21
a0 = math.atan2(SPR - ZC, -HS); a1 = math.atan2(SPR - ZC, HS)
for s in (-1, 1):
    for i in range(nv):
        a = a0 + (a1 - a0) * (i + 0.5) / nv
        c = Vector((0, 0, ZC)) + Vector((math.cos(a), 0, math.sin(a))) * (RC + 0.35)
        c.y = s * (W / 2 + 0.06)
        big = 1.25 if i == nv // 2 else 1.0
        vs.append(K.box(root, "vou%d_%d" % (s, i), c, (0.62, 0.2, 0.75 * big), p["stone_dk"], rot=(0, math.pi / 2 - a, 0)))
KK.merge(root, "voussoirs", vs)
# su içindeki ayaklar (üzengi) + ıslak bant + yosun
for s in (-1, 1):
    K.courses(root, "pier%d" % s, (s * (HS + 0.9), 0, (BED + SPR) / 2), (1.8, W + 0.6, SPR - BED), p["stone"], p["stone_dk"], block=(0.7, 0.4), axis='Y', seed=5 + s)
    K.box(root, "pier_col%d" % s, (s * (HS + 0.9), 0, (BED + SPR) / 2), (1.8, W + 0.6, SPR - BED), p["stone"]).name = "pier_col%d-colonly" % s
    K.box(root, "pierwet%d" % s, (s * (HS + 0.9), 0, 0.15), (1.86, W + 0.66, 0.5), p["wet"])
    KK.moss_strip(root, "pmoss%d" % s, (s * HS, -W / 2 - 0.35), (s * HS, W / 2 + 0.35), (-s, 0, 0), 0.4, 0.5, 7 + s, p["moss_dk"], n=8)
# ---------------- ada kıyıları (iki uç): taş rıhtım duvarı + üstte çimen düzlük
for s in (-1, 1):
    x0 = s * XE
    K.courses(root, "bank%d" % s, (x0 + s * 3.0, 0, (BED + IZ) / 2), (6.0, 9.0, IZ - BED), p["stone"], p["stone_dk"], block=(0.9, 0.45), axis='Y', seed=12 + s)
    K.box(root, "bank_col%d" % s, (x0 + s * 3.0, 0, (BED + IZ) / 2), (6.0, 9.0, IZ - BED), p["stone"]).name = "bank_col%d-colonly" % s
    K.box(root, "bank_top%d" % s, (x0 + s * 3.0, 0, IZ + 0.06), (6.1, 9.1, 0.12), p["moss"], col=True)
    for yy in (-4.5, 4.5):
        K.box(root, "bank_wet%d_%d" % (s, int(yy)), (x0 + s * 3.0, yy * 1.006, 0.15), (6.04, 0.05, 0.5), p["wet"])
    # fener direği + kol
    post = Vector((x0 - s * 0.2, -W / 2 - 0.3, IZ))
    K.box(root, "lpost%d" % s, (post.x, post.y, IZ + 1.4), (0.22, 0.22, 2.8), p["stone_dk"], col=True)
    hook = PH.bracket(root, "lbr%d" % s, (post.x, post.y + 0.11, IZ + 2.6), (0, 1, 0), p["iron"], reach=0.55)
    KK.hang_lantern(an, root, "lant%d" % s, hook, p, phase=0.4 + s)
# ---------------- korkuluktan sarkan sarmaşıklar (kemerin iki yüzü)
rnd = random.Random(3)
k = 0
for s in (-1, 1):
    for x in (-4.5, -1.5, 2.0, 5.0):
        x += rnd.uniform(-0.6, 0.6)
        top = Vector((x, s * (W / 2 + 0.1), deck_z(x) + 1.0))
        L = top.z - intrados(x) - 0.3 + rnd.uniform(-0.3, 0.6)
        L = max(1.5, min(L, top.z - 1.0))
        v, pts = KK.vine(root, "vine%d" % k, top, L, 60 + k, p, n=8)
        an.strand("vn%d" % k, v, pts, nb=3, amp=4.0, k=1, lag=0.8, phase=k * 0.7, axis_mix=0.3)
        k += 1
# yol üstü yosun kenarları
KK.water_ctx("archb", -18, 18, -10, 10, z=0.0, bed=BED)
an.build()
KK.finish(root, NAME, an, view=(30, 14), zoom=0.6, aim=(0, 0, 3.5))
