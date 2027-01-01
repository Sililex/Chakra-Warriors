"""Futon: Usuginu - ince ipek gibi ruzgar seritleri doner, hedefte yukari dogru acilir. Kendi tasarimimiz."""
import sys, os, math, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../.."))
from izgara_kit import *
bas(); R = random.Random(17); pi, tau = math.pi, math.tau; sin, cos = math.sin, math.cos
for k, (tur, r0, boy, en) in enumerate(((1.1, 1.05, 3.6, 1.0), (1.5, .78, 4.4, .66), (.8, 1.35, 3.0, .46))):
    P = []
    for i in range(2):
        def ipek(u, v, i=i):
            a = i * pi + k * .9 + tur * tau * u; r = r0 * (.30 + .85 * sin(pi * (.10 + .86 * u) ** .75)); w = en * sin(pi * (.02 + .96 * u) ** .85)
            s = (v - .5) * w
            return (cos(a) * (r + .35 * s), .9 - boy * u + s * .85, sin(a) * (r + .35 * s))
        P.append(izgara(96, 10, ipek))
    nesne('ipek_%d' % k, P)
for k, (n, tur, h, d, en) in enumerate(((3, .95, 3.3, 1.7, 1.1), (4, .75, 1.5, 2.7, .75))):
    P = []
    for i in range(n):
        q = R.uniform(.85, 1.15)
        def acilim(u, v, i=i, q=q):
            a = i / n * tau + tur * tau * u; r = .25 + d * u ** 1.3 * q; w = en * sin(pi * (.03 + .95 * u) ** .8); s = (v - .5) * w
            return (cos(a) * (r + .45 * s), sin(a) * (r + .45 * s), .12 + h * u ** .9 * q + s)
        P.append(izgara(90, 10, acilim))
    nesne('acilim_%d' % k, P)
P = []
for i in range(5):
    q = R.uniform(.8, 1.2)
    def yer(u, v, i=i, q=q):
        a = i / 5 * tau + 1.5 * u; w = .34 * q * sin(pi * u); r = .55 + .5 * u + (v - .5) * w
        return (cos(a) * r, sin(a) * r, .05 + .10 * v)
    P.append(izgara(40, 4, yer))
nesne('yer', P)
nesne('tuy', [izgara(10, 4, lambda u, v: ((v - .5) * .22 * sin(pi * u), u - .5, .14 * sin(pi * u) + .10 * (v - .5) ** 2))])
yaz('usuginu')
