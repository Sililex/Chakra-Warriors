"""Kaplumbaga Ada: govde.npz -> sadelestir, renk + temas golgesi, onizleme (--bak) ve oz_kaplumbaga.glb (yakin + kaba-colonly).
Renk: COLOR.rgb ton, COLOR.a cimen izni; UV.x tur (0 kabuk, 1 deri, 2 duz), UV.y levha kenarina uzaklik / 50 (buyume halkalari)."""
import bpy, sys, os, re, math, numpy as np
from mathutils import Vector as V3
from mathutils.bvhtree import BVHTree
sys.path.insert(0, 'D:/Naruto 3D Game/plan'); from ada_kabuk import *; from ada_kabuk import _h
KOK = 'D:/Naruto 3D Game/'; D = KOK + 'godot/assets/world_bl/ozel2/'; Z = np.load(KOK + '_tmp/ada/govde.npz'); BAK = '--bak' in sys.argv
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
PAR = [('kabuk', 40000, 11000), ('bas', 13000, 2200), ('ona', 4600, 700), ('onb', 4600, 700), ('ara', 2800, 420), ('arb', 2800, 420), ('kuy', 1200, 200), ('goza', 0, 0), ('gozb', 0, 0)]


def nesne(ad, V, F): me = bpy.data.meshes.new(ad); me.from_pydata(V.tolist(), [], F.tolist()); me.update(); o = bpy.data.objects.new(ad, me); sc.collection.objects.link(o); return o


def sade(o, hedef):
    bpy.context.view_layer.objects.active = o; m = o.modifiers.new('t', 'TRIANGULATE'); bpy.ops.object.modifier_apply(modifier='t'); n = len(o.data.polygons); m = o.modifiers.new('d', 'DECIMATE'); m.ratio = min(1, hedef / n); bpy.ops.object.modifier_apply(modifier='d'); return o


def kos(me): a = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get('co', a); return a.reshape(-1, 3)


def birles(L, ad):
    for o in bpy.data.objects: o.select_set(False)
    for o in L: o.select_set(True)
    bpy.context.view_layer.objects.active = L[0]; bpy.ops.object.join(); L[0].name = ad; L[0].data.name = ad; return L[0]


ONB = {}
def onbellek(ad, V, F, h):
    o = nesne(ad, V, F); return sade(o, h) if h else o


Y = [onbellek('y_' + a, Z[a + '_v'], Z[a + '_f'], n) for a, n, _ in PAR]
tum = [(kos(o.data), [tuple(p.vertices) for p in o.data.polygons]) for o in Y if 'goz' not in o.name]; VV, FF = [], []
for v, f in tum: k = len(VV); VV += [tuple(p) for p in v]; FF += [tuple(i + k for i in q) for q in f]
bv = BVHTree.FromPolygons(VV, FF); g = math.pi * (3 - math.sqrt(5)); ISI = [(math.cos(g * i) * math.sqrt(1 - z * z), math.sin(g * i) * math.sqrt(1 - z * z), z) for i in range(12) for z in [1 - (i + .5) / 12 * .9]]


def temas(P, N, mes):
    A_ = np.ones(len(P))
    for i in range(len(P)):
        n = V3(N[i]); t = n.orthogonal().normalized(); b = n.cross(t); q = V3(P[i]) + n * .25; k = 0.
        for x, y, z in ISI:
            d = bv.ray_cast(q, t * x + b * y + n * z, mes)[3]
            if d is not None: k += 1 - d / mes
        A_[i] = 1 - .62 * min(1, k / 12 * 1.5)
    return A_


