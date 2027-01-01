"""Kontrol: blender -b --python sahne.py -- CIKTI [kare adlari]"""
import sys, os, math, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
bpy.ops.wm.read_factory_settings(use_empty=True)
A = sys.argv[sys.argv.index('--') + 1:]; O = A[0]; NE = A[1:]; os.makedirs(O, exist_ok=True); T0 = time.time(); import magara as S; from mathutils import Vector as V
sc = bpy.context.scene; W = bpy.data.worlds.new('w'); sc.world = W; W.use_nodes = True; n = W.node_tree.nodes['Background'].inputs; n[0].default_value = (.36, .32, .52, 1); n[1].default_value = .42
sc.render.engine = 'BLENDER_EEVEE_NEXT'; sc.eevee.taa_render_samples = 12; sc.view_settings.view_transform = 'Standard'; sc.render.image_settings.file_format = 'JPEG'; sc.render.resolution_x, sc.render.resolution_y = 1280, 800
U = os.path.dirname(os.path.abspath(__file__)); TX = U + '/tex/'
def malz(ad, png=None, em=None):
    m = bpy.data.materials.get(ad) or bpy.data.materials.new(ad); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); b = t.nodes.new('ShaderNodeBsdfDiffuse'); o = t.nodes.new('ShaderNodeOutputMaterial'); c = t.nodes.new('ShaderNodeVertexColor')
    if em: e = t.nodes.new('ShaderNodeEmission'); e.inputs[1].default_value = em; t.links.new(c.outputs[0], e.inputs[0]); t.links.new(e.outputs[0], o.inputs[0]); return m
    i = t.nodes.new('ShaderNodeTexImage'); i.image = bpy.data.images.load(png); x = t.nodes.new('ShaderNodeMixRGB'); x.blend_type = 'MULTIPLY'; x.inputs[0].default_value = 1; t.links.new(c.outputs[0], x.inputs[1]); t.links.new(i.outputs[0], x.inputs[2]); t.links.new(x.outputs[0], b.inputs[0]); t.links.new(b.outputs[0], o.inputs[0]); return m
ML = [malz('a_ky', TX + 'kaya.png'), malz('a_zm', TX + 'zemin.png'), malz('a_dm', TX + 'damar.png'), malz('a_pr', os.path.dirname(U) + '/iwa2/tex/parca.png'), malz('a_x', TX + 'kaya.png'), malz('a_kor', em=5.), malz('a_ay', em=2.), malz('a_gz', em=.9)]
def koy(o):
    me = o.data; k = [p.material_index for p in me.polygons]; me.materials.clear(); [me.materials.append(m) for m in ML]; me.polygons.foreach_set('material_index', k); sc.collection.objects.link(o); q = [v.co for v in me.vertices]; print('UCGEN', o.name, o['ucgen'], round(time.time() - T0, 1), 'sn')
def nokta(p, w, r=(1, .62, .3), y=.5): l = bpy.data.lights.new('l', 'POINT'); l.energy = w; l.color = r; l.shadow_soft_size = y; o = bpy.data.objects.new('l', l); o.location = p; sc.collection.objects.link(o)
koy(S.ic()); koy(S.yap('heykel', S.heykel)); koy(S.yap('cene', S.cene)); [koy(S.yap('goz_%d' % i, lambda g, i=i: S.goz(g, i))) for i in range(0, 9, 2)]
[nokta((x, y, 3.2), 1500, (1, .52, .22)) for x, y in S.MANGAL]; nokta((2, 58, 46), 60000, (.62, .72, 1), 3); nokta((0, 62, 24), 16000, (.55, .48, .9), 3); nokta((0, 112, 50), 15000, (.35, .45, 1), 3)
g = S.Ag(1)
for p in S.uclar(): nokta(p + V((0, -2.2, .6)), 420, (.3, 1, .42)); g.boru([p + V((0, -1.2, -.6)), p + V((0, -1.35, -.6))], 1.0, (.35, 1., .45), 20, S.DUZ, S.PARCA, None, True)
g.m[:] = [5] * len(g.m); koy(S.bitir(g, 'yz'))
c = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(c); sc.camera = c; c.data.clip_end = 900
KR = dict(giris=((0, 4, 2.2), (0, 60, 16), 22), salon=((-2, 34, 2.4), (0, 90, 22), 22), heykel=((0, 30, 14), (0, 90, 27), 26), yuz=((-9, 60, 30), (0, 82, 36), 38), el=((-24, 62, 17), (-12, 80, 19), 34), pano=((5, 33, 2.4), (15, 42, 2.2), 26), geri=((10, 76, 6), (-6, 10, 9), 22), genis=((34, 28, 16), (-4, 86, 20), 22))
for ad, (k, t, L) in KR.items():
    if NE and ad not in NE: continue
    c.data.lens = L; c.location = k; c.rotation_euler = (V(t) - V(k)).to_track_quat('-Z', 'Y').to_euler(); sc.render.filepath = '%s/%s.jpg' % (O, ad); bpy.ops.render.render(write_still=True)
print('SAHNE_OK', round(time.time() - T0, 1))
