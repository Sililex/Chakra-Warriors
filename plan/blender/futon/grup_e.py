"""Fūton grup E (refs/futon/<id>): Senpūken, Ressenpū, Gufū Bōha, Daikamaitachi, Kyodai Sensu.
bash plan/blender/futon/bl.sh grup_e.py -- id"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from canli import *
from grup_a import serit, hiz, yumru, RS, fr, TP, RUZGAR
from grup_b import halka, top, patla, toz_hilal, SOGUK, KESIK
import grup_d                                                   # boş kare koruması (Teknik.parca sarılı)
from grup_d import GRI, SIRA
MAVI = ('FFFFFF', 'D2EEFF', '74BEFF', '2A78D8', '0C2860')        # Senpūken (ref: mavi burgu yumruk)
KUM = ('D8C29A', 'C0A47A', '9A8058', '6E5A3E', '30261A')         # Ressenpū toz yuvarlakları (kati)
AK = ('FFFFFF', 'F4F8FF', 'D2E0F2', '98AECC', '3A4A66')          # Gufū Bōha / Kyodai Sensu: beyaz rüzgâr


# ================================================================ Senpūken (ref: yumruğu saran mavi burgu): +Y yumruk yönü
def j_futon_senpuken():
    T = Teknik('futon_senpuken')
    def burgu(a, i, t):
        f = i / 8 * TP
        for k in range(5):
            g = np.linspace(0, 3.2 * TP, 26) + f + k * TP / 5; v = np.linspace(0, 1, 26); R = .12 + .55 * v
            serit(a, np.stack([np.cos(g) * R, -.3 + 1.9 * v, np.sin(g) * R], 1), .14, kop=.4, kat=3)
        for k in range(6):
            g = k * TP / 6 + f; hiz(a, V3(math.cos(g) * .5, .4, math.sin(g) * .5), V3(math.cos(g) * .9, 2.8, math.sin(g) * .9), .03)
    T.parca('burgu', [i / 15 for i in range(8)], 8 / 15, burgu, MAVI, dongu=True)
    def patla2(a, i, t):                                         # çarpma: ileri açılan burgu taç + hilaller
        u = ss(0, .5, t); son = ss(.35, 1, t)
        for k in range(8):
            g0 = k * TP / 8; g = np.linspace(g0, g0 + 1.4, 12); R = .5 + 2.4 * u
            serit(a, np.stack([np.cos(g) * R, 1.5 * u + .3 * np.linspace(0, 1, 12), np.sin(g) * R], 1), .3 * (1 - son) + .004, kop=.4)
        patla(a, t, 3.0, .2, 8)
    T.parca('patla', SIRA, .5, patla2, MAVI)
    T.bitir()


# ================================================================ Ressenpū (ref: geniş ten rengi rüzgâr savurması, dipte yuvarlanan toz öbekleri): +Y ileri 20 m, 30°
def j_ressenpu():
    T = Teknik('ressenpu')
    def supur(a, i, t):
        u = ss(0, .5, t); son = ss(.55, 1, t); r = RS(i + 3)
        for k in range(11):
            s = (k - 5) / 5; n = 14; v = np.linspace(0, u, n)
            P = np.stack([s * 5.4 * v + .3 * np.sin(v * 8 + k), 20 * v, .3 + 1.6 * abs(math.sin(k * 1.7)) * v + .3 * np.sin(v * 6 + k)], 1)
            serit(a, P, (.7 - .25 * abs(s)) * (1 - son) + .004, kop=.45, kat=3)
        for k in range(12):
            y = r.uniform(2, 19) * u; x = r.uniform(-1, 1) * y * .27
            hiz(a, V3(x, y, r.uniform(.3, 3)), V3(x * 1.05, y + 3, r.uniform(.3, 3)), .05 * (1 - son) + .003)
    T.parca('supur', SIRA, .8, supur, GRI)
    def yuvarlan(a, i, t):                                       # dipte ileri yuvarlanan toz öbekleri
        r = RS(44); u = ss(0, .8, t); son = ss(.6, 1, t)
        for k in range(26):
            y = r.uniform(1, 18) * (.3 + .7 * u); x = r.uniform(-1, 1) * y * .27
            R = r.uniform(.5, 1.1) * (1 - .9 * son)
            if R > .05: yumru(a, V3(x, y, R * .8), R, r, (1.2, 1, .85), n=6, m=12)
    T.parca('yuvarlan', SIRA, 1.1, yuvarlan, KUM)
    T.bitir()


# ================================================================ Gufū Bōha (ref: atanın çevresinde dönen beyaz rüzgâr perdesi), 3.4 m
def j_gufu_boha():
    T = Teknik('gufu_boha')
    def perde(a, i, t):
        f = i / 8 * TP
        for k in range(9):
            z = .2 + k * .48; R = 3.4 - .15 * abs(k - 4) * .3
            for j in range(3):
                g0 = j * TP / 3 + f * (1 if k % 2 else -1) + k * .5
                halka(a, V3(0, 0, z), V3(0, 0, 1), R, g0, g0 + 1.7, .3, n=14)
    T.parca('perde', [i / 15 for i in range(8)], 8 / 15, perde, AK, dongu=True)
    T.parca('sapma', SIRA, .35, lambda a, i, t: patla(a, t, 1.4, .12, 7), AK)
    T.bitir()


# ================================================================ Daikamaitachi (ref: dev yelpaze savuruşu, kesici rüzgâr bombası): +Y ileri 32 m, 40°
def j_daikamaitachi_no_jutsu():
    T = Teknik('daikamaitachi_no_jutsu')
    def savur(a, i, t):
        u = ss(0, .45, t); son = ss(.5, 1, t)
        for k in range(13):
            s = (k - 6) / 6; v = np.linspace(0, u, 16)
            P = np.stack([s * 11 * v + .8 * np.sin(v * 6 + k), 30 * v, 1.4 + 2.5 * abs(s) * v + .8 * np.cos(v * 5 + k)], 1)
            serit(a, P, (.9 - .3 * abs(s)) * (1 - son) + .004, kop=.4, kat=3)
    T.parca('savur', SIRA, .9, savur, KESIK)
    def bicak(a, i, t):                                          # uçan tek orak: yatay hilal 4 m (oyunda hızla ileri)
        son = ss(.6, 1, t); g = np.linspace(-1.1, 1.1, 16)
        serit(a, np.stack([np.sin(g) * 2, np.cos(g) * .9 - .9, np.zeros(16)], 1), .34 * (1 - son) + .004, kop=.3, kat=3)
        serit(a, np.stack([np.sin(g) * 1.6, np.cos(g) * .7 - 1.1, np.zeros(16) + .05], 1), .14 * (1 - son) + .003, kop=.5, kat=2)
    T.parca('bicak', [0, .1, .2, .3, .45, .6, .75, .9, 1.], .6, bicak, KESIK)
    def yarik(a, i, t):                                          # yer: kesik çizgi (+Y 3 m)
        son = ss(.5, 1, t)
        serit(a, np.array([(0, -1.5, .02), (.15, 0, .02), (0, 1.5, .02)]), .2 * (1 - son) + .004, kop=.5, kat=2)
    T.parca('yarik', [0, .25, .5, .75, 1.], 5.0, yarik, ('E8E0D0', 'B8A888', '7A6A50', '4A3E2C', '1E1810'))
    T.bitir()


# ================================================================ Kyodai Sensu (ref: Temari'nin üç aylı dev yelpazesi; savruluşta yatay beyaz akım bandı)
def j_kyodai_sensu():
    T = Teknik('kyodai_sensu')
    def gale(a, i, t):                                           # +Y 0..14 m (oyunda savuruşa göre ölçeklenir): geniş yatay akım bandı
        u = ss(0, .5, t); son = ss(.55, 1, t); r = RS(i + 9)
        for k in range(10):
            z = .3 + k * .35; s = (k % 5 - 2) / 2; v = np.linspace(0, u, 14)
            P = np.stack([s * 4.5 * v + .4 * np.sin(v * 7 + k), 14 * v, z + .4 * np.sin(v * 5 + k * 1.3)], 1)
            serit(a, P, .45 * (1 - son) + .004, kop=.4, kat=3)
        for k in range(10):
            y = r.uniform(1, 13) * u; hiz(a, V3(r.uniform(-3, 3) * y / 14, y, r.uniform(.3, 3.4)), V3(r.uniform(-3, 3) * y / 14, y + 2.5, r.uniform(.3, 3.4)), .05 * (1 - son) + .003)
    T.parca('gale', SIRA, .7, gale, AK)
    def firtina(a, i, t):                                        # üçüncü savuruş: hedefte kalkan hortum (2 sn)
        u = ss(0, .3, t); son = ss(.75, 1, t); f = t * 14
        for k in range(8):
            g = np.linspace(0, 2.4 * TP, 26) + f + k * TP / 8; v = np.linspace(0, 1, 26); R = (1 + 3.5 * v) * u
            serit(a, np.stack([np.cos(g) * R, np.sin(g) * R, 9 * v * u], 1), .4 * (1 - son) + .004, kop=.4, kat=3)
    T.parca('firtina', [i / 12 for i in range(13)], 2.0, firtina, AK)
    T.bitir()


if __name__ == '__main__': calistir(globals())
