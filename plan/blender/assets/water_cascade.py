"""Dere çağlayanı: 12 m boyunca 4 kaya basamağından (her biri ~0,6 m) inen basamaklı akıntı; toplam düşüş 2,4 m.
Kesit iki uçta stream_rocks ile aynı (su yarı genişliği ~1,45 m, yatak -0,42, su -0,12; üst uç z=0 kıyı, alt uç 2,4 m
aşağıda) -> dere modülleri arasına eklenir. Akış +Y. Kaynak: Naruto animesi orman dereleri (turkuaz sığ havuzlar, basamak
dudağından dökülen beyaz kısa perdeler, dibinde köpük, yosunlu ıslak kayalar).
Mantık: her basamakta su dudaktan taşar (perde yatak basamağından ayrılır, alttaki havuza düşer), düştüğü yerde köpük,
havuz suyu bir sonraki dudağa akar; dudak kayaları akışı böler; kıyı yamacı basamaklar boyunca düzgün iner.
Çarpışma: yatak / kıyı zemini + kayalar (-col); su çarpışmasız.
  blender -b --python water_cascade.py
"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import bpy, bmesh
from mathutils import Vector, noise
import asset_kit as K
import _nature as N
import _water_kit as W

NAME = "water_cascade"
LEN = 12.0
STEPS = [2.0, 5.0, 8.0, 10.6]      # basamak dudağı (y)
DROP = 0.6
EDGE = 0.35                         # basamak yüzünün y genişliği
rnd = random.Random(5)
K.reset()
root = K.root(NAME)
M = W.Mats()
cx = lambda y: 0.25 * math.sin(y * 0.5) * W.ss(0, 2.0, y) * W.ss(0, 2.0, LEN - y)   # hafif kıvrım, uçlarda düz


def L(y):
    """Yatak taban düzeyi: basamaklı."""
    z = 0.0
    for yk in STEPS:
        z -= DROP * W.ss(yk, yk + EDGE, y)
    return z


def B(y):
    """Kıyı üst düzeyi: düzgün iner, uçlarda düz (dere modülleriyle birleşir)."""
    t = W.ss(1.0, LEN - 1.0, y)
    return -DROP * len(STEPS) * t


def bed_rel(d):
    if d < 0.95:
        return -0.42
    if d < 1.75:
        t = (d - 0.95) / 0.8
        return -0.42 + 0.42 * (3 * t * t - 2 * t ** 3)
    return 0.0


def zf(x, y):
    d = abs(x - cx(y))
    k = W.ss(1.75, 3.2, d)
    base = L(y) * (1 - k) + B(y) * k
    z = base + bed_rel(d)
    f = W.ss(0, 1.5, y) * W.ss(0, 1.5, LEN - y)
    z += f * (0.05 * noise.noise(Vector((x * 1.3, y * 1.3, 3))) + (0.15 * noise.noise(Vector((x * 0.4, y * 0.4, 5))) if d > 2.2 else 0))
    return z


# ---------------------------------------------------------------- yatak + kıyı
bm = bmesh.new()
XS = [-4.0 + 0.25 * i for i in range(33)]
YS = []
y = 0.0
while y < LEN - 1e-6:
    YS.append(y)
    y += 0.09 if any(yk - 0.1 <= y <= yk + EDGE + 0.1 for yk in STEPS) else 0.3
YS.append(LEN)
G = [[bm.verts.new((x, yy, zf(x, yy))) for x in XS] for yy in YS]
for j in range(len(YS) - 1):
    for i in range(len(XS) - 1):
        f = bm.faces.new((G[j][i], G[j][i + 1], G[j + 1][i + 1], G[j + 1][i]))
bm.normal_update()
for f in bm.faces:
    c = f.calc_center_median(); d = abs(c.x - cx(c.y))
    if f.normal.z < 0.55 and d < 1.6:
        f.material_index = 1          # basamak yüzü: ıslak kaya
    elif d < 1.25:
        f.material_index = 0          # yatak çakılı
    elif d < 1.75:
        f.material_index = 2          # ıslak kıyı toprağı
    elif d < 2.3:
        f.material_index = 3          # toprak
    else:
        f.material_index = 4          # çim
W.box_uv(bm, 1.5)
me = bpy.data.meshes.new("bed"); bm.to_mesh(me); bm.free()
for m in (M.bed, M.wet, M.dirt_wet, M.dirt, M.grass):
    me.materials.append(m)
K._link(bpy.data.objects.new("cascade_bed-col", me), root)

# ---------------------------------------------------------------- su: havuzlar düz, dudaktan sonra parabolik dökülme
WZ = -0.12
FALL = 0.45                          # dökülmenin y uzunluğu (yatak yüzünden uzağa atılır)


def wz(y):
    z = WZ
    for yk in STEPS:
        if y > yk:
            t = min(1.0, (y - yk) / FALL)
            z -= DROP * t * t
    return z


wy = []
y = 0.0
while y < LEN - 1e-6:
    wy.append(y)
    y += 0.06 if any(yk - 0.05 <= y <= yk + FALL + 0.05 for yk in STEPS) else 0.3
wy.append(LEN)
bm = bmesh.new(); uvl = bm.loops.layers.uv.new("UVMap")
NXW = 12
rows = []
arc = [0.0]
for j, yy in enumerate(wy):
    if j:
        arc.append(arc[-1] + math.hypot(yy - wy[j - 1], wz(yy) - wz(wy[j - 1])))
    hw = 1.42
    rows.append([bm.verts.new((cx(yy) - hw + 2 * hw * i / NXW, yy, wz(yy))) for i in range(NXW + 1)])
m_stream = M.stream(); m_sheet = M.sheet()
for j in range(len(wy) - 1):
    steep = abs(wz(wy[j + 1]) - wz(wy[j])) / max(1e-4, wy[j + 1] - wy[j]) > 0.6
    for i in range(NXW):
        f = bm.faces.new((rows[j][i], rows[j][i + 1], rows[j + 1][i + 1], rows[j + 1][i]))
        f.material_index = 1 if steep else 0
        tile = 1.4 if steep else 3.0
        for l, jj in zip(f.loops, (j, j, j + 1, j + 1)):
            l[uvl].uv = (l.vert.co.x / (0.7 if steep else 3.0), arc[jj] / tile)
me = bpy.data.meshes.new("water"); bm.to_mesh(me); bm.free()
me.materials.append(m_stream); me.materials.append(m_sheet)
for p in me.polygons:
    p.use_smooth = True
K._link(bpy.data.objects.new("cascade_water", me), root)

# dökülmenin önünde hızlı beyaz çizgi katmanı + dibinde köpük
bm = bmesh.new(); uvl = bm.loops.layers.uv.new("UVMap")
for k, yk in enumerate(STEPS):
    n = 8
    prev = None
    for jj in range(n + 1):
        t = jj / n
        yy = yk + FALL * t
        z = wz(yy) + 0.03
        r = [bm.verts.new((cx(yy) - 1.35 + 2.7 * i / 6, yy - 0.02, z)) for i in range(7)]
        if prev:
            for i in range(6):
                f = bm.faces.new((prev[i], prev[i + 1], r[i + 1], r[i]))
                for l, (ii, tt) in zip(f.loops, ((i, t - 1 / n), (i + 1, t - 1 / n), (i + 1, t), (i, t))):
                    l[uvl].uv = (ii * 2.7 / 6 / 0.7 + k * 0.3, tt * 0.75 / 1.4)
        prev = r
me = bpy.data.meshes.new("streak"); bm.to_mesh(me); bm.free()
me.materials.append(M.streak())
K._link(bpy.data.objects.new("cascade_streak", me), root)
for k, yk in enumerate(STEPS):
    yf = yk + FALL + 0.25
    W.foam_ring(root, M, "foam%d" % k, (cx(yf), yf, 0), 1.25, 0.55, wz(yf), 0.35, n_ang=20, seed=k)

# ---------------------------------------------------------------- kayalar: dudak kayaları (akışı böler) + kıyı kayaları
k = 0
for yk in STEPS:
    for sx in rnd.sample([-1.15, -0.45, 0.4, 1.1], 2):
        x = cx(yk) + sx + rnd.uniform(-0.1, 0.1)
        sz = rnd.uniform(0.45, 0.75)
        N.rock_obj(root, "lip_rock%d" % k, (sz * 1.2, sz, sz * 0.9), 50 + k, (x, yk - 0.15, L(yk - 0.2) - 0.22), rnd.uniform(0, 6.28),
                   M.boulder, M.moss, tile=sz * 1.5, sink=0.25, moss_dot=0.7)
        k += 1
for i in range(7):
    yy = rnd.uniform(0.8, LEN - 0.8)
    sg = 1 if i % 2 else -1
    x = cx(yy) + sg * rnd.uniform(1.6, 2.4)
    sz = rnd.uniform(0.8, 1.6)
    N.rock_obj(root, "bank_rock%d" % i, (sz * 1.3, sz, sz * 0.85), 70 + i, (x, yy, zf(x, yy)), rnd.uniform(0, 6.28),
               M.boulder_dry, M.moss, tile=sz * 1.5, sink=0.25, moss_dot=0.62)
W.lower_preview_ground(-3.2)
W.export_loop(root, NAME, M, closeups=(("close", (0, 6.0, -1.0), (3.5, -2.5, 1.8), 35),))
