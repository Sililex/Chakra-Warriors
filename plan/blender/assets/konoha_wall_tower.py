"""Konoha köy suru — gözetleme kulesi parçası (20 m sur + ortada sekizgen kule).
Kaynak: refs/konoha_kat/konoha_wall_Zero_Hour.png (surun köşesinde sekizgen gövdeli kule, basamaklı kat kat kiremit
başlık), konoha_gate.py renkleri. Kule: sekizgen (iç teğet yarıçap 4,2 m), dışa 2,6 m taşar; gövde yerden yürüme yoluna
kadar dolu (taş taban, krem sıva, köşelerde koyu ahşap dikmeler, kırmızı-turuncu silme). Yol kotunda (11,52) gözetleme
odası: yürüme yolu iki yandaki kapıdan odanın içinden geçer, dışa bakan üç yüzde geniş kafesli gözetleme pencereleri,
içe bakan yüzlerde küçük pencereler. Üstte iki kademe turuncu kiremit sekizgen çatı (alt saçak + küçük üst köşk + sivri
başlık, tepede metal tepelik). Hepsi kendi şekliyle çarpışmalı.
Orijin = parça ortası, sur ekseni, zemin. Sur X boyunca, DIŞ = -Y.
"""
import sys, os, math, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mathutils import Vector
import _konoha_wall_kit as W

NAME = "konoha_wall_tower"
root, G = W.setup(NAME)
p = W.pal()
rnd = random.Random(51)
A = 4.2                      # iç teğet yarıçap
CY = 0.4                     # kule merkezi y
RC = A / math.cos(math.pi / 8)
D = W.DECK
for (x0, x1) in ((-10, -6), (-6, -A + 0.1), (A - 0.1, 6), (6, 10)):
    W.wall_bay(G, root, p, x0, x1, 0.0, 0.0, D, rnd=rnd, name="b%d" % int(x0 * 10),
               loop_at=[u for u in (x0 + 1.0, x0 + 3.0) if u < x1 - 0.4])
a0 = math.pi / 8
# ---------------------------------------------------------------- gövde (yerden yol kotuna)
G.lathe(p["stone_d"], 0, CY, [(0, -1.0), (RC + 0.25, -1.0), (RC + 0.25, 1.2), (0, 1.2)], segs=8, a0=a0, a1=a0 + 2 * math.pi, col=True, smooth=False)
G.lathe(p["stone"], 0, CY, [(0, 1.2), (RC + 0.14, 1.2), (RC + 0.14, 1.36), (0, 1.36)], segs=8, a0=a0, a1=a0 + 2 * math.pi, smooth=False)
G.lathe(p["wall"], 0, CY, [(0, 1.0), (RC, 1.0), (RC, D - 0.62), (0, D - 0.62)], segs=8, a0=a0, a1=a0 + 2 * math.pi, col=True, smooth=False)
G.lathe(p["red"], 0, CY, [(0, D - 0.62), (RC + 0.2, D - 0.62), (RC + 0.2, D - 0.28), (0, D - 0.28)], segs=8, a0=a0, a1=a0 + 2 * math.pi, col=True, smooth=False)
G.lathe(p["red_d"], 0, CY, [(RC - 0.2, D - 0.66), (RC + 0.24, D - 0.66), (RC + 0.24, D - 0.6), (RC - 0.2, D - 0.6)], segs=8, a0=a0, a1=a0 + 2 * math.pi, smooth=False)
G.lathe(p["stone_d"], 0, CY, [(0, D - 0.3), (RC - 0.1, D - 0.3), (RC - 0.1, D - 0.06), (0, D - 0.06)], segs=8, a0=a0, a1=a0 + 2 * math.pi, col=True, smooth=False)
G.lathe(p["pave"], 0, CY, [(0, D - 0.08), (A - 0.3, D - 0.08), (A - 0.3, D), (0, D)], segs=8, a0=a0, a1=a0 + 2 * math.pi, col=True, smooth=False)
for k in range(8):
    a = a0 + k * math.pi / 4
    u = Vector((math.cos(a), math.sin(a), 0))
    q = Vector((0, CY, 0)) + u * (RC + 0.02)
    G.obox(p["beam"], (q.x, q.y, (1.36 + D - 0.86) / 2), u, Vector((-u.y, u.x, 0)), (0.12, 0.34, D - 0.86 - 1.36))
    if k % 2 == 0:   # yüz ortasında ince ara dikme + yağmur lekesi
        ph = k * math.pi / 4 + math.pi / 4
        n = Vector((math.cos(ph), math.sin(ph), 0))
        if n.y < 0.5:
            q2 = Vector((0, CY, 0)) + n * (A + 0.02)
            G.obox(p["stain"], (q2.x, q2.y, D - 3.0), n, Vector((-n.y, n.x, 0)), (0.01, 0.3, 4.2))
