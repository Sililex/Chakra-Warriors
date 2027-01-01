"""Kumo iğne tepesi platformu (B-Ku2): iğnenin kırık tepesini düzleyen güverte. Ortada iğne kayasına oturan taş döşeme
(r 10 m), dışında kaya kenarından 3,5 m taşan ahşap kalas halkası (r 10-13,5 m); taşan halkanın altında radyal ahşap
konsollar, ayakları ışınla bulunan kaya yüzüne gömülü (demir pabuç). Kenarda ince metal korkuluk (anime Kumo terasları);
korkuluk 3 bağlantı noktasında açık: 2 asma köprü ankrajı (çift ahşap dikme + kiriş + demir halka; boş nesne
conn_bridge_0/1) ve oyma merdiven başı (conn_stair; merdivenin üst sahanlığı buraya gelir). 4 fener direği (fenerler
salınır) + rüzgâr flaması. Tepe kaya parçası (-14 m'ye iner, aşağı doğru genişler) iğnenin üstüne gömülür.
Kaynak: refs/kumo/Kumogakure.png, kumogakure_koyler.png (iğne tepelerinde ince korkuluklu yuvarlak güverteler);
DUNYA_PLANI §5 B-Ku2. Orijin = güverte merkezi, güverte üstü z=0.
"""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import asset_kit as K
import big_kit as BK
import _prop_anim as A
import _pass_helpers as PH
import _kiri_kit as KK
import _kumo_kit as U
from mathutils import Vector

NAME = "kumo_needle_top_platform"
K.reset()
root = K.root(NAME)
p = U.pal()
KK.lantern_mat_paper_glow(p)
an = KK.Anim(root, NAME)
G = BK.Geo(root)

RS, RD = 10.0, 13.5           # taş döşeme / ahşap halka dış yarıçapı
ZS = -0.35                    # taş döşeme alt kotu (kayanın üstü)
# ---------------- tepe kayası (aşağı genişler)
out = U.blob_outline(0, 0, RS + 0.3, RS + 0.3, 26, seed=4, amp=0.10)
rock = U.crag(root, "cap_rock", out, ZS, -14.0, 4, p, taper=1.28, levels=8, jag=0.8, top_mat="krock_lt")
# ---------------- güverte
G.lathe(p["pave"], 0, 0, [(0, ZS), (RS, ZS), (RS, 0.0), (0, 0.0)], segs=48, col=True)
G.ring_band(p["stone_dk"], 0, 0, RS - 0.35, -0.02, 0.06, depth=0.35, segs=48)        # taş / ahşap birleşim bordürü
# ahşap halka: altta katı taşıyıcı halka (çarpışma) + üstte radyal kalaslar
G.lathe(p["wood"], 0, 0, [(RS - 0.2, -0.45), (RD, -0.45), (RD, -0.06), (RS - 0.2, -0.06)], segs=64, col=True)
NPL = int(2 * math.pi * RD / 0.32)
for i in range(NPL):
    a = 2 * math.pi * (i + 0.5) / NPL
    G.lathe(p["wood_lt"], 0, 0, [(RS + 0.02, -0.06), (RD - 0.02, -0.06), (RD - 0.02, 0.0), (RS + 0.02, 0.0)], segs=1,
            a0=a - 0.45 * 2 * math.pi / NPL, a1=a + 0.45 * 2 * math.pi / NPL, smooth=False)
G.ring_band(p["wood"], 0, 0, RD - 0.05, -0.55, -0.05, depth=0.12, segs=64)          # alın kirişi
# ---------------- konsollar (taşan halka altı)
NB = 16
for i in range(NB):
    a = 2 * math.pi * (i + 0.5) / NB
    d = Vector((math.cos(a), math.sin(a), 0))
    top = d * (RD - 0.3) + Vector((0, 0, -0.5))
    hit, nrm = U.surface_hit(rock, d * 30 + Vector((0, 0, -5.0)), -d)
    if hit is None:
        continue
    foot = hit - d * 0.25
    G.seg_box(p["wood"], top, foot, 0.22, 0.22, up=Vector((0, 0, 1)).cross(d))
    G.seg_box(p["wood"], d * (RS - 1.0) + Vector((0, 0, -0.55)), d * (RD - 0.1) + Vector((0, 0, -0.55)), 0.2, 0.26, up=Vector((0, 0, 1)).cross(d))
    G.box(p["iron"], hit + d * 0.02, (0.4, 0.4, 0.4), rot=(0, 0, a))
