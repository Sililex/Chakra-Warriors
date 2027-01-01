"""Taş kuyu (ido) + tsurube makara düzeni: iki sıra kesme taş halka (iç kuyu ağzının 0,6 m altında su yüzeyi,
koyu taş dip), iki ahşap dikme + üst kiriş, kirişe asılı makara (oluklu teker, aks + çatal), makaradan geçen tek ip: bir ucu
kuyu içinde asılı kova A (sapına bağlı), öbür ucu kuyu ağzında duran kova B (sapına bağlı, içi su dolu). Kova A'dan
damlayan su kuyu suyunda halkalar yapar; kova A ipiyle birlikte makara altında hafifçe sallanır. 4 sn döngü.
Kaynak: Japon köy kuyusu (tsurube-ido); Konoha ev / tapınak bahçeleri; renk: gri taş, koyu ahşap.
Orijin = kuyu merkezi zemin. Çarpışma: taş halka + dikmeler (-col / -colonly); ip, kova yok.
"""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh
import asset_kit as K
import _prop_anim as A
from mathutils import Vector as V, Matrix

NAME = "well_stone"
N = 240
K.reset()
root = K.root(NAME)
m_st = K.mat("M_stone", (0.58, 0.56, 0.52))
m_st2 = K.mat("M_stone_dark", (0.42, 0.40, 0.37))
m_shaft = K.mat("M_stone_shaft", (0.18, 0.17, 0.16))
m_wood = K.mat("M_wood_dark", (0.36, 0.24, 0.15))
m_wood2 = K.mat("M_wood_mid", (0.48, 0.34, 0.22))
m_rope = K.mat("M_rope", (0.55, 0.45, 0.32))
m_iron = K.mat("M_metal_dark", (0.22, 0.22, 0.24), rough=0.5, metal=0.6)
m_wa, m_foam = A.water_mats()

RO, RI, HR = 0.78, 0.58, 0.72
NB = 12
for row in range(3):   # kesme taş halka: 3 sıra, şaşırtmalı derz
    z0 = row * HR / 3; z1 = z0 + HR / 3 - 0.012
    off = (row % 2) * math.pi / NB
    for k in range(NB):
        a0 = 2 * math.pi * k / NB + off + 0.012; a1 = 2 * math.pi * (k + 1) / NB + off - 0.012
        bm = bmesh.new()
        ring = []
        for a in (a0, (a0 + a1) / 2, a1):
            ring.append([bm.verts.new((r * math.cos(a), r * math.sin(a), z)) for r, z in ((RI, z0), (RO, z0), (RO, z1), (RI, z1))])
        for i in range(2):
            for q in range(4):
                bm.faces.new([ring[i][q], ring[i][(q + 1) % 4], ring[i + 1][(q + 1) % 4], ring[i + 1][q]])
        bm.faces.new(ring[0][::-1]); bm.faces.new(ring[-1])
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        K.mesh_obj(root, "stone%d_%d" % (row, k), bm, m_st if (row + k) % 3 else m_st2)
A.lathe(root, "cope", [(RI - 0.02, HR - 0.012), (RO + 0.03, HR - 0.012), (RO + 0.03, HR + 0.05), (RI - 0.02, HR + 0.05)], m_st2, segs=24, cap=False)
# iç baca (yere iner) + dipte su
# su yüzeyi: kuyu ağzının 0,6 m altında. Baca zemin hizasında kapanır (oyunda zemine delik açmadan görünsün):
# yarı saydam suyun altında koyu taş dip derinlik hissi verir.
K.cyl(root, "shaft_bed", (0, 0, 0.03), RI, 0.06, m_shaft, segs=20)
WZ = 0.15
K.cyl(root, "well_water", (0, 0, WZ - 0.04), RI - 0.005, 0.08, m_wa, segs=20)
K.cyl(root, "ring_c", (0, 0, (HR + 0.05) / 2), RO + 0.03, HR + 0.05, m_st, segs=12).name = "ring-colonly"
# dikmeler + kiriş + makara
PX = RO + 0.12
for sx in (-1, 1):
    K.box(root, "post%d" % sx, (sx * PX, 0, 1.15), (0.12, 0.12, 2.3), m_wood, col=True)
    K.box(root, "post_foot%d" % sx, (sx * PX, 0, 0.06), (0.24, 0.24, 0.12), m_st2)
K.box(root, "beam", (0, 0, 2.2), (2 * PX + 0.3, 0.14, 0.14), m_wood)
K.box(root, "roof_l", (0, -0.25, 2.42), (2 * PX + 0.5, 0.6, 0.04), m_wood2, rot=(0.4, 0, 0))
K.box(root, "roof_r", (0, 0.25, 2.42), (2 * PX + 0.5, 0.6, 0.04), m_wood2, rot=(-0.4, 0, 0))
for sx in (-1, 1):   # çatıyı taşıyan dikme (kiriş üstünden mahyaya) + mahya kirişi
    K.box(root, "kingpost%d" % sx, (sx * PX, 0, 2.38), (0.08, 0.08, 0.2), m_wood)
K.box(root, "ridge", (0, 0, 2.49), (2 * PX + 0.5, 0.08, 0.06), m_wood)
PZ = 1.88; PR = 0.12
for sy in (-1, 1):
    K.box(root, "fork%d" % sy, (0, sy * 0.05, (2.13 + PZ) / 2), (0.05, 0.015, 2.13 - PZ + 0.05), m_iron)
