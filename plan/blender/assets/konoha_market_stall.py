"""Konoha pazar tezgâhları (02_KONOHA §5 "pazar tezgâhları"). a = manav, b = kuru gıda / baharat, c = kumaşçı.
Kaynak: refs/konoha_kat/shop_Dango_Shop.png + shop_Ichiraku_Ramen.png (önde saçak eteği / noren şeritleri, tezgâh),
refs/konoha_kat/_sheet.jpg (çarşı sokakları: açık önlü ahşap tezgâhlar, bez tenteler), kiri_fish_market / kumo_market_stall
(oyundaki tezgâh ölçüsü: 3 m x 2 m, tezgâh 0,85 m).
Yapı: 4 ahşap dikme (arka yüksek), tezgâh tablası + alt raf, arkada raf; eğik bez tente (çizgili, gergi çıtalı) ve
tente önünden sarkan bez etek şeritleri (rüzgârda salınır). a: sepetlerde meyve-sebze, kasalar, terazi.
b: çuvallar (pirinç / fasulye / baharat, ağızları kıvrık), kepçeli kutular, dikmelere asılı kuru biber dizileri (salınır).
c: tezgâhta top top kumaş, arkadaki sırıktan sarkan kumaş panoları (salınır), makara ipler.
Orijin = tezgâh önü ortası zemin, müşteri -Y. Kullanım: blender -b --python konoha_market_stall.py -- a|b|c
"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _konoha_new_kit as KN
import asset_kit as K
import konoha_shop_parts as P
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
V = argv[0] if argv else "a"
NAME = "konoha_market_stall_" + V
ctx = KN.Ctx(NAME, "orange")
G, p, m = ctx.G, ctx.p, ctx.m
rnd = random.Random({"a": 1, "b": 2, "c": 3}[V])
cols = {"a": ((0.80, 0.22, 0.18), (0.96, 0.93, 0.86)), "b": ((0.24, 0.36, 0.62), (0.96, 0.93, 0.86)), "c": ((0.30, 0.52, 0.34), (0.95, 0.90, 0.74))}[V]
c1 = K.mat("M_cloth_awning_%s1" % V, cols[0])
c2 = K.mat("M_cloth_awning_%s2" % V, cols[1])
W, D = 3.0, 1.9
HF, HB = 2.25, 2.7

# ---------------------------------------------------------------- çatkı + tezgâh
for x in (-W / 2, W / 2):
    for (y, h) in ((0.15, HF), (D, HB)):
        G.box(p["wood_dk"], (x, y, h / 2), (0.1, 0.1, h), col=True)
        G.box(p["stone"], (x, y, 0.05), (0.2, 0.2, 0.1))
    G.box(p["wood_dk"], (x, (0.15 + D) / 2, 1.9), (0.07, D - 0.15, 0.08))     # yan kayıt
G.box(p["wood"], (0, 0.15, HF - 0.05), (W + 0.1, 0.09, 0.1))
G.box(p["wood"], (0, D, HB - 0.05), (W + 0.1, 0.09, 0.1))
G.box(p["wood"], (0, 0.45, 0.85), (W - 0.1, 0.75, 0.06), col=True)        # tezgâh tablası
G.box(p["wood_dk"], (0, 0.45, 0.42), (W - 0.15, 0.7, 0.84), col=True)     # tezgâh gövdesi (önü kapalı)
for i in range(int(W / 0.2)):
    G.box(p["wood_lt"] if i % 2 else p["wood"], (-W / 2 + 0.12 + i * 0.2, 0.09, 0.42), (0.18, 0.02, 0.8))
G.box(p["wood"], (0, D - 0.25, 1.2), (W - 0.1, 0.4, 0.04))               # arka raf
G.box(p["wood"], (0, D - 0.25, 0.5), (W - 0.1, 0.4, 0.04))
# satıcı taburesi
G.cyl(p["wood"], (0.6, 1.3, 0.25), 0.18, 0.5, segs=8, col=True)

# ---------------------------------------------------------------- tente: eğik bez (çizgili), gergi çıtaları
y0, z0, y1, z1 = -0.45, HF - 0.05, D + 0.25, HB + 0.1
L = math.hypot(y1 - y0, z1 - z0)
ya = Vector((0, y1 - y0, z1 - z0)).normalized()
ns = 8
for i in range(ns):
    x = -W / 2 - 0.15 + (W + 0.3) * (i + 0.5) / ns
    c = Vector((x, (y0 + y1) / 2, (z0 + z1) / 2))
    G.obox(c1 if i % 2 == 0 else c2, c, Vector((1, 0, 0)), ya, ((W + 0.3) / ns + 0.002, L, 0.025), col=True)
for t in (0.0, 0.5, 1.0):
    q = Vector((0, y0, z0)).lerp(Vector((0, y1, z1)), t)
    G.seg_box(p["wood"], (-W / 2 - 0.2, q.y, q.z - 0.04), (W / 2 + 0.2, q.y, q.z - 0.04), 0.05, 0.05)
for x in (-W / 2, W / 2):
    G.seg_box(p["wood"], (x, y0, z0 - 0.04), (x, 0.15, HF - 0.05), 0.05, 0.05)
# etek şeritleri (tente ön kenarından sarkar, salınır)
KN.noren(ctx.root, "valance", -W / 2 - 0.12, W / 2 + 0.12, z0 - 0.05, 0.32, y0 - 0.03, 8, c1, c2, p["wood"])
# fiyat levhası
G.box(m["sign"], (-0.9, 0.02, 1.05), (0.5, 0.03, 0.3), rot=(0.2, 0, 0))
G.box(m["ink"], (-0.9, 0.0, 1.07), (0.3, 0.01, 0.05), rot=(0.2, 0, 0))

if V == "a":
    fr = [K.mat("M_fruit_apple_red", (0.80, 0.16, 0.14)), K.mat("M_fruit_orange", (0.95, 0.55, 0.12)),
          K.mat("M_veg_cabbage_green", (0.55, 0.75, 0.35)), K.mat("M_veg_radish_white", (0.95, 0.94, 0.88)),
          K.mat("M_fruit_persimmon", (0.92, 0.42, 0.10)), K.mat("M_veg_eggplant", (0.30, 0.18, 0.38))]
    wick = K.mat("M_wicker_basket", (0.66, 0.50, 0.30))
    # tezgâhta 5 sığ sepet, her birinde ürün kümesi
    for i, x in enumerate((-1.15, -0.58, 0.0, 0.58, 1.15)):
        G.cyl(wick, (x, 0.45, 0.95), 0.25, 0.14, segs=10, r2=0.28)
        mi = fr[i % len(fr)]
        r = 0.09 if i != 2 else 0.13
        for k in range(6 if i != 2 else 3):
            a = k * 2.4; e = 0.12 if k else 0.0
            G.sphere(mi, (x + math.cos(a) * e, 0.45 + math.sin(a) * e, 1.04 + r * (0.6 if k else 1.4)), r, segs=8, rings=5)
    for x in (-1.0, 0.2, 1.0):   # arka raflarda kasalar
        G.box(p["wood_lt"], (x, D - 0.25, 1.37), (0.6, 0.35, 0.3))
        for k in range(3):
            G.sphere(fr[(k + int(x * 3)) % 6], (x - 0.18 + k * 0.18, D - 0.25, 1.55), 0.08, segs=6, rings=4)
    # yerde kasalar (önde, istif)
    for (x, z) in ((W / 2 + 0.45, 0.15), (W / 2 + 0.45, 0.45)):
        G.box(p["wood_lt"], (x, 0.6, z), (0.6, 0.45, 0.3), col=True)
    for k in range(4):
        G.sphere(fr[3], (W / 2 + 0.25 + k * 0.13, 0.6, 0.66), 0.07, scale=(1, 1, 2.2), segs=6, rings=4)
    # terazi
    G.box(p["metal"], (0.9, 0.7, 0.92), (0.25, 0.2, 0.08))
    G.cyl(p["metal_lt"], (0.9, 0.7, 1.0), 0.13, 0.02, segs=10)
elif V == "b":
    sack = K.mat("M_cloth_sack_jute", (0.72, 0.60, 0.42))
    grains = [K.mat("M_food_rice", (0.95, 0.93, 0.86)), K.mat("M_food_beans_red", (0.55, 0.18, 0.15)),
              K.mat("M_spice_turmeric", (0.90, 0.68, 0.15)), K.mat("M_spice_chili", (0.75, 0.20, 0.10)),
              K.mat("M_food_soybean", (0.85, 0.75, 0.45))]
    # tezgâh önünde yerde çuvallar (ağzı kıvrık, içi görünür)
    for i, x in enumerate((-1.1, -0.45, 0.2)):
        sx, sy = x, -0.35
        G.lathe(sack, sx, sy, [(0.0, 0.0), (0.26, 0.0), (0.3, 0.25), (0.28, 0.5), (0.31, 0.56), (0.24, 0.58), (0.23, 0.5), (0.0, 0.5)], segs=12, col=True)
        G.cyl(grains[i], (sx, sy, 0.52), 0.235, 0.04, segs=12)
        G.sphere(grains[i], (sx, sy, 0.53), 0.22, scale=(1, 1, 0.3), segs=10, rings=4)
        G.seg_box(p["wood"], (sx, sy, 0.55), (sx + 0.12, sy - 0.05, 0.7), 0.03, 0.03)   # kepçe sapı
    # tezgâhta kutular (açık, içinde baharat)
    for i, x in enumerate((-1.1, -0.5, 0.1, 0.7)):
        G.box(p["wood_lt"], (x, 0.45, 0.97), (0.5, 0.45, 0.18))
        G.box(grains[(i + 2) % 5], (x, 0.45, 1.05), (0.44, 0.39, 0.04))
    # arka rafta kavanoz / çuvallar
    for x in (-1.1, -0.5, 0.1, 0.7, 1.2):
        G.cyl(K.mat("M_jar_ceramic", (0.55, 0.40, 0.30)), (x, D - 0.25, 1.36), 0.12, 0.28, segs=10, r2=0.09)
        G.lathe(sack, x, D - 0.25, [(0.0, 0.0), (0.15, 0.0), (0.18, 0.15), (0.12, 0.3), (0.0, 0.3)], segs=8, cz=0.52)
    # dikmelere asılı kuru biber dizileri (salınır)
    chili = grains[3]
    for i, (x, y) in enumerate(((-W / 2 + 0.12, 0.15), (W / 2 - 0.12, 0.15), (-0.5, 0.18), (0.5, 0.18))):
        top = (x, y, HF - 0.12)
        mb = P.MB()
        mb.tube((x, y, HF - 0.12), (x, y, HF - 1.0), 0.008, 0, segs=4)
        for k in range(10):
            z = HF - 0.2 - k * 0.08
            a = k * 2.1
            mb.ball((x + math.cos(a) * 0.04, y + math.sin(a) * 0.04, z), 0.035, (1, 1, 1.8), 1, segs=6, rings=3)
        o = P.pivot_obj(ctx.root, "chili%d" % i, mb, [K.mat("M_string_twine", (0.75, 0.68, 0.50)), chili], top)
        P.swing(o, ax=0.06, ay=0.05, phase=i * 1.3)
        G.box(p["metal"], (x, y, HF - 0.1), (0.03, 0.06, 0.04))
else:
    fab = [K.mat("M_cloth_bolt_indigo", (0.20, 0.26, 0.50)), K.mat("M_cloth_bolt_red", (0.75, 0.20, 0.18)),
           K.mat("M_cloth_bolt_green", (0.30, 0.55, 0.35)), K.mat("M_cloth_bolt_cream", (0.94, 0.89, 0.76)),
           K.mat("M_cloth_bolt_purple", (0.50, 0.32, 0.60)), K.mat("M_cloth_bolt_ochre", (0.85, 0.62, 0.25))]
    # tezgâhta yatık kumaş topları (iç karton boru ucu görünür)
    for i in range(7):
        x = -1.25 + i * 0.41
        G.cyl(fab[i % 6], (x, 0.45, 0.95), 0.1, 0.62, segs=10, axis='Y')
        G.cyl(p["paper"], (x, 0.12, 0.95), 0.03, 0.04, segs=6, axis='Y')
    for i in range(4):   # üstüne ikinci sıra
        x = -1.05 + i * 0.7
        G.cyl(fab[(i + 3) % 6], (x, 0.45, 1.13), 0.09, 0.6, segs=10, axis='Y')
    # arka rafta dik kumaş topları + makaralar
    for i in range(9):
        x = -1.3 + i * 0.32
        G.cyl(fab[(i * 2) % 6], (x, D - 0.25, 1.48), 0.1, 0.52, segs=10)
        G.cyl(fab[(i + 1) % 6], (x, D - 0.25, 0.75), 0.08, 0.45, segs=8)
    for i in range(5):
        G.cyl(fab[i], (-1.2 + i * 0.12, 0.7, 0.9), 0.035, 0.06, segs=8)
    # arkadaki sırıktan sarkan kumaş panoları (salınır)
    G.seg_box(p["wood"], (-W / 2, D - 0.05, HB - 0.3), (W / 2, D - 0.05, HB - 0.3), 0.05, 0.05)
    for i in range(5):
        x = -1.2 + i * 0.6
        top = (x, D - 0.12, HB - 0.33)
        mb = P.MB()
        mb.box((x, D - 0.12, HB - 0.33 - 0.55), (0.52, 0.015, 1.1), 0)
        mb.box((x, D - 0.135, HB - 0.33 - 0.25), (0.52, 0.01, 0.06), 1)
        mb.box((x, D - 0.135, HB - 0.33 - 0.85), (0.52, 0.01, 0.06), 1)
        mb.tube((x - 0.26, D - 0.12, HB - 0.3), (x + 0.26, D - 0.12, HB - 0.3), 0.02, 0, segs=5)
        o = P.pivot_obj(ctx.root, "fabric%d" % i, mb, [fab[i], fab[(i + 3) % 6]], top)
        P.swing(o, ax=0.07, ay=0.02, phase=i * 0.9)
    # makas + ölçü çubuğu
    G.box(p["wood_lt"], (1.0, 0.25, 0.9), (0.9, 0.03, 0.02))
    G.box(p["metal_lt"], (0.6, 0.55, 0.89), (0.18, 0.04, 0.01))

KN.finish(ctx, anim=True, closeups=[((0, 0.4, 1.3), 5.5, 25, 15)])
