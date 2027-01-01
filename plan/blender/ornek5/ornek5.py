"""Bes element ornegi (ONAY BEKLIYOR, oyuna bagli degil). Kendi tasarimimiz. ileri=+Y, yukari=+Z. UV.x = boyunca/sira, UV.y = enine."""
import sys, os, math, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import izgara_kit as K
from izgara_kit import *; import bpy
bas(); R = random.Random(29); pi, tau = math.pi, math.tau; sin, cos = math.sin, math.cos
def ara(T, u):
    x = u * (len(T) - 1); i = min(int(x), len(T) - 2); f = x - i; f = f * f * (3 - 2 * f)
    return [a + (b - a) * f for a, b in zip(T[i], T[i + 1])]
def loft(T, n, m, us=2.4):
    # T: (y, z, yarim en, ust, alt); kose sertligi us
    def f(u, v):
        y, z, w, h, d = ara(T, u); a = v * tau; c, s = cos(a), sin(a); e = 2 / us
        px = abs(c) ** e * (1 if c > 0 else -1); pz = abs(s) ** e * (1 if s > 0 else -1)
        return (w * px, y, z + (h if pz > 0 else d) * pz)
    return izgara(n, m, f)
def boynuz(p0, d, L, r, kiv, yan, n=20, m=8, us=1.0):
    def f(u, v):
        a = v * tau; q = r * (1 - u) ** .8 + .004
        x = p0[0] + yan * (d[0] * L * u + .25 * L * u * u); y = p0[1] + d[1] * L * u; z = p0[2] + d[2] * L * u + kiv * L * u * u
        return (x + cos(a) * q, y + sin(a) * q * .3, z + sin(a) * q)
    return izgara(n, m, f)
# --- SU: ejder basi (yaprak yeleli, kopuk kasli; boynuzlar dalga kirilmasi gibi one kivrik)
ust = [(-1.1, 0, .52, .50, .42), (-.6, .10, .72, .56, .36), (-.1, .16, .74, .54, .20), (.35, .10, .50, .36, .14), (.9, .04, .40, .24, .12), (1.35, .06, .36, .28, .12), (1.62, .02, .22, .16, .10), (1.74, 0, .02, .02, .02)]
alt = [(-.7, -.22, .52, .16, .24), (-.2, -.34, .50, .10, .20), (.4, -.52, .34, .07, .15), (.9, -.68, .28, .07, .13), (1.25, -.74, .20, .08, .10), (1.36, -.73, .02, .01, .02)]
nesne('ejder_bas', [loft(ust, 44, 32, 2.8), loft(alt, 26, 22, 2.8)])
dis = []
for s in (-1, 1):
    for y, L in ((1.42, .30), (1.1, .17), (.8, .20), (.5, .14)):
        w = ara(ust, .55)[2] * .74 if y < 1.3 else .26
        dis.append(boynuz((s * w, y, -.02), (0, -.12, -1), L, .055, 0, 1, 6, 6))
    for y, L in ((1.12, .24), (.75, .15)): dis.append(boynuz((s * .22, y, -.66), (0, -.1, 1), L, .05, 0, 1, 6, 6))
nesne('ejder_dis', dis)
def bicak(p0, d, L, W, kiv, yan):
    def f(u, v):
        w = W * sin(pi * (.12 + .88 * u) ** .7); s = (v - .5) * w
        return (p0[0] * yan + yan * (d[0] * L * u + .15 * s), p0[1] + d[1] * L * u, p0[2] + d[2] * L * u + kiv * L * u * u + s)
    return izgara(18, 6, f)
kas = []
for s in (-1, 1):
    kas.append(bicak((.44, .55, .40), (.42, -1, .22), 1.5, .34, .20, s)); kas.append(bicak((.50, .10, .02), (.55, -1, .05), 1.25, .30, .10, s))
nesne('ejder_kas', kas)
bo = []
for s in (-1, 1):
    bo.append(boynuz((s * .34, -.35, .55), (.35, -1.0, .55), 1.7, .13, .45, s)); bo.append(boynuz((s * .62, -1.0, 1.05), (.30, -.2, 1.0), .62, .075, -.2, s, 12))
