"""Taijutsu grup 15: Konoha Ryūjin, Bakuton Bōgyojutsu, Bijū Hachimaki, Takigakure no Senpū, Uzumaki Nisen Rendan.
bash bl.sh grup_15.py -- id   Oyun kodu godot/scripts/combat/fx/taijutsu_g15.gd. Kaynaklar refs/<id>/0.png.
"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from tai import *
from grup_7 import yaprak, YAPRAK

RYU = ('FFFFFF', 'F0FFFF', 'B4ECF4', '4AA8C4', '082834')           # ref ryujin: camgöbeği-ak rüzgâr ejderi
GOZ = ('FFFFFF', 'FFF8C0', 'FFE060', 'B08820', '2A2008')           # ref: ejderin sarı parlayan gözleri
PATLA = ('FFFFFF', 'FFFCE0', 'FFD870', 'F08020', '3A1404')         # ref bakuton_bogyo: avuçta ak-sarı dikenli patlama, turuncu kıvılcım
OKTO = ('FFF6F0', 'D8B8AC', 'A88478', '6A4A44', '1C1010')          # ref hachimaki: pembe-ten ahtapot kolu, ak vantuz
TAKI = ('FFFFFF', 'EEF8FF', 'B8DCF0', '5E96C0', '0C2030')          # Takigakure: şelale gibi inen ak-mavi sarmal
TURUNCU = ('FFFFFF', 'FFF0D0', 'FFB850', 'D86010', '301004')       # Naruto klon yığılması: turuncu-ak
POF = ('FFFFFF', 'EEF0F6', 'C4C8D6', '8288A0', '1A1C28')
TOZ = ('D8B888', 'A8845A', '7A5A3A', '4E3824', '1A120C')


def _ejder_yol(u, t):
    """ejder gövdesinin ekseni: yerden kıvrılarak 7 m'ye çıkar, tepede öne kıvrılır"""
    h = 7.0 * u; g = u * 5.0 + t * 4
    return V3(math.sin(g) * (.6 + u * .8), math.cos(g) * .4 * u + u * u * 1.6, h)


