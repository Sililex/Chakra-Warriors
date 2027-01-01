"""Buyuk Naruto Koprusu (refs/places/naruto_koprusu): 16 m genis soluk beton doseme, sik dikmeli soluk korkuluk, alti basik kemerli ayaklar, iki uctan karaya inen rampa, turuncu kiremitli kapi, iki mezar.
Parca boyu 29.5 m, x boyunca; doseme ustu z=0. gnk_a duz, gnk_b su birikintili, gnk_c dovus yeri (kirik korkuluk, moloz, igneler), gnk_d insaat kalintisi, gnk_rampa (x=0 ustte, -x'e 58 m iner), gnk_kapi, gnk_mezar.
blender -b --python naruto_koprusu.py -- [parca...]"""
import sys, os, math, random
U = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [U, os.path.join(U, "..")]
import bpy, bmesh
from mathutils import Vector as V, Matrix as M
import asset_kit as K, _cliff_kit as C
L, HW, DY = 29.5, 8., 26.
R = random.Random(4)


class P:   # malzeme basina tek orgu
    def __init__(s, root): s.r, s.b, s.c = root, {}, 0
    def bm(s, m):
        if m not in s.b: b = bmesh.new(); s.b[m] = (b, b.loops.layers.uv.new("UVMap"))
        return s.b[m]
    def yuz(s, m, Q, uv=None, od=6.):
        b, u = s.bm(m); Q = [V(q) for q in Q]; f = b.faces.new([b.verts.new(q) for q in Q]); n = (Q[1] - Q[0]).cross(Q[2] - Q[0]); k = max(range(3), key=lambda i: abs(n[i])); ij = [(1, 2), (0, 2), (0, 1)][k]
        for i, l in enumerate(f.loops): l[u].uv = uv[i] if uv else (Q[i][ij[0]] / od, Q[i][ij[1]] / od)
        return f
    def kutu(s, m, o, b, rot=None, od=6., ust=None):
        x, y, z = [t / 2 for t in b]; T = (lambda p: V(o) + rot @ V(p)) if rot else (lambda p: V(o) + V(p))
        for Q in (((-x, -y, -z), (x, -y, -z), (x, -y, z), (-x, -y, z)), ((x, y, -z), (-x, y, -z), (-x, y, z), (x, y, z)), ((-x, y, -z), (-x, -y, -z), (-x, -y, z), (-x, y, z)), ((x, -y, -z), (x, y, -z), (x, y, z), (x, -y, z)), ((-x, -y, z), (x, -y, z), (x, y, z), (-x, y, z)), ((-x, y, -z), (x, y, -z), (x, -y, -z), (-x, -y, -z))): s.yuz(m, [T(q) for q in Q], od=od)
    def cark(s, m, a, b, r, n=10, r2=None):   # a'dan b'ye silindir
        a, b = V(a), V(b); d = (b - a).normalized(); q = d.to_track_quat('Z', 'Y').to_matrix(); r2 = r if r2 is None else r2; h = [(math.cos(i * 2 * math.pi / n), math.sin(i * 2 * math.pi / n)) for i in range(n)]
        A = [a + q @ V((c * r, t * r, 0)) for c, t in h]; B_ = [b + q @ V((c * r2, t * r2, 0)) for c, t in h]
        for i in range(n): j = (i + 1) % n; s.yuz(m, [A[i], A[j], B_[j], B_[i]], [(i / n * 2, 0), ((i + 1) / n * 2, 0), ((i + 1) / n * 2, (b - a).length), (i / n * 2, (b - a).length)])
        s.yuz(m, A[::-1]); r2 > .02 and s.yuz(m, B_)
    def carp(s, o, b, rot=(0, 0, 0)): s.c += 1; K.box(s.r, "c%d-colonly" % s.c, o, b, None, rot=rot)
    def bitir(s):
        for i, (m, (b, u)) in enumerate(s.b.items()): K.mesh_obj(s.r, "p%d" % i, b, m)


