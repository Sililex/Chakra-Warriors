"""futon_toppa - ağızdan güçlü rüzgâr (20 m, vuruş bırakıldığı an). Önerilen özgün ad: Fūton: Yaburi Kaze (yırtan rüzgâr).
Fikir: KOÇBAŞI. Üç farklı kalınlıkta ana akım, çevresinde onlarca ince hızlı çizgi; önde havanın yığıldığı, dışa yırtılan küt basınç duvarı.
Duvar 20 metreyi .24 sn'de geçer, otu yatırır, toprağı söker; uçta dağılıp kopar. Yerde tek parça, dallanan pürüzlü yırtık kalır."""
from hava import *
PALET = ['17243A', '6E9FCB', 'C4E2F5', 'FFFFFF', '5E4A30', 'B08F5A', '4F7434', '93B84C']
PRE = .38; HEDEF = 19.; SURE = .80; VAR = .24; KUKLA = 11.
ANLAR = [-.3, -.08, .02, .05, .08, .12, .16, .21, .28, .38, .52, 1.1]; SON = 1.5; VIDEO = ('arka', 'yan', 'hedef')
BAKIS = dict(yan=((16, 9, 3.4), (0, 9.5, 1.4), 68), on=((-4.5, 24, 3.4), (0, 11, 1.2), 52), uc=((3.6, -4.2, 3.0), (0, 7, 1.0), 56), arka=((.45, -4.4, 2.75), (0, 11, 1.0), 58), hedef=((7.2, 7.0, 2.5), (0, 12.2, 1.2), 62))
YAKIN = [(-.06, (2.6, 2.8, 1.8), (0, .8, 1.2), 48), (.045, (4.5, 2.2, 2.1), (0, 2.6, 1.3), 58), (.12, (7.5, 9, 2.4), (0, 9.5, 1.4), 58), (.15, (6.5, 8.5, 2.4), (0, 11.5, 1.4), 58), (.30, (7.5, 15, 3), (0, 18, 1.5), 58), (1.2, (3.2, 2.5, 4), (0, 9, 0), 56)]


def on(t): return 20. * min(1, t / VAR) ** .86 + 1.6 * (1 - np.exp(-max(0, t - VAR) * 7))
def var(y): return VAR * (y / 20.) ** (1 / .86)


def cekim(k, t):
    """nefes: iki yandan ağza çekilen farklı kalınlıkta çizgiler, yerden kalkan toz (döngü .5)"""
    for i in range(16):
        s = 1 if i % 2 else -1; f = (t / .5 * (1 + i % 2) + sa(i, 1)) % 1; R = 1.3 + 1.6 * sa(i, 2); z0 = (sa(i, 3) - .55) * 1.5
        yol = lambda u: V3(s * R * (1 - u) ** 1.2, .08 + 1.5 * sa(i, 5) * (1 - u) + .25 * np.sin(np.pi * u), z0 * (1 - u) ** 1.5); p = pencere(yol, f * 1.5 - .5, f * 1.5, 9)
        if p is not None: k.serit(p, uc(9, .018 + .07 * sa(i, 4) ** 2, .65), ust=(0, .3, 1), kal=.4, kontur=.011)
    for i in range(8): f = (t / .5 + sa(i, 9)) % 1; s = 1 if i % 2 else -1; k.tas(V3(s * 1.3 * (1 - f), .3 + .8 * sa(i, 6) * (1 - f), -1.38 + 1.3 * f ** 2.5), .03 + .03 * sa(i, 7), i, f * 7, kontur=.008)


