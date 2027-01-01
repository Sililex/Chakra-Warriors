"""Fūton grup I (Kazahana): Kazekiri Mai, Sabaku Arashi, Kamaitachi Rendan, Kaze no Yaiba, Tatsumaki Kabe, Fūjin-ya.
bash plan/blender/futon/bl.sh grup_i.py -- id      (+Y ileri, +Z yukarı)"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from canli import *
from grup_a import serit, hiz, yumru, RS, TP, TOZ
from grup_b import halka, top, patla, KESIK
import grup_d
from grup_d import SIRA
from grup_e import MAVI, KUM, AK
NANE = ('FFFFFF', 'E8FFF4', 'A8F0CC', '58BC92', '164A36')        # Kazekiri Mai: nane yeşili dans bıçakları
DONGU = [i / 15 for i in range(8)]


def _hilal(a, R, w, ac=1.2, kalin=.3, kat=3):                    # +Y'ye bakan hilal bıçak (XY düzlemi)
    g = np.linspace(-ac, ac, 18); s = np.cos(g / ac * np.pi / 2)
    serit(a, np.stack([np.sin(g) * R, np.cos(g) * R * .45, np.zeros(18)], 1), w * (.25 + .75 * s) + .01, kop=.3, kat=kat)


# ================================================================ Kazekiri Mai (dönerek dans: çevreye saçılan nane yeşili rüzgâr bıçakları)
def j_kazahana_kazekiri_mai():
    T = Teknik('kazahana_kazekiri_mai')
    T.parca('bicak', DONGU, 8 / 15, lambda a, i, t: (_hilal(a, .6, .28), hiz(a, V3(0, -.2, 0), V3(0, -1.4, 0), .04)), NANE, dongu=True)
    def etek(a, i, t):                                           # dansın eteği: belde 1.6 m dönen kıvrık şeritler
        u = ss(0, .3, t); son = ss(.5, 1, t)
        for k in range(8):
            g = np.linspace(0, 1.1, 12) + k * TP / 8 + t * 5; v = np.linspace(0, 1, 12); R = .5 + 1.2 * v * u
            serit(a, np.stack([np.cos(g) * R, np.sin(g) * R, .2 * np.sin(v * 3 + k) - .1], 1), .22 * (1 - son) + .004, kop=.4, kat=3)
    T.parca('etek', SIRA, .5, etek, NANE)
    T.bitir()


# ================================================================ Sabaku Arashi (ref: kişiyi saran, gökyüzünü örten kum fırtınası halkası)
def j_kazahana_sabaku_arashi():
    T = Teknik('kazahana_sabaku_arashi')
    def perde(a, i, t):                                          # 6..13 m yarıçapta dönen kalın kum bantları + yerde kabaran kum öbekleri (döngü)
        f = i / 8 * TP; r = RS(77)
        for k in range(14):
            R0 = 6 + (k % 7) * 1.1; z = .4 + (k // 2) * .7; g = np.linspace(0, 1.6, 22) + f * (.6 + .05 * k) + k * 1.9
            serit(a, np.stack([np.cos(g) * R0, np.sin(g) * R0, z + .5 * np.sin(g * 3 + k)], 1), .7, kop=.45, kat=3)
        for k in range(26):
            g = r.uniform(0, TP) + f * .3; R0 = r.uniform(6, 12.5)
            yumru(a, V3(math.cos(g) * R0, math.sin(g) * R0, .5 + r.uniform(0, 1.5)), r.uniform(.8, 1.4), r, (1.3, 1, .8), n=7, m=14)
    T.parca('perde', DONGU, 8 / 15, perde, KUM, dongu=True)
    def ufur(a, i, t):                                           # tek kum savruntusu (3 m)
        u = ss(0, .4, t); son = ss(.5, 1, t)
        for k in range(3):
            v = np.linspace(0, u, 12); serit(a, np.stack([.3 * np.sin(v * 6 + k), 3 * v, .4 * k * v], 1), .35 * (1 - son) + .004, kop=.4, kat=3)
    T.parca('ufur', SIRA, .6, ufur, KUM)
    T.bitir()


# ================================================================ Kamaitachi Rendan (ref: yelpazeyle art arda fırlatılan orak rüzgârlar)
def j_kazahana_kamaitachi_rendan():
    T = Teknik('kazahana_kamaitachi_rendan')
    def orak(a, i, t):                                           # 1.5 m kesik kenarlı orak + iki yan iz çizgisi
        _hilal(a, 1.5, .45, 1.25)
        for s in (-1, 1): hiz(a, V3(s * .8, -.1, 0), V3(s * .7, -2.2, 0), .05)
        for k in range(3): hiz(a, V3((k - 1) * .5, .4, 0), V3((k - 1) * .5, -1.6, 0), .03)
    T.parca('orak', DONGU, 8 / 15, orak, MAVI, dongu=True)
    T.parca('kesik', SIRA, .35, lambda a, i, t: (patla(a, t, 1.6, .18, 8), _hilal(a, .8 + 1.2 * t, .3 * (1 - t) + .01)), MAVI)
    T.bitir()


# ================================================================ Kaze no Yaiba (ref: elden uzanan görünmez rüzgâr kılıcı, çok geniş savuruş)
def j_kazahana_kaze_no_yaiba():
    T = Teknik('kazahana_kaze_no_yaiba')
    def el(a, i, t):                                             # +Y 0..2.5 m, uca doğru incelen titrek kılıç
        f = i / 8 * TP; v = np.linspace(0, 1, 16)
        for s in (-1, 1): serit(a, np.stack([s * .1 * (1 - v) + .02 * np.sin(v * 18 + f), 2.5 * v, .02 * np.cos(v * 15 + f)], 1), .05, kop=.4, kat=2)
        hiz(a, V3(0, (i / 8) * 2, 0), V3(0, min(2.5, (i / 8) * 2 + .7), 0), .03)
    T.parca('el', DONGU, 8 / 15, el, AK, dongu=True)
    def yay(a, i, t):                                            # 6.5 m yarıçap, -100..100 derece; uçta kum savrulur
        u = ss(0, .4, t); son = ss(.4, 1, t); g = np.linspace(-1.75, -1.75 + 3.5 * u + .01, 30); r = RS(5)
        for k, R in enumerate((6.5, 5.5, 4.5)):
            serit(a, np.stack([np.sin(g) * R, np.cos(g) * R, np.full(30, -.1 * k)], 1), (.55 - .14 * k) * (1 - son) + .004, kop=.3, kat=3)
    T.parca('yay', SIRA, .5, yay, AK)
    def kum(a, i, t):
        r = RS(9); u = ss(0, 1, t)
        for k in range(10):
            g = r.uniform(-.6, .6); d = 3 + r.uniform(0, 3) * u
            yumru(a, V3(math.sin(g) * d, math.cos(g) * d, .3 + u), (.5 + .5 * u) * (1 - ss(.6, 1, t)) + .03, r, (1.2, 1, .8), n=7, m=14)
    T.parca('kum', SIRA, .9, kum, KUM)
    T.bitir()


# ================================================================ Tatsumaki Kabe (ref: kişinin çevresinde dikilen beyaz hortum sütunları)
def j_kazahana_tatsumaki_kabe():
    T = Teknik('kazahana_tatsumaki_kabe')
    def duvar(a, i, t):                                          # 3.8 m yarıçapta dönen 6 hortum sütunu, 7 m boy + tabanda halka
        f = i / 8 * TP
        for c in range(6):
            gc = c * TP / 6 + f * .25; cx, cy = math.cos(gc) * 3.8, math.sin(gc) * 3.8
            for k in range(3):
                g = np.linspace(0, 3 * TP, 30) + f * 2 + k * TP / 3; v = np.linspace(0, 1, 30); R = .35 + .9 * v
                serit(a, np.stack([cx + np.cos(g) * R, cy + np.sin(g) * R, 7 * v], 1), .16 + .1 * v, kop=.4, kat=3)
        halka(a, V3(0, 0, .2), V3(0, 0, 1), 4.2, f, f + TP * .9, .3, n=40)
    T.parca('duvar', DONGU, 8 / 15, duvar, AK, dongu=True)
    T.parca('sav', SIRA, .35, lambda a, i, t: patla(a, t, 1.4, .16, 8), AK)
    T.bitir()


# ================================================================ Fūjin-ya (rüzgâr oku: yaydan çıkan, tüyü hız çizgisi olan ok)
def j_kazahana_fujin_ya():
    T = Teknik('kazahana_fujin_ya')
    def ok(a, i, t):                                             # +Y'ye uçan 2 m ok: sivri uç + gövde + arkada açılan tüy çizgileri + dönen halka
        f = i / 8 * TP
        serit(a, np.array([[0, -1.2, 0], [0, .4, 0], [0, .8, 0]], float), .07, kop=.4, kat=3)
        serit(a, np.array([[0, .7, 0], [0, 1.05, 0], [0, 1.25, 0]], float), .22, kop=.2, kat=3)
        for k in range(6):
            g = k * TP / 6 + f; hiz(a, V3(math.cos(g) * .12, -.8, math.sin(g) * .12), V3(math.cos(g) * .4, -2.4, math.sin(g) * .4), .04)
        halka(a, V3(0, .2, 0), V3(0, 1, 0), .35, f, f + TP * .8, .05)
    T.parca('ok', DONGU, 8 / 15, ok, MAVI, dongu=True)
    T.parca('birak', SIRA, .3, lambda a, i, t: (halka(a, V3(0, .3, 0), V3(0, 1, 0), .3 + 1.3 * t, t * 7, t * 7 + 5, .12 * (1 - t) + .005), patla(a, t, 1.0, .1, 6)), MAVI)
    T.bitir()


if __name__ == '__main__': calistir(globals())
