"""Suiton grup 21: Bakusui Shōha (Hoshigaki), Terumi Suiryū, Suikyū, Suiren, Gekiryūdan.
Birim metre, ileri = +Y, yukarı = +Z. blender -b --python grup21.py -- [id]
Kaynak: Narutopedia + anime — Bakusui Shōha (Kisame): ağızdan dökülen su yerde dışa yuvarlanan dalgayla çevreyi denize çevirir;
Suiryū (Terumi): ağızdan çıkan, boynuzlu su ejderi hedefe dalar; Suikyū: elde toplanan su topu rakibin başını kask gibi sarar;
Suiren: avuçtan uzayan su kılıcı, sapına dolanan sarmal; Gekiryūdan: ağızdan ileri fışkıran burgulu sütun yeri söker, kaya sürükler."""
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


# ================================================================ Bakusui Shōha
def j_hoshigaki_bakusui_shoha():
    """'dokul' ağızdan (0,0,0) öne-aşağı (0,1.6,-1.4) dökülen kalın su (döngü); 'yuvar' dışa yuvarlanan dalga sırtı (1→20 m, 1.3 sn);
    'deniz' 20 m sığ deniz (döngü, merkez yer); 'tac' 10 m'de kabaran taç."""
    T = Teknik('hoshigaki_bakusui_shoha')
    S = .4
    def dokul(al, t):
        f = TP * t / S; w = np.linspace(0, 1, 18)
        P = np.stack([.05 * np.sin(f + w * 6), 1.6 * w + .3 * np.sin(np.pi * w), .1 * np.sin(np.pi * w) - 1.45 * w ** 1.6], 1)
        yol_damga(al, P, np.interp(w, [0, .3, .7, 1], [.22, .45, .75, 1.0]) * .8, .1 + .7 * (np.sin(w * 14 - f * 2) > .75), (0, 3, -3))
        _sicrama(al, 1.2, 1, 0, n=14, h=.8, kal=.12, z0=-1.45) if False else None
        for i in range(14):
            a = i * TP / 14 + f * .3; q = np.linspace(0, 1, 4)
            yol_damga(al, np.stack([np.cos(a) * (1.0 + .4 * q), 1.6 + np.sin(a) * (1.0 + .4 * q), -1.45 + q * .8 * (1 - q) * 2], 1), .1 * (1 - q) + .03, .6 + .4 * q, (np.cos(a), np.sin(a), 2))
    T.parca('dokul', 6, S, ((-1.6, -.4, -1.8), (1.6, 3.2, .5)), .04, .035, dokul, dongu=True, adapt=.3, pay=.05, boya=BF)
    Y = 1.3
    def yuvar(al, t):
        u = ss(0, .8, t); son = ss(.8, Y, t)
        R = 1 + 19 * (1 - (1 - u) ** 2)
        K = dalga_kesit(8, kivrim=.8)
        for i in range(110):
            a = i * TP / 110
            for q, (y, z) in enumerate(K):
                v = q / (len(K) - 1.)
                r = R + y * .5
                al.damga(np.array([np.cos(a) * r, np.sin(a) * r, max(.04, z * .9 * (1 - son))]), .2 - .06 * v, .1 + .85 * (v > .6), .5, (np.cos(a) * 4, np.sin(a) * 4, 0))
    T.parca('yuvar', 9, Y, ((-21.5, -21.5, -.3), (21.5, 21.5, 1.4)), .12, .1, yuvar, adapt=.3, pay=.1, boya=BP)
    D = 2.0
    def deniz(al, t):
        f = TP * t / D
        for x in np.arange(-20, 20.01, .9):
            for y in np.arange(-20, 20.01, .9):
                r = np.hypot(x, y)
                if r > 20: continue
                k = np.sin(r * .9 - f * 2) * .5 + .5
                al.damga(np.array([x, y, -.08 + .06 * k]), .48, .05 + .55 * (k > .93), .5, (0, 0, 0))
    T.parca('deniz', 6, D, ((-20.6, -20.6, -.5), (20.6, 20.6, .5)), .2, .18, deniz, dongu=True, adapt=.25, pay=.1, boya=BK)
    C = .7
    T.parca('tac', 6, C, ((-3.4, -3.4, -.3), (3.4, 3.4, 2.8)), .04, .035, lambda al, t: _sicrama(al, 2.6, ss(0, C * .5, t), ss(C * .5, C, t), n=20, h=1.8, kal=.16), adapt=.3, pay=.05, boya=BP)
    T.bitir()


