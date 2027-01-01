"""futon_reppusho - el çırpmasıyla rüzgâr mermisi (30 m/sn, yarıçap .87).
Fikir: çırpışın kendisi uçar. İki içbükey hava yaprağı yolda açılıp açılıp kapanır, aralarındaki hava dik ışık çizgisi gibi sıkışır;
hedefte son kez kapanıp havayı yalnız YANLARA, yassı bir yelpaze hâlinde fışkırtır. Yerde atışa dik tek süpürme çizgisi kalır."""
from hava import *
PALET = hava_rengi(0.7)
PRE = .25; HEDEF = 9.
ANLAR = [-.2, -.08, 0, .04, .10, .18, .26, .32, .37, .45, .58, .85]; SON = 1.3
YAKIN = [(-.10, (2.2, 2.8, 1.8), (0, .4, 1.2), 45), (.03, (2.2, 2.8, 1.8), (0, .8, 1.2), 45), (.14, (3.0, 6.6, 1.9), (0, 5, 1.2), 42), (.33, (4.5, 5.2, 2.2), (0, 9, 1.1), 48), (.42, (4.5, 5.2, 2.2), (0, 9, 1.1), 48), (1.1, (3, 6, 2.6), (0, 9, 0), 48)]


def yaprak2(k, ac, boy=1.0, r=.95, kay=0., inc=1., e=0):
    """karşılıklı iki içbükey hava yaprağı; her biri üst üste binen dört dik dilim. ac: aralık (0 = kapalı)"""
    for s in (1, -1):
        for i in range(4):
            q = (i - 1.35) * .27; h = r * (.62, .84, 1.12, .92)[i] * (1 + .07 * np.sin(e * 1.7 + i * 2 + s)); v = np.linspace(-1, 1, 13); x = s * (.04 + ac * (.30 + .70 * np.cos(v * 1.45)) * (1 - .16 * i)); y = q * boy * 1.25 + kay - (.75 - .10 * i) * np.abs(v) ** 2.2 - .05 * s * (e % 2); p = np.stack([x, y, v * h + .05 * i], 1)
            k.serit(p, .105 * (.7, .85, 1.25, 1.)[i] * inc * (1 - np.abs(v) ** 1.5) + .002, ust=(s, .25, 0), kal=.26, kontur=.020, bant=(2, 3, 1) if s > 0 else (1, 3, 2))


def topla(k, t):
    """eller açılırken aradaki hava iki avuca kısa yaylarla yapışır (döngü .4)"""
    for i in range(10):
        s = 1 if i % 2 else -1; f = (t / .4 + sa(i, 1)) % 1; z = (sa(i, 2) - .5) * .9; yol = lambda u: V3(s * (.10 + .42 * u), .20 + .55 * (1 - u) ** 1.3 + .12 * np.sin(u * 4 + i), z * (1 - .65 * u) + .1 * np.sin(u * 3.1)); p = pencere(yol, f * 1.5 - .5, f * 1.5, 7)
        if p is not None: k.serit(p, uc(7, .034 + .02 * sa(i, 3), .6), kal=.5, kontur=.010)


def cirpis(k, t):
    """çırpma anı: iki avucun arasından dik düzlemde fışkıran kırık çizgiler; iki kare ışık yarığı"""
    q = t / .24; o = 1 - (1 - q) ** 3
    if q < .35: v = np.linspace(-1, 1, 9); k.serit(np.stack([0 * v, .1 + 0 * v, v * .72], 1), .085 * (1 - np.abs(v)) ** .8 + .002, ust=(0, 1, 0), kal=.5, bant=(3, 3, 3), alt=(3, 3), kontur=.03)
    for i in range(10):
        a = i * TP / 10 + .3 * sa(i); d = V3(.16 * (sa(i, 2) - .5), np.cos(a), np.sin(a)); L = .75 + .55 * sa(i, 3); g0, g1 = .14 + L * o * .75 * ss(.05, .9, q), .22 + L * o; k.serit(d * np.linspace(g0, g1, 6)[:, None], uc(6, .055 * (1 - .6 * q), .4), ust=(1, 0, 0), kal=.45, kontur=.014)


def mermi(k, t):
    m = int(round(t / .035)) % 6; yaprak2(k, (.62, .50, .28, .06, .26, .50)[m], e=m)
    if m in (2, 3, 4): v = np.linspace(-1, 1, 9); k.serit(np.stack([0 * v, .22 - .32 * v ** 2, v * (.8, 1.12, .85)[m - 2]], 1), (.05, .10, .055)[m - 2] * (1 - np.abs(v)) ** .7 + .002, ust=(1, 0, 0), kal=.6, bant=(3, 3, 3), alt=(3, 3), kontur=.026)
    for i in range(6):                                                                                        # kapanıştan geriye itilen kesik çizgiler
        s = 1 if i % 2 else -1; u = (sa(i, 1) + m / 6) % 1; z = (i / 5 - .5) * 1.3; y = -.55 - 1.5 * u; L = .5 + .4 * sa(i, 2); p = np.array([[s * (.12 + .32 * u + .1 * w), y - L * w, z * (1 + .1 * w)] for w in np.linspace(0, 1, 6)]); k.serit(p[::-1], uc(6, .045 * (1 - .5 * u), .6), kal=.5, kontur=.013)


