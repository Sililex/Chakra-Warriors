"""kamaitachi_no_jutsu - yelpazeyle kesici rüzgâr dalgası (24 m, 9 adım, .11 arayla; yelpaze elde).
Fikir: MAKAS. Yelpaze havayı iki tabakaya ayırır; tabakalar koridor boyunca adım adım çapraz kapanan makas ağızları gibi kırpa kırpa ilerler.
Her kırpışta yerde çapraz yarık, havaya uçan biçilmiş ot. Yelpaze kendi tasarımımız: ortası yarık tek yaprak biçimli, beş kaburgalı."""
from hava import *
PALET = hava_rengi(0)
PRE = .35; HEDEF = 14.; el = None
ANLAR = [-.33, -.1, 0, .07, .14, .20, .27, .36, .50, .70, .95, 1.4]; SON = 1.9
BAKIS = dict(yan=((17, 6.5, 5.0), (0, 8.5, 1.0), 62), on=((-6, 22, 5.0), (0, 8, 1.0), 55), uc=((4.6, -5.6, 4.0), (0, 6, .9), 58))
YAKIN = [(-.10, (3.0, 3.0, 1.9), (0, .1, 1.3), 48), (.03, (3.0, 3.0, 1.9), (0, .4, 1.2), 50), (.10, (3.6, 3.4, 2.0), (0, .9, 1.0), 50), (.36, (5.5, 8.5, 3.2), (0, 5.6, 1.0), 52), (.45, (5.5, 8.5, 3.2), (0, 7.0, 1.0), 52), (1.7, (4, 3, 4.2), (0, 8, 0), 54)]


def yelpaze(k, t):
    """el tutacağı başlangıçta, +Y uca doğru, yüz +Z; .95 m"""
    k.serit([[0, y, 0] for y in np.linspace(-.12, .34, 5)], .022, kal=1., bant=(4, 5, 0), alt=(4, 4), kontur=.006); esn = .10 * np.sin(t / .4 * TP)
    for s in (1, -1):                                                                                         # yarık yaprağın iki lobu: önde ve arkada
        a = np.linspace(.05, 1.12, 9); r = .70 + .05 * np.sin(a * 13) - .16 * np.clip((.28 - a) / .28, 0, 1) - .22 * np.clip((a - .85) / .27, 0, 1); dis = np.stack([s * np.sin(a) * r, .28 + np.cos(a) * r, .07 * np.sin(a * 2) + esn * r ** 2], 1); ic = np.stack([s * np.sin(a) * .06, .28 + np.cos(a) * .06, 0 * a], 1); kn = np.stack([s * np.sin(a) * (r - .075), .28 + np.cos(a) * (r - .075), .07 * np.sin(a * 2) + esn * r ** 2 + .004], 1)
        for A, B, c, z in ((ic, dis, 2, 0), (dis, ic, 1, -.008)):
            if s < 0: A, B = B, A
            k._bant(A + [0, 0, z], B + [0, 0, z], c, .99)
        for u, v, z in ((kn, dis, .010), (dis, kn, -.014)):
            if s < 0: u, v = v, u
            k._bant(u + [0, 0, z], v + [0, 0, z], 6, .99)
        for q in (1, 4, 7): p = np.linspace(ic[q], dis[q] * [1, 1, 1], 5); k.serit(p, np.linspace(.013, .006, 5), kal=1.6, bant=(0, 0, 0), alt=(0, 0), kontur=0.)
        k.serit(dis + (dis - [0, .28, 0]) * .012, .012, kal=1.2, bant=(0, 0, 0), alt=(0, 0), kontur=0.)


def toplanma(k, t):
    """geride tutulan yelpazenin yüzüne arkadan dolan hava (döngü .4)"""
    for i in range(10): f = (t / .4 + sa(i, 1)) % 1; a = i * GA; yol = lambda u: V3(np.cos(a) * (.35 + .9 * (1 - u)), .55 + .1 * np.sin(a) + .5 * (1 - u) * np.sin(a), -1.7 * (1 - u) ** 1.3 - .06); p = pencere(yol, f * 1.4 - .4, f * 1.4, 8); p is None or k.serit(p, uc(8, .05 + .03 * sa(i, 2), .65), ust=(np.cos(a), np.sin(a), 0), kal=.42, kontur=.014)


def savrulus(k, t):
    """yelpazenin beş kaburgasından sıyrılan beş kalın hava dilimi, omuz üstünden yere: ilk adıma akar"""
    q = t / .24
    for i in range(5):
        x = (i - 2) * .34; yol = lambda u: V3(x * (1 + 1.3 * u), -.35 + 2.9 * u ** 1.1, 2.25 - 1.9 * u ** 1.7 + .10 * (i % 2)); p = pencere(yol, max(0, q * 1.5 - .62 - .1 * (i % 2)), min(1, .30 + q * 1.3), 13)
        if p is not None: k.serit(p, uc(13, .15 * (1 - .5 * q), .72, .55), ust=(.25 * (i - 2), .6, .8), kal=.2, kontur=.026)


