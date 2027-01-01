"""Suiton grup 19: Hato, Kōmu Kekkai, Kokuu, Amefuribari, Mizu Shibari.
Birim metre, ileri = +Y, yukarı = +Z. blender -b --python grup19.py -- [id]
Kaynak: Narutopedia + anime — Hato: ağızdan çıkan su yerde art arda kabaran dalga sırtları olup ileri koşar; Kōmu Kekkai: ağızdan
üflenen, yere yayılıp yuvarlanan beyaz koyu sis perdesi; Kokuu (kara yağmur): ağızdan göğe kara sıvı fışkırır, kara bulut olur,
kara damlalar yağıp yerde yağlı kara göl olur; Amefuribari (Ame): göğe fışkıran sudan kara bulut, içinden sivri su iğneleri yağar;
Mizu Shibari: elden kamçı gibi uzanan su şeridi rakibe sarılıp sarmal bağ olur."""
import sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from su_akisi import *

BK = dict(akis=0, eksen=(0, 0, 1), sik=(1.0, .4, 1.4, 0), yat=(0, 0, 0, 0), dil_boy=.01, katman=0)
BF = dict(akis=0, eksen=(0, 1, 0), sik=(1.6, .35, 4.0, 0), yat=(0, 0, 0, 0), dil_boy=.03, katman=0)
BP = dict(akis=1, eksen=(0, 0, 0), sik=(1.4, .5, 1.4, .3), yat=(0, 0, 0, 0), dil_boy=.02, katman=0)
fr = lambda x: x - np.floor(x)


def _sicrama(al, R, u, son, n=16, h=.5, kal=.07, z0=0.):
    for i in range(n):
        a = i * TP / n + .2 * fr(i * .618); w = np.linspace(0, 1, 5); rr = R * (.3 + .7 * u)
        hh = h * (.6 + .4 * fr(i * .37)) * np.sin(np.pi * min(1, u * 1.1))
        yol_damga(al, np.stack([np.cos(a) * (rr + w * .3), np.sin(a) * (rr + w * .3), z0 + w * hh], 1), (kal * (1 - w) + .015) * (1 - .6 * son), .5 + .5 * w, (np.cos(a), np.sin(a), 2))


def _patla(al, u, son, R=1.4, n=18, kal=.1, seed=1, gr=.8, yon=(0, 0, 0)):
    rng = np.random.default_rng(seed)
    for _ in range(n):
        d = rng.normal(size=3) + np.array(yon); d /= np.linalg.norm(d); w = np.linspace(0, 1, 5)
        yol_damga(al, np.outer(.1 + w * (.2 + R * u), d) - np.outer(w ** 2 * son * gr, [0, 0, 1]), (kal * (1 - w) + .015) * (1 - .6 * son), .4 + .6 * w, d * 5)


def _halka(al, R, son, z=.06, n=40, kal=.12):
    for i in range(n):
        a = i * TP / n
        al.damga(np.array([np.cos(a) * R, np.sin(a) * R, z]), kal * (1 - son) + .02, .8, .5, (np.cos(a), np.sin(a), 0))


def _bulut(al, f, R, seed, n=40, h=.9, s0=.9):
    """katı kenarlı yassı bulut: alt yüzü düz, üstü kabarık topaklar"""
    rng = np.random.default_rng(seed)
    for _ in range(n):
        a = rng.uniform(0, TP); q = np.sqrt(rng.uniform(0, 1)); r = R * q
        s = rng.uniform(.7, 1.2) * s0 * (1 - .35 * q); ph = rng.uniform(0, TP)
        c = np.array([np.cos(a) * r, np.sin(a) * r, rng.uniform(0, h) * (1 - q * .6)])
        al.damga(c + .1 * np.sin(f + ph), s * (1 + .06 * np.sin(f + ph)), .1 + .7 * (c[2] > h * .5), .5, (0, 0, 0))


