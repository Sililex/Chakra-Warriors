"""Fūton önizleme: oyunun kendi iskeleti + klip + efekt kareleri tek Blender sahnesinde (EEVEE). Oyunda denenmemiş önizlemedir.
fonksiyonlar: kur(cozunurluk) -> S; S.efekt(id); S.cek(olaylar, t, kamera, dosya)"""
import sys, os, json, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path[:0] = ["D:/Naruto 3D Game/_tmp/assets/cagri/betik"]; sys.path.append("D:/Naruto 3D Game/plan/blender/katon")
import bpy, numpy as np
from mathutils import Vector, Matrix, Euler
from hava import *
import goster


def dog(h): c = np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)]) / 255.; return tuple(np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)) + (1.,)


def boya(ad, pal):
    m = bpy.data.materials.new('_h_' + ad); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N, L = nt.nodes.new, nt.links.new
    a = N('ShaderNodeAttribute'); a.attribute_name = 'Col'; s = N('ShaderNodeSeparateColor'); L(a.outputs['Color'], s.inputs[0]); r = N('ShaderNodeValToRGB'); r.color_ramp.interpolation = 'CONSTANT'; e = r.color_ramp.elements
    e[0].position = 0; e[0].color = dog(pal[0]); e[1].position = .5 / 8; e[1].color = dog(pal[1])
    for i in range(2, 8): x = e.new((i - .5) / 8); x.color = dog(pal[i])
    L(s.outputs[0], r.inputs[0]); em = N('ShaderNodeEmission'); L(r.outputs[0], em.inputs[0]); o = N('ShaderNodeObjectInfo'); g = N('ShaderNodeMath'); g.operation = 'LESS_THAN'; L(s.outputs[1], g.inputs[0]); sc = N('ShaderNodeSeparateColor'); L(o.outputs['Color'], sc.inputs[0]); L(sc.outputs[0], g.inputs[1])
    t = N('ShaderNodeBsdfTransparent'); mx = N('ShaderNodeMixShader'); L(g.outputs[0], mx.inputs[0]); L(em.outputs[0], mx.inputs[1]); L(t.outputs[0], mx.inputs[2]); ou = N('ShaderNodeOutputMaterial'); L(mx.outputs[0], ou.inputs[0]); m.use_backface_culling = True; m.surface_render_method = 'DITHERED'; return m


def zemin():
    """sade iki tonlu toprak + çimen adaları (önizleme zemini)"""
    for n in ('_zemin',):
        if n in bpy.data.objects: bpy.data.objects.remove(bpy.data.objects[n])
    bpy.ops.mesh.primitive_plane_add(size=300); o = bpy.context.object; o.name = '_yer'; m = bpy.data.materials.new('_yer'); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes.new, nt.links.new; b = nt.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = 1; b.inputs['Specular IOR Level'].default_value = 0
    g = N('ShaderNodeNewGeometry'); n1 = N('ShaderNodeTexNoise'); n1.inputs['Scale'].default_value = .55; n1.inputs['Detail'].default_value = 3; L(g.outputs['Position'], n1.inputs['Vector']); r = N('ShaderNodeValToRGB'); r.color_ramp.interpolation = 'CONSTANT'; e = r.color_ramp.elements
    e[0].position = 0; e[0].color = dog('6E8A45'); e[1].position = .47; e[1].color = dog('7E9850')
    for p, c in ((.56, '94814F'), (.64, 'A5915C')): x = e.new(p); x.color = dog(c)
    L(n1.outputs[0], r.inputs[0]); L(r.outputs[0], b.inputs['Base Color']); o.data.materials.append(m)