def yirtik(k, p, w, ust, i, kontur=.024, kal=.24, dil=3, **g_):
    """ucu üç dile yırtılan şerit; dillerin önünde kopup giden parça"""
    n = len(p); m = int(n * .66); us = np.asarray(ust, float).reshape(-1, 3)[-1]; T = bir(p[-1] - p[-4]); S = bir(np.cross(T, np.asarray(ust, float).reshape(-1, 3)[-1])); g = w * (1 + .07 * np.sin(np.arange(n) * 1.3 + i)); ana = g.copy(); ana[m:] = g[m] * np.linspace(1, 0, n - m) ** 1.3; k.serit(p, ana, ust=ust, kal=kal, kontur=kontur, kop=.45 + .5 * sa(i, 31), **g_)
    W = g[m]; L = np.linalg.norm(p[-1] - p[m])
    for j, (y, boy, en) in enumerate(((-.62, .95, .50), (.55, 1.25, .42), (-.05, 1.65, .30))[:dil]):
        u = np.linspace(0, 1, 5); boy = boy * (.75 + .5 * sa(i, 40 + j)); q = p[m - 1] + np.outer(u * L * boy, T) + S * (y * W * (1 + 1.1 * u ** 1.5))[:, None] + np.outer(.25 * W * np.sin(u * 3 + j), np.asarray(ust, float).reshape(-1, 3)[-1]); k.serit(q, W * en * np.interp(u, [0, .3, 1], [.0, 1, 0]), ust=us, kal=kal, kontur=kontur * .8, kop=.1 + .5 * sa(i, 44 + j), **g_)
        if (i + j) % 3 == 0: c = q[-1] + T * L * (.12 + .35 * sa(i, 50 + j)) + S * W * y * .7; k.serit(c + np.outer(np.linspace(-.5, .5, 4) * W * 1.5, T + S * y * .5), uc(4, W * en * .55, .4), ust=us, kal=kal, kontur=kontur * .8, kop=.05 + .3 * sa(i, 60 + j))


def yar(y, R):
    """boru yarıçapı: ağızda dar, 6.5 m'de tam açık; ortası boş kalır (hedef görünür)"""
    return .10 + (R - .10) * np.clip(np.asarray(y, float) / 6.5, 0, 1) ** .80


def hat(y, a, R):
    """atış doğrultusuna paralel, a açısındaki kenar hattı (yatay geniş, dikey basık)"""
    y = np.asarray(y, float); r = yar(y, R); return np.stack([np.cos(a) * r, y, np.maximum(1.42 - .10 * np.clip(y / 6, 0, 1) + np.sin(a) * r * .78, .13)], -1)


def dis(a, n): return np.tile([np.cos(a), 0, np.sin(a)], (n, 1))


ANA = ((.02, 2.0, .50), (np.pi + .10, 2.05, .36), (np.pi - .72, 2.25, .19))                                  # açı, yarıçap, yarı en: sağ, sol, sol üst
LEV = [(-.36, 2.3, .50), (.10, 2.7, .62), (.46, 2.35, .40), (.88, 2.75, .46), (1.30, 2.6, .30), (2.52, 2.5, .36), (3.00, 2.95, .60), (3.36, 2.3, .40), (3.66, 2.6, .46)]   # levhalar: iki yanda öbek, tepede açıklık (oyuncunun bakış hattı)


