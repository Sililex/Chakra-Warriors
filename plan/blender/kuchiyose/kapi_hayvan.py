"""Sekiz Kapı'nın hava kaplanı ve buhar ejderi. +y ön, z yukarı, x sağ-sol.
Köşe rengi boya değil kanal: R ağız boşluğu, G çizgi (kaplan alacası / ejderde kaş-çene hattı), B çıkıntı (kaş, burun sırtı, tüy ucu)."""
import sys, os, math
B = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, B); sys.path.insert(0, os.path.join(B, '..', 'katon'))
import numpy as np
from kgrup2 import A, Teknik, calistir, kutu, renkli
import heykel as H
AY = (-1., 1.)


def kaplan_ust(P):
    d = H.elips(P, (0, -.25, .15), (1.0, 1.0, .90))
    d = H.ekle(d, H.elips(P, (0, .42, .66), (.52, .46, .34)), .22)                                   # çıkık alın
    d = H.ekle(d, H.elips(P, (0, .92, -.02), (.50, .66, .36)), .16)
    d = H.ekle(d, H.cubuk(P, [(0, .55, .52), (0, 1.05, .36), (0, 1.50, .17)], (.25, .20, .17)), .12)
    for s in AY:
        d = H.ekle(d, H.elips(P, (s * .25, 1.36, -.12), (.29, .33, .25)), .10)
        d = H.ekle(d, H.elips(P, (s * .76, .20, -.22), (.36, .60, .46)), .22)
        d = H.ekle(d, H.cubuk(P, [(s * .85, .05, -.40), (s * 1.22, -.35, -.62), (s * 1.52, -.95, -.66)], (.30, .19, .02)), .12)
        d = H.ekle(d, H.cubuk(P, [(s * .92, .02, -.02), (s * 1.36, -.42, -.06), (s * 1.70, -1.05, .10)], (.28, .17, .02)), .12)
        d = H.ekle(d, H.cubuk(P, [(s * .62, -.10, .80), (s * .84, -.32, 1.22), (s * .92, -.48, 1.55)], (.32, .24, .08)), .10)
        d = H.oy(d, H.elips(P, (s * .84, -.02, 1.18), (.15, .22, .30)), .06)
        d = H.oy(d, H.elips(P, (s * .47, .84, .33), (.27, .24, .115), H.don_y(s * .42)), .05)          # çekik göz çukuru
        d = H.ekle(d, H.cubuk(P, [(s * .14, 1.02, .42), (s * .48, .80, .60), (s * .82, .36, .84), (s * 1.00, .02, .96)], (.12, .17, .13, .03)), .09)  # kaş: içte öne-aşağı, dışta geri-yukarı
    d = H.ekle(d, H.elips(P, (0, 1.64, .06), (.21, .12, .12)), .05)
    d = H.oy(d, H.elips(P, (0, .98, -.60), (.56, .98, .40)), .07)
    for s in AY:
        d = np.minimum(d, H.cubuk(P, [(s * .33, 1.38, -.20), (s * .33, 1.45, -.50), (s * .27, 1.40, -.78)], (.115, .08, .008)))
        for j in range(3): d = np.minimum(d, H.cubuk(P, [(s * (.44 + .03 * j), 1.12 - .22 * j, -.24), (s * (.42 + .03 * j), 1.12 - .22 * j, -.42)], (.075, .008)))
    return d


def kaplan_alt(P):
    d = H.elips(P, (0, .35, -.95), (.50, .72, .13))
    for s in AY: d = H.ekle(d, H.cubuk(P, [(s * .74, -.25, -.55), (s * .56, .45, -.98), (s * .30, 1.02, -1.14), (0, 1.20, -1.12)], (.26, .20, .17, .17)), .10)
    d = H.ekle(d, H.cubuk(P, [(0, 1.00, -1.18), (0, .80, -1.48), (0, .45, -1.66)], (.20, .12, .02)), .10)
    for s in AY:
        d = np.minimum(d, H.cubuk(P, [(s * .24, 1.10, -1.02), (s * .24, 1.13, -.72), (s * .21, 1.08, -.56)], (.09, .06, .008)))
        for j in range(3): d = np.minimum(d, H.cubuk(P, [(s * (.36 + .06 * j), .88 - .20 * j, -1.0), (s * (.35 + .06 * j), .88 - .20 * j, -.80)], (.07, .008)))
    return d