# ================================================================ Konoha Ryūjin: yerden göğe tekme; burgulu ak-camgöbeği gövdeli, boynuzlu rüzgâr ejderi (ref), yörünge yayları, savrulan taş-yaprak
def j_konoha_ryujin():
    T = Teknik('konoha_ryujin')
    z, s = kare(16)
    def ejder(a, i, t):
        r = RS(10)
        if i == 15: return soluk(a, r)
        L = min(1, (i + 1) / 5); son = max(0, i - 10) / 5
        N = 26; U = np.linspace(max(0, L - .999) + son * .9, L, N)
        P = np.array([_ejder_yol(u, t) for u in U]); w = .55 + .25 * np.sin(np.linspace(0, math.pi, N))
        for k in range(3):                                       # burgulu gövde: üç kıvrık şerit eksen çevresinde
            Q = np.array([P[j] + V3(math.cos(U[j] * 18 + k * 2.1 + t * 9), math.sin(U[j] * 18 + k * 2.1 + t * 9), 0) * w[j] * .8 for j in range(N)])
            a.ark(Q, .22 * (1 - son), .5, oz=.5, kon=.2, kat=3, nab=0, sivri=(1, 0), yan=5, ton=0)
        a.ark(P, w * .5 * (1 - son), .5, oz=.45, kon=.18, kat=3, nab=0, sivri=(1, 0), yan=6, ton=0)
        H = P[-1]; d = birim(P[-1] - P[-2]); x = birim(np.cross(d, [0, 0, 1])) if abs(d[2]) < .95 else V3(1, 0, 0); y = np.cross(x, d)
        if son < .8:
            top(a, H, .75, r, olc=(1, 1, 1), ton=(0, 1, 2), n=4, m=9, kon=.012)
            diken(a, H + d * .4, H + d * 1.6 - y * .2, .3, r, 5, (0, 1, 2), kon=.012)                # burun / çene
            diken(a, H - y * .25 + d * .7, H - y * .7 + d * 1.5, .14, r, 4, (0, 1, 2), kon=.01)      # alt çene açık
            for sx in (-1, 1):
                diken(a, H + x * sx * .35 + y * .3, H + x * sx * 1.0 + y * 1.3 - d * .6, .1, r, 4, (0, 1, 2), kon=.01, egri=.3)   # boynuz
                for q in range(3): diken(a, H + x * sx * .5, H + x * sx * (1.1 + q * .2) - d * (.3 + q * .3) - y * q * .2, .06, r, 3, (1, 1, 2), kon=.008)  # yele
    T.parca('ejder', z, s, ejder, RYU)
    def goz(a, i, t):
        r = RS(20)
        if i == 15: return soluk(a, r)
        L = min(1, (i + 1) / 5); son = max(0, i - 10) / 5
        if son >= .8: return soluk(a, r)
        P1 = _ejder_yol(L, t); P0 = _ejder_yol(L - .02, t); d = birim(P1 - P0); x = birim(np.cross(d, [0, 0, 1])) if abs(d[2]) < .95 else V3(1, 0, 0); y = np.cross(x, d)
        for sx in (-1, 1): top(a, P1 + x * sx * .42 + y * .3 + d * .45, .13, r, olc=(1.4, 1, .7), ton=(0, 0, 1), n=3, m=6, kon=.006)
    T.parca('goz', z, s, goz, GOZ)
    z, s = kare(14)
    def yorunge(a, i, t):                                        # gövde çevresinde dönen ince camgöbeği yörünge yayları + kapılıp yükselen taş ve yaprak
        r = RS(30)
        if i == 13: return soluk(a, r)
        b = min(1, (i + 1) / 3) * (1 - max(0, i - 9) / 4)
        for k in range(4):
            nr = dondur(np.array([[0, 0, 1.]]), (1, 0, 0), .5 + k * .35)[0]; nr = dondur(np.array([nr]), (0, 0, 1), k * 1.6 + t * 3)[0]
            yay(a, (0, 0, 2 + k * 1.2), nr, (1, 0, 0), 2.4 + k * .3, t * 6 + k, t * 6 + k + 3.2 * b, .1 * b + .01, .02, r, 18, (0, 0, 1))
        for k in range(10):
            rr = RS(40 + k); g = rr.uniform(0, 6.28) + t * 7; h = (rr.uniform(0, 1) + t * 1.2) % 1 * 6; q = 1 + h * .15
            kaya(a, (math.cos(g) * q, math.sin(g) * q, h), rr.uniform(.05, .13), rr, t * 9, (2, 3, 3)) if k < 6 else yaprak(a, (math.cos(g) * q, math.sin(g) * q, h), rr.normal(0, 1, 3), rr, .12)
    T.parca('yorunge', z, s, yorunge, RYU)
    z, s = kare(10)
    def toz(a, i, t):
        r = RS(50)
        if i == 9: return soluk(a, r)
        for k in range(8): g = 6.283 * k / 8; q = .6 + t * 3.4; top(a, (math.cos(g) * q, math.sin(g) * q, .3 + t * .3), .45 * (1 - i / 10) + .05, r, ton=(1, 2, 3), n=3, m=6)
        savrul(a, t, (0, 0, 0), 10, 55, (4., 7.), 1.4, (.05, .15), ton=(2, 3, 4))
    T.parca('toz', z, s, toz, TOZ)
    T.iz('iz', catlak(RS(60), 2.2, 7, .35, (.2, .4), .35), 2.4, ('4A3A2A', '1A120C'), '000000', lekeler=[(0, 0, .45, 7)], kalin=.12)
    T.bitir()


# ================================================================ Bakuton: Bōgyojutsu: 5 sn bedeni saran patlayıcı chakra kıvılcımları; yakın vuran an avuçta ak-sarı patlama (ref)
def j_bakuton_bogyo():
    T = Teknik('bakuton_bogyo')
    z, s = kare(6, 15)
    def kalkan(a, i, t):                                         # beden çevresinde dönen altı sarı-turuncu kıvılcım düğümü + aralarında kırık çizgi (döngü)
        r = RS(10 + i)
        for k in range(6):
            g = 6.283 * k / 6 + i * .35; p = V3(math.cos(g) * .8, math.sin(g) * .8, math.sin(k * 1.7 + i) * .3)
            yildiz(a, p, .2 + .06 * math.sin(i * 2 + k), 6, RS(20 + k + i), .14, .35, (0, 1, 2))
            for q in range(3): rr = RS(40 + k * 3 + q + i * 18); d = birim(rr.normal(0, 1, 3)); a.kivilcim(p + d * .12, d, rr.uniform(.12, .3), .015, ton=1)
    T.parca('kalkan', z, s, kalkan, PATLA, dongu=True)
    z, s = kare(7, 20)
    def patlama(a, i, t):                                        # ak-sarı dikenli patlama yıldızı + turuncu kıvılcım saçılması + yana açılan şok halkası
        r = RS(50)
        if i == 6: return soluk(a, r)
        b = [.7, 1, .9, .6, .35, .2][i]
        yildiz(a, (0, 0, 0), 1.4 * b, 16, RS(51), .11, .3, (0, 1, 2))
        halka(a, (0, .2, 0), (0, 1, 0), .5 + i * .5, .22 * b, .04, r, 18, .15, (1, 2, 3))
        for k in range(18): rr = RS(60 + k); d = birim(rr.normal(0, 1, 3) + V3(0, .8, 0)); p = d * (.3 + t * rr.uniform(4, 8)) + V3(0, 0, -2 * t * t); a.kivilcim(p, d, .25 * (1 - i / 7) + .03, .02, ton=2)
    T.parca('patlama', z, s, patlama, PATLA)
    T.bitir()


