"""Noren: dükkân kapısı bez perdesi, rüzgârda dalgalanır (60 FPS, 4 sn kusursuz döngü).
Kaynak: refs/konoha_kat/shop_Dango_Shop.png (lacivert şeritler, beyaz daire + artı amblem, kapı üstü ahşap kiriş),
shop_Ichiraku_Ramen.png (krem şeritler, kirişe asılı çubuk). 4 şerit, 0,44 m, boy 0,78 m, çubuk 2,05 m yükseklikte.
Orijin = kapı eşiği ortası (zemin). Bez kapıdan +Y'ye değil, XZ düzleminde; ön yüz -Y.
Çarpışma yok (bez + kiriş kapı çerçevesine takılır, kapının kendisi binada).
"""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh
import asset_kit as K
import _prop_anim as A
from mathutils import Vector

NAME = "noren_flutter"
N = 240
K.reset()
root = K.root(NAME)
m_cloth = K.mat("M_cloth_navy", (0.20, 0.25, 0.50), rough=0.95)
m_white = K.mat("M_cloth_white", (0.93, 0.92, 0.88), rough=0.95)
m_wood = K.mat("M_wood_dark", (0.36, 0.24, 0.15))
m_rod = K.mat("M_wood_light", (0.62, 0.46, 0.30))
m_iron = K.mat("M_metal_dark", (0.22, 0.22, 0.24), rough=0.5, metal=0.6)

SW, SH, GAP, NS = 0.44, 0.78, 0.015, 4
ROD_Z = 2.05
total = NS * SW + (NS - 1) * GAP
# kapı üstü kiriş + çubuk + iki kanca
K.box(root, "lintel", (0, 0.05, ROD_Z + 0.14), (total + 0.3, 0.14, 0.16), m_wood)
A.pipe(root, "rod", (-total / 2 - 0.08, -0.02, ROD_Z), (total / 2 + 0.08, -0.02, ROD_Z), 0.022, m_rod, segs=10)
for sx in (-1, 1):
    x = sx * (total / 2 + 0.02)
    A.pipe(root, "hook_%d" % sx, (x, 0.0, ROD_Z + 0.07), (x, -0.02, ROD_Z + 0.025), 0.008, m_iron, segs=6)
for sx in (-1, 1):   # çubuk uçlarında topuz
    K.cyl(root, "knob_%d" % sx, (sx * (total / 2 + 0.1), -0.02, ROD_Z), 0.03, 0.04, m_rod, segs=10, axis='X')

rig = A.Rig(root, NAME)
rig.bone("root", (0, 0, ROD_Z), (0, 0, ROD_Z + 0.2), roll_z=(0, -1, 0))
NB = 4   # zincir başına kemik
grids = []
for s in range(NS):
    x0 = -total / 2 + s * (SW + GAP)
    cols = []
    for c, xc in enumerate((x0 + 0.04, x0 + SW - 0.04)):
        cols.append(rig.chain("s%dc%d_" % (s, c), (xc, -0.02, ROD_Z - 0.03), (0, 0, -1), SH, NB, parent="root"))
    grids.append((x0, cols))
rig.done()

def emblem(parent, name, cx, cz, y):
    """Beyaz halka + artı (Dango dükkânı amblemi), bezin iki yüzünde ince kabartma."""
    bm = bmesh.new()
    seg = 20
    for r0, r1 in ((0.085, 0.11),):
        rings = []
        for rr in (r0, r1):
            rings.append([bm.verts.new((cx + rr * math.cos(2 * math.pi * k / seg), y, cz + rr * math.sin(2 * math.pi * k / seg))) for k in range(seg)])
        for a in range(1):
            for k in range(seg):
                bm.faces.new([rings[a][k], rings[a][(k + 1) % seg], rings[a + 1][(k + 1) % seg], rings[a + 1][k]])
    for (w, h) in ((0.15, 0.022), (0.022, 0.15)):
        nx, nz = (6, 1) if w > h else (1, 6)
        vs = [[bm.verts.new((cx - w / 2 + w * i / nx, y, cz - h / 2 + h * j / nz)) for i in range(nx + 1)] for j in range(nz + 1)]
        for j in range(nz):
            for i in range(nx):
                bm.faces.new([vs[j][i], vs[j][i + 1], vs[j + 1][i + 1], vs[j + 1][i]])
    return K.mesh_obj(parent, name, bm, m_white)

for s, (x0, cols) in enumerate(grids):
    o = A.cloth(root, "strip%d" % s, SW, SH, 8, 14, [m_cloth, m_white],
                mat_fn=lambda u, v: 1 if v < 1 / 14 else 0,   # üstte beyaz kılıf bandı (çubuğa geçen kısım)
                origin=(x0 + SW / 2, -0.02, ROD_Z - 0.03), thick=0.006)
    parts = [o]
    for side, y in (("f", -0.031), ("b", -0.009)):
        parts.append(emblem(root, "emb%d%s" % (s, side), x0 + SW / 2, ROD_Z - 0.38, y))
    def fn(p, x0=x0):
        a = (p.x - (x0 + 0.04)) / (SW - 0.08)
        k = (ROD_Z - 0.03 - p.z) / (SH / NB)
        return a, k
    for p in parts:
        rig.bind_grid(p, cols, fn)

def pose(f, ph):
    out = {}
    for s, (x0, cols) in enumerate(grids):
        for c, chain in enumerate(cols):
            sp = s * 0.9 + c * 0.35
            for i, b in enumerate(chain):
                lag = i * 0.75   # aşağı doğru gecikme = dalga
                rx = math.radians(6 + i * 2) * (0.55 + 0.45 * math.sin(ph + sp)) * math.sin(2 * ph - lag + sp) \
                    + math.radians(4 + 2 * i) * math.sin(3 * ph - lag * 1.3 + sp * 1.7) + math.radians(3 if i == 0 else 1)
                rz = math.radians(2 + i) * math.sin(ph * 2 + sp * 1.3 - lag * 0.6)
                ry = math.radians(2 * i) * math.sin(3 * ph + sp - lag)
                out[b] = (rx, ry, rz)
    return out

rig.animate(N, pose)
A.finish_anim(root, NAME, rig, N, check_frames=(0, 30, 60, 90, 240))
