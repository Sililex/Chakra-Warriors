"""Olum Ormani kulesinin ici: on eleme salonu (refs/arena/Chunin_Examination_Arena.png, refs/places/kule_salonu). 44 x 56 x 20 m; y = kapidan iceri, oyunda L(x, yukseklik, y).
Arkada alcak kursu + yarim daire cikinti, yerden cikan pullu kollu dev eller (muhur), iki yanda korkuluklu balkon + merdiven, arkada aksam isikli yuksek pencereler, eslesme tabelasi.
blender -b --python chunin_salonu.py"""
import sys, os, math, random, bpy, bmesh
U = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [U, os.path.join(U, "..")]
from mathutils import Vector as V, Matrix as M
import asset_kit as K, _cliff_kit as C
src = open(os.path.join(U, 'naruto_koprusu.py'), encoding='utf8').read(); exec(src[src.index('class P:'):src.index('def malz')])
K.reset(); n = 'int_chunin_hall'; r = K.root(n); p = P(r); W, D, H, BZ, BW = 22., 56., 20., 7.2, 5.; t_ = lambda a: K.mat_tex('ss_' + a, normal=False)
ze, du, ko, ki, te, kl, ca, tb = map(t_, ('zemin', 'duvar', 'koyu', 'kizil', 'ten', 'kol', 'cam', 'tabela')); de = K.mat('ss_demir', (.30, .22, .22)); ci = K.mat('ss_citir', (.20, .24, .22)); is_ = K.mat('ss_isik', (.95, .96, .88), emit=(.95, .96, .85)); ka = K.mat('ss_kapi', (.28, .30, .30))
yz = lambda m, Q, od: p.yuz(m, Q, od=od)
# zemin + kursu
yz(ze, [(-W, 0, 0), (W, 0, 0), (W, 41, 0), (-W, 41, 0)], 5.5); KY, KH, YR = 41., .8, 6.5; N = 24; yay = [(math.cos(math.pi * i / N) * YR, KY - math.sin(math.pi * i / N) * YR * .72) for i in range(N + 1)]
dz = K.mat_tex('ss_duz', 'ss_zemin', normal=False); c_ = lambda q: [((x / 22) % 1 * .0 + .06 + (x + 22) / 44 * .88, .06 + (y - 30) / 26 * .88) for x, y, _ in q]
def ust(Q): p.yuz(dz, Q, [(.04 + (x + W) / 44 * .92, .04 + (y - 34) / 22 * .92) for x, y, _ in Q])
ust([(-W, KY, KH), (W, KY, KH), (W, D, KH), (-W, D, KH)])
for a, b in zip(yay, yay[1:]): ust([(a[0], KY, KH), (b[0], KY, KH), (b[0], b[1], KH), (a[0], a[1], KH)]); yz(du, [(b[0], b[1], 0), (a[0], a[1], 0), (a[0], a[1], KH), (b[0], b[1], KH)], 9.); p.kutu(ci, ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, KH - .05), (math.hypot(a[0] - b[0], a[1] - b[1]) + .03, .12, .12), M.Rotation(math.atan2(b[1] - a[1], b[0] - a[0]), 3, 'Z'))
for s in (-1, 1): a, b = sorted((s * YR, s * W)); yz(du, [(a, KY, 0), (b, KY, 0), (b, KY, KH), (a, KY, KH)], 9.); p.kutu(ci, ((a + b) / 2, KY, KH - .05), (b - a, .12, .12))
p.carp((0, D / 2, -.5), (W * 2, D, 1.)); p.carp((0, (KY + D) / 2, KH / 2), (W * 2, D - KY, KH)); [p.carp((0, KY - YR * .72 * q / 2, KH / 2), (2 * YR * w, YR * .72 * q, KH)) for q, w in ((.35, .93), (.68, .73), (.94, .34))]
# yan duvarlar (aciklik yok), on duvar kapi bosluklu, arka duvar + pencereler, tavan
for s in (-1, 1): Q = [(s * W, 0, 0), (s * W, D, 0), (s * W, D, H), (s * W, 0, H)]; yz(du, Q if s < 0 else Q[::-1], 9.); p.carp((s * (W + .5), D / 2, H / 2), (1, D, H))
for a, b, z0 in ((-W, -2.6, 0), (2.6, W, 0), (-2.6, 2.6, 5.2)): yz(du, [(b, 0, z0), (a, 0, z0), (a, 0, H), (b, 0, H)], 9.)
p.carp((0, -.5, H / 2), (W * 2, 1, H)); p.kutu(ka, (0, -.12, 2.6), (5.2, .24, 5.2)); [p.kutu(de, (s * 1.3, .03, 2.6), (2.3, .12, 4.7)) for s in (-1, 1)]; [p.kutu(ki, (x, .1, 2.6 if z is None else z), b) for x, z, b in ((-2.75, None, (.35, .5, 5.5)), (2.75, None, (.35, .5, 5.5)), (0, 5.35, (5.9, .5, .4)))]; [p.kutu(ki, (s * .28, .14, 2.5), (.12, .12, 1.1)) for s in (-1, 1)]
PZ, PU = 10.4, 17.6; yz(ko, [(-W, D, 0), (W, D, 0), (W, D, PZ), (-W, D, PZ)], 12.); yz(ko, [(-W, D, PU), (W, D, PU), (W, D, H), (-W, D, H)], 12.); p.carp((0, D + .5, H / 2), (W * 2, 1, H)); p.yuz(ca, [(-W, D + .5, PZ), (W, D + .5, PZ), (W, D + .5, PU), (-W, D + .5, PU)], [(0, 0), (2, 0), (2, 1), (0, 1)])
for i in range(6): x = -W + 8.8 * i; p.kutu(ko, (x, D + .05, (PZ + PU) / 2), (.9, .9, PU - PZ))
for z, h in ((PZ, .9), (PU, .7), (PZ + 2.6, .28)): p.kutu(ko, (0, D + .05, z), (W * 2, .9 if h > .3 else .3, h))
yz(ko, [(-W, 0, H), (-W, D, H), (W, D, H), (W, 0, H)], 12.)
for i in range(6): y = 5 + i * 9.4; p.kutu(ko, (0, y, H - .7), (W * 2, .8, 1.4)); [p.kutu(is_, (x, y + 4.2, H - .55), (4.6, .55, .22)) or p.kutu(ci, (x, y + 4.2, H - .3), (5., .9, .34)) for x in (-9, 9)]
# balkonlar + korkuluk + merdiven
for s in (-1, 1):
    x = s * (W - BW / 2); y0, y1 = 13., 50.; p.kutu(ki, (x, (y0 + y1) / 2, BZ - .55), (BW, y1 - y0, 1.1)); yz(du, [(x - BW / 2, y0, BZ + .02), (x + BW / 2, y0, BZ + .02), (x + BW / 2, y1, BZ + .02), (x - BW / 2, y1, BZ + .02)], 9.); p.carp((x, (y0 + y1) / 2, BZ - .55), (BW, y1 - y0, 1.1)); e = s * (W - BW + .12)
    def kork(a, b):
        a, b = V(a), V(b); d = b - a; m = max(2, int(d.length / .62)); [p.kutu(de, (a + b) / 2 + V((0, 0, z)), (.09 if abs(d.y) > .1 else d.length, d.length if abs(d.y) > .1 else .09, .09), M.Rotation(math.atan2(d.z, d.y), 3, 'X') if abs(d.y) > .1 else None) for z in (1.12, .12)]
        for i in range(m + 1): p.kutu(de, a + d * i / m + V((0, 0, .6)), (.055, .055, 1.04))
    kork((e, y0, BZ), (e, y1, BZ)); kork((s * (W - BW), y1 - .05, BZ), (s * W, y1 - .05, BZ)); p.carp((e, (y0 + y1) / 2, BZ + .6), (.12, y1 - y0, 1.2)); p.carp((x, y1 - .05, BZ + .6), (BW, .12, 1.2))
    for y in (18, 28, 38, 48): p.kutu(ko, (s * (W - .5), y, BZ / 2 - .5), (1., 1., BZ - 1)); p.kutu(ki, (s * (W - 2.2), y, BZ - 1.5), (.4, .5, 3.6), M.Rotation(s * .95, 3, 'Y')); p.carp((s * (W - .5), y, BZ / 2), (1., 1., BZ))
    ns = 24; xs = s * (W - 1.5)   # merdiven: on kosede, y 1.4 -> 13
    for i in range(ns): y = 1.4 + 11.6 * (i + .5) / ns; z = BZ * (i + 1) / ns; p.kutu(du, (xs, y, z - .15), (3., 11.6 / ns + .05, .3), od=9.)
    for q in (-1.5, 1.5): p.kutu(ki, (xs + q, 7.2, BZ / 2 - .25), (.16, math.hypot(11.6, BZ), .55), M.Rotation(math.atan2(BZ, 11.6), 3, 'X'))
    kork((xs - s * 1.5, 1.4, .1), (xs - s * 1.5, 13, BZ)); p.carp((xs, 7.2, BZ / 2 - .16), (3., math.hypot(11.6, BZ) + .3, .3), (math.atan2(BZ, 11.6), 0, 0)); kork((s * (W - BW), y0 + .02, BZ), (s * (W - 3), y0 + .02, BZ)); p.carp((s * (W - 4), y0, BZ + .6), (2, .12, 1.2))