def ruzgar(k, t):
    F = on(t); A = 21 * ss(.18, .56, t) ** 1.2; q = max(0, t - VAR); inc = 1 - .8 * ss(.32, .66, t); G = min(1, .22 + F / 7); s_ = 1 - .97 * ss(.03, .24, q); ac = 1 + .30 * (1 - np.exp(-q * 9))
    # --- üç ana akım: kenarda, atışa paralel
    if F - A > 1.2:
        for j, (a, R, w0) in enumerate(ANA):
            y = np.linspace(A, F - (.8, 1.5, .5)[j] * min(1, F / 5), 14); p = hat(y, a, R) + np.stack([0 * y, 0 * y, .10 * np.sin(y * .7 + j * 2 - t * 9) * np.clip(y / 6, 0, 1)], 1); yirtik(k, p, np.interp(np.linspace(0, 1, 14), [0, .10, .55, .9, 1], [0, .35, .85, 1, .7]) * (.04 + w0 * np.clip(y / 9, 0, 1)) * inc, dis(a, 14), j, kontur=.028, dil=2, bant=(2, 3, 1), alt=(3, 2))
    # --- orta akımlar + ince hız çizgileri: hepsi iki yan kenarda ve yukarıda, ortada hiçbiri yok
    for i in range(6):
        a = (-.25, .52, 2.62, 3.36, .95, 2.2)[i]; c = F - 1.2 - 9 * sa(i, 1) * min(1, F / 16); y0 = max(.4, A * .8, c - (3 + 5 * sa(i, 2)) * min(1, F / 9))
        if c - y0 > .8: y = np.linspace(y0, c, 7); k.serit(hat(y, a, 1.75 + .8 * sa(i, 3)), uc(7, .06 + .10 * sa(i, 4), .7, .6) * inc, ust=dis(a, 7), kal=.28, kontur=.018, alt=(3, 2))
    for i in range(18):
        c = ((sa(i, 5) + t * (3.2 + 2 * sa(i, 6))) % 1) * (F - A * .6) + A * .6; y0 = max(.5, c - 2 - 5 * sa(i, 7))
        if c > F + .8 or c - y0 < .6 or sa(i, 8) < ss(.36, .74, t): continue
        a = sr(i, 9, -.45, 1.0); a = np.pi - a if i % 2 else a; y = np.linspace(y0, c, 4); k.serit(hat(y, a, 1.6 + 1.3 * sa(i, 10)), uc(4, .018 + .024 * sa(i, 11), .75, .5), ust=dis(a, 4), bant=(2, 3, 2), alt=(2, 2), kal=.5, kontur=.010)
    # --- basınç duvarı: uzun levhalar boru kenarında atışa paralel gelir, yalnız ön kenarda dışa kıvrılıp yırtılır
    if t > .015 and s_ > .04:
        for i, (a, R, w0) in enumerate(LEV):
            u = np.linspace(0, 1, 12); r0 = yar(F, 1.55) * (.35 + .65 * G); uz = min(1, F / 13); r1 = R * G * ac * (.52 + .48 * uz); geri = (1.2 + 5.8 * sa(i, 12) * uz) * G * (1 - .75 * ss(0, .2, q)); r = r0 + (r1 - r0) * np.sin(np.minimum(u * 2.1, 1.571)) + .25 * G * u ** 2; y = F - .8 * sa(i, 13) * G - 1.9 * G * (1 - u) ** 2.2 + .30 * G * np.sin(np.pi * u) - geri * np.clip((u - .30) / .70, 0, 1) ** 1.7 + q * 14 * u * sa(i, 14); b = a + .16 * u * (1 if i % 2 else -1); P = np.stack([np.cos(b) * r, np.maximum(y, .2), np.maximum(1.32 + np.sin(b) * r * .76, .12 + .02 * (i % 3))], 1)
            w = np.interp(u, [0, .14, .45, .8, 1], [.0, .75, 1, .85, .45]) * w0 * G * s_; U = np.stack([np.cos(b) * (.25 + u), 1.15 - u, np.sin(b) * (.25 + u)], 1); yirtik(k, P, w, U, 20 + i, kontur=.030, kal=.14, dil=2, bant=(3, 3, 2), alt=(3, 2))
        for i in range(4):                                                                                    # ön kenarda yığılan kısa kırık dilimler (yalnız kenar halkası)
            a = (-.45 + 1.35 * sa(i, 15)) if i % 2 else (np.pi + .45 - 1.35 * sa(i, 15)); b = a + np.linspace(-.20, .20, 5) * (.8 + .7 * sa(i, 16)); r = 2.15 * G * ac * (1 + .22 * sa(i, 17)); p = np.stack([np.cos(b) * r, F + (.25 - .9 * sa(i, 18)) * G - .5 * np.linspace(-1, 1, 5) ** 2 + q * 5, np.maximum(1.32 + np.sin(b) * r * .78, .15)], 1); k.serit(p, uc(5, .30 * G * s_, .5), ust=(np.cos(a) * .4, 1, np.sin(a) * .4), kal=.2, bant=(3, 3, 2), alt=(2, 2), kontur=.026)
    # --- sökülen toprak: yarıktan iki yana ve öne
    for i in range(46):
        y = .8 + 19 * sa(i, 20); T = t - var(y)
        if not 0 < T < .75: continue
        s = 1 if i % 2 else -1; b = sa(i, 21) ** 2.2; v = V3(s * sr(i, 22, 2.2, 6.5), sr(i, 23, 5, 17), sr(i, 24, 2.5, 8.0) * (1 - .35 * b)); h = (1 - np.exp(-2.4 * T)) / 2.4; p = V3(s * (.3 + .4 * sa(i, 25)), y, .05) + V3(v[0] * h, v[1] * h, v[2] * T - 9.5 * T * T)
        if p[2] < 0: continue
        if i % 5 == 0: k.serit(p + np.outer(np.linspace(-.16, .16, 3), donme(T * 12, i) @ V3(0, 1, 0)), uc(3, .028, .5), bant=(7, 7, 6), alt=(6, 6), kontur=0., kop=sa(i, 7))
        else: k.tas(p, .05 + .25 * b, i, T * 9, kontur=.014)
    for i in range(18):                                                                                       # duvarın ayağında dışa fışkıran toprak dilleri
        g = 1.4 + 17.8 * (i + .5) / 18; T = t - var(g)
        if not 0 < T < .15: continue
        s = 1 if i % 2 else -1; o = T / .15; d = V3(s * (.9 + .4 * sa(i, 26)), .75, .55 + .4 * sa(i, 27)); L = (.8 + .9 * sa(i, 28)) * min(1, .45 + g / 9) * (.45 + .55 * np.sqrt(o)); u = np.linspace(.65 * o, 1, 5)[:, None]; k.serit(V3(s * .45, g, .03) + d * L * u - np.array([0, 0, .8]) * u ** 2 * o, uc(5, .18 * (1 - .7 * o), .35), ust=(0, -.4, 1), bant=(5, 5, 4), alt=(4, 4), kal=.4, kontur=.02)


