"""Koy binalarinin yikik hali: saglam GLB'den (yakin parcasi) uretilir, her koyde ayni betik.
blender -b --python uret.py -- <koy>2 [sayfa]   cikti: assets/world_bl/<koy>2/<ad>_yikik_0.glb (yakin + uzak + kaba-colonly), malzeme koyun kendi _tek malzemesi.
Duvar tepesi egri kirilir (bir kose daha yuksek kalir), ic yuz koyu ve gorunur, kat doseleri kirik kenarli, icte ve dista ayni dokudan moloz + devrik kalas."""
import bpy, bmesh, sys, os, math, random, glob, re
from mathutils import Vector as V, Matrix, noise
A = sys.argv[sys.argv.index('--') + 1:]; KOY = A[0]; SAYFA = len(A) > 1; D = f'D:/Naruto 3D Game/godot/assets/world_bl/{KOY}/'
DZ = (4, 1)   # doku dizisi: satir, sutun
ATLA = ('kopru', 'rampa', 'gecit', 'boru', 'sur', 'kapi', 'selale', 'kaya', 'merdiven', 'iskele', 'agac')


def kir(ad, tohum):
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=D + ad + '.glb')
    o = next(q for q in bpy.data.objects if q.type == 'MESH' and q.name.startswith('yakin')); mat = o.data.materials[0]; o.data.transform(o.matrix_world); R = random.Random(hash(ad) % 9999 + tohum if False else sum(map(ord, ad)) * 7 + tohum)
    for k in range(3):   # iri yuzler kirik cizgisi icin bolunur
        bm = bmesh.new(); bm.from_mesh(o.data); lim = (3.2, 2., 1.4)[k]; z1 = max(v.co.z for v in bm.verts); E = [e for e in bm.edges if e.calc_length() > lim and max(v.co.z for v in e.verts) > 1.5]
        E = [e for e in E if .12 * z1 < max(v.co.z for v in e.verts)]
        if len(bm.faces) + len(E) * 2 < 20000: bmesh.ops.subdivide_edges(bm, edges=E, cuts=1)
        bmesh.ops.triangulate(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free()
    bm = bmesh.new(); bm.from_mesh(o.data); uv = bm.loops.layers.uv; U1, U2 = uv[0], uv[1]; ck = bm.loops.layers.color[0] if len(bm.loops.layers.color) else bm.loops.layers.float_color[0]
    X = [v.co.x for v in bm.verts]; Y = [v.co.y for v in bm.verts]; H = max(v.co.z for v in bm.verts); cx, cy = (min(X) + max(X)) / 2, (min(Y) + max(Y)) / 2; rx, ry = (max(X) - min(X)) / 2, (max(Y) - min(Y)) / 2; a0 = R.uniform(0, 6.28); ta = min(.42, max(.2, 5.5 / H)); kat = 3.1
    s3 = V((R.uniform(0, 90), 7, 3)); ust = lambda x, y: max(.9, H * (ta + .34 * max(0, math.cos(math.atan2((y - cy) / ry, (x - cx) / rx) - a0)) ** 2 * min(1, math.hypot((x - cx) / rx, (y - cy) / ry) * 1.3)) + (.5 + min(2.6, H * .06)) * 2 * noise.noise(V((x * .33, y * .33, 0)) + s3) + .9 * noise.noise(V((x * 1.4, y * 1.4, 4)) + s3))
    duz = lambda f: int(f.loops[0][U2].uv.x * 4) < 3   # dokunun 4. katı tabela / pencere sayfası: kırık yüze döşenince yazılar her yeri kaplıyordu
    sade = [f for f in bm.faces if duz(f)] or list(bm.faces)
    ornek = [f for f in sade if abs(f.normal.z) < .3 and f.calc_area() > .15]; R.shuffle(ornek); ornek = ornek[:40] or sade[:40]; tp = [f for f in sade if f.normal.z > .4 and f.calc_center_median().z > H * .4 and f.calc_area() > .1]; R.shuffle(tp); ornek2 = tp[:24] or ornek
    al = lambda f: (f.loops[0][U1].uv.copy(), f.loops[0][U2].uv.copy(), V(f.loops[0][ck])); OR = [al(f) for f in ornek]; OR2 = [al(f) for f in ornek2]
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.calc_center_median().z > ust(*f.calc_center_median().xy)], context='FACES')
    for f in bm.faces:   # kirik kenara yakin is / toz
        z = f.calc_center_median(); d = ust(z.x, z.y) - z.z; k = .62 + .38 * min(1, max(0, d / 2.2))
        for l in f.loops: c = l[ck]; l[ck] = (c[0] * k, c[1] * k * .98, c[2] * k * .95, c[3])
    ic_ = [f for f in bm.faces if abs(f.normal.z) < .5 and (V((f.calc_center_median().x - cx, f.calc_center_median().y - cy, 0)).dot(f.normal) > 0)]   # ic yuz
    for f in ic_:
        n = f.normal * .22; vs = [bm.verts.new(v.co - n) for v in reversed(f.verts)]; g = bm.faces.new(vs)
        for l, m in zip(g.loops, reversed(f.loops)): l[U1].uv = m[U1].uv; l[U2].uv = m[U2].uv; c = m[ck]; l[ck] = (c[0] * .5, c[1] * .48, c[2] * .46, c[3])
    kn = [e for e in bm.edges if e.is_boundary and max(v.co.z for v in e.verts) > .8]
    def yuz(P, t, k, olc=.5):
        f = bm.faces.new([bm.verts.new(p) for p in P]); n = f.normal if f.normal.length else V((0, 0, 1)); f.normal_update(); n = f.normal; ax = max(range(3), key=lambda i: abs(n[i])); i, j = [q for q in range(3) if q != ax]
        for l in f.loops: l[U1].uv = t[0] + V((l.vert.co[i] * .12, l.vert.co[j] * .12)); l[U2].uv = t[1]; c = t[2]; l[ck] = (min(1, c[0] * k), min(1, c[1] * k), min(1, c[2] * k), c[3])
        return f
    def parca(p, b, t, k, M):   # kirik blok
        K = [p + M @ V((x * b.x * R.uniform(.75, 1.1), y * b.y * R.uniform(.75, 1.1), z * b.z * R.uniform(.7, 1.1))) for x in (-.5, .5) for y in (-.5, .5) for z in (-.5, .5)]; c = sum(K, V()) / 8
        for q in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)):
            P = [K[i] for i in q]; n = (P[1] - P[0]).cross(P[2] - P[0]); P = P if n.dot(sum(P, V()) / 4 - c) > 0 else P[::-1]; yuz(P, t, k * (1 + .18 * (sum(P, V()) / 4 - c).normalized().z))
    ek0 = len(bm.faces)
    don = lambda y=1.: Matrix.Rotation(R.uniform(0, 6.28), 3, 'Z') @ Matrix.Rotation(R.uniform(-.6, .6) * y, 3, 'X') @ Matrix.Rotation(R.uniform(-.6, .6) * y, 3, 'Y'); olc = min(rx, ry); t0 = OR[0]
    saha = 'arena' in ad; z = kat   # kalan kat doseleri (arenanin ortasi acik saha: doseme yok, moloz tribun halkasinda)
    while z < H * .75 and not saha:
        n = 9; G = {}
        for i in range(n + 1):
            for j in range(n + 1): G[i, j] = (cx + (i / n * 2 - 1) * rx * .8, cy + (j / n * 2 - 1) * ry * .8)
        for i in range(n):
            for j in range(n):
                q = [G[i, j], G[i + 1, j], G[i + 1, j + 1], G[i, j + 1]]; m = (sum(p[0] for p in q) / 4, sum(p[1] for p in q) / 4)
                if ust(*m) > z + .5 and math.hypot((m[0] - cx) / rx, (m[1] - cy) / ry) < .88: yuz([V((*p, z)) for p in q], t0, .62); yuz([V((*p, z - .25)) for p in q[::-1]], t0, .4)
        z += kat
    al_ = rx * ry * 4; nb = int(min(150, 22 + al_ * .34))
    for i in range(nb):   # moloz: icte yigin, disarida dokuntu
        dis = R.random() < .34; a = R.uniform(0, 6.28); r = R.uniform(.98, 1.28) if dis else R.uniform(.70, .94) if saha else R.random() ** .6 * .86; x, y = cx + rx * r * math.cos(a), cy + ry * r * math.sin(a); s = R.uniform(.35, 1.) * (1. if dis else 1.6); yg = 0 if dis else (1 - r * .8) * min(2.6, H * .12) * R.uniform(.2, 1); parca(V((x, y, yg + s * .18)), V((s * R.uniform(.8, 1.9), s, s * R.uniform(.35, .7))), R.choice(OR if R.random() < .6 else OR2), R.uniform(.6, .95), don())
    for i in range(int(min(26, 6 + al_ * .05))):   # devrik kalas / catı parcasi
        a = R.uniform(0, 6.28); r = R.uniform(.66 if saha else .1, 1.05); L_ = R.uniform(1.6, min(5., olc * 1.1 + 1.)); parca(V((cx + rx * r * math.cos(a), cy + ry * r * math.sin(a), R.uniform(.5, 1.5))), V((L_, R.uniform(.16, .3), R.uniform(.14, .24))) if i % 3 else V((L_ * .7, L_ * .5, .12)), R.choice(OR2), R.uniform(.45, .8), don(1.1))
    bmesh.ops.dissolve_limit(bm, angle_limit=.012, verts=bm.verts, edges=bm.edges, use_dissolve_boundaries=False, delimit={'UV', 'SHARP'}); bmesh.ops.triangulate(bm, faces=bm.faces)
    me = bpy.data.meshes.new('yakin'); bm.to_mesh(me); me.materials.append(mat); y = bpy.data.objects.new('yakin', me)
    for p in me.polygons: p.use_smooth = False
    # uzak: kucuk parcalari at, sadelestir
    b2 = bm.copy(); bmesh.ops.delete(b2, geom=[f for f in b2.faces if f.calc_area() < .05], context='FACES'); mu = bpy.data.meshes.new('uzak'); b2.to_mesh(mu); mu.materials.append(mat); b2.free(); u = bpy.data.objects.new('uzak', mu); bpy.context.scene.collection.objects.link(u); d = u.modifiers.new('d', 'DECIMATE'); d.ratio = min(1., 900 / max(1, len(mu.polygons)))
    # carpisma: duvarlar (kirik cizgiye kadar) + alcak moloz yigini
    kb = next((q for q in bpy.data.objects if q.type == 'MESH' and q.name.startswith('kaba')), o); bk = bmesh.new(); bk.from_mesh(kb.data); bk.transform(kb.matrix_world) if kb is not o else None
    for k in range(2): bmesh.ops.subdivide_edges(bk, edges=[e for e in bk.edges if e.calc_length() > 2.6], cuts=1); bmesh.ops.triangulate(bk, faces=bk.faces)
    bmesh.ops.delete(bk, geom=[f for f in bk.faces if f.calc_center_median().z > ust(*f.calc_center_median().xy)], context='FACES')
    N = 7; P = lambda i, j: V((cx + (i / N * 2 - 1) * rx * .9, cy + (j / N * 2 - 1) * ry * .9, max(0., (1 - math.hypot(i / N * 2 - 1, j / N * 2 - 1) * .8) * min(2.2, H * .1))))
    for i in range(0 if saha else N):
        for j in range(N): bk.faces.new([bk.verts.new(p) for p in (P(i, j), P(i + 1, j), P(i + 1, j + 1), P(i, j + 1))])
    mk = bpy.data.meshes.new('kaba'); bk.to_mesh(mk); k = bpy.data.objects.new('kaba-colonly', mk); bk.free(); bm.free()
    for q in (y, k): bpy.context.scene.collection.objects.link(q)
    dg = bpy.context.evaluated_depsgraph_get(); mu2 = bpy.data.meshes.new_from_object(u.evaluated_get(dg)); u.modifiers.clear(); u.data = mu2
    for q in list(bpy.data.objects):
        if q not in (y, u, k): bpy.data.objects.remove(q)
    y.name, u.name, k.name = 'yakin', 'uzak', 'kaba-colonly'; return y, u, k


