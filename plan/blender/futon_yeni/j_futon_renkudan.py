"""futon_renkudan - derin nefesle sıkıştırılan dev hava topu (30 m/sn, yarıçap 1.4; çarpınca 5 m).
Fikir: DÜĞÜM. Nefes tek uzun hava şeridini düğüm olana dek dolar; düğüm yolda sıkışıp gevşeyerek yuvarlanır. Çarpınca çözülür:
üç ucu kırbaç gibi açılarak zemini döver, geride üç kıvrık kırbaç yarası kalır. Atış bırakıştan .40 sn sonra (oyundaki gibi)."""
from hava import *
PALET = hava_rengi(-0.2)
PRE = .45; HEDEF = 13.; ATIS = .40
ANLAR = [-.3, 0, .22, .36, .42, .52, .66, .79, .86, .94, 1.08, 1.6]; SON = 2.0
BAKIS = dict(yan=((15, 6.5, 3.6), (0, 7, 1.5), 60), on=((-5, 20.5, 3.6), (0, 7, 1.2), 52), uc=((4.0, -4.6, 3.2), (0, 6, 1.0), 56))
YAKIN = [(.30, (2.6, 3.2, 1.9), (0, .8, 1.35), 46), (.44, (3.2, 3.8, 2.1), (0, 1.8, 1.4), 50), (.62, (4.2, 9.2, 2.3), (0, 6.8, 1.4), 48), (.84, (7.5, 8.5, 3.6), (0, 13, 1.1), 52), (.95, (7.5, 8.5, 3.6), (0, 13, 1.1), 52), (1.8, (5, 9, 5), (0, 13, 0), 52)]


def dugum(f, don=0., s=.40, sk=1.):
    a = f * TP; r = 2 + 1.05 * np.cos(3 * a); x, z, y = r * np.cos(2 * a + don), r * np.sin(2 * a + don), 1.15 * np.sin(3 * a) * sk; return np.stack([x, y, z], -1) * s


def sar(k, t):
    """nefes: önce hava düz şeritler hâlinde ağza akar, .30'dan sonra ağız önünde düğüm dolanmaya başlar (0 -> .85, tek sefer; basılı tutarken son .4 sn döner)"""
    ac = ss(0, .3, t)
    for i in range(11):
        a = i * GA; f = (t / .42 + sa(i, 1)) % 1; R = 1.6 + 1.3 * sa(i, 2); yol = lambda u: V3(np.cos(a + 1.1 * u * u) * R * (1 - u), .35 + (.8 + 1.2 * sa(i, 3)) * (1 - u) ** 1.2, np.sin(a + 1.1 * u * u) * R * .8 * (1 - u)); p = pencere(yol, f * 1.5 - .5, f * 1.5, 9)
        if p is not None: k.serit(p, uc(9, (.05 + .04 * sa(i, 4)) * ac + .002, .65), kal=.42, kontur=.014)
    b = ss(.25, .85, t)
    if b > .03: n = max(8, int(44 * b)); f = np.linspace(0, b, n); s = .06 + .13 * b; k.serit(dugum(f, -t * 9, s) + [0, .35, 0], np.interp(np.linspace(0, 1, n), [0, .1, .9, 1], [0, 1, 1, 0]) * (.05 + .05 * b), ust=bir(dugum(f, -t * 9, s)) + [0, .01, 0], kal=.4, kontur=.018)


def mermi(k, t):
    """yuvarlanan düğüm (.32 sn, 8 kare = üçte bir tur): iki kare sıkışık, sonra gevşer; iki boş ucu arkada savrulur"""
    m = int(round(t / .04)) % 8; s = (.40, .46, .50, .52, .50, .46, .39, .37)[m]; don = -TP / 3 * m / 8 * 2; f = np.linspace(0, 1.03, 58); P = dugum(f, don, s, (1.3, 1.1, 1., 1., 1., 1.1, 1.35, 1.45)[m]); k.serit(P, .20 * (.52 / s) ** .5 * (1 + .12 * np.sin(f * 30)), ust=bir(P) + [0, .01, 0], kal=.36, kontur=.034)
    for j in range(2):
        a = don + j * np.pi + .4; u = np.linspace(0, 1, 13); r = .95 * (1 - .55 * u); L = 2.6 + .5 * j; k.serit(np.stack([np.cos(a + 2.4 * u) * r, .2 - L * u, np.sin(a + 2.4 * u) * r], 1), np.interp(u, [0, .2, .6, 1], [.02, .13, .09, 0]), ust=np.stack([np.cos(a + 2.4 * u), 0 * u, np.sin(a + 2.4 * u)], 1), kal=.3, kontur=.022)
    for i in range(6): f1 = (sa(i, 1) + m / 8) % 1; a = i * GA; p = V3(np.cos(a) * 1.25, .8 - 3.6 * f1, np.sin(a) * 1.25); k.serit(p + np.outer(np.linspace(0, -.7, 5), [0, 1, 0]), uc(5, .035, .4), kal=.5, kontur=.012)


