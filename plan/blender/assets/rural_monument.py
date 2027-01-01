"""Kırsal kit: MONUMENT (bölge anıt taşı) — kit.csv: kotlar 0 / 0,48 / 1,12; "Açık yaklaşım -> sunu -> yazıt. Bina yok. Üst çizgi
kaide, üzerine çıkmak gerekmez." Model: "3x2x5 bölge taşı; kenar yıpranmış, yan dua nişi, çeperde tek bank."
Kot noktaları: L0 (0, -5, 0) açık yaklaşım; L1 (0, -2, 0,48) sunu sekisi (3 rıht); L2 (0, 0, 1,12) kaide üstü çizgisi (4 rıht).
Düzen: önde açık yaklaşım (çakıl), 3 rıhtla sunu sekisi (sunu masası: pirinç kâsesi, sake kapları, çiçekli vazo, tütsü
çubukları — duman yok), sekide 4 rıhtlı taş kaide (üstü 1,12) ve üstünde 3 x 2 x 5 yıpranmış kenarlı yazıt taşı (oyma yazı
çizgileri), taşın sağ yanında içinde küçük taş heykel + mum olan dua nişi; sekinin çeperinde tek taş bank.
Hareket: taşı saran şimenava halatından sarkan şide kâğıtları ve halat püskülleri rüzgârda dalgalanır.
Varyant: orman (temel: granit, yosun) / kar (taş tepesinde kar, dondurucu) / kaya (koyu bazalt, kaya yığını (kairn)).
"""
import sys, os, math, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh
from mathutils import Vector, noise
import asset_kit as K
import _prop_anim as A
import _pass_helpers as PH
import _kiri_kit as KK
import _rural_kit as RK

V = RK.variant('orman')
NAME = RK.asset_name("monument", V, 'orman')
K.reset()
root = K.root(NAME)
P = RK.pal(V)
an = KK.Anim(root, NAME)
cx = RK.ctx(NAME)
SNOW, ROCK = V == 'kar', V == 'kaya'
Z1, Z2 = 0.48, 1.12
m_mono = K.mat("M_monolith", (0.30, 0.30, 0.32) if ROCK else ((0.60, 0.62, 0.64) if SNOW else (0.58, 0.57, 0.52)), rough=0.9)

# ---------------------------------------------------------------- yaklaşım + sunu sekisi
RK.block(root, "approach", -3.0, 3.0, -7.0, -3.02, 0.0, 0.03, P['gravel'])
SX0, SX1, SY0, SY1 = -4.2, 4.2, -3.02, 3.0
RK.block(root, "terrace", SX0, SX1, SY0, SY1, 0.0, Z1, P['stone'])
RK.stone_face(root, "tf", (SX0, SY0), (SX1, SY0), 0.0, Z1, P['stone'], P['stone_dk'], out=(0, -1), seed=1, bw=0.9, bh=0.24, d=0.04)
RK.stairs(root, "st_a", (0.0, SY0 - 3 * 0.34), 0, 3.0, 0.0, Z1, P, kind='stone', rails=(False, False))
# kaide (üstü 1,12), önde 4 rıht
KX0, KX1, KY0, KY1 = -2.2, 2.2, -0.2, 2.2
RK.block(root, "plinth", KX0, KX1, KY0, KY1, Z1, Z2, P['stone_dk'])
K.box(root, "plinth_cap", (0, (KY0 + KY1) / 2, Z2 - 0.03), (KX1 - KX0 + 0.12, KY1 - KY0 + 0.12, 0.06), P['stone'])
RK.stairs(root, "st_b", (0.0, KY0 - 4 * 0.34), 0, 2.2, Z1, Z2, P, kind='stone', rails=(False, False))

# ---------------------------------------------------------------- yazıt taşı 3 x 2 x 5: yıpranmış kenar (pah + gürültü)
MC = Vector((0.0, 1.05, Z2))
bm = bmesh.new()
bmesh.ops.create_cube(bm, size=1.0)
bmesh.ops.scale(bm, vec=(3.0, 2.0, 5.0), verts=bm.verts)
bmesh.ops.bevel(bm, geom=bm.edges[:], offset=0.18, segments=2, affect='EDGES')
bmesh.ops.subdivide_edges(bm, edges=[e for e in bm.edges if (e.verts[0].co - e.verts[1].co).length > 1.2], cuts=2, use_grid_fill=True)
for v in bm.verts:
    if v.co.z > -2.45:
        n = noise.noise(Vector((v.co.x * 1.3, v.co.y * 1.3, v.co.z * 0.9)) + Vector((3.1, 1.7, 0.4)))
        v.co += v.co.normalized() * 0.07 * n
    # tepe hafif kubbeli, aşınmış
    if v.co.z > 2.3:
        v.co.z += 0.12 * (1 - (abs(v.co.x) / 1.6) ** 2)
