"""Genryu Kyu Fujin'in dokuz ejderi -> godot/assets/world_bl/akatsuki2/ak_ejder.glb (ejder = dokuzu tek parca, kure = tutsagi saran chakra).
Oda olcusu: agizdan (0, 78.5, 25) cikar, muhur halkasinin ustunde (0, 52, 3.4) tutsaga doner. UV.y = agizdan burna 0..1 (oyunda ilerleyerek cikar),
renk: R = goz / dis isiltisi, G = ejder sirasi, B = karin. blender -b --python ejder.py -- [onizleme.jpg]"""
import sys, os, math, re; U = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [U, os.path.join(os.path.dirname(U), 'siginak')]
import bpy, numpy as np, kaya as K
from kaya import birles, cubuk, elips
bpy.ops.wm.read_factory_settings(use_empty=True)
KOK = 'D:/Naruto 3D Game/godot/assets/world_bl/akatsuki2/'; AG = np.array([0, 78.5, 25.]); HD = np.array([0, 52., 3.4]); N = 78
bir = lambda v: v / (np.linalg.norm(v) + 1e-9)


# ---- bas: burun +x, ust +z (boy ~5.4)
def bas_f(X, Y, Z):
    A = np.abs(Y)
    d = elips(X, Y, Z, (-.2, 0, .25), (1.55, 1.0, .95)); d = birles(d, cubuk(X, A, Z, (.4, .22, .35), (3.3, .16, .12), .72, .44), .35)       # kafatasi + ust cene
    d = birles(d, elips(X, A, Z, (3.35, .26, .34), (.42, .26, .28)), .18)                                                                   # burun kanadi
    d = birles(d, cubuk(X, A, Z, (.1, .62, .95), (1.5, .52, .72), .30, .16), .16)                                                           # kas kemeri
    d = birles(d, elips(X, A, Z, (-.35, .85, -.25), (.75, .38, .55)), .25)                                                                  # yanak
    oy = elips(X, A, Z, (1.05, .74, .46), (.34, .22, .20)); d = -birles(-d, oy, .08)                                                        # goz cukuru
    c = cubuk(X, A, Z, (-.2, .30, -.55), (2.75, .14, -1.55), .46, .24); c = birles(c, cubuk(X, Y, Z, (2.5, 0, -1.55), (2.95, 0, -1.15), .22, .10), .15)   # alt cene (acik agiz)
    d = birles(d, c, .22)
    for a, b, ra, rb in (((-.5, .55, .95), (-2.0, 1.05, 2.0), .30, .20), ((-2.0, 1.05, 2.0), (-3.6, 1.15, 2.35), .20, .04), ((-1.1, .75, 2.0 - .55), (-1.7, 1.75, 2.1), .13, .03)): d = birles(d, cubuk(X, A, Z, a, b, ra, rb), .10)   # boynuz + catal
    for a, b in (((-.9, .85, .1), (-2.6, 1.75, .35)), ((-.8, .85, -.4), (-2.4, 1.6, -.75)), ((-.6, .6, -.75), (-1.9, .95, -1.6)), ((-1.0, .3, 1.0), (-2.6, .35, 1.35))): d = birles(d, cubuk(X, A, Z, a, b, .26, .03), .14)              # yele dikenleri
    return d


def dis_f(X, Y, Z):
    A = np.abs(Y); d = 9.
    for x, u in ((3.35, .62), (2.85, .34), (2.4, .30), (1.95, .28), (1.5, .26)): d = np.minimum(d, cubuk(X, A, Z, (x, .30, -.12), (x + .06, .30, -.12 - u), .11, .015))
    for x, z, u in ((2.7, -1.22, .55), (2.2, -1.12, .28), (1.75, -.98, .26)): d = np.minimum(d, cubuk(X, A, Z, (x, .24, z), (x + .04, .26, z + u), .10, .015))
    return np.minimum(d, elips(X, A, Z, (1.12, .70, .47), (.27, .17, .15)))   # goz


def parca(f, lo, hi, v):
    r = K.ag(f, lo, hi, v); return np.asarray(r[0]), np.asarray(r[1])


BAS, DIS = parca(bas_f, (-4., -2.2, -2.2), (4.2, 2.2, 2.8), .14), parca(dis_f, (.6, -.7, -1.5), (3.8, .7, .8), .07)
K_, F_, UV_, C_ = [], [], [], []
def koy(P, F, uv, col): b = sum(len(k) for k in K_); K_.append(P); F_.extend([tuple(int(i) + b for i in f) for f in F]); UV_.append(uv); C_.append(col)


