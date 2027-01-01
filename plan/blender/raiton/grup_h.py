"""Raiton, 2. tur dili: Raijin Kenbu, Raisō Tomurai, Kuropansā (kara şimşek), Raiga, Raitoningu Sutorēto (Raikage).  bash bl.sh grup_h.py -- id
Oyun kodu raiton_g7.gd (mekanik eski RaitonFXD ile aynı)."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from canli import *
from grup_b import _isabet, MAVI, TOPRAK, kare15, ZP
from grup_e import _kopru
from grup_f import _gok
RS = lambda k: np.random.default_rng(int(k) + 27001)
KARA = ('F4F4FF', '8C8CA8', '30303E', '16161E', '000000')     # kara şimşek: beyaz kıl öz, koyu gövde


# ================================================================ Raijin Kenbu: avuçlardan uzayan şimşek kılıçlarıyla üç çapraz kesik
def j_raijin_kenbu():
    T = Teknik('raijin_kenbu')
    z, s = kare15(8)
    def kilic(a, i, t):                                          # avuçtan +Y 1.15 m: düz, kalın, kenarı dişli bıçak (ucunda kıl)
        r = RS(i * 11 + 100); Y = np.linspace(0, 1.15, 10); P = np.c_[r.normal(0, .015, 10), Y, r.normal(0, .015, 10)]; P[0] = 0
        a.ark(P, np.maximum(.05 * np.interp(Y, [0, .2, .9, 1.15], [.6, 1, .8, .1]) * r.uniform(.85, 1.15, 10), .004), kop=.95, kat=4, sivri=(0, 1), yan=4, nab=0, enaz=.01)
        for k in range(3): y = r.uniform(.2, 1.1); g = r.uniform(0, 6.28); simsek(a, (0, y, 0), (math.cos(g) * .18, y + .1, math.sin(g) * .18), .015, r, 2, .3, 0, 0)
    T.parca('kilic', z, s, kilic, MAVI, dongu=True)
    Z = [0, .033, .07, .12, .18, .25]
    def kesik(a, i, t):                                          # merkez göğüs önü, +Y ileri: sol-üstten sağ-alta çapraz yay (ayna için oyunda x ters)
        r = RS(i * 17 + 120)
        if i == 5: return soluk(a, r)
        w = [.06, .09, .07, .04, .018][i]; n = 6; u = min(1, (i + 1) / 2.)
        P = [V3(-1.1 + 2.2 * j / (n - 1) * u, .35 * math.sin(np.pi * j / (n - 1)), .7 - 1.3 * j / (n - 1) * u) for j in range(n)]
        for j in range(n - 1): simsek(a, P[j], P[j + 1], w, r, 3, .12, .2, 1, bagli=True)
        for k in range(3): j = int(r.integers(1, n)); d = birim(V3(r.normal(0, .5), 1, r.normal(0, .5))); simsek(a, P[j], P[j] + d * r.uniform(.3, .7), w * .4, r, 3, .22, .2, 1)
    T.parca('kesik', Z, .28, kesik, MAVI)
    Z = [0, .033, .08, .14, .2, .28, .36]
    def carpi(a, i, t):                                          # son kesik: çarpıdan öne patlama
        r = RS(i * 23 + 140)
        if i == 6: return soluk(a, r)
        w = [.08, .12, .09, .06, .035, .015][i]
        for k in range(7): d = birim(V3(r.normal(0, .6), 1, r.normal(0, .6))); simsek(a, (0, 0, 0), d * r.uniform(1.2, 2.4), w * r.uniform(.5, .9), r, 5, .2, .25, 1)
        for k in range(10 if i < 4 else 3): r2 = RS(k + 160); d = birim(V3(r2.normal(0, .6), 1, r2.normal(0, .6))); a.kivilcim(d * (.3 + 8 * t), d, .17, .012)
    T.parca('carpi', Z, .4, carpi, MAVI)
    _isabet(T, 180); T.bitir()


# ================================================================ Raisō Tomurai: rakipten rakibe kemerle sıçrayan şimşek, vurulanın üstüne yağan "yas" kılları
def j_raiso_tomurai():
    T = Teknik('raiso_tomurai')
    Z = [0, .033, .07, .12, .18, .26, .34]
    def kemer(a, i, t):                                          # 0..1 +Y, ortada yukarı kemer (yükseklik .25 boy)
        r = RS(i * 13 + 200)
        if i == 6: return soluk(a, r)
        w = [.04, .055, .045, .03, .018, .008][i]; P = [V3(0, u, .25 * math.sin(np.pi * u)) for u in np.linspace(0, 1, 6)]
        for j in range(5): simsek(a, P[j], P[j + 1], w, r, 3, .1, .15, 1, bagli=True)
    T.parca('kemer', Z, .36, kemer, MAVI)
    z, s = kare15(12)
    def yas(a, i, t):                                            # hedefin başının üstünden (z 2.6) çevresine dikey yağan ince kıllar: cenaze yağmuru
        r = RS(i * 7 + 220)
        for k in range(5): g = r.uniform(0, 6.28); q = r.uniform(.3, .7); z0 = 2.6 - ((i / 12. + k * .2) % 1) * 2.4; simsek(a, V3(math.cos(g) * q, math.sin(g) * q, z0 + .5), V3(math.cos(g) * q, math.sin(g) * q, z0), .015, r, 3, .2, 0, 0)
        surun(a, r, .018)
    T.parca('yas', z, s, yas, MAVI, dongu=True)
    T.bitir()


# ================================================================ Kuropansā: kara şimşekten panter, yerde süzülerek atılır
def pars(a, f, r):
    """f koşu evresi; burun +Y, yer z=0. Alçak uzun gövde, kalın omuz, yuvarlak baş, uzun kıvrık kuyruk; çizgiler her karede yeni"""
    sp = lambda u: V3(0, 1.0 - 2.0 * u, .62 + .1 * math.sin(2 * np.pi * (f + u * .7)) - .12 * u)
    S = [sp(u) for u in np.linspace(0, 1, 7)]
    for j in range(6): simsek(a, S[j], S[j + 1], .15 * (1 - .35 * j / 6), r, 3, .12, .1, 1, bagli=True)
    for x, u, e in ((1, .1, 0.), (-1, .1, .5), (1, .85, .3), (-1, .85, .8)):
        g = 2 * np.pi * (f + e); p = sp(u) + [x * .16, 0, -.08]; ay = V3(x * .2, p[1] + .55 * math.sin(g), max(0., .03 + .25 * math.cos(g)))
        simsek(a, p, (p + ay) / 2 + [x * .04, -.1, .05], .08, r, 2, .15, 0, 0); simsek(a, (p + ay) / 2 + [x * .04, -.1, .05], ay, .06, r, 2, .15, .2, 1, tb=0.)
    h = S[0] + [0, .15, .1]
    for k in range(5): g = k * 1.26; simsek(a, h + [math.cos(g) * .14, 0, math.sin(g) * .12], h + [math.cos(g + .7) * .14, .25, math.sin(g + .7) * .12], .05, r, 2, .2, 0, 0)     # yuvarlak baş
    simsek(a, h + [0, .2, -.06], h + [0, .45, -.18], .05, r, 2, .15, .1, 1); simsek(a, h + [0, .2, .02], h + [0, .5, .0], .05, r, 2, .15, .1, 1)       # açık ağız
    for x in (1, -1): simsek(a, h + [x * .12, 0, .12], h + [x * .16, -.05, .3], .04, r, 2, .2, 0, 0)       # kısa kulak
    T_ = S[-1]; P = [T_ + V3(.25 * math.sin(2 * np.pi * f + u * 3), -1.3 * u, .35 * u * u + .1 * math.sin(u * 5)) for u in np.linspace(0, 1, 5)]
    for j in range(4): simsek(a, P[j], P[j + 1], .06 * (1 - j / 5), r, 3, .15, .1, 1, bagli=True)


def j_raiton_kuropansa():
    T = Teknik('raiton_kuropansa')
    T.parca('pars', np.arange(10) / 22., 10 / 22., lambda a, i, t: pars(a, i / 10., RS(i * 11 + 300)), KARA, dongu=True)
    Z = [0, .04, .11, .18]
    def dogus(a, i, t):                                          # yerden fışkıran kara kollar
        r = RS(i * 7 + 320)
        if i == 3: return soluk(a, r)
        for k in range(3): simsek(a, (r.normal(0, .4), r.normal(0, .4), 0), (r.normal(0, .5), r.normal(0, .5), [1.2, 2.4, 2.0][i]), [.06, .1, .06][i], r, 4, .2, .3, 1, tb=0.)
    T.parca('dogus', Z, .25, dogus, KARA)
    Z = [0, .033, .09, .16, .24, .33, .42]
    def isir(a, i, t):                                           # merkez hedef (yer z -.9): çene kapanır, kara gövde içinden geçer, yere kollar
        r = RS(i * 29 + 340)
        if i == 6: return soluk(a, r)
        w = [.16, .14, .1, .07, .04, .02][i]
        for sx in (1, -1): simsek(a, (sx * .6, -.8, .4), (sx * .05, .4, .1), w, r, 4, .18, .2, 1)
        govde(a, (0, -.6, .2), (r.normal(0, .2), 1.6, r.normal(0, .2)), w, r, .14, .25)
        for k in range(5): g = r.uniform(0, 6.28); simsek(a, (0, 0, -.88), V3(math.cos(g), math.sin(g), 0) * r.uniform(1, 2) - [0, 0, .9], w * .4, r, 4, .2, .3, 1, tb=-.9)
    T.parca('isir', Z, .45, isir, KARA)
    _isabet(T, 360)
    dl = lichtenberg(2.0, 6, RS(5), adim=.15, nokta=260, ic=.22, kill=.2, don=.42)
    T.iz('iz', dl, 2.0, ('5A4A3E', '08080C'), '8C8CB0', n=320, kalin=.1, kor_en=.3); T.bitir()


# ================================================================ Raiga: iki Kiba arasında akım, gökten ikiz diş çakma
def j_raiton_raiga():
    T = Teknik('raiton_raiga')
    z, s = kare15(8)
    def kiba(a, i, t):                                           # iki kılıç ucu arasında (x -.5..+.5, z 1) çatırtı + yukarı kaçan kıl
        r = RS(i * 9 + 400)
        simsek(a, (-.5, .3, 1.), (.5, .3, 1.), .04, r, 4, .2, .2, 1, bagli=True)
        simsek(a, (0, .3, 1.), (r.normal(0, .3), .3, r.uniform(2.5, 4)), .03, r, 4, .2, .25, 1)
    T.parca('kiba', z, s, kiba, MAVI, dongu=True)
    _gok(T, 'cakma', 420, 14., .2, 2, 1.1)
    dl = lichtenberg(3.0, 7, RS(6), adim=.18, nokta=380, ic=.3, kill=.25, don=.42)
    def kaya(a, i, t): parcala(a, None, dl, min(i, 4)); moloz(a, t, dl, 20, 440, 1.1)
    T.parca('kaya', ZP, .533, kaya, TOPRAK)
    T.parca('yarik', [0], 1., lambda a, i, t: (parcala(a, None, dl, 4), moloz(a, .533, dl, 20, 440, 1.1)), TOPRAK, dongu=True)
    T.iz('iz', dl, 3.0, ('8E6A44', '10181A'), 'B9DCFF', n=384, kalin=.1, lekeler=[(0, 0, .3, 9)], kor_en=.34)
    _isabet(T, 460); T.bitir()


# ================================================================ Raitoningu Sutorēto (Raikage): yumruktan 8 m'lik dar koni boşalma
def j_raiton_sutoreeto():
    T = Teknik('raiton_sutoreeto')
    Z = [0, .033, .07, .12, .18, .25, .33, .42]
    def patla(a, i, t):                                          # merkez yumruk +Y: kalın ana gövde 8 m + dar koni kollar + yere inen dallar
        r = RS(i * 31 + 500)
        if i == 7: return soluk(a, r)
        w = [.14, .22, .18, .13, .09, .05, .02][i]; L = 8 * min(1, (i + 1) / 2.)
        govde(a, (0, 0, 0), (r.normal(0, .2), L, r.normal(0, .2)), w, r, .1, .25)
        for k in range(6): g = r.uniform(0, 6.28); s_ = r.uniform(.1, .35); simsek(a, (0, .2, 0), V3(math.cos(g) * s_ * L * .5, L * r.uniform(.6, 1.), math.sin(g) * s_ * L * .3), w * r.uniform(.3, .6), r, 5, .18, .25, 1)
        for k in range(4 if i < 5 else 1): y = r.uniform(1, L); simsek(a, (0, y, 0), (r.normal(0, .4), y + r.uniform(0, .5), -1.15), w * .35, r, 4, .2, .2, 1, tb=-1.2)
        for k in range(10 if i < 5 else 3): r2 = RS(k + 520); d = birim(V3(r2.normal(0, .4), 1, r2.normal(0, .4))); a.kivilcim(d * (.3 + 10 * t), d, .2, .014)
    T.parca('patla', Z, .45, patla, MAVI)
    dl = [(np.c_[RS(k).normal(0, .05, 16) + (k - 1) * .2, np.linspace(-1, 1, 16)], np.linspace(1, .4, 16), 0) for k in range(3)]
    T.iz('iz', dl, 1.0, ('8E6A44', '10181A'), 'B9DCFF', n=384, kalin=.05, kor_en=.34)
    _isabet(T, 540); T.bitir()


if __name__ == '__main__': calistir(globals())
