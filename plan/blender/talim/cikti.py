"""Talim sahasi ciktisi: blender -b --python cikti.py -- <koy> [yaz] : resim (_tmp/talim/<koy>_*.jpg); 'yaz' ile oyun modeli <on>_talim.glb (yakin + uzak + carpisma,
koyun kendi dizi dokusu / malzemesi) ve olcu dosyasina ayak izi."""
import sys, os, json, re, math; U = os.path.dirname(os.path.abspath(__file__)); UB = os.path.dirname(U); A = sys.argv[sys.argv.index('--') + 1:]; KOY = A[0]
sys.path[:0] = [os.path.join(UB, KOY + '2'), U]
import bpy
bpy.ops.wm.read_factory_settings(use_empty=True)
import talim as t
from binalar import *
ON = dict(kusa='ks', oto='ot', yu='yu', shimo='sm', taki='tk', nami='nm', tani='tn', uzushio='uz', tetsu='tt', kiri='ki', iwa='iw', ame='am')[KOY]
KOK = 'D:/Naruto 3D Game/godot/'; D = KOK + 'assets/world_bl/%s2/' % KOY; O = 'D:/Naruto 3D Game/_tmp/talim/'; os.makedirs(O, exist_ok=True); AD = ON + '_talim'; TEK = ON.upper() + '_tek'


def yap(uzak=False, kati=False, ad=AD): g = Ag(77, False, None, 9, 20, (0, 0), uzak); g.kati = kati; t.T_[KOY](g); return bitir(g, ad)


def tekle(o):
    me = o.data; u = me.uv_layers.new(name='UV2'); k = []
    for p in me.polygons: k += [(min(p.material_index, 3) + .5) / 4, .5] * len(p.loop_indices)
    u.data.foreach_set('uv', k); me.uv_layers.active_index = 0; me.materials.clear(); me.materials.append(bpy.data.materials.get(TEK) or bpy.data.materials.new(TEK)); me.polygons.foreach_set('material_index', [0] * len(me.polygons)); me.update()


sc = bpy.context.scene
if 'yaz' in A:
    y, u, k = yap(), yap(True), yap(True, True); q = [v.co for v in y.data.vertices]; FP = [round(min(p.x for p in q), 2), round(max(p.x for p in q), 2), round(max(p.y for p in q), 2), round(-min(p.y for p in q), 2)]; YUK = round(max(p.z for p in q), 2)
    print('CIKTI', AD, y['ucgen'], u['ucgen'], FP, YUK)
    for o, n in ((y, 'yakin'), (u, 'uzak'), (k, 'kaba-colonly')):
        sc.collection.objects.link(o); o.name = n; o.data.name = n; o.select_set(True)
        if n.endswith('-colonly'): o.data.materials.clear()
        else: tekle(o)
    bpy.ops.export_scene.gltf(filepath=D + AD + '.glb', export_format='GLB', use_selection=True, export_apply=True, export_yup=True, export_image_format='NONE', export_vertex_color='ACTIVE', export_animations=False)
    orn = next(f for f in sorted(os.listdir(D)) if f.startswith(ON + '_') and '_talim' not in f and '_yikik' not in f and f.endswith('.glb.import')); s = re.sub(r'\nuid=.*|\npath=.*|\ndest_files=.*', '', open(D + orn, encoding='utf8').read()).replace(orn[:-7], AD + '.glb')
    if not os.path.exists(D + AD + '.glb.import'): open(D + AD + '.glb.import', 'w', encoding='utf8', newline='\n').write(s)
    F = KOK + 'data/world/sehir/%s_olcu.json' % KOY; J = json.load(open(F, encoding='utf8')); J['FP'][AD] = FP; J['YUK'][AD] = YUK; json.dump(J, open(F, 'w', encoding='utf8')); print('YAZ_OK', KOY)
else:
    W = bpy.data.worlds.new('w'); sc.world = W; W.use_nodes = True; b = W.node_tree.nodes['Background']; b.inputs[0].default_value = (.55, .64, .76, 1); b.inputs[1].default_value = .9
    s = bpy.data.lights.new('s', 'SUN'); s.energy = 2.4; s.color = (1, .95, .88); s.angle = .05; o = bpy.data.objects.new('s', s); o.rotation_euler = (math.radians(48), 0, math.radians(-38)); sc.collection.objects.link(o)
    sc.render.engine = 'BLENDER_EEVEE_NEXT'; sc.eevee.taa_render_samples = 16; sc.view_settings.view_transform = 'Standard'; sc.render.resolution_x = 1280; sc.render.resolution_y = 720; sc.render.image_settings.file_format = 'JPEG'
    g = Ag(1); g.duz([(-200, -200, -.02), (200, -200, -.02), (200, 200, -.02), (-200, 200, -.02)], SIVA, h('#6f8455'), (0, 0, 1)); sc.collection.objects.link(bitir(g, 'zemin'))
    g = Ag(2); [e.talim_kuklasi(g, x, 0.) for x in (-5, 0, 5)]; g.boru([(0, -12, 0), (0, -12, 1.45)], .24, h('#d0703a'), 10, DUZ); e.top(g, (0, -12, 1.62), .2, h('#e0b48a'), 10); sc.collection.objects.link(bitir(g, 'olcek'))   # boy olcusu 1.8 m
    o = yap(); sc.collection.objects.link(o); print('UCGEN', KOY, o['ucgen'])
    c = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(c); sc.camera = c; c.data.lens = 30; c.data.clip_end = 900
    for ad, p, q in (('on', (0, -33, 9.5), (0, 3, 1.6)), ('goz', (-7, -21, 2.4), (3, 8, 2.6)), ('yan', (30, -14, 13), (0, 3, 1))):
        c.location = p; c.rotation_euler = (V(q) - V(p)).to_track_quat('-Z', 'Y').to_euler(); sc.render.filepath = O + KOY + '_' + ad + '.jpg'; bpy.ops.render.render(write_still=True)
    print('RESIM_OK', KOY)
