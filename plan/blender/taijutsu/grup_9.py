"""Taijutsu grup 9: Tsūga, Kage Buyō, Gekitō Yōkaku, Nikudan Hari Sensha, Gōken.  bash bl.sh grup_9.py -- id
Oyun kodu godot/scripts/combat/fx/taijutsu_g9.gd."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from tai import *
from grup_7 import yaprak, YAPRAK

TSUGA = ('FFFFFF', 'EEF0F2', 'C4C8CE', '7A808A', '1A1C22')          # ref refs/tsuga/0: gri-ak kasırga matkap          # Kiba'nın tek matkabı: ak-boz kum rengi
MAVI = ('FFFFFF', 'D0ECFF', '58B0F8', '1A5AB8', '041430')            # Inuzuka canavar chakrası
AK = ('FFFFFF', 'F6F2EA', 'D8D0C0', '8A8070', '1A1610')
GOLGE = ('5A6278', '3A4258', '262C3E', '141824', '04060A')
BOYNUZ = ('F4F0E8', 'C8C0B0', '8C8478', '42403C', '0C0A0A')         # el boynuzu: kemik grisi
KOYU = ('8A8E98', '4A4E58', '24262E', '101116', '000000')
AKIMICHI = ('F8D8B0', 'E8A878', 'B05038', '5A2018', '180806')
CELIK = ('FFFFFF', 'E8ECF2', 'B4BCC8', '5C6470', '10141C')
KAN = ('FFE0E0', 'E05050', 'A01418', '4A0408', '140002')
TOZ = ('D8B888', 'A8845A', '7A5A3A', '4E3824', '1A120C')
GOKEN = ('FFFFFF', 'F0FFE8', 'A0F088', '3C9C34', '0A2008')         # Gai'nin Gōken'i: yeşil ışınsal fon


# ================================================================ Tsūga: canavar chakrası el/ayakta, beden ince uzun tek matkaba döner
def j_tsuga():
    T = Teknik('tsuga')
    z, s = kare(4, 20)
    def pence(a, i, t):                                          # el/ayak kemiğinde yukarı yalayan mavi chakra dilleri (döngü)
        r = RS(1 + i)
        for k in range(4):
            g = 6.283 * k / 4 + i * .7; b = V3(math.cos(g) * .05, math.sin(g) * .05, 0); h = .14 + .06 * math.sin(i * 1.6 + k)
            diken(a, b, b + V3(math.cos(g) * .04, math.sin(g) * .04, h), .05, r, 4, (0, 1, 2), kon=.01, egri=.3)
    T.parca('pence', z, s, pence, MAVI, dongu=True)
    z, s = kare(6, 30)
    def matkap(a, i, t):                                         # +Y sivri: ince uzun tek matkap (0.5 x 0.95 oranı gömülü), üç keskin sarmal kanat
        r = RS(10); faz = -6.283 / 3 * i / 6
        diken(a, (0, -1.5, 0), (0, 1.7, 0), .34, r, 8, (2, 3, 3), kon=.025)
        sarmal(a, (0, -1.65, 0), (0, 1, 0), 3.4, .52, .03, 2.2, 3, faz, .12, r, ton=0, kat=3)
        sarmal(a, (0, -1.4, 0), (0, 1, 0), 2.7, .42, .05, 2.2, 2, faz + .9, .06, r, ton=1, kat=2)
        r2 = RS(11 + i)
        for k in range(4): g = r2.uniform(0, 6.28); q = r2.uniform(.3, .55); cizgi(a, (math.cos(g) * q, -1.4, math.sin(g) * q), (math.cos(g + .6) * q * 1.3, -1.4 - r2.uniform(.8, 1.6), math.sin(g + .6) * q * 1.3), .04)
    T.parca('matkap', z, s, matkap, TSUGA, dongu=True)
    z, s = kare(5)
    def carpma(a, i, t):                                         # çarpışta delen kesik yıldız
        r = RS(20)
        if i == 4: return soluk(a, r)
        b = [.6, 1, .7, .35][i]; yildiz(a, (0, 0, 0), 1.6 * b, 10, RS(21), .1, .25, (0, 1, 2), yassi=((0, 1, 0), .3))
    T.parca('carpma', z, s, carpma, TSUGA)
    T.iz('iz', [(np.array([[0, -1.9], [.12, 0], [0, 1.9]]), np.array([.7, 1, .7]))], 1.5, ('7A6448', '3A2C1E'), '000000', kalin=.3)
    T.bitir()


# ================================================================ Kage Buyō: yaprak gibi süzülen gölge; havaya atılanın arkasından çıkar
def j_kage_buyo():
    T = Teknik('kage_buyo')
    z, s = kare(12)
    def yap(a, i, t):                                            # hedefin çevresinde yukarı savrulan yapraklar
        r = RS(10)
        if i == 11: return soluk(a, r)
        for k in range(20):
            rr = RS(11 + k); g = rr.uniform(0, 6.28) + t * 4; q = .4 + t * rr.uniform(1, 2.5); p = V3(math.cos(g) * q, math.sin(g) * q, .3 + t * rr.uniform(4, 8) - 4 * t * t)
            yaprak(a, p, rr.normal(0, 1, 3), rr)
    T.parca('yaprak', z, s, yap, YAPRAK)
    z, s = kare(6)
    def golge(a, i, t):                                          # gölgeden çıkış: arkasında yukarı uzanan koyu yaprak biçimli dört gölge şeridi
        r = RS(20)
        if i == 5: return soluk(a, r)
        b = [.6, 1, .9, .6, .3][i]
        for k in range(4): x = (k - 1.5) * .22; a.ark(np.array([[x, 0, -.4], [x * 1.4, .1, .6], [x * 1.8, .2, 1.8 * b + .2]]), [.02, .16 * b, .02], .5, oz=.3, kon=.3, kat=3, nab=0, sivri=(1, 1), yan=4)
    T.parca('golge', z, s, golge, GOLGE)
    z, s = kare(5)
    def vurus(a, i, t):                                          # aşağı vuruş: ak koni + yaprak
        r = RS(30)
        if i == 4: return soluk(a, r)
        b = [.6, 1, .7, .35][i]
        for k in range(9): g = 6.283 * k / 9; d = birim(V3(math.cos(g) * .7, math.sin(g) * .7, -1)); diken(a, d * .2, d * 1.3 * b, .08, r, 3, (0, 1, 2))
    T.parca('vurus', z, s, vurus, AK)
    T.bitir()


# ================================================================ Gekitō Yōkaku: elde biten sivri boynuz; delip geçen hamle, koyu yağmur çizgileri
def j_gekito_yokaku():
    T = Teknik('gekito_yokaku')
    def boynuz(a, i, t):                                         # el kemiğinin +Z'si (Blender -Y) boyunca kıvrımlı sivri boynuz (0.75 m) + halka boğumları
        r = RS(1)
        diken(a, V3(0, -.04, 0), V3(0, -.8, .06), .09, r, 8, (0, 1, 2), kon=.012, egri=.12)
        for k in range(4): y = -.1 - k * .14; halka(a, (0, y, .003 * k), (0, 1, 0), .085 - k * .016, .02, .012, r, 10, 0, (2, 2, 3))
    T.parca('boynuz', [0], 1., boynuz, BOYNUZ, dongu=True)
    z, s = kare(5)
    def yagmur(a, i, t):                                         # hamle yönüne (+Y) paralel ince koyu çizgiler + birkaç açık çizgi, geriye akar
        r = RS(10)
        if i == 4: return soluk(a, r)
        for k in range(14):
            rr = RS(11 + k); x, z_ = rr.normal(0, .5, 2); y0 = rr.uniform(-1.5, 1.5) - t * 8; L = rr.uniform(1.6, 3.4)
            cizgi(a, (x, y0, z_), (x, y0 + L, z_), .03 if k < 10 else .05, ton=(3 if k < 10 else 0), bant=(3 if k < 10 else 1))
    T.parca('yagmur', z, s, yagmur, KOYU)
    z, s = kare(6)
    def del_(a, i, t):                                           # delip geçiş: hedefin arkasında dar koni koyu dikenler + hamleye dik gri halka
        r = RS(20)
        if i == 5: return soluk(a, r)
        b = [.6, 1, .8, .5, .3][i]
        for k in range(12): g = 6.283 * k / 12; d = birim(V3(math.cos(g) * .38, 1, math.sin(g) * .38)); diken(a, d * .2, d * 2.4 * b, .08, r, 3, (2, 3, 3))
        halka(a, (0, .2, 0), (0, 1, 0), .4 + t * 3, .18 * b, .04, r, 20, .1, (0, 1, 2))
    T.parca('del', z, s, del_, KOYU)
    T.bitir()


# ================================================================ Nikudan Hari Sensha: kunai dikenli et gülle; yolunu yırtar, çarpınca kızıl yelpaze
def j_nikudan_hari_sensha():
    T = Teknik('nikudan_hari_sensha'); R = 1.6
    z, s = kare(8, 30)
    def topu(a, i, t):                                           # ten küre + bedene sarılı kunai ipleri (kara çizgi) + her yönde kunai dikenleri; X ekseninde döner
        r = RS(5); th = -6.283 * i / 8
        top(a, (0, 0, 0), R, r, ton=(0, 1, 1), n=10, m=20, kon=.05, boz=.008)
        for k in range(3):                                      # sarılı ipler: eğik üç kuşak
            nr = dondur(np.array([[0, 0, 1.]]), (0, 1, 0), k * 1.05 + .3)[0]; nr = dondur(nr[None], (1, 0, 0), th)[0]
            halka(a, (0, 0, 0), nr, R + .02, .05, .03, r, 26, 0, (3, 3, 3))
        r2 = RS(6)
        for k in range(26):                                     # kunailer: kabza içte, ağız dışa; gümüş
            d = birim(r2.normal(0, 1, 3)); d = dondur(d[None], (1, 0, 0), th)[0]
            diken(a, d * R * .98, d * (R + .55), .1, r, 4, (2, 2, 3), kon=.015)
    T.parca('top', z, s, topu, ('B88A64', '8A5A3C', 'E8ECF2', '2E1A0C', '120804'), dongu=True)   # ref refs/nikudan_hari_sensha: kahverengi top, ak kunailer
    z, s = kare(8)
    def oluk(a, i, t):                                           # yuvarlanırken yerden fırlayan toz + kıymık
        r = RS(30)
        if i == 7: return soluk(a, r)
        for k in range(6): sx = 1 if k % 2 else -1; top(a, (sx * (1.2 + t * 2), -.3 - t * 1.4, .3 + t), .45 * (1 - i / 8) + .05, r, ton=(0, 1, 2), n=3, m=6)
        savrul(a, t, (0, 0, 0), 8, 40, (2., 4.), 1.4, (.04, .12), ton=(1, 2, 3))
    T.parca('oluk', z, s, oluk, TOZ)
    z, s = kare(6)
    def carpma(a, i, t):                                         # kızıl kan yelpazesi (160 derece, ileri) + ak yıldız
        r = RS(40)
        if i == 5: return soluk(a, r)
        b = [.6, 1, .9, .6, .3][i]
        for k in range(9): g = math.radians(-80 + 160 * k / 8); d = V3(math.sin(g), math.cos(g), RS(41 + k).uniform(-.2, .3)); diken(a, d * .4, d * (1.6 + .6 * b) * b, .14 * b, r, 4, (1, 2, 2))
        if i < 3: yildiz(a, (0, -.2, 0), 1.2 * b, 8, RS(42), .1, .25, (0, 0, 1), yassi=((0, 1, 0), .3))
    T.parca('carpma', z, s, carpma, KAN)
    T.iz('iz', [(np.array([[x, -1.9], [x, 1.9]]), np.array([.6, .6])) for x in (-.55, -.2, .2, .55)] + catlak(RS(50), 1.6, 6, .3, (.15, .3), .2), 2.0, ('6A5038', '2E2014'), '000000', kalin=.2)
    T.bitir()


# ================================================================ Gōken: hızla atılıp tek düz yumruk; arkada yeşil ışınsal fon
def j_goken():
    T = Teknik('goken')
    z, s = kare(4)
    def hiz(a, i, t):                                            # atılışta ileriye (+Y) uzanan yeşil-ak hız çizgileri, geriye akar
        r = RS(10)
        if i == 3: return soluk(a, r)
        for k in range(10): rr = RS(11 + k); x, z_ = rr.normal(0, .45, 2); y0 = rr.uniform(-2, .5) - t * 6; cizgi(a, (x, y0, z_), (x, y0 + rr.uniform(1.4, 2.4), z_), .045)
    T.parca('hiz', z, s, hiz, GOKEN)
    z, s = kare(4)
    def halka_(a, i, t):                                         # yumruğun önünde sıkışan ak hava halkası
        r = RS(20)
        if i == 3: return soluk(a, r)
        halka(a, (0, 0, 0), (0, 1, 0), .45 + t * 2.4, .12 * (1 - i / 4), .03, r, 18, .1, (0, 1, 2))
    T.parca('halka', z, s, halka_, AK)
    z, s = kare(7)
    def fon(a, i, t):                                            # isabet: yumruğa dik düzlemde geniş yeşil-ak ışınsal kamalar + iki iç içe halka + öne dar çizgiler
        r = RS(30)
        if i == 6: return soluk(a, r)
        b = [.6, 1, 1, .8, .55, .3][i]
        for k in range(14):
            g = 6.283 * k / 14 + RS(31 + k).uniform(-.1, .1); d = V3(math.cos(g), 0, math.sin(g)); L = (2.0 + RS(32 + k).uniform(0, 1.2)) * b
            diken(a, d * .5 + V3(0, .6, 0), d * L + V3(0, .6, 0), .32 * b, r, 3, (1 if k % 2 else 2, 2, 3))
        halka(a, (0, 0, 0), (0, 1, 0), .5 + t * 2.4, .2 * b, .04, r, 20, .08, (0, 0, 1))
        halka(a, (0, .3, 0), (0, 1, 0), .8 + t * 4, .26 * b, .04, r, 22, .12, (1, 2, 2))
        for k in range(8): g = 6.283 * k / 8; d = birim(V3(math.cos(g) * .3, 1, math.sin(g) * .3)); diken(a, d * .3, d * 2.0 * b, .06, r, 3, (0, 0, 1))
    T.parca('fon', z, s, fon, GOKEN)
    T.bitir()


calistir(globals())
