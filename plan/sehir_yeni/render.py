"""Sehir plani goruntusu (oyunun okuyacagi AYNI veri). blender -b -t 2 --python plan/sehir_yeni/render.py -- yu kapi cadde ...   (bos: hepsi) -> _tmp/sehir_yeni/BLENDER_<ad>_<kamera>.png"""
import bpy, sys, glob, math, os, json, struct, numpy as np
from mathutils import Vector
A = sys.argv[sys.argv.index('--') + 1:]; AD = A[0]; K = 'D:/Naruto 3D Game/'; C = K + '_tmp/sehir_yeni/'; WB = K + 'godot/assets/world_bl/'
J = json.load(open(C + f'cikti/{AD}.json', encoding='utf8')); CAM = json.load(open(K + f'plan/sehir_yeni/{AD}_kamera.json')); CAM = {k: v for k, v in CAM.items() if not A[1:] or k in A[1:]}
H = np.fromfile(C + f'cikti/{AD}_arazi.bin', '<f4').reshape(900, 900).astype(float); T0 = float(J['taban']); bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
def yk(x, z):
    a, b = np.clip((np.array([z, x]) + 900) / 2 - .5, 0, 898.99); i, j = int(a), int(b); u, v = a - i, b - j; return float((H[i, j] * (1 - v) + H[i, j + 1] * v) * (1 - u) + (H[i + 1, j] * (1 - v) + H[i + 1, j + 1] * v) * u)
# ---- zemin: cayir / toprak yol / camur kiyi / kaya (egim) maskeleri kose renginde
g = (np.arange(900) + .5) * 2 - 900; X, Z = np.meshgrid(g, g); YOL = np.full((900, 900), -9.)
for P, hw, t in J['yol'] + [[[[m[1] + m[3] * .55 * math.sin(i * math.pi / 8), m[2] + m[4] * .55 * math.cos(i * math.pi / 8)] for i in range(17)], min(m[3], m[4]) * .62, 'm'] for m in J['meydan']]:
    for a, b in zip(P, P[1:]):
        p = hw + 8; i0, i1, j0, j1 = [int(np.clip((w + 900) / 2, 0, 900)) for w in (min(a[1], b[1]) - p, max(a[1], b[1]) + p, min(a[0], b[0]) - p, max(a[0], b[0]) + p)]
        if i1 <= i0 or j1 <= j0: continue
        k = (slice(i0, i1), slice(j0, j1)); ab = np.array(b) - a; t_ = np.clip(((X[k] - a[0]) * ab[0] + (Z[k] - a[1]) * ab[1]) / max(ab @ ab, 1e-6), 0, 1); YOL[k] = np.maximum(YOL[k], hw - np.hypot(X[k] - a[0] - ab[0] * t_, Z[k] - a[1] - ab[1] * t_))
gz, gx = np.gradient(H, 2.); eg = np.hypot(gx, gz); im = bpy.data.images.load(C + f'cikti/{AD}_kiyi.png'); ky = np.array(im.pixels[:]).reshape(900, 900, -1)[::-1, :, 0]; sst = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
M = np.dstack([sst(-1.2, .8, YOL), sst(.12, .6, ky), sst(.75, 1.15, eg), np.ones_like(H)]).reshape(-1, 4).astype('f4')
V = np.dstack([X, -Z, H]).reshape(-1, 3).astype('f4'); i = np.arange(899 * 899); b = i // 899 * 900 + i % 899; F = np.stack([b, b + 900, b + 901, b + 1], 1).astype('i4'); me = bpy.data.meshes.new('zemin'); me.vertices.add(len(V)); me.vertices.foreach_set('co', V.ravel()); me.loops.add(F.size); me.loops.foreach_set('vertex_index', F.ravel()); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start', np.arange(0, F.size, 4, dtype='i4')); me.update(calc_edges=True); me.polygons.foreach_set('use_smooth', np.ones(len(F), bool)); ca = me.color_attributes.new('m', 'FLOAT_COLOR', 'POINT'); ca.data.foreach_set('color', M.ravel())
mt = bpy.data.materials.new('zemin'); mt.use_nodes = True; nt = mt.node_tree; L = nt.links; bs = nt.nodes['Principled BSDF']; bs.inputs['Roughness'].default_value = 1; bs.inputs['Specular IOR Level'].default_value = .03; geo = nt.nodes.new('ShaderNodeNewGeometry')
def dok(ad, o, dik=False):
    f = WB + 'ground/' + ad + '.png'; m = nt.nodes.new('ShaderNodeMapping'); m.inputs['Scale'].default_value = (1 / o,) * 3; m.inputs['Rotation'].default_value = (math.pi / 2 if dik else 0, 0, 0); L.new(geo.outputs['Position'], m.inputs[0]); t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(f); L.new(m.outputs[0], t.inputs[0]); return t.outputs[0]
