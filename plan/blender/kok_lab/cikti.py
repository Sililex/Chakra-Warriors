"""blender -b --python cikti.py -> godot/assets/world_bl/kok_lab/kl_{ic,dis,kap}.glb ; malzeme basina tek parca (tas+isik tek ag, cam ve sivi saydam ayri)"""
import sys, os, re; U = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, U)
import bpy
bpy.ops.wm.read_factory_settings(use_empty=True)
import lab as N; S = N.S
src = open('D:/Naruto 3D Game/plan/blender/yilan_ini/cikti.py', encoding='utf8').read(); src = src[src.index('KOK ='):src.rindex('\nyaz(')].replace('yilan_ini', 'kok_lab').replace("'siginak/'", "'kok_lab/'"); S.malzemeler(); exec(src)


def mal(ad, renk, alfa, em, guc, puruz):
    m = bpy.data.materials.new(ad); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*renk, 1); b.inputs['Alpha'].default_value = alfa; b.inputs['Roughness'].default_value = puruz; b.inputs['Emission Color'].default_value = (*em, 1); b.inputs['Emission Strength'].default_value = guc
    if alfa < 1: m.surface_render_method = 'BLENDED'
    m.use_backface_culling = False; return m


CM = mal('KL_cam', (.62, .85, .8), .26, (0, 0, 0), 0, .06); SV = mal('KL_sivi', (.12, .46, .27), .72, (.05, .40, .20), .5, .25); esk = tekle


def tekle(o):
    if not o.name.startswith(('cam', 'sivi')): return esk(o)
    me = o.data; me.materials.clear(); me.materials.append(CM if o.name.startswith('cam') else SV); me.polygons.foreach_set('material_index', [0] * len(me.polygons)); me.update()


yaz('kl_ic', [(o, n) for o, n in zip(N.ic(), ('ic', 'cam', 'sivi'))] + [(N.ic(True)[0], 'kaba-colonly')])
yaz('kl_dis', [(o, o.name.split('.')[0]) for o in N.dis()] + [(N.dis(True)[0], 'kaba-colonly')])
yaz('kl_kap', [(o, n) for o, n in zip(N.kap(), ('ic', 'cam', 'sivi'))])
print('CIKTI_OK')
