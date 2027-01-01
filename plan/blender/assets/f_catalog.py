"""CW03 mobilya katalog görüntüsü: verilen glb'leri (gerçek aktarılmış dosyalar) yan yana dizer, 1,7 m ölçek figürü,
ölçü direği (0,12 / 0,46 / 0,74 / 1,0 / 2,45 çentikleri), her modelin önünde +Y ön yönü oku. 2 açı: önden dik
ortografik (yükseklik karşılaştırma) + üstten 3/4 perspektif (önden). Çıktı: Ekran görüntüleri/2026-12-14/assets/<out>.png
  blender -b --python f_catalog.py -- <out> f_a f_b ...
"""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import bpy
from mathutils import Vector
import asset_kit as K

argv = sys.argv[sys.argv.index("--") + 1:]
OUT, names = argv[0], argv[1:]
K.reset()
sc = bpy.context.scene
x = 0.0
GAP = 0.7
info = []
m_arrow = K.mat("_arrow", (0.9, 0.15, 0.1))
m_txt = K.mat("_txt", (0.05, 0.05, 0.05))
m_tick = K.mat("_tick", (0.1, 0.2, 0.9))
rows = []
for nm in names:
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=os.path.join(K.OUT_GLB, nm + ".glb"))
    new = [o for o in bpy.data.objects if o not in before]
    lo = Vector((1e9,) * 3); hi = Vector((-1e9,) * 3)
    bpy.context.view_layer.update()
    for o in new:
        if "colonly" in o.name:
            o.hide_render = True
            continue
        if o.type == 'MESH':
            for c in o.bound_box:
                w = o.matrix_world @ Vector(c)
                lo = Vector(map(min, lo, w)); hi = Vector(map(max, hi, w))
    if lo.x > 1e8:
        lo = Vector((-0.3, -0.3, 0)); hi = Vector((0.3, 0.3, 0.5))
    w = max(hi.x - lo.x, 0.4)
    dx = x - lo.x
    for o in new:
        if o.parent is None:
            o.location.x += dx
    cx = x + w / 2
    # ön yön oku (+Y): yerde, modelin önünde
    bpy.ops.mesh.primitive_cone_add(vertices=3, radius1=0.09, depth=0.22, location=(cx, hi.y + 0.25, 0.01), rotation=(-math.pi / 2, 0, 0))
    a = bpy.context.object; a.data.materials.append(m_arrow); a.scale.z = 1.0
    a.rotation_euler = (-math.pi / 2, 0, 0)   # koni +Z -> +Y yönüne bakar
    a.location.z = 0.03
    # ad etiketi (modelin üstünde, önden okunur)
    cu = bpy.data.curves.new(nm, 'FONT'); cu.body = nm.replace("f_", ""); cu.size = 0.16; cu.align_x = 'CENTER'
    t = bpy.data.objects.new(nm + "_lbl", cu); sc.collection.objects.link(t)
    t.location = (cx, hi.y + 0.05, hi.z + 0.12); t.rotation_euler = (math.pi / 2, 0, math.pi)
    t.data.materials.append(m_txt)
    info.append((nm, w, hi.y - lo.y, hi.z))
    x += w + GAP
L = x - GAP
# ölçek figürü + ölçü direği (sol başta)
fm = K.mat("_figure", (0.85, 0.35, 0.2))
bpy.ops.mesh.primitive_cylinder_add(radius=0.2, depth=1.4, location=(-0.9, 0, 0.7)); bpy.context.object.data.materials.append(fm)
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.15, location=(-0.9, 0, 1.55)); bpy.context.object.data.materials.append(fm)
bpy.ops.mesh.primitive_cylinder_add(radius=0.02, depth=2.6, location=(-0.4, 0, 1.3)); bpy.context.object.data.materials.append(m_tick)
for hz in (0.12, 0.46, 0.74, 1.0, 1.95, 2.45):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(-0.4 + (L + 0.6) / 2, -0.6, hz))
    b = bpy.context.object; b.scale = (L + 1.4, 0.004, 0.006); b.data.materials.append(m_tick)
    cu = bpy.data.curves.new("h", 'FONT'); cu.body = "%.2f" % hz; cu.size = 0.12
    t = bpy.data.objects.new("h_lbl", cu); sc.collection.objects.link(t)
    t.location = (-0.75, -0.6, hz + 0.01); t.rotation_euler = (math.pi / 2, 0, math.pi); t.data.materials.append(m_txt)