def malz(): return dict(bt=K.mat_tex("gnk_beton", normal=False), kor=K.mat("gnk_korkuluk", (.84, .88, .87)), ah=K.mat("gnk_ahsap", (.52, .36, .25)), ahk=K.mat("gnk_ahsapk", (.34, .23, .17)), ki=K.mat("gnk_kiremit", (.80, .42, .22)), kik=K.mat("gnk_kiremitk", (.62, .30, .16)), de=K.mat("gnk_demir", (.36, .39, .42)), ip=K.mat("gnk_ip", (.78, .68, .48)))


def korkuluk(p, A, y, x0, x1, egri=lambda x: 0., bos=()):   # alcak beton etek + sik dikme + iki yatay
    n = int(round((x1 - x0) / .42)); e = (x1 - x0) / n
    def dol(x): return any(a < x < b for a, b in bos)
    def serit(m, z0, z1, k, boslu):
        adim = [x0 + (x1 - x0) * i / 24 for i in range(25)]
        if boslu: adim = sorted(set(adim + [t for q in bos for t in q]))
        for a, b in zip(adim, adim[1:]):
            if boslu and dol((a + b) / 2): continue
            za, zb = egri(a), egri(b)
            for Q in (((a, y - k, za + z0), (b, y - k, zb + z0), (b, y - k, zb + z1), (a, y - k, za + z1)), ((b, y + k, zb + z0), (a, y + k, za + z0), (a, y + k, za + z1), (b, y + k, zb + z1)), ((a, y - k, za + z1), (b, y - k, zb + z1), (b, y + k, zb + z1), (a, y + k, za + z1)), ((b, y - k, zb + z0), (a, y - k, za + z0), (a, y + k, za + z0), (b, y + k, zb + z0))): p.yuz(m, Q)
    serit(A['bt'], -.9, .34, .26, False); serit(A['kor'], .44, .54, .07, True); serit(A['kor'], 1.12, 1.28, .12, True)
    for i in range(n):
        x = x0 + (i + .5) * e; z = egri(x)
        if dol(x):
            if R.random() < .4: p.kutu(A['kor'], (x, y, z + .34 + .12), (.1, .1, R.uniform(.2, .5)), M.Rotation(R.uniform(-.5, .5), 3, 'X'))
            continue
        kalin = i % 12 == 0; p.kutu(A['bt'] if kalin else A['kor'], (x, y, z + (.82 if kalin else .78)), (.36, .36, 1.16) if kalin else (.11, .11, .72))


