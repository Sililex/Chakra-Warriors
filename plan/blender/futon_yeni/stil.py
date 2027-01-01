"""kos.sh stil.py <T1|T2|T3> <arka|yan> : TEK AKIŞ stil denemesi, gerçek oyun karesinin üstüne (kamera ve güneş kareden çözülür). Oyunda çalışmıyor; yalnız görünüş denemesi.
T1 tüy: fırça lifli ince tabakalar | T2 kütle: ışık alan yumrulu gövde | T3 yüklü: hava toprağı taşır, görünen hava az"""
import sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, numpy as np
from mathutils import Vector, Matrix
from hava import *
a = sys.argv[sys.argv.index('--') + 1:]; TIP, KAM = a[0], a[1]; D = CIK + '/kaynak/'
# kare: (dosya, f px, ufuk y, kişi x, baş y, ayak y, gölge ucu (x,y))
KR = dict(arka=('kosu/oyun_0.png', 985., 525, 1280, 655, 838, (1615, 1020)))
W, H = 2560, 1380
if KAM == 'arka': f, uf, xk, yb, ya, go = KR['arka'][1:]; boy = 1.65
else: f, uf, xk, yb, ya, go = 985., 668, 960, 565, 895, (1410, 828); boy = 1.55
eg = math.atan((H / 2 - uf) / f); ac = lambda y: math.atan((y - H / 2) / f) + eg; dd = boy / (math.tan(ac(ya)) - math.tan(ac(yb))); hh = dd * math.tan(ac(ya))
def yer_nok(x, y):
    v = np.array([(x - W / 2) / f, 1., -(y - H / 2) / f]); c, s = math.cos(-eg), math.sin(-eg); v = np.array([v[0], v[1] * c - v[2] * s, v[1] * s + v[2] * c]); return v * (hh / -v[2])