nesne('ejder_boynuz', bo)
nesne('ejder_goz', [izgara(8, 8, lambda u, v, s=s: (s * (.50 + .06 * sin(u * pi)), .38 + .17 * cos(u * pi), .24 + .055 * sin(u * pi) * cos(v * tau) + .05 * cos(u * pi))) for s in (-1, 1)])
yele = []
for i in range(15):
    a0 = pi * (-.12 + 1.24 * i / 14); L = R.uniform(1.3, 2.4); W = R.uniform(.55, .9); kv = R.uniform(-.3, .3); ac = R.uniform(.35, .75)
    def f(u, v, a0=a0, L=L, W=W, kv=kv, ac=ac):
        r = .46 + ac * L * .55 * u ** .8; w = W * sin(pi * (.10 + .90 * u) ** .75); a = a0 + kv * u + (v - .5) * w / max(r, .4)
        return (cos(a) * r, -.62 - L * u + .18 * (2 * v - 1) ** 2, sin(a) * r)
    yele.append(izgara(20, 6, f))
nesne('ejder_yele', yele)
# carpma: iki yana acilan dalga perdesi
def perde(u, v, s):
    a = (v - .5) * 2.1; r = .35 + 1.5 * u + 1.5 * max(0, u - .55) ** 1.5; z = 2.9 * sin(min(2.05, u * 2.0)) * (1 - .55 * abs(2 * v - 1) ** 2.2) * (1 + .16 * sin(9 * a + 2 * u) * u)
    return (s * cos(a) * r, sin(a) * r * 1.25 + .3 * u, max(0, z))
nesne('perde', [izgara(40, 60, lambda u, v, s=s: perde(u, v, s)) for s in (-1, 1)])
# --- ATES: temas; bir uzun iki kisa nar yapragi (+Y uzun)
yp = []
for a0, L, W, H in ((0, 1.9, 1.9, 3.5), (2.2, 1.25, 1.6, 2.5), (-2.0, 1.05, 1.45, 2.9)):
    def f(u, v, a0=a0, L=L, W=W, H=H):
        w = W * sin(pi * (.10 + .90 * u) ** .62); s = (v - .5) * w; a = a0 + .5 * u ** 2; r = .15 + L * sin(u * 1.75) / sin(1.75)
        return (sin(a) * r + cos(a) * s, cos(a) * r - sin(a) * s, H * u ** 1.5 + .9 * s * s)
    yp.append(izgara(30, 12, f))
nesne('nar', yp)
# --- TOPRAK: egri tepe hatli duvar; sag ust kose ayri
def tepe(x): return 2.55 + .75 * sin(x * .62 + .9) - .16 * abs(x - .4)
def blok(x0, x1, y0, y1, h, n=1):
    e = .10; V, U, F = [], [], []; kat = [-.8, h * .34, h * .70, h]
    for k, z in enumerate(kat):
        o = [0, .03, -.05, -.16][k]
        for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1)):
            cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
            V.append((cx + (x - cx) * (1 + o) + R.uniform(-e, e) * .6, cy + (y - cy) * (1 + o * 1.6) + R.uniform(-e, e), z + (R.uniform(-.22, .22) if k == 3 else R.uniform(-.12, .12)))); U.append((k / 3, 0))
    for k in range(3):
        for i in range(4): a, b = k * 4 + i, k * 4 + (i + 1) % 4; F.append((a, b, b + 4, a + 4))
    F.append((12, 13, 14, 15)); return V, U, F
D, KO = [], []; x = -3.1
while x < 3.0:
    w = R.uniform(.62, 1.15); kose = x + w > 2.35
    for y0, y1, k in ((-.42, .10, 1), (.02, .52, .90)):
        (KO if kose else D).append(blok(x, x + w * .98, y0 + R.uniform(-.08, .08), y1, tepe(x + w / 2) * k * R.uniform(.95, 1.04)))
    x += w
for i in range(9): x = -3 + i * .72; D.append(blok(x, x + R.uniform(.4, .8), .35, R.uniform(.75, 1.0), R.uniform(.35, .85)))
for i in range(26):
    x = R.uniform(-2.9, 2.0); h = tepe(x) * R.uniform(.12, .80); w = R.uniform(.22, .55); on = R.random() < .6
    q = blok(x, x + w, -.12, .12, R.uniform(.25, .6)); yy = R.uniform(.50, .60) if on else R.uniform(-.52, -.44)
    D.append(([(a, b + yy, c + h) for a, b, c in q[0]], q[1], q[2]))
