"""Raiton, 2. tur dili: Senpō Daijarai, Senrai no Senshu, Ikazuchi Sanren, Bijū no Rairai Netsutō, Raiton Rariatto.  bash bl.sh grup_p.py -- id
Oyun kodu raiton_g15.gd (mekanik eski LightningFX/RaitonFXE ile aynı)."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from canli import *
from grup_b import _isabet, MAVI, TOPRAK, kare15, ZP, celik
RS = lambda k: np.random.default_rng(int(k) + 56001)
SENNIN = ('FFFFFF', 'E0FFE8', '7CF0A8', '1E9A5A', '04301A')     # sennin şimşeği: beyaz öz, yeşil gövde
AK = ('FFFFFF', 'EAF6FF', 'A8D8FF', '4A88C8', '0A1C3A')
RAIKAGE = ('FFFFF4', 'FFF2B0', 'E0C060', '806020', '201404')


# ================================================================ Senpō Daijarai: üç yeşil yılan şimşek kıvrılarak süzülür, hedefe tepeden iner
def yilan(a, f, r):
    """baş +Y'de (0, .3, 0), gövde -Y'ye 2.6 m dalgalanarak uzanır; açık çeneli baş + dil + pul dikenleri"""
    P = [V3(.35 * math.sin(2 * np.pi * (f + u * 1.2)) * u, .3 - 2.6 * u, .12 * math.sin(2 * np.pi * (f * 2 + u))) for u in np.linspace(0, 1, 9)]
    for j in range(8): simsek(a, P[j], P[j + 1], .1 * (1 - .7 * j / 8), r, 2, .1, .12, 1, bagli=True)
    h = P[0]
    simsek(a, h, h + [0, .45, .1], .07, r, 2, .1, 0, 0); simsek(a, h + [0, 0, -.04], h + [0, .4, -.16], .055, r, 2, .1, 0, 0)    # çene
    simsek(a, h + [0, .3, -.02], h + [r.normal(0, .05), .7, -.03], .015, r, 3, .2, 0, 0)                                          # dil
    for x in (1, -1): simsek(a, h + [x * .06, .05, .06], h + [x * .16, -.18, .22], .03, r, 2, .15, 0, 0)                         # göz üstü boynuz
    for j in range(1, 8, 2): d = birim(V3(r.normal(0, 1), 0, r.normal(0, 1))); simsek(a, P[j], P[j] + d * .3, .02, r, 2, .3, .2, 1)


def j_senpo_daijarai():
    T = Teknik('senpo_daijarai')
    T.parca('yilan', np.arange(10) / 24., 10 / 24., lambda a, i, t: yilan(a, i / 10., RS(i * 13 + 100)), SENNIN, dongu=True)
    Z = [0, .033, .07, .12, .18, .26, .35]
    def in_(a, i, t):                                            # tepeden (4 m) inen kalın kol + yere çatallanan halka kollar
        r = RS(i * 17 + 140)
        if i == 6: return soluk(a, r)
        w = [.14, .18, .14, .1, .06, .025][i]
        govde(a, (r.normal(0, .3), r.normal(0, .3), 4.2), (0, 0, .05), w, r, .16, .3, tb=0.)
        for k in range(6): g = k * 1.05 + r.uniform(-.3, .3); simsek(a, (0, 0, .05), V3(math.cos(g), math.sin(g), 0) * r.uniform(1, 2), w * .4, r, 4, .2, .3, 1, tb=0.)
        for k in range(10 if i < 4 else 2): r2 = RS(k + 160); d = birim(r2.normal(0, 1, 3) + [0, 0, 1]); a.kivilcim(V3(0, 0, .3) + d * (.3 + 6 * t) - [0, 0, 4 * t * t], d, .18, .013)
    T.parca('in', Z, .38, in_, SENNIN)
    dl = lichtenberg(2.4, 6, RS(2), adim=.17, nokta=260, ic=.3, kill=.24, don=.42)
    T.iz('iz', dl, 2.4, ('7A6A44', '0C1810'), 'B8FFD0', n=320, kalin=.09, lekeler=[(0, 0, .3, 7)], kor_en=.34)
    _isabet(T, 180); T.bitir()


# ================================================================ Senrai no Senshu: elde sennin şimşeği; tek delici el darbesi
def j_senrai_no_senshu():
    T = Teknik('senrai_no_senshu')
    z, s = kare15(12)
    def el(a, i, t):                                             # avuçta sıkı beyaz düğüm, el boyunca ileri (+Y) uzayan sivri parmak kolları
        r = RS(i * 11 + 200)
        for k in range(5): d = birim(r.normal(0, 1, 3)); simsek(a, d * .04, birim(r.normal(0, 1, 3)) * .13, .035, r, 2, .3, 0, 0)
        for k in range(4): simsek(a, (r.normal(0, .03), 0, r.normal(0, .03)), (r.normal(0, .05), r.uniform(.3, .5), r.normal(0, .05)), .025, r, 3, .15, .15, 1)
        for k in range(4): d = birim(r.normal(0, 1, 3)); simsek(a, d * .1, d * r.uniform(.3, .55), .015, r, 3, .3, .2, 1)
    T.parca('el', z, s, el, AK, dongu=True)
    Z = [0, .033, .07, .12, .18, .26, .35]
    def delis(a, i, t):                                          # merkez el ucu, +Y ileri: geriden (-3) gelen kalın mızrak, ileri 4 m sivrilen uç + çevrede halka şok kolları
        r = RS(i * 23 + 220)
        if i == 6: return soluk(a, r)
        w = [.16, .22, .17, .11, .06, .025][i]
        govde(a, (0, -3 * (1 - t * 2), 0), (0, 0, 0), w * .7, r, .1, .2, tb=None)
        for k in range(3): simsek(a, (r.normal(0, .06), 0, r.normal(0, .06)), (r.normal(0, .25), r.uniform(3, 4.5), r.normal(0, .25)), w * (1 - k * .25), r, 5, .1, .15, 1)
        for k in range(8):
            g = k * .785; d = V3(math.cos(g), 0, math.sin(g)); simsek(a, V3(0, .6, 0) + d * .3, V3(0, .9, 0) + d * r.uniform(.9, 1.5), .025, r, 2, .15, 0, 0)
        for k in range(12 if i < 4 else 3): r2 = RS(k + 240); d = birim(V3(r2.normal(0, .5), 1, r2.normal(0, .5))); a.kivilcim(d * (.3 + 10 * t), d, .2, .013)
    T.parca('delis', Z, .38, delis, AK)
    _isabet(T, 260); T.bitir()


# ================================================================ Uchiha Ryū Shurikenjutsu "Ikazuchi": Sanren: şimşek yüklü üç şuriken
def j_uchiha_ryu_shurikenjutsu_ikazuchi_sanren():
    T = Teknik('uchiha_ryu_shurikenjutsu_ikazuchi_sanren')
    z, s = kare15(4)
    def ucus(a, i, t):                                           # dönen çelik yıldız + kenarı saran kesik akım halkası + kısa düz kuyruk
        r = RS(i * 5 + 300); celik(a, .17, i * .39)
        G = np.linspace(0, 2 * np.pi, 9) + i * .3
        for j in range(8):
            if j % 3 != 2: simsek(a, V3(math.cos(G[j]), math.sin(G[j]), 0) * .24, V3(math.cos(G[j + 1]), math.sin(G[j + 1]), 0) * .24, .018, r, 2, .25, 0, 0)
        simsek(a, (0, -.05, 0), (r.normal(0, .05), -r.uniform(.5, .8), 0), .025, r, 3, .15, .15, 1)
    T.parca('ucus', z, s, ucus, MAVI, dongu=True)
    Z = [0, .033, .07, .12, .2]
    def carp(a, i, t):                                           # saplanınca: üç dişli kısa çakma + kıvılcım
        r = RS(i * 7 + 320)
        if i == 4: return soluk(a, r)
        w = [.06, .08, .05, .025][i]
        for k in range(4): d = birim(r.normal(0, 1, 3)); simsek(a, (0, 0, 0), d * r.uniform(.4, .9), w, r, 3, .25, .2, 1)
        for k in range(6 if i < 2 else 1): r2 = RS(k + 340); d = birim(r2.normal(0, 1, 3)); a.kivilcim(d * (.1 + 5 * t), d, .1, .01)
    T.parca('carp', Z, .25, carp, MAVI)
    _isabet(T, 360); T.bitir()


# ================================================================ Bijū no Rairai Netsutō: Gyūki chakrasıyla 16 m'lik dev lariat
def j_biju_rairai_netsuto():
    T = Teknik('biju_rairai_netsuto')
    z, s = kare15(10)
    def manto(a, i, t):                                          # gövdeyi saran kalın chakra kabuğu kolları (boy 2.2 m) + sırtta iki boynuz kolu
        r = RS(i * 11 + 400)
        for k in range(8):
            g = k * .785 + r.uniform(-.2, .2); z0 = r.uniform(.1, 1.8); R = beden_r(z0) + .15
            simsek(a, (math.cos(g) * R, math.sin(g) * R, z0), (math.cos(g + .5) * R * 1.4, math.sin(g + .5) * R * 1.4, z0 + r.uniform(.3, .7)), .04, r, 3, .2, .2, 1)
        for x in (1, -1): simsek(a, (x * .12, -.05, 1.75), (x * .55, -.25, 2.5), .05, r, 4, .15, 0, 0)   # öküz boynuzu
    T.parca('manto', z, s, manto, MAVI, dongu=True)
    Z = [0, .033, .07, .12, .18, .26, .36, .48]
    def hat(a, i, t):                                            # gerçek boy: 0..16 m (+Y) koşu hattı; kalın çatırdayan kol + paralel hız telleri
        r = RS(i * 29 + 420)
        if i == 7: return soluk(a, r)
        w = [.18, .26, .22, .16, .1, .05, .02][i]
        for j in range(8): simsek(a, (r.normal(0, .25), j * 2, r.uniform(.6, 1.6)), (r.normal(0, .25), j * 2 + 2, r.uniform(.6, 1.6)), w, r, 3, .15, .2, 1, bagli=True)
        for q in range(4):
            o = V3(r.uniform(-.9, .9), 0, r.uniform(.4, 1.8)); simsek(a, o, o + [0, 16, 0], .02, r, 10, .03, 0, 0)
        for k in range(6): y = r.uniform(0, 16); g = r.uniform(0, 6.28); simsek(a, (0, y, .05), (math.cos(g) * 1.6, y + math.sin(g), 0), w * .35, r, 3, .2, .3, 1, tb=0.)
    T.parca('hat', Z, .5, hat, MAVI)
    Z = [0, .033, .07, .12, .18, .26, .35]
    def carp(a, i, t):                                           # uçta: ileri dev yelpaze kollar + taç
        r = RS(i * 31 + 440)
        if i == 6: return soluk(a, r)
        w = [.2, .28, .22, .15, .08, .03][i]
        for k in range(8): d = birim(V3(r.normal(0, .8), 1.2, r.uniform(0, .9))); simsek(a, (0, 0, 1), V3(0, 0, 1) + d * r.uniform(2.5, 5), w * r.uniform(.4, .8), r, 5, .2, .25, 1)
        for k in range(14 if i < 4 else 3): r2 = RS(k + 460); d = birim(V3(r2.normal(0, .8), 1, r2.uniform(0, 1))); a.kivilcim(V3(0, 0, 1) + d * (.3 + 12 * t), d, .25, .015)
    T.parca('carp', Z, .4, carp, MAVI)
    dl = [(np.c_[RS(k + 9).normal(0, .03, 24) + (k - 1) * .12, np.linspace(-1, 1, 24)], np.linspace(.8, .5, 24), 0) for k in range(3)]
    T.iz('yol', dl, 1.0, ('5A4A3E', '08080C'), 'A6E2FF', n=512, kalin=.05, kor_en=.3)
    _isabet(T, 480); T.bitir()


# ================================================================ Raiton Rariatto: Raikage'nin şimşek hızında kol çarpması
def j_raiton_rariatto():
    T = Teknik('raiton_rariatto')
    z, s = kare15(10)
    def kol(a, i, t):                                            # sağ ele bağlı: yana açık kol boyunca (+X içe, -Y geri) sürüklenen altın akım + geri kıllar
        r = RS(i * 11 + 500)
        for j in range(4): simsek(a, (0, -j * .12, 0), (r.normal(0, .04), -(j + 1) * .12, r.normal(0, .04)), .035, r, 2, .2, 0, 0, bagli=True)
        for k in range(5): y = -r.uniform(0, .5); simsek(a, (0, y, 0), (r.normal(0, .3), y - r.uniform(.5, 1.1), r.normal(0, .3)), .02, r, 3, .25, .2, 1)
    T.parca('kol', z, s, kol, RAIKAGE, dongu=True)
    Z = [0, .033, .07, .12, .18, .26, .35]
    def carp(a, i, t):                                           # boyun hizası, +Y koşu: kolun çarptığı yerde yay biçimli altın çakma + geriye savrulan kollar + yukarı darbe çizgileri
        r = RS(i * 23 + 520)
        if i == 6: return soluk(a, r)
        w = [.12, .17, .13, .09, .05, .02][i]
        P = [V3(1.1 * math.cos(g), .5 * math.sin(g), 0) for g in np.linspace(-.3, np.pi + .3, 7)]
        for j in range(6): simsek(a, P[j], P[j + 1], w, r, 2, .1, .1, 1, bagli=True)
        for k in range(6): d = birim(V3(r.normal(0, .5), 1, r.uniform(.2, 1.2))); simsek(a, (0, .3, 0), V3(0, .3, 0) + d * r.uniform(1.5, 3), w * .5, r, 4, .2, .2, 1)
        for k in range(12 if i < 3 else 4): g = k * .52; d = V3(math.cos(g), .3, math.sin(g)); simsek(a, d * .4, d * r.uniform(1.2, 2), .018, r, 1, 0, 0, 0)
    T.parca('carp', Z, .38, carp, RAIKAGE)
    dl = [(np.c_[RS(k + 11).normal(0, .03, 20) + (k - .5) * .5, np.linspace(-1, 1, 20)], np.linspace(.4, .9, 20), 0) for k in range(2)]
    T.iz('kayma', dl, 1.0, ('5A4A3E', '08080C'), 'FFE89A', n=384, kalin=.06, kor_en=.3)
    _isabet(T, 540); T.bitir()


if __name__ == '__main__': calistir(globals())
