"""Oyunun kan sistemi (2027-01-01): sıçrama = gerçek sıvı biçimi (metaball ipçikler uzar, incelir, damlalara kopar), 60 kare/sn, kare başına bir ağ;
leke = metaball birikintinin üstten çekimi (renk + yüzey yönü). blender -b --python kan.py -- sicrama <ad> | leke
Birim m, ileri +Y, yukarı +Z (glTF'te ileri -Z)."""
import bpy, math, os, sys
import numpy as np
K = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..')); OUT = K + '/godot/assets/fx_bl/kan/'
arg = sys.argv[sys.argv.index('--') + 1:]
def sil():
    bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete()
    for b in (bpy.data.meshes, bpy.data.metaballs, bpy.data.materials):
        for x in list(b): b.remove(x)
def ag(P, R, coz, ad):
    """toplar -> tek sıvı yüzey"""
    mb = bpy.data.metaballs.new(ad); mb.resolution = coz; mb.render_resolution = coz; mb.threshold = .35
    for p, r in zip(P, R):
        e = mb.elements.new(); e.co = p; e.radius = r * 1.75; e.stiffness = 2.0
    o = bpy.data.objects.new(ad, mb); bpy.context.collection.objects.link(o); bpy.context.view_layer.update()
    m = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o); bpy.data.metaballs.remove(mb)
    m.name = ad
    for q in m.polygons: q.use_smooth = True
    return m
# ip sayısı, hız alt / üst, yatay açılma, dikey alt / üst açı, kalınlık, tohum
TUR = {'kesik': (34, .8, 9.5, 58, -6, 46, .0105, 3), 'darbe': (38, .5, 7.5, 120, -18, 60, .0115, 11), 'hafif': (16, .5, 6., 46, 0, 44, .0095, 23)}
KARE = 46
def sicrama(ad):
    sil(); n, v0, v1, yan, d0, d1, kal, tohum = TUR[ad]; r = np.random.default_rng(tohum); ip = []
    for i in range(n):
        y = math.radians(yan * ((i + .5) / n - .5) + r.normal(0, 5)); d = math.radians(r.uniform(d0, d1)); h = (.28 + .72 * r.random() ** 1.3) * v1; m = int(9 + 9 * h / v1)
        ip.append(dict(y=y, d=d, m=m, v=np.linspace(max(v0, h * r.uniform(.25, .5)), h, m), k=kal * (.5 + 1.1 * r.random() ** 2), f=r.uniform(0, 6.3), w=r.uniform(.9, 1.7), bk=r.uniform(-.25, .25), t=r.uniform(0, .03), g=.07 * np.sin(np.linspace(0, 1, m)[:, None] * r.uniform(2.5, 6.5, (1, 3)) + r.uniform(0, 6.3, (1, 3))) * np.linspace(.2, 1, m)[:, None] + r.normal(0, .006, (m, 3))))
    for k in range(KARE):
        t0 = (k + 1) / 60.; P = []; R = []
        for s in ip:
            t = t0 - s['t']
            if t <= 0: continue
            u = np.linspace(0, 1, s['m']); y = s['y'] + s['bk'] * (1 - u) ** 2; v = s['v']
            sur = (1 - np.exp(-2.6 * t)) / 2.6   # hava direnci
            X = np.stack([np.sin(y) * np.cos(s['d']) * v, np.cos(y) * np.cos(s['d']) * v, np.sin(s['d'] * (.75 + .25 * u)) * v], 1) * sur + s['g'] * t * 5.
            X[:, 2] -= .5 * 11. * t * t
            kop = np.clip(t / .19, 0, 1)    # ipçik boncuklaşır: araları incelir, boncuklar toplanır
            bon = .5 + .5 * np.cos(u * s['m'] * s['w'] + s['f']); inc = (1 - kop) * 1. + kop * (.12 + 1.15 * bon ** 1.5)
            uc = .62 + .55 * u ** 3; rr = s['k'] * inc * uc * (1.25 - .45 * np.clip(t / .25, 0, 1)) * np.clip(t / .02, .4, 1) * (1 - .55 * np.clip((t0 - .5) / .27, 0, 1))
            for a in range(s['m'] - 1):   # kopana dek aralar dolu
                uz = np.linalg.norm(X[a + 1] - X[a]); ara = int(min(9, uz / max(.007, rr[a] * .9))) if kop < .62 else 0
                for b in range(1, ara + 1):
                    q = b / (ara + 1); P.append(X[a] * (1 - q) + X[a + 1] * q); R.append((rr[a] * (1 - q) + rr[a + 1] * q) * (1 - .55 * kop * 4 * q * (1 - q)))
            for a in range(s['m']):
                if rr[a] > .0026:
                    P.append(X[a]); R.append(rr[a]); hz = np.array([math.sin(y[a]) * v[a], math.cos(y[a]) * v[a], v[a] * math.sin(s['d']) - 11 * t])
                    hz = hz * math.exp(-1.6 * t)
                    if kop > .35:   # uçan damla hız yönünde uzar: önü dolgun, kuyruğu ince
                        for c in (1, 2, 3): P.append(X[a] - hz * .0022 * c); R.append(rr[a] * (1 - .24 * c))
        m = ag(P, R, .0062 if k < 12 else .0072, 'k%02d' % k); o = bpy.data.objects.new('k%02d' % k, m); bpy.context.collection.objects.link(o)
        if len(m.polygons) > 6000: d = o.modifiers.new('d', 'DECIMATE'); d.ratio = 6000 / len(m.polygons)
    bpy.ops.object.select_all(action='SELECT'); bpy.ops.export_scene.gltf(filepath=OUT + 'kan_%s.glb' % ad, export_format='GLB', export_yup=True, export_apply=True, export_materials='NONE', export_texcoords=False, export_animations=False)
    print('KAN', ad, [len(o.data.polygons) for o in bpy.data.objects][::9])