nesne('duvar', D, True); nesne('kose', KO, True)
Y = [(0, .56, 0)] + [(cos(i / 14 * tau) * (.95 if i % 2 == 0 else .38) * R.uniform(.85, 1.15), .50, sin(i / 14 * tau) * (.95 if i % 2 == 0 else .38) * R.uniform(.85, 1.15)) for i in range(14)]
nesne('yildiz', [(Y, [(0, 0)] + [(1, 0)] * 14, [(0, 1 + i, 1 + (i + 1) % 14) for i in range(14)])], True)
def tas(s):
    f = blok(-.4, .4, -.35, .35, .7); return [(a * s, b * s, (c - .1) * s) for a, b, c in f[0]], f[1], f[2]
nesne('parca', [tas(.55)], True)
# --- YILDIRIM: yerde ilerleyen egrelti. u = kokten uca sira
def yaprak_y(p, yon, L, W, kalk, u0, u1, dis=4):
    # kirikli bicak: V kesit; yon duzlem acisi
    V, U, F = [], [], []; dx, dy = sin(yon), cos(yon); nx, ny = dy, -dx; n = dis * 2
    for i in range(n + 1):
        t = i / n; w = W * (1 - t) ** .8 * (1.25 if i % 2 else .62) + .008; zig = (.10 if i % 2 else -.10) * L * .55 * (1 - t); b = L * t
        for k in (-1, 0, 1):
            V.append((p[0] + dx * b + nx * (zig + k * w), p[1] + dy * b + ny * (zig + k * w) - abs(k) * w * .9, p[2] + kalk * b * (1 - .35 * t) + (.10 * W if k == 0 else 0))); U.append((u0 + (u1 - u0) * t, (k + 1) / 2))
    for i in range(n):
        for k in (0, 1): a = i * 3 + k; F.append((a, a + 1, a + 4, a + 3))
    return V, U, F
def dal(N, L, W, egri=None):
    P = []; pts = [(R.uniform(-.24, .24) * (1 if 0 < i < N else 0), L * i / N, .10 + R.uniform(0, .16)) for i in range(N + 1)]
    for eks in (0, 1):
        V, U, F = [], [], []
        for i, (x, y, z) in enumerate(pts):
            w = W * (1 - .72 * i / N) * (1.2 if i % 2 else .85)
            for k in (-1, 0, 1): V.append((x + (k * w if eks == 0 else 0), y, z + (k * w + W if eks else 0))); U.append((i / N, (k + 1) / 2))
        for i in range(N):
            for k in (0, 1): a = i * 3 + k; F.append((a, a + 1, a + 4, a + 3))
        P.append((V, U, F))
    for i in range(1, N):
        b = sin(pi * (.12 + .80 * i / N)) ** .7
        for s in (-1, 1):
            if R.random() < .10: continue
            P.append(yaprak_y(pts[i], s * R.uniform(.72, 1.05), (.30 * L) * b * R.uniform(.7, 1.1) * (.75 if (i + s) % 3 == 0 else 1), W * .85, R.uniform(.35, .85), i / N, min(1, i / N + .16)))
    if egri: P = [([egri(q) for q in V], U, F) for V, U, F in P]
    return P
nesne('egrelti', dal(12, 9.0, .16))
A = []
for i in range(7):
    a0 = i / 7 * tau + R.uniform(-.2, .2); H = R.uniform(.8, 1.25); L = R.uniform(2.3, 3.3)
    def eg(q, a0=a0, H=H, L=L):
        t = q[1] / L; r = .15 + L * .62 * t; z = H * 2.3 * sin(min(2.3, t * 2.2)) + q[2] * .5
        return (cos(a0) * r - sin(a0) * q[0], sin(a0) * r + cos(a0) * q[0], z)
    A += dal(8, L, .12, eg)
nesne('acilim', A)
K.__file__ = __file__
out = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../godot/tests/ornek5/ornek5.glb'))
bpy.ops.export_scene.gltf(filepath=out, export_format='GLB', export_materials='NONE', export_yup=True)
print('CIKTI', {o.name: len(o.data.vertices) for o in bpy.data.objects})