# ================================================================ Terumi Suiryū
def _ejder_bas(al, f, o=1.):
    """su ejderi başı (+Y burun): uzun burun ve açık çene, geriye yatık iki boynuz, kafa üstünde yele dilleri, göz çukuru"""
    w = np.linspace(0, 1, 18)
    kal = np.interp(w, [0, .3, .7, 1], [.55, .5, .36, .2]) * o
    yol_damga(al, np.stack([0 * w, (-.6 + 2.0 * w) * o, (.15 + .1 * w) * o], 1), kal, .1, (0, 3, 0))                    # üst kafa + burun
    acik = .35 + .1 * np.sin(f)
    yol_damga(al, np.stack([0 * w[:12], (-.3 + 1.5 * w[:12]) * o, (-.15 - acik * w[:12]) * o], 1), kal[:12] * .7, .2, (0, 3, 0))   # alt çene
    for sx in (-1, 1):
        q = np.linspace(0, 1, 10)
        yol_damga(al, np.stack([sx * (.25 + .25 * q) * o, (-.3 - 1.1 * q) * o, (.55 + .5 * q - .2 * q * q) * o], 1), (.1 * (1 - q) + .02) * o, .3 + .6 * q, (0, -1, 0))   # boynuz
        al.murekkep(np.array([[sx * .3, .45, .45], [sx * .34, .6, .47], [sx * .3, .75, .43]]) * o, .03 * o)                # göz
        for k in range(4):                                                                                    # yan yele
            q = np.linspace(0, 1, 8); ph = k * .7
            yol_damga(al, np.stack([sx * (.45 + .6 * q) * o, (-.4 - .3 * k - .8 * q) * o, (.1 - .15 * k + .2 * np.sin(f + ph) * q) * o], 1), (.1 * (1 - q) + .02) * o, .2 + .7 * q, (0, -1, 0))
    for k in range(6):                                                                                        # sırt yelesi
        q = np.linspace(0, 1, 8)
        yol_damga(al, np.stack([.1 * np.sin(f + k) * q * o, (-.5 - .25 * k - .7 * q) * o, (.6 + .5 * q - .3 * q * q) * o], 1), (.09 * (1 - q) + .02) * o, .2 + .7 * q, (0, -1, 0))


def j_terumi_suiton_suiryu():
    """'topla' ağız önünde toplanan su (0.45 sn); 'bas' ejder başı (döngü, +Y); 'govde' başın arkasından kıvrılan gövde (yol, 12 m);
    'carp' dalınca dev taç ve sel."""
    T = Teknik('terumi_suiton_suiryu')
    G = .45
    def topla(al, t):
        u = ss(0, G, t)
        rng = np.random.default_rng(211)
        for _ in range(16):
            d = rng.normal(size=3); d /= np.linalg.norm(d); w = np.linspace(0, 1, 4)
            yol_damga(al, np.outer(1.3 * (1 - u) + .1 + w * .3 * (1 - u), d), .06 * (1 - w) + .02, .2, -d * 3)
        al.damga(np.zeros(3), .45 * u + .02, .2, .5, (0, 0, 0))
    T.parca('topla', 5, G, ((-1.9, -1.9, -1.9), (1.9, 1.9, 1.9)), .025, .02, topla, adapt=.3, pay=.03, boya=BK)
    S = .5
    T.parca('bas', 8, S, ((-1.9, -2.6, -1.2), (1.9, 1.9, 1.8)), .035, .025, lambda al, t: _ejder_bas(al, TP * t / S), dongu=True, adapt=.4, pay=.1, boya=BK)
    L = 12.; S2 = .7
    kal = lambda w: np.interp(w, [0, .05, .3, .7, 1], [.5, .55, .5, .25, .05])
    def govde(al, t):
        n = int(L / .14); w = np.linspace(0, 1, n); f = TP * t / S2
        yol_damga(al, np.stack([.04 * np.sin(f - w * 9), -L * w, .04 * np.cos(f - w * 7)], 1), kal(w), .06 + .1 * w, (0, -2, 0), 0, 1)
        for i in range(22):                                                                                   # sırt yüzgeçleri
            u = (i + .4) / 22; b = kal(u) / .55 * (1 + .25 * np.sin(f + u * 14)); q = np.linspace(0, 1, 8)
            yol_damga(al, np.stack([.06 * np.sin(f + i) * q, -L * u - 1.0 * b * q ** 1.2, kal(u) * .8 + .6 * b * q - .2 * b * q ** 3], 1), .12 * b * (1 - q) ** 1.1 + .03, .15 + .8 * q ** 1.5, (0, -1, 0), u, u)
    T.parca('govde', 10, S2, ((-1.4, -L - 1.0, -1.2), (1.4, .4, 2.0)), .06, .04, govde, dongu=True, adapt=.5, pay=.25,
            boya=dict(akis=0, eksen=(0, 0, 1), sik=(1.3, .38, 2.6, 0), yat=(0, 0, 0, 0), dil_boy=.04, katman=0, yol_boy=L))
    C = .9
    def carp(al, t):
        u = ss(0, C * .45, t); son = ss(C * .5, C, t)
        _sicrama(al, 3.0, u, son, n=26, h=2.6, kal=.2)
        _patla(al, u, son, R=4.0, n=26, kal=.2, seed=212, gr=2.4, yon=(0, 0, 1.0))
        _halka(al, 1.0 + 5.0 * ss(0, C, t), son, kal=.18, n=48)
    T.parca('carp', 9, C, ((-6.6, -6.6, -.3), (6.6, 6.6, 6.0)), .07, .06, carp, adapt=.35, pay=.07, boya=BP)
    T.iz(lambda x, y, r, a, g: ss(.9, .55, r + .15 * g(5, 3)))
    T.bitir()