class Sahne:
    def __init__(s, coz=(640, 400), rig=True):
        s.rig = None
        if rig:
            from cagiran import yukle
            s.arm, s.rig = yukle()
            import yapan; s.I = yapan.Ins2(s.rig); s.Y = yapan
        else: bpy.ops.wm.read_factory_settings(use_empty=True)
        s.sc, s.co = goster.setup(coz); goster.toon()
        for m in bpy.data.materials:                                                                          # önizleme mankeni: iç giysili gövde yerine düz renk antrenman giysisi
            if '_Body_' in m.name:
                nt = m.node_tree; nt.nodes.clear(); N, L = nt.nodes.new, nt.links.new; d = N('ShaderNodeBsdfDiffuse'); q = N('ShaderNodeShaderToRGB'); L(d.outputs[0], q.inputs[0]); r = N('ShaderNodeValToRGB'); r.color_ramp.interpolation = 'CONSTANT'; e = r.color_ramp.elements
                e[0].color = dog('34435F'); e[1].position = .22; e[1].color = dog('5E7196'); L(q.outputs[0], r.inputs[0]); em = N('ShaderNodeEmission'); L(r.outputs[0], em.inputs[0]); o = N('ShaderNodeOutputMaterial'); L(em.outputs[0], o.inputs[0]); m.surface_render_method = 'DITHERED'; m.use_backface_culling = False
        zemin(); s.ob = {}; s.iç = []; s.m = {}; s.sc.eevee.taa_render_samples = 8
        bpy.data.worlds['w'].node_tree.nodes['Background'].inputs[0].default_value = dog('8FB4C9')

    def efekt(s, kid):
        d = os.path.join(CIK, 'cikti', kid); s.v = json.load(open(d + '.json', encoding='utf8')); z = np.load(d + '.npz'); mt = boya(kid, s.v['palet']); s.kid = kid
        for k in z.files:
            if k.endswith('/v'): a = k[:-2]; o = nesne(bpy, '_m_' + a, z[a + '/v'], z[a + '/f'], z[a + '/c']); o.data.materials.append(mt); s.m[a] = o.data; bpy.data.objects.remove(o)

    def ornek(s, i):
        while len(s.iç) <= i: o = bpy.data.objects.new('_e%d' % len(s.iç), next(iter(s.m.values()))); o.visible_shadow = False; s.sc.collection.objects.link(o); s.iç.append(o)
        return s.iç[i]

    def yerlestir(s, olay):
        """olay: [(parça, geçen süre, yer, yön, ölçek[, seçenek])] ; oynatıcının aynısı: basamaklı kare, bitişte kopma"""
        n = 0
        for q in olay:
            ad, t, yer, yon, olc = q[:5]; o = q[5] if len(q) > 5 else {}; v = s.v[ad]; S = v['sure']
            if t < 0 or (not v['dongu'] and t >= S) or (v['dongu'] and 'omur' in o and t >= o['omur']): continue
            u = t % S if v['dongu'] else t; f = max([i for i, z in enumerate(v['zaman']) if z <= u + 1e-6] or [0]); yir = 0 if v['dongu'] else min(1, max(0, (u / S - v['yirt_bas']) / (1 - v['yirt_bas']))) ** 1.5
            if v['dongu'] and 'omur' in o: yir = min(1, max(0, (t - o['omur'] + .25) / .25))
            e = s.ornek(n); n += 1; e.data = s.m['%s_%02d' % (ad, f)]; y = bir(yon); x = bir(np.cross(y, [0, 0, 1.])); z = np.cross(x, y); R = np.stack([x, y, z], 1)
            if 'R' in o: R = o['R']
            if o.get('don'): R = R @ np.array(Matrix.Rotation(o['don'], 3, 'Y'))
            e.matrix_world = Matrix.Translation(yer) @ Matrix(R).to_4x4() @ Matrix.Diagonal((*(np.ones(3) * olc), 1)); e.color = (yir, 0, 0, 1); e.hide_render = False
        for e in s.iç[n:]: e.hide_render = True

    def poz(s, ad, kare):
        a = s.arm.animation_data
        for t in a.nla_tracks: t.mute = True
        a.action = bpy.data.actions[ad]; s.sc.frame_set(int(kare), subframe=kare - int(kare))

    def kukla_kur(s):
        """önizleme hedefi: aynı mankenin iki donmuş pozu (ayakta / darbeyle bükülmüş)"""
        Y = s.Y; DUR = Y.D_(Y.SON, Y.g_(8, -.10, .0), Y.G(.16, .16, .16, -.16)); BUK = Y.D_(Y.SON, Y.g_(52, -.16, -.16, bd=18), Y.G(.14, .34, .16, .20), Y.iki(.26, .62, 1.02, (.1, .95, .1), (-.2, 0, -.95), .15, .2, .4)); s.kk = []
        for n, P in enumerate((DUR, BUK)):
            s.rig.clip('_kukla%d' % n, 1, lambda f, P=P: s.I.poz(s.Y.ara2(((0, P), (1, P)), 1.)), release=1); s.poz('_kukla%d' % n, 1); bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); L = []
            for o in [o for o in s.sc.objects if o.type == 'MESH' and o.find_armature() == s.arm and not o.hide_render]:
                m = bpy.data.meshes.new_from_object(o.evaluated_get(dg), depsgraph=dg); q = bpy.data.objects.new('_k%d_%s' % (n, o.name), m); s.sc.collection.objects.link(q); L.append((q, o.matrix_world.copy()))
            s.kk.append(L)

    def kukla_koy(s, n, yer, yat):
        D = Matrix.Translation(yer) @ Matrix.Translation((0, 0, .95)) @ Matrix.Rotation(-yat, 4, 'X') @ Matrix.Rotation(math.pi, 4, 'Z') @ Matrix.Translation((0, 0, -.95))
        for i, L in enumerate(s.kk):
            for q, m in L: q.hide_render = i != n; q.matrix_world = D @ m

    def cek(s, goz, hed, dosya, fov=42):
        d = s.co.data; d.angle = math.radians(fov); s.co.location = goz; s.co.rotation_euler = (Vector(hed) - Vector(goz)).to_track_quat('-Z', 'Y').to_euler(); s.sc.render.filepath = dosya; bpy.ops.render.render(write_still=True)
