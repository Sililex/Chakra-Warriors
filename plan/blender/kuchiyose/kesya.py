"""eşya sayfası: her eşya üç açıdan. blender -b --python kesya.py"""
import bpy, sys, os, math
from mathutils import Vector
K = "D:/Naruto 3D Game/"; R = K + "_tmp/kuchiyose/esya/"; os.makedirs(R, exist_ok=True)
for ad, sec in (('sandik', None), ('fener', None), ('kiskac', None), ('kilic', None), ('zincir', None)):
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=K + "godot/assets/fx_bl/kuchiyose/%s.glb" % ad); sc = bpy.context.scene
    ob = [o for o in sc.objects if o.type == 'MESH']; m = bpy.data.materials.new('m'); m.use_nodes = True; n = m.node_tree; b = n.nodes['Principled BSDF']; a = n.nodes.new('ShaderNodeVertexColor'); b.inputs['Roughness'].default_value = .8; n.links.new(a.outputs[0], b.inputs['Base Color'])
    for o in ob: o.data.materials.clear(); o.data.materials.append(m); a.layer_name = o.data.color_attributes[0].name
    P = [o.matrix_world @ Vector(c) for o in ob for c in o.bound_box]; lo = Vector([min(p[i] for p in P) for i in range(3)]); hi = Vector([max(p[i] for p in P) for i in range(3)]); c = (lo + hi) / 2; r = (hi - lo).length
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.30, .36, .45, 1)
    s = bpy.data.lights.new('s', 'SUN'); s.energy = 3.5; so = bpy.data.objects.new('s', s); so.rotation_euler = (.8, .2, -.7 + math.pi); sc.collection.objects.link(so)
    cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.lens = 60
    sc.render.engine = 'BLENDER_EEVEE_NEXT'; sc.eevee.taa_render_samples = 16; sc.render.resolution_x = 460; sc.render.resolution_y = 460; sc.view_settings.view_transform = 'Standard'; sc.render.image_settings.file_format = 'JPEG'
    for i, d in enumerate(((.5, 1, .35), (1, .15, .25), (-.7, -1, .6))):
        cam.location = c + Vector(d).normalized() * r * 1.75; cam.rotation_euler = (c - cam.location).to_track_quat('-Z', 'Y').to_euler(); sc.render.filepath = R + "%s_%d.jpg" % (ad, i); bpy.ops.render.render(write_still=True)
    print('CIKTI esya', ad, 'kose', sum(len(o.data.vertices) for o in ob), 'boy', [round(x, 2) for x in hi - lo])