# ================================================================ Hato
def j_suiton_hato():
    """'puskur' ağızdan öne-aşağı fışkıran su (0.4 sn); 'sirt' yerde kabarıp ileri devrilen dalga sırtı (0.6 sn, 3 m geniş, +Y ileri)."""
    T = Teknik('suiton_hato')
    P = .4
    def puskur(al, t):
        u = ss(0, P * .5, t); son = ss(P * .5, P, t)
        for i in range(10):
            a = -.5 + i / 9.; w = np.linspace(0, 1, 10)
            yol_damga(al, np.stack([a * w * 1.2, w * 2.4 * (.3 + .7 * u), -w * 1.2 * (.3 + .7 * u)], 1), (.14 * (1 - w) * .6 + .05) * (1 - son), .2 + .7 * (w > .8), (a, 4, -2))
    T.parca('puskur', 6, P, ((-1.0, -.3, -1.6), (1.0, 2.8, .4)), .025, .02, puskur, adapt=.3, pay=.03, boya=BF)
    S = .6
    def sirt(al, t):
        u = ss(0, S * .4, t); son = ss(S * .5, S, t)
        K = dalga_kesit(14, kivrim=.8 + .6 * son)
        for x in np.linspace(-1.6, 1.6, 16):
            e = 1 - (abs(x) / 1.6) ** 3
            for q, (y, z) in enumerate(K):
                v = q / (len(K) - 1.)
                al.damga(np.array([x, y * 1.4 + son * v * .8, max(.04, z * 2.2 * u * e * (1 - .8 * son))]), .18 - .07 * v, .1 + .85 * (v > .7), .5, (0, 4, -2 * son))
        _sicrama(al, 1.4, u, son, n=14, h=1.0 * u, kal=.08)
    T.parca('sirt', 7, S, ((-2.2, -1.8, -.3), (2.2, 2.6, 2.8)), .04, .035, sirt, adapt=.3, pay=.04, boya=BP)
    T.bitir()


# ================================================================ Kōmu Kekkai
def j_komu_kekkaijutsu():
    """'nefes' ağızdan üflenen sis demeti (0.6 sn, +Y); 'yuvar' yere vurup çevreye yuvarlanan sis halkası (1.7 sn);
    'sis' 7 m'lik sis perdesi (döngü, merkez yer)."""
    T = Teknik('komu_kekkaijutsu')
    N = .6
    def nefes(al, t):
        u = ss(0, N * .6, t); son = ss(N * .5, N, t)
        w = np.linspace(0, 1, 14)
        for k in range(6):
            yol_damga(al, np.stack([.3 * np.sin(k + w * 3) * w, w * 5 * u, -w * 1.2 * u + .2 * np.cos(k + w * 2) * w], 1), (.15 + .55 * w) * (1 - .5 * son), .1 + .6 * (w > .6), (0, 4, 0))
    T.parca('nefes', 6, N, ((-1.4, -.4, -2.2), (1.4, 5.8, 1.2)), .05, .04, nefes, adapt=.3, pay=.05, boya=BK)
    Y = 1.7
    def yuvar(al, t):
        u = ss(0, Y, t); son = ss(Y * .6, Y, t)
        for i in range(18):
            a = i * TP / 18; r = 1.0 + 8.0 * u
            for k in range(3):
                al.damga(np.array([np.cos(a + k * .12) * (r + k * .5), np.sin(a + k * .12) * (r + k * .5), 1.0 + .4 * k]), (1.0 + .6 * u) * (1 - .6 * son), .1 + .6 * (k == 2), .5, (np.cos(a), np.sin(a), 0))
    T.parca('yuvar', 8, Y, ((-11.5, -11.5, -.5), (11.5, 11.5, 4.5)), .1, .09, yuvar, adapt=.3, pay=.1, boya=BK)
    S = 3.0
    T.parca('sis', 8, S, ((-9.0, -9.0, -.5), (9.0, 9.0, 4.2)), .1, .09, lambda al, t: _bulut(al, TP * t / S, 7.0, 191, n=60, h=2.4, s0=1.5), dongu=True, adapt=.25, pay=.1, boya=BK)
    T.bitir()


