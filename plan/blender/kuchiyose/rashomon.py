"""Rashōmon kapısı (referans refs/kuchiyose_jutsu/rashomon, goju): kara demir iblis yüzü (perçinli kaş, amber göz, iri burun, sırıtan
dişler), kenarı oyma çerçeve, altın madalyon, çatı başlığı + halka, yanlarda zincirli ağırlık. Beş katın çerçeve deseni ayrı:
0 kırmızı alev · 1 mor taç yaprak · 2 zeytin pul · 3 krem bulut sarmalı · 4 kahve topuz. Ayrıca çatlak katmanı ve kırık parçalar.
Blender: x en, +y ön (oyunda -Z), z yukarı; ölçü oyundaki çarpışma kutularıyla aynı (panel 9 x 10 m, direk 12 m, çatı 13 m)."""
import sys, os, math
B = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, B); sys.path.insert(0, os.path.join(B, '..', 'katon'))
import numpy as np
from kgrup2 import A, Teknik, calistir, sup, boru, kutu, renkli, birlestir, h3, boya
R = np.random.default_rng(7)


def kure(c, rx, ry, rz, n=14, m=9, e=2.):
    return sup([(np.array(c, float) + [0, 0, rz * math.cos(t)], (rx * math.sin(t) + 1e-3, 0, 0), (0, ry * math.sin(t) + 1e-3, 0), e) for t in np.linspace(0, np.pi, m)], n)


def dis(c, w, L, d, ince=.45):
    c = np.array(c, float); d = np.array(d, float); d /= np.linalg.norm(d)
    return sup([(c + d * L * u, (w * (1 - u) ** .8 + .01, 0, 0), (0, w * ince * (1 - u) + .01, 0), 2.2) for u in np.linspace(0, 1, 6)], 10)


def dil(p0, yon, uz, r0, kiv, n=9):
    """oyma çerçeve dili: kökten dışa çıkıp yukarı kıvrılır, ucu sivri"""
    p0 = np.array(p0, float); y = np.array(yon, float); y /= np.linalg.norm(y); yol = []; r = []
    for u in np.linspace(0, 1, n):
        q = y * (1 - kiv * u) + np.array([0, 0, 1.]) * kiv * u * 1.2; q /= np.linalg.norm(q)
        yol.append(p0 + q * uz * u + np.array([0, .25 * math.sin(u * 3), 0])); r.append(r0 * (1 - u) ** .9 + .03)
    return boru(yol, r, 9)


DESEN = [('4A0E0C', 'C2362A'), ('4E3A52', 'B79CB8'), ('3A3A26', '8A8A5E'), ('8A8270', 'F2ECD8'), ('3E2A1C', '9C7A58')]


def cerceve(k):
    P = []; a, b = DESEN[k]
    kenar = [((-5.3, .45, z), (-1, 0, .3)) for z in np.linspace(.6, 10.0, 11)] + [((5.3, .45, z), (1, 0, .3)) for z in np.linspace(.6, 10.0, 11)] + \
            [((x, .45, 11.0), (x * .15, 0, 1)) for x in np.linspace(-5.0, 5.0, 9)]
    for i, (p, y) in enumerate(kenar):
        p = np.array(p) + [0, R.uniform(-.15, .15), 0]
        if k == 0:   P.append(renkli(dil(p, y, R.uniform(2.6, 3.6), R.uniform(.62, .78), .75), a, b, tohum=i, sik=2.))       # alev dilleri
        elif k == 1: P.append(renkli(dil(p, y, R.uniform(2.0, 2.8), R.uniform(.7, .9), .4, 7), a, b, tohum=i))             # taç yaprak
        elif k == 2:                                                                                                         # üst üste pul
            for j in range(2): P.append(renkli(kure(p + np.array(y) * (.6 + 1.0 * j), .9 - .15 * j, .35, .75 - .1 * j, 10, 7, 2.6), a, b, tohum=i + j))
        elif k == 3:                                                                                                         # bulut sarmalı
            q = [p + np.array(y) * .5 + np.array([.8 * math.cos(t), 0, .8 * math.sin(t)]) * (1 - t / 9) for t in np.linspace(0, 8, 22)]
            P.append(renkli(boru(q, np.linspace(.28, .08, 22), 8), a, b, tohum=i)); P.append(renkli(kure(p + np.array(y) * .3, .5, .3, .5), a, b, tohum=i))
        else:        P.append(renkli(kure(p + np.array(y) * .7, .8, .45, .8, 12, 8), a, b, tohum=i)); P.append(renkli(kure(p + np.array(y) * 1.65, .48, .3, .48, 10, 6), a, b, tohum=i + 50))
    return P


