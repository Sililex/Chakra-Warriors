"""Raiton, 2. tur dili: Raiton no Yoroi (zırh, Raiton modu teknikleri de bunu giyer), Erubō, Jigokuzuki, Chidorigatana, Raigā Bomu.
bash bl.sh grup_g.py -- id. Oyun kodu raiton_g6.gd (mekanik eski kayıtla aynı)."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from canli import *
from grup_b import _isabet, MAVI, TOPRAK, kare15, ZP
from grup_d import CELIK
RS = lambda k: np.random.default_rng(int(k) + 24001)


# ================================================================ Raiton no Yoroi: bedenden yukarı alev gibi tırmanan kalın akım (kabuk değil), omuz ve saçtan dikilen kıllar
def j_raiton_armor():
    T = Teknik('raiton_armor')
    z, s = kare15(15)
    def yoroi(a, i, t):                                          # merkez ayak; beden z 0..1.8
        r = RS(i * 13 + 100)
        for k in range(4): surun(a, r, .026, 10)
        for k in range(5):                                       # yukarı tırmanan diller: bedenden çıkar, başın üstüne dek
            g = r.uniform(0, 6.28); z0 = r.uniform(.3, 1.3); A = V3(math.cos(g) * beden_r(z0), math.sin(g) * beden_r(z0), z0)
            simsek(a, A, A + V3(math.cos(g) * r.uniform(.1, .3), math.sin(g) * r.uniform(.1, .3), r.uniform(.5, 1.1)), .04, r, 4, .2, .2, 1)
        for x in (-.2, .2): simsek(a, (x, 0, 1.45), (x * 2.4 + r.normal(0, .05), r.normal(0, .08), 1.45 + r.uniform(.3, .6)), .035, r, 3, .2, .2, 1)   # omuz
        simsek(a, (0, 0, 1.7), (r.normal(0, .08), r.normal(0, .08), 2.3), .03, r, 3, .25, .3, 1)                          # saç dikilir
        if i % 4 == 0: g = r.uniform(0, 6.28); simsek(a, (0, 0, .03), V3(math.cos(g), math.sin(g), 0) * 1.2, .025, r, 3, .2, .2, 1, tb=0.)
    T.parca('yoroi', z, s, yoroi, MAVI, dongu=True)
    Z = [0, .033, .08, .14, .2, .28]
    def ates(a, i, t):                                           # giyiliş: ayaktan dışa yere çarpan kollar
        r = RS(i * 29 + 120)
        if i == 5: return soluk(a, r)
        w = [.08, .11, .08, .05, .025][i]
        for k in range(7): g = k * .9 + r.uniform(-.3, .3); simsek(a, (0, 0, 1.), V3(math.cos(g) * r.uniform(1.4, 2.6), math.sin(g) * r.uniform(1.4, 2.6), 0), w, r, 5, .18, .25, 1, tb=0.)
    T.parca('ates', Z, .32, ates, MAVI)
    dl = lichtenberg(2.2, 6, RS(4), adim=.16, nokta=280, ic=.25, kill=.22, don=.42)
    T.iz('iz', dl, 2.2, ('8E6A44', '10181A'), 'B9DCFF', n=320, kalin=.09, kor_en=.34); T.bitir()


# ================================================================ Erubō: koşudan yukarı savuran şimşekli dirsek
def j_erubo():
    T = Teknik('erubo')
    Z = [0, .033, .08, .14, .2, .28, .36]
    def dirsek(a, i, t):                                         # merkez darbe noktası, +Y ileri: yukarı-ileri savrulan kalın yelpaze + arkaya kopan kıllar
        r = RS(i * 23 + 200)
        if i == 6: return soluk(a, r)
        w = [.09, .14, .11, .08, .05, .02][i]
        for k in range(6): el = .4 + k * .16 + r.uniform(-.1, .1); yan = r.normal(0, .3); simsek(a, (0, 0, 0), V3(yan, math.cos(el), math.sin(el)) * r.uniform(1.6, 2.8), w * (1.3 if k == 2 else r.uniform(.5, .85)), r, 5, .18, .25, 1)
        for k in range(8 if i < 4 else 3): r2 = RS(k + 220); d = birim(V3(r2.normal(0, .5), .6, 1)); a.kivilcim(d * (.3 + 7 * t) - [0, 0, 4 * t * t], d, .17, .012)
    T.parca('dirsek', Z, .4, dirsek, MAVI)
    _isabet(T, 240); T.bitir()


# ================================================================ Jigokuzuki: parmak uçlarından öne uzayan delici mızrak (4 / 3 / 1 parmak)
def j_jigokuzuki():
    T = Teknik('jigokuzuki')
    Z = [0, .033, .07, .12, .18, .25, .32]
    for ad, n, L in (('yonhon', 4, 4.0), ('sanbon', 3, 5.5), ('ippon', 1, 11.0)):
        def mizrak(a, i, t, n=n, L=L):                           # merkez parmak ucu, +Y: n paralel düz kol (aralık 5 cm) ileride tek uca birleşir
            r = RS(i * 31 + n * 7)
            if i == 6: return soluk(a, r)
            u = min(1, (i + 1) / 2.); w = [.05, .08, .065, .045, .025, .012][i] * (1.6 if n == 1 else 1)
            for k in range(n):
                x = (k - (n - 1) / 2) * .05; Y = np.linspace(0, L * u, 10); P = np.c_[x * (1 - Y / L) + r.normal(0, .012, 10), Y, r.normal(0, .012, 10)]; P[0] = [x, 0, 0]
                a.ark(P, np.maximum(w * np.interp(Y, [0, L * .2, L], [.6, 1, .2]) * r.uniform(.8, 1.2, 10), .004), kop=.95, kat=4, sivri=(0, 1), yan=4, nab=0, enaz=.01)
            for k in range(3 if i < 4 else 1): y = r.uniform(.3, L * u); g = r.uniform(0, 6.28); simsek(a, (0, y, 0), (math.cos(g) * .4, y + r.uniform(.2, .8), math.sin(g) * .4), w * .4, r, 3, .22, .2, 1)
        T.parca(ad, Z, .35, mizrak, MAVI)
    Z = [0, .033, .08, .14, .2, .28, .36]
    def supurme(a, i, t):                                        # Sanbon: kol savruluşuyla yerde dışa koşan kollar (merkez yer)
        r = RS(i * 17 + 300)
        if i == 6: return soluk(a, r)
        R = 1 + 3 * min(1, i / 3.); w = [.05, .07, .06, .045, .03, .015][i]
        for k in range(10): g = k * .628 + r.uniform(-.2, .2); simsek(a, V3(math.cos(g), math.sin(g), 0) * R * .3 + [0, 0, .03], V3(math.cos(g), math.sin(g), 0) * R, w, r, 4, .2, .25, 1, tb=0.)
    T.parca('supurme', Z, .4, supurme, MAVI)
    _isabet(T, 320); T.bitir()


# ================================================================ Kusanagi: Chidorigatana — kılıca akan akım, hamlede ucundan delip uzanan çakma
def katana(a, r):
    L = .95; V = [V3(0, 0, 0), V3(.012, .02, 0), V3(.012, L * .9, .006), V3(0, L, .02), V3(-.004, L * .9, -.012), V3(-.004, .02, -.016)]
    a.kati(np.array(V), [(0, 1, 2, 3, 4, 5)[::1], (5, 4, 3, 2, 1, 0)], kon=.006, tonlar=(1, 2, 3), kop=.98)
    a.kati(np.array([V3(.025, -.02, .02), V3(-.025, -.02, .02), V3(-.025, -.02, -.02), V3(.025, -.02, -.02), V3(0, -.24, 0)]), [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4), (3, 2, 1, 0)], kon=.008, tonlar=(3, 4, 4), kop=.98)


def j_kusanagi_no_tsurugi_chidorigatana():
    T = Teknik('kusanagi_no_tsurugi_chidorigatana')
    T.parca('kilic', [0], 1., lambda a, i, t: katana(a, RS(0)), CELIK, dongu=True)
    z, s = kare15(10)
    def akim(a, i, t):                                           # bıçak boyunca (+Y .0-.95) yapışık zikzak + uçtan kaçan kıllar
        r = RS(i * 11 + 400); Y = np.linspace(.02, .95, 9); P = np.c_[r.normal(0, .025, 9), Y, r.normal(0, .025, 9)]
        a.ark(P, .02 * r.uniform(.6, 1.3, 9), kop=.9, kat=3, sivri=(1, 1), yan=3, nab=0, enaz=.006)
        for k in range(3): d = birim(r.normal(0, 1, 3) + [0, .8, 0]); simsek(a, (0, .95, 0), V3(0, .95, 0) + d * r.uniform(.2, .45), .02, r, 3, .25, .2, 1)
    T.parca('akim', z, s, akim, MAVI, dongu=True)
    Z = [0, .033, .07, .12, .18, .25, .32]
    def delis(a, i, t):                                          # kılıç ucundan 6 m ileri tek gövde, ucunda çatallanma
        r = RS(i * 19 + 420)
        if i == 6: return soluk(a, r)
        w = [.06, .09, .075, .05, .03, .015][i]; L = 6 * min(1, (i + 1) / 2.)
        govde(a, (0, 0, 0), (r.normal(0, .1), L, r.normal(0, .1)), w, r, .08, .15)
        for k in range(5): d = birim(r.normal(0, 1, 3) + [0, 1.2, 0]); simsek(a, (0, L, 0), V3(0, L, 0) + d * r.uniform(.6, 1.4), w * .5, r, 4, .2, .25, 1)
    T.parca('delis', Z, .35, delis, MAVI)
    _isabet(T, 440); T.bitir()


# ================================================================ Raigā Bomu: havaya kaldırılıp yere çakılan; inişte krater
def j_raiga_bomu():
    T = Teknik('raiga_bomu')
    z, s = kare15(10)
    def sarma(a, i, t):                                          # kaldırılan hedefin bedeninde kalın sürünen akım (hedefe bağlı)
        r = RS(i * 13 + 500)
        for k in range(4): surun(a, r, .03, 10)
    T.parca('sarma', z, s, sarma, MAVI, dongu=True)
    dl = lichtenberg(3.4, 7, RS(8), adim=.2, nokta=420, ic=.35, kill=.28, don=.42)
    Z = [0, .033, .08, .14, .2, .28, .36, .45]
    def carp(a, i, t):                                           # merkez yer: yukarı taç + yere koşan kalın kollar
        r = RS(i * 31 + 520)
        if i == 7: return soluk(a, r)
        w = [.14, .2, .15, .11, .07, .04, .02][i]
        for k in range(6): g = k * 1.05 + r.uniform(-.3, .3); simsek(a, (0, 0, .1), V3(math.cos(g) * 1.5, math.sin(g) * 1.5, r.uniform(1.5, 3.5)), w * r.uniform(.5, .9), r, 5, .2, .25, 1)
        for k in range(8): g = r.uniform(0, 6.28); simsek(a, (0, 0, .03), V3(math.cos(g), math.sin(g), 0) * r.uniform(2, 3.4), w * .4, r, 4, .2, .3, 1, tb=0.)
        for k in range(14 if i < 5 else 4): r2 = RS(k + 540); d = birim(r2.normal(0, 1, 3) + [0, 0, 1.]); a.kivilcim(V3(0, 0, .3) + d * (.5 + 9 * t) - [0, 0, 6 * t * t], d, .22, .016)
    T.parca('carp', Z, .5, carp, MAVI)
    def kaya(a, i, t): parcala(a, None, dl, min(i, 4), guc=1.5); moloz(a, t, dl, 28, 560, 1.5)
    T.parca('kaya', ZP, .533, kaya, TOPRAK)
    T.parca('yarik', [0], 1., lambda a, i, t: (parcala(a, None, dl, 4, guc=1.5), moloz(a, .533, dl, 28, 560, 1.5)), TOPRAK, dongu=True)
    T.iz('iz', dl, 3.4, ('8E6A44', '10181A'), 'B9DCFF', n=512, kalin=.1, lekeler=[(0, 0, .4, 9)], kor_en=.34)
    _isabet(T, 580); T.bitir()


if __name__ == '__main__': calistir(globals())
