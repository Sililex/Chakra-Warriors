"""fuuton_daitoppa - önündekileri savuran fırtına (geniş alan, ~20 m, ağızdan). Önerilen özgün ad: Fūton: Shiba Mekuri (çim soyan).
Fikir: ÇİM HALISI. Alçak ve geniş esinti, taranmış uzun akış şeritleri hâlinde toprağın altına girer; çimi şerit şerit söküp halı gibi rulo yaparak öne yuvarlar.
Silüet: dizden bel hizasına, yelpaze gibi yayılan yassı örtüler + önlerinde yuvarlanan toprak rulolar. Yerde çıplak şeritler ve uçlarında duran rulolar kalır."""
from hava import *
from tarz import yirtik, yirtma, levha, sacinti
PALET = hava_rengi(0.5, toprak=('7D6442', 'C9AC78'))
PRE = .35; HEDEF = 14.; SURE = .76; KUKLA = 9.5; VAR = .40
ANLAR = [-.3, -.1, .04, .08, .13, .18, .24, .32, .42, .55, .75, 1.3]; SON = 1.7; VIDEO = ('arka', 'yan', 'hedef')
BAKIS = dict(yan=((16.5, 8, 4.2), (0, 8.5, .8), 66), on=((-6, 23, 4.4), (0, 9, .8), 55), uc=((5.2, -6.2, 5.0), (0, 7, .5), 60), arka=((.45, -4.4, 2.75), (0, 11, 1.0), 58), hedef=((7.4, 5.2, 2.7), (0, 11.0, .9), 62))
YAKIN = [(-.10, (3.6, 3.8, 2.0), (0, .9, 1.0), 48), (.10, (6, 3, 2.6), (0, 6, .7), 58), (.20, (7, 7.5, 2.6), (0, 11, .6), 58), (.30, (3.5, 17, 2.2), (0, 14, .6), 58), (.42, (7, 9, 4), (0, 15, .5), 58), (1.4, (5, 5, 5), (0, 12, 0), 58)]
# şerit: orta açı, yarı açı, durduğu mesafe, gecikme  (sıklık ve genişlik bilerek eşit değil)
SER = [(-.50, .050, 11.0, .04), (-.345, .088, 17.2, .0), (-.165, .070, 13.4, .05), (.015, .105, 18.8, .0), (.200, .058, 14.6, .045), (.345, .078, 19.4, .01), (.505, .055, 12.2, .03)]


def on(t, son=20.): return son * np.clip(t / VAR, 0, 1) ** .78
def var(r): return VAR * (np.clip(r, 0, 20) / 20.) ** (1 / .78)
def yer_(r, a, z=0.): return np.stack([np.sin(a) * r, np.cos(a) * r, 0 * r + z], -1)


def cekim(k, t):
    """nefes: geniş yelpazeden yapana yerden koşan toz ve ot; ayak ucunda yukarı kıvrılır (döngü .6)"""
    for i in range(13):
        a = -1. + 2. * sa(i, 1); f = (t / .6 + sa(i, 2)) % 1; R = 3.2 + 3.4 * sa(i, 3); yol = lambda u: V3(np.sin(a) * (R * (1 - u) ** 1.2 + .12), np.cos(a) * (R * (1 - u) ** 1.2 + .12) + .1, .08 + .06 * np.sin(u * 14 + i) + 1.3 * ss(.66, 1., u)); p = pencere(yol, f * 1.45 - .45, f * 1.45, 10)
        if p is not None: k.serit(p, uc(10, .018 + .085 * sa(i, 4) ** 2, .65), kal=.4, kontur=.012, bant=(2, 3, 1), alt=(1, 2))
    for i in range(16): f = (t / .6 + sa(i, 9)) % 1; a = sr(i, 8, -1.1, 1.1); r = 5.2 * (1 - f) ** 1.2 + .3; q = V3(np.sin(a) * r, np.cos(a) * r, .06 + .2 * abs(np.sin(f * 9 + i)) + .9 * ss(.7, 1, f)); k.yaprak(q, .09, i, f * 8) if i % 3 == 0 else k.tas(q, .025 + .04 * sa(i, 3), i, f * 8, kontur=.007)