def parca(p, A, t):
    z = K.mat_tex("gnk_" + {'d': 'a'}.get(t, t), normal=False); h = L / 2
    p.yuz(z, [(-h, -HW, 0), (h, -HW, 0), (h, HW, 0), (-h, HW, 0)], [(0, 0), (1, 0), (1, 1), (0, 1)])
    bos = ((1.2, 6.4),) if t == 'c' else (); korkuluk(p, A, -HW + .26, -h, h); korkuluk(p, A, HW - .26, -h, h, bos=bos)
    # govde yani: iki basik kemer; ayaklar x=0 ve uclarda
    n = 14
    for s in (-1, 1):
        y = s * (HW - .1)
        for k in (-1, 1):
            X = [k * (1.1 + (h - 2.2) * i / n) for i in range(n + 1)]; Z = [-1.15 - 2.7 * abs(2 * i / n - 1) ** 2.4 for i in range(n + 1)]
            for i in range(n):
                Q = [(X[i], y, Z[i]), (X[i + 1], y, Z[i + 1]), (X[i + 1], y, -.5), (X[i], y, -.5)]; p.yuz(A['bt'], Q if (s * k < 0) else Q[::-1])
                if s == 1: Q = [(X[i], -HW + .1, Z[i]), (X[i], HW - .1, Z[i]), (X[i + 1], HW - .1, Z[i + 1]), (X[i + 1], -HW + .1, Z[i + 1])]; p.yuz(A['bt'], Q if k > 0 else Q[::-1])
    for x, g in ((0, 2.2), (-h + .55, 1.1), (h - .55, 1.1)):
        p.kutu(A['bt'], (x, 0, -.5 - DY / 2), (g, HW * 2 - 1.2, DY)); p.kutu(A['bt'], (x, 0, -4.1), (g + .0, HW * 2 - .5, .7)); p.kutu(A['bt'], (x, 0, -12.2), (g + (.9 if x == 0 else 0), HW * 2 + .3, 3.2)); p.carp((x, 0, -.5 - DY / 2), (g, HW * 2 - 1.2, DY))
    p.carp((0, 0, -.6), (L, HW * 2, 1.2)); p.carp((0, -HW + .26, .6), (L, .5, 1.3))
    for a, b in (((-h, h),) if not bos else ((-h, 1.2), (6.4, h))): p.carp(((a + b) / 2, HW - .26, .6), (b - a, .5, 1.3))
    if t == 'c':
        for i in range(17):   # kopan korkuluktan ve dosemeden molozlar
            g = R.uniform(.12, .55); x, y = R.gauss(3.6, 1.9), HW - .8 - abs(R.gauss(0, 1.6)); p.kutu(A['bt'], (x, y, g * .28), (g * R.uniform(.8, 1.7), g, g * .7), M.Rotation(R.uniform(0, 6), 3, 'Z') @ M.Rotation(R.uniform(-.4, .4), 3, 'X'), 2.)
        for i in range(5): x = R.uniform(.5, 7); p.kutu(A['kor'], (x, HW - 1.2 - R.random() * 1.6, .08), (R.uniform(.6, 1.6), .1, .12), M.Rotation(R.uniform(-.9, .9), 3, 'Z'))
        for i in range(30):   # buz aynalarin ortasina yagan igneler: yere sapli
            a, r = R.uniform(0, 6.28), R.uniform(.3, 3.4); o = V((L / 2 - 8.5 + math.cos(a) * r, -math.sin(a) * r, 0)); p.cark(A['de'], o, o + V((R.uniform(-.14, .14), R.uniform(-.14, .14), .34)), .011, 5, .006)
    if t == 'd':
        for i in range(4):
            for j in range(6 - i): p.kutu(A['ah'], (-6 + R.uniform(-.15, .15), 4.4 + j * .36 + i * .18, .16 + i * .2), (5.2, .32, .17), M.Rotation(R.uniform(-.015, .015), 3, 'Z'))
        for x in (-7.8, -4.2): p.kutu(A['ahk'], (x, 5.3, .04), (.2, 2.6, .12))
        p.carp((-6, 5.3, .4), (5.2, 2.2, .9))
        for x, y in ((1.4, 5.9), (2.2, 6.3), (1.9, 5.2)):
            p.cark(A['ah'], (x, y, 0), (x, y, .5), .30, 12, .35); p.cark(A['ah'], (x, y, .5), (x, y, 1.), .35, 12, .30); [p.cark(A['de'], (x, y, z_), (x, y, z_ + .07), .345, 12) for z_ in (.2, .72)]; p.carp((x, y, .5), (.62, .62, 1.))
        a = V((7.6, 4.2, 4.6))   # uc ayakli vinc: son tas blok hala asili
        for q in range(3): w = q * 2.094 + .4; p.cark(A['ahk'], (a.x + math.cos(w) * 2., a.y + math.sin(w) * 2., 0), a + V((0, 0, .25)), .09, 8)
        p.cark(A['ip'], a, (a.x, a.y, 1.75), .03, 6); p.kutu(A['bt'], (a.x, a.y, 1.2), (1.3, .9, .9), M.Rotation(.4, 3, 'Z'), 3.); [p.kutu(A['ip'], (a.x, a.y, 1.2), b, M.Rotation(.4, 3, 'Z')) for b in ((.07, .96, .96), (1.36, .07, .96))]
        for i in range(5): p.cark(A['ip'], (4.6, 6.2, .05 + i * .09), (4.6, 6.2, .13 + i * .09), .42 - (i % 2) * .03, 14)


