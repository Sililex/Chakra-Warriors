"""Döşeme denetimi: yar modüllerinin glb'lerini yan yana içe al (a b c a), dikişleri ve insan boyu görünüşü göster.
Kullanım: blender -b --python cliff_tile_preview.py -- <önek> [glb adları...]  -> Ekran görüntüleri/2026-12-14/assets/<önek>_tile.png"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import bpy
from mathutils import Vector
import asset_kit as K
import _cliff_kit as C

args = sys.argv[sys.argv.index("--") + 1:]
prefix = args[0]
names = args[1:] or [prefix + "_a", prefix + "_b", prefix + "_c", prefix + "_a"]
GROUND = {"cliff_canyon": (0.80, 0.62, 0.42), "cliff_granite": (0.50, 0.50, 0.44), "cliff_crag": (0.52, 0.58, 0.42),
          "cliff_basalt": (0.32, 0.42, 0.30)}
K.reset()
sc = bpy.context.scene
x = 0.0
W = 40.0
objs = []
for i, n in enumerate(names):
    bpy.ops.import_scene.gltf(filepath=os.path.join(K.OUT_GLB, n + ".glb"))
    for o in bpy.context.selected_objects:
        if o.parent is None:
            o.location.x += (i - (len(names) - 1) / 2) * W
        if o.name.endswith("-colonly"):
            o.hide_render = True
    objs += list(bpy.context.selected_objects)
bpy.context.view_layer.update()
lo = Vector((1e9,) * 3); hi = Vector((-1e9,) * 3)
for o in objs:
    if o.type == 'MESH':
        for c in o.bound_box:
            w = o.matrix_world @ Vector(c)
            lo = Vector(map(min, lo, w)); hi = Vector(map(max, hi, w))
root = bpy.data.objects.new("_r", None); sc.collection.objects.link(root)
gcol = next((v for k, v in GROUND.items() if prefix.startswith(k)), (0.45, 0.55, 0.32))
K._mats.pop("_ground", None)
K.mat("_ground", gcol)
# K._scene_for_render bounds'u root çocuklarından alır -> geçici olarak nesneleri köke bağlamadan elle kur
orig = K._bounds
K._bounds = lambda r: (lo, hi)
sc, lo2, hi2 = K._scene_for_render(root)
K._bounds = orig
sc.render.resolution_x, sc.render.resolution_y = 1280, 720
shots = []
for i, (yw, pt) in enumerate(((20, 8), (-35, 25))):
    C._cam_fit(sc, lo, hi, yw, pt, "c%d" % i)
    p = os.path.join(K.OUT_TMP, "%s_tile_%d.png" % (prefix, i)); sc.render.filepath = p
    bpy.ops.render.render(write_still=True); shots.append(p)
# insan boyu: dikişin önünde, 1,7 m göz, yukarı bakış
cd = bpy.data.cameras.new("eye"); cd.lens = 18; cd.clip_end = 3000
co = bpy.data.objects.new("eye", cd); sc.collection.objects.link(co)
seam = -W / 2 if len(names) % 2 == 0 else W / 2
co.location = Vector((seam + 14, -26, 1.7))
co.rotation_euler = (Vector((seam - 4, 0, 26)) - co.location).to_track_quat('-Z', 'Y').to_euler()
sc.camera = co
p = os.path.join(K.OUT_TMP, "%s_tile_eye.png" % prefix); sc.render.filepath = p
bpy.ops.render.render(write_still=True); shots.append(p)
K._sheet(shots, os.path.join(K.OUT_SHOT, prefix + "_tile.png"))
print("TILE_OK", prefix, names)