def ort(k, i, a, R1, L, en, h, faz, t, inc, dil=3):
    """yere paralel yassı örtü: bayrak gibi dalgalanır, önü yırtık"""
    r = np.linspace(max(.3, R1 - L), R1, 12); q = (r - r[0]) / max(.1, R1 - r[0]); z = 1.28 * (1 - ss(0, 3.4, r)) + h * ss(.4, 4, r) * (1 + .15 * np.sin(r * .80 - t * 17 + faz)); P = yer_(r, a + .05 * np.sin(r * .5 + faz)); P[:, 2] = np.maximum(z, .10); d = V3(np.cos(a), -np.sin(a), 0); w = np.interp(q, [0, .35, .8, 1], [0, .22, .85, 1]) * en * np.clip(r / 5.5, .10, 1.1) * inc; yirtik(k, P, w, V3(0, 0, 1) + d * .12 * np.sin(faz * 3), i, kontur=.028, kal=.10, dil=dil, bant=(2, 3, 2), alt=(1, 1))


def seritler():
    """yelpazeyi eşit olmayan akış şeritlerine böler: (sol açı, sağ açı, sıra)"""
    L = []; a = -.60; i = 0
    while a < .60: g = .030 + .075 * sa(i, 80) ** 1.5; L.append((a, min(.62, a + g), i)); a += g + (.022 if i % 5 == 4 else .003); i += 1
    return L


AKIS = seritler()


def akis(k, a0, a1, i, t):
    """tek akış şeridi: ortada komşusuna değer, iki ucu sivrilip ayrılır; öne doğru dalga koşar, ucu kendi zamanında kopar. Kendi yavaşlayan arkasına toplanarak biter"""
    son = ss(.34 + .10 * sa(i, 81), .54 + .12 * sa(i, 82), t); F = on(t - .05 * sa(i, 83), 18.5 + 2.4 * sa(i, 84)) + 2.5 * ss(.36, .7, t)
    if F < .9 or son > .97: return
    n = 14; u = np.linspace(0, 1, n); L = min(F - .35, 5.5 + 7.5 * sa(i, 85) ** 1.2) * (1 - .55 * son); r = F - min(1, F / 7) * 2.6 * sa(i, 86) - L * (1 - u); r = np.maximum(r, .35 + .02 * np.arange(n)); en = np.interp(u, [0, .30, .62, .86, 1], [.0, .72, 1., .55, 0]) * (1 - son) ** .8
    c = (a0 + a1) / 2 + .030 * np.sin(r * .62 - t * 9 + .35 * i) * np.clip(r / 6, 0, 1); h = (a1 - a0) / 2 * en * 1.10; z = 1.26 * (1 - ss(0, 3.4, r)) + ss(.4, 4, r) * (.30 + .16 * np.sin(r * 1.15 - t * 21 + i * .55) + .16 * (sa(i, 87) - .3)) + (.10 + .55 * sa(i, 88) ** 2) * u ** 4 * min(1, F / 7); yuv = (.05 + .5 * (a1 - a0)) * np.clip(r / 8, .1, 1) * en
    M = []
    for q, yk in ((-1., 0.), (-.35, 1.), (.30, 1.), (1., 0.)): a = c + h * q; M.append(np.stack([np.sin(a) * r, np.cos(a) * r, np.maximum(z + yuv * yk, .07)], 1))
    levha(k, np.stack(M, 1), (1, 1, 2), ((2, 3, 1), (3, 3, 2), (1, 3, 2))[i % 3], kenar=.012 + .10 * (a1 - a0), kop=.15 + .8 * sa(i, 89))


