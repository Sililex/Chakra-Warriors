"""Jūgo klanı uzuv parçaları -> fx_bl/jugo/uzuv.glb
yumruk: sıkılı dev yumruk (+Y ileri, boğumlar uçta, başparmak -X, avuç -Z; ~1 birim)
balta : önkoldan çıkan sakallı balta (+Y kol boyunca, +Z kesen ağız; UV.x 1 = ağız, 0 = sırt)"""
import bpy, bmesh, math, os
from mathutils import Vector
KOK = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CIK = KOK + '/godot/assets/fx_bl/jugo'; os.makedirs(CIK, exist_ok=True)
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
g = lambda x, y, z: Vector((x, -z, y))   # oyun ekseni -> Blender (dışa aktarma y-yukarı)


def damla(ad, L, cz=.045):
    mb = bpy.data.metaballs.new(ad); mb.resolution = cz; mb.render_resolution = cz; mb.threshold = .6; o = bpy.data.objects.new(ad, mb); bpy.context.scene.collection.objects.link(o)
    for a, b, r in L:
        a, b = g(*a), g(*b); n = max(1, int((b - a).length / (r * .45)))
        for i in range(n + 1): e = mb.elements.new(); e.co = a.lerp(b, i / n); e.radius = r * 1.45; e.stiffness = 2.
    bpy.context.view_layer.update(); m = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o)
    n = bpy.data.objects.new(ad, m); bpy.context.scene.collection.objects.link(n); return n


def bitir(o, yuz, uvf):
    bpy.context.view_layer.objects.active = o; o.select_set(True)
    k = len(o.data.polygons)
    if k > yuz: d = o.modifiers.new('d', 'DECIMATE'); d.ratio = yuz / k; bpy.ops.object.modifier_apply(modifier='d')
    for p in o.data.polygons: p.use_smooth = True
    u = o.data.uv_layers.new(name='UVMap')
    for l in o.data.loops: v = o.data.vertices[l.vertex_index].co; u.data[l.index].uv = uvf(v.x, v.z, -v.y)
    o.data.materials.clear(); o.data.materials.append(bpy.data.materials.get('m') or bpy.data.materials.new('m')); o.select_set(False)


# yumruk: her parça ayrı topak ki parmak araları çukur kalsın
P = []
P.append(damla('avuc', [((-.17, .30, -.02), (.17, .30, -.02), .20), ((-.20, .48, .03), (.19, .46, .03), .19), ((0, .02, 0), (0, .26, 0), .19), ((-.12, .10, .02), (-.2, .42, .06), .13)]))
for i in range(4):
    x = -.235 + i * .155; b = [.0, .03, .015, -.045][i]; r = [.092, .097, .092, .080][i]
    P.append(damla('p%d' % i, [((x, .50 + b, .10), (x * 1.02, .70 + b, .085), r), ((x * 1.02, .71 + b, .05), (x * 1.01, .68 + b, -.17), r * .97), ((x, .62 + b, -.21), (x * .97, .44 + b, -.20), r * .90)], .035))
P.append(damla('bas', [((-.30, .22, -.04), (-.37, .42, -.12), .115), ((-.36, .46, -.17), (-.12, .56, -.31), .098), ((-.10, .56, -.31), (.02, .54, -.30), .085)], .035))
for o in P: o.select_set(True)
bpy.context.view_layer.objects.active = P[0]; bpy.ops.object.join(); y = P[0]; y.name = y.data.name = 'yumruk'
bitir(y, 5200, lambda a, b, c: (.2, b))

# balta: dış çizgi elle; boyun içe kıvrık, ağız hilal, altta geriye sarkan sakal
AGIZ = [(1.38, .60), (1.26, .77), (1.10, .88), (.93, .94), (.75, .96), (.57, .94), (.40, .89), (.23, .81), (.08, .70), (-.06, .56)]
SIRT = [(1.30, .54), (1.13, .37), (1.02, .20), (.97, .04), (.80, .0), (.63, .04), (.55, .20), (.44, .37), (.27, .48), (.03, .51)]
import numpy as np
def sik(P, n):
    P = np.array(P); t = np.linspace(0, len(P) - 1, n); i = np.clip(t.astype(int), 0, len(P) - 2); q = lambda k: P[np.clip(k, 0, len(P) - 1)]; u = (t - i)[:, None]
    return .5 * (2 * q(i) + (q(i + 1) - q(i - 1)) * u + (2 * q(i - 1) - 5 * q(i) + 4 * q(i + 1) - q(i + 2)) * u * u + (3 * q(i) - q(i - 1) - 3 * q(i + 1) + q(i + 2)) * u ** 3)
