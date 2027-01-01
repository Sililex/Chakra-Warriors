"""Iwa halat köprü (A-M5): iki kaya kulesinin düz tepeleri arasında 29 m açıklık. Her uçta kayaya oturan iki taş
dikme (ankraj) + arkalarında kayaya çakılı demir kazık; el halatları dikme başlarından, ayak halatları dikme diplerinden
sarkar (sehim 1,6 / 1,9 m), ayak halatlarının üstüne bağlı tahta basamaklar, aralarda dikey askı ipleri; halat kuyrukları
dikmeye dolanıp arkadaki kazığa iner. Kaynak: refs/iwa/Tsuchikage__guards.png (kayalar arası halat köprü),
Iwagakure_no_Sato.png (kuleler arası halat hatları), DUNYA_PLANI §6.1 (kayalar arası halat köprüler).
Hareket: köprü ortası ankraj çizgisi çevresinde yana salınır + hafif yaylanır (uçlar sabit), 4 sn kusursuz döngü.
Çarpışma: kuleler kendi şekli, yürüme yolu sehime uyan rampa parçaları + iki yanda korkuluk katısı (-colonly).
Orijin = köprü ortası altındaki zemin; köprü X boyunca."""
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

NAME = "iwa_rope_bridge_iwa"
root, G = I.setup(NAME)
p = I.pal()
ZT = 10.0
TX = 18.0
for i, sx in enumerate((-1, 1)):
    o, c, tz = I.spire(root, "ledge%d" % i, ZT, 10.0, 8.2, 91 + i, p, segs=32, layer=(1.6, 3.0), bottom=-3.0, top_flat=1.0,
                       cracks=8, expo=1.0, flat_frac=0.9)
    o.location = (sx * TX, 0.0, 0.0)
PX = 14.5            # dikme x
HW = 0.8             # yarı genişlik (dikme y)
G.flush()
geo_static = BK.Geo(root)
for sx in (-1, 1):
    for sy in (-1, 1):
        x, y = sx * PX, sy * HW
        geo_static.box(p["carve_dk"], (x, y, ZT + 0.15), (0.7, 0.7, 0.3), col=True)          # taban taşı
        geo_static.box(p["carve"], (x, y, ZT + 0.85), (0.42, 0.42, 1.4), col=True)           # dikme
        geo_static.cyl(p["carve_dk"], (x, y, ZT + 1.62), 0.26, 0.16, segs=10)
        # halat sargısı + kuyruk -> kazık
        for zz in (ZT + 1.2, ZT + 0.35):
            geo_static.cyl(p["rope"], (x, y, zz), 0.25, 0.12, segs=10)
        st = Vector((x + sx * 2.2, y * 1.6, ZT))
        geo_static.cyl(p["iron"], tuple(st + Vector((0, 0, 0.25))), 0.06, 0.5, segs=6)
        geo_static.tube(p["rope"], [Vector((x + sx * 0.2, y, ZT + 1.2)), st + Vector((0, 0, 0.45))], 0.035, segs=6)
        geo_static.tube(p["rope"], [Vector((x + sx * 0.2, y, ZT + 0.35)), st + Vector((0, 0, 0.35))], 0.035, segs=6)
geo_static.flush()

# köprü (salınan kısım)
SAG_F, SAG_H = 1.9, 1.6
N = 72
def foot(t, sy):
    return Vector((-PX + 2 * PX * t, sy * HW, ZT + 0.35 - SAG_F * 4 * t * (1 - t)))
def hand(t, sy):
    return Vector((-PX + 2 * PX * t, sy * (HW + 0.08), ZT + 1.2 - SAG_H * 4 * t * (1 - t)))
gb = BK.Geo(root)
for sy in (-1, 1):
    gb.tube(p["rope"], [foot(i / N, sy) for i in range(N + 1)], 0.045, segs=6)
    gb.tube(p["rope"], [hand(i / N, sy) for i in range(N + 1)], 0.04, segs=6)
# tahtalar (0,42 m adım), ayak halatı üstünde
NP = int(2 * (PX - 0.6) / 0.42)
for k in range(NP):
    t = (0.6 + 0.21 + k * 0.42) / (2 * PX)
    a = foot(t, 0) ; d = (foot(t + 0.003, 0) - foot(t - 0.003, 0)).normalized()
    c = a + Vector((0, 0, 0.07))
    gb.obox(p["plank"] if k % 3 else p["wood"], tuple(c), d, Vector((0, 1, 0)), (0.32, 2 * HW + 0.25, 0.05))
# askı ipleri
for k in range(1, 24):
    t = k / 24
    for sy in (-1, 1):
        gb.tube(p["rope"], [hand(t, sy), foot(t, sy) + Vector((0, sy * 0.04, 0.05))], 0.015, segs=4, cap=False)
bridge = gb.flush()
# yürüme rampaları + korkuluk katısı (statik)
NS = 12
for k in range(NS):
    a = foot(k / NS, 0) + Vector((0, 0, 0.1)); b = foot((k + 1) / NS, 0) + Vector((0, 0, 0.1))
    I.ramp(root, "walk%d" % k, a, b, 2 * HW)
for sy in (-1, 1):
    PH.rail_col(root, "side%d" % (sy > 0), [tuple(foot(k / NS, sy) + Vector((0, 0, 0.1))) for k in range(NS + 1)], h=1.0)

an = KK.Anim(root, NAME)
an.bone("anchor", (-PX, 0, ZT + 1.2), (-PX, 0.3, ZT + 1.2))
an.bone("sway", (-PX, 0, ZT + 1.2), (PX, 0, ZT + 1.2), roll=(0, 0, 1))
def wfn(co):
    s = min(max((co.x + PX) / (2 * PX), 0.0), 1.0)
    w = math.sin(math.pi * s) ** 1.2
    return {"sway": w, "anchor": 1.0 - w}
for o in bridge:
    an.weights(o, wfn)
def pose(f, ph, out):
    out["sway"] = {'rot': (0.0, math.radians(4.5) * math.sin(ph), 0.0), 'loc': (0.0, 0.0, -0.10 * (0.5 - 0.5 * math.cos(2 * ph)))}
an.pose(pose)
an.build()
I.finish(root, NAME, an, view=(25, 16), zoom=0.85)
import _suna_kit as S
S.extra_shot(NAME, "anchor", (PX + 6.0, -6.0, ZT + 4.5), (PX - 1.0, 0.0, ZT + 0.8), lens=28)