K.cyl(root, "pin", (0, 0, PZ), 0.012, 0.13, m_iron, segs=6, axis='Y')
A.lathe(root, "sheave", [(0.03, -0.035), (PR, -0.035), (PR, -0.02), (PR - 0.025, 0.0), (PR, 0.02), (PR, 0.035), (0.03, 0.035)], m_wood2, segs=16)
sh = bpy.data.objects["sheave"]; sh.rotation_euler = (math.pi / 2, 0, 0); sh.location = (0, 0, PZ)
# ip makaranın üstünden: oluk tabanında yay + iki inen kol
rope_r = PR - 0.022
arc = [V((rope_r * math.cos(a), 0, PZ + rope_r * math.sin(a))) for a in [math.pi * k / 8 for k in range(9)]]
A.tube(root, "rope_arc", arc, 0.009, m_rope, segs=5)
# kova B: kuyu ağzında (halka üstünde, +X tarafında), ip makaradan ona iner; içinde su
def bucket(name, base, mats_water=True):
    bx, by, bz = base
    objs = [A.lathe(root, name + "_body", [(0.0, 0.0), (0.12, 0.0), (0.14, 0.26), (0.125, 0.26), (0.108, 0.02), (0.0, 0.02)], m_wood2, segs=16, center=(bx, by, bz))]
    for hz in (0.05, 0.21):
        objs.append(A.lathe(root, name + "_hoop%d" % int(hz * 100), [(0.115 + hz * 0.08 + 0.004, bz + hz - 0.012), (0.115 + hz * 0.08 + 0.004, bz + hz + 0.012)], m_iron, segs=16, center=(bx, by, 0), cap=False))
    for sy in (-1, 1):   # sap kulakları
        objs.append(K.box(root, name + "_ear%d" % sy, (bx, by + sy * 0.13, bz + 0.3), (0.05, 0.02, 0.12), m_wood2))
    objs.append(A.pipe(root, name + "_bail", (bx, by - 0.13, bz + 0.34), (bx, by + 0.13, bz + 0.34), 0.012, m_wood, segs=6))
    if mats_water:
        objs.append(K.cyl(root, name + "_water", (bx, by, bz + 0.2), 0.122, 0.01, m_wa, segs=16))
    return objs
BBx = RO - 0.1
bB = bucket("bucketB", (BBx, 0, HR + 0.05))
A.tube(root, "rope_B", [V((rope_r, 0, PZ)), V((BBx * 0.7, 0, PZ - 0.5)), V((BBx, 0, HR + 0.05 + 0.34))], 0.009, m_rope, segs=5)
K.box(root, "knotB", (BBx, 0, HR + 0.05 + 0.35), (0.035, 0.035, 0.035), m_rope)
# kova A: kuyu içinde asılı (kuyu ağzının 0,3 m altı), ip makaranın -X kenarından dik iner
AZ = 0.3
bA = bucket("bucketA", (-rope_r, 0, AZ), mats_water=True)
ropeA = A.pipe(root, "rope_A", (-rope_r, 0, PZ), (-rope_r, 0, AZ + 0.35), 0.009, m_rope, segs=5)
knotA = K.box(root, "knotA", (-rope_r, 0, AZ + 0.35), (0.035, 0.035, 0.035), m_rope)
hangA = A.merge(root, "hangA", bA + [ropeA, knotA])
# damla halkaları (kova A'nın altında, kuyu suyunda)
DC = V((-rope_r, 0, WZ + 0.002))
def ripple(name):
    bm = bmesh.new(); seg = 20
    rings = [[bm.verts.new((r * math.cos(2 * math.pi * k / seg), r * math.sin(2 * math.pi * k / seg), z)) for k in range(seg)] for r, z in ((0.07, 0), (0.085, 0.004), (0.1, 0))]
    for a in range(2):
        for k in range(seg):
            bm.faces.new([rings[a][k], rings[a][(k + 1) % seg], rings[a + 1][(k + 1) % seg], rings[a + 1][k]])
    o = K.mesh_obj(root, name, bm, m_foam)
    o.location = DC
    bpy.context.view_layer.update()
    return o
K.bevel_all(0.006)

rig = A.Rig(root, NAME)
rig.bone("hangA", (-rope_r, 0, PZ), (-rope_r, 0, PZ - 0.3))
NR = 2
for i in range(NR):
    rig.bone("rip%d" % i, DC, DC + V((0, 0.05, 0)), roll_z=(0, 0, 1))
rig.done()
rig.bind_rigid(hangA, "hangA")
for i in range(NR):
    rig.bind_rigid(ripple("ripple%d" % i), "rip%d" % i)

def pose(f, ph):
    out = {"hangA": (math.radians(1.2) * math.sin(ph), math.radians(4) * math.sin(ph + 0.5), math.radians(0.8) * math.sin(2 * ph + 1.0))}
    for i in range(NR):
        u = (2 * f / N + i / NR) % 1.0
        sc = 0.1 + 2.6 * (1 - (1 - u) ** 2)
        dz = -0.02 * max(0.0, (u - 0.75) / 0.25) ** 2
        out["rip%d" % i] = {'mat': Matrix.Translation(DC + V((0, 0, dz))), 'scale': (sc, sc, 1.0)}
    return out

rig.animate(N, pose)
A.finish_anim(root, NAME, rig, N, check_frames=(0, 60, 120, 180, 240), view=(25, 38), zoom=0.5, aim=(0, 0, 0.5))
