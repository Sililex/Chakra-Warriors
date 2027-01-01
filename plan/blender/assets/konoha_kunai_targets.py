"""Ormanda kunai hedefleri seti (02_KONOHA §3 "antrenman alanları: ... ormanda kunai hedefleri").
Kaynak: anime antrenman sahneleri (ağaç gövdesine / kütüğe çakılı yuvarlak tahta hedefler, saplanmış kunai ve shuriken,
iple dala asılı sallanan hedef), refs/konoha/Third_Training_Ground.png (kütükler), onaylı konoha_* ahşap paleti.
Set (6 x 5 m alan): 1) direğe çakılı kütük kesiti yuvarlak hedef (kabuk kenar, kırmızı-beyaz halkalar), 2) iki direkli
kare tahta hedef (insan siluetli, çivili), 3) iki direk arası kirişe iple asılı yuvarlak hedef: sallanır
(konoha_kunai_targets_loop), 4) dört kesik kütük (yıllık halkalar, yarıkları). Saplanmış kunai (bıçak yarı gömülü, sapı
bez sargılı, halka) ve shuriken hedeflerin üstünde ve kütüklerde; yerde düşmüş iki kunai.
Orijin = alan ortası zemin; hedefler -Y'ye (atış yerine) bakar. Çarpışma: direkler, kütükler, tahtalar; kunai yok.
"""
import sys, os, math, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Vector, Matrix
import asset_kit as K
import big_kit as BK
import konoha_shop_parts as P
import _konoha_new_kit as KN
import _konoha_wall_kit as W

NAME = "konoha_kunai_targets"
ctx = KN.Ctx(NAME, "orange")
G, p, m = ctx.G, ctx.p, ctx.m
wp = W.pal()
bark = K.mat("M_bark_log", (0.40, 0.30, 0.22))
cut = K.mat("M_wood_cut_end", (0.80, 0.66, 0.46))
ring = K.mat("M_wood_cut_ring", (0.62, 0.48, 0.32))
t_red = K.mat("M_target_red_paint", (0.76, 0.18, 0.15))
t_wht = K.mat("M_target_white_paint", (0.93, 0.90, 0.82))
steel = K.mat("M_metal_kunai", (0.35, 0.36, 0.40), rough=0.35, metal=0.8)
wrap = K.mat("M_cloth_kunai_wrap", (0.82, 0.78, 0.66))
rnd = random.Random(23)


def frame(c, n):
    """Yüzey noktası c, dış normal n -> (x, y, n) eksenleri."""
    n = Vector(n).normalized()
    ref = Vector((0, 0, 1)) if abs(n.z) < 0.9 else Vector((1, 0, 0))
    x = ref.cross(n).normalized(); y = n.cross(x)
    return x, y, n


def kunai(g, c, n, tilt=(0.0, 0.0), roll=0.0):
    """Saplanmış kunai: bıçağın uç yarısı yüzeyin içinde, sap + halka dışarıda (n yönünde, hafif eğik)."""
    c = Vector(c)
    x, y, nn = frame(c, n)
    d = (nn + x * tilt[0] + y * tilt[1]).normalized()
    s = d.cross(Vector((0, 0, 1)) if abs(d.z) < 0.9 else Vector((1, 0, 0))).normalized()
    s = (Matrix.Rotation(roll, 3, d) @ s)
    t = d.cross(s)
    base = c - d * 0.06                    # uç gömülü
    # bıçak (baklava kesit): yüzeyden 0.09 dışarı
    pts = [base, base + d * 0.15 + s * 0.035, base + d * 0.15 - s * 0.035, base + d * 0.15 + t * 0.008, base + d * 0.15 - t * 0.008,
           base + d * 0.19 + s * 0.012, base + d * 0.19 - s * 0.012]
    g.hull(steel, pts)
    a = base + d * 0.19
    g.tube(wrap, [a, a + d * 0.11], 0.011, segs=5)
    for k in range(3):
        q = a + d * (0.02 + k * 0.035)
        g.tube(K.mat("M_cloth_kunai_wrap_dark", (0.55, 0.50, 0.42)), [q, q + d * 0.012], 0.013, segs=5, cap=False)
    rc = a + d * 0.14
    g.tube(steel, [rc + s * 0.028 * math.cos(2 * math.pi * i / 8) + t * 0.0 + d * 0.028 * math.sin(2 * math.pi * i / 8) for i in range(9)], 0.006, segs=4, cap=False)


