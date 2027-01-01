"""futon_kazekiri_no_jutsu - kesici rüzgâr dalgası (42 m/sn, yarıçap 1, delip geçer).
Fikir: kalınlığı olmayan kesik. Yatay, gergin, uzun koyu yarık; içinden ışık sızar, iki ucu tel gibi geriye kıvrılır. Hedefte önce yalnız ince beyaz
bir çizgi durur, sonra kesiğin üstü ve altı birbirinden kayar. Yolda biçilen ot uçları havada asılı kalır."""
from hava import *
PALET = hava_rengi(-1)
PRE = .18; HEDEF = 10.
ANLAR = [-.14, -.04, 0, .04, .08, .13, .19, .26, .31, .38, .48, .75]; SON = 1.2
YAKIN = [(-.05, (2.4, 2.6, 1.7), (0, .4, 1.2), 45), (.04, (2.8, 2.9, 2.0), (0, 1.2, 1.2), 48), (.16, (3.4, 8.6, 2.1), (0, 6.6, 1.2), 45), (.27, (3.4, 7.4, 2.0), (0, 10, 1.1), 45), (.36, (3.4, 7.4, 2.0), (0, 10, 1.1), 45), (1.0, (2.6, 6.0, 2.4), (0, 8.5, 0), 50)]


def kesik(k, en, geri, kal=1., n=21, dal=0., uz=0.):
    v = np.linspace(-1, 1, n); p = np.stack([v * en, -geri * np.abs(v) ** 1.7 - uz * np.maximum(0, np.abs(v) - .75) ** 1.3 * 4, dal * np.sin(v * 5) + .05 * v], 1); w = .115 * kal * (1 - np.abs(v) ** 1.6) ** .9 + .002
    k.serit(p, w, ust=(0, -.25, 1), kal=.42, bant=(3, 0, 0), alt=(0, 2), kontur=.026); k.serit(p + [0, .045 * kal, .0], w * .34, ust=(0, .2, 1), kal=1.1, bant=(3, 3, 3), alt=(3, 3), kontur=0)


def savurma(k, t):
    """kolun çizdiği yay: sağdan sola açılan tek ince çizgi, ardından iki gölge çizgisi"""
    q = t / .22
    for j, (g, w, r) in enumerate(((0, .075, 1.05), (.12, .04, .92), (.2, .03, 1.18))):
        a = pencere(lambda u: V3(np.sin(1.5 - 3.0 * u) * r, .25 + np.cos(1.5 - 3.0 * u) * r * .85, .10 * np.sin(u * 3) - .06 * j), (q - g) * 1.6 - .75, (q - g) * 1.6 + .1, 13)
        if a is not None: k.serit(a, uc(13, w, .75), kal=.4, kontur=.016)


def mermi(k, t):
    m = int(round(t / .03)) % 6; kesik(k, 1.75 + .06 * (m % 2), .55, 1 + .12 * (m % 3), dal=.025 * (-1) ** m)
    for j in range(2):                                                                                        # gerisinde kalan ince yankı kesikleri
        v = np.linspace(-.8 + .3 * j, .75 - .15 * j, 11) ; p = np.stack([v * 1.6, -.55 * np.abs(v) ** 1.7 - .55 - .5 * j - .10 * (m % 3), .04 * (-1) ** j + 0 * v], 1); k.serit(p, uc(11, .035 - .01 * j, .5), kal=.5, kontur=.012)
    for i in range(8):
        s = 1 if i % 2 else -1; x = s * (1.05 + .75 * sa(i, 1)); f = (sa(i, 2) + m / 6) % 1; y0 = -.5 * abs(x / 1.75) ** 1.7 - .25 - 1.3 * f; p = np.array([[x * (1 + .04 * w), y0 - (.35 + .5 * sa(i, 3)) * w, .03 * np.sin(i) + 0 * w] for w in np.linspace(1, 0, 5)]); k.serit(p, uc(5, .026, .6), kal=.5, kontur=.010)
    for i in range(7): f = (sa(i, 7) + m / 6) % 1; k.ot(V3((sa(i, 5) - .5) * 3, -.4 - 2.2 * f, -.45 + .5 * np.sin(np.pi * f)), V3(np.sin(i + m), np.cos(i * 2 + m), .5), .16, .03, i=i)


