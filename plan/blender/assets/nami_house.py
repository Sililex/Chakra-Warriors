"""NAMI (Dalga Ülkesi kasabası) — kazıklı balıkçı evi, 2 tip.
Kaynak: cities2.txt nami: "7×11 m solmuş mavi kaplama, çapraz kazık, yenilenmiş kırmızı çatı yamaları. Dalga çarpınca iskele
altı köpük." + DUNYA_PLANI §8.7 ("yoksul balıkçı kasabası, kazıklar üstünde ... yamalı tahta, ağlar") + kanon görseller
refs/villages_small/nami (Land_of_Waves.png: sık ahşap evler, kahve-kırmızı kiremit; Great_Naruto_Bridge.png: kıyıda alçak evler).
Düzen: su 0, taban -2,5. 7 (x) × 11 (y) ev, döşeme +1,8, 20 kazık (4 × 5) suya girer, dış sıralar çapraz bağlı (X).
Ön (-Y): kasabanın tahta yolu (1,4 m) kapıya bağlanır. Kaplama yatay bindirme tahta, üç ton solmuş mavi + yer yer çıplak
tahta yaması; çatı eski kahve kiremit, üstünde yenilenmiş kırmızı yamalar.
  Tip A: tek kat + çatı arası, mahya Y; yanda (+X) 1,8 m ağ terası (ağ kurutma sehpası), terastan suya inen 9 rıhtlı merdiven
         + su üstü sahanlık, bağlı sandal.
  Tip B: iki kat (1,8 / 4,6), mahya X; ön yoldan üst kat yan kapısına dış ahşap merdiven (9 + 2,4 m sahanlık + 9, altı kazıklı),
         arkada su üstü veranda, verandadan cepheye çamaşır ipi.
Hareket: kurutulan ağ / çamaşırlar dalgalanır, kapı feneri ve kurutulan balıklar sallanır, kazık diplerinde köpük, sandal yüzer.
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
import _small_kit2 as S

V = RK.variant('a')
NAME = "nami_house_" + V
root, P, an, cx = S.setup(NAME, 'kiyi')
S.village(P, 'nami')
B_ = V == 'b'
X0, X1, Y0, Y1 = -3.5, 3.5, -5.5, 5.5
FZ = 1.8; BED = -2.5
H1 = 2.8
ZE = FZ + H1 if not B_ else FZ + 2 * H1
blues = [P['blue']] * 5 + [P['blue2']] * 2 + [P['blue3'], P['wood']]
wdd = P['wood_dk']

# ---------------------------------------------------------------- kazıklar (suya girer) + çapraz bağ + kirişler
xs = (-3.25, -1.1, 1.1, 3.25); ys = [Y0 + 0.25 + (Y1 - Y0 - 0.5) * j / 4 for j in range(5)]
for i, x in enumerate(xs):
    for j, y in enumerate(ys):
        S.pile(root, "pile%d_%d" % (i, j), x, y, FZ - 0.35, BED, 0.15, P['pile'], moss=P['moss'], wl=0.0)
for j in range(4):
    for x in (xs[0], xs[-1]):
        S.xbrace(root, "xb_s%d_%d" % (j, int(x)), (x, ys[j]), (x, ys[j + 1]), -0.4, FZ - 0.5, wdd)
for i in range(3):
    for y in (ys[0], ys[-1]):
        S.xbrace(root, "xb_e%d_%d" % (i, int(y)), (xs[i], y), (xs[i + 1], y), -0.4, FZ - 0.5, wdd)
for y in ys:
    PH.beam(root, "jst%d" % int(y * 10), (X0 - 0.1, y, FZ - 0.28), (X1 + 0.1, y, FZ - 0.28), 0.2, 0.24, wdd)
for x in xs:
    PH.beam(root, "gir%d" % int(x * 10), (x, Y0 - 0.1, FZ - 0.48), (x, Y1 + 0.1, FZ - 0.48), 0.2, 0.18, wdd)
RK.block(root, "floor", X0, X1, Y0, Y1, FZ - 0.16, FZ, P['wood'], col=False)
S.colonly(root, "floor_c", (0, 0, FZ - 0.1), (X1 - X0, Y1 - Y0, 0.2))
for i, (x, y) in enumerate(((xs[0], ys[0]), (xs[2], ys[0]), (xs[3], ys[1]), (xs[3], ys[3]), (xs[0], ys[2]), (xs[1], ys[4]))):
    S.foam_ring(root, an, "foam%d" % i, x, y, 0.26, P, wl=0.0, k=2, phase=i * 1.1, amp=0.05)

# ---------------------------------------------------------------- duvarlar: iskelet çekirdeği (katı) + bindirme kaplama
door_x = -1.4 if not B_ else 1.3
WT = 0.14
holes_f = [(door_x - 0.55, door_x + 0.55, FZ, FZ + 2.1), (1.2, 2.4, FZ + 1.0, FZ + 2.0)] if not B_ else \
          [(door_x - 0.55, door_x + 0.55, FZ, FZ + 2.1), (-2.4, -1.2, FZ + 1.0, FZ + 2.0)]
holes_b = [(-1.0, 0.4, FZ + 1.0, FZ + 2.0)]
holes_l = [(-2.0, -0.8, FZ + 1.0, FZ + 2.0), (2.0, 3.2, FZ + 1.0, FZ + 2.0)]
holes_r = [(0.6, 1.8, FZ + 1.0, FZ + 2.0)] if not B_ else [(-3.0, -1.8, FZ + 1.0, FZ + 2.0)]
if B_:
    holes_f += [(-2.4, -1.2, FZ + H1 + 1.0, FZ + H1 + 2.0), (1.2, 2.4, FZ + H1 + 1.0, FZ + H1 + 2.0)]
    holes_b += [(-0.6, 0.6, FZ + H1, FZ + H1 + 2.1)]                         # arka veranda kapısı (üst kat)
    holes_r += [(1.85, 2.95, FZ + H1, FZ + H1 + 2.1)]                        # dış merdiven kapısı (üst kat, +X)
    holes_l += [(0.0, 1.2, FZ + H1 + 1.0, FZ + H1 + 2.0)]
RK.wall(root, "wf", X0, X1, Y0, Y0 + WT, FZ, ZE, wdd, holes=holes_f)
RK.wall(root, "wb", X0, X1, Y1 - WT, Y1, FZ, ZE, wdd, holes=holes_b)
RK.wall(root, "wl", X0, X0 + WT, Y0 + WT, Y1 - WT, FZ, ZE, wdd, holes=holes_l)
RK.wall(root, "wr", X1 - WT, X1, Y0 + WT, Y1 - WT, FZ, ZE, wdd, holes=holes_r)
rel = lambda hs, o: [(a - o, b - o, c, d) for a, b, c, d in hs]
S.boards(root, "bf", (X0, Y0), (X1, Y0), FZ, ZE, blues, (0, -1), seed=1, holes=rel(holes_f, X0), board=0.3, pieces=(3.0, 5.5))
S.boards(root, "bb", (X1, Y1), (X0, Y1), FZ, ZE, blues, (0, 1), seed=2, holes=[(X1 - b, X1 - a, c, d) for a, b, c, d in holes_b], board=0.3, pieces=(3.0, 5.5))
S.boards(root, "bl", (X0, Y1), (X0, Y0), FZ, ZE, blues, (-1, 0), seed=3, holes=[(Y1 - b, Y1 - a, c, d) for a, b, c, d in holes_l], board=0.3, pieces=(3.0, 5.5))
S.boards(root, "br", (X1, Y0), (X1, Y1), FZ, ZE, blues, (1, 0), seed=4, holes=rel(holes_r, Y0), board=0.3, pieces=(3.0, 5.5))
for i, (x, y) in enumerate(((X0, Y0), (X1, Y0), (X0, Y1), (X1, Y1))):
    K.box(root, "corner%d" % i, (x, y, (FZ + ZE) / 2), (0.2, 0.2, ZE - FZ), wdd)
if B_:
    for i, (a, b, c_, d_) in enumerate(((X0 - 0.06, X1 + 0.06, Y0 - 0.08, Y0), (X0 - 0.06, X1 + 0.06, Y1, Y1 + 0.08),
                                        (X0 - 0.08, X0, Y0, Y1), (X1, X1 + 0.08, Y0, Y1))):
        RK.block(root, "band%d" % i, a, b, c_, d_, FZ + H1 - 0.1, FZ + H1 + 0.1, wdd, col=False)
    RK.block(root, "floor2", X0 + WT, X1 - WT, Y0 + WT, Y1 - WT, FZ + H1 - 0.15, FZ + H1, P['wood'])
for i, (a, b, c, d) in enumerate(holes_f):
    if a <= door_x <= b and c == FZ:
        continue
    S.window(root, "wf%d" % i, ((a + b) / 2, Y0, (c + d) / 2), b - a, d - c, '-Y', P, bars=2)
for i, (a, b, c, d) in enumerate(holes_b):
    if d - c > 2.0:
        continue
    S.window(root, "wb%d" % i, ((a + b) / 2, Y1, (c + d) / 2), b - a, d - c, '+Y', P, bars=2)
for i, (a, b, c, d) in enumerate(holes_l):
    S.window(root, "wl%d" % i, (X0, (a + b) / 2, (c + d) / 2), b - a, d - c, '-X', P, bars=2)
for i, (a, b, c, d) in enumerate(holes_r):
    if d - c > 2.0:
        continue
    S.window(root, "wr%d" % i, (X1, (a + b) / 2, (c + d) / 2), b - a, d - c, '+X', P, bars=2)
S.door(root, "door", (door_x, Y0, FZ), 1.05, 2.05, '-Y', P, leaf_m=P['wood_lt'])

# ---------------------------------------------------------------- ön tahta yol (kasaba iskelesi parçası) + kazıkları
S.deck(root, "walk", X0 - 1.0, X1 + 1.0, Y0 - 1.4, Y0, FZ, [P['wood'], P['wood_lt'], P['wood_dk']], along='Y', step=0.3, seed=5)
for i, x in enumerate((X0 - 0.8, 0.0, X1 + 0.8)):
    S.pile(root, "wpile%d" % i, x, Y0 - 1.25, FZ - 0.12, BED, 0.12, P['pile'], moss=P['moss'])

# ---------------------------------------------------------------- çatı (eski kahve kiremit + kırmızı yamalar)
pitch = 27
if not B_:
    zr = RK.roof(root, "roof", X0, X1, Y0, Y1, ZE, P, axis='Y', pitch=pitch, ov=0.55, kind='tile')
    rise = (X1 - X0) / 2 * math.tan(math.radians(pitch))
    for y, o in ((Y0, -1), (Y1, 1)):
        RK.gable_wall(root, "gab%d" % o, X0, X1, y + (-o) * WT / 2, ZE, rise, P['blue2'], t=WT + 0.06, axis='X')
    S.roof_patches(root, "patch", 0.0, (X1 - X0) / 2, Y0 - 0.3, Y1 + 0.3, ZE, pitch, 0.55, 0.14, [P['patch'], P['patch2']], seed=3, n=6, axis='Y', rib_m=P['patch2'])
else:
    zr = RK.roof(root, "roof", X0, X1, Y0, Y1, ZE, P, axis='X', pitch=pitch, ov=0.55, kind='tile')
    rise = (Y1 - Y0) / 2 * math.tan(math.radians(pitch))
    for x, o in ((X0, -1), (X1, 1)):
        RK.gable_wall(root, "gab%d" % o, Y0, Y1, x + (-o) * WT / 2, ZE, rise, P['blue2'], t=WT + 0.06, axis='Y')
    S.roof_patches(root, "patch", 0.0, (Y1 - Y0) / 2, X0 - 0.3, X1 + 0.3, ZE, pitch, 0.55, 0.14, [P['patch'], P['patch2']], seed=5, n=5, axis='X', rib_m=P['patch2'])
PH.pipe(root, "stove", (X0 + 1.2, 2.0, ZE), (X0 + 1.2, 2.0, ZE + 2.2), 0.12, P['iron'], segs=8)
K.cyl(root, "stove_cap", (X0 + 1.2, 2.0, ZE + 2.25), 0.22, 0.08, P['iron'], segs=8)

# ---------------------------------------------------------------- kapı feneri + kurutulan balık askısı
lx = door_x + 0.95
PH.beam(root, "lan_arm", (lx, Y0 - 0.02, FZ + 2.4), (lx, Y0 - 0.55, FZ + 2.4), 0.05, 0.05, P['iron'])
S.lantern(an, root, "lan", (lx, Y0 - 0.53, FZ + 2.38), P, r=0.14, h=0.36)
fx0 = door_x - 2.2 if not B_ else door_x + 1.6
PH.pipe(root, "fish_rod", (fx0 - 0.5, Y0 - 0.35, FZ + 2.3), (fx0 + 0.5, Y0 - 0.35, FZ + 2.3), 0.025, wdd, segs=6)
for s_ in (-1, 1):
    PH.beam(root, "fish_br%d" % s_, (fx0 + s_ * 0.5, Y0, FZ + 2.3), (fx0 + s_ * 0.5, Y0 - 0.38, FZ + 2.3), 0.05, 0.05, wdd)
for k in range(4):
    x = fx0 - 0.38 + k * 0.25
    fish = K.cyl(root, "fish%d" % k, (x, Y0 - 0.35, FZ + 1.98), 0.06, 0.5, P['fish'], segs=6, r2=0.02)
    tail = K.box(root, "fish_tail%d" % k, (x, Y0 - 0.35, FZ + 1.72), (0.14, 0.02, 0.08), P['fish'])
    an.sway("fish%d" % k, (x, Y0 - 0.35, FZ + 2.28), [fish, tail], amp=(8.0, 5.0), k=(1, 2), phase=(k * 0.7, k), length=0.5)

# ---------------------------------------------------------------- tipe özel
if not B_:
    TX1 = X1 + 1.8
    S.deck(root, "terr", X1, TX1, -2.6, 4.2, FZ, [P['wood'], P['wood_lt']], along='X', step=0.3, seed=6)
    for j, y in enumerate((-2.4, 0.9, 4.0)):
        S.pile(root, "tpile%d" % j, TX1 - 0.15, y, FZ - 0.12, BED, 0.13, P['pile'], moss=P['moss'])
    RK.rail(root, "terr_rl", [(TX1 - 0.05, 4.15, FZ), (TX1 - 0.05, -1.35, FZ)], P, m=wdd)
    RK.rail(root, "terr_rl2", [(TX1 - 0.05, -2.55, FZ), (X1 + 0.1, -2.55, FZ)], P, m=wdd)
    # suya iniş: terasın +X kenarından dışa (-X'e yükselen) 9 rıhtlı ahşap merdiven + su üstü 0,36 sahanlık
    run_ = 9 * 0.34
    s = RK.stairs(root, "dn", (TX1 + run_, -1.95), 90, 1.1, 0.36, FZ, P, kind='wood', rails=(True, True), fill=0.36)
    LX0, LX1 = TX1 + run_, TX1 + run_ + 1.4
    S.deck(root, "dn_land", LX0, LX1, -2.6, -1.3, 0.36, [P['wood_dk']], along='Y', step=0.3, seed=7)
    for j, (x, y) in enumerate(((LX0 + 0.1, -2.5), (LX1 - 0.1, -2.5), (LX0 + 0.1, -1.4), (LX1 - 0.1, -1.4))):
        S.pile(root, "dpile%d" % j, x, y, 0.26, BED, 0.1, P['pile'], moss=P['moss'])
    for j, y in enumerate((-2.45, -1.45)):
        S.pile(root, "dmid%d" % j, TX1 + run_ / 2, y, 0.36 + (FZ - 0.36) / 2 - 0.3, BED, 0.1, P['pile'], moss=P['moss'])
    # ağ kurutma sehpası (iki direk + sırık, iki ağ, şamandıralar)
    for i, y in enumerate((0.0, 3.8)):
        K.box(root, "rack_p%d" % i, (X1 + 1.0, y, FZ + 1.25), (0.12, 0.12, 2.5), wdd, col=True)
    PH.pipe(root, "rack_bar", (X1 + 1.0, -0.2, FZ + 2.42), (X1 + 1.0, 4.0, FZ + 2.42), 0.045, P['wood'], segs=6)
    for i in range(2):
        ya = 0.15 + i * 1.85; yb = ya + 1.7
        net = A.cloth(root, "net%d" % i, 1.7, 1.9, 6, 7, [P['net']], origin=(0, 0, 0), thick=0.0)
        md = net.modifiers.new("wf", 'WIREFRAME'); md.thickness = 0.014
        bpy.context.view_layer.objects.active = net
        bpy.ops.object.modifier_apply(modifier="wf")
        net.rotation_euler = (0, 0, math.pi / 2); net.location = (X1 + 1.0, (ya + yb) / 2, FZ + 2.38)
        bpy.context.view_layer.update()
        an.sheet("net%d" % i, net, (X1 + 1.0, ya, FZ + 2.38), (X1 + 1.0, yb, FZ + 2.38), 1.9, cols=2, nseg=3, amp=7.0, k=1, lag=0.5, col_lag=0.8 + i)
        for k in range(3):
            fl = K.cyl(root, "float%d_%d" % (i, k), (X1 + 1.03, ya + 0.3 + k * 0.55, FZ + 0.6), 0.06, 0.1, P['cloth_c'], segs=8, axis='X')
            an.sway("fl%d_%d" % (i, k), (X1 + 1.0, ya + 0.3 + k * 0.55, FZ + 2.38), [fl], amp=(5.0, 2.0), phase=(k * 0.8 + i, 0.0), length=0.4)
    S.small_boat(root, an, "boat", (LX1 + 0.9, -4.0), 0.25, P, length=4.0)
    A.sag_rope(root, "boat_rope", (LX1 + 0.75, -2.3, 0.3), (LX1 - 0.1, -2.5, 0.5), 0.12, 0.015, P['rope'], n=8)
else:
    # üst kat dış merdiveni (+X yanında, ön yoldan arkaya yükselir): 18 rıht -> 9 + 2,4 sahanlık + 9; altı kazıklı
    s = RK.stairs(root, "ext", (X1 + 0.65, Y0 - 1.3), 0, 1.1, FZ, FZ + H1, P, kind='wood', rails=(False, True), fill=FZ)
    ex, ey, ez = s['end']
    S.deck(root, "ext_top", X1, X1 + 1.2, ey, ey + 1.5, FZ + H1, [P['wood']], along='X', step=0.3, seed=8)
    RK.rail(root, "ext_top_rl", [(X1 + 1.15, ey, FZ + H1), (X1 + 1.15, ey + 1.45, FZ + H1), (X1, ey + 1.45, FZ + H1)], P, m=wdd)
    S.door(root, "door2", (X1, 2.4, FZ + H1), 1.0, 2.05, '+X', P, leaf_m=P['wood_lt'])
    lz = FZ + 9 * s['R']
    ly0 = Y0 - 1.3 + 9 * 0.34
    for j, (y, zt) in enumerate(((ly0 + 0.15, lz - 0.12), (ly0 + 2.25, lz - 0.12), (ey + 0.15, FZ + H1 - 0.12), (ey + 1.35, FZ + H1 - 0.12))):
        S.pile(root, "spile%d" % j, X1 + 1.12, y, zt, BED, 0.1, P['pile'], moss=P['moss'])
        PH.beam(root, "sbr%d" % j, (X1 + 1.12, y, zt - 0.1), (X1, y, zt - 0.1), 0.1, 0.12, wdd)
    # arka veranda (üst kat, su üstü) + konsollar
    S.deck(root, "ver", -2.0, 2.0, Y1, Y1 + 1.4, FZ + H1, [P['wood'], P['wood_lt']], along='X', step=0.3, seed=10)
    for x in (-1.8, 0.0, 1.8):
        PH.beam(root, "ver_br%d" % int(x * 10), (x, Y1 + 0.02, FZ + H1 - 1.2), (x, Y1 + 1.3, FZ + H1 - 0.15), 0.12, 0.14, wdd)
    RK.rail(root, "ver_rl", [(-1.95, Y1, FZ + H1), (-1.95, Y1 + 1.35, FZ + H1), (1.95, Y1 + 1.35, FZ + H1), (1.95, Y1, FZ + H1)], P, m=wdd)
    S.door(root, "door3", (0.0, Y1, FZ + H1), 1.1, 2.05, '+Y', P, leaf_m=P['wood_lt'])
    # çamaşır ipi: veranda köşe direğinden sol cephedeki konsola
    pole = (-1.95, Y1 + 1.35, FZ + H1 + 2.0)
    K.box(root, "line_pole", (-1.95, Y1 + 1.35, FZ + H1 + 1.6), (0.08, 0.08, 0.9), wdd)
    hook = (X0 - 0.6, Y1 - 1.5, FZ + H1 + 2.0)
    PH.beam(root, "line_hook", (X0, Y1 - 1.5, FZ + H1 + 2.0), hook, 0.05, 0.05, P['iron'])
    _, pts = A.sag_rope(root, "line", pole, hook, 0.2, 0.012, P['rope'], n=12)
    cl = [K.mat("M_nami_cloth_a", (0.88, 0.86, 0.80), rough=0.95), K.mat("M_nami_cloth_b", (0.30, 0.40, 0.58), rough=0.95),
          K.mat("M_nami_cloth_c", (0.70, 0.36, 0.28), rough=0.95)]
    d = (Vector(hook) - Vector(pole)).normalized()
    for k, t in enumerate((0.25, 0.5, 0.75)):
        q = pts[int(t * 12)]
        c = A.cloth(root, "wash%d" % k, 0.6, 0.75, 4, 4, [cl[k]], origin=(0, 0, 0), thick=0.008)
        c.rotation_euler = (0, 0, math.atan2(d.y, d.x)); c.location = q
        bpy.context.view_layer.update()
        an.sheet("wash%d" % k, c, q - d * 0.3, q + d * 0.3, 0.75, cols=2, nseg=3, amp=10.0, k=1, lag=0.6, col_lag=0.7 + k)

RK.water_plane(cx, -18, 18, -18, 18, z=0.0, bed=BED)
RK.figure(cx, "fig_walk", door_x - 1.0, Y0 - 0.7, FZ)
if not B_:
    RK.figure(cx, "fig_terr", X1 + 0.8, 2.0, FZ)
    RK.figure(cx, "fig_low", LX0 + 0.7, -1.95, 0.36)
else:
    RK.figure(cx, "fig_ver", 1.0, Y1 + 0.7, FZ + H1)
    RK.figure(cx, "fig_ext", X1 + 0.6, ey + 0.7, FZ + H1)
RK.finish(root, NAME, an, view=(35, 20), zoom=0.8, details=(
    ("detail_piles", (-9.0, -12.0, 1.5), (0.0, -2.0, 0.5), 30),
    ("detail_roof", (8.0, -10.0, ZE + 6.0), (0.0, 0.0, ZE + 1.0), 30),
))
