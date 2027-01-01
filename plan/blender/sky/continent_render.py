"""YENİ DÜNYA adım 2 onay görüntüsü: kıta yükseklik haritasından Blender'da boyalı kuşbakışı + eğik bakış.
Girdi _tmp/continent/height.npy + country.png; çıktı _tmp/continent/render_top.png, render_oblique_*.png.
blender -b --python plan/blender/sky/continent_render.py
"""
import math
import os
import sys

import bpy
import numpy as np

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
C = os.path.join(ROOT, "_tmp", "continent")
H = np.load(os.path.join(C, "height.npy"))
ctry = np.load(os.path.join(C, "country.npy"))   # continent.py yazar (Blender'ın python'unda PIL yok)

STEP = 2  # 64 m ızgara
h = H[::STEP, ::STEP]
c = ctry[::STEP, ::STEP]
ny, nx = h.shape
RES = 0.032 * STEP  # km
VS = 1.0 / 1000.0 * 2.2  # dikey abartı (km birimi, 2.2x)

bpy.ops.wm.read_factory_settings(use_empty=True)
verts = []
for j in range(ny):
    for i in range(nx):
        verts.append((i * RES, j * RES, max(h[j, i], 0.0) * VS))
faces = []
for j in range(ny - 1):
    for i in range(nx - 1):
        a = j * nx + i
        faces.append((a, a + 1, a + nx + 1, a + nx))
me = bpy.data.meshes.new("land")
me.from_pydata(verts, [], faces)
me.update()
ob = bpy.data.objects.new("land", me)
bpy.context.scene.collection.objects.link(ob)
for p in me.polygons:
    p.use_smooth = True
# boyalı renk haritası (continent_albedo.py): UV = ızgara konumu
uvl = me.uv_layers.new(name="UV")
for poly in me.polygons:
    for li in poly.loop_indices:
        vi = me.loops[li].vertex_index
        j, i = divmod(vi, nx)
        uvl.data[li].uv = (i / (nx - 1), j / (ny - 1))
mat = bpy.data.materials.new("land")
mat.use_nodes = True
nt = mat.node_tree
bs = nt.nodes["Principled BSDF"]
tx = nt.nodes.new("ShaderNodeTexImage")
tx.image = bpy.data.images.load(os.path.join(C, "albedo.png"))
tx.interpolation = 'Cubic'
nt.links.new(tx.outputs[0], bs.inputs["Base Color"])
bs.inputs["Roughness"].default_value = 0.9
ob.data.materials.append(mat)

# ışık + dünya
sun = bpy.data.lights.new("sun", 'SUN')
sun.energy = 3.2
sun.angle = math.radians(2)
so = bpy.data.objects.new("sun", sun)
so.rotation_euler = (math.radians(50), 0, math.radians(-40))
bpy.context.scene.collection.objects.link(so)
w = bpy.data.worlds.new("w")
w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (0.30, 0.52, 0.90, 1)
w.node_tree.nodes["Background"].inputs[1].default_value = 0.6
bpy.context.scene.world = w

sc = bpy.context.scene
sc.render.engine = 'BLENDER_EEVEE_NEXT'
sc.view_settings.view_transform = 'AgX'
sc.view_settings.look = 'AgX - Punchy'
sc.render.film_transparent = False


def shot(name, loc, rot, ortho=None, res=(2400, 1900), lens=35):
    cd = bpy.data.cameras.new(name)
    if ortho:
        cd.type = 'ORTHO'
        cd.ortho_scale = ortho
    else:
        cd.lens = lens
    cd.clip_end = 500
    co = bpy.data.objects.new(name, cd)
    sc.collection.objects.link(co)
    co.location = loc
    co.rotation_euler = [math.radians(a) for a in rot]
    sc.camera = co
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.filepath = os.path.join(C, name + ".png")
    bpy.ops.render.render(write_still=True)
    print("RENDER", name, flush=True)


cx, cy = nx * RES / 2, ny * RES / 2
shot("render_top", (cx, cy, 60), (0, 0, 0), ortho=nx * RES * 1.04, res=(2400, 1900))
shot("render_oblique_south", (cx, -18, 22), (62, 0, 0), res=(2400, 1350), lens=28)
shot("render_oblique_fire", (30, 8, 6), (72, 0, 0), res=(2400, 1350), lens=30)
shot("render_oblique_north", (cx + 4, 62, 20), (62, 0, 180), res=(2400, 1350), lens=28)
