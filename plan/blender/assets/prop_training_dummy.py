"""Antrenman kuklası (Konoha antrenman sahası kütüğü): yere 0,5 m gömülü kütük (dibinde toprak tümseği + taşlar),
gövdeden geçen iki kol çubuğu (delikten geçer, iki yanda kama), göğüs hizasında saman sargı (makiwara) ip bağlarıyla,
üstte ip sargılar, saman sargıya saplanmış 2 kunai (bıçağın yarısı içeride, halkalı sap + sargı) + 1 shuriken.
Kaynak: refs/konoha/Third_Training_Ground.png (yere dikili kütükler), antrenman sahası sahneleri. Orijin = kütük dibi zemin.
Çarpışma: kütük (-col silindir) + kollar sade kutu (-colonly).
"""
import sys, os, math, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh
import asset_kit as K
import _prop_anim as A
from mathutils import Vector as V

NAME = "training_dummy"
K.reset()
root = K.root(NAME)
m_log = K.mat("M_log", (0.50, 0.38, 0.26))
m_bark = K.mat("M_bark", (0.33, 0.25, 0.18))
m_cut = K.mat("M_wood_cut", (0.78, 0.64, 0.45))
m_straw = K.mat("M_straw", (0.85, 0.75, 0.45))
m_rope = K.mat("M_rope", (0.55, 0.45, 0.32))
m_soil = K.mat("M_soil", (0.36, 0.27, 0.18))
m_stone = K.mat("M_stone", (0.58, 0.56, 0.52))
m_blade = K.mat("M_steel_blade", (0.62, 0.64, 0.68), rough=0.25, metal=0.9)
m_grip = K.mat("M_wrap_dark", (0.15, 0.14, 0.16))

R, H, BUR = 0.15, 1.65, 0.5
# kütük: hafif düzensiz gövde (gömülü kısım dahil), üstte kesik yüz + yıllık halka
prof = [(R * 1.05, -BUR)]
for k in range(9):
    z = H * k / 8
    prof.append((R * (1.0 + 0.04 * math.sin(k * 1.7)), z))
prof.append((R * 0.97, H))
log = A.lathe(root, "log", prof, m_log, segs=14, cap=True)
log.name = "log-col"
A.lathe(root, "top_cut", [(R * 0.95, H + 0.001), (0.0, H + 0.006)], m_cut, segs=14)
for rr in (0.05, 0.1):
    A.lathe(root, "yr%d" % int(rr * 100), [(rr, H + 0.006), (rr + 0.006, H + 0.006)], m_bark, segs=14, cap=False)
for k in range(10):   # kabuk şeritleri
    a = 2 * math.pi * k / 10 + 0.3
    z0 = random.Random(k).uniform(0.0, 0.5)
    K.box(root, "bark%d" % k, (math.cos(a) * R * 1.01, math.sin(a) * R * 1.01, z0 + 0.25), (0.012, 0.05, 0.5), m_bark, rot=(0, 0, a))
# toprak tümseği + taşlar (gömülü dip)
A.lathe(root, "mound", [(0.5, 0.0), (0.35, 0.05), (R + 0.02, 0.09), (0.0, 0.09)], m_soil, segs=16)
for k in range(5):
    rnd = random.Random(20 + k)
    a = rnd.uniform(0, 6.28); d = rnd.uniform(0.28, 0.45)
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=0.06, location=(math.cos(a) * d, math.sin(a) * d, 0.03))
    o = bpy.context.object
    for c_ in o.users_collection:
        c_.objects.unlink(o)
    o.scale = (1.2, 0.9, 0.6); o.name = "rock%d" % k; o.data.materials.append(m_stone); K._link(o, root)
# kol çubukları: gövdedeki delikten geçer (iki yanda kama)
for k, (z, rz) in enumerate(((1.22, 0.0), (0.95, math.pi / 2))):
    o = K.cyl(root, "arm%d" % k, (0, 0, z), 0.04, 0.95, m_log, segs=8, axis='X')
    o.rotation_euler = (0, 0, rz)
    for sx in (-1, 1):
        c, s = math.cos(rz), math.sin(rz)
        K.box(root, "wedge%d%d" % (k, sx), (c * sx * (R + 0.03), s * sx * (R + 0.03), z + 0.05), (0.03, 0.05, 0.05), m_cut, rot=(0, 0, rz))
    K.box(root, "arm_c%d" % k, (0, 0, z), (0.95, 0.1, 0.1), m_log, rot=(0, 0, rz)).name = "arm%d-colonly" % k