def kar(f, a, b): m = nt.nodes.new('ShaderNodeMix'); m.data_type = 'RGBA'; L.new(f, m.inputs[0]); L.new(a, m.inputs[6]); L.new(b, m.inputs[7]); return m.outputs[2]
ZM = J['notlar'].get('zemin') or ['fire_grass', 'fire_path', 'fire_mud', 'earth_granite']; v = nt.nodes.new('ShaderNodeVertexColor'); v.layer_name = 'm'; s = nt.nodes.new('ShaderNodeSeparateColor'); L.new(v.outputs[0], s.inputs[0]); c = kar(s.outputs[2], dok(ZM[0], 7), dok(ZM[3], 9, True)); c = kar(s.outputs[1], c, dok(ZM[2], 4)); c = kar(s.outputs[0], c, dok(ZM[1], 6)); L.new(c, bs.inputs['Base Color']); me.materials.append(mt); sc.collection.objects.link(bpy.data.objects.new('zemin', me))
# ---- cevre: dunyanin GERCEK yukseklik haritasi (yama disinda 6 km; bitki parselleri cizilmez)
sys.path.insert(0, K + 'plan/sehir_yeni'); w_ = json.load(open(K + 'godot/data/world/world.json', encoding='utf8')); q_ = w_['world']; vv = next(k for k in w_['villages'] if k['id'] == AD); DH = np.memmap(K + 'godot/data/world/height.bin', '<f4', 'r', shape=(q_['h'], q_['w'])); ac = np.r_[np.arange(-6000, -900, 60.), np.linspace(-899, 899, 31), np.arange(900, 6001, 60.)]; cx, cz = np.meshgrid(ac, ac)
dh = DH[np.clip(((cz - vv['y'] + q_['y1']) / q_['res']).astype(int), 0, q_['h'] - 1), np.clip(((cx + vv['x'] - q_['x0']) / q_['res']).astype(int), 0, q_['w'] - 1)].astype(float); m_ = len(ac); FF = [(i * m_ + j, i * m_ + m_ + j, i * m_ + m_ + j + 1, i * m_ + j + 1) for i in range(m_ - 1) for j in range(m_ - 1) if not (abs(ac[i] + ac[i + 1]) < 1799 and abs(ac[j] + ac[j + 1]) < 1799)]; me = bpy.data.meshes.new('cevre'); me.from_pydata(np.dstack([cx, -cz, dh]).reshape(-1, 3).tolist(), [], FF); gz_, gx_ = np.gradient(dh, ac, ac); e_ = np.hypot(gx_, gz_); ca = me.color_attributes.new('m', 'FLOAT_COLOR', 'POINT'); ca.data.foreach_set('color', np.dstack([e_ * 0, e_ * 0, sst(.7, 1.2, e_), e_ * 0 + 1]).ravel().astype('f4')); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); me.materials.append(mt); sc.collection.objects.link(bpy.data.objects.new('cevre', me))
# ---- su
def sumat(ad, r): w = bpy.data.materials.new(ad); w.use_nodes = True; q = w.node_tree.nodes['Principled BSDF']; q.inputs['Base Color'].default_value = r; q.inputs['Roughness'].default_value = .12; return w
SU, KOP = sumat('su', (.05, .25, .33, 1)), sumat('kopuk', (.80, .90, .92, 1)); KOP.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = .8
for D in J['dere'] + J.get('selale', []):
    V, F, mi = [], [], []
    for i, p in enumerate(D):
        a, c_ = D[max(0, i - 1)], D[min(len(D) - 1, i + 1)]; t = Vector((c_[0] - a[0], c_[1] - a[1])); t.normalize() if t.length else None; V += [(p[0] - t.y * p[3], -(p[1] + t.x * p[3]), p[2] + T0), (p[0] + t.y * p[3], -(p[1] - t.x * p[3]), p[2] + T0)]
        if i: F.append((2 * i - 2, 2 * i - 1, 2 * i + 1, 2 * i)); q = D[i - 1]; mi.append(1 if (q[2] - p[2]) / max(math.hypot(q[0] - p[0], q[1] - p[1]), .1) > .3 else 0)
    me = bpy.data.meshes.new('d'); me.from_pydata(V, [], F); me.materials.append(SU); me.materials.append(KOP); me.polygons.foreach_set('material_index', mi); sc.collection.objects.link(bpy.data.objects.new('d', me))
