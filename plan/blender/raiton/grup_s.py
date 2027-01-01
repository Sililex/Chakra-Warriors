"""Raiton, 2. tur dili: Kamui Raikiri, Raikiri, Raikiri: Sōraishin, Jigokuzuki: Ippon Nukite, Kirin.  bash bl.sh grup_s.py -- id
Oyun kodu raiton_g18.gd (mekanik eski RaitonFXF / LightningFX ile aynı)."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from canli import *
from grup_b import _isabet, MAVI, TOPRAK, kare15, ZP
from grup_q import yumru
from grup_r import ejder
RS = lambda k: np.random.default_rng(int(k) + 59001)
KAKA = ('FFFFFF', 'E8F6FF', '9CD4FF', '3C84E0', '08204E')         # Raikiri: beyaz öz, açık mavi
KAMUI = ('F4F4FF', '9890B8', '3A3450', '18141E', '000000')        # Kamui Raikiri: kara şimşek, beyaz kıl öz
NUKITE = ('FFFFFF', 'FFF8D8', 'FFE088', 'C89020', '2A1404')       # Ippon Nukite: altın-beyaz sıkışmış iğne
FIRTINA = ('6A7488', '4A5266', '30364A', '1C2030', '06080E')       # Kirin bulutu: koyu fırtına


def _raikiri_el(T, ad, tohum, s, renk):
    z, s_ = kare15(12)
    def f(a, i, t):                                              # avuçta beyaz öz + çevresinde uzun, kuş kanadı gibi geriye yatan kollar + yere kaçan kol
        r = RS(i * 11 + tohum)
        for k in range(6): d = birim(r.normal(0, 1, 3)); simsek(a, d * .05 * s, birim(r.normal(0, 1, 3)) * .17 * s, .045, r, 2, .3, 0, 0)
        for k in range(10): d = birim(r.normal(0, 1, 3) + [0, -.8, 0]); simsek(a, d * .13 * s, d * r.uniform(.45, .8) * s, .022, r, 3, .3, .25, 1)
        simsek(a, (0, 0, 0), (r.normal(0, .3), r.normal(0, .3), -1.1), .022, r, 5, .25, .3, 1)
    T.parca(ad, z, s_, f, renk, dongu=True)


# ================================================================ Kamui Raikiri: kara Kamui şimşeği, elde girdap, delip geçen kara diken
def j_kamui_raikiri():
    T = Teknik('kamui_raikiri')
    _raikiri_el(T, 'el', 100, 1.1, KAMUI)
    z, s = kare15(10)
    def girdap(a, i, t):                                         # avuç önünde (+Y yüze dönük) üç kollu kara sarmal, kollar dönerek merkeze çekilir
        r = RS(i * 7 + 120)
        for k in range(3):
            P = [V3(.45 * u * math.cos(k * 2.094 + i * .6 + u * 3.5), 0, .45 * u * math.sin(k * 2.094 + i * .6 + u * 3.5)) for u in np.linspace(.05, 1, 8)]
            for j in range(7): simsek(a, P[j], P[j + 1], .04 * (1 - j / 9), r, 1, .05, 0, 0, bagli=True)
    T.parca('girdap', z, s, girdap, KAMUI, dongu=True)
    Z = [0, .033, .07, .12, .18, .26, .35]
    def delis(a, i, t):                                          # +Y: 6 m kara diken + yedi kara dal yelpaze
        r = RS(i * 23 + 140)
        if i == 6: return soluk(a, r)
        w = [.14, .2, .16, .11, .06, .025][i]
        simsek(a, (0, -.4, 0), (0, 6, 0), w, r, 5, .08, .1, 1)
        for k in range(7): d = birim(V3(r.normal(0, .7), .9, r.normal(0, .7))); simsek(a, (0, 0, 0), d * r.uniform(1.5, 3.2), w * .5, r, 4, .2, .25, 1)
    T.parca('delis', Z, .4, delis, KAMUI)
    _isabet(T, 160); T.bitir()


# ================================================================ Raikiri: elde yoğun Raikiri, koşarken yerde oluk, değince ikiye yaran çakma
def j_raikiri():
    T = Teknik('raikiri')
    _raikiri_el(T, 'el', 200, 1.25, KAKA)
    z, s = kare15(8)
    def yer(a, i, t):                                            # hazırlıkta ayak dibinde sürünen kollar (merkez ayak)
        r = RS(i * 11 + 220)
        for k in range(4): g = r.uniform(0, 6.28); simsek(a, (math.cos(g) * .2, math.sin(g) * .2, .05), (math.cos(g) * 1.3, math.sin(g) * 1.3, .05), .03, r, 4, .25, .3, 1, tb=0.)
    T.parca('yer', z, s, yer, KAKA, dongu=True)
    Z = [0, .033, .07, .12, .18, .26, .35, .45]
    def yar(a, i, t):                                            # değme: dikey yarık çakma (yukarı+aşağı 2 m) + arkaya fışkıran kalın kollar + yana kıl
        r = RS(i * 31 + 240)
        if i == 7: return soluk(a, r)
        w = [.16, .22, .18, .13, .08, .04, .015][i]
        simsek(a, (0, .2, -2), (0, .2, 2), w * .8, r, 6, .08, .1, 1)
        for k in range(6): d = birim(V3(r.normal(0, .45), 1.3, r.normal(0, .45))); simsek(a, (0, 0, 0), d * r.uniform(2, 4), w * r.uniform(.5, .9), r, 5, .15, .2, 1)
        for k in range(14 if i < 4 else 3): r2 = RS(k + 260); d = birim(V3(r2.normal(0, .6), 1, r2.normal(0, .6))); a.kivilcim(d * (.3 + 11 * t), d, .22, .014)
    T.parca('yar', Z, .5, yar, KAKA)
    dl = [(np.c_[RS(5).normal(0, .03, 16), np.linspace(-1, 1, 16)], np.linspace(.5, .9, 16), 0)]
    T.iz('oluk_iz', dl, 1.0, ('5A4A3E', '08080C'), 'B9DCFF', n=256, kalin=.08, kor_en=.3)
    dl2 = lichtenberg(2.4, 7, RS(6), adim=.16, nokta=280, ic=.26, kill=.22, don=.42)
    T.iz('iz', dl2, 2.4, ('8E6A44', '10181A'), 'B9DCFF', n=320, kalin=.1, kor_en=.32)
    _isabet(T, 280); T.bitir()


# ================================================================ Raikiri: Sōraishin: topraktan çıkış, iki ele bölünen Raikiri, havada zikzak, tepeden çakış
def j_raikiri_soraishin():
    T = Teknik('raikiri_soraishin')
    _raikiri_el(T, 'el', 300, .8, KAKA)
    Z = [0, .04, .09, .15, .22, .3, .4]
    T.parca('toprak', Z, .45, lambda a, i, t: moloz(a, t * 1.5, [(np.array([[.6, 0], [0, .6], [-.6, 0], [0, -.6]]), np.ones(4), 0)], 14, 320, 1.2), TOPRAK)
    z, s = kare15(6)
    def cizgi(a, i, t):                                          # +Y 0..1 düz sert ışık çizgisi (boyuna gerilir; düz olduğu için yassılmaz) + yanında ince ikiz
        r = RS(i * 7 + 340)
        simsek(a, (0, 0, 0), (0, 1, 0), .06, r, 1, 0, 0, 0)
        simsek(a, (.05, 0, .03), (-.04, 1, -.03), .022, r, 1, 0, 0, 0)
    T.parca('cizgi', z, s, cizgi, KAKA)
    Z = [0, .033, .07, .12, .18, .26]
    def vur(a, i, t):                                            # havadaki her geçişte küçük çakma
        r = RS(i * 13 + 360)
        if i == 5: return soluk(a, r)
        w = [.06, .09, .06, .035, .015][i]
        for k in range(5): d = birim(r.normal(0, 1, 3)); simsek(a, (0, 0, 0), d * r.uniform(.5, 1.1), w, r, 3, .25, .2, 1)
    T.parca('vur', Z, .3, vur, KAKA)
    Z = [0, .033, .07, .12, .18, .26, .35]
    def cak(a, i, t):                                            # tepeden (3.5 m) yere kalın dikey kol + yere kırık yarık kolları
        r = RS(i * 29 + 380)
        if i == 6: return soluk(a, r)
        w = [.14, .2, .16, .11, .06, .025][i]
        simsek(a, (r.normal(0, .1), r.normal(0, .1), 3.5), (0, 0, .05), w, r, 5, .1, .15, 1, tb=0.)
        for k in range(6): g = k * 1.05 + r.uniform(-.3, .3); simsek(a, (0, 0, .05), (math.cos(g) * r.uniform(1.5, 3.5), math.sin(g) * r.uniform(1.5, 3.5), 0), w * .4, r, 5, .2, .3, 1, tb=0.)
    T.parca('cak', Z, .4, cak, KAKA)
    dl = lichtenberg(2.4, 6, RS(7), adim=.16, nokta=260, ic=.26, kill=.22, don=.42)
    T.iz('iz', dl, 2.4, ('8E6A44', '10181A'), 'B9DCFF', n=320, kalin=.1, lekeler=[(0, 0, .3, 7)], kor_en=.34)
    _isabet(T, 400); T.bitir()


# ================================================================ Jigokuzuki: Ippon Nukite: tüm chakra tek parmak ucunda, iğne gibi delip geçer
def j_jigokuzuki_ippon_nukite():
    T = Teknik('jigokuzuki_ippon_nukite')
    z, s = kare15(10)
    def topla(a, i, t):                                          # parmak ucuna çevreden çekilen kollar (dıştan içe) + uçta sıkı düğüm
        r = RS(i * 11 + 500)
        for k in range(8): d = birim(r.normal(0, 1, 3)); simsek(a, d * r.uniform(.6, 1.1), d * .04, .018, r, 3, .3, 0, 0)
        for k in range(3): simsek(a, birim(r.normal(0, 1, 3)) * .025, birim(r.normal(0, 1, 3)) * .06, .03, r, 1, 0, 0, 0)
    T.parca('topla', z, s, topla, NUKITE, dongu=True)
    z, s = kare15(6)
    def igne(a, i, t):                                           # el önünde (+Y) iğne: dar uzun hale (-1.4..0.9) + ince öz; koşarken
        r = RS(i * 7 + 520)
        simsek(a, (0, -1.4, 0), (0, .9, 0), .06, r, 3, .04, 0, 0)
        simsek(a, (0, -.3, 0), (0, 1.15, 0), .022, r, 2, .015, 0, 0)
    T.parca('igne', z, s, igne, NUKITE, dongu=True)
    Z = [0, .033, .07, .12, .18, .26, .35]
    def delis(a, i, t):                                          # hedefin içinden arkaya 7 m dümdüz ince mızrak + arkadan dar koni kıvılcım
        r = RS(i * 17 + 540)
        if i == 6: return soluk(a, r)
        w = [.06, .08, .07, .05, .03, .015][i]
        simsek(a, (0, -.5, 0), (0, 7, 0), w, r, 2, .02, 0, 0)
        for k in range(5): d = birim(V3(r.normal(0, .18), 1, r.normal(0, .18))); simsek(a, (0, .3, 0), V3(0, .3, 0) + d * r.uniform(1.2, 2.5), w * .5, r, 3, .1, .1, 1)
        for k in range(14 if i < 4 else 3): r2 = RS(k + 560); d = birim(V3(r2.normal(0, .25), 1, r2.normal(0, .25))); a.kivilcim(V3(0, .5, 0) + d * (.3 + 12 * t), d, .25, .012)
    T.parca('delis', Z, .42, delis, NUKITE)
    _isabet(T, 580); T.bitir()


# ================================================================ Kirin: fırtına bulutu toplanır, içinden dev şimşek ejderi iner
TP = 2 * math.pi
KIRIN = ('FFFFFF', 'B4F6FF', '5ED8F2', '2A8CB8', '0A2C48')        # Kirin (ref Kirin.png): beyaz çizgi, camgöbeği gövde
BULUT = ('8E9EC8', '6A7CAC', '4C5C8C', '34406A', '161C34')        # fırtına tavanı: gri-lacivert, altı koyu
DAMAR = ('FFFFFF', 'E4F0FF', 'B8CCE8', '7A90B8', '2A3858')


def kirin_bas(a, i, r):
    """Kirin (refs/kirin/Kirin.png): cepheden bakan dev canavar başı (14 m en). Yüz +Y'ye bakar. Dolu camgöbeği yüz plakası + beyaz şimşek çizgileri:
    sivri dişli açık çene, tek göz, kaş sırtı, yukarı fışkıran yele dikenleri, yanlara açılıp aşağı kıvrılan iki uzun kol, arkada kırık gövde dış çizgisi."""
    w = .5
    def cz(P, ww=w, k=.12, n=3): P = np.asarray(P, float); [simsek(a, P[j], P[j + 1], ww, r, n, k, .05, 1, bagli=True) for j in range(len(P) - 1)]
    yuz = np.array([(-4.2, 0, 0), (-3.6, .3, 2.4), (-1.5, .5, 3.6), (1.5, .5, 3.6), (3.6, .3, 2.4), (4.2, 0, 0), (3.4, .4, -1.8), (1.2, .8, -4.4), (-1.2, .8, -4.4), (-3.4, .4, -1.8)])
    cz(list(yuz) + [yuz[0]], .2, .1, 3)                                                   # yüz dış çizgisi (dolu blok yok: ref'te yüz parlayan çizgilerden)
    ust = [(-4.2, .9, .2)]; alt = [(-3.6, .9, -1.0)]
    for k in range(9):                                                                    # üst çene + aşağı sarkan dişler
        x0 = -4.2 + k * 1.05; ust += [(x0 + .5, .95, -1.0 - .4 * (k % 2)), (x0 + 1.05, .9, .2)]
    for k in range(7):                                                                    # alt çene + yukarı dişler (U)
        x0 = -3.6 + k * 1.03; z = -1.0 - 3.2 * math.sin(math.pi * (k + .5) / 7); alt += [(x0 + .5, 1.0, z + 1.1), (x0 + 1.03, 1.0, -1.0 - 3.2 * math.sin(math.pi * (k + 1) / 7))]
    cz(ust, .17, .05, 2); cz(alt, .17, .05, 2)
    for s in (1, -1):
        cz([(s * 4.2, .6, .2), (s * 3.8, .5, 1.6), (s * 2.8, .7, 2.2), (s * 1.2, .8, 2.9), (s * .2, .8, 2.6)], .2)          # kaş sırtı
        cz([(s * 2.6, .9, .6), (s * 3.4, .7, 1.4), (s * 3.0, .9, 1.9)], .1)                                               # burun kıvrımı
        cz([(s * 4.2, .2, .0), (s * 7.5, -.6, 1.2), (s * 10.5, -1.2, 2.6), (s * 11.5, -1.4, .0), (s * 10.6, -1.0, -4.0), (s * 9.4, -.6, -5.2), (s * 10.2, -.4, -6.0)], .26, .15, 4)   # kol
        cz([(s * 10.6, -1.0, -4.0), (s * 11.8, -.8, -5.4)], .12, .2)
        cz([(s * 4.5, -1.2, 2.5), (s * 7.0, -2.2, 6.2), (s * 9.2, -2.6, 5.6), (s * 10.8, -2.4, 8.4)], .18, .15, 4)        # gövde dış çizgisi
    gz = (1.6, .95, 1.7)                                                                  # göz: dolu beyaz badem + koyu bebek
    E = np.array([(1.0, .95, 1.7), (1.6, 1.0, 2.05), (2.3, .95, 1.75), (1.6, 1.0, 1.4)]); a.kati(np.vstack([E, [(1.6, 1.25, 1.72)]]), [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)], kon=.08, tonlar=(0, 0, 0))
    a.kati(np.array([(1.55, 1.3, 1.6), (1.75, 1.3, 1.6), (1.75, 1.3, 1.95), (1.55, 1.3, 1.95), (1.65, 1.45, 1.78)]), [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)], kon=.03, tonlar=(4, 4, 4))
    for k in range(11):                                                                   # yele: yukarı fışkıran kırık dikenler
        x = -5 + k; h = 7 + 3.5 * math.sin(math.pi * k / 10) + r.uniform(-.8, .8)
        simsek(a, (x * .8, -.4, 3.4), (x * 1.15 + r.uniform(-.6, .6), -1.6 - .3 * abs(x), 3.4 + h), .22 - .01 * abs(x), r, 5, .22, .25, 1)
    for k in range(6):                                                                    # yeleyi saran kısa kırık çizgiler
        x = r.uniform(-4, 4); simsek(a, (x, -.6, 4.5), (x + r.uniform(-2, 2), -1.2, 6.5), .09, r, 3, .3, .2, 1)


def j_kirin():
    T = Teknik('kirin')
    def bulut(a, i, t):                                          # ref Kirin.png: tek parça dönen fırtına tavanı (95 m), üç sarmal kol bandı, ortada koyu göz; kenar ufka iner
        don = i / 12 * .25; NR, NS = 34, 120
        rr = np.linspace(0, 1, NR) ** 1.3; gg = np.linspace(0, TP, NS, endpoint=False)
        V = []
        for u in rr:
            for g in gg:
                R = 4 + 91 * u; z = -16 * u ** 1.6 + 1.6 * math.sin(g * 5 + u * 9) * u + .9 * math.sin(g * 11 - u * 14)
                V.append((math.cos(g) * R, math.sin(g) * R, z))
        V = np.array(V); B = {1: [], 2: [], 3: []}
        for j in range(NR - 1):
            for k in range(NS):
                q = [j * NS + k, j * NS + (k + 1) % NS, (j + 1) * NS + (k + 1) % NS, (j + 1) * NS + k]
                sp = (gg[k] * 3 / TP - rr[j] * 2.6 + don * 3) % 1     # sarmal kol: açıyla dönen, yarıçapla kıvrılan bant
                b = 1 if sp < .34 else 2 if sp < .7 else 3
                if rr[j] < .06: b = 3                                  # göz
                B[b].append(q)
        Vd = np.vstack([V, np.tile([0, 0, 60.], (len(V) + 50, 1))])      # ağırlık merkezi tavanın üstünde: yüzler aşağı (izleyene) bakar
        for b, F in B.items(): a.kati(Vd, F, kon=0, tonlar=(b, b, b), kontur=False)
    T.parca('bulut', [k / 12 for k in range(12)], 1.0, bulut, BULUT, dongu=True)
    def damar(a, i, t):                                          # bulutun altında yayılan beyaz damar şimşekler (her karede yeniden)
        r = RS(i * 17 + 300)
        for k in range(16):
            g = r.uniform(0, TP); q = r.uniform(8, 30); g2 = g + r.uniform(-.8, .8); q2 = q + r.uniform(10, 22)
            simsek(a, (math.cos(g) * q, math.sin(g) * q, -2.4), (math.cos(g2) * q2, math.sin(g2) * q2, -2.0), .22, r, 4, .22, .3, 1)
    T.parca('damar', [k / 15 for k in range(8)], 8 / 15, damar, DAMAR, dongu=True)
    T.parca('ejder', [k / 15 for k in range(6)], 6 / 15, lambda a, i, t: kirin_bas(a, i, RS(i * 13 + 620)), KIRIN, dongu=True)
    Z = [0, .03, .06, .1, .15, .21, .28, .36, .45, .55, .66, .78]
    def carp(a, i, t):                                           # ref Kirin2.png: gökten yere kalın ışık sütunu + çevresinde yatay halkalar + yere yayılan kollar
        r = RS(i * 31 + 640)
        R = 4.2 * ss(0, .06, t) * (1 - ss(.35, .75, t)) + .02
        if R > .05:
            P = np.array([[0, 0, 40 - 40 * ss(0, .05, t)], [0, 0, 20], [0, 0, .0]])
            a.ark(P, [R * .8, R, R * 1.15], kop=.5, kat=4, sivri=(0, 0), yan=14, nab=0, oz=.62, kon=.07)
        for j, (z0, R0) in enumerate(((7, 6), (13, 9), (3, 11))):     # yatay halkalar
            u = ss(.03 + .04 * j, .35 + .04 * j, t); son = ss(.4, .75, t)
            if u <= 0 or son > .97: continue
            g = np.linspace(0, TP, 40); Rr = R0 * (.4 + .9 * u)
            a.ark(np.stack([np.cos(g) * Rr, np.sin(g) * Rr, np.full(40, z0)], 1), .28 * (1 - son) + .01, kop=.5, kat=3, sivri=(0, 0), yan=4, nab=0)
        if t < .5:
            for k in range(16): g = k * .393 + r.uniform(-.15, .15); q = r.uniform(10, 18) * ss(0, .15, t); simsek(a, (0, 0, .2), (math.cos(g) * q, math.sin(g) * q, 0), .35, r, 5, .15, .2, 1, tb=0.)
        if a.n == 0: soluk(a, r)
    T.parca('carp', Z, .9, carp, KIRIN)
    Z = [0, .05, .12, .2, .3, .42, .55]
    T.parca('kesek', Z, .6, lambda a, i, t: moloz(a, t * 1.4, [(np.array([[3.5, 0], [0, 3.5], [-3.5, 0], [0, -3.5]]), np.ones(4), 0)], 34, 680, 3.5), TOPRAK)
    dl = lichtenberg(11.0, 16, RS(8), adim=.45, nokta=700, ic=1.6, kill=.8, don=.42)
    T.iz('iz', dl, 11.0, ('6E5236', '0C1418'), '9CF0FF', n=768, kalin=.09, lekeler=[(0, 0, .55, 13)], kor_en=.5)
    _isabet(T, 700); T.bitir()


if __name__ == '__main__': calistir(globals())
