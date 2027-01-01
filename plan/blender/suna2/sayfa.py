"""Butun binalar saglam + yikik: kontrol sayfasi"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
bpy.ops.wm.read_factory_settings(use_empty=True)
from binalar import *
O = sys.argv[sys.argv.index('--') + 1]; sc = bpy.context.scene; SEC = sys.argv[sys.argv.index('--') + 2].split(',') if len(sys.argv) > sys.argv.index('--') + 2 else []
W = bpy.data.worlds.new('w'); sc.world = W; W.use_nodes = True; W.node_tree.nodes['Background'].inputs[0].default_value = (.42, .60, .90, 1); W.node_tree.nodes['Background'].inputs[1].default_value = .75
s = bpy.data.lights.new('s', 'SUN'); s.energy = 3.6; s.color = (1, .94, .82); s.angle = .01; o = bpy.data.objects.new('s', s); o.rotation_euler = (math.radians(48), 0, math.radians(-38)); sc.collection.objects.link(o)
sc.render.engine = 'BLENDER_EEVEE_NEXT'; sc.eevee.taa_render_samples = 24; sc.view_settings.view_transform = 'Standard'; sc.render.resolution_x = 2400; sc.render.resolution_y = 1400; sc.render.image_settings.file_format = 'JPEG'
g = Ag(1); g.duz([(-300, -300, -.02), (300, -300, -.02), (300, 300, -.02), (-300, 300, -.02)], BETON, h('#c9ad82'), (0, 0, 1)); sc.collection.objects.link(bitir(g, 'zemin'))
c = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(c); sc.camera = c; c.data.lens = 36; c.data.clip_end = 900
def cek(ad, t, d, bak=(0, -1, .55)):
    t = V(t); c.location = t + V(bak).normalized() * d; c.rotation_euler = (t - c.location).to_track_quat('-Z', 'Y').to_euler(); sc.render.filepath = O + '/' + ad + '.jpg'; bpy.ops.render.render(write_still=True)
L = [a for a in B if (a in SEC or not SEC) and a not in ('kazekage', 'arena', 'gozcu')] if SEC != ['esya'] else []
for y in (0, 1):
    for i, ad in enumerate(L):
        o = B[ad](bool(y)); sc.collection.objects.link(o); o.location = ((i % 5) * 24, -(i // 10) * 400 - (i // 5 % 2) * 26 - y * 120, 0); o.rotation_euler[2] = .35; print('BINA', o.name, o['ucgen'], len(o.data.vertices))
for k in range((len(L) + 9) // 10):
    for y in (0, 1):
        cek('%s_%d' % (('saglam', 'yikik')[y], k), (48, -k * 400 - y * 120 - 8, 4), 98)
if not SEC or 'kazekage' in SEC:
    for y in (0, 1):
        o = B['kazekage'](bool(y)); sc.collection.objects.link(o); o.location = (400 + y * 60, 0, 0); print('BINA', o.name, o['ucgen'])
    cek('kazekage', (430, 15, 15), 125, (-.25, -1, .3))
for k, (ad, yer, hd, m) in enumerate((('arena', (3000, 0), (0, 0, 5), 190), ('gozcu', (3000, 2000), (0, 0, 22), 78))):
    if not SEC or ad in SEC:
        for y in (0, 1):
            o = B[ad](bool(y)); sc.collection.objects.link(o); o.location = (yer[0] + y * (190 if not k else 40), yer[1], 0); print('BINA', o.name, o['ucgen'])
        cek(ad, (yer[0] + (95 if not k else 20), yer[1], hd[2]), m * 1.35 if not k else m, (-.2, -1, .62 if not k else .2))
import esya
for i, (ad, (f, yer)) in enumerate(esya.E.items()):
    o = f(); sc.collection.objects.link(o); o.location = ((i % 6) * 4.6, 200 - (i // 6) * 4.6, 0); print('ESYA', ad, o['ucgen'])
cek('esya', (11.5, 195, .6), 23, (0, -1, .5))
import parca
for i, (ad, f) in enumerate(parca.PA.items()):
    for k, kw in enumerate(({}, {'uzak': True})):
        if k and ad not in ('kopru', 'kapi'):
            continue
        o = f(**kw); sc.collection.objects.link(o); o.location = (800 + (i % 4) * 9 if ad != 'kapi' else 815 + k * 45, 30 * (ad == 'kapi') + k * 5 + i // 4 * 8, 1); print('PARCA', ad, k, o['ucgen'])
cek('parca', (815, 12, 4), 42, (0, -1, .35))
g = Ag(1); g.duz([(-1500, 1500, -.02), (1500, 1500, -.02), (1500, 4500, -.02), (-1500, 4500, -.02)], BETON, h('#c9ad82'), (0, 0, 1)); sc.collection.objects.link(bitir(g, 'zemin2'))
for ad, o in parca.KANYON():
    sc.collection.objects.link(o); o.location = (0, 3000, 0); print('KANYON', ad, o['ucgen'])
c.data.clip_end = 5000; cek('kanyon', (900, 3000 + 450, 20), 300, (-1, -.5, .12)); cek('kanyon2', (0, 3000, 0), 2600, (0, -1, .6)); print('SAYFA_OK')
