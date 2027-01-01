"""Doton: Gōremu, taş golem: eklemleri boşluklu, yontma bloklardan ağır beden.
+y ön, z yukarı, 1 birim = 1 m. Kanal: R blok arası yarık (koyu), G yüzün kendi tonu, B kırık kenar (açık)."""
import sys, os, math
B = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, B); sys.path.insert(0, os.path.join(B, '..', 'katon'))
import numpy as np
from kgrup2 import Teknik, calistir
import heykel as H
AY = (-1., 1.)
def yk(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


def don(x=0., y=0., z=0.):
    cx, sx, cy, sy, cz, sz = math.cos(x), math.sin(x), math.cos(y), math.sin(y), math.cos(z), math.sin(z)
    return np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]]) @ np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]]) @ np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]])


class Blok:
    """yontulmuş taş: kutuya yakın gövde + tohumdan gelen kırık köşe düzlemleri"""
    def __init__(s, c, r, toh, m=None, kes=9, kose=.80):
        g = np.random.default_rng(toh); s.c = np.array(c, float); s.r = np.array(r, float); s.m = np.eye(3) if m is None else m
        N = [(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)]; h = [1.] * 6
        N = [np.array(n) + g.normal(0, .10, 3) for n in N]
        for i in range(kes):
            v = g.choice([-1, 1], 3) * (0.55 + g.random(3) * .9); v[g.integers(3)] *= g.choice([1., .15]); N.append(v); h.append(kose * np.abs(v / np.linalg.norm(v)).sum() * (.90 + .16 * g.random()))
        s.N = np.array([n / np.linalg.norm(n) for n in N]); s.h = np.array(h); s.ton = g.random(len(N))
    def duz(s, P): q = (P - s.c) @ s.m; return ((q / s.r) @ s.N.T - s.h) * s.r.min()
    def __call__(s, P): return s.duz(P).max(-1)


class Kutle:
    def __init__(s, *b): s.b = b
    def __call__(s, P):
        d = s.b[0](P)
        for b in s.b[1:]: d = np.minimum(d, b(P))
        return d
    def renk(s, V):
        D = np.stack([b(V) for b in s.b], 1); en = D.argmin(1); R = np.zeros(len(V)); G = np.zeros(len(V)); K = np.zeros(len(V))
        for i, b in enumerate(s.b):
            m = en == i
            if not m.any(): continue
            d = b.duz(V[m]); o = np.argsort(-d, 1); f = np.take_along_axis(d, o, 1); G[m] = b.ton[o[:, 0]]; K[m] = yk(.055, .012, f[:, 0] - f[:, 1])
        if D.shape[1] > 1: S = np.sort(D, 1); R = yk(.075, .015, S[:, 1] - S[:, 0])
        return np.stack([R, G * .9 + .05, K * (1 - R)], 1)


govde = Kutle(                                             # başlangıç bel; geniş göğüs, öne kambur sırt
    Blok((0, .02, .30), (.52, .42, .30), 3), Blok((-.42, .26, .98), (.50, .42, .44), 5, don(-.10, .05, .10)), Blok((.42, .26, .96), (.50, .42, .44), 8, don(-.10, -.05, -.12)),
    Blok((0, -.20, 1.12), (.92, .58, .56), 11, don(.16)), Blok((0, -.30, 1.72), (.76, .52, .30), 14, don(.25)), Blok((0, .40, .50), (.34, .22, .20), 17))
sirt = Kutle(*[Blok((x, -.62 - .10 * (i % 2), 1.30 + .24 * i - .1 * abs(x)), (.16, .26, .34), 30 + i, don(.75, x * .7)) for i, x in enumerate((-.42, .06, .46))])
bas = Kutle(Blok((0, .16, .12), (.34, .34, .30), 21), Blok((0, .40, .24), (.40, .20, .11), 22, don(-.18)), Blok((0, .36, -.12), (.27, .22, .13), 23, don(.10)))
def bas_f(P):                                              # alın altında göz oyukları
    d = bas(P)
    for s in AY: d = H.oy(d, H.elips(P, (s * .15, .53, .075), (.095, .12, .045), H.don_y(-s * .30)), .01)
    return d
def bas_r(V):
    c = bas.renk(V)
    for s in AY: c[:, 0] = np.maximum(c[:, 0], yk(1.35, 1.05, np.linalg.norm((V - np.array((s * .15, .53, .075))) / np.array((.095, .12, .045)), axis=1)))
    return c
omuz = Kutle(Blok((.10, 0, .12), (.56, .56, .40), 41, don(0, .25)), Blok((.22, -.05, .52), (.34, .36, .17), 43, don(0, .35)), Blok((.10, 0, -.52), (.29, .30, .40), 45))
onkol = Kutle(Blok((0, .02, -.14), (.31, .32, .22), 51), Blok((.03, .06, -.66), (.42, .42, .42), 53, don(.05)), Blok((.0, -.30, -.52), (.17, .14, .36), 55))
el = Kutle(Blok((0, .02, -.22), (.42, .38, .27), 61), *[Blok(((i - 1.5) * .215, .20, -.55), (.105, .20, .21), 63 + i, don(-.45)) for i in range(4)], Blok((-.42, .16, -.32), (.13, .22, .15), 69, don(-.3, 0, -.4)))
kalca = Kutle(Blok((0, 0, 0), (.60, .42, .26), 71), Blok((0, .34, -.08), (.26, .13, .26), 73))
but = Kutle(Blok((0, .02, -.30), (.33, .35, .36), 81))
baldir = Kutle(Blok((0, .16, -.02), (.25, .17, .20), 91, don(-.1)), Blok((0, -.02, -.34), (.31, .33, .28), 93))
ayak = Kutle(Blok((0, .04, -.02), (.37, .44, .15), 95), *[Blok((x, .50, -.05), (.115, .16, .11), 97 + i) for i, x in enumerate((-.24, 0, .24))])


def j_yol_golem():
    T = Teknik('yol_golem')
    def yap(ad, f, a, b, s, r): V, F = H.ag(f, a, b, s); print(ad, len(V), len(F)); T.kati(ad, [(V, F, np.clip(r(V), 0, 1))], 24)
    yap('govde', govde, (-1.3, -1.2, -.2), (1.3, 1., 2.4), .048, govde.renk); yap('sirt', sirt, (-.95, -1.4, .8), (.95, .1, 2.6), .040, sirt.renk); yap('bas', bas_f, (-.6, -.4, -.45), (.6, .8, .6), .026, bas_r)
    yap('omuz', omuz, (-.8, -.8, -1.1), (.95, .8, .95), .038, omuz.renk); yap('onkol', onkol, (-.6, -.65, -1.2), (.6, .65, .2), .034, onkol.renk); yap('el', el, (-.75, -.5, -.95), (.65, .65, .2), .030, el.renk)
    yap('kalca', kalca, (-.8, -.6, -.45), (.8, .65, .4), .036, kalca.renk); yap('but', but, (-.5, -.5, -.8), (.5, .5, .2), .034, but.renk); yap('baldir', baldir, (-.5, -.5, -.75), (.5, .5, .3), .032, baldir.renk)
    yap('ayak', ayak, (-.55, -.55, -.3), (.55, .8, .25), .030, ayak.renk); T.bitir()


if __name__ == '__main__': calistir(globals())
