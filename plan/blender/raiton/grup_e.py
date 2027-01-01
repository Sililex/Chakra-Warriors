"""Raiton, 2. tur dili: Kaminari Shibari, Denkō Sekka, Denki Ito Wana, Raikō Sō, Raikyū no Ame.  bash bl.sh grup_e.py -- id
Oyun kodu raiton_g4.gd (mekanik eski RaitonFXA/B ile aynı). Köprü parçaları +Y 0..1 (oyunda boy L ile uzar)."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from canli import *
from grup_b import _isabet, MAVI, TOPRAK, kare15, ZP
from grup_d import _vurus, CELIK
RS = lambda k: np.random.default_rng(int(k) + 18001)


def _kopru(T, ad, tohum, w=.03, n=6, dongu=True, Z=None, sure=None, son=None):
    if Z is None: Z, sure = kare15(n)
    def f(a, i, t):
        r = RS(i * 13 + tohum)
        if son is not None and i >= son: return soluk(a, r)
        simsek(a, (0, 0, 0), (0, 1, 0), w * (1 if son is None else [1, 1.2, .8, .5, .3, .15, .1, .1][i]), r, 5, .1, .2, 1, bagli=True)
    T.parca(ad, Z, sure, f, MAVI, dongu=dongu)


# ================================================================ Kaminari Shibari: hedefe atılan şimşek zinciri bedeni çaprazlama bağlar, uçları toprağa çakılır
def j_raiton_kaminari_shibari():
    T = Teknik('raiton_kaminari_shibari')
    _kopru(T, 'firlat', 100, .05, 0, False, [0, .04, .09, .15, .22, .3], .35, 5)
    z, s = kare15(12)
    def zincir(a, i, t):                                         # merkez hedefin ayağı: iki çapraz kayış (omuzdan karşı kalçaya) + dört yer çivisi; nabızla sıkılır
        r = RS(i * 17 + 120); sik = [1, .94, .88, .92, .97, 1][i % 6]
        for sx in (1, -1):
            P = [V3(math.cos(g) * beden_r(z) * 1.15 * sik, math.sin(g) * beden_r(z) * 1.15 * sik, z) for g, z in zip(np.linspace(sx * .3, sx * .3 + 3.6 * sx, 7), np.linspace(1.4, .55, 7))]
            for j in range(6): simsek(a, P[j], P[j + 1], .035, r, 3, .14, .1, 1, bagli=True)
        for k in range(4):
            g = k * 1.571 + .78; A = V3(math.cos(g) * .25, math.sin(g) * .25, .5 + .4 * (k % 2)); B = V3(math.cos(g) * 1.4, math.sin(g) * 1.4, 0)
            simsek(a, A, B, .03, r, 4, .14, .15, 1, bagli=True, tb=0.)
        surun(a, r, .02)
    T.parca('zincir', z, s, zincir, MAVI, dongu=True)
    _isabet(T, 140); T.bitir()


# ================================================================ Denkō Sekka: göz açıp kapayana dek ileri; yol boyunca çatırdayan yarık iz
def j_denko_sekka():
    T = Teknik('denko_sekka')
    Z = [0, .033, .07, .12, .18, .25, .33]
    def cizgi(a, i, t):                                          # a(0) -> b(1) +Y: kalın yatay çakma (bel hizası, z 0), arkadan kopup söner; iki yanında yere düşen kıllar
        r = RS(i * 19 + 200)
        if i == 6: return soluk(a, r)
        w = [.12, .1, .07, .045, .025, .012][i]; y0 = [0, 0, .2, .45, .65, .8][i]
        simsek(a, (0, y0, 0), (0, 1, 0), w, r, 6, .06, .15, 1, bagli=True)
        for k in range(4 if i < 4 else 1): y = r.uniform(y0, 1); simsek(a, (0, y, 0), (r.normal(0, .02), y + r.uniform(-.05, .05), -1.0), w * .4, r, 3, .2, .2, 1)
    T.parca('cizgi', Z, .36, cizgi, MAVI)
    _vurus(T, 'varis', 220, .08, 5, 1.2, .35)
    _isabet(T, 240); T.bitir()


# ================================================================ Denki Ito Wana: iki kunai arasında gerili, üstünde akım gezen tel
def kunai(a):
    V = [V3(0, 0, .42), V3(.05, 0, .2), V3(0, .012, .2), V3(-.05, 0, .2), V3(0, -.012, .2), V3(0, 0, .04)]
    a.kati(np.array(V), [(0, 1, 2), (0, 2, 3), (0, 3, 4), (0, 4, 1), (5, 2, 1), (5, 3, 2), (5, 4, 3), (5, 1, 4)], kon=.008, tonlar=(1, 2, 3), kop=.98)
    a.kati(np.array([V3(.015, .015, .04), V3(-.015, .015, .04), V3(-.015, -.015, .04), V3(.015, -.015, .04), V3(0, 0, -.12)]), [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4), (3, 2, 1, 0)], kon=.008, tonlar=(3, 3, 4), kop=.98)


def j_kaminarimon_denki_ito():
    T = Teknik('kaminarimon_denki_ito')
    T.parca('kunai', [0], 1., lambda a, i, t: kunai(a), CELIK, dongu=True)       # yere ucu gömülü, sap yukarıda (z 0 = yer + 1 m değil: oyunda tel yüksekliği)
    z, s = kare15(10)
    def tel(a, i, t):                                            # gerili ince tel (çok az sarkık) + teli boyunca yürüyen akım dalgası
        r = RS(i * 11 + 320); u = np.linspace(0, 1, 12); P = np.c_[0 * u, u, -.03 * np.sin(np.pi * u)]
        a.ark(P, .006, kop=.98, kat=2, yan=3, nab=0, enaz=.004)
        y = (i / 10.) % 1; simsek(a, (0, max(0, y - .15), -.02), (0, min(1, y + .1), -.02), .03, r, 4, .3, .2, 1, bagli=True)
    T.parca('tel', z, s, tel, MAVI, dongu=True)
    _kopru(T, 'atla', 340, .04, 0, False, [0, .04, .1, .16, .22], .25, 4)
    _isabet(T, 360); T.bitir()


# ================================================================ Raikō Sō: şimşek gibi koşu, yerde uzun yanık yarık
def j_kaminarimon_raikou():
    T = Teknik('kaminarimon_raikou')
    Z = [0, .033, .07, .12, .18, .26, .35, .45]
    def serit(a, i, t):                                          # 0..1 +Y (oyunda 16 m), yere yakın (z 0 = bel, yer z -1): kalın kırık gövde + yere çakan kollar
        r = RS(i * 23 + 400)
        if i == 7: return soluk(a, r)
        w = [.09, .11, .09, .06, .04, .02, .01][i]; y0 = [0, 0, .1, .3, .5, .7, .85][i]
        simsek(a, (0, y0, -.4), (0, 1, 0), w, r, 6, .05, .15, 1, bagli=True)
        for k in range(6 if i < 5 else 2): y = r.uniform(y0, 1); simsek(a, (0, y, -.3), (r.normal(0, .03), y + r.normal(0, .02), -1.0), w * .5, r, 3, .2, .2, 1, tb=-1.)
    T.parca('serit', Z, .5, serit, MAVI)
    dl = [(np.c_[RS(k).normal(0, .03, 18) + (k - 1) * .25, np.linspace(-1, 1, 18)], np.linspace(1, .5, 18), 0) for k in range(3)]
    T.iz('iz', dl, 1.0, ('8E6A44', '10181A'), 'B9DCFF', n=384, kalin=.05, kor_en=.34)
    _isabet(T, 420); T.bitir()


# ================================================================ Raikyū no Ame: gökten düşen şimşek topları
def j_kaminarimon_raikyu_ame():
    T = Teknik('kaminarimon_raikyu_ame')
    z, s = kare15(6)
    def top(a, i, t):                                            # düşen top: içinde düğümlenen kısa kalın arklar (r .4), arkasında yukarı kuyruk
        r = RS(i * 7 + 500)
        for k in range(5): d1 = birim(r.normal(0, 1, 3)); d2 = birim(r.normal(0, 1, 3)); simsek(a, d1 * .32, d2 * .32, .06, r, 3, .3, .1, 1, bagli=True)
        for k in range(3): d = birim(r.normal(0, 1, 3)); simsek(a, d * .3, d * r.uniform(.5, .8), .025, r, 3, .25, .2, 1)
        simsek(a, (0, 0, .3), (r.normal(0, .1), r.normal(0, .1), r.uniform(1.2, 1.8)), .05, r, 4, .15, .15, 1)
    T.parca('top', z, s, top, MAVI, dongu=True)
    Z = [0, .033, .09, .16, .24, .33, .42]
    def patla(a, i, t):                                          # merkez yer: yere yayılan kollar + yukarı kısa taç
        r = RS(i * 29 + 520)
        if i == 6: return soluk(a, r)
        w = [.1, .12, .09, .06, .035, .015][i]
        for k in range(7): g = k * .9 + r.uniform(-.3, .3); simsek(a, (0, 0, .05), V3(math.cos(g), math.sin(g), 0) * r.uniform(1., 2.2), w * .6, r, 4, .2, .3, 1, tb=0.)
        for k in range(4): d = birim(r.normal(0, 1, 3) + [0, 0, 1.2]); simsek(a, (0, 0, .05), d * r.uniform(.8, 1.6), w * .5, r, 4, .2, .2, 1, tb=0.)
        for k in range(8 if i < 4 else 2): r2 = RS(k + 540); d = birim(r2.normal(0, 1, 3) + [0, 0, .7]); a.kivilcim(d * (.3 + 6 * t) - [0, 0, 5 * t * t], d, .17, .012)
    T.parca('patla', Z, .45, patla, MAVI)
    dl = lichtenberg(1.8, 6, RS(7), adim=.14, nokta=240, ic=.22, kill=.2, don=.42)
    T.iz('iz', dl, 1.8, ('8E6A44', '10181A'), 'B9DCFF', n=320, kalin=.08, kor_en=.34)
    _isabet(T, 560); T.bitir()


if __name__ == '__main__': calistir(globals())