# ------------------------------------------------------------------ lekeler (1 x 1 m kare içinde)
def leke_top(tur, r):
    P, R = [], []
    def top(x, y, s): P.append((x, y, 0)); R.append(s)
    def parmak(a, r0, r1, k):   # merkezden çıkan, ucu damlalı ince kol
        n = int((r1 - r0) / (k * .55)) + 2; eg = r.normal(0, .25)
        for i in range(n):
            u = i / (n - 1); q = r0 + (r1 - r0) * u; top(math.cos(a + eg * u * u) * q, math.sin(a + eg * u * u) * q, k * (1 - .72 * u ** .6))
        top(math.cos(a + eg) * r1, math.sin(a + eg) * r1, k * r.uniform(.55, .95))
        if r.random() < .6: q = min(.46, r1 + r.uniform(.03, .08)); top(math.cos(a + eg) * q, math.sin(a + eg) * q, k * r.uniform(.25, .5))
    if tur == 'gol':
        for i in range(34): a = r.uniform(0, 6.28); q = .27 * math.sqrt(r.random()); top(math.cos(a) * q * 1.1, math.sin(a) * q * .9, r.uniform(.07, .12))
        for i in range(7): a = r.uniform(0, 6.28); q = r.uniform(.28, .36); top(math.cos(a) * q, math.sin(a) * q, r.uniform(.035, .07))
        for i in range(9): a = r.uniform(0, 6.28); q = r.uniform(.40, .46); top(math.cos(a) * q, math.sin(a) * q, r.uniform(.006, .016))
    elif tur == 'darbe':   # ortası dolu, çevresinde çok sayıda ince düz ışın; uzun ışının ucu kopmuş damla
        for i in range(30): a = r.uniform(0, 6.28); q = .15 * math.sqrt(r.random()); top(math.cos(a) * q, math.sin(a) * q * .85, r.uniform(.022, .055))
        for i in range(46):
            a = 6.28 * i / 46 + r.normal(0, .07); r1 = .17 + .24 * r.random() ** 2.2; k = r.uniform(.007, .019); n = int((r1 - .1) / .005)
            for j in range(n): u = j / n; q = .1 + (r1 - .1) * u; top(math.cos(a) * q, math.sin(a) * q, k * (1 - .8 * u ** .5) + .002)
            q = r1 + .012
            if r.random() < .55:
                for j in range(4): top(math.cos(a) * (q + j * .006), math.sin(a) * (q + j * .006), k * (.35 + .16 * j))
        for i in range(60): a = r.uniform(0, 6.28); q = .2 + .27 * r.random() ** 1.5; top(math.cos(a) * q, math.sin(a) * q, .003 + .011 * r.random() ** 3)
    elif tur == 'iz':   # +Y yönünde fışkırmış: ince uzun gözyaşı izleri, ileride seyrelir
        for i in range(44):
            v = r.random() ** 1.3; y0 = -.42 + .72 * v; x0 = r.normal(0, .035 + .085 * v); b = r.uniform(.03, .15) * (1.2 - .5 * v); k = r.uniform(.006, .023) * (1.15 - .5 * v); eg = x0 * .9; n = int(b / .005) + 2
            for j in range(n): u = j / (n - 1); top(x0 + eg * u * b * 2, y0 + b * u, max(.0025, k * (min(1, .45 + u * 2.4) if u < .3 else (1 - (u - .3) / .7) ** .8)))
            if r.random() < .5: top(x0 + eg * b * 2.5, min(.47, y0 + b * 1.15), k * .28)
        for i in range(60): v = r.random(); top(r.normal(0, .05 + .09 * v), -.44 + .9 * v, .003 + .009 * r.random() ** 3)
    elif tur == 'damla':
        for i in range(7):
            a = r.uniform(0, 6.28); q = .36 * math.sqrt(r.random()); s = r.uniform(.03, .065); x, y = math.cos(a) * q, math.sin(a) * q; top(x, y, s)
            for j in range(7): b = r.uniform(0, 6.28); top(x + math.cos(b) * s * 1.0, y + math.sin(b) * s * 1.0, s * r.uniform(.12, .28))
        for i in range(16): top(r.uniform(-.42, .42), r.uniform(-.42, .42), r.uniform(.004, .012))
    else:   # duvar: üstte darbe, aşağı (-Y) süzülen akıntılar
        for i in range(12): a = r.uniform(0, 6.28); q = .1 * math.sqrt(r.random()); top(math.cos(a) * q, .2 + math.sin(a) * q * .8, r.uniform(.03, .06))
        for i in range(13):
            a = 6.28 * i / 13 + r.normal(0, .25); q1 = r.uniform(.11, .2)
            for j in range(9): u = j / 8; q = .08 + (q1 - .08) * u; top(math.cos(a) * q, .2 + math.sin(a) * q, .02 * (1 - .6 * u))
        for i in range(9):
            x = r.normal(0, .085); y1 = r.uniform(-.44, -.02); y0 = .2; k = r.uniform(.008, .014); n = int((y0 - y1) / .007)
            for j in range(n): u = j / n; top(x + .006 * math.sin(u * 9 + i), y0 + (y1 - y0) * u, k * (1 - .45 * u))
            top(x + .006 * math.sin(9 + i), y1, k * 1.25)
        for i in range(26): top(r.uniform(-.36, .36), r.uniform(-.1, .45), (lambda z: .003 + .009 * z ** 3)(r.random()))
    return P, R
