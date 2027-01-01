"""Kannabi Köprüsü (lm_kannabi_bridge) — 01_HARITA §5 Çimen (22.5,25.3): 80 m geniş, 60 m derin yarığın üstünde tek açıklıklı
taş kemer köprü + yarık duvarı kesiti (yar kiti FacetWall) + dipte dere ve sis.
Kaynak: refs/landmarks/kannabi_bridge/Kannabi_Bridge.PNG (ormandan bakış: açık krem kesme taş, tek büyük kemer yarığın iki
duvarından doğar, düz geniş tabliye, iki yanda kalın kırmızı / pembe korkuluk duvarı; yarık duvarı kahverengi dikey sütunlu
kaya, üstü orman), Kannabi_Bridge_Destroyed.png (yakın: kalın blok örgülü kemer alnı, iki sıra yuvarlak demir perçin başı,
korkuluğun üstü kırmızı kapak taşı, yarık dibinde açık gri sütun kayalar ve su).
Mantık: kemer ayakları yarık duvarının içine oturur (yaslanma), tabliye iki kıyıda mesnet bloğu ile zemine bağlanır (köprü
başı), dipteki dere -Y'ye akar, serpinti yok -> durgun sis tabakası. Çarpışma: duvarlar, köprü, korkuluk, dip (-col).
Yön: köprü X boyunca, yarık Y boyunca. Orijin: köprü ortası tabliye yüzü (z=0); yarık dibi z=-60.
  blender -b --python lm_kannabi_bridge.py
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
import _lm_kit as L

V = Vector
NAME = "lm_kannabi_bridge"
K.reset()
root = K.root(NAME)
M = W.Mats()
DEPTH = 60.0
BASE_X = 32.0          # duvar dibi ön yüzü
LEAN = 0.135           # yukarı doğru geri yatma -> tepede ~40
BROWN = (0.96, 0.80, 0.62); BROWN2 = (0.88, 0.70, 0.54); OCHRE = (1.0, 0.88, 0.66)
GRASS = (0.56, 0.72, 0.40); SOIL = (0.66, 0.54, 0.40)
mw = F.tex_vc_mat("M_lm_kb_cliff", "flora_rock_streak", (1, 1, 1), normal=False)
mt = F.tex_vc_mat("M_lm_kb_cliff_top", "flora_rock", (1, 1, 1), normal=False)
mk = F.vc_only_mat("M_lm_kb_crack", (1, 1, 1))


def wall_front_x(side, z):
    return side * (BASE_X + LEAN * (z + DEPTH))


def wall(side):
    Wd, H, D = 110.0, DEPTH, 40.0
    rnd = random.Random(70 + side)
    w = C.FacetWall(Wd, H, D, seed=3, vseed=5 + side, dx=1.4, ds=1.6, edge=0.6, lip_h=5.0, lip_d=2.5)
    w.top_rows = [(3.0, 0.2), (9.0, 0.35), (16.0, 0.45)]
    w.back_rise = 0.5
    # kaynak: dikey sütunlu kaya -> uzun dar hücreler (x'te sık, s'de seyrek)
    cells = C.scatter_cells(rnd, -Wd / 2 - 5, Wd / 2 + 5, -3.0, H, 4.5, 22.0)
    ff = C.facet_field([(cx, cs, rnd.uniform(-1.4, 1.4), rnd.uniform(-0.6, 0.6), rnd.uniform(-0.02, 0.02)) for cx, cs in cells], 0.05, kz=0.03)
    w.dep_sh = w.dep_var = lambda x, s: LEAN * (s + 3.0) + 0.9 * ff(x, s)
    kn = rnd.uniform(0, 40)
    w.warp_var = lambda x, s: 0.5 * noise.noise(V((x * 0.04, s * 0.03, kn)))
    w.top_var = w.top_sh = lambda x: H + 0.8 * noise.noise(V((x * 0.03, kn, 0.2)))
    for i in range(7):
        w.cracks.append(dict(pts=C.crack_path(rnd, rnd.uniform(-48, 48), rnd.uniform(-2, 10), rnd.uniform(25, 50), rnd.uniform(82, 98), jag=6),
                             w=1.0, dep=1.6, rw=0.25))

    def fn(c, n):
        reg, x, s = w.param(c)
        if reg in ("top", "back"):
            return (1, C.mul(GRASS if n.z > 0.6 else SOIL, C.shade(n, up=1.0, hi=0.95, mid=0.86, lo=0.76, down=0.7)))
        t = noise.noise(V((x * 0.09, s * 0.012, kn)))
        col = C.mixc(BROWN, BROWN2, 0.5 + 0.5 * t)
        col = C.mixc(col, OCHRE, max(0.0, noise.noise(V((x * 0.03, s * 0.03, kn + 4)))) * 0.7)
        if s > H - 7:
            col = C.mixc(col, (0.58, 0.62, 0.44), C.ss(H - 7, H - 1, s) * 0.6)        # tepe kenarında yosun / kök
        if n.z > 0.6:
            col = C.mixc(col, GRASS, 0.6)
        k = C.shade_facet(n)
        if w.crack_near(x, s) < 0.7:
            k *= 0.76
        k *= 0.74 + 0.26 * C.ss(-3.0, 25.0, s)                                         # dipte karanlık (derin yarık)
        return (0, C.mul(col, k))
    rz = math.pi / 2 if side < 0 else -math.pi / 2
    o = L.obj(root, "ravine_wall_%s" % ("w" if side < 0 else "e"), w.build_bm(), [mw, mt], fn, tile=7.0, rot_z=rz,
              loc=(side * BASE_X, 0, -DEPTH), suffix="-col")
    cr = w.crack_ribbons(root, "ravine_wall_%s_cracks" % ("w" if side < 0 else "e"), mk, col=(0.30, 0.22, 0.16))
    if cr is not None:
        cr.data.transform(Matrix.Translation(V((side * BASE_X, 0, -DEPTH))) @ Matrix.Rotation(rz, 4, 'Z'))
    return w


wall(-1)
wall(1)

# ------------------------------------------------------------------ yarık dibi: dere + çakıl + sütun kayalar
ZB = -DEPTH
X0, X1, Y0, Y1, ST = -36.0, 36.0, -55.0, 55.0, 1.5
cxr = lambda y: 4.0 * math.sin(y * 0.05)


def zf(x, y):
    u = abs(x - cxr(y)) / 7.0
    z = ZB - 1.4 * (1 - C.ss(0.5, 1.0, u)) if u < 1 else ZB + 0.25 + 1.4 * C.ss(1.0, 3.0, u)
    return z + 0.18 * noise.noise(V((x * 0.15, y * 0.15, 2.0)))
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
      lambda c, n: (0 if c.z < WLB - 0.1 else (1 if c.z < WLB + 0.4 else 2), (1, 1, 1)), tile=4.0, suffix="-col")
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

# kaynak (yıkık köprü karesi): dipte açık gri, düz tepeli sütun kayalar
pale = F.tex_vc_mat("M_lm_kb_pillar", "flora_rock", (1, 1, 1), normal=False)
rnd = random.Random(9)
pfn = L.stone_fn((0.90, 0.88, 0.84), (0.66, 0.70, 0.52), moss_dot=0.8, var=0.1)
for i in range(16):
    y = rnd.uniform(-50, 50)
    x = cxr(y) + rnd.choice((-1, 1)) * rnd.uniform(5.0, 20.0)
    h = rnd.uniform(3.0, 13.0)
    L.obj(root, "pillar%d" % i, C.spire_bm(rnd.uniform(1.6, 3.4), h, 200 + i, segs=6, rings=3, flat_top=0.4, chips=2, bury=2.0),
          [pale], pfn, tile=3.0, rot_z=rnd.uniform(0, 6.28), loc=(x, y, zf(x, y)), suffix="-col")
for i in range(26):
    y = rnd.uniform(-52, 52)
    x = cxr(y) + rnd.uniform(-24, 24)
    sz = rnd.uniform(0.8, 3.0)
    N.rock_obj(root, "stone%d" % i, (sz * 1.3, sz, sz * 0.7), 400 + i, (x, y, zf(x, y)), rnd.uniform(0, 6.28),
               M.boulder if zf(x, y) < WLB + 0.3 else M.boulder_dry, M.moss, tile=sz * 1.5, sink=0.3)
# sis: yarık dibinde yatay katman (dere boyunca), yükselen buğu
mists = []
for i, y in enumerate((-34, 0, 34)):
    mists.append(W.mist(root, M, "mist%d" % i, (cxr(y), y, ZB + 2.0), 26.0, 20.0, 6.0, 3.0, n=3, seed=20 + i))
L.soft_mist(M, mists, 0.2)

# ------------------------------------------------------------------ köprü
stone = K.mat_tex("M_lm_kb_stone", "M_stone", tint=(1.0, 0.95, 0.84))
ring_m = K.mat_tex("M_lm_kb_voussoir", "M_stone", tint=(0.90, 0.86, 0.78))
red = K.mat_tex("M_lm_kb_parapet", "M_stone", tint=(0.86, 0.40, 0.42))
pave = K.mat_tex("M_lm_kb_deck", "ground_paving", tint=(0.96, 0.92, 0.84))
iron = K.mat("M_lm_kb_iron", (0.24, 0.22, 0.24), rough=0.6, metal=0.5)
HWD = 5.5               # tabliye yarı genişliği
ZS = -33.0              # kemer doğuş kotu
XS = BASE_X + LEAN * (ZS + DEPTH) + 1.0      # doğuş noktası duvarın içinde
RISE = 25.0
XE = 62.0               # köprü başı ucu


def zi(x):
    u = abs(x) / XS
    return ZS - 10.0 if u >= 1 else ZS + RISE * math.sqrt(1 - u * u)


def zd(x):
    return 0.0 if abs(x) < 44 else 0.45 * C.ss(44.0, 62.0, abs(x))


def ztop(x):
    return zd(x) - 0.25
xs = [-XE + 2 * XE * i / 120 for i in range(121)] + [s * XS * (1 - 0.002) for s in (-1, 1)]
xs = sorted(set(round(x, 3) for x in xs))
bm = bmesh.new()
L.arch_solid(bm, xs, lambda x: zi(x) if abs(x) < 42 else -14.0, ztop, -HWD + 0.25, HWD - 0.25)
# köprü başı: kıyıda zemine gömülü mesnet bloğu
for s in (-1, 1):
    L.box_bm(bm, (s * 53.0, 0, -5.5), (18.0, 2 * HWD + 1.0, 10.5))
L.obj(root, "bridge_body", bm, [stone], None, tile=6.0, suffix="-col")
# kemer taşı bandı (alın yüzünden hafif taşan voussoir halkası)
bm = bmesh.new()
xa = [x for x in xs if abs(x) < XS]
for sy in (-1, 1):
    L.arch_solid(bm, xa, lambda x: zi(x) - 0.05, lambda x: zi(x) + 2.6, sy * (HWD - 0.3), sy * (HWD + 0.1))
L.obj(root, "arch_ring", bm, [ring_m], None, tile=4.0)
# demir perçin başları (iki sıra)
bm = bmesh.new()
for sy in (-1, 1):
    for zz in (-1.6, -5.4):
        x = -44.0
        while x <= 44.0:
            if zi(x) + 2.6 < zz - 0.6:
                g = bmesh.ops.create_icosphere(bm, subdivisions=1, radius=0.42)
                bmesh.ops.scale(bm, vec=(1, 0.55, 1), verts=g["verts"])
                bmesh.ops.translate(bm, vec=(x, sy * (HWD - 0.18), zz), verts=g["verts"])
            x += 4.0
L.obj(root, "rivets", bm, [iron], None)
# tabliye kaplaması + kırmızı korkuluk duvarı + kapak taşı
bm = bmesh.new()
L.arch_solid(bm, xs, lambda x: ztop(x) - 0.01, zd, -HWD + 0.9, HWD - 0.9)
L.obj(root, "deck", bm, [pave], None, tile=3.0, suffix="-col")
bm = bmesh.new(); bm2 = bmesh.new()
for sy in (-1, 1):
    L.arch_solid(bm, xs, lambda x: ztop(x) - 0.5, lambda x: zd(x) + 1.05, sy * (HWD - 0.9), sy * HWD + sy * 0.12)
    L.arch_solid(bm2, xs, lambda x: zd(x) + 1.05, lambda x: zd(x) + 1.35, sy * (HWD - 1.0), sy * HWD + sy * 0.22)
L.obj(root, "parapet", bm, [red], None, tile=3.5, suffix="-col")
L.obj(root, "parapet_cap", bm2, [K.mat_tex("M_lm_kb_cap", "M_stone", tint=(0.96, 0.62, 0.66))], None, tile=2.0)
L.finish(root, NAME, M, views=((0, 6), (35, 22), (70, 40)), ground=-62.0,
         closeups=(("arch", (0, 0, -15.0), (55.0, -75.0, -8.0), 30),
                   ("deck", (0, 0, 0.5), (-8.0, -14.0, 4.0), 30),
                   ("floor", (0, -10, -55.0), (20.0, -50.0, 8.0), 30)))
