"""kazanami - yere vurulan avuçtan üç halka rüzgâr dalgası (5, 8, 11 m; .16 arayla; avuç yere bırakıştan .25 sn sonra değer).
Fikir: zemin su gibi dalgalanır. Halka tek parça değil, üst üste binen kiremit gibi kısa dalga sırtlarından; otlar dalga geçerken dışa eğilip geri doğrulur."""
from hava import *
PALET = hava_rengi(1)
PRE = .25; HEDEF = 0.; VUR = .25
ANLAR = [-.15, 0, .14, .25, .30, .36, .43, .51, .60, .70, .85, 1.4]; SON = 1.9
BAKIS = dict(yan=((13.5, 0, 4.6), (0, 0, .5), 60), on=((-2.5, 13.5, 5.2), (0, 0, .4), 56), uc=((8.5, -8.5, 7.0), (0, .5, 0), 60))
YAKIN = [(.10, (2.6, 2.9, 1.9), (0, .2, .9), 46), (.27, (3.4, 3.6, 1.9), (0, .3, .5), 50), (.42, (8, 4.5, 2.6), (1.5, 1, .4), 52), (.62, (10.5, 6.5, 3.2), (3, 2, .4), 54), (1.6, (3.6, 3.6, 3.2), (0, .3, 0), 52), (-.05, (2.6, 2.9, 1.9), (0, .2, 1.1), 46)]
RR = (5., 8., 11.)


def don(j, t): return max(0, min(1, (t - .16 * j) / (.40 + .07 * j)))


def dalga(k, t):
    for j in range(3):
        q = don(j, t)
        if q <= 0 or t > .16 * j + .40 + .07 * j + .14: continue
        o = 1 - (1 - q) ** 2; R = .45 + (RR[j] - .45) * o; s_ = ss(.55, 1.25, (t - .16 * j) / (.40 + .07 * j)); n = (10, 14, 18)[j]; h = (.55, .72, .60)[j] * np.sin(np.pi * min(1, .18 + q * .7)) * (1 - .6 * s_)
        for i in range(n):
            y = TP / n * (.62 + .25 * sa(i, j)); a0 = i * TP / n + j * .4 + .10 * (sa(i, 5 + j) - .5); v = np.linspace(-1, 1, 11); a = a0 + v * y; e = R * (1 + .035 * (i % 2) + .05 * (sa(i, 8 + j) - .5)) - .30 * h * v ** 2 + .22 * h * v; z = .05 + h * (.55 + .7 * sa(i, 2 + j)) * (1 - v ** 2) ** .8; d = np.stack([np.cos(a), np.sin(a), 0 * a], 1)
            k.serit(d * (e + .45 * z)[:, None] + np.outer(z, [0, 0, 1]), (.10 + .26 * h) * (1 - np.abs(v) ** 2.4) * (1 - .5 * s_) + .002, ust=d * .75 + [0, 0, .6], kal=.18, bant=(3, 2, 1), alt=(1, 1), kontur=.024)
        for i in range(n):                                                                                    # sırtın ayağında sürüklenen hava çizgisi
            a0 = i * TP / n + .2; v = np.linspace(-1, 1, 7); a = a0 + v * .10; k.serit(np.stack([np.cos(a) * R * 1.03, np.sin(a) * R * 1.03, .06 + .05 * (1 - v ** 2)], 1), uc(7, .075 * (1 - .6 * s_) * (.4 + .6 * o), .5), ust=(0, 0, 1), bant=(2, 3, 1), alt=(1, 1), kal=.4, kontur=.014)
        for i in range(10):
            a = i * GA + j; T = (t - .16 * j); r = R * (.86 + .1 * sa(i, 3)); p = V3(np.cos(a) * r, np.sin(a) * r, .05 + max(0, (1.2 + 2 * sa(i, 4)) * T * 2.2 - 5.5 * T * T)); k.yaprak(p, .13, i, t * 12) if i % 2 else k.tas(p, .03 + .06 * sa(i, 6), i, t * 12)
    if t < .13:                                                                                               # avucun altından dört yana kaçan basınç
        q = t / .13
        for i in range(9): a = i * TP / 9 + .3 * sa(i); b = (.7 + .7 * sa(i, 1)) * (.5 + .5 * q); d = V3(np.cos(a), np.sin(a), .16); k.serit(d * np.linspace(b * .7 * q, b, 6)[:, None] + [0, 0, .06], uc(6, .10, .3), ust=(0, 0, 1), bant=(3, 3, 2), alt=(3, 3), kal=.35, kontur=.022)


