"""Taki'nin dev agaci (refs/taki/Takigakure.png): yayvan oluklu govde, adayi kaplayan kokler, uzun yatay dallar, tek genis yaprak tavani. Govde tk kitiyle, yaprak karti flora_giant_forest_a'dan. Cikti tk_agac.glb"""
import sys, os, math, random, re; U = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, U)
import bpy; from mathutils import Vector as V, Matrix, noise
bpy.ops.wm.read_factory_settings(use_empty=True); R = random.Random(7); KOK = 'D:/Naruto 3D Game/godot/assets/world_bl/'
bpy.ops.import_scene.gltf(filepath=KOK + 'nature/flora_giant_forest_a.glb'); M = [o for o in bpy.data.objects if o.type == 'MESH']; print('PARCA', [(o.name, len(o.data.polygons), [m.name for m in o.data.materials]) for o in M])
yp = max([o for o in M if any('leafcard' in m.name for m in o.data.materials)], key=lambda o: len(o.data.polygons)); kb = next(o for o in M if any('barkcard' in m.name for m in o.data.materials)); ML = next(m for m in yp.data.materials if 'leafcard' in m.name); MB = next(m for m in kb.data.materials if 'barkcard' in m.name)
def kartlar(o):   # bagli yaprak kartlari (adalar) -> yerel merkezli
    me = o.data; mw = o.matrix_world; idx = [i for i, m in enumerate(me.materials) if m == ML][0]; uv = me.uv_layers[0].data; ust = {}
    def bul(a):
        while ust.setdefault(a, a) != a: ust[a] = ust[ust[a]]; a = ust[a]
        return a
    P = [p for p in me.polygons if p.material_index == idx]
    for p in P:
        for v in p.vertices[1:]: ust[bul(p.vertices[0])] = bul(v)
    A = {}
    for p in P: A.setdefault(bul(p.vertices[0]), []).append([(mw @ me.vertices[me.loops[l].vertex_index].co, tuple(uv[l].uv)) for l in p.loop_indices])
    return list(A.values())
K = kartlar(yp); print('KART', len(K)); K = [k for k in K if len(k) <= 12]
VS, FC, UV_, MT, CO = [], [], [], [], []
def ekle(P, u, m, c): FC.append(tuple(range(len(VS), len(VS) + len(P)))); VS.extend(P); UV_.extend(u); MT.append(m); CO.extend(c)
def boru(Y, Ra, n=14, oluk=0., ren=1.):
    H = []; m = len(Y)
    for i in range(m):
        d = (Y[min(i + 1, m - 1)] - Y[max(i - 1, 0)]).normalized(); s = d.cross(V((.2, .1, 1))); s = s.normalized(); t = s.cross(d).normalized(); H.append([Y[i] + (s * math.cos(2 * math.pi * k / n) + t * math.sin(2 * math.pi * k / n)) * Ra[i] * (1 + oluk * math.sin(k * 2 * math.pi * 7 / n + i * .25) + .1 * noise.noise(Y[i] * .09 + V((k * .7, 0, 0)))) for k in range(n)])
    for i in range(m - 1):
        for k in range(n):
            e = (k + 1) % n; Q = [H[i][k], H[i][e], H[i + 1][e], H[i + 1][k]]; c = []
            for q in Q: g = ren * (.62 + .3 * min(1, max(0, (q.z + 2) / 40)) + .1 * noise.noise(q * .12)); c.append((g, g * .97, g * .9, 1))
            ekle(Q[::-1], [(k / n * 3, i * .5), ((k + 1) / n * 3, i * .5), ((k + 1) / n * 3, i * .5 + .5), (k / n * 3, i * .5 + .5)][::-1], 0, c[::-1])   # 2026-12-21: sira ters orulmustu, yuz ice bakiyordu
def egri(T, n):
    Y = []
    for i in range(len(T) - 1): a, b, c, d = T[max(i - 1, 0)], T[i], T[i + 1], T[min(i + 2, len(T) - 1)]; Y += [.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3) for t in [j / n for j in range(n)]]
    return Y + [T[-1]]
G = egri([V((0, 0, -4)), V((0, 0, 8)), V((1, 0, 24)), V((-1, 1, 44)), V((0, 0, 70))], 5); boru(G, [26, 22, 18.5, 16, 14.5, 13.2, 12.6, 12.2, 12, 11.8, 11.6, 11.4, 11, 10.6, 10, 9.4, 8.6, 7.6, 6.4, 5, 3][:len(G)], 42, .09)
for i in range(22):   # kokler
    a = 2 * math.pi * i / 22 + R.uniform(-.12, .12); L = R.uniform(44, 74); d = V((math.cos(a), math.sin(a), 0)); y = V((-d.y, d.x, 0)); T = [d * 8 + V((0, 0, R.uniform(13, 20))), d * 20 + y * R.uniform(-3, 3) + V((0, 0, 8)), d * L * .55 + y * R.uniform(-8, 8) + V((0, 0, 4)), d * L * .8 + y * R.uniform(-12, 12) + V((0, 0, 2)), d * L + y * R.uniform(-14, 14) + V((0, 0, -3))]; Y = egri(T, 4); r = R.uniform(4, 6); boru(Y, [r * (1 - .8 * k / (len(Y) - 1)) for k in range(len(Y))], 8, .04, .95)
