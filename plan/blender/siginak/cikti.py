"""Kacak siginagi -> godot/assets/world_bl/siginak/sg_<ad>.glb. Tek cizim: IW_tek (UV2 katman) + kendinden isikli parcalar (fener, mum) SG_isik. blender -b --python cikti.py"""
import sys, os, re; U = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, U)
import bpy
bpy.ops.wm.read_factory_settings(use_empty=True)
import siginak as S
KOK = 'D:/Naruto 3D Game/godot/'; D = KOK + 'assets/world_bl/siginak/'; os.makedirs(D, exist_ok=True); IMP = open(KOK + 'assets/world_bl/sinav2/iws_kule.glb.import', encoding='utf8').read()
IS = bpy.data.materials.new('SG_isik'); IS.use_nodes = True; b = IS.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (1, .55, .16, 1); b.inputs['Emission Color'].default_value = (1, .5, .14, 1); b.inputs['Emission Strength'].default_value = 1.6; b.inputs['Roughness'].default_value = 1


def tekle(o):
    me = o.data; u = me.uv_layers.new(name='UV2'); k = []; mi = [1 if p.material_index == S.ISIK else 0 for p in me.polygons]
    for p in me.polygons: k += [(min(p.material_index, 3) + .5) / 4, .5] * len(p.loop_indices)
    u.data.foreach_set('uv', k); me.uv_layers.active_index = 0; me.materials.clear(); me.materials.append(bpy.data.materials.get('IW_tek') or bpy.data.materials.new('IW_tek')); any(mi) and me.materials.append(IS); me.polygons.foreach_set('material_index', mi); me.update()


def yaz(ad, L):
    for o in bpy.data.objects: o.select_set(False)
    for o, n in L:
        bpy.context.scene.collection.objects.link(o); o.name = n; o.data.name = n; o.select_set(True)
        if n.endswith('-colonly'): o.data.materials.clear()
        else: tekle(o)
    print('CIKTI', ad, [(n, o['ucgen'], sum(p.material_index for p in o.data.polygons)) for o, n in L])
    bpy.ops.export_scene.gltf(filepath=D + ad + '.glb', export_format='GLB', use_selection=True, export_apply=True, export_yup=True, export_image_format='NONE', export_vertex_color='ACTIVE', export_animations=False)
    if not os.path.exists(D + ad + '.glb.import'): open(D + ad + '.glb.import', 'w', encoding='utf8', newline='\n').write(re.sub(r'\nuid=.*|\npath=.*|\ndest_files=.*', '', IMP).replace('sinav2/iws_kule.glb', 'siginak/' + ad + '.glb'))
    [bpy.data.objects.remove(o) for o, n in L]


yaz('sg_dis', [(S.dis(), 'yakin'), (S.dis(True), 'uzak'), (S.dis(True, True), 'kaba-colonly')])
yaz('sg_ic', [(S.ic(), 'ic'), (S.ic(True, True), 'kaba-colonly')])
for a in S.ESYA: yaz('sg_' + a, [(S.esya(a), 'yakin'), (S.esya(a, True), 'kaba-colonly')])
print('CIKTI_OK')