# ---------------- bağlantı noktaları
RR = RD - 0.15
CONN = {"conn_bridge_0": 0.0, "conn_bridge_1": math.radians(150), "conn_stair": math.radians(255)}
half = {"conn_bridge_0": 1.1 / RR, "conn_bridge_1": 1.1 / RR, "conn_stair": 1.3 / RR}
gaps = sorted((CONN[k] - half[k], CONN[k] + half[k]) for k in CONN)
for i, (g0, g1) in enumerate(gaps):
    n0 = g1
    n1 = gaps[(i + 1) % len(gaps)][0] + (2 * math.pi if i == len(gaps) - 1 else 0)
    U.rail_arc(G, p["iron"], 0, 0, RR, 0.0, n0, n1, h=1.1)
    U.col_arc(root, "railc%d" % i, 0, 0, RR, 0.0, n0, n1)
for k, a in CONN.items():
    d = Vector((math.cos(a), math.sin(a), 0)); t = Vector((-d.y, d.x, 0))
    e = PH.empty(root, k, d * RD, a)                  # yerel +X dışa bakar
    if k.startswith("conn_bridge"):
        for s in (-1, 1):
            b = d * (RD - 0.35) + t * (s * 0.8)
            G.box(p["wood"], b + Vector((0, 0, 1.0)), (0.3, 0.3, 2.6), rot=(0, 0, a))
            G.cyl(p["iron"], tuple(b + d * 0.16 + Vector((0, 0, 1.1))), 0.1, 0.04, segs=10, axis='Y', rot=(0, 0, a + math.pi / 2), smooth=False)
            G.cyl(p["iron"], tuple(b + d * 0.16 + Vector((0, 0, 0.05))), 0.1, 0.04, segs=10, axis='Y', rot=(0, 0, a + math.pi / 2), smooth=False)
            # dikme payandası (güverteye)
            G.seg_box(p["wood"], b + Vector((0, 0, 1.6)) - d * 0.1, b - d * 1.4 + Vector((0, 0, 0.02)), 0.16, 0.16, up=t)
        G.box(p["wood"], d * (RD - 0.35) + Vector((0, 0, 2.2)), (0.32, 2.0, 0.28), rot=(0, 0, a))
        U.col_path(root, k + "_postc", [d * (RD - 0.35) - t * 0.95, d * (RD - 0.35) - t * 0.65], h=2.3, t=0.3)
        U.col_path(root, k + "_postc2", [d * (RD - 0.35) + t * 0.65, d * (RD - 0.35) + t * 0.95], h=2.3, t=0.3)
    else:
        # merdiven başı: iki taş baba + iniş işareti (iç sahanlık taşı)
        for s in (-1, 1):
            b = d * (RD - 0.3) + t * (s * 1.45)
            G.box(p["carved"], b + Vector((0, 0, 0.5)), (0.45, 0.45, 1.0), rot=(0, 0, a), col=True)
            G.box(p["carved"], b + Vector((0, 0, 1.06)), (0.55, 0.55, 0.12), rot=(0, 0, a))
        G.box(p["carved"], d * (RD - 1.0) + Vector((0, 0, 0.01)), (2.0, 2.6, 0.04), rot=(0, 0, a))
# ---------------- fener direkleri + flama
for i, a in enumerate((math.radians(60), math.radians(105), math.radians(205), math.radians(310))):
    d = Vector((math.cos(a), math.sin(a), 0))
    b = d * (RS - 1.2)
    G.cyl(p["iron"], tuple(b + Vector((0, 0, 1.4))), 0.06, 2.8, segs=8)
    G.cyl(p["stone_dk"], tuple(b + Vector((0, 0, 0.12))), 0.22, 0.24, segs=10)
    hook = PH.bracket(root, "lb%d" % i, b + Vector((0, 0, 2.7)), -d, p["iron"], reach=0.55)
    KK.hang_lantern(an, root, "lant%d" % i, hook, p, phase=i * 1.3)
U.streamer(an, root, p, "flag", (2.5, -3.0, 0.0), 5.0, p["blue"], L=3.0, w=0.55, yaw=0.5)
G.flush()
an.build()
U.finish(root, NAME, an, view=(30, 22), zoom=0.8, ground=-14.5)
