"""Göl / kanal su yüzeyi parçası (Kiri; rıhtım, iskele, pazar, köprü altına döşenir): 10 x 10 m, 40 x 40 ızgara,
anime suyu turkuaz-gri yarı saydam (malzeme adı M_water -> oyunun su shader'ına eşlenebilir). Yavaş dalga: 6 x 6 kemik
ızgarası, dalga boyları parça boyuna tam sayı bölünür -> karşılıklı kenarlar her karede aynı yükseklikte (döşenince dikiş
yok) ve 4 sn'de kusursuz döngü. -Y kenarı kıyı: dalgalı iç kenarlı köpük çizgisi kıyıya vurup çekilir; yüzeyde
dalgayla birlikte inip kalkan köpük lekeleri. Çarpışma yok (su; oyunda yüzme / su üstünde yürüme kendi sistemiyle).
Kaynak: köyler/Current_Kirigakure.webp + refs/kiri/Land_of_Water_Island.png (gri-turkuaz sisli göl, kıyıda beyaz köpük),
DUNYA_PLANI §4.5 (gri-mavi ışık). Orijin = parça merkezi, su seviyesi z=0.
"""
import sys, os, math, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh
import asset_kit as K
import _prop_anim as A
import _pass_helpers as PH
import _kiri_kit as KK
from mathutils import Vector, noise

NAME = "kiri_water_surface_tile"
K.reset()
root = K.root(NAME)
p = KK.pal()
an = KK.Anim(root, NAME)
L = 10.0
NG = 40
m_w = K.mat("M_water", (0.40, 0.63, 0.66), rough=0.08)
m_w.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = 0.82
m_w.surface_render_method = 'BLENDED'
m_w.use_backface_culling = False
m_foam = K.mat("M_water_foam", (0.94, 0.97, 0.98), rough=0.4)
# ---------------- yüzey ızgarası
bm = bmesh.new()
vs = [[bm.verts.new((-L / 2 + L * i / NG, -L / 2 + L * j / NG, 0.0)) for i in range(NG + 1)] for j in range(NG + 1)]
for j in range(NG):
    for i in range(NG):
        bm.faces.new([vs[j][i], vs[j][i + 1], vs[j + 1][i + 1], vs[j + 1][i]])
surf = K.mesh_obj(root, "water", bm, m_w, smooth=True)
# ---------------- dalga kemikleri (6 x 6, kenarlar dahil)
NB = 5
grid = {}
for j in range(NB + 1):
    for i in range(NB + 1):
        bn = "w%d_%d" % (i, j)
        an.rigid(bn, (-L / 2 + L * i / NB, -L / 2 + L * j / NB, 0.0), [])
        grid[(i, j)] = bn
def bil(q):
    u = (q.x + L / 2) / L * NB; v = (q.y + L / 2) / L * NB
    i0 = min(int(math.floor(u)), NB - 1); j0 = min(int(math.floor(v)), NB - 1)
    fu = u - i0; fv = v - j0
    out = {}
    for di, wu in ((0, 1 - fu), (1, fu)):
        for dj, wv in ((0, 1 - fv), (1, fv)):
            w = wu * wv
            if w > 1e-4:
                out[grid[(i0 + di, j0 + dj)]] = out.get(grid[(i0 + di, j0 + dj)], 0) + w
    return out
an.weights(surf, bil)
WAVES = [(0.07, 1, 0, 1, 0.0), (0.05, 0, 1, 2, 1.1), (0.035, 1, 1, 1, 2.3), (0.025, 2, -1, 3, 0.4)]   # (genlik, kx, ky, k zaman, faz)
def height(x, y, ph):
    h = 0.0
    for a, kx, ky, kt, f in WAVES:
        h += a * math.sin(2 * math.pi * (kx * (x + L / 2) + ky * (y + L / 2)) / L - kt * ph + f)
    return h
def pose_w(f, ph, out):
    for (i, j), bn in grid.items():
        x = -L / 2 + L * i / NB; y = -L / 2 + L * j / NB
        out[bn] = {'loc': (0.0, 0.0, height(x, y, ph))}
an.pose(pose_w)
# ---------------- kıyı köpük çizgisi (-Y kenarı): dalgalı iç kenar, kıyıya vurup çekilir
NS = 30
bm = bmesh.new()
outer, inner = [], []
for i in range(NS + 1):
    x = -L / 2 + L * i / NS
    wv = 0.32 + 0.12 * math.sin(i * 1.7) + 0.08 * noise.noise(Vector((i * 0.4, 0.5, 0.2)))
    outer.append(bm.verts.new((x, -L / 2 + 0.02, 0.012)))
    inner.append(bm.verts.new((x, -L / 2 + 0.02 + wv, 0.012)))
