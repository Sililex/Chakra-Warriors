"""Raiton, 2. tur dili: Raigyaku Suihei, Raijū Hashiri: Sō, Raikiri Issen, Raikiri: Sōsenkō, Daburu Rariatto.  bash bl.sh grup_o.py -- id
Oyun kodu raiton_g14.gd (mekanik eski RaitonFXE/F ile aynı)."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from canli import *
from grup_b import _isabet, MAVI, TOPRAK, kare15, ZP
RS = lambda k: np.random.default_rng(int(k) + 55001)
RAIKIRI = ('FFFFFF', 'DDF0FF', '88C4FF', '3070C8', '08204A')
RAIKAGE = ('FFFFF4', 'FFF2B0', 'E0C060', '806020', '201404')


def _raikiri(T, ad, tohum, s=1.0):
    z, s_ = kare15(12)
    def f(a, i, t):                                              # avuçta beyaz öz düğüm + sık dışa kollar + aşağı yere kaçan kol
        r = RS(i * 11 + tohum)
        for k in range(6): d = birim(r.normal(0, 1, 3)); e = birim(r.normal(0, 1, 3)); simsek(a, d * .05 * s, e * .17 * s, .04, r, 2, .3, 0, 0)
        for k in range(9): d = birim(r.normal(0, 1, 3)); simsek(a, d * .13 * s, d * r.uniform(.32, .6) * s, .02, r, 3, .3, .25, 1)
        simsek(a, (0, 0, 0), (r.normal(0, .3), r.normal(0, .3), -1.0), .02, r, 5, .25, .3, 1)
    T.parca(ad, z, s_, f, RAIKIRI, dongu=True)


# ================================================================ Raigyaku Suihei: şimşekle kaplı kolun 160 derecelik yatay biçişi
def j_raigyaku_suihei():
    T = Teknik('raigyaku_suihei')
    z, s = kare15(10)
    def kol(a, i, t):                                            # ön kola bağlı (+Y kol boyu .35): kola sarılan kalın akım + dışa kıl
        r = RS(i * 11 + 100)
        for j in range(5): simsek(a, (r.normal(0, .05), j * .07, r.normal(0, .05)), (r.normal(0, .05), (j + 1) * .07, r.normal(0, .05)), .03, r, 2, .2, 0, 0, bagli=True)
        for k in range(3): y = r.uniform(0, .35); d = birim(V3(r.normal(0, 1), 0, r.normal(0, 1))); simsek(a, (0, y, 0), V3(0, y, 0) + d * r.uniform(.15, .35), .02, r, 3, .3, .2, 1)
    T.parca('kol', z, s, kol, RAIKAGE, dongu=True)
    Z = [0, .033, .07, .12, .18, .26, .35]
    def bic(a, i, t):                                            # merkez omuz, +Y ileri: -80..+80 derece, 1.2-4.8 m geniş yay bant (iki kenar çizgisi + beş radyal kol)
        r = RS(i * 17 + 120)
        if i == 6: return soluk(a, r)
        w = [.06, .09, .08, .06, .035, .015][i]; u = min(1, (i + 1) / 2.)
        G = np.radians(np.linspace(-80, -80 + 160 * u, 10))
        for R in (4.6, 3.6):
            P = [V3(math.sin(g) * R, math.cos(g) * R, 0) for g in G]
            for j in range(9): simsek(a, P[j], P[j + 1], w * (1 if R > 4 else .6), r, 2, .08, .1, 1, bagli=True)
        for k in range(5):
            g = np.radians(-70 + 35 * k)
            if g <= G[-1]: simsek(a, V3(math.sin(g), math.cos(g), 0) * 1.0, V3(math.sin(g), math.cos(g), 0) * 4.5, w * .6, r, 5, .2, .2, 1)
        for k in range(8 if i < 4 else 2): r2 = RS(k + 140); g = r2.uniform(-1.3, 1.3); d = V3(math.sin(g), math.cos(g), r2.normal(0, .2)); a.kivilcim(d * (4.5 + 4 * t), d, .2, .012)
    T.parca('bic', Z, .38, bic, RAIKAGE)
    dl = [(np.array([[math.sin(g) * q, math.cos(g) * q] for g in np.radians(np.linspace(-75, 75, 12))]), np.full(12, .7), 0) for q in (.75, .95)]
    T.iz('iz', dl, 4.8, ('8E6A44', '10181A'), 'FFE89A', n=384, kalin=.04, kor_en=.3)
    _isabet(T, 160); T.bitir()


# ================================================================ Raijū Hashiri: Sō: iki Raikiri tazısı yanlara açılıp yanlardan saldırır
def kopek(a, f, r):
    """f koşu evresi; burun +Y, yer z=0. İnce uzun bacaklı, sivri burunlu, sırtında uzun geri akan kıllar olan av köpeği (Raijū Tsuiga'nın tıknaz tazısından farklı)"""
    sp = lambda u: V3(0, 1.0 - 1.6 * u, .75 + .08 * math.sin(2 * np.pi * (f + u)) - .1 * u)
    S = [sp(u) for u in np.linspace(0, 1, 6)]
    for j in range(5): simsek(a, S[j], S[j + 1], .08 * (1 - .3 * j / 5), r, 3, .1, .1, 1, bagli=True)
    for x, u, e in ((1, .1, 0.), (-1, .1, .5), (1, .9, .3), (-1, .9, .8)):
        g = 2 * np.pi * (f + e); p = sp(u) + [x * .1, 0, -.04]; ay = V3(x * .12, p[1] + .6 * math.sin(g), max(0., .02 + .3 * math.cos(g)))
        k = (p + ay) / 2 + [0, -.12 * x * 0, .12]; simsek(a, p, k, .045, r, 2, .15, 0, 0); simsek(a, k, ay, .035, r, 2, .15, .2, 1, tb=0.)
    h = S[0] + [0, .1, .12]
    simsek(a, h, h + [0, .65, -.05], .05, r, 3, .12, .15, 1); simsek(a, h + [0, 0, -.06], h + [0, .5, -.25], .04, r, 3, .15, .15, 1)
    for x in (1, -1): simsek(a, h + [x * .06, 0, .08], h + [x * .1, -.1, .4], .03, r, 2, .2, 0, 0)          # dik sivri kulak
    for j in range(5): simsek(a, S[j] + [0, 0, .06], S[j] + [r.normal(0, .1), -.7, .25 + .15 * math.sin(j + f * 6)], .02, r, 3, .25, .2, 1)    # uzun yele
    simsek(a, S[-1], S[-1] + [.2 * math.sin(2 * np.pi * f), -1.4, .5], .04, r, 5, .2, .25, 1)


def j_raiju_hashiri_so():
    T = Teknik('raiju_hashiri_so')
    _raikiri(T, 'el', 200, .9)
    T.parca('kos', np.arange(10) / 26., 10 / 26., lambda a, i, t: kopek(a, i / 10., RS(i * 13 + 220)), RAIKIRI, dongu=True)
    Z = [0, .033, .08, .14, .2, .28, .36]
    def isir(a, i, t):                                           # merkez göğüs (yer z -.9): iki yandan kapanan çene kolları + yere kollar
        r = RS(i * 29 + 240)
        if i == 6: return soluk(a, r)
        w = [.1, .13, .1, .07, .04, .02][i]
        for s_ in (1, -1): simsek(a, (s_ * .7, -.4, .5), (s_ * .05, .3, 0), w, r, 4, .18, .2, 1); simsek(a, (s_ * .7, -.4, -.4), (s_ * .05, .3, 0), w * .8, r, 4, .18, .2, 1)
        for k in range(5): g = r.uniform(0, 6.28); simsek(a, (0, 0, -.88), V3(math.cos(g), math.sin(g), 0) * r.uniform(1, 1.8) - [0, 0, .9], w * .4, r, 4, .2, .3, 1, tb=-.9)
    T.parca('isir', Z, .4, isir, RAIKIRI)
    _isabet(T, 260); T.bitir()


# ================================================================ Raikiri Issen: Raikiri ile kavrayıp yerde sürükleme, sonunda fırlatma
def j_raikiri_issen():
    T = Teknik('raikiri_issen')
    _raikiri(T, 'el', 300, 1.2)
    Z = [0, .033, .07, .12, .18, .26]
    def kavra(a, i, t):                                          # merkez hedef göğsü: delip arkadan çıkan kollar (+Y ileri) + yanlara kıl
        r = RS(i * 17 + 320)
        if i == 5: return soluk(a, r)
        w = [.1, .14, .1, .06, .03][i]
        for k in range(5): d = birim(V3(r.normal(0, .5), 1.2, r.normal(0, .5))); simsek(a, (0, 0, 0), d * r.uniform(1.2, 2.6), w, r, 4, .2, .25, 1)
        for k in range(10 if i < 3 else 2): r2 = RS(k + 340); d = birim(r2.normal(0, 1, 3)); a.kivilcim(d * (.2 + 7 * t), d, .16, .012)
    T.parca('kavra', Z, .3, kavra, RAIKIRI)
    Z = [0, .04, .09, .15, .22, .3]
    T.parca('kesek', Z, .33, lambda a, i, t: moloz(a, t * 1.7, [(np.array([[.4, 0], [0, .4], [-.4, 0], [0, -.4]]), np.ones(4), 0)], 8, 360, .8), TOPRAK)
    Z = [0, .033, .07, .12, .18, .26, .35]
    def firlat(a, i, t):                                         # fırlatış: hedefin arkasına (+Y) uzun kalın kollar + taç
        r = RS(i * 23 + 380)
        if i == 6: return soluk(a, r)
        w = [.12, .16, .13, .09, .05, .02][i]
        for k in range(6): d = birim(V3(r.normal(0, .6), 1.3, r.uniform(-.1, .8))); simsek(a, (0, 0, 0), d * r.uniform(2, 4.5) * min(1, (i + 1) / 2.), w * r.uniform(.5, .9), r, 5, .2, .25, 1)
        for k in range(12 if i < 4 else 3): r2 = RS(k + 400); d = birim(V3(r2.normal(0, .7), 1, r2.normal(0, .7))); a.kivilcim(d * (.3 + 10 * t), d, .2, .013)
    T.parca('firlat', Z, .4, firlat, RAIKIRI)
    dl = [(np.c_[RS(k + 5).normal(0, .05, 16) + (k - .5) * .35, np.linspace(-1, 1, 16)], np.linspace(.9, .6, 16), 0) for k in range(2)]
    T.iz('oluk_iz', dl, 1.0, ('5A4A3E', '08080C'), 'B9DCFF', n=384, kalin=.07, kor_en=.3)
    dl2 = lichtenberg(1.8, 6, RS(6), adim=.14, nokta=200, ic=.2, kill=.2, don=.42)
    T.iz('iz', dl2, 1.8, ('8E6A44', '10181A'), 'B9DCFF', n=256, kalin=.09, kor_en=.3)
    _isabet(T, 420); T.bitir()


# ================================================================ Raikiri: Sōsenkō: iki Raikiri peş peşe saplanır
def j_raikiri_sosenko():
    T = Teknik('raikiri_sosenko')
    _raikiri(T, 'el', 500, 1.15)
    Z = [0, .033, .07, .12, .18, .26, .35]
    def sapla(a, i, t):                                          # merkez değme, +Y ileri: dar demet halinde arkaya fışkıran kollar (ikincide kalın)
        r = RS(i * 31 + 520)
        if i == 6: return soluk(a, r)
        w = [.1, .14, .12, .08, .05, .02][i]
        for k in range(5): d = birim(V3(r.normal(0, .35), 1.5, r.normal(0, .35))); simsek(a, (0, 0, 0), d * r.uniform(1.5, 3.5), w * r.uniform(.5, .9), r, 4, .15, .2, 1)
        for k in range(10 if i < 4 else 2): r2 = RS(k + 540); d = birim(V3(r2.normal(0, .5), 1, r2.normal(0, .5))); a.kivilcim(d * (.3 + 10 * t), d, .2, .013)
    T.parca('sapla', Z, .4, sapla, RAIKIRI)
    dl = [(np.c_[RS(k + 7).normal(0, .04, 16) + (k - .5) * .3, np.linspace(-1, 1, 16)], np.linspace(.6, .9, 16), 0) for k in range(2)]
    T.iz('oluk_iz', dl, 1.0, ('5A4A3E', '08080C'), 'B9DCFF', n=384, kalin=.06, kor_en=.3)
    dl2 = lichtenberg(3.0, 8, RS(8), adim=.17, nokta=280, ic=.28, kill=.22, don=.42)
    T.iz('iz', dl2, 3.0, ('8E6A44', '10181A'), 'B9DCFF', n=320, kalin=.09, kor_en=.32)
    _isabet(T, 560); T.bitir()


# ================================================================ Daburu Rariatto: iki kişi boyun hizasında makasa alır
def j_raiton_daburu_rariatto():
    T = Teknik('raiton_daburu_rariatto')
    Z = [0, .033, .07, .12, .18, .26, .35]
    def makas(a, i, t):                                          # merkez hedefin boynu, +Y koşu ekseni: önden (-1.8) ve arkadan (+1.8) gelen iki kalın kol yayı boyunda kesişir + arada düz kalın çakma + darbe çizgileri
        r = RS(i * 29 + 600)
        if i == 6: return soluk(a, r)
        w = [.1, .14, .12, .09, .05, .02][i]
        for s_ in (1, -1):
            P = [V3(.9 * math.sin(g) * s_, -s_ * 1.8 * math.cos(g), 0) for g in np.linspace(0, np.pi / 2, 5)]
            for j in range(4): simsek(a, P[j], P[j + 1], w, r, 2, .08, .1, 1, bagli=True)
        simsek(a, (0, -2.0, 0), (0, 2.0, 0), w * .8, r, 6, .12, .15, 1, bagli=True)
        for k in range(12 if i < 3 else 4):                      # darbe çizgileri: koşuya dik düzlemde dışa
            g = k * .52 + r.uniform(-.1, .1); d = V3(math.cos(g), 0, math.sin(g)); simsek(a, d * .35, d * r.uniform(1.2, 2.2), .02, r, 1, 0, 0, 0)
    T.parca('makas', Z, .38, makas, RAIKAGE)
    Z = [0, .04, .09, .15, .22, .3]
    T.parca('kesek', Z, .33, lambda a, i, t: moloz(a, t * 1.7, [(np.array([[.8, 0], [0, .8], [-.8, 0], [0, -.8]]), np.ones(4), 0)], 14, 620, 1.0), TOPRAK)
    _isabet(T, 640); T.bitir()


if __name__ == '__main__': calistir(globals())
