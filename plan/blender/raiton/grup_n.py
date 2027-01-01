"""Raiton, 2. tur dili: Chō Biburāto Raitontō, Fang's Rush, Girochin Doroppu, Kage Bunshin: Raikirisō, Kieru Rasengan.  bash bl.sh grup_n.py -- id
Oyun kodu raiton_g13.gd (mekanik eski RaitonFXE ile aynı)."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from canli import *
from grup_b import _isabet, MAVI, TOPRAK, kare15, ZP
from grup_d import CELIK
from grup_g import katana
RS = lambda k: np.random.default_rng(int(k) + 51001)
RAIKIRI = ('FFFFFF', 'DDF0FF', '88C4FF', '3070C8', '08204A')
RASEN = ('F4FBFF', 'A8DCFF', '4CA0F0', '1A5AB0', '06183C')


def kiba_kilic(a, r):
    """Kiba: geniş, uca doğru genişleyip kesik biten, sırtı dişli kısa kılıç (+Y), koyu kabza"""
    V = [V3(0, 0, 0), V3(.03, .02, 0), V3(.045, .55, .004), V3(.05, .78, .01), V3(0, .82, .03), V3(-.01, .7, .0), V3(-.035, .62, -.01), V3(-.012, .5, -.01), V3(-.03, .38, -.012), V3(-.012, .26, -.012), V3(-.025, .14, -.012), V3(-.01, .02, -.014)]
    a.kati(np.array(V), [tuple(range(len(V))), tuple(range(len(V)))[::-1]], kon=.006, tonlar=(1, 2, 3), kop=.98)
    a.kati(np.array([V3(.03, -.02, .02), V3(-.03, -.02, .02), V3(-.03, -.02, -.02), V3(.03, -.02, -.02), V3(0, -.2, 0)]), [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4), (3, 2, 1, 0)], kon=.008, tonlar=(3, 4, 4), kop=.98)


def _akim(T, ad, tohum, L=.9, w=.022, n=10):
    z, s = kare15(n)
    def f(a, i, t):                                              # bıçağa yapışık zikzak + uçtan kaçan kıl
        r = RS(i * 11 + tohum); Y = np.linspace(.02, L, 8)
        for j in range(7): simsek(a, (r.normal(0, .03), Y[j], r.normal(0, .03)), (r.normal(0, .03), Y[j + 1], r.normal(0, .03)), w, r, 2, .2, 0, 0, bagli=True)
        for k in range(2): d = birim(r.normal(0, 1, 3) + [0, .6, 0]); simsek(a, (0, L * r.uniform(.4, 1), 0), V3(0, L, 0) + d * r.uniform(.2, .4), w * .8, r, 3, .25, .2, 1)
    T.parca(ad, z, s, f, MAVI, dongu=True)


# ================================================================ Chō Biburāto Raitontō: titreşen şimşek kılıcıyla dört seri kesik
def j_cho_biburato_raitonto():
    T = Teknik('cho_biburato_raitonto')
    T.parca('kilic', [0], 1., lambda a, i, t: katana(a, RS(0)), CELIK, dongu=True)
    z, s = kare15(6)
    def titre(a, i, t):                                          # titreşim: bıçağın iki yanında ±.03 kayık ince kopyalar gibi duran kısa düz çizgiler (bulanık değil, keskin)
        r = RS(i * 7 + 100)
        for x in (-.035, .035):
            for k in range(4): y = r.uniform(.1, .9); simsek(a, (x * (1 + i % 2), y, 0), (x * (1 + i % 2), y + .1, 0), .008, r, 1, 0, 0, 0)
        simsek(a, (0, .95, 0), (r.normal(0, .1), 1.2, r.normal(0, .1)), .015, r, 2, .3, 0, 0)
    T.parca('titre', z, s, titre, MAVI, dongu=True)
    Z = [0, .033, .07, .12, .18]
    def kesik(a, i, t):                                          # merkez göğüs, +Y ileri: 120 derece ince keskin hilal (1.4 m) + üstünde sıçrayan diş
        r = RS(i * 17 + 120)
        if i == 4: return soluk(a, r)
        w = [.035, .05, .035, .015][i]
        G = np.radians(np.linspace(-60, 60, 7)); P = [V3(math.sin(g) * 1.4, math.cos(g) * 1.4, 0) for g in G]
        for j in range(6): simsek(a, P[j], P[j + 1], w, r, 2, .06, .1, 1, bagli=True)
        for j in range(1, 6, 2): simsek(a, P[j], P[j] * 1.25 + [0, 0, r.normal(0, .15)], w * .5, r, 2, .3, 0, 0)
    T.parca('kesik', Z, .2, kesik, MAVI)
    Z = [0, .033, .08, .14, .2, .28]
    def kivil(a, i, t):                                          # çarpışan kılıçtan fışkıran kıvılcım çeşmesi (+Y öne, yukarı yay)
        r = RS(i * 13 + 140)
        if i == 5: return soluk(a, r)
        for k in range(22 if i < 3 else 8): r2 = RS(k + 160); d = birim(V3(r2.normal(0, .6), r2.uniform(.4, 1), r2.uniform(.2, 1))); a.kivilcim(d * (.2 + 6 * t) - [0, 0, 5 * t * t], d, .16, .012)
    T.parca('kivil', Z, .3, kivil, RAIKIRI)
    _isabet(T, 180); T.bitir()


# ================================================================ Fang's Rush: iki Kiba ile atılış, hedefte kapanan çene gibi ikiz kesik
def j_fang_s_rush():
    T = Teknik('fang_s_rush')
    T.parca('kilic', [0], 1., lambda a, i, t: kiba_kilic(a, RS(1)), CELIK, dongu=True)
    _akim(T, 'akim', 200, .82, .025)
    Z = [0, .033, .07, .12, .18, .25, .33]
    def isir(a, i, t):                                           # merkez hedef önü, +Y ileri: üstten ve alttan kapanan iki diş yayı (çene) + ortada kalın çakma + kıvılcım
        r = RS(i * 29 + 220)
        if i == 6: return soluk(a, r)
        w = [.06, .09, .08, .06, .035, .015][i]; k_ = min(1, (i + 1) / 2.)
        for s_ in (1, -1):
            P = [V3(math.sin(g) * 1.2, .2 + .6 * math.cos(g), s_ * (.9 - .7 * k_) * math.cos(g)) for g in np.linspace(-1.2, 1.2, 7)]
            for j in range(6): simsek(a, P[j], P[j + 1], w, r, 2, .08, .1, 1, bagli=True)
            for j in (1, 3, 5): simsek(a, P[j], P[j] - [0, 0, s_ * .3], w * .6, r, 1, 0, 0, 0)       # dişler
        if i >= 1: govde(a, (0, -.3, 0), (r.normal(0, .2), 1.8, r.normal(0, .2)), w * 1.2, r, .12, .25)
        for k in range(12 if i < 4 else 3): r2 = RS(k + 240); d = birim(V3(r2.normal(0, .6), 1, r2.normal(0, .6))); a.kivilcim(d * (.3 + 8 * t), d, .18, .013)
    T.parca('isir', Z, .36, isir, MAVI)
    _isabet(T, 260); T.bitir()


# ================================================================ Girochin Doroppu: havada takla, şimşekli topuk giyotin gibi iner
def j_girochin_doroppu():
    T = Teknik('girochin_doroppu')
    z, s = kare15(8)
    def topuk(a, i, t):                                          # ayağa bağlı: topuktan geriye savrulan kalın kollar
        r = RS(i * 7 + 300)
        for k in range(3): simsek(a, (r.normal(0, .05), 0, 0), (r.normal(0, .2), -r.uniform(.6, 1.2), r.uniform(-.1, .5)), .04, r, 4, .2, .2, 1)
    T.parca('topuk', z, s, topuk, MAVI, dongu=True)
    Z = [0, .033, .07, .12, .18, .26]
    def giyotin(a, i, t):                                        # yukarıdan (z 2.6, geride) yere (z 0, önde) inen kalın yarım ay iz (+Y ileri)
        r = RS(i * 17 + 320)
        if i == 5: return soluk(a, r)
        w = [.07, .1, .08, .05, .025][i]
        P = [V3(0, -.3 + 1.0 * math.sin(g), 1.3 + 1.3 * math.cos(g)) for g in np.linspace(0, np.pi, 8)]
        for j in range(7): simsek(a, P[j], P[j + 1], w, r, 2, .08, .1, 1, bagli=True)
        for j in range(1, 7, 2): simsek(a, P[j], P[j] + V3(0, -.4, r.uniform(-.1, .3)), w * .4, r, 2, .3, 0, 0)
    T.parca('giyotin', Z, .3, giyotin, MAVI)
    Z = [0, .033, .07, .12, .18, .26, .35, .45]
    def cak(a, i, t):                                            # merkez yer: topuk değdiği yerden yukarı taç + yerde yıldız + kıvılcım
        r = RS(i * 31 + 340)
        if i == 7: return soluk(a, r)
        w = [.12, .18, .14, .1, .07, .04, .02][i]
        for k in range(5): d = birim(V3(r.normal(0, .6), r.normal(0, .6), 1)); simsek(a, (0, 0, .1), d * r.uniform(1.5, 3), w * .6, r, 4, .2, .25, 1)
        for k in range(8): g = k * .785 + r.uniform(-.2, .2); q = 3.4 * min(1, (i + 1) / 2.); simsek(a, (0, 0, .05), (math.cos(g) * q, math.sin(g) * q, .05), w * .5, r, 5, .15, .3, 1, tb=0.)
        for k in range(12 if i < 5 else 3): r2 = RS(k + 360); d = birim(V3(r2.normal(0, .8), r2.normal(0, .8), r2.uniform(.4, 1))); a.kivilcim(d * (.3 + 8 * t) - [0, 0, 5 * t * t], d, .18, .013)
    T.parca('cak', Z, .5, cak, MAVI)
    dl = lichtenberg(3.4, 7, RS(4), adim=.18, nokta=300, ic=.3, kill=.24, don=.42)
    T.parca('kaya', ZP, .533, lambda a, i, t: (parcala(a, None, dl, min(i, 4), guc=1.5), moloz(a, t, dl, 22, 380, 1.3)), TOPRAK)
    T.parca('yarik', [0], 1., lambda a, i, t: (parcala(a, None, dl, 4, guc=1.5), moloz(a, .533, dl, 22, 380, 1.3)), TOPRAK, dongu=True)
    T.iz('iz', dl, 3.4, ('8E6A44', '10181A'), 'B9DCFF', n=320, kalin=.1, kor_en=.34)
    _isabet(T, 400); T.bitir()


# ================================================================ Kage Bunshin: Raikirisō: klonun iki elinde Raikiri, hedefi iki yandan sıkıştırır
def j_kage_bunshin_raikiriso():
    T = Teknik('kage_bunshin_raikiriso')
    z, s = kare15(12)
    def raikiri(a, i, t):                                        # avuçta: beyaz öz düğüm + sık dışa kollar (kuş cıvıltısı) + aşağı yere kaçan kol (Chidori'den iri ve beyaz)
        r = RS(i * 11 + 400)
        for k in range(7): d = birim(r.normal(0, 1, 3)); e = birim(r.normal(0, 1, 3)); simsek(a, d * .05, e * .18, .04, r, 2, .3, 0, 0)
        for k in range(10): d = birim(r.normal(0, 1, 3)); simsek(a, d * .14, d * r.uniform(.35, .65), .02, r, 3, .3, .25, 1)
        simsek(a, (0, 0, 0), (r.normal(0, .3), r.normal(0, .3), -1.0), .02, r, 5, .25, .3, 1)
    T.parca('raikiri', z, s, raikiri, RAIKIRI, dongu=True)
    Z = [0, .033, .07, .12, .18, .26, .35]
    def sikis(a, i, t):                                          # merkez hedef göğsü: iki yandan (x ±) içe saplanan kalın gövde, karşı yandan fışkıran kollar
        r = RS(i * 29 + 420)
        if i == 6: return soluk(a, r)
        w = [.1, .14, .12, .09, .06, .03][i]
        for s_ in (1, -1):
            govde(a, (s_ * .8, -.2, 0), (0, 0, 0), w, r, .12, .2)
            for k in range(3): d = birim(V3(-s_, r.normal(0, .5), r.normal(0, .5))); simsek(a, (0, 0, 0), d * r.uniform(1.2, 2.4), w * .5, r, 4, .2, .25, 1)
        for k in range(12 if i < 4 else 3): r2 = RS(k + 440); d = birim(r2.normal(0, 1, 3)); a.kivilcim(d * (.3 + 9 * t), d, .2, .013)
    T.parca('sikis', Z, .4, sikis, RAIKIRI)
    dl = [(np.c_[RS(k + 3).normal(0, .04, 12), np.linspace(-1, 1, 12)], np.linspace(.5, .8, 12), 0) for k in range(1)]
    T.iz('oluk_iz', dl, 1.0, ('5A4A3E', '08080C'), 'B9DCFF', n=256, kalin=.05, kor_en=.3)
    _isabet(T, 460); T.bitir()


# ================================================================ Kieru Rasengan: fırlatılınca kaybolup hedefin yanında yeniden beliren Rasengan
def j_kieru_rasengan():
    T = Teknik('kieru_rasengan')
    z, s = kare15(8)
    def top(a, i, t):                                            # r .35 küre: dışta keskin kenarlı dönen sarmal şeritler (3 kat ton), içte açık öz; kabuk değil, ayrık şeritler
        r = RS(500); fz = i / 8. * 2 * np.pi
        for k in range(7):
            e0 = r.uniform(-1.2, 1.2); P = []
            for u in np.linspace(0, 1.6, 9):
                g = fz + k * .9 + u * 2.2; e = e0 + .5 * math.sin(u * 3 + k)
                P.append(V3(math.cos(g) * math.cos(e) * .35, math.sin(g) * math.cos(e) * .35, math.sin(e) * .35))
            a.ark(np.array(P), .03, kop=.95, kat=3, sivri=(1, 1), yan=4, nab=0, enaz=.008)
        for k in range(4): d = birim(r.normal(0, 1, 3)); a.ark(np.array([d * .05, d * .2]), .06, kop=.95, kat=2, sivri=(1, 1), yan=4, nab=0, enaz=.01)
    T.parca('top', z, s, top, RASEN, dongu=True)
    Z = [0, .033, .07, .12, .18]
    def dalga(a, i, t):                                          # kaybolma / beliriş: küreden dışa açılan ince kırık halka (2 eksen)
        r = RS(i * 7 + 520)
        if i == 4: return soluk(a, r)
        R = .35 + 1.2 * t / .15
        for ek in range(2):
            for q in range(8):
                g0 = q * .785 + r.uniform(0, .2); P = [V3(math.cos(g) * R, math.sin(g) * R, 0) for g in np.linspace(g0, g0 + .5, 3)]
                if ek: P = [V3(p[0], 0, p[1]) for p in P]
                a.ark(np.array(P), .02 * (1 - i / 4), kop=.9, kat=2, sivri=(1, 1), yan=4, nab=0, enaz=.005)
    T.parca('dalga', Z, .2, dalga, RASEN)
    Z = [0, .033, .07, .12, .18, .25, .33, .42]
    def ogut(a, i, t):                                           # öğütme: hedefte dönen düz disk şeritler (r .5 -> 2.2) + dışa savrulan kırıntı çizgisi
        r = RS(i * 13 + 540)
        if i == 7: return soluk(a, r)
        R = .5 + 1.7 * min(1, t / .25)
        for k in range(10):
            g = i * .6 + k * .628; P = [V3(math.cos(g + u) * R * (.6 + .4 * u), math.sin(g + u) * R * (.6 + .4 * u), r.normal(0, .05)) for u in np.linspace(0, 1.2, 6)]
            a.ark(np.array(P), .05 * (1 - i / 8), kop=.95, kat=3, sivri=(1, 1), yan=4, nab=0, enaz=.01)
        for k in range(10 if i < 5 else 3): r2 = RS(k + 560); d = birim(V3(r2.normal(0, 1), r2.normal(0, 1), r2.normal(0, .3))); a.kivilcim(d * (R + 4 * t), d, .2, .014)
    T.parca('ogut', Z, .45, ogut, RASEN)
    dl = lichtenberg(1.8, 10, RS(6), adim=.14, nokta=200, ic=.2, kill=.2, don=.6)
    T.iz('iz', dl, 1.8, ('8E6A44', '10181A'), '9ACCF8', n=256, kalin=.08, kor_en=.3)
    T.bitir()


if __name__ == '__main__': calistir(globals())
