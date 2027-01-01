"""Taijutsu grup 7: Iaigiri, Iaidō, Konoha Reppū, Konoha Daisenpū, Konoha Shōfū.  bash bl.sh grup_7.py -- id
Oyun kodu godot/scripts/combat/fx/taijutsu_g7.gd."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from tai import *

MOR = ('FFFFFF', 'EEE4FF', 'B89CE8', '5C3C98', '140A28')          # Iaigiri: mor çekiş
CELIK = ('FFFFFF', 'E8ECF2', 'B4BCC8', '5C6470', '10141C')
AKKARA = ('FFFFFF', 'F4F4F6', 'C8C8D0', '0A0A0E', '2A0608')        # Iaidō: ak çizgi, kara kenar
TOZ = ('D8B888', 'A8845A', '7A5A3A', '4E3824', '1A120C')
YAPRAK = ('F4FFE0', 'B8E070', '6AAA30', '2E6418', '0C1E06')         # Konoha yaprağı
LEE = ('FFFFFF', 'F0FFE8', 'A8E098', '3E8A3A', '0A1E0A')            # Lee'nin tekme izi: ak-yeşil


def yaprak(a, p, e, r, boy=.12):
    """tek Konoha yaprağı: sivri uçlu yassı baklava (orta damarlı iki yarım)"""
    p = np.asarray(p, float); e = birim(np.asarray(e, float)); x = birim(np.cross(e, birim(r.normal(0, 1, 3)))); n = np.cross(e, x) * .008
    q = np.array([p - e * boy, p + x * boy * .45, p + e * boy, p - x * boy * .45])
    a.kati(np.vstack([q + n, q - n]), [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], kon=.008, tonlar=(1, 2, 3))


def kilic(a):
    """sağ ele bağlı düz kılıç: -Y (kemiğin +Z'si) boyunca 0.6 m"""
    V = np.array([[-.01, 0, -.03], [.01, 0, -.03], [.01, 0, .03], [-.01, 0, .03], [-.003, -.58, -.025], [.003, -.58, -.025], [.003, -.62, 0], [-.003, -.58, .025]])
    a.kati(V, [(0, 1, 2, 3), (4, 5, 6, 7), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], kon=.007, tonlar=(0, 1, 2))
    V = np.array([[-.02, 0, -.02], [.02, 0, -.02], [.02, 0, .02], [-.02, 0, .02], [-.02, .18, -.02], [.02, .18, -.02], [.02, .18, .02], [-.02, .18, .02]])
    a.kati(V, [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], kon=.006, tonlar=(3, 3, 3))


# ================================================================ Iaigiri: kınından çekilen tek geniş mor yay, önündeki yer tozla kalkar
def j_iaigiri():
    T = Teknik('iaigiri')
    T.parca('kilic', [0], 1., lambda a, i, t: kilic(a), CELIK, dongu=True)
    z, s = kare(4)
    def parilti(a, i, t):                                        # çekişten önce kın ağzında dört uçlu ak parıltı
        r = RS(10)
        if i == 3: return soluk(a, r)
        b = [.6, 1, .5][i]
        for g in range(4): d = V3(math.cos(g * 1.571 + .3), 0, math.sin(g * 1.571 + .3)); diken(a, d * .01, d * .45 * b, .05 * b, r, 4, (0, 1, 1))
    T.parca('parilti', z, s, parilti, MOR)
    z, s = kare(8)
    def yay_(a, i, t):                                           # 4 m yarıçaplı ±80 derece geniş mor hilal + içinde ak ince yay + uçta mor diken yıldızı
        r = RS(20)
        if i == 7: return soluk(a, r)
        b = [.6, 1, 1, .9, .7, .45, .25][i]; g0 = math.radians(-80); g1 = g0 + math.radians(160) * min(1, (i + 1) / 2)
        yay(a, (0, 0, 0), (0, .08, 1), (0, 1, 0), 4.0, g0 + max(0, i - 3) * .5, g1, .7 * b, .06, r, 22, (1, 2, 2))
        yay(a, (0, 0, .1), (0, .04, 1), (0, 1, 0), 3.6, g0 + .1, g1 - .1, .28 * b, .04, r, 20, (0, 0, 1))
        if 1 <= i <= 5: yildiz(a, (0, 2.0, 0), 2.4 * b, 12, RS(21), .1, .25, (1, 2, 2), yassi=((0, 0, 1), .4))
    T.parca('yay', z, s, yay_, MOR)
    z, s = kare(14)
    def toz(a, i, t):                                            # önündeki yelpazede (±60 derece, 3.5-6 m) kalkan toz
        r = RS(30)
        if i == 13: return soluk(a, r)
        for k in range(9): rr = RS(31 + k); g = math.radians(rr.uniform(-60, 60)); q = rr.uniform(3.5, 6) + t * 1.6; top(a, (math.sin(g) * q, math.cos(g) * q, .5 + t * .5), .6 * max(0, 1 - i / 13) * (1 - math.exp(-t * 12)) + .04, r, ton=(0, 1, 2), n=5, m=10)
    T.parca('toz', z, s, toz, TOZ)
    T.bitir()


# ================================================================ Iaidō: göz açıp kapayana dek tek çizgi; çizgi ikiye ayrılır, geçtiği yol iki yana toz atar
def j_iaido():
    T = Teknik('iaido')
    z, s = kare(7)
    def cizgi_(a, i, t):                                         # +Y 0..1 (oyunda boyca uzar): ak öz kara kenar ince çizgi; 0.08 sn sonra yukarı-aşağı iki çizgiye ayrılır
        r = RS(10)
        if i == 6: return soluk(a, r)
        ay = [0, 0, .06, .14, .2, .22][i]; w = [.05, .05, .045, .04, .03, .015][i]
        for sg in ((1, -1) if ay else (0,)): a.ark(np.array([[0, 0, sg * ay], [0, .5, sg * ay], [0, 1, sg * ay]]), [.004, w, .004], .5, oz=.6, kon=.45, kat=2, nab=0, sivri=(1, 1), yan=4, kt=3)
        if i < 2: yildiz(a, (0, 0, 0), 1.4 * [.7, 1][i], 4, RS(11), .1, .05, (0, 0, 1), yassi=((0, 1, 0), .1), cek=False)
    T.parca('cizgi', z, s, cizgi_, AKKARA)
    z, s = kare(8)
    def toz(a, i, t):                                            # +Y 0..1 boyunca iki yana savrulan toz
        r = RS(20)
        if i == 7: return soluk(a, r)
        for k in range(6):
            y = (k + .5) / 6
            for sx in (-1, 1): top(a, (sx * (.4 + t * 2.4), y, .25 + t * .2), .2 * (1 - i / 8) + .03, r, ton=(0, 1, 2), n=4, m=8)
    T.parca('toz', z, s, toz, TOZ)
    z, s = kare(5)
    def kesik(a, i, t):                                          # gecikmeli kesik: dik ak-kızıl kısa yay
        r = RS(30)
        if i == 4: return soluk(a, r)
        yay(a, (0, -1.0, 0), (1, 0, 0), (0, 1, 0), 1.6, -.5, -.5 + 1.0 * min(1, (i + 1) / 2), .16 * [.7, 1, .6, .3][i], .04, r, 12, (0, 1, 4))
    T.parca('kesik', z, s, kesik, ('FFFFFF', 'FFE8E8', 'D04050', '18141C', '3A0810'))
    T.bitir()


# ================================================================ Konoha Reppū: yerden süpüren alçak tekme; yapraklar yerde dönerek savrulur
def j_konoha_reppu():
    T = Teknik('konoha_reppu')
    z, s = kare(6)
    def supur(a, i, t):                                          # yere yakın (0.3 m) yatay geniş yay
        r = RS(10)
        if i == 5: return soluk(a, r)
        yay(a, (0, 0, .3), (0, 0, 1), (0, 1, 0), 1.4, -1.4, -1.4 + 2.8 * min(1, (i + 1) / 2), .2 * [.7, 1, .9, .5, .3][i], .05, r, 16, (0, 1, 2))
    T.parca('supur', z, s, supur, LEE)
    z, s = kare(12)
    def yap(a, i, t):                                            # 20 yaprak yerde dönen girdapla dışa savrulur, salınarak düşer
        r = RS(20)
        if i == 11: return soluk(a, r)
        for k in range(20):
            rr = RS(21 + k); g = rr.uniform(0, 6.28) + t * 5; q = .4 + t * rr.uniform(2, 4); p = V3(math.cos(g) * q, math.sin(g) * q, .2 + rr.uniform(.2, 1.2) * math.sin(min(math.pi, t * 4)))
            yaprak(a, p, rr.normal(0, 1, 3) + V3(0, 0, math.sin(t * 9 + k)), rr)
    T.parca('yaprak', z, s, yap, YAPRAK)
    T.bitir()


# ================================================================ Konoha Daisenpū: üç yükselen dönen tekme; her birinde yapraklı hortum halkası
def j_konoha_daisenpu():
    T = Teknik('konoha_daisenpu')
    z, s = kare(6)
    def tekme(a, i, t):                                          # bedenin çevresinde yükselen yatık tam halka (sarmal)
        r = RS(10)
        if i == 5: return soluk(a, r)
        u = np.linspace(0, min(1, (i + 1) / 2) * .95, 24); g = u * 6.283; R = 1.1 + .1 * np.sin(u * 9)
        P = np.c_[np.cos(g) * R, np.sin(g) * R, .4 + u * 1.0]; a.ark(P, (.16 * np.sin(np.pi * np.clip(u / max(u[-1], .01), .05, .95)) + .01) * [1, 1, .9, .6, .35][i], .5, oz=.5, kon=.25, kat=3, nab=0, sivri=(1, 1), yan=4)
    T.parca('tekme', z, s, tekme, LEE)
    z, s = kare(10)
    def hortum(a, i, t):                                         # dönerek yükselen yaprak hortumu
        r = RS(20)
        if i == 9: return soluk(a, r)
        for k in range(18):
            rr = RS(21 + k); g = rr.uniform(0, 6.28) + t * 12; h = rr.uniform(0, 1) * (.5 + t * 4); q = .5 + h * .35
            yaprak(a, V3(math.cos(g) * q, math.sin(g) * q, h), V3(-math.sin(g), math.cos(g), .4), rr)
    T.parca('hortum', z, s, hortum, YAPRAK)
    T.bitir()


# ================================================================ Konoha Shōfū: çömelip yukarı fırlatan tekme; yapraklar yukarı fışkırır
def j_konoha_shofu():
    T = Teknik('konoha_shofu')
    z, s = kare(6)
    def tekme(a, i, t):                                          # ileride yerden göğe dikey yay (düzlem: ileri + yukarı)
        r = RS(10)
        if i == 5: return soluk(a, r)
        yay(a, (0, 0, .9), (1, 0, 0), (0, 0, -1), 1.2, -.3, -.3 + 2.8 * min(1, (i + 1) / 2), .22 * [.7, 1, .9, .5, .3][i], .06, r, 14, (0, 1, 2))
        for k in range(3): x = (k - 1) * .2; cizgi(a, (x, .8, 1 + t * 6), (x, .8, 2.6 + t * 6), .05 * (1 - i / 6))
    T.parca('tekme', z, s, tekme, LEE)
    z, s = kare(12)
    def yap(a, i, t):                                            # yukarı fışkırıp tepede açılan, salınarak inen yapraklar
        r = RS(20)
        if i == 11: return soluk(a, r)
        for k in range(20):
            rr = RS(21 + k); d = V3(rr.normal(0, .5), rr.normal(0, .5), 0); vz = rr.uniform(6, 9); p = d * t * 2 + V3(math.sin(t * 8 + k) * .2, 0, .4 + vz * t - 6 * t * t)
            yaprak(a, p, rr.normal(0, 1, 3), rr)
    T.parca('yaprak', z, s, yap, YAPRAK)
    T.bitir()


if __name__ == '__main__': calistir(globals())   # grup_8/9 yaprak için içe aktarır