def mat(ad, yon):
    m = bpy.data.materials.new(ad); m.use_nodes = True; T = m.node_tree; T.nodes.clear(); N = T.nodes.new; L = T.links.new; e = N('ShaderNodeEmission'); o = N('ShaderNodeOutputMaterial'); L(e.outputs[0], o.inputs[0]); g = N('ShaderNodeNewGeometry')
    if yon:   # yüzey yönü 0..1
        a = N('ShaderNodeVectorMath'); a.operation = 'MULTIPLY_ADD'; a.inputs[1].default_value = (.5, .5, .5); a.inputs[2].default_value = (.5, .5, .5); L(g.outputs['Normal'], a.inputs[0]); L(a.outputs[0], e.inputs[0])
    else:     # kalın yer koyu, ince kenar canlı kırmızı, en dışta kurumuş koyu çizgi
        s = N('ShaderNodeSeparateXYZ'); L(g.outputs['Position'], s.inputs[0]); q = N('ShaderNodeMapRange'); q.inputs[1].default_value = 0; q.inputs[2].default_value = .034; L(s.outputs[2], q.inputs[0])
        c = N('ShaderNodeValToRGB'); R = c.color_ramp; R.elements[0].position = 0; R.elements[0].color = (.17, .006, .010, 1); R.elements[1].position = 1; R.elements[1].color = (.135, .003, .007, 1)
        for p, k in ((.10, (.40, .010, .014, 1)), (.45, (.27, .006, .011, 1))): x = R.elements.new(p); x.color = k
        L(q.outputs[0], c.inputs[0]); L(c.outputs[0], e.inputs[0])
    return m
def leke():
    sil(); S = bpy.context.scene; S.render.engine = 'BLENDER_EEVEE_NEXT'; S.render.resolution_x = S.render.resolution_y = 512; S.render.film_transparent = True; S.render.image_settings.file_format = 'PNG'; S.render.image_settings.color_mode = 'RGBA'; S.eevee.taa_render_samples = 16
    c = bpy.data.cameras.new('c'); c.type = 'ORTHO'; c.ortho_scale = 1.; co = bpy.data.objects.new('c', c); co.location = (0, 0, 2); S.collection.objects.link(co); S.camera = co
    for tur, n in (('gol', 2), ('darbe', 2), ('iz', 2), ('damla', 1), ('duvar', 2)):
        for i in range(n):
            P, R = leke_top(tur, np.random.default_rng(100 * i + len(tur) * 7 + 5)); m = ag(P, R, .0038, 'l'); v = np.zeros(len(m.vertices) * 3, 'f'); m.vertices.foreach_get('co', v); v = v.reshape(-1, 3)
            v[:, 2] = np.where(v[:, 2] > 0, .034 * (1 - np.exp(-v[:, 2] / .03)), v[:, 2]); m.vertices.foreach_set('co', v.ravel()); m.update()   # yassı, yüzey gerilimli kenar
            o = bpy.data.objects.new('l', m); S.collection.objects.link(o)
            for yon in (0, 1):
                m.materials.clear(); m.materials.append(mat('m%d' % yon, yon)); S.view_settings.view_transform = 'Raw' if yon else 'Standard'; S.render.filepath = OUT + 'leke_%s%d%s.png' % (tur, i, '_n' if yon else ''); bpy.ops.render.render(write_still=True)
            bpy.data.objects.remove(o)
leke() if arg[0] == 'leke' else sicrama(arg[1])