def yele(k):
    """baş çevresinde bir yay: uçları geriye taranmış, boyu eşit olmayan tutamlar"""
    R, y0, uz, kal, n = ((1.02, -.30, 1.15, .27, 11), (1.16, -.95, 1.35, .21, 9), (1.02, -1.70, 1.55, .15, 7))[k]
    def f(P):
        d = np.full(P.shape[:-1], 1e9)
        for i in range(n):
            a = math.radians(-38 + 256 * i / (n - 1)); b = uz * (1. + .30 * math.sin(i * 2.4 + k)); x, z = math.cos(a), math.sin(a)
            d = H.ekle(d, H.cubuk(P, [(x * R * .82, y0 + .15, z * R * .86 + .1), (x * R * 1.16, y0 - b * .30, z * R * 1.12 + .1), (x * R * 1.24, y0 - b * .72, z * R * 1.16 + .16), (x * R * 1.08, y0 - b * 1.12, z * R * 1.0 + .34)], (kal * 1.15, kal, kal * .62, .015)), .13)
        return d
    return f


def ejder_f(P):
    d = H.elips(P, (0, -.35, .25), (.78, .95, .66))
    d = H.ekle(d, H.cubuk(P, [(0, .20, .30), (0, 1.15, .16), (0, 2.02, .06)], (.50, .36, .27)), .20)
    d = H.ekle(d, H.elips(P, (0, 2.10, .16), (.36, .28, .20)), .12)
    for s in AY:
        d = H.ekle(d, H.cubuk(P, [(s * .16, 1.10, .46), (s * .52, .62, .70), (s * .92, -.10, 1.00), (s * 1.10, -.85, 1.14)], (.10, .19, .15, .02)), .06)     # kaş kemiği
        d = H.ekle(d, H.cubuk(P, [(s * .34, -.35, .75), (s * .50, -1.05, 1.24), (s * .46, -1.80, 1.46), (s * .66, -2.55, 1.90)], (.20, .15, .10, .012)), .08)   # boynuz
        for j in range(3): d = H.ekle(d, H.cubuk(P, [(s * .66, -.20 - .15 * j, .10 - .32 * j), (s * (1.10 + .10 * j), -.75 - .2 * j, .10 - .42 * j), (s * (1.36 + .06 * j), -1.55 - .2 * j, .22 - .40 * j)], (.24, .15, .012)), .10)
        d = H.oy(d, H.elips(P, (s * .52, .55, .48), (.26, .26, .11), H.don_y(s * .5)), .05)
        d = H.ekle(d, H.elips(P, (s * .20, 2.24, .26), (.13, .13, .10)), .05)
        d = H.oy(d, H.elips(P, (s * .20, 2.36, .24), (.07, .09, .05)), .03)
    d = H.oy(d, H.elips(P, (0, 1.25, -.42), (.52, 1.35, .30)), .06)
    for s in AY:                                                                                          # iki yandan inen, uçta birleşen açık alt çene
        d = H.ekle(d, H.cubuk(P, [(s * .62, -.30, -.10), (s * .56, .35, -.72), (s * .38, 1.10, -1.06), (0, 1.62, -1.12)], (.26, .20, .16, .15)), .09)
        d = np.minimum(d, H.cubuk(P, [(s * .24, 2.02, -.06), (s * .25, 2.10, -.40), (s * .20, 2.05, -.66)], (.09, .06, .008)))
        d = np.minimum(d, H.cubuk(P, [(s * .18, 1.52, -1.02), (s * .19, 1.58, -.72), (s * .16, 1.52, -.52)], (.08, .055, .008)))
        for j in range(4): d = np.minimum(d, H.cubuk(P, [(s * (.32 + .03 * j), 1.70 - .30 * j, -.08), (s * (.33 + .03 * j), 1.70 - .30 * j, -.32)], (.07, .008)))
    d = H.ekle(d, H.elips(P, (0, .75, -1.0), (.36, .75, .09)), .06)
    return H.ekle(d, H.cubuk(P, [(0, 1.45, -1.16), (0, 1.15, -1.50), (0, .60, -1.75)], (.13, .09, .012)), .08)


def uc(x): return np.clip(x, 0, 1)
def yk(a, b, x): t = uc((x - a) / (b - a)); return t * t * (3 - 2 * t)


