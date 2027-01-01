"""Şehir kalabalığı: hafif köylü modelleri (düz kişi, konuşmaz; ölebilir). Yüz ve beden oyunun kendi karakterinden sadeleşir,
kıyafet ve saç burada kurulur. Kare: UV2.x = parça numarası (gölgelendirici eklemleri oradan döndürür), renk.a = boya yuvası.
  blender -b --python plan/blender/kalabalik/koylu.py -- [tip ...] [--resim]
çıktı: godot/assets/world_bl/kalabalik/<tip>.glb (a = yakın, b = uzak), yuz.png, eklem.json"""
import bpy, bmesh, math, sys, json, os
import numpy as np
from mathutils import Vector, Matrix
K = 'D:/Naruto 3D Game/'; V = K + 'godot/assets/vrm/'; OUT = K + 'godot/assets/world_bl/kalabalik/'; os.makedirs(OUT, exist_ok=True)
# parça: 0 gövde 1 baş 2 kol sol 3 ön kol sol 4 kol sağ 5 ön kol sağ 6 bacak sol 7 baldır sol 8 bacak sağ 9 baldır sağ 10 etek (iki bacağın arası)
KUMAS, KUMAS2, SAC, TEN, SABIT = .2, .4, .6, .8, 1.      # renk.a yuvaları
lin = lambda h: tuple((c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4) for c in (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)))
TIP = {
    # ad: beden, saç, kıyafet, boy, saç rengi değil biçimi; kambur, eşya
    'k_kimono': dict(beden='fem', sac=('AvatarSample_A', None), giysi='kimono', topuz=1),
    'k_onluk': dict(beden='fem', sac=('AvatarSample_B', None), giysi='onluk', basortu=1),
    'k_genc': dict(beden='fem', sac=('VR_F1', None), giysi='etek'),
    'e_kimono': dict(beden='masc', sac=('AvatarSample_C', None), giysi='yukata'),
    'e_isci': dict(beden='masc', sac=('HairSample_Male', None), giysi='happi', bant=1),
    'e_tuccar': dict(beden='masc', sac=('AvatarSample_C', None), giysi='haori', kasa=1, sirt=1),
    'yasli': dict(beden='masc', sac=None, giysi='yukata', sakal=1, kambur=1, baston=1, boy=.93),
    'cocuk': dict(beden='masc', sac=('HairSample_Male', None), giysi='cocuk', boy=.66, bas=1.28, kucuk=1),
}
# --koy suna,kiri: o köylerin kendi halkı (halk.py) -> kalabalik/<köy>/<tip>.glb; yoksa ortak / Konoha takımı
BUR = os.path.dirname(os.path.abspath(__file__)); exec(open(os.path.join(BUR, 'halk.py'), encoding='utf8').read())
KOYLER = sys.argv[sys.argv.index('--koy') + 1].split(',') if '--koy' in sys.argv else []
if KOYLER: TIP = {f'{k}/{a}': t for k in KOYLER for a, t in HALK[k].items()}
OZEL, ARAC = (compile(open(os.path.join(BUR, d), encoding='utf8').read(), d, 'exec') for d in ('ozel.py', 'arac.py'))


def ac(ad):
    on = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=V + ad + '.glb'); y = [o for o in bpy.data.objects if o not in on]; return y, next(o for o in y if o.type == 'ARMATURE')


def ornek(o):      # iskeletli hâliyle dünya köşeleri + yüzler + baskın kemik
    dg = bpy.context.evaluated_depsgraph_get(); e = o.evaluated_get(dg); me = e.to_mesh(); M = np.array(e.matrix_world); v = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('co', v); v = v.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]
    ad = {g.index: g.name[6:] for g in o.vertex_groups}; k = [ad.get(max(x.groups, key=lambda g: g.weight).group, '') if x.groups else '' for x in o.data.vertices]; f = [(tuple(p.vertices), p.material_index) for p in me.polygons]; e.to_mesh_clear(); return v, f, k