for o, (ad, *_a) in zip(Y, PAR):
    me = o.data; me.shade_smooth(); me.set_sharp_from_angle(angle=math.radians(34 if ad == 'kabuk' else 60)); P = kos(me); N = np.zeros(len(P) * 3); me.vertices.foreach_get('normal', N); N = N.reshape(-1, 3); n = len(P); tur = np.ones(n); e = np.zeros(n); iz = np.zeros(n)
    if ad.startswith('goz'): C = Z[ad + '_c']; tur[:] = 2
    elif ad == 'kabuk':
        no, e, f = levha(P[:, 0], P[:, 1]); tur[:] = 0; k, kn = kenar_levha(P[:, 0], P[:, 1]); q = gur(P[:, 0] / 17, P[:, 1] / 17, 21); ton = np.where(f < KEN, _h(no * 3., no * 1., 4), _h(kn, kn * 2, 8))[:, None]
        C = (1 - ton) * np.array([.50, .40, .27]) + ton * np.array([.43, .42, .29]); C = C * (.86 + .3 * q)[:, None]; alt = ss(6, .5, P[:, 2])[:, None]; C = C * (1 - .45 * alt) + np.array([.24, .30, .22]) * .45 * alt   # su cizgisi yosunlu koyu
        iz = np.where(f < KEN, 1., .55 * ss(.35, .6, gur(P[:, 0] / 9, P[:, 1] / 9, 31))); iz = iz * ss(3, 9, P[:, 2]); e = np.where(f < KEN, np.maximum(e, 0), np.minimum(k * 36, 24))
        ma = temas(P, N, 9.); yo = yol(P[:, 0], P[:, 1]); iz = np.where(yo < 2.2, .35, iz * np.where(f < KEN, .55 + .45 * ss(.8, 2.4, e + 2 * (gur(P[:, 0] / 5, P[:, 1] / 5, 33) - .5)), 1.)); ku = (ss(2.6, 1.5, yo + .9 * (gur(P[:, 0] / 2.2, P[:, 1] / 2.2, 35) - .5)) * .8)[:, None]; C = C * (1 - ku) + np.array([.62, .51, .33]) * ku; iz = iz * (1 - ku[:, 0])
        su = np.minimum(np.abs(P[:, 0] - su_yolu(P[:, 1])) + 9 * ((P[:, 1] < 0) | (P[:, 1] > 35)), 9 * np.maximum(np.hypot((P[:, 0] - HAVUZ[0]) / HAVUZ[2], (P[:, 1] - HAVUZ[1]) / HAVUZ[3]) - .62, 0)); su = (ss(4.6, 2.8, su) * .62)[:, None]; C = C * (1 - su) + np.array([.17, .22, .19]) * su; iz = iz * (1 - np.minimum(su[:, 0] * 1.6, 1)); C = C * ma[:, None]
    else:
        q = gur(P[:, 0] / 7 + 40, P[:, 1] / 7 + 40, 3); r = gur(P[:, 0] / 2.6 + 9, (P[:, 1] + P[:, 2]) / 2.6 + 9, 6); us = ss(-.3, .25, N[:, 2]); ust, alt_, ben = np.array([.17, .23, .13]), np.array([.62, .56, .36]), np.array([.11, .16, .10])
        C = alt_ * (1 - us)[:, None] + ust * us[:, None]; b = (ss(.56, .64, q) * us * .75)[:, None]; C = C * (1 - b) + ben * b; C = C * (.9 + .2 * r)[:, None]
        if ad == 'bas': a_ = np.exp(-((P[:, 2] - 8.9) / .75) ** 2) * (P[:, 0] > 197) * .55; C = C * (1 - a_)[:, None]; iz = ss(.52, .62, gur(P[:, 0] / 6, P[:, 1] / 6, 77)) * ss(.72, .9, N[:, 2]) * ss(24, 26, P[:, 2]) * (P[:, 0] < 212)
        C = C * temas(P, N, 5.)[:, None]; al = ss(2.4, .2, P[:, 2])[:, None] * .5; C = C * (1 - al) + np.array([.20, .26, .20]) * al
    v = np.zeros(len(me.loops), int); me.loops.foreach_get('vertex_index', v); c = me.color_attributes.new('Col', 'FLOAT_COLOR', 'CORNER'); c.data.foreach_set('color', np.c_[np.clip(C, 0, 1), iz][v].ravel()); u = me.uv_layers.new(name='UV'); u.data.foreach_set('uv', np.c_[tur, np.clip(e, 0, 49) / 50][v].ravel()); me.color_attributes.active_color = c
