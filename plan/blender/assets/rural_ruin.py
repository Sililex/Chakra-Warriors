"""Kırsal kit: RUIN (harabe) — kit.csv: kotlar -1,6 / 0 / 3,2; "Kırık döşeme altında kuru bodrum, yan taş rampa, ayakta kalan yarım
üst kat." Model: "9x1x4 ve 5x1x2 duvar parçaları, gözü açık kemer, açıkta taş dolgu."
Kot noktaları: L0 (-3,1, -1, -1,6) kuru bodrum; L1 (0, -6, 0) kırık döşemeli zemin; L2 (3, 3, 3,2) yarım üst kat.
Düzen: 7 x 6 m bodrum çukuru (taban -1,6, taş istinat duvarları), üstünü kısmen örten kırık döşeme parçası (kırık kenarlı);
bodrumun sağ yanında taş rampa-merdiven (10 rıht, 0,16) zemine çıkar; arkada 9x1x4 duvar (ortasında gözü açık yarım daire
kemer, kırık üst kenarda açıkta moloz dolgu), solda 5x1x2 duvar parçası; sağda iki taş ayak + arka duvar üstünde 4x4 yarım
üst kat (3,2, kırık parapet 1,05) ve ona dış taş merdiven (10 + 2,4 sahanlık + 10). Bodrumda moloz (rock_set).
Kit kendi zemin önlüğünü (0 kotu) içerir; çukur görünsün diye.
Hareket: duvardan sarkan sarmaşıklar, üst kattaki direğe bağlı yırtık bez.
Varyant: orman (temel: yosun, sarmaşık) / kaya (kızıl tüf, kuru çalı) / sicak (beyaz traverten, kireç izi, akçaağaç).
"""
import sys, os, math, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh
from mathutils import Vector
import asset_kit as K
import _prop_anim as A
import _pass_helpers as PH
import _kiri_kit as KK
import _rural_kit as RK

V = RK.variant('orman')
NAME = RK.asset_name("ruin", V, 'orman')
K.reset()
root = K.root(NAME)
P = RK.pal(V)
if V == 'kaya':
    P['stone'] = K.mat("M_stone_tuff", (0.66, 0.46, 0.36), rough=0.9)
    P['stone_dk'] = K.mat("M_stone_tuff_dark", (0.48, 0.32, 0.25), rough=0.9)
an = KK.Anim(root, NAME)
cx = RK.ctx(NAME)
ZB, Z1, Z2 = -1.6, 0.0, 3.2
sm, sd = P['stone'], P['stone_dk']
rnd = random.Random(11)

# ---------------------------------------------------------------- zemin önlüğü (0) + bodrum çukuru (-1,6)
BX0, BX1, BY0, BY1 = -6.0, 1.2, -3.5, 2.5
AX0, AX1, AY0, AY1 = -9.5, 8.0, -11.0, 6.5
gm = P['soil']
RK.block(root, "apr_f", AX0, AX1, AY0, BY0, ZB - 0.1, Z1, gm)
RK.block(root, "apr_b", AX0, AX1, BY1, AY1, ZB - 0.1, Z1, gm)
RK.block(root, "apr_l", AX0, BX0, BY0, BY1, ZB - 0.1, Z1, gm)
RK.block(root, "apr_r", BX1, AX1, BY0, BY1, ZB - 0.1, Z1, gm)
RK.block(root, "pit_floor", BX0, BX1, BY0, BY1, ZB - 0.1, ZB, P['gravel'])
for nm, a, b, o, s_ in (("pw_b", (BX0, BY1), (BX1, BY1), (0, -1), 1), ("pw_l", (BX0, BY0), (BX0, BY1), (1, 0), 2),
                        ("pw_r", (BX1, BY0), (BX1, BY1), (-1, 0), 3), ("pw_f", (BX0, BY0), (BX1, BY0), (0, 1), 4)):
    RK.stone_face(root, nm, a, b, ZB, Z1, sm, sd, out=o, seed=s_, bw=1.2, bh=0.53)