bmesh.ops.translate(bm, vec=MC + Vector((0, 0, 2.5)), verts=bm.verts)
mono = K.mesh_obj(root, "monolith", bm, m_mono, col=True)
# oyma yazı (ön yüz, dikey sütunlar halinde koyu çukur çizgiler)
rnd = random.Random(4)
for col_ in range(3):
    x = -0.7 + col_ * 0.7
    z = Z2 + 4.3
    k = 0
    while z > Z2 + 1.2:
        h = rnd.uniform(0.12, 0.3)
        K.box(root, "glyph%d_%d" % (col_, k), (x + rnd.uniform(-0.08, 0.08), MC.y - 1.005, z - h / 2), (rnd.choice((0.05, 0.22, 0.3)), 0.02, h if rnd.random() > 0.3 else 0.05), P['black'])
        z -= h + 0.08; k += 1
# yosun (orman) / kar başlığı (kar)
if SNOW:
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0)
    for v in bm.verts:
        v.co.x *= 1.55; v.co.y *= 1.05; v.co.z = max(v.co.z, 0.0) * 0.32
    bmesh.ops.translate(bm, vec=MC + Vector((0, 0, 5.08)), verts=bm.verts)
    K.mesh_obj(root, "snowcap", bm, P['snow'])
    K.box(root, "plinth_snow", (0, KY1 - 0.35, Z2 + 0.04), (KX1 - KX0 - 0.2, 0.5, 0.08), P['snow'])
elif not ROCK:
    for i in range(5):
        RK.rock(root, "moss%d" % i, (MC.x + rnd.uniform(-1.4, 1.4), MC.y + rnd.choice((-1.02, 1.02)), Z2 + rnd.uniform(0.1, 0.9)), 0.22, P['moss'], seed=i, flat=0.35, col=False)

# ---------------------------------------------------------------- yan dua nişi (taşın sağında, kaide üstünde küçük taş türbe)
NX, NY = KX1 + 0.85, 1.0
RK.block(root, "niche_base", NX - 0.6, NX + 0.6, NY - 0.55, NY + 0.55, Z1, Z1 + 0.5, P['stone_dk'])
RK.block(root, "niche_back", NX - 0.6, NX + 0.6, NY + 0.35, NY + 0.55, Z1 + 0.5, Z1 + 1.55, P['stone'])
for s in (-1, 1):
    RK.block(root, "niche_side%d" % s, NX + s * 0.5 - 0.1, NX + s * 0.5 + 0.1, NY - 0.45, NY + 0.35, Z1 + 0.5, Z1 + 1.55, P['stone'])
K.box(root, "niche_roof", (NX, NY - 0.05, Z1 + 1.62), (1.45, 1.35, 0.14), P['stone_dk'], col=True)
K.box(root, "niche_roof2", (NX, NY - 0.05, Z1 + 1.74), (1.0, 0.9, 0.1), P['stone_dk'])
# küçük taş heykel (jizō biçimi: gövde + baş + önlük) + mum
K.cyl(root, "jizo_b", (NX, NY + 0.05, Z1 + 0.78), 0.17, 0.56, P['stone'], segs=10, r2=0.13)
K.cyl(root, "jizo_h", (NX, NY + 0.05, Z1 + 1.15), 0.11, 0.2, P['stone'], segs=10)
K.cyl(root, "jizo_bib", (NX, NY - 0.02, Z1 + 0.92), 0.165, 0.16, P['red'], segs=10, r2=0.1)
K.cyl(root, "candle", (NX + 0.3, NY - 0.25, Z1 + 0.58), 0.025, 0.12, P['paper'], segs=6)
K.cyl(root, "candle_f", (NX + 0.3, NY - 0.25, Z1 + 0.66), 0.012, 0.03, P['warm'], segs=6)

# ---------------------------------------------------------------- sunu masası (kaide önünde) + çeper bankı
TX, TY = 0.0, -2.4
K.box(root, "offer_top", (TX, TY, Z1 + 0.62), (1.4, 0.55, 0.08), P['wood'] if not ROCK else P['stone'], col=True)
for sx in (-1, 1):
    K.box(root, "offer_leg%d" % sx, (TX + sx * 0.6, TY, Z1 + 0.29), (0.1, 0.45, 0.58), P['wood_dk'], col=True)
A.lathe(root, "rice", [(0.08, 0.0), (0.13, 0.08), (0.12, 0.1), (0.0, 0.14)], P['paper'], segs=10, center=(TX - 0.35, TY, Z1 + 0.66))
for i in range(2):
    A.lathe(root, "sake%d" % i, [(0.03, 0.0), (0.05, 0.06), (0.0, 0.02)], P['paper'], segs=8, center=(TX + 0.05 + i * 0.14, TY - 0.1, Z1 + 0.66))
A.lathe(root, "vase", [(0.05, 0.0), (0.08, 0.1), (0.04, 0.24), (0.06, 0.28)], P['clay'], segs=10, center=(TX + 0.48, TY + 0.05, Z1 + 0.66))
for i in range(4):
    a = i * 1.6
    PH.pipe(root, "stem%d" % i, (TX + 0.48, TY + 0.05, Z1 + 0.9), (TX + 0.48 + 0.1 * math.cos(a), TY + 0.05 + 0.1 * math.sin(a), Z1 + 1.15), 0.008, P['leaf'], segs=4)
    RK.rock(root, "flower%d" % i, (TX + 0.48 + 0.1 * math.cos(a), TY + 0.05 + 0.1 * math.sin(a), Z1 + 1.13), 0.04, P['cloth_c'] if i % 2 else P['red'], seed=i, flat=1.0, col=False)