# ================================================================ Kokuu
def j_suiton_kokuu_no_jutsu():
    """'fiskir' ağızdan göğe kara sıvı sütunu (0.6 sn, 7 m); 'bulut' kara bulut (döngü, 5 m); 'damla' düşen kara damla (döngü, 0.5 m boy);
    'leke' yere düşen damla sıçraması; 'gol' yağlı kara göl (döngü, r 6)."""
    T = Teknik('suiton_kokuu_no_jutsu')
    F = .6
    def fiskir(al, t):
        u = ss(0, .15, t); yuk = ss(.3, F, t)
        w = np.linspace(0, 1, 26)
        z0 = 7 * yuk; z1 = 7 * u
        if z1 - z0 > .1:
            yol_damga(al, np.stack([.1 * np.sin(w * 7 + t * 20), 0 * w, z0 + (z1 - z0) * w], 1), .18 * (1 - .4 * w) * (1 - .5 * yuk), .1 + .6 * (np.sin(w * 15 + t * 30) > .7), (0, 0, 8))
    T.parca('fiskir', 6, F, ((-.6, -.6, -.3), (.6, .6, 7.6)), .03, .025, fiskir, adapt=.3, pay=.04, boya=BF)
    S = 2.4
    T.parca('bulut', 8, S, ((-7.0, -7.0, -1.5), (7.0, 7.0, 3.0)), .1, .09, lambda al, t: _bulut(al, TP * t / S, 5.0, 192, n=46, h=1.4, s0=1.6), dongu=True, adapt=.25, pay=.1, boya=BK)
    D = .3
    T.parca('damla', 3, D, ((-.3, -.3, -.4), (.3, .3, .5)), .012, .01, lambda al, t: yol_damga(al, np.stack([0 * np.linspace(0, 1, 6), 0 * np.linspace(0, 1, 6), np.linspace(0, .5, 6)], 1),
            .1 * (1 - np.linspace(0, 1, 6)) ** .6 + .015, .2, (0, 0, -6)), dongu=True, adapt=.3, pay=.02, boya=BK)
    L_ = .35
    T.parca('leke', 5, L_, ((-.8, -.8, -.2), (.8, .8, .6)), .015, .012, lambda al, t: [_sicrama(al, .4, ss(0, L_ * .5, t), ss(L_ * .4, L_, t), n=8, h=.3, kal=.04)], adapt=.3, pay=.02, boya=BP)
    G = 2.0
    def gol(al, t):
        f = TP * t / G
        for x in np.arange(-6.2, 6.21, .2):
            for y in np.arange(-6.2, 6.21, .2):
                a = np.arctan2(y, x); r = np.hypot(x, y)
                if r > 6.0 * (1 + .06 * np.sin(a * 5)): continue
                q = r / 6.0
                al.damga(np.array([x, y, -.06]), .14, .05 + .5 * (np.sin(a * 3 + q * 9 + f) > .85) + .4 * (q > .95), .5, (0, 0, 0))
        rng = np.random.default_rng(193)
        for _ in range(10):                                                                                   # yüzeyde kabarıp sönen yağ kabarcıkları
            p = rng.uniform(-4, 4, 2); ph = rng.uniform(0, 1); q = fr(t / G * 2 + ph)
            al.damga(np.array([p[0], p[1], -.02]), .16 * np.sin(np.pi * q) + .01, .6, .5, (0, 0, 0))
    T.parca('gol', 6, G, ((-6.8, -6.8, -.3), (6.8, 6.8, .6)), .06, .05, gol, dongu=True, adapt=.25, pay=.06, boya=BK)
    T.bitir()