# kırık döşeme: bodrumun arka-sol köşesini örten kalın taş levha (kırık kenar: tırtıklı prizma) + altında kiriş
pts = [(BX0, BY1), (BX0, 0.2), (-5.1, 0.55), (-4.6, 0.1), (-3.9, 0.75), (-3.3, 0.35), (-2.6, 1.1), (-2.1, 0.8), (-1.6, BY1)]
o = K.poly_prism(root, "slab", pts, Z1 - 0.25, Z1, sd, col=True)
for i in range(2):
    PH.beam(root, "slab_beam%d" % i, (BX0 + 0.1, 1.3 + i * 0.8, Z1 - 0.35), (-2.4 + i * 0.5, 1.3 + i * 0.8, Z1 - 0.35), 0.2, 0.2, P['wood_dk'])
# döşemenin kalan karoları zeminde (kırık, yer yer kalkık)
for i in range(22):
    x = rnd.uniform(-8.5, 6.5); y = rnd.uniform(-9.5, 5.5)
    if BX0 - 0.3 < x < BX1 + 0.3 and BY0 - 0.3 < y < BY1 + 0.3:
        continue
    K.box(root, "tile%d" % i, (x, y, Z1 + 0.03), (rnd.uniform(0.5, 0.9), rnd.uniform(0.5, 0.9), 0.06), sm, rot=(rnd.uniform(-0.06, 0.06), rnd.uniform(-0.06, 0.06), rnd.uniform(0, 1.5)))
# bodrum molozu (bitmiş prop)
RK.import_prop(root, NAME, "rock_set", (-3.6, 1.6, ZB), rot_z=0.0, scale=0.45)
for i in range(6):
    RK.rock(root, "rubble%d" % i, (rnd.uniform(-5.6, -0.8), rnd.uniform(-1.0, 2.2), ZB), rnd.uniform(0.2, 0.45), sd if i % 2 else sm, seed=i)
# yan taş rampa-merdiven: bodrumdan zemine (sağ yanda, -Y yönünde çıkar)
RK.stairs(root, "st_cellar", (0.35, BY0 + 10 * 0.34), 180, 1.4, ZB, Z1, P, kind='stone', fill=ZB, rails=(False, True))

# ---------------------------------------------------------------- arka duvar 9 x 1 x 4: gözü açık kemer, kırık üst, moloz dolgu
WY0, WY1 = BY1, BY1 + 1.0
WX0, WX1 = -6.0, 3.0
AC, AR, AS = -1.5, 1.0, 1.8          # kemer merkezi x, yarıçap, üzengi kotu
RK.block(root, "wall_l", WX0, AC - AR, WY0, WY1, Z1, 3.4, sm)
RK.block(root, "wall_r", AC + AR, WX1, WY0, WY1, Z1, 4.0, sm)
n = 9
for i in range(n):          # kemer taşları
    a0 = math.pi * i / n; a1 = math.pi * (i + 1) / n; am = (a0 + a1) / 2
    c = Vector((AC + (AR + 0.22) * math.cos(am), (WY0 + WY1) / 2, AS + (AR + 0.22) * math.sin(am)))
    K.box(root, "vous%d" % i, tuple(c), ((AR + 0.22) * (a1 - a0) - 0.03, 1.04, 0.44), sd, col=True, rot=(0, am - math.pi / 2, 0))
# kemer üstü dolgu: iki yan dolgu prizması (kemer kavisine uyar)
RO = AR + 0.44
t0 = math.acos(AR / RO)
for s in (-1, 1):
    top = 3.45 if s < 0 else 3.75
    prof = []
    for k in range(6):
        t = t0 + (math.pi / 2 - t0) * k / 5
        prof.append((AC + s * RO * math.cos(t), AS + RO * math.sin(t)))
    prof += [(AC, top), (AC + s * AR, top)]
    PH.front_prism(root, "spandrel%d" % s, prof, WY0, WY1, sm, col=True)
