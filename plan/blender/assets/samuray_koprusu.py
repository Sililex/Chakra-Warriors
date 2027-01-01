"""Samuray Koprusu (Demir Ulkesi kiyisi; refs/places/samuray_koprusu, bolum 208): bogazi baraj gibi kapatan mavi-gri tas orgu govde, korkuluklu yol,
balik sirti desenli yuvarlak kuleler, bir ucta ustunde kinli tas kilic ve sarkan agirliklar olan 侍 kapisi.
Yikilabilsin diye bolum bolum: sk_govde (24 m, x boyunca), sk_govde_y (kopmus hali), sk_kule, sk_kapi. Doseme ustu z=0.
blender -b --python samuray_koprusu.py -- [parca...]"""
import sys, os, math, random, bpy, bmesh
U = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [U, os.path.join(U, "..")]
from mathutils import Vector as V, Matrix as M, noise
import asset_kit as K, _cliff_kit as C
src = open(os.path.join(U, 'naruto_koprusu.py'), encoding='utf8').read(); exec(src[src.index('class P:'):src.index('def malz')])   # ayni orgu yazici
L, HW, H = 24., 7.5, 78.; R = random.Random(9)


def yari(z): return HW + .055 * max(0, -z)   # govde asagi dogru kalinlasir


def dok(): return dict(du=K.mat_tex('sk_duvar', normal=False), do=K.mat_tex('sk_doseme', normal=False), ku=K.mat_tex('sk_kule', normal=False), ya=K.mat_tex('sk_yazi', normal=False), dm=K.mat('sk_demir', (.30, .35, .38)), ip=K.mat('sk_tas_acik', (.62, .72, .74)))


def govde(p, A, kirik=False):
    h = L / 2; n = 24 if kirik else 1; S = []
    for i in range(n + 1):   # kirikta ust cizgi ortada 16 m kopuk
        x = -h + L * i / n; S.append((x, -(16 * max(0, 1 - abs(x / (h * .82)) ** 3) + (2.6 * noise.noise(V((x * .6, 3, 1))) + 1.4 * noise.noise(V((x * 1.9, 7, 2)))) * (abs(x) < h * .85)) if kirik else 0.))
    for (a, za), (b, zb) in zip(S, S[1:]):
        for s in (-1, 1):
            Q = [(a, s * yari(-H), -H), (b, s * yari(-H), -H), (b, s * yari(zb), min(zb, 0)), (a, s * yari(za), min(za, 0))]; uv = [(q[0] / 12, q[2] / 12) for q in Q]; p.yuz(A['du'], Q if s < 0 else Q[::-1], uv if s < 0 else uv[::-1])
        Q = [(a, -yari(za), min(za, 0)), (b, -yari(zb), min(zb, 0)), (b, yari(zb), min(zb, 0)), (a, yari(za), min(za, 0))]; p.yuz(A['do'] if min(za, zb) > -.3 else A['du'], Q, [(q[0] / 10, q[1] / 10) for q in Q])
        sag = min(za, zb) > -.6
        if sag:
            for s in (-1, 1): p.kutu(A['du'], ((a + b) / 2, s * (HW - .4), .5), (b - a, .8, 1.1), od=12.); p.kutu(A['ip'], ((a + b) / 2, s * (HW - .4), 1.14), (b - a, 1.06, .2))
        p.carp(((a + b) / 2, 0, (min(za, zb) - H) / 2), (b - a, HW * 2, H + min(za, zb, 0)))
        if sag: [p.carp(((a + b) / 2, s * (HW - .4), .62), (b - a, .9, 1.24)) for s in (-1, 1)]
    for s in (-1, 1):   # govdeden cikan payanda: yuzey duz levha gibi durmaz
        p.kutu(A['du'], (0, s * (yari(-50) - .2), -46), (3.2, 3.6, 62), M.Rotation(s * .055, 3, 'X'), od=12.)
    if kirik:
        for i in range(34): g = R.uniform(.5, 2.1); x = R.uniform(-9, 9); z = -15.5 - 2 * R.random(); p.kutu(A['du'], (x, R.uniform(-7, 7), z + g * .3), (g * 1.5, g, g * .7), M.Rotation(R.uniform(0, 6), 3, 'Z') @ M.Rotation(R.uniform(-.5, .5), 3, 'X'), od=12.)


def sutun(p, A, x, y, r, z0, z1, n=20, od=5.5, ust=True):
    a = [(math.cos(i * math.tau / n), math.sin(i * math.tau / n)) for i in range(n)]; T = round(math.tau * r / od) or 1
    for i in range(n):
        c, d = a[i], a[(i + 1) % n]; z = z0
        while z < z1 - .01: w = min(z + od * 2, z1); p.yuz(A['ku'], [(x + c[0] * r, y + c[1] * r, z), (x + d[0] * r, y + d[1] * r, z), (x + d[0] * r, y + d[1] * r, w), (x + c[0] * r, y + c[1] * r, w)], [(i / n * T, z / od), ((i + 1) / n * T, z / od), ((i + 1) / n * T, w / od), (i / n * T, w / od)]); z = w
    if ust:
        p.cark(A['ip'], (x, y, z1 - .02), (x, y, z1 + .35), r + .18, n); p.cark(A['ku'], (x, y, z1 + .3), (x, y, z1 + .7), r - .25, n)


