"""Fūton grup G (refs/futon/<id>): Fuhakujun, Gofū Bōheki, Hanachiri Mai, Kaze Gaeshi, Uchiha Gaeshi.
bash plan/blender/futon/bl.sh grup_g.py -- id      (+Y ileri, +Z yukarı)"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from canli import *
from grup_a import serit, hiz, yumru, RS, TP
from grup_b import halka, top, patla
import grup_d                                                   # boş kare koruması
from grup_d import SIRA, GRI
from grup_e import AK
MOR = ('FFFFFF', 'ECE6FF', 'B8ACF6', '7A68D2', '261C5A')         # Fuhakujun (ref: mor-mavi kavisli rüzgâr perdesi)
CICEK = ('FFFFFF', 'FFE8F0', 'F8B6CE', 'D86E96', '5A1E3A')       # Hanachiri Mai (ref: yapraklı rüzgâr hortumu)
ALTIN = ('FFFFFF', 'FFF6D8', 'F4DA94', 'C0984C', '4A3418')       # Uchiha Gaeshi (ref: gunbai'den sarı patlama)
DONGU = [i / 15 for i in range(8)]


# ================================================================ Fuhakujun (ref: önde kavisli, dönen rüzgâr perdesi; mermiyi savurur)
def j_futon_fuhakujun():
    T = Teknik('futon_fuhakujun')
    def perde(a, i, t):                                          # X-Z düzleminde (öne bakan) 2.6 m: içe kıvrılan hilal kollar + kenar halkası
        f = i / 8 * TP
        for k in range(7):
            g = np.linspace(0, 1.3 * np.pi, 18) * (1 if k % 2 else -1) + f + k * TP / 7; v = np.linspace(0, 1, 18); R = 2.6 - 2.0 * v
            serit(a, np.stack([np.cos(g) * R * 1.2, .25 * v, np.sin(g) * R], 1), .22 * (1 - .6 * v) + .02, kop=.4, kat=3)
        for k in range(2): halka(a, V3(0, -.1 * k, 0), V3(0, 1, 0), 2.7 + .2 * k, -f * 2 + k * 3, -f * 2 + k * 3 + 4.4, .14 - .05 * k, n=26)
    T.parca('perde', DONGU, 8 / 15, perde, MOR, dongu=True)
    T.parca('sav', SIRA, .4, lambda a, i, t: patla(a, t, 1.6, .16, 9), MOR)
    T.bitir()


# ================================================================ Gofū Bōheki (ref: önde yükselen, kıvrılarak dönen kalın toz-rüzgâr duvarı)
def j_futon_gofu_boheki():
    T = Teknik('futon_gofu_boheki')
    def duvar(a, i, t):                                          # X boyunca 15 m, 6 m boy: üst üste yuvarlanan kalın toz kıvrımları (döngü)
        f = i / 8 * TP
        for k in range(9):                                       # yatay sıralar: her biri ileri-geri kıvrılan kalın şerit
            z = .3 + k * .68; x = np.linspace(-7.5, 7.5, 40)
            P = np.stack([x, .7 * np.sin(x * .7 + f + k * 1.3), z + .35 * np.sin(x * .9 - f * 2 + k)], 1)
            serit(a, P, .62 - .03 * k, kop=.45, kat=3)
        for k in range(7):                                       # dikey yuvarlanan kıvrımlar (duvarın içinde dönen rüzgâr)
            x0 = -6.6 + k * 2.2; g = np.linspace(0, 2.4 * TP, 26) + f * 2 + k; v = np.linspace(0, 1, 26)
            serit(a, np.stack([x0 + .9 * np.cos(g), .9 * np.sin(g), 6.2 * v], 1), .26, kop=.4, kat=3)
        for k in range(10):                                      # üst kenarda kopan toz dilleri
            x0 = -7 + k * 1.55; g = np.linspace(0, 1, 8)
            serit(a, np.stack([x0 + .6 * g, .4 * np.sin(g * 3 + f + k), 6.0 + 1.2 * g * (1 + .5 * math.sin(f + k))], 1), .3 * (1 - g) + .03, kop=.4, kat=2)
    T.parca('duvar', DONGU, 8 / 15, duvar, GRI, dongu=True)
    T.parca('yut', SIRA, .5, lambda a, i, t: patla(a, t, 1.4, .2, 8), GRI)
    T.bitir()


# ================================================================ Hanachiri Mai (ref: ileri uzanan yapraklı rüzgâr hortumu, uçta saçılan yapraklar)
def _yaprak(a, c, d, w):                                         # tek yaprak: kısa geniş şerit
    serit(a, np.stack([c - d * .5, c, c + d * .5]), w, kop=.5, kat=2)

def j_futon_hanachiri_mai():
    T = Teknik('futon_hanachiri_mai')
    def tup(a, i, t):                                            # +Y 0..14.5 m: 5 sarmal şerit + içinde akan yapraklar + uçta açılan taç
        u = ss(0, .45, t); son = ss(.65, 1, t); r = RS(i + 5)
        for k in range(5):
            g = np.linspace(0, 3.2 * TP, 34) * u + k * TP / 5 + t * 6; v = np.linspace(0, u, 34); R = .5 + 1.9 * v
            serit(a, np.stack([np.cos(g) * R, 14.5 * v, np.sin(g) * R], 1), .32 * (1 - son) + .004, kop=.4, kat=3)
        for k in range(46):
            y = r.uniform(.5, 14.5) * u; g = r.uniform(0, TP); R = r.uniform(.3, 2.2) * (.4 + .6 * y / 14.5)
            c = np.array([math.cos(g) * R, y, math.sin(g) * R]); d = np.array([r.uniform(-.2, .2), .25, r.uniform(-.2, .2)])
            _yaprak(a, c, d, .14 * (1 - son) + .004)
        if u > .9:
            v = ss(.45, 1, t)
            for k in range(7):
                g = k * TP / 7; s = np.linspace(0, max(v, .05), 10)
                serit(a, np.stack([np.cos(g) * (1.8 + 2.4 * s), 14.5 + 2 * s - 2.5 * s * s, np.sin(g) * (1.8 + 2.4 * s)], 1), .12 * (1 - son) + .004, kop=.4, kat=3)
    T.parca('tup', SIRA, 1.0, tup, CICEK)
    def kalan(a, i, t):                                          # sonra 4 m'lik alanda süzülen yapraklar (3.5 sn)
        r = RS(71); son = ss(.75, 1, t)
        for k in range(60):
            g = r.uniform(0, TP); R = r.uniform(0, 4); ph = r.uniform(0, TP)
            c = np.array([math.cos(g) * R + .5 * math.sin(t * 6 + ph), math.sin(g) * R, (r.uniform(.5, 3) - 2.5 * t) % 3 + .1])
            d = np.array([math.cos(t * 9 + ph) * .25, math.sin(t * 9 + ph) * .25, .08])
            _yaprak(a, c, d, .13 * (1 - son) + .003)
    T.parca('kalan', [i / 14 for i in range(15)], 3.5, kalan, CICEK)
    T.bitir()


# ================================================================ Kaze Gaeshi (ref: Temari'nin yelpazesi: önü süpüren beyaz yatay rüzgâr tabakaları)
def j_kaze_gaeshi():
    T = Teknik('kaze_gaeshi')
    def supur(a, i, t):                                          # sağdan sola süpüren yay, sonra +Y 16 m'ye açılan tabakalar
        u = ss(0, .5, t); son = ss(.6, 1, t); r = RS(i + 21)
        for k in range(12):
            z = .2 + k * .32; s = (k % 6 - 2.5) / 2.5; v = np.linspace(0, u, 16)
            P = np.stack([s * 5.5 * v + 1.6 * np.sin(v * 3 + k) * (1 - v), 16 * v, z + .35 * np.sin(v * 6 + k)], 1)
            serit(a, P, .5 * (1 - son) + .004, kop=.4, kat=3)
        for k in range(12):
            y = r.uniform(1, 15) * u; x = r.uniform(-5, 5) * y / 16
            hiz(a, V3(x, y, r.uniform(.2, 3.8)), V3(x, y + 3, r.uniform(.2, 3.8)), .05 * (1 - son) + .003)
        if u > .05:                                              # yelpazenin önünde savuruş yayı
            g = np.linspace(-1.3, 1.3 * (2 * u - 1), 18)
            serit(a, np.stack([np.sin(g) * 2.4, np.cos(g) * 1.4, np.full(18, 1.3)], 1), .4 * (1 - son) + .004, kop=.3, kat=3)
    T.parca('supur', SIRA, .9, supur, AK)
    T.bitir()


# ================================================================ Uchiha Gaeshi (ref: gunbai önünde emen girdap; geri savuruşta sarı patlama + kaya)
def j_uchihagaeshi():
    T = Teknik('uchihagaeshi')
    def girdap(a, i, t):                                         # gunbai önünde 1.6 m, öne bakan (X-Z) içe dönen kollar
        f = -i / 8 * TP
        for k in range(6):
            g = np.linspace(0, 1.2 * np.pi, 16) + f + k * TP / 6; v = np.linspace(0, 1, 16); R = 1.7 - 1.4 * v
            serit(a, np.stack([np.cos(g) * R, .2 * v, np.sin(g) * R], 1), .14 * (1 - .5 * v) + .02, kop=.4, kat=3)
        halka(a, V3(0, 0, 0), V3(0, 1, 0), 1.8, f * 1.5, f * 1.5 + 4.6, .08, n=24)
    T.parca('girdap', DONGU, 8 / 15, girdap, ALTIN, dongu=True)
    T.parca('yakala', SIRA, .4, lambda a, i, t: (patla(a, t, 1.8, .2, 10), top(a, .3 + 1.2 * t, t * 8, .14 * (1 - t) + .01, n=5)), ALTIN)
    def savur(a, i, t):                                          # +Y 12 m, 6 m eninde: koni şeritler + ön yüzde kabaran parlak öbekler + kaya
        u = ss(0, .35, t); son = ss(.55, 1, t); r = RS(i + 13)
        for k in range(14):
            s = (k - 6.5) / 6.5; v = np.linspace(0, u, 14)
            P = np.stack([s * 3 * v + .3 * np.sin(v * 7 + k), 12 * v, 1.4 + s * .6 * v + .4 * np.sin(v * 5 + k)], 1)
            serit(a, P, .55 * (1 - son) + .004, kop=.4, kat=3)
        for k in range(16):
            g = r.uniform(-1, 1); R = r.uniform(.8, 1.6) * u * (1 - .8 * son)
            if R > .05: yumru(a, V3(g * 3 * u, 12 * u - r.uniform(0, 2), r.uniform(.5, 3)), R, r, (1, 1, .9), n=6, m=12)
    T.parca('savur', SIRA, .8, savur, ALTIN)
    def kaya(a, i, t):                                           # savrulan kaya parçaları (kati toprak)
        r = RS(55); u = ss(0, 1, t)
        for k in range(14):
            g = r.uniform(-.5, .5); v = r.uniform(4, 13)
            c = V3(math.sin(g) * v * u, math.cos(g) * v * u, 1 + 3 * u - 4 * u * u + r.uniform(0, 1))
            yumru(a, c, r.uniform(.2, .45) * (1 - .6 * ss(.7, 1, t)), r, (1.2, 1, .8), n=3, m=5)
    T.parca('kaya', SIRA, .9, kaya, GRI)
    T.bitir()


if __name__ == '__main__': calistir(globals())