def rampa(p, A):
    z = K.mat_tex("gnk_b", normal=False); B, D = 58., 9.6; f = lambda x: -D * (lambda t: t * t * (3 - 2 * t) * .35 + t * .65)(min(1, max(0, -x / B))); n = 20; X = [-B * i / n for i in range(n + 1)]
    for a, b in zip(X, X[1:]):
        p.yuz(z, [(b, -HW, f(b)), (a, -HW, f(a)), (a, HW, f(a)), (b, HW, f(b))], [(b / L, 0), (a / L, 0), (a / L, 1), (b / L, 1)])
        for s in (-1, 1): Q = [(b, s * (HW - .1), f(b) - 9), (a, s * (HW - .1), f(a) - 14), (a, s * (HW - .1), f(a) - .3), (b, s * (HW - .1), f(b) - .3)]; p.yuz(A['bt'], Q if s < 0 else Q[::-1])
        l = math.hypot(a - b, f(a) - f(b)); e = math.atan2(f(a) - f(b), a - b); p.carp(((a + b) / 2, 0, (f(a) + f(b)) / 2 - .6), (l + .05, HW * 2, 1.2), (0, -e, 0)); [p.carp(((a + b) / 2, s * (HW - .26), (f(a) + f(b)) / 2 + .5), (l + .05, .5, 1.5), (0, -e, 0)) for s in (-1, 1)]
    for s in (-1, 1): korkuluk(p, A, s * (HW - .26), -B, 0, f); p.kutu(A['bt'], (-B + .5, s * (HW - .2), f(-B) + .9), (1.5, 1.5, 3.4)); p.kutu(A['bt'], (-B + .5, s * (HW - .2), f(-B) + 2.75), (1.9, 1.9, .36)); p.carp((-B + .5, s * (HW - .2), f(-B) + .9), (1.5, 1.5, 3.8)); p.carp((-29, s * (HW - .6), -10), (58, .9, 9.))
    p.yuz(A['bt'], [(0, -HW, -24), (0, HW, -24), (0, HW, -.3), (0, -HW, -.3)])


def cati(p, A, bx, by, z0, h, kal=.16):   # dort yana egimli, kosesi kalkik kiremitli cati
    n = 8; mh = max(0, by - bx) ; s_ = lambda t: (1 - t) ** 1.45 * h
    for yan in range(4):
        uz = yan % 2; W_ = by if not uz else bx; D_ = bx if not uz else by; q = M.Rotation(yan * math.pi / 2, 3, 'Z'); m = int(W_ * 2 / .5)
        def nok(u, t):   # t 0 mahya, 1 sacak
            w = (mh if not uz else 0.) + (W_ - (mh if not uz else 0.)) * t; d = D_ * t + (mh * (1 - t) if uz else 0.); return q @ V((d, u * w, z0 + s_(t) + .55 * abs(u) ** 5 * t ** 3))
        for i in range(m):
            u0, u1 = -1 + 2 * i / m, -1 + 2 * (i + 1) / m
            for j in range(n): p.yuz(A['ki'] if i % 2 else A['kik'], [nok(u0, (j + 1) / n), nok(u1, (j + 1) / n), nok(u1, j / n), nok(u0, j / n)])
            a, b = nok(u0, 1), nok(u1, 1); k = V((0, 0, .26)); p.yuz(A['ahk'], [a - k, b - k, b, a])
            c = [nok(u, .25) - V((0, 0, .5 + s_(.25) * .0)) for u in (u0, u1)]; p.yuz(A['ahk'], [b - k, a - k, V((a.x * .3, a.y * .6, z0 + .1)), V((b.x * .3, b.y * .6, z0 + .1))])
    p.cark(A['ahk'], (0, -mh - .3, z0 + h + .05), (0, mh + .3, z0 + h + .05), .2, 8)


