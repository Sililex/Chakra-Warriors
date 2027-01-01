"""Klan teknikleri önizleme sahnesi (özgün tasarımlar, TASARIM.md): oyunun karakter modeli + düz tonlu boya + 60 kare/sn.
Her teknik kendi dosyasında kur(S) verir; S.anahtar(t, poz) ile beden, S.her_kare(f) ile efekt sürülür."""
import bpy, math, os, sys, subprocess
from mathutils import Vector, Quaternion, Matrix
K = 'D:/Naruto 3D Game'; RIG = K + '/godot/assets/vrm/masc_vroid.glb'; OUT = K + '/_tmp/klan_onizleme'; FPS = 60


def lin(h):
    return tuple((c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4) for c in (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))) + (1,)


def ton(ad, golge, ana, isik, parla=0.):
    """üç düz ton: gölge / ana / ışık, sert geçiş; parla > 0 ise kendi ışığı"""
    m = bpy.data.materials.new(ad); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N, L = nt.nodes.new, nt.links.new
    d = N('ShaderNodeBsdfDiffuse'); d.inputs[0].default_value = (1, 1, 1, 1); s = N('ShaderNodeShaderToRGB'); r = N('ShaderNodeValToRGB'); e = N('ShaderNodeEmission'); o = N('ShaderNodeOutputMaterial')
    c = r.color_ramp; c.interpolation = 'CONSTANT'; c.elements[0].color = lin(golge); c.elements[1].position = .28; c.elements[1].color = lin(ana); x = c.elements.new(.72); x.color = lin(isik)
    L(d.outputs[0], s.inputs[0]); L(s.outputs[0], r.inputs[0]); L(r.outputs[0], e.inputs[0]); e.inputs[1].default_value = 1. + parla; L(e.outputs[0], o.inputs[0]); return m


