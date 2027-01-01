"""Akatsuki ini -> godot/assets/world_bl/akatsuki2/: ak_ic.glb (salon + esya + carpisma), ak_gedo.glb (heykel, cene, goz_0..8, carpisma). Doku: AK_tek.tres (ak_dizi 4 katman, UV2.x)."""
import sys, os, re, json; U = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, U)
import bpy
bpy.ops.wm.read_factory_settings(use_empty=True)
import magara as S
KOK = 'D:/Naruto 3D Game/godot/'; D = KOK + 'assets/world_bl/akatsuki2/'; os.makedirs(D, exist_ok=True); IMP = open(KOK + 'assets/world_bl/sinav2/iws_kule.glb.import', encoding='utf8').read().replace('IW_tek', 'AK_tek').replace('world_bl/iwa2/AK_tek', 'world_bl/akatsuki2/AK_tek')
assert 'akatsuki2/AK_tek.tres' in IMP
open(D + 'AK_tek.tres', 'w', encoding='utf8', newline='\n').write(open(KOK + 'assets/world_bl/iwa2/IW_tek.tres', encoding='utf8').read().replace('iwa2/iw_dizi', 'akatsuki2/ak_dizi').replace('IW_tek', 'AK_tek'))
if not os.path.exists(D + 'ak_dizi.png.import'): open(D + 'ak_dizi.png.import', 'w', encoding='utf8', newline='\n').write(re.sub(r'\nuid=.*|\npath.*|\ndest_files=.*', '', open(KOK + 'assets/world_bl/iwa2/iw_dizi.png.import', encoding='utf8').read()).replace('iwa2/iw_dizi', 'akatsuki2/ak_dizi'))
def isikli(ad, renk, guc):
    m = bpy.data.materials.new(ad); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = renk; b.inputs['Emission Color'].default_value = renk; b.inputs['Emission Strength'].default_value = guc; return m
MZ = {S.KOR: isikli('AK_kor', (1, .42, .10, 1), 3.), S.AY: isikli('AK_ay', (.62, .74, 1, 1), 1.6)}; gz = isikli('AK_goz', (1, 1, 1, 1), 0.); gz.node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value = (.55, .42, .85, 1); gz.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = .35; MZ[S.GZ] = gz


def tekle(o):
    me = o.data; u = me.uv_layers.new(name='UV2'); k = []; mi = []; me_m = [bpy.data.materials.get('AK_tek') or bpy.data.materials.new('AK_tek')]
    for p in me.polygons:
        m = p.material_index
        if m in MZ and MZ[m] not in me_m: me_m.append(MZ[m])
        mi.append(me_m.index(MZ[m]) if m in MZ else 0); k += [(min(m, 3) + .5) / 4, .5] * len(p.loop_indices)
    u.data.foreach_set('uv', k); me.uv_layers.active_index = 0; me.materials.clear(); [me.materials.append(m) for m in me_m]; me.polygons.foreach_set('material_index', mi); me.update()


def yaz(ad, L):
    for o in bpy.data.objects: o.select_set(False)
    for o, n in L:
        bpy.context.scene.collection.objects.link(o); o.name = n; o.data.name = n; o.select_set(True); o.data.materials.clear() if n.endswith('-colonly') else tekle(o)
    print('CIKTI', ad, [(n, o['ucgen']) for o, n in L]); bpy.ops.export_scene.gltf(filepath=D + ad + '.glb', export_format='GLB', use_selection=True, export_apply=True, export_yup=True, export_image_format='NONE', export_vertex_color='ACTIVE', export_animations=False)
    if not os.path.exists(D + ad + '.glb.import'): open(D + ad + '.glb.import', 'w', encoding='utf8', newline='\n').write(re.sub(r'\nuid=.*|\npath=.*|\ndest_files=.*', '', IMP).replace('sinav2/iws_kule.glb', 'akatsuki2/' + ad + '.glb'))
    [bpy.data.objects.remove(o) for o, n in L]


yaz('ak_ic', [(S.ic(), 'ic'), (S.katilar(), 'kaba-colonly')])
yaz('ak_gedo', [(S.yap('h', S.heykel), 'heykel'), (S.yap('c', S.cene), 'cene')] + [(S.yap('g', lambda g, i=i: S.goz(g, i)), 'goz_%d' % i) for i in range(9)] + [(S.heykel_kati(), 'kaba-colonly')])
P = S.uclar(); print('UCLAR', [[round(v, 2) for v in (p.x, p.z, -p.y)] for p in P]); print('AKCIKTI_OK')