def _kol(a, P, w, r, vantuz=True):
    """ahtapot kolu: P[n,3] ekseni, w kökte kalınlık; alt yüzde ak vantuz halkaları"""
    n = len(P); W = w * np.linspace(1, .15, n)
    a.ark(P, W, .5, oz=.3, kon=.12, kat=3, nab=0, sivri=(0, 1), yan=7, ton=1)
    if vantuz:
        for j in range(1, n - 1, 2):
            d = birim(P[j + 1] - P[j - 1]); x = birim(np.cross(d, [0, 0, 1])) if abs(d[2]) < .9 else V3(1, 0, 0); y = np.cross(d, x)
            halka(a, P[j] - y * W[j] * .92, -y, W[j] * .32, W[j] * .14, W[j] * .05, r, 8, 0, (0, 0, 1))


# ================================================================ Bijū Hachimaki: ahtapot kolları hedefe uzanır, sarılır sıkar, fırlatır (ref: vantuzlu pembe-ten kollar)
def j_biju_hachimaki():
    T = Teknik('biju_hachimaki')
    z, s = kare(9)
    def uzan(a, i, t):                                           # +Y 0..1 (oyunda hedefe uzar): kıvrılarak uzanan tek kol
        r = RS(10)
        if i == 8: return soluk(a, r)
        L = min(1, (i + 1) / 4); u = np.linspace(0, L, 16)
        P = np.stack([np.sin(u * 7 + i * .5) * .25 * u, u, np.sin(u * 5) * .3 + u * (1 - u) * .8], 1)
        _kol(a, P, .32, r)
    T.parca('uzan', z, s, uzan, OKTO)
    z, s = kare(10)
    def sar(a, i, t):                                            # hedefin çevresinde yükselen sarmal kol sargısı (ref: üst üste kat kat sarılmış kol)
        r = RS(20)
        if i == 9: return soluk(a, r)
        b = min(1, (i + 1) / 4); sk = 1 - .15 * min(1, max(0, i - 3) / 3)
        for k in range(2):
            u = np.linspace(0, b, 30); g = u * 6.283 * 2.6 + k * math.pi; R_ = (.75 - u * .15) * sk
            P = np.stack([np.cos(g) * R_, np.sin(g) * R_, .1 + u * 2.3 + k * .18], 1)
            _kol(a, P, .26, r)
    T.parca('sar', z, s, sar, OKTO)
    z, s = kare(6, 20)
    def sik(a, i, t):                                            # sıkıp fırlatışta ak çarpma yıldızı + yukarı çizgiler
        r = RS(30)
        if i == 5: return soluk(a, r)
        b = [.6, 1, .8, .5, .25][i]
        yildiz(a, (0, 0, 0), 1.2 * b, 12, RS(31), .1, .22, (0, 0, 1))
        for k in range(8): rr = RS(32 + k); x, y = rr.normal(0, .4, 2); cizgi(a, (x, y, .3), (x * 1.2, y * 1.2, .3 + 2.5 * b), .05 * b)
    T.parca('sik', z, s, sik, ('FFFFFF', 'FFF4EE', 'E8C8B8', '8A6458', '1C1010'))
    T.bitir()