def renk_kaplan(V):
    x, y, z = np.abs(V[:, 0]), V[:, 1], V[:, 2]
    R = yk(1.12, .98, np.linalg.norm((V - [0, .90, -.62]) / [.60, 1.05, .46], axis=1)) * yk(-.15, -.22, z) * yk(1.33, 1.25, y); R[(y > 1.28) | ((x > .22) & (z > -.80) & (x < .52) & (y > .58) & (z < -.26) & (R < .6))] *= .3
    R = np.maximum(R, yk(1.10, .92, np.linalg.norm((np.stack([x, y, z], 1) - [.47, .88, .33]) / [.27, .27, .13], axis=1)))
    G = np.zeros(len(V))
    for j in range(3): G = np.maximum(G, yk(.085, .050, np.abs(z - (.98 - .02 * j) + .55 * x + (y - .1 - .22 * j) * .9)) * yk(.50 - .08 * j, .40 - .08 * j, x) * (z > .5))
    for j in range(4): G = np.maximum(G, yk(.085, .045, np.abs(y - .42 + .26 * j + .35 * (z + .2) * (1 if j % 2 else -.4))) * yk(.62, .72, x) * yk(.50, .38, np.abs(z + .12 + .1 * j)))
    bk = np.array([[.14, 1.02, .42], [.48, .80, .60], [.82, .36, .84], [1.00, .02, .96]]); B = yk(.26, .12, H.cubuk(np.stack([x, y, z], 1), bk, (0, 0, 0, 0)))
    B = np.maximum(B, yk(.30, .14, H.cubuk(np.stack([x, y, z], 1), [(0, .55, .72), (0, 1.5, .34)], (0, 0)))); return np.stack([R, G, B], 1)


def renk_yele(V): return np.stack([0 * V[:, 0], .5 + .5 * np.sin(np.arctan2(V[:, 2], V[:, 0]) * 9 + V[:, 1] * 2.), uc((V[:, 1].max() - V[:, 1]) / np.ptp(V[:, 1]))], 1)


def renk_ejder(V):
    x, y, z = np.abs(V[:, 0]), V[:, 1], V[:, 2]; Q = np.stack([x, y, z], 1)
    R = yk(1.15, 1.0, np.linalg.norm((V - [0, 1.1, -.45]) / [.60, 1.35, .42], axis=1)) * yk(1.75, 1.6, y); R = np.maximum(R, yk(1.12, .95, np.linalg.norm((Q - [.52, .60, .48]) / [.28, .30, .14], axis=1)))
    G = yk(.34, .20, H.cubuk(Q, [(.16, 1.10, .50), (.52, .62, .74), (.92, -.10, 1.04), (1.10, -.85, 1.16)], (0,) * 4)); G = np.maximum(G, yk(.34, .22, H.cubuk(Q, [(.62, -.30, -.10), (.56, .35, -.72), (.38, 1.10, -1.06), (0, 1.62, -1.12)], (0,) * 4)))
    G = np.maximum(G, yk(.16, .09, H.cubuk(Q, [(.36, 1.95, -.05), (.44, 1.0, -.06), (.60, .1, -.12)], (0,) * 3))); B = np.maximum(G, yk(.24, .10, np.abs(x) + np.abs(z - .55 + y * .16) * .7)); return np.stack([R, G, B], 1)


def dilim(i):
    """yerden kalkan kama taş: beş köşeli, keskin kenarlı kıymık; dibi başlangıçta, ucu eğri kırık"""
    r = np.random.default_rng(40 + i); a = np.sort(r.uniform(-.35, .35, 5) + np.arange(5) * 2 * np.pi / 5); w, k = ((.62, .20), (.46, .26), (.74, .16))[i]; ux = (.22, -.18, .30)[i]
    V = []
    for z, o, e in ((-.45, .92, 0.), (.25, 1.0, .02), (.78, .72, .10), (1.22, .30, .24)):
        t = r.uniform(.86, 1.14, 5); V += [(math.cos(q) * w * o * g + ux * e * 3, math.sin(q) * k * (o * .7 + .3) * g, z + math.cos(q) * .22 * e * 4 * (1 if i % 2 else -1)) for q, g in zip(a, t)]
    F = [[n * 5 + m, n * 5 + (m + 1) % 5, (n + 1) * 5 + (m + 1) % 5, (n + 1) * 5 + m] for n in range(3) for m in range(5)] + [[15, 16, 17, 18, 19]]
    return renkli((np.array(V), F), '756C64', 'F4EEE6', tohum=i, sik=1.5)


def j_kapi_hayvan():
    T = Teknik('kapi_hayvan')
    def yap(ad, f, a, b, s, renk): V, F = H.ag(f, a, b, s); print(ad, len(V), len(F)); T.kati(ad, [(V, F, renk(V))], 180)
    yap('kaplan', kaplan_ust, (-1.9, -1.4, -1.0), (1.9, 1.95, 1.8), .042, renk_kaplan); yap('cene', kaplan_alt, (-1.15, -.65, -1.8), (1.15, 1.55, -.2), .042, renk_kaplan)
    for k in range(3): yap('yele%d' % k, yele(k), (-1.9, -4.1, -1.5), (1.9, .4, 2.1), .055, renk_yele)
    yap('ejder', ejder_f, (-1.7, -2.8, -1.95), (1.7, 2.6, 2.1), .05, renk_ejder); T.kati('dilim', [dilim(i) for i in range(3)], 12); T.bitir()


if __name__ == '__main__': calistir(globals())
