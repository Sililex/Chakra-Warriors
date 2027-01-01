"""Raiton, 2. tur dili: Ikazuchi no Utage, Raiton Kage Bunshin, Rengō Raibakudan, Raiton Chakura Mōdo, Chidori Kōken.  bash bl.sh grup_m.py -- id
Oyun kodu raiton_g12.gd (mekanik eski path_jutsu / RaitonFXC / LightningFX / RaitonFXF ile aynı)."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from canli import *
from grup_b import _isabet, MAVI, TOPRAK, kare15, ZP
from grup_f import _gok
RS = lambda k: np.random.default_rng(int(k) + 47001)
BEYAZ = ('FFFFFF', 'E4F4FF', '9CCCF4', '3E78B8', '0A1E3E')     # Raikage modu: beyaz-altın öz, keskin
RAIKAGE = ('FFFFF4', 'FFF2B0', 'E0C060', '806020', '201404')


# ================================================================ Ikazuchi no Utage: gökten alana art arda yıldırımlar
def j_raiso_ikazuchi_no_utage():
    T = Teknik('raiso_ikazuchi_no_utage')
    _gok(T, 'cakma0', 100, 16., .17, 1, .5)
    _gok(T, 'cakma1', 130, 16., .13, 2, .8)
    _gok(T, 'cakma2', 160, 16., .2, 1, .4)
    dl = lichtenberg(1.4, 6, RS(3), adim=.13, nokta=180, ic=.18, kill=.18, don=.42)
    T.iz('iz', dl, 1.4, ('8E6A44', '10181A'), 'B9DCFF', n=192, kalin=.09, kor_en=.32)
    _isabet(T, 180); T.bitir()


# ================================================================ Raiton Kage Bunshin: şimşek klonu; dokununca boşalır
def j_raiton_kage_bunshin_no_jutsu():
    T = Teknik('raiton_kage_bunshin_no_jutsu')
    _gok(T, 'inis', 200, 7., .12, 1, .3)
    z, s = kare15(12)
    def beden(a, i, t):                                          # klonun bedeninde sürekli sürünen akım (kabuk değil) + yere kaçan kıl
        r = RS(i * 13 + 220)
        for k in range(4): surun(a, r, .022, 9)
        for k in range(2): g = r.uniform(0, 6.28); z0 = r.uniform(.3, 1.5); A = V3(math.cos(g) * beden_r(z0), math.sin(g) * beden_r(z0), z0); simsek(a, A, A + V3(math.cos(g) * .3, math.sin(g) * .3, r.uniform(-.3, .4)), .025, r, 3, .25, .2, 1)
        if i % 3 == 0: g = r.uniform(0, 6.28); simsek(a, (0, 0, .5), (math.cos(g) * .9, math.sin(g) * .9, 0), .02, r, 3, .2, .2, 1, tb=0.)
    T.parca('beden', z, s, beden, MAVI, dongu=True)
    Z = [0, .033, .07, .12, .18, .26, .35, .45]
    def bosal(a, i, t):                                          # merkez klonun ayağı: göğüsten (z 1) sekiz yay yere (2-3.2 m) + taç
        r = RS(i * 31 + 240)
        if i == 7: return soluk(a, r)
        w = [.12, .16, .13, .1, .07, .04, .02][i]
        for k in range(8):
            g = k * .785 + r.uniform(-.25, .25); q = r.uniform(2., 3.2); G = V3(math.cos(g) * q, math.sin(g) * q, 0); M = (V3(0, 0, 1) + G) / 2 + [0, 0, r.uniform(.8, 1.6)]
            simsek(a, (0, 0, 1), M, w, r, 3, .2, .2, 1); simsek(a, M, G, w * .85, r, 3, .2, .2, 1, tb=0.)
        for k in range(12 if i < 4 else 3): r2 = RS(k + 260); d = birim(r2.normal(0, 1, 3)); a.kivilcim(V3(0, 0, 1) + d * (.3 + 9 * t), d, .2, .013)
    T.parca('bosal', Z, .5, bosal, MAVI)
    dl = lichtenberg(3.0, 8, RS(4), adim=.17, nokta=300, ic=.28, kill=.22, don=.42)
    T.iz('iz', dl, 3.0, ('8E6A44', '10181A'), 'B9DCFF', n=320, kalin=.09, kor_en=.32)
    _isabet(T, 280); T.bitir()


# ================================================================ Rengō Raibakudan: beş şimşek kürecik hedefte birleşip dev bomba olur
def j_raiton_rengo_raibakudan():
    T = Teknik('raiton_rengo_raibakudan')
    z, s = kare15(10)
    def kure(a, i, t):                                           # r .5 küre: içte düğümlenen kalın kısa kollar (kabuk değil) + dışa kıl
        r = RS(i * 11 + 300)
        for k in range(6): d = birim(r.normal(0, 1, 3)); e = birim(r.normal(0, 1, 3)); simsek(a, d * .1, e * .45, .045, r, 3, .2, .15, 1)
        for k in range(3): d = birim(r.normal(0, 1, 3)); simsek(a, d * .4, d * r.uniform(.7, 1.), .02, r, 3, .3, .2, 1)
    T.parca('kure', z, s, kure, MAVI, dongu=True)
    Z = [0, .033, .07, .12, .18, .26, .35, .45, .55, .65]
    def bomba(a, i, t):                                          # merkez birleşme: önce 2.2 m düğüm yumağı (iki kare), sonra 14 kalın kol 5-10 m, sonra kopar
        r = RS(i * 37 + 320)
        if i == 9: return soluk(a, r)
        if i < 2:
            for k in range(14): d = birim(r.normal(0, 1, 3)); e = birim(r.normal(0, 1, 3)); simsek(a, d * .4, e * 2.2 * (i + 1) / 2, .1, r, 4, .2, .15, 1)
            return
        w = [0, 0, .3, .26, .2, .14, .09, .05, .02][i]; u = min(1, (i - 1) / 2.)
        for k in range(14): r2 = RS(k * 3 + 330); d = birim(V3(r2.normal(0, 1), r2.normal(0, 1), r2.uniform(-.2, 1))); govde(a, (0, 0, 0), d * r2.uniform(5, 10) * u, w * r2.uniform(.4, .8), r, .12, .25) if k < 3 else simsek(a, (0, 0, 0), d * r2.uniform(4, 9) * u, w * .4, r, 5, .2, .25, 1)
        for k in range(16 if i < 6 else 4): r2 = RS(k + 360); d = birim(r2.normal(0, 1, 3)); a.kivilcim(d * (.5 + 16 * (t - .07)), d, .3, .018)
    T.parca('bomba', Z, .7, bomba, MAVI)
    dl = lichtenberg(4.0, 9, RS(5), adim=.2, nokta=380, ic=.35, kill=.25, don=.42)
    T.parca('kaya', ZP, .533, lambda a, i, t: (parcala(a, None, dl, min(i, 4), guc=1.3), moloz(a, t, dl, 22, 380, 1.2)), TOPRAK)
    T.parca('yarik', [0], 1., lambda a, i, t: (parcala(a, None, dl, 4, guc=1.3), moloz(a, .533, dl, 22, 380, 1.2)), TOPRAK, dongu=True)
    T.iz('iz', dl, 4.0, ('8E6A44', '10181A'), 'B9DCFF', n=384, kalin=.1, kor_en=.34)
    _isabet(T, 400); T.bitir()


# ================================================================ Raiton Chakura Mōdo: bedeni saran kalın, yukarı alev gibi dikilen beyaz-altın şimşek; saç diken diken
def j_raiton_chakura_modo():
    T = Teknik('raiton_chakura_modo')
    z, s = kare15(15)
    def manto(a, i, t):                                          # merkez ayak, beden z 0..1.8: bedenden dışa-yukarı kalın diller (zırhtan iri, sırt ve omuzda yoğun) + saç ve kaş dikilir
        r = RS(i * 13 + 500)
        for k in range(3): surun(a, r, .03, 10)
        for k in range(8):
            g = r.uniform(0, 6.28); z0 = r.uniform(.2, 1.5); A = V3(math.cos(g) * beden_r(z0), math.sin(g) * beden_r(z0), z0)
            simsek(a, A, A + V3(math.cos(g) * r.uniform(.2, .45), math.sin(g) * r.uniform(.2, .45), r.uniform(.8, 1.6)), .055, r, 4, .18, .2, 1)
        for x in (-.22, .22): simsek(a, (x, 0, 1.45), (x * 3 + r.normal(0, .06), r.normal(0, .1), 1.45 + r.uniform(.5, .9)), .05, r, 3, .18, .2, 1)
        for k in range(3): simsek(a, (r.normal(0, .06), r.normal(0, .06), 1.72), (r.normal(0, .15), r.normal(0, .15), r.uniform(2.3, 2.7)), .035, r, 3, .25, .2, 1)
        if i % 3 == 0: g = r.uniform(0, 6.28); simsek(a, (0, 0, .03), V3(math.cos(g), math.sin(g), 0) * 1.6, .03, r, 4, .2, .25, 1, tb=0.)
    T.parca('manto', z, s, manto, RAIKAGE, dongu=True)
    Z = [0, .033, .08, .14, .2, .28, .36]
    def ates(a, i, t):                                           # açılış: bedenden göğe kalın sütun + yere halka gibi dağılan sekiz kol
        r = RS(i * 29 + 520)
        if i == 6: return soluk(a, r)
        w = [.12, .18, .14, .1, .06, .03][i]
        govde(a, (0, 0, 1.), (r.normal(0, .3), r.normal(0, .3), 1. + 6 * min(1, (i + 1) / 2.)), w, r, .12, .25)
        for k in range(8): g = k * .785 + r.uniform(-.3, .3); simsek(a, (0, 0, .8), V3(math.cos(g), math.sin(g), 0) * r.uniform(2., 3.), w * .6, r, 5, .18, .25, 1, tb=0.)
    T.parca('ates', Z, .4, ates, RAIKAGE)
    from grup_e import _kopru
    _kopru(T, 'carp', 540, .045, 0, False, [0, .04, .09, .15], .2, 3)
    dl = lichtenberg(3.0, 8, RS(6), adim=.17, nokta=300, ic=.28, kill=.22, don=.42)
    T.iz('iz', dl, 3.0, ('8E6A44', '10181A'), 'FFE89A', n=320, kalin=.09, kor_en=.32)
    _isabet(T, 560); T.bitir()


# ================================================================ Chidori Kōken: kılıca akan Chidori ışıktan bir kılıç gibi uzar, geniş yay kesik
def j_chidori_koken():
    T = Teknik('chidori_koken')
    z, s = kare15(10)
    def kilic(a, i, t):                                          # elden +Y 4 m: dar düz öz (yanlarda testere dişi) + uca doğru incelir, ara ara kıl
        r = RS(i * 11 + 600); Y = np.linspace(0, 4, 18); P = np.c_[r.normal(0, .02, 18), Y, r.normal(0, .02, 18)]; P[0] = 0
        a.ark(P, np.maximum(.06 * np.interp(Y, [0, .4, 3.6, 4], [.5, 1, .7, .05]) * r.uniform(.8, 1.2, 18), .004), kop=.95, kat=4, sivri=(0, 1), yan=4, nab=0, enaz=.008)
        for k in range(4): y = r.uniform(.3, 3.8); d = birim(r.normal(0, 1, 3)); simsek(a, (0, y, 0), V3(0, y, 0) + d * r.uniform(.2, .45), .02, r, 2, .3, .2, 1)
    T.parca('kilic', z, s, kilic, MAVI, dongu=True)
    Z = [0, .033, .07, .12, .18, .25, .33]
    def supur(a, i, t):                                          # merkez göğüs, +Y ileri: -60..+60 derece, 4 m yarıçaplı ince keskin hilal (önden geçer) + kopan kıllar
        r = RS(i * 17 + 620)
        if i == 6: return soluk(a, r)
        w = [.05, .08, .07, .05, .03, .015][i]; u = min(1, (i + 1) / 2.)
        G = np.radians(np.linspace(-60, -60 + 120 * u, 9))
        P = [V3(math.sin(g) * 4, math.cos(g) * 4, -.3 * math.sin(g)) for g in G]
        for j in range(8): simsek(a, P[j], P[j + 1], w, r, 2, .06, .1, 1, bagli=True)
        for j in range(0, 9, 2): simsek(a, P[j] * .55, P[j] * .9, w * .4, r, 3, .2, .2, 1)
        for k in range(8 if i < 4 else 2): r2 = RS(k + 640); g = r2.uniform(-1, 1); d = V3(math.sin(g), math.cos(g), r2.normal(0, .3)); a.kivilcim(d * (4 + 4 * t), d, .2, .012)
    T.parca('supur', Z, .36, supur, MAVI)
    _isabet(T, 660); T.bitir()


if __name__ == '__main__': calistir(globals())