# eslesme tabelasi (arka duvarin saginda)
Q = [(12.2, D - .75, 3.6), (19.4, D - .75, 3.6), (19.4, D - .75, 8.1), (12.2, D - .75, 8.1)]; p.yuz(tb, Q, [(0, 0), (1, 0), (1, 1), (0, 1)]); p.kutu(ci, (15.8, D - .4, 5.85), (7.8, .68, 5.1))
p.bitir()


def boru(ad, m, A, Rr, seg=20, kes=48, od=3., kir=None):   # yumusak egri boyunca boru
    A = [V(a) for a in A]; cr = lambda t: (lambda i, f: (lambda a, b, c, d: .5 * ((2 * b) + (c - a) * f + (2 * a - 5 * b + 4 * c - d) * f * f + (3 * b - a - 3 * c + d) * f ** 3))(A[max(i - 1, 0)], A[i], A[min(i + 1, len(A) - 1)], A[min(i + 2, len(A) - 1)]))(min(int(t), len(A) - 2), t - min(int(t), len(A) - 2))
    rr = lambda t: (lambda i: Rr[i] + (Rr[i + 1] - Rr[i]) * (t - i))(min(int(t), len(A) - 2)); T = [(len(A) - 1) * i / kes for i in range(kes + 1)]; Pn = [cr(t) for t in T]; bm = bmesh.new(); u = bm.loops.layers.uv.new('UVMap'); G = []; y = V((0, 0, 1)); L_ = 0; U_ = []
    for i, q in enumerate(Pn):
        d = (Pn[min(i + 1, kes)] - Pn[max(i - 1, 0)]).normalized(); x = d.cross(y).normalized(); y = x.cross(d).normalized(); L_ += (q - Pn[i - 1]).length if i else 0; U_.append(L_); G.append((q, x, y, rr(T[i])))
    W_ = [[bm.verts.new(q + (x * math.cos(a) + y * math.sin(a)) * g) for a in [j * math.tau / seg for j in range(seg)]] for q, x, y, g in G]
    for i in range(kes):
        for j in range(seg):
            f = bm.faces.new([W_[a][b % seg] for a, b in ((i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j))])
            for l, (a, b) in zip(f.loops, ((i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j))): l[u].uv = (b / seg * 4, U_[a] / od)
    bm.faces.new(W_[-1]); bm.faces.new(W_[0][::-1]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); K.mesh_obj(r, ad, bm, m, smooth=True); return G, U_