def iz(k, t):
    """avuç altında çökük + çatlak; halka halka yatıp doğrulan ot; dalganın bıraktığı kopuk toprak yayları"""
    b = 1 - ss(6., 7, t); g = min(1, t / .06)
    a = np.linspace(0, TP, 13)[:-1]; r = np.array([.24 + .08 * sa(i, 5) for i in range(12)]) * g * (.4 + .6 * b); j = np.arange(12); k.ekle(np.vstack([np.stack([np.cos(a) * r, np.sin(a) * r, 0 * a + .02], 1), [[0, 0, .02]]]), np.stack([j, (j + 1) % 12, 0 * j + 12], 1), 4, .99, 1.)
    for i in range(7): u = np.linspace(0, 1, 7); q = i * TP / 7 + .3 * sa(i, 1); L = (.5 + .7 * sa(i, 2)) * g; s = q + .25 * np.sin(u * 5 + i) * u; k.yer(np.stack([np.cos(s) * (.12 + L * u), np.sin(s) * (.12 + L * u), 0 * u], 1), .035 * (1 - u) * b + .001, 0, h=.026, zem=0.)
    for m in range(3):
        for i in range(9):
            if sa(i, m + 30) < .3: continue
            v = np.linspace(-1, 1, 9); q = i * TP / 9 + m + v * .22; R = RR[m] * (.93 + .06 * sa(i, m)) - .5; o = ss(.16 * m + .22, .16 * m + .36, t); k.yer(np.stack([np.cos(q) * R, np.sin(q) * R, 0 * q], 1), uc(9, (.07 + .10 * sa(i, m + 4)) * o * b + .001, .5), 4 + (i % 3 == 0), h=.012)
    for i in range(170):
        r = .7 + 10 * sa(i, 1) ** .7; q = i * GA; e = 0.
        for m in range(3):
            if r > RR[m] + .3: continue
            x = min(1, (r - .45) / (RR[m] - .45)); tv = .16 * m + (.40 + .07 * m) * (1 - np.sqrt(max(0, 1 - x))); y = t - tv; e = max(e, ss(-.02, .03, y) * np.exp(-max(0, y) * 3.4) if y > -.02 else 0)
        k.ot(V3(np.cos(q) * r, np.sin(q) * r, 0), V3(np.cos(q), np.sin(q), 0) * .95 * e + V3(0, 0, .85) * (1 - .85 * e), (.28 + .16 * sa(i, 3)) * (.15 + .85 * b), .034, i=i)


def topla(k, t):
    """kalkan avuca yerden dik çıkan kısa çizgiler (döngü .4)"""
    for i in range(9): f = (t / .4 + sa(i, 1)) % 1; a = i * GA; yol = lambda u: V3(np.cos(a + u * 1.5) * .75 * (1 - u) ** .7, np.sin(a + u * 1.5) * .75 * (1 - u) ** .7, -1.35 * (1 - u)); p = pencere(yol, f * 1.4 - .4, f * 1.4, 8); p is None or k.serit(p, uc(8, .036, .65), ust=(np.cos(a), np.sin(a), 0), kal=.45, kontur=.011)


def uret(bpy=None):
    T = Teknik('kazanami'); T.parca('topla', np.arange(6) / 15, .4, topla, True); T.parca('dalga', [0, .035, .07, .11, .155, .20, .25, .30, .355, .41, .47, .54, .61, .69, .78, .88], .98, dalga, yirt_bas=.8)
    T.parca('iz', [0, .04, .08, .12, .16, .21, .27, .33, .40, .48, .57, .68, .8, .95, 1.15, 1.45, 6., 6.4, 6.7], 7., iz, yirt_bas=.98); T.bitir(PALET, bpy)


def olaylar(t, agiz):
    e = V3(.12, .42, 0); L = [('dalga', t - VUR, e, (0, 1, 0), 1.), ('iz', t - VUR, e, (0, 1, 0), 1.)]
    return L + ([('topla', t + PRE, V3(.28, .02, 1.72), (0, 1, 0), 1., dict(omur=PRE + .08))] if t < .08 else [])
