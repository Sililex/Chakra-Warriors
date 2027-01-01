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
for y in (0, 1):
    for i, (ad, f) in enumerate((a, b) for a, b in B.items() if a in SEC or not SEC):
        o = f(bool(y)); sc.collection.objects.link(o); o.location = ((i % 6) * 19, -(i // 6) * 24 - y * 120, 0); o.rotation_euler[2] = .42; print('BINA', o.name, o['ucgen'], len(o.data.vertices))
c = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(c); sc.camera = c; c.data.lens = 36
for k, y in (('saglam', -10), ('yikik', -130)) if SEC != ['yok'] else ():
    t = V((47.5, y, 4)); c.location = t + V((0, -88, 50)); c.rotation_euler = (t - c.location).to_track_quat('-Z', 'Y').to_euler(); sc.render.filepath = O + '/' + k + '.jpg'; bpy.ops.render.render(write_still=True)
import esya
L = [(a, f) for a, (f, y) in esya.E.items() if a.startswith('m_')]
for i, (ad, f) in enumerate(L):
    o = f(); sc.collection.objects.link(o); o.location = ((i % 5) * 5.4, 200 - (i // 5) * 5, 0) if ad != 'm_avlu' else (0, 300, 0); print('ESYA', ad, o['ucgen'])
t = V((10.8, 195, .8)); c.location = t + V((0, -21, 10)); c.rotation_euler = (t - c.location).to_track_quat('-Z', 'Y').to_euler(); sc.render.filepath = O + '/mekan.jpg'; bpy.ops.render.render(write_still=True)
t = V((0, 300, 0)); c.location = t + V((6, -30, 15)); c.rotation_euler = (t - c.location).to_track_quat('-Z', 'Y').to_euler(); sc.render.filepath = O + '/avlu.jpg'; bpy.ops.render.render(write_still=True)
print('SAYFA_OK')