def yap(ad, v, f):
    me = bpy.data.meshes.new(ad); me.from_pydata([tuple(p) for p in v], [], f); me.validate(); o = bpy.data.objects.new(ad, me); bpy.context.scene.collection.objects.link(o); return o


def sade(o, hedef, voksel=0.):      # hedef üçgen sayısına indir (saçta önce tek kabuk: tutamlar tek kütle olur)
    bpy.context.view_layer.objects.active = o
    if voksel: m = o.modifiers.new('r', 'REMESH'); m.mode = 'VOXEL'; m.voxel_size = voksel; bpy.ops.object.modifier_apply(modifier='r')
    n = sum(len(p.vertices) - 2 for p in o.data.polygons)
    if n > hedef: m = o.modifiers.new('d', 'DECIMATE'); m.ratio = hedef / n; bpy.ops.object.modifier_apply(modifier='d')
    return o


class Kisi:
    """parçaları toplar: köşe, üçgen, parça no, ağırlık (eklemde ne kadar döner), renk, yuva, yüz dokusu"""
    def __init__(s): s.v, s.f, s.p, s.w, s.c, s.uv, s.sm = [], [], [], [], [], [], []

    def ekle(s, v, f, parca, renk, yuva, uv=None, agir=None, kose_renk=None):
        n = len(s.v); v = [tuple(map(float, p)) for p in v]; s.v += v; m = len(v); s.p += list(parca) if hasattr(parca, '__len__') else [parca] * m; s.w += list(agir) if agir is not None else [1.] * m
        r = (*lin(renk), yuva); s.c += kose_renk or [r] * m; s.uv += uv or [(.985, .015)] * m
        for q in f: s.f.append(tuple(i + n for i in q))

    def nesne(s, ad):
        o = yap(ad, s.v, s.f); me = o.data; ca = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); ca.data.foreach_set('color', np.array(s.c, 'f4').ravel()); li = np.empty(len(me.loops), 'i4'); me.loops.foreach_get('vertex_index', li)
        for i, d in enumerate((np.array(s.uv, 'f4'), np.array([s.p, s.w], 'f4').T)): u = me.uv_layers.new(name='uv%d' % i); u.data.foreach_set('uv', d[li].ravel())
        me.shade_smooth(); return o


def halka(c, rx, ry, n=10, us=2., yon=None):      # yatay halka; us > 2: köşeli elips
    o = []
    for i in range(n):
        a = 2 * math.pi * i / n; x, y = math.cos(a), math.sin(a); k = (abs(x) ** us + abs(y) ** us) ** (-1 / us); o.append((c[0] + x * k * rx, c[1] + y * k * ry, c[2]))
    return o


def loft(H, kapa=(0, 0)):
    n = len(H[0]); v = [p for h in H for p in h]; f = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(len(H) - 1) for j in range(n)]
    if kapa[0]: f.append(tuple(range(n - 1, -1, -1)))
    if kapa[1]: f.append(tuple(range((len(H) - 1) * n, len(H) * n)))
    return v, f


def boru(P, R, n=7, kapa=(0, 1)):      # P noktaları boyunca kesit; R = (yan, derinlik)
    H = []
    for i, (p, r) in enumerate(zip(P, R)):
        p = Vector(p); t = (Vector(P[min(i + 1, len(P) - 1)]) - Vector(P[max(i - 1, 0)])).normalized(); a = t.cross(Vector((0, 1, 0))).normalized(); b = a.cross(t); rx, ry = (r, r) if not hasattr(r, '__len__') else r
        H.append([tuple(p + a * math.cos(2 * math.pi * j / n) * rx + b * math.sin(2 * math.pi * j / n) * ry) for j in range(n)])
    return loft(H, kapa)


BED = {}


