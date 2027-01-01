"""kontrol goruntusu: blender -b --python sahne.py -- CIKTI_KLASORU"""
import sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
bpy.ops.wm.read_factory_settings(use_empty=True)
O = sys.argv[sys.argv.index('--') + 1]; import ini as N; S = N.S; from mathutils import Vector as V
sc = bpy.context.scene; W = bpy.data.worlds.new('w'); sc.world = W; W.use_nodes = True; W.node_tree.nodes['Background'].inputs[0].default_value = (.10, .14, .14, 1); W.node_tree.nodes['Background'].inputs[1].default_value = 1.1
sc.render.engine = 'BLENDER_EEVEE_NEXT'; sc.eevee.taa_render_samples = 12; sc.view_settings.view_transform = 'Standard'; sc.render.image_settings.file_format = 'JPEG'; sc.render.resolution_x, sc.render.resolution_y = 1120, 630
m = S.malzemeler()
o = N.ini(); sc.collection.objects.link(o); print('UCGEN', o.get('ucgen'), [round(v, 1) for v in o.dimensions])
def isik(p, w, r=(1, .58, .26)): l = bpy.data.lights.new('l', 'POINT'); l.energy = w; l.color = r; l.shadow_soft_size = .25; q = bpy.data.objects.new('l', l); q.location = p; sc.collection.objects.link(q)
for a, b in N.YOL:
    p, d = N.agiz(a, b); [isik((*(p + N.np.array([-d[1], d[0]]) * s * 2.4 - d * .9), 2.1), 55) for s in (-1, 1)]
for ad, (x, y, r, b) in N.ODA.items(): isik((x, y, b - .6), {'kuyu': 700, 'atolye': 520}.get(ad, 170), (.62, .85, .8) if ad in ('kuyu', 'cikmaz') else (1, .68, .4))
isik((3, 73, 2.6), 300)
c = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(c); sc.camera = c; c.data.lens = 20
for ad, k, t in (('kuyu', (1.5, 5.2, 1.8), (-2, 14, 5.2)), ('kavsak', (0, 21.8, 2.3), (0, 32, 2.6)), ('tabak', (15.6, 30.5, 2.4), (25, 35, 1.7)), ('sarnic', (0, 40.6, 2.6), (0, 52, 1.6)), ('kavsak2', (20.5, 47.8, 2.3), (20, 58, 2.3)), ('atolye', (8.5, 62.2, 2.9), (2, 76, 2.8))):
    c.location = k; c.rotation_euler = (V(t) - V(k)).to_track_quat('-Z', 'Y').to_euler(); sc.render.filepath = '%s/%s.jpg' % (O, ad); bpy.ops.render.render(write_still=True)
print('SAHNE_OK')
