"""Kiri / Kumo / Iwa sinav yapilarinin kontrol goruntusu: blender -b --python sahne.py -- kiri|kumo|iwa CIKTI"""
import sys, os, math, importlib; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
bpy.ops.wm.read_factory_settings(use_empty=True)
KOY_, O = sys.argv[sys.argv.index('--') + 1:][:2]; M = importlib.import_module(KOY_ + '_s'); from mathutils import Vector as V; B = M.B
sc = bpy.context.scene; W = bpy.data.worlds.new('w'); sc.world = W; W.use_nodes = True; n = W.node_tree.nodes['Background'].inputs; n[0].default_value = (.55, .64, .76, 1); n[1].default_value = .9
s = bpy.data.lights.new('s', 'SUN'); s.energy = 2.4; s.color = (1, .95, .88); s.angle = .05; o = bpy.data.objects.new('s', s); o.rotation_euler = (math.radians(48), 0, math.radians(-38)); sc.collection.objects.link(o)
sc.render.engine = 'BLENDER_EEVEE_NEXT'; sc.eevee.taa_render_samples = 24; sc.view_settings.view_transform = 'Standard'; sc.render.image_settings.file_format = 'JPEG'; sc.render.resolution_x = sc.render.resolution_y = 1000
g = M.Ag(1); g.duz([(-900, -900, -.02), (2400, -900, -.02), (2400, 900, -.02), (-900, 900, -.02)], M.BETON, M.h('#8f9088'), (0, 0, 1)); sc.collection.objects.link(M.bitir(g, 'zemin'))
c = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(c); sc.camera = c; c.data.lens = 36; c.data.clip_end = 3000; x = 0.
for ad, f in B.items():
    o = f(); sc.collection.objects.link(o); q = [v.co for v in o.data.vertices]; w = max(p.x for p in q) - min(p.x for p in q); o.location.x = x - min(p.x for p in q); b = max(p.z for p in q); d = max(p.y for p in q) - min(p.y for p in q)
    print('BINA', ad, o['ucgen'], f(False, 0, True)['ucgen'], f(False, 0, True, True)['ucgen'], 'en %.1f boy %.1f derin %.1f' % (w, b, d))
    def cek(k, t, uz, bak): t = V(t); c.location = t + V(bak).normalized() * uz; c.rotation_euler = (t - c.location).to_track_quat('-Z', 'Y').to_euler(); sc.render.filepath = '%s/%s_%s%s.jpg' % (O, KOY_, ad, k); bpy.ops.render.render(write_still=True)
    m = max(w, b, d); cek('', (x + w / 2, (min(p.y for p in q) + max(p.y for p in q)) / 2, b * .48), m * 1.45, (-.45, -1, .2)); 'kule' in ad and cek('_kapi', (x + w / 2, 2, 5), 27, (-.4, -1, .22)); x += w + 40
