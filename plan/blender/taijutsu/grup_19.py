"""Taijutsu grup 19: Fōmēshon Ino–Shika–Chō, Nikudan Yōyō, Shinken Shirahadori, Kusakage-ryū Happa Shō.
bash bl.sh grup_19.py -- id   Oyun kodu godot/scripts/combat/fx/taijutsu_g19.gd. Kaynaklar refs/<id>/0.png.
"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from tai import *

GOLGE = ('24242C', '1A1A20', '121216', '0A0A0C', '000000')          # ref formation: yerde kara gölge bağı (parlamaz)
ZIHIN = ('FFFFFF', 'FFF8D0', 'FFE070', 'B08820', '2A2008')          # Shinranshin: sarı zihin çizgisi
KOL = ('FFE8D8', 'F0C8B0', 'D8A488', '9A6A58', '2A1610')            # ref: Chōji'nin dev yumruğu (ten)
SARGI = ('FFFFFF', 'F4F4F0', 'D8D8D4', '8A8A86', '1C1C1A')          # ref: koldaki ak sargı bantları
TOP = ('B88A64', '8A5A3C', '5A3620', '2E1A0C', '120804')            # ref nikudan_yoyo: kahve taramalı et gülle
AVUC = ('FFFFFF', 'FFF8E8', 'F0E0C0', 'A89060', '2A2010')           # Shirahadori: avuçlar arasında ak-altın kıvılcım
YESILAK = ('FFFFFF', 'F4FFF0', 'C8ECC0', '6AA060', '102010')        # Kusakage (Ot Gölgesi): ak-yeşil avuç izi
TOZ = ('D8B888', 'A8845A', '7A5A3A', '4E3824', '1A120C')


# ================================================================ Fōmēshon Ino–Shika–Chō: gölge bağı (ref: yerde kara gölge kolları), zihin çizgisi, gökten dev sargılı yumruk
def j_formation_ino_shika_cho():
    T = Teknik('formation_ino_shika_cho')
    z, s = kare(4, 15)
    def golge(a, i, t):                                          # +Y 0..1 (oyunda hedefe uzar): yerde yassı kara gölge şeridi, kenarları dalgalı (döngü)
        r = RS(10 + i)
        u = np.linspace(0, 1, 16); P = np.stack([np.sin(u * 9 + i) * .08, u, np.full(16, .03)], 1)
        bant(a, P + V3(.22, 0, 0), P - V3(.22, 0, 0), np.tile(V3(0, 0, 1), (16, 1)), .015, (0, 1, 2), kon=.004)
        for k in range(5): rr = RS(20 + k + i * 5); y = rr.uniform(.1, .9); sx = rr.choice([-1, 1]); diken(a, V3(sx * .2, y, .03), V3(sx * .55, y + rr.uniform(-.1, .1), .03), .05, rr, 3, (1, 1, 2), kon=.004)
    T.parca('golge', z, s, golge, GOLGE, dongu=True)
    z, s = kare(4, 15)
    def bag(a, i, t):                                            # hedefin ayağında gölge halkası (döngü)
        r = RS(30 + i)
        halka(a, (0, 0, .03), (0, 0, 1), .75, .3, .015, r, 18, .05, (0, 1, 2), dalga=.12)
    T.parca('bag', z, s, bag, GOLGE, dongu=True)
    z, s = kare(5, 20)
    def zihin(a, i, t):                                          # +Y 0..1: kullanıcıdan hedefe ince sarı zihin çizgisi
        r = RS(40)
        if i == 4: return soluk(a, r)
        cizgi(a, (0, 0, 0), (0, 1, 0), .05 * [.6, 1, .7, .3][i], kat=2)
    T.parca('zihin', z, s, zihin, ZIHIN)
    def yumruk(a, i, t):                                         # dev yumruk (aşağı bakar) + yukarı uzanan kol; kolda ak sargı bantları (ref)
        r = RS(50)
        top(a, (0, 0, 0), 1.3, r, olc=(1.1, 1., 1.25), ton=(1, 2, 3), n=6, m=12, kon=.02, boz=.02)
        for k in range(4): top(a, (-.75 + k * .5, .85, -.7), .32, RS(51 + k), olc=(1, 1.2, .9), ton=(1, 2, 3), n=4, m=8, kon=.012)   # parmak boğumları
        a.ark(np.array([[0, -.2, .9], [0, -.6, 3.2], [0, -1.0, 6.5]]), [1.0, 1.05, 1.1], .5, oz=.3, kon=.12, kat=3, nab=0, sivri=(0, 0), yan=10, ton=1)
    T.parca('yumruk', [0], 1., yumruk, KOL, dongu=True)
    def sargi(a, i, t):
        r = RS(60)
        for k in range(6): h = 1.4 + k * .85; halka(a, (0, -.25 - h * .12, h), (0, -.12, 1), 1.08, .22, .1, r, 16, 0, (1, 2, 3), egim=1.)
    T.parca('sargi', [0], 1., sargi, SARGI, dongu=True)
    z, s = kare(14)
    def carpma(a, i, t):                                         # yumruk çakılışı: yere yatık iki halka, kalkan kaya levhalar, toz
        r = RS(70)
        if i == 13: return soluk(a, r)
        if i < 6:
            halka(a, (0, 0, .06), (0, 0, 1), 1.2 + i * 1.0, .45 * (1 - i / 6), .06, r, 24, .1, (0, 1, 2))
            halka(a, (0, 0, .08), (0, 0, 1), .8 + i * .7, .3 * (1 - i / 6), .05, r, 20, .1, (1, 2, 3))
        for k in range(10): g = 6.283 * k / 10; q = 1.2 + t * 3.5; top(a, (math.cos(g) * q, math.sin(g) * q, .35 + t * .4), .55 * (1 - i / 14) + .05, r, ton=(1, 2, 3), n=3, m=6)
        savrul(a, t, (0, 0, 0), 14, 90, (4., 7.), 2., (.07, .22), ton=(2, 3, 4))
    T.parca('carpma', z, s, carpma, TOZ)
    z, s = kare(8)
    def gelis(a, i, t):                                          # takım arkadaşının yanına varışı: ayak dibinde savrulan toz yayı
        r = RS(80)
        if i == 7: return soluk(a, r)
        for k in range(5): g = 6.283 * k / 5; q = .3 + t * 2; top(a, (math.cos(g) * q, math.sin(g) * q, .15 + t * .2), .25 * (1 - i / 8) + .03, r, ton=(1, 2, 3), n=3, m=6)
    T.parca('gelis', z, s, gelis, TOZ)
    T.iz('iz', catlak(RS(90), 3.6, 10, .4, (.2, .4), .4), 3.8, ('4A3A2A', '1A120C'), '000000', lekeler=[(0, 0, 1.3, 9)], kalin=.14)
    T.bitir()


# ================================================================ Nikudan Yōyō: kahve taramalı dev et gülle (ref), kara gölge ipiyle yoyo gibi gider gelir
def j_nikudan_yoyo():
    T = Teknik('nikudan_yoyo'); R = 2.0
    z, s = kare(8, 30)
    def top_(a, i, t):                                           # dikey taramalı (ref) küre, X ekseninde döner
        r = RS(5); th = -6.283 * i / 8
        top(a, (0, 0, 0), R, r, ton=(0, 1, 1), n=10, m=20, kon=.04, boz=.008)
        for k in range(34):
            rr = RS(100 + k); g = rr.uniform(0, 6.283); f0 = rr.uniform(-1.2, .9); L = rr.uniform(.3, .7)
            P = np.array([V3(math.cos(f) * math.cos(g), math.cos(f) * math.sin(g), math.sin(f)) * R * 1.01 for f in np.linspace(f0, f0 + L, 4)])
            a.ark(dondur(P, (1, 0, 0), th), .03, .5, oz=.3, kon=.1, kat=2, nab=0, sivri=(1, 1), yan=3, ton=3)
    T.parca('top', z, s, top_, TOP, dongu=True)
    def ip(a, i, t):                                             # +Y 0..1 (oyunda her kare uzar): kara gölge ipi
        a.ark(np.array([[0, 0, 0], [0, .5, 0], [0, 1, 0]]), .05, .5, oz=.3, kon=.1, kat=2, nab=0, sivri=(0, 0), yan=5, ton=1)
    T.parca('ip', [0], 1., ip, GOLGE, dongu=True)
    z, s = kare(10)
    def carpma(a, i, t):                                         # isabette yöne doğru toz püskürmesi + dik halka + kesek
        r = RS(30)
        if i == 9: return soluk(a, r)
        if i < 4: halka(a, (0, .4, 1.2), (0, 1, 0), 1.0 + i * .7, .3 * (1 - i / 4), .05, r, 20, .12, (1, 2, 3))
        for k in range(7): rr = RS(31 + k); top(a, (rr.normal(0, .6), .5 + t * 3 * rr.uniform(.7, 1.3), .3 + t * .6), .4 * (1 - i / 10) + .05, r, ton=(1, 2, 3), n=3, m=6)
        savrul(a, t, (0, 0, 0), 6, 40, (2.5, 4.5), 1.2, (.05, .14), ton=(2, 3, 4), yon=(0, 1, 0))
    T.parca('carpma', z, s, carpma, TOZ)
    z, s = kare(8)
    def donus(a, i, t):                                          # gülle sahibine dönünce ayakta toz halkası
        r = RS(50)
        if i == 7: return soluk(a, r)
        for k in range(8): g = 6.283 * k / 8; q = .5 + t * 2.4; top(a, (math.cos(g) * q, math.sin(g) * q, .2 + t * .3), .35 * (1 - i / 8) + .04, r, ton=(1, 2, 3), n=3, m=6)
    T.parca('donus', z, s, donus, TOZ)
    T.bitir()


# ================================================================ Shinken Shirahadori: avuçlar açık bekler; yakalanınca bıçak avuçlar arasında durur, ak-altın kıvılcım
def j_shinken_shirahadori():
    T = Teknik('shinken_shirahadori')
    z, s = kare(6, 20)
    def yakala(a, i, t):                                         # yakalama anı: iki yana yassı (avuç düzlemi) ak kıvılcım yelpazesi + çelik çınlama halkası
        r = RS(10)
        if i == 5: return soluk(a, r)
        b = [.6, 1, .8, .5, .25][i]
        for sx in (-1, 1):
            for k in range(6): rr = RS(11 + k + (sx + 1) * 3); d = birim(V3(sx, rr.normal(0, .5), rr.normal(0, .6))); a.kivilcim(d * .1, d, (.3 + rr.uniform(0, .4)) * b, .02, ton=0)
        halka(a, (0, 0, 0), (1, 0, 0), .2 + i * .25, .08 * b, .02, r, 14, .2, (0, 1, 2))
        yildiz(a, (0, 0, 0), .35 * b, 6, RS(20), .1, .3, (0, 0, 1), yassi=((1, 0, 0), .2))
    T.parca('yakala', z, s, yakala, AVUC)
    T.bitir()


# ================================================================ Kusakage-ryū Happa Shō: kalabalıkta yan adımlarla süzülme; her darbede ak-yeşil avuç izi, sonda boyundaki baskı noktası
def j_kusakage_happasho():
    T = Teknik('kusakage_happasho')
    z, s = kare(5, 20)
    def adim(a, i, t):                                           # +Y 0..1 kısa süzülme izi: ince ak-yeşil yaprak biçimli çizgiler
        r = RS(10)
        if i == 4: return soluk(a, r)
        for k in range(3): rr = RS(11 + k); x, h = rr.normal(0, .15), .6 + k * .35; cizgi(a, (x, 0, h), (x, 1, h), .05 * (1 - i / 5))
    T.parca('adim', z, s, adim, YESILAK)
    z, s = kare(5, 20)
    def darbe(a, i, t):                                          # avuç darbesi: yassı açık el biçimli beş dilli yıldız + dik halka
        r = RS(20)
        if i == 4: return soluk(a, r)
        b = [.6, 1, .6, .3][i]
        for k in range(5): g = math.radians(-60 + k * 30); d = V3(math.sin(g), .3, math.cos(g)); diken(a, d * .1, d * (.6 + .15 * (k == 2)) * b, .07 * b + .01, r, 4, (0, 1, 2))
        halka(a, (0, .2, 0), (0, 1, 0), .3 + i * .3, .12 * b, .03, r, 14, .2, (1, 2, 3))
    T.parca('darbe', z, s, darbe, YESILAK)
    z, s = kare(8, 20)
    def nokta(a, i, t):                                          # son: boyundaki baskı noktasına batan iğne ışın + içe çöken halka
        r = RS(30)
        if i == 7: return soluk(a, r)
        b = [.5, 1, .9, .7, .5, .3, .15][i]
        halka(a, (0, 0, 0), (0, 1, 0), .9 * (1 - t * 1.6) + .08, .1 * b, .02, r, 16, .1, (0, 1, 2))
        for k in range(6): g = 6.283 * k / 6; d = V3(math.cos(g), 0, math.sin(g)); diken(a, d * .9 * b, d * .05, .05 * b + .005, r, 3, (0, 0, 1))
        yildiz(a, (0, 0, 0), .3 * b, 6, RS(31), .12, .3, (0, 0, 1))
    T.parca('nokta', z, s, nokta, ('FFFFFF', 'EEF6FF', 'C0D8F0', '6A88B0', '101828'))
    T.bitir()


if __name__ == '__main__': calistir(globals())
