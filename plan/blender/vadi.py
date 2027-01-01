"""KONOHA KAPISI -> VADI (2026-12-19): yer once, esya sonra. Arazi, dere, yol, tarla, ev, koru tek tasarimdan cikar.
x dogu, y kuzey, kapi (0,0), yol guneye iner (y=-900). Yukseklik H(x,y) ve yerlesim listesi oyuna da ayni sayilarla gidecek (vadi.json).
blender -b -t 6 --python vadi.py -- <cikti klasoru> [kamera,kamera]"""
import sys, os, math, json, random
sys.path.insert(0, 'D:/Naruto 3D Game/plan/blender/konoha2')
import bpy, numpy as np
bpy.ops.wm.read_factory_settings(use_empty=True)
from sur import *
A = sys.argv[sys.argv.index('--') + 1:]; O = A[0]; SEC = A[1].split(',') if len(A) > 1 else None
K = 'D:/Naruto 3D Game/godot/assets/world_bl/'; R = random.Random(7); RN = np.random.default_rng(7); sc = bpy.context.scene
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1)); G1 = RN.random((256, 256))


def gur(x, y, o):   # deger gurultusu 0..1
    x = np.asarray(x, float) / o + 91.3; y = np.asarray(y, float) / o + 37.7; i, j = np.floor(x).astype(int), np.floor(y).astype(int); u, v = x - i, y - j; u = u * u * (3 - 2 * u); v = v * v * (3 - 2 * v); g = lambda a, b: G1[a % 256, b % 256]
    return (g(i, j) * (1 - u) + g(i + 1, j) * u) * (1 - v) + (g(i, j + 1) * (1 - u) + g(i + 1, j + 1) * u) * v


# ---- omurga
YB = -525.   # kopru
yol = lambda y: (46 * np.sin(np.asarray(y) / 135.) - 20 * np.sin(np.asarray(y) / 61.)) * ss(-20, -170, y)
dere = lambda y: yol(y) + 62 - 124 * ss(-440, -610, y) + 9 * np.sin(np.asarray(y) / 37.)
taban = lambda y: .016 * np.minimum(np.asarray(y, float), 0)
EV = [(-152, -196, .12), (-160, -232, -.05), (-157, -272, -.12), (-166, -318, .1), (-190, -252, .0)]   # yoldan uzaklik, y, donme
PATIKA = [(0, -128), (-40, -134), (-82, -146), (-120, -166), (-138, -190), (-142, -232), (-140, -272), (-147, -318), (-128, -372), (-70, -420), (0, -440)]   # koy yolu: yoldan ayrilir, evlerin onunden gecer, asagida yola doner
PAT = []
for (a, b), (c, d) in zip(PATIKA, PATIKA[1:]):
    n = max(2, int(math.hypot(c - a, d - b) / 2)); PAT += [(a + (c - a) * i / n, b + (d - b) * i / n) for i in range(n)]
for _ in range(14):
    PAT = [PAT[0]] + [tuple((PAT[i - 1][k] + 2 * PAT[i][k] + PAT[i + 1][k]) / 4 for k in (0, 1)) for i in range(1, len(PAT) - 1)] + [PAT[-1]]
PAT = np.array([(a + float(yol(b)), b) for a, b in PAT]); TY = -690.; TX = float(yol(TY))


def pmes(x, y):
    d = np.full(np.shape(x), 1e9)
    for a, b in PAT:
        d = np.minimum(d, (x - a) ** 2 + (y - b) ** 2)
    return np.sqrt(d)