# ================================================================ Suikyū
def _kure(al, f, R, n=24, m=12, kal=.08, cam=False):
    for i in range(n):
        a = i * TP / n
        for k in range(m):
            th = -np.pi / 2 + np.pi * (k + .5) / m
            r = R * (1 + .04 * np.sin(a * 3 + f) + .03 * np.sin(th * 4 - f))
            p = np.array([np.cos(a) * np.cos(th), np.sin(a) * np.cos(th), np.sin(th)]) * r
            al.damga(p, kal, .05 + .8 * (np.sin(a * 2 - th * 3 + f) > .78), .5, (-np.sin(a), np.cos(a), 0))


def j_suiton_suikyu():
    """'top' elde toplanıp atılan su topu (döngü); 'kask' başı saran su küresi (döngü, r .45); 'nefes' kaskta kaçan kabarcık; 'patla' kask dağılır."""
    T = Teknik('suiton_suikyu')
    S = .3
    T.parca('top', 4, S, ((-.5, -.5, -.5), (.5, .5, .5)), .012, .01, lambda al, t: _kure(al, TP * t / S, .3, n=16, m=8, kal=.06), dongu=True, adapt=.3, pay=.02, boya=BK)
    Sk = .8
    T.parca('kask', 6, Sk, ((-.7, -.7, -.7), (.7, .7, .7)), .015, .012, lambda al, t: _kure(al, TP * t / Sk, .45, kal=.06), dongu=True, adapt=.25, pay=.03, boya=BK)
    N = .4
    def nefes(al, t):
        rng = np.random.default_rng(213)
        for _ in range(5):
            p = rng.uniform((-.1, .05, -.1), (.1, .2, .0)); q = ss(0, N, t) * rng.uniform(.6, 1)
            al.damga(np.array([p[0], p[1], p[2] + q * .4]), .045 * (1 - .5 * q) + .01, .95, .5, (0, 0, 1))
    T.parca('nefes', 4, N, ((-.3, -.2, -.3), (.3, .4, .6)), .008, .006, nefes, adapt=.25, pay=.02, boya=BK)
    P = .5
    def patla(al, t):
        u = ss(0, P * .4, t); son = ss(P * .4, P, t)
        _patla(al, u, son, R=.9, n=18, kal=.06, seed=214, gr=1.4)
        for i in range(14):
            a = i * TP / 14; w = np.linspace(0, 1, 6)
            yol_damga(al, np.stack([np.cos(a) * (.4 + .1 * w), np.sin(a) * (.4 + .1 * w), -w * 1.6 * u], 1), .05 * (1 - son) + .01, .2 + .6 * w, (0, 0, -4))
    T.parca('patla', 6, P, ((-1.6, -1.6, -1.8), (1.6, 1.6, 1.4)), .02, .016, patla, adapt=.3, pay=.03, boya=BP)
    T.bitir()


