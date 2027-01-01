"""Raiton, 2. tur dili: Kuro Ikazuchi, Kuro Pansā (Darui), Rakurai, Chidori, Bashura Raikyū.  bash bl.sh grup_j.py -- id
Oyun kodu raiton_g9.gd (mekanik eski RaitonFXB/C ile aynı)."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from canli import *
from grup_b import _isabet, MAVI, TOPRAK, kare15, ZP
from grup_d import CELIK
from grup_g import katana
from grup_h import pars, KARA
RS = lambda k: np.random.default_rng(int(k) + 35001)
KARA_S = ('FFF6D0', '9A94A8', '30303E', '16161E', '000000')   # Darui'nin kara şimşeği: kirli sarı-beyaz öz
ALTIN = ('FFFBE8', 'FFE08A', 'D8A23A', '7A5418', '2A1A08')


def _yerden(T, ad, tohum, renk, n=4, h=(1.8, 3.0), w0=.08):
    Z = [0, .04, .1, .17]
    def f(a, i, t):                                              # yerden fışkıran kara kollar (merkez yer)
        r = RS(i * 7 + tohum)
        if i == 3: return soluk(a, r)
        for k in range(n): simsek(a, (r.normal(0, .4), r.normal(0, .4), 0), (r.normal(0, .6), r.normal(0, .6), r.uniform(*h) * [.6, 1, .9][i]), w0 * [.8, 1.2, .7][i], r, 4, .2, .3, 1, tb=0.)
    T.parca(ad, Z, .24, f, renk)


# ================================================================ Kuro Ikazuchi: elden yere inip toprakta sürünen kara şimşek, hedefin altından kara patlama
def j_kaminarimon_kuro_ikazuchi():
    T = Teknik('kaminarimon_kuro_ikazuchi')
    Z = [0, .033, .08, .15, .24, .34, .45, .55]
    def surun_(a, i, t):                                         # 0..1 +Y yerde: kalın kıvrık kara gövde, yer yer yerden kalkan kanca
        r = RS(i * 13 + 100)
        if i == 7: return soluk(a, r)
        w = [.07, .1, .09, .08, .06, .04, .02][i]
        P = [V3(.08 * math.sin(u * 17 + i), u, .06) for u in np.linspace(0, 1, 7)]
        for j in range(6): simsek(a, P[j], P[j + 1], w, r, 3, .12, .1, 1, bagli=True, tb=0.)
        for k in range(3): y = r.uniform(.1, .95); simsek(a, (0, y, .06), (r.normal(0, .1), y + .03, r.uniform(.3, .6)), w * .5, r, 3, .25, 0, 0)
    T.parca('surun', Z, .6, surun_, KARA_S)
    Z = [0, .033, .07, .12, .18, .25, .33, .42]
    def patla(a, i, t):                                          # merkez hedef ayağı: kara kollar bedeni sarıp yukarı fışkırır, tepede çatallanır
        r = RS(i * 31 + 120)
        if i == 7: return soluk(a, r)
        w = [.1, .16, .14, .11, .08, .05, .025][i]; h = 3.2 * min(1, (i + 1) / 2.)
        for k in range(5):
            g = k * 1.26 + r.uniform(-.3, .3); q = r.uniform(.4, .8); B = V3(math.cos(g) * q * .6, math.sin(g) * q * .6, h)
            simsek(a, (math.cos(g) * q, math.sin(g) * q, 0), B, w, r, 5, .15, .25, 1, tb=0.)
            simsek(a, B, B + V3(math.cos(g) * .8, math.sin(g) * .8, r.uniform(.3, .9)), w * .5, r, 3, .2, .2, 1)
    T.parca('patla', Z, .45, patla, KARA_S)
    _yerden(T, 'inis', 140, KARA_S, 2, (.6, 1.), .04)
    dl = lichtenberg(2.2, 6, RS(3), adim=.15, nokta=240, ic=.22, kill=.2, don=.42)
    T.iz('iz', dl, 2.2, ('5A4A3E', '08080C'), '8C8CB0', n=320, kalin=.1, kor_en=.3)
    dl2 = [(np.c_[RS(k + 10).normal(0, .07, 18) + (k - .5) * .3, np.linspace(-1, 1, 18)], np.linspace(.9, .5, 18), 0) for k in range(2)]
    T.iz('yol_iz', dl2, 1.0, ('5A4A3E', '08080C'), '8C8CB0', n=384, kalin=.07, kor_en=.3)
    _isabet(T, 160); T.bitir()


# ================================================================ Kuroi Kaminari: Kuro Pansā (Darui): yerden fışkıran kara kümeden iri panter
def j_kokuton_kuro_pansa():
    T = Teknik('kokuton_kuro_pansa')
    T.parca('pars', np.arange(10) / 22., 10 / 22., lambda a, i, t: pars(a, i / 10., RS(i * 17 + 200)), KARA_S, dongu=True)
    _yerden(T, 'dogus', 220, KARA_S, 5, (2.0, 3.2), .1)
    z, s = kare15(8)
    def el(a, i, t):                                             # avuçtan yukarı tırmanan kara kıl (merkez el)
        r = RS(i * 7 + 240)
        for k in range(2): simsek(a, (0, 0, 0), (r.normal(0, .15), r.normal(0, .15), r.uniform(.4, .7)), .03, r, 3, .25, .2, 1)
    T.parca('el', z, s, el, KARA_S, dongu=True)
    Z = [0, .033, .09, .16, .24, .33, .42]
    def carp(a, i, t):                                           # merkez göğüs (yer z -.9): panter dağılır: öne-yukarı kara pençe izleri + yere kollar
        r = RS(i * 29 + 260)
        if i == 6: return soluk(a, r)
        w = [.16, .2, .15, .1, .06, .03][i]
        for k in range(4): x = (k - 1.5) * .3; simsek(a, (x, -.4, 1.2), (x * 1.4, .9, -.4), w * .7, r, 4, .12, .1, 1)    # dört pençe çizgisi
        govde(a, (0, -.5, 0), (r.normal(0, .3), 1.8, r.uniform(0, .8)), w, r, .15, .3)
        for k in range(6): g = r.uniform(0, 6.28); simsek(a, (0, 0, -.88), V3(math.cos(g), math.sin(g), 0) * r.uniform(1.2, 2.4) - [0, 0, .9], w * .4, r, 4, .2, .3, 1, tb=-.9)
    T.parca('carp', Z, .45, carp, KARA_S)
    dl = lichtenberg(2.6, 7, RS(4), adim=.16, nokta=280, ic=.25, kill=.2, don=.42)
    T.iz('iz', dl, 2.6, ('5A4A3E', '08080C'), '8C8CB0', n=320, kalin=.1, kor_en=.3)
    _isabet(T, 280); T.bitir()


# ================================================================ Raitōjutsu: Rakurai: havadan şimşekli kılıçla yıldırım gibi iniş
def j_raitojutsu_rakurai():
    T = Teknik('raitojutsu_rakurai')
    T.parca('kilic', [0], 1., lambda a, i, t: katana(a, RS(0)), CELIK, dongu=True)
    z, s = kare15(10)
    def akim(a, i, t):                                           # bıçağa dolanan kalın akım, uçtan yukarı-geri kaçan uzun kollar (düşüş)
        r = RS(i * 11 + 300); Y = np.linspace(.02, .95, 8)
        for j in range(7): simsek(a, (r.normal(0, .04), Y[j], r.normal(0, .04)), (r.normal(0, .04), Y[j + 1], r.normal(0, .04)), .028, r, 2, .2, 0, 0, bagli=True)
        for k in range(3): d = birim(V3(r.normal(0, .4), r.normal(0, .3), 1)); simsek(a, (0, r.uniform(.3, .95), 0), V3(0, .6, 0) + d * r.uniform(.4, .9), .02, r, 3, .25, .2, 1)
    T.parca('akim', z, s, akim, MAVI, dongu=True)
    Z = [0, .033, .07, .12, .18, .26, .35, .45]
    def carp(a, i, t):                                           # merkez yer: gökten (12 m) kılıç ucuna inen ana gövde + yerde dört yana yarılan kollar
        r = RS(i * 31 + 320)
        if i == 7: return soluk(a, r)
        w = [.14, .22, .17, .12, .08, .045, .02][i]
        if i < 4: govde(a, (r.normal(0, .3), r.normal(0, .3), 12), (0, 0, .1), w, r, .1, .2)
        for k in range(4): g = k * 1.571 + r.uniform(-.3, .3); q = 4.0 * min(1, (i + 1) / 2.); simsek(a, (0, 0, .05), (math.cos(g) * q, math.sin(g) * q, .05), w * .6, r, 5, .15, .3, 1, tb=0.)
        for k in range(5): d = birim(V3(r.normal(0, .6), r.normal(0, .6), 1)); simsek(a, (0, 0, .2), d * r.uniform(1.2, 2.4), w * .5, r, 4, .2, .25, 1)
        for k in range(10 if i < 5 else 3): r2 = RS(k + 340); d = birim(V3(r2.normal(0, .8), r2.normal(0, .8), r2.uniform(.3, 1))); a.kivilcim(d * (.3 + 8 * t) - [0, 0, 4 * t * t], d, .18, .013)
    T.parca('carp', Z, .5, carp, MAVI)
    dl = lichtenberg(4.0, 4, RS(5), adim=.2, nokta=300, ic=.3, kill=.25, don=.42)
    T.parca('kaya', ZP, .533, lambda a, i, t: (parcala(a, None, dl, min(i, 4), guc=1.4), moloz(a, t, dl, 22, 360, 1.3)), TOPRAK)
    T.parca('yarik', [0], 1., lambda a, i, t: (parcala(a, None, dl, 4, guc=1.4), moloz(a, .533, dl, 22, 360, 1.3)), TOPRAK, dongu=True)
    T.iz('iz', dl, 4.0, ('8E6A44', '10181A'), 'B9DCFF', n=384, kalin=.1, kor_en=.34)
    _isabet(T, 380); T.bitir()


# ================================================================ Chidori: avuçta cıvıldayan sık akım topu, koşu boyunca yeri dağlar, delip geçer
def j_raiton_chidori():
    T = Teknik('raiton_chidori')
    z, s = kare15(14)
    def el(a, i, t):                                             # merkez avuç: r .15 sık düğümlenmiş öz + dışa sık, kısa, kırık kollar (bin kuş) + seyrek uzun kol
        r = RS(i * 11 + 400)
        for k in range(6): d = birim(r.normal(0, 1, 3)); e = birim(r.normal(0, 1, 3)); simsek(a, d * .05, e * .16, .035, r, 2, .3, 0, 0)
        for k in range(9): d = birim(r.normal(0, 1, 3)); simsek(a, d * .12, d * r.uniform(.3, .55), .018, r, 3, .3, .25, 1)
        for k in range(2): d = birim(r.normal(0, 1, 3) - [0, 0, .6]); simsek(a, d * .12, d * r.uniform(.8, 1.3), .02, r, 5, .25, .3, 1)
    T.parca('el', z, s, el, MAVI, dongu=True)
    z, s = kare15(8)
    def yer(a, i, t):                                            # hazırlıkta elden yere (z -.9) inip çatallanan kollar (merkez el)
        r = RS(i * 13 + 420)
        for k in range(2): g = r.uniform(0, 6.28); q = r.uniform(.2, .6); simsek(a, (0, 0, 0), (math.cos(g) * q, math.sin(g) * q, -.9), .025, r, 4, .2, .3, 1, tb=-.9)
    T.parca('yer', z, s, yer, MAVI, dongu=True)
    Z = [0, .033, .07, .12, .18, .25, .33, .42]
    def delis(a, i, t):                                          # merkez değme, +Y ileri: hedefin arkasına 4-8 m fışkıran altı kalın kol + taç
        r = RS(i * 29 + 440)
        if i == 7: return soluk(a, r)
        w = [.12, .18, .15, .11, .07, .04, .02][i]; u = min(1, (i + 1) / 2.)
        for k in range(6):
            d = birim(V3(r.normal(0, .55), 1.4, r.normal(0, .55)))
            if k < 2: govde(a, (0, 0, 0), d * r.uniform(5, 8) * u, w * r.uniform(.6, .9), r, .12, .2)
            else: simsek(a, (0, 0, 0), d * r.uniform(3, 6) * u, w * r.uniform(.4, .7), r, 5, .18, .25, 1)
        for k in range(14 if i < 5 else 4): r2 = RS(k + 460); d = birim(V3(r2.normal(0, .6), 1, r2.normal(0, .6))); a.kivilcim(d * (.3 + 14 * t), d, .22, .014)
    T.parca('delis', Z, .45, delis, MAVI)
    dl = lichtenberg(2.4, 6, RS(6), adim=.15, nokta=240, ic=.22, kill=.2, don=.42)
    T.iz('iz', dl, 2.4, ('8E6A44', '10181A'), 'B9DCFF', n=320, kalin=.1, kor_en=.34)
    dl2 = [(np.c_[RS(7).normal(0, .03, 20), np.linspace(-1, 1, 20)], np.linspace(.6, .9, 20), 0)]
    T.iz('oluk_iz', dl2, 1.0, ('5A4A3E', '08080C'), 'B9DCFF', n=384, kalin=.06, kor_en=.3)
    _isabet(T, 480); T.bitir()


# ================================================================ Bashura Raikyū: altın-beyaz şimşek topu, çarpınca kafes gibi patlar
def j_vajra_raikyu():
    T = Teknik('vajra_raikyu')
    z, s = kare15(10)
    def top(a, i, t):                                            # r .45 top: üç dik kırık çember (vajra gibi kesişen kollar) + öz düğüm + dışa kıl
        r = RS(i * 11 + 500); R = .45
        for ek in range(3):
            P = []
            for g in np.linspace(0, 2 * np.pi, 9):
                v = [math.cos(g) * R, math.sin(g) * R, 0]; v = [v, [v[0], 0, v[1]], [0, v[0], v[1]]][ek]; P.append(V3(*v) + r.normal(0, .03, 3))
            for j in range(8):
                if (j + i + ek) % 4 != 0: simsek(a, P[j], P[j + 1], .03, r, 2, .15, 0, 0, bagli=True)
        for k in range(5): d = birim(r.normal(0, 1, 3)); simsek(a, d * .05, d * .25, .04, r, 2, .25, 0, 0)
        for k in range(4): d = birim(r.normal(0, 1, 3)); simsek(a, d * R, d * r.uniform(.7, 1.1), .02, r, 3, .25, .2, 1)
    T.parca('top', z, s, top, ALTIN, dongu=True)
    Z = [0, .033, .07, .12, .18, .25, .33, .42, .5]
    def kafes(a, i, t):                                          # merkez çarpma: 8 meridyen kolu 4 m'lik kafes gibi açılır (kutuplarda tutunur, aralar boş), sonra kopar
        r = RS(i * 31 + 520)
        if i == 8: return soluk(a, r)
        w = [.06, .1, .1, .08, .06, .045, .03, .015][i]; R = 4.0 * min(1, (i + 1) / 3.)
        for m in range(8):
            g = m * np.pi / 4 + r.uniform(-.1, .1)
            P = [V3(math.cos(g) * math.sin(e) * R, math.sin(g) * math.sin(e) * R, -math.cos(e) * R * .8 + R * .3) for e in np.linspace(.15, np.pi - .15, 6)]
            for j in range(5):
                if i < 5 or r.random() < .6: simsek(a, P[j], P[j + 1], w, r, 3, .12, .15, 1, bagli=True)
        for k in range(12 if i < 5 else 3): r2 = RS(k + 540); d = birim(r2.normal(0, 1, 3)); a.kivilcim(d * (.3 + 10 * t), d, .2, .014)
    T.parca('kafes', Z, .55, kafes, ALTIN)
    _isabet(T, 560); T.bitir()


if __name__ == '__main__': calistir(globals())
