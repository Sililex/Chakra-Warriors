"""fujinheki - rüzgâr savunma duvarı (kişinin çevresinde 4 sn, yarıçap ~2.4; mermi saptırır, yaklaşanı iter).
Fikir: ÖRGÜ. Ters yönlere yatan iki takım şerit birbirinin altından üstünden geçip hasır gibi döner; aralarındaki gözlerden içerisi görünür.
Mermi değdiği yerde örgü bir an sıkışır (saptirma). Biterken bağ çözülür, şeritler yana savrulur."""
from hava import *
PALET = hava_rengi(-0.6)
PRE = .25; HEDEF = 0.
ANLAR = [-.18, -.04, .03, .08, .15, .25, .5, .9, 1.3, 2.05, 2.16, 2.3]; SON = 2.6; SURE = 4.
BAKIS = dict(yan=((8.2, 0, 2.4), (0, 0, 1.2), 50), on=((-1.5, 8.2, 2.6), (0, 0, 1.2), 50), uc=((5.4, -5.6, 4.4), (0, 0, 1.0), 50))
YAKIN = [(.05, (5, 4.6, 2.4), (0, 0, 1.0), 48), (.18, (5, 4.6, 2.4), (0, 0, 1.1), 48), (.7, (4.4, 4.2, 2.0), (0, 0, 1.2), 50), (1.25, (3.8, 3.0, 1.8), (1.4, 1.6, 1.2), 46), (2.12, (5.6, 5.2, 2.8), (0, 0, 1.2), 52), (.7, (1.0, -1.4, 7.4), (0, 0, .6), 52)]
N = 8


def tel(k, i, yon, t, boy=1., ac=0., ince=1.):
    H = (2.45 + .5 * (i % 2)) * boy; n = 20; u = np.linspace(0, 1, n); z = .06 + H * u; f = i * TP / N + (0 if yon > 0 else TP / N * .5); a = f + yon * (2 * TP / N * t / .8 + .52 * z); R = 2.35 + .16 * np.cos(np.pi * z / .755 + (0 if yon > 0 else np.pi) + i * np.pi) + .10 * np.sin(z * 1.4) - .25 * u ** 3 + ac * (1.2 + u); w = np.interp(u, [0, .12, .75, 1], [.10, .17, .15, 0]) * ince
    k.serit(np.stack([np.cos(a) * R, np.sin(a) * R, z], 1), w, ust=np.stack([np.cos(a), np.sin(a), 0 * a], 1), kal=.15, kontur=.024, bant=(2, 3, 1) if yon > 0 else (1, 2, 1), alt=(1, 1), kop=sa(i, 40 + yon))


def dip(k, t, g=1.):
    for i in range(14):
        a = i * TP / 14 + TP / 14 * 2 * t / .8; v = np.linspace(0, 1, 8); b = a + v * .33; r = 2.58 + .20 * (i % 2) + .12 * v; k.serit(np.stack([np.cos(b) * r, np.sin(b) * r, .07 + .10 * np.sin(np.pi * v)], 1), uc(8, .07 * g + .001, .6), ust=(0, 0, 1), bant=(2, 3, 1), alt=(1, 1), kal=.45, kontur=.014)
    for i in range(16): j = i % 4; a = i * TP / 16 + j * .13 + TP / 4 * t / .8; r = 2.55 + .10 * j; p = V3(np.cos(a) * r, np.sin(a) * r, .15 + (.2, 1.5, .7, 2.1)[j] * g); k.yaprak(p, .12, j, 0) if j % 2 else k.tas(p, .045, j, 0, kontur=.01)


def kalkis(k, t):
    """şeritler yerden sırayla sürüp birbirine geçer"""
    for y in (1, -1):
        for i in range(N): q = ss(.015 * i, .015 * i + .16, t) if y > 0 else ss(.05 + .015 * i, .22 + .013 * i, t); q > .04 and tel(k, i, y, t - .32, q * (1.12 if .5 < q < 1 else 1.))
    dip(k, t - .32, ss(0, .2, t))


def duvar(k, t):
    for y in (1, -1):
        for i in range(N): tel(k, i, y, t)
    dip(k, t)