UC = []
for i in range(17):   # yatay uzun dallar
    a = 2 * math.pi * i / 17 * 2.0 + R.uniform(-.2, .2); z = 34 + 34 * i / 17; L = R.uniform(58, 86) * (1 - .25 * i / 17); d = V((math.cos(a), math.sin(a), 0)); y = V((-d.y, d.x, 0)); T = [V((0, 0, z - 6)), d * L * .25 + V((0, 0, z + 2)), d * L * .6 + y * R.uniform(-12, 12) + V((0, 0, z + R.uniform(0, 8))), d * L + y * R.uniform(-20, 20) + V((0, 0, z + R.uniform(2, 14)))]; Y = egri(T, 5); r = R.uniform(4., 5.4) * (1 - .3 * i / 17); boru(Y, [r * (1 - .82 * k / (len(Y) - 1)) for k in range(len(Y))], 9, .05, .9); UC.append(Y)
    for s in (-1, 1): k = R.randint(6, 11); b = Y[k]; e = b + d * R.uniform(14, 26) + y * s * R.uniform(16, 30) + V((0, 0, R.uniform(2, 12))); Z = egri([b, (b + e) / 2 + V((0, 0, 3)), e], 4); boru(Z, [1.7 * (1 - .75 * q / (len(Z) - 1)) for q in range(len(Z))], 6, 0, .9); UC.append(Z)
no = 0
for Y in UC:   # yaprak kumeleri: dal boyunca, yatik tabakalar
    n = 84 if len(Y) > 10 else 56
    for j in range(n):
        t = .34 + .66 * j / n; p = Y[min(int(t * (len(Y) - 1)), len(Y) - 1)] + V((R.gauss(0, 8), R.gauss(0, 8), R.gauss(4., 3.4))); m = Matrix.Rotation(R.uniform(0, 6.28), 3, 'Z') @ Matrix.Rotation(R.gauss(0, .55), 3, 'X'); o = 3.6 * R.uniform(.8, 1.3)
        for _ in range(4):
            kt = R.choice(K); c = sum((q[0] for f in kt for q in f), V()) / sum(len(f) for f in kt); p2 = p + V((R.gauss(0, 4), R.gauss(0, 4), R.gauss(0, 1.5))); ren = .3 + .4 * min(1, max(0, (p2.z - 34) / 52)) + R.uniform(-.06, .06)
            for f in kt: ekle([p2 + m @ ((q[0] - c) * o) for q in f], [q[1] for q in f], 1, [(ren, ren, ren * .95, 1)] * len(f)); no += 1
print('YAPRAK', no, 'TOPLAM', len(FC))
def nes(ad, sec, sey=1):
    me = bpy.data.meshes.new(ad); F = []; vs = []; uv = []; co = []; mt = []; k = 0
    for fi, (f, m) in enumerate(zip(FC, MT)):
        if (sec is not None and m not in sec) or (sey > 1 and m == 1 and (fi // 6) % sey): k += len(f); continue
        F.append(tuple(range(len(vs), len(vs) + len(f)))); vs += VS[k:k + len(f)]; uv += UV_[k:k + len(f)]; co += CO[k:k + len(f)]; mt.append(m); k += len(f)
    me.from_pydata(vs, [], F); u = me.uv_layers.new(name='UVMap'); u.data.foreach_set('uv', [x for q in uv for x in q]); a = me.color_attributes.new('Col', 'BYTE_COLOR', 'CORNER'); a.data.foreach_set('color', [x for q in co for x in q]); me.materials.append(MB); me.materials.append(ML); me.polygons.foreach_set('material_index', mt); me.polygons.foreach_set('use_smooth', [m == 0 for m in mt])
    import bmesh; bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=[v for v in bm.verts if v.link_faces and v.link_faces[0].material_index == 0], dist=.001); bm.to_mesh(me); o = bpy.data.objects.new(ad, me); return o
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
Lz = [nes('yakin', None), nes('uzak', None, 2), nes('kaba-colonly', (0,))]; Lz[2].data.materials.clear(); Lz[2].data.materials.append(MB) if 0 else None
for o in Lz: bpy.context.scene.collection.objects.link(o); o.select_set(True)
bpy.ops.export_scene.gltf(filepath=KOK + 'taki2/tk_agac.glb', export_format='GLB', use_selection=True, export_yup=True, export_image_format='NONE' if False else 'AUTO', export_vertex_color='ACTIVE', export_animations=False)
s = re.sub(r'\nuid=.*|\npath=.*|\ndest_files=.*', '', open(KOK + 'nature/flora_giant_forest_a.glb.import', encoding='utf8').read()).replace('nature/flora_giant_forest_a.glb', 'taki2/tk_agac.glb'); p = KOK + 'taki2/tk_agac.glb.import'
if not os.path.exists(p): open(p, 'w', encoding='utf8', newline='\n').write(s)
print('AGAC_OK', os.path.getsize(KOK + 'taki2/tk_agac.glb') // 1024, 'KB')