def kapi(p, A):
    for s in (-1, 1):
        y = s * (HW - .5); p.kutu(A['bt'], (0, y, .6), (3., 2., 1.9)); p.carp((0, y, .6), (3., 2., 1.9))
        for x in (-.95, .95): p.kutu(A['ah'], (x, y, 4.6), (.62, .62, 6.4)); p.kutu(A['ahk'], (x, y, 1.7), (.8, .8, .4)); p.carp((x, y, 4.6), (.62, .62, 6.4))
        p.kutu(A['ah'], (0, y, 5.2), (2.8, .3, .34)); p.kutu(A['ah'], (0, y, 2.9), (2.4, .26, .3))
        for e in (-1, 1): p.kutu(A['ahk'], (e * .95, y - s * .85, 6.95), (.26, 2., .26), M.Rotation(-s * .75, 3, 'X'))
    for x in (-.95, .95): p.kutu(A['ah'], (x, 0, 7.7), (.5, HW * 2 + 1.2, .6)); p.kutu(A['ah'], (x, 0, 6.5), (.3, HW * 2 - 1, .34))
    for i in range(13): p.kutu(A['ahk'], (0, -HW + i * HW / 6, 8.12), (3.4, .24, .26))
    cati(p, A, 3.3, HW + 2.2, 8.4, 2.5); p.kutu(A['ah'], (0, 0, 10.75), (1.6, 7.2, 1.5)); cati(p, A, 2., 5., 11.4, 1.8)
    tb = K.mat_tex("gnk_tabela", normal=False)
    for s in (-1, 1): x = s * 1.32; Q = [(x, s * -2.4, 6.45), (x, s * 2.4, 6.45), (x, s * 2.4, 7.95), (x, s * -2.4, 7.95)]; p.yuz(tb, Q, [(0, 0), (1, 0), (1, 1), (0, 1)]); p.kutu(A['ahk'], (s * 1.24, 0, 7.2), (.12, 5.05, 1.7))
    fr = K.mat("gnk_fener", (.98, .88, .62), emit=(1., .72, .34))
    for s in (-1, 1):
        for x in (-.95, .95): o = V((x, s * (HW - 2.4), 5.55)); p.cark(A['ahk'], o + V((0, 0, .34)), o + V((0, 0, .95)), .02, 5); p.cark(fr, o - V((0, 0, .34)), o, .2, 10, .28); p.cark(fr, o, o + V((0, 0, .34)), .28, 10, .2); p.cark(A['ahk'], o + V((0, 0, .33)), o + V((0, 0, .4)), .22, 10); p.cark(A['ahk'], o - V((0, 0, .4)), o - V((0, 0, .33)), .22, 10)