def saptirma(k, t):
    """mermi değince (yerel +Y dışarı): örgü o noktada düğümlenir, gelen hız yanlara çizgi çizgi kayar"""
    q = t / .3; o = 1 - (1 - q) ** 3
    for i in range(10): s = 1 if i % 2 else -1; h = (i // 2 / 4 - .5) * 1.5; u = np.linspace(.22 + .7 * o * ss(.1, 1, q), .3 + 1.25 * o * (.6 + .4 * sa(i)), 9); k.serit(np.stack([s * u, .28 - .42 * u ** 2 + .05 * i % .1, h * (.25 + .9 * u)], 1), uc(9, .085 * (1 - .6 * q), .35), ust=(0, 1, 0), kal=.35, bant=(3, 3, 2), kontur=.022)
    if q < .4:
        for i in range(6): a = i * TP / 6 + .3; d = V3(np.cos(a), .5, np.sin(a)); k.serit(d * np.linspace(0, .30 + .15 * (i % 2), 5)[:, None] + [0, .34, 0], .08 * (1 - np.linspace(0, 1, 5)) + .002, ust=(0, 1, 0), bant=(3, 3, 3), alt=(3, 3), kal=.3, kontur=.022)


def bitis(k, t):
    """bağ çözülür: iki takım ters yönlere, dışa ve yukarı savrulup incelir"""
    q = t / .42; o = 1 - (1 - q) ** 2
    for y in (1, -1):
        for i in range(N): tel(k, i, y, t * 2.6, 1 - .25 * q, ac=1.25 * o * (.5 + sa(i, y + 7)), ince=1 - .8 * ss(.2, 1, q))
    for i in range(18): a = i * GA; p = V3(np.cos(a), np.sin(a), 0) * (2.6 + 2.6 * o * sa(i, 1)) + V3(0, 0, max(.05, .3 + 1.6 * sa(i, 2) + 1.5 * t - 6 * t * t)); k.yaprak(p, .12, i, t * 12) if i % 2 else k.tas(p, .04 + .04 * sa(i, 3), i, t * 12)


def iz(k, t):
    """örgünün döndüğü yerde iki kopuk halka ve teğet yatmış ot; duvar bitince (5 sn) silinmeye başlar"""
    b = 1 - ss(7., 8, t); g = ss(0, .3, t)
    for m in range(2):
        for i in range(11):
            if sa(i, m + 20) < .22: continue
            v = np.linspace(-1, 1, 9); q = i * TP / 11 + m * .3 + v * (.16 + .10 * sa(i, m)); r = 2.45 + .30 * m + .05 * np.sin(v * 3 + i); k.yer(np.stack([np.cos(q) * r, np.sin(q) * r, 0 * q], 1), uc(9, (.07 + .07 * sa(i, m + 3)) * g * b + .001, .5), 4 + m, h=.013 + .002 * m)
    for i in range(80): r = 2.0 + 1.3 * sa(i, 1); a = i * GA; s = 1 if i % 2 else -1; geri = ss(5.2 + sa(i, 4), 7.6, t); e = g * (1 - .7 * geri); k.ot(V3(np.cos(a) * r, np.sin(a) * r, 0), (V3(-np.sin(a), np.cos(a), 0) * s * .8 + V3(np.cos(a), np.sin(a), 0) * .4) * e + V3(0, 0, .85) * (1 - .9 * e), (.28 + .14 * sa(i, 3)) * (.15 + .85 * b), .034, i=i)


def uret(bpy=None):
    T = Teknik('fujinheki'); T.parca('kalkis', [.02, .055, .09, .125, .165, .205, .25, .29], .32, kalkis, yirt_bas=.99); T.parca('duvar', np.arange(10) * .08, .8, duvar, True); T.parca('saptirma', [0, .035, .075, .12, .175, .235], .3, saptirma, yirt_bas=.8)
    T.parca('bitis', [0, .04, .085, .135, .19, .25, .31, .37], .42, bitis, yirt_bas=.7); T.parca('iz', [0, .08, .16, .24, .32, 5.4, 6.2, 7., 7.4, 7.7], 8., iz, yirt_bas=.98); T.bitir(PALET, bpy)


def olaylar(t, agiz):
    S = 2.02 - .32; o = V3(0, 0, 0); L = [('kalkis', t, o, (0, 1, 0), 1.), ('iz', t, o, (0, 1, 0), 1.), ('bitis', t - .32 - 1.6, o, (0, 1, 0), 1.), ('saptirma', t - 1.2, V3(1.75, 1.75, 1.25), (1, 1, 0), 1.)]
    if .32 <= t < 1.92: L.append(('duvar', t - .32, o, (0, 1, 0), 1.))
    return L