def shuriken(g, c, n, rot=0.0):
    c = Vector(c)
    x, y, nn = frame(c, n)
    R = Matrix.Rotation(rot, 3, nn)
    x = R @ x; y = R @ y
    q = c + nn * 0.004
    for k in range(4):
        a = k * math.pi / 2
        u = x * math.cos(a) + y * math.sin(a); v = x * math.cos(a + math.pi / 2) + y * math.sin(a + math.pi / 2)
        g.hull(steel, [q + u * 0.06 - nn * 0.004, q + u * 0.06 + nn * 0.004, q + v * 0.02 - nn * 0.004, q + v * 0.02 + nn * 0.004,
                       q - v * 0.02 + nn * 0.004, q + u * 0.005 + nn * 0.004])
    g.cyl(K.mat("M_metal_dark", (0.24, 0.24, 0.26)), tuple(q), 0.012, 0.012, segs=8, axis='Y' if abs(nn.y) > 0.7 else 'Z')


def round_target(g, c, r=0.45, th=0.12, face=Vector((0, -1, 0))):
    """Kütük kesiti: kabuk kenar + kesik yüz + boya halkaları (Y eksenli disk)."""
    c = Vector(c)
    g.cyl(bark, tuple(c), r, th, segs=16, axis='Y', col=True)
    f = c + face * (th / 2)
    for k, (rr, mt) in enumerate(((r - 0.03, cut), (r * 0.74, t_wht), (r * 0.58, t_red), (r * 0.42, t_wht), (r * 0.26, t_red), (r * 0.1, t_wht))):
        g.cyl(mt, tuple(f + face * (0.004 * (k + 1))), rr, 0.006, segs=16, axis='Y')
    return f + face * 0.03


def stump(g, c, r, h, seed):
    c = Vector(c)
    rr = random.Random(seed)
    g.cyl(bark, (c.x, c.y, h / 2), r, h, segs=12, r2=r * 0.92, col=True)
    for k in range(5):
        a = k * 2 * math.pi / 5 + rr.uniform(0, 0.5)
        g.seg_box(bark, (c.x + math.cos(a) * r * 0.9, c.y + math.sin(a) * r * 0.9, 0.12), (c.x + math.cos(a) * (r + 0.35), c.y + math.sin(a) * (r + 0.35), -0.05), 0.14, 0.1)
    g.cyl(cut, (c.x, c.y, h + 0.005), r * 0.86, 0.02, segs=12)
    for f in (0.62, 0.36):
        g.cyl(ring, (c.x, c.y, h + 0.012), r * 0.86 * f, 0.012, segs=12, cap=False)
    g.box(ring, (c.x + r * 0.2, c.y, h + 0.016), (r * 0.9, 0.02, 0.01), rot=(0, 0, rr.uniform(0, 3)))
    return Vector((c.x, c.y, h))


# 1) direğe çakılı yuvarlak hedef
G.box(p["wood_dk"], (-2.2, 0.0, 0.9), (0.16, 0.16, 1.8), col=True)
f1 = round_target(G, (-2.2, -0.14, 1.45), r=0.48)
G.box(p["metal"], (-2.2, -0.2, 1.88), (0.04, 0.06, 0.04))
for (dx, dz, tl) in ((0.05, 0.03, (0.1, -0.15)), (-0.18, 0.12, (-0.2, 0.1)), (0.21, -0.2, (0.05, 0.25))):
    kunai(G, f1 + Vector((dx, 0, dz)), (0, -1, 0), tilt=tl, roll=rnd.uniform(0, 3))
shuriken(G, f1 + Vector((-0.28, 0, -0.22)), (0, -1, 0), rot=0.3)
# 2) iki direkli kare tahta (siluet)
for x in (-0.55, 0.55):
    G.box(p["wood_dk"], (x, 0.6, 0.95), (0.12, 0.12, 1.9), col=True)
G.box(p["wood_lt"], (0, 0.52, 1.2), (1.3, 0.06, 1.25), col=True)
for k in range(5):
    G.box(p["wood"], (-0.52 + k * 0.26, 0.488, 1.2), (0.02, 0.01, 1.2))
