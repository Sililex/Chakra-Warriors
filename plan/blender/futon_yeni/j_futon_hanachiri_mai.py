"""futon_hanachiri_mai - yaprak ve rüzgâr dansıyla kesik (~14 m, .07 arayla 8 vuruş).
Fikir: SÜRÜ. Yapraklar kuş ya da balık sürüsü gibi tek beden olup kıvrıla kıvrıla akar, dönüşlerde hep birden yatar (koyu yüz / açık yüz çakar);
yanından iki rüzgâr çizgisi eşlik eder. Sonda sürü dağılır, yapraklar salınarak iner ve yerde ince uzun bir S halısı bırakır."""
from hava import *
PALET = hava_rengi(0.4)
PRE = .30; HEDEF = 12.
ANLAR = [-.2, 0, .07, .15, .24, .33, .43, .54, .68, .90, 1.3, 2.0]; SON = 2.8
BAKIS = dict(yan=((14, 6.5, 4.0), (0, 7.0, 1.2), 60), on=((-5, 18.5, 3.8), (0, 7, 1.1), 52), uc=((3.8, -4.8, 3.4), (0, 5.5, 1.0), 58))
YAKIN = [(-.05, (2.7, 2.9, 1.9), (0, .1, 1.2), 46), (.10, (4, 3.6, 2.3), (0, 2.0, 1.2), 50), (.28, (5, 7.5, 2.4), (0, 6, 1.2), 50), (.42, (5, 11, 2.6), (0, 9.5, 1.2), 52), (.95, (5, 12, 3), (0, 9.5, 1.0), 54), (2.7, (4, 5, 4.4), (0, 8, 0), 54)]
N = 110


def yol(y): return np.stack([1.25 * np.sin(y * .62) * np.clip(y / 4, 0, 1), y, 1.2 + .45 * np.sin(y * .62 + 1.2) * np.clip(y / 4, 0, 1)], -1)


def bas(t): return 15.5 * (1 - (1 - min(1, t / .62)) ** 1.5)


def yap(k, p, r, d, yat, i, ko):
    """d yönüne bakan, yat açısıyla yatan kenarı koyu yaprak"""
    d = bir(d); s = bir(np.cross(d, [0, 0, 1.]) + [1e-3, 0, 0]); u = np.cross(s, d); s, u = s * np.cos(yat) + u * np.sin(yat), u * np.cos(yat) - s * np.sin(yat); c = lambda a, b, z: p + r * (d * a + s * b + u * z); O = [c(-1.25, 0, 0), c(-.15, .55, .16), c(1.2, 0, .1), c(-.15, -.55, .16), c(-.1, 0, -.04)]
    V = np.array([O[0], O[1], O[2], O[3], O[4]]); k.ekle(V[[0, 1, 4, 1, 2, 4]], [[0, 1, 2], [3, 4, 5]], 7, ko); k.ekle(V[[2, 3, 4, 3, 0, 4]], [[0, 1, 2], [3, 4, 5]], 6, ko); k.ekle(V[[1, 0, 4, 2, 1, 4]] - u * r * .02, [[0, 1, 2], [3, 4, 5]], 6, ko); k.ekle(V[[3, 2, 4, 0, 3, 4]] - u * r * .02, [[0, 1, 2], [3, 4, 5]], 1, ko)


def konum(i, t):
    """i. yaprağın sürü içindeki yeri; dağılma .62'den sonra, sonra salınarak iniş"""
    e = sa(i, 1) ** 1.3; ts = min(t, .62); y = bas(ts) - e * min(5.4, bas(ts) * .8) ; y = max(.4, y); a = i * GA + ts * 7; r = (.12 + .62 * np.sin(np.pi * min(1, .12 + e * .85))) * np.sqrt(sa(i, 2)) * min(1, y / 2.4 + .1); yn = yol(y + .1) - yol(y); d = bir(yn); p = yol(y) + V3(np.cos(a) * r, 0, np.sin(a) * r * .8); yat = 1.25 * np.cos(y * .62)
    if t > .62: q = t - .62; v = d * 7 * sr(i, 3, .2, 1) + V3(sa(i, 4) - .5, 0, sa(i, 5) - .2) * 4; p = p + v * (1 - np.exp(-2.6 * q)) / 2.6; ini = .75 * sr(i, 6, .7, 1.3) * max(0, q - .25); sal = np.sin(q * 5 + i) * .22 * ss(.2, .6, q); p = p + V3(sal, 0, -ini); yer = p[2] < .05; p[2] = max(.04, p[2]); d = V3(np.cos(i * 1.7), np.sin(i * 1.7), 0) if yer else bir(d + V3(np.cos(q * 5 + i), 0, .2) * ss(0, .5, q)); yat = .15 if yer else np.sin(q * 5 + i) * .9
    return p, d, yat


