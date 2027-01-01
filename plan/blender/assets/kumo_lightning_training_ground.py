"""Kumo şimşek antrenman sahası (K3, Raikage iğnesinin yanındaki iğne tepesi): r 16 m taş döşeme arena + taş bordür +
ince metal korkuluk (girişte açıklık). Çevrede 6 topraklama direği: bakır çubuk (sivri uç + taç), seramik yalıtkan
yığını, örgü bakır kablo direğin dibinden döşemeye gömülü topraklama plakasına iner. Döşemede yanık izleri (koyu çekirdek
+ kahve kenar halkası, gerçek ince kabuk) ve çatlak çizgileri; ortada yanık hedef taşı, kenarda tepesi kömürleşmiş ahşap
antrenman kütükleri. Ahşap çerçevede asılı tunç çan + dilinden sarkan çekme ipi (birlikte salınır); girişte flama (salınır).
Kaynak: DUNYA_PLANI §5 K3 "şimşek antrenman sahası"; Kumo raiton antrenmanı kanonu (Raiton chakra / Kumo ninjaları);
yapı dili refs/kumo/Kumogakure.png (ince korkuluklu yuvarlak iğne tepeleri). Orijin = arena merkezi, döşeme üstü z=0.
"""
import sys, os, math, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh
import asset_kit as K
import big_kit as BK
import _prop_anim as A
import _pass_helpers as PH
import _kiri_kit as KK
import _kumo_kit as U
from mathutils import Vector, noise

NAME = "kumo_lightning_training_ground"
K.reset()
root = K.root(NAME)
p = U.pal()
an = KK.Anim(root, NAME)
G = BK.Geo(root)
rnd = random.Random(7)
RA = 16.0
copper = K.mat("M_copper", (0.78, 0.45, 0.25), rough=0.35, metal=0.8)
bronze = K.mat("M_bronze_bell", (0.52, 0.40, 0.22), rough=0.4, metal=0.7)
# tepe kayası + döşeme
U.crag(root, "cap_rock", U.blob_outline(0, 0, RA + 0.6, RA + 0.6, 30, seed=9, amp=0.08), -0.35, -12.0, 9, p, taper=1.2, levels=7, jag=0.8)
G.lathe(p["pave"], 0, 0, [(0, -0.4), (RA, -0.4), (RA, 0.0), (0, 0.0)], segs=64, col=True)
G.lathe(p["stone_dk"], 0, 0, [(RA - 0.1, -0.4), (RA + 0.5, -0.4), (RA + 0.5, 0.25), (RA - 0.1, 0.25)], segs=64, col=True)
ENT = -math.pi / 2
U.rail_arc(G, p["iron"], 0, 0, RA + 0.25, 0.25, ENT + 0.12, ENT + 2 * math.pi - 0.12, h=1.1)
U.col_arc(root, "railc", 0, 0, RA + 0.25, 0.25, ENT + 0.12, ENT + 2 * math.pi - 0.12)

# yanık izleri: düzensiz ince kabuk (çekirdek + kenar halkası)
def scorch(cx, cy, rad, seed):
    n = 22
    for mi, (sc, dz) in enumerate(((1.0, 0.008), (0.62, 0.016))):
        bm = G._bm(p["scorch_edge"] if mi == 0 else p["scorch"], False)
        ring = []
        for k in range(n):
            a = 2 * math.pi * k / n
            f = 1.0 + 0.35 * noise.noise(Vector((math.cos(a) * 1.7, math.sin(a) * 1.7, seed * 1.3 + mi)))
            # dışa uzanan yanık dilleri
            f += 0.5 * max(0.0, math.sin(a * 5 + seed)) ** 6
            ring.append(bm.verts.new((cx + rad * sc * f * math.cos(a), cy + rad * sc * f * math.sin(a), dz)))
        c = bm.verts.new((cx, cy, dz))
        for k in range(n):
            bm.faces.new([ring[k], ring[(k + 1) % n], c])
for i, (x, y, r) in enumerate(((3.0, 2.0, 2.2), (-5.5, 4.0, 1.6), (6.5, -5.0, 1.8), (-3.0, -6.5, 1.3), (0.0, 0.0, 1.2), (-9.0, -1.0, 1.5), (9.5, 5.5, 1.1))):
    scorch(x, y, r, i * 3 + 1)
# çatlaklar (yanık merkezlerinden dışa ince koyu kanallar)
for i in range(10):
    a = rnd.uniform(0, 2 * math.pi); x0 = rnd.uniform(-6, 6); y0 = rnd.uniform(-6, 6)
    pts = [Vector((x0, y0, 0.012))]
    for k in range(5):
        a += rnd.uniform(-0.6, 0.6)
        pts.append(pts[-1] + Vector((math.cos(a), math.sin(a), 0)) * rnd.uniform(0.5, 1.1))
    for q0, q1 in zip(pts[:-1], pts[1:]):
        G.seg_box(p["scorch"], q0, q1, 0.06, 0.02)