kd = K.mat('ss_koldesen', (.17, .30, .27))
def kol(ad, A, Rr):
    G, U_ = boru(ad, kl, A, Rr); m = 9   # capraz ip deseni: iki yone sarilan kabarik cizgiler
    for yon in (-1, 1):
        for k in range(m):
            Q = []
            for (q, x, y, g), u in zip(G, U_): a = k * math.tau / m + yon * u * .42; Q.append(q + (x * math.cos(a) + y * math.sin(a)) * (g + .02))
            boru('%s_r%d_%d' % (ad, yon, k), kd, Q, [.11] * len(Q), 5, 60)
    q, x, y, g = G[-1]; d = (G[-1][0] - G[-3][0]).normalized(); boru(ad + '_m', kl, [q - d * .5, q - d * .1, q + d * .28], [g + .05, g + .3, g + .1], 20, 6)


kol('sol', [(-20.5, 55, 2.5), (-14.5, 52, 3.1), (-8.8, 49.5, 2.9), (-3.75, 48.9, 4.0)], [2.4, 2.5, 2.2, 1.75]); kol('sag', [(13.6, 56.5, 3.4), (14.4, 52, 3.2), (10.2, 49.2, 3.1), (5.1, 48.8, 4.0)], [2.3, 2.5, 2.2, 1.75])
# eller: animedeki kareden olculdu (100 px = 1 m; x saga, z yukari, -y izleyiciye). Koseli tas bloklar -> tek deri, kenarlarda asinmis acik ton
E_ = bmesh.new(); Y = 48.9
def blok(a, b, ac, g0, k0, g1, k1, tas=.3):   # a->b, ac yonunde genislik g, dik yonde kalinlik k
    a, b = V(a), V(b); d = (b - a).normalized(); ac = V(ac); ac = (ac - d * ac.dot(d)).normalized(); n_ = d.cross(ac); a = a - d * tas * g0; b = b + d * tas * g1; R_ = []
    for q, g, k in ((a, g0, k0), (a.lerp(b, .5), (g0 + g1) / 2, (k0 + k1) / 2 * .94), (b, g1, k1)): R_.append([E_.verts.new(q + ac * (x * g / 2) + n_ * (y * k / 2)) for x, y in ((-.62, -1), (.62, -1), (1, -.62), (1, .62), (.62, 1), (-.62, 1), (-1, .62), (-1, -.62))])
    for u_, v_ in zip(R_, R_[1:]):
        for i in range(8): E_.faces.new((u_[i], u_[(i + 1) % 8], v_[(i + 1) % 8], v_[i]))
    E_.faces.new(R_[0][::-1]); E_.faces.new(R_[-1])