for q in J['gol']: x, z, h, a, b_ = q; me = bpy.data.meshes.new('g'); me.from_pydata([(x - a, -z - b_, h + T0 - .03), (x + a, -z - b_, h + T0 - .03), (x + a, -z + b_, h + T0 - .03), (x - a, -z + b_, h + T0 - .03)], [], [(0, 1, 2, 3)]); me.materials.append(SU); sc.collection.objects.link(bpy.data.objects.new('g', me))
# ---- modeller (tek yukleme, bagli kopya)
IDX = {}
for p in glob.glob(WB + '**/*.glb', recursive=True) + glob.glob(C + 'model/*.glb'):
    d = os.path.basename(os.path.dirname(p)); (d not in ('lod', 'uzak')) and IDX.setdefault(os.path.basename(p)[:-4], p)
def tekmat(kit):   # <kit>2: doku dizisi (UV2.x katman) + kose rengi
    ad = kit + '_tek_bl'
    if ad in bpy.data.materials: return bpy.data.materials[ad]
    m = bpy.data.materials.new(ad); m.use_nodes = True; n = m.node_tree; l = n.links; q = n.nodes['Principled BSDF']; q.inputs['Roughness'].default_value = .95; q.inputs['Specular IOR Level'].default_value = .05; u1 = n.nodes.new('ShaderNodeUVMap'); u1.uv_map = 'UVMap'; u2 = n.nodes.new('ShaderNodeUVMap'); u2.uv_map = 'UV2'; se = n.nodes.new('ShaderNodeSeparateXYZ'); l.new(u2.outputs[0], se.inputs[0]); son = None
    for i, a in enumerate(('siva', 'kaya', 'beton', 'parca')):
        t = n.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(K + f'plan/blender/{kit}/tex/{a}.png', check_existing=True); l.new(u1.outputs[0], t.inputs[0])
        if son is None: son = t.outputs[0]; continue
        g_ = n.nodes.new('ShaderNodeMath'); g_.operation = 'GREATER_THAN'; g_.inputs[1].default_value = i / 4; l.new(se.outputs[0], g_.inputs[0]); x = n.nodes.new('ShaderNodeMix'); x.data_type = 'RGBA'; l.new(g_.outputs[0], x.inputs[0]); l.new(son, x.inputs[6]); l.new(t.outputs[0], x.inputs[7]); son = x.outputs[2]
    vc = n.nodes.new('ShaderNodeVertexColor'); x = n.nodes.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; x.inputs[0].default_value = 1; l.new(son, x.inputs[6]); l.new(vc.outputs[0], x.inputs[7]); l.new(x.outputs[2], q.inputs['Base Color']); return m
MM = {}
def model(ad):
    if ad in MM: return MM[ad]
    MM[ad] = None
    if ad not in IDX: print('MODEL YOK', ad); return None
    e = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=IDX[ad]); y = [q for q in bpy.data.objects if q not in e]; co = bpy.data.collections.new(ad); bpy.context.view_layer.update(); kit = os.path.basename(os.path.dirname(IDX[ad])); lod1 = any('_lod1' in q.name for q in y)
    for q in y:
        for u in list(q.users_collection): u.objects.unlink(q)
        a = q.name.lower(); gizli = 'only' in a or a.startswith(('icosphere', 'uzak', 'kaba')) or '_lod1' in a or '_lod2' in a or '_col_' in a
        if gizli and q.type == 'MESH': continue
        co.objects.link(q)
        if q.type == 'MESH' and kit.endswith('2') and os.path.exists(K + f'plan/blender/{kit}/tex/beton.png') and q.data.materials and 'tek' in q.data.materials[0].name.lower():
            uv = [w.name for w in q.data.uv_layers]
            if len(uv) > 1: q.data.uv_layers[0].name = 'UVMap'; q.data.uv_layers[1].name = 'UV2'
            q.data.materials[0] = tekmat(kit)
    MM[ad] = co; return co
YAK = [c_['k'] for c_ in CAM.values()]; say = 0
def koy(ad, x, y, z, yaw, s=(1, 1, 1)):
    global say
    if ad.startswith('gc_') and not any((x - k[0]) ** 2 + (z - k[1]) ** 2 < 120 ** 2 for k in YAK): return
    co = model(ad)
    if co is None: return
    o = bpy.data.objects.new('i', None); o.instance_type = 'COLLECTION'; o.instance_collection = co; o.location = (x, -z, y); o.rotation_euler[2] = yaw; o.scale = (s[0], s[2], s[1]); sc.collection.objects.link(o); say += 1
