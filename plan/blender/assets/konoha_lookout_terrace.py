"""Hokage kayalığı tepesi seyir terası (K4, 20 x 10,5 m): kenardan 1,5 m boşluğa taşan taş döşeli teras.
Kaynak: plan 02_KONOHA §2 K4 (gözetleme, seyir terası), refs/konoha_kat/Danzo_and_Hiruzen_as_children.png (köye bakan
kayalık seyir noktası), konoha_lookout.py çizgisi (taş babalı kızıl ahşap korkuluk, taş sedirler).
Yapı: kesme taş kaideli teras (0,45 m), ön kenarı kayalık dudağından 1,5 m dışarı taşar ve kaya yüzüne inen taş
konsollarla taşınır; önde ve yanlarda taş babalı kırmızı ahşap korkuluk (1,1 m); manzaraya dönük üç taş sedir; sağda dört
dikmeli yeşil kiremit kırma çatılı köşk (azumaya: içinde sedir + alçak masa, asılı fener sallanır); arkada kayalık
tepesinden üç basamakla çıkış, iki taş fener; solda taş saksıda çam. Döşeme, kaide, korkuluk, köşk katı.
Orijin = kayalık tepe dudağı (ön kenar) ortası, z=0 = kaya tepesi; manzara -Y (köy) yönünde.
"""
import sys, os, math, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mathutils import Vector
import big_kit as BK
import _konoha_wall_kit as W

NAME = "konoha_lookout_terrace"
root, G = W.setup(NAME)
p = W.pal()
rnd = random.Random(81)
X0, X1, Y0, Y1 = -10.0, 10.0, -1.5, 9.0
ZT = 0.45
# kaide + döşeme
G.box(p["stone_w"], (0, (0 + Y1) / 2, (ZT - 0.08 - 1.0) / 2), (X1 - X0, Y1, ZT - 0.08 + 1.0), col=True)
G.box(p["stone_w"], (0, Y0 / 2, ZT - 0.08 - 0.35), (X1 - X0, -Y0, 0.7), col=True)          # taşan levha
W.ashlar(G, [p["stone_w"], p["stone_w2"]], 'X', Y1, 1, X0, X1, lambda u: -0.4, lambda u: ZT - 0.1, rnd, row=0.42)
for sx in (-1, 1):
    W.ashlar(G, [p["stone_w"], p["stone_w2"]], 'Y', sx * X1, sx, 0.0, Y1, lambda u: -0.4, lambda u: ZT - 0.1, rnd, row=0.42)
G.box(p["stone_d"], (0, Y0 - 0.02, ZT - 0.43), (X1 - X0 + 0.1, 0.16, 0.18))
nx, ny = 10, 5
for i in range(nx):
    for j in range(ny + 1):
        ya = Y0 + j * (Y1 - Y0) / (ny + 1); yb = ya + (Y1 - Y0) / (ny + 1)
        off = 1.0 if j % 2 else 0.0
        xa = X0 + i * 2.0 + off; xb = min(X1, xa + 2.0)
        if j % 2 and i == 0:
            G.box(p["pave"], ((X0 + xa) / 2, (ya + yb) / 2, ZT - 0.04), (xa - X0 - 0.04, yb - ya - 0.04, 0.08), col=True)
        G.box(p["pave"], ((xa + xb) / 2, (ya + yb) / 2, ZT - 0.04), (xb - xa - 0.04, yb - ya - 0.04, 0.08), col=True)
# taş konsollar (taşan kenarı kaya yüzüne taşır)
for x in (-8.5, -4.5, -0.5, 3.5, 7.5):
    G.yprism(p["stone_d"], [(x - 0.35, ZT - 0.75), (x + 0.35, ZT - 0.75), (x + 0.35, -1.8), (x - 0.35, -1.8)], -0.2, 0.3)
    G.xprism(p["stone_w"], [(Y0 + 0.1, ZT - 0.75), (0.2, ZT - 0.75), (0.2, -2.6)], x - 0.3, x + 0.3, col=True)