def ruzgar(k, t):
    son = ss(.36, .66, t); inc = 1 - .9 * son; F = on(t); A = 17 * ss(.34, .86, t)
    for a0, a1, i in AKIS: akis(k, a0, a1, i, t)
    for i in range(5):                                                                                        # örtülerin arasından fırlayan daha yüksek, dar akım (nişan çizgisi dışında)
        a = (-.43, -.27, .20, .30, .44)[i]; f = on(t - .02 - .05 * sa(i, 4), 19) + 3 * ss(.3, .8, t); f > 1.5 and inc > .2 and ort(k, 30 + i, a, f, min(f - .3, 9.), .26 + .14 * sa(i, 5), .85 + .35 * sa(i, 6), i * 1.7, t, inc, 1)
    for i in range(20):                                                                                       # yere yapışık ince hız çizgileri
        c = ((sa(i, 7) + t * (2.8 + 2 * sa(i, 8))) % 1) * max(0, F - A) + A; r0 = max(.6, c - 2 - 4.5 * sa(i, 9))
        if c > F or c - r0 < .7 or sa(i, 10) < son: continue
        a = sr(i, 11, .10, .60) * (1 if i % 2 else -1); r = np.linspace(r0, c, 4); P = yer_(r, a); P[:, 2] = 1.2 * (1 - ss(0, 3.4, r)) + .14 + 1.1 * sa(i, 12) ** 2 * np.clip(r / 8, 0, 1); k.serit(P, uc(4, .018 + .024 * sa(i, 13), .75, .5), bant=(2, 3, 2), alt=(1, 1), kal=.5, kontur=.010)
    ac = lambda i: SER[i % 7][0] + SER[i % 7][1] * 1.6 * (sa(i, 14) - .5); r0 = lambda i: 1.2 + (SER[i % 7][2] - 1) * sa(i, 15)
    sacinti(k, t, lambda i: var(r0(i)) + SER[i % 7][3], lambda i: yer_(np.float64(r0(i)), ac(i), .15), lambda i: V3(np.sin(ac(i)), np.cos(ac(i)), 0) * sr(i, 16, 4, 14) + V3(sr(i, 17, -2, 2), 0, sr(i, 18, 2.5, 7)), 46, ot=3)