def arazi(x, y, pm=None):
    x, y = np.asarray(x, float), np.asarray(y, float); d = x - yol(y); t0 = taban(y); sd = np.abs(x - dere(y)); rd = np.abs(d); dar = 1 - .62 * ss(-560, -760, y)
    b = np.where(d < 0, 175 * ss(-20, -120, y) + 60, 118) * dar * (.82 + .36 * gur(x * .3, y, 120)); tepe = (62 + 26 * gur(x, y, 190)) * ss(0, 235, rd - b) + 5 * (gur(x, y, 46) - .5) * ss(0, 60, rd - b) + 1.1 * (gur(x, y, 22) - .4) * ss(12, 40, rd)
    h = t0 + tepe
    ty = ss(-116, -150, y) * (1 - ss(-415, -470, y))   # teraslar: bati yamaci
    k = np.clip(-d - 17 + 13 * (gur(x * .25, y, 64) - .5) * ss(17, 40, -d), 0, 133) / 133. * 12 * 1.35; q = np.floor(k / 1.35); f = k / 1.35 - q; basamak = q * 1.35 + 1.35 * ss(.84, .99, f); dolgu = .3 * ss(.0, .03, f) * (1 - ss(.06, .10, f)) * (q >= 0)
    ser = np.abs((((y + 9 * gur(x, y, 70) + q * 11.3) / 31.) % 1) - .5) * 31; bent = .3 * (1 - ss(.35, .9, 15.5 - ser))
    ic = (k > .02) & (k < 11.98 * 1.35) & (f > .1) & (f < .84) & (ser < 14.6); t_h = t0 + basamak + np.where(ic, 0, np.maximum(dolgu, bent)) * (k < 11.9 * 1.35)
    h = h * (1 - ty) + (t_h + tepe * ss(140, 190, -d)) * ty * (d < 0) + h * ty * (d >= 0); tarla = ic & (ty > .97) & (d < 0)
    for u, v, _ in EV:   # ev duzlukleri
        ex = float(yol(v)) + u; r = np.hypot(x - ex, y - v); w = 1 - ss(11, 22, r); h = h * (1 - w) + (float(taban(v)) + 12 * 1.35 + (3.2 if u < -175 else 0)) * w
    if pm is not None:
        tarla = tarla & (pm > 3.6); w = (1 - ss(2., 5.5, pm)) * ty * (d < 0); h = h * (1 - w) + (t0 + k + .25) * w
    # tapinak sirti: merdiven kosusu + duzluk
    e = x - TX; w = (1 - ss(6, 24, np.abs(y - TY))) * ss(9, 14, e) * (1 - ss(96, 130, e)); bas = float(taban(TY)); h = h * (1 - w) + (bas + 15.4 * np.clip((e - 17) / 35., 0, 1)) * w
    w = 1 - ss(17, 36, np.hypot(e - 72, y - TY)); h = h * (1 - w) + (bas + 15.4) * w
    w = 1 - ss(3.6 + 9 * (1 - ss(0, -80, -y * -1)), 13 + 12 * (1 - ss(0, -80, -y * -1)), rd); h = h * (1 - w) + (t0 + .1) * w   # yol
    w = 1 - ss(3.5, 12., sd + 2.2 * (gur(x, y, 15) - .5)); h = h * (1 - w) + np.minimum(h, t0 - 2.1) * w   # dere yatagi
    w = 1 - ss(14, 40, np.abs(y - 8)); h = h * (1 - w * (np.abs(x) < 400)) + t0 * w * (np.abs(x) < 400)
    h = h + (1.5 * gur(x, y, 34) + 2.6 * gur(x, y, 78) - 1.6) * ss(14, 34, rd) * ss(12, 26, sd) * (1 - ty * (d < 0)) * (1 - ss(-40, -20, y)) * np.where(np.hypot(e - 72, y - TY) < 40, 0, 1)
    return h, tarla


X0, X1, Y0, Y1, AD = -400, 420, -960, 70, 1.5; xs = np.arange(X0, X1 + .1, AD); ys = np.arange(Y0, Y1 + .1, AD); XX, YY = np.meshgrid(xs, ys); PM = pmes(XX, YY); HH, TAR = arazi(XX, YY, PM); nx, ny = len(xs), len(ys)


def z(x, y):
    i = min(max((x - X0) / AD, 0), nx - 1.01); j = min(max((y - Y0) / AD, 0), ny - 1.01); a, b = int(i), int(j); u, v = i - a, j - b
    return float((HH[b, a] * (1 - u) + HH[b, a + 1] * u) * (1 - v) + (HH[b + 1, a] * (1 - u) + HH[b + 1, a + 1] * u) * v)


