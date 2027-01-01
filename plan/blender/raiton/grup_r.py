"""Raiton, 2. tur dili: Rairyū no Tatsumaki, Ranshinshō, Daburu Kuropansā, Tenrai Chū, Sandāgēto.  bash bl.sh grup_r.py -- id
Oyun kodu raiton_g17.gd (mekanik eski LightningFX / RaitonFXB/C ile aynı)."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from canli import *
from grup_b import _isabet, MAVI, TOPRAK, kare15, ZP
from grup_d import cubuk
from grup_h import pars
from grup_q import yumru, BULUT
RS = lambda k: np.random.default_rng(int(k) + 58001)
RAI = ('FFFFFF', 'D8F0FF', '78C0FF', '2C6CD0', '061A44')
RANSHIN = ('FFFFFF', 'E4FFEE', '8CF0B4', '28A066', '042A16')       # sinir bozan şimşek: yeşil-beyaz
IKIZ = ('FFFFFF', 'ECE6FF', 'B8A8F0', '5C4CA0', '140C30')          # ikiz panter: beyaz-leylak
EMAG = ('FFFFFF', 'FFF6D0', 'FFD870', 'B07818', '2A1404')          # Tenrai / Sandāgēto: altın-beyaz gök şimşeği
AHSAP = ('B08A5E', '86643E', '5C4228', '3A2818', '140C06')


# ================================================================ Rairyū no Tatsumaki: şimşek ejderi dönerek yükselir, altında ilerleyen hortum
def ejder(a, f, r):
    """baş +Y'de, gövde -Y'ye 6 m sarmal kıvrılır; boynuzlu baş, açık çene, sırt dikenleri"""
    P = [V3(.6 * math.sin(2 * np.pi * (f + u * 1.5)) * u, .4 - 6 * u, .6 * math.cos(2 * np.pi * (f + u * 1.5)) * u) for u in np.linspace(0, 1, 13)]
    for j in range(12): simsek(a, P[j], P[j + 1], .22 * (1 - .75 * j / 12), r, 2, .1, .1, 1, bagli=True)
    h = P[0]
    simsek(a, h, h + [0, .9, .2], .14, r, 2, .1, 0, 0); simsek(a, h + [0, 0, -.12], h + [0, .8, -.35], .11, r, 2, .12, 0, 0)        # çene
    for x in (1, -1):
        simsek(a, h + [x * .12, .1, .18], h + [x * .45, -.6, .75], .06, r, 3, .15, 0, 0)                                              # boynuz
        simsek(a, h + [x * .1, .7, .0], h + [x * .5, .5, -.3], .03, r, 3, .2, .2, 1)                                                  # bıyık
    for j in range(1, 11, 2): d = birim(V3(r.normal(0, .3), 0, 1)); simsek(a, P[j], P[j] + d * (.5 - j * .03), .05, r, 2, .2, 0, 0)


def j_rairyu_no_tatsumaki():
    T = Teknik('rairyu_no_tatsumaki')
    T.parca('ejder', np.arange(10) / 20., 10 / 20., lambda a, i, t: ejder(a, i / 10., RS(i * 13 + 100)), RAI, dongu=True)
    z, s = kare15(10)
    def hortum(a, i, t):                                         # 8 m sarmal hortum: tabanda dar, tepede geniş, kollar dönerek yükselir
        r = RS(i * 11 + 120)
        for k in range(5):
            P = [V3((.6 + .32 * h) * math.cos(h * 1.3 + k * 1.257 + i * .63), (.6 + .32 * h) * math.sin(h * 1.3 + k * 1.257 + i * .63), h) for h in np.linspace(0, 8, 14)]
            for j in range(13): simsek(a, P[j], P[j + 1], .05, r, 2, .12, .1, 1, bagli=True)
        for k in range(6): g = r.uniform(0, 6.28); simsek(a, (0, 0, .05), (math.cos(g) * 2.6, math.sin(g) * 2.6, .1), .03, r, 4, .2, .3, 1, tb=0.)
    T.parca('hortum', z, s, hortum, RAI, dongu=True)
    Z = [0, .033, .07, .12, .18, .26]
    def carp(a, i, t):                                           # ejderden kişiye inen çakma (+Y ileri 0..4, uçta yelpaze)
        r = RS(i * 17 + 140)
        if i == 5: return soluk(a, r)
        w = [.1, .14, .1, .06, .03][i]
        simsek(a, (0, 0, 0), (0, 4, 0), w, r, 5, .15, .15, 1)
        for k in range(5): d = birim(r.normal(0, 1, 3)); simsek(a, (0, 4, 0), V3(0, 4, 0) + d * r.uniform(.6, 1.2), w * .5, r, 3, .25, .2, 1)
    T.parca('carp', Z, .3, carp, RAI)
    dl = [(np.array([[math.cos(g) * q, math.sin(g) * q] for g in np.linspace(0, 5, 14)]), np.full(14, .7), 0) for q in (.5, .8)]
    T.iz('iz', dl, 2.6, ('8E6A44', '10181A'), 'B9DCFF', n=320, kalin=.05, kor_en=.3)
    _isabet(T, 160); T.bitir()


# ================================================================ Ranshinshō: parmak ucundan iğne çakma; hedefin sinirlerine yeşil ağ işler
def j_ranshinsho():
    T = Teknik('ranshinsho')
    Z = [0, .033, .07, .12, .18]
    def igne(a, i, t):                                           # el önünde (+Y) ince sivri iğne çakmaları + küçük kıvılcım
        r = RS(i * 7 + 200)
        if i == 4: return soluk(a, r)
        w = [.025, .035, .025, .012][i]
        for k in range(5): simsek(a, (r.normal(0, .04), 0, r.normal(0, .04)), (r.normal(0, .15), r.uniform(.4, .75), r.normal(0, .15)), w, r, 3, .15, 0, 0)
        for k in range(6 if i < 2 else 1): r2 = RS(k + 220); d = birim(V3(r2.normal(0, .6), 1, r2.normal(0, .6))); a.kivilcim(d * (.1 + 4 * t), d, .08, .008)
    T.parca('igne', Z, .2, igne, RANSHIN)
    z, s = kare15(8)
    def sinir(a, i, t):                                          # bedenin üstünde (beden_r) dallanan sinir ağı: omurgadan kollara/bacaklara inen ince yeşil teller, düğümlerde çakma
        r = RS(i * 13 + 240)
        S = [V3(0, -beden_r(z_) - .02, z_) for z_ in np.linspace(.15, 1.65, 8)]
        for j in range(7): simsek(a, S[j], S[j + 1], .02, r, 2, .15, 0, 0, bagli=True)
        for j in range(1, 8):
            for x in (1, -1):
                if r.uniform() < .6: q = S[j] + [x * r.uniform(.15, .3), r.normal(0, .05), r.uniform(-.3, .1)]; simsek(a, S[j], q, .014, r, 2, .25, .2, 1)
        for k in range(2): j = int(r.integers(0, 8)); d = birim(r.normal(0, 1, 3)); simsek(a, S[j], S[j] + d * .22, .03, r, 2, .3, 0, 0)
    T.parca('sinir', z, s, sinir, RANSHIN, dongu=True)
    z, s = kare15(6)
    def titre(a, i, t):                                          # sinir bozukluğu: kol ve bacak eklemlerinde ara ara seyiren kısa kıvılcım
        r = RS(i * 11 + 260)
        for k in range(2):
            p = V3(r.choice([-.25, .25]), 0, r.choice([.45, .9, 1.3])); d = birim(r.normal(0, 1, 3)); simsek(a, p, p + d * r.uniform(.15, .3), .018, r, 2, .3, 0, 0)
    T.parca('titre', z, s, titre, RANSHIN, dongu=True)
    _isabet(T, 280); T.bitir()


# ================================================================ Daburu Kuropansā: iki beyaz-leylak panter, aralarında gerilen bağ, birlikte çarpınca patlar
def j_daburu_kuropansa():
    T = Teknik('daburu_kuropansa')
    T.parca('kos', np.arange(10) / 22., 10 / 22., lambda a, i, t: pars(a, i / 10., RS(i * 11 + 300)), IKIZ, dongu=True)
    z, s = kare15(10)
    def bag(a, i, t):                                            # gerçek boy +Y 0..4 dalgalı bağ (oyunda boya göre eşit ölçek)
        r = RS(i * 13 + 320); Y = np.linspace(0, 4, 9)
        P = [V3(.2 * math.sin(y * 2 + i) if 0 < y < 4 else 0, y, r.normal(0, .1) if 0 < y < 4 else 0) for y in Y]
        for j in range(8): simsek(a, P[j], P[j + 1], .03, r, 2, .15, .1, 1, bagli=True)
    T.parca('bag', z, s, bag, IKIZ, dongu=True)
    Z = [0, .033, .07, .12, .18, .26, .35]
    def patla(a, i, t):                                          # ikiz patlama: iki yandan kesişen kollar + yukarı taç (yer z -.9)
        r = RS(i * 29 + 340)
        if i == 6: return soluk(a, r)
        w = [.14, .18, .14, .1, .05, .02][i]
        for sx in (1, -1):
            for k in range(3): simsek(a, (sx * 1.2, r.normal(0, .5), r.uniform(-.4, .6)), (-sx * r.uniform(.8, 1.8), r.normal(0, .6), r.uniform(0, 1.4)), w * .6, r, 4, .2, .2, 1)
        for k in range(6): g = k * 1.05; el = r.uniform(.5, 1.3); simsek(a, (0, 0, 0), V3(math.cos(g) * math.cos(el), math.sin(g) * math.cos(el), math.sin(el)) * r.uniform(1.4, 2.6), w * .6, r, 4, .2, .25, 1)
        for k in range(5): g = r.uniform(0, 6.28); simsek(a, (0, 0, -.88), V3(math.cos(g), math.sin(g), 0) * r.uniform(1.2, 2) - [0, 0, .9], w * .4, r, 4, .2, .3, 1, tb=-.9)
    T.parca('patla', Z, .45, patla, IKIZ)
    dl = lichtenberg(2.4, 7, RS(5), adim=.16, nokta=280, ic=.26, kill=.2, don=.42)
    T.iz('iz', dl, 2.4, ('5A4A3E', '08080C'), 'C8B8FF', n=320, kalin=.1, kor_en=.3)
    _isabet(T, 360); T.bitir()


# ================================================================ Tenrai Chū: yere mühür halkası, gökte kara bulut, 40 m'den dev şimşek sütunu
def j_kaminarimon_tenrai():
    T = Teknik('kaminarimon_tenrai')
    z, s = kare15(8)
    def muhur(a, i, t):                                          # 3 m yarıçap yer halkası: çift çember + altı yönlü işaret kolları (yerde)
        r = RS(i * 7 + 400)
        for R in (3.0, 2.5):
            G = np.linspace(0, 2 * np.pi, 25)
            for j in range(24): simsek(a, (math.cos(G[j]) * R, math.sin(G[j]) * R, .04), (math.cos(G[j + 1]) * R, math.sin(G[j + 1]) * R, .04), .035, r, 1, .03, 0, 0)
        for k in range(6): g = k * 1.047 + i * .05; simsek(a, (math.cos(g) * .5, math.sin(g) * .5, .04), (math.cos(g) * 2.5, math.sin(g) * 2.5, .04), .03, r, 3, .1, 0, 0)
    T.parca('muhur', z, s, muhur, EMAG, dongu=True)
    z, s = kare15(8)
    def bulut(a, i, t):                                          # 12 m genişlikte kara bulut kapağı (tepede) + içinde çakan kollar
        r = RS(9)
        for k in range(22): g = r.uniform(0, 6.28); q = math.sqrt(r.uniform(0, 1)) * 5.5; yumru(a, V3(math.cos(g) * q, math.sin(g) * q, r.normal(0, .3)), r.uniform(1.2, 2.0), r, (1.3, 1.3, .5))
        r2 = RS(i * 13 + 420)
        for k in range(4): g = r2.uniform(0, 6.28); simsek(a, (math.cos(g) * 1.5, math.sin(g) * 1.5, -1), (math.cos(g + 1) * 5, math.sin(g + 1) * 5, -1.1), .08, r2, 4, .2, .2, 1)
    T.parca('bulut', z, s, bulut, BULUT, dongu=True)
    Z = [0, .033, .07, .12, .18, .26, .35, .45]
    def sutun(a, i, t):                                          # 40 m: kalın dört kollu demet (öz beyaz) + yere çarpınca yayılan kollar + kıvılcım
        r = RS(i * 31 + 440)
        if i == 7: return soluk(a, r)
        w = [.5, .7, .6, .45, .3, .16, .06][i]
        for k in range(4): simsek(a, (r.normal(0, .8), r.normal(0, .8), 40), (r.normal(0, .3), r.normal(0, .3), .05), w * r.uniform(.5, 1), r, 6, .08, 0, 0, tb=0.)
        for k in range(10): g = k * .628 + r.uniform(-.2, .2); simsek(a, (0, 0, .05), (math.cos(g) * r.uniform(3, 5.5), math.sin(g) * r.uniform(3, 5.5), 0), w * .25, r, 4, .2, .2, 1, tb=0.)
        for k in range(16 if i < 4 else 4): r2 = RS(k + 460); d = birim(r2.normal(0, 1, 3) + [0, 0, 1.2]); a.kivilcim(V3(0, 0, .5) + d * (.5 + 14 * t) - [0, 0, 6 * t * t], d, .35, .02)
    T.parca('sutun', Z, .55, sutun, EMAG)
    Z = [0, .05, .12, .2, .3, .42]
    T.parca('kesek', Z, .45, lambda a, i, t: moloz(a, t * 1.6, [(np.array([[1.2, 0], [0, 1.2], [-1.2, 0], [0, -1.2]]), np.ones(4), 0)], 18, 480, 1.4), TOPRAK)
    dl = lichtenberg(5.0, 10, RS(6), adim=.26, nokta=480, ic=.7, kill=.4, don=.42)
    T.iz('iz', dl, 5.0, ('8E6A44', '10181A'), 'FFE89A', n=512, kalin=.08, lekeler=[(0, 0, .3, 9)], kor_en=.36)
    _isabet(T, 500); T.bitir()


# ================================================================ Sandāgēto: iki elde çubuk, göğe bağ; hedef çevresine beş dev gök kapısı (şimşek sütunu)
def j_raiton_sandageto():
    T = Teknik('raiton_sandageto')
    T.parca('cubuk', [0], 1., lambda a, i, t: cubuk(a, .5, .028), AHSAP, dongu=True)
    z, s = kare15(10)
    def bag(a, i, t):                                            # çubuk ucundan göğe (+Z 0..30) titreyen ince akım + uçta düğüm
        r = RS(i * 11 + 520); Zs = np.linspace(0, 30, 11)
        for j in range(10): simsek(a, (r.normal(0, .3 * j / 10), r.normal(0, .3 * j / 10), Zs[j]), (r.normal(0, .3), r.normal(0, .3), Zs[j + 1]), .04, r, 2, .12, .1, 1, bagli=True)
    T.parca('bag', z, s, bag, EMAG, dongu=True)
    Z = [0, .033, .07, .12, .18, .26, .35]
    def kapi(a, i, t):                                           # gökten (30 m) inen kalın sütun (iki kol örülü) + yerde 4 m yayılan kollar
        r = RS(i * 23 + 540)
        if i == 6: return soluk(a, r)
        w = [.3, .42, .34, .24, .14, .06][i]
        for k in range(2): simsek(a, (r.normal(0, .4), r.normal(0, .4), 30), (0, 0, .05), w * (1 - .3 * k), r, 6, .08, 0, 0, tb=0.)
        for k in range(8): g = k * .785 + r.uniform(-.2, .2); simsek(a, (0, 0, .05), (math.cos(g) * r.uniform(2.5, 4), math.sin(g) * r.uniform(2.5, 4), 0), w * .25, r, 4, .2, .3, 1, tb=0.)
        for k in range(10 if i < 4 else 2): r2 = RS(k + 560); d = birim(r2.normal(0, 1, 3) + [0, 0, 1]); a.kivilcim(V3(0, 0, .3) + d * (.4 + 10 * t) - [0, 0, 5 * t * t], d, .25, .016)
    T.parca('kapi', Z, .42, kapi, EMAG)
    dl = lichtenberg(3.0, 8, RS(7), adim=.18, nokta=320, ic=.35, kill=.28, don=.42)
    T.iz('iz', dl, 3.0, ('8E6A44', '10181A'), 'FFE89A', n=384, kalin=.09, lekeler=[(0, 0, .3, 7)], kor_en=.34)
    _isabet(T, 580); T.bitir()


if __name__ == '__main__': calistir(globals())