sil = K.mat("M_target_silhouette_paint", (0.25, 0.22, 0.22))
G.cyl(sil, (0, 0.485, 1.58), 0.13, 0.01, segs=12, axis='Y')
G.box(sil, (0, 0.485, 1.18), (0.42, 0.01, 0.55))
G.box(t_red, (0, 0.48, 1.25), (0.1, 0.01, 0.1))
for (dx, dz) in ((0.02, 0.24), (-0.1, -0.05), (0.15, 0.08), (0.03, 0.42)):
    kunai(G, (dx, 0.49, 1.2 + dz), (0, -1, 0), tilt=(rnd.uniform(-0.2, 0.2), rnd.uniform(-0.2, 0.2)), roll=rnd.uniform(0, 3))
for x in (-0.6, 0.6):
    for z in (0.65, 1.75):
        G.sphere(p["metal"], (x, 0.48, z), 0.02, segs=6, rings=3)
# 3) kirişe iple asılı sallanan hedef
for x in (1.6, 3.2):
    G.box(p["wood_dk"], (x, 0.2, 1.3), (0.14, 0.14, 2.6), col=True)
G.box(p["wood_dk"], (2.4, 0.2, 2.55), (1.9, 0.14, 0.14))
pv = BK.pivot(ctx.root, "hang_target", (2.4, 0.2, 2.48))
gp = BK.Geo(pv)
for dx in (-0.25, 0.25):
    gp.tube(wp["rope"], [(dx, 0, 0), (dx * 0.6, 0, -0.62)], 0.012, segs=4)
ft = round_target(gp, (0, 0, -1.05), r=0.42, th=0.1)
gp.box(p["metal"], (0, 0, -0.62), (0.3, 0.03, 0.03))
for (dx, dz) in ((0.06, 0.02), (-0.15, -0.12)):
    kunai(gp, ft + Vector((dx, 0, dz)), (0, -1, 0), tilt=(rnd.uniform(-0.2, 0.2), -0.1), roll=rnd.uniform(0, 3))
gp.flush()
P.swing(pv, ax=0.09, ay=0.04, phase=0.0)
# 4) kütükler
for k, (x, y, r, h) in enumerate(((-1.0, 1.6, 0.32, 0.55), (1.1, 1.9, 0.38, 0.75), (-2.7, 1.8, 0.28, 0.42), (2.9, 1.5, 0.3, 0.6))):
    top = stump(G, (x, y, 0), r, h, 70 + k)
    kunai(G, top + Vector((rnd.uniform(-0.1, 0.1), rnd.uniform(-0.1, 0.1), 0)), (0, 0, 1), tilt=(rnd.uniform(-0.3, 0.3), rnd.uniform(-0.3, 0.3)), roll=rnd.uniform(0, 3))
    if k % 2:
        kunai(G, Vector((x, y - r * 0.98, h * 0.55)), (0, -1, 0), tilt=(0.1, -0.2), roll=1.0)
    else:
        shuriken(G, Vector((x, y - r * 0.98, h * 0.6)), (0, -1, 0), rot=0.7)
# yerde düşmüş kunai
for (x, y, a) in ((-0.4, -0.8, 0.6), (1.5, -0.4, 2.1)):
    c = Vector((x, y, 0.02))
    d = Vector((math.cos(a), math.sin(a), 0))
    s = Vector((-d.y, d.x, 0))
    G.hull(steel, [c, c + d * 0.15 + s * 0.035, c + d * 0.15 - s * 0.035, c + d * 0.15 + Vector((0, 0, 0.012)), c + d * 0.19 + s * 0.012, c + d * 0.19 - s * 0.012])
    G.tube(wrap, [c + d * 0.19, c + d * 0.3], 0.011, segs=5)
    G.tube(steel, [c + d * 0.328 + s * 0.028 * math.cos(2 * math.pi * i / 8) + d * 0.028 * math.sin(2 * math.pi * i / 8) for i in range(9)], 0.006, segs=4, cap=False)
# ayakla sertleşmiş atış çizgisi + çimen tutamları
G.box(K.mat("M_soil_worn", (0.58, 0.47, 0.33)), (0, -2.2, 0.01), (5.0, 0.5, 0.02))
for k in range(8):
    W.grass_tufts(G, wp, (rnd.uniform(-3, 3.4), rnd.uniform(-1.5, 2.4), 0), 0.35, 4, 200 + k, h=0.3)
KN.finish(ctx, anim=True, closeups=[((-0.9, 0.3, 1.2), 3.2, 20, 8)])
