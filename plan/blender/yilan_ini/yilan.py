"""Inin yilani (duz durur, kivrilma oyunda golgelendiricide) + Sesshin'in orgulu sakali. Ozgun tasarim.
blender -b --python yilan.py -- BAK_KLASORU  -> godot/assets/world_bl/yilan_ini/yi_yilan.glb, yi_sakal.glb"""
import sys, os, math; U = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, U)
import bpy
bpy.ops.wm.read_factory_settings(use_empty=True)
from mathutils import Vector as V
O = sys.argv[sys.argv.index('--') + 1]; D = 'D:/Naruto 3D Game/godot/assets/world_bl/yilan_ini/'
h = lambda s: tuple((int(s[i:i + 2], 16) / 255) ** 2.2 for i in (1, 3, 5)) + (1,)
SIRT, SIRTK, PAS, KEMIK, GOZ, KARA = (h(q) for q in ('#dcdad4', '#35234e', '#74192a', '#f0ede6', '#e0261c', '#0f0d0e'))
M = bpy.data.materials.new('YI_renk'); M.use_nodes = True; n = M.node_tree.nodes; a = n.new('ShaderNodeVertexColor'); a.layer_name = 'Col'; M.node_tree.links.new(a.outputs[0], n['Principled BSDF'].inputs['Base Color']); n['Principled BSDF'].inputs['Roughness'].default_value = .55