def yol(k):
    a = math.tau * k / 9 + .2; c, s = math.cos(a), math.sin(a); R = 12.5 + 3.5 * math.sin(k * 2.3); u = np.array([c, -.35 - .25 * abs(s), max(s, -.22)]); u = bir(u)
    P = [AG + (0, 3, 0), AG, AG + (c * 2.2, -5, s * 1.6), (c * R, 67 - 3 * math.sin(k * 1.9), 19 + s * R * .55), (c * R * 1.05 + 3 * s, 57 - 4 * math.cos(k * 1.3), 14.5 + s * 7 + 1.5 * math.sin(k * 3.1)), HD + u * 14 + (0, -1, 2.6), HD + u * 8.3, HD + u * 4.]
    P = [np.array(p, float) for p in P]; out = []
    for i in range(1, len(P) - 2):   # catmull-rom
        for t in np.linspace(0, 1, 24, endpoint=False): p0, p1, p2, p3 = P[i - 1:i + 3]; out.append(.5 * (2 * p1 + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (3 * p1 - p0 - 3 * p2 + p3) * t ** 3))
    out = np.array(out + [P[-2]]); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(out, axis=0), axis=1))]; q = np.linspace(0, L[-1], N); Q = np.stack([np.interp(q, L, out[:, j]) for j in range(3)], 1); t = q / L[-1]
    zarf = np.sin(np.pi * np.clip(t, 0, 1)) ** .8 * (1 - np.clip((t - .82) / .18, 0, 1)); w = t * math.tau * 2.4 + k * 1.7; T = np.gradient(Q, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; S = np.cross(T, (0, 0, 1.)); S /= np.linalg.norm(S, axis=1)[:, None] + 1e-6; H = np.cross(S, T)
    Q = Q + (S * np.cos(w)[:, None] + H * np.sin(w)[:, None]) * (1.9 * zarf)[:, None]; 
    for _ in range(14): Q[1:-1] = Q[1:-1] * .5 + (Q[:-2] + Q[2:]) * .25   # keskin donus kalmasin
    Q[:, 2] = np.maximum(Q[:, 2], 1.6); return Q, L[-1]


def ejder(k):
    Q, L = yol(k); T = np.gradient(Q, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; n = bir(np.cross(np.cross(T[0], (0, 0, 1.)), T[0])); UPS = []
    for i in range(N): n = bir(n - T[i] * (n @ T[i])); UPS.append(n)
    UPS = np.array(UPS); hedef = bir(np.array((0, 0, 1.)) - T[-1] * T[-1][2])   # boyna dogru sirt yukari doner
    for i in range(N): w = max(0, (i / (N - 1) - .55) / .45); UPS[i] = bir(UPS[i] * (1 - w) + hedef * w); UPS[i] = bir(UPS[i] - T[i] * (UPS[i] @ T[i]))
    S = np.cross(T, UPS); t = np.linspace(0, 1, N); r = .28 + .72 * np.clip(t / .35, 0, 1) ** .7; r = r * (1 - .18 * np.clip((t - .8) / .2, 0, 1)); M = 10; P = []; uv = []; col = []; F = []
    for i in range(N):
        for j in range(M + 1):
            a = math.tau * j / M; c, s = math.cos(a), math.sin(a); P.append(Q[i] + S[i] * c * r[i] + UPS[i] * s * r[i] * (1.12 if s > 0 else .92)); uv.append((j / M * 3., t[i] * .93)); col.append((0, k / 9, max(0, -s), 1))
    for i in range(N - 1):
        for j in range(M): a = i * (M + 1) + j; F.append((a, a + 1, a + M + 2, a + M + 1))
    koy(np.array(P), F, np.array(uv), np.array(col)); P = []; F = []; uv = []; col = []; ad = max(int(L / 1.25), 20)
    for q in range(ad):   # sirt yelesi: arkaya yatik dikenler
        x = .06 + .92 * q / ad; i = min(int(x * (N - 1)), N - 2); g = r[i]; o = Q[i] + UPS[i] * g * .95; b = len(P); P += [o + T[i] * .55 * g, o - T[i] * .55 * g, o - T[i] * 1.35 * g + UPS[i] * 1.15 * g, o + S[i] * .16 * g, o - S[i] * .16 * g]
        F += [(b, b + 3, b + 2), (b + 3, b + 1, b + 2), (b + 1, b + 4, b + 2), (b + 4, b, b + 2)]; uv += [(.75, t[i] * .93)] * 5; col += [(.12, k / 9, 0, 1)] * 5
    koy(np.array(P), F, np.array(uv), np.array(col)); o = Q[-1]; B = np.stack([T[-1], -S[-1], UPS[-1]]) * .92
    for (P, F), isik in ((BAS, 0.), (DIS, 1.)): koy(o + (P + (1.0, 0, -.1)) @ B, F, np.stack([P[:, 1] * .5 + .5, .93 + (P[:, 0] + 4) / 8.2 * .07], 1), np.tile((isik, k / 9, 0., 1.), (len(P), 1)))
    bz = []; F = []; uv = []; col = []   # biyik: burnun iki yanindan geriye kivrilan ince serit
    for s in (-1, 1):
        for i in range(15): x = i / 14; p = np.array((3.2 - 4.6 * x, s * (.4 + 2.2 * x ** .7), .1 + 1.1 * math.sin(x * 4.2) * (1 - .3 * x))); w = .10 * (1 - x) + .012; b = len(bz); bz += [p + (0, 0, w), p + (0, s * w, 0), p - (0, 0, w)]; uv += [(.5, .97)] * 3; col += [(.35, k / 9, 0, 1)] * 3; F += [(b - 3, b - 2, b + 1, b), (b - 2, b - 1, b + 2, b + 1), (b - 1, b - 3, b, b + 2)] if i else []
    koy(o + (np.array(bz) + (1.0, 0, -.1)) @ B, F, np.array(uv), np.array(col))


def orgu(ad):
    P, UVV, C = np.concatenate(K_), np.concatenate(UV_), np.concatenate(C_); me = bpy.data.meshes.new(ad); me.from_pydata(P.tolist(), [], F_); me.update(); li = np.array([l.vertex_index for l in me.loops]); u = me.uv_layers.new(name='UVMap'); u.data.foreach_set('uv', np.stack([UVV[li, 0], 1 - UVV[li, 1]], 1).ravel())
    c = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); c.data.foreach_set('color', C.ravel()); me.color_attributes.active_color = c; me.shade_smooth(); o = bpy.data.objects.new(ad, me); bpy.context.scene.collection.objects.link(o); m = bpy.data.materials.new('AK_ejder'); me.materials.append(m); return o


[ejder(k) for k in range(9)]; o1 = orgu('ejder'); bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=5, radius=2.5, location=HD); o2 = bpy.context.object; o2.name = o2.data.name = 'kure'; o2.data.shade_smooth(); o2.data.materials.append(bpy.data.materials['AK_ejder'])
for o in (o1, o2):   # yuz yonu disari
    bpy.context.view_layer.objects.active = o; bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.normals_make_consistent(inside=False); bpy.ops.object.mode_set(mode='OBJECT')
