"""futon_uzu - hedefin ayağının altında küçük girdap: kaldırır (.20), döndürür, 1.0'da yere çarpar (yarıçap 2.4, boy 3.6).
Fikir: tirbuşon. Yerdeki ot sarmal yatar, iki geniş hava şeridi hedefin çevresine soyulmuş kabuk gibi dolanıp yükselir; tepede bir an DURUR,
sonra dönüş yönü tersine döner ve bütün sarmal burgu gibi yere çakılır; çakılınca fırıldak biçimli yassı kanatlar açılır."""
from hava import *
PALET = hava_rengi(0.2)
PRE = .20; HEDEF = 7.
ANLAR = [-.12, 0, .06, .14, .26, .42, .62, .80, .90, .99, 1.06, 1.2]; SON = 1.7
BAKIS = dict(yan=((10.5, 4.5, 3.2), (0, 4.2, 1.5), 54), on=((-4, 13.2, 3.2), (0, 5, 1.4), 50), uc=((3.0, -3.6, 2.8), (0, 4.6, 1.2), 56))
YAKIN = [(.10, (3.6, 3.6, 2.4), (0, 7, .8), 52), (.34, (4.2, 2.8, 2.8), (0, 7, 1.7), 54), (.72, (4.2, 2.8, 2.8), (0, 7, 1.7), 54), (.95, (4.2, 2.8, 2.8), (0, 7, 1.4), 54), (1.05, (4.2, 2.8, 3.2), (0, 7, .6), 54), (1.55, (3, 4, 3), (0, 7, 0), 54)]


def girdap(k, t):
    if t < 1.0:
        yuk = 3.6 * (1 - (1 - ss(.04, .62, t)) ** 1.6); cak = ss(.80, 1.0, t) ** 2; don = 13 * min(t, .72) - 22 * max(0, t - .84); T_ = yuk * (1 - .93 * cak); dip = 0.
        for m in range(2):                                                                                    # iki geniş kabuk şerit
            n = 34; u = np.linspace(0, 1, n); tur = 2.3 + .9 * cak; a = m * np.pi + don + u * TP * tur * .5; r = (.55 + .95 * u ** .8) * (1 - .25 * ss(.62, .80, t)) + 1.0 * cak * u; z = .10 + T_ * u; w = np.interp(u, [0, .15, .6, .92, 1], [0, .55, 1, .8, 0]) * min(1, .15 + t * 5) * (.26 + .05 * m); p = np.stack([np.cos(a) * r, np.sin(a) * r, z], 1); k.serit(p, w, ust=np.stack([np.cos(a), np.sin(a), 0 * a + .25], 1), kal=.13, kontur=.028)
        for m in range(4):                                                                                    # aralarında yükselen kesik teller
            f = (t * 1.6 + sa(m, 1)) % 1; u = np.linspace(f * .8, min(1, f * .8 + .22), 10); a = m * TP / 4 + don * 1.15 + u * 7; r = .95 + .85 * u + .8 * cak; k.serit(np.stack([np.cos(a) * r, np.sin(a) * r, .1 + T_ * 1.05 * u], 1), uc(10, .055, .6), ust=np.stack([np.cos(a), np.sin(a), 0 * a], 1), kal=.4, kontur=.016)
        if t > .78:                                                                                           # yukarıdan aşağı inen dik hız çizgileri
            for i in range(7): a = i * GA; r = .5 + 1.2 * sa(i, 1); z1 = 4.4 * (1 - cak) + .15; k.serit(np.stack([np.cos(a) * r + 0 * np.linspace(0, 1, 5), np.sin(a) * r + 0 * np.linspace(0, 1, 5), np.linspace(z1 + 1.1 + .8 * sa(i, 2), z1, 5)], 1), uc(5, .05, .75), kal=.5, kontur=.016)
        for i in range(20):
            g = .5 * sa(i, 1); q = t - g
            if q <= 0: continue
            u = min(1, q * 1.7) * (1 - cak); a = i * GA + don * .8; r = .5 + 1.3 * sa(i, 2) * (.4 + u) + cak; p = V3(np.cos(a) * r, np.sin(a) * r, .06 + u * 3.6 * sa(i, 3)); k.yaprak(p, .13, i, t * 14) if i % 2 else k.tas(p, .035 + .06 * sa(i, 4), i, t * 12)
        return
    T = t - 1.0; q = T / .42; o = 1 - (1 - q) ** 2.8; s_ = ss(.35, 1, q)                                       # fırıldak: beş yassı eğri kanat
    if q < .22:
        for i in range(9): a = i * TP / 9 + .2; b = 1.1 + .9 * sa(i, 3); d = V3(np.cos(a), np.sin(a), .25); k.serit(d * np.linspace(0, b, 6)[:, None] + [0, 0, .12], .19 * (1 - np.linspace(0, 1, 6)) ** .8 + .002, ust=(0, 0, 1), kal=.3, bant=(3, 3, 2), alt=(3, 3), kontur=.03)
    for i in range(5):
        u = np.linspace(.12 + .5 * s_, 1, 14); a = i * TP / 5 - 1.5 * u - 1.2 * o; r = .2 + (2.1 + .7 * sa(i, 1)) * o * u; k.serit(np.stack([np.cos(a) * r, np.sin(a) * r, .14 + .45 * np.sin(np.pi * u) * (1 - .8 * s_)], 1), np.interp(np.linspace(0, 1, 14), [0, .55, 1], [0, 1, 0]) * .25 * (1 - .7 * s_), ust=(0, 0, 1), kal=.22, kontur=.026)
    for i in range(20): a = i * GA; v = V3(np.cos(a), np.sin(a), 0) * sr(i, 1, 2, 6) + V3(0, 0, sr(i, 2, 1.5, 4.5)); p = V3(0, 0, .1) + v * T * (1 - .5 * T) - V3(0, 0, 8 * T * T); p[2] = max(.05, p[2]); k.yaprak(p, .12, i, T * 12) if i % 2 else k.tas(p, .035 + .08 * sa(i, 4) ** 2, i, T * 12)