class P:
    def __init__(s): s.v, s.f, s.c = [], [], []
    def yuz(s, L, c): i = len(s.v); s.v += [tuple(p) for p in L]; s.f.append(tuple(range(i, i + len(L)))); s.c += [c] * len(L)
    def top(s, o, r, c, n=8):
        for i in range(n):
            for j in range(n // 2):
                q = [V((o[0] + r[0] * math.sin(b) * math.cos(t), o[1] + r[1] * math.sin(b) * math.sin(t), o[2] + r[2] * math.cos(b))) for t, b in ((math.tau * i / n, math.pi * j / (n // 2)), (math.tau * i / n, math.pi * (j + 1) / (n // 2)), (math.tau * (i + 1) / n, math.pi * (j + 1) / (n // 2)), (math.tau * (i + 1) / n, math.pi * j / (n // 2)))]; s.yuz(q, c)
    def nesne(s, ad):
        me = bpy.data.meshes.new(ad); me.from_pydata(s.v, [], s.f); c = me.color_attributes.new('Col', 'FLOAT_COLOR', 'CORNER'); c.data.foreach_set('color', [q for l in me.loops for q in s.c[l.vertex_index]]); me.color_attributes.active_color = c; me.materials.append(M)
        import bmesh
        b = bmesh.new(); b.from_mesh(me); bmesh.ops.remove_doubles(b, verts=b.verts, dist=.0004); bmesh.ops.dissolve_degenerate(b, edges=b.edges, dist=.0002); b.to_mesh(me); b.free()
        me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); o = bpy.data.objects.new(ad, me); bpy.context.scene.collection.objects.link(o); return o


def yilan():
    g = P(); L, N, K = 1.7, 96, 18
    def kes(t):   # t 0 bas .. 1 kuyruk: genislik, yukseklik
        if t < .02: r = .017 + t * 1.3
        elif t < .075: r = .043 + .012 * math.sin((t - .02) / .055 * math.pi)
        elif t < .12: r = .043 - .011 * math.sin((t - .075) / .045 * math.pi)
        else: r = .043 + .012 * math.sin((t - .12) / .88 * math.pi) - .05 * max(0, t - .62) ** 1.1
        r = max(r, .004); return r * (1.25 if t < .09 else 1.), r * (.72 if t < .09 else .92)
    def nok(t, a): w, q = kes(t); z = max(math.sin(a), -.62) * q; return V((w * math.cos(a), t * L - L / 2, z + q * .62))
    for i in range(N):
        t0, t1 = i / N, (i + 1) / N
        for k in range(K):
            a0, a1 = math.tau * k / K, math.tau * (k + 1) / K; s = math.sin((a0 + a1) / 2); u = abs(((a0 + a1) / 2 - math.pi / 2 + math.pi) % math.tau - math.pi) / 1.35
            m = abs((t0 * 13) % 1 - .5) * 2; e = .95 * (1 - m) - u; c = KEMIK if s < -.3 else (PAS if t0 > .1 and e > .16 else (KARA if t0 > .1 and e > -.02 else (SIRTK if (i // 2 + k) % 3 == 0 else SIRT)))   # sirtta ayrik baklavalar, koyu kenarli
            if s < -.3 and i % 2: c = tuple(x * .82 for x in c[:3]) + (1,)
            g.yuz([nok(t0, a0), nok(t1, a0), nok(t1, a1), nok(t0, a1)], c)   # yuz disari bakar
    for t, yon in ((0, 1), (1, -1)):   # burun ve kuyruk kapagi
        o = nok(t, 0); o = V((0, o.y - .006 * yon, kes(t)[1] * .62))
        for k in range(K): L_ = [o, nok(t, math.tau * (k + 1) / K), nok(t, math.tau * k / K)]; g.yuz(L_[::-1] if yon < 0 else L_, SIRTK)
    for s in (-1, 1): w, q = kes(.035); y = .035 * L - L / 2; g.top((s * w * .8, y, q * 1.15), (.0115, .014, .0125), GOZ); g.top((s * (w * .8 + .0085), y - .002, q * 1.18), (.004, .004, .010), KARA, 6)
    return g.nesne('yi_yilan')


def sakal():   # yuze oturan bıyik + uc boguMlu orgu; boy 0.24 m, ust ortasi (0,0,0), on = -Y
    g = P(); KIR, KIRK = h('#a9a79c'), h('#7f7d74')
    for s in (-1, 1):   # biyik ve cene kenari: ince tutamlar
        for i in range(5):
            x = s * (.006 + i * .0085); A, B = V((x, -.004 + abs(x) * .22, .026 - abs(x) * .1)), V((x * .75, -.002 + abs(x) * .3, -.026 + .3 * abs(x)))
            for d, c in ((.0045, KIR), (-.0045, KIRK)): g.yuz([A + V((-.005, 0, 0)), A + V((d, -.007, 0)), B], c); g.yuz([A + V((d, -.007, 0)), A + V((.005, 0, 0)), B], c)
    for b in range(3):   # uc tutamli gercek orgu: birbirinin ustunden gecen seritler
        ph = math.tau * b / 3; Q = []
        for i in range(43): t = i / 42; w = t * math.tau * 2.5 + ph; r = .0125 * (1 - .4 * t); Q.append((V((math.sin(w) * r, -.004 + math.sin(2 * w) * r * .55, -.004 - t * .186)), .0088 * (1 - .38 * t)))
        for (A, r0), (B, r1) in zip(Q, Q[1:]):
            for k in range(7): e = lambda C, r, k: C + V((r * math.cos(math.tau * k / 7), r * .8 * math.sin(math.tau * k / 7), 0)); g.yuz([e(A, r0, k), e(B, r1, k), e(B, r1, k + 1), e(A, r0, k + 1)], KIR if k % 3 else KIRK)
    g.top((0, -.004, -.196), (.0125, .0125, .009), h('#b06f3f'), 10)
    for s in (-1, 0, 1): A = V((s * .004, -.004, -.2)); g.yuz([A + V((-.006, 0, 0)), A + V((.006, 0, 0)), A + V((s * .008, -.002, -.045))], KIR); g.yuz([A + V((.006, .002, 0)), A + V((-.006, .002, 0)), A + V((s * .008, 0, -.045))], KIRK)
    return g.nesne('yi_sakal')


A = [yilan(), sakal()]
for o in A:
    for q in bpy.data.objects: q.select_set(q == o)
    bpy.ops.export_scene.gltf(filepath=D + o.name + '.glb', export_format='GLB', use_selection=True, export_apply=True, export_yup=True, export_vertex_color='ACTIVE', export_all_vertex_colors=False); print('CIKTI', o.name, sum(len(p.vertices) - 2 for p in o.data.polygons), [round(x, 3) for x in o.dimensions])
sc = bpy.context.scene; W = bpy.data.worlds.new('w'); sc.world = W; W.use_nodes = True; W.node_tree.nodes['Background'].inputs[0].default_value = (.35, .36, .38, 1); l = bpy.data.lights.new('s', 'SUN'); l.energy = 3; q = bpy.data.objects.new('s', l); q.rotation_euler = (.7, .3, .4); sc.collection.objects.link(q)
sc.render.engine = 'BLENDER_EEVEE_NEXT'; sc.eevee.taa_render_samples = 16; sc.view_settings.view_transform = 'Standard'; sc.render.resolution_x, sc.render.resolution_y = 900, 500; sc.render.image_settings.file_format = 'JPEG'; c = bpy.data.objects.new('c', bpy.data.cameras.new('c')); c.data.clip_start = .005; sc.collection.objects.link(c); sc.camera = c
for ad, gor, k, t in (('yilan', 0, (.75, -1.35, .7), (0, -.1, .02)), ('yilan_bas', 0, (.2, -1.12, .17), (0, -.76, .04)), ('sakal', 1, (.16, -.62, -.06), (0, 0, -.1))):
    for i, o in enumerate(A): o.hide_render = i != gor
    c.location = k; c.rotation_euler = (V(t) - V(k)).to_track_quat('-Z', 'Y').to_euler(); sc.render.filepath = '%s/%s.jpg' % (O, ad); bpy.ops.render.render(write_still=True)
for o in A: print('DISA_BAKAN', o.name, round(sum(1 for p in o.data.polygons if p.normal.dot(p.center - V((0, p.center.y, .03 if o == A[0] else p.center.z))) > 0) / len(o.data.polygons), 2))
print('YILAN_OK')