# topraklama direkleri
for i in range(6):
    a = ENT + math.pi / 6 + i * (2 * math.pi - math.pi / 3) / 5
    d = Vector((math.cos(a), math.sin(a), 0)); t = Vector((-d.y, d.x, 0))
    b = d * (RA - 1.4)
    G.cyl(p["stone_dk"], tuple(b + Vector((0, 0, 0.3))), 0.55, 0.6, segs=12, col=True)               # beton taban
    for k in range(4):                                                                                # yalıtkan yığını
        G.cyl(p["insul"], tuple(b + Vector((0, 0, 0.75 + k * 0.22))), 0.28 - 0.02 * (k % 2), 0.14, segs=14)
    G.cyl(copper, tuple(b + Vector((0, 0, 4.4))), 0.08, 7.0, segs=10, col=True)
    G.cyl(copper, tuple(b + Vector((0, 0, 8.25))), 0.08, 0.7, segs=10, r2=0.0)                        # sivri uç
    for k in range(4):                                                                                # taç sivrileri
        aa = k * math.pi / 2
        q = b + Vector((0, 0, 7.5))
        G.tube(copper, [q, q + Vector((math.cos(aa) * 0.35, math.sin(aa) * 0.35, 0.45))], 0.025, segs=5)
    G.cyl(copper, tuple(b + Vector((0, 0, 7.5))), 0.16, 0.08, segs=12)
    # örgü kablo: direk dibinden döşemedeki topraklama plakasına (yere gömülü)
    plate = b - d * 1.6 + t * 0.8
    cab = [b + t * 0.1 + Vector((0, 0, 1.6)), b + t * 0.2 + Vector((0, 0, 0.9)), b + t * 0.4 - d * 0.5 + Vector((0, 0, 0.12)),
           plate + Vector((0, 0, 0.05))]
    G.tube(copper, cab, 0.035, segs=6)
    G.box(copper, tuple(plate + Vector((0, 0, 0.01))), (0.6, 0.6, 0.04), rot=(0, 0, a))
    for k in range(3):
        G.cyl(p["iron"], tuple(b + Vector((0, 0, 1.4 + k * 0.08))), 0.1, 0.03, segs=8)
    scorch(b.x - d.x * 0.6, b.y - d.y * 0.6, 0.9, 40 + i)
# ortada yanık hedef taşı
G.cyl(p["stone_dk"], (0.0, 0.0, 0.8), 0.7, 1.6, segs=12, col=True)
G.cyl(p["scorch"], (0.0, 0.0, 1.62), 0.72, 0.05, segs=12)
G.cyl(p["scorch"], (0.0, -0.71, 1.0), 0.25, 0.04, segs=10, axis='Y')
# kömürleşmiş kütükler
for i in range(5):
    a = math.radians(200 + i * 14)
    b = Vector((math.cos(a), math.sin(a), 0)) * 10.5
    h = rnd.uniform(1.4, 1.9)
    G.cyl(p["wood"], tuple(b + Vector((0, 0, h / 2))), 0.2, h, segs=10, col=True)
    G.cyl(p["scorch"], tuple(b + Vector((0, 0, h + 0.08))), 0.21, 0.18, segs=10, r2=0.12)
    G.cyl(p["rope"], tuple(b + Vector((0, 0, h * 0.6))), 0.215, 0.3, segs=10)
# çan çerçevesi + asılı çan
BX, BY = 0.0, 9.5
for s in (-1, 1):
    G.box(p["wood"], (BX + s * 1.3, BY, 1.7), (0.28, 0.28, 3.4), col=True)
    G.box(p["stone_dk"], (BX + s * 1.3, BY, 0.15), (0.5, 0.5, 0.3), col=True)
    G.seg_box(p["wood"], (BX + s * 1.3, BY - 0.15, 1.0), (BX + s * 1.3, BY - 1.0, 0.02), 0.14, 0.14, up=(1, 0, 0))
    G.seg_box(p["wood"], (BX + s * 1.3, BY + 0.15, 1.0), (BX + s * 1.3, BY + 1.0, 0.02), 0.14, 0.14, up=(1, 0, 0))
G.box(p["wood"], (BX, BY, 3.5), (3.4, 0.34, 0.3))
G.box(p["blue"], (BX, BY, 3.72), (3.6, 0.44, 0.14))
pv = Vector((BX, BY, 3.32))
bg = BK.Geo(root)
bg.lathe(bronze, BX, BY, [(0.0, 3.25), (0.12, 3.25), (0.18, 3.05), (0.34, 2.75), (0.40, 2.35), (0.48, 2.1), (0.48, 2.04), (0.0, 2.04)], segs=20)
bg.cyl(p["iron"], (BX, BY, 3.29), 0.04, 0.08, segs=6)
bg.cyl(bronze, (BX, BY, 2.0), 0.07, 0.3, segs=8)        # dil
bobj = bg.flush()
# çekme ipi: çan dilinden sarkar, çanla aynı kemikte salınır (kopmaz)
rope_pts = [Vector((BX, BY, 1.88)) - Vector((0, 0, 0.3 * i)) for i in range(5)]
rp = A.tube(root, "pull_rope", rope_pts, 0.018, p["rope"], segs=5)
an.sway("bell", pv, bobj + [rp], amp=(7.0, 2.0), k=(1, 1), phase=(0.0, 1.0), length=1.2)
# girişte flama
U.streamer(an, root, p, "flag", (2.0, -RA + 1.0, 0.0), 4.5, p["blue"], L=2.6, w=0.5, yaw=0.2)
G.flush()
an.build()
U.finish(root, NAME, an, view=(25, 25), zoom=0.85, ground=-12.5)