def ver(ad, t):
    L = kir(ad, t); hd = f'{ad}_yikik_{t}'
    for q in L:
        q.select_set(True)
        if q.name != 'kaba-colonly': q.data.color_attributes.active_color_index = 0; q.data.color_attributes.render_color_index = 0
    bpy.ops.export_scene.gltf(filepath=D + hd + '.glb', export_format='GLB', use_selection=True, export_apply=True, export_yup=True, export_image_format='NONE', export_vertex_color='ACTIVE', export_animations=False)
    s = re.sub(r'\nuid=.*|\npath=.*|\ndest_files=.*', '', open(D + ad + '.glb.import', encoding='utf8').read()).replace(ad + '.glb', hd + '.glb')
    if not os.path.exists(D + hd + '.glb.import'): open(D + hd + '.glb.import', 'w', encoding='utf8', newline='\n').write(s)
    return len(L[0].data.polygons), len(L[1].data.polygons), len(L[2].data.polygons), os.path.getsize(D + hd + '.glb') // 1024


AD = [os.path.basename(p)[:-4] for p in sorted(glob.glob(D + '*.glb')) if 'yikik' not in p and not any(a in os.path.basename(p).split('_', 1)[1] for a in ATLA)]
if SAYFA and len(A) > 2: AD = A[2].split(',')
for ad in AD:
    for t in (0,): print('YIKIK', ad, t, *ver(ad, t), flush=True)