def orta(y): return .34 * np.sin(y * .55 + .8) + .16 * np.sin(y * 1.7) + .07 * np.sin(y * 4.3 + 1)


def yirtma(k, y0, y1, xf, en, c, h, i, zem, n=None):
    """kenarları birbirinden bağımsız tırtıklı, kesintisiz zemin parçası (sağ kenar A, sol kenar B)"""
    n = n or max(4, int((y1 - y0) / .22)); y = np.linspace(y0, y1, n); x = xf(y); j = np.arange(n); e = en * np.interp(y, [y0, y0 + .15 * (y1 - y0), y0 + .8 * (y1 - y0), y1], [.1, 1, .85, 0]); A = np.stack([x + e * (.55 + .85 * np.array([sa(q, 70 + i) for q in j])), y + .10 * np.array([sa(q, 72 + i) for q in j]), 0 * y + h], 1); B = np.stack([x - e * (.55 + .85 * np.array([sa(q, 74 + i) for q in j])), y + .10 * np.array([sa(q, 76 + i) for q in j]), 0 * y + h], 1); k._bant(A, B, c, .99, zem)


def iz(k, t):
    """kesintisiz yırtık: soyulmuş toprak yatağı + içinde koyu yarık + ana yarığa bağlı yan dallar + kalkık kenar levhaları; ot dışa yatık"""
    b = 1 - ss(6., 7, t); Y = min(19.6, max(1.3, on(t) - .5))
    yirtma(k, .9, Y, orta, .74 * b + .002, 4, .012, 0, 1.); yirtma(k, 1.1, max(1.25, Y - .2), lambda y: orta(y) - .10, .46 * b + .002, 5, .017, 1, 1.); yirtma(k, 1.2, max(1.3, Y - .3), lambda y: orta(y) + .07, .22 * b + .002, 0, .024, 2, 0.)
    for i in range(15):                                                                                       # yan dallar: kökü ana yarığın içinde
        y0 = 1.8 + 1.15 * i + .5 * sa(i, 1); o = ss(0, .07, t - var(y0))
        if o <= 0: continue
        s = 1 if i % 2 else -1; L = (.7 + 1.5 * sa(i, 2)) * o; n = 8; u = np.linspace(0, 1, n); x = orta(y0) + s * u * L * .85; y = y0 + u * L * (.6 + .7 * sa(i, 3)); x = x + .10 * np.array([sa(q, 80 + i) - .5 for q in range(n)]) * (u > .1); p = np.stack([x, y, 0 * u], 1); w = (1 - u) ** .8; k.yer(p, (.26 * w + .02 * (u < 1)) * b * o + .001, 4, h=.014); k.yer(p, .085 * w * b * o + .001, 0, h=.026, zem=0.)
    for i in range(34):                                                                                       # kenarda kalkıp dışa devrilmiş toprak levhası + iri kesek
        y = 1.6 + 17.5 * (i + sa(i, 4)) / 34; o = ss(0, .06, t - var(y))
        if o <= 0: continue
        s = 1 if i % 2 else -1; x = orta(y) + s * (.55 + .30 * sa(i, 5)); r = (.10 + .20 * sa(i, 6) ** 1.6) * o * b + .002
        if i % 3 == 0: d = V3(s * .75, .55, .55 * b); g = V3(-.6 * s, .8, 0); V = np.array([V3(x, y, 0) - g * r * 1.5, V3(x, y, 0) + g * r * 1.5, V3(x, y, 0) + d * r * 2.4 + g * r * .7, V3(x, y, 0) + d * r * 1.9 - g * r * .9]); V = np.vstack([V, V - [0, 0, .06 * o * b]]); k.cisim(V, [[0, 1, 2], [0, 2, 3], [4, 6, 5], [4, 7, 6], [0, 4, 5], [0, 5, 1], [1, 5, 6], [1, 6, 2], [2, 6, 7], [2, 7, 3], [3, 7, 4], [3, 4, 0]], (4, 5), .014, .99)
        else: k.tas(V3(x + s * .5 * sa(i, 8), y, r * .4), r, i, 1)
    for i in range(150):                                                                                      # ot: hiç dik doğmaz; duvarın altında yatık olarak uzar, sonra hafifçe kalkar
        y = 1.2 + 18.6 * sa(i, 9); s = 1 if i % 2 else -1; x = s * (.75 + (.8 + .11 * y) * sa(i, 10)); T = t - var(y) - .01
        if T <= 0: continue
        e = 1 - .40 * ss(.6, 1.8, T); k.ot(V3(x, y, 0), V3(s * .45, .95, .06) * e + V3(0, 0, .8) * (1 - e), (.34 + .22 * sa(i, 11)) * ss(-.02, .10, T) * (.05 + .95 * b), .045 * (.1 + .9 * b), i=i)