def mezar(p, A):
    to, ta, ci, ku = K.mat("gnk_toprak", (.50, .38, .26)), K.mat("gnk_tas", (.62, .62, .58)), K.mat("gnk_cicek", (.95, .93, .88)), K.mat("gnk_kumas", (.80, .80, .78)); ye = K.mat("gnk_yaprak", (.34, .50, .26))
    for k, x in enumerate((-1.25, 1.25)):
        h = [(math.cos(i * math.pi / 8), math.sin(i * math.pi / 8)) for i in range(16)]; hal = [(1.0, -.3), (.96, .02), (.74, .22), (.36, .33)]
        for (r0, z0), (r1, z1) in zip(hal, hal[1:]):
            for i in range(16): a, b = h[i], h[(i + 1) % 16]; p.yuz(to, [(x + a[0] * .85 * r0, a[1] * 1.45 * r0, z0), (x + b[0] * .85 * r0, b[1] * 1.45 * r0, z0), (x + b[0] * .85 * r1, b[1] * 1.45 * r1, z1), (x + a[0] * .85 * r1, a[1] * 1.45 * r1, z1)])
        p.yuz(to, [(x + a[0] * .85 * .36, a[1] * 1.45 * .36, .33) for a in h])
        for i in range(13): a = i / 13 * 6.28; g = R.uniform(.14, .26); p.kutu(ta, (x + math.cos(a) * .92, math.sin(a) * 1.52, .05), (g, g * 1.3, g), M.Rotation(a, 3, 'Z') @ M.Rotation(R.uniform(-.3, .3), 3, 'X'))
        e = (.05, -.07)[k]; q = M.Rotation(e, 3, 'Y'); p.cark(A['ah'], (x, 1.15, -.4), V((x, 1.15, 0)) + q @ V((0, 0, 2.15 - k * .25)), .085, 8); c = V((x, 1.15, 0)) + q @ V((0, 0, 1.55 - k * .2)); p.cark(A['ah'], c - q @ V((.62, .09, .03)), c + q @ V((.62, -.09, .05)), .07, 8); [p.cark(A['ip'], c + V((0, -.02, t)) - V((.11, 0, .05)), c + V((0, -.02, t)) + V((.11, 0, .05)), .1, 8) for t in (-.06, .05)]
        for i in range(9): a, r = R.uniform(0, 6.28), R.uniform(.05, .34); o = V((x + math.cos(a) * r, -.85 + math.sin(a) * r * .7, .26)); p.cark(ye, o - V((0, 0, .1)), o + V((0, 0, .13)), .012, 5); [p.kutu(ci, o + V((math.cos(w) * .045, math.sin(w) * .045, .15)), (.075, .04, .02), M.Rotation(w, 3, 'Z') @ M.Rotation(-.4, 3, 'Y')) for w in [t * 1.2566 for t in range(5)]]
    for s_ in (-.16, .16): p.cark(ta, (-1.25 + s_, -1.2, .16), (-1.25 + s_, -1.2, .2), .12, 10)
    p.carp((-1.25, 1.15, .9), (.3, .3, 2.2)); p.carp((1.25, 1.15, .8), (.3, .3, 2.)); p.carp((-2.45, .35, 1.2), (.45, .25, 2.6))
    w = os.path.join(K.ROOT_DIR, "godot/assets/weapons_bl/kubikiribocho.glb"); on = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=w); yeni = [o for o in bpy.data.objects if o not in on and o.type == 'MESH']; bpy.context.view_layer.update()
    T = [o.matrix_world @ V(c) for o in yeni for c in o.bound_box]; lo, hi = [V([f(t[i] for t in T) for i in range(3)]) for f in (min, max)]; print('KILIC', lo, hi, [(o.name, [m.name for m in o.data.materials]) for o in yeni]); return yeni, lo, hi


def kilic(root, yeni, lo, hi):   # dev kilic mezarin yanina, ucu topraga sapli
    b = hi - lo; k = max(range(3), key=lambda i: b[i]); uz = V([1. if i == k else 0. for i in range(3)]); q = uz.rotation_difference(V((0, 0, 1))).to_matrix().to_4x4(); ters = float(os.environ.get('KTERS', '0')); o0 = (lo + hi) / 2; s = 2.75 / b[k]
    X = M.Translation((-2.45, .35, 2.75 / 2 - .62)) @ M.Rotation(-.16, 4, 'Y') @ M.Rotation(.12, 4, 'X') @ M.Rotation(math.pi * ters, 4, 'X') @ M.Rotation(float(os.environ.get('KDON', '0')), 4, 'Z') @ q @ M.Scale(s, 4) @ M.Translation(-o0)
    for o in yeni: o.data.transform(X @ o.matrix_world); o.matrix_world = M.Identity(4); [c.objects.unlink(o) for c in list(o.users_collection)]; o.parent = None; K._link(o, root)


for ad in (sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []) or ["a", "b", "c", "d", "rampa", "kapi", "mezar"]:
    K.reset(); R.seed(hash(ad) % 1 + len(ad) * 7 + ord(ad[0])); n = "gnk_" + ad; r = K.root(n); p = P(r); A = malz(); kl = None
    if ad in 'abcd': parca(p, A, ad)
    elif ad == 'rampa': rampa(p, A)
    elif ad == 'kapi': kapi(p, A)
    else: kl = mezar(p, A)
    p.bitir()
    if kl: kilic(r, *kl)
    C.finish(r, n, views=((28, 22), (200, 30), (90, 12)) if ad != 'mezar' else ((15, 14), (-40, 20), (150, 18)))
print("GNK_OK")
