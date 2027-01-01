"""Siginak kontrol goruntusu: blender -b --python sahne.py -- dis|ic|esya CIKTI_KLASORU"""
import sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
bpy.ops.wm.read_factory_settings(use_empty=True)
NE, O = sys.argv[sys.argv.index('--') + 1:][:2]; os.makedirs(O, exist_ok=True); import siginak as S; from mathutils import Vector as V
sc = bpy.context.scene; W = bpy.data.worlds.new('w'); sc.world = W; W.use_nodes = True; n = W.node_tree.nodes['Background'].inputs; ic = NE == 'ic'; n[0].default_value = (.5, .38, .3, 1) if ic else (.55, .64, .76, 1); n[1].default_value = .16 if ic else .9
sc.render.engine = 'BLENDER_EEVEE_NEXT'; sc.eevee.taa_render_samples = 16; sc.view_settings.view_transform = 'Standard'; sc.render.image_settings.file_format = 'JPEG'; sc.render.resolution_x, sc.render.resolution_y = 1280, 800
m = S.malzemeler()[4]; m.node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value = (1, .55, .16, 1); m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 0.
c = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(c); sc.camera = c; c.data.lens = 24; c.data.clip_end = 900


def nokta(p, w, r=(1, .62, .3)): l = bpy.data.lights.new('l', 'POINT'); l.energy = w; l.color = r; l.shadow_soft_size = .3; o = bpy.data.objects.new('l', l); o.location = p; sc.collection.objects.link(o)
def cek(ad, k, t): c.location = k; c.rotation_euler = (V(t) - V(k)).to_track_quat('-Z', 'Y').to_euler(); sc.render.filepath = '%s/%s_%s.jpg' % (O, NE, ad); bpy.ops.render.render(write_still=True)
def koy(o, p=(0, 0, 0), a=0.): sc.collection.objects.link(o); o.location = p; o.rotation_euler.z = a; q = [v.co for v in o.data.vertices]; print('UCGEN', o.name, o['ucgen'], [round(min(v[i] for v in q), 1) for i in range(3)], [round(max(v[i] for v in q), 1) for i in range(3)])


if ic:
    koy(S.ic()); nokta((0, 23, 1.8), 900, (1, .55, .24)); nokta((0, 47, 3.2), 260); nokta((0, 4, 3.), 160); [nokta((-8.6, y, 2.3), 130) for y in S.TEZ]; [nokta((s * 3.2, y, 4.3), 150) for y in (12, 21, 32, 41) for s in (-1, 1)]; nokta((9, 18, 2.6), 130); [nokta((s * 2.5, 49.6, 6.1), 26, (1, .45, .1)) for s in (-1, 1)]; nokta((8, 42, 3), 130)
    cek('giris', (0, 8.6, 2.4), (0, 40, 4.)); cek('ates', (7.5, 14.5, 3.2), (-6, 32, 2.6)); cek('pazar', (-4.6, 22.6, 2.2), (-11, 14.5, 1.3)); cek('simsar', (0, 37.5, 2.6), (0, 50, 4.4)); cek('ranza', (2.5, 13, 2.4), (13, 22, 1.6)); cek('geri', (3, 43, 6.2), (-2, 10, 2.))
else:
    s = bpy.data.lights.new('s', 'SUN'); s.energy = 2.6; s.color = (1, .95, .86); s.angle = .05; o = bpy.data.objects.new('s', s); o.rotation_euler = (math.radians(48), 0, math.radians(-38)); sc.collection.objects.link(o)
    g = S.Ag(1); g.duz([(-300, -300, 0), (300, -300, 0), (300, 300, 0), (-300, 300, 0)], S.SIVA, S.h('#7f8a55'), (0, 0, 1)); sc.collection.objects.link(S.bitir(g, 'zemin'))
    if NE == 'dis':
        koy(S.dis()); [koy(S.esya(a), p, y) for a, p, y in (('ates', (0, -9, 0), 0), ('cadir_a', (-5.8, -11.5, 0), -.9), ('cadir_b', (-6.4, -6., 0), -1.4), ('ganimet', (5.2, -2.6, 0), .3), ('kurutma', (4.6, -10.8, 0), .8), ('levha', (3.2, -15.5, 0), .15))]
        cek('on', (-7, -27, 6), (0, 0, 9.)); cek('yakin', (2.5, -12, 2.2), (-.5, 1, 4.4)); cek('sag', (34, -14, 9), (0, 6, 9)); cek('sol', (-34, -6, 7), (0, 6, 10)); cek('arka', (12, 44, 10), (0, 6, 9)); cek('avlu', (9, -19, 4.5), (-2, -5, 1.5))
print('SAHNE_OK')
