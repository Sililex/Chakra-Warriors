"""Fūton grup C (Storm tarzı): Uzukaze, Kazanami, Fūjinheki, Kamaitachi, Jūha Shō.
bash plan/blender/futon/bl.sh grup_c.py -- id"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from canli import *
from grup_a import serit, hiz, RS, fr, TP, RUZGAR, TOPRAK
from grup_b import halka, toz_hilal, patla, SOGUK, NANE, KESIK
MAVI = ('FFFFFF', 'DCEFFF', '98C6F0', '4E86C4', '182E5C')       # Kamaitachi: soluk mavi orak
HASIR = ('FFFFFF', 'E6FFF6', 'A4EED8', '5CB8A4', '17463E')      # Fūjinheki


def sarmal(a, R0, R1, H0, H1, tur, faz, w, n=18, kop=.5, kat=4):
    """yükselen sarmal şerit: yarıçap R0->R1, yükseklik H0->H1, tur kadar döner"""
    u = np.linspace(0, 1, n); R = R0 + (R1 - R0) * u; g = faz + tur * TP * u
    serit(a, np.stack([np.cos(g) * R, np.sin(g) * R, H0 + (H1 - H0) * u], 1), w, kop, kat)


# ================================================================ Uzukaze: yükselen burgu, tepede durur, tersine dönüp çakılır
def j_futon_uzu():
    T = Teknik('futon_uzu')
    Z = [0, .05, .1, .16, .23, .31, .4, .5, .6, .68, .76, .84, .92, 1.0]
    def burgu(a, i, t):
        yuk = ss(0, .45, t); dus = ss(.6, .95, t); H = 6.5 * yuk * (1 - .85 * dus); don = t * 14 * (1 if t < .55 else -1.4)
        for k in range(5):
            h0 = H * (.0 + .12 * k) * (1 - dus); h1 = max(h0 + .6, H * (.55 + .09 * k))
            sarmal(a, .5 + .15 * k + 1.5 * dus, 1.4 + .3 * k + 2 * dus, h0, h1, 1.1, k * TP / 5 + don, (.16 - .015 * k) * (1 - .5 * dus) + .02, kop=fr(k * .61))
        if t < .9:
            for k in range(6): g = k * TP / 6 + don * .6; hiz(a, V3(math.cos(g) * 2.2, math.sin(g) * 2.2, .3), V3(math.cos(g) * 1.6, math.sin(g) * 1.6, .3 + H * .7), .03)
    T.parca('burgu', Z, 1.05, burgu, RUZGAR)
    T.parca('dagil', [0, .05, .11, .18, .27, .38, .5], .55, lambda a, i, t: toz_hilal(a, t, 9, 2.0, .15, 7, (.2, .8)), RUZGAR)
    T.bitir()


# ================================================================ Kazanami: üst üste binen kısa sırtlardan üç halka (kiremit gibi dizili dik hilaller)
def j_kazanami():
    T = Teknik('kazanami')
    def kur(R, n, tohum):
        def ciz(a, i, t):
            u = ss(0, .35, t); son = ss(.35, .7, t); Rr = R * (.55 + .45 * u)
            for k in range(n):
                g = k * TP / n + fr(k * .618 + tohum) * .15; d = V3(math.cos(g), math.sin(g), 0); q = V3(-math.sin(g), math.cos(g), 0); s = np.linspace(-1, 1, 10)
                P = np.array([d * (Rr + .4 * x * x) + q * x * (TP * Rr / n * .7) + V3(0, 0, .15 + (1.3 + .1 * R) * (1 - x * x) * (1 - .6 * son)) for x in s])   # dik yay: ortası yüksek, dışa yatık
                serit(a, P, (.13 + .006 * R) * (1 - son) + .004, kop=fr(k * .41 + tohum), kat=4 if k % 2 else 3)
        return ciz
    Z = [0, .04, .08, .13, .19, .26, .34, .43, .52]
    for j, R in enumerate((5., 8., 11.)): T.parca('halka%d' % j, Z, .6, kur(R, 14 + 4 * j, j * .3), RUZGAR)
    def topla(a, i, t):                                          # avuçta toplanan beş kısa hilal
        u = ss(0, .25, t); son = ss(.2, .3, t)
        for k in range(5): g = k * TP / 5 + t * 6; halka(a, V3(0, 0, .3), (0, 0, 1), 1.2 * (1 - u) + .2, g, g + 1.4, .05 * (1 - son) + .004, 10)
    T.parca('topla', [0, .05, .1, .16, .22, .28], .3, topla, RUZGAR)
    T.bitir()


# ================================================================ Fūjinheki: hasır gibi örülü, iki yöne dönen şeritlerden duvar (atanın çevresinde)
def j_fujinheki():
    T = Teknik('fujinheki')
    def orgu(a, i, t):
        f = i / 8
        for k in range(6):
            yon = 1 if k % 2 == 0 else -1
            sarmal(a, 1.7, 1.7, -.1, 2.5, .55 * yon, k * TP / 6 + yon * f * TP / 3, .1, 16, kop=.5, kat=4 if k % 2 else 3)
        for k in range(3): halka(a, V3(0, 0, .5 + k * .8), (0, 0, 1), 1.95, f * TP / 2 + k * 2.1, f * TP / 2 + k * 2.1 + 2.2, .05, 14, kop=.5)
    T.parca('orgu', [i / 15 for i in range(8)], 8 / 15, orgu, HASIR, dongu=True)
    T.parca('sapma', [0, .04, .09, .15, .22, .3], .35, lambda a, i, t: patla(a, t, .9, .08, 7), HASIR)
    T.parca('cikis', [0, .05, .1, .16, .23, .31, .4], .45, lambda a, i, t: toz_hilal(a, t, 8, 1.6, .12, 2, (.1, .7)), HASIR)
    T.bitir()


# ================================================================ Kamaitachi: yelpaze savuruşu (üç dev mavi hilal ileri fırlar) + 24 m koridor boyunca kapanan makas ağızları
def j_kamaitachi_no_jutsu():
    T = Teknik('kamaitachi_no_jutsu')
    def savur(a, i, t):
        for k in range(3):
            y = 1 + 17 * ss(.05 * k, .6 + .05 * k, t); son = ss(.55, .85, t); g = np.linspace(-1, 1, 16); R = 2.4 + .4 * k; rl = (k - 1) * .35
            P = np.stack([g * R, y - .9 * g * g, 1.1 + k * .3 + g * rl], 1)
            serit(a, P, .28 * (1 - son) + .004, kop=.3 + .2 * k)
        u = ss(0, .2, t); son = ss(.15, .35, t)
        for k in range(3):                                       # yelpaze yayı: yandan öne süpüren yatay yay
            g = np.linspace(-1.9, -1.9 + 3.8 * u + .05, 16); rr = 2.6 + .4 * k
            serit(a, np.stack([np.sin(g) * rr, np.cos(g) * rr * .55 + .6, np.full(16, 1.1 + .25 * k)], 1), .12 * (1 - son) + .004, kop=.4)
    T.parca('savur', [0, .04, .08, .13, .19, .26, .34, .43, .53, .64, .76], .85, savur, MAVI)
    def koridor(a, i, t):
        for k in range(9):
            t0 = .1 + k * .11; u = ss(t0, t0 + .18, t); son = ss(t0 + .3, t0 + .55, t)
            if u <= 0 or son > .97: continue
            y = 3 + k * 2.2; ac = 1.2 * (1 - u)                      # makas: iki orak ağzı kapanır
            for s in (-1, 1):
                g = np.linspace(0, 1, 12); P = np.stack([s * (1.8 * (1 - g) + .2) * (1 + .3 * ac), y + (g - .5) * 1.6, .3 + 2.6 * g * (1 - g) * 2 + s * ac * g], 1)
                serit(a, P, .16 * (1 - son) + .004, kop=fr(k * .3 + s), kat=4)
            sarmal(a, .6, 1.6, .1, 3.2 * u, .9, k * 1.7 + t * 10, .07 * (1 - son) + .004, 14, kop=.5, kat=3)
        if a.n == 0: soluk(a, RS(i))
    T.parca('koridor', [.1 + .07 * i for i in range(20)], 1.55, koridor, MAVI)
    r = RS(4); dl = [(np.stack([np.full(6, x) + r.normal(0, .3, 6), np.linspace(-11, 11, 6)], 1), np.full(6, .9) * r.uniform(.6, 1.2)) for x in (-1.5, -.4, .7, 1.6)]
    T.iz('iz', dl, 12, TOPRAK, '000000', n=384, kalin=.05, kor_en=0.)
    T.bitir()


# ================================================================ Jūha Shō (ref refs/futon/juha_sho): avuç itişiyle ileri koşan mavi canavar dalgası:
# arkadan yükselip önde aşağı kıvrılan beş pençe sırtı (dalga başı gibi), altta açık çene, arkada kopan yele çizgileri
CANAVAR = ('FFFFFF', 'D8F0FF', '7EC4FF', '2F7EDC', '0E2A66')
def j_juha_sho():
    T = Teknik('juha_sho')
    def canavar(a, i, t):                                        # merkez el hizası (yer z -1.3), +Y ileri; 8 kare döngü: sırtlar dalgalanır
        f = i / 8 * TP; r = RS(i * 13 + 5)
        for k, x in enumerate(np.linspace(-2.4, 2.4, 5)):
            dz = .25 * math.sin(f + k * 1.3); dy = .2 * math.cos(f + k)
            P = np.array([(x * .5, -6.5, -1.0), (x * .8, -3.6, 1.2 + dz), (x * .95, -1.4, 2.5 + dz), (x, .3 + dy, 2.4 + dz),
                          (x * 1.02, 1.3 + dy, 1.3), (x * 1.05, 1.0 + dy, .2)])
            serit(a, P, .62 - .08 * abs(x), kop=.35, kat=4)
        for s_ in (-1, 1):                                       # çene: alttan öne uzanıp yukarı kıvrılan iki kalın kol, uçta diş
            P = np.array([(s_ * 2.2, -3.0, -1.1), (s_ * 1.9, -.6, -.9), (s_ * 1.3, 1.6, -.6), (s_ * .7, 2.4, .1)])
            serit(a, P, .42, kop=.4, kat=3)
        for k in range(7):                                       # yele: arkaya kopan hız çizgileri
            x = r.uniform(-2.6, 2.6); z = r.uniform(-.6, 2.6)
            hiz(a, V3(x, -4.5 - r.uniform(0, 1), z), V3(x * 1.1, -10 - r.uniform(0, 3), z * .8), .05)
    T.parca('canavar', [i / 15 for i in range(8)], 8 / 15, canavar, CANAVAR, dongu=True)
    def acil(a, i, t):                                           # avuçta patlayan kısa hilal taç
        u = ss(0, .6, t); son = ss(.3, 1, t)
        for k in range(6):
            g = k * TP / 6 + .3; R = .4 + 1.6 * u
            gg = np.linspace(g, g + .9, 8)
            serit(a, np.stack([np.cos(gg) * R, .6 * u + .2 * np.sin(np.linspace(0, np.pi, 8)), np.sin(gg) * R], 1), .2 * (1 - son) + .004, kop=.4)
    T.parca('acil', [0, .04, .08, .13, .19, .26, .34], .38, acil, CANAVAR)
    def yarik(a, i, t):                                          # geçtiği yerde kalan yer izi: pençe tırmıkları (yer z 0, +Y)
        r = RS(77)
        for x in np.linspace(-2.2, 2.2, 5):
            P = np.array([(x, 0, .02), (x + r.uniform(-.2, .2), 4, .02), (x + r.uniform(-.3, .3), 8, .02)])
            serit(a, P, .22 * (1 - ss(.5, 1, t)) + .004, kop=.5, kat=2)
    T.parca('yarik', [0, .2, .4, .6, .8], 4.0, yarik, KESIK)
    T.parca('toz', [0, .06, .13, .21, .3, .42, .56], .6, lambda a, i, t: toz_hilal(a, t, 8, 2.4, .13, 4, (.15, .7)), RUZGAR)
    T.bitir()


if __name__ == '__main__': calistir(globals())
