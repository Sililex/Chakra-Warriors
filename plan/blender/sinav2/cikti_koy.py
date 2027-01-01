"""Kiri / Kumo / Iwa sinav yapilari -> assets/world_bl/sinav2/<ki|ku|iw>s_<ad>.glb; bina basina TEK cizim (UV2 katmani, koyun *_tek malzemesi). blender -b --python cikti_koy.py -- kiri|kumo|iwa [ad]"""
import sys, os, re, importlib; U = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, U)
import bpy
bpy.ops.wm.read_factory_settings(use_empty=True)
AR = sys.argv[sys.argv.index('--') + 1:]; K = AR[0]; M = importlib.import_module(K + '_s'); ON, TEK = {'kiri': ('kis_', 'KI_tek'), 'kumo': ('kus_', 'KU_tek'), 'iwa': ('iws_', 'IW_tek')}[K]
KOK = 'D:/Naruto 3D Game/godot/'; D = KOK + 'assets/world_bl/sinav2/'; os.makedirs(D, exist_ok=True); IMP = open(KOK + 'assets/world_bl/konoha/konoha_res_block_a.glb.import', encoding='utf8').read()


def tekle(o):
    me = o.data; u = me.uv_layers.new(name='UV2'); k = []; ADI = [m.name for m in me.materials]
    for p in me.polygons: k += [(min(p.material_index, 3) + .5) / 4, .5] * len(p.loop_indices)
    u.data.foreach_set('uv', k); me.uv_layers.active_index = 0; me.materials.clear(); me.materials.append(bpy.data.materials.get(TEK) or bpy.data.materials.new(TEK)); me.polygons.foreach_set('material_index', [0] * len(me.polygons)); me.update(); return ADI


for ad, f in M.B.items():
    if len(AR) > 1 and ad not in AR[1:]: continue
    L = [(f(False), 'yakin'), (f(False, 0, True), 'uzak'), (f(False, 0, True, True), 'kaba-colonly')]; uc = [o['ucgen'] for o, n in L]
    for o in bpy.data.objects: o.select_set(False)
    for o, n in L:
        bpy.context.scene.collection.objects.link(o); o.name = n; o.data.name = n; o.select_set(True)
        if n.endswith('-colonly'): o.data.materials.clear()
        else: mz = tekle(o)
    bpy.ops.export_scene.gltf(filepath=D + ON + ad + '.glb', export_format='GLB', use_selection=True, export_apply=True, export_yup=True, export_image_format='NONE', export_vertex_color='ACTIVE', export_animations=False)
    s = re.sub(r'\nuid=.*|\npath=.*|\ndest_files=.*', '', IMP).replace('konoha/konoha_res_block_a.glb', 'sinav2/' + ON + ad + '.glb').replace('_subresources={}', '_subresources={"materials": {"%s": {"use_external/enabled": true,"use_external/path": "res://assets/world_bl/%s2/%s.tres"}}}' % (TEK, K, TEK)).replace('ensure_tangents=true', 'ensure_tangents=false')
    if not os.path.exists(D + ON + ad + '.glb.import'): open(D + ON + ad + '.glb.import', 'w', encoding='utf8', newline='\n').write(s)
    print('CIKTI', ON + ad, uc, mz); [bpy.data.objects.remove(o) for o, n in L]
print('CIKTI_OK')
