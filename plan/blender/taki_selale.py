"""Taki'nin 11 selalesi, her biri kendi yamacinin kesitine oturur (veri: _tmp/kenar/taki_selale_veri.json, plan/taki_selale.py yazar).
Su perdesi: dudaktan tasar, serbest dusus egrisi ile kayanin gercek yuzunden hangisi ondeyse onu izler; cikintiya carpan yerde kopuk.
Model uzayi: x genislik, -Y vadiye dogru, z=0 havuz suyu. blender -b -t 2 --python plan/blender/taki_selale.py -- <cikti klasoru> [onizleme]"""
import bpy, bmesh, sys, os, json, math, random
R0 = 'D:/Naruto 3D Game/'; sys.path[:0] = [R0 + 'plan/blender/assets', R0 + 'plan/blender']
import numpy as np
from mathutils import Vector, noise
import asset_kit as K, _nature as N, _water_kit as W
a = sys.argv[sys.argv.index('--') + 1:]; CIK = a[0]; ONIZ = len(a) > 1; os.makedirs(CIK, exist_ok=True); K.OUT_GLB = CIK
VERI = json.load(open(R0 + '_tmp/kenar/taki_selale_veri.json'))


def izgara(root, ad, P, mat, tw, th, kay=0.):
    bm = bmesh.new(); uvl = bm.loops.layers.uv.new('UVMap'); ni, nj = P.shape[:2]
    V = [[bm.verts.new(P[i, j]) for j in range(nj)] for i in range(ni)]
    L = np.zeros((ni, nj)); L[:, 1:] = np.cumsum(np.linalg.norm(np.diff(P, axis=1), axis=2), 1); L = np.broadcast_to(L.mean(0), L.shape)
    for i in range(ni - 1):
        for j in range(nj - 1):
            f = bm.faces.new((V[i][j], V[i][j + 1], V[i + 1][j + 1], V[i + 1][j])); f.smooth = True
            for l, (p, q) in zip(f.loops, ((i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j))): l[uvl].uv = (P[p, q, 0] / tw + kay, L[p, q] / th)
    me = bpy.data.meshes.new(ad); bm.to_mesh(me); bm.free(); me.materials.append(mat); o = bpy.data.objects.new(ad, me); K._link(o, root); return o


