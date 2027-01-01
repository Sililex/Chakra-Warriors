"""futon_fujin_no_jutsu - ağızdan toz rüzgârı; 8 m ötede yarıçap 8'lik alanda 4 sn görüş kapanır.
Fikir: KATLI ESİNTİ. Yerden pul pul kalkan opak, kalın hava tabakaları (beyaz-buz mavisi; yalnız taşıdıkları kesek toprak renginde) üst üste binen kiremitler gibi alanın çevresinde ağır ağır döner.
Bulanıklık yok: görüşü tabakaların kendisi keser. Bitince tabakalar sırayla devrilip yere serilir."""
from hava import *
PALET = hava_rengi(-0.3)
PRE = .32; HEDEF = 8.; SURE = 4.
ANLAR = [-.2, 0, .08, .18, .30, .42, .55, .8, 1.3, 2.05, 2.2, 2.4]; SON = 2.8
BAKIS = dict(yan=((21, 6, 6.5), (0, 7, .8), 58), on=((-7, 24, 6.0), (0, 7, .8), 52), uc=((6.5, -7.5, 5.4), (0, 6.5, .6), 60))
YAKIN = [(-.05, (2.8, 3.0, 1.9), (0, .3, 1.1), 48), (.10, (5, 3.0, 2.4), (0, 2.6, 1.0), 52), (.35, (9, 2.5, 4), (0, 6.5, .8), 56), (1.0, (0, -1.2, 1.7), (0, 8, 1.5), 70), (1.0, (1.5, 7.5, 1.6), (-5, 10, 1.4), 74), (2.25, (12, 1, 5), (0, 8, .6), 56)]
HAL = ((2.6, 5, .75, 1.), (4.6, 7, 1.15, -1.), (6.8, 9, 1.05, 1.))                                            # yarıçap, sayı, yükseklik, dönüş


def cekim(k, t):
    """nefes: toprak yerden ağza doğru iki yandan pul pul kalkar (döngü .5)"""
    for i in range(12): f = (t / .5 + sa(i, 1)) % 1; s = 1 if i % 2 else -1; X = .5 + 1.5 * sa(i, 2); yol = lambda u: V3(s * X * (1 - u) ** 1.3, .25 + 1.6 * (1 - u) * sa(i, 3), .05 + 1.35 * u ** 2.2); p = pencere(yol, f * 1.4 - .4, f * 1.4, 9); p is None or k.serit(p, uc(9, .06 + .04 * sa(i, 4), .6), ust=(s, 1, .3), kal=.35, kontur=.014)


def sel(k, t):
    """ağızdan çıkıp yerde yayılan altı kalın toz dili (.6 sn), ucu alanın merkezine varınca açılır"""
    q = t / .62; B = 11 * (1 - (1 - min(1, t / .34)) ** 1.7); s_ = ss(.55, 1, q)
    for i in range(7):
        a = (i - 3) * .13; y0 = max(0, B - 6.5) + 5 * s_; y = np.linspace(y0, max(y0 + .3, B * (.82 + .18 * sa(i, 1))), 24); ac = ss(1, 9, y); x = np.sin(a) * y * (1 + .8 * ac) + .25 * np.sin(y * 1.3 + i * 2 - t * 14) * ac; z = 1.38 * (1 - ss(0, 6, y)) + (.35 + .55 * (i % 2)) * ac + .15 * np.sin(y * 2 + i); w = np.interp(np.linspace(0, 1, 24), [0, .3, .75, 1], [.02, .5, 1, .05]) * (.78 + .34 * np.abs(np.sin(np.linspace(0, 11, 24) + i))) * (.05 + .07 * np.minimum(y, 8)) * (1 - .8 * s_); k.serit(np.stack([x, y, z], 1), w, ust=V3(np.sin(a * 3), -.25, 1), kal=.30, kontur=.032)


