"""juha_sho - avuçla dönerek çevresini savuran teknik (yarıçap 3.8, 1.2 sn, .3 arayla üç dalga).
Fikir: ZEMBEREK. Avuç havayı belin çevresine dikine duran yassı yay gibi sarar; yay sıkışır, sonra bir anda boşalıp dışa açılır.
Üç boşalma, her biri öncekinin TERS yönüne (gövde de bir sağa bir sola savrulur). Yerde ters yönlü üç sarmal kazıma kalır."""
from hava import *
PALET = hava_rengi(-0.8)
PRE = .30; HEDEF = 0.
ANLAR = [-.2, 0, .05, .10, .17, .26, .34, .42, .56, .72, .85, 1.4]; SON = 1.9
BAKIS = dict(yan=((10, 0, 3.4), (0, 0, .9), 52), on=((-1.8, 10, 3.6), (0, 0, .9), 52), uc=((6.2, -6.4, 5.2), (0, 0, .7), 52))
YAKIN = [(-.06, (2.7, 2.9, 1.9), (0, .1, 1.0), 46), (.05, (4.4, 4.6, 2.6), (0, 0, .9), 50), (.14, (5.2, 5.4, 3.0), (0, 0, .8), 52), (.45, (5.2, 5.4, 3.0), (0, 0, .8), 52), (.75, (5.2, 5.4, 4.2), (0, 0, .7), 54), (1.8, (4, 4.2, 4.4), (0, 0, 0), 54)]


def yay(k, t):
    """tek boşalma: ilk iki kare sıkı sarılı, sonra açılır; bant dik durur, dışa doğru yükselip alçalır"""
    q = t / .46; o = 0 if t < .06 else 1 - (1 - min(1, (t - .06) / .24)) ** 2.4; s_ = ss(.45, 1, q); n = 60; u = np.linspace(0, 1, n); tur = 3.4 - 1.0 * o; R0 = .55 + .15 * o + 1.5 * s_; R1 = .95 + 2.95 * o; a = u * TP * tur * .75 + 2.6 * o + t * 5; r = R0 + (R1 - R0) * u ** 1.1; z = 1.05 + .42 * np.sin(u * 7 + t * 6) * (.4 + o * .6) - .35 * o * u
    dik = np.stack([np.cos(a), np.sin(a), 0 * a + .35 * (1 - .8 * u)], 1); w = np.interp(u, [0, .12, .6, .9, 1], [0, .22, .75, 1, 0]) * (.17 + .22 * o) * (1 - .75 * s_); P = np.stack([np.cos(a) * r, np.sin(a) * r, z], 1); k.serit(P, w, ust=dik, kal=.12, kontur=.030)
    for m in range(3):                                                                                        # yayın dış ağzından kopan kısa dilimler
        if o < .25: break
        v = np.linspace(0, 1, 10); b = a[-1] + .5 + m * TP / 3 + v * .9; rr = R1 * (.82 + .20 * v) + .1 * m; k.serit(np.stack([np.cos(b) * rr, np.sin(b) * rr, .45 + .55 * m + .2 * v], 1), uc(10, .10 * (1 - s_) + .002, .65), ust=np.stack([np.cos(b), np.sin(b), 0 * b], 1), kal=.25, kontur=.022)
    for i in range(16):
        if t < .06: break
        T = t - .06; b = i * GA; d = V3(np.cos(b), np.sin(b), 0); tg = V3(-d[1], d[0], 0); p = d * .9 + d * 7 * sr(i, 1, .4, 1) * T * (1 - .7 * T) + tg * 4 * T + V3(0, 0, .1 + sr(i, 2, 1, 4.5) * T - 8 * T * T); p[2] = max(.05, p[2]); k.yaprak(p, .12, i, t * 13) if i % 2 else k.tas(p, .03 + .08 * sa(i, 4) ** 2, i, t * 12)


def sarma(k, t):
    """avucun ardından bele sarılan ince hava (döngü .4)"""
    for i in range(7): f = (t / .4 + sa(i, 1)) % 1; b = i * GA; yol = lambda u: V3(np.cos(b + 3.4 * u) * (1.7 - 1.15 * u), np.sin(b + 3.4 * u) * (1.7 - 1.15 * u), .25 + .85 * u + .25 * sa(i, 2)); p = pencere(yol, f * 1.4 - .4, f * 1.4, 11); p is None or k.serit(p, uc(11, .05, .65), ust=p * [1, 1, 0], kal=.4, kontur=.013)


def iz(k, t):
    b = 1 - ss(6., 7, t)
    for m in range(3):
        o = ss(.30 * m + .06, .30 * m + .28, t); s = 1 if m % 2 == 0 else -1
        if o <= 0: continue
        for j in range(2): u = np.linspace(0, max(.06, o), 15); a = m * 2.1 + j * np.pi + s * u * 1.9; r = .9 + (2.5 + .35 * m) * u; w = np.interp(u, [0, .5, 1], [.2, 1, 0]) * b; p = np.stack([np.cos(a) * r, np.sin(a) * r, 0 * r], 1); k.yer(p, .13 * w + .001, 4 + (j ^ (m % 2)), h=.013 + .001 * m); k.yer(p * .985, .035 * w + .001, 0, h=.024, zem=0.)
    for i in range(80):
        r = 1. + 2.8 * sa(i, 1); a = i * GA; e = 0; yon = 1
        for m in range(3):
            y = t - .30 * m - .06 - .24 * (r / 3.8) ** 1.6
            if y > 0: e, yon = ss(0, .05, y), 1 if m % 2 == 0 else -1
        geri = ss(4.4 + sa(i, 4), 6.6, t); e *= 1 - .7 * geri; d = V3(np.cos(a), np.sin(a), 0); k.ot(d * r, (V3(-d[1], d[0], 0) * yon * .8 + d * .5) * e + V3(0, 0, .85) * (1 - .9 * e), (.28 + .14 * sa(i, 3)) * (.15 + .85 * b), .034, i=i)


def uret(bpy=None):
    T = Teknik('juha_sho'); T.parca('sarma', np.arange(6) / 15, .4, sarma, True)
    T.parca('yay', [0, .035, .07, .10, .135, .175, .22, .27, .325, .385], .46, yay, yirt_bas=.75); T.parca('yay_ters', [0, .035, .07, .10, .135, .175, .22, .27, .325, .385], .46, lambda k, t: ayna(k, yay, t), yirt_bas=.75)
    T.parca('iz', [0, .10, .16, .22, .30, .40, .46, .52, .60, .70, .76, .82, .90, 4.8, 5.6, 6.2, 6.6], 7., iz, yirt_bas=.98); T.bitir(PALET, bpy)


def ayna(k, f, t):
    """x aynası: köşeler çevrilir, üçgen yönü düzeltilir"""
    q = Kare(); f(q, t); V, F, C = q.al(); k.V.append(V * [-1, 1, 1]); k.F.append(F[:, ::-1]); k.C.append(C)


def olaylar(t, agiz):
    o = V3(0, 0, 0); L = [('iz', t, o, (0, 1, 0), 1.)]
    if t < .04: L.append(('sarma', t + PRE, o, (0, 1, 0), 1., dict(omur=PRE + .04)))
    return L + [('yay_ters' if m % 2 else 'yay', t - .30 * m, o, (0, 1, 0), (.86, .93, 1.)[m]) for m in range(3)]