for i in range(NS):
    bm.faces.new([outer[i], outer[i + 1], inner[i + 1], inner[i]])
bmesh.ops.solidify(bm, geom=bm.faces[:], thickness=0.01)
foam = K.mesh_obj(root, "shore_foam", bm, m_foam)
# ikinci (geri çekilen) ince köpük çizgisi
bm = bmesh.new()
o2, i2 = [], []
for i in range(NS + 1):
    x = -L / 2 + L * i / NS
    yy = -L / 2 + 0.75 + 0.15 * math.sin(i * 0.9 + 1.0)
    o2.append(bm.verts.new((x, yy, 0.012))); i2.append(bm.verts.new((x, yy + 0.08 + 0.04 * math.sin(i * 2.3), 0.012)))
for i in range(NS):
    bm.faces.new([o2[i], o2[i + 1], i2[i + 1], i2[i]])
bmesh.ops.solidify(bm, geom=bm.faces[:], thickness=0.008)
foam2 = K.mesh_obj(root, "shore_foam2", bm, m_foam)
SB = 5
sb = []
for i in range(SB + 1):
    bn = "sh%d" % i
    an.rigid(bn, (-L / 2 + L * i / SB, -L / 2, 0.0), [])
    sb.append(bn)
def shw(q):
    u = (q.x + L / 2) / L * SB
    i0 = min(int(math.floor(u)), SB - 1); fu = u - i0
    return {sb[i0]: 1 - fu, sb[i0 + 1]: fu}
an.weights(foam, shw)
sb2 = []
for i in range(SB + 1):
    bn = "sk%d" % i
    an.rigid(bn, (-L / 2 + L * i / SB, -L / 2 + 0.75, 0.0), [])
    sb2.append(bn)
an.weights(foam2, lambda q: {sb2[min(int((q.x + L / 2) / L * SB), SB - 1)]: 1 - ((q.x + L / 2) / L * SB - min(int((q.x + L / 2) / L * SB), SB - 1)),
                             sb2[min(int((q.x + L / 2) / L * SB), SB - 1) + 1]: (q.x + L / 2) / L * SB - min(int((q.x + L / 2) / L * SB), SB - 1)})
def pose_s(f, ph, out):
    for i, bn in enumerate(sb):
        x = -L / 2 + L * i / SB
        surge = 0.18 * math.sin(2 * ph + i * 0.0) + 0.05 * math.sin(ph + 2 * math.pi * i / SB)
        out[bn] = {'loc': (0.0, -max(-0.05, surge) * 0.6 + 0.04, height(x, -L / 2, ph))}
    for i, bn in enumerate(sb2):
        x = -L / 2 + L * i / SB
        out[bn] = {'loc': (0.0, 0.35 * math.sin(2 * ph + 1.4), height(x, -L / 2 + 0.75, ph))}
an.pose(pose_s)
# ---------------- yüzen köpük lekeleri (dalgayla iner-kalkar, yavaş sürüklenmez: kendi kemik noktasında)
rnd = random.Random(2)
fl_pts = []
for k in range(10):
    x, y = rnd.uniform(-4.2, 4.2), rnd.uniform(-3.5, 4.2)
    bm = bmesh.new()
    seg = 9
    ring = [bm.verts.new((x + 0.25 * rnd.uniform(0.6, 1.3) * math.cos(2 * math.pi * q / seg), y + 0.16 * rnd.uniform(0.6, 1.3) * math.sin(2 * math.pi * q / seg), 0.015)) for q in range(seg)]
    bm.faces.new(ring)
    bmesh.ops.solidify(bm, geom=bm.faces[:], thickness=0.006)
    o = K.mesh_obj(root, "fleck%d" % k, bm, m_foam)
    bn = "fk%d" % k
    an.rigid(bn, (x, y, 0.0), [o])
    fl_pts.append((bn, x, y, rnd.uniform(0, 6.28)))
def pose_f(f, ph, out):
    for bn, x, y, ph0 in fl_pts:
        out[bn] = {'loc': (0.06 * math.sin(ph + ph0), 0.05 * math.cos(ph + ph0), height(x, y, ph))}
an.pose(pose_f)

PH.ground_at(-1.5)
an.build()
KK.finish(root, NAME, an, view=(20, 30), zoom=0.9, aim=(0, 0, 0))
