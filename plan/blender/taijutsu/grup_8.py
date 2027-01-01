"""Taijutsu grup 8: Konoha Gōriki Senpū, Konoha Senpū, Chōdan Kōro, Shishi Rendan, Sennen Goroshi.  bash bl.sh grup_8.py -- id
Oyun kodu godot/scripts/combat/fx/taijutsu_g8.gd."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from tai import *
from grup_7 import yaprak, YAPRAK

GORIKI = ('FFFFFF', 'E0F0FF', '90C4F0', '3870C0', '0A1A38')
LEE = ('FFFFFF', 'F0FFE8', 'A8E098', '3E8A3A', '0A1E0A')
TOZ = ('D8B888', 'A8845A', '7A5A3A', '4E3824', '1A120C')
KABUK = ('D8D0C8', 'A89C90', '7A6E64', '463E38', '141210')      # ref refs/chodan_koro/0: gri-boz kabuk      # Akimichi kabuğu
AK = ('FFFFFF', 'F6F2EA', 'D8D0C0', '8A8070', '1A1610')
GOLGE = ('5A6278', '3A4258', '262C3E', '141824', '04060A')
PEMBE = ('FFFFFF', 'FFE0EC', 'FF90B8', 'B03870', '30081C')
ROKET = ('FFFFFF', 'EAFFE0', 'A8F088', '48A030', '0C2008')
POF = ('FFFFFF', 'EEF0F6', 'C4C8D6', '8288A0', '1A1C28')


def _vurus(T, ad, renk, R, tohum):
    z, s = kare(4)
    def ciz(a, i, t):
        r = RS(tohum)
        if i == 3: return soluk(a, r)
        yildiz(a, (0, 0, 0), R * [.6, 1, .5][i], 9, RS(tohum + 1), .1, .22, (0, 1, 2))
    T.parca(ad, z, s, ciz, renk)


# ================================================================ Konoha Gōriki Senpū: dört yükselen güçlü dönen tekme
def j_konoha_goriki_senpu():
    T = Teknik('konoha_goriki_senpu')
    z, s = kare(6)
    def kasirga(a, i, t):                                        # yatay düzlemde dışa fırlayan mavi-ak rüzgâr dikenleri halkası (oyunda eğilir, büyür)
        r = RS(10)
        if i == 5: return soluk(a, r)
        b = [.5, 1, 1, .7, .4][i]
        for k in range(18): g = 6.283 * k / 18 + RS(11 + k).uniform(-.15, .15); d = V3(math.cos(g), math.sin(g), RS(12 + k).uniform(-.08, .08)); diken(a, d * .8 * b, d * 3.6 * b * RS(13 + k).uniform(.6, 1), .12 * b, r, 3, (0, 1, 2), egri=.2)
    T.parca('kasirga', z, s, kasirga, GORIKI)
    z, s = kare(5)
    def yay_(a, i, t):                                           # tekmenin yatay ak yayı (yaklaşık bir tur)
        r = RS(20)
        if i == 4: return soluk(a, r)
        yay(a, (0, 0, 0), (0, 0, 1), (0, 1, 0), 1.3, -2.8, -2.8 + 4.5 * min(1, (i + 1) / 2), .22 * [.7, 1, .7, .35][i], .05, r, 18, (0, 1, 2))
    T.parca('yay', z, s, yay_, GORIKI)
    z, s = kare(10)
    def yap(a, i, t):                                            # tekme anında bedenden dışa savrulan yapraklar
        r = RS(30)
        if i == 9: return soluk(a, r)
        for k in range(12): rr = RS(31 + k); d = birim(rr.normal(0, 1, 3) + V3(0, 0, .5)); p = d * t * rr.uniform(3, 5) + V3(0, 0, -2 * t * t); yaprak(a, p, rr.normal(0, 1, 3), rr)
    T.parca('yaprak', z, s, yap, YAPRAK)
    _vurus(T, 'vurus', GORIKI, 1.2, 40)
    T.bitir()


# ================================================================ Konoha Senpū: yaprak kasırgası tekmesi
def j_konoha_senpu():
    T = Teknik('konoha_senpu')
    z, s = kare(14)
    def girdap(a, i, t):                                         # bedeni saran, dönerek genişleyip yükselen 30 yaprak
        r = RS(10)
        if i == 13: return soluk(a, r)
        u = t / .93
        for k in range(30):
            rr = RS(11 + k); a0 = 6.283 * k / 30; ang = a0 + u * 6.283 * rr.uniform(1.4, 2); rad = .6 + u * 1.7; h = rr.uniform(0, .6) + u * 2.2 + math.sin(u * 9 + a0) * .15
            if u > rr.uniform(.75, 1): continue
            yaprak(a, V3(math.cos(ang) * rad, math.sin(ang) * rad, h), V3(-math.sin(ang), math.cos(ang), .5), rr, .14)
    T.parca('girdap', z, s, girdap, YAPRAK)
    z, s = kare(7)
    def supur(a, i, t):                                          # yerde üç yönde toz yayı
        r = RS(20)
        if i == 6: return soluk(a, r)
        for k in range(3): g0 = k * 2.094; yay(a, (0, 0, .15), (0, 0, 1), (math.cos(g0), math.sin(g0), 0), 1.3 + k * .25, 0, 2.97 * min(1, (i + 1) / 3), .18 * (1 - i / 7), .05, r, 14, (0, 1, 2))
    T.parca('supur', z, s, supur, TOZ)
    z, s = kare(5)
    def yay_(a, i, t):                                           # gövde yüksekliğinde tam dönüş ak-yeşil yay
        r = RS(30)
        if i == 4: return soluk(a, r)
        yay(a, (0, 0, 0), (0, .14, 1), (0, 1, 0), 1.25, -3.5, -3.5 + 6.3 * min(1, (i + 1) / 2), .2 * [.7, 1, .7, .35][i], .05, r, 22, (0, 1, 2))
    T.parca('yay', z, s, yay_, LEE)
    _vurus(T, 'vurus', LEE, 1.2, 40)
    T.bitir()


# ================================================================ Chōdan Kōro: kabuğa bürünüp gökten mermi gibi iner; krater, çatlak ağı, toz kabarması
def j_chodan_koro():
    T = Teknik('chodan_koro')
    z, s = kare(8, 20)
    def kabuk(a, i, t):                                          # dönen zırh kabuğu (r 1): ten küre üstünde kızıl levha kuşağı, X ekseninde döner
        r = RS(5); th = -6.283 * i / 8
        top(a, (0, 0, 0), .95, r, ton=(0, 1, 1), n=8, m=14, kon=.04, boz=.01)
        for k in range(10):
            g = 6.283 * k / 10; c = V3(0, math.cos(g), math.sin(g)) * .97; n_ = birim(c); x = V3(1, 0, 0); y = np.cross(n_, x)
            P = [c + x * sx * .3 + y * sy * .2 + n_ * dz for dz in (-.02, .07) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
            a.kati(dondur(np.array(P), (1, 0, 0), th), [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], kon=.02, tonlar=(2, 2, 3))
        for sx in (-1, 1): yay(a, (sx * 1.02, 0, 0), (1, 0, 0), (0, 0, 1), .85, th, th + 1.6, .07, .04, r, 9, (0, 0, 1))
    T.parca('kabuk', z, s, kabuk, KABUK, dongu=True)
    z, s = kare(7)
    def kalkis(a, i, t):
        r = RS(10)
        if i == 6: return soluk(a, r)
        for k in range(8): g = 6.283 * k / 8; q = .6 + t * 3; top(a, (math.cos(g) * q, math.sin(g) * q, .25), .35 * (1 - i / 7) + .05, r, ton=(0, 1, 2), n=3, m=6)
        halka(a, (0, 0, .05), (0, 0, 1), .4 + t * 6, .14 * (1 - i / 7), .03, r, 18, .15, (0, 1, 2))
    T.parca('kalkis', z, s, kalkis, AK)
    z, s = kare(5)
    def dusus(a, i, t):                                          # aşağı düşüşte yukarı uzanan hız çizgileri
        r = RS(20)
        if i == 4: return soluk(a, r)
        for k in range(10): rr = RS(21 + k); g = rr.uniform(0, 6.28); q = rr.uniform(.4, 1.4); cizgi(a, (math.cos(g) * q, math.sin(g) * q, .5 + t * 2), (math.cos(g) * q, math.sin(g) * q, .5 + t * 2 + 2.8), .06 * (1 - i / 5))
    T.parca('dusus', z, s, dusus, AK)
    z, s = kare(16)
    def carpma(a, i, t):                                         # iniş: yassı geniş şok halkası + kara çarpma dikenleri + dev toz + moloz
        r = RS(30)
        if i == 15: return soluk(a, r)
        if i < 6: halka(a, (0, 0, .08), (0, 0, 1), .8 + i * 1.4, .4 * (1 - i / 6), .05, r, 26, .12, (0, 1, 2))
        if i < 4:
            for k in range(18): g = 6.283 * k / 18; d = V3(math.cos(g), math.sin(g), RS(31 + k).uniform(.1, .6)); diken(a, d * 1.2, d * 4.5 * [.4, 1, .8, .5][i], .1, r, 3, (3, 3, 3))
        for k in range(16): g = 6.283 * k / 16; q = 1.4 + t * 7; top(a, (math.cos(g) * q, math.sin(g) * q, .6 + t * .6), .75 * max(0, 1 - i / 15) + .08, r, ton=(0, 1, 2), n=3, m=7)
        savrul(a, t, (0, 0, 0), 16, 300, (4., 9.), 3., (.08, .3), ton=(1, 2, 3))
    T.parca('carpma', z, s, carpma, TOZ)
    T.iz('iz', catlak(RS(40), 8.5, 9, .4, (.25, .5), .5), 9.0, ('4A3A2A', '1E1610'), '000000', lekeler=[(0, 0, 3.0, 11)], kalin=.5)
    T.bitir()


# ================================================================ Shishi Rendan (Kage Buyō): yukarı tekme, gölge gibi takip, havada tekmeler, yere çakış
def j_shishi_rendan():
    T = Teknik('shishi_rendan')
    z, s = kare(6)
    def yukari(a, i, t):                                         # yukarı koni çarpma çizgileri + yükselen hız çizgileri
        r = RS(10)
        if i == 5: return soluk(a, r)
        b = [.6, 1, .8, .5, .3][i]
        for k in range(8): g = 6.283 * k / 8; d = birim(V3(math.cos(g) * .5, math.sin(g) * .5, 1)); diken(a, d * .25, d * 1.1 * b, .06, r, 3, (0, 1, 2))
        for k in range(9): rr = RS(11 + k); x, y = rr.normal(0, .35, 2); cizgi(a, (x, y, 1 + t * 6), (x, y, 1 + t * 6 + 2.4 * b), .04)
    T.parca('yukari', z, s, yukari, AK)
    z, s = kare(5)
    def golge(a, i, t):                                          # aradaki yolda (+Y 0..1, uzar) koyu gölge şeritleri
        r = RS(20)
        if i == 4: return soluk(a, r)
        for k in range(4): x = (k - 1.5) * .2; zz = .4 + k * .35; cizgi(a, (x, 0, zz), (x, 1, zz), .12 * (1 - i / 5), ton=1, bant=2, kt=4)
    T.parca('golge', z, s, golge, GOLGE)
    _vurus(T, 'tekme', AK, .9, 30)
    z, s = kare(6)
    def asagi(a, i, t):                                          # aşağı çakış: aşağı koni çizgiler + düşüş çizgileri
        r = RS(40)
        if i == 5: return soluk(a, r)
        b = [.6, 1, .8, .5, .3][i]
        for k in range(10): g = 6.283 * k / 10; d = birim(V3(math.cos(g) * .6, math.sin(g) * .6, -1)); diken(a, d * .3, d * 1.4 * b, .07, r, 3, (0, 1, 2))
        for k in range(12): rr = RS(41 + k); x, y = rr.normal(0, .4, 2); cizgi(a, (x, y, .6 - t * 6), (x, y, .6 - t * 6 + 3 * b), .05)
    T.parca('asagi', z, s, asagi, AK)
    z, s = kare(12)
    def yer(a, i, t):                                            # yere çakılış: toz kabarması + taş
        r = RS(50)
        if i == 11: return soluk(a, r)
        for k in range(10): g = 6.283 * k / 10; q = .6 + t * 4; top(a, (math.cos(g) * q, math.sin(g) * q, .4 + t * .3), .6 * (1 - i / 12) + .06, r, ton=(0, 1, 2), n=3, m=6)
        savrul(a, t, (0, 0, 0), 10, 60, (3., 6.), 2., (.05, .15), ton=(1, 2, 3))
    T.parca('yer', z, s, yer, TOZ)
    T.iz('iz', catlak(RS(60), 2.2, 8, .35, (.2, .4), .35), 2.4, ('5A4632', '2A1E14'), '000000', lekeler=[(0, 0, .7, 8)], kalin=.25)
    T.bitir()


# ================================================================ Sennen Goroshi: arkada belirip kenetli parmaklarla dürtme; hedef roket gibi fırlar
def j_sennen_goroshi():
    T = Teknik('sennen_goroshi')
    z, s = kare(7)
    def pof(a, i, t):
        r = RS(10)
        if i == 6: return soluk(a, r)
        b = [.5, .9, 1, .9, .6, .3][i]
        for k in range(6): d = birim(RS(11 + k).normal(0, 1, 3) + V3(0, 0, .3)); top(a, d * (.2 + t * .9), .3 * b, r, ton=(0, 1, 2), n=3, m=7, kon=.02)
    T.parca('pof', z, s, pof, POF)
    z, s = kare(6)
    def cizgi_(a, i, t):                                         # parmaklara doğru toplanan ince pembe çizgiler
        r = RS(20)
        if i == 5: return soluk(a, r)
        for k in range(6): d = birim(RS(21 + k).normal(0, 1, 3)); q = .7 * (1 - t / .4) + .1; cizgi(a, d * q, d * (q * .35), .03)
    T.parca('cizgi', z, s, cizgi_, PEMBE)
    z, s = kare(6)
    def yildiz_(a, i, t):                                        # "puf!" pembe yıldızı: beş köşeli kalın yıldız + kısa dikenler
        r = RS(30)
        if i == 5: return soluk(a, r)
        b = [.5, 1, .9, .6, .3][i]
        for k in range(5): g = 6.283 * k / 5 + .3; d = V3(math.cos(g), 0, math.sin(g)); diken(a, -V3(0, .02, 0), d * .55 * b, .22 * b, r, 4, (0, 1, 2))
        for k in range(9): d = birim(RS(31 + k).normal(0, 1, 3)); diken(a, d * .4 * b, d * .75 * b, .04, r, 3, (1, 2, 2))
    T.parca('yildiz', z, s, yildiz_, PEMBE)
    z, s = kare(3, 20)
    def roket(a, i, t):                                          # fırlayan hedefin altında yeşil hız çizgileri (döngü)
        r = RS(40 + i)
        for k in range(6): x, y = r.normal(0, .25, 2); cizgi(a, (x, y, -.1), (x, y, -.1 - r.uniform(.9, 1.5)), .045)
    T.parca('roket', z, s, roket, ROKET, dongu=True)
    T.bitir()


calistir(globals())