A = yer_nok(xk, ya); G = yer_nok(*go) - A; gl = math.hypot(G[0], G[1]); print('kamera uzaklık %.2f yükseklik %.2f eğim %.1f | gölge %.2f m güneş açısı %.1f' % (dd, hh, math.degrees(eg), gl, math.degrees(math.atan(boy / gl))))
gunes = bir(V3(-G[0], -G[1], boy))                                                                           # yerden güneşe
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; cam = bpy.data.objects.new('k', bpy.data.cameras.new('k')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.sensor_width = 36; cam.data.lens = f / W * 36
cam.location = (-A[0], -A[1], hh); cam.rotation_euler = (math.pi / 2 - eg, 0, 0)
if KAM == 'yan': YON = Matrix.Rotation(-math.pi / 2, 4, 'Z')                                                  # yan karede atış sağa
else: YON = Matrix.Rotation(-math.radians(27), 4, 'Z')                                                         # arkadan: tek akış okunabilsin diye sağa çevrili
su = bpy.data.objects.new('g', bpy.data.lights.new('g', 'SUN')); su.data.energy = 3.3; su.data.color = (1., .93, .80); su.data.angle = .02; su.rotation_euler = Vector(gunes).to_track_quat('Z', 'Y').to_euler(); sc.collection.objects.link(su)
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.36, .50, .78, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .95


# ------------------------------------------------------------- doku: uzamasına lifli, düzensiz sıklıkta
def lif(n=1024, m=512, tohum=3):
    r = np.random.default_rng(tohum); o = np.zeros((m, n))
    for ku, kv, g in ((3, 14, 1.), (5, 38, .8), (9, 90, .55), (16, 190, .35), (4, 5, .9)):
        F = np.fft.rfft2(r.standard_normal((m, n))); fy = np.fft.fftfreq(m)[:, None] * m; fx = np.fft.rfftfreq(n) * n; F *= np.exp(-.5 * (fx / ku) ** 2 - .5 * ((np.abs(fy) - kv) / (kv * .45)) ** 2); q = np.fft.irfft2(F, (m, n)); o += g * q / q.std()
    o = (o - o.mean()) / o.std(); return np.clip(.5 + .23 * o, 0, 1)
def topak(n=512, tohum=5):
    r = np.random.default_rng(tohum); o = np.zeros((n, n)); fy = np.fft.fftfreq(n)[:, None] * n; fx = np.fft.rfftfreq(n) * n; k = np.hypot(fx, fy); F = np.fft.rfft2(r.standard_normal((n, n))) * np.where(k > 2, k + 1e-6, 1e9) ** -1.55 * np.exp(-(k / 90) ** 2); q = np.fft.irfft2(F, (n, n)); return np.clip(.5 + .22 * q / q.std(), 0, 1)
def doku(ad, x):
    im = bpy.data.images.new(ad, x.shape[1], x.shape[0], float_buffer=True); im.colorspace_settings.name = 'Non-Color'; p = np.ones((*x.shape, 4), np.float32); p[..., :3] = x[..., None]; im.pixels.foreach_set(p.ravel()); return im
_l, _t = lif(), topak(); LIF, TOP = doku('lif', _l), doku('top', _t); tozd = doku('tozd', np.clip(.20 * _l + .86 * np.asarray(_t)[:, np.minimum(511, np.arange(1024) // 2)] - .03, 0, 1)); _q = np.asarray(_t)[:, np.minimum(511, np.arange(1024) // 2)]; karis = doku('karis', np.clip(.42 * _l + .66 * _q - .04, 0, 1))
lin = lambda h: tuple(((int(h[i:i + 2], 16) / 255 + .055) / 1.055) ** 2.4 for i in (0, 2, 4)) + (1.,)


def madde(ad, koyu, acik, im, asin=.75, yum=.16, gec=.45, ust=.94, kabart=.05, kenar=False):
    """ışık alan yüzey: dağınık + arkadan geçen ışık; yoğunluk (köşe) dokuyla aşınır, yalnız kenarda yumuşak"""
    m = bpy.data.materials.new(ad); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N, L = nt.nodes.new, nt.links.new
    def mt(op, x, y=None, z=None, kis=False):
        n = N('ShaderNodeMath'); n.operation = op; n.use_clamp = kis
        for i, q in enumerate((x, y, z)):
            if q is None: continue
            if isinstance(q, (int, float)): n.inputs[i].default_value = q
            else: L(q, n.inputs[i])
        return n.outputs[0]
    t = N('ShaderNodeTexImage'); t.image = im; uv = N('ShaderNodeUVMap'); uv.uv_map = 'uv'; L(uv.outputs[0], t.inputs[0]); n1 = N('ShaderNodeSeparateColor'); L(t.outputs[0], n1.inputs[0]); n1 = n1.outputs[0]; at = N('ShaderNodeAttribute'); at.attribute_name = 'yog'; y = at.outputs['Fac']
    if kenar: lw = N('ShaderNodeLayerWeight'); lw.inputs[0].default_value = .5; y = mt('MULTIPLY', y, mt('SUBTRACT', 1.12, mt('POWER', lw.outputs['Facing'], 1.9), None, True))
    al = mt('MULTIPLY', mt('DIVIDE', mt('SUBTRACT', y, mt('MULTIPLY', mt('SUBTRACT', 1., n1), asin)), yum, None, True), ust)
    mx = N('ShaderNodeMix'); mx.data_type = 'RGBA'; L(mt('MULTIPLY_ADD', n1, 1.5, -.25, True), mx.inputs[0]); mx.inputs[6].default_value = lin(koyu); mx.inputs[7].default_value = lin(acik); bu = N('ShaderNodeBump'); bu.inputs['Strength'].default_value = .5; bu.inputs['Distance'].default_value = kabart; L(n1, bu.inputs['Height'])
    d = N('ShaderNodeBsdfDiffuse'); tr = N('ShaderNodeBsdfTranslucent'); s = N('ShaderNodeMixShader'); s.inputs[0].default_value = gec
    for q in (d, tr): L(mx.outputs[2], q.inputs[0]); L(bu.outputs[0], q.inputs['Normal'])
    L(d.outputs[0], s.inputs[1]); L(tr.outputs[0], s.inputs[2]); b = N('ShaderNodeBsdfTransparent'); s2 = N('ShaderNodeMixShader'); L(al, s2.inputs[0]); L(b.outputs[0], s2.inputs[1]); L(s.outputs[0], s2.inputs[2]); o = N('ShaderNodeOutputMaterial'); L(s2.outputs[0], o.inputs[0]); return m


UC = [0]
def izgara(M, Y, U, Vv, mad, kapali=False):
    n, c = M.shape[:2]; me = bpy.data.meshes.new('x'); q = np.arange(n * c).reshape(n, c); F = np.stack([q[:-1, :-1], q[:-1, 1:], q[1:, 1:], q[1:, :-1]], -1).reshape(-1, 4); me.from_pydata(M.reshape(-1, 3).tolist(), [], F.tolist()); at = me.attributes.new('yog', 'FLOAT', 'POINT'); at.data.foreach_set('value', np.asarray(Y, np.float32).ravel())
    uv = me.uv_layers.new(name='uv'); li = np.empty(len(me.loops), int); me.loops.foreach_get('vertex_index', li); uv.data.foreach_set('uv', np.stack([U.ravel()[li], Vv.ravel()[li]], 1).astype(np.float32).ravel()); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); me.materials.append(mad); o = bpy.data.objects.new('x', me); o.matrix_world = YON; sc.collection.objects.link(o); UC[0] += 2 * len(F); return o


def serit(p, w, ust, mad, i, kav=.35, c=7, bas=.10, son=.22, usiklik=.16):
    """fırça izi: kavisli kesitli şerit; yoğunluk ortada 1, kenarda ve uçlarda 0'a iner"""
    n = len(p); u = np.linspace(0, 1, n); T = bir(np.gradient(p, axis=0)); S = bir(np.cross(T, np.broadcast_to(ust, (n, 3)))); N_ = np.cross(S, T); v = np.linspace(-1, 1, c); w = np.broadcast_to(w, (n,)); M = p[:, None] + S[:, None] * (v[None, :, None] * w[:, None, None]) + N_[:, None] * ((1 - v ** 2)[None, :, None] * w[:, None, None] * kav)
    Y = (1 - np.abs(v[None]) ** 2.2) ** .8 * (ss(0, bas, u) * ss(0, son, 1 - u))[:, None]; uz = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]); izgara(M, Y, np.broadcast_to((uz * usiklik)[:, None] + sa(i, 70), (n, c)), np.broadcast_to(v[None] * .16 * max(.4, w.max() / .4) + sa(i, 71), (n, c)), mad).visible_shadow = False


def govde(p, r, mad, i, yum=.35, bas=.05, son=.30, c=22, yat=1.):
    """yumrulu gövde: iki ölçekli kabarıklık, ışığı üstten alır"""
    n = len(p); u = np.linspace(0, 1, n); T = bir(np.gradient(p, axis=0)); S = bir(np.cross(T, [0, 0, 1.])); N_ = np.cross(S, T); b = np.linspace(0, TP, c + 1); uz = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])
    dal = lambda k1, k2, f: np.sin(uz[:, None] * k1 + k2 * b[None] + f); yu = .5 * dal(1.7, 1, i) * dal(.9, 2, 2 * i) + .32 * dal(3.9, 3, i * 3.) * dal(2.7, 1, i) + .18 * dal(8.3, 5, i * 1.7) * dal(6.1, 2, 1.); R = np.broadcast_to(r, (n,))[:, None] * (1 + yum * yu)
    M = p[:, None] + S[:, None] * (np.cos(b)[None] * R)[..., None] + N_[:, None] * (np.sin(b)[None] * R * yat)[..., None]; M[..., 2] = np.maximum(M[..., 2], .02); Y = np.broadcast_to((ss(0, bas, 1 - u) * ss(0, son, u))[:, None], M.shape[:2]); izgara(M, Y, np.broadcast_to(uz[:, None] * .22 + sa(i, 72), M.shape[:2]), np.broadcast_to(b[None] / TP * 1.0 + sa(i, 73), M.shape[:2]), mad)


