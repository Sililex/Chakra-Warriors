"""Raiton, 2. tur dili: Bashōsen Rai no Maki, Senpō Inton Raiha, Senpō Bishunu.  bash bl.sh grup_t.py -- id
Oyun kodu raiton_g19.gd (mekanik eski RaitonFXF / LightningFX ile aynı)."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from canli import *
from grup_b import _isabet, MAVI, TOPRAK, kare15, ZP
RS = lambda k: np.random.default_rng(int(k) + 60001)
FIELD = ('FFFFFF', 'E6FFF8', '90F0E0', '2CA8A0', '042A28')        # Bashōsen şimşek tarlası: beyaz-turkuaz
VIOLET = ('F0E8FF', 'B890F0', '6A3AB0', '30104E', '0A0214')       # Inton Raiha: karanlık mor, koyu gövde
ALTIN = ('FFFFFF', 'FFF4C8', 'FFD050', 'B88010', '2A1604')        # Bishunu: doğa enerjisi altını


# ================================================================ Bashōsen: Rai no Maki: yelpaze savruluşu, ileride 13 m şimşek tarlası
def j_bashosen_rai_no_maki():
    T = Teknik('bashosen_rai_no_maki')
    Z = [0, .033, .07, .12, .18, .26, .35]
    def savur(a, i, t):                                          # yelpazeden (+Y) ileri açılan yelpaze biçimli kollar
        r = RS(i * 11 + 100)
        if i == 6: return soluk(a, r)
        w = [.06, .09, .08, .06, .04, .02][i]; u = min(1, (i + 1) / 2.5)
        for k in range(7): g = -.7 + 1.4 * k / 6; d = V3(math.sin(g), math.cos(g), r.normal(0, .1)); simsek(a, d * .4, d * (1 + 5 * u), w, r, 5, .15, .2, 1)
    T.parca('savur', Z, .38, savur, FIELD)
    z, s = kare15(10)
    def tarla(a, i, t):                                          # 13 m yarıçap tarla sınırı: yerde çatırdayan kesik halka + içe uzanan kısa kollar
        r = RS(i * 13 + 120); G = np.linspace(0, 2 * np.pi, 49)
        for j in range(48):
            if r.uniform() < .8: simsek(a, (math.cos(G[j]) * 13, math.sin(G[j]) * 13, .1), (math.cos(G[j + 1]) * 13, math.sin(G[j + 1]) * 13, .1 + r.uniform(0, .4)), .05, r, 2, .2, 0, 0, tb=0.)
        for k in range(10): g = r.uniform(0, 6.28); simsek(a, (math.cos(g) * 13, math.sin(g) * 13, .1), (math.cos(g) * r.uniform(9, 11.5), math.sin(g) * r.uniform(9, 11.5), .05), .03, r, 4, .25, .2, 1, tb=0.)
    T.parca('tarla', z, s, tarla, FIELD, dongu=True)
    Z = [0, .033, .07, .12, .18, .26]
    def dalga(a, i, t):                                          # tarlada yerden fışkıran kısa diken demeti (2 m) + yere kollar
        r = RS(i * 17 + 140)
        if i == 5: return soluk(a, r)
        w = [.08, .11, .08, .05, .025][i]
        for k in range(4): simsek(a, (r.normal(0, .3), r.normal(0, .3), 0), (r.normal(0, .4), r.normal(0, .4), r.uniform(1.4, 2.4)), w, r, 4, .2, .2, 1, tb=0.)
        for k in range(4): g = r.uniform(0, 6.28); simsek(a, (0, 0, .05), (math.cos(g) * 1.6, math.sin(g) * 1.6, 0), w * .5, r, 3, .25, .3, 1, tb=0.)
    T.parca('dalga', Z, .3, dalga, FIELD)
    dl = lichtenberg(1.6, 5, RS(4), adim=.13, nokta=180, ic=.18, kill=.18, don=.42)
    T.iz('iz', dl, 1.6, ('8E6A44', '10181A'), 'A8F8E8', n=192, kalin=.09, kor_en=.3)
    _isabet(T, 160); T.bitir()


# ================================================================ Senpō: Inton Raiha: iki parmaktan karanlık mor şimşek fırtınası
def j_senpo_inton_raiha():
    T = Teknik('senpo_inton_raiha')
    z, s = kare15(10)
    def parmak(a, i, t):                                         # iki parmak ucunda (+Y) koyu mor düğüm + kısa kollar
        r = RS(i * 7 + 200)
        for x in (-.02, .02):
            for k in range(3): d = birim(r.normal(0, 1, 3) + [0, .8, 0]); simsek(a, (x, .1, 0), V3(x, .1, 0) + d * r.uniform(.15, .35), .03, r, 2, .3, .2, 1)
    T.parca('parmak', z, s, parmak, VIOLET, dongu=True)
    z, s = kare15(8)
    def firtina(a, i, t):                                        # elden ileri (+Y) 35 derece yelpazede 6-18 m kalın koyu mor kollar, uçlarda yere inen kollar
        r = RS(i * 13 + 220)
        for k in range(4):
            g = r.uniform(-.6, .6); L = r.uniform(6, 18); e = V3(math.sin(g) * L, math.cos(g) * L, r.uniform(-1.2, .8))
            simsek(a, (0, 0, 0), e, .1, r, 6, .12, .15, 1)
            simsek(a, e, e + [r.normal(0, 1), r.normal(0, 1), -1.4 - e[2]], .05, r, 3, .2, .2, 1)
    T.parca('firtina', z, s, firtina, VIOLET, dongu=True)
    Z = [0, .04, .1, .17, .25, .35]
    def yarik(a, i, t):                                          # 10 m önde yere vuran demet: kırık çatlak kolları (yerde) + yükselen kısa kollar
        r = RS(i * 17 + 240)
        if i == 5: return soluk(a, r)
        w = [.1, .14, .1, .06, .03][i]
        for k in range(7): g = k * .9 + r.uniform(-.2, .2); simsek(a, (0, 0, .05), (math.cos(g) * r.uniform(2, 4), math.sin(g) * r.uniform(2, 4), 0), w * .5, r, 5, .2, .3, 1, tb=0.)
        for k in range(3): simsek(a, (r.normal(0, .5), r.normal(0, .5), 0), (r.normal(0, .6), r.normal(0, .6), r.uniform(1, 2)), w, r, 3, .2, .2, 1, tb=0.)
    T.parca('yarik', Z, .4, yarik, VIOLET)
    Z = [0, .05, .12, .2, .3]
    T.parca('kesek', Z, .35, lambda a, i, t: moloz(a, t * 1.6, [(np.array([[.8, 0], [0, .8], [-.8, 0], [0, -.8]]), np.ones(4), 0)], 12, 260, 1.0), TOPRAK)
    dl = lichtenberg(3.0, 8, RS(5), adim=.18, nokta=300, ic=.35, kill=.25, don=.42)
    T.iz('iz', dl, 3.0, ('8E6A44', '10181A'), 'B890F0', n=384, kalin=.1, kor_en=.34)
    _isabet(T, 280); T.bitir()


# ================================================================ Senpō: Bishunu: doğa enerjisi tepede toplanır, 60 m altın sütun iner, altın ağ yayılır
def j_vishnu_senpo_raiton():
    T = Teknik('vishnu_senpo_raiton')
    z, s = kare15(10)
    def topla(a, i, t):                                          # başın üstünde: çevreden içe akan altın kollar (merkez z 0)
        r = RS(i * 11 + 300)
        for k in range(8): d = birim(r.normal(0, 1, 3)); simsek(a, d * r.uniform(2.5, 4), d * .1, .03, r, 4, .25, 0, 0)
        for k in range(3): simsek(a, birim(r.normal(0, 1, 3)) * .05, birim(r.normal(0, 1, 3)) * .25, .05, r, 2, .3, 0, 0)
    T.parca('topla', z, s, topla, ALTIN, dongu=True)
    Z = [0, .033, .07, .12, .18, .26, .36, .48]
    def sutun(a, i, t):                                          # 60 m'den dört kalın altın kol + yere 8-14 m yayılan on altın kök + kıvılcım
        r = RS(i * 31 + 320)
        if i == 7: return soluk(a, r)
        w = [.5, .7, .6, .45, .3, .16, .06][i]
        for k in range(4): simsek(a, (r.normal(0, 1.2), r.normal(0, 1.2), 60), (r.normal(0, .3), r.normal(0, .3), .05), w * (1 - k * .2), r, 6, .07, 0, 0, tb=0.)
        for k in range(10): g = k * .628 + r.uniform(-.15, .15); q = r.uniform(8, 14); simsek(a, (0, 0, .2), (math.cos(g) * q, math.sin(g) * q, 0), w * .3, r, 5, .15, 0, 0, tb=0.)
        for k in range(16 if i < 4 else 4): r2 = RS(k + 340); d = birim(r2.normal(0, 1, 3) + [0, 0, 1]); a.kivilcim(V3(0, 0, 1) + d * (1 + 20 * t) - [0, 0, 8 * t * t], d, .5, .03)
    T.parca('sutun', Z, .6, sutun, ALTIN)
    Z = [0, .05, .12, .2, .3, .42, .55]
    T.parca('kesek', Z, .6, lambda a, i, t: moloz(a, t * 1.4, [(np.array([[2, 0], [0, 2], [-2, 0], [0, -2]]), np.ones(4), 0)], 22, 360, 2.0), TOPRAK)
    dl = lichtenberg(7.0, 12, RS(6), adim=.32, nokta=560, ic=.9, kill=.55, don=.42)
    T.iz('iz', dl, 7.0, ('8E6A44', '10181A'), 'FFE070', n=640, kalin=.07, lekeler=[(0, 0, .25, 10)], kor_en=.36)
    _isabet(T, 380); T.bitir()


if __name__ == '__main__': calistir(globals())