# saman sargı (makiwara) 0,5..0,85 m + ip bağları; üstte ip sargılar
A.lathe(root, "straw", [(R + 0.045, 0.48), (R + 0.06, 0.55), (R + 0.065, 0.7), (R + 0.06, 0.82), (R + 0.045, 0.87)], m_straw, segs=16, cap=False)
for z in (0.52, 0.67, 0.83):
    A.lathe(root, "sband%d" % int(z * 100), [(R + 0.068, z - 0.012), (R + 0.072, z), (R + 0.068, z + 0.012)], m_rope, segs=16, cap=False)
for z in (1.35, 1.38, 1.41, 1.08, 1.11):
    A.lathe(root, "rope%d" % int(z * 100), [(R + 0.008, z - 0.012), (R + 0.014, z), (R + 0.008, z + 0.012)], m_rope, segs=14, cap=False)
# kunai: bıçak sargıya yarı gömülü (dış yarı görünür), sap + halka dışarıda
def kunai(name, p, dirv, roll=0.0):
    d = V(dirv).normalized()
    tip = V(p)                          # bıçak ucu sargının içinde
    objs = []
    bl = 0.13
    base = tip + d * bl
    bm = bmesh.new()
    side = d.cross(V((0, 0, 1))).normalized() if abs(d.z) < 0.9 else V((1, 0, 0))
    up = side.cross(d).normalized()
    w = 0.028; t = 0.006
    vs = [bm.verts.new(tip), bm.verts.new(base + side * w + up * t), bm.verts.new(base - side * w + up * t),
          bm.verts.new(base + side * w - up * t), bm.verts.new(base - side * w - up * t), bm.verts.new(base + d * 0.012)]
    bm.faces.new([vs[0], vs[1], vs[2]]); bm.faces.new([vs[0], vs[4], vs[3]]); bm.faces.new([vs[0], vs[3], vs[1]]); bm.faces.new([vs[0], vs[2], vs[4]])
    bm.faces.new([vs[1], vs[3], vs[5]]); bm.faces.new([vs[2], vs[5], vs[4]]); bm.faces.new([vs[1], vs[5], vs[2]]); bm.faces.new([vs[3], vs[4], vs[5]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    objs.append(K.mesh_obj(root, name + "_blade", bm, m_blade))
    objs.append(A.pipe(root, name + "_grip", tuple(base), tuple(base + d * 0.1), 0.009, m_grip, segs=6))
    rc = base + d * 0.125
    bpy.ops.mesh.primitive_torus_add(major_radius=0.02, minor_radius=0.004, major_segments=10, minor_segments=4, location=tuple(rc))
    o = bpy.context.object
    o.rotation_euler = d.to_track_quat('Y', 'Z').to_euler()
    for c_ in o.users_collection:
        c_.objects.unlink(o)
    o.name = name + "_ring"; o.data.materials.append(m_blade); K._link(o, root)
    return objs
kunai("kunaiA", (0.05, -0.12, 0.72), (0.25, -1.0, 0.25))
kunai("kunaiB", (-0.1, -0.1, 0.6), (-0.6, -0.8, -0.1))
# shuriken (dört kollu), sargıya kenarından saplı
SC = V((0.13, 0.05, 0.78))
bm = bmesh.new()
pts = []
for k in range(8):
    a = math.pi / 4 * k
    r = 0.06 if k % 2 == 0 else 0.016
    pts.append((r * math.cos(a), r * math.sin(a)))
top = [bm.verts.new((x, y, 0.003)) for x, y in pts]
bot = [bm.verts.new((x, y, -0.003)) for x, y in pts]
bm.faces.new(top); bm.faces.new(bot[::-1])
for k in range(8):
    bm.faces.new([top[k], bot[k], bot[(k + 1) % 8], top[(k + 1) % 8]])
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
sh = K.mesh_obj(root, "shuriken", bm, m_blade)
sh.rotation_euler = (0.2, math.pi / 2 - 0.3, 0.4)
sh.location = SC + V((0.035, -0.01, 0))
K.bevel_all(0.005)
K.finish(root, NAME)