def kesekler(n, y0, y1, yuk, boy, tohum=0):
    """kalın toprak parçaları: köşeli gövde, üstü otlu kabuk; gerçek gölge düşürür"""
    m = bpy.data.materials.new('t'); m.use_nodes = True; q = m.node_tree.nodes['Principled BSDF']; q.inputs['Roughness'].default_value = 1; q.inputs['Base Color'].default_value = lin('A4683F'); m2 = m.copy(); m2.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = lin('C98A5C')
    for i in range(n):
        j = i + tohum; bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1 if sa(j, 1) < .6 else 2, radius=1); o = bpy.context.object; e = boy * (.12 + .88 * sa(j, 2) ** 3.2)
        for k, v in enumerate(o.data.vertices): v.co *= .72 + .55 * sa(j * 50 + k, 3)
        y = y0 + (y1 - y0) * sa(j, 4) ** .7; h = yuk * sa(j, 6) ** 2.2 * (.4 + .6 * (y - y0) / max(.1, y1 - y0)); o.matrix_world = YON @ Matrix.Translation(((sa(j, 5) - .5) * 2 * (.35 + .5 * h), y, h + e * .4)) @ Matrix.Rotation(sa(j, 7) * 6, 4, (1, .3 * sa(j, 8), .4)) @ Matrix.Diagonal((e, e * (.7 + .6 * sa(j, 9)), e * (.45 + .4 * sa(j, 10)), 1)); o.data.materials.append(m if sa(j, 11) < .6 else m2)


