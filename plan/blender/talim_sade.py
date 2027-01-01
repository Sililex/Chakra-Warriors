"""3. talim sahasi: kendi zemin levhasi, puf agac / calisi ve yapay deresi cikarilir (zemin ve agac oyunun arazisinden gelir).
blender -b --python plan/blender/talim_sade.py -- girdi.glb cikti.glb"""
import bpy, bmesh, sys
a = sys.argv[sys.argv.index('--') + 1:]
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=a[0])
SIL = ('tree_', 'Icosphere', 'stream_flow'); MAL = ('M_grass', 'M_leaf', 'M_bark', 'M_water', 'M_stream', 'M_rock')
for o in list(bpy.data.objects):
    if o.name.startswith(SIL) or any(('_' + m) in o.name for m in MAL if m != 'M_bark'): bpy.data.objects.remove(o, do_unlink=True)
for o in [o for o in bpy.data.objects if o.type == 'MESH']:
    bm = bmesh.new(); bm.from_mesh(o.data); mn = [m.name if m else '' for m in o.data.materials]; M = o.matrix_world
    F = [f for f in bm.faces if (mn and mn[f.material_index].startswith(MAL) and not mn[f.material_index].startswith('M_bark.')) or (M @ f.calc_center_median()).x > 14.6 or ((M @ f.calc_center_median()).x < -7.5 and (M @ f.calc_center_median()).y > 20)]   # dere; model icindeki anit (oyunda ayri anit tasi var)
    bmesh.ops.delete(bm, geom=F, context='FACES'); bm.to_mesh(o.data); bm.free(); print('OBJ', o.name, len(o.data.polygons))
    if not o.data.polygons: bpy.data.objects.remove(o, do_unlink=True)
bpy.ops.export_scene.gltf(filepath=a[1], export_format='GLB', export_animations=False)
