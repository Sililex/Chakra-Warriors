"""Çamaşır ipi: iki ahşap direk arası sarkık ip + mandallı 5 çamaşır (çarşaf, gömlek, havlu, pantolon, peştamal).
İp kendi ekseninde sallanır, her çamaşır 2-3 sütunlu kemik zinciriyle faz kaymalı dalgalanır. 4 sn kusursuz döngü.
Kaynak: Konoha konut aralarındaki çamaşır ipleri (refs/konoha_kat sokak sahneleri); renkler krem / beyaz / soluk mavi.
Orijin = direkler ortası zemin, direkler X'te +-2,6 m. Çarpışma: direkler (-col); ip / bez yok.
"""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import asset_kit as K
import _prop_anim as A
from mathutils import Vector

NAME = "laundry_line"
N = 240
K.reset()
root = K.root(NAME)
m_wood = K.mat("M_wood_dark", (0.36, 0.24, 0.15))
m_pin = K.mat("M_wood_light", (0.62, 0.46, 0.30))
m_rope = K.mat("M_rope", (0.55, 0.45, 0.32))
m_w = K.mat("M_cloth_white", (0.93, 0.92, 0.88), rough=0.95)
m_b = K.mat("M_cloth_lightblue", (0.55, 0.68, 0.82), rough=0.95)
m_n = K.mat("M_cloth_navy", (0.20, 0.25, 0.50), rough=0.95)
m_g = K.mat("M_cloth_green", (0.42, 0.55, 0.36), rough=0.95)
m_o = K.mat("M_cloth_orange", (0.90, 0.55, 0.25), rough=0.95)
m_stone = K.mat("M_stone", (0.52, 0.49, 0.45))

HALF, H, SAG = 2.6, 2.25, 0.16
for sx in (-1, 1):
    x = sx * HALF
    K.box(root, "post%d" % sx, (x, 0, H / 2 + 0.05), (0.1, 0.1, H + 0.1), m_wood, col=True)
    K.box(root, "bar%d" % sx, (x, 0, H - 0.02), (0.08, 0.5, 0.07), m_wood)
    K.box(root, "foot%d" % sx, (x, 0, 0.05), (0.3, 0.3, 0.1), m_stone, col=True)
K.bevel_all(0.008)
a = Vector((-HALF + 0.06, 0.0, H - 0.0)); b = Vector((HALF - 0.06, 0.0, H - 0.0))
rope, pts = A.sag_rope(root, "rope", a, b, SAG, 0.006, m_rope, n=24, segs=5)
def ropez(x):
    t = (x - a.x) / (b.x - a.x)
    return a.z - SAG * 4 * t * (1 - t)

# (ad, merkez x, genişlik, boy, malzemeler, biçim fn, sütun sayısı)
def shirt(u, v):
    if v < 0.30:
        return 0
    return 0 if 0.22 < u < 0.78 else -1
def pants(u, v):
    if v < 0.28:
        return 0
    return -1 if 0.44 < u < 0.56 else 0
def towel(u, v):
    return 1 if 0.12 < v < 0.18 or 0.82 < v < 0.88 else 0
def tenugui(u, v):
    return 1 if (int(u * 8) + int(v * 6)) % 2 == 0 else 0
ITEMS = [("sheet", -1.45, 1.05, 1.25, [m_w], None, 3, 14, 16),
         ("shirt", -0.42, 0.78, 0.70, [m_b], shirt, 2, 12, 12),
         ("towel", 0.30, 0.42, 0.72, [m_w, m_n], towel, 2, 6, 12),
         ("pants", 0.95, 0.55, 0.92, [m_g], pants, 2, 10, 14),
         ("tenugui", 1.65, 0.38, 0.55, [m_w, m_o], tenugui, 2, 8, 6)]

rig = A.Rig(root, NAME)
rig.bone("line", tuple(a), tuple(b), roll_z=(0, 0, 1))
NB = 3
grids = []
for nm, cx, w, h, mats, fnm, ncol, nu, nv in ITEMS:
    cols = []
    for c in range(ncol):
        xc = cx - w / 2 + 0.05 + (w - 0.1) * c / (ncol - 1)
        cols.append(rig.chain("%s%d_" % (nm, c), (xc, 0, ropez(xc)), (0, 0, -1), h, NB, parent="line"))
    grids.append(cols)
rig.done()
rig.bind_rigid(rope, "line")
for (nm, cx, w, h, mats, fnm, ncol, nu, nv), cols in zip(ITEMS, grids):
    o = A.cloth(root, nm, w, h, nu, nv, mats, mat_fn=fnm, origin=(cx, 0.012, 0), thick=0.005)
    for v in o.data.vertices:
        v.co.z += ropez(v.co.x) - 0.005
    parts = [o]
    for px in (cx - w / 2 + 0.06, cx + w / 2 - 0.06) if w < 0.9 else (cx - w / 2 + 0.06, cx, cx + w / 2 - 0.06):
        parts.append(K.box(root, "%s_pin%.2f" % (nm, px), (px, 0.0, ropez(px) - 0.01), (0.018, 0.035, 0.075), m_pin))
    ob = A.merge(root, nm + "_m", parts)
    def fn(p, cx=cx, w=w, ncol=ncol, h=h):
        av = (p.x - (cx - w / 2 + 0.05)) / (w - 0.1) * (ncol - 1)
        k = (ropez(p.x) - p.z) / (h / NB)
        return av, k
    rig.bind_grid(ob, cols, fn)

def pose(f, ph):
    out = {"line": (0, math.radians(6) * math.sin(ph) + math.radians(2) * math.sin(3 * ph + 1.0), 0)}
    for it, cols in enumerate(grids):
        heavy = 0.6 if ITEMS[it][0] == "sheet" else 1.0
        for c, chain in enumerate(cols):
            sp = it * 1.1 + c * 0.6
            for i, bn in enumerate(chain):
                lag = i * 0.8
                rx = heavy * (math.radians(7 + 3 * i) * math.sin(2 * ph - lag + sp) + math.radians(3 + 2 * i) * math.sin(3 * ph - lag * 1.4 + sp * 1.7)) \
                    + math.radians(6 if i == 0 else 2)   # rüzgâr yönüne hafif kalkık
                rz = math.radians(1.5 + i) * math.sin(ph + sp - lag * 0.5)
                out[bn] = (rx, 0, rz)
    return out

rig.animate(N, pose)
A.finish_anim(root, NAME, rig, N, check_frames=(0, 60, 120, 180, 240), view=(30, 12), zoom=0.75)
