"""Taijutsu grup 3: Bunshin Taiatari, Hagoromo: Tennyo no Mai, Konoha Kanransha, Jarangeki, Shunraijin.  bash bl.sh grup_3.py -- id
Oyun kodu godot/scripts/combat/fx/taijutsu_g3.gd (mekanik eski kayıtla aynı)."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from tai import *

POF = ('FFFFFF', 'EEF0F6', 'C4C8D6', '8288A0', '1A1C28')          # gölge klon dağılışı
SOK = ('FFFFFF', 'E0E0E0', '9A9A9A', '161414', '060404')
TOZ = ('D8B888', 'A8845A', '7A5A3A', '4E3824', '1A120C')
IPEK = ('FFFFFF', 'E6F0FF', 'B0C8F0', '6A84B8', '141C34')         # göksel kumaş
TUY = ('FFFFFF', 'F2F6FA', 'C2CCD8', '7A8698', '161A22')
YAPRAK = ('FFFFFF', 'F4FAE8', 'A8D890', '4E8A3C', '10200C')        # Konoha dönme dolabı: ak-yeşil
ALTIN = ('FFFFFF', 'FFF4C8', 'FFB030', 'A85A10', '2A1404')
LACIVERT = ('FFFFFF', 'C8D4FF', '5A70F0', '1E2C9A', '080C30')
YILAN = ('E8D8F0', 'A888C0', '6A4A88', '3A2450', '0E0818')         # Anko'nun yılanları
ZEHIR = ('E8C8FF', 'B070E0', '7A30A8', '3A1050', '12041A')
SARI = ('FFFFFF', 'FFF8D8', 'FFE070', 'B08820', '2A2008')          # Namikaze hızı
KIZIL = ('FFFFFF', 'FFE0D0', 'F04028', '8A1408', '220402')


def _pof(T, ad, tohum):
    z, s = kare(7)
    def pof(a, i, t):                                            # klon dağılışı: kabaran ak yumru kümesi + kısa ak dikenler
        r = RS(tohum)
        if i == 6: return soluk(a, r)
        b = [.5, .9, 1, 1, .8, .5][i]
        for k in range(7): d = birim(RS(tohum + k).normal(0, 1, 3) + V3(0, 0, .4)); top(a, d * (.25 + t * 1.2), .38 * b, r, ton=(0, 1, 2), n=3, m=7, kon=.025)
        if i < 3: yildiz(a, (0, 0, 0), .8 * b, 7, RS(tohum + 9), .08, .1, (0, 0, 1), cek=False)
    T.parca(ad, z, s, pof, POF)


# ================================================================ Bunshin Taiatari: klonlar belirir, sırayla uçup hedefe yığılır
def j_bunshin_taiatari():
    T = Teknik('bunshin_taiatari'); _pof(T, 'pof', 10)
    z, s = kare(3, 20)
    def hiz(a, i, t):                                            # uçan klonun ardında (-Y) ak-turuncu hız çizgileri
        r = RS(20 + i)
        for k in range(6): x = r.uniform(-.35, .35); h = r.uniform(-.6, .6); y0 = -r.uniform(.3, .7); cizgi(a, (x, y0, h), (x, y0 - r.uniform(1., 1.8), h), .04)
    T.parca('hiz', z, s, hiz, ('FFFFFF', 'FFF4E0', 'E0A060', '8A5020', '201004'), dongu=True)
    z, s = kare(7)
    def yigin(a, i, t):                                          # yığılma darbesi: kara şok dikenleri + yere yayılan toz
        r = RS(30)
        if i == 6: return soluk(a, r)
        b = [.5, 1, .9, .7, .5, .3][i]
        yildiz(a, (0, 0, 0), 1.2 * b, 10, RS(31), .07, .12, (3, 3, 2), cek=False)
        for k in range(4): g = 6.283 * k / 4 + .5; q = .4 + t * 2.5; top(a, (math.cos(g) * q, math.sin(g) * q, -.9), .35 * (1 - i / 7) + .05, r, ton=(2, 2, 2), n=3, m=6)
    T.parca('yigin', z, s, yigin, SOK)
    r = RS(40); T.iz('iz', catlak(r, 1.3, 7, .3, (.2, .4), .3), 1.4, ('6A5440', '2E2218'), '000000', lekeler=[(0, 0, .35, 7)], kalin=.15)
    T.bitir()


# ================================================================ Hagoromo: Tennyo no Mai: göksel kumaşla dönerek süzülür, tüy bıçakları savrulur
def j_hagoromo_tennyo_no_mai():
    T = Teknik('hagoromo_tennyo_no_mai')
    z, s = kare(8, 20)
    def kumas(a, i, t):                                          # bedenin çevresinde iki karşıt göksel kumaş şeridi döner (yükselip alçalan sarmal)
        r = RS(10)
        for j in range(2):
            u = np.linspace(0, 1, 16); g = -6.283 * i / 8 + j * math.pi + u * 2.6; R = .7 + .55 * u; h = .8 + .7 * u + .18 * np.sin(u * 6 + i)
            P = np.c_[np.cos(g) * R, np.sin(g) * R, h]; a.ark(P, .09 * np.sin(np.pi * np.clip(u * .9 + .1, 0, 1)) + .015, .5, oz=.55, kon=.25, kat=3, nab=0, sivri=(1, 1), yan=3)
    T.parca('kumas', z, s, kumas, IPEK, dongu=True)
    z, s = kare(10)
    def tuy(a, i, t):                                            # tüy bıçağı: 0.2 sn'de 2.4 m (+Y) keser, sonra salınarak süzülüp yere yatar
        r = RS(20)
        if i == 9: return soluk(a, r)
        y = 2.4 * min(1, t / .2); zz = -max(0, t - .2) * 1.6; sal = math.sin(t * 14) * .5 * (t > .2)
        c = V3(sal * .3, y, zz); d = birim(V3(sal, 1, -.3 * (t > .2)))
        e = birim(np.cross(d, [0, 0, 1])); q = np.array([c - d * .22, c + e * .06 - d * .05, c + d * .24, c - e * .06 - d * .05])
        n = V3(0, 0, .012); a.kati(np.vstack([q + n, q - n]), [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], kon=.01, tonlar=(0, 1, 2))
        if i < 3: cizgi(a, c - d * .3, c - d * 1.6, .025)
    T.parca('tuy', z, s, tuy, TUY)
    z, s = kare(5)
    def cizik(a, i, t):                                          # isabette ince soluk-mavi çizik
        r = RS(30)
        if i == 4: return soluk(a, r)
        yay(a, (0, 0, 0), (0, 1, 0), (1, 0, .4), .55, -1.1, -1.1 + 2.2 * min(1, (i + 1) / 2), .07 * [.6, 1, .8, .4][i], .03, r, 10, (0, 1, 2))
    T.parca('cizik', z, s, cizik, IPEK)
    T.bitir()


# ================================================================ Konoha Kanransha: iki tekmeyle kaldırır, omzuna atlar, dönme dolap gibi takla atıp yere çakar
def j_konoha_kanransha():
    T = Teknik('konoha_kanransha')
    z, s = kare(6)
    def tekme(a, i, t):                                          # ayağın çizdiği dikey ak-yeşil yay (düzlem: yukarı + ileri)
        r = RS(10)
        if i == 5: return soluk(a, r)
        g1 = -1.3 + 2.75 * min(1, (i + 1) / 2); yay(a, (0, 0, 0), (1, 0, 0), (0, 0, -1), 1.25, -1.3 + max(0, i - 2) * .6, g1, .22 * [.7, 1, 1, .7, .4][i], .06, r, 14, (0, 1, 2))
    T.parca('tekme', z, s, tekme, YAPRAK)
    z, s = kare(6)
    def cizgi_(a, i, t):                                         # havaya fırlatılanın altından yukarı ak çizgiler
        r = RS(20)
        if i == 5: return soluk(a, r)
        for k in range(4): g = r.uniform(0, 6.28); q = r.uniform(.2, .5); z0 = t * 6; cizgi(a, (math.cos(g) * q, math.sin(g) * q, z0), (math.cos(g) * q, math.sin(g) * q, z0 + 3.5 * (1 - i / 6)), .05)
    T.parca('cizgi', z, s, cizgi_, YAPRAK)
    z, s = kare(5)
    def carpma(a, i, t):                                         # darbe çizgileri: kara ince dikenler halka gibi dışa
        r = RS(30)
        if i == 4: return soluk(a, r)
        b = [.6, 1, .9, .5][i]
        for k in range(16): d = birim(RS(31 + k).normal(0, 1, 3)); diken(a, d * (.5 + t * 2) * b, d * (1.6 + t * 4) * b, .05, r, 3, (3, 3, 3))
    T.parca('carpma', z, s, carpma, SOK)
    z, s = kare(6, 20)
    def tekerlek(a, i, t):                                       # ikisinin çevresinde dikey dönen çember yayları (düzlem: yukarı + ileri) + savrulan yapraklar
        r = RS(40)
        for j in range(2): g0 = 6.283 * i / 6 + j * math.pi; yay(a, (0, 0, 0), (1, 0, 0), (0, 0, 1), 1.6, g0, g0 + 1.8, .14, .05, r, 12, (0, 1, 2))
        for k in range(6): g = RS(41 + k).uniform(0, 6.28) + i * .5; p = V3(RS(42 + k).uniform(-.6, .6), math.cos(g) * 1.9, math.sin(g) * 1.9); diken(a, p, p + birim(RS(43 + k).normal(0, 1, 3)) * .16, .05, r, 3, (2, 3, 3))
    T.parca('tekerlek', z, s, tekerlek, YAPRAK, dongu=True)
    z, s = kare(14)
    def cakilis(a, i, t):                                        # baş aşağı çakılış: toz duvarı + kalkan kaya
        r = RS(50)
        if i == 13: return soluk(a, r)
        for k in range(14): g = 6.283 * k / 14; q = .8 + t * 4.5; top(a, (math.cos(g) * q, math.sin(g) * q, .4 + t * .5), .8 * (1 - i / 14) + .1, r, ton=(0, 1, 2), n=3, m=7)
        savrul(a, t, (0, 0, 0), 14, 510, (3., 7.), 2.2, (.06, .22), ton=(1, 2, 3))
    T.parca('cakilis', z, s, cakilis, TOZ)
    z, s = kare(14)
    def yaprak(a, i, t):                                         # çakılışta savrulan yapraklar: yükselir, salınarak düşer
        r = RS(60)
        if i == 13: return soluk(a, r)
        for k in range(14):
            rr = RS(61 + k); d = V3(rr.normal(0, 1), rr.normal(0, 1), 0); vz = rr.uniform(2, 4); u = t; p = d * u * 1.5 + V3(math.sin(u * 9 + k) * .3, 0, .8 + max(-.7, vz * u - 3 * u * u))
            e = birim(rr.normal(0, 1, 3)); diken(a, p - e * .1, p + e * .12, .06, r, 3, (2, 3, 3))
    T.parca('yaprak', z, s, yaprak, YAPRAK)
    r = RS(70); T.iz('iz', catlak(r, 3.4, 8, .35, (.25, .5), .35), 3.6, ('5A4632', '2A1E14'), '000000', lekeler=[(0, 0, 1.0, 9)], kalin=.3)
    T.bitir()


# ================================================================ Jarangeki: altın kesikler, çift diz, iki bilekten fırlayan yılanlar ve zehir
def j_jarangeki():
    T = Teknik('jarangeki')
    z, s = kare(5)
    def kesik(a, i, t):                                          # yatay altın yay (yapanın önünde, 1.5 m)
        r = RS(10)
        if i == 4: return soluk(a, r)
        yay(a, (0, 0, 0), (0, .12, 1), (0, 1, 0), 1.5, -1.1, -1.1 + 2.2 * min(1, (i + 1) / 2), .2 * [.7, 1, .8, .4][i], .05, r, 14, (0, 1, 2))
    T.parca('kesik', z, s, kesik, ALTIN)
    z, s = kare(4)
    def mavi(a, i, t):                                           # kesik ortasından geçen ince lacivert eğik çizgi (yan eksen boyunca 3.6 m)
        r = RS(20)
        if i == 3: return soluk(a, r)
        cizgi(a, (-1.8, 0, -.2), (1.8, 0, .2), .05 * [1, .8, .4][i])
    T.parca('mavi', z, s, mavi, LACIVERT)
    z, s = kare(5)
    def parilti(a, i, t):                                        # isabette altın parıltı yıldızı (dört uzun + kısa dikenler)
        r = RS(30)
        if i == 4: return soluk(a, r)
        b = [.6, 1, .8, .4][i]
        for g in range(4): d = V3(math.cos(g * 1.571), 0, math.sin(g * 1.571)); diken(a, d * .05, d * 1.1 * b, .09 * b, r, 4, (0, 1, 2))
        yildiz(a, (0, 0, 0), .6 * b, 6, RS(31), .12, .25, (0, 1, 2))
    T.parca('parilti', z, s, parilti, ALTIN)
    z, s = kare(5)
    def halka_(a, i, t):                                         # çift dizde öne yayılan altın halka
        r = RS(40)
        if i == 4: return soluk(a, r)
        halka(a, (0, .1 + t * 1.2, 0), (0, 1, 0), .3 + t * 4.5, .14 * (1 - i / 5), .04, r, 16, .15, (0, 1, 2))
    T.parca('halka', z, s, halka_, ALTIN)
    Z = [0, .05, .1, .15, .2, .3, .4, .5, .6, .65, .7, .75, .8]
    def yilan(a, i, t):                                          # bilekten (+Y) 9 m kıvrılarak uzanan yılan: gövde + açık çeneli baş; sonra geri çekilir
        r = RS(50)
        if i == 12: return soluk(a, r)
        L = 9 * (min(1, (t + .05) / .2) if t <= .6 else max(.05, 1 - (t - .6) / .2)); n = max(4, int(L / .35))
        u = np.linspace(0, 1, n); dal = .35 * np.sin(u * 9 - t * 18) * np.minimum(1, u * 4)
        P = np.c_[dal, u * L, .2 * np.sin(u * 5 + t * 9)]; a.ark(P, np.linspace(.05, .11, n), .5, oz=.55, kon=.22, kat=3, nab=0, sivri=(1, 0), yan=6)
        h = P[-1]; d = birim(P[-1] - P[-2])
        diken(a, h, h + d * .32 + V3(0, 0, .09), .1, r, 5, (0, 1, 2), kon=.02)     # üst çene
        diken(a, h, h + d * .28 - V3(0, 0, .1), .08, r, 5, (1, 2, 2), kon=.02)     # alt çene
        for sx in (-1, 1): top(a, h + V3(sx * .08, .05, .08), .03, r, ton=(4, 4, 4), n=3, m=5, kon=.005)
    T.parca('yilan', Z, .85, yilan, YILAN)
    z, s = kare(8)
    def zehir(a, i, t):                                          # ısırıkta fışkıran mor zehir damlaları + yere düşen leke yumrusu
        r = RS(60)
        if i == 7: return soluk(a, r)
        for k in range(12):
            rr = RS(61 + k); d = birim(rr.normal(0, 1, 3) + V3(0, 0, .3)); v = rr.uniform(2, 4.5); p = d * v * t + V3(0, 0, -4.5 * t * t)
            diken(a, p - d * .06, p + d * .12, .05, r, 4, (0, 1, 2))
        for k in range(3): top(a, V3(math.cos(k * 2.1), math.sin(k * 2.1), 0) * (.2 + t * .6), .2 * (1 - i / 8) + .04, r, ton=(1, 2, 3), n=3, m=6)
    T.parca('zehir', z, s, zehir, ZEHIR)
    T.bitir()


# ================================================================ Shunraijin: gözün izleyemeyeceği hızla geçip arkada döner, keser
def j_shunraijin():
    T = Teknik('shunraijin')
    z, s = kare(6)
    def kama(a, i, t):                                           # yol boyu (+Y 0..1, oyunda boyca uzatılır) beş ak-sarı çizgi, ortadakiler kalın; arkadan silinir
        r = RS(10)
        if i == 5: return soluk(a, r)
        for k in range(5):
            w = .1 if k in (2, 3) else .05; y0 = max(0, (i - 1) / 4) * .9; cizgi(a, (0, y0, .4 + k * .32), (0, 1, .4 + k * .32), w * (1 - i / 7))
    T.parca('kama', z, s, kama, SARI)
    z, s = kare(7)
    def toz(a, i, t):
        r = RS(20)
        if i == 6: return soluk(a, r)
        for k in range(5): g = r.uniform(-.7, .7); q = .2 + t * 2.4; top(a, (math.sin(g) * q * .6, -q * .4, .25 + t * 1.6), .3 * (1 - i / 7) + .05, r, ton=(0, 1, 2), n=3, m=6)
    T.parca('toz', z, s, toz, TOZ)
    z, s = kare(6)
    def x(a, i, t):                                              # hedefte kırmızı X kesiği (yapana bakan düzlem)
        r = RS(30)
        if i == 5: return soluk(a, r)
        b = [.6, 1, 1, .7, .4][i]
        for sx in (-1, 1): cizgi(a, (-.9 * sx * .55, 0, -.9 * .84), (.9 * sx * .55, 0, .9 * .84), .14 * b)
        if i < 2: yildiz(a, (0, 0, 0), 1.6 * b, 8, RS(31), .08, .15, (0, 0, 1))
    T.parca('x', z, s, x, KIZIL)
    z, s = kare(6)
    def kesik(a, i, t):                                          # arkada dönüp savurulan ak-kızıl yatay yay
        r = RS(40)
        if i == 5: return soluk(a, r)
        yay(a, (0, 0, 0), (0, 0, 1), (0, 1, 0), 1.6, -1.0, -1.0 + 2.0 * min(1, (i + 1) / 2), .24 * [.7, 1, .9, .5, .3][i], .05, r, 14, (0, 1, 2))
    T.parca('kesik', z, s, kesik, KIZIL)
    T.bitir()


calistir(globals())