# ================================================================ Takigakure no Senpū: şelale gibi dönerek inen tekmeler; aşağı akan sarmal perde, düşen dikey çizgiler, inişte basınç halkası
def j_takigakure_no_senpu():
    T = Teknik('takigakure_no_senpu')
    z, s = kare(5, 20)
    def donus(a, i, t):                                          # aşağı akan sarmal şeritler (yukarıdan aşağı 2.4 m) + düşen dikey çizgiler
        r = RS(10 + i)
        if i == 4: return soluk(a, r)
        b = [.7, 1, .8, .4][i]
        sarmal(a, (0, 0, 1.6), (0, 0, -1), 2.4, .5, 1.3, 1.2, 4, -i * 1.1, .1 * b, r, ton=0)
        for k in range(10): rr = RS(20 + k); g = rr.uniform(0, 6.283); q = rr.uniform(.8, 1.4); h = 1.6 - t * 8 - rr.uniform(0, 1); cizgi(a, (math.cos(g) * q, math.sin(g) * q, h), (math.cos(g) * q, math.sin(g) * q, h + rr.uniform(.8, 1.5)), .04 * b)
    T.parca('donus', z, s, donus, TAKI)
    z, s = kare(12)
    def inis(a, i, t):                                           # iniş: yere yatık basınç halkası + yassı yayılan toz eteği + kalkan plakalar
        r = RS(40)
        if i == 11: return soluk(a, r)
        if i < 5:
            halka(a, (0, 0, .05), (0, 0, 1), .6 + i * .7, .34 * (1 - i / 5), .04, r, 22, .1, (0, 1, 2))
            halka(a, (0, 0, .06), (0, 0, 1), .3 + i * .5, .22 * (1 - i / 5), .03, r, 16, .1, (0, 0, 1))
        for k in range(10): g = 6.283 * k / 10; q = .7 + t * 3.6; top(a, (math.cos(g) * q, math.sin(g) * q, .15 + t * .2), .4 * (1 - i / 12) + .04, r, olc=(1.3, 1.3, .5), ton=(1, 2, 3), n=3, m=6)
    T.parca('inis', z, s, inis, TAKI)
    z, s = kare(12)
    def plaka(a, i, t):
        r = RS(50)
        if i == 11: return soluk(a, r)
        savrul(a, t, (0, 0, 0), 14, 70, (3., 6.), 2., (.06, .2), ton=(1, 2, 3))
    T.parca('plaka', z, s, plaka, TOZ)
    T.iz('iz', catlak(RS(60), 2.0, 7, .35, (.2, .4), .3), 2.2, ('4A3A2A', '1A120C'), '000000', lekeler=[(0, 0, .5, 7)], kalin=.12)
    T.bitir()


# ================================================================ Uzumaki Nisen Rendan: dalga dalga gölge klon (gerçek beden kopyaları); belirişte küçük pof, sonda turuncu-ak yığılma çarpması
def j_uzumaki_nisen_rendan():
    T = Teknik('uzumaki_nisen_rendan')
    z, s = kare(6, 20)
    def pof(a, i, t):                                            # klon belirip kaybolurken küçük ak pof (dışa dönük yumrular + kısa çizgiler)
        r = RS(10)
        if i == 5: return soluk(a, r)
        b = [.6, 1, .8, .5, .25][i]
        for k in range(7): d = birim(RS(11 + k).normal(0, 1, 3)); top(a, d * (.25 + t * 1.6), .3 * b + .03, r, ton=(0, 1, 2), n=3, m=6)
    T.parca('pof', z, s, pof, POF)
    z, s = kare(4, 20)
    def hiz(a, i, t):                                            # +Y 0..1: klonun atılış yolu, turuncu-ak hız çizgileri
        r = RS(20)
        if i == 3: return soluk(a, r)
        for k in range(4): rr = RS(21 + k); x, h = rr.normal(0, .2), rr.uniform(.4, 1.4); cizgi(a, (x, 0, h), (x, 1, h), .05 * (1 - i / 4))
    T.parca('hiz', z, s, hiz, TURUNCU)
    z, s = kare(5, 20)
    def vurus(a, i, t):
        r = RS(30)
        if i == 4: return soluk(a, r)
        yildiz(a, (0, 0, 0), .7 * [.6, 1, .5, .25][i], 8, RS(31), .1, .22, (0, 1, 2))
    T.parca('vurus', z, s, vurus, TURUNCU)
    z, s = kare(12)
    def yigin(a, i, t):                                          # bitiriş: büyük turuncu-ak yıldız + yer halkası + kalkan taş ve toz
        r = RS(40)
        if i == 11: return soluk(a, r)
        b = [.6, 1, .95, .8, .6, .4, .2][i] if i < 7 else 0
        if b: yildiz(a, (0, 0, 1), 2.4 * b, 16, RS(41), .1, .2, (0, 1, 2))
        if i < 5: halka(a, (0, 0, .06), (0, 0, 1), .8 + i * .75, .34 * (1 - i / 5), .04, r, 22, .1, (1, 2, 3))
    T.parca('yigin', z, s, yigin, TURUNCU)
    def toz(a, i, t):
        r = RS(45)
        if i == 11: return soluk(a, r)
        for k in range(8): g = 6.283 * k / 8; q = .8 + t * 3; top(a, (math.cos(g) * q, math.sin(g) * q, .3 + t * .4), .45 * (1 - i / 12) + .05, RS(50), ton=(1, 2, 3), n=3, m=6)
        savrul(a, t, (0, 0, 0), 10, 60, (3., 6.), 1.8, (.05, .15), ton=(2, 3, 4))
    T.parca('toz', z, s, toz, TOZ)
    T.iz('iz', catlak(RS(70), 3.2, 8, .35, (.2, .4), .35), 3.4, ('4A3A2A', '1A120C'), '000000', lekeler=[(0, 0, .6, 7)], kalin=.12)
    T.bitir()


if __name__ == '__main__': calistir(globals())