ij = lambda x, y: (min(max(int((y - Y0) / AD + .5), 0), ny - 1), min(max(int((x - X0) / AD + .5), 0), nx - 1))
D = XX - yol(YY); SD = np.abs(XX - dere(YY)); gy, gx = np.gradient(HH, AD); EG = np.hypot(gx, gy); genis = 5.2 + 9 * (1 - ss(-95, -45, -(-YY) * 1.)) * 0 + 9 * ss(-95, -50, YY); YM = 1 - ss(genis - 1.2, genis + 1.3, np.abs(D) + 2.2 * (gur(XX, YY, 5) - .5)); PATM = 1 - ss(1.2, 2.5, PM + .9 * (gur(XX, YY, 3) - .5)); YUK = HH - taban(YY)
EVM = np.zeros_like(HH)
for u, v, _ in EV:
    EVM = np.maximum(EVM, 1 - ss(8, 13, np.hypot(XX - float(yol(v)) - u - 4, YY - v) + 4 * (gur(XX, YY, 6) - .5)))
TPM = 1 - ss(12, 17, np.hypot(XX - TX - 70, YY - TY) + 4 * (gur(XX, YY, 6) - .5)); CAY = np.array([float(yol(YB - 34)) + 19, YB - 34]); CAYM = 1 - ss(9, 14, np.hypot(XX - CAY[0] + 3, YY - CAY[1]) + 3 * (gur(XX, YY, 6) - .5)); TOP = np.clip(YM + PATM + .85 * EVM + .7 * TPM + .85 * CAYM, 0, 1)
ORM = ss(7, 15, YUK + 9 * (gur(XX, YY, 60) - .5)) * (YY < -35); TERB = (D < -12) & (D > -205) & (YY < -118) & (YY > -452); ORM = np.where(TERB & (YUK < 24), 0, ORM); ORM = np.maximum(ORM, ss(-610, -690, YY) * ss(12, 30, np.abs(D) + 10 * (gur(XX, YY, 30) - .5)) * (SD > 7)); ORM = ORM * (1 - np.clip(EVM * 1.6 + TPM * 1.6 + CAYM * 1.6, 0, 1)) * (1 - ((np.abs(YY - TY) < 8) & (XX > TX) & (XX < TX + 90)))
# ---- zemin orgusu
me = bpy.data.meshes.new('zemin'); V3 = np.dstack([XX, YY, HH]).reshape(-1, 3); ii = np.arange((ny - 1) * (nx - 1)); b = ii // (nx - 1) * nx + ii % (nx - 1); F = np.stack([b, b + 1, b + 1 + nx, b + nx], 1); me.vertices.add(len(V3)); me.vertices.foreach_set('co', V3.ravel()); me.loops.add(F.size); me.loops.foreach_set('vertex_index', F.ravel()); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start', np.arange(0, F.size, 4)); me.polygons.foreach_set('use_smooth', np.ones(len(F), bool)); me.update(); me.validate()
for ad, kat in (('m1', (ORM, TOP, TAR * 1.)), ('m2', (np.clip(ss(.55, .95, EG), 0, 1), 1 - ss(5, 9, SD), gur(XX, YY, 38)))):
    c = me.color_attributes.new(ad, 'FLOAT_COLOR', 'POINT'); q = np.ones((len(V3), 4)); q[:, :3] = np.dstack(kat).reshape(-1, 3); c.data.foreach_set('color', q.ravel())
mt = bpy.data.materials.new('zemin'); mt.use_nodes = True; N = mt.node_tree.nodes; L = mt.node_tree.links; B_ = N['Principled BSDF']; geo = N.new('ShaderNodeNewGeometry'); B_.inputs['Specular IOR Level'].default_value = .15


def dok(ad, o):
    m = N.new('ShaderNodeMapping'); m.inputs['Scale'].default_value = (1 / o,) * 3; L.new(geo.outputs['Position'], m.inputs[0]); t = N.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(K + 'ground/' + ad + '.png'); L.new(m.outputs[0], t.inputs[0]); return t.outputs[0]


def kar(f, a, b, tip='MIX'):
    m = N.new('ShaderNodeMix'); m.data_type = 'RGBA'; m.blend_type = tip
    for s, v in ((0, f), (6, a), (7, b)):
        if isinstance(v, (int, float, tuple)):
            m.inputs[s].default_value = v
        else:
            L.new(v, m.inputs[s])
    return m.outputs[2]