# ================================================================ Amefuribari
def j_suiton_amefuribari():
    """'fiskir' elden göğe fışkıran su (0.5 sn); 'bulut' kara yağmur bulutu (döngü, 6 m); 'igne' sivri su iğnesi (döngü, +Y uç, 0.9 m);
    'saplan' yere saplanan iğnenin damla tacı."""
    T = Teknik('suiton_amefuribari')
    F = .5
    def fiskir(al, t):
        u = ss(0, .2, t); yuk = ss(.25, F, t)
        w = np.linspace(0, 1, 24)
        z0 = 11 * yuk; z1 = 11 * u
        if z1 - z0 > .1:
            yol_damga(al, np.stack([.08 * np.sin(w * 9 + t * 25), 0 * w, z0 + (z1 - z0) * w], 1), .12, .2 + .6 * (np.sin(w * 15 + t * 30) > .7), (0, 0, 8))
    T.parca('fiskir', 6, F, ((-.5, -.5, -.3), (.5, .5, 11.6)), .03, .025, fiskir, adapt=.3, pay=.04, boya=BF)
    S = 2.0
    T.parca('bulut', 8, S, ((-8.0, -8.0, -1.5), (8.0, 8.0, 3.0)), .1, .09, lambda al, t: _bulut(al, TP * t / S, 6.0, 194, n=50, h=1.4, s0=1.6), dongu=True, adapt=.25, pay=.1, boya=BK)
    I = .3
    def igne(al, t):
        w = np.linspace(0, 1, 14)
        yol_damga(al, np.stack([0 * w, .45 - .9 * w, 0 * w], 1), .05 * np.sin(np.pi * np.clip(w * 1.3, 0, 1)) ** .5 * (1 - w * .3) + .008, .15 + .8 * (w < .15), (0, 6, 0))
    T.parca('igne', 2, I, ((-.2, -.6, -.2), (.2, .6, .2)), .008, .006, igne, dongu=True, adapt=.3, pay=.02, boya=BK)
    Sp = .3
    T.parca('saplan', 5, Sp, ((-.8, -.8, -.2), (.8, .8, .7)), .015, .012, lambda al, t: [_sicrama(al, .45, ss(0, Sp * .5, t), ss(Sp * .4, Sp, t), n=10, h=.4, kal=.04),
            _halka(al, .1 + .6 * ss(0, Sp, t), ss(Sp * .5, Sp, t), n=20, kal=.04)], adapt=.3, pay=.02, boya=BP)
    T.bitir()


# ================================================================ Mizu Shibari
def j_suiton_mizu_shibari():
    """'kamci' elden rakibe uzanan yassı su şeridi (yol; döngü); 'sarmal' rakibi saran iki ters dönen sarmal (döngü, boy 1.75);
    'cozul' bağ çözülür, su fışkırıp yere dökülür."""
    T = Teknik('suiton_mizu_shibari')
    L = 6.; S = .3
    def kamci(al, t):
        n = int(L / .08); w = np.linspace(0, 1, n); f = TP * t / S
        for x in np.linspace(-.1, .1, 3):
            yol_damga(al, np.stack([x + .03 * np.sin(w * 20 + f), -L * w, .02 * np.cos(w * 14 + f)], 1), .05 * (1 - .6 * w) + .015, .1 + .8 * (abs(x) > .05) * (np.sin(w * 30 - f) > .3), (0, 2, 0), 0, 1)
    T.parca('kamci', 5, S, ((-.4, -L - .3, -.3), (.4, .3, .3)), .015, .012, kamci, dongu=True, adapt=.3, pay=.05,
            boya=dict(akis=0, eksen=(0, 0, 1), sik=(1.3, .38, 2.6, 0), yat=(0, 0, 0, 0), dil_boy=.01, katman=0, yol_boy=L))
    Sr = .9
    def sarmal(al, t):
        f = TP * t / Sr
        for k, (r, sur, yon) in enumerate([(.62, 2.2, 1), (.52, 1.8, -1)]):
            w = np.linspace(0, 1, 50); a = w * TP * sur + f * yon + k * 1.7
            yol_damga(al, np.stack([np.cos(a) * r * (1 - .25 * np.sin(np.pi * w) * 0), np.sin(a) * r, .05 + 1.65 * w], 1), .1 + .03 * np.sin(w * 20 + f), .1 + .8 * (np.sin(a * 2) > .7), (-np.sin(a[0]) * yon, np.cos(a[0]) * yon, 1))
    T.parca('sarmal', 6, Sr, ((-1.0, -1.0, -.3), (1.0, 1.0, 2.1)), .02, .016, sarmal, dongu=True, adapt=.3, pay=.03, boya=BF)
    C = .6
    def cozul(al, t):
        u = ss(0, C * .4, t); son = ss(C * .4, C, t)
        _patla(al, u, son, R=2.0, n=24, kal=.09, seed=195, gr=1.5, yon=(0, 0, .8))
        _sicrama(al, 1.2, u, son, n=16, h=.6, kal=.07, z0=-.9)
    T.parca('cozul', 7, C, ((-2.5, -2.5, -1.3), (2.5, 2.5, 2.6)), .035, .03, cozul, adapt=.3, pay=.04, boya=BP)
    T.iz(lambda x, y, r, a, g: ss(.9, .55, r + .15 * g(5, 3)))
    T.bitir()


if __name__ == '__main__':
    calistir(globals())
