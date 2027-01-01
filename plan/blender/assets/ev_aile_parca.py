"""Küçük oyuncu evlerinin (8 x 8 m) aile eşyası: ocaklı mutfak + futon. Kaynak int_home.glb'nin kendi parçaları; malzeme başına tek parça."""
import bpy, os, math
from mathutils import Matrix, Vector
R = "D:/Naruto 3D Game/godot/assets/world_bl/interiors/"
def al(ad, sec):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=R + "int/int_home.glb")
    bpy.context.scene.frame_set(1)
    obs = [(o, sec(o.name)) for o in bpy.data.objects if o.type == 'MESH' and sec(o.name) is not None]
    print("CIKTI", ad, [o.name for o, _ in obs])
    par = []
    for o, (tasi, yerel) in obs:
        me = o.data.copy(); me.transform((Matrix() if yerel else o.matrix_world)); me.transform(Matrix.Translation(Vector(tasi)))
        n = bpy.data.objects.new(o.name.split('.')[0], me); par.append(n)
    keep = set(par)
    for o in list(bpy.data.objects):
        if o not in keep: bpy.data.objects.remove(o)
    for n in par: bpy.context.collection.objects.link(n)
    col = [n for n in par if '-col' in n.name]; gor = [n for n in par if n not in col]
    bpy.ops.object.select_all(action='DESELECT')
    for n in gor: n.select_set(True)
    bpy.context.view_layer.objects.active = gor[0]; bpy.ops.object.join(); gor[0].name = ad
    for m in col: m.name = ad + "_c%d-colonly" % col.index(m)
    bpy.ops.export_scene.gltf(filepath=R + "oda/%s.glb" % ad, export_format='GLB', export_animations=False, export_vertex_color='ACTIVE') if 'export_vertex_color' in bpy.ops.export_scene.gltf.get_rna_type().properties else bpy.ops.export_scene.gltf(filepath=R + "oda/%s.glb" % ad, export_format='GLB', export_animations=False)
    bs = [v.co for v in gor[0].data.vertices]
    print("CIKTI", ad, [round(min(b[i] for b in bs), 2) for i in range(3)], [round(max(b[i] for b in bs), 2) for i in range(3)], len(gor[0].data.polygons), [m.name for m in gor[0].data.materials])
    # onizleme
    for i, a in enumerate((60, 240)):
        c = bpy.data.objects.new("c%d" % i, bpy.data.cameras.new("c")); bpy.context.collection.objects.link(c)
        d = Vector((math.cos(math.radians(a)) * 3, math.sin(math.radians(a)) * 3, 2.2)); c.location = d
        c.rotation_euler = (Vector((0, 0, .4)) - d).to_track_quat('-Z', 'Y').to_euler(); s = bpy.context.scene; s.camera = c
        s.render.engine = 'BLENDER_WORKBENCH'; s.display.shading.color_type = 'MATERIAL'; s.render.resolution_x = 480; s.render.resolution_y = 360
        s.render.filepath = "D:/Naruto 3D Game/_tmp/evparca/%s_%d.png" % (ad, i); bpy.ops.render.render(write_still=True)
def mutfak(n):
    b = n.split('.')[0]
    if b.startswith(('f_kitchen_mesh', 'kitchen_col')): return ((0.35, 0, 0), True)
    if b.startswith(('kamado', 'pot')) and b != 'pot_lid': return ((-4.6, -0.42, 0), False)   # ocak, tezgâhın soluna
    return None
def futon(n):
    return ((0, 0, 0), True) if n.split('.')[0].startswith(('f_futon_mesh', 'futon_col')) else None
al("ev_mutfak", mutfak); al("ev_futon", futon)
