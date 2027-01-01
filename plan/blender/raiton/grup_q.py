"""Raiton, 2. tur dili: Hatake Shiden, Ikazuchi no Kiba, Shiden Kago, Kiri Ikazuchi, Raiden.  bash bl.sh grup_q.py -- id
Oyun kodu raiton_g16.gd (mekanik eski RaitonFXE/F ile aynı)."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from canli import *
from grup_b import _isabet, MAVI, TOPRAK, kare15, ZP
from grup_d import CELIK
from grup_n import kiba_kilic
RS = lambda k: np.random.default_rng(int(k) + 57001)
MOR = ('FFFFFF', 'EAD8FF', 'B080FF', '6A30C8', '1A0838')
LEYLAK = ('FFFFFF', 'F2E8FF', 'C8A8FF', '7848C8', '200C40')
KUROS = ('FFFFFF', 'D8E8FF', '8CA8E8', '3A4CA0', '0A0E28')
BULUT = ('8A94A8', '5C6478', '3A4052', '22262F', '0A0C10')     # fırtına bulutu / koyu sis: düz koyu bantlar, siyah kontur
RAIKIRI = ('FFFFFF', 'DDF0FF', '88C4FF', '3070C8', '08204A')
SIS = ('DCE2EA', 'B4BECC', '8C98AA', '5E6A7C', '2A303C')     # sis: açık gri-mavi düz bantlar (kaya gibi koyu değil)


def yumru(a, c, R, r, olc=(1, 1, .7), tonlar=(1, 2, 3), n=4, m=8):
    """opak bulut / sis yumrusu: bozulmuş küre, keskin üç ton + kontur"""
    V = [V3(0, 0, -1)]
    for i in range(1, n): f = np.pi * i / n - np.pi / 2; V += [V3(math.cos(f) * math.cos(g), math.cos(f) * math.sin(g), math.sin(f)) for g in np.linspace(0, 2 * np.pi, m, endpoint=False)]
    V.append(V3(0, 0, 1)); V = np.array(V) * (1 + r.normal(0, .1, (len(V), 1))) * R * olc + c
    F = [(0, 1 + (j + 1) % m, 1 + j) for j in range(m)]
    for i in range(n - 2):
        for j in range(m): q = 1 + i * m; F.append((q + j, q + (j + 1) % m, q + m + (j + 1) % m, q + m + j))
    t = len(V) - 1; q = 1 + (n - 2) * m; F += [(q + j, q + (j + 1) % m, t) for j in range(m)]
    a.kati(V, F, kon=.03, tonlar=tonlar, kop=.98)


# ================================================================ Hatake Shiden: dört mor telin örgüsü 30 m'ye uzanır, ucunda üç dişli çatal, kökten çözülür
def j_hatake_shiden():
    T = Teknik('hatake_shiden')
    z, s = kare15(10)
    def topla(a, i, t):                                          # avuçta toplanan mor kıvılcımlar: dışarıdan içe kıvrılan kısa kollar
        r = RS(i * 7 + 100)
        for k in range(7): d = birim(r.normal(0, 1, 3)); simsek(a, d * r.uniform(.45, .7), d * .06, .02, r, 3, .3, 0, 0)
        for k in range(3): d = birim(r.normal(0, 1, 3)); simsek(a, d * .03, birim(r.normal(0, 1, 3)) * .1, .03, r, 2, .3, 0, 0)
    T.parca('topla', z, s, topla, MOR, dongu=True)
    Z = [0, .033, .07, .12, .18, .25, .33, .42, .5]
    def orgu(a, i, t):                                           # gerçek boy +Y 0..30: beyaz-leylak düz öz + çevresinde burulan dört kırık mor tel; i>=3 kökten çözülür
        r = RS(i * 31 + 120)
        if i == 8: return soluk(a, r)
        bas = [0, 0, 0, 0, 6, 12, 18, 24][i]; w = [.05, .07, .07, .06, .05, .04, .03, .02][i]
        Y = np.linspace(bas, 30, int((30 - bas) / 1.2) + 2)
        for j in range(len(Y) - 1): simsek(a, (0, Y[j], 0), (0, Y[j + 1], 0), w * .5, r, 1, .02, 0, 0, bagli=True)
        for k in range(4):
            P = [V3(.22 * math.cos(y * .9 + k * 1.571), y, .22 * math.sin(y * .9 + k * 1.571)) for y in Y]
            for j in range(len(P) - 1): simsek(a, P[j], P[j + 1], w, r, 2, .06, .05, 1, bagli=True)
        for k in range(10 if i < 6 else 4):                      # yol boyu aşağı damlayan kıvılcım
            y = r.uniform(bas, 30); a.kivilcim(V3(r.normal(0, .2), y, -.3 - 2 * t * r.uniform(.3, 1)), (0, 0, -1), .18, .012)
    T.parca('orgu', Z, .55, orgu, MOR)
    Z = [0, .033, .07, .12, .18, .26, .35]
    def catal(a, i, t):                                          # uçta üç dişli sivri çatal (+Y) + küçük mor çakma
        r = RS(i * 17 + 140)
        if i == 6: return soluk(a, r)
        w = [.06, .09, .08, .06, .035, .015][i]
        for k in (-1, 0, 1): simsek(a, (0, 0, 0), (k * .55, 1.3 - abs(k) * .25, r.normal(0, .1)), w * (1.3 if k == 0 else 1), r, 3, .1, 0, 0)
        for k in range(5): d = birim(r.normal(0, 1, 3)); simsek(a, (0, 0, 0), d * r.uniform(.6, 1.2), w * .5, r, 3, .25, .2, 1)
    T.parca('catal', Z, .38, catal, LEYLAK)
    _isabet(T, 160); T.bitir()


# ================================================================ Raiton: Ikazuchi no Kiba: iki Kiba'dan göğe akım, kara buluttan diş gibi çatallı yıldırımlar
def j_kurosuki_ikazuchi_kiba():
    T = Teknik('kurosuki_ikazuchi_kiba')
    T.parca('kilic', [0], 1., lambda a, i, t: kiba_kilic(a, RS(1)), CELIK, dongu=True)
    z, s = kare15(10)
    def yuksel(a, i, t):                                         # namludan (+Z) 12 m göğe tırmanan dişli akım
        r = RS(i * 11 + 200); Zs = np.linspace(0, 12, 9)
        for j in range(8): simsek(a, (r.normal(0, .15 * j / 8), r.normal(0, .15 * j / 8), Zs[j]), (r.normal(0, .15), r.normal(0, .15), Zs[j + 1]), .06 * (1 - j / 12), r, 2, .15, .2, 1, bagli=True)
    T.parca('yuksel', z, s, yuksel, KUROS, dongu=True)
    z, s = kare15(8)
    def bulut(a, i, t):                                          # 12 m tepede yassı kara fırtına bulutu (8 m) + içinde çakan kollar
        r = RS(3)
        for k in range(16): g = r.uniform(0, 6.28); q = math.sqrt(r.uniform(0, 1)) * 3.4; yumru(a, V3(math.cos(g) * q, math.sin(g) * q, r.normal(0, .25)), r.uniform(.8, 1.4), r, (1.3, 1.3, .55))
        r2 = RS(i * 13 + 220)
        for k in range(3): g = r2.uniform(0, 6.28); simsek(a, (math.cos(g), math.sin(g), -.6), (math.cos(g + 1) * 3, math.sin(g + 1) * 3, -.7), .05, r2, 4, .2, .2, 1)
    T.parca('bulut', z, s, bulut, BULUT, dongu=True)
    Z = [0, .033, .07, .12, .18, .26, .35]
    def dis(a, i, t):                                            # buluttan (12 m) inen iki dişli yıldırım (Kiba'nın dişleri) + yere kollar
        r = RS(i * 23 + 240)
        if i == 6: return soluk(a, r)
        w = [.14, .2, .16, .11, .06, .025][i]
        for x in (-.5, .5): simsek(a, (x * 2, r.normal(0, .3), 12), (x * .6, 0, .05), w, r, 7, .12, .2, 1, tb=0.)
        for k in range(6): g = k * 1.05 + r.uniform(-.3, .3); simsek(a, (0, 0, .05), V3(math.cos(g), math.sin(g), 0) * r.uniform(1.2, 2.2), w * .4, r, 4, .2, .3, 1, tb=0.)
    T.parca('dis', Z, .4, dis, KUROS)
    dl = lichtenberg(2.2, 6, RS(4), adim=.16, nokta=240, ic=.28, kill=.22, don=.42)
    T.iz('iz', dl, 2.2, ('8E6A44', '10181A'), 'C8DCFF', n=288, kalin=.09, lekeler=[(0, 0, .3, 7)], kor_en=.34)
    _isabet(T, 260); T.bitir()


# ================================================================ Shiden Kago: dört köşeye gökten yıldırım, aralarında gerilen bağlar, kapanan kafes
def j_shiden_kago():
    T = Teknik('shiden_kago')
    K = [V3(math.cos(k * np.pi / 2 + np.pi / 4) * 1.6, math.sin(k * np.pi / 2 + np.pi / 4) * 1.6, 0) for k in range(4)]
    Z = [0, .033, .07, .12, .18, .26]
    def in_(a, i, t):                                            # dört köşeye 14 m'den inen kalın kollar
        r = RS(i * 7 + 300)
        if i == 5: return soluk(a, r)
        w = [.12, .16, .12, .08, .04][i]
        for p in K: simsek(a, p + [r.normal(0, .4), r.normal(0, .4), 14], p + [0, 0, .05], w, r, 7, .1, .15, 1, tb=0.)
    T.parca('in', Z, .3, in_, MOR)
    z, s = kare15(12)
    def kafes(a, i, t):                                          # 2.8 m dört direk + üç kat çevre bağları + tavanda çaprazlar
        r = RS(i * 11 + 320)
        for p in K:
            for j in range(4): simsek(a, p + [0, 0, j * .7], p + [r.normal(0, .05), r.normal(0, .05), (j + 1) * .7], .05, r, 2, .1, .1, 1, bagli=True)
        for h in (.5, 1.4, 2.3):
            for k in range(4): simsek(a, K[k] + [0, 0, h + r.normal(0, .1)], K[(k + 1) % 4] + [0, 0, h + r.normal(0, .1)], .028, r, 4, .12, .1, 1)
        for k in range(2): simsek(a, K[k] + [0, 0, 2.8], K[k + 2] + [0, 0, 2.8], .03, r, 4, .12, .1, 1)
    T.parca('kafes', z, s, kafes, MOR, dongu=True)
    Z = [0, .033, .07, .12, .18, .26, .35]
    def kapan(a, i, t):                                          # tavandan merkeze inen kalın kol + yere yayılan halka kollar
        r = RS(i * 29 + 340)
        if i == 6: return soluk(a, r)
        w = [.12, .17, .13, .09, .05, .02][i]
        govde(a, (0, 0, 2.9), (0, 0, .9), w, r, .16, .3)
        for k in range(8): g = k * .785 + r.uniform(-.2, .2); simsek(a, (0, 0, .05), (math.cos(g) * 2.4, math.sin(g) * 2.4, 0), w * .4, r, 4, .2, .3, 1, tb=0.)
        for k in range(10 if i < 4 else 2): r2 = RS(k + 360); d = birim(r2.normal(0, 1, 3) + [0, 0, .5]); a.kivilcim(V3(0, 0, 1) + d * (.3 + 6 * t), d, .16, .012)
    T.parca('kapan', Z, .4, kapan, MOR)
    dl = lichtenberg(2.4, 8, RS(6), adim=.16, nokta=260, ic=.3, kill=.22, don=.42)
    T.iz('iz', dl, 2.4, ('8E6A44', '10181A'), 'C8A0FF', n=320, kalin=.09, lekeler=[(math.cos(k * 1.571 + .785) * .66, math.sin(k * 1.571 + .785) * .66, .1, 5) for k in range(4)], kor_en=.34)
    _isabet(T, 380); T.bitir()


# ================================================================ Kiri Ikazuchi: koyu sis yere çöker, içinde rastgele yıldırım iner
def j_kiri_ikazuchi():
    T = Teknik('kiri_ikazuchi')
    z, s = kare15(6)
    def sis(a, i, t):                                            # 6 m yarıçap: yere yakın kabarık sis kümeleri (her küme üst üste binen yuvarlak puflar), aralarda boşluk
        r = RS(5)
        for k in range(22):
            g = r.uniform(0, 6.28); q = 6 * math.sqrt(r.uniform(.02, 1)); ph = r.uniform(0, 6.28); e = 1 + .08 * math.sin(i / 6 * 6.28 + ph)
            c0 = V3(math.cos(g) * q + .2 * math.sin(i + ph), math.sin(g) * q, 0)
            for j in range(4):
                u = j / 3; yumru(a, c0 + [r.normal(0, .45), r.normal(0, .45), .35 + u * r.uniform(.4, 1.1)], r.uniform(.45, .7) * (1 - .3 * u) * e, r, (1.25, 1.25, .8), (0, 1, 2), 6, 12)
    T.parca('sis', z, s, sis, SIS, dongu=True)
    Z = [0, .04, .1, .18, .28, .4]
    T.parca('dogus', Z, .5, lambda a, i, t: [yumru(a, V3(math.cos(k * .524) * 6 * (i + 1) / 6, math.sin(k * .524) * 6 * (i + 1) / 6, .4), .9 * (1 - i / 7), RS(k), (1.3, 1.3, .8), (0, 1, 2), 6, 12) for k in range(12)] if i < 5 else soluk(a, RS(1)), SIS)
    Z = [0, .033, .07, .12, .18, .26]
    def in_(a, i, t):                                            # sisin üstünden (5 m) kişiye inen yıldırım + sise yayılan yatay kollar
        r = RS(i * 23 + 400)
        if i == 5: return soluk(a, r)
        w = [.1, .14, .1, .06, .03][i]
        govde(a, (r.normal(0, .3), r.normal(0, .3), 5), (0, 0, 0), w, r, .14, .25)
        for k in range(5): g = r.uniform(0, 6.28); simsek(a, (0, 0, .2), (math.cos(g) * 2.2, math.sin(g) * 2.2, r.uniform(-.8, .6)), w * .4, r, 4, .2, .2, 1)
    T.parca('in', Z, .3, in_, KUROS)
    z, s = kare15(4)
    def cak(a, i, t):                                            # sisin içinde yanıp sönen kısa çakma (boşa çatırdama)
        r = RS(i * 13 + 420)
        for k in range(3): d = birim(V3(r.normal(0, 1), r.normal(0, 1), r.normal(0, .3))); simsek(a, (0, 0, 0), d * r.uniform(.8, 1.6), .035, r, 3, .25, .2, 1)
    T.parca('cak', z, s, cak, KUROS)
    _isabet(T, 440); T.bitir()


# ================================================================ Raiden: Raikiri taşıyan iki beden arasında gerilen şimşek ipi
def j_raiden():
    T = Teknik('raiden')
    z, s = kare15(12)
    def el(a, i, t):                                             # avuçta Raikiri düğümü + dışa sık kollar
        r = RS(i * 11 + 500)
        for k in range(6): d = birim(r.normal(0, 1, 3)); simsek(a, d * .05, birim(r.normal(0, 1, 3)) * .16, .04, r, 2, .3, 0, 0)
        for k in range(8): d = birim(r.normal(0, 1, 3)); simsek(a, d * .12, d * r.uniform(.3, .55), .02, r, 3, .3, .25, 1)
    T.parca('el', z, s, el, RAIKIRI, dongu=True)
    z, s = kare15(10)
    def ip(a, i, t):                                             # gerçek boy +Y 0..4 kırık ip (oyunda boya göre eşit ölçek), çevresinde kısa çatlaklar
        r = RS(i * 13 + 520); Y = np.linspace(0, 4, 9)
        P = [V3(r.normal(0, .12) if 0 < y < 4 else 0, y, r.normal(0, .12) if 0 < y < 4 else 0) for y in Y]
        for j in range(8): simsek(a, P[j], P[j + 1], .035, r, 2, .15, .1, 1, bagli=True)
        for k in range(6): j = int(r.integers(1, 8)); d = birim(V3(r.normal(0, 1), r.normal(0, .3), r.normal(0, 1))); simsek(a, P[j], P[j] + d * r.uniform(.2, .45), .018, r, 2, .3, .2, 1)
    T.parca('ip', z, s, ip, RAIKIRI, dongu=True)
    Z = [0, .033, .07, .12, .18, .26, .35]
    def sar(a, i, t):                                            # hedefin gövdesine sarılan sarmal ip (boy 2 m) + dışa kıllar
        r = RS(i * 17 + 540)
        if i == 6: return soluk(a, r)
        w = [.05, .06, .05, .04, .03, .015][i]
        P = [V3(.4 * math.cos(u * 18), .4 * math.sin(u * 18), .2 + 1.6 * u) for u in np.linspace(0, 1, 28)]
        for j in range(27): simsek(a, P[j], P[j + 1], w, r, 1, .05, .05, 1, bagli=True)
        for k in range(8): j = int(r.integers(0, 28)); d = birim(V3(P[j][0], P[j][1], 0)); simsek(a, P[j], P[j] + d * r.uniform(.3, .6), .015, r, 2, .3, .2, 1)
    T.parca('sar', Z, .4, sar, RAIKIRI)
    _isabet(T, 560); T.bitir()


if __name__ == '__main__': calistir(globals())