def ayr(ad):
    v = N.new('ShaderNodeVertexColor'); v.layer_name = ad; s = N.new('ShaderNodeSeparateColor'); L.new(v.outputs[0], s.inputs[0]); return s.outputs


m1, m2 = ayr('m1'), ayr('m2'); ot = kar(m2[2], kar(1., dok('fire_grass', 7), (.78, .92, .62, 1), 'MULTIPLY'), kar(1., dok('grass_tall_base', 9), (1.05, 1.0, .62, 1), 'MULTIPLY')); c = kar(m1[0], ot, dok('fire_forest_floor', 6)); c = kar(m2[0], c, dok('fire_moss', 6)); c = kar(m2[1], c, dok('fire_gravel', 5)); c = kar(m1[1], c, dok('fire_path', 6)); c = kar(m1[2], c, kar(.65, dok('fire_mud', 5), (.16, .24, .22, 1))); L.new(c, B_.inputs['Base Color']); rr = N.new('ShaderNodeMapRange'); L.new(m1[2], rr.inputs[0]); rr.inputs[3].default_value = .95; rr.inputs[4].default_value = .08; L.new(rr.outputs[0], B_.inputs['Roughness']); me.materials.append(mt); sc.collection.objects.link(bpy.data.objects.new('zemin', me))
# ---- dere yuzeyi
v, f = [], []
for i, y in enumerate(np.arange(-958, 4, 2.)):
    x = float(dere(y)); v += [(x - 12, y, float(taban(y)) - .95), (x + 12, y, float(taban(y)) - .95)]
    if i:
        f.append((2 * i - 2, 2 * i - 1, 2 * i + 1, 2 * i))
me = bpy.data.meshes.new('su'); me.from_pydata(v, [], f); mt = bpy.data.materials.new('su'); mt.use_nodes = True; b = mt.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (.035, .20, .25, 1); b.inputs['Roughness'].default_value = .12; n = mt.node_tree.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 1.3; n.inputs['Detail'].default_value = 3; bu = mt.node_tree.nodes.new('ShaderNodeBump'); bu.inputs['Strength'].default_value = .18; g_ = mt.node_tree.nodes.new('ShaderNodeNewGeometry'); mt.node_tree.links.new(g_.outputs['Position'], n.inputs['Vector']); mt.node_tree.links.new(n.outputs[0], bu.inputs['Height']); mt.node_tree.links.new(bu.outputs[0], b.inputs['Normal']); me.materials.append(mt); sc.collection.objects.link(bpy.data.objects.new('su', me))
# ---- modeller: glb -> tek ag
MM = {}; YER = []


def model(ad):
    if ad in MM:
        return MM[ad]
    p = next(K + d + '/' + ad + '.glb' for d in ('nature', 'flora', 'common', 'common2', 'konoha', 'rural') if os.path.exists(K + d + '/' + ad + '.glb')); once = set(bpy.data.objects); mo = set(bpy.data.materials); bpy.ops.import_scene.gltf(filepath=p); bpy.context.view_layer.update(); yeni = [o for o in bpy.data.objects if o not in once]; sec = []
    for o in yeni:
        n = o.name.lower().split('.')[0]
        if o.type == 'MESH' and not n.endswith('only') and not n.startswith('icosphere'):
            if not o.data.color_attributes:
                a = o.data.color_attributes.new('Col', 'BYTE_COLOR', 'CORNER'); a.data.foreach_set('color', [1.] * (4 * len(a.data)))
            o.data.color_attributes[0].name = 'Col'; sec.append(o)
    for m in set(bpy.data.materials) - mo:
        if m.use_nodes:
            for n in list(m.node_tree.nodes):
                if n.type == 'BSDF_PRINCIPLED':
                    i = n.inputs['Base Color']; nt = m.node_tree; mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 1; vc = nt.nodes.new('ShaderNodeVertexColor'); vc.layer_name = 'Col'
                    if i.is_linked:
                        nt.links.new(i.links[0].from_socket, mx.inputs[6])
                    else:
                        mx.inputs[6].default_value = i.default_value
                    nt.links.new(vc.outputs[0], mx.inputs[7]); nt.links.new(mx.outputs[2], i)
    d = bpy.data.meshes.new(ad); bpy.ops.object.select_all(action='DESELECT')
    for o in sec:
        o.data = o.data.copy() if o.data.users > 1 else o.data; mw = o.matrix_world.copy(); o.parent = None; o.matrix_world = Matrix.Identity(4); o.data.transform(mw); o.select_set(True)
    bpy.context.view_layer.objects.active = sec[0]; bpy.ops.object.join(); o = bpy.context.view_layer.objects.active; MM[ad] = o.data; o.data.name = 'M_' + ad
    for q in [q for q in bpy.data.objects if q not in once]:
        bpy.data.objects.remove(q)
    return MM[ad]


