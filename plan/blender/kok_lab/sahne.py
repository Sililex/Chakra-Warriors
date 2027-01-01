import sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
bpy.ops.wm.read_factory_settings(use_empty=True)
import lab as N; S = N.S; from mathutils import Vector as V
O = 'D:/Naruto 3D Game/_tmp/kok_lab'; NE = os.environ.get('NE', 'ic'); sc = bpy.context.scene; W = bpy.data.worlds.new('w'); sc.world = W; W.use_nodes = True; q = W.node_tree.nodes['Background'].inputs
sc.render.engine = 'BLENDER_EEVEE_NEXT'; sc.eevee.taa_render_samples = 12; sc.view_settings.view_transform = 'Standard'; sc.render.image_settings.file_format = 'JPEG'; sc.render.resolution_x, sc.render.resolution_y = 1200, 675
M = S.malzemeler(); b = M[4].node_tree.nodes['Principled BSDF'].inputs
def mal(renk, alfa, em, guc):
    m = bpy.data.materials.new('x'); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF'].inputs; b['Base Color'].default_value = (*renk, 1); b['Alpha'].default_value = alfa; b['Roughness'].default_value = .1; b['Emission Color'].default_value = (*em, 1); b['Emission Strength'].default_value = guc
    m.surface_render_method = 'BLENDED' if alfa < 1 else 'DITHERED'; return m
CM, SV = mal((.62, .85, .8), .26, (0, 0, 0), 0), mal((.12, .46, .27), .72, (.05, .40, .20), .5); IS = mal((1, .55, .16), 1, (1, .5, .14), 2.)
def koy(L):
    for o in L:
        sc.collection.objects.link(o); print('CIKTI', o.name, o['ucgen'])
        if o.name.startswith('cam') or o.name.startswith('sivi'): o.data.materials.clear(); o.data.materials.append(CM if o.name.startswith('cam') else SV); o.data.polygons.foreach_set('material_index', [0] * len(o.data.polygons))
        else: o.data.materials.append(IS)
def isik(p, w, r=(1, .72, .42)): l = bpy.data.lights.new('l', 'POINT'); l.energy = w; l.color = r; l.shadow_soft_size = .3; o = bpy.data.objects.new('l', l); o.location = p; sc.collection.objects.link(o)
c = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(c); sc.camera = c; c.data.lens = 21
if NE == 'ic':
    q[0].default_value = (.16, .22, .21, 1); q[1].default_value = .9; koy(N.ic()); Y = (.3, 1, .6)
    [isik((x * .75, y, 2.4), 160, Y) for x, y in N.DOLU]; [isik((0, y, 6.4), 420) for y in (22, 31, 40)]; isik((0, 46.5, 3.), 380, Y); isik((0, 6.6, 3), 110); isik((-20.5, 26.6, 3.1), 260); isik((20.5, 26.6, 2.6), 300, (1, .93, .8)); isik((0, 50, 8), 300, Y)
    L = (('koridor', (0, 1.4, 2.1), (0, 14, 1.9)), ('salon', (0, 16.4, 3.), (0, 46, 4.)), ('dip', (3.5, 37, 2.6), (-.5, 51, 4.4)), ('tup', (4., 28, 2.2), (11, 34, 2.2)), ('arsiv', (-15.6, 25, 2.2), (-24, 28.5, 1.4)), ('ameliyat', (15.6, 24.6, 2.3), (23, 28.5, 1.3)), ('geri', (0, 43, 3.4), (0, 14, 4.4)))
else:
    q[0].default_value = (.55, .68, .8, 1); q[1].default_value = .7; l = bpy.data.lights.new('s', 'SUN'); l.energy = 2.6; o = bpy.data.objects.new('s', l); o.rotation_euler = (.85, -.2, -.5); sc.collection.objects.link(o); koy(N.dis()); g = S.Ag(1); g.duz([(-80, -80, -.3), (80, -80, -.3), (80, 80, -.3), (-80, 80, -.3)], S.SIVA, S.h('#747b56'), (0, 0, 1)); koy([S.bitir(g, 'zemin')])
    L = (('on', (-3, -14, 3.), (0, 3, 3.6)), ('yakin', (2.2, -5.2, 2.), (-.4, 1.5, 2.8)), ('yan', (-21, -9, 7), (0, 8, 3)), ('arka', (17, 30, 9), (0, 8, 3)))
for ad, k, t in L: c.location = k; c.rotation_euler = (V(t) - V(k)).to_track_quat('-Z', 'Y').to_euler(); sc.render.filepath = '%s/%s_%s.jpg' % (O, NE, ad); bpy.ops.render.render(write_still=True)
print('CIKTI_OK')