def uret(bpy=None):
    T = Teknik('futon_toppa'); T.parca('cekim', np.arange(8) / 16, .5, cekim, True)
    T.parca('ruzgar', [.02, .035, .06, .085, .115, .145, .175, .205, .24, .28, .325, .375, .43, .49, .56, .64, .72], SURE, ruzgar, yirt_bas=.40); T.parca('iz', [0, .03, .06, .09, .12, .15, .18, .21, .25, .32, .6, .9, 1.3, 1.8, 6., 6.3, 6.6], 7., iz, yirt_bas=.98); T.bitir(PALET, bpy)


def olaylar(t, agiz):
    m = agiz(0); return [('cekim', t + PRE, agiz(t), (0, 1, 0), 1., dict(omur=PRE)), ('ruzgar', t, V3(0, m[1] - .05, m[2] - 1.45), (0, 1, 0), 1.), ('iz', t, V3(0, m[1], 0), (0, 1, 0), 1.)]


def kukla(t):
    """önizleme hedefi (oyunda hedefi oyunun kendi itme gücü taşır): (poz 0/1, yer, geriye yatma açısı)"""
    T = t - var(KUKLA - .7)
    if T <= 0: return 0, V3(0, KUKLA, 0), 0.
    d = 8.0 * (1 - np.exp(-3.4 * T)); return 1, V3(.25 * d * .3, KUKLA + d, max(0, 4.6 * T - 8.5 * T * T)), 1.25 * ss(0, .5, T)
