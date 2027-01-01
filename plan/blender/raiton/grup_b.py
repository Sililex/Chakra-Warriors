"""Raiton, 2. tur dili (canli.py): Hōden, Ikazuchi Unagi, Raijū Tsuiga, Raisen, Sandāboruto baştan (1. tur reddedildi: kapalı halka / ok /
altıgen gövde / renk renk aileler). Parça adları oyun kodu raiton_g1.gd ile aynı.  bash bl.sh grup_b.py -- raiton_nagashi,...
Ortak dil: her karede yeni kırık yol, dipte kalın uçta kıl, iç içe çatal; renk ailesi tek (beyaz öz, elektrik mavisi, mor-mavi gölge, kontur)."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from canli import *
RS = lambda k: np.random.default_rng(int(k) + 9001)
MAVI = ('FFFFFF', 'A6E2FF', '2F8CFF', '2B2A9E', '070A22')
TOPRAK = ('C79A62', '94683E', '5C3D26', '3A2619', '140D12')
ZP = [0, .033, .066, .10, .133, .20, .266, .333, .40, .466]
kare15 = lambda n: (np.arange(n) / 15., n / 15.)


def _isabet(T, tohum):
    z, s = kare15(15)
    def isabet(a, i, t):                                         # çarpılanın gövdesinde sürünen akım, arada yere kaçan kıl
        r = RS(i * 7 + tohum)
        if i in (3, 7, 8, 12): return soluk(a, r, (0, 0, 1))
        for k in range([3, 2, 1, 2][i % 4]): surun(a, r, .020)
        if i in (1, 10): simsek(a, (.1, .1, .5), (r.normal(0, .4), r.normal(0, .4), .02), .018, r, 4, .22, .3, 1)
    T.parca('isabet', z, s, isabet, MAVI, dongu=True)


# ================================================================ Hōden (raiton_nagashi): beden topraklama direği olur
def j_raiton_nagashi():
    T = Teknik('raiton_nagashi')
    dl = lichtenberg(4.4, 8, RS(4), adim=.22, nokta=620, ic=.45, kill=.30, don=.42)
    Z = [0, .033, .066, .10, .166, .233, .30, .40]
    ayak = [(k * .785 + RS(k).uniform(-.25, .25), RS(k + 50).uniform(2.2, 3.4)) for k in range(8)]
    def bosal(a, i, t):                                          # merkez = yapanın ayağı; bedenden (z .5-1.4) dışa atlayıp toprağa saplanan kalın kollar
        r = RS(i * 23 + 10)
        if i == 7: return soluk(a, r)
        w = [.06, .13, .11, .085, .06, .035, .018][i]
        for k, (g, q) in enumerate(ayak):
            if i >= 5 and k % 2: continue
            A = V3(math.cos(g) * .2, math.sin(g) * .2, r.uniform(.6, 1.35)); B = V3(math.cos(g) * q, math.sin(g) * q, 0)
            if i == 0: B = A + (B - A) * .45
            govde(a, A, B, w, r, .17, .28, tb=0.)
            if 0 < i < 5:                                        # saplandığı yerden toprağa yayılan kısa kollar
                for m in range(3): h = g + r.uniform(-.9, .9); simsek(a, B + [0, 0, .02], B + V3(math.cos(h), math.sin(h), 0) * r.uniform(.4, 1.0) * q * .35, w * .3, r, 4, .2, .3, 1, tb=0.)
        if i < 4:
            for k in range(3): surun(a, r, .03)                  # bedenin kendisi çatırdar
        for k in range(10 if i < 5 else 3): r2 = RS(k + 70); d = birim(r2.normal(0, 1, 3) + [0, 0, .6]); a.kivilcim(V3(0, 0, .9) + d * (.3 + 6 * t) - [0, 0, 5 * t * t], d, .2, .014)
    T.parca('bosal', Z, .45, bosal, MAVI)
    _isabet(T, 20)
    z, s = kare15(20)
    def artik(a, i, t):
        r = RS(i * 5 + 30)
        if i % 5 == 4: return soluk(a, r)
        for k in range([5, 4, 3, 4][i % 4]): yerde(a, r, dl, .02)
    T.parca('artik', z, s, artik, MAVI, dongu=True)
    T.parca('cam', [0], 1., lambda a, i, t: (parcala(a, None, dl, 4), moloz(a, .533, dl, 26, 5000, 1.1)), TOPRAK, dongu=True)
    T.iz('iz', dl, 4.4, ('8E6A44', '10181A'), 'B9DCFF', n=512, kalin=.11, lekeler=[(0, 0, .42, 9)], kor_en=.34); T.bitir()


# ================================================================ Ikazuchi Unagi: elden uzanan şimşek yılanbalığı, hedefe dolanır
def j_raiton_ikazuchi_unagi():
    T = Teknik('raiton_ikazuchi_unagi'); LL = 8.0
    z, s = kare15(8)
    def kement(a, i, t):                                         # düz gövde +Y 0..8 (oyunda el -> hedef yoluna bükülür): tek kalın gövde, dolanan ince kol, kıl çatallar
        r = RS(i * 13 + 100)
        govde(a, (0, 0, 0), (0, LL, 0), .07, r, .08, .18)
        for k in range(3): y = r.uniform(.5, LL - .5); simsek(a, (0, y, 0), (r.normal(0, .5), y + r.uniform(.3, .9), r.normal(0, .5)), .02, r, 4, .25, .3, 1)
    T.parca('kement', z, s, kement, MAVI, dongu=True, yol_boy=LL)
    z, s = kare15(6)
    def uc(a, i, t):                                             # baş: açılıp kapanan iki çene (+Y), dişli kıl uçlar
        r = RS(i * 9 + 120); b = [.22, .34, .42, .30, .18, .26][i]
        for sx in (1, -1): simsek(a, (0, -.1, 0), (sx * b, .55, r.normal(0, .05)), .05, r, 4, .2, .25, 1)
        simsek(a, (0, -.2, 0), (0, .3, 0), .08, r, 3, .1, .2, 1)
    T.parca('uc', z, s, uc, MAVI, dongu=True)
    z, s = kare15(12)
    def sarma(a, i, t):                                          # hedefin bedenini saran: bacaktan omza tırmanan kalın kırık kol (kapalı halka değil), üstünde sürünen akım
        r = RS(i * 17 + 140)
        u0 = i / 12.; P = []
        for j in range(9):
            u = u0 + j * .11; g = u * 2 * np.pi * 1.6; P.append([math.cos(g) * (beden_r(.1 + 1.3 * (j / 8.)) + .1), math.sin(g) * (beden_r(.1 + 1.3 * (j / 8.)) + .1), .1 + 1.3 * (j / 8.)])
        for j in range(len(P) - 1): simsek(a, P[j], P[j + 1], .045 * (1 - .4 * j / 8), r, 3, .18, .15, 1, bagli=True)
        for k in range(2): surun(a, r, .022)
        if i % 4 == 1: d = birim(r.normal(0, 1, 3) * [1, 1, .3]); simsek(a, d * .3 + [0, 0, .8], d * 1.1 + [0, 0, .5], .025, r, 4, .22, .3, 1)
    T.parca('sarma', z, s, sarma, MAVI, dongu=True)
    Z = [0, .05, .12, .20, .29, .37]
    def kopma(a, i, t):                                          # bağ çözülür: kollar dışa fırlayıp kıl olur
        r = RS(i * 19 + 160)
        if i == 5: return soluk(a, r, (0, 0, .8))
        for k in range(7): g = k * .9 + r.uniform(-.3, .3); A = V3(math.cos(g) * .4, math.sin(g) * .4, .3 + .15 * k); simsek(a, A, A + V3(math.cos(g), math.sin(g), r.uniform(-.2, .5)) * (.6 + 3 * t), .05 * (1 - i / 6), r, 4, .2, .3, 1)
    T.parca('kopma', Z, .42, kopma, MAVI)
    _isabet(T, 180)
    dl = lichtenberg(1.4, 6, RS(6), adim=.12, nokta=200, ic=.2, kill=.2, don=.4)
    T.iz('iz', dl, 1.4, ('8E6A44', '10181A'), 'B9DCFF', n=320, kalin=.07, kor_en=.34); T.bitir()


# ================================================================ Raijū Tsuiga: yerde koşan şimşek tazısı (her karede yeni çizgilerle; kapalı gövde yok)
def tazi(a, f, r):
    """f koşu evresi 0..1; burun +Y, yer z=0. Omurga kalın kırık gövde, bacaklar dörtnala, sırtta yele kılları, açık çene, çatallı kuyruk"""
    sp = lambda u: V3(0, .95 - 1.8 * u, .55 + .12 * math.sin(2 * np.pi * (f + u * .8)))
    S = [sp(u) for u in np.linspace(0, 1, 6)]
    for j in range(5): simsek(a, S[j], S[j + 1], .11 * (1 - .25 * j / 5), r, 3, .12, .12, 1, bagli=True)
    for x, u, e in ((1, .12, 0.), (-1, .12, .5), (1, .85, .25), (-1, .85, .75)):           # dörtnala bacaklar
        g = 2 * np.pi * (f + e); p = sp(u) + [x * .12, 0, -.05]; ay = V3(x * .16, p[1] + .48 * math.sin(g), max(.0, .03 + .22 * math.cos(g)))
        simsek(a, p, ay, .06, r, 3, .18, .25, 1, tb=0.)
    h = S[0] + [0, .1, .08]                                                                   # baş: açık çene
    simsek(a, h, h + [0, .55, .12], .07, r, 3, .15, .2, 1); simsek(a, h + [0, 0, -.08], h + [0, .45, -.22], .055, r, 3, .15, .2, 1)
    for x in (1, -1): simsek(a, h + [x * .08, -.05, .1], h + [x * .18, -.35, .42], .035, r, 3, .2, .2, 1)          # geri yatık kulak
    for j in range(1, 5): simsek(a, S[j] + [0, 0, .08], S[j] + [r.normal(0, .08), -.35, .45 + .1 * math.sin(j + f * 6)], .03, r, 3, .25, .2, 1)      # yele
    tl = S[-1]
    for k in range(3): simsek(a, tl, tl + [(k - 1) * .25, -1.1, .25 + .15 * math.sin(2 * np.pi * f + k)], .05, r, 4, .2, .25, 1)                 # kuyruk


def j_raiton_raiju_tsuiga():
    T = Teknik('raiton_raiju_tsuiga')
    T.parca('kos', np.arange(10) / 24., 10 / 24., lambda a, i, t: tazi(a, i / 10., RS(i * 11 + 200)), MAVI, dongu=True)
    Z = [0, .04, .11, .18]
    def dogus(a, i, t):                                          # yerden fırlayış: toprağı yaran üç kol öne savrulur
        r = RS(i * 7 + 220)
        if i == 3: return soluk(a, r)
        for k in range(4): g = 1.57 + (k - 1.5) * .35; simsek(a, (0, 0, .02), V3(math.cos(g), math.sin(g), 0) * [1.0, 1.6, 1.4][i] + [0, 0, [.2, .7, .4][i]], [.06, .1, .07][i], r, 4, .2, .3, 1, tb=0.)
    T.parca('dogus', Z, .25, dogus, MAVI)
    Z = [0, .033, .10, .18, .27, .36, .45]
    def carp(a, i, t):                                           # tazı hedefe gömülür ve kendini boşaltır: yukarı patlayan taç + yere kollar
        r = RS(i * 31 + 240)
        if i == 6: return soluk(a, r)
        w = [.2, .14, .11, .08, .05, .025][i]
        for k in range(6): g = k * 1.05 + r.uniform(-.3, .3); el = r.uniform(.1, 1.2); B = V3(math.cos(g) * math.cos(el), math.sin(g) * math.cos(el), math.sin(el)) * r.uniform(1.2, 2.4); simsek(a, (0, 0, .8), B + [0, 0, .8], w * r.uniform(.4, .8), r, 5, .2, .2, 1, tb=0.)
        govde(a, (0, 0, .9), (r.normal(0, .2), r.normal(0, .2), 0), w, r, .16, .3, tb=0.)
        for k in range(10 if i < 4 else 3): r2 = RS(k + 260); d = birim(r2.normal(0, 1, 3) + [0, 0, .8]); a.kivilcim(V3(0, 0, .8) + d * (.5 + 6 * t) - [0, 0, 5 * t * t], d, .2, .014)
    T.parca('carp', Z, .52, carp, MAVI)
    _isabet(T, 280)
    dl = lichtenberg(3.3, 6, RS(2), adim=.2, nokta=360, ic=.35, kill=.3, don=.42)
    T.iz('iz', dl, 3.3, ('8E6A44', '10181A'), 'B9DCFF', n=384, kalin=.10, lekeler=[(0, 0, .40, 8)], kor_en=.34)
    pen = [(np.array([[x, -.20], [x * 1.25, .10], [x * 1.1, .34]]), np.array([.9, .8, .1]), 0) for x in (-.22, 0, .22)]
    T.iz('pati', pen, .55, ('8E6A44', '10181A'), 'B9DCFF', n=128, kalin=.06, lekeler=[(0, -.22, .16, 5)]); T.bitir()


# ================================================================ Raisen: çelik şuriken + üstünde çatırdayan akım; saplananlar arasında köprü
def celik(a, R_, faz):
    for k in range(4):
        g = faz + k * np.pi / 2; c, s_ = math.cos(g), math.sin(g); q = lambda x, y, z: V3(x * c - y * s_, x * s_ + y * c, z)
        a.kati(np.array([q(.16 * R_, -.20 * R_, 0), q(R_, .10 * R_, 0), q(.55 * R_, .24 * R_, 0), q(.16 * R_, .20 * R_, 0), q(.36 * R_, .03 * R_, .075 * R_), q(.36 * R_, .03 * R_, -.075 * R_)]),
               [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4), (1, 0, 5), (2, 1, 5), (3, 2, 5), (0, 3, 5)], kon=.012, tonlar=(2, 3, 3), esik=(.80, .0), kop=.98)


def j_raisen():
    T = Teknik('raisen')
    z, s = kare15(4)
    def ucus(a, i, t):                                           # yatay dönen yıldız (+Y uçuş), uçlarından kopan kıllar, arkasında kısa kuyruk
        r = RS(i * 5 + 300); celik(a, .22, i * .39)
        for k in range(3): g = r.uniform(0, 6.28); d = V3(math.cos(g), math.sin(g), r.normal(0, .3)); simsek(a, d * .12, d * r.uniform(.3, .55), .022, r, 3, .25, .25, 1)
        simsek(a, (0, -.05, 0), (r.normal(0, .08), -r.uniform(.6, 1.1), r.normal(0, .08)), .03, r, 4, .2, .2, 1)
    T.parca('ucus', z, s, ucus, MAVI, dongu=True)
    Z = [0, .033, .09, .16, .23]
    def carp(a, i, t):
        r = RS(i * 9 + 320)
        if i == 4: return soluk(a, r)
        w = [.06, .08, .05, .025][i]
        for k in range(5): d = birim(r.normal(0, 1, 3) - [0, .8, 0]); simsek(a, (0, 0, 0), d * r.uniform(.5, 1.1), w, r, 4, .2, .3, 1)
    T.parca('carp', Z, .3, carp, MAVI)
    z, s = kare15(6)
    def bag(a, i, t):                                            # iki saplanma arası köprü: +Y boyunca 0..1 (oyunda boy L ile uzar), iki ucu tutunmuş ark
        r = RS(i * 13 + 340); simsek(a, (0, 0, 0), (0, 1, 0), .018, r, 4, .12, .2, 1, bagli=True)
    T.parca('bag', z, s, bag, MAVI, dongu=True)
    _isabet(T, 360)
    dl = lichtenberg(1.0, 4, RS(9), adim=.1, nokta=140, ic=.15, kill=.15, don=.4)
    T.iz('iz', dl, 1.0, ('8E6A44', '10181A'), 'B9DCFF', n=192, kalin=.08, kor_en=.34); T.bitir()


# ================================================================ Sandāboruto: iki elden göğe atılan çağrı, gökten dört çakma
def j_thunderbolt():
    T = Teknik('thunderbolt'); Hg = 16.
    Z = [0, .04, .11, .18]
    def ip(a, i, t):                                             # iki elin ortasından göğe tırmanan ince öncü
        r = RS(i * 7 + 400)
        if i == 3: return soluk(a, r)
        simsek(a, (0, 0, 0), (r.normal(0, .4), r.normal(0, .4), [3, 9, 9][i]), [.03, .05, .025][i], r, 6, .14, .15, 1)
    T.parca('ip', Z, .25, ip, MAVI)
    dl = lichtenberg(2.1, 6, RS(11), adim=.15, nokta=300, ic=.25, kill=.22, don=.42)
    Z = [0, .033, .066, .12, .18, .26, .34, .42]
    def yil(a, i, t):                                            # merkez = vuruş yeri (yer z 0): ince öncü -> kalın ana çakma -> yerde dağılma -> sönme
        r = RS(i * 41 + 420)
        if i == 7: return soluk(a, r)
        if i == 0: simsek(a, (r.normal(0, 1), r.normal(0, 1), Hg), (0, 0, 2.5), .02, r, 6, .2, .35, 2); return
        w = [0, .22, .17, .12, .07, .035, .016][i]
        G = govde(a, (r.normal(0, .8), r.normal(0, .8), Hg), (0, 0, 0), w, RS(430 + (i > 3)), .12, .22, tb=0.)
        if i < 5:
            for k in range(6): g = k * 1.05 + r.uniform(-.4, .4); simsek(a, (0, 0, .03), V3(math.cos(g), math.sin(g), 0) * r.uniform(.9, 2.1), w * .35, r, 4, .2, .3, 1, tb=0.)
        for k in range(12 if i < 5 else 4): r2 = RS(k + 450); d = birim(r2.normal(0, 1, 3) + [0, 0, .9]); a.kivilcim(V3(0, 0, .2) + d * (.4 + 7 * t) - [0, 0, 6 * t * t], d, .2, .014)
    T.parca('yildirim', Z, .46, yil, MAVI)
    T.parca('cam', [0], 1., lambda a, i, t: (parcala(a, None, dl, 4), moloz(a, .533, dl, 16, 6000, .9)), TOPRAK, dongu=True)
    _isabet(T, 470)
    T.iz('iz', dl, 2.1, ('8E6A44', '10181A'), 'B9DCFF', n=384, kalin=.10, lekeler=[(0, 0, .3, 8)], kor_en=.34); T.bitir()


if __name__ == '__main__': calistir(globals())
