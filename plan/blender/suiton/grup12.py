"""Suiton grup 12 - köpük teknikleri: Kibaku Awa, Mekura Awa, Sumi Awa Bakuhatsu, Sekken Awa, Bubble Clone. Birim metre, ileri = +Y, yukarı = +Z.
blender -b --python grup12.py -- [id...]   (kaynak kareleri: _tmp/vs2/K_hepsi.jpg satır kibaku / mekura / sumi / sekken / awaklon; suiton.mp4 7:46-8:08, 5:08)"""
import sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from su_akisi import *

BK = dict(akis=0, eksen=(0, 0, 1), sik=(1.0, .4, 1.4, 0), yat=(0, 0, 0, 0), dil_boy=.01, katman=0)
BP = dict(akis=1, eksen=(0, 0, 0), sik=(1.4, .5, 1.4, .3), yat=(0, 0, 0, 0), dil_boy=.02, katman=0)
fr = lambda x: x - np.floor(x)


def _kabarcik(T, ad, R, K=1.0):
    """tekniğin kendi süzülen kabarcığı: yamulup soluyan zar"""
    def ciz(al, t):
        f = TP * t / K
        al.damga(np.zeros(3), R, .0, .5, (0, 0, 0))
        for d, w in (((1, 0, 0), np.sin(f)), ((-1, 0, 0), np.sin(f)), ((0, 0, 1), -np.sin(f)), ((0, 0, -1), -np.sin(f)), ((0, 1, 0), np.cos(f)), ((0, -1, 0), np.cos(f))):
            al.damga(np.array(d, float) * R * .2 * (1 + .5 * w), R * .9, .0, .5, (0, 0, 0))
    m = R * 1.45
    T.parca(ad, 8, K, ((-m, -m, -m), (m, m, m)), max(.012, R * .04), max(.01, R * .03), ciz, dongu=True, adapt=.45, pay=.03, boya=dict(BK, yirt_bas=.99))


# ================================================================ Kibaku Awa
def j_kibaku_awa():
    """Kibaku Awa (suiton.mp4 7:46-7:53, Utakata): chakra yüklü kabarcık süzülür, değdiği anda göz alan beyaz bir patlamayla infilak eder
    (ekran beyaza keser), yerde kararmış çukur ve toz kalır. 'kabarcik' süzülür; 'patla': içten beyaz çekirdekli, dışa sivri dilli
    patlama küresi (sert kenarlı beyaz-sarı bantlar, koyu kontur), çevresinde savrulan toprak parçaları."""
    T = Teknik('kibaku_awa')
    _kabarcik(T, 'kabarcik', .45)
    P = .6
    rng = np.random.default_rng(61)
    DL = [rng.normal(size=3) for _ in range(26)]
    def patla(al, t):
        u = ss(0, P * .4, t); son = ss(P * .45, P, t)
        al.damga(np.zeros(3), (.3 + 1.9 * u) * (1 - .55 * son), 1.2 - .8 * son, .5, (0, 0, 0))
        for d in DL:                                                                                          # dışa sivri dil
            d = d / np.linalg.norm(d); d[2] = abs(d[2]) * .8 + .1; d /= np.linalg.norm(d); w = np.linspace(0, 1, 6)
            L = (1.6 + .9 * fr(d[0] * 7)) * u
            yol_damga(al, np.outer(1.2 * u + w * L, d), (.28 * (1 - w) + .03) * (1 - .7 * son), 1.0 - .7 * w, d * 6)
    T.parca('patla', 10, P, ((-4.5, -4.5, -2.0), (4.5, 4.5, 4.5)), .07, .06, patla, adapt=.4, pay=.05, boya=BP)
    T.iz(lambda x, y, r, a, g: ss(.85, .45, r + .15 * g(5, 3)))
    T.bitir()


# ================================================================ Mekura Awa
def j_mekura_awa():
    """Mekura Awa (suiton.mp4 8:01-8:08): rakibin yüzü önünde küçük kabarcıklar parlak ışıkla patlar, rakip gözlerini tutup bağırır.
    'kabarcik' küçük parlak kabarcık; 'parla': yüz önünde açılan sert beyaz ışık yıldızı (uzun-kısa sivri ışınlar, katı)."""
    T = Teknik('mekura_awa')
    _kabarcik(T, 'kabarcik', .12, .6)
    P = .45
    def parla(al, t):
        u = ss(0, P * .3, t); son = ss(P * .4, P, t)
        al.damga(np.zeros(3), (.08 + .35 * u) * (1 - son), 1.3, .5, (0, 0, 0))
        for i in range(12):
            a = i * TP / 12; L = (1.3 if i % 2 == 0 else .7) * u * (1 - .6 * son); w = np.linspace(0, 1, 6)
            d = np.array([np.cos(a), 0, np.sin(a)])
            yol_damga(al, np.outer(w * L, d), (.07 * (1 - w) + .008) * (1 - .6 * son), 1.3, (0, 0, 0))
    T.parca('parla', 8, P, ((-1.5, -.3, -1.5), (1.5, .3, 1.5)), .02, .016, parla, adapt=.35, pay=.02, boya=BP)
    T.bitir()