N, M = 44, 12; A, S = sik(AGIZ, N + 1), sik(SIRT, N + 1); bm = bmesh.new(); uv = bm.loops.layers.uv.new('UVMap'); R = {}
for s in (0, 1):
    for i in range(N + 1):
        for j in range(M + 1):
            q = j / M; p = S[i] * (1 - q) + A[i] * q; uc = min(1, min(i, N - i) / 5) ** .6
            if j == M: p = p + (A[i] - S[i]) * (.018 * math.sin(i * 1.7) * math.sin(i * .61) - (.045 if i in (13, 30) else 0))   # yenik ağız
            k = (.105 * (1 - q) ** .8 + .012) * uc + .030 * math.exp(-((q - .62) / .07) ** 2) * uc - .012 * math.exp(-((q - .74) / .05) ** 2) * uc   # ağız pahından önce sert kabarık hat
            if j == M: k = 0.
            R[s, i, j] = R[0, i, j] if (s and j == M) else bm.verts.new(g((1 if s == 0 else -1) * k, p[0], p[1]))
for s in (0, 1):
    for i in range(N):
        for j in range(M):
            f = [(i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j)]; f = f if s else f[::-1]; v = [R[s, a, b] for a, b in f]
            q = bm.faces.new(v)
            for l, (a, b) in zip(q.loops, f): l[uv].uv = (b / M, a / N)
for i in range(N):
    v = [R[0, i, 0], R[0, i + 1, 0], R[1, i + 1, 0], R[1, i, 0]]; q = bm.faces.new(v)
    for l in q.loops: l[uv].uv = (0, i / N)
for i in (0, N):   # uç kapakları
    for j in range(M):
        v = [R[0, i, j], R[0, i, j + 1], R[1, i, j + 1], R[1, i, j]]; v = list(dict.fromkeys(v))
        if len(v) > 2:
            q = bm.faces.new(v if i else v[::-1])
            for l in q.loops: l[uv].uv = (j / M, 0)
m = bpy.data.meshes.new('balta'); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(m); b = bpy.data.objects.new('balta', m); bpy.context.scene.collection.objects.link(b)
for p in m.polygons: p.use_smooth = True
m.materials.append(bpy.data.materials['m'])
# gövde: önkolu saran, baltaya kaynayan et (ayrı parça: elin çevresinde kalır)
k = damla('kok', [((0, -.02, 0), (0, .50, .03), .15), ((0, .50, .04), (0, .98, .04), .11), ((0, .98, .05), (0, 1.30, .14), .085), ((0, .12, .10), (0, .52, .24), .11), ((0, 1.02, .08), (0, 1.22, .20), .07), ((0, .05, -.09), (0, .30, -.14), .075), ((0, .42, -.05), (0, .66, -.12), .07)], .035)
bitir(k, 2600, lambda a, b_, c: (.05, b_))
bpy.ops.object.select_all(action='SELECT'); bpy.ops.export_scene.gltf(filepath=CIK + '/uzuv.glb', export_format='GLB', export_yup=True, export_animations=False)
print('CIKTI', [(o.name, len(o.data.vertices)) for o in bpy.data.objects])
s = bpy.context.scene; s.render.engine = 'BLENDER_WORKBENCH'; s.display.shading.light = 'STUDIO'; s.display.shading.show_cavity = True
for ad, L in (('yumruk', [(1.6, 1.6, 1.4), (-1.4, 1.0, -1.9)]), ('balta', [(3.2, 1.2, .8), (2.0, 1.6, 2.2)])):
    for o in bpy.data.objects:
        if o.type == 'MESH': o.hide_render = not (o.name == ad or (ad == 'balta' and o.name == 'kok'))
    for i, l in enumerate(L):
        c = bpy.data.objects.new('c', bpy.data.cameras.new('c')); s.collection.objects.link(c); c.location = g(*l); h = g(0, .45 if ad == 'yumruk' else .7, .2); c.rotation_euler = (h - c.location).to_track_quat('-Z', 'Y').to_euler(); s.camera = c
        s.render.resolution_x = s.render.resolution_y = 520; s.render.filepath = KOK + '/_tmp/ornek5/b_%s%d.png' % (ad, i); bpy.ops.render.render(write_still=True)