def koy(ad, x, y, yaw=0., s=1., dz=0., zz=None, egik=False):
    o = bpy.data.objects.new(ad, model(ad)); h_ = z(x, y) if zz is None else zz; o.location = (x, y, h_ + dz); o.rotation_euler[2] = yaw; o.scale = (s,) * 3; sc.collection.objects.link(o); YER.append([ad, round(x, 2), round(y, 2), round(h_ + dz, 2), round(yaw, 3), round(s, 3)]); return o


DOGU, BATI = math.pi / 2, -math.pi / 2   # on yuz +x / -x
for ad, x in [('sur_kapi', 0)] + [('sur_duz', s * (22.4 + W * (i + .5))) for i in range(9) for s in (-1, 1)] + [('sur_kule', s * (22.4 + W * 4)) for s in (-1, 1)]:
    o = B[ad](False); sc.collection.objects.link(o); o.location = (x, 10, float(taban(0)))
ry = lambda y, d: (float(yol(y)) + d, y)
# kapi onu: iki sira cam, bekleyen kervan, tezgahlar, nobetci kulubesi
for i in range(6):
    for s in (-1, 1):
        koy('flora_pine_jp_a' if i % 2 else 'flora_pine_jp_b', *ry(-26 - i * 15, s * 18.5), R.uniform(0, 6), 1.55)
        if i % 2 == 0:
            koy('stone_toro', *ry(-33 - i * 15, s * 14.2), 0, 1.1)
koy('konoha_gate_guard_booth', *ry(-15, 16), BATI); koy('konoha_caravan_stop', *ry(-52, 31), BATI); koy('vending_cart', *ry(-44, -15), DOGU); koy('konoha_market_stall_a', *ry(-58, -15.5), DOGU); koy('konoha_market_stall_b', *ry(-64, -15.5), DOGU); koy('konoha_life_signpost', *ry(-112, 8), .4); koy('konoha_notice' if 0 else 'konoha_life_notice_board', *ry(-24, -15), DOGU)
# koy: evler terasin ustunde, onlerinde avlu, arkalarinda koru
for i, (u, v_, r) in enumerate(EV):
    x, y = ry(v_, u); koy(('konoha_farmhouse', 'konoha_home_b', 'konoha_farmhouse', 'konoha_farmhouse', 'konoha_home_a')[i], x - 1, y, DOGU + r); koy(('konoha_life_firewood', 'konoha_life_drying_rack', 'konoha_life_crates_sacks', 'konoha_life_laundry_pole', 'konoha_life_rain_barrel')[i], x + 6, y + 8, DOGU); koy('konoha_life_veg_box', x + 8, y - 6, .3)
koy('well_stone', *ry(-252, -146)); koy('konoha_small_shrine', *ry(-139, -9), DOGU, 1.2); koy('stone_toro', *ry(-135, -8.5)); koy('stone_toro', *ry(-143, -8.5)); koy('flora_sakura_a', *ry(-150, -13), 1, 1.35); koy('konoha_tree_neighbourhood', *ry(-212, -139), 0, 1)
yd = -186.; koy('water_wheel', float(dere(yd)) - 6.2, yd, 0, 1.15, zz=float(taban(yd)) - 1.2)
# tarla: pirinc siralari
for y in np.arange(-460, -118, 6.1):
    for x in np.arange(-190, 60, 6.3):
        q = [ij(x + a, y + b) for a in (-2.2, 0, 2.2) for b in (-2.2, 0, 2.2)]; n = sum(bool(TAR[i]) for i in q)
        if n >= 7:
            koy('rice_paddy_plants', x, y, 0, .86, .02)
