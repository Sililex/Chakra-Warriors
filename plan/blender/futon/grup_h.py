"""Fūton grup H (refs/futon/<id>): Fuhakujin, Sarutobi Hien, Kazahana Sajin Senpū, Jūha Reppūshō, Kakeami, Shinkūken, Rasen Kyūdan.
bash plan/blender/futon/bl.sh grup_h.py -- id      (+Y ileri, +Z yukarı)"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from canli import *
from grup_a import serit, hiz, yumru, RS, TP
from grup_b import halka, top, patla, SOGUK, KESIK
import grup_d                                                   # boş kare koruması
from grup_d import SIRA
from grup_e import MAVI, KUM, AK
from grup_c import CANAVAR
KILIC = ('FFFFFF', 'EEFFF8', 'B6EEDC', '62B8A2', '1A4640')       # Fuhakujin: görünmez kılıcın titreyen hava kenarı
DONGU = [i / 15 for i in range(8)]


# ================================================================ Fuhakujin (ref: elde uzayan uzun rüzgâr kılıcı, geniş yatay kesik)
def j_futon_fuhakujin():
    T = Teknik('futon_fuhakujin')
    def kilic(a, i, t):                                          # +Y 0..6 m: uca doğru birleşen iki ince kenar + içte akan çizgiler
        f = i / 8 * TP; v = np.linspace(0, 1, 20); w = .16 * (1 - v) ** .6
        for s in (-1, 1): serit(a, np.stack([s * w + .02 * np.sin(v * 20 + f), 6 * v, .02 * np.cos(v * 17 + f)], 1), .05, kop=.4, kat=2)
        for k in range(4):
            u = (k / 4 + i / 8) % 1; y0 = 6 * u
            hiz(a, V3(0, y0, 0), V3(0, min(6, y0 + 1.2), 0), .03)
    T.parca('kilic', DONGU, 8 / 15, kilic, KILIC, dongu=True)
    def kesik(a, i, t):                                          # 7 m yarıçaplı yatay yay, -50..50 derece süpürür
        u = ss(0, .4, t); son = ss(.4, 1, t); g = np.linspace(-.87, -.87 + 1.74 * u + .01, 24)
        for k, R in enumerate((6.6, 5.6, 4.6)):
            serit(a, np.stack([np.sin(g) * R, np.cos(g) * R, np.full(24, .1 * k)], 1), (.5 - .12 * k) * (1 - son) + .004, kop=.3, kat=3)
    T.parca('kesik', SIRA, .5, kesik, KILIC)
    T.bitir()


# ================================================================ Sarutobi Hien (ref: chakra bıçağının ağzından uzayan mavi rüzgâr)
def j_sarutobi_hien():
    T = Teknik('sarutobi_hien')
    def agiz(a, i, t):                                           # +Y 0..0.75 m, bıçak ağzına oturan titreyen sivri chakra
        f = i / 8 * TP; v = np.linspace(0, 1, 16)
        for k in range(3):
            w = (.08 - .02 * k) * np.sin(np.pi * np.clip(v * 1.1, 0, 1))
            serit(a, np.stack([w * np.cos(f + k * 2) + .015 * np.sin(v * 25 + f + k), .75 * v + .08 * k, .015 * np.cos(v * 19 + f)], 1), .07 - .015 * k, kop=.4, kat=3)
    T.parca('agiz', DONGU, 8 / 15, agiz, MAVI, dongu=True)
    def iz(a, i, t):                                             # kesik izi: 2.4 m hilal
        u = ss(0, .35, t); son = ss(.35, 1, t); g = np.linspace(-1.2, -1.2 + 2.4 * u + .01, 18)
        serit(a, np.stack([np.sin(g) * 2.4, np.cos(g) * 1.6, np.zeros(18)], 1), .3 * (1 - son) + .004, kop=.3, kat=3)
        serit(a, np.stack([np.sin(g) * 2.0, np.cos(g) * 1.3, np.full(18, .1)], 1), .1 * (1 - son) + .003, kop=.5, kat=2)
    T.parca('iz', SIRA, .35, iz, MAVI)
    T.bitir()


# ================================================================ Kazahana Sajin Senpū (ref: kumu yutan, ilerleyen kum-rüzgâr hortumu)
def j_kazahana_sajin_senpu():
    T = Teknik('kazahana_sajin_senpu')
    def hortum(a, i, t):                                         # 6 m boy, tabanda 3.5 m yarıçap: sarmal kum bantları + tabanda kum etek
        f = i / 8 * TP; r = RS(17)
        for k in range(7):
            g = np.linspace(0, 2.6 * TP, 30) + f * 2 + k * TP / 7; v = np.linspace(0, 1, 30); R = .7 + 2.8 * v ** 1.3
            serit(a, np.stack([np.cos(g) * R, np.sin(g) * R, 6.2 * v], 1), .3 + .2 * v, kop=.4, kat=3)
        for k in range(16):
            g = k * TP / 16 + f * .5; R = 3.0 + .4 * math.sin(k * 3 + f)
            yumru(a, V3(math.cos(g) * R, math.sin(g) * R, .4), r.uniform(.6, .9), r, (1.2, 1, .7), n=6, m=12)
    T.parca('hortum', DONGU, 8 / 15, hortum, KUM, dongu=True)
    T.bitir()


# ================================================================ Jūha Reppūshō (ref: avuçtan çıkan, pençeli mavi canavar dalgası)
def j_juha_reppusho():
    T = Teknik('juha_reppusho')
    def pence(a, i, t):                                          # +Y 0..18 m: avuçtan açılan 5 parmak kolu, uçta kıvrılan pençe
        u = ss(0, .45, t); son = ss(.55, 1, t)
        for k in range(5):
            s = (k - 2) / 2; v = np.linspace(0, u, 22)
            x = s * (.3 + 2.4 * v) ; z = 1.2 * v + .5 * np.sin(v * 6 + k) * v
            P = np.stack([x, 18 * v, z], 1)
            serit(a, P, (.55 - .1 * abs(s)) * (1 - son) + .004, kop=.4, kat=3)
            if u > .3:                                           # uç: aşağı kıvrılan pençe
                c = np.linspace(0, 1, 8); y1 = 18 * u
                serit(a, np.stack([s * (.3 + 2.4 * u) + 0 * c, y1 + 1.6 * np.sin(c * 2), 1.2 * u + 1.6 * np.cos(c * 2) - 1.6], 1), .3 * (1 - son) + .004, kop=.3, kat=3)
        for k in range(3):
            halka(a, V3(0, 3 + k * 5 * u, .6), V3(0, 1, 0), 1 + k * .9, k + t * 6, k + t * 6 + 3.6, .12 * (1 - son) + .004)
    T.parca('pence', SIRA, .7, pence, CANAVAR)
    T.bitir()


# ================================================================ Kakeami (ref: hedefe atılan, üstüne çöken rüzgâr ağı)
def _ag(a, R, h, w, f=0.):                                       # kubbe ağı: enlem + boylam kavisleri
    for k in range(8):
        g = k * TP / 8 + f; v = np.linspace(0, np.pi / 2, 14)
        serit(a, np.stack([np.cos(g) * np.cos(v) * R, np.sin(g) * np.cos(v) * R, np.sin(v) * h], 1), w, kop=.4, kat=2)
    for k in range(1, 4):
        v = k / 4 * np.pi / 2; g = np.linspace(0, TP, 30)
        serit(a, np.stack([np.cos(g) * np.cos(v) * R, np.sin(g) * np.cos(v) * R, np.full(30, math.sin(v) * h)], 1), w, kop=.4, kat=2)

def j_futon_kakeami():
    T = Teknik('futon_kakeami')
    def at(a, i, t):                                             # uçan ağ: 1 -> 4 m açılan düz ağ (+Y yönüne bakar)
        R = .6 + 3.4 * ss(0, 1, t)
        for k in range(8):
            g = k * TP / 8; s = np.linspace(0, 1, 10)
            serit(a, np.stack([np.cos(g) * R * s, .3 * np.sin(s * 3), np.sin(g) * R * s], 1), .06, kop=.4, kat=2)
        for k in (.35, .7, 1.):
            g = np.linspace(0, TP, 30); serit(a, np.stack([np.cos(g) * R * k, np.full(30, .3 * math.sin(k * 3)), np.sin(g) * R * k], 1), .06, kop=.4, kat=2)
    T.parca('at', SIRA, .25, at, KESIK)
    def ortu(a, i, t):                                           # hedefte 4 m kubbe ağ, dalgalanır (döngü)
        _ag(a, 4.0, 2.6 + .2 * math.sin(i / 8 * TP), .08, i / 8 * .3)
    T.parca('ortu', DONGU, 8 / 15, ortu, KESIK, dongu=True)
    def sar(a, i, t):                                            # tutsağı saran halkalar (1 m)
        f = i / 8 * TP
        for k in range(4): halka(a, V3(0, 0, .3 + k * .45), V3(0, 0, 1), .55, f + k, f + k + TP * .8, .05)
    T.parca('sar', DONGU, 8 / 15, sar, KESIK, dongu=True)
    T.bitir()


# ================================================================ Shinkūken (ref: katanadan çıkan, ince uzun beyaz vakum hilali)
def j_shinkuken():
    T = Teknik('shinkuken')
    def agiz(a, i, t):                                           # kılıç ağzı boyunca (+Y 0..0.9 m) ince beyaz parıltı
        f = i / 8 * TP; v = np.linspace(0, 1, 14)
        serit(a, np.stack([.02 * np.sin(v * 20 + f), .9 * v + .1, np.zeros(14)], 1), .035, kop=.4, kat=2)
    T.parca('agiz', DONGU, 8 / 15, agiz, AK, dongu=True)
    def yay(a, i, t):                                            # 11 m ileri giden ince, uzun çift hilal
        u = ss(0, .5, t); son = ss(.5, 1, t); g = np.linspace(-1.1, 1.1, 26); y0 = 1 + 9 * u
        for k, (R, w) in enumerate(((3.4, .22), (3.0, .07))):
            serit(a, np.stack([np.sin(g) * R, y0 + np.cos(g) * 1.0 - 1.0 - .3 * k, np.full(26, .05 * k)], 1), w * (1 - son) + .003, kop=.25, kat=3)
    T.parca('yay', SIRA, .5, yay, AK)
    T.bitir()


# ================================================================ Rasen Kyūdan (ref: yatay bantlı, dönen rüzgâr küresi)
def _bantli(a, R, f, w):
    for k in range(7):
        z = (k - 3) / 3.5 * R; r = math.sqrt(max(R * R - z * z, .001))
        halka(a, V3(0, 0, z), V3(0, 0, 1), r, f * (1 + .2 * k) + k, f * (1 + .2 * k) + k + TP * .85, w, n=24)

def j_futon_rasen_kyudan():
    T = Teknik('futon_rasen_kyudan')
    T.parca('olus', DONGU, 8 / 15, lambda a, i, t: _bantli(a, .3, i / 8 * TP * 2, .05), SOGUK, dongu=True)
    T.parca('top', DONGU, 8 / 15, lambda a, i, t: (_bantli(a, .55, i / 8 * TP * 2, .08), top(a, .4, i / 8 * TP, .05, n=4)), SOGUK, dongu=True)
    T.parca('patla', SIRA, .6, lambda a, i, t: (patla(a, t, 3.0, .3, 12), _bantli(a, .55 + 2 * t, t * 6, .12 * (1 - t) + .005)), SOGUK)
    T.bitir()


if __name__ == '__main__': calistir(globals())
