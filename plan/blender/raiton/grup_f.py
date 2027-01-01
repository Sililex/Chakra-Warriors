"""Raiton, 2. tur dili: Raiso Gekishin, Amigumo, Bakurai, Raigen Raikōchū, Raigeki no Yoroi.  bash bl.sh grup_f.py -- id
Oyun kodu raiton_g5.gd (mekanik eski LightningFX / RaitonFXA/B ile aynı)."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from canli import *
from grup_b import _isabet, MAVI, TOPRAK, kare15, ZP
from grup_d import _vurus
from grup_e import _kopru
RS = lambda k: np.random.default_rng(int(k) + 21001)


def _gok(T, ad, tohum, H=14., w0=.16, n=1, yay=.6):
    """gökten yere çakma (merkez yer): öncü -> kalın gövde -> yerde dağılma -> sönme"""
    Z = [0, .033, .066, .12, .18, .26, .34, .42]
    def f(a, i, t):
        r = RS(i * 41 + tohum)
        if i == 7: return soluk(a, r)
        if i == 0: simsek(a, (r.normal(0, 1), r.normal(0, 1), H), (0, 0, 2.5), .02, r, 6, .2, .35, 2); return
        w = w0 * [0, 1, .78, .55, .32, .16, .07][i]
        for k in range(n): q = V3(r.normal(0, yay), r.normal(0, yay), 0) * (k > 0); govde(a, q + [r.normal(0, .8), r.normal(0, .8), H], q, w, RS(tohum + 7 * k + (i > 3)), .12, .22, tb=0.)
        if i < 5:
            for k in range(6): g = k * 1.05 + r.uniform(-.4, .4); simsek(a, (0, 0, .03), V3(math.cos(g), math.sin(g), 0) * r.uniform(.9, 2.1), w * .35, r, 4, .2, .3, 1, tb=0.)
        for k in range(10 if i < 5 else 3): r2 = RS(k + tohum + 9); d = birim(r2.normal(0, 1, 3) + [0, 0, .9]); a.kivilcim(V3(0, 0, .2) + d * (.4 + 7 * t) - [0, 0, 6 * t * t], d, .2, .014)
    T.parca(ad, Z, .46, f, MAVI)


# ================================================================ Raiso Gekishin: yerde koşan şimşek fareleri, hedefin altında sütun
def j_raiso_gekishin():
    T = Teknik('raiso_gekishin')
    z, s = kare15(6)
    def fare(a, i, t):                                           # +Y koşan küçük yumak: kıvrık sırt, dört kısa bacak kılı, uzun kıl kuyruk
        r = RS(i * 7 + 100); f = i / 6.; S = [V3(0, .25 - .5 * u, .12 + .05 * math.sin(2 * np.pi * (f + u))) for u in np.linspace(0, 1, 4)]
        for j in range(3): simsek(a, S[j], S[j + 1], .06, r, 3, .2, .2, 1, bagli=True)
        for x, y, e in ((1, .15, 0), (-1, .15, .5), (1, -.15, .5), (-1, -.15, 0)): g = 2 * np.pi * (f + e); simsek(a, V3(x * .05, y, .1), V3(x * .09, y + .12 * math.sin(g), 0), .02, r, 2, .2, 0, 0)
        simsek(a, S[-1], S[-1] + [r.normal(0, .05), -.6, .05], .025, r, 4, .25, .2, 1)
    T.parca('fare', z, s, fare, MAVI, dongu=True)
    Z = [0, .033, .08, .14, .2, .28, .36]
    def sutun(a, i, t):                                          # hedefin altından göğe fışkıran sütun (4 m)
        r = RS(i * 23 + 120)
        if i == 6: return soluk(a, r)
        w = [.1, .16, .12, .08, .05, .02][i]
        govde(a, (0, 0, 0), (r.normal(0, .3), r.normal(0, .3), 4.0), w, r, .14, .25)
        for k in range(4): g = k * 1.57 + r.uniform(-.4, .4); simsek(a, (0, 0, .03), V3(math.cos(g), math.sin(g), 0) * r.uniform(.6, 1.4), w * .4, r, 4, .2, .3, 1, tb=0.)
    T.parca('sutun', Z, .4, sutun, MAVI)
    dl = [(np.c_[RS(0).normal(0, .04, 10), np.linspace(-1, 1, 10)], np.linspace(.8, .4, 10), 0)]
    T.iz('iz', dl, 1.0, ('8E6A44', '10181A'), 'B9DCFF', n=128, kalin=.12, kor_en=.34)
    dl2 = lichtenberg(1.3, 5, RS(4), adim=.12, nokta=160, ic=.2, kill=.2, don=.42)
    T.iz('cukur', dl2, 1.3, ('8E6A44', '10181A'), 'B9DCFF', n=256, kalin=.08, kor_en=.34)
    _isabet(T, 140); T.bitir()


# ================================================================ Amigumo: yere serilen şimşek ağı (8 m), ara ara içindekine yerden çakar
def j_raiton_amigumo():
    T = Teknik('raiton_amigumo'); R = 8.
    z, s = kare15(10)
    def ag(a, i, t):                                             # merkez yer: sekiz kırık kol + kollar arası kopuk köprüler (kapalı halka değil), her karede bazıları söner
        r = RS(i * 17 + 200); K = [k * .785 + RS(k).uniform(-.15, .15) for k in range(8)]
        for k, g in enumerate(K):
            if r.uniform() < .2: continue
            simsek(a, (0, 0, .04), V3(math.cos(g), math.sin(g), 0) * R * RS(k + 1).uniform(.85, 1.), .022, r, 5, .08, .1, 1, bagli=True, tb=.02)
        for q in (2.5, 4.8, 7.):
            for k, g in enumerate(K):
                if r.uniform() < .45: continue
                h = K[(k + 1) % 8] + (2 * np.pi if k == 7 else 0); simsek(a, V3(math.cos(g) * q, math.sin(g) * q, .04), V3(math.cos(h) * q, math.sin(h) * q, .04), .014, r, 4, .12, .1, 1, bagli=True, tb=.02)
    T.parca('ag', z, s, ag, MAVI, dongu=True)
    _kopru(T, 'cak', 220, .04, 0, False, [0, .04, .1, .16, .22], .25, 4)
    dl = [(np.c_[np.cos(g) * np.linspace(0, 1, 9), np.sin(g) * np.linspace(0, 1, 9)], np.linspace(1, .4, 9), 0) for g in np.arange(8) * .785]
    T.iz('iz', dl, 1.0, ('8E6A44', '10181A'), 'B9DCFF', n=384, kalin=.03, kor_en=.34)
    _isabet(T, 240); T.bitir()


# ================================================================ Bakurai: toprağa gömülen yük kızarır, sonra patlar
def j_raiton_bakurai():
    T = Teknik('raiton_bakurai')
    dl = lichtenberg(3.6, 7, RS(9), adim=.2, nokta=420, ic=.35, kill=.28, don=.42)
    _kopru(T, 'at', 300, .05, 0, False, [0, .04, .1, .16, .22], .25, 4)
    z, s = kare15(10)
    def gomul(a, i, t):                                          # gömülü yük: yerden hep yukarı fışkıran kısa kıllar, yarıklarda gezinen kıvılcım
        r = RS(i * 13 + 320)
        for k in range(4): g = r.uniform(0, 6.28); q = r.uniform(.1, 1.2); simsek(a, V3(math.cos(g) * q, math.sin(g) * q, 0), V3(math.cos(g) * q * 1.1, math.sin(g) * q * 1.1, r.uniform(.3, .8)), .025, r, 3, .25, .2, 1)
        for k in range(2): yerde(a, r, [(q * .35, w, d) for q, w, d in dl], .02)
    T.parca('gomul', z, s, gomul, MAVI, dongu=True)
    Z = [0, .033, .08, .14, .2, .28, .36, .45]
    def patla(a, i, t):                                          # yukarı-dışa sekiz kalın kol + yere yayılma
        r = RS(i * 31 + 340)
        if i == 7: return soluk(a, r)
        w = [.12, .2, .16, .12, .08, .045, .02][i]
        for k in range(8): g = k * .785 + r.uniform(-.2, .2); simsek(a, (0, 0, .1), V3(math.cos(g) * 4, math.sin(g) * 4, r.uniform(2, 6)) * min(1, (i + 1) / 2.), w * r.uniform(.5, .9), r, 5, .2, .25, 1)
        for k in range(6): g = r.uniform(0, 6.28); simsek(a, (0, 0, .03), V3(math.cos(g), math.sin(g), 0) * r.uniform(2, 3.5), w * .35, r, 4, .2, .3, 1, tb=0.)
        for k in range(14 if i < 5 else 4): r2 = RS(k + 360); d = birim(r2.normal(0, 1, 3) + [0, 0, 1.]); a.kivilcim(V3(0, 0, .3) + d * (.5 + 9 * t) - [0, 0, 6 * t * t], d, .22, .016)
    T.parca('patla', Z, .5, patla, MAVI)
    def kaya(a, i, t): parcala(a, None, dl, min(i, 4), guc=1.4); moloz(a, t, dl, 26, 380, 1.4)
    T.parca('kaya', ZP, .533, kaya, TOPRAK)
    T.parca('yarik', [0], 1., lambda a, i, t: (parcala(a, None, dl, 4, guc=1.4), moloz(a, .533, dl, 26, 380, 1.4)), TOPRAK, dongu=True)
    T.iz('iz', dl, 3.6, ('8E6A44', '10181A'), 'B9DCFF', n=512, kalin=.1, lekeler=[(0, 0, .3, 9)], kor_en=.34)
    _isabet(T, 400); T.bitir()


# ================================================================ Raigen Raikōchū: atanın üstüne inen göz kamaştırıcı demet; çarpılanın başında sahte şimşek
def j_raiton_raigen_raikochu():
    T = Teknik('raiton_raigen_raikochu')
    _gok(T, 'demet', 500, 14., .18, 3, .5)
    z, s = kare15(12)
    def sahte(a, i, t):                                          # başın çevresinde (z 1.6-2.2) çakıp sönen zikzaklar: göz yanılması
        r = RS(i * 7 + 520)
        if i % 3 == 2: return soluk(a, r, (0, 0, 1.8))
        for k in range(2): g = r.uniform(0, 6.28); A = V3(math.cos(g) * .5, math.sin(g) * .5, r.uniform(1.6, 2.4)); simsek(a, A, A + V3(math.cos(g) * .7, math.sin(g) * .7, -r.uniform(.3, .8)), .025, r, 4, .35, .2, 1)
    T.parca('sahte', z, s, sahte, MAVI, dongu=True)
    dl = lichtenberg(2.2, 6, RS(3), adim=.15, nokta=300, ic=.25, kill=.22, don=.42)
    T.iz('iz', dl, 2.2, ('8E6A44', '10181A'), 'B9DCFF', n=384, kalin=.1, lekeler=[(0, 0, .35, 9)], kor_en=.34); T.bitir()


# ================================================================ Raigeki no Yoroi: beden şimşek zırhı (12 sn), yakına gelene atlar
def j_raigeki_no_yoroi():
    T = Teknik('raigeki_no_yoroi')
    Z = [0, .033, .08, .14, .2, .28, .36]
    def ates(a, i, t):                                           # ateşleme: ayaktan göğse tırmanan kalın kollar + yere dağılma
        r = RS(i * 29 + 600)
        if i == 6: return soluk(a, r)
        w = [.08, .12, .1, .07, .04, .02][i]
        for k in range(5): g = k * 1.26 + r.uniform(-.3, .3); simsek(a, V3(math.cos(g) * 1.2, math.sin(g) * 1.2, 0), V3(math.cos(g) * .2, math.sin(g) * .2, 1.3), w, r, 5, .18, .2, 1, tb=0.)
        for k in range(6): g = r.uniform(0, 6.28); simsek(a, (0, 0, .03), V3(math.cos(g), math.sin(g), 0) * r.uniform(1.2, 2.6), w * .4, r, 4, .2, .3, 1, tb=0.)
    T.parca('ates', Z, .4, ates, MAVI)
    z, s = kare15(15)
    def zirh(a, i, t):                                           # bedeni saran çok sayıda sürünen akım (zırh = sürekli çatırtı, kabuk değil), arada dışa kıl
        r = RS(i * 11 + 620)
        for k in range(5): surun(a, r, .024, 11)
        if i % 3 == 0: d = birim(r.normal(0, 1, 3) * [1, 1, .3]); simsek(a, d * .3 + [0, 0, 1.], d * 1.1 + [0, 0, .7], .025, r, 4, .22, .3, 1)
        if i % 5 == 1: g = r.uniform(0, 6.28); simsek(a, (0, 0, .03), V3(math.cos(g), math.sin(g), 0) * 1.1, .02, r, 3, .2, .2, 1, tb=0.)
    T.parca('zirh', z, s, zirh, MAVI, dongu=True)
    _kopru(T, 'carp', 640, .06, 0, False, [0, .04, .1, .16, .22], .25, 4)
    dl = lichtenberg(2.0, 6, RS(6), adim=.15, nokta=260, ic=.25, kill=.22, don=.42)
    T.iz('iz', dl, 2.0, ('8E6A44', '10181A'), 'B9DCFF', n=320, kalin=.09, kor_en=.34)
    _isabet(T, 660); T.bitir()


if __name__ == '__main__': calistir(globals())