def yol(y0, y1, z0, z1, n, sap=0., i=0, dal=.10): y = np.linspace(y0, y1, n); u = (y - y0) / (y1 - y0); return np.stack([sap * u + dal * np.sin(y * .9 + i * 2.1) * u, y, z0 + (z1 - z0) * ss(0, .45, u) + dal * .8 * np.sin(y * 1.25 + i * 1.3) * u], 1)


hava = madde('hava', '9FC3E2', 'FFFFFF', LIF, .80, .20, .45); ince = madde('ince', 'B9D5EC', 'FFFFFF', LIF, .70, .28, .5, .85); ON = 6.3 if KAM == 'yan' else 12.
O_ = ON / 6.3                                                                                                  # boy ölçeği
def telcik(n, y0, y1, cap, kal, k=0, z=1.):                                                                    # az, kopuk, eşit olmayan hız izleri
    for i in range(n): a0 = y0 + (y1 - y0) * sa(i + k, 1); an = (i + k) * GA; q = cap * (.3 + .7 * sa(i + k, 3)) * (.35 + .65 * a0 / ON); L_ = (.7 + 2.6 * sa(i + k, 2) ** 2) * O_; m = 24; p = yol(a0, a0 + L_, z + math.sin(an) * q * .8, z + math.sin(an) * q * .95, m, 0, i + k, .02); p[:, 0] += math.cos(an) * q; o = serit(p, kal * (.25 + sa(i + k, 4) ** 2.4) * np.sin(np.linspace(.15, 3., m)), (math.cos(an), 0, math.sin(an) + .2), ince, i + k + 20, .3, 5, .25, .35)
def cephe(n, y, cap, r0, mad, k=0, z=1., geri=1.):                                                              # yırtık ön: her lob ayrı boy ve ilerilikte, arkaya uzar
    for i in range(n): an = (i + .7 * sa(i + k, 1)) * TP / n; q = cap * (.25 + .75 * sa(i + k, 2)); L_ = geri * (.7 + 1.7 * sa(i + k, 3)); y1 = y - .9 * sa(i + k, 4) ** 1.6 * geri; m = 44; u = np.linspace(0, 1, m); p = yol(y1 - L_, y1, z + math.sin(an) * q * .55, z + math.sin(an) * q, m, 0, i + k, .04); p[:, 0] += math.cos(an) * q * (.6 + .4 * u); govde(p, r0 * (.45 + .9 * sa(i + k, 5) ** 1.5) * np.sin(np.pi * np.clip(u, 0, 1) ** 1.9 * .97 + .06) ** .8, mad, i + k + 3, .75, .05, .6, 20)
hav2 = madde('hav2', '8DB7DC', 'FFFFFF', karis, 1.0, .20, .42, .92, .07)
if TIP == 'T1':
    for i in range(9): y0 = ON * (.10 + .55 * sa(i, 1)); L_ = ON * (.22 + .5 * sa(i, 2)); an = i * GA; q = .06 + .40 * sa(i, 3) * y0 / ON * 1.4; m = 40; u = np.linspace(0, 1, m); p = yol(y0, min(ON, y0 + L_), 1.18 - .1 * y0 / ON + math.sin(an) * q * .6, 1.02 + math.sin(an) * q, m, math.cos(an) * q, i, .05); serit(p, (.05 + .20 * sa(i, 4) ** 1.4) * O_ ** .5 * (.25 + .75 * u ** .8), (math.sin(an), 0, math.cos(an)), hava, i, .5, 7, .30, .16 + .3 * sa(i, 5), .10 + .15 * sa(i, 6))
    telcik(9, .5, ON * .85, .75, .035)