# korkuluk: taş baba + kırmızı ahşap kayıtlar
def rail_run(name, a, b, step=2.0):
    a = Vector(a); b = Vector(b)
    L = (b - a).length; n = max(1, int(round(L / step)))
    for i in range(n + 1):
        q = a + (b - a) * (i / n)
        G.box(p["stone"], (q.x, q.y, ZT + 0.6), (0.3, 0.3, 1.2), col=True)
        G.hull(p["stone_d"], [(q.x + dx, q.y + dy, ZT + 1.2) for dx in (-0.2, 0.2) for dy in (-0.2, 0.2)] + [(q.x, q.y, ZT + 1.45)])
    for zz, w in ((1.05, 0.14), (0.6, 0.08)):
        G.seg_box(p["rail_red"], a + Vector((0, 0, ZT + zz)), b + Vector((0, 0, ZT + zz)), w, 0.1)
    G.seg_box(p["rail_red"], a + Vector((0, 0, ZT + 0.12)), b + Vector((0, 0, ZT + 0.12)), 0.08, 0.08)
    W.rail_col(root, name, a + Vector((0, 0, ZT)), b + Vector((0, 0, ZT)), h=1.15)


rail_run("rf", (X0 + 0.2, Y0 + 0.2, 0), (X1 - 0.2, Y0 + 0.2, 0))
rail_run("rl", (X0 + 0.2, Y0 + 0.2, 0), (X0 + 0.2, 4.0, 0))
rail_run("rr", (X1 - 0.2, Y0 + 0.2, 0), (X1 - 0.2, 2.6, 0))
# taş sedirler (manzaraya dönük)
for x in (-7.0, -2.8, 1.4):
    G.box(p["stone"], (x, 1.0, ZT + 0.42), (2.4, 0.6, 0.12), col=True)
    for dx in (-0.85, 0.85):
        G.box(p["stone_d"], (x + dx, 1.0, ZT + 0.18), (0.3, 0.5, 0.36), col=True)
# köşk (azumaya)
KX0, KX1, KY0, KY1 = 3.2, 8.8, 3.2, 8.4
for (x, y) in ((KX0, KY0), (KX1, KY0), (KX0, KY1), (KX1, KY1)):
    G.box(p["stone_d"], (x, y, ZT + 0.1), (0.5, 0.5, 0.2), col=True)
    G.box(p["beam"], (x, y, ZT + 1.55), (0.24, 0.24, 2.9), col=True)
for (a, b) in (((KX0, KY0), (KX1, KY0)), ((KX0, KY1), (KX1, KY1)), ((KX0, KY0), (KX0, KY1)), ((KX1, KY0), (KX1, KY1))):
    G.seg_box(p["beam"], (a[0], a[1], ZT + 2.85), (b[0], b[1], ZT + 2.85), 0.22, 0.26)
    G.seg_box(p["wood"], (a[0], a[1], ZT + 2.45), (b[0], b[1], ZT + 2.45), 0.12, 0.08)
G.roof(p["roof_g"], p["rib_g"], (KX0 + KX1) / 2, (KY0 + KY1) / 2, ZT + 3.0, KX1 - KX0, KY1 - KY0, 1.6, ov=0.9, kind='hip', ridge_m=p["rib_g"])
G.box(p["wood"], ((KX0 + KX1) / 2, KY1 - 0.4, ZT + 0.45), (KX1 - KX0 - 0.4, 0.5, 0.08), col=True)          # sedir
G.box(p["wood"], (KX1 - 0.4, (KY0 + KY1) / 2 + 0.3, ZT + 0.45), (0.5, KY1 - KY0 - 1.2, 0.08), col=True)
for (x, y) in ((KX0 + 0.6, KY1 - 0.4), (KX1 - 0.6, KY1 - 0.4), (KX1 - 0.4, KY0 + 1.2), (KX1 - 0.4, (KY0 + KY1) / 2)):
    G.box(p["beam"], (x, y, ZT + 0.2), (0.12, 0.12, 0.4))