K.box(root, "incense_box", (TX + 0.25, TY + 0.15, Z1 + 0.7), (0.18, 0.12, 0.06), P['ash'])
for i in range(3):
    PH.pipe(root, "incense%d" % i, (TX + 0.22 + 0.03 * i, TY + 0.15, Z1 + 0.72), (TX + 0.22 + 0.04 * i, TY + 0.17, Z1 + 0.95), 0.005, P['wood_dk'], segs=4)
# tek bank (sekinin çeperinde, yaklaşıma dönük açıyla)
BX, BYb = -3.4, 1.6
for s in (-1, 1):
    K.box(root, "bench_leg%d" % s, (BX, BYb + s * 0.6, Z1 + 0.2), (0.4, 0.18, 0.4), P['stone_dk'], col=True)
K.box(root, "bench_top", (BX, BYb, Z1 + 0.45), (0.5, 1.7, 0.12), P['stone'], col=True)

# ---------------------------------------------------------------- şimenava (taşı saran halat) + şide (dalgalanır)
RZ = Z2 + 3.2
ropes = []
pts = []
for i in range(25):
    a = 2 * math.pi * i / 24
    x = 1.62 * math.cos(a); y = 1.12 * math.sin(a)
    # dikdörtgen çevreye yaklaşık uy
    x = max(-1.58, min(1.58, x * 1.15)); y = max(-1.08, min(1.08, y * 1.15))
    pts.append(Vector((MC.x + x, MC.y + y, RZ + 0.05 * math.sin(3 * a))))
m_rope = P['thatch'] if not ROCK else P['rope']
A.tube(root, "shimenawa", pts, 0.07, m_rope, segs=6)
for j, x in enumerate((-0.9, 0.0, 0.9)):
    top = (MC.x + x, MC.y - 1.13, RZ - 0.05)
    sh = A.cloth(root, "shide%d" % j, 0.14, 0.55, 2, 5, [P['paper']], origin=top, thick=0.004)
    # zikzak kesik: köşeleri ileri-geri katla
    for v in sh.data.vertices:
        k = int(round((top[2] - v.co.z) / 0.11))
        v.co.x += 0.05 * (1 if k % 2 else -1) * (1 if k > 0 else 0)
    an.sheet("shide%d" % j, sh, (top[0] - 0.07, top[1], top[2]), (top[0] + 0.07, top[1], top[2]), 0.55, cols=2, nseg=3, amp=10.0, k=1, lag=0.6, col_lag=0.3 + j)
for j, x in enumerate((-0.45, 0.45)):   # saman püsküller
    top = (MC.x + x, MC.y - 1.14, RZ - 0.06)
    tas = K.cyl(root, "tassel%d" % j, (top[0], top[1], top[2] - 0.17), 0.045, 0.3, m_rope, segs=6, r2=0.02)
    an.sway("tas%d" % j, top, [tas], amp=(6.0, 4.0), k=(1, 1), phase=(j * 1.4, 0.5), length=0.3)
if ROCK:
    # kaya yığınları (kairn): yaklaşımın iki yanında
    for s in (-1, 1):
        for i in range(4):
            r = 0.38 - i * 0.07
            RK.rock(root, "cairn%d_%d" % (s, i), (s * 3.6, -5.2, 0.03 + sum(0.38 - q * 0.07 for q in range(i)) * 1.1), r, P['stone_dk'] if i % 2 else P['stone'], seed=10 + i + s, flat=0.7)
    for i in range(6):
        RK.rock(root, "scree%d" % i, (rnd.uniform(-4, 4), rnd.uniform(3.4, 4.6), 0.0), rnd.uniform(0.3, 0.6), P['stone'], seed=30 + i, flat=0.6)
elif SNOW:
    for i in range(6):
        RK.rock(root, "drift%d" % i, (rnd.choice((-3.8, 3.8)), rnd.uniform(-2.5, 2.5), Z1), 0.5, P['snow'], seed=i, flat=0.4, col=False)
else:
    RK.bush(root, "bush_a", (-3.6, 3.6, 0.0), 0.9, P, seed=1)
    RK.bush(root, "bush_b", (3.8, 3.5, 0.0), 0.8, P, seed=2)

RK.figure(cx, "fig_app", 0.9, -5.0, 0.0)
RK.figure(cx, "fig_off", 0.9, -2.2, Z1)
RK.figure(cx, "fig_bench", -3.4, 0.4, Z1)
RK.finish(root, NAME, an, view=(30, 18), zoom=0.8, details=(
    ("detail_front", (3.5, -7.5, 2.4), (0.0, 0.0, 2.2), 32),
    ("detail_niche", (5.5, -2.0, 1.8), (3.0, 1.0, 1.1), 30),
))