def kule(p, A):
    sutun(p, A, 0, 0, 2.5, -H, 5.2); p.carp((0, 0, (5.6 - H) / 2), (3.7, 3.7, H + 5.6)); p.carp((0, 0, (5.6 - H) / 2), (3.7, 3.7, H + 5.6), (0, 0, math.pi / 4))


def kapi(p, A):   # gecis x boyunca; ayaklar y = +-5.6
    for s in (-1, 1):
        sutun(p, A, 0, s * 6.1, 2.7, -14, 11.4, ust=False); p.cark(A['ip'], (0, s * 6.1, -.1), (0, s * 6.1, .7), 3.05, 20); p.carp((0, s * 6.1, -1.3), (4., 4., 25.4)); p.carp((0, s * 6.1, -1.3), (4., 4., 25.4), (0, 0, math.pi / 4))
    n = 12; y0 = 3.7; Y = [-y0 + 2 * y0 * i / n for i in range(n + 1)]; Z = [6.2 + 1.9 * math.sqrt(max(0, 1 - (y / y0) ** 2)) for y in Y]   # kemerli ust duvar
    for i in range(n):
        for s in (-1, 1): x = s * 1.9; Q = [(x, Y[i], Z[i]), (x, Y[i + 1], Z[i + 1]), (x, Y[i + 1], 11.4), (x, Y[i], 11.4)]; p.yuz(A['du'], Q if s > 0 else Q[::-1], od=12.)
        p.yuz(A['du'], [(-1.9, Y[i], Z[i]), (-1.9, Y[i + 1], Z[i + 1]), (1.9, Y[i + 1], Z[i + 1]), (1.9, Y[i], Z[i])], od=12.)
    p.kutu(A['ku'], (0, 0, 11.9), (6.2, 18.2, 1.1), od=5.5); p.carp((0, 0, 10.2), (3.8, 8, 3.6)); p.carp((0, 0, 11.9), (6.2, 18.2, 1.1))
    for s in (-1, 1): x = s * 1.95; Q = [(x, s * -1.35, 8.5), (x, s * 1.35, 8.5), (x, s * 1.35, 11.2), (x, s * -1.35, 11.2)]; p.yuz(A['ya'], Q, [(0, 0), (1, 0), (1, 1), (0, 1)])
    for s in (-1, 1): p.kutu(A['ip'], (0, s * 4.6, 13.3), (2.4, 1.3, 2.)); p.kutu(A['ku'], (0, s * 4.6, 14.5), (3., 1.7, .6), od=5.5)   # kilici tasiyan takozlar
    # kinli tas kilic: hafif kavisli kin (y boyunca) + tsuba + sarmali kabza
    f = lambda y: 16.1 + .0085 * y * y; n = 18; kes = [(math.cos(a) * .62, math.sin(a) * 1.0) for a in [i * math.tau / 10 for i in range(10)]]; Yk = [-12.4 + i * (17.6 / n) for i in range(n + 1)]; g = lambda y: .55 + .45 * min(1, (y + 12.9) / 1.2)
    for a, b in zip(Yk, Yk[1:]):
        for i in range(10): c, d = kes[i], kes[(i + 1) % 10]; p.yuz(A['ku'], [(c[0] * g(a), a, f(a) + c[1] * g(a)), (c[0] * g(b), b, f(b) + c[1] * g(b)), (d[0] * g(b), b, f(b) + d[1] * g(b)), (d[0] * g(a), a, f(a) + d[1] * g(a))], [(i / 5, a / 5.5), (i / 5, b / 5.5), ((i + 1) / 5, b / 5.5), ((i + 1) / 5, a / 5.5)])
    p.yuz(A['ip'], [(c[0] * .55, -12.4, f(-12.4) + c[1] * .55) for c in kes]); p.cark(A['ip'], (0, 5.2, f(5.2)), (0, 5.65, f(5.6)), 1.6, 16)
    for i in range(9): a, b = 5.65 + i * .78, 5.65 + (i + 1) * .78; p.cark(A['ku'] if i % 2 else A['ip'], (0, a, f(a)), (0, b, f(b)), .66 + .1 * (i % 2), 10)
    p.cark(A['ip'], (0, 12.65, f(12.6)), (0, 13.1, f(13.1)), .85, 10)
    for y in (-7.6, -1.6, 2.2): p.cark(A['ip'], (0, y - .28, f(y)), (0, y + .28, f(y)), 1.13, 14)
    p.carp((0, 0, 16.5), (1.3, 25.4, 2.2))
    for y in (-10.6, 10.8):   # iki uctan sarkan agirliklar
        z = f(y) - .6; [p.cark(A['dm'], (0, y, z - i * .34), (0, y, z - i * .34 - .22), .13 if i % 2 else .2, 6) for i in range(8)]; o = z - 2.8; p.cark(A['ip'], (0, y, o), (0, y, o - .5), .3, 12, .95); p.cark(A['ku'], (0, y, o - .5), (0, y, o - 2.1), .95, 12, 1.15); p.cark(A['dm'], (0, y, o - 2.1), (0, y, o - 2.35), 1.28, 12)


for ad in (sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []) or ["govde", "govde_y", "kule", "kapi"]:
    K.reset(); n = "sk_" + ad; r = K.root(n); p = P(r); A = dok(); dict(govde=govde, govde_y=lambda p, A: govde(p, A, True), kule=kule, kapi=kapi)[ad](p, A); p.bitir(); C.finish(r, n, views=((35, 12), (205, 18), (90, 8)))
print("SK_OK")