def kubbe(y0, y1, r0, r1, a0, ac_, mad, i, m=60, c=30, one=.18, z=1.05, x=0., bs=.55):
    """açık kavisli basınç tabakası: tüp değil, bir yay parçası; ön kenarı dalgalı, arkası aşınır"""
    u = np.linspace(0, 1, m)[:, None]; v = np.linspace(-1, 1, c)[None]; an = a0 + v * ac_ * (.55 + .45 * u) + .25 * u; r = r0 + (r1 - r0) * u ** .8; r = r * (1 + .10 * np.sin(v * 5 + u * 6 + i) + .06 * np.sin(v * 11 - u * 9 + i * 2)); on = one * ON * (.5 * np.sin(v * 4.1 + i * 1.9) + .35 * np.sin(v * 9.3 + i) - .5 * v ** 2); y = y0 + (y1 - y0) * u + on * u
    M = np.stack([x + np.cos(an) * r, y, np.maximum(.03, z + np.sin(an) * r * .85)], -1); Y = (1 - np.abs(v) ** 2.5) ** .7 * ss(0, bs, u) * ss(0, .05, 1 - u); o = izgara(M, Y * np.ones((m, c)), y * .16 + sa(i, 80), np.broadcast_to(v * .30 * (.4 + u) + sa(i, 81), (m, c)), mad); o.visible_shadow = z < 1 and i % 3 == 0
def tozluk(toplar, y0, y1, mad, coz=.055):
    """kaynaşmış toz kütlesi: küreler tek yüzeye erir, ışığı bulutlarımız gibi üstten alır; arkaya doğru aşınıp kopar"""
    mb = bpy.data.metaballs.new('mb'); mb.resolution = mb.render_resolution = coz; o = bpy.data.objects.new('mb', mb); sc.collection.objects.link(o)
    for x, y, z, r in toplar: e = mb.elements.new(); e.co = (x, y, z); e.radius = r * 1.5; e.type = 'ELLIPSOID'; e.size_x = 1; e.size_y = 1.35; e.size_z = .8
    bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o); q = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('co', q); q = q.reshape(-1, 3)
    for k, g in ((3.1, .05), (7.3, .025), (15., .010)): q += g * np.stack([np.sin(q[:, 1] * k + q[:, 2] * k * 1.3 + 1), .5 * np.sin(q[:, 0] * k * 1.2 + 2), np.sin(q[:, 1] * k * .9 + q[:, 0] * k * 1.1)], 1)
    q[:, 2] = np.maximum(q[:, 2], .015); me.vertices.foreach_set('co', q.ravel()); at = me.attributes.new('yog', 'FLOAT', 'POINT'); at.data.foreach_set('value', (1.15 * ss(y0, y0 + .75 * (y1 - y0), q[:, 1])).astype(np.float32)); uv = me.uv_layers.new(name='uv'); li = np.empty(len(me.loops), int); me.loops.foreach_get('vertex_index', li)
    uv.data.foreach_set('uv', np.stack([q[li, 1] * .20 + q[li, 0] * .05, q[li, 0] * .45 + q[li, 2] * .60], 1).astype(np.float32).ravel()); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); me.materials.append(mad); o = bpy.data.objects.new('t', me); o.matrix_world = YON; sc.collection.objects.link(o); UC[0] += len(me.loops) - 2 * len(me.polygons)
def otlar(n, y0, y1, yuk):
    m = bpy.data.materials.new('o'); m.use_nodes = True; q = m.node_tree.nodes['Principled BSDF']; q.inputs['Base Color'].default_value = lin('D2AE6C'); q.inputs['Roughness'].default_value = 1
    for i in range(n): L_ = .10 + .20 * sa(i, 1); u = np.linspace(0, 1, 5)[:, None]; v = np.array([[-1, 0, 1.]]); k = .018 * (1 - u) ** .6 + .001; M = np.stack([v * k, L_ * u * np.ones_like(v), .10 * u ** 2 * np.ones_like(v) + np.abs(v) * -k * .5], -1); o = izgara(M, np.ones((5, 3)), u * np.ones_like(v), u * np.ones_like(v), m); o.matrix_world = YON @ Matrix.Translation(((sa(i, 2) - .5) * 1.7, y0 + (y1 - y0) * sa(i, 3) ** .7, .12 + yuk * sa(i, 4) ** 1.7)) @ Matrix.Rotation((sa(i, 5) - .5) * .9, 4, 'Z') @ Matrix.Rotation((sa(i, 6) - .4) * .9, 4, 'X') @ Matrix.Rotation(sa(i, 7) * 3, 4, 'Y')