# kırık üst kenar: düzensiz taş dişler + açıkta moloz dolgu
x = WX0 + 0.2
i = 0
while x < WX1 - 0.3:
    w = rnd.uniform(0.45, 1.1)
    top = 3.4 if x < AC - AR else (3.45 if x < AC else (3.75 if x < AC + AR else 4.0))
    h = rnd.choice((0.0, 0.0, rnd.uniform(0.15, 0.3), rnd.uniform(0.3, 0.6)))
    if h > 0.1:
        K.box(root, "tooth%d" % i, (x + w / 2, (WY0 + WY1) / 2 + rnd.uniform(-0.12, 0.12), top + h / 2), (w, rnd.uniform(0.7, 0.96), h), sm, col=True,
              rot=(0, rnd.uniform(-0.08, 0.08), 0))
    elif rnd.random() < 0.6:
        RK.rock(root, "fill%d" % i, (x + w / 2, (WY0 + WY1) / 2, top), 0.2, sm, seed=60 + i, flat=0.5, col=False)
    x += w + rnd.uniform(0.0, 0.25); i += 1
RK.stone_face(root, "wf", (WX0, WY0), (AC - AR - 0.45, WY0), Z1, 3.0, sm, sd, out=(0, -1), seed=7, bw=0.9, bh=0.5, d=0.05)
RK.stone_face(root, "wf2", (AC + AR + 0.45, WY0), (WX1, WY0), Z1, 3.0, sm, sd, out=(0, -1), seed=8, bw=0.9, bh=0.5, d=0.05)
# sol 5 x 1 x 2 duvar parçası
RK.block(root, "wall2", -7.0, -6.0, -3.0, 2.0, Z1, 2.0, sm)
for i in range(2):
    RK.rock(root, "fill2_%d" % i, (-6.5, -1.0 + i * 1.9, 2.0), 0.24, sm, seed=80 + i, flat=0.5, col=False)
K.box(root, "wall2_top", (-6.5, -2.6, 2.15), (0.95, 0.7, 0.3), sm, col=True)

# ---------------------------------------------------------------- yarım üst kat (3,2): arka duvar + iki taş ayak üstünde
UX0, UX1, UY0, UY1 = 1.0, 5.0, 0.0, WY1
for i, (x, y) in enumerate(((UX1 - 0.3, UY0 + 0.3), (UX1 - 0.3, WY0 - 0.3), (UX0 + 0.5, UY0 + 0.3))):
    RK.block(root, "pier%d" % i, x - 0.3, x + 0.3, y - 0.3, y + 0.3, Z1, Z2 - 0.25, sd)
RK.block(root, "uwall_r", UX1 - 0.5, UX1, WY0 - 0.6, WY1, Z1, Z2 - 0.25, sm)
uf = [(UX0, UY0), (UX1, UY0), (UX1, UY1), (UX0, UY1), (UX0, 1.4), (UX0 + 0.4, 0.9), (UX0 - 0.1, 0.5)]
K.poly_prism(root, "ufloor", uf, Z2 - 0.25, Z2, sd, col=True)
# kırık parapet (1,05): sağ ve ön kenar, ön kenarın sol ucunda merdiven çıkışı açık
for i, (a, b) in enumerate((((UX0 + 1.95, UY0 + 0.12), (UX1 - 0.12, UY0 + 0.12)), ((UX1 - 0.12, UY0 + 0.12), (UX1 - 0.12, WY0)))):
    a = Vector(a); b = Vector(b); L = (b - a).length; nb = int(L / 0.5)
    for k in range(nb):
        p = a + (b - a) * ((k + 0.5) / nb)
        K.box(root, "par%d_%d" % (i, k), (p.x, p.y, Z2 + 1.05 / 2), (0.5 if i == 0 else 0.24, 0.24 if i == 0 else 0.5, 1.05 - (0.12 if k % 3 == 1 else 0.0)), sm)
    PH.rail_col(root, "par_c%d" % i, [(a.x, a.y, Z2), (b.x, b.y, Z2)], h=1.05)