class Sahne:
    def __init__(s, ad, sure):
        s.ad, s.n = ad, int(sure * FPS); os.makedirs(f'{OUT}/{ad}', exist_ok=True); bpy.ops.wm.read_factory_settings(use_empty=True)
        sc = s.sc = bpy.context.scene; sc.render.engine = 'BLENDER_EEVEE_NEXT'; sc.render.resolution_x, sc.render.resolution_y = 960, 540; sc.eevee.taa_render_samples = 4
        sc.view_settings.view_transform = 'Standard'; sc.render.fps = FPS; sc.frame_start, sc.frame_end = 0, s.n
        w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = lin('8fb4c9')
        g = bpy.data.lights.new('gunes', 'SUN'); g.energy = 3.2; go = bpy.data.objects.new('gunes', g); go.rotation_euler = (math.radians(48), 0, math.radians(35)); sc.collection.objects.link(go)
        me = bpy.data.meshes.new('yer'); me.from_pydata([(-40, -40, 0), (40, -40, 0), (40, 40, 0), (-40, 40, 0)], [], [(0, 1, 2, 3)]); s.koy('yer', me, ton('yer', '6d7f58', '93a56f', 'a9b982'))
        s.kisi, s.poz, s.kare = [], [], []

    def koy(s, ad, me, m=None, yer=(0, 0, 0)):
        o = bpy.data.objects.new(ad, me); o.location = yer; s.sc.collection.objects.link(o)
        if m: me.materials.append(m)
        return o

    def giydir(s, objs, kumas, kusak):
        """sade antrenman kıyafeti: gövde, kol ve bacak kumaş; bel ve bilekler kuşak; ayak ayakkabı; yüz, boyun, eller ten"""
        mk = ton('kumas%d' % len(s.kisi), *kumas); mb = ton('kusak%d' % len(s.kisi), *kusak); ma = ton('ayakkabi%d' % len(s.kisi), '14161c', '262a34', '434a5a')
        for o in objs:
            if o.type != 'MESH' or not o.vertex_groups: continue
            ad = {g.index: g.name for g in o.vertex_groups}; me = o.data; en = {}
            for v in me.vertices:
                if v.groups: en[v.index] = ad.get(max(v.groups, key=lambda g: g.weight).group, '')
            if not any(k in n for n in en.values() for k in ('Spine', 'UpperLeg')): continue   # yüz ve saç kendi malzemesinde
            i0 = len(me.materials); zz = [(o.matrix_world @ v.co).z for v in me.vertices]; boy = max(zz); bel = (boy * .585, boy * .625)   # kuşak yüksekliğe göre: kenarı düz
            for m in (mk, mb, ma): me.materials.append(m)
            for f in me.polygons:
                n = [en.get(i, '') for i in f.vertices]; b = max(set(n), key=n.count)
                if any(k in b for k in ('Foot', 'Toe')): f.material_index = i0 + 2
                elif any(k in b for k in ('Head', 'Neck', 'Hand', 'Thumb', 'Index', 'Middle', 'Ring', 'Little', 'Face')): pass
                elif any(k in b for k in ('Hips', 'Spine', 'UpperLeg')) and bel[0] < sum(zz[i] for i in f.vertices) / len(f.vertices) < bel[1]: f.material_index = i0 + 1
                else: f.material_index = i0

    def karakter(s, yer, yon, kumas=('1d2b33', '2f4a57', '4f7484'), kusak=('5a3a1c', '9a6a34', 'cf9d5c')):
        """oyunun karakteri; dönen numara anahtar() için"""
        on = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=RIG); yeni = [o for o in bpy.data.objects if o not in on]
        a = next(o for o in yeni if o.type == 'ARMATURE'); kok = bpy.data.objects.new('kok%d' % len(s.kisi), None); s.sc.collection.objects.link(kok)
        for o in yeni:
            if o.parent is None: o.parent = kok
        kok.location = yer; kok.rotation_euler = (0, 0, yon)
        for b in a.pose.bones: b.rotation_mode = 'QUATERNION'
        s.giydir(yeni, kumas, kusak)
        s.kisi.append(a); s.poz.append([]); return len(s.kisi) - 1

    def anahtar(s, k, t, **kemik):
        """kemik=(x, y, z) derece, dünya eksenlerinde (karakterin kendi yönüne göre); adlar VRM kısa adı: R_UpperArm, C_Spine, C_Hips..."""
        s.poz[k].append((t, kemik))

    def _uygula(s, t):
        for a, P in zip(s.kisi, s.poz):
            P = sorted(P, key=lambda p: p[0]); ad = {k for _, q in P for k in q}
            for k in ad:
                Q = [(u, q[k]) for u, q in P if k in q]; i = max([0] + [j for j, (u, _) in enumerate(Q) if u <= t]); j = min(i + 1, len(Q) - 1)
                f = 0. if i == j else min(max((t - Q[i][0]) / (Q[j][0] - Q[i][0]), 0), 1); f = f * f * (3 - 2 * f); v = [x + (y - x) * f for x, y in zip(Q[i][1], Q[j][1])]
                b = a.pose.bones.get('J_Bip_' + k)
                if b is None: raise KeyError(k)
                r = Quaternion((1, 0, 0), math.radians(v[0])) @ Quaternion((0, 1, 0), math.radians(v[1])) @ Quaternion((0, 0, 1), math.radians(v[2]))
                m = b.bone.matrix_local.to_quaternion(); b.rotation_quaternion = m.inverted() @ r @ m

    def el(s, k, ad='R_Hand'):
        a = s.kisi[k]; return a.matrix_world @ a.pose.bones['J_Bip_' + ad].head

    def kamera(s, yer, bak, aci=38):
        c = bpy.data.cameras.new('k'); c.angle = math.radians(aci); o = bpy.data.objects.new('k', c); o.location = yer; o.rotation_euler = (Vector(bak) - Vector(yer)).to_track_quat('-Z', 'Y').to_euler(); s.sc.collection.objects.link(o); s.sc.camera = o

    def ciz(s, kareler=None):
        """kareler verilirse yalnız onlar (pafta), verilmezse bütün film"""
        for f in (kareler if kareler is not None else range(s.n + 1)):
            if kareler is None and '--devam' in sys.argv and os.path.exists(f'{OUT}/{s.ad}/f_{f:04d}.png'): continue      # yarıda kesilen film kaldığı yerden
            t = f / FPS; s._uygula(t); bpy.context.view_layer.update()
            for h in s.kare: h(t)
            s.sc.render.filepath = f'{OUT}/{s.ad}/{"p" if kareler is not None else "f"}_{f:04d}.png'; bpy.ops.render.render(write_still=True)
        print('ONIZLEME', s.ad, 'tamam', len(kareler) if kareler is not None else s.n + 1, flush=True)
