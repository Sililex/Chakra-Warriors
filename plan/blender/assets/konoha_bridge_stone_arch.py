"""Naka Nehri taş kemer köprüsü (15 m açıklık): tek basık kemer, kesme taş, kambur yol.
Kaynak: plan 02_KONOHA §2 K0 (4 köprü: taş kemer, ahşap, demir), Japon taş kemer köprüleri (megane-bashi: tek kemer, iri
kemer taşları, kambur yol, alçak taş korkuluk, uçlarda taş babalar), konoha_river_quay ile aynı taş.
Yapı: nehir 15 m (kıyı duvarları x = ±7,5), su z=0, kıyı (K0 sekisi) z=2,2 (rıhtım kotu). Kemer üzengisi z=0,7, kemer
yüksekliği 3 m (iç yüz tepe 3,7), kemer halkası 0,75 m: iki yüzde 23 ayrı kemer taşı + büyük kilit taşı. Yan (spandrel)
duvarlar kesme taş örgü, yolun altında silme, iki yanda 0,9 m taş korkuluk + koyu başlık, kemer başlarında ve uçlarda
fener başlıklı taş babalar. Yol: 4,5 m, kambur (tepe 4,9 m, uçlar 2,2 m, en dik 1:3,6), taş döşeli. Abutmanlar dibe
(-1 m) iner, yaklaşımlar kıyıya gömülü. Gövde (yol yüzü dahil) ve korkuluk katı.
Orijin = açıklık ortası, su seviyesi (z=0); köprü X boyunca (-15..15), nehir Y boyunca akar.
"""
import sys, os, math, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mathutils import Vector
import _konoha_wall_kit as W

NAME = "konoha_bridge_stone_arch"
root, G = W.setup(NAME)
p = W.pal()
rnd = random.Random(121)
SPAN, ZS, RISE, RING = 15.0, 0.7, 3.0, 0.75
HS = SPAN / 2
RA = (HS ** 2 + RISE ** 2) / (2 * RISE)
CZ = ZS + RISE - RA
XE, ZBANK = 15.0, 2.2
HW = 2.6          # gövde yarı genişlik
DCROWN = 4.9


def zdeck(x):
    return ZBANK + (DCROWN - ZBANK) * math.cos(math.pi * x / (2 * XE)) ** 2


def zin(x):
    return CZ + math.sqrt(max(0.0, RA ** 2 - x * x))


def zex(x):
    return CZ + math.sqrt(max(0.0, (RA + RING) ** 2 - x * x))


def zbot(x, region_x):
    ax = abs(region_x)
    if ax < HS:
        return zin(x)
    if ax < HS + 1.5:
        return -1.0
    return ZBANK - 0.6


# gövde: dilim dilim (her dilim dışbükey dörtgen prizma)
xs = sorted(set([round(-XE + i * 0.5, 4) for i in range(int(2 * XE / 0.5) + 1)] + [-HS - 1.5, -HS, HS, HS + 1.5]))
for a, b in zip(xs[:-1], xs[1:]):
    mid = (a + b) / 2
    G.yprism(p["stone_w"], [(a, zbot(a, mid)), (b, zbot(b, mid)), (b, zdeck(b)), (a, zdeck(a))], -HW, HW, col=True)
