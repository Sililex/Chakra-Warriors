"""B-I4 Iwa pazar köprüsü: iki tabakalı kaya kulesinin düz tepelerine oturan 9 m genişlikte taş kemer köprü; üstünde iki
sıra pazar tezgâhı (arka dikmeleri kemerli korkuluğa yaslı, bez çatılı), altında kemerin içinden geçen döşeli alt yol ve
kemer ayağı dibinde iki tezgâh daha = iki katmanlı pazar (köprü üstü + altından geçen yol). Tezgâh dikmeleri arasında
fener ipleri. Kaynak: DUNYA_PLANI §6.3 (kaya kuleleri arası çarşı köprüsü, çok katmanlı pazar), refs/iwa/Iwagakure_no_Sato.png
(kuleler arası bağlantılar, taş kemerli korkuluk), Tsuchikage__guards.png (kemerli korkuluk).
Çarpışma: kuleler kendi şekli; köprü üstü yürüme yüzeyi ayrı nesne (upper_walk), alt yol ayrı nesne (lower_walk).
Hareket: tezgâh saçak bezleri dalgalanır, fenerler salınır. Orijin = alt yol ortası (köprü altı zemin); köprü X boyunca."""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mathutils import Vector
import asset_kit as K
import big_kit as BK
import _iwa_kit as I
import _kiri_kit as KK
import _pass_helpers as PH
import _prop_anim as A

NAME = "iwa_market_bridge"
root, G = I.setup(NAME)
p = I.pal()
ZD = 12.5             # kule tepesi / köprü gövdesi üstü
TX = 24.0
for i, sx in enumerate((-1, 1)):
    o, c, tz = I.spire(root, "tower%d" % i, ZD, 13.5, 9.5, 81 + i, p, segs=36, layer=(1.6, 3.2), bottom=-3.0, top_flat=1.0,
                       cracks=9, expo=1.0, flat_frac=0.9)
    o.location = (sx * TX, 0.0, 0.0)
    G.lathe(p["pave"], sx * TX + c.x, c.y, [(0, ZD), (8.0, ZD), (8.0, ZD + 0.1), (0, ZD + 0.1)], 32, col=True)
W2 = 4.5               # köprü yarı genişliği
XE = 20.0              # gövde uçları (kule içinde)
XS = 14.0              # kemer ayakları
ZS = 3.0; ZK = 9.0     # kemer üzengi / kilit kotu
def arc(n=24, off=0.0):
    pts = []
    for k in range(n + 1):
        t = k / n
        x = XS - 2 * XS * t
        # eliptik kemer
        z = ZS + (ZK - ZS) * math.sqrt(max(0.0, 1 - (x / XS) ** 2))
        pts.append((x * (1 + off / XS), z + off * math.sqrt(max(0.0, 1 - (x / XS) ** 2))))
    return pts
body = [(-XE, ZD - 0.6), (XE, ZD - 0.6), (XE, 0.0), (XS, 0.0)] + arc() + [(-XS, 0.0), (-XE, 0.0)]
PH.front_prism(root, "bridge_body", body, -W2, W2, p["carve"], col=True)
# kemer taş halkası (iki yüzde kabarık)
for sy in (-1, 1):
    ring = arc(24, 0.0) + list(reversed(arc(24, 0.9)))
    PH.front_prism(root, "voussoir%d" % (sy > 0), ring, sy * W2 - 0.12 if sy > 0 else -W2 - 0.12, sy * W2 + 0.12 if sy > 0 else -W2 + 0.12, p["carve_dk"])
    G.box(p["carve_dk"], (0, sy * (W2 + 0.05), ZD - 0.75), (2 * XE, 0.3, 0.3))     # korniş
# üst yürüme yüzeyi (ayrı nesne)
K.box(root, "upper_walk", (0, 0, ZD - 0.25), (2 * XE + 2.0, 2 * W2, 0.7), p["pave"], col=True)
# alt yol (ayrı nesne) + kemer ayağı dibi
K.box(root, "lower_walk", (0, 0, 0.03), (8.0, 34.0, 0.06), p["pave"], col=True)
# korkuluklar
XR = 17.0
for sy in (-1, 1):
    I.arcade_rail(G, root, p, "r%d" % (sy > 0), (-XR, sy * (W2 - 0.12), ZD + 0.1), (XR, sy * (W2 - 0.12), ZD + 0.1))
G.flush()

an = KK.Anim(root, NAME)
cols = [p["iwa_red"], p["ochre"], p["cloth_blue"], p["cloth_teal"]]
k = 0
fronts = []
for sy in (-1, 1):
    for x in (-10.5, -3.5, 3.5, 10.5):
        if (sy < 0 and x == 3.5) or (sy > 0 and x == -3.5):
            continue           # yürüme boşluğu
        e = PH.empty(root, "stall_n%d" % k, (0, 0, ZD + 0.1))
        Gs = BK.Geo(e)
        fronts.append(I.stall(Gs, root, an, p, "stall%d" % k, x, sy * (W2 - 1.25), -sy, cloth=cols[k % 4], seed=k, z0=ZD + 0.1))
        Gs.flush(); k += 1
# alt yol tezgâhları: kemer ayağının dibinde, yolun iki yanında
for i, (x, y) in enumerate(((-6.2, -5.0), (6.2, 5.0))):
    e = PH.empty(root, "stall_lw%d" % i, (0, 0, 0.06))
    Gs = BK.Geo(e)
    I.stall(Gs, root, an, p, "stall_lw%d" % i, x, y, -1 if i == 0 else 1, cloth=cols[(i + 2) % 4], seed=30 + i, z0=0.06)
    Gs.flush()
# fener ipleri: köprü üstünde iki yandaki tezgâh dikmeleri arası (çapraz), fenerler salınır
for j, x in enumerate((-7.0, 7.0)):
    a = Vector((x, -(W2 - 0.2), ZD + 0.1 + 2.9)); b = Vector((x, W2 - 0.2, ZD + 0.1 + 2.9))
    PH.pipe(root, "lpost%da" % j, a - Vector((0, 0, 2.9)), a + Vector((0, 0, 0.1)), 0.06, p["wood"], segs=6)
    PH.pipe(root, "lpost%db" % j, b - Vector((0, 0, 2.9)), b + Vector((0, 0, 0.1)), 0.06, p["wood"], segs=6)
    rope, pts = A.sag_rope(root, "lrope%d" % j, a, b, 0.5, 0.02, p["rope"], n=16)
    for q, t in enumerate((0.25, 0.5, 0.75)):
        hp = pts[int(t * 16)]
        KK.hang_lantern(an, root, "lan%d_%d" % (j, q), tuple(hp), p, r=0.15, h=0.38, phase=j + q * 0.9)
an.build()
I.finish(root, NAME, an, view=(30, 18), zoom=0.8)
import _suna_kit as S
S.extra_shot(NAME, "deck", (-14.0, -16.0, ZD + 9.0), (0.0, 0.0, ZD + 1.0), lens=28)
S.extra_shot(NAME, "under", (0.0, -26.0, 3.0), (0.0, 0.0, 4.0), lens=28)
