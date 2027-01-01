"""Chunin sinavi bolgelerinin modelleri -> assets/world_bl/sinav2/sn_<ad>.glb (yakin + uzak + carpisma). Malzemeler suna2'nin ortak dortlusu (yeni doku yok)."""
import sys, os, json, re; U = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, U)
import bpy
bpy.ops.wm.read_factory_settings(use_empty=True)
from binalar import *
KOK = 'D:/Naruto 3D Game/godot/'; D = KOK + 'assets/world_bl/sinav2/'; os.makedirs(D, exist_ok=True)
IMP = open(KOK + 'assets/world_bl/konoha/konoha_res_block_a.glb.import', encoding='utf8').read()
SEC = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []


def yaz(ad, L):
    for o in bpy.data.objects: o.select_set(False)
    for o, n in L:
        bpy.context.scene.collection.objects.link(o); o.name = n; o.data.name = n; o.select_set(True)
        if n.endswith('-colonly'): o.data.materials.clear()
    bpy.ops.export_scene.gltf(filepath=D + ad + '.glb', export_format='GLB', use_selection=True, export_apply=True, export_yup=True, export_image_format='NONE', export_vertex_color='ACTIVE', export_animations=False)
    sub = ','.join('"%s": {"use_external/enabled": true,"use_external/path": "res://assets/world_bl/suna2/%s.tres"}' % (m, m) for m in ('S2_siva', 'S2_kaya', 'S2_beton', 'S2_parca', 'S2_bez'))
    s = re.sub(r'\nuid=.*|\npath=.*|\ndest_files=.*', '', IMP).replace('konoha/konoha_res_block_a.glb', 'sinav2/' + ad + '.glb').replace('_subresources={}', '_subresources={"materials": {%s}}' % sub).replace('ensure_tangents=true', 'ensure_tangents=false')
    if not os.path.exists(D + ad + '.glb.import'): open(D + ad + '.glb.import', 'w', encoding='utf8', newline='\n').write(s)
    print('CIKTI', ad, [o['ucgen'] for o, n in L if 'ucgen' in o]); [bpy.data.objects.remove(o) for o, n in L]


for ad, f in B.items():
    if not SEC or ad in SEC: yaz('sn_' + ad, [(f(False), 'yakin'), (f(False, 0, True), 'uzak'), (f(False, 0, True, True), 'kaba-colonly')])
print('CIKTI_OK')