def carpma(k, t):
    """.0-.10 yalnız çizgi durur; sonra üst ve alt yarı ters yönlere kayar, kesikten kıymık saçılır"""
    v = np.linspace(-1, 1, 17)
    if t < .10: q = ss(0, .05, t); k.serit(np.stack([v * 2.1 * (.4 + .6 * q), 0 * v, .16 * v], 1), .050 * (1 - np.abs(v)) ** .6 + .002, ust=(0, -1, .1), kal=.6, bant=(3, 3, 3), alt=(3, 3), kontur=.030); return
    q = (t - .10) / .5; o = 1 - (1 - min(1, q)) ** 3; s_ = ss(.35, 1, q)
    for s in (1, -1):
        p = np.stack([v * 2.1 + s * .55 * o, -.10 * o - .15 * v ** 2 * o, .16 * v + s * (.07 + .22 * o)], 1); k.serit(p, (.13 * (1 - np.abs(v)) ** .7) * (1 - .8 * s_) + .002, ust=(0, -1, s * .6), kal=.35, bant=(3, 2, 1) if s > 0 else (1, 2, 3), kontur=.024)
        for i in range(8):
            x = (sa(i, 6 + s) - .5) * 3.6; L = (.4 + 1.5 * sa(i, 3 + s) ** 2) * o; d = bir(V3(s * (1.1 + .5 * sa(i, 1)), -.5, s * (.12 + .5 * sa(i, 2) ** 2))); g = np.linspace(L * ss(.1, 1, q) * .9, L + .1, 5); k.serit(V3(x, 0, .08 * x + s * .1) + d * g[:, None], uc(5, .05 * (1 - .6 * s_), .35), ust=(0, -1, 0), kal=.45, kontur=.015)
    T = t - .1
    for i in range(12): v_ = V3((sa(i, 1) - .5) * 5, -1 + sa(i, 2), 1 + 3 * sa(i, 3)); p = V3((sa(i, 4) - .5) * 2.6, 0, 0) + v_ * T - V3(0, 0, 6 * T * T); p[2] = max(-1.05, p[2]); k.kiymik(p, .09 + .06 * sa(i, 5), i, T * 12) if i % 3 else k.yaprak(p, .10, i, T * 9)


def bicme(k, t):
    """yol boyunca (10 m) biçilen ot: kesik uçlar cephe geçince fırlar, asılı kalır, süzülür. Yerde ince tek yarık"""
    b = 1 - ss(5., 6, t); u = np.linspace(0, 1, 15); F = min(1, t / .24); y = u * 10 * F; k.yer(np.stack([.05 * np.sin(y * 2.3), y, 0 * y], 1), uc(15, .065 * b + .001, .2, .35), 4); k.yer(np.stack([.05 * np.sin(y * 2.3) + .01, y, 0 * y], 1), uc(15, .026 * b + .001, .2, .35), 0, h=.024, zem=0.)
    for i in range(64):
        x = (sa(i, 1) - .5) * 3.6; yy = 10 * sa(i, 2); q = t - yy / 42; e = V3(.12 * np.sin(i), .12, .9)
        if q < 0: k.ot(V3(x, yy, 0), e, .34, i=i); continue
        k.ot(V3(x, yy, 0), e, .13 * (.1 + .9 * b), .035, kiv=0., i=i)
        z = .2 + 1.1 * (1 - np.exp(-5 * q)) * (.4 + .6 * sa(i, 3)) - max(0, q - .35) * .9
        if z > .03 and q < 1.6: k.ot(V3(x + .5 * q * np.sin(i + q * 3), yy + .8 * (1 - np.exp(-3 * q)), z), V3(np.sin(i + q * 6), np.cos(i * 1.7 + q * 5), .4), .20, .032, i=i)


def uret(bpy=None):
    T = Teknik('futon_kazekiri_no_jutsu'); T.parca('savurma', [0, .025, .055, .085, .12, .155, .19], .22, savurma, yirt_bas=.8); T.parca('mermi', np.arange(6) * .03, .18, mermi, True); T.parca('carpma', [0, .03, .10, .13, .165, .21, .26, .32, .39, .47], .6, carpma, yirt_bas=.7)
    T.parca('bicme', [0, .05, .10, .16, .23, .31, .40, .50, .62, .76, .92, 1.1, 1.3, 1.65, 5., 5.4, 5.7], 6., bicme, yirt_bas=.98); T.bitir(PALET, bpy)


def olaylar(t, agiz):
    s = (HEDEF - .9) / 42; L = [('savurma', t + .06, V3(0, .05, 1.28), (0, 1, 0), 1.)]
    if 0 <= t < s: L.append(('mermi', t, V3(0, .9 + 42 * t, 1.25), (0, 1, 0), min(1, .5 + 9 * t)))
    return L + [('carpma', t - s, V3(0, HEDEF, 1.15), (0, 1, 0), 1.), ('bicme', t, V3(0, .9, 0), (0, 1, 0), .95)]
