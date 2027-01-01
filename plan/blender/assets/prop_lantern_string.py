"""Fener dizisi: iki ahşap direk arası sarkık ipe dizili 6 kırmızı kâğıt fener (festival / dükkân sokağı).
İp direk tepeleri arası eksen çevresinde hafifçe sallanır, her fener kendi ipinde faz kaymalı salınır -> ip boyunca dalga.
4 sn kusursuz döngü. Kaynak: refs/konoha_kat (sokak fenerleri, kırmızı chōchin), shop_Ichiraku_Ramen.png fener biçimi.
Orijin = iki direk ortası zemin; direkler X ekseninde +-3 m. Çarpışma: direkler (-col); ip / fener yok.
"""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import asset_kit as K
import _prop_anim as A
from mathutils import Vector

NAME = "lantern_string"
N = 240
K.reset()
root = K.root(NAME)
m_wood = K.mat("M_wood_dark", (0.36, 0.24, 0.15))
m_paper = K.mat("M_paper_red_glow", (0.78, 0.07, 0.05), rough=0.7, emit=(0.62, 0.10, 0.04))
m_paper2 = K.mat("M_paper_white_glow", (0.95, 0.92, 0.84), rough=0.7, emit=(0.75, 0.62, 0.40))
m_cap = K.mat("M_lacquer_black", (0.08, 0.07, 0.07), rough=0.4)
m_rope = K.mat("M_rope", (0.55, 0.45, 0.32))
m_stone = K.mat("M_stone", (0.52, 0.49, 0.45))

HALF, H, SAG = 3.0, 3.1, 0.38
for sx in (-1, 1):
    x = sx * HALF
    K.box(root, "base%d" % sx, (x, 0, 0.07), (0.34, 0.34, 0.14), m_stone, col=True)
    K.box(root, "post%d" % sx, (x, 0, H / 2 + 0.1), (0.12, 0.12, H + 0.0), m_wood, col=True)
    K.box(root, "cap%d" % sx, (x, 0, H + 0.12), (0.17, 0.17, 0.05), m_wood)
    K.box(root, "peg%d" % sx, (x - sx * 0.09, 0, H - 0.08), (0.08, 0.04, 0.04), m_wood)
K.bevel_all(0.01)

a = (-HALF + 0.12, 0, H - 0.08); b = (HALF - 0.12, 0, H - 0.08)
rope, pts = A.sag_rope(root, "rope", a, b, SAG, 0.008, m_rope, n=24, segs=5)

rig = A.Rig(root, NAME)
rig.bone("line", a, b, roll_z=(0, 0, 1))     # yerel Y = ip ekseni
rig.done()
rig.bind_rigid(rope, "line")
names = []
NL = 6
for i in range(NL):
    t = (i + 0.5) / NL
    p = Vector(a).lerp(Vector(b), t); p.z -= SAG * 4 * t * (1 - t)
    drop = 0.10
    mp = m_paper if i % 3 != 1 else m_paper2
    parts = A.chochin(root, "l%d" % i, (p.x, 0, p.z - drop), 0.40, 0.145, mp, m_cap, ribs=8, segs=14)
    parts.append(A.pipe(root, "c%d" % i, (p.x, 0, p.z + 0.01), (p.x, 0, p.z - drop - 0.01), 0.004, m_rope, segs=4))
    m = A.merge(root, "lantern%d" % i, parts)
    rig_obj = rig.obj
    bpy.context.view_layer.objects.active = rig_obj
    bpy.ops.object.mode_set(mode='EDIT')
    eb = rig_obj.data.edit_bones
    bn = eb.new("lan%d" % i); bn.head = (p.x, 0, p.z); bn.tail = (p.x, 0, p.z - 0.3)
    bn.align_roll(Vector((0, 1, 0))); bn.parent = eb["line"]
    bpy.ops.object.mode_set(mode='OBJECT')
    rig_obj.pose.bones["lan%d" % i].rotation_mode = 'XYZ'
    rig.bind_rigid(m, "lan%d" % i)
    names.append("lan%d" % i)

def pose(f, ph):
    out = {"line": (0, math.radians(7) * math.sin(ph) + math.radians(2) * math.sin(2 * ph + 0.5), 0)}
    for i, n in enumerate(names):
        sp = i * 0.8
        out[n] = (math.radians(5) * math.sin(ph - sp) + math.radians(2) * math.sin(3 * ph - sp * 1.5),
                  math.radians(8) * math.sin(ph + i * 1.3),
                  math.radians(3) * math.sin(2 * ph - sp + 0.4))
    return out

rig.animate(N, pose)
A.finish_anim(root, NAME, rig, N, check_frames=(0, 60, 120, 180, 240), view=(15, 12))