def beden(cins):
    """oyunun karakteri: kollar yana sarkık; yüz, baş, el, ayak köşeleri + eklem yerleri"""
    if cins in BED: return BED[cins]
    y, a = ac(cins + '_vroid')
    for b in a.pose.bones: b.rotation_mode = 'QUATERNION'
    bpy.context.view_layer.update()
    for s, x in (('L', 1), ('R', -1)):      # T duruşundan aşağı
        b = a.pose.bones[f'J_Bip_{s}_UpperArm']; bas = a.matrix_world @ b.head; uc = a.matrix_world @ a.pose.bones[f'J_Bip_{s}_LowerArm'].head; d = (uc - bas).normalized(); h = Vector((math.copysign(.24, d.x), 0, -.97)).normalized()
        q = d.rotation_difference(h).to_matrix().to_4x4(); M = a.matrix_world @ b.matrix; M2 = Matrix.Translation(bas) @ q @ Matrix.Translation(-bas) @ M; b.matrix = a.matrix_world.inverted() @ M2; bpy.context.view_layer.update()
        b = a.pose.bones[f'J_Bip_{s}_LowerArm']; b.rotation_quaternion = b.rotation_quaternion; bpy.context.view_layer.update()
    E = {n: tuple(a.matrix_world @ a.pose.bones['J_Bip_' + n].head) for n in ('C_Hips', 'C_Spine', 'C_Chest', 'C_Neck', 'C_Head', *[f'{s}_{k}' for s in 'LR' for k in ('UpperArm', 'LowerArm', 'Hand', 'UpperLeg', 'LowerLeg', 'Foot', 'ToeBase')])}
    g = {o.name.split('.')[0]: ornek(o) for o in y if o.type == 'MESH' and o.vertex_groups}; BED[cins] = (E, g, y); return BED[cins]


def yuz_resmi(cins, dosya):      # yüzün önden düz ışıklı resmi (doku atlası): gözler, kaş, ağız kendi dokusundan
    E, g, y = beden(cins); sc = bpy.context.scene; gz = {o: o.hide_render for o in bpy.data.objects}; h = E['C_Head']
    for o in bpy.data.objects: o.hide_render = not (o in y and o.name.startswith('Face'))
    for o in y:
        if o.name.startswith('Face'):
            for m in o.data.materials:
                nt = m.node_tree; tx = next((n for n in nt.nodes if n.type == 'TEX_IMAGE'), None); out = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'); e = nt.nodes.new('ShaderNodeEmission'); t = nt.nodes.new('ShaderNodeBsdfTransparent'); x = nt.nodes.new('ShaderNodeMixShader')
                gt = nt.nodes.new('ShaderNodeMath'); gt.operation = 'GREATER_THAN'; gt.inputs[1].default_value = .4; x.inputs[0].default_value = 1.
                if tx: nt.links.new(tx.outputs[0], e.inputs[0]); nt.links.new(tx.outputs[1], gt.inputs[0]); nt.links.new(gt.outputs[0], x.inputs[0])
                nt.links.new(t.outputs[0], x.inputs[1]); nt.links.new(e.outputs[0], x.inputs[2]); nt.links.new(x.outputs[0], out.inputs[0]); m.surface_render_method = 'DITHERED'
    c = bpy.data.cameras.new('y'); c.type = 'ORTHO'; c.ortho_scale = .26; o = bpy.data.objects.new('y', c); o.location = (0, h[1] - 2, h[2] + .075); o.rotation_euler = (math.pi / 2, 0, 0); sc.collection.objects.link(o); sc.camera = o
    sc.render.engine = 'BLENDER_EEVEE_NEXT'; sc.render.resolution_x = sc.render.resolution_y = 512; sc.render.film_transparent = True; sc.view_settings.view_transform = 'Standard'; sc.render.filepath = dosya; bpy.ops.render.render(write_still=True)
    for o, v in gz.items():
        if o.name in bpy.data.objects: o.hide_render = v


exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'giysi.py'), encoding='utf8').read())