# ---------------------------------------------------------------- gözetleme odası
ZR0, ZR1 = D, D + 3.3
t = 0.35
wpan = 2 * A * math.tan(math.pi / 8) + 0.02
for k in range(8):
    ph = k * math.pi / 4
    n = Vector((math.cos(ph), math.sin(ph), 0)); tg = Vector((-math.sin(ph), math.cos(ph), 0))
    c = Vector((0, CY, 0)) + n * (A - t / 2)
    holes = []
    if k in (0, 4):                                    # yol kapıları (±X)
        ylo, yhi = W.WALK_Y0 + 0.1, W.WALK_Y1 - 0.2
        us = sorted([(ylo - CY) * (1 if k == 0 else -1), (yhi - CY) * (1 if k == 0 else -1)])
        holes = [(us[0], us[1], 0.0, 2.55)]
    elif k in (5, 6, 7):                               # dışa bakan geniş gözetleme pencereleri
        holes = [(-1.15, 1.15, 1.0, 2.45)]
    else:                                              # içe bakan küçük pencereler
        holes = [(-0.45, 0.45, 1.25, 2.25)]
    W.panel_holes(G, p["wall"], c, tg, t, wpan, ZR0, ZR1, holes, col=True)
    for (ua, ub, za, zb) in holes:
        if za > 0.01:
            W.frame_hole(G, p["beam"], c + tg * 0.0, tg, t, ua, ub, ZR0 + za, ZR0 + zb, bars=(4 if ub - ua > 1.5 else 1), m_bar=p["beam"], sill=p["wood"])
        else:
            W.frame_hole(G, p["beam"], c, tg, t, ua, ub, ZR0 - 0.02, ZR0 + zb + 0.02, fw=0.12)
    G.obox(p["beam"], (c.x, c.y, ZR1 - 0.12), tg, n, (wpan, t + 0.08, 0.24))
for k in range(8):
    a = a0 + k * math.pi / 4
    u = Vector((math.cos(a), math.sin(a), 0))
    q = Vector((0, CY, 0)) + u * (RC - 0.12)
    G.box(p["beam"], (q.x, q.y, (ZR0 + ZR1) / 2), (0.3, 0.3, ZR1 - ZR0))
# iç: tavan + duvar dibinde nöbet sekisi + asılı fener
G.lathe(p["wood"], 0, CY, [(0, ZR1 - 0.1), (RC - 0.2, ZR1 - 0.1), (RC - 0.2, ZR1 + 0.05), (0, ZR1 + 0.05)], segs=8, a0=a0, a1=a0 + 2 * math.pi, col=True, smooth=False)
for k in (5, 7):
    ph = k * math.pi / 4
    n = Vector((math.cos(ph), math.sin(ph), 0)); tg = Vector((-math.sin(ph), math.cos(ph), 0))
    c = Vector((0, CY, 0)) + n * (A - 0.75)
    G.obox(p["wood"], (c.x, c.y, D + 0.45), tg, n, (2.2, 0.6, 0.08), col=True)
    for s in (-0.9, 0.9):
        q = c + tg * s
        G.box(p["beam"], (q.x, q.y, D + 0.22), (0.1, 0.1, 0.44))