if SAYFA:
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; im = bpy.data.images.load(glob.glob(D + '*_dizi.png')[0]); x = 0.; KT = 4
    for ad in AD:
        for nm in (ad, ad + '_yikik_0'):
            n0 = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=D + nm + '.glb')
            for q in set(bpy.data.objects) - n0:
                if q.name.split('.')[0] != 'yakin': bpy.data.objects.remove(q); continue
                w = q.dimensions.x / 2 + 2; x += w; q.location.x = x; x += w; m = bpy.data.materials.new('p'); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; Lk = nt.links.new; bs = N['Principled BSDF']; bs.inputs['Roughness'].default_value = .9; q.data.materials.clear(); q.data.materials.append(m)
                a1 = N.new('ShaderNodeUVMap'); a1.uv_map = q.data.uv_layers[0].name; a2 = N.new('ShaderNodeUVMap'); a2.uv_map = q.data.uv_layers[1].name; s1 = N.new('ShaderNodeSeparateXYZ'); s2 = N.new('ShaderNodeSeparateXYZ'); Lk(a1.outputs[0], s1.inputs[0]); Lk(a2.outputs[0], s2.inputs[0])
                def mt(op, a, b): z = N.new('ShaderNodeMath'); z.operation = op; [Lk(v, z.inputs[i]) if hasattr(v, 'links') else setattr(z.inputs[i], 'default_value', v) for i, v in enumerate((a, b))]; return z.outputs[0]
                kat = mt('FLOOR', mt('MULTIPLY', s2.outputs[0], KT), 0.); fx = mt('FRACT', s1.outputs[0], 0.); fy = mt('FRACT', s1.outputs[1], 0.); cb = N.new('ShaderNodeCombineXYZ')
                sy, sx = DZ; Lk(mt('DIVIDE', mt('ADD', mt('MODULO', kat, sx), fx), sx), cb.inputs[0]); Lk(mt('SUBTRACT', 1., mt('DIVIDE', mt('ADD', mt('FLOOR', mt('DIVIDE', kat, sx), 0.), mt('SUBTRACT', 1., fy)), sy)), cb.inputs[1])
                t = N.new('ShaderNodeTexImage'); t.image = im; Lk(cb.outputs[0], t.inputs[0]); vc = N.new('ShaderNodeVertexColor'); vc.layer_name = q.data.color_attributes[0].name; mx = N.new('ShaderNodeMixRGB'); mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 1; Lk(t.outputs[0], mx.inputs[1]); Lk(vc.outputs[0], mx.inputs[2]); Lk(mx.outputs[0], bs.inputs['Base Color'])
    bpy.ops.mesh.primitive_plane_add(size=900); g = bpy.data.materials.new('g'); g.diffuse_color = (.3, .3, .25, 1); g.use_nodes = True; g.node_tree.nodes['Principled BSDF'].inputs[0].default_value = (.2, .2, .13, 1); bpy.context.object.data.materials.append(g)
    sc.render.engine = 'BLENDER_EEVEE_NEXT'; w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.6, .72, .9, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .7
    l = bpy.data.objects.new('g', bpy.data.lights.new('g', 'SUN')); l.data.energy = 3.5; l.rotation_euler = (.8, .1, .5); sc.collection.objects.link(l); c = bpy.data.objects.new('k', bpy.data.cameras.new('k')); sc.collection.objects.link(c); sc.camera = c; c.data.lens = 40; d = V((.12, -1, .55)).normalized(); c.location = V((x / 2, 0, 3)) + d * x * 1.0; c.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler(); c.data.clip_end = 3000; sc.render.resolution_x, sc.render.resolution_y = 2000, 800; sc.render.image_settings.file_format = 'JPEG'; sc.view_settings.view_transform = 'Standard'; sc.render.filepath = 'D:/Naruto 3D Game/_tmp/sehir/yikik.jpg'; bpy.ops.render.render(write_still=True)
print('YIKIK_OK', KOY, len(AD))