# kopru, cayevi, sogutler
yb = YB; cr = min(np.arange(-610, -440, .5), key=lambda y: abs(float(dere(y) - yol(y)))); a = math.atan2(-(float(yol(cr - 5)) - float(yol(cr + 5))), -10.); koy('konoha_bridge_stone_arch', float(yol(cr)), cr, math.pi / 2 + math.atan2(float(yol(cr + 6) - yol(cr - 6)), -12.) * 1, 1.05, zz=float(taban(cr)) + .0)
koy('konoha_teahouse', *CAY, BATI); koy('bench_red', *ry(CAY[1] + 9, 8.5), BATI); koy('bench_red', *ry(CAY[1] - 10, 8.5), BATI); koy('konoha_life_stone_lantern', *ry(CAY[1] + 14, 7)); koy('konoha_caravan_stop', *ry(CAY[1] - 6, -15), DOGU)
for y, s in ((cr + 26, 1), (cr + 12, -1), (cr - 18, 1), (cr - 34, -1), (cr + 60, 1), (-330, 1), (-255, 1)):
    koy(R.choice(('willow_a', 'willow_b')), float(dere(y)) + s * 11, y, R.uniform(0, 6), R.uniform(.7, .9), -.3)
# dere boyu sakura + saz
for y in np.arange(-430, -150, 17):
    koy(R.choice(('flora_sakura_a', 'flora_sakura_b')), float(dere(y)) + 15 + R.uniform(-2, 3), y + R.uniform(-4, 4), R.uniform(0, 6), R.uniform(1.1, 1.5), -.2)
for y in np.arange(-900, -60, 7):
    s = R.choice((-1, 1))
    if abs(y - cr) > 14 and R.random() < .7:
        koy('reed_bed_strip', float(dere(y)) + s * 7.4, y, math.pi / 2 + R.uniform(-.3, .3), R.uniform(.45, .7), -.15)
# dogu cayiri: calilarla bolunmus iki ekin parcasi (sebze + saman), patika kiyisinda tek buyuk agac
bas_ = dict(a=(-212, 62), b=(-300, 70), c=(-372, 58))
for yy, uz in ((-196, 60), (-246, 64), (-336, 60), (-392, 46)):   # dereden ormana inen cali sinirlari
    for i in range(int(uz / 2.1)):
        x = float(dere(yy)) + 24 + i * 2.1; koy(R.choice(('flora_shrub_a', 'flora_shrub_b', 'flora_shrub_c', 'bush_a')), x, yy + 3 * math.sin(i * .3) + R.uniform(-.6, .6), R.uniform(0, 6), R.uniform(.9, 1.5), -.1)
for i in range(7):
    for j in range(11):
        x = float(dere(-220)) + 32 + j * 4.2; koy('konoha_life_veg_box' if 0 else 'gc_falls_fern_large', x, -240 + i * 5.4, 0, .75)
for yy, u in ((-200, 88), (-342, 84), (-120, 92), (-408, 30), (-100, 34), (-75, 60), (-470, 78)):
    for k in range(R.randint(2, 4)):
        koy(R.choice(('flora_broadleaf_a', 'flora_broadleaf_c', 'flora_mese_A', 'flora_maple_a')), float(yol(yy)) + u + R.uniform(-9, 9) + (0 if abs(float(yol(yy)) + u - float(dere(yy))) > 20 else 22), yy + R.uniform(-9, 9), R.uniform(0, 6), R.uniform(.8, 1.15), -.3)
# tapinak: torii yolu -> merdiven -> duzluk
koy('konoha_hill_stair_long', TX + 18, TY, BATI, 1, .1, zz=float(taban(TY))); koy('rural_shrine', TX + 74, TY, BATI, 1, .1)
for s in (-1, 1):
    koy('stone_toro', TX + 11, TY + s * 4.6, 0, 1.25)
    koy('tree_konoha_giant_a' if s < 0 else 'tree_konoha_giant_c', TX + 92, TY + s * 21, 1, .8, -.4)
# ---- orman: kiyida cali + akcaagac, icerde yuksek, sirtta cam; aralik turun kendisinden
IZ = {}