yak = birles(Y, 'yakin'); print('ADA', len(yak.data.vertices), len(yak.data.polygons), [round(x, 1) for x in yak.dimensions])
mt = bpy.data.materials.new('ADA_tek'); yak.data.materials.clear(); yak.data.materials.append(mt)


def dugum():   # onizleme: oyun golgelendiricisinin karsiligi
    mt.use_nodes = True; t = mt.node_tree; t.nodes.clear(); L = t.links; n = lambda k, **a: [x := t.nodes.new(k), [setattr(x, p, q) for p, q in a.items()]][0]
    from PIL import Image as I_  # noqa
def onizle():
    im = bpy.data.images.load(D + 'ada_dizi.png'); px = np.zeros(1024 * 4096 * 4, np.float32); im.pixels.foreach_get(px); px = px.reshape(4096, 1024, 4); K = []
    for i in range(4): j = bpy.data.images.new('k%d' % i, 1024, 1024); j.pixels.foreach_set(px[(3 - i) * 1024:(4 - i) * 1024].ravel()); j.update(); j.pack(); K.append(j)
    mt.use_nodes = True; t = mt.node_tree; t.nodes.clear(); L = t.links; N_ = t.nodes.new; co = N_('ShaderNodeTexCoord'); X = []
    for i, ol in enumerate((7., 17., 21., 5.)):
        m = N_('ShaderNodeMapping'); m.inputs['Scale'].default_value = (1 / ol,) * 3; L.new(co.outputs['Object'], m.inputs[0]); x = N_('ShaderNodeTexImage'); x.image = K[i]; x.projection = 'BOX'; x.projection_blend = .25; L.new(m.outputs[0], x.inputs[0]); X.append(x)
    at = N_('ShaderNodeVertexColor'); at.layer_name = 'Col'; uv = N_('ShaderNodeUVMap'); uv.uv_map = 'UV'; sx = N_('ShaderNodeSeparateXYZ'); L.new(uv.outputs[0], sx.inputs[0]); ge = N_('ShaderNodeNewGeometry'); sn = N_('ShaderNodeSeparateXYZ'); L.new(ge.outputs['Normal'], sn.inputs[0])
    def mat(op, a, b, c=None): m = N_('ShaderNodeMath'); m.operation = op; [L.new(v, m.inputs[i]) if hasattr(v, 'links') else setattr(m.inputs[i], 'default_value', v) for i, v in enumerate((a, b, c)) if v is not None]; return m.outputs[0]
    def kar(f, a, b, tip='MIX'): m = N_('ShaderNodeMix'); m.data_type = 'RGBA'; m.blend_type = tip; [L.new(v, m.inputs[i]) if hasattr(v, 'links') else setattr(m.inputs[i], 'default_value', v) for i, v in ((0, f), (6, a), (7, b))]; return m.outputs[2]
    hal = mat('MULTIPLY_ADD', mat('PINGPONG', mat('MULTIPLY', sx.outputs[1], 50.), .28), 1.1, .84); ky = kar(1., kar(1., X[1].outputs[0], at.outputs[0], 'MULTIPLY'), (1.7, 1.7, 1.7, 1), 'MULTIPLY'); hc = N_('ShaderNodeCombineColor'); [L.new(hal, hc.inputs[i]) for i in range(3)]; ky = kar(1., ky, hc.outputs[0], 'MULTIPLY')
    sk = N_('ShaderNodeSeparateColor'); L.new(X[2].outputs[0], sk.inputs[0]); gg = N_('ShaderNodeCombineColor'); [L.new(sk.outputs[1], gg.inputs[i]) for i in range(3)]; de = kar(1., kar(1., kar(sk.outputs[0], (.62, .56, .36, 1), at.outputs[0]), gg.outputs[0], 'MULTIPLY'), (1.7, 1.7, 1.7, 1), 'MULTIPLY'); c = kar(mat('GREATER_THAN', sx.outputs[0], .5), ky, de); c = kar(mat('GREATER_THAN', sx.outputs[0], 1.5), c, at.outputs[0]); cm = X[0].outputs[0]; nz = N_('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = .35; L.new(co.outputs['Object'], nz.inputs['Vector'])
    w = mat('GREATER_THAN', mat('MULTIPLY', at.outputs[1], mat('ADD', sn.outputs[2], mat('MULTIPLY_ADD', nz.outputs[0], .3, -.15))), .80); c = kar(w, c, cm); b = N_('ShaderNodeBsdfDiffuse'); L.new(c, b.inputs[0]); o = N_('ShaderNodeOutputMaterial'); L.new(b.outputs[0], o.inputs[0])


def cek():
    onizle(); w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.50, .68, .92, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .75
    l = bpy.data.lights.new('g', 'SUN'); l.energy = 3.4; l.angle = .02; lo = bpy.data.objects.new('g', l); lo.rotation_euler = (math.radians(48), 0, math.radians(35)); sc.collection.objects.link(lo)
    bpy.ops.mesh.primitive_plane_add(size=1600); s = bpy.context.object; ms = bpy.data.materials.new('su'); ms.use_nodes = True; ms.node_tree.nodes['Principled BSDF'].inputs[0].default_value = (.03, .16, .24, 1); ms.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = .3; s.data.materials.append(ms)
    sc.render.engine = 'BLENDER_EEVEE_NEXT'; sc.eevee.taa_render_samples = 16; sc.view_settings.view_transform = 'Standard'; sc.render.resolution_x, sc.render.resolution_y = 1000, 620; ca = bpy.data.cameras.new('c'); ca.clip_end = 3000; co = bpy.data.objects.new('c', ca); sc.collection.objects.link(co); sc.camera = co
    if os.path.exists(D + 'oz_ada_pinar.glb'):   # pinarin suyu da onizlemede gorunsun
        bpy.ops.import_scene.gltf(filepath=D + 'oz_ada_pinar.glb'); so = bpy.context.selected_objects[0]; ps = bpy.data.materials.new('ps'); ps.use_nodes = True; ps.node_tree.nodes['Principled BSDF'].inputs[0].default_value = (.11, .43, .63, 1); so.data.materials.clear(); so.data.materials.append(ps)
    for ad, p, h, od in (('genel', (330, -300, 190), (20, 0, 10), 32), ('bas', (268, -46, 24), (205, 0, 14), 34), ('on', (300, 8, 14), (150, 0, 18), 28), ('yan', (40, -330, 60), (20, 0, 18), 30), ('teras', (6, -62, 58), (0, 10, 58), 24), ('tepe', (0, -1, 420), (0, 0, 0), 32)):
        co.location = p; co.rotation_euler = (V3(h) - V3(p)).to_track_quat('-Z', 'Y').to_euler(); ca.lens = od; sc.render.filepath = KOK + '_tmp/ada/b_%s.png' % ad; bpy.ops.render.render(write_still=True)


def yaz():
    K = [onbellek('k_' + a, Z[a + '_v'], Z[a + '_f'], n) for a, _, n in PAR if n]; kol = birles(K, 'kaba-colonly'); kol.data.materials.clear()
    for o in bpy.data.objects: o.select_set(o in (yak, kol))
    bpy.ops.export_scene.gltf(filepath=D + 'oz_kaplumbaga.glb', export_format='GLB', use_selection=True, export_apply=True, export_yup=True, export_image_format='NONE', export_vertex_color='ACTIVE', export_animations=False)
    p = D + 'oz_kaplumbaga.glb.import'; s = open(p, encoding='utf8').read().replace('OZ_tek', 'ADA_tek'); open(p, 'w', encoding='utf8', newline='\n').write(s); print('YAZILDI', len(kol.data.polygons))


cek() if BAK else yaz()
