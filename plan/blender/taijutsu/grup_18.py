"""Taijutsu grup 18: Tarenken, Tarenkyaku, Naruto Ittai Rendan, Sōtenkyaku, Kagenade.
bash bl.sh grup_18.py -- id   Oyun kodu godot/scripts/combat/fx/taijutsu_g18.gd. Kaynaklar refs/<id>/0.png.
"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from tai import *

TEN = ('FFF4EC', 'F0D4C0', 'D8AE98', '9A7064', '2A1A16')            # ref tarenken: koldan fışkıran ek kol (ten)
PACA = ('D8D0E0', 'A898B8', '6A5A7E', '3A3048', '100C16')            # ref tarenkyaku: ek bacak (koyu mor-gri kumaş)
SOK = ('FFFFFF', 'FFF8EE', 'E8DCC8', '9A8A74', '1C1812')
KURAMA = ('FFFFFF', 'FFF8C8', 'FFC838', 'F07810', '3A1404')          # ref ittai: Kurama örtüsü, sarı-turuncu
POF = ('FFFFFF', 'EEF0F6', 'C4C8D6', '8288A0', '1A1C28')
TSUNADE = ('FFFFFF', 'FFF0F4', 'FFB8D0', 'D05888', '300A18')         # Sōtenkyaku: topuktaki pembe-ak chakra
ZIRH = ('F4FCFF', 'C8E4FF', '7AACF0', '3A64C0', '0A1838')            # ref: kırılan mavi zırh parçaları
UCKUY = ('B0B4B8', '80848A', '585C62', '34363A', '101114')           # ref kagenade: koyu gri dikenli kabuk
CATIR = ('FFFFFF', 'FFFFFF', 'E8ECEC', '8A9090', '141818')           # ref: ak kırık çarpma çatırtısı
TOZ = ('D8B888', 'A8845A', '7A5A3A', '4E3824', '1A120C')


def uzuv(a, A, B, w0, w1, r, ton=(1, 2, 3), yumruk=None):
    """kalın konik uzuv (ön kol / baldır) + uçta yumruk ya da ayak"""
    A = np.asarray(A, float); B = np.asarray(B, float); M = A + (B - A) * .55
    a.ark(np.array([A, (A + M) / 2, M]), [w0 * 1.35, w0 * 1.3, w0 * 1.2], .5, oz=.2, kon=0, kat=3, nab=0, sivri=(0, 0), yan=14, ton=2)   # kol / paça kumaşı (ref: Ukon'un kolu)
    a.ark(np.array([M, (M + B) / 2, B]), [w0, (w0 + w1) / 2, w1], .5, oz=.2, kon=0, kat=3, nab=0, sivri=(0, 0), yan=14, ton=ton[0])
    if yumruk == 'el': top(a, B, w1 * 1.6, r, olc=(1, 1.2, .9), ton=ton, n=8, m=14, kon=0)
    if yumruk == 'ayak': top(a, B + V3(0, 0, -.06), w1 * 1.5, r, olc=(1, 1.8, .7), ton=ton, n=8, m=14, kon=0)


# ================================================================ Tarenken: ön koldan iki ek kol fışkırır (ref), üç yumruk aynı anda
def j_tarenken():
    T = Teknik('tarenken')
    z, s = kare(4, 20)
    def kollar(a, i, t):                                         # önkol kemiğine bağlı (kemik ekseni −Y): üstte ve altta ek ön kol + yumruk; ilk karelerde fışkırır
        r = RS(1); u = min(1, (i + 1) / 2)
        for sz, sx in ((.16, .1), (-.14, -.08)):
            uzuv(a, V3(sx * .5, -.05, sz * .5), V3(sx, -(.1 + .32 * u), sz), .055, .045, r, yumruk='el')
    T.parca('kollar', z, s, kollar, TEN)
    z, s = kare(6, 20)
    def darbe(a, i, t):                                          # üç yumruk izi: üçgen dizilmiş üç ak yıldız + ortak halka
        r = RS(10)
        if i == 5: return soluk(a, r)
        b = [.6, 1, .8, .5, .25][i]
        for k, (x, z_) in enumerate(((0, 0), (-.4, .35), (.4, -.3))): yildiz(a, (x, 0, z_), .7 * b, 8, RS(11 + k), .1, .22, (0, 1, 2))
        halka(a, (0, .3, 0), (0, 1, 0), .7 + i * .35, .2 * b, .04, r, 18, .15, (1, 2, 3))
    T.parca('darbe', z, s, darbe, SOK)
    T.bitir()


# ================================================================ Tarenkyaku: baldırdan iki ek bacak (ref), art arda üç tekme
def j_tarenkyaku():
    T = Teknik('tarenkyaku')
    z, s = kare(4, 20)
    def bacaklar(a, i, t):                                       # baldır kemiğine bağlı (−Y): iki yana açılan ek baldır + ayak
        r = RS(1); u = min(1, (i + 1) / 2)
        for sx in (-1, 1): uzuv(a, V3(sx * .05, -.05, 0), V3(sx * .2, -(.15 + .3 * u), .05), .07, .055, r, yumruk='ayak')
    T.parca('bacaklar', z, s, bacaklar, PACA)
    z, s = kare(5, 20)
    def tekme(a, i, t):                                          # her tekmede kısa yatay yay + ucunda ak yıldız
        r = RS(10)
        if i == 4: return soluk(a, r)
        b = [.6, 1, .6, .3][i]; g1 = math.radians(-70) + math.radians(140) * min(1, (i + 1) / 2)
        yay(a, (0, -.8, 0), (0, 0, 1), (0, 1, 0), 1.3, math.radians(-70) + max(0, i - 1) * .7, g1, .35 * b, .05, r, 12, (0, 1, 2))
        yildiz(a, (0, .45, 0), .6 * b, 8, RS(11), .1, .22, (0, 1, 2))
    T.parca('tekme', z, s, tekme, SOK)
    T.bitir()


# ================================================================ Naruto Ittai Rendan: Kurama örtülü klon ordusu (ref: sarı-turuncu parlayan örtü), U-ZU-MA-KI, sonda yere çakış
def j_naruto_ittai_rendan():
    T = Teknik('naruto_ittai_rendan')
    z, s = kare(5, 15)
    def ortu(a, i, t):                                           # bedeni saran (1.8 m) sarı-turuncu chakra dilleri + baş üstünde iki kulak boynuzu (döngü)
        r = RS(10 + i)
        for k in range(16):
            rr = RS(20 + k + i * 16); g = rr.uniform(0, 6.283); h = rr.uniform(.1, 1.7); q = .38 + .08 * math.sin(h * 3)
            A = V3(math.cos(g) * q, math.sin(g) * q, h); diken(a, A, A + V3(math.cos(g) * .2, math.sin(g) * .2, rr.uniform(.3, .55)), .14, rr, 5, (0, 1, 2), kon=.01, egri=rr.uniform(-.3, .3))
        for sx in (-1, 1): diken(a, V3(sx * .12, 0, 1.75), V3(sx * .25, -.05, 2.15), .07, r, 4, (1, 2, 2), kon=.008, egri=.2)
    T.parca('ortu', z, s, ortu, KURAMA, dongu=True)
    z, s = kare(6, 20)
    def pof(a, i, t):
        r = RS(30)
        if i == 5: return soluk(a, r)
        b = [.6, 1, .8, .5, .25][i]
        for k in range(7): d = birim(RS(31 + k).normal(0, 1, 3)); top(a, d * (.25 + t * 1.6) + V3(0, 0, .8), .32 * b + .03, r, ton=(0, 1, 2), n=3, m=6)
    T.parca('pof', z, s, pof, POF)
    z, s = kare(4, 20)
    def vurus(a, i, t):                                          # yağmur gibi küçük darbeler
        r = RS(40)
        if i == 3: return soluk(a, r)
        yildiz(a, (0, 0, 0), .5 * [.6, 1, .4][i], 7, RS(41), .1, .22, (0, 1, 2))
    T.parca('vurus', z, s, vurus, KURAMA)
    z, s = kare(7, 20)
    def buyuk(a, i, t):                                          # U / ZU / MA / KI darbesi: büyük yıldız + yukarı dikenler
        r = RS(50)
        if i == 6: return soluk(a, r)
        b = [.6, 1, .9, .6, .35, .2][i]
        yildiz(a, (0, 0, 0), 1.3 * b, 12, RS(51), .1, .2, (0, 1, 2))
        for k in range(6): rr = RS(52 + k); d = birim(rr.normal(0, .5, 3) + V3(0, 0, 1)); diken(a, d * .3, d * 2.2 * b, .07 * b + .01, rr, 3, (0, 1, 1))
    T.parca('buyuk', z, s, buyuk, KURAMA)
    z, s = kare(5, 20)
    def dusus(a, i, t):                                          # +Y 0..1 (oyunda aşağı bakar): yere çakış hız çizgileri
        r = RS(60)
        if i == 4: return soluk(a, r)
        for k in range(9): rr = RS(61 + k); x, z_ = rr.normal(0, .35, 2); cizgi(a, (x, 0, z_), (x, 1, z_), .06 * (1 - i / 5))
    T.parca('dusus', z, s, dusus, KURAMA)
    z, s = kare(14)
    def carpma(a, i, t):                                         # çakılış: turuncu-ak yıldız, yere yatık iki halka, kalkan taş + toz
        r = RS(70)
        if i == 13: return soluk(a, r)
        b = [.6, 1, .95, .8, .6, .4, .2][i] if i < 7 else 0
        if b: yildiz(a, (0, 0, .6), 2.6 * b, 16, RS(71), .1, .2, (0, 1, 2))
        if i < 6:
            halka(a, (0, 0, .06), (0, 0, 1), 1 + i * .9, .4 * (1 - i / 6), .05, r, 24, .1, (1, 2, 3))
            halka(a, (0, 0, .08), (0, 0, 1), .6 + i * .6, .25 * (1 - i / 6), .04, r, 18, .1, (0, 0, 1))
        savrul(a, t, (0, 0, 0), 14, 80, (4., 7.), 2., (.06, .2), ton=(3, 3, 4))
    T.parca('carpma', z, s, carpma, KURAMA)
    T.iz('iz', catlak(RS(90), 3.4, 10, .4, (.2, .4), .4), 3.6, ('4A3A2A', '1A120C'), '000000', lekeler=[(0, 0, 1.0, 9)], kalin=.14)
    T.bitir()


# ================================================================ Sōtenkyaku: göğe sıçrama, pembe-ak parlayan topukla iniş; dev krater, kırılan mavi zırh parçaları (ref)
def j_sotenkyaku():
    T = Teknik('sotenkyaku')
    z, s = kare(8)
    def kalkis(a, i, t):
        r = RS(10)
        if i == 7: return soluk(a, r)
        for k in range(8): g = 6.283 * k / 8; q = .5 + t * 3; top(a, (math.cos(g) * q, math.sin(g) * q, .2 + t * .3), .35 * (1 - i / 8) + .04, r, ton=(1, 2, 3), n=3, m=6)
    T.parca('kalkis', z, s, kalkis, TOZ)
    z, s = kare(6, 15)
    def topuk(a, i, t):                                          # topukta parlayan pembe-ak chakra küresi + yukarı akan dil (döngü; oyunda ayağa bağlı)
        r = RS(20 + i)
        top(a, (0, 0, 0), .22, r, ton=(0, 0, 1), n=4, m=8, kon=.008)
        for k in range(8): rr = RS(30 + k + i * 8); d = birim(rr.normal(0, .6, 3) + V3(0, 0, 1)); diken(a, d * .15, d * rr.uniform(.4, .8), .09, rr, 4, (0, 1, 2), kon=.008, egri=rr.uniform(-.3, .3))
    T.parca('topuk', z, s, topuk, TSUNADE, dongu=True)
    z, s = kare(16)
    def carpma(a, i, t):                                         # iniş: pembe-ak dev yıldız + iki yatık halka + çukur kenarında dikilen kaya levhalar + kesek
        r = RS(40)
        if i == 15: return soluk(a, r)
        b = [.6, 1, .95, .8, .6, .4, .2][i] if i < 7 else 0
        if b: yildiz(a, (0, 0, .8), 3.6 * b, 18, RS(41), .1, .2, (0, 1, 2))
        if i < 7:
            halka(a, (0, 0, .06), (0, 0, 1), 1.2 + i * 1.1, .5 * (1 - i / 7), .06, r, 26, .08, (0, 1, 2))
            halka(a, (0, 0, .1), (0, 0, 1), .8 + i * .7, .3 * (1 - i / 7), .05, r, 20, .08, (1, 2, 3))
    T.parca('carpma', z, s, carpma, TSUNADE)
    def cukur(a, i, t):
        r = RS(60)
        u = min(1, (i + 1) / 3)
        for k in range(14):
            rr = RS(61 + k); g = 6.283 * (k + rr.uniform(-.3, .3)) / 14; q = 3.2 + rr.uniform(-.4, .4); w = rr.uniform(.8, 1.4); l = rr.uniform(1., 1.8); tl = math.radians(rr.uniform(30, 55))
            o = V3(math.cos(g), math.sin(g), 0); y = V3(-math.sin(g), math.cos(g), 0); c = o * q + V3(0, 0, -1.2 + 1.1 * u)
            P = np.array([c + o * uu * math.cos(tl) + y * vv + V3(0, 0, -uu * math.sin(tl)) for uu, vv in ((-l / 2, -w / 2), (l / 2, -w / 2), (l / 2, w / 2), (-l / 2, w / 2))])
            n = V3(0, 0, .3); a.kati(np.vstack([P, P - n]), [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], kon=.015, tonlar=(1, 2, 3))
        savrul(a, t, (0, 0, 0), 16, 90, (5., 9.), 2.4, (.08, .26), ton=(2, 3, 4))
    T.parca('cukur', z, s, cukur, TOZ)
    z, s = kare(12)
    def zirh(a, i, t):                                           # hedeften kopan mavi zırh levha parçaları (ref)
        r = RS(80)
        if i == 11: return soluk(a, r)
        for k in range(10):
            rr = RS(81 + k); d = birim(rr.normal(0, 1, 3) + V3(0, 0, .6)); p = d * t * rr.uniform(3, 6) + V3(0, 0, 1 - 5 * t * t)
            kaya(a, p, rr.uniform(.15, .35), rr, t * 8, (0, 1, 2), yas=.25)
    T.parca('zirh', z, s, zirh, ZIRH)
    T.iz('iz', catlak(RS(95), 5.4, 12, .45, (.25, .5), .5), 5.6, ('4A3A2A', '1A120C'), '000000', lekeler=[(0, 0, 2.2, 11)], kalin=.16)
    T.bitir()


# ================================================================ Kagenade: Üç Kuyruk'un dikenli kabuğuyla top olup yuvarlanır (ref: koyu gri dikenli kabuk, ak çatırtı)
def j_kagenade():
    T = Teknik('kagenade')
    z, s = kare(8, 30)
    def kabuk(a, i, t):                                          # ileri (+Y) yuvarlanan dikenli kabuk: X ekseninde döner
        r = RS(10); th = -6.283 * i / 8
        top(a, (0, 0, 0), 1.45, r, ton=(1, 2, 2), n=9, m=16, kon=.03, boz=.03)
        for k in range(22):
            rr = RS(20 + k); d = birim(rr.normal(0, 1, 3)); d = dondur(np.array([d]), (1, 0, 0), th)[0]
            diken(a, d * 1.35, d * rr.uniform(1.9, 2.3), .2, rr, 4, (0, 1, 3), kon=.015)
        for k in range(12):                                      # kabuk taraması (ref: koyu çizgiler)
            rr = RS(60 + k); u = birim(rr.normal(0, 1, 3)); x = birim(np.cross(u, [1, 0, 0])); P = np.array([u * 1.46 + x * q for q in (-.3, 0, .3)])
            a.ark(dondur(P / np.linalg.norm(P, axis=1, keepdims=True) * 1.47, (1, 0, 0), th), .03, .5, oz=.3, kon=.1, kat=2, nab=0, sivri=(1, 1), yan=3, ton=3)
    T.parca('kabuk', z, s, kabuk, UCKUY, dongu=True)
    z, s = kare(4, 20)
    def hiz(a, i, t):
        r = RS(30 + i)
        for k in range(7): rr = RS(31 + k); x, zz = rr.normal(0, 1, 2); cizgi(a, (x, -1.8, zz), (x, -4 - rr.uniform(0, 1.2), zz), .05)
    T.parca('hiz', z, s, hiz, ('FFFFFF', 'F0FAF8', 'C8E4E0', '7AA0A0', '142020'), dongu=True)
    z, s = kare(6, 20)
    def carpma(a, i, t):                                         # ref: ak kırık zikzak çatırtı yıldızı + savrulan koyu kıymık
        r = RS(40)
        if i == 5: return soluk(a, r)
        b = [.6, 1, .8, .5, .25][i]
        for k in range(9):
            rr = RS(41 + k); d = birim(rr.normal(0, 1, 3)); P = [d * .2]
            for q in range(3): P.append(P[-1] + birim(d + rr.normal(0, .6, 3)) * .4 * b)
            a.ark(np.array(P), .07 * b + .01, .5, oz=.5, kon=.3, kat=2, nab=0, sivri=(0, 1), yan=4, ton=0)
        savrul(a, t, (0, 0, 0), 8, 50, (2., 4.), 1.6, (.04, .1), ton=(3, 3, 4))
    T.parca('carpma', z, s, carpma, CATIR)
    z, s = kare(10)
    def toz(a, i, t):
        r = RS(50)
        if i == 9: return soluk(a, r)
        for k in range(14):                                      # ref: kabuğun ardında kabaran yumuşak gri toz öbekleri
            rr = RS(51 + k); top(a, (rr.normal(0, 1.1), -1.4 - t * 3 - rr.uniform(0, 1.2), .4 + t * .8 + rr.uniform(0, .5)), (.5 + .5 * t) * rr.uniform(.7, 1.2) * (1 - (i / 9) ** 2) + .04, r, ton=(1, 2, 3), n=8, m=14, kon=0)
    T.parca('toz', z, s, toz, ('E4E6E4', 'C4C8C6', '9EA4A2', '6E7472', '2A2E2E'))
    z, s = kare(10)
    def acilis(a, i, t):                                         # sonda kabuk açılır: dört dilim dışa düşer
        r = RS(60)
        if i == 9: return soluk(a, r)
        for k in range(4):
            g = 6.283 * k / 4 + .4; o = V3(math.cos(g), math.sin(g), 0); p = o * (1 + t * 3) + V3(0, 0, 1.5 + t * 2 - 6 * t * t)
            kaya(a, p, .9, RS(61 + k), t * 4, (1, 2, 3), yas=.4)
    T.parca('acilis', z, s, acilis, UCKUY)
    T.iz('hendek', [(np.array([[0, -1.9], [0, 1.9]]), np.array([1.4, 1.4]))], 2.0, ('4A3A2A', '1A120C'), '000000', kalin=.35)
    T.bitir()


if __name__ == '__main__': calistir(globals())
