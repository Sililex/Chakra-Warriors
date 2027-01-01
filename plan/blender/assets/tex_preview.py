"""Doku kütüphanesi önizlemesi: her doku bir küp + küre üstünde (Eevee), sonra tek sayfa:
Ekran görüntüleri/2026-12-14/assets/tex_preview.png (birleştirme _tmp/assets/texwork/preview_sheet.py ile, PIL)."""
import sys, os, math, glob
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import bpy
import asset_kit as K

OUTD = os.path.join(K.ROOT_DIR, "_tmp", "assets", "render", "texprev")
os.makedirs(OUTD, exist_ok=True)
names = sorted(os.path.basename(p)[:-4] for p in glob.glob(os.path.join(K.TEX_DIR, "*.png")) if not p.endswith("_n.png") and not os.path.basename(p).startswith("flora_"))   # flora_*: başka işin dokuları
K.reset()
sc = bpy.context.scene
sc.render.engine = "BLENDER_EEVEE_NEXT"; sc.eevee.taa_render_samples = 16
sc.view_settings.view_transform = "Standard"
sc.render.resolution_x, sc.render.resolution_y = 480, 270
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (0.42, 0.62, 0.86, 1)
w.node_tree.nodes["Background"].inputs[1].default_value = 0.8
sd = bpy.data.lights.new("sun", 'SUN'); sd.energy = 3.0
so = bpy.data.objects.new("sun", sd); sc.collection.objects.link(so)
so.rotation_euler = (math.radians(50), math.radians(10), math.radians(35))
bpy.ops.mesh.primitive_cube_add(size=1.6, location=(-1.1, 0, 0.8), rotation=(0, 0, math.radians(30)))
cube = bpy.context.object
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.9, location=(1.1, 0, 0.9), segments=48, ring_count=24)
sph = bpy.context.object
bpy.ops.object.shade_smooth()
bpy.ops.mesh.primitive_plane_add(size=30, location=(0, 0, 0))
gp = bpy.context.object; gp.data.materials.append(K.mat("_g", (0.40, 0.42, 0.45)))
cd = bpy.data.cameras.new("c"); cd.lens = 40
co = bpy.data.objects.new("c", cd); sc.collection.objects.link(co)
co.location = (0, -6.2, 2.6); co.rotation_euler = (math.radians(74), 0, 0); sc.camera = co
for n in names:
    alpha = n.startswith("leaf_") or n == "water_foam"
    m = K.mat_tex("pv_" + n, n, alpha=alpha, two_sided=True)
    for o in (cube, sph):
        o.data.materials.clear(); o.data.materials.append(m)
    sc.render.filepath = os.path.join(OUTD, n + ".png")
    bpy.ops.render.render(write_still=True)
    print("PREV", n)