# ================================================================ Suiren
def j_suiton_suiren():
    """'kilic' avuçtan +Z boyunca 1.1 m uzayan yassı, hafif kavisli tek ağızlı su kılıcı (sapına dolanan sarmal, ucundan damlayan su; döngü);
    'cik' kılıç belirirken avuçtan fışkırma; 'dagil' süre dolunca kılıç suya döner."""
    T = Teknik('suiton_suiren')
    S = .6
    def kilic(al, t):
        f = TP * t / S
        for j in range(30):
            v = j / 29.; z = .05 + 1.05 * v
            gen = .065 * (1 - v ** 3) + .008
            kv = .1 * v * v
            for s in np.linspace(-1, 1, 5):
                al.damga(np.array([0, kv + s * gen, z]), .022 * (1 - .5 * abs(s)) + .006, .1 + .85 * (s > .7) + .3 * (np.sin(v * 20 - f * 2) > .8), .5, (0, 0, 3))
        w = np.linspace(0, 1, 26); a = w * TP * 2 + f
        yol_damga(al, np.stack([np.cos(a) * .07, np.sin(a) * .07, -.02 + .24 * w], 1), .03, .9, (0, 0, 1))      # sap sarmalı
        q = fr(t / S * 2); w2 = np.linspace(0, 1, 3)
        yol_damga(al, np.stack([0 * w2, .12 + 0 * w2, 1.08 - q * .6 - w2 * .06], 1), .018 * (1 - w2) + .005, .3, (0, 0, -3))
    T.parca('kilic', 6, S, ((-.2, -.2, -.2), (.2, .4, 1.3)), .006, .005, kilic, dongu=True, adapt=.25, pay=.02, boya=BF)
    C = .35
    T.parca('cik', 4, C, ((-.9, -.9, -.4), (.9, .9, 1.2)), .015, .012, lambda al, t: _patla(al, ss(0, C * .4, t), ss(C * .4, C, t), R=.7, n=12, kal=.04, seed=215, yon=(0, 0, 1.2)), adapt=.3, pay=.02, boya=BP)
    D = .4
    def dagil(al, t):
        u = ss(0, D, t)
        for j in range(20):
            v = j / 19.
            al.damga(np.array([0, .05 * v, (.05 + 1.05 * v) * (1 - u)]), .03 * (1 - u) + .01, .3, .5, (0, 0, -3))
        _patla(al, u, ss(D * .4, D, t), R=.8, n=12, kal=.04, seed=216, gr=1.0)
    T.parca('dagil', 4, D, ((-1.0, -1.0, -1.0), (1.0, 1.0, 1.3)), .012, .01, dagil, adapt=.3, pay=.02, boya=BP)
    T.bitir()


# ================================================================ Gekiryūdan
def j_suiton_gekiryudan():
    """'sutun' ağızdan +Y boyunca 20 m burgulu su sütunu (döngü; oyunda uzunluğu ölçekle açılır); 'kaya' sürüklenen koyu kaya (döngü);
    'yirt' sütunun söktüğü zemin: fırlayan toprak + köpük; 'carp' uçta sel."""
    T = Teknik('suiton_gekiryudan')
    L = 20.; S = .4
    def sutun(al, t):
        f = TP * t / S
        for j in range(120):
            v = j / 119.; y = L * v
            rr = .9 * (.7 + .3 * min(1, v * 6)) * (1 + .06 * np.sin(v * 40 - f * 2))
            for i in range(16):
                a = i * TP / 16 + f * 1.5 - v * 18
                al.damga(np.array([np.cos(a) * rr, y, np.sin(a) * rr]), .22, .1 + .8 * (np.sin(a * 2 + v * 30) > .7), .5, (0, 6, 0))
        for k in range(3):                                                                                    # ak burgu şeritleri
            w = np.linspace(0, 1, 120); a = -w * 18 + f * 1.5 + k * TP / 3
            yol_damga(al, np.stack([np.cos(a) * 1.05, L * w, np.sin(a) * 1.05], 1), .08, .95, (0, 6, 0))
    T.parca('sutun', 8, S, ((-1.5, -.4, -1.5), (1.5, L + .4, 1.5)), .05, .04, sutun, dongu=True, adapt=.3, pay=.06, boya=BF)
    def kaya(al, t):
        rng = np.random.default_rng(217)
        for _ in range(9):
            p = rng.normal(size=3) * .18
            al.damga(p, rng.uniform(.18, .28), .05, .5, (0, 0, 0))
    T.parca('kaya', 1, 1.0, ((-.6, -.6, -.6), (.6, .6, .6)), .012, .01, kaya, dongu=True, adapt=.2, pay=.02, boya=BK)
    Y = .5
    def yirt(al, t):
        u = ss(0, Y * .4, t); son = ss(Y * .4, Y, t)
        _patla(al, u, son, R=1.4, n=12, kal=.1, seed=218, gr=1.6, yon=(0, 0, 1.4))
    T.parca('yirt', 5, Y, ((-2.0, -2.0, -.5), (2.0, 2.0, 2.4)), .03, .025, yirt, adapt=.3, pay=.03, boya=BK)
    C = .8
    T.parca('carp', 8, C, ((-4.0, -4.0, -.3), (4.0, 4.0, 3.6)), .05, .04, lambda al, t: [_sicrama(al, 2.0, ss(0, C * .45, t), ss(C * .5, C, t), n=22, h=1.8, kal=.16),
            _halka(al, .8 + 3.0 * ss(0, C, t), ss(C * .5, C, t), kal=.14, n=40)], adapt=.35, pay=.05, boya=BP)
    T.iz(lambda x, y, r, a, g: ss(.9, .55, r + .15 * g(5, 3)))
    T.bitir()


if __name__ == '__main__':
    calistir(globals())