def parmak(N_, ac, G_): [blok(V(a) + V((0, Y, 0)), V(b) + V((0, Y, 0)), ac, g0, g0 * .95, g1, g1 * .95, .22) for (a, b), (g0, g1) in zip(zip(N_, N_[1:]), zip(G_, G_[1:]))]
def yum(o, rx, ry, rz, don=0.): bmesh.ops.create_icosphere(E_, subdivisions=3, radius=1., matrix=M.Translation(V((0, Y, 0)) + V(o)) @ M.Rotation(don, 4, 'Y') @ M.Diagonal((rx, ry, rz, 1)))   # et dolgusu
# sol el: dik; isaret + orta yukari, yuzuk + serce one kivrilir ve otekinin uzerinden kavrar
yum((-3.55, 0, 3.6), 1.55, 1.45, 1.9, .15); yum((-3.2, 0, 5.4), 1.65, 1.3, 2.3, .25); yum((-2.35, 0, 7.6), 1.55, 1.15, 2.3, .22); blok((-3.1, Y, 5.2), (-2.0, Y + .05, 9.3), (1, 0, -.3), 2.8, 2.1, 2.5, 1.75, .1); yum((-1.9, -.75, 5.6), 1.0, .95, 2.1, .25)
parmak([(-2.55, .34, 9.2), (-2.2, .34, 12.2), (-1.95, .36, 14.2), (-1.8, .4, 15.5)], (1, 0, -.1), [1.22, 1.14, 1.06, .84]); parmak([(-1.6, -.1, 9.2), (-1.2, -.12, 12.6), (-.95, -.08, 14.9), (-.8, -.04, 16.3)], (1, 0, -.1), [1.26, 1.18, 1.08, .86])
parmak([(-1.75, -.65, 9.3), (.95, -1.2, 10.3), (1.95, -.35, 8.7), (1.5, .35, 7.8)], (.37, 0, -.93), [1.22, 1.2, 1.12, .95]); parmak([(-1.4, -.8, 8.1), (1.4, -1.3, 9.15), (2.3, -.5, 7.7), (1.7, .3, 7.1)], (.37, 0, -.93), [1.2, 1.16, 1.08, .9])
# sag el: yumruk altta; elin sirti sagdan gelir, parmaklar sol asagi iner, icine kivrilir; isaret + orta sol elin avucunda
yum((5.2, -.1, 3.9), 1.7, 1.45, 1.5, .6); yum((4.5, -.2, 4.8), 2.1, 1.35, 1.6, .9); yum((3.5, -.35, 5.9), 2.0, 1.3, 1.55, .9); blok((4.5, Y - .25, 4.6), (2.6, Y - .5, 6.95), (.8, 0, .6), 2.8, 2.1, 2.5, 2.0, .12); yum((2.6, -.5, 5.0), 1.9, 1.2, 1.5, .5)
parmak([(2.2, -1.0, 7.3), (-.4, -1.6, 5.85), (.35, -1.55, 3.85), (1.5, -.9, 4.2)], (.55, 0, -.83), [1.46, 1.42, 1.26, 1.05]); parmak([(2.95, -1.1, 6.1), (.6, -1.8, 4.66), (1.5, -1.7, 3.0), (2.7, -1.25, 3.75)], (.55, 0, -.83), [1.44, 1.4, 1.24, 1.05])
parmak([(2.3, .1, 7.5), (-.2, .25, 8.2), (-1.6, .3, 8.4)], (0, .3, 1), [1.35, 1.3, 1.1]); yum((.6, .2, 6.6), 1.6, 1.0, 1.5); parmak([(-.9, -1.0, 4.6), (-.45, -1.35, 3.7)], (1, 0, 0), [.85, .7])
bmesh.ops.recalc_face_normals(E_, faces=E_.faces); me = bpy.data.meshes.new('el'); E_.to_mesh(me); E_.free(); o = bpy.data.objects.new('el', me); K._link(o, r); m_ = o.modifiers.new('v', 'REMESH'); m_.mode = 'VOXEL'; m_.voxel_size = .08; m_ = o.modifiers.new('s', 'SMOOTH'); m_.factor = .5; m_.iterations = 22
ev = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = bpy.data.meshes.new_from_object(ev); bpy.data.objects.remove(o); bm = bmesh.new(); bm.from_mesh(me); bm.normal_update(); bm.verts.ensure_lookup_table()
kv = [0.] * len(bm.verts)
for v in bm.verts: q = [e.other_vert(v).co for e in v.link_edges]; kv[v.index] = (v.co - sum(q, V()) / len(q)).dot(v.normal)
for _ in range(5): kv = [(kv[v.index] + sum(kv[e.other_vert(v).index] for e in v.link_edges)) / (1 + len(v.link_edges)) for v in bm.verts]
bm.to_mesh(me); me.attributes.new('kv', 'FLOAT', 'POINT').data.foreach_set('value', kv); o = bpy.data.objects.new('el', me); K._link(o, r); m_ = o.modifiers.new('d', 'DECIMATE'); m_.ratio = .22; ev = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = bpy.data.meshes.new_from_object(ev); bpy.data.objects.remove(o)
bm = bmesh.new(); bm.from_mesh(me); kl_ = bm.verts.layers.float.get('kv'); u = bm.loops.layers.uv.new('UVMap'); bm.normal_update(); from mathutils import noise as ns_
for f in bm.faces:   # doku ikiye bolunur: sol yari tas, sag yari asinmis kenar tonu
    k = max(range(3), key=lambda i: abs(f.normal[i])); ij = [(1, 2), (0, 2), (0, 1)][k]; f.smooth = True
    for l in f.loops: q_ = l.vert[kl_]; w = .42 + max(-.42, q_ * 150) if q_ < 0 else .42 + max(0, min(.58, q_ * 190 - .30 + .30 * ns_.noise(l.vert.co * .9))); l[u].uv = (.04 + .92 * w, l.vert.co.z / 8 + l.vert.co[ij[0]] * .13)