def iz(k, t):
    """sarmal yatmış ot halkası (tarla çemberi gibi); çakılınca ortada küçük çukur ve kesek"""
    b = 1 - ss(7., 8, t); g = ss(0, .25, t)
    for i in range(96):
        r = .45 + 1.95 * sa(i, 1) ** .6; a = i * GA; s = ss(r * .06, r * .06 + .08, t); e = V3(-np.sin(a), np.cos(a), 0) * .9 + V3(np.cos(a), np.sin(a), 0) * .35 * (1 if t > 1 else -1); geri = ss(5 + sa(i, 2), 7.7, t); k.ot(V3(np.cos(a) * r, np.sin(a) * r, 0), e * s * (1 - .7 * geri) + V3(0, 0, .85) * (1 - s * (1 - .65 * geri)) + V3(0, 0, .08), (.30 + .16 * sa(i, 3)) * (.15 + .85 * b), .036, i=i)
    for m in range(4): u = np.linspace(0, 1, 13); a = m * TP / 4 + u * 2.2; r = (.35 + 1.9 * u) * g; k.yer(np.stack([np.cos(a) * r, np.sin(a) * r, 0 * r], 1), uc(13, (.10 + .05 * (m % 2)) * b * g + .001, .4), 5 if m % 2 else 4, h=.013 + .001 * m)
    if t >= .99:
        a = np.linspace(0, TP, 15)[:-1]; r = np.array([.40 + .16 * sa(i, 5) for i in range(14)]) * (.5 + .5 * b); j = np.arange(14); k.ekle(np.vstack([np.stack([np.cos(a) * r, np.sin(a) * r, 0 * a + .024], 1), [[0, 0, .024]]]), np.stack([j, (j + 1) % 14, 0 * j + 14], 1), 4, .99, 1.)
        q = np.linspace(.3, 3.3, 9); h = np.sin((q - .3) / 3 * np.pi)[:, None]; d = np.stack([np.cos(q), np.sin(q), 0 * q], 1) * .36 * (.5 + .5 * b); k._bant(d + [0, 0, .03], d * (1 - .5 * h) + [0, 0, .03], 0, .99)
        for i in range(14): k.tas(V3(np.cos(a[i]) * r[i] * 1.2, np.sin(a[i]) * r[i] * 1.2, .04 * b), (.04 + .07 * sa(i, 6) ** 2) * b + .002, i, 1)


def eliz(k, t):
    """yapanın avucunda küçük burgu: aynı dönüş, sonra ters (hareketle eş)"""
    q = t / .5
    for m in range(3): u = np.linspace(0, 1, 9); a = m * TP / 3 + t * 20 + u * 3; r = .05 + .17 * u; k.serit(np.stack([np.cos(a) * r, np.sin(a) * r, .04 + .34 * u * min(1, q * 3)], 1), uc(9, .028 * (1 - ss(.7, 1, q)) + .001, .5), kal=.4, kontur=.009)


def uret(bpy=None):
    T = Teknik('futon_uzu'); T.parca('girdap', [.01, .05, .10, .15, .205, .265, .33, .40, .47, .54, .61, .68, .84, .88, .92, .96, 1.0, 1.04, 1.085, 1.13, 1.19, 1.26, 1.33], 1.42, girdap, yirt_bas=.9)
    T.parca('iz', [0, .05, .10, .16, .23, 1., 5.2, 6., 6.8, 7.3, 7.7], 8., iz, yirt_bas=.98); T.parca('eliz', np.arange(7) / 14, .5, eliz); T.bitir(PALET, bpy)


def olaylar(t, agiz):
    h = V3(0, HEDEF, 0); return [('eliz', t + .12, V3(.14, .50, 1.16), (0, 1, 0), 1.), ('girdap', t, h, (0, 1, 0), 1.), ('iz', t, h, (0, 1, 0), 1.)]
