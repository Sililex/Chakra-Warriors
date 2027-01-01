"""Taijutsu grup 13: Tsuchigumo-ryū Hassoku Ken, Yanagi no Mai, Konoha Tsumuji Senpū, Geki Konoha Kongōriki Senpū, Konoha Kaiganshō.
bash bl.sh grup_13.py -- id   Oyun kodu godot/scripts/combat/fx/taijutsu_g13.gd. Kaynaklar refs/<id>/0.png (tsuchigumo sayfası yanlış kare).
"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from tai import *
from grup_7 import yaprak, YAPRAK

AMBER = ('FFFFFF', 'FFF4D8', 'F0C060', '8A5A1C', '1E1006')        # Tsuchigumo: krem-amber darbe (eski renkler c1/c2/c3)
ORUMCEK = ('F0D8A0', 'B08040', '6A4420', '3A2410', '120A04')      # örümcek bacağı silueti: koyu kahve, amber eklem
KEMIK = ('FFFFFF', 'FFFFF6', 'EEE6D2', 'B4A88E', '3A3226')         # Kimimaro kemiği: fildişi (yalnız 2-3. ton; parlamaz)
TSUMUJI = ('FFFFFF', 'F4FAFF', 'C8DEF0', '7C9CB8', '1A2634')       # ref: soluk mavi-ak ışınsal hız çizgileri
GEKI = ('FFFFFF', 'EAFFD8', '98E070', '3A9A30', '0A2008')          # ref: tekmeyi saran yeşil chakra girdabı
KAI = ('FFFFFF', 'EEF6FF', 'B0CCEA', '5A7CA4', '101A2A')           # ref: alttan yükselen soluk mavi alev gibi chakra
TOZ = ('D8B888', 'A8845A', '7A5A3A', '4E3824', '1A120C')
TOZK = ('C0B4A0', '9A8C78', '6E6252', '443A30', '16120E')           # Kaiganshō ref: koyu toprak


def egri_bicak(a, L, egri, en, r, ton=(2, 2, 3), kon=.006):
    """+Y boyunca L boyunda, yana (+X) kıvrılan hilal kemik: kökü kalın, ucu iğne (bant)"""
    D = []; I = []; S = []; K = []
    for u in np.linspace(0, 1, 14):
        p = V3(egri * L * math.sin(u * 1.4) ** 2, L * u, 0); tg = birim(V3(egri * 2.8 * math.sin(u * 1.4) * math.cos(u * 1.4) * 1.4, 1, 0)); nx = V3(tg[1], -tg[0], 0)
        w = en * (1 - u) ** .7 + .004
        D.append(p + nx * w * .25); I.append(p - nx * w); S.append(V3(0, 0, 1)); K.append(w * .35)
    bant(a, D, I, S, K, ton, kon=kon)


# ================================================================ Tsuchigumo-ryū Hassoku Ken: sekiz hızlı darbe; sonda arkada sekiz örümcek bacağı açılır
def j_tsuchigumo_hassoku_ken():
    T = Teknik('tsuchigumo_hassoku_ken')
    z, s = kare(5, 20)
    def darbe(a, i, t):                                          # her darbede: hedefe saplanan sivri amber yıldız + düz yatık şok halkası
        r = RS(10 + i)
        if i == 4: return soluk(a, r)
        b = [.7, 1, .6, .3][i]
        yildiz(a, (0, 0, 0), .75 * b, 9, RS(11), .09, .22, (0, 1, 2), yassi=((0, 1, 0), .35))
        halka(a, (0, -.1, 0), (0, 1, 0), .3 + i * .28, .12 * b, .03, r, 16, .2, (1, 2, 3))
    T.parca('darbe', z, s, darbe, AMBER)
    z, s = kare(4, 20)
    def uzuv(a, i, t):                                           # +Y 0..1 (oyunda uzar): kol/bacak hız yayı, kalın kök, ince uç
        r = RS(20)
        if i == 3: return soluk(a, r)
        for k in range(3):
            x = (k - 1) * .09; P = np.array([[x, 0, 0], [x + .04, .5, .08 * (1 - k * .5)], [x, 1, 0]])
            a.ark(P, [.004, .07 * (1 - i / 4) * (1 - abs(k - 1) * .4), .004], .5, oz=.55, kon=.25, kat=2, nab=0, sivri=(1, 1), yan=4)
    T.parca('uzuv', z, s, uzuv, AMBER)
    z, s = kare(10)
    def bacak(a, i, t):                                          # sekiz eklemli örümcek bacağı yelpazesi (kökü sırtta, uçlar ileri-aşağı kıvrık)
        r = RS(30)
        if i == 9: return soluk(a, r)
        u = min(1, (i + 1) / 3) * (1 - max(0, i - 6) / 3)
        for q in range(8):
            g = (q - 3.5) * .36; sx = math.sin(g); cy = -math.cos(g); y0 = .9 - abs(q - 3.5) * .22
            A = V3(0, 0, 0); B = V3(sx * .9, cy * .9, .55 + y0 * .3) * u; C = B + V3(sx * .9, cy * .9, -.9 - y0 * .4) * u
            a.ark(np.array([A, A * .5 + B * .5, B]), [.08, .07, .055], .5, oz=.35, kon=.22, kat=3, nab=0, sivri=(0, 0), yan=6, ton=0)
            a.ark(np.array([B, B * .5 + C * .5, C]), [.055, .04, .004], .5, oz=.35, kon=.22, kat=3, nab=0, sivri=(0, 1), yan=6, ton=0)
            top(a, B, .085 * max(u, .1), r, ton=(0, 1, 2), n=3, m=6, kon=.008)
    T.parca('bacak', z, s, bacak, ORUMCEK)
    z, s = kare(12)
    def son(a, i, t):                                            # son darbe yere çakar: toz halkası + kesek
        r = RS(40)
        if i == 11: return soluk(a, r)
        if i < 5: halka(a, (0, 0, .05), (0, 0, 1), .7 + i * .65, .3 * (1 - i / 5), .04, r, 20, .12, (0, 1, 2))
        for k in range(8): g = 6.283 * k / 8 + .3; q = .6 + t * 2.6; top(a, (math.cos(g) * q, math.sin(g) * q, .3 + t * .4), .42 * max(0, 1 - i / 11) + .05, r, ton=(1, 2, 3), n=3, m=6)
        savrul(a, t, (0, 0, 0), 12, 45, (3., 5.5), 1.8, (.05, .16), ton=(2, 3, 4))
    T.parca('son', z, s, son, TOZ)
    T.iz('iz', catlak(RS(50), 2.4, 8, .35, (.2, .4), .35), 2.6, ('4A3A2A', '1A120C'), '000000', lekeler=[(0, 0, .55, 7)], kalin=.12)
    T.bitir()


# ================================================================ Yanagi no Mai: avuç, dirsek, omuz, diz ve sırttan fildişi hilal kemik bıçaklar (ref); dönüşte kemik izi
def j_yanagi_no_mai():
    T = Teknik('yanagi_no_mai')
    def kemik(a, i, t):                                          # +Y boyunca 1 m kavisli kemik, kökte eklem yumrusu (oyunda kemiğe yönlenir)
        r = RS(1)
        egri_bicak(a, 1.0, .16, .055, r)
        top(a, (0, .02, 0), .05, r, ton=(2, 2, 3), n=3, m=6, kon=.005, olc=(1, 1.4, 1))
    T.parca('kemik', [0], 1., kemik, KEMIK, dongu=True)
    z, s = kare(5, 20)
    def savurus(a, i, t):                                        # dönerken kemik uçlarının bıraktığı ince fildişi yay (ref: hilal bıçak biçimi)
        r = RS(10)
        if i == 4: return soluk(a, r)
        b = [.6, 1, .6, .3][i]; g0 = math.radians(-110); g1 = g0 + math.radians(220) * min(1, (i + 1) / 2)
        for R_, h in ((1.55, .1), (1.25, -.25), (1.75, .45)):
            yay(a, (0, 0, h), (0, 0, 1), (0, 1, 0), R_, g0 + max(0, i - 1) * .7, g1, .16 * b, .03, r, 16, (1, 2, 3))
    T.parca('savurus', z, s, savurus, KEMIK)
    z, s = kare(8)
    def kiymik(a, i, t):                                         # kesikte savrulan kemik kıymıkları + kırmızı damla
        r = RS(20)
        if i == 7: return soluk(a, r)
        for k in range(8):
            rr = RS(21 + k); d = birim(rr.normal(0, 1, 3) + V3(0, .8, .3)); p = d * t * rr.uniform(2, 4) + V3(0, 0, -3 * t * t)
            diken(a, p, p + d * .14, .02, rr, 3, (2, 2, 3), kon=.004)
    T.parca('kiymik', z, s, kiymik, KEMIK)
    T.bitir()


# ================================================================ Konoha Tsumuji Senpū: havada dönen tekmeler; bedeni saran soluk mavi-ak ışınsal hız çizgileri (ref) + yaprak
def j_konoha_tsumuji_senpu():
    T = Teknik('konoha_tsumuji_senpu')
    z, s = kare(6, 20)
    def burgu(a, i, t):                                          # gövdeyi saran eğik sarmal hız şeritleri + dışa ışınsal çizgiler
        r = RS(10 + i)
        if i == 5: return soluk(a, r)
        b = [.6, 1, .9, .55, .3][i]
        sarmal(a, (0, 0, -.9), (0, 0, 1), 1.9, .95, .7, 1.1, 4, i * .9, .07 * b, r, ton=0)
        for k in range(16):
            rr = RS(30 + k); g = rr.uniform(0, 6.283); h = rr.uniform(-.9, 1.); q0 = rr.uniform(1.1, 1.5); q1 = q0 + rr.uniform(.6, 1.4) * b
            cizgi(a, (math.cos(g) * q0, math.sin(g) * q0, h), (math.cos(g) * q1, math.sin(g) * q1, h + rr.uniform(-.15, .15)), .035 * b)
    T.parca('burgu', z, s, burgu, TSUMUJI)
    z, s = kare(5, 20)
    def tekme(a, i, t):                                          # tek tekme yayı (yatay, 1.6 m) + uçta beyaz parıltı
        r = RS(40)
        if i == 4: return soluk(a, r)
        b = [.6, 1, .6, .3][i]; g0 = math.radians(-120); g1 = g0 + math.radians(200) * min(1, (i + 1) / 2)
        yay(a, (0, 0, 0), (0, 0, 1), (0, 1, 0), 1.6, g0 + max(0, i - 1) * .8, g1, .42 * b, .06, r, 18, (0, 1, 2))
        if i < 2: yildiz(a, (math.cos(g1) * 1.6, math.sin(g1) * 1.6, 0), .45, 6, RS(41), .1, .25, (0, 0, 1))
    T.parca('tekme', z, s, tekme, TSUMUJI)
    z, s = kare(12)
    def yap(a, i, t):                                            # dönen yapraklar
        r = RS(50)
        if i == 11: return soluk(a, r)
        u = t / .8
        for k in range(16):
            rr = RS(51 + k); a0 = 6.283 * k / 16; g = a0 + u * 6.283 * rr.uniform(.8, 1.4); q = .8 + u * 1.6
            yaprak(a, V3(math.cos(g) * q, math.sin(g) * q, rr.uniform(-.6, .8) + u * .8 - u * u * 1.4), V3(-math.sin(g), math.cos(g), .4), rr, .13)
    T.parca('yaprak', z, s, yap, YAPRAK)
    z, s = kare(8)
    def toz(a, i, t):                                            # kalkışta yere yayılan toz halkası
        r = RS(60)
        if i == 7: return soluk(a, r)
        for k in range(7): g = 6.283 * k / 7; q = .4 + t * 3.5; top(a, (math.cos(g) * q, math.sin(g) * q, .2 + t * .3), .3 * (1 - i / 8) + .04, r, ton=(1, 2, 3), n=3, m=6)
    T.parca('toz', z, s, toz, TOZ)
    T.bitir()


# ================================================================ Geki Konoha Kongōriki Senpū: tekmeyi saran yeşil chakra girdabı (ref), huni gibi yükselir, içinde taş ve çimen döner
def j_geki_konoha_kongoriki_senpu():
    T = Teknik('geki_konoha_kongoriki_senpu')
    z, s = kare(6)
    def emme(a, i, t):                                           # önce çevredeki toz merkeze emilir
        r = RS(10)
        if i == 5: return soluk(a, r)
        for k in range(8): g = 6.283 * k / 8 + .2; q = 4.2 * (1 - t * 2.2) + .4; top(a, (math.cos(g) * q, math.sin(g) * q, .3 + t), .45 * (1 - i / 7) + .05, r, ton=(1, 2, 3), n=3, m=6)
    T.parca('emme', z, s, emme, TOZ)
    z, s = kare(16)
    def hortum(a, i, t):                                         # yukarı genişleyen yeşil sarmal perdeler (huni), dönen taş ve çimen
        r = RS(20 + i)
        if i == 15: return soluk(a, r)
        b = min(1, (i + 1) / 3) * (1 - max(0, i - 11) / 4)
        sarmal(a, (0, 0, .1), (0, 0, 1), 5.5 * b + .3, .7, 3.6, 1.6, 5, i * .55, .22 * b + .01, r, ton=0)
        sarmal(a, (0, 0, .1), (0, 0, 1), 4.2 * b + .3, .5, 2.6, 1.3, 3, i * .7 + 1, .12 * b + .01, r, ton=0)
        for k in range(10):
            rr = RS(40 + k); g = rr.uniform(0, 6.283) + t * 9; h = (rr.uniform(0, 1) + t * .9) % 1 * 5 * b; q = .7 + h * .55
            kaya(a, (math.cos(g) * q, math.sin(g) * q, h + .2), rr.uniform(.06, .16), rr, t * 10, (2, 3, 3)) if k < 6 else yaprak(a, (math.cos(g) * q, math.sin(g) * q, h + .2), rr.normal(0, 1, 3), rr, .11)
    T.parca('hortum', z, s, hortum, GEKI)
    z, s = kare(5, 20)
    def tekme(a, i, t):                                          # her tekmede kalın yeşil yay (216 derece) + öne çarpma çizgileri
        r = RS(60)
        if i == 4: return soluk(a, r)
        b = [.6, 1, .6, .3][i]; g0 = math.radians(-108); g1 = g0 + math.radians(216) * min(1, (i + 1) / 2)
        yay(a, (0, 0, 0), (0, 0, 1), (0, 1, 0), 1.7, g0 + max(0, i - 1) * .8, g1, .5 * b, .07, r, 20, (0, 1, 2))
        for k in range(6): rr = RS(61 + k); x, zz = rr.normal(0, .3, 2); cizgi(a, (x, 1.5, zz), (x * 1.6, 1.5 + 1.6 * b, zz * 1.6), .05 * b)
    T.parca('tekme', z, s, tekme, GEKI)
    halkalar = [(np.array([[math.cos(g) * 3.2, math.sin(g) * 3.2] for g in np.linspace(0, 6.283, 40)]), np.full(40, .5))]
    T.iz('iz', halkalar + catlak(RS(70), 3.4, 9, .3, (.2, .4), .3), 4.2, ('5A4A34', '22180E'), '000000', lekeler=[(0, 0, .8, 9)], kalin=.12)
    T.bitir()


# ================================================================ Konoha Kaiganshō: dört yandan darbe; sonda alttan yükselen soluk mavi chakra alevi ile kaya yaran yukarı yumruk (ref)
def j_konoha_kaigansho():
    T = Teknik('konoha_kaigansho')
    z, s = kare(5, 20)
    def darbe(a, i, t):                                          # ara darbe: ak-mavi yıldız + arkadan geçen dik halka
        r = RS(10 + i)
        if i == 4: return soluk(a, r)
        b = [.7, 1, .6, .3][i]
        yildiz(a, (0, 0, 0), .8 * b, 9, RS(11), .1, .22, (0, 1, 2))
        halka(a, (0, .3, 0), (0, 1, 0), .35 + i * .3, .14 * b, .03, r, 16, .2, (1, 2, 3))
    T.parca('darbe', z, s, darbe, KAI)
    z, s = kare(4, 20)
    def hat(a, i, t):                                            # +Y 0..1: konumdan konuma geçişte ak-mavi hız çizgileri
        r = RS(20)
        if i == 3: return soluk(a, r)
        for k in range(5): rr = RS(21 + k); x, zz = rr.normal(0, .18, 2); cizgi(a, (x, 0, zz + .9), (x, 1, zz + .9), .05 * (1 - i / 4))
    T.parca('hat', z, s, hat, KAI)
    z, s = kare(14)
    def yukselis(a, i, t):                                       # son: alttan tepeye kıvrılarak yükselen mavi alev dilleri (ref, 4 m) + kaya parçaları
        r = RS(30 + i)
        if i == 13: return soluk(a, r)
        b = min(1, (i + 1) / 2) * (1 - max(0, i - 8) / 5)
        for k in range(9):
            rr = RS(31 + k); g = rr.uniform(0, 6.283); q = rr.uniform(.2, .8); H = (2.2 + rr.uniform(0, 2)) * b
            A = V3(math.cos(g) * q, math.sin(g) * q, 0); P = [A + V3(math.sin(u * 3 + g + t * 6) * .25 * u, .3 * u, H * u) for u in np.linspace(0, 1, 7)]
            a.ark(np.array(P), [.35 * b, .32 * b, .25 * b, .18 * b, .12 * b, .06 * b, .004], .5, oz=.5, kon=.22, kat=3, nab=0, sivri=(0, 1), yan=6, ton=0)
        savrul(a, t, (0, .4, 0), 14, 80, (5., 8.), 1.2, (.06, .2), ton=(2, 3, 4), yon=(0, .4, 0))
    T.parca('yukselis', z, s, yukselis, KAI)
    z, s = kare(10)
    def toz(a, i, t):
        r = RS(50)
        if i == 9: return soluk(a, r)
        for k in range(8): g = 6.283 * k / 8; q = .6 + t * 3; top(a, (math.cos(g) * q, math.sin(g) * q, .3 + t * .5), .45 * (1 - i / 10) + .05, r, ton=(1, 2, 3), n=3, m=6)
    T.parca('toz', z, s, toz, TOZK)
    T.iz('iz', catlak(RS(60), 2.2, 7, .35, (.2, .4), .35), 2.4, ('3E342A', '16120E'), '000000', lekeler=[(0, 0, .5, 7)], kalin=.12)
    T.bitir()


if __name__ == '__main__': calistir(globals())
