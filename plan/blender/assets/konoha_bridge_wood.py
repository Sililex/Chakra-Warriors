"""Konoha ahşap köprüsü (10 m açıklık): hafif kemerli, kırmızı korkuluklu ahşap yaya köprüsü.
Kaynak: anime Konoha'daki Takım 7'nin buluştuğu köprü (kırmızı boyalı korkuluk, uçlarda soğan başlıklı babalar, tahta
döşeme, kazık ayaklar), plan 02_KONOHA §2 K0 (ahşap köprü), Japon taiko-bashi / ahşap yaya köprüsü yapısı.
Yapı: dere 10 m (kıyı taş ayakları x = ±5), su z=0, kıyılar z=1,5; yol tepe 2,2 m, 3 m genişlik. İki ara ayak sırası
(x = ±1,7) + kıyı ayakları: her sırada 3 yuvarlak kazık, başlık kirişi, çapraz bağ; üstünde 5 boyuna kiriş, enine tahtalar
(0,28 m, aralıklı). Kırmızı korkuluk: 1,5 m'de bir dikme, kalın üst kayıt (kasagi) + orta kayıt + alt kayıt; dört uçta
bronz soğan başlıklı (giboshi) kalın babalar. Kıyıda taş ayak + iki basamaklık giriş. Yürüme: tahtaların altında kesintisiz
eğik çarpışma şeridi (-colonly), korkuluk ve kazıklar katı.
Orijin = açıklık ortası, su seviyesi (z=0); köprü X boyunca (-6,4..6,4), dere Y boyunca akar.
"""
import sys, os, math, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mathutils import Vector
import asset_kit as K
import _konoha_wall_kit as W

NAME = "konoha_bridge_wood"
root, G = W.setup(NAME)
p = W.pal()
m_bronze = K.mat("M_bronze_giboshi", (0.72, 0.56, 0.28), rough=0.4, metal=0.6)
rnd = random.Random(131)
XE, ZB, ZC, HW = 6.4, 1.5, 2.2, 1.5
ZBED = -0.8


def zd(x):
    return ZB + (ZC - ZB) * math.cos(math.pi * x / (2 * XE)) ** 1.0 if abs(x) < XE else ZB


# kıyı taş ayakları
for sx in (-1, 1):
    G.box(p["stone_w"], (sx * 5.75, 0, (ZB - 0.25 + ZBED) / 2), (1.5, 2 * HW + 1.0, ZB - 0.25 - ZBED), col=True)
    G.box(p["stone_d"], (sx * 5.75, 0, ZB - 0.2), (1.6, 2 * HW + 1.1, 0.12))
    G.box(p["wet"], (sx * 5.0, 0, 0.1), (0.04, 2 * HW + 1.0, 0.5))
# ayak sıraları (kazık + başlık + çapraz)
for bx in (-1.7, 1.7):
    ztop = zd(bx) - 0.42
    for yy in (-1.15, 0.0, 1.15):
        G.cyl(p["beam"], (bx, yy, (ztop + ZBED) / 2), 0.13, ztop - ZBED, segs=10, col=True)
    G.box(p["beam"], (bx, 0, ztop + 0.08), (0.28, 2 * HW + 0.4, 0.22), col=True)
    for (ya, yb) in ((-1.15, 0.0), (0.0, 1.15)):
        G.seg_box(p["wood"], (bx + 0.15, ya, 0.3), (bx + 0.15, yb, ztop - 0.15), 0.12, 0.06, up=(1, 0, 0))
        G.seg_box(p["wood"], (bx - 0.15, yb, 0.3), (bx - 0.15, ya, ztop - 0.15), 0.12, 0.06, up=(1, 0, 0))
    G.box(p["wet"], (bx, 0, 0.0), (0.3, 2 * HW + 0.1, 0.3))
# boyuna kirişler (eğri boyunca parça parça)
xs = [-XE + i * 0.4 for i in range(int(2 * XE / 0.4) + 1)]
for yy in (-1.2, -0.6, 0.0, 0.6, 1.2):
    for a, b in zip(xs[:-1], xs[1:]):
        G.seg_box(p["beam"], (a, yy, zd(a) - 0.22), (b, yy, zd(b) - 0.22), 0.14, 0.24)
# enine tahtalar
x = -XE + 0.15
k = 0
while x < XE - 0.1:
    a = x - 0.13; b = x + 0.13
    m = p["plank"] if k % 3 else p["wood"]
    G.seg_box(m, (a, 0, zd(a) - 0.03), (b, 0, zd(b) - 0.03), 2 * HW - 0.05 + rnd.uniform(-0.04, 0.04), 0.06)
    x += 0.3; k += 1
# yürüme çarpışması (kesintisiz)
for i, (a, b) in enumerate(zip(xs[:-1], xs[1:])):
    W.ramp(root, "deck%d" % i, (a, 0, zd(a)), (b, 0, zd(b)), 2 * HW, thick=0.25)
# kıyı giriş basamakları
for sx in (-1, 1):
    for i in range(2):
        xx = sx * (XE + 0.17 + i * 0.34)
        G.box(p["stone_w"], (xx, 0, (ZB - 0.16 * (i + 1) + ZB - 0.6) / 2 + 0.08), (0.34, 2 * HW, 0.16 * (2 - i) + 0.3), col=True)
# kırmızı korkuluk
YR = HW - 0.06
for sy in (-1, 1):
    y = sy * YR
    px = [-XE + 0.25 + i * (2 * XE - 0.5) / 8 for i in range(9)]
    for i, x in enumerate(px):
        end = i in (0, 8)
        s = 0.2 if end else 0.12
        h = 1.25 if end else 1.0
        G.box(p["rail_red"], (x, y, zd(x) + h / 2 - 0.05), (s, s, h + 0.1), col=end)
        if end:
            z0 = zd(x) + h
            G.lathe(m_bronze, x, y, [(0, 0), (0.13, 0), (0.13, 0.06), (0.16, 0.14), (0.15, 0.24), (0.09, 0.33), (0.03, 0.42), (0.015, 0.5), (0, 0.52)],
                    segs=14, cz=z0)
            G.cyl(m_bronze, (x, y, z0 - 0.06), 0.12, 0.08, segs=14)
    for a, b in zip(px[:-1], px[1:]):
        for zz, w, h in ((0.98, 0.16, 0.09), (0.55, 0.08, 0.07), (0.12, 0.08, 0.07)):
            ea = 0.06 if a == px[0] else 0.0
            G.seg_box(p["rail_red"], (a + ea, y, zd(a) + zz), (b, y, zd(b) + zz), w, h)
        W.rail_col(root, "rc%d_%d" % (sy, int((a + 10) * 10)), (a, y, zd(a)), (b, y, zd(b)), h=1.05)
G.flush()
W.preview_box((0, 0, -0.6), (10, 30, 1.2), (0.33, 0.55, 0.62), "water")
for sx in (-1, 1):
    W.preview_box((sx * 15, 0, ZB / 2 - 0.5), (20, 30, ZB + 1.0), (0.45, 0.58, 0.32), "bank%d" % sx)
W.finish(root, NAME, views=((30, 14), (-60, 25), (5, 50)))
W.closeup(NAME, (0, 0, 1.8), (-4, -6, 1.2), "close")
