"""Doton: Iwahiraki - yer yarigi ilerler, iki yanindan levhalar kalkar; sonda levhalar yelpaze gibi acilir. Kendi tasarimimiz."""
import sys, os, math, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../.."))
from izgara_kit import *
bas(); R = random.Random(17); pi, tau = math.pi, math.tau; sin, cos = math.sin, math.cos
def levha(boy, en, kal, n=7):
    A = sorted(R.uniform(-.25, .25) + i / n * tau for i in range(n)); K = [(0, 1.12), (.38, 1.0), (.74, .80), (1, .46)]
    V, U, F = [], [], []; ex, ey = R.uniform(-.18, .18), R.uniform(-.10, .10); egim = R.uniform(-.35, .35)
    J = [R.uniform(.86, 1.14) for _ in A]
    for h, o in K:
        for a, j in zip(A, J):
            q = R.uniform(.93, 1.07) * j * o; x = cos(a) * en * q + ex * h * boy; y = sin(a) * kal * q + ey * h * boy
            V.append((x, y, -.7 + (boy + .7) * h + (egim * x + R.uniform(-.05, .05) * boy if h == 1 else 0))); U.append((h, 0))
    for k in range(3):
        for i in range(n):
            a, b = k * n + i, k * n + (i + 1) % n; F.append((a, b, b + n, a + n))
    F.append(tuple(3 * n + i for i in range(n))); return V, U, F
for i, (b, e, k) in enumerate(((2.5, .62, .34), (1.9, .85, .38), (3.1, .55, .42), (1.35, .70, .50))): nesne('levha_%d' % i, [levha(b, e, k)], True)
def tas(s, n=6):
    f = levha(1, .5, .45, n); return [(x * s, y * s, (z - .15) * s) for x, y, z in f[0]], f[1], f[2]
nesne('parca', [tas(.6)], True)
def toz(u, v):
    a, b = v * tau, u * pi; r = .5 * (1 + .16 * sin(3 * a + 2) * sin(2 * b) + .12 * sin(5 * a) * sin(b) ** 2 + .10 * cos(4 * b))
    return (sin(b) * cos(a) * r, sin(b) * sin(a) * r, cos(b) * r)
nesne('toz', [izgara(16, 24, toz)])
yaz('iwahiraki')