def rulo(k, i, D, r, dur=0., b=1.):
    """soyulan çimin rulosu: dışı toprak, içi çim; D merkez mesafesi, r yarıçap. Alttan yere bağlı, sarmal uç içeride"""
    a, ya, R, g = SER[i]; n = 17; f = np.linspace(0, 1, n); ph = -np.pi / 2 - f * TP * 1.45; rr = r * (1 - .50 * f) * (1 + .06 * np.array([sa(j, 90 + i) - .5 for j in range(n)])); y = D + np.cos(ph) * rr * (1 + .25 * dur); z = r * (1 - .18 * dur) + np.sin(ph) * rr * (1 - .18 * dur) + .015; W = np.full(n, np.tan(ya) * D); yan = V3(np.cos(a), -np.sin(a), 0); C = yer_(y, a); C[:, 2] = z; e = lambda s: (W * (1 - .10 * f) * (.72 + .40 * np.array([sa(j // 2, 92 + i + s) for j in range(n)])))[:, None] * b
    M = np.stack([C - yan * e(0), C - yan * e(0) * .30, C + yan * e(3) * .42, C + yan * e(3)], 1); M = M + (np.array([[sa(j * 4 + q, 95 + i) for q in range(4)] for j in range(n)]) - .5)[:, :, None] * V3(.10, .16, .12) * r * 2 * b; levha(k, M, (7, 6, 7), (5, 5, 5), kenar=.030 * b, kop=.99)
    for j in range(12):                                                                                       # dış yüz: üst ışıkta, alt gölgede; düzensiz topak lekeleri
        for q in range(3):
            if np.sin((ph[j] + ph[j + 1]) / 2) < -.15 or sa(j * 3 + q, 97 + i) < .22: B = M[j:j + 2] + np.stack([0 * ph[j:j + 2], np.cos(ph[j:j + 2]), np.sin(ph[j:j + 2])], 1)[:, None] * .006; k._bant(B[:, q + 1], B[:, q], 4, .99)
    for q in range(5): x = sa(q, 98 + i); v = np.linspace(0, 1, 4); kok = C[int(3 + 5 * x)] + yan * W[int(3 + 5 * x)] * (1.5 * sa(q, 99 + i) - .75); k.serit(kok + np.outer(v, V3(.10 * (x - .5), -.10, .20) * b) + np.outer(v ** 2, V3(0, -.12, -.10) * b), uc(4, .014 * b + .001, .2), bant=(4, 5, 4), alt=(4, 4), kontur=0., kop=.99)      # sarkan kök telleri
    for s in (0, 2):                                                                                          # iki kenardan sarkan çim saçağı
        for j in range(1, n - 5, 2): q = M[j, 0 if s == 0 else 3]; dy = V3(0, np.cos(ph[j]), np.sin(ph[j])); k.ot(q - [0, 0, .02], yan * (-.7 if s == 0 else .7) + dy * .55, (.20 + .14 * sa(j, i + s)) * b + .002, .035 * b + .001, i=j + i * 9 + s)


def iz(k, t):
    """çıplak toprak şeritleri (tırtıklı, ayak ucuna kadar bağlı) + yuvarlanan, sonunda olduğu yerde kalan rulolar + iki yana yatık ot"""
    b = 1 - ss(7., 8, t); m = max(1.2, min(2.1, on(t))); q = np.linspace(-.50, .50, 13); d = np.array([sa(j, 5) for j in range(13)]); r = m * (.78 + .3 * d) * b + .01; k.ekle(np.vstack([yer_(r, q, .012), [[0, .55, .012]]]), np.stack([np.arange(12) + 1, np.arange(12), 0 * np.arange(12) + 13], 1), 4, .99, 1.)
    for i, (a, ya, R, g) in enumerate(SER):
        T = t - g; D = on(T, R)
        if D < 1.6: continue
        n = max(4, int(D / .8)); r = np.linspace(1.4, D, n); P = yer_(r, a); w = np.tan(ya) * r * b; yirtma(k, P, w * .62, 4, .014 + .0006 * i, i); yirtma(k, P[1:], w[1:] * .42, 5, .019 + .0006 * i, i + 9)
        for c in range(1 + (ya > .08)): u = np.linspace(.35 + .25 * c + .1 * sa(i, 50), .55 + .35 * c, 5) * D; yirtma(k, yer_(u, a + ya * (.5 * c - .28)), uc(5, .035 * b + .001, .5), 0, .026, i + 20 + c, 0.)
        dur = ss(0, .12, T - VAR); tit = .10 * np.sin((T - VAR) * 26) * np.exp(-max(0, T - VAR) * 9) if T > VAR else 0; rulo(k, i, D + tit, (.13 + .30 * (D / 20) ** .55) * (.8 + .4 * sa(i, 30)) * (.05 + .95 * b), dur, .05 + .95 * b)
        for j in range(3): s = 1 if j % 2 else -1; o = ss(0, .08, T - VAR); y = R + .5 + .9 * sa(i, 32 + j); o > 0 and k.tas(yer_(np.float64(y), a + s * ya * sa(i, 35 + j), .06), (.07 + .16 * sa(i, 38 + j) ** 2) * o * b + .002, i * 3 + j, 1)
    for i in range(130):                                                                                      # şeritlerin arasında kalan çim: yatık uzar
        j = i % 6; a = (SER[j][0] + SER[j][1] + SER[j + 1][0] - SER[j + 1][1]) / 2 + .05 * (sa(i, 41) - .5); r = 2.4 + 16 * sa(i, 42) ** .8; T = t - var(r) - .02
        if T <= 0: continue
        e = 1 - .4 * ss(.7, 2., T); k.ot(V3(np.sin(a) * r, np.cos(a) * r, 0), V3(np.sin(a), np.cos(a), .05) * e + V3(0, 0, .8) * (1 - e), (.32 + .24 * sa(i, 43)) * ss(-.02, .10, T) * (.05 + .95 * b), .045 * (.1 + .9 * b), i=i)


def uret(bpy=None):
    T = Teknik('fuuton_daitoppa'); T.parca('cekim', np.arange(9) / 15, .6, cekim, True); T.parca('ruzgar', [.035, .05, .08, .11, .145, .18, .215, .25, .29, .335, .385, .44, .50, .56, .62, .68], SURE, ruzgar, yirt_bas=.45)
    T.parca('iz', [0, .035, .07, .105, .14, .175, .21, .245, .28, .32, .36, .40, .45, .50, .56, .63, .9, 1.3, 2., 7., 7.4, 7.7], 8., iz, yirt_bas=.98); T.bitir(PALET, bpy)


def olaylar(t, agiz):
    return [('cekim', t + PRE, V3(0, 0, 0), (0, 1, 0), 1., dict(omur=PRE)), ('ruzgar', t, V3(0, .35, 0), (0, 1, 0), 1.), ('iz', t, V3(0, 0, 0), (0, 1, 0), 1.)]


def kukla(t):
    T = t - var(KUKLA - .6)
    if T <= 0: return 0, V3(0, KUKLA, 0), 0.
    d = 6.5 * (1 - np.exp(-3. * T)); return 1, V3(.5 * ss(0, .6, T), KUKLA + d, max(0, 3.2 * T - 5.5 * T * T)), 1.5 * ss(0, .5, T)
