"""Raiton, 2. tur dili: Hebi Ikazuchi, Hiraishin, Jinraisen, Raitoningu Sutorēto, Shichū Shibari.  bash bl.sh grup_d.py -- id
Oyun kodu raiton_g3.gd (mekanik eski RaitonFXA/B ile aynı)."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from canli import *
from grup_b import _isabet, MAVI, TOPRAK, kare15, ZP
RS = lambda k: np.random.default_rng(int(k) + 15001)
CELIK = ('E8EEF4', 'A8B4C2', '6E7A8A', '3E4654', '12161E')


def _yuk(T, tohum):
    z, s = kare15(10)
    def topla(a, i, t):
        r = RS(i * 11 + tohum)
        for k in range(3): d = birim(r.normal(0, 1, 3)); simsek(a, d * .05, d * r.uniform(.18, .42), .02, r, 4, .25, .3, 1)
    T.parca('topla', z, s, topla, MAVI, dongu=True)


def _vurus(T, ad, tohum, w0=.12, n=6, L=1.6, sure=.45):
    """çarpma: hedefte yukarı-yana taç + yere inen gövde; merkez çarpma yeri (yer z -1)"""
    Z = [0, .033, .09, .16, .24, .33, .42]
    def f(a, i, t):
        r = RS(i * 31 + tohum)
        if i == 6: return soluk(a, r)
        w = w0 * [1., 1.3, 1., .7, .4, .2][i]
        for k in range(n):
            g = k * 2.399 + r.uniform(-.3, .3); el = r.uniform(-.1, 1.1); B = V3(math.cos(g) * math.cos(el), math.sin(g) * math.cos(el), math.sin(el)) * L * r.uniform(.5, 1.)
            simsek(a, (0, 0, 0), B, w * r.uniform(.4, .8), r, 5, .2, .2, 1)
        govde(a, (0, 0, .1), (r.normal(0, .2), r.normal(0, .2), -1.0), w, r, .16, .3, tb=-1.)
        for k in range(9 if i < 4 else 3): r2 = RS(k + tohum + 50); d = birim(r2.normal(0, 1, 3) + [0, 0, .6]); a.kivilcim(d * (.3 + 6 * t) - [0, 0, 5 * t * t], d, .17, .012)
    T.parca(ad, Z, sure, f, MAVI)


# ================================================================ Hebi Ikazuchi: hedefi kovalayan şimşek yılanı
def j_raiton_hebi_ikazuchi():
    T = Teknik('raiton_hebi_ikazuchi'); _yuk(T, 100)
    z, s = kare15(10)
    def yilan(a, i, t):                                          # baş +Y ucunda (0, .4, 0); gövde geriye 3.2 m S kıvrımı ile süzülür, kuyruk kıl
        r = RS(i * 13 + 120); f = i / 10.; S = []
        for j in range(9): u = j / 8.; S.append(V3(.45 * math.sin(2 * np.pi * (f + u * 1.2)) * (.3 + .7 * u), -3.2 * u, .1 * math.sin(2 * np.pi * (f + u))))
        for j in range(8): simsek(a, S[j], S[j + 1], .09 * (1 - .8 * j / 8) + .01, r, 3, .14, .15, 1, bagli=True)
        h = S[0]; simsek(a, h, h + [.0, .55, .18], .075, r, 3, .14, .2, 1); simsek(a, h + [0, 0, -.06], h + [0, .5, -.16], .06, r, 3, .14, .2, 1)      # açık çene
        for sx in (1, -1): simsek(a, h + [sx * .06, .1, .05], h + [sx * .1, .5, .08], .02, r, 2, .2, 0, 0)      # diş
        for k in range(3): j = int(r.integers(1, 8)); d = birim(r.normal(0, 1, 3)); simsek(a, S[j], S[j] + d * r.uniform(.2, .5), .02, r, 3, .25, .3, 1)
    T.parca('yilan', z, s, yilan, MAVI, dongu=True)
    _vurus(T, 'isir', 140, .12, 7, 1.8)
    _isabet(T, 160)
    dl = lichtenberg(1.6, 5, RS(3), adim=.13, nokta=220, ic=.22, kill=.2, don=.42)
    T.iz('iz', dl, 1.6, ('8E6A44', '10181A'), 'B9DCFF', n=256, kalin=.08, kor_en=.34); T.bitir()


# ================================================================ Hiraishin: şimşek çubuğu saplanır, gökten üstüne yıldırım çeker
def cubuk(a, L=1.1, r_=.035):
    n = 6; V = []; F = []
    for z in (0., L):
        for k in range(n): g = k * 2 * np.pi / n; V.append(V3(math.cos(g) * r_, z, math.sin(g) * r_))
    V.append(V3(0, L + .18, 0)); V.append(V3(0, -.05, 0))
    F = [(k, (k + 1) % n, n + (k + 1) % n, n + k) for k in range(n)] + [(n + k, n + (k + 1) % n, 2 * n) for k in range(n)] + [((k + 1) % n, k, 2 * n + 1) for k in range(n)]
    a.kati(np.array(V), F, kon=.01, tonlar=(1, 2, 3), kop=.98)


def j_raiton_hiraishin():
    T = Teknik('raiton_hiraishin')
    z, s = kare15(5)
    def ucus(a, i, t):                                           # uçan çubuk (+Y), üstünde sürünen akım ve arkasında kıl kuyruk
        r = RS(i * 7 + 200); cubuk(a)
        for k in range(2): y = r.uniform(0, 1.); g = r.uniform(0, 6.28); simsek(a, (math.cos(g) * .04, y, math.sin(g) * .04), (math.cos(g) * .25, y - r.uniform(.2, .5), math.sin(g) * .25), .018, r, 3, .25, .2, 1)
        simsek(a, (0, 0, 0), (r.normal(0, .06), -r.uniform(.8, 1.3), r.normal(0, .06)), .025, r, 4, .2, .1, 1)
    T.parca('ucus', z, s, ucus, CELIK, dongu=True)
    T.parca('cubuk', [0], 1., lambda a, i, t: cubuk(a), CELIK, dongu=True)
    Z = [0, .033, .08, .14, .2, .28, .36, .44]
    def cakma(a, i, t):                                          # merkez çubuğun ucu (yer z -1.0): gökten çubuğa iner, çubuktan yere yayılır
        r = RS(i * 37 + 220)
        if i == 7: return soluk(a, r)
        if i == 0: simsek(a, (r.normal(0, .6), r.normal(0, .6), 12), (0, 0, 1.5), .02, r, 6, .2, .35, 2); return
        w = [0, .17, .13, .09, .06, .03, .015][i]
        govde(a, (r.normal(0, .5), r.normal(0, .5), 12), (0, 0, .05), w, RS(230), .12, .2)
        if i < 5:
            for k in range(6): g = k * 1.05 + r.uniform(-.4, .4); simsek(a, (0, 0, -.95), V3(math.cos(g), math.sin(g), 0) * r.uniform(.8, 1.9) - [0, 0, .98], w * .35, r, 4, .2, .3, 1, tb=-1.)
        for k in range(10 if i < 5 else 3): r2 = RS(k + 240); d = birim(r2.normal(0, 1, 3) + [0, 0, .7]); a.kivilcim(d * (.3 + 6 * t) - [0, 0, 5 * t * t], d, .17, .012)
    T.parca('cakma', Z, .48, cakma, MAVI)
    _isabet(T, 260)
    dl = lichtenberg(2.0, 6, RS(5), adim=.15, nokta=280, ic=.22, kill=.2, don=.42)
    T.iz('iz', dl, 2.0, ('8E6A44', '10181A'), 'B9DCFF', n=320, kalin=.09, kor_en=.34); T.bitir()


# ================================================================ Jinraisen: elden 26 m'ye fırlayan tek delici şimşek oku
def j_raiton_jinraisen():
    T = Teknik('raiton_jinraisen'); _yuk(T, 300); LL = 26.
    Z = [0, .033, .066, .11, .16, .22, .3]
    def ok(a, i, t):                                             # +Y 0..26; ilk karede yarı yolda uç, sonra bütün hat; ince kıl çatallar, en sonda yalnız iz
        r = RS(i * 17 + 320)
        if i == 6: return soluk(a, r)
        L = LL * [.45, 1, 1, 1, 1, 1][i]; w = [.07, .1, .08, .055, .03, .014][i]
        Y = np.linspace(0, L, 14); P = np.c_[r.normal(0, .06, 14), Y, r.normal(0, .06, 14)]; P[0] = 0; P[-1] = [0, L, 0]
        a.ark(P, np.maximum(w * np.interp(Y, [0, 2, L * .8, L], [.5, 1, .8, .3]) * r.uniform(.8, 1.2, 14), .004), kop=.95, kat=4, sivri=(0, 1), yan=4, nab=0, enaz=.01)
        for sx in (1, -1): simsek(a, (0, L, 0), (sx * .35, L - .6, r.normal(0, .1)), w * .8, r, 2, .1, 0, 0)       # uçta ok başı
        for k in range(5 if i < 4 else 2): y = r.uniform(1, L - 1); g = r.uniform(0, 6.28); simsek(a, (0, y, 0), (math.cos(g) * .7, y + r.uniform(.3, 1.4), math.sin(g) * .7), w * .4, r, 4, .22, .2, 1)
    T.parca('ok', Z, .32, ok, MAVI)
    _vurus(T, 'delik', 340, .09, 5, 1.6, .35)
    _isabet(T, 360); T.bitir()


# ================================================================ Raitoningu Sutorēto: şimşek hızında düz yumruk
def j_raitoningu_sutoreto():
    T = Teknik('raitoningu_sutoreto'); _yuk(T, 400)
    Z = [0, .033, .07, .12, .18, .25, .32]
    def yumruk(a, i, t):                                         # merkez yumruk, +Y: önde tek kalın delici gövde, yumruğun arkasında (-Y) kola sürünen geri akım
        r = RS(i * 19 + 420)
        if i == 6: return soluk(a, r)
        w = [.1, .14, .11, .08, .05, .025][i]; L = [1.2, 2.4, 2.6, 2.6, 2.3, 2.0][i]
        govde(a, (0, 0, 0), (r.normal(0, .1), L, r.normal(0, .1)), w, r, .1, .25)
        for k in range(3): g = r.uniform(0, 6.28); simsek(a, (math.cos(g) * .08, -.05, math.sin(g) * .08), (math.cos(g) * .3, -r.uniform(.6, 1.2), math.sin(g) * .3), w * .35, r, 4, .2, .2, 1)
        for k in range(8 if i < 4 else 3): r2 = RS(k + 440); d = birim(V3(r2.normal(0, .5), 1, r2.normal(0, .5))); a.kivilcim(d * (.3 + 8 * t), d, .17, .012)
    T.parca('yumruk', Z, .35, yumruk, MAVI)
    _isabet(T, 460)
    dl = [(np.array([[x, -1.], [x + .03, 0], [x - .02, 1.]]), np.array([1., .9, .3]), 0) for x in (-.18, .18)]
    T.iz('iz', dl, 1.0, ('8E6A44', '10181A'), 'B9DCFF', n=192, kalin=.07, kor_en=.34); T.bitir()


# ================================================================ Shichū Shibari: yerden dört sütun, aralarında şimşek perdesi
def sutun(a, r):
    """yontulmamış kaya sütun: 9 katlı, her kat 7 köşeli ve düzensiz (kırık yüzeyler ton bantlarını böler), tepe kırık sivri"""
    H = 5.0; n = 7; K = 9; V = []
    for k in range(K):
        z = H * k / (K - 1); s_ = (1 - .25 * k / (K - 1)) * r.uniform(.85, 1.12); bur = r.uniform(-.2, .2)
        for m in range(n): g = m * 2 * np.pi / n + bur; q = .36 * s_ * r.uniform(.78, 1.15); V.append(V3(math.cos(g) * q, math.sin(g) * q, z + r.normal(0, .06) * (0 < k < K - 1)))
    V.append(V3(r.normal(0, .06), r.normal(0, .06), H + .45))
    F = [(k * n + m, k * n + (m + 1) % n, (k + 1) * n + (m + 1) % n, (k + 1) * n + m) for k in range(K - 1) for m in range(n)] + [((K - 1) * n + m, (K - 1) * n + (m + 1) % n, K * n) for m in range(n)] + [tuple(range(n))[::-1]]
    F = [f[:3] for f in F if len(f) == 3] + [g for f in F if len(f) == 4 for g in ((f[0], f[1], f[2]), (f[0], f[2], f[3]))] + [tuple(range(n))[::-1]]
    a.kati(np.array(V), F, kon=.02, tonlar=(0, 1, 2), kop=.98)


def j_four_pillar_bind():
    T = Teknik('four_pillar_bind')
    T.parca('sutun', [0], 1., lambda a, i, t: sutun(a, RS(500)), TOPRAK, dongu=True)
    z, s = kare15(8)
    def perde(a, i, t):                                          # iki sütun arası (+Y 0..1, oyunda boy L): üç yükseklikte iki ucu tutunmuş ark + ara dikey kıl
        r = RS(i * 23 + 520)
        for h in (.9, 2.2, 3.5): simsek(a, (0, 0, h + r.normal(0, .1)), (0, 1, h + r.normal(0, .1)), .03, r, 4, .1, .15, 1, bagli=True)
        for k in range(2): y = r.uniform(.2, .8); simsek(a, (0, y, .9), (r.normal(0, .05), y + r.normal(0, .05), 3.5), .015, r, 4, .15, .2, 1, bagli=True)
    T.parca('perde', z, s, perde, MAVI, dongu=True)
    z, s = kare15(8)
    def tepe(a, i, t):                                           # sütun tepesinde çatırtı (merkez tepe)
        r = RS(i * 7 + 540)
        for k in range(3): d = birim(r.normal(0, 1, 3) + [0, 0, .5]); simsek(a, (0, 0, 0), d * r.uniform(.3, .7), .03, r, 3, .25, .3, 1)
    T.parca('tepe', z, s, tepe, MAVI, dongu=True)
    T.parca('kalk', ZP, .533, lambda a, i, t: moloz(a, t, [(np.array([[.4, 0], [0, .4], [-.4, 0], [0, -.4]]), np.ones(4), 0)], 12, 560, .8), TOPRAK)   # sütun çıkarken fışkıran kesek
    _isabet(T, 580); T.bitir()


if __name__ == '__main__': calistir(globals())