def kapi(k):
    P = cerceve(k)
    P.append(renkli(kutu((0, 0, 5.15), (9.0, 1.1, 10.2), .25), '22242C', '4C505E', sik=1.6))                                # demir panel
    for s in (-1, 1):
        P.append(renkli(kutu((5.0 * s, -.1, 6.0), (.8, 1.2, 12.0), .12), '2A1410', '5C2A20', sik=2.))                     # direk
        P.append(renkli(kure((1.55 * s, .58, 8.25), 1.55, .32, .62, 16, 9), '2A2C34', '5C6070'))                           # kaş
        for j in range(9): a = j / 8; P.append(renkli(kure((s * (.45 + 2.3 * a), .86, 8.35 + .38 * math.sin(a * 3.1) - .15), .07, .06, .07, 8, 5), '1A1B20', '3E414C'))   # perçin
        P.append(renkli(kure((1.5 * s, .62, 7.25), 1.0, .26, .82, 18, 10), 'B8B49A', 'F4F0DC'))                             # göz akı
        P.append(renkli(kure((1.42 * s, .86, 7.22), .44, .06, .44, 16, 8), '7A5414', 'C89A3A'))                            # amber iris
        P.append(renkli(kure((1.40 * s, .93, 7.22), .17, .03, .17, 12, 6), '0E0A06', '2A2016'))
        P.append(renkli(kure((.5 * s, 1.30, 5.05), .36, .2, .32, 12, 7), '050406', '121014'))                               # burun deliği
        for z in (1.25, 9.25): P.append(renkli(sup([((4.05 * s, .56 + d, z), (.55 - d, 0, 0), (0, 0, .55 - d), 9 if d else 2) for d in (0, .08, .16)], 16), '6A5214', 'E0B44A'))   # altın madalyon
        ch = [(4.4 * s + .05 * math.sin(z * 7), .95, z) for z in np.linspace(10.5, 5.6, 26)]                                  # zincir + ağırlık
        for j in range(len(ch) - 1):
            c = (np.array(ch[j]) + ch[j + 1]) / 2; t = np.linspace(0, 2 * np.pi, 12); rr = np.array([.09 * np.cos(t), 0 * t, .17 * np.sin(t)]).T
            if j % 2: rr = rr[:, [1, 0, 2]]
            P.append(renkli(boru(list(c + rr), .035, 6), '15161A', '4A4C54'))
        P.append(renkli(kutu((4.4 * s, .95, 5.1), (.55, .55, .7), .05), '1A1A1E', '50525A'))
    P.append(renkli(kure((0, 1.0, 5.75), 1.45, .55, 1.25, 18, 10), '1C1D24', '50546A'))                                      # burun
    P.append(renkli(kure((0, .62, 3.55), 3.7, .16, 1.35, 22, 10), '3A0C0C', '7E2420'))                                      # ağız
    for i in range(11):
        x = -3.1 + 6.2 * i / 10; z = 4.45 - .55 * (x / 3.2) ** 2 * -1 - .35
        P.append(renkli(dis((x, .78, z + .15), .27, .75, (0, .1, -1)), 'B8B294', 'F2EEDA'))                                 # üst diş
        P.append(renkli(dis((x * .92, .78, 2.55 + .45 * (x / 3.2) ** 2), .25, .7, (0, .1, 1)), 'B8B294', 'F2EEDA'))         # alt diş
    for s in (-1, 1): P.append(renkli(kutu((0, -.05, 10.75 + .0), (10.4, 2.2, .45), .08), '2A1410', '5C2A20'))               # kiriş
    cat = [((0, 0, 10.9 + 1.9 * u), (5.6 * (1 - u) + .25, 0, 0), (0, 1.6 * (1 - u) + .2, 0), 1.25) for u in np.linspace(0, 1, 7)]
    P.append(renkli(sup(cat, 4), '1E1612', '5A4636', sik=6.))                                                                # çatı
    P.append(renkli(kutu((0, 0, 12.85), (.9, .9, .35), .04), 'BDB8A8', 'F0ECE0'))                                            # beyaz bant
    t = np.linspace(0, 2 * np.pi, 20); P.append(renkli(boru(list(np.array([.5 * np.cos(t), 0 * t, 13.55 + .5 * np.sin(t)]).T), .13, 8), '1A1612', '4A4038'))   # halka
    return birlestir(*P)


def j_rashomon():
    T = Teknik('rashomon')
    T.kati('kapi', [kapi(k) for k in range(5)], 35)
    cz = []                                                                                                                 # çatlak: alından burna, yanaklara dallanır
    for yol in ([(.2, 10.0), (-.1, 8.9), (.15, 7.6), (-.05, 6.6)], [(.15, 7.6), (1.2, 6.4), (2.4, 5.9), (3.6, 4.4)], [(-.05, 6.6), (-1.5, 5.6), (-2.9, 6.2), (-4.2, 5.4)], [(-1.5, 5.6), (-1.9, 3.9)], [(2.4, 5.9), (2.9, 7.6), (3.9, 8.6)]):
        q = A.egri([(x, .66, z) for x, z in yol], 14); q[:, 1] = .64 + .05 * np.sin(q[:, 2] * 4) + .02
        cz.append(renkli(boru(list(q), np.linspace(.09, .03, len(q)), 5), '060506', '18161A'))
    T.kati('catlak', [birlestir(*cz)], 30)
    K = []                                                                                                                  # kırık: kenarı keskin demir dilimleri
    for i in range(7):
        v, f = kutu((0, 0, 0), (R.uniform(1.2, 2.6), R.uniform(.5, 1.0), R.uniform(1.2, 2.4)), .05)
        v = v * (1 + .25 * (A.gurultu(v * 1.7, 0, i) - .5))[:, None]; K.append(birlestir(renkli((v, f), '22242C', '4C505E', tohum=i)))
    T.kati('kirik', K, 30); T.bitir()


if __name__ == '__main__': calistir(globals())
