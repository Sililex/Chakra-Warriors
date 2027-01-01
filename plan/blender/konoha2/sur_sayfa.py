import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
bpy.ops.wm.read_factory_settings(use_empty=True)
from sur import *
O = sys.argv[sys.argv.index('--') + 1]; sc = bpy.context.scene
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; b = w.node_tree.nodes['Background']; b.inputs[0].default_value = (.42, .60, .90, 1); b.inputs[1].default_value = .8
s = bpy.data.lights.new('s', 'SUN'); s.energy = 3.6; s.color = (1, .94, .82); s.angle = .01; o = bpy.data.objects.new('s', s); o.rotation_euler = (math.radians(50), 0, math.radians(-35)); sc.collection.objects.link(o)
sc.render.engine = 'BLENDER_EEVEE_NEXT'; sc.eevee.taa_render_samples = 24; sc.view_settings.view_transform = 'Standard'; sc.render.resolution_x = 2200; sc.render.resolution_y = 1150; sc.render.image_settings.file_format = 'JPEG'
g = Ag(1); g.duz([(-600, -600, -.02), (600, -600, -.02), (600, 600, -.02), (-600, 600, -.02)], BETON, h('#8fae5c'), (0, 0, 1)); sc.collection.objects.link(bitir(g, 'zemin'))
def koy(ad, x, y, yik=False, **k):
    o = B[ad](yik, **k); sc.collection.objects.link(o); o.location = (x, y, 0); print('SUR', ad, yik, o['ucgen'] if 'ucgen' in o else len(o.data.polygons)); return o
koy('sur_kapi', 0, 0)
for i in range(5):
    for q in (-1, 1):
        koy('sur_duz', q * (22.4 + W * (i + .5)), 0)
koy("sur_kule", 22.4 + W * 4, 0); koy("sur_kule", -22.4 - W * 4, 0); [koy("sur_boru", q * (22.4 + W * i), 0) for i in (2,) for q in (-1, 1)]; koy('sur_nehir', -22.4 - W * 5 - 21.5, 0)
for i, a in enumerate(('sur_duz', 'sur_kule', 'sur_kapi', 'sur_nehir')):
    koy(a, -70 + i * 48, 250, True)
bpy.ops.mesh.primitive_cylinder_add(radius=.35, depth=1.75, location=(0, -14, .87))
c = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(c); sc.camera = c; c.data.lens = 30; c.data.clip_end = 2000
for ad, p, t in (("hedef", (4, -74, 34), (0, 0, 12)), ("yakin", (-4, -24, 3), (-8, 0, 10)), ("kapi", (6, -58, 17), (0, 0, 13.5)), ('genel', (95, -120, 60), (0, 0, 14)), ('ic', (-40, 70, 34), (10, 0, 17)), ('kule', (100, -34, 5), (78, 0, 24)), ('nehir', (-118, -75, 18), (-146, 0, 14)), ('yikik', (0, 150, 55), (0, 250, 12))):
    t = V(t); c.location = V(p); c.rotation_euler = (t - c.location).to_track_quat('-Z', 'Y').to_euler(); sc.render.filepath = O + '/sur_' + ad + '.jpg'; bpy.ops.render.render(write_still=True)
print('SUR_OK')