# sahne
sc.render.engine = "BLENDER_EEVEE_NEXT"; sc.eevee.taa_render_samples = 16
sc.view_settings.view_transform = "Standard"
wd = bpy.data.worlds.new("w"); sc.world = wd; wd.use_nodes = True
wd.node_tree.nodes["Background"].inputs[0].default_value = (0.75, 0.78, 0.82, 1)
wd.node_tree.nodes["Background"].inputs[1].default_value = 0.8
sd = bpy.data.lights.new("sun", 'SUN'); sd.energy = 3.0; sd.angle = math.radians(5)
so = bpy.data.objects.new("sun", sd); sc.collection.objects.link(so); so.rotation_euler = (math.radians(45), math.radians(-15), math.radians(20))
bpy.ops.mesh.primitive_plane_add(size=200, location=(L / 2, 0, 0)); bpy.context.object.data.materials.append(K.mat("_ground", (0.62, 0.62, 0.58)))
Hmax = max([i[3] for i in info] + [2.0])
shots = []
resx = 2400


def cam(name, loc, rot, ortho=None, lens=35):
    cd = bpy.data.cameras.new(name)
    if ortho:
        cd.type = 'ORTHO'; cd.ortho_scale = ortho
    else:
        cd.lens = lens
    co = bpy.data.objects.new(name, cd); sc.collection.objects.link(co)
    co.location = loc; co.rotation_euler = rot; sc.camera = co


span = L + 1.6
cx = (L - 1.2) / 2
# 1) önden dik ortografik
resy = int(resx * (Hmax + 0.8) / span); resy = max(400, min(1400, resy))
sc.render.resolution_x, sc.render.resolution_y = resx, resy
cam("c_front", (cx, 30, (Hmax + 0.4) / 2), (math.pi / 2, 0, math.pi), ortho=span)
p = os.path.join(K.OUT_TMP, OUT + "_a.png"); sc.render.filepath = p; bpy.ops.render.render(write_still=True); shots.append((p, resx, resy))
# 2) önden üstten 3/4 perspektif
sc.render.resolution_x, sc.render.resolution_y = resx, 900
d = span * 0.95
tgt = Vector((cx, 0, 0.5))
loc = tgt + Vector((0.0, 0.62 * d, 0.42 * d))
co_rot = (tgt - loc).to_track_quat('-Z', 'Y').to_euler()
cam("c_persp", loc, co_rot, lens=30)
p = os.path.join(K.OUT_TMP, OUT + "_b.png"); sc.render.filepath = p; bpy.ops.render.render(write_still=True); shots.append((p, resx, 900))
# dikey birleştir
import numpy as np
arrs = []
for pth, w_, h_ in shots:
    im = bpy.data.images.load(pth)
    arrs.append(np.array(im.pixels[:], dtype=np.float32).reshape(im.size[1], im.size[0], 4))
big = np.concatenate(arrs[::-1], axis=0)   # Blender piksel dizisi alttan üste: önce ikinci görüntü alta
img = bpy.data.images.new("cat", big.shape[1], big.shape[0])
img.pixels = big.ravel()
out = os.path.join(K.OUT_SHOT, OUT + ".png")
img.filepath_raw = out; img.file_format = 'PNG'; img.save()
print("CATALOG", out, [(i[0], round(i[1], 2), round(i[2], 2), round(i[3], 2)) for i in info])
