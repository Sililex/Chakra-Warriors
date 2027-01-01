"""Taijutsu grup 4: Raikō, Chōkōkyaku, Ryūbikyaku, Tenkoku, Jikoku.  bash bl.sh grup_4.py -- id
Oyun kodu godot/scripts/combat/fx/taijutsu_g4.gd. Kubikiribōchō izleri eski _cleaver_arc / _kubi_trail yolunun birebir aynısı."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from tai import *

HIRAI = ('FFFFFF', 'FFF6C0', 'FFD030', 'B07A10', '201404')        # Minato'nun sarı parıltısı
MUHUR = ('FFF6C0', 'FFD030', 'B07A10', '1A1206', '2A1C04')        # Hiraishin formülü: sarı halka, kara yazı
ALTIN = ('FFFFFF', 'FFE8B0', 'FFA830', 'B05A10', '281002')
TOZ = ('D8B888', 'A8845A', '7A5A3A', '4E3824', '1A120C')
CELIK = ('FFFFFF', 'E4ECF4', 'A8B8C8', '5C6C80', '10141C')
BUZ = ('FFFFFF', 'DCEAF8', '98B4D8', '4A6A98', '0C1424')
KAN = ('FFFFFF', 'EEE4E4', 'B8A0A4', '6A3A44', '180A0C')
AK = ('FFFFFF', 'FFF6E8', 'E8D0A8', '1A1410', '0A0806')


def _kubi_parca(T, ad, prm, renk, n=7):
    z, s = kare(n)
    def ciz(a, i, t):                                            # savuruş: önce yay boyunca açılır, sonra kuyruktan silinir
        r = RS(len(ad))
        if i == n - 1: return soluk(a, r)
        u1 = min(1, (i + 1) / 2.5); u0 = max(0, (i - 2) / (n - 3)) * .95
        kubi(a, *prm, u0=u0, u1=max(u1, u0 + .05), ton=(0, 1, 2), kal=.05 * (1 - i / n) + .02)
    T.parca(ad, z, s, ciz, renk)


def _patla(T, ad, renk, R, tohum, n_=9):
    z, s = kare(5)
    def ciz(a, i, t):
        r = RS(tohum)
        if i == 4: return soluk(a, r)
        b = [.6, 1, .8, .45][i]; yildiz(a, (0, 0, 0), R * b, n_, RS(tohum + 1), .12, .25, (0, 1, 2), yassi=((0, 1, 0), .4))
    T.parca(ad, z, s, ciz, renk)


# ================================================================ Raikō (Minato): kunai kesikleri, dönen tekmeler, diz, yukarıdan topuk
def j_raiko():
    T = Teknik('raiko')
    z, s = kare(5)
    def cakim(a, i, t):                                          # sarı parıltıyla yer değiştirme: +Y 0..1 (oyunda boyca uzar) ince çizgi + iki uçta söner baklava
        r = RS(10)
        if i == 4: return soluk(a, r)
        b = [1, .8, .5, .25][i]; cizgi(a, (0, 0, 1), (0, 1, 1), .05 * b)
        for y in (0, 1): yildiz(a, (0, y, 1), .7 * b, 6, RS(11 + y), .12, .3, (0, 1, 2))
    T.parca('cakim', z, s, cakim, HIRAI)
    z, s = kare(7)
    def muhur(a, i, t):                                          # varılan yerde yerde açılıp kapanan formül halkası + dışa dönük kara yazı dişleri
        r = RS(20)
        if i == 6: return soluk(a, r)
        b = [.5, 1, 1, .9, .7, .4][i]
        halka(a, (0, 0, .03), (0, 0, 1), 1.0 * b, .1, .02, r, 24, 0, (0, 1, 1))
        for k in range(10): g = 6.283 * k / 10 + i * .1; d = V3(math.cos(g), math.sin(g), 0); diken(a, d * 1.05 * b + V3(0, 0, .03), d * 1.45 * b + V3(0, 0, .03), .05, r, 3, (3, 3, 3))
    T.parca('muhur', z, s, muhur, MUHUR)
    z, s = kare(5)
    def kesik(a, i, t):                                          # kunai yayı (yatay düzlem; oyunda eğilir)
        r = RS(30)
        if i == 4: return soluk(a, r)
        yay(a, (0, 0, 0), (0, 0, 1), (0, 1, 0), 1.0, -1.3, -1.3 + 2.6 * min(1, (i + 1) / 2), .16 * [.7, 1, .8, .4][i], .04, r, 14, (0, 1, 2))
    T.parca('kesik', z, s, kesik, HIRAI)
    z, s = kare(5)
    def tekme(a, i, t):                                          # dönen tekme: bedenin çevresinde neredeyse tam yatay halka
        r = RS(40)
        if i == 4: return soluk(a, r)
        g1 = 6.0 * min(1, (i + 1) / 2); yay(a, (0, 0, 0), (0, 0, 1), (0, 1, 0), 1.15, max(0, i - 2) * 2.5, g1, .22 * [.7, 1, .8, .4][i], .05, r, 22, (0, 1, 2))
    T.parca('tekme', z, s, tekme, ALTIN)
    z, s = kare(5)
    def diz(a, i, t):                                            # dizle çeneye: ileri-yukarı kalın çizgi demeti
        r = RS(50)
        if i == 4: return soluk(a, r)
        for k in range(3): x = (k - 1) * .15; cizgi(a, (x, .6, .6), (x * 1.5, .9, 2.6), .14 * [.7, 1, .7, .3][i] * (1.3 if k == 1 else .8))
    T.parca('diz', z, s, diz, ALTIN)
    z, s = kare(8)
    def topuk(a, i, t):                                          # yukarıdan inen dikey topuk yayı + yerde sarı şok halkası
        r = RS(60)
        if i == 7: return soluk(a, r)
        if i < 5: yay(a, (0, -.3, .4), (1, 0, 0), (0, 0, 1), 1.3, -.3, -.3 + 2.7 * min(1, (i + 1) / 2), .26 * [.7, 1, .9, .6, .3][i], .06, r, 14, (0, 1, 2))
        if i >= 1: halka(a, (0, 0, -1.55), (0, 0, 1), .4 + (i - 1) * .45, .18 * (1 - i / 8), .04, r, 20, .15, (0, 1, 2))
    T.parca('topuk', z, s, topuk, HIRAI)
    _patla(T, 'kivilcim', HIRAI, .8, 70, 7)
    r = RS(80); T.iz('iz', catlak(r, 1.5, 6, .3, (.2, .4), .3), 1.6, ('6A5440', '2E2218'), '000000', kalin=.15)
    T.bitir()


# ================================================================ Chōkōkyaku: dize alçak tekme, kayarak arkaya geçiş, yukarı fışkıran altın tekme sütunu
def j_chokokyaku():
    T = Teknik('chokokyaku')
    z, s = kare(5)
    def atilis(a, i, t):                                         # alçak (0.4 m) yer boyu ak-altın şerit: +Y 0..1, oyunda boyca uzar
        r = RS(10)
        if i == 4: return soluk(a, r)
        y0 = max(0, (i - 1) / 3) * .9; a.ark(np.array([[0, y0, .4], [0, (y0 + 1) / 2, .42], [0, 1, .4]]), [.01, .2 * (1 - i / 6), .01], .5, oz=.5, kon=.25, kat=3, nab=0, sivri=(1, 1), yan=4)
    T.parca('atilis', z, s, atilis, ALTIN)
    _patla(T, 'parilti', ALTIN, .9, 20, 6)
    z, s = kare(8)
    def toz(a, i, t):                                            # kayış boyunca (+Y 0..1, uzar) yükselen toz
        r = RS(30)
        if i == 7: return soluk(a, r)
        for k in range(6): y = k / 5; top(a, (r.normal(0, .15), y, .15 + t * .8), .25 * (1 - i / 8) + .04, r, ton=(0, 1, 2), n=3, m=6, olc=(1, .3, 1))
    T.parca('toz', z, s, toz, TOZ)
    z, s = kare(9)
    def sutun(a, i, t):                                          # yukarı fışkıran altın tekme sütunu (7 m): kalın sivri öz + yükselen halkalar + saçılan kıvılcım
        r = RS(40)
        if i == 8: return soluk(a, r)
        b = [.5, 1, 1, .9, .75, .55, .35, .15][i]; H = 7 * min(1, (i + 1) / 2)
        diken(a, (0, 0, 0), (0, 0, H), .5 * b + .05, r, 6, (0, 1, 2), kon=.03)
        for k in range(3): zz = (t * 9 + k * 2.2) % H if H > .5 else 0; halka(a, (0, 0, zz), (0, 0, 1), .6 + .2 * k, .12 * b, .04, r, 12, .1, (1, 2, 2))
        for k in range(8): rr = RS(41 + k); p = V3(rr.normal(0, .5), rr.normal(0, .5), rr.uniform(1, 6) * min(1, t * 4)); cizgi(a, p, p + V3(0, 0, .5), .03 * b + .005)
    T.parca('sutun', z, s, sutun, ALTIN)
    z, s = kare(6)
    def halka_(a, i, t):
        r = RS(50)
        if i == 5: return soluk(a, r)
        halka(a, (0, 0, .05), (0, 0, 1), .3 + t * 9, .2 * (1 - i / 6), .04, r, 18, .15, (0, 1, 2))
    T.parca('halka', z, s, halka_, ALTIN)
    T.iz('iz', [(np.array([[x, -1.9], [x, 1.9]]), np.array([.8, 1.])) for x in (-.45, .45)], 2.0, ('6A5440', '2E2218'), '000000', kalin=.14)
    T.bitir()


# ================================================================ Ryūbikyaku (Zabuza): yatay geniş biçme, dönüp tekmeyle savurma
def j_ryubikyaku():
    T = Teknik('ryubikyaku')
    _kubi_parca(T, 'kesik', (-1.5, 1.5, 1.2, 1.25, 2.7, .8), CELIK)
    z, s = kare(8)
    def toz(a, i, t):                                            # ayak çevresinde teğet dönen toz
        r = RS(10)
        if i == 7: return soluk(a, r)
        for k in range(8): g = 6.283 * k / 8 + t * 6; q = .7 + t * 1.2; top(a, (math.cos(g) * q, math.sin(g) * q, .25), .32 * (1 - i / 8) + .05, r, ton=(0, 1, 2), n=3, m=6)
    T.parca('toz', z, s, toz, TOZ)
    z, s = kare(6)
    def patla(a, i, t):                                          # tekme isabeti: ak yıldız + ileri (+Y) fırlayan kıymıklar
        r = RS(20)
        if i == 5: return soluk(a, r)
        b = [.6, 1, .8, .5, .3][i]; yildiz(a, (0, 0, 0), 1.3 * b, 9, RS(21), .12, .22, (0, 1, 2), yassi=((0, 1, 0), .35))
        for k in range(8): rr = RS(22 + k); d = birim(V3(rr.normal(0, .4), 1, rr.normal(0, .3))); p = d * (.3 + t * 9); diken(a, p, p + d * .3, .035, r, 3, (0, 1, 2))
    T.parca('patla', z, s, patla, AK)
    T.bitir()


# ================================================================ Tenkoku (Zabuza): tekme, sonra Kubikiribōchō ile üç ağır savuruş; sonuncusu yukarı fırlatır
def j_tenkoku():
    T = Teknik('tenkoku')
    for k, prm in enumerate(((-.2, 1.3, 2.1, .6), (1.6, -1.6, 1.2, 1.2), (.3, -.3, .3, 2.6))):
        _kubi_parca(T, 'kesik%d' % (k + 1), (*prm, 2.6, .75 + .1 * k), BUZ)
    _patla(T, 'tap', AK, .9, 30, 7)
    z, s = kare(6)
    def yukari(a, i, t):                                         # son savuruşta yukarı fırlatma çizgileri
        r = RS(40)
        if i == 5: return soluk(a, r)
        for k in range(5): g = r.uniform(0, 6.28); q = r.uniform(.2, .6); z0 = t * 7; cizgi(a, (math.cos(g) * q, math.sin(g) * q, z0), (math.cos(g) * q, math.sin(g) * q, z0 + 3 * (1 - i / 6)), .05)
    T.parca('yukari', z, s, yukari, BUZ)
    T.bitir()


# ================================================================ Jikoku (Zabuza): tekme, dönen çift biçme, dirsek-yumruk, baş üstünden ağır iniş ve yer yarığı
def j_jikoku():
    T = Teknik('jikoku')
    _kubi_parca(T, 'kesik_a', (1.7, -1.7, 1.0, 1.1, 2.6, .7), KAN)
    _kubi_parca(T, 'kesik_b', (-1.7, 1.7, 1.0, 1.1, 2.6, .7), KAN)
    _kubi_parca(T, 'inis', (0, 0, 3.0, .2, 2.2, .75), KAN, 8)
    _patla(T, 'tap', AK, .9, 10, 7)
    z, s = kare(12)
    def yarik(a, i, t):                                          # +Y 0.9..6.9 boyunca sırayla fırlayan topaklar + iki yana açılan toz duvarı
        r = RS(20)
        soluk(a, r)
        if i == 11: return
        for k in range(6):
            y = .9 + (k + .5); tk = t - k * .03
            if tk <= 0: continue
            savrul(a, tk, (0, y, 0), 4, 300 + k * 9, (2., 5.), .5, (.05, .14), ton=(1, 2, 3))
            for sx in (-1, 1): top(a, (sx * (.3 + tk * 2.2), y, .3 + tk * .8), .45 * max(0, 1 - tk / .8) + .04, r, ton=(0, 1, 2), n=3, m=6)
    T.parca('yarik', z, s, yarik, TOZ)
    T.iz('iz', [(np.array([[0, -1.95], [.05, -.6], [-.06, .7], [0, 1.95]]), np.array([.6, 1, 1, .4]))] + catlak(RS(30), 1.5, 8, .2, (.1, .25), .1), 2.0, ('5A4632', '1E140C'), '000000', kalin=.12)
    T.bitir()


calistir(globals())