def carpma(k, t):
    """son çırpış: iki kare kapalı durur, sonra hava yalnız yanlara (x) yassı yelpaze gibi kaçar"""
    if t < .10: q = t / .10; yaprak2(k, .75 * (1 - q) ** 2, r=1.25, inc=1.25); return
    q = (t - .10) / .55; o = 1 - (1 - min(1, q)) ** 3.4; s_ = ss(.3, 1, q)
    if q < .18: v = np.linspace(-1, 1, 11); k.serit(np.stack([0 * v, -.05 + 0 * v, v * 1.2], 1), .15 * (1 - np.abs(v)) ** .9 + .002, ust=(0, -1, 0), kal=.4, bant=(3, 3, 3), alt=(3, 3), kontur=.04)
    for i in range(16):
        s = 1 if i % 2 else -1; a = (i // 2 / 7 - .5) * 1.75 + .1 * (sa(i) - .5); d = bir(V3(s * np.cos(a), -.12 + .2 * (sa(i, 3) - .5), np.sin(a))); L = (2.0 + 2.0 * sa(i, 2)) * (1 - .25 * abs(a)); g0, g1 = .12 + L * o * .88 * ss(.05, .9, q), .4 + L * o; u = np.linspace(g0, g1, 9); p = d * u[:, None] + np.outer(-.10 * u ** 2, [0, 1, 0]); p[:, 2] = np.maximum(p[:, 2], -1.1); k.serit(p, uc(9, (.09 + .06 * sa(i, 4)) * (1 - .65 * s_), .6), ust=(0, -1, .15), kal=.32, kontur=.024)
    T = t - .10
    for i in range(16):
        s = 1 if i % 2 else -1; v = V3(s * sr(i, 1, 2, 7), sr(i, 2, -1, 1), sr(i, 3, 1, 4.5)); p = V3(s * .2, 0, -1.) + v * T * (1 - .3 * T) - V3(0, 0, 7 * T * T); p[2] = max(-1.12, p[2]); k.yaprak(p, .12, i, T * 10) if i % 4 == 0 else k.tas(p, .03 + .07 * sa(i, 5) ** 2, i, T * 13)


def iz(k, t):
    """atışa dik tek süpürme çizgisi (x boyunca), iki uca doğru dizilen kum"""
    o = 1 - (1 - min(1, t / .22)) ** 3; b = 1 - ss(5., 6, t); u = np.linspace(-1, 1, 15); k.yer(np.stack([u * 2.1 * o, .06 * np.sin(u * 7), 0 * u], 1), (.24 * (1 - np.abs(u)) ** .6 * b + .001) * (1 + .25 * np.sin(u * 23)), 4); k.yer(np.stack([u * 1.7 * o, .05 + .05 * np.sin(u * 7), 0 * u], 1), .07 * (1 - np.abs(u)) ** .7 * b + .001, 0, h=.026, zem=0.)
    for i in range(18): s = 1 if i % 2 else -1; r = .5 + 2 * sa(i, 1); k.tas(V3(s * r * o, (sa(i, 2) - .5) * .6, .03 * b), (.035 + .06 * sa(i, 3) ** 2) * b + .002, i, 1)
    for i in range(24): s = 1 if i % 2 else -1; r = .4 + 2 * sa(i, 5); g = ss(.02 + r * .05, .08 + r * .05, t); k.ot(V3(s * r, (sa(i, 6) - .5) * 1.2, 0), V3(s * .95, 0, .15) * g + V3(0, 0, .8) * (1 - g), .28 * (.15 + .85 * b), i=i)


def uret(bpy=None):
    T = Teknik('futon_reppusho'); T.parca('topla', np.arange(6) / 15, .4, topla, True); T.parca('cirpis', [0, .03, .065, .105, .15, .195], .24, cirpis, yirt_bas=.75); T.parca('mermi', np.arange(6) * .035, .21, mermi, True)
    T.parca('carpma', [0, .035, .07, .115, .145, .175, .22, .27, .33, .40, .48, .56], .66, carpma, yirt_bas=.7); T.parca('iz', [0, .04, .08, .13, .19, .26, 5., 5.3, 5.6], 6., iz, yirt_bas=.98); T.bitir(PALET, bpy)


def olaylar(t, agiz):
    e = V3(0, .52, 1.24); s = (HEDEF - 1.1) / 30; L = [('topla', t + PRE, V3(0, .12, 1.2), (0, 1, 0), 1., dict(omur=PRE - .03)), ('cirpis', t, e, (0, 1, 0), 1.)]
    if 0 <= t < s: L.append(('mermi', t, V3(0, 1.1 + 30 * t, 1.2), (0, 1, 0), min(1, .45 + 7 * t)))
    return L + [('carpma', t - s, V3(0, HEDEF, 1.15), (0, 1, 0), 1.), ('iz', t - s - .1, V3(0, HEDEF, 0), (0, 1, 0), 1.)]