def pul(k, h, i, t, g=1., dev=0.):
    R, n, H, s = HAL[h]; a0 = i * TP / n + h * .5 + s * t / 1.6 * TP / n; al = TP / n * .80; v = np.linspace(-1, 1, 19); a = a0 + s * v * al * g; j = 0
    r = R + .55 * v + dev * 1.4; z = H * g * (.80 + .30 * np.sin(v * 2.2 + .6)) * (1 - dev) + .10; d = np.stack([np.cos(a), np.sin(a), 0 * a], 1); w = np.interp(v, [-1, -.55, .3, .8, 1], [0, .55, 1, .75, 0]) * H * .92 * g * (1 - .35 * dev) * (.80 + .30 * np.abs(np.sin(v * 5.2 + i * 1.3 + h))); u = d * (1 - dev) + np.array([0, 0, .28 + 1.4 * dev]); P = d * r[:, None] + np.outer(z, [0, 0, 1]); k.serit(P, w, ust=u, kal=.30, kontur=.030, bant=(2, 3, 2), alt=(3, 2), kop=.35 + .6 * sa(i, h))
    P2 = d * (r + .22)[:, None] + np.outer(z * 1.55 + .15, [0, 0, 1]); k.serit(P2[2:], w[2:] * .46 * uc(17, 1., .4, .5) * (.75 + .4 * np.abs(np.sin(v[2:] * 6 + i))), ust=u[2:], kal=.34, kontur=.026, bant=(2, 3, 2), alt=(2, 1), kop=.3 + .6 * sa(i, h + 5))


def kalkis(k, t):
    """tabakalar içten dışa sırayla kalkar (.5 sn), hafif aşıp oturur"""
    for h in range(3):
        for i in range(HAL[h][1]): q = (t - .06 * h - .05 * ((i * 3) % 4)) / .24; q > .05 and pul(k, h, i, t - .5, 1.15 * ss(0, .8, q) - .15 * ss(.8, 1.2, q))


def perde(k, t):
    for h in range(3):
        for i in range(HAL[h][1]): pul(k, h, i, t)
    for i in range(24): j = i % 4; a = (i // 4) * TP / 6 + j * .3 + t / 1.6 * TP / 6; r = (1.8, 3.6, 5.6, 7.3)[j]; p = V3(np.cos(a) * r, np.sin(a) * r, (.5, 1.9, 1.2, 2.3)[j]); k.tas(p, (.05, .08, .06, .1)[j], j, 0) if j % 2 else k.yaprak(p, .15, j, 0)


def cokus(k, t):
    """tabakalar dışa devrilip yere serilir"""
    for h in range(3):
        for i in range(HAL[h][1]): q = ss(0, .34, t - .08 * (2 - h) - .05 * ((i * 3) % 4)); pul(k, h, i, t * .7, 1 - .55 * ss(.6, 1, q), q ** 1.6)


def iz(k, t):
    """toprağı alınmış açık renk yaylar + yığılmış tozdan alçak dil izleri"""
    b = 1 - ss(8., 9, t)
    for h in range(3):
        R, n, H, s = HAL[h]
        for i in range(n * 2): g = ss(.06 * h + .02 * (i % 5), .3 + .06 * h, t); v = np.linspace(-1, 1, 10); a = i * TP / n / 2 + h * .5 + s * v * (.10 + .16 * sa(i, h)); r = R + .9 * (sa(i, h + 3) - .5) + .35 * v; k.yer(np.stack([np.cos(a) * r, np.sin(a) * r, 0 * r], 1), uc(10, (.12 + .22 * sa(i, h + 6)) * g * b + .001, .5), 4 + (i % 3 > 0), h=.012 + .001 * (i % 4))


def uret(bpy=None):
    T = Teknik('futon_fujin_no_jutsu'); T.parca('cekim', np.arange(7) / 14, .5, cekim, True); T.parca('sel', [0, .04, .08, .12, .165, .21, .26, .32, .39, .46, .54], .62, sel, yirt_bas=.8); T.parca('kalkis', [.03, .07, .11, .155, .20, .25, .31, .38, .45], .5, kalkis, yirt_bas=.99)
    T.parca('perde', np.arange(10) * .16, 1.6, perde, True); T.parca('cokus', [0, .06, .12, .18, .24, .31, .38, .46, .54], .66, cokus, yirt_bas=.68); T.parca('iz', [0, .08, .16, .25, .35, 8.2, 8.5, 8.8], 9., iz, yirt_bas=.98); T.bitir(PALET, bpy)


def olaylar(t, agiz):
    a = V3(0, HEDEF, 0); m = agiz(0); L = [('sel', t, V3(m[0], m[1], 0), (0, 1, 0), 1.), ('kalkis', t - .22, a, (0, 1, 0), 1.), ('iz', t - .22, a, (0, 1, 0), 1.), ('cokus', t - 2.0, a, (0, 1, 0), 1.)]
    if t < 0: L.append(('cekim', t + PRE, V3(0, .1, 0), (0, 1, 0), 1., dict(omur=PRE)))
    if .72 <= t < 2.0: L.append(('perde', t - .72, a, (0, 1, 0), 1.))
    return L
