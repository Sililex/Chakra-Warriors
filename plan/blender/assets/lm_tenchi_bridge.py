"""Tenchi Köprüsü (lm_tenchi_bridge) — 01_HARITA §5 Çimen-Yağmur sınırı (20.5,24.2): sisli yarığın üstünde 120 m uzun ahşap
asma köprü.
Kaynak: refs/landmarks/tenchi_bridge/Tenchi_Bridge.png (yarık dibinden bakış: kızıl-kahve ahşap tabliye ortada yukarı kavisli
(kambur), iki yanda sık dikmeli alçak korkuluk; tabliyenin üstünde iki kıyıyı düz bağlayan iki yatay taşıyıcı halat, halattan
tabliyeye askılar; yarık duvarları mor-kahve kaya, tepeleri yeşil / ağaçlı).
Mantık (asset mantığı): halatlar kıyıdaki ahşap kule direklerine, direkler de arkaya gergi halatıyla taş ankraja bağlı; tabliye
uçları kıyıdaki taş köprü başına oturur; kalaslar arasında açıklık var, birkaç kalas eksik. Rüzgârda tabliye + askılar
halat ekseninde sarkaç gibi hafif salınır (ortada en çok, uçlarda sıfır): '<ad>_loop' 4 sn. Yarığın ortasında sis katmanı
(yukarı süzülen buğu). Çarpışma: yarık duvarları, dip, kuleler / ankrajlar (-col), tabliye kavisini izleyen yürüme şeridi +
korkuluk duvarı (-colonly, statik).
Yön: köprü X boyunca, yarık Y boyunca. Orijin: köprü ekseni, kıyı tabliye kotu (z=0); yarık dibi z=-70.
  blender -b --python lm_tenchi_bridge.py
"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import bpy, bmesh
from mathutils import Vector, Matrix, noise
import asset_kit as K
import _flora_kit as F
import _cliff_kit as C
import _water_kit as W
import _nature as N
import _kiri_kit as KK
import _lm_kit as L

V = Vector
NAME = "lm_tenchi_bridge"
K.reset()
root = K.root(NAME)
M = W.Mats()
DEPTH = 70.0
TOP_X = 55.0
LEAN = 0.10
BASE_X = TOP_X - LEAN * DEPTH
HL = 60.0            # tabliye yarı boyu (120 m)
RISE = 7.0           # orta kamburluk
ZC = 13.0            # taşıyıcı halat kotu
HW = 1.5             # tabliye yarı genişliği
MAUVE = (1.0, 0.82, 0.82); MAUVE2 = (0.90, 0.72, 0.76); GRASS = (0.56, 0.74, 0.42); SOIL = (0.64, 0.54, 0.46)
mw = F.tex_vc_mat("M_lm_tc_cliff", "flora_rock_streak", (1, 1, 1), normal=False)
mt = F.tex_vc_mat("M_lm_tc_cliff_top", "flora_rock", (1, 1, 1), normal=False)
mk = F.vc_only_mat("M_lm_tc_crack", (1, 1, 1))


def wall(side):
    Wd, H, D = 100.0, DEPTH, 40.0
    rnd = random.Random(90 + side)
    w = C.FacetWall(Wd, H, D, seed=8, vseed=3 + side, dx=1.5, ds=1.8, edge=0.6, lip_h=6.0, lip_d=3.0)
    w.top_rows = [(3.0, 0.2), (9.0, 0.35), (16.0, 0.45)]
    w.back_rise = 0.5
    cells = C.scatter_cells(rnd, -Wd / 2 - 5, Wd / 2 + 5, -3.0, H, 7.0, 14.0)
    ff = C.facet_field([(cx, cs, rnd.uniform(-2.0, 2.0), rnd.uniform(-0.6, 0.6), rnd.uniform(-0.1, 0.1)) for cx, cs in cells], 0.02, kz=0.3)
    w.dep_sh = w.dep_var = lambda x, s: LEAN * (s + 3.0) + ff(x, s)
    kn = rnd.uniform(0, 40)
    w.warp_var = lambda x, s: 1.0 * noise.noise(V((x * 0.04, s * 0.03, kn)))
    w.top_var = w.top_sh = lambda x: H + 0.6 * noise.noise(V((x * 0.03, kn, 0.2)))
    for i in range(6):
        w.cracks.append(dict(pts=C.crack_path(rnd, rnd.uniform(-42, 42), rnd.uniform(-2, 15), rnd.uniform(25, 50), rnd.uniform(60, 120), jag=12),
                             w=1.2, dep=1.8, rw=0.28))

    def fn(c, n):
        reg, x, s = w.param(c)
        if reg in ("top", "back"):
            return (1, C.mul(GRASS if n.z > 0.6 else SOIL, C.shade(n, up=1.0, hi=0.95, mid=0.86, lo=0.76, down=0.7)))
        t = noise.noise(V((x * 0.05, s * 0.04, kn)))
        col = C.mixc(MAUVE, MAUVE2, 0.5 + 0.5 * t)
        if s > H - 6 or n.z > 0.6:
            col = C.mixc(col, GRASS, 0.55 if n.z > 0.6 else 0.35 * C.ss(H - 6, H - 1, s))
        k = C.shade_facet(n)
        if w.crack_near(x, s) < 0.7:
            k *= 0.76
        k *= 0.72 + 0.28 * C.ss(-3.0, 30.0, s)
        return (0, C.mul(col, k))
    rz = math.pi / 2 if side < 0 else -math.pi / 2
    L.obj(root, "ravine_wall_%s" % ("w" if side < 0 else "e"), w.build_bm(), [mw, mt], fn, tile=7.0, rot_z=rz,
          loc=(side * BASE_X, 0, -DEPTH), suffix="-col")
    cr = w.crack_ribbons(root, "ravine_wall_%s_cracks" % ("w" if side < 0 else "e"), mk, col=(0.30, 0.22, 0.26))
    if cr is not None:
        cr.data.transform(Matrix.Translation(V((side * BASE_X, 0, -DEPTH))) @ Matrix.Rotation(rz, 4, 'Z'))


wall(-1)
wall(1)

# ------------------------------------------------------------------ yarık dibi: dar dere + çakıl
ZB = -DEPTH
X0, X1, Y0, Y1, ST = -BASE_X - 4, BASE_X + 4, -50.0, 50.0, 2.0
cxr = lambda y: 5.0 * math.sin(y * 0.04 + 1.0)


def zf(x, y):
    u = abs(x - cxr(y)) / 6.0
    z = ZB - 1.2 * (1 - C.ss(0.5, 1.0, u)) if u < 1 else ZB + 0.25 + 2.0 * C.ss(1.0, 5.0, u)
    return z + 0.25 * noise.noise(V((x * 0.12, y * 0.12, 5.0)))
nx, ny = int((X1 - X0) / ST), int((Y1 - Y0) / ST)
bm = bmesh.new()
G = [[bm.verts.new((X0 + i * ST, Y0 + j * ST, zf(X0 + i * ST, Y0 + j * ST))) for i in range(nx + 1)] for j in range(ny + 1)]
wet = []
WLB = ZB - 0.15
for j in range(ny):
    for i in range(nx):
        f = bm.faces.new((G[j][i], G[j][i + 1], G[j + 1][i + 1], G[j + 1][i]))
        if min(v.co.z for v in f.verts) < WLB:
            wet.append((i, j))
L.obj(root, "ravine_floor", bm, [M.bed, M.dirt_wet, M.pebble],
      lambda c, n: (0 if c.z < WLB - 0.1 else (1 if c.z < WLB + 0.5 else 2), (1, 1, 1)), tile=4.0, suffix="-col")
bm = bmesh.new(); uvl = bm.loops.layers.uv.new("UVMap")
vm = {}


def VV(i, j):
    if (i, j) not in vm:
        vm[(i, j)] = bm.verts.new((X0 + i * ST, Y0 + j * ST, WLB))
    return vm[(i, j)]
for (i, j) in wet:
    f = bm.faces.new((VV(i, j), VV(i + 1, j), VV(i + 1, j + 1), VV(i, j + 1)))
    for l in f.loops:
        l[uvl].uv = (l.vert.co.x / 8.0, -l.vert.co.y / 8.0)
me = bpy.data.meshes.new("ravine_stream"); bm.to_mesh(me); bm.free()
me.materials.append(M.stream())
K._link(bpy.data.objects.new("ravine_stream", me), root)
rnd = random.Random(4)
for i in range(18):
    y = rnd.uniform(-46, 46); x = cxr(y) + rnd.uniform(-16, 16); sz = rnd.uniform(1.0, 3.5)
    N.rock_obj(root, "stone%d" % i, (sz * 1.3, sz, sz * 0.7), 500 + i, (x, y, zf(x, y)), rnd.uniform(0, 6.28),
               M.boulder, M.moss, tile=sz * 1.5, sink=0.3)
# sis: yarığın orta derinliğinde yatay katman (kaynak isteği: yarıkta sis)
mists = []
for i, (y, z) in enumerate(((-36, -40), (-10, -46), (14, -38), (38, -44), (0, -60))):
    mists.append(W.mist(root, M, "mist%d" % i, (cxr(y), y, z), 30.0, 16.0, 8.0, 3.5, n=3, seed=40 + i))
L.soft_mist(M, mists, 0.18)

# ------------------------------------------------------------------ köprü
wood = K.mat_tex("M_lm_tc_wood", "M_wood", tint=(0.86, 0.46, 0.34))
wood_dk = K.mat_tex("M_lm_tc_wood_dark", "M_wood", tint=(0.52, 0.30, 0.26))
plank = K.mat_tex("M_lm_tc_plank", "M_wood_light", tint=(0.92, 0.62, 0.46))
rope = K.mat("M_lm_tc_rope", (0.62, 0.50, 0.36), rough=0.95)
stone = K.mat_tex("M_lm_tc_stone", "M_stone", tint=(0.86, 0.82, 0.78))


def zdk(x):
    return RISE * (1 - (x / HL) ** 2)


def slope(x):
    return -2 * RISE * x / HL ** 2


parts = {"stringer": bmesh.new(), "plank": bmesh.new(), "rail": bmesh.new(), "rope": bmesh.new()}
xs = [-HL + 2 * HL * i / 60 for i in range(61)]
for sy in (-1, 1):
    for i in range(len(xs) - 1):
        a, b = xs[i], xs[i + 1]
        L.seg_box(parts["stringer"], (a, sy * HW, zdk(a) - 0.35), (b, sy * HW, zdk(b) - 0.35), 0.32, 0.7)
rnd = random.Random(12)
NP = int(2 * HL / 0.34)
for i in range(NP):
    x = -HL + (i + 0.5) * 2 * HL / NP
    if 4 < i < NP - 4 and rnd.random() < 0.05:
        continue                                   # eksik kalas (kaynak isteği: aralıklı kalaslar)
    a = math.atan(slope(x))
    L.box_bm(parts["plank"], (x, rnd.uniform(-0.05, 0.05), zdk(x) + 0.03), (0.26, 2 * HW + 0.35, 0.07), rot=(0, -a, rnd.uniform(-0.02, 0.02)))
for k in range(31):                                 # alt traversa (askı noktaları)
    x = -HL + 4.0 * k
    a = math.atan(slope(x))
    L.box_bm(parts["stringer"], (x, 0, zdk(x) - 0.75), (0.26, 2 * HW + 0.9, 0.3), rot=(0, -a, 0))
# korkuluk: sık dikme + üst ve orta tutamak (kaynak: sık parmaklıklı alçak korkuluk)
for sy in (-1, 1):
    x = -HL
    while x <= HL + 1e-6:
        L.box_bm(parts["rail"], (x, sy * (HW + 0.05), zdk(x) + 0.55), (0.09, 0.09, 1.1))
        x += 1.0
    for i in range(len(xs) - 1):
        a, b = xs[i], xs[i + 1]
        L.seg_box(parts["rail"], (a, sy * (HW + 0.05), zdk(a) + 1.12), (b, sy * (HW + 0.05), zdk(b) + 1.12), 0.14, 0.1)
        L.seg_box(parts["rail"], (a, sy * (HW + 0.05), zdk(a) + 0.55), (b, sy * (HW + 0.05), zdk(b) + 0.55), 0.07, 0.07)
# askılar: düz halattan traversa uçlarına
YC = HW + 0.45
for sy in (-1, 1):
    for k in range(1, 30):
        x = -HL + 4.0 * k
        L.tube(parts["rope"], [(x, sy * YC, ZC), (x, sy * (HW + 0.4), zdk(x) - 0.75)], 0.05, segs=5, cap=False)
moving = []
for key, mat in (("stringer", wood_dk), ("plank", plank), ("rail", wood), ("rope", rope)):
    moving.append(L.obj(root, "deck_" + key, parts[key], [mat], None, tile=2.0))

# taşıyıcı halatlar (iki kat, düz) + kule direkleri + gergi + ankraj (statik)
XP = HL + 3.0
bs = bmesh.new(); br = bmesh.new(); bst = bmesh.new()
for sy in (-1, 1):
    for zz, r in ((ZC, 0.14), (ZC - 2.6, 0.10)):
        L.tube(br, [(-XP, sy * YC, zz), (XP, sy * YC, zz)], r, segs=8)
for sx in (-1, 1):
    xp = sx * XP
    for sy in (-1, 1):
        L.box_bm(bs, (xp, sy * YC, ZC / 2 + 0.6), (0.7, 0.7, ZC + 2.4))
        L.box_bm(bst, (xp, sy * YC, 0.2), (1.8, 1.8, 1.6))
        # payanda (dışa)
        L.seg_box(bs, (xp, sy * YC, ZC * 0.55), (xp + sx * 3.2, sy * YC, 0.4), 0.45, 0.45)
        # gergi halatı -> ankraj
        xa = xp + sx * 16.0
        L.tube(br, [(xp, sy * YC, ZC + 0.4), (xa, sy * (YC + 1.0), 1.0)], 0.12, segs=8)
        L.tube(br, [(xp, sy * YC, ZC - 2.2), (xa, sy * (YC + 1.0), 0.8)], 0.09, segs=6)
        L.box_bm(bst, (xa + sx * 0.6, sy * (YC + 1.0), 0.3), (2.4, 2.0, 1.8))
        L.tube(bs, [(xa, sy * (YC + 1.0) - 0.5, 1.3), (xa, sy * (YC + 1.0) + 0.5, 1.3)], 0.18, segs=8)   # kazık
    for zz in (ZC + 1.2, ZC - 3.8, 5.0):
        L.box_bm(bs, (xp, 0, zz), (0.5, 2 * YC + 0.9, 0.55))
    # köprü başı: taş platform (tabliye ucu oturur) + basamak yok, düz giriş
    L.box_bm(bst, (sx * (HL + 2.5), 0, -1.2), (6.0, 2 * HW + 3.0, 2.6))
    L.box_bm(bst, (sx * (HL - 0.8), 0, -6.0), (2.0, 2 * HW + 2.0, 10.0))
L.obj(root, "towers", bs, [wood], None, tile=2.0, suffix="-col")
L.obj(root, "cables", br, [rope], None, tile=1.0)
L.obj(root, "anchors", bst, [stone], None, tile=2.4, suffix="-col")

# yürüme şeridi + korkuluk duvarı (statik çarpışma)
bm = bmesh.new()
xc = [-HL - 2 + (2 * HL + 4) * i / 80 for i in range(81)]
L.arch_solid(bm, xc, lambda x: (zdk(max(-HL, min(HL, x))) if abs(x) <= HL else 0.0) - 0.3,
             lambda x: (zdk(max(-HL, min(HL, x))) if abs(x) <= HL else 0.0) + 0.07, -HW - 0.1, HW + 0.1)
me = bpy.data.meshes.new("deck_walk"); bm.to_mesh(me); bm.free()
K._link(bpy.data.objects.new("deck_walk-colonly", me), root)
for sy in (-1, 1):
    bm = bmesh.new()
    L.arch_solid(bm, xs, lambda x: zdk(x), lambda x: zdk(x) + 1.15, sy * (HW + 0.0), sy * (HW + 0.12))
    me = bpy.data.meshes.new("rail_wall%d" % sy); bm.to_mesh(me); bm.free()
    K._link(bpy.data.objects.new("rail_wall%d-colonly" % sy, me), root)

# ------------------------------------------------------------------ salınım
an = KK.Anim(root, NAME)
an.bone("swing", (-HL, 0, ZC), (HL, 0, ZC), roll=(0, 0, 1))
for o in moving:
    an.weights(o, lambda co: {"swing": max(0.0, min(1.0, (HL - abs(co.x)) / 25.0))})


def pose(f, ph, out):
    out["swing"] = (0.0, math.radians(1.6) * math.sin(ph) + math.radians(0.35) * math.sin(2 * ph + 1.0), 0.0)
an.pose(pose)
an.build()

L.finish(root, NAME, M, views=((0, 4), (32, 20), (75, 35)), ground=-72.0, anim=True,
         closeups=(("below", (0, 0, 4.0), (6.0, -62.0, -42.0), 28),
                   ("deck", (-20, 0, 5.0), (-28.0, -9.0, 4.0), 30),
                   ("tower", (HL + 3, 0, 7.0), (14.0, -18.0, 4.0), 35)))