# kemer taşları (iki yüz)
th0 = math.asin(HS / RA)
nv = 23
for i in range(nv):
    t0 = -th0 + 2 * th0 * i / nv; t1 = -th0 + 2 * th0 * (i + 1) / nv
    g = 0.0035
    key = (i == nv // 2)
    ro = RA + RING + (0.25 if key else 0.0)
    for sy in (-1, 1):
        y0, y1 = sy * (HW - 0.05), sy * (HW + 0.06 + (0.04 if key else 0.0))
        pts = []
        for t in (t0 + g, t1 - g):
            for rr in (RA - 0.02, ro):
                for yy in (y0, y1):
                    pts.append((rr * math.sin(t), yy, CZ + rr * math.cos(t)))
        G.hull(p["stone_w2"] if i % 2 else p["stone"], pts)
# yan duvar kesme taş örgü + silme
for sy in (-1, 1):
    W.ashlar(G, [p["stone_w"], p["stone_w2"], p["stone_w"]], 'X', sy * HW, sy, -XE + 0.3, XE - 0.3,
             lambda u: (zex(u) + 0.05) if abs(u) < HS + 0.1 else (-0.6 if abs(u) < HS + 1.5 else ZBANK - 0.4),
             lambda u: zdeck(u) - 0.42, rnd, row=0.42, blen=(0.7, 1.3))
    for a, b in zip(xs[:-1], xs[1:]):
        G.seg_box(p["stone_d"], (a, sy * (HW + 0.06), zdeck(a) - 0.3), (b, sy * (HW + 0.06), zdeck(b) - 0.3), 0.22, 0.18)
# yol döşemesi + korkuluk
for a, b in zip(xs[:-1], xs[1:]):
    G.seg_box(p["pave"], (a + 0.02, 0, zdeck(a) + 0.03), (b - 0.02, 0, zdeck(b) + 0.03), 2 * HW - 0.8, 0.06)
    for sy in (-1, 1):
        yy = sy * (HW - 0.2)
        G.seg_box(p["stone_w"], (a, yy, zdeck(a) + 0.42), (b, yy, zdeck(b) + 0.42), 0.36, 0.9)
        G.seg_box(p["stone_d"], (a, yy, zdeck(a) + 0.92), (b, yy, zdeck(b) + 0.92), 0.46, 0.12)
for sy in (-1, 1):
    for a, b in zip(xs[:-1], xs[1:]):
        pass
    W.rail_col(root, "rc%d" % sy, (-XE, sy * (HW - 0.2), zdeck(-XE)), (-HS, sy * (HW - 0.2), zdeck(-HS)), h=1.0)
    W.rail_col(root, "rd%d" % sy, (-HS, sy * (HW - 0.2), zdeck(-HS)), (0, sy * (HW - 0.2), zdeck(0)), h=1.0)
    W.rail_col(root, "re%d" % sy, (0, sy * (HW - 0.2), zdeck(0)), (HS, sy * (HW - 0.2), zdeck(HS)), h=1.0)
    W.rail_col(root, "rf%d" % sy, (HS, sy * (HW - 0.2), zdeck(HS)), (XE, sy * (HW - 0.2), zdeck(XE)), h=1.0)
# taş babalar (kemer başları + uçlar): kare gövde + fener başlık
for x in (-XE + 0.3, -HS, HS, XE - 0.3):
    for sy in (-1, 1):
        y = sy * (HW - 0.2)
        z0 = zdeck(x)
        G.box(p["stone"], (x, y, z0 + 0.7), (0.5, 0.5, 1.4), col=True)
        G.box(p["stone_d"], (x, y, z0 + 1.45), (0.62, 0.62, 0.1))
        if abs(x) > HS:
            G.box(p["warm"], (x, y, z0 + 1.68), (0.3, 0.3, 0.34))
            for dx in (-1, 1):
                for dy in (-1, 1):
                    G.box(p["stone"], (x + dx * 0.18, y + dy * 0.18, z0 + 1.68), (0.08, 0.08, 0.36))
            G.hull(p["stone_d"], [(x + a_ * 0.42, y + b_ * 0.42, z0 + 1.86) for a_ in (-1, 1) for b_ in (-1, 1)] + [(x, y, z0 + 2.2)])
        else:
            G.hull(p["stone_d"], [(x + a_ * 0.3, y + b_ * 0.3, z0 + 1.5) for a_ in (-1, 1) for b_ in (-1, 1)] + [(x, y, z0 + 1.85)])
# su çizgisi ıslak bandı (abutman yüzleri)
for sx in (-1, 1):
    G.box(p["wet"], (sx * (HS + 0.0), 0, 0.2), (0.04, 2 * HW + 0.1, 0.6))
G.flush()
W.preview_box((0, 0, -0.6), (2 * HS, 40, 1.2), (0.33, 0.55, 0.62), "water")
for sx in (-1, 1):
    W.preview_box((sx * (HS + 10), 0, ZBANK / 2 - 0.5), (20, 40, ZBANK + 1.0), (0.45, 0.58, 0.32), "bank%d" % sx)
W.finish(root, NAME, views=((30, 14), (-60, 25), (5, 50)))
W.closeup(NAME, (0, 0, 4.5), (-6, -9, 2.5), "deck")
