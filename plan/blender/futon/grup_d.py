"""Fūton grup D (refs/futon/<id>): Fūjin no Jutsu, Fūsajin, Atsugai, Hava Mermisi.
bash plan/blender/futon/bl.sh grup_d.py -- id"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from canli import *
from grup_a import serit, hiz, yumru, RS, fr, TP, RUZGAR
from grup_b import halka, top, patla, toz_hilal, SOGUK
GRI = ('C9C4BA', 'A8A196', '867E72', '5E574E', '2E2A26')        # toz: ışık alan kati (öz parlak değil)
TURUNCU = ('E8B07A', 'D48E52', 'B06A36', '7E4A26', '3A2414')    # Fūsajin toz öbekleri (ref: turuncu kümeler)
BASINC = ('FFFFFF', 'FFF8E2', 'F4E6B4', 'C8B888', '5E5640')     # Atsugai: beyaz-sarı parlak kubbe
def _bos(ciz):
    def f(a, i, t):
        ciz(a, i, t)
        if a.n == 0: soluk(a, RS(1))
    return f


_P = Teknik.parca
def _parca(s, ad, zaman, sure, ciz, *x, **k): return _P(s, ad, zaman, sure, _bos(ciz), *x, **k)
Teknik.parca = _parca
SIRA = [0, .06, .12, .19, .27, .36, .46, .57, .69, .82, 1.]


# ================================================================ Fūjin no Jutsu (ref: ağızdan yere doğru genişleyen gri toz akıntısı, sonra toz bulutu)
def j_futon_fujin_no_jutsu():
    T = Teknik('futon_fujin_no_jutsu')
    def akim(a, i, t):                                           # merkez ağız, +Y ileri: 11 m'de yere (z -1.5) iner, 0.3 -> 3.5 m genişler
        u = ss(0, .45, t); son = ss(.6, 1, t); r = RS(i * 3 + 1)
        if u < .02: return
        for k in range(13):
            s = (k - 6) / 6; n = 12; v = np.linspace(0, u, n); y = 11 * v
            P = np.stack([s * (.2 + 3.0 * v) + .1 * np.sin(v * 9 + k), y, -1.5 * v ** 2 + .15 * s * np.cos(v * 7 + k)], 1)
            serit(a, P, (.95 - .35 * abs(s)) * (1 - son) + .004, kop=.45, kat=3)
        for k in range(10):
            x = r.uniform(-1.5, 1.5) * u; y0 = r.uniform(1, 10) * u
            hiz(a, V3(x * y0 / 11, y0, -1.5 * (y0 / 11) ** 2 + .2), V3(x * y0 / 11, y0 + 2.5, -1.5 * ((y0 + 2) / 11) ** 2 + .2), .05 * (1 - son) + .003)
    T.parca('akim', SIRA, .7, akim, GRI)
    def bulut(a, i, t):                                          # yerde 7 m'lik ağır toz bulutu: yumrular kabarır, sonra çöker
        r = RS(91); u = ss(0, .25, t); son = ss(.7, 1, t)
        for k in range(64):                                      # sık, iç içe geçen yuvarlak öbekler (ayrı kaya gibi değil, tek kabarık bulut)
            g = r.uniform(0, TP); d = math.sqrt(r.uniform(0, 1)) * 6.0; h = r.uniform(0, 2.6) * (1 - .6 * d / 6.5)
            R = r.uniform(1.5, 2.3) * (.3 + .7 * u) * (1 - .8 * son)
            if R < .05: continue
            yumru(a, V3(math.cos(g) * d, math.sin(g) * d, h * (1 - .7 * son) + R * .5), R, r, (1, 1, .8), n=7, m=14)
        for k in range(4):                                       # içinde ağır dönen toz kolları
            halka(a, V3(0, 0, .8 + k * .5), V3(0, 0, 1), 3 + k * .9, k * 1.5 + t * 3, k * 1.5 + t * 3 + 2.2, .3 * (1 - son) + .004)
    T.parca('bulut', [i / 10 for i in range(11)], 4.0, bulut, GRI)
    T.bitir()


# ================================================================ Fūsajin (ref: rüzgâr çizgileri içinde sürüklenen turuncu toz öbekleri), 4 sn döner
def j_fusajin_no_jutsu():
    T = Teknik('fusajin_no_jutsu')
    def girdap(a, i, t):                                         # 8 kare döngü: 6 m yarıçaplı alçak hortum
        f = i / 8 * TP; r = RS(5)
        for k in range(7):
            g0 = k * TP / 7 + f; R = 2 + k * .6; z = .3 + (k % 3) * .7
            g = np.linspace(g0, g0 + 1.6, 14)
            serit(a, np.stack([np.cos(g) * R, np.sin(g) * R, z + .25 * np.sin(np.linspace(0, np.pi, 14))], 1), .32, kop=.4, kat=3)
    T.parca('girdap', [i / 15 for i in range(8)], 8 / 15, girdap, GRI, dongu=True)
    def obek(a, i, t):                                           # akıntıda sürüklenen turuncu toz kümeleri (döngü)
        f = i / 8 * TP; r = RS(17)
        for k in range(16):
            g = r.uniform(0, TP) + f * (.6 + .2 * (k % 3)); R = r.uniform(2, 6); z = r.uniform(.4, 2.5)
            yumru(a, V3(math.cos(g) * R, math.sin(g) * R, z), r.uniform(.35, .7), r, (1.5, 1, .8), n=6, m=12)
    T.parca('obek', [i / 15 for i in range(8)], 8 / 15, obek, TURUNCU, dongu=True)
    T.parca('toz', [0, .06, .13, .21, .3, .42, .56], .6, lambda a, i, t: toz_hilal(a, t, 10, 5.0, .2, 6, (.15, .7)), GRI)
    T.bitir()


# ================================================================ Atsugai (ref: hedefte patlayan dev beyaz-sarı basınç kubbesi, parlak öz, savrulan kaya)
def j_futon_atsugai():
    T = Teknik('futon_atsugai')
    def nefes(a, i, t):                                          # +Y 0..1 (oyunda boy = uzaklık): kalın sıkışık akım
        u = ss(0, .4, t); son = ss(.55, 1, t)
        for k in range(7):                                       # düz, kalın, paralel akım demeti (boyu oyunda uzaklığa ölçeklenir)
            g = k * TP / 7; v = np.linspace(0, u, 10); R = .15 + .25 * (k % 2)
            serit(a, np.stack([np.full(10, math.cos(g) * R), v, np.full(10, math.sin(g) * R)], 1), .22 * (1 - son) + .004, kop=.4, kat=3)
    T.parca('nefes', SIRA, .5, nefes, BASINC, yol_boy=1.0)
    def topla(a, i, t):                                          # hedefte içe sarılan basınç: dışarıdan merkeze dönen yaylar, top küçülüp sıkışır
        R = 5.5 - 4.3 * ss(0, 1, t)
        top(a, R, t * 9, .35 + .2 * t, n=7)
    T.parca('topla', [i / 10 for i in range(11)], 1.2, topla, BASINC)
    def kubbe(a, i, t):                                          # patlama: yarım küre kabuk 1 -> 9 m, enlem yayları + parlak öz
        u = ss(0, .5, t) ** .6; son = ss(.45, 1, t); R = 1 + 8 * u; w = .9 * (1 - son) + .004
        for k in range(9):
            enl = (k + .3) / 9 * (math.pi / 2); z = math.sin(enl) * R; rr = math.cos(enl) * R
            for j in range(5):
                g0 = j * TP / 5 + k * .7
                halka(a, V3(0, 0, z - 1.5), V3(0, 0, 1), rr, g0, g0 + 1.4, w * (1.2 - k / 10))
        top(a, 1.4 * (1 - son) + .05, t * 6, .5 * (1 - son) + .01, n=4)
    T.parca('kubbe', SIRA, 1.1, kubbe, BASINC)
    def kaya(a, i, t):                                           # savrulan kaya / toprak parçaları (ışık alan kati)
        r = RS(33); u = ss(0, .7, t); son = ss(.6, 1, t)
        for k in range(22):
            d = birim(V3(r.normal(0, 1), r.normal(0, 1), abs(r.normal(.6, .5)))); v = r.uniform(5, 11)
            c = d * v * u + V3(0, 0, -6 * u * u - 1.4)
            R = r.uniform(.15, .45) * (1 - son)
            if R > .03: yumru(a, c, R, r, (1.3, 1, .8), n=3, m=6)
    T.parca('kaya', SIRA, 1.4, kaya, ('8A7458', '6C5840', '4E3E2C', '362A1E', '1A140E'))
    T.parca('toz', [0, .06, .13, .21, .3, .42, .56], .8, lambda a, i, t: toz_hilal(a, t, 14, 8.0, .35, 9, (.1, .8)), GRI)
    T.bitir()


# ================================================================ Hava Mermisi (ref: yağmurda görünen saydam kenarlı küre mermi, dış halkası belirgin)
def j_wind_release_air_bullets():
    T = Teknik('wind_release_air_bullets')
    def mermi(a, i, t):                                          # 8 kare döngü: 0.7 m küre: üç dik halka + içte dönen yaylar
        f = i / 8 * TP
        for ek in ((0, 0, 1), (0, 1, 0), (1, 0, .3)):
            halka(a, V3(0, 0, 0), V3(*ek), .7, f, f + TP * .85, .09, n=20)
        top(a, .45, f, .07, n=4)
        for k in range(4):
            hiz(a, V3(.3 * math.cos(k * 1.6), -.6, .3 * math.sin(k * 1.6)), V3(.3 * math.cos(k * 1.6), -2.4, .3 * math.sin(k * 1.6)), .03)
    T.parca('mermi', [i / 15 for i in range(8)], 8 / 15, mermi, SOGUK, dongu=True)
    T.parca('patla', SIRA, .45, lambda a, i, t: patla(a, t, 2.2, .22, 9), SOGUK)
    T.bitir()


if __name__ == '__main__': calistir(globals())