for q in J['yapi'] + [w for w in J['oda'].values()] + [J['kage']] + J['esya']: koy(q[0], q[1], yk(q[1], q[2]), q[2], q[3])
for e in J['kaya']: sy = e[5] if len(e) > 5 else e[4]; koy(e[0], e[1], yk(e[1], e[2]) - (.1 if 'onsen' in e[0] else 1.5), e[2], e[3], (e[4], sy, e[4]))
for e in J['ek']: koy(e[0], e[1], e[2] + T0, e[3], e[4], e[5:8])
for e in J['agac']: koy(e[0], e[1], yk(e[1], e[2]) - .1, e[2], e[3], (e[4],) * 3)
for q in J['gecit']:
    a, b_ = Vector((q[0], -q[1], q[2] + T0)), Vector((q[3], -q[4], q[5] + T0)); co = model(q[6]); u = b_ - a
    if co: o = bpy.data.objects.new('kp', None); o.instance_type = 'COLLECTION'; o.instance_collection = co; o.location = (a + b_) / 2; o.rotation_euler = (0, -math.atan2(u.z, math.hypot(u.x, u.y)), math.atan2(u.y, u.x)); o.scale = (u.length / 30, (q[7] * 2 + 1) / 4.6, 1); sc.collection.objects.link(o)
tz = {'yu': 'yu_arena'}.get(AD); S0 = J['yer'].get('stadium'); tz and S0 and koy(tz, S0[0], yk(*S0), S0[1], math.atan2(S0[0], S0[1]) + math.pi)
print('NESNE', say, 'MODEL', sum(v is not None for v in MM.values()))
# ---- isik, gok, kamera
W = bpy.data.worlds.new('w'); sc.world = W; W.use_nodes = True; bg = W.node_tree.nodes['Background']; bg.inputs[0].default_value = (.50, .70, .95, 1); bg.inputs[1].default_value = .85
l = bpy.data.lights.new('s', 'SUN'); l.energy = 3.4; l.angle = .01; l.color = (1, .93, .8); o = bpy.data.objects.new('s', l); o.rotation_euler = (.85, 0, .75); sc.collection.objects.link(o)
cd = bpy.data.cameras.new('c'); cd.clip_end = 9000; cd.clip_start = .3; co = bpy.data.objects.new('c', cd); sc.collection.objects.link(co); sc.camera = co; sc.render.engine = 'BLENDER_EEVEE_NEXT'; sc.eevee.taa_render_samples = 16; sc.render.resolution_x = 1600; sc.render.resolution_y = 900; sc.view_settings.view_transform = 'Standard'
vl = bpy.context.view_layer; vl.use_pass_mist = True; W.mist_settings.start = 500; W.mist_settings.depth = 6500; sc.use_nodes = True; t = sc.node_tree; rl = t.nodes['Render Layers']; cm = t.nodes['Composite']; mx = t.nodes.new('CompositorNodeMixRGB'); mp = t.nodes.new('CompositorNodeMath'); mp.operation = 'MULTIPLY'; mp.inputs[1].default_value = .75; t.links.new(rl.outputs['Mist'], mp.inputs[0]); t.links.new(mp.outputs[0], mx.inputs[0]); t.links.new(rl.outputs['Image'], mx.inputs[1]); mx.inputs[2].default_value = (.62, .76, .92, 1); t.links.new(mx.outputs[0], cm.inputs[0])
sc.render.use_stamp = True; sc.render.stamp_foreground = (1, 1, 1, 1); sc.render.stamp_background = (0, 0, 0, .6); sc.render.stamp_font_size = 26; sc.render.use_stamp_note = True
for a in ('date', 'time', 'render_time', 'frame', 'camera', 'scene', 'filename', 'memory', 'hostname', 'lens', 'marker', 'sequencer_strip', 'frame_range'): hasattr(sc.render, 'use_stamp_' + a) and setattr(sc.render, 'use_stamp_' + a, False)
for ad, c_ in CAM.items():
    k, h = c_['k'], c_['h']; cd.angle = math.radians(c_.get('aci', 66)); co.location = (k[0], -k[1], yk(k[0], k[1]) + k[2]); hd = Vector((h[0], -h[1], yk(h[0], h[1]) + h[2])); co.rotation_euler = (hd - co.location).to_track_quat('-Z', 'Y').to_euler(); sc.render.stamp_note_text = 'BLENDER - ' + J['notlar'].get('ad', AD) + ' - ' + ad; sc.render.filepath = C + f'BLENDER_{AD}_{ad}.png'; bpy.ops.render.render(write_still=True); print('CEKILDI', ad)