def bos(x, y, r):
    i, j = int(x // 10), int(y // 10)
    for a in range(i - 2, i + 3):
        for b in range(j - 2, j + 3):
            for p in IZ.get((a, b), ()):
                if (p[0] - x) ** 2 + (p[1] - y) ** 2 < ((p[2] + r) * .5) ** 2:
                    return False
    return True


for q in YER:
    if not q[0].startswith(('rice', 'reed')):
        IZ.setdefault((int(q[1] // 10), int(q[2] // 10)), []).append((q[1], q[2], 12 if q[0].startswith(('konoha_farm', 'konoha_home', 'konoha_tea', 'rural')) else 6))
ic = ('tree_konoha_young_a', 'tree_konoha_young_b', 'flora_mese_A', 'flora_mese_B', 'flora_kestane_A', 'flora_broadleaf_b', 'flora_broadleaf_b'); say = 0
for _ in range(60000):
    x, y = R.uniform(X0 + 6, X1 - 6), R.uniform(Y0 + 6, -38); i = ij(x, y); o = float(ORM[i]); h_ = float(YUK[i])
    if o < .12 or EG[i] > 1.05 or TOP[i] > .1 or SD[i] < 9:
        continue
    bam = D[i] > 70 and D[i] < 150 and -395 < y < -250 or (D[i] < -178 and D[i] > -215 and -345 < y < -175)
    if bam:
        ad, r, s = R.choice(('flora_bambu_A', 'flora_bambu_B', 'flora_bambu_C')), 3.6, R.uniform(1.1, 1.5)
    elif o < .62:
        ad, r, s = R.choice((('flora_maple_a', 5.5, 1.3), ('flora_shrub_c', 2.8, 1.7), ('flora_shrub_a', 2.4, 1.6), ('flora_broadleaf_c', 8, .8), ('flora_shrub_b', 2.4, 1.5), ('flora_maple_b', 6, 1.3)))
    elif h_ > 46 + 20 * gur(x, y, 50):
        ad, r, s = R.choice(('flora_ladin_A', 'flora_ladin_B', 'pine_coast_wind_a')), 8.5, R.uniform(.8, 1.15)
    else:
        ad, r, s = R.choice(ic), 9.5, R.uniform(.85, 1.35)
    if bos(x, y, r):
        IZ.setdefault((int(x // 10), int(y // 10)), []).append((x, y, r)); koy(ad, x, y, R.uniform(0, 6.28), s, -.35); say += 1
print('AGAC', say)
json.dump(YER, open(O + '/yer.json', 'w'), default=float); BITIS = len(YER)
KAM = dict(genel=((38, -8, 47), (-52, -330, 2), 30), yol=((*ry(-104, 2.5), 2.6), (*ry(-190, -32), 4), 30), koy=((*ry(-186, -128), 22.5), (*ry(-330, -30), 2), 28), tarla=((*ry(-400, 6), 0), (*ry(-240, -110), 13), 32), kopru=((*ry(cr + 42, -9), 0), (*ry(cr - 20, 5), -7), 30), tapinak=((*ry(TY + 36, -5), 0), (TX + 45, TY, 4), 28), geri=((*ry(-470, 30), 62), (-30, -120, 4), 30))
# ---- yer ortusu: kameralarin cevresi (oyunda oyuncunun cevresi)
OT = dict(cayir=('gc_grass_short_a', 'gc_grass_short_b', 'gc_grass_short_c'), uzun=('gc_grass_seedhead', 'gc_grass_tall_b', 'gc_grass_short_b'), cicek=('gc_flowers_wild_a', 'gc_flowers_wild_b', 'gc_flowers_wild_c', 'gc_clover_patch'), orman=('gc_fern_a', 'gc_fern_b', 'gc_leaf_litter_a', 'gc_moss_mound_a', 'gc_twigs_a', 'gc_fern_b'))
for ad, (p, t, _) in KAM.items():
    if SEC and ad not in SEC or ad in ('genel', 'geri'):
        continue
    yon = math.atan2(t[1] - p[1], t[0] - p[0])
    for _ in range(26000):
        r = 85 * R.random() ** .62; a = yon + R.uniform(-.75, .75); x, y = p[0] + math.cos(a) * r, p[1] + math.sin(a) * r; i = ij(x, y)
        if TAR[i] or TOP[i] > .35 or SD[i] < 5.5 or not (X0 < x < X1 and Y0 < y < 0):
            continue
        n = float(gur(x, y, 9)); tur = 'orman' if ORM[i] > .45 else 'cicek' if n > .70 else 'uzun' if float(gur(x, y, 27)) > .62 and not TERB[i] and TOP[i] < .02 else 'cayir'
        if tur == 'cayir' and R.random() < .25:
            continue
        koy(OT[tur][int(n * 97 + R.random() * 2) % len(OT[tur])], x, y, R.uniform(0, 6.28), R.uniform(.8, 1.3), -.03)
for _ in range(26000 if not SEC or 'genel' in SEC or 'geri' in SEC else 0):   # uzaktan gorunen cayir dokusu: obek obek
    y = R.uniform(-560, -25); x = float(yol(y)) + R.uniform(-60, 150); i = ij(x, y)
    if TAR[i] or TOP[i] > .2 or SD[i] < 6 or ORM[i] > .3 or TERB[i]:
        continue
    n = float(gur(x, y, 16)); m = float(gur(x, y, 41))
    if n > .55:
        koy(R.choice(OT['cicek'] if m > .6 else OT['uzun']), x, y, R.uniform(0, 6.28), R.uniform(1.2, 1.9), -.03)
# ---- isik, gok, sis
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; nt = w.node_tree; bg = nt.nodes['Background']; gr = nt.nodes.new('ShaderNodeValToRGB'); tc = nt.nodes.new('ShaderNodeTexCoord'); sx = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Generated'], sx.inputs[0]); nt.links.new(sx.outputs[2], gr.inputs[0]); gr.color_ramp.elements[0].color = (.60, .80, .93, 1); gr.color_ramp.elements[1].position = .5; gr.color_ramp.elements[1].color = (.13, .36, .78, 1); nt.links.new(gr.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = .85
s = bpy.data.lights.new('s', 'SUN'); s.energy = 4.2; s.color = (1, .91, .74); s.angle = .012; o = bpy.data.objects.new('s', s); o.rotation_euler = (math.radians(50), 0, math.radians(52)); sc.collection.objects.link(o)
sc.render.engine = 'BLENDER_EEVEE_NEXT'; sc.eevee.taa_render_samples = 20; sc.view_settings.view_transform = 'Standard'; sc.render.resolution_x = 1920; sc.render.resolution_y = 1035; sc.render.image_settings.file_format = 'JPEG'
w.mist_settings.start = 90; w.mist_settings.depth = 1100; sc.view_layers[0].use_pass_mist = True; sc.use_nodes = True; n = sc.node_tree; rl = next(q for q in n.nodes if q.type == 'R_LAYERS'); cm = next(q for q in n.nodes if q.type == 'COMPOSITE'); mu = n.nodes.new('CompositorNodeMath'); mu.operation = 'MULTIPLY'; mu.inputs[1].default_value = .62; mx = n.nodes.new('CompositorNodeMixRGB'); mx.inputs[2].default_value = (.58, .77, .90, 1); n.links.new(rl.outputs['Mist'], mu.inputs[0]); n.links.new(mu.outputs[0], mx.inputs[0]); n.links.new(rl.outputs['Image'], mx.inputs[1]); n.links.new(mx.outputs[0], cm.inputs[0])
c = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(c); sc.camera = c; c.data.clip_end = 3000; c.data.clip_start = .2
for ad, (p, t, le) in KAM.items():
    if SEC and ad not in SEC:
        continue
    p = V(p); t = V(t)
    if ad in ('tarla', 'kopru', 'tapinak', 'koy'):
        p.z = z(p.x, p.y) + (5.5 if ad == 'koy' else 2.6)
    c.location = p; c.data.lens = le; c.rotation_euler = (t - p).to_track_quat('-Z', 'Y').to_euler(); sc.render.filepath = O + '/v_' + ad + '.jpg'; bpy.ops.render.render(write_still=True); print('KARE', ad)
print('VADI_OK', len(YER))