def suru(k, t):
    for i in range(N):
        if sa(i, 9) > t * 14 + .15: continue
        p, d, yat = konum(i, t); yap(k, p, .11 + .10 * sa(i, 7), d, yat, i, sa(i, 8) * .98)
    if t < .80:
        s_ = ss(.55, .80, t); B = bas(t)
        for j in range(4):                                                                                    # sürüyle birlikte kıvrılan iki geniş, iki ince rüzgâr çizgisi
            y0, y1 = max(.3, B - (6.2, 5.0, 3.6, 4.4)[j] * (1 - .6 * s_)), max(.7, B + (.9, .3, -.5, .6)[j]); y = np.linspace(y0, y1, 22); a = j * TP / 4 + y * .55 + t * 6; r = np.clip(y / 3, .1, 1) * (.95 + .12 * j); p = yol(y) + np.stack([np.cos(a) * r, 0 * y, np.sin(a) * r * .85], 1); k.serit(p, uc(22, (.34, .24, .12, .06)[j] * (1 - .9 * s_) * min(1, .3 + t * 5) + .002, .7), ust=np.stack([np.cos(a), 0 * a, np.sin(a)], 1), kal=.22, kontur=.022)


def topla(k, t):
    """hazırlık: açılan iki kolun çevresinde dönen tek tük yaprak + iki ince çizgi (döngü .6)"""
    for i in range(12): f = i / 12; a = TP * (f + t / .6 / 12 * 1.) + (i % 3) * .2 * 0; r = .85; yap(k, V3(np.cos(a) * r, np.sin(a) * r, .15 * np.sin(3 * a)), .10, V3(-np.sin(a), np.cos(a), 0), .6, 0, .5)
    for j in range(2): v = np.linspace(0, 1, 12); a = j * np.pi + t / .6 * TP / 1. + v * 1.7; k.serit(np.stack([np.cos(a) * .98, np.sin(a) * .98, .12 * np.sin(2 * a)], 1), uc(12, .035, .65), ust=np.stack([np.cos(a), np.sin(a), 0 * a], 1), kal=.4, kontur=.012)


def iz(k, t):
    """S halısı: inmiş yapraklar + aralarında kısa kesik çentikler"""
    b = 1 - ss(6., 7, t)
    for i in range(26): y = 1.4 + 11.5 * sa(i, 1); g = ss(y / 24, y / 24 + .06, t); q = yol(y) + V3(1.3 * (sa(i, 2) - .5), 0, 0); a = 1.2 * np.cos(y * .62) + .7 * (sa(i, 3) - .5); u = np.linspace(-.5, .5, 6) * (.5 + .7 * sa(i, 4)); p = np.stack([q[0] + np.sin(a) * u, q[1] + np.cos(a) * u, 0 * u], 1); k.yer(p, uc(6, .07 * g * b + .001, .5), 4 + i % 2, h=.013); k.yer(p, uc(6, .022 * g * b + .001, .5), 0, h=.022, zem=0.)


def uret(bpy=None):
    T = Teknik('futon_hanachiri_mai'); T.parca('topla', np.arange(6) * .1, .6, topla, True); T.parca('suru', [0, .035, .07, .105, .145, .19, .235, .285, .335, .39, .45, .515, .58, .65, .73, .82, .92, 1.04, 1.17, 1.32, 1.48, 1.65, 1.84, 2.05, 2.3, 2.6], 7., suru, yirt_bas=.86); T.parca('iz', [0, .07, .14, .21, .29, .37, .46, .56, 6.1, 6.4, 6.7], 7., iz, yirt_bas=.98); T.bitir(PALET, bpy)


def olaylar(t, agiz):
    o = V3(0, .2, 0); L = [('suru', t, o, (0, 1, 0), 1.), ('iz', t, o, (0, 1, 0), 1.)]
    return L + ([('topla', t + PRE, V3(0, .05, 1.15), (0, 1, 0), 1., dict(omur=PRE + .1))] if t < .1 else [])