K.mesh_obj(r, 'eller', bm, te, smooth=True)
for a, b, c in (((-17.5, 53.5, 2.8), (8, 4.6, 5.4), .45), ((-10, 50, 3.2), (9, 4.4, 5), .4), ((14, 53, 3.2), (4.8, 7, 5.4), 0), ((9.5, 49.2, 3.6), (8, 4.2, 5), 0), ((0, 48.2, 6.2), (7.4, 3.4, 8), 0), ((-1.6, 48.9, 12.8), (2.2, 1.6, 7), 0)): p.carp(a, b, (0, 0, -c))
C.finish(r, n, views=((20, 10), (-25, 25), (60, 12)))
for q in list(bpy.data.objects):
    if q.type == 'MESH' and q.parent != r and q.name not in [c.name for c in r.children_recursive]: q.hide_render = True
# oyundaki goz: salonun icinden iki kare
s = bpy.context.scene; s.render.resolution_x, s.render.resolution_y = 1280, 720
for q in r.children_recursive:
    if q.name.endswith('colonly'): q.hide_render = True
for x, y, z, e in ((0, 30, 15, 260), (0, 46, 14, 220), (-12, 15, 15, 200), (12, 15, 15, 200)): l = bpy.data.lights.new('l', 'POINT'); l.energy = e * 18; l.shadow_soft_size = 3; l.color = (.9, .95, .9); q = bpy.data.objects.new('l', l); q.location = (x, y, z); s.collection.objects.link(q)
cm = bpy.data.cameras.new('ic'); cm.lens = 24; cm.clip_end = 300; co = bpy.data.objects.new('ic', cm); s.collection.objects.link(co); s.camera = co
for i, (a, b) in enumerate((((-20, 20, 13), (2, 46, 3)), ((0, 18, 2.2), (0, 50, 6.5)), ((8, 44, 5), (-6, 4, 4)), ((1, 37, 6), (0, 49, 7.5)))): co.location = a; co.rotation_euler = (V(b) - V(a)).to_track_quat('-Z', 'Y').to_euler(); s.render.filepath = 'D:/Naruto 3D Game/_tmp/kopru/ss_%d.png' % i; bpy.ops.render.render(write_still=True)
print('SALON_OK')
