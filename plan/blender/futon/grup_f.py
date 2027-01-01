"""Fūton grup F (refs/futon/<id>): Shinkū Taigyoku, Shinkū Renpa, Shinkūjin, Rasen Shōheki.
bash plan/blender/futon/bl.sh grup_f.py -- id"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from canli import *
from grup_a import serit, hiz, RS, TP, RUZGAR
from grup_b import halka, top, patla, SOGUK, KESIK
import grup_d                                                   # boş kare koruması
from grup_d import SIRA
YESIL = ('FFFFFF', 'E6FFE0', 'A8F0A0', '5CBC64', '1A4A22')       # Shinkūjin (ref: bıçağı saran yeşil vakum halkaları)
RASEN = ('FFFFFF', 'DFF4FF', '8CD0FF', '3C8CE0', '102C66')       # Rasen Shōheki
DONGU = [i / 15 for i in range(8)]


# ================================================================ Shinkū Taigyoku (ref: ağızdan çıkan, kenarı halka halka dönen dev vakum küresi)
def j_futon_shinku_taigyoku():
    T = Teknik('futon_shinku_taigyoku')
    def kure(a, i, t):                                           # 1.4 m küre: yüzeyde dönen hilaller + ekvatorda iç içe halkalar + arkada hız
        f = i / 8 * TP
        top(a, 1.4, f, .16, n=8)
        for j, R in enumerate((1.55, 1.8, 2.05)):
            g0 = f * (1 + .3 * j) + j * 2
            halka(a, V3(0, 0, 0), V3(0, 1, 0), R, g0, g0 + TP * .7, .12 - .03 * j, n=24)
        for k in range(8):
            g = k * TP / 8; hiz(a, V3(math.cos(g) * 1.1, -1.2, math.sin(g) * 1.1), V3(math.cos(g) * 1.2, -4.5, math.sin(g) * 1.2), .05)
    T.parca('kure', DONGU, 8 / 15, kure, SOGUK, dongu=True)
    def cek(a, i, t):                                            # nefes: ağza doğru daralan halkalar (+Y ağızdan ileri)
        for k in range(4):
            u = (t + k * .25) % 1; R = 2.6 * (1 - u) + .2
            halka(a, V3(0, 1.5 + 3 * (1 - u), 0), V3(0, 1, 0), R, k, k + TP * .8, .1 * (1 - u) + .01, n=20)
    T.parca('cek', SIRA, .4, cek, SOGUK)
    T.parca('patla', SIRA, .7, lambda a, i, t: (patla(a, t, 7.0, .5, 14), top(a, 3.5 * (1 - ss(0, .8, t)) + .05, t * 8, .3 * (1 - t) + .01, n=6)), SOGUK)
    T.bitir()


# ================================================================ Shinkū Renpa (ref: baş savruluşuyla art arda çıkan ince keskin vakum dalgaları)
def j_futon_shinku_renpa():
    T = Teknik('futon_shinku_renpa')
    def dalga(a, i, t):                                          # +Y ileri: 3 m enli, öne kavisli ince hilal bıçak + iki kardeş çizgi
        f = i / 8; g = np.linspace(-1.2, 1.2, 18)
        serit(a, np.stack([np.sin(g) * 1.6, np.cos(g) * .7 - .7, np.zeros(18)], 1), .32, kop=.3, kat=3)
        for s in (-1, 1): serit(a, np.stack([np.sin(g) * 1.3, np.cos(g) * .5 - 1.1 - .1 * f, np.full(18, s * .25)], 1), .1, kop=.5, kat=2)
        hiz(a, V3(0, -.6, 0), V3(0, -3.2, 0), .05)
    T.parca('dalga', DONGU, 8 / 15, dalga, KESIK, dongu=True)
    T.parca('kesik', SIRA, .4, lambda a, i, t: patla(a, t, 2.0, .2, 8), KESIK)
    T.bitir()


# ================================================================ Shinkūjin (ref: kunaiye üflenen vakum: bıçağı saran yeşil sarmal halkalar)
def j_futon_shinkujin():
    T = Teknik('futon_shinkujin')
    def sar(a, i, t):                                            # bıçak boyunca (+Y 0..0.5 m) dönen sarmal halkalar + uçtan öne uzayan vakum
        f = i / 8 * TP
        for k in range(4):
            y = .05 + k * .14; R = .09 + .04 * k
            halka(a, V3(0, y, 0), V3(0, 1, 0), R, f + k, f + k + TP * .75, .025, n=14)
        g = np.linspace(0, 3 * TP, 24) + f; v = np.linspace(0, 1, 24)
        serit(a, np.stack([np.cos(g) * .06, .5 + .9 * v, np.sin(g) * .06], 1), .05, kop=.4, kat=2)
    T.parca('sar', DONGU, 8 / 15, sar, YESIL, dongu=True)
    def kesik(a, i, t):                                          # savuruş: yatay geniş yay (+Y ileri, 2.2 m) + iki yeşil halka
        u = ss(0, .4, t); son = ss(.4, 1, t); g = np.linspace(-1.4, 1.4 * (2 * u - 1), 18)
        serit(a, np.stack([np.sin(g) * 2.2, np.cos(g) * 1.1, np.zeros(18)], 1), .3 * (1 - son) + .004, kop=.3, kat=3)
        for k in range(2): halka(a, V3(0, 1.2 + k * .5, 0), V3(0, 1, 0), .4 + .3 * k + u, t * 9 + k, t * 9 + k + 4, .06 * (1 - son) + .004)
    T.parca('kesik', SIRA, .45, kesik, YESIL)
    T.bitir()


# ================================================================ Rasen Shōheki (ref: avuçtaki Rasengan dağılıp kişinin önünde sarmal bariyer olur)
def j_futon_rasen_shoheki():
    T = Teknik('futon_rasen_shoheki')
    def top_(a, i, t):                                           # avuçta küçük dönen top
        top(a, .32, i / 8 * TP, .06, n=6)
    T.parca('top', DONGU, 8 / 15, top_, RASEN, dongu=True)
    def perde(a, i, t):                                          # 3.2 m: kişiyi saran, yukarı doğru sarmal kollar (döngü)
        f = i / 8 * TP
        for k in range(6):
            g = np.linspace(0, 1.3 * TP, 30) + f + k * TP / 6; v = np.linspace(0, 1, 30); R = 3.2 - .9 * v ** 2
            serit(a, np.stack([np.cos(g) * R, np.sin(g) * R, .1 + 3.6 * v], 1), .3, kop=.4, kat=3)
        for k in range(3): halka(a, V3(0, 0, .4 + k * 1.2), V3(0, 0, 1), 3.3 - .2 * k, -f * 1.5 + k, -f * 1.5 + k + 4, .12)
    T.parca('perde', DONGU, 8 / 15, perde, RASEN, dongu=True)
    T.parca('acil', SIRA, .5, lambda a, i, t: (patla(a, t, 3.5, .3, 12), top(a, .4 + 3 * ss(0, .6, t), t * 10, .25 * (1 - t) + .01, n=6)), RASEN)
    T.parca('parca', SIRA, .35, lambda a, i, t: patla(a, t, 1.2, .1, 7), RASEN)
    T.bitir()


if __name__ == '__main__': calistir(globals())