def carpma(k, t):
    """çözülüş: düğüm yassılıp gerilir (iki kare), üç uç kırbaç gibi açılır; ortada kısa patlama yıldızı"""
    if t < .09: q = t / .09; f = np.linspace(0, 1.03, 58); P = dugum(f, .5 * q, .50 + .10 * q, .45) * [1.15 + .2 * q, 1, .9]; k.serit(P, .17, ust=bir(P) + [0, .01, 0], kal=.36, kontur=.036); return
    T = t - .09; q = min(1, T / .75); o = 1 - (1 - q) ** 2.6; s_ = ss(.5, 1, q)
    if T < .11:
        for i in range(11): a = i * TP / 11 + .3 * sa(i); b = 1.0 + 1.3 * sa(i, 1); d = V3(np.cos(a), -.35, np.sin(a)); k.serit(d * np.linspace(0, b, 6)[:, None], .24 * (1 - np.linspace(0, 1, 6)) ** .8 + .002, ust=(0, -1, 0), kal=.3, bant=(3, 3, 2), alt=(3, 3), kontur=.035)
    for j in range(3):                                                                                        # üç kırbaç: içi hâlâ sarılı, dışı gerilen sarmal
        for kat, (w, rf) in enumerate(((.24, 1.), (.09, .86))):
            u = np.linspace(0, 1, 26); L = (1.2 + 5.0 * o) * rf * (1, .86, 1.1)[j]; sar_ = (3.9 * (1 - o) + 1.25); a = j * TP / 3 + .5 + sar_ * (1 - u) ** 1.0 * -1 + o * 1.1; r = .25 + L * u ** 1.15; z = -.25 + (1.9 * np.sin(np.pi * u * .9) * (1 - .75 * s_) + .55 * np.sin(u * 9 - T * 22) * u * (1 - o * .6)) - .75 * o * u; p = np.stack([np.cos(a) * r, np.sin(a) * r, np.maximum(z, -1.05)], 1)
            k.serit(p, np.interp(u, [0, .1, .45, .85, 1], [0, .5, 1, .55, 0]) * w * (1 - .7 * s_), ust=(0, 0, 1), kal=.28, kontur=.030)
    for i in range(30):
        a = i * GA; v = V3(np.cos(a), np.sin(a), 0) * sr(i, 1, 3, 9) + V3(0, 0, sr(i, 2, 2, 7)); p = V3(0, 0, -.95) + v * T * (1 - .35 * T) - V3(0, 0, 7 * T * T); p[2] = max(-1.05, p[2]); k.yaprak(p, .14, i, T * 10) if i % 4 == 0 else k.tas(p, .04 + .14 * sa(i, 5) ** 2, i, T * 11)


def iz(k, t):
    """ortada sığ oyuk, üç kıvrık kırbaç yarası; kenarlarına yığılmış kesek"""
    b = 1 - ss(7., 8, t); o = 1 - (1 - min(1, t / .5)) ** 2.4; a = np.linspace(0, TP, 19)[:-1]; r = np.array([.75 + .3 * sa(i, 3) for i in range(18)]) * min(1, t / .1 + .3) * (.5 + .5 * b); P = np.stack([np.cos(a) * r, np.sin(a) * r, 0 * a + .016], 1); j = np.arange(18); k.ekle(np.vstack([P, [[0, 0, .016]]]), np.stack([j, (j + 1) % 18, 0 * j + 18], 1), 4, .99, 1.)
    for m in range(3):
        u = np.linspace(0, max(.03, o), 17); aa = m * TP / 3 + 1.6 - 1.25 * (1 - u); rr = .35 + 5.2 * u ** 1.15 * (1, .86, 1.1)[m]; p = np.stack([np.cos(aa) * rr, np.sin(aa) * rr, 0 * u], 1); g = np.interp(u, [0, .15, .5, 1], [.3, 1, .7, 0]) * (1 + .2 * np.sin(u * 40)); k.yer(p, .30 * g * b + .001, 4, h=.014); k.yer(p * .985, .11 * g * b + .001, 0, h=.026, zem=0.); k.yer(p * 1.03, .06 * g * b + .001, 5, h=.03)
        for i in range(12):
            w = sa(i, m); s = 1 if i % 2 else -1; aw = m * TP / 3 + 1.6 - 1.25 * (1 - w); rw = .35 + 5.2 * w ** 1.15 + s * (.35 + .2 * sa(i, 9)); g = ss(w * .3, w * .3 + .08, t); k.tas(V3(np.cos(aw) * rw, np.sin(aw) * rw, .04 * b), (.05 + .10 * sa(i, m + 4) ** 2) * g * b + .002, i + m * 12, 1)


def uret(bpy=None):
    T = Teknik('futon_renkudan'); T.parca('sar', np.arange(14) * .0625, .875, sar, yirt_bas=.99); T.parca('mermi', np.arange(8) * .04, .32, mermi, True)
    T.parca('carpma', [0, .045, .09, .13, .175, .225, .28, .345, .42, .50, .59, .69, .80], .92, carpma, yirt_bas=.72); T.parca('iz', [0, .06, .12, .19, .27, .36, .5, 7., 7.35, 7.7], 8., iz, yirt_bas=.98); T.bitir(PALET, bpy)


def olaylar(t, agiz):
    m = agiz(ATIS) + V3(0, .5, 0); h = V3(0, HEDEF, 1.1); d = bir(h - m); s = np.linalg.norm(h - m) / 30; u = t - ATIS; L = []
    if u < 0: L.append(('sar', t + PRE, agiz(t), (0, 1, 0), 1.))
    if 0 <= u < s: L.append(('mermi', u, m + d * 30 * u, d, min(1, .4 + 5 * u)))
    return L + [('carpma', u - s, h, (0, 1, 0), 1.), ('iz', u - s - .1, V3(0, HEDEF, 0), (0, 1, 0), 1.)]
