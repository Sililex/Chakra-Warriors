"""Model sayfasi: blender -b -t 2 --python model_sayfa.py -- cikti.png ad1 ad2 ...  (her model kendi olcusunde, onden-yandan 3/4)"""
import bpy, sys, glob, math, os
from mathutils import Vector
A = sys.argv[sys.argv.index('--') + 1:]; K = 'D:/Naruto 3D Game/'; bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; I = {}
for p in glob.glob(K + 'godot/assets/world_bl/**/*.glb', recursive=True) + glob.glob(K + '_tmp/sehir_yeni/model/*.glb'):
    if os.path.basename(os.path.dirname(p)) not in ('lod', 'uzak'): I.setdefault(os.path.basename(p)[:-4], p)
N = math.ceil(math.sqrt(len(A) - 1))
for i, ad in enumerate(A[1:]):
    e = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=I[ad]); y = [o for o in bpy.data.objects if o not in e]; bpy.context.view_layer.update(); L = []
    for o in y:
        a = o.name.lower()
        if o.type == 'MESH' and ('only' in a or a.startswith(('uzak', 'kaba', 'icosphere')) or '_lod1' in a): bpy.data.objects.remove(o)
        elif o.type == 'MESH': L += [o.matrix_world @ Vector(c) for c in o.bound_box]
    lo = Vector([min(v[k] for v in L) for k in range(3)]); hi = Vector([max(v[k] for v in L) for k in range(3)]); s = 8 / max((hi - lo).length, .1); r = bpy.data.objects.new('r', None); sc.collection.objects.link(r)
    for o in y:
        try:
            if o.parent is None: o.parent = r
        except ReferenceError: pass
    r.scale = (s,) * 3; c = (lo + hi) / 2; rt = Vector((.94, -.34, 0)).normalized(); up = Vector((0, 0, 1)); r.location = rt * ((i % N - (N - 1) / 2) * 9.5) * 1. + up * (((N - 1) / 2 - i // N) * 7.5) - c * s
    t = bpy.data.curves.new('t', 'FONT'); t.body = f'{ad} {hi.x-lo.x:.0f}x{hi.y-lo.y:.0f}x{hi.z-lo.z:.0f}'; t.size = .6; o = bpy.data.objects.new('t', t); o.location = r.location + c * s - up * 3.7 - rt * 4 ; o.rotation_euler = (math.pi / 2, 0, -.35); sc.collection.objects.link(o)
W = bpy.data.worlds.new('w'); sc.world = W; W.use_nodes = True; W.node_tree.nodes['Background'].inputs[0].default_value = (.6, .68, .75, 1); l = bpy.data.lights.new('s', 'SUN'); l.energy = 3.2; o = bpy.data.objects.new('s', l); o.rotation_euler = (.8, 0, .3); sc.collection.objects.link(o)
cd = bpy.data.cameras.new('c'); cd.type = 'ORTHO'; cd.ortho_scale = 9.5 * N; cd.clip_end = 500; o = bpy.data.objects.new('c', cd); d = Vector((.34, .94, -.32)).normalized(); o.location = -d * 200; o.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler(); sc.collection.objects.link(o); sc.camera = o; sc.render.engine = 'BLENDER_EEVEE_NEXT'; sc.eevee.taa_render_samples = 8; sc.render.resolution_x = 1600; sc.render.resolution_y = 1300; sc.view_settings.view_transform = 'Standard'; sc.render.filepath = A[0]; bpy.ops.render.render(write_still=True)