G.cyl(p["beam"], (0, CY, ZR1 - 0.4), 0.012, 0.6, segs=6)
G.cyl(p["warm"], (0, CY, ZR1 - 0.95), 0.22, 0.5, segs=12)
G.cyl(p["beam"], (0, CY, ZR1 - 0.68), 0.16, 0.06, segs=12)
G.cyl(p["beam"], (0, CY, ZR1 - 1.22), 0.16, 0.06, segs=12)
# ---------------------------------------------------------------- çatı: alt saçak + üst köşk + sivri başlık
ZE = ZR1 + 0.05
Ae = A + 1.5; At = A * 0.52
ZT = ZE + 2.0
G.lathe(p["roof"], 0, CY, [(0, ZE - 0.28), (Ae / math.cos(a0), ZE - 0.28), (Ae / math.cos(a0), ZE), (At / math.cos(a0), ZT), (0, ZT)],
        segs=8, a0=a0, a1=a0 + 2 * math.pi, col=True, smooth=False)
G.lathe(p["beam"], 0, CY, [(Ae / math.cos(a0) - 0.25, ZE - 0.42), (Ae / math.cos(a0) + 0.04, ZE - 0.42), (Ae / math.cos(a0) + 0.04, ZE - 0.24), (Ae / math.cos(a0) - 0.25, ZE - 0.24)],
        segs=8, a0=a0, a1=a0 + 2 * math.pi, smooth=False)
W.oct_ribs(G, p["rib"], 0, CY, Ae - 0.05, ZE + 0.02, At + 0.1, ZT - 0.05, n_per=9)
W.oct_hips(G, p["rib"], 0, CY, Ae / math.cos(a0), ZE, At / math.cos(a0), ZT)
# üst köşk
A2 = At - 0.15
ZK = ZT + 1.5
G.lathe(p["wall"], 0, CY, [(0, ZT - 0.1), (A2 / math.cos(a0), ZT - 0.1), (A2 / math.cos(a0), ZK), (0, ZK)], segs=8, a0=a0, a1=a0 + 2 * math.pi, col=True, smooth=False)
for k in range(8):
    ph = k * math.pi / 4
    n = Vector((math.cos(ph), math.sin(ph), 0)); tg = Vector((-math.sin(ph), math.cos(ph), 0))
    c = Vector((0, CY, 0)) + n * (A2 + 0.01)
    G.obox(p["dark"], (c.x, c.y, ZT + 0.8), n, tg, (0.04, 0.7, 0.55))
    G.obox(p["beam"], (c.x, c.y, ZT + 0.8), n, tg, (0.06, 0.06, 0.6))
    a = a0 + k * math.pi / 4
    u = Vector((math.cos(a), math.sin(a), 0))
    q = Vector((0, CY, 0)) + u * (A2 / math.cos(a0) + 0.02)
    G.box(p["beam"], (q.x, q.y, (ZT + ZK) / 2), (0.16, 0.16, ZK - ZT))
Ae2 = A2 + 1.0
ZT2 = ZK + 2.4
G.lathe(p["roof"], 0, CY, [(0, ZK - 0.22), (Ae2 / math.cos(a0), ZK - 0.22), (Ae2 / math.cos(a0), ZK), (0.25, ZT2), (0, ZT2)],
        segs=8, a0=a0, a1=a0 + 2 * math.pi, col=True, smooth=False)
W.oct_ribs(G, p["rib"], 0, CY, Ae2 - 0.05, ZK + 0.02, 0.35, ZT2 - 0.2, n_per=6)
W.oct_hips(G, p["rib"], 0, CY, Ae2 / math.cos(a0), ZK, 0.2, ZT2)
G.cyl(p["metal"], (0, CY, ZT2 + 0.5), 0.05, 1.2, segs=8)
G.sphere(p["metal"], (0, CY, ZT2 + 0.25), 0.18, segs=10, rings=6)
G.sphere(p["red"], (0, CY, ZT2 + 1.1), 0.12, segs=10, rings=6)
G.flush()
W.finish(root, NAME, views=((25, 18), (-150, 20), (40, 45)))
