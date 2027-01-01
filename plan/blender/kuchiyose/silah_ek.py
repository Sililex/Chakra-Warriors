"""Silah Ustası'nın kendi parçaları: açılıp kapanan üç tırnaklı pençe (göbek + tırnak, dönme noktası tırnak kökünde), katlanmış kâğıttan
ejder başı (üst / alt çene), çivili dev demir topuz, topuzun kaldırdığı krater dudağı. Blender: x en, +y ön (oyunda -Z), z yukarı."""
import sys, os, math
B = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, B); sys.path.insert(0, os.path.join(B, '..', 'katon'))
import numpy as np
from kgrup2 import A, Teknik, calistir, sup, boru, kutu, renkli, birlestir
from rashomon import kure, dis
R = np.random.default_rng(23)
D1, D2 = '1B1D24', '78808F'


def gobek():
    P = [renkli(sup([((0, y, 0), (r, 0, 0), (0, 0, r), 5) for y, r in ((-.16, .05), (-.12, .085), (0, .10), (.05, .075), (.10, .03))], 12), D1, D2)]
    t = np.linspace(0, 2 * np.pi, 14); P.append(renkli(boru(list(np.array([0 * t, -.20 + .055 * np.cos(t), .055 * np.sin(t)]).T), .016, 6), D1, D2))
    for a in np.arange(3) * 2 * np.pi / 3: P.append(renkli(kure((.10 * math.sin(a), 0, .10 * math.cos(a)), .035, .04, .035, 8, 6), '6A5214', 'E0B44A'))
    return birlestir(*P)


def tirnak():
    """kökü başlangıçta; öne uzanıp içe (−z) kıvrılan, sırtı kalın orak"""
    n = 11; K = []
    for u in np.linspace(0, 1, n):
        a = u * 1.75; p = (0, .34 * math.sin(a) + .02 * u, .16 * math.sin(a * 1.15) - .20 * u ** 2.2)
        w = .040 * (1 - u) ** .7 + .004; h = .055 * (1 - u) ** .8 + .004; K.append((p, (w, 0, 0), (0, -h * math.sin(a * .9), h * math.cos(a * .9)), 2.6))
    return birlestir(renkli(sup(K, 10), D1, 'A9B2C0', sik=5.), renkli(kure((0, .13, .10), .05, .03, .045, 8, 6), D1, D2))


def ejder_ust():
    k1, k2 = 'A08C68', 'F6EEDA'; P = []
    P.append(renkli(sup([((0, y, z), (w, 0, 0), (0, 0, h), 5) for y, z, w, h in ((-.45, .10, .20, .16), (-.18, .16, .30, .22), (.10, .13, .27, .17), (.42, .06, .20, .10), (.74, .05, .17, .09), (.90, .03, .08, .05))], 12), k1, k2, sik=2.))
    for s in (-1, 1):
        P.append(renkli(sup([((s * .16, .16, .26), (.13, .02, 0), (0, .10, .05), 4), ((s * .24, -.05, .36), (.10, .02, 0), (0, .05, .03), 4), ((s * .30, -.30, .40), (.01, 0, 0), (0, .01, .01), 4)], 8), '7A1E1A', 'C8402E'))   # kırmızı kâğıt kaş
        P.append(renkli(kure((s * .235, .14, .19), .035, .075, .055, 10, 7), '0C0808', '1A1212'))
        P.append(renkli(kure((s * .262, .155, .195), .014, .032, .030, 8, 6), 'E0A020', 'FFE08A'))
        P.append(renkli(boru([(s * .14, -.20, .34), (s * .22, -.52, .56), (s * .20, -.90, .66), (s * .30, -1.18, .84)], [.055, .045, .030, .006], 6), '2A2018', '6A5442'))                                                       # boynuz
        P.append(renkli(boru([(s * .20, -.45, .46), (s * .34, -.62, .62), (s * .40, -.80, .60)], [.03, .02, .004], 5), '2A2018', '6A5442'))
        P.append(renkli(boru([(s * .13, .78, .06), (s * .38, .86, .16), (s * .60, .52, .04), (s * .82, .20, .20), (s * 1.0, -.25, .10)], [.022, .020, .016, .011, .003], 5), '7A1E1A', 'C8402E'))                                    # bıyık
        P.append(renkli(kure((s * .08, .86, .10), .035, .03, .025, 8, 5), '0C0808', '1A1212'))
        for j in range(5): P.append(renkli(dis((s * (.17 - .012 * j), .30 + .13 * j, -.02), .030, .10 + (.05 if j == 4 else 0), (0, .1, -1)), 'D8CCAA', 'FFFBEE'))
        for j in range(5):                                                                                                                   # yanak yelesi: katlı kâğıt dilimler
            a = -.5 + .32 * j; P.append(renkli(sup([((s * .24, -.30, .10 + .03 * j), (0, .07, 0), (.012, 0, .07), 6), ((s * (.24 + .42 * math.cos(a)), -.72 - .05 * j, .10 + .42 * math.sin(a)), (0, .01, 0), (.004, 0, .01), 6)], 6), 'B8A47C', 'FFF6E2', tohum=j))
    return birlestir(*P)


