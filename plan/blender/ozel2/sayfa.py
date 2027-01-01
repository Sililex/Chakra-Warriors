import sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
bpy.ops.wm.read_factory_settings(use_empty=True)
from binalar import *
O = sys.argv[sys.argv.index('--') + 1]; sc = bpy.context.scene; W = bpy.data.worlds.new('w'); sc.world = W; W.use_nodes = True; W.node_tree.nodes['Background'].inputs[0].default_value = (.55, .64, .76, 1); W.node_tree.nodes['Background'].inputs[1].default_value = .9
s = bpy.data.lights.new('s', 'SUN'); s.energy = 2.4; s.color = (1, .95, .88); s.angle = .05; o = bpy.data.objects.new('s', s); o.rotation_euler = (math.radians(48), 0, math.radians(-38)); sc.collection.objects.link(o)
sc.render.engine = 'BLENDER_EEVEE_NEXT'; sc.eevee.taa_render_samples = 24; sc.view_settings.view_transform = 'Standard'; sc.render.resolution_x = 2000; sc.render.resolution_y = 1000; sc.render.image_settings.file_format = 'JPEG'
g = Ag(1); g.duz([(-900, -900, -.02), (2400, -900, -.02), (2400, 900, -.02), (-900, 900, -.02)], BETON, h('#8f9088'), (0, 0, 1)); sc.collection.objects.link(bitir(g, 'zemin'))
c = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(c); sc.camera = c; c.data.lens = 36; c.data.clip_end = 3000


def cek(ad, t, d, bak=(0, -1, .4)):
    t = V(t); c.location = t + V(bak).normalized() * d; c.rotation_euler = (t - c.location).to_track_quat('-Z', 'Y').to_euler(); sc.render.filepath = O + '/' + ad + '.jpg'; bpy.ops.render.render(write_still=True)


L = [a for a in B if a not in ('iskelet', 'aka_dag')]
for i, ad in enumerate(L): o = B[ad](); sc.collection.objects.link(o); o.location = ((i % 5) * 52, (i // 5) * 62, 0); print('BINA', ad, o['ucgen'], B[ad](False, 0, True)['ucgen'])
o = B['iskelet'](); sc.collection.objects.link(o); o.location = (600, 0, 0); print('BINA iskelet', o['ucgen']);
o = B['aka_dag'](); sc.collection.objects.link(o); o.location = (0, 500, 0); cek('k5', (0, 510, 22), 150, (-.35, -1, .25)); cek('k1', (4, 62, 16), 85, (0, -1, .62)); cek('k4', (190, 10, 18), 95, (-.5, -1, .4)); cek('k2', (600, 0, 14), 120, (-.6, -1, .35)); print('SAYFA_OK')
