"""Çağrılan kapıların ve tabutların hareketli ekleri: demir tokmak (dönme noktası başlangıçta), kıvrık saçak (üç ayrı yükseklik),
taş eşik yarısı, tabutun kabarttığı dikdörtgen toprak, kapak aralığından görünen çatlak çizgili beden.
Blender: x en, +y ön (oyunda -Z), z yukarı; kapı ölçüsü rashomon.py ile aynı."""
import sys, os, math
B = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, B); sys.path.insert(0, os.path.join(B, '..', 'katon'))
import numpy as np
from kgrup2 import A, Teknik, calistir, sup, boru, kutu, renkli, birlestir
from rashomon import kure
R = np.random.default_rng(11)


def tokmak():
    t = np.linspace(-.42 * np.pi, 1.42 * np.pi, 26); q = np.array([.62 * np.cos(t), 0 * t + .05, -.72 - .74 * np.sin(t) * -1 * -1]).T
    q[:, 2] = -.72 - .72 * np.sin(t + np.pi)                       # halka pimden sarkar, dibi kalın
    r = .10 + .11 * np.clip((-q[:, 2] - .7) / .74, 0, 1)
    P = [renkli(boru(list(q), r, 9), '17181E', '6B7080')]
    P.append(renkli(kure((0, .05, -1.44), .30, .24, .25, 12, 8), '241A0C', 'C89A3A'))
    P.append(renkli(kure((0, .0, 0), .24, .26, .24, 12, 8), '241A0C', 'E0B44A'))
    return birlestir(*P)


def sacak(k):
    """ucu yukarı kıvrılan kiremit saçak; k arttıkça ikinci kat ve daha dik uç"""
    P = []; kat = [(11.05, 6.7, 1.9, 1.0 + .35 * k)] + ([(12.35 + .25 * k, 4.6 + .3 * k, 1.5, .9 + .3 * k)] if k else [])
    for z0, W, D, kiv in kat:
        for s in (-1, 1):                                           # ön ve arka eğim
            n = 17
            for i in range(n):                                      # yan yana kiremit sırtları: her biri mahyadan saçağa
                x = -W + 2 * W * i / (n - 1); u = abs(x) / W; up = kiv * u ** 3.2
                yol = [(x * .90, s * .15, z0 + .95 + up * .8), (x * .95, s * D * .5, z0 + .42 + up * .9), (x, s * D, z0 + .06 + up)]
                P.append(renkli(boru(yol, [.30, .34, .36], 7), '14100E' if i % 2 else '1B1512', '5A4636' if i % 2 else '6A5442', tohum=i))
        xs = np.linspace(-W - .25, W + .25, 25); ust = [(x * .92, 0, z0 + 1.10 + kiv * (abs(x) / W) ** 3.2 * .85) for x in xs]
        P.append(renkli(boru(ust, .26, 8), '3A1410', '8A3A2C'))      # mahya
        for s in (-1, 1): P.append(renkli(boru([(x, s * (D + .1), z0 - .16 + kiv * (abs(x) / W) ** 3.2) for x in xs], .13, 6), '4A0E0C', 'A8402E'))   # alın tahtası
        for q in (-1, 1): P.append(renkli(kure((q * (W * .94 + .3), 0, z0 + 1.15 + kiv * .92), .34, .26, .42, 10, 7), '6A5214', 'E0B44A'))        # uç süsü
    return birlestir(*P)


def esik():
    v, f = kutu((0, 0, .16), (5.6, 1.7, .46), .10); v = v + (A.gurultu(v * 1.1, 0, 5) - .5)[:, None] * .16
    P = [renkli((v, f), '3E3A38', '8C857C', sik=2.)]
    for i in range(4): P.append(renkli(kutu((-2.0 + 1.35 * i, .80, .22), (.07, .12, .26), .01), '1E1B1A', '33302D'))
    return birlestir(*P)


def kabarik():
    """tabutun sınırını çizen, ortasından kabaran dört uzun plaka + köşe parçaları"""
    P = []
    for x, y, w, d, ex, ey in ((0, .46, 1.25, .34, 0, 1), (0, -.46, 1.2, .34, 0, -1), (.60, 0, .34, .66, 1, 0), (-.60, 0, .34, .62, -1, 0), (.2, .1, .62, .5, .3, .5), (-.32, -.08, .5, .56, -.5, -.3)):
        v, f = kutu((0, 0, 0), (w, d, .16), .03); v = v * (1 + .22 * (A.gurultu(v * 3, 0, int(9 + x * 7 + y * 13)) - .5))[:, None]
        e = .34 if ex or ey else 0; z = v[:, 2] - (v[:, 0] * ex + v[:, 1] * ey) * .55 + .10
        P.append(renkli((np.stack([v[:, 0] + x, v[:, 1] + y, z], 1), f), '3A2E27', '7E6B5C', tohum=int(20 + x * 5)))
    return birlestir(*P)


def beden(k):
    """tabutun içinde duran karanlık beden; teninde açık çatlak çizgileri"""
    a, b = '0B090C', '2C2730'; o = .06 * (1 if k else -1); P = []
    P.append(renkli(sup([((o * .2, 0, .95), (.15, 0, 0), (0, .10, 0), 2.4), ((0, 0, 1.15), (.14, 0, 0), (0, .10, 0), 2.4), ((0, 0, 1.42), (.21, 0, 0), (0, .12, 0), 2.6), ((0, 0, 1.52), (.10, 0, 0), (0, .08, 0), 2)], 14), a, b))
    P.append(renkli(kure((o, .03, 1.72 + .03 * k), .115, .125, .15, 14, 9), '1A161A', '57505A'))
    for s in (-1, 1):
        P.append(renkli(boru([(s * .20, 0, 1.45), (s * .27, .01, 1.20), (s * .25, .05, .92)], [.065, .055, .042], 8), a, b))
        P.append(renkli(boru([(s * .09, 0, .98), (s * .10, .02, .55), (s * .10, 0, .10)], [.09, .07, .05], 8), a, b))
    for yol in ([(-.06, 1.82), (-.02, 1.75), (-.05, 1.68), (0, 1.61)], [(.07, 1.80), (.04, 1.72), (.08, 1.66)], [(-.10, 1.47), (-.03, 1.38), (-.07, 1.28), (.02, 1.16)], [(-.03, 1.38), (.07, 1.33), (.12, 1.24)], [(.10, 1.46), (.13, 1.38)]):
        q = [(x + (o if z > 1.55 else 0), .165 if z > 1.55 else .135, z) for x, z in yol]
        P.append(renkli(boru(q, np.linspace(.011, .005, len(q)), 5), 'B8A890', 'F4E8CC'))
    return birlestir(*P)


def j_kapi_ek():
    T = Teknik('kapi_ek')
    T.kati('tokmak', [tokmak()], 30); T.kati('sacak', [sacak(k) for k in range(3)], 35); T.kati('esik', [esik()], 30)
    T.kati('kabarik', [kabarik()], 30); T.kati('beden', [beden(k) for k in range(2)], 40); T.bitir()


if __name__ == '__main__': calistir(globals())
