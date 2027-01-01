"""Suiton: Aotsubaki - burgulu su mizragi, carpinca kamelya gibi uc kat tac yaprak acar. Kendi tasarimimiz."""
import sys, os, math, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../.."))
from izgara_kit import *
bas(); R = random.Random(17); pi, tau = math.pi, math.tau; sin, cos = math.sin, math.cos
def mizrak(u, v):
    a = v * tau; y = 2.5 - 5.4 * u ** 1.05
    r = .74 * sin(pi * min(1, u) ** .80) ** 1.25 * (1 + .24 * sin(3 * (a - 5.0 * u)))
    return (cos(a) * r, y, sin(a) * r)
nesne('mizrak', [izgara(70, 48, mizrak)])
P = []
for k in range(3):
    def serit(u, v, k=k):
        a = k * tau / 3 + .72 * tau * u; r = .42 + .62 * sin(pi * u ** .9); w = 1.05 * sin(pi * (.04 + .94 * u) ** .7)
        s = (v - .5) * w
        return (cos(a) * (r + .25 * s), 1.0 - 4.6 * u + s, sin(a) * (r + .25 * s))
    P.append(izgara(80, 8, serit))
nesne('serit', P)
def yaprak(n, D, H, W, kivrim, faz):
    L = []
    for i in range(n):
        a0 = faz + i / n * tau + R.uniform(-.12, .12); h = H * R.uniform(.85, 1.2); d = D * R.uniform(.9, 1.12); w0 = W * R.uniform(.9, 1.15)
        def f(u, v, a0=a0, h=h, d=d, w0=w0):
            s = (2 * v - 1); w = w0 * (.20 + 1.05 * sin(pi * (.05 + .72 * u)) ** .8)
            r = .22 + d * (u ** 1.15 + kivrim * max(0, u - .6) ** 2)
            z = h * sin(min(pi * .62, u * 1.95)) + .30 * w * s * s - .12 * sin(u * 9) * s * s
            r += -.10 * w * s * s; t = s * w * .5
            return (cos(a0) * r - sin(a0) * t, sin(a0) * r + cos(a0) * t, z)
        L.append(izgara(34, 14, f))
    return L
nesne('tac_0', yaprak(5, .95, 2.3, 1.55, .5, .3)); nesne('tac_1', yaprak(6, 1.45, 1.75, 1.85, .9, .9)); nesne('tac_2', yaprak(7, 2.0, 1.0, 1.95, 1.0, 0))
nesne('sutun', [izgara(40, 32, lambda u, v: (cos(v * tau) * (.70 - .95 * u + 1.35 * u * u) * (1 + .22 * sin(4 * v * tau + 7 * u)), sin(v * tau) * (.70 - .95 * u + 1.35 * u * u) * (1 + .22 * sin(4 * v * tau + 7 * u)), 2.5 * u))])
nesne('halka', [izgara(14, 96, lambda u, v: (cos(v * tau) * (.4 + .6 * u), sin(v * tau) * (.4 + .6 * u), .16 * sin(pi * u) ** 2))])
nesne('damla', [izgara(8, 8, lambda u, v: (cos(v * tau) * .20 * sin(pi * u) * (1.2 - .7 * u), u - .5, sin(v * tau) * .20 * sin(pi * u) * (1.2 - .7 * u)))])
yaz('aotsubaki')