def makas(k, t):
    """bir kırpış (yerel +Y ileri, merkez 1 m yukarda): iki ağız açık gelir, bir karede kapanır, kapanınca uçları öteye taşar"""
    q = t / .30; kap = [1.05, .70, .16, -.10, -.22][min(4, int(t / .035))] if t < .16 else -.26 - .5 * (t - .16); inc = 1 - ss(.35, 1, q)
    for s in (1, -1):
        for kat, (r0, w0, u0) in enumerate(((2.15, .30, -1.), (1.75, .10, -.9))):
            u = np.linspace(u0, 1, 15); a = s * (np.pi / 4 + kap * .62) + 0.; e = V3(np.sin(a), .35 * np.cos(a), np.cos(a)); yan = V3(np.cos(a), 0, -np.sin(a)) * s; p = np.outer(u * r0, e) + np.outer(-.42 * u ** 2 * r0 * .5, yan) + np.outer(-.55 * u ** 2 + .16 * s - .34 * kat, [0, 1, 0]); p[:, 2] = np.maximum(p[:, 2], -.92); k.serit(p, uc(15, w0 * (.35 + .65 * inc), .62, .6) * min(1, .5 + t * 14), ust=(0, .9, .25), kal=.13, kontur=.030, kop=.99 if kat == 0 else .5)
    if .06 < t < .16:                                                                                         # kapanış kıvılcımı: ağızların buluştuğu yerden yukarı-aşağı ince yıldız
        for z, L in ((1, 1.5), (-1, .85)): k.serit(np.outer(np.linspace(0, L, 6), [0, .1, z]) + [0, .3, 0], .15 * (1 - np.linspace(0, 1, 6)) ** .8 + .002, ust=(0, 1, 0), bant=(3, 3, 3), alt=(3, 3), kal=.3, kontur=.026)
    for i in range(16):
        q2 = t - .06
        if q2 <= 0: break
        s = 1 if i % 2 else -1; w = sa(i, 1); p = V3(s * 1.7 * w, (sa(i, 2) - .5) * .8, -.95) + V3(s * (1 + 3 * sa(i, 3)), 2 + 4 * sa(i, 4), 3 + 4 * sa(i, 5)) * q2 - V3(0, 0, 9 * q2 * q2); p[2] = max(-.95, p[2]); k.tas(p, .03 + .05 * sa(i, 6), i, t * 12) if i % 3 == 0 else k.serit(p + np.outer(np.linspace(-.13, .13, 4), donme(t * 11, i) @ V3(0, 1, 0)), uc(4, .022, .5), bant=(7, 7, 6), alt=(6, 6), kontur=0., kop=sa(i, 7))


def iz(k, t):
    """yerde çapraz iki temiz yarık; kenarları kalkık, çevresi biçilmiş ot kökleri"""
    b = 1 - ss(5.2, 6, t); o = min(1, .2 + t / .08)
    for s in (1, -1):
        u = np.linspace(-1, 1, 11) * o; p = np.stack([s * u * 1.5, u * .95 + .10 * np.sin(u * 5) * s, 0 * u], 1); w = np.interp(u, [-1, 0, 1], [0, 1, 0]); k.yer(p + [.03 * s, 0, 0], .15 * w * b + .001, 4, h=.014); k.yer(p, .055 * w * b + .001, 0, h=.025, zem=0.); k.yer(p + [-.10 * s, .05, 0], .035 * w * b + .001, 5, h=.03)
    for i in range(12): s = 1 if i % 2 else -1; w = 2 * sa(i, 1) - 1; k.tas(V3(s * w * 1.5 + .22 * (sa(i, 2) - .5), w * .95 + .3 * (sa(i, 3) - .5), .03), (.03 + .06 * sa(i, 4) ** 2) * b * o + .002, i, 1)
    for i in range(16): a = i * GA; r = .5 + 1.3 * sa(i, 5); k.ot(V3(np.cos(a) * r, np.sin(a) * r, 0), V3(.75 * (1 if i % 2 else -1), .8, .15), .24 * b + .002, .035, i=i)


def uret(bpy=None):
    T = Teknik('kamaitachi_no_jutsu'); T.parca('yelpaze', np.arange(4) * .1, .4, yelpaze, True); T.parca('toplanma', np.arange(6) / 15, .4, toplanma, True); T.parca('savrulus', [0, .035, .07, .105, .145, .19], .24, savrulus, yirt_bas=.8)
    T.parca('makas', [0, .035, .07, .105, .14, .18, .225, .265], .32, makas, yirt_bas=.6); T.parca('iz', [0, .04, .08, 5.3, 5.55, 5.8], 6., iz, yirt_bas=.98); T.bitir(PALET, bpy)


def olaylar(t, agiz):
    m, R = el(t); L = [('yelpaze', t + PRE + .2, m, (0, 1, 0), 1., dict(R=R))]
    if t < .0: L.append(('toplanma', t + PRE, m, (0, 1, 0), 1., dict(R=R, omur=PRE)))
    L.append(('savrulus', t, V3(0, .1, 0), (0, 1, 0), 1.))
    for k in range(9): y = 3. + 2.2 * k; L += [('makas', t - .16 - .11 * k, V3(0, y, 1.0), (0, 1, 0), (1, .86, 1.12)[k % 3]), ('iz', t - .24 - .11 * k, V3(0, y, 0), (.25 * (k % 3 - 1), 1, 0), 1.)]
    return L
