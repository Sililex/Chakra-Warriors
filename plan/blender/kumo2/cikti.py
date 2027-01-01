"""Kumogakure oyun ciktisi: ku_<ad>.glb = yakin + uzak + carpisma; bina basina TEK cizim (doku katmani UV2.x, malzeme KU_tek = ku_dizi.png)."""
import sys, os, json, re; U = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, U)
import bpy
bpy.ops.wm.read_factory_settings(use_empty=True)
from binalar import *
KOK = 'D:/Naruto 3D Game/godot/'; D = KOK + 'assets/world_bl/kumo2/'; os.makedirs(D, exist_ok=True); K2 = KOK + 'assets/world_bl/konoha2/'
IMP = open(KOK + 'assets/world_bl/konoha/konoha_res_block_a.glb.import', encoding='utf8').read()


def tekle(o):
    me = o.data; u = me.uv_layers.new(name='UV2'); k = []
    for p in me.polygons: k += [(min(p.material_index, 3) + .5) / 4, .5] * len(p.loop_indices)
    u.data.foreach_set('uv', k); me.uv_layers.active_index = 0; me.materials.clear(); me.materials.append(bpy.data.materials.get('KU_tek') or bpy.data.materials.new('KU_tek')); me.polygons.foreach_set('material_index', [0] * len(me.polygons)); me.update()


def yaz(ad, L):
    for o in bpy.data.objects: o.select_set(False)
    for o, n in L:
        bpy.context.scene.collection.objects.link(o); o.name = n; o.data.name = n; o.select_set(True)
        if n.endswith('-colonly'): o.data.materials.clear()
        else: tekle(o)
    bpy.ops.export_scene.gltf(filepath=D + ad + '.glb', export_format='GLB', use_selection=True, export_apply=True, export_yup=True, export_image_format='NONE', export_vertex_color='ACTIVE', export_animations=False)
    s = re.sub(r'\nuid=.*|\npath=.*|\ndest_files=.*', '', IMP).replace('konoha/konoha_res_block_a.glb', 'kumo2/' + ad + '.glb').replace('_subresources={}', '_subresources={"materials": {"KU_tek": {"use_external/enabled": true,"use_external/path": "res://assets/world_bl/kumo2/KU_tek.tres"}}}').replace('ensure_tangents=true', 'ensure_tangents=false')
    if not os.path.exists(D + ad + '.glb.import'): open(D + ad + '.glb.import', 'w', encoding='utf8', newline='\n').write(s)
    for o, n in L: bpy.data.objects.remove(o)


FP, YUK = {}, {}
for ad, f in B.items():
    o = f(); q = [v.co for v in o.data.vertices if .15 < v.co.z < 2.2]; FP['ku_' + ad] = [round(min(p.x for p in q), 2), round(max(p.x for p in q), 2), round(max(p.y for p in q), 2), round(-min(p.y for p in q), 2)]; YUK['ku_' + ad] = round(max(v.co.z for v in o.data.vertices), 2)
    yaz('ku_' + ad, [(o, 'yakin'), (f(False, 0, True), 'uzak'), (f(False, 0, True, True), 'kaba-colonly')]); print('CIKTI', ad, FP['ku_' + ad], YUK['ku_' + ad])
t = re.sub(r'\nuid=.*|\npath.*|\ndest_files=.*', '', open(K2 + 'k2_dizi.png.import', encoding='utf8').read()).replace('konoha2/k2_dizi.png', 'kumo2/ku_dizi.png')
if not os.path.exists(D + 'ku_dizi.png.import'): open(D + 'ku_dizi.png.import', 'w', encoding='utf8', newline='\n').write(t)
open(D + 'KU_tek.tres', 'w', encoding='utf8', newline='\n').write(open(K2 + 'K2_tek.tres', encoding='utf8').read().replace('konoha2/k2_dizi.png', 'kumo2/ku_dizi.png').replace('K2_tek', 'KU_tek'))
json.dump(dict(FP=FP, YUK=YUK, DAM={'ku_' + k: v for k, v in DAM.items()}), open(KOK + 'data/world/sehir/kumo_olcu.json', 'w')); print('CIKTI_OK')
