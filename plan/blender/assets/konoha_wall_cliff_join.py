"""Konoha köy suru — kayalığa bağlanış: sur kuzeyde Hokage kayalığına dayanır, kayalık suru tamamlar (plan 02 §1).
Sur (20 m, kesit konoha_wall_straight ile aynı) +X ucunda 1 m kayanın içine gömülür. Kaya: 28 m genişlik, 32 m yükseklik,
okra granit (konoha_cliff_module ile aynı malzeme ve yapı: dikey sütunlar, raflar, çatlaklar, çam / çalı). Surun dayandığı
bant düzlenmiş (yontulmuş) kaya; yürüme yolu kotunda kayaya 3 m oyulmuş nöbet nişi (yolun taş döşemesi nişin içine
devam eder, dipte taş fener + küçük sunak taşı). Kaya ve sur kendi şekilleriyle çarpışmalı.
Orijin = sur ekseninin kaya yüzüne değdiği nokta, zemin. Sur -X yönünde uzanır (x -20..1), DIŞ = -Y, kaya yüzü -X'e bakar.
"""
import sys, os, math, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import big_kit as BK
import _konoha_wall_kit as W

NAME = "konoha_wall_cliff_join"
root, G = W.setup(NAME)
p = W.pal()
rnd = random.Random(101)
D = W.DECK
for i in range(5):
    x0 = -20 + 4 * i; x1 = x0 + 4 + (1.0 if i == 4 else 0.0)
    W.wall_bay(G, root, p, x0, x1, 0.0, 0.0, D, rnd=rnd, name="b%d" % i, loop_at=[u for u in (x0 + 1.0, x0 + 3.0) if u < -0.5],
               inner_rail=False)
W.wood_rail(G, root, "ir", (-20, W.WALK_Y1 - 0.08, D), (0.0, W.WALK_Y1 - 0.08, D), 1.0, p["beam"], p["wood"], step=2.0)
G.flush()
# ---------------------------------------------------------------- kaya (yerel: yüz -Y, sonra -90° döndürülür -> yüz -X)
grp = BK.pivot(root, "rock_grp", (0, 0, 0))
grp.rotation_euler = (0, 0, -math.pi / 2)
GR = BK.Geo(grp)
NX0, NX1 = -2.5, 1.2          # yerel x = -dünya y
C = W.Cliff(28.0, 32.0, 14.0, 13, zb=-2.0, batter=0.05, n_cracks=4, flat=(-4.5, 3.5, 0.0),
            notches=[(NX0, NX1, D, D + 2.8, 3.0)],
            ledges=[(6.0, 1.6, -13, -6), (19.0, 1.8, 5, 13), (24.0, 1.4, -13, -4)], top_round=2.5)
C.build(grp, p, NAME + "_rock")
# niş: döşeme + fener + sunak taşı
GR.box(p["pave"], ((NX0 + NX1) / 2, 1.45, D + 0.02), (NX1 - NX0 - 0.1, 3.0, 0.08), col=True)
GR.box(p["stone_d"], ((NX0 + NX1) / 2 - 0.6, 2.6, D + 0.35), (0.7, 0.5, 0.7), col=True)
GR.box(p["stone"], ((NX0 + NX1) / 2 - 0.6, 2.6, D + 0.78), (0.8, 0.6, 0.16))
GR.box(p["paper"], ((NX0 + NX1) / 2 - 0.6, 2.45, D + 1.05), (0.3, 0.04, 0.4))
fx, fy = (NX0 + NX1) / 2 + 0.8, 2.5
GR.box(p["stone_d"], (fx, fy, D + 0.1), (0.5, 0.5, 0.2), col=True)
GR.cyl(p["stone"], (fx, fy, D + 0.55), 0.1, 0.7, segs=8)
GR.box(p["warm"], (fx, fy, D + 1.08), (0.28, 0.28, 0.3))
GR.hull(p["stone_d"], [(fx + a * 0.36, fy + b * 0.36, D + 1.25) for a in (-1, 1) for b in (-1, 1)] + [(fx, fy, D + 1.5)])
for k, (x, y, z, dep) in enumerate(C.ledge_spots()):
    if k % 2 == 0:
        W.pine(GR, p, (x, y, z), rnd.uniform(3.0, 5.0), 10100 + k)
    else:
        W.shrub(GR, p, (x, y, z), rnd.uniform(0.6, 1.1), 10100 + k)
for k in range(7):
    x = rnd.uniform(-12, 12); y = rnd.uniform(3, 12)
    (W.round_tree if k < 3 else W.shrub)(GR, p, (x, y, 32.0 - 0.05), rnd.uniform(5, 8) if k < 3 else rnd.uniform(0.8, 1.4), 10200 + k)
for k in range(6):
    x = rnd.uniform(-13, 13)
    if abs(x) < 3:
        continue
    s = rnd.uniform(0.6, 1.8)
    W.boulder(GR, p["rock_b"], (x, C.yf(x, 0.5) - s * 0.8, s * 0.3), s, 10300 + k)
GR.flush()
bpy.context.view_layer.update()
W.finish(root, NAME, views=((-50, 18), (-140, 22), (-20, 50)))
W.closeup(NAME, (1.0, 0.5, D + 1.0), (-9, 6, 3.5), "niche")
