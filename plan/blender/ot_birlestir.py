"""Bir modelin içine tek tek serpilmiş ot / çiçek düğümlerini (binlerce ayrı parça) malzemesi başına birkaç büyük parçada birleştirir.
blender -b --python ot_birlestir.py -- <giriş.glb> <çıkış.glb> <ad öneki> <bölme sayısı>"""
import bpy, sys
from mathutils import Vector
a = sys.argv[sys.argv.index('--') + 1:]; bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=a[0]); on, bol = a[2], int(a[3])
L = [o for o in bpy.context.scene.objects if o.type == 'MESH' and o.name.startswith(on) and '-col' not in o.name]
B = [o.matrix_world @ Vector(c) for o in L for c in o.bound_box]; x0, x1, y0, y1 = min(v.x for v in B), max(v.x for v in B), min(v.y for v in B), max(v.y for v in B); print('ot', len(L), round(x1 - x0, 1), round(y1 - y0, 1))
G = {}
for o in L:
    mw = o.matrix_world.copy(); o.parent = None; o.matrix_world = mw
    if o.data.users > 1: o.data = o.data.copy()
    i = min(bol - 1, int((mw.translation.x - x0) / (x1 - x0 + .01) * bol)); j = min(bol - 1, int((mw.translation.y - y0) / (y1 - y0 + .01) * bol)); G.setdefault((i, j), []).append(o)
for (i, j), q in G.items():
    with bpy.context.temp_override(active_object=q[0], object=q[0], selected_objects=q, selected_editable_objects=q): bpy.ops.object.transform_apply(location=False, rotation=True, scale=True); bpy.ops.object.join()
    o = q[0]; o.name = o.data.name = f'{on}{i}{j}'; yer = {}; es = [yer.setdefault(m.name.split('.')[0], len(yer)) for m in o.data.materials]; mt = {}; [mt.setdefault(m.name.split('.')[0], m) for m in o.data.materials]
    idx = [0] * len(o.data.polygons); o.data.polygons.foreach_get('material_index', idx); idx = [es[k] for k in idx]; o.data.materials.clear(); [o.data.materials.append(mt[k]) for k in yer]; o.data.polygons.foreach_set('material_index', idx)
bpy.ops.export_scene.gltf(filepath=a[1], export_format='GLB', export_animations=True, export_apply=False, export_extras=True, export_animation_mode='NLA_TRACKS' if any(o.animation_data and o.animation_data.nla_tracks for o in bpy.context.scene.objects) else 'ACTIONS', export_image_format='AUTO')
print('OT_BITTI', len(G))