# yarım katta bir direk + yırtık bez (dalgalanır)
K.cyl(root, "mast", (UX1 - 0.7, WY0 - 0.9, Z2 + 1.3), 0.07, 2.6, P['wood_dk'], segs=8, col=True)
rag = A.cloth(root, "rag", 0.9, 1.3, 4, 5, [P['cloth_b']], mat_fn=lambda u, v: -1 if (v > 0.55 and u > 0.6) or (v > 0.8 and u < 0.25) else 0,
              origin=(UX1 - 0.7 - 0.5, WY0 - 0.9, Z2 + 2.5), thick=0.005)
an.sheet("rag", rag, (UX1 - 0.7 - 0.95, WY0 - 0.9, Z2 + 2.5), (UX1 - 0.7 - 0.05, WY0 - 0.9, Z2 + 2.5), 1.3, cols=3, nseg=3, amp=10.0, k=1, lag=0.6)
# dış merdiven zeminden yarım kata: 10 + 2,4 + 10, +Y yönünde, x = 2
s_up = RK.stairs(root, "st_up", (UX0 + 1.1, UY0 - (20 * 0.34 + 2.4)), 0, 1.5, Z1, Z2, P, kind='stone', fill=Z1, rails=(True, True))

# ---------------------------------------------------------------- sarmaşık (orman / sıcak) ya da kuru çalı (kaya)
if V != 'kaya':
    for j, x in enumerate((-5.2, -3.9, 0.6, 2.2)):
        top = Vector((x, WY0 - 0.06, 3.3 if x < AC else 3.6))
        pts = [top + Vector((0.05 * math.sin(i * 1.3), -0.02 * i, -0.35 * i)) for i in range(7)]
        vine = A.tube(root, "vine%d" % j, pts, 0.025, P['leaf'], segs=4)
        leaves = []
        for i in range(1, 7):
            leaves.append(RK.rock(root, "vleaf%d_%d" % (j, i), tuple(pts[i] + Vector((0.06, -0.03, 0))), 0.11, P['moss'] if i % 2 else P['leaf'], seed=j * 10 + i, flat=0.6, col=False))
        objs = KK.merge(root, "vine%d_m" % j, [vine] + leaves)
        an.strand("vn%d" % j, objs, pts, nb=3, amp=5.0, k=1, lag=0.7, phase=j * 1.1)
    RK.bush(root, "bush_a", (6.2, -2.0, Z1), 1.0, P, seed=3)
else:
    for i in range(4):
        RK.rock(root, "dry%d" % i, (rnd.uniform(-8, 6), rnd.uniform(-9, -4), Z1), 0.45, P['thatch'], seed=90 + i, flat=0.8, col=False)
if V == 'sicak':
    K.box(root, "lime_drip", (-4.0, WY0 - 0.03, 1.5), (2.5, 0.04, 2.8), P['lime'])
    m_maple = K.mat("M_foliage_maple", (0.82, 0.32, 0.14), rough=0.95)
    K.cyl(root, "maple_t", (6.0, 3.6, 1.3), 0.15, 2.6, P['wood_dk'], segs=8, col=True)
    RK.rock(root, "maple_c", (6.0, 3.6, 2.6), 1.4, m_maple, seed=9, flat=0.7, col=False)

PH.ground_at(ZB - 0.1)
RK.figure(cx, "fig_cellar", -3.1, -1.0, ZB)
RK.figure(cx, "fig_ground", 0.0, -6.0, Z1)
RK.figure(cx, "fig_upper", 3.0, 1.6, Z2)
RK.figure(cx, "fig_arch", AC, WY0 - 0.6, Z1)
RK.finish(root, NAME, an, view=(28, 30), zoom=0.8, details=(
    ("detail_cellar", (3.5, -7.5, 3.0), (-2.5, 0.5, -1.0), 30),
    ("detail_arch", (-1.0, -6.5, 1.8), (-1.5, 2.5, 2.0), 32),
))