def yarik(y0, y1, en):
    """sökülmüş iz: çukurun iki yanında kalınlığı olan kabuk levhalar, tabanı koyu taze toprak"""
    m = bpy.data.materials.new('y'); m.use_nodes = True; q = m.node_tree.nodes['Principled BSDF']; q.inputs['Roughness'].default_value = 1; q.inputs['Base Color'].default_value = lin('8A5433'); k = 40; u = np.linspace(0, 1, k); g = en * np.sin(np.pi * u ** .8) ** .7 * (.7 + .45 * np.sin(u * 23) * np.sin(u * 9 + 1)) + .01; y = y0 + (y1 - y0) * u; v = np.linspace(-1, 1, 5); izgara(np.stack([v[None] * g[:, None] + .08 * np.sin(y[:, None] * 2.3), y[:, None] * np.ones((1, 5)), np.full((k, 5), .012)], -1), np.ones((k, 5)), y[:, None] * np.ones((1, 5)), v[None] * np.ones((k, 1)), m)
    m2 = m.copy(); m2.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = lin('CF9266')
    for i in range(22):
        t = sa(i, 1); s_ = 1 if i % 2 else -1; bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=1); o = bpy.context.object; e = .05 + .13 * sa(i, 2) ** 2
        for j, w_ in enumerate(o.data.vertices): w_.co *= .75 + .5 * sa(i * 60 + j, 3)
        o.matrix_world = YON @ Matrix.Translation((s_ * float(np.interp(t, u, g)) + .08 * math.sin((y0 + (y1 - y0) * t) * 2.3), y0 + (y1 - y0) * t, e * .35)) @ Matrix.Rotation(s_ * -(.35 + .6 * sa(i, 4)), 4, 'Y') @ Matrix.Rotation(sa(i, 5) * 3, 4, 'Z') @ Matrix.Diagonal((e, e * 1.5, e * .38, 1)); o.data.materials.append(m2)
if TIP == 'T2':
    for i, (y0, y1, r0, r1, a0, ac_) in enumerate(((.16, .97, .10, .80, 1.7, .95), (.30, 1.0, .16, .62, -.5, .75), (.22, .84, .10, .46, 3.3, .8), (.05, .55, .04, .26, 1.0, 1.1))): kubbe(y0 * ON, y1 * ON, r0, r1 * O_ ** .4, a0, ac_, hav2, i + 1)
    telcik(9, .5, ON * .85, .8, .035)
if TIP == 'T3':
    toz = madde('toz', 'DDA67C', 'FFF3E2', tozd, 1.0, .30, .50, .88, .04)
    for i in range(20): t = sa(i, 1); y1 = ON * (.42 + .60 * t); L_ = ON * (.14 + .26 * sa(i, 2)); h = (.10 + .42 * sa(i, 3) ** 1.4) * (.45 + .75 * t) * O_ ** .35; kubbe(y1 - L_, y1, h * (.9 + .5 * sa(i, 6)), h * .55, 1.57 + (sa(i, 4) - .5) * .9, 1.25, toz, i + 3, 40, 22, .035, .02 + .10 * sa(i, 7), (sa(i, 5) - .5) * 1.5 * (.4 + .6 * t), .35)
    yarik(ON * .30, ON * .90, .24)
    for i in range(4): y0 = ON * (.06 + .2 * i * sa(i, 9)); m = 46; u = np.linspace(0, 1, m); serit(yol(y0, ON * (1.02 - .13 * i), 1.2 - .05 * i, .98 + .17 * (i - 1.2), m, .16 * (i - 1.5), i), (.17, .08, .13, .05)[i] * (.2 + .8 * u ** .8), (math.sin(i * 1.7), 0, math.cos(i * 1.7)), hava, i, .5, 7, .15, .30, .13)
    telcik(8, .6, ON * .9, .7, .03); kesekler(30, ON * .5, ON * 1.08, 1.15, .10); otlar(42, ON * .35, ON * 1.12, 1.35)
bpy.ops.mesh.primitive_plane_add(size=200); y_ = bpy.context.object; y_.is_shadow_catcher = True
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 48; sc.cycles.use_denoising = True; sc.cycles.transparent_max_bounces = 24; sc.cycles.max_bounces = 4; sc.render.film_transparent = True; sc.view_settings.view_transform = 'Standard'; sc.render.resolution_x, sc.render.resolution_y = W * 5 // 8, H * 5 // 8; sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'; sc.render.filepath = D + '_stil_%s_%s.png' % (TIP, KAM); bpy.ops.render.render(write_still=True); print('üçgen', UC[0])
