import sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
bpy.ops.wm.read_factory_settings(use_empty=True)
from binalar import *
O = sys.argv[sys.argv.index('--') + 1]; sc = bpy.context.scene; W = bpy.data.worlds.new('w'); sc.world = W; W.use_nodes = True; W.node_tree.nodes['Background'].inputs[0].default_value = (.55, .64, .76, 1); W.node_tree.nodes['Background'].inputs[1].default_value = .9
s = bpy.data.lights.new('s', 'SUN'); s.energy = 2.4; s.color = (1, .95, .88); s.angle = .05; o = bpy.data.objects.new('s', s); o.rotation_euler = (math.radians(48), 0, math.radians(-38)); sc.collection.objects.link(o)
sc.render.engine = 'BLENDER_EEVEE_NEXT'; sc.eevee.taa_render_samples = 24; sc.view_settings.view_transform = 'Standard'; sc.render.resolution_x = 2000; sc.render.resolution_y = 1000; sc.render.image_settings.file_format = 'JPEG'
g = Ag(1); g.duz([(-400, -400, -.02), (400, -400, -.02), (400, 400, -.02), (-400, 400, -.02)], BETON, h('#8f9088'), (0, 0, 1)); sc.collection.objects.link(bitir(g, 'zemin'))
c = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(c); sc.camera = c; c.data.lens = 36; c.data.clip_end = 900


def cek(ad, t, d, bak=(0, -1, .4)):
    t = V(t); c.location = t + V(bak).normalized() * d; c.rotation_euler = (t - c.location).to_track_quat('-Z', 'Y').to_euler(); sc.render.filepath = O + '/' + ad + '.jpg'; bpy.ops.render.render(write_still=True)


L = [a for a in B if a not in ('salon', 'arena', 'buz')]
for i, ad in enumerate(L): o = B[ad](); sc.collection.objects.link(o); o.location = ((i % 4) * 23, -(i // 4) * 30, 0); print('BINA', ad, o['ucgen'], B[ad](False, 0, True)['ucgen'])
o = B['salon'](); sc.collection.objects.link(o); o.location = (250, 0, 0); print('BINA tsuchikage', o['ucgen']); o = B['arena'](); sc.collection.objects.link(o); o.location = (450, 0, 0); print('BINA arena', o['ucgen'])
o = B['buz'](); sc.collection.objects.link(o); o.location = (340, 320, 0); print('BINA buz', o['ucgen']); cek('k1', (40, -24, 4), 92, (0, -1, .55)); cek('k2', (268, 60, 34), 190, (-.2, -1, .16)); print('SAYFA_OK')