def yap(v):
    K.reset(); ad = 'tk_selale_%d' % v['i']; root = K.root(ad); M = W.Mats(); rnd = random.Random(40 + v['i']); w = v['w']; R = v['R']
    lat = np.array(v['lat']); il = np.array(v['ileri']); G = np.array(v['G'])      # G[x, ileri] = zemin - su yuzu
    zem = lambda x, y: float(np.interp(y, il, G[int(np.clip(np.searchsorted(lat, x), 0, len(lat) - 1))]))
    tepe = float(np.median(G[:, :12])); nx = max(10, int(w / 1.4)); xs = np.linspace(-w / 2, w / 2, nx + 1); yol = []
    for x in xs:      # her sutun: ustte dere, dudak, sonra max(serbest dusus, kaya + pay)
        k0 = int(np.clip(np.searchsorted(lat, x), 1, len(lat) - 1)); t = (x - lat[k0 - 1]) / (lat[k0] - lat[k0 - 1]); g = G[k0 - 1] * (1 - t) + G[k0] * t
        g = np.convolve(np.pad(g, 1, mode='edge'), [.25, .5, .25], 'valid'); mk = np.maximum.accumulate(g[::-1])[::-1]      # ileride daha yuksek kaya varsa su onun ustunden
        kd = next(j for j in range(8, len(g)) if mk[j] < mk[:j].max() - 1.6 and mk[j] > 6); H0 = mk[kd - 1]; at = max(5., -il[kd - 1] * .8)      # havuzun icine dussun
        pts = [(il[j], mk[j] + .35) for j in range(max(0, kd - 13), kd)]; y0 = il[kd - 1]
        for q in np.linspace(.25, at + 14, 90):
            y = y0 + q; z = max(H0 + .35 - (H0 + 1.) * (q / (at + 3.5)) ** 2, float(np.interp(y, il, mk)) + .55); z = min(z, pts[-1][1])
            pts.append((y, z))
            if z < -.45: break
        pts = np.array(pts); s = np.r_[0, np.cumsum(np.hypot(*np.diff(pts, axis=0).T))]; ss = np.linspace(0, s[-1], 45); yol.append(np.c_[np.interp(ss, s, pts[:, 0]), np.interp(ss, s, pts[:, 1])])
    Y = np.array(yol)
    for _ in range(3): Y[1:-1] = (Y[:-2] + 2 * Y[1:-1] + Y[2:]) / 4
    for i, x in enumerate(xs):      # yumusatma kayaya sokmasin
        for j in range(45): Y[i, j, 1] = max(Y[i, j, 1], min(zem(x, Y[i, j, 0]) + .4, Y[i, max(j - 1, 0), 1] + .2)) if Y[i, j, 1] > .3 else Y[i, j, 1]
    boy = np.linspace(0, 1, 45); P = np.zeros((nx + 1, 45, 3)); f0 = rnd.uniform(0, 6)
    for i, x in enumerate(xs):
        for j in range(45):
            dus = np.clip((tepe - Y[i, j, 1]) / max(tepe, 1), 0, 1); kiv = .55 * dus * (math.sin(x * 1.15 + f0) * .7 + math.sin(x * 2.9 + 2 * f0) * .3); ken = abs(x) / (w / 2)
            xx = x * (.80 + .20 * dus) + ken ** 3 * .9 * dus * noise.noise(Vector((x * .3, j * .35, v['i']))); P[i, j] = (xx, -(Y[i, j, 0] + kiv), Y[i, j, 1])
    # perde boydan boya tek duz levha olmasin: aradaki kaya burunlari suyu 2-3 kola ayirir
    kol = 3 if w >= 20 else 2; sin_ = sorted(rnd.uniform(-.12, .12) + (k + 1) / kol for k in range(kol - 1)); kes = [0] + [int(round(q * nx)) for q in sin_] + [nx]
    for k in range(kol):
        i0, i1 = kes[k] + (1 if k else 0), kes[k + 1]; A = P[i0:i1 + 1].copy()
        if len(A) < 3: continue
        izgara(root, 'govde_%d' % k, A, M.sheet(), 4.4, 9., k * .31); B = A[:, 9:].copy(); B[:, :, 1] -= .28; izgara(root, 'cizgi_%d' % k, B, M.streak(), 4.4, 9., k * .31 + .37)
    izgara(root, 'ust_dere', P[:, :12] + np.array((0, 0, .06)), M.stream(), 4., 4.)
    N_ = 0
    for q in sin_:      # dudakta suyu bolen kayalar
        i = int(round(q * nx)); x, y, z = P[i, 11]; b = rnd.uniform(2.6, 4.); N.rock_obj(root, 'bolen_%d' % N_, (b, b * 1.3, b * 1.35), 300 + N_ + v['i'] * 9, (x, y + .8, z - b * .35), rnd.uniform(0, 3), M.boulder, M.moss, tile=3., sink=.2, moss_dot=.6, col=False); N_ += 1
    for sg in (-1, 1):      # dudagin iki yani + yamac boyunca islak kayalar
        for j in (6, 12, 19, 27, 35):
            x, y, z = P[0 if sg < 0 else -1, j]; b = rnd.uniform(1.8, 3.4) * (1.25 if j < 13 else 1.); xk = x + sg * b * .45; yk = -y
            N.rock_obj(root, 'yan_%d' % N_, (b * 1.1, b * 1.2, b), 500 + N_ + v['i'] * 13, (xk, y + .3, min(z, zem(xk, yk) + b * .25)), rnd.uniform(0, 3), M.boulder, M.moss, tile=3., sink=.35, moss_dot=.62, col=False); N_ += 1
    cy = -v['merkez']; dy = float(np.mean(P[:, -1, 1]))
    for k in range(int(9 + R * .7)):      # havuz kiyisi: su yonu disinda kalan yay
        q = 2 * math.pi * k / int(9 + R * .7) + rnd.uniform(-.15, .15); x, y = math.cos(q) * (R + .6), cy + math.sin(q) * (R + .6)
        if y > dy + 2. and abs(x) < w / 2: continue
        b = rnd.uniform(1.1, 2.8); N.rock_obj(root, 'kiyi_%d' % k, (b * 1.3, b, b * .8), 900 + k + v['i'] * 17, (x, y, .05), rnd.uniform(0, 3), M.boulder, M.moss, tile=3., sink=.3, moss_dot=.6, col=False)
    W.foam_ring(root, M, 'kopuk', (0, dy, 0), w * .56, min(R * .5, 6.5), .1, 2.2, n_ang=40, seed=v['i'])
    for k in range(3):      # carpma koynagi genislik boyunca
        W.foam_ring(root, M, 'kaynak_%d' % k, ((k - 1) * w * .3, dy + rnd.uniform(-.6, .6), 0), w * .19, 2.6, .12, 1.6, n_ang=16, seed=v['i'] * 5 + k)
    bas = np.argwhere((np.diff(Y[:, 12:40, 1], 2, axis=1) > .75))      # suyun kayaya carptigi basamaklar
    gor = []
    for i, j in bas[::3]:
        p = P[i, j + 13]
        if p[2] < 5 or any(np.linalg.norm(p - q) < 4 for q in gor) or len(gor) >= 5: continue
        gor.append(p); bm = bmesh.new()
        for q in range(4):
            r = rnd.uniform(.5, 1.05); g = bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1.)
            for t in g['verts']: t.co = Vector((t.co.x * r * 1.5, t.co.y * r * .8, t.co.z * r * .6)) + Vector(p) + Vector(((q - 1.5) * 1.1, -.3, .1))
        me = bpy.data.meshes.new('basamak'); bm.to_mesh(me); bm.free(); me.materials.append(M.foam_solid()); o = bpy.data.objects.new('basamak_%d' % len(gor), me); K._link(o, root)
    # malzeme basina tek parca (kural 22)
    grup = {}
    for o in [o for o in root.children_recursive if o.type == 'MESH']:
        for p in {p.material_index for p in o.data.polygons}: pass
        grup.setdefault(tuple(m.name for m in o.data.materials), []).append(o)
    for mk_, L in grup.items():
        for o in bpy.context.view_layer.objects: o.select_set(o in L)
        bpy.context.view_layer.objects.active = L[0]
        if len(L) > 1: bpy.ops.object.join()
        L[0].name = 'su_' + mk_[0][2:]
    N.animate_flow(M.flows, W.LOOP, tiles=1.0); sc = bpy.context.scene; sc.frame_start = 0; sc.frame_end = W.LOOP; sc.render.fps = 60; sc.frame_set(0); sc.name = ad + '_loop'
    for o in list(bpy.data.objects):
        if o.name.startswith('_scale'): bpy.data.objects.remove(o, do_unlink=True)
    lc = bpy.context.view_layer.layer_collection.children.get(ad)
    if lc: bpy.context.view_layer.active_layer_collection = lc
    yolu = os.path.join(CIK, ad + '.glb')
    bpy.ops.export_scene.gltf(filepath=yolu, export_format='GLB', use_active_collection=bool(lc), export_yup=True, export_animation_mode='SCENE', export_pointer_animation=True)
    import struct
    b = open(yolu, 'rb').read(); ln = struct.unpack('<I', b[12:16])[0]; js = json.loads(b[20:20 + ln]); an = js.get('animations', [])
    mg = {'name': ad + '_loop', 'channels': [], 'samplers': []}
    for x in an:
        of = len(mg['samplers']); mg['samplers'] += x['samplers']
        for ch in x['channels']: ch = dict(ch); ch['sampler'] += of; mg['channels'].append(ch)
    if an: js['animations'] = [mg]
    jb = json.dumps(js, separators=(',', ':')).encode(); jb += b' ' * ((4 - len(jb) % 4) % 4); o2 = b[:12] + struct.pack('<I', len(jb)) + b'JSON' + jb + b[20 + ln:]; open(yolu, 'wb').write(o2[:8] + struct.pack('<I', len(o2)) + o2[12:])
    print('TS', ad, 'parca', len([o for o in root.children_recursive if o.type == 'MESH']), 'ucgen', sum(js['accessors'][p['indices']]['count'] // 3 for m in js['meshes'] for p in m['primitives']), 'kanal', len(mg['channels']), 'boy %.0f' % tepe, 'KB', len(o2) // 1024, flush=True)
    if ONIZ and v['i'] in (0, 1, 4):      # yalniz bakmak icin: gercek yamac da cizilir
        X_ = np.repeat(lat[:, None], len(il), 1); Pz = np.stack([X_, -np.repeat(il[None], len(lat), 0), G - .12], 2); izgara(root, 'yamac', Pz, M.rock, 7., 7.)
        cam = bpy.data.objects.new('kam', bpy.data.cameras.new('kam')); sc.collection.objects.link(cam); cam.data.lens = 30; cam.location = (w * .9, -(R * 1.5 + tepe * .95), tepe * .42); cam.rotation_euler = (Vector((0, 0, tepe * .45)) - cam.location).to_track_quat('-Z', 'Y').to_euler(); sc.camera = cam
        gn = bpy.data.objects.new('gn', bpy.data.lights.new('gn', 'SUN')); gn.data.energy = 3.2; gn.rotation_euler = (.8, .25, .5); sc.collection.objects.link(gn)
        dn = bpy.data.worlds.new('dn'); sc.world = dn; dn.use_nodes = True; dn.node_tree.nodes['Background'].inputs[0].default_value = (.5, .7, 1, 1)
        sc.render.engine = 'BLENDER_EEVEE_NEXT'; sc.render.resolution_x, sc.render.resolution_y = 800, 760; sc.view_settings.view_transform = 'Standard'; sc.render.filepath = R0 + '_tmp/kenar/ts_%d.png' % v['i']; bpy.ops.render.render(write_still=True)


SEC = [int(x) for x in os.environ.get('SEC', '').split(',') if x] or [v['i'] for v in VERI]
for v in VERI:
    if v['i'] in SEC: yap(v)
print('TS_BITTI')