def ejder_alt():
    P = [renkli(sup([((0, y, z), (w, 0, 0), (0, 0, h), 5) for y, z, w, h in ((-.06, -.03, .20, .06), (.25, -.08, .18, .06), (.56, -.08, .14, .05), (.76, -.05, .06, .03))], 10), 'A08C68', 'EADFC4')]
    P.append(renkli(sup([((0, y, z), (w, 0, 0), (0, 0, .015), 3) for y, z, w in ((0, .035, .10), (.4, .02, .09), (.72, .05, .02))], 8), '7A1E1A', 'C8402E'))
    for s in (-1, 1):
        for j in range(4): P.append(renkli(dis((s * (.15 - .015 * j), .26 + .13 * j, -.03), .026, .09, (0, .1, 1)), 'D8CCAA', 'FFFBEE'))
    P.append(renkli(sup([((0, .10, -.12), (.10, 0, 0), (0, .06, 0), 6), ((.02, -.05, -.46), (.01, 0, 0), (0, .01, 0), 6)], 6), '7A1E1A', 'C8402E'))
    return birlestir(*P)


def topuz():
    """ayakları yerde olsun diye alt çivilerin ucu z=0; gövde merkezi 3.6"""
    c = np.array([0, 0, 3.6]); P = [renkli(kure(c, 2.55, 2.55, 2.45, 26, 17, 2.5), '16171D', '5E6474', sik=1.4)]
    for z, r in ((3.6, 2.60), (4.9, 2.22), (2.3, 2.22)):                                                                                    # dövme kuşaklar
        t = np.linspace(0, 2 * np.pi, 34); P.append(renkli(boru(list(np.array([r * np.cos(t), r * np.sin(t), 0 * t + z]).T), .17, 7), '241C18', '8A6A3A' if z == 3.6 else '6B7080'))
    for f, n, k in ((90, 1, 1.05), (52, 6, 1.), (14, 8, .95), (-24, 7, .9), (-60, 4, .8)):
        for j in range(n):
            a = 2 * np.pi * (j + .5 * (f % 4 > 0)) / n; e = math.radians(-f); y = np.array([math.cos(e) * math.cos(a), math.cos(e) * math.sin(a), math.sin(e)])
            P.append(renkli(dis(c + y * 2.35, .42 * k, 1.28 * k, y, 1.), '2A2D36', 'C4CCD8', sik=2.5)); P.append(renkli(kure(c + y * 2.42, .52 * k, .52 * k, .52 * k, 10, 6), '16171D', '4A4E5A'))
    P.append(renkli(sup([((0, 0, z), (r, 0, 0), (0, r, 0), 4) for z, r in ((5.8, .85), (6.3, .62), (6.6, .40), (9.4, .34), (9.6, .52), (9.9, .40))], 12), '241C18', '6B5038'))
    t = np.linspace(0, 2 * np.pi, 20); P.append(renkli(boru(list(np.array([.62 * np.cos(t), 0 * t, 10.4 + .62 * np.sin(t)]).T), .15, 8), D1, D2))
    return birlestir(*P)


def krater():
    P = []
    for i in range(19):
        a = 2 * np.pi * i / 19 + R.uniform(-.09, .09); r = R.uniform(4.3, 5.3); b = R.uniform(.7, 1.7) * (1.35 if i % 4 == 0 else 1.)
        v, f = kutu((0, 0, 0), (R.uniform(1.1, 2.0), R.uniform(.8, 1.3), b * 1.5), .12); v = v * (1 + .30 * (A.gurultu(v * 1.3, 0, i) - .5))[:, None]
        q = R.uniform(.35, .75); y, z = v[:, 1] * math.cos(q) + v[:, 2] * math.sin(q), -v[:, 1] * math.sin(q) + v[:, 2] * math.cos(q); v = np.stack([v[:, 0], y + r, z + b * .25], 1)   # dışa yatık levha
        k, s = math.cos(a), math.sin(a); P.append(renkli((np.stack([v[:, 0] * k - v[:, 1] * s, v[:, 0] * s + v[:, 1] * k, v[:, 2]], 1), f), '3A2E27', '8A7565', tohum=i))
    return birlestir(*P)


def j_silah_ek():
    T = Teknik('silah_ek')
    for ad, f in (('gobek', gobek), ('tirnak', tirnak), ('ejder_ust', ejder_ust), ('ejder_alt', ejder_alt), ('topuz', topuz), ('krater', krater)): T.kati(ad, [f()], 35)
    T.bitir()


if __name__ == '__main__': calistir(globals())