[o.select_set(True) for o in (o1, o2)]; print('EJDER ucgen', sum(len(p.vertices) - 2 for p in o1.data.polygons))
bpy.ops.export_scene.gltf(filepath=KOK + 'ak_ejder.glb', export_format='GLB', use_selection=True, export_yup=True, export_image_format='NONE', export_vertex_color='ACTIVE' if 'export_vertex_color' in bpy.ops.export_scene.gltf.get_rna_type().properties else 'MATERIAL', export_animations=False)
if not os.path.exists(KOK + 'ak_ejder.glb.import'): open(KOK + 'ak_ejder.glb.import', 'w', encoding='utf8', newline='\n').write(re.sub(r'_subresources=\{.*\}\n', '_subresources={}\n', re.sub(r'\nuid=.*|\npath=.*|\ndest_files=.*', '', open(KOK + 'ak_gedo.glb.import', encoding='utf8').read()).replace('ak_gedo', 'ak_ejder'), flags=re.S))
print('EJDER_OK')
A = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
if A:
    sc = bpy.context.scene; sc.render.engine = 'BLENDER_WORKBENCH'; sc.display.shading.light = 'STUDIO'; sc.display.shading.show_cavity = True; sc.render.resolution_x, sc.render.resolution_y = 1000, 600; o2.display_type = 'WIRE'; sc.display.shading.color_type = 'VERTEX' if 0 else 'SINGLE'; sc.display.shading.single_color = (.3, .5, .9)
    from mathutils import Vector as V
    for i, (k, h, f) in enumerate((((0, 20, 14), (0, 64, 13), 34), ((9, 44, 6), (0, 53, 5), 30))):
        c = bpy.data.cameras.new('c'); q = bpy.data.objects.new('c', c); sc.collection.objects.link(q); q.location = k; q.rotation_euler = (V(h) - V(k)).to_track_quat('-Z', 'Y').to_euler(); c.lens = f; sc.camera = q; sc.render.image_settings.file_format = 'JPEG'; sc.render.filepath = A[0].replace('.jpg', '_%d.jpg' % i); bpy.ops.render.render(write_still=True)