# ================================================================ Sumi Awa Bakuhatsu
def j_sumi_awa_bakuhatsu():
    """Sumi Awa Bakuhatsu (suiton.mp4 7:37-7:45): içi kapkara mürekkep dolu kabarcıklar süzülür, patlayınca dikenli siyah mürekkep
    yıldızı saçılır, görüşü kapatır, yere siyah leke. 'kabarcik' koyu içli kabarcık; 'patla' sivri dikenli siyah mürekkep patlaması."""
    T = Teknik('sumi_awa_bakuhatsu')
    _kabarcik(T, 'kabarcik', .5)
    P = .6
    rng = np.random.default_rng(71)
    DL = [rng.normal(size=3) for _ in range(18)]
    def patla(al, t):
        u = ss(0, P * .35, t); son = ss(P * .5, P, t)
        al.damga(np.array([0, 0, -.6 * son]), (.4 + .8 * u) * (1 - .5 * son), .0, .5, (0, 0, 0))
        for d in DL:
            d = d / np.linalg.norm(d); w = np.linspace(0, 1, 6)
            yol_damga(al, np.outer(.5 * u + w * (1.0 + .8 * fr(d[1] * 5)) * u, d) - np.outer(w ** 2 * son * .8, [0, 0, 1]), (.18 * (1 - w) + .02) * (1 - .5 * son), .0, d * 5)
    T.parca('patla', 10, P, ((-2.8, -2.8, -2.4), (2.8, 2.8, 2.8)), .045, .04, patla, adapt=.4, pay=.04, boya=BP)
    T.iz(lambda x, y, r, a, g: ss(.8, .4, r + .25 * g(6, 4)))
    T.bitir()


# ================================================================ Sekken Awa
def j_sekken_awa():
    """Sekken Awa (suiton.mp4 7:54-8:00): yere yayılan kaygan sabun köpüğü; üstüne basan kayar (ayak köpükte kayıp düşer).
    'yayil': ağızdan / borudan dökülen köpük yerde dışa yayılır; 'kopuk': yerde kalan köpük tabakası (küçük kabarcık yumruları, döngü)."""
    T = Teknik('sekken_awa')
    rng = np.random.default_rng(81)
    Y = .9
    YB = [(rng.uniform(0, TP), np.sqrt(rng.uniform(0, 1)), rng.uniform(.12, .3)) for _ in range(120)]
    def yayil(al, t):
        u = ss(0, Y, t)
        for a, r, s in YB:
            rr = r * 4.5 * u
            al.damga(np.array([np.cos(a) * rr, np.sin(a) * rr, s * .3]), s * (.4 + .6 * u), .6, .5, (np.cos(a), np.sin(a), 0))
    T.parca('yayil', 10, Y, ((-5, -5, -.3), (5, 5, .6)), .05, .04, yayil, adapt=.4, pay=.03, boya=BK)
    K = 2.0
    def kopuk(al, t):
        f = TP * t / K
        for i, (a, r, s) in enumerate(YB):
            rr = r * 4.5
            al.damga(np.array([np.cos(a) * rr, np.sin(a) * rr, s * .3 + .03 * np.sin(f + i)]), s * (1 + .1 * np.sin(f * 2 + i)), .6, .5, (0, 0, 0))
    T.parca('kopuk', 8, K, ((-5, -5, -.3), (5, 5, .6)), .05, .04, kopuk, dongu=True, adapt=.4, pay=.03, boya=BK)
    T.bitir()


# ================================================================ Bubble Clone
def j_bubble_clone_technique():
    """Bubble Clone (suiton.mp4 5:08-5:20, Utakata): kabarcıklar üst üste birleşip yapanın biçimini alır (içinde yapanın gölgesi), kopya
    dokunulunca patlar. 'olus': yerden yukarı dizilen kabarcık kümesi insan boyunda birleşir; 'patla' kabarcık zarı dışa saçılır."""
    T = Teknik('bubble_clone_technique')
    O = .7
    rng = np.random.default_rng(91)
    OB = [(rng.uniform(-.3, .3), rng.uniform(-.2, .2), z, rng.uniform(.18, .28)) for z in np.linspace(.2, 1.7, 14)]
    def olus(al, t):
        for i, (x, y, z, r) in enumerate(OB):
            g = ss(i / len(OB) * O * .6, i / len(OB) * O * .6 + .2, t)
            if g > 0: al.damga(np.array([x * (1 - .5 * ss(O * .7, O, t)), y, z * (.6 + .4 * g)]), r * g, .0, .5, (0, 0, 1))
    T.parca('olus', 10, O, ((-.8, -.8, -.2), (.8, .8, 2.2)), .025, .02, olus, adapt=.45, pay=.03, boya=dict(BK, yirt_bas=.99))
    P = .45
    PD = [rng.normal(size=3) for _ in range(30)]
    def patla(al, t):
        u = ss(0, P, t)
        for d in PD:
            d = d / np.linalg.norm(d); p = np.array([0, 0, 1.0]) + d * (.5 + 1.4 * u) + np.array([0, 0, -1.0 * u * u])
            yol_damga(al, np.stack([p, p - d * .25 * (1 - u)]), np.array([.06, .025]) * (1 - .5 * u) + .012, .3 + .6 * (d[2] > .3), (0, 0, -1))
    T.parca('patla', 8, P, ((-2.2, -2.2, -.6), (2.2, 2.2, 2.8)), .035, .025, patla, adapt=.4, pay=.03, boya=dict(BK, yirt_bas=.55))
    T.bitir()


if __name__ == '__main__':
    calistir(globals())