G.box(p["wood"], ((KX0 + KX1) / 2 - 0.3, (KY0 + KY1) / 2 + 0.4, ZT + 0.32), (1.4, 0.9, 0.08), col=True)    # alçak masa
for dx in (-0.55, 0.55):
    for dy in (-0.32, 0.32):
        G.box(p["beam"], ((KX0 + KX1) / 2 - 0.3 + dx, (KY0 + KY1) / 2 + 0.4 + dy, ZT + 0.14), (0.08, 0.08, 0.28))
G.cyl(p["paper"], ((KX0 + KX1) / 2 - 0.2, (KY0 + KY1) / 2 + 0.4, ZT + 0.42), 0.06, 0.12, segs=10)
G.flush()
# asılı fener (sallanır)
lp = BK.pivot(root, "lantern_piv", ((KX0 + KX1) / 2, KY0 + 0.1, ZT + 2.72))
GL = BK.Geo(lp)
GL.cyl(p["beam"], (0, 0, -0.18), 0.012, 0.36, segs=6)
GL.cyl(p["warm"], (0, 0, -0.62), 0.2, 0.5, segs=12, r2=0.17)
GL.cyl(p["beam"], (0, 0, -0.36), 0.15, 0.05, segs=12)
GL.cyl(p["beam"], (0, 0, -0.88), 0.15, 0.05, segs=12)
GL.flush()
BK.loop_anim(NAME, [(lp, 'X', 5.0, 1, 0.0), (lp, 'Y', 3.0, 2, 0.25)], seconds=3.0)
# arka basamaklar (kaya tepesinden)
for i in range(3):
    G.box(p["stone_w"], (-5.5, Y1 + 0.95 - i * 0.34 + 0.0, (i + 1) * 0.15 / 2 - 0.05), (3.0, 0.34, (i + 1) * 0.15 + 0.1), col=True)
W.ramp(root, "back_ramp", (-5.5, Y1 + 1.12, 0.05), (-5.5, Y1, ZT), 3.0)
# taş fenerler
for fx, fy in ((-8.8, 8.1), (-2.2, 8.1)):
    G.box(p["stone_d"], (fx, fy, ZT + 0.12), (0.7, 0.7, 0.24), col=True)
    G.cyl(p["stone"], (fx, fy, ZT + 0.75), 0.13, 1.0, segs=8, col=True)
    G.box(p["stone"], (fx, fy, ZT + 1.33), (0.56, 0.56, 0.16))
    G.box(p["warm"], (fx, fy, ZT + 1.6), (0.34, 0.34, 0.36))
    for dx in (-1, 1):
        for dy in (-1, 1):
            G.box(p["stone"], (fx + dx * 0.2, fy + dy * 0.2, ZT + 1.6), (0.08, 0.08, 0.38))
    G.hull(p["stone_d"], [(fx + a * 0.5, fy + b * 0.5, ZT + 1.8) for a in (-1, 1) for b in (-1, 1)] + [(fx, fy, ZT + 2.15)])
# taş saksıda çam
G.box(p["stone_d"], (-8.6, 5.4, ZT + 0.3), (1.6, 1.6, 0.6), col=True)
G.box(p["soil"], (-8.6, 5.4, ZT + 0.58), (1.4, 1.4, 0.06))
W.pine(G, p, (-8.6, 5.4, ZT + 0.6), 3.6, 8100, lean=(0.15, -0.3))
G.flush()
W.preview_cliff((0, -6.1, -70))
W.finish(root, NAME, views=((25, 22), (-150, 25), (10, 60)))
BK.export_loop(root, NAME)
W.closeup(NAME, (2, 3, 1.5), (-6, -16, 5), "close")
