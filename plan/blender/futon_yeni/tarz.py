"""Onaylı tarzın ortak ARAÇLARI (biçim değil): her teknik kendi fikrini, silüetini ve hareketini bunlarla kurar.
yirtik = ucu dillere yırtılan şerit | yirtma = kesintisiz pürüzlü zemin parçası | levha = iki yüzü ayrı renk ince tabaka | sacinti = balistik kesek / ot"""
from hava import *


def yirtik(k, p, w, ust, i, kontur=.024, kal=.24, dil=3, **g_):
    """ucu en çok üç dile yırtılan şerit; dillerin önünde kopup giden parça. p yol (n,3), w yarı en (n)"""
    n = len(p); m = int(n * .66); us = np.asarray(ust, float).reshape(-1, 3)[-1]; T = bir(p[-1] - p[-4]); S = bir(np.cross(T, us)); g = w * (1 + .07 * np.sin(np.arange(n) * 1.3 + i)); ana = g.copy(); ana[m:] = g[m] * np.linspace(1, 0, n - m) ** 1.3; k.serit(p, ana, ust=ust, kal=kal, kontur=kontur, kop=.45 + .5 * sa(i, 31), **g_); W = g[m]; L = np.linalg.norm(p[-1] - p[m])
    for j, (y, boy, en) in enumerate(((-.62, .95, .50), (.55, 1.25, .42), (-.05, 1.65, .30))[:dil]):
        u = np.linspace(0, 1, 5); boy = boy * (.75 + .5 * sa(i, 40 + j)); q = p[m - 1] + np.outer(u * L * boy, T) + S * (y * W * (1 + 1.1 * u ** 1.5))[:, None] + np.outer(.25 * W * np.sin(u * 3 + j), us); k.serit(q, W * en * np.interp(u, [0, .3, 1], [0, 1, 0]), ust=us, kal=kal, kontur=kontur * .8, kop=.1 + .5 * sa(i, 44 + j), **g_)
        if (i + j) % 3 == 0: c = q[-1] + T * L * (.12 + .35 * sa(i, 50 + j)) + S * W * y * .7; k.serit(c + np.outer(np.linspace(-.5, .5, 4) * W * 1.5, T + S * y * .5), uc(4, W * en * .55, .4), ust=us, kal=kal, kontur=kontur * .8, kop=.05 + .3 * sa(i, 60 + j), **g_)


def yirtma(k, P, en, c, h, i, zem=1.):
    """P yolu (n,2/3) boyunca kesintisiz, iki kenarı birbirinden bağımsız tırtıklı zemin parçası; en = yarı genişlik (n)"""
    P = np.asarray(P, float); P = np.stack([P[:, 0], P[:, 1], 0 * P[:, 0] + h], 1); n = len(P); T = bir(np.gradient(P, axis=0)); S = np.stack([-T[:, 1], T[:, 0], 0 * T[:, 0]], 1); j = np.arange(n); f = lambda s: (np.broadcast_to(en, (n,)) * (.55 + .85 * np.array([sa(q, 70 + i + s) for q in j])))[:, None]; k._bant(P - S * f(0), P + S * f(4), c, .99, zem)


def levha(k, M, on, arka, kenar=.03, kop=.6, renk=0):
    """M (n,m,3) ızgarasından ince tabaka: ön / arka yüz renkleri (m-1 uzunlukta liste), çevresinde koyu kenar şeridi"""
    M = np.asarray(M, float); m = M.shape[1]
    for j in range(m - 1): k._bant(M[:, j], M[:, j + 1], on[j % len(on)], kop); k._bant(M[:, j + 1], M[:, j], arka[j % len(arka)], kop)
    for A, B in ((M[:, 0], M[:, 1]), (M[:, -1], M[:, -2])): D = A + bir(A - B) * kenar; k._bant(A, D, renk, kop); k._bant(D, A, renk, kop)


def sacinti(k, t, dogus, yer, hiz, n, boy=(.05, .30), suruk=2.4, g=9.5, ot=5, bas=0, zemin=0.):
    """i -> doğuş anı / yeri / hızı veren işlevlerle balistik kesek; her ot'uncu parça ot bıçağı; yere değince biter (orada iz devralır)"""
    for i in range(bas, bas + n):
        T = t - dogus(i)
        if not 0 < T < .9: continue
        v = hiz(i); h = (1 - np.exp(-suruk * T)) / suruk; p = np.asarray(yer(i), float) + V3(v[0] * h, v[1] * h, v[2] * T - g * T * T)
        if p[2] < zemin: continue
        if ot and i % ot == 0: k.serit(p + np.outer(np.linspace(-.16, .16, 3), donme(T * 12, i) @ V3(0, 1, 0)), uc(3, .028, .5), bant=(7, 7, 6), alt=(6, 6), kontur=0., kop=sa(i, 7))
        else: k.tas(p, boy[0] + (boy[1] - boy[0]) * sa(i, 21) ** 2.2, i, T * 9, kontur=.014)
