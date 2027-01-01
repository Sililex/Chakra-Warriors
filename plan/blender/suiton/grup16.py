"""Suiton grup 16: Meikyō Shisui, Dogō Tatsumaki, Teppōkyū, Teppōkyū Kaiten, Ketsueki Henkan.
Birim metre, ileri = +Y, yukarı = +Z. blender -b --python grup16.py -- [id]
Kaynak: Narutopedia + anime — Meikyō Shisui: yapanın önünde dikilen dupduru su aynası, değen şey halka halka dalgalanıp durur;
Dogō Tatsumaki: yapanı içine alan, yürüyen dev su hortumu; Teppōkyū (Funamushi): başında dönen mercek ve yan kolları olan,
keskin dönüşlerle hedeften hedefe atlayan burgulu su akıntısı; Kaiten: su girdabına binip dönen kılıç ağzı;
Ketsueki Henkan: rakibin kanı ince iplerle yapanın avucuna akar, avuçta berrak suya döner."""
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


def _patla(al, u, son, R=1.4, n=18, kal=.1, seed=1, gr=.8):
    rng = np.random.default_rng(seed)
    for _ in range(n):
        d = rng.normal(size=3); d /= np.linalg.norm(d); w = np.linspace(0, 1, 5)
        yol_damga(al, np.outer(.1 + w * (.2 + R * u), d) - np.outer(w ** 2 * son * gr, [0, 0, 1]), (kal * (1 - w) + .015) * (1 - .6 * son), .4 + .6 * w, d * 5)


# ================================================================ Meikyō Shisui
def _ayna(al, f, hal=0., u=1.):
    """dikey (X-Z, yüz +Y) oval su aynası: düz, kıpırtısız ortası; kalın köpük çerçeve; 'hal' > 0 değen yerde halka halka dalga"""
    W, H = 1.25, 1.75
    for i in range(34):
        a = i * TP / 34
        for k in range(8):
            q = (k + .5) / 8
            x = np.cos(a) * W * q; z = np.sin(a) * H * q * u
            dz = 0.
            if hal > 0:
                rr = np.hypot(x, z - .3); dz = .06 * np.sin(rr * 9 - hal * 14) * np.exp(-rr * 1.2) * (1 - hal)
            kenar = k == 7
            al.damga(np.array([x, dz, z]), .1 + .04 * kenar, .05 + .85 * kenar + .3 * (np.sin(rr * 9 - hal * 14) > .8 if hal > 0 else 0), .5, (0, 0, 0))


def j_suiton_meikyo_shisui():
    """'dikil' ayaktaki birikintiden su yukarı çekilip aynaya döner; 'ayna' kıpırtısız ayna (döngü, merkez göğüs, z -1.05 yer);
    'dalga' değen atışta yüzeyde halka halka dalga; 'cok' ayna şarıl şarıl yere iner."""
    T = Teknik('suiton_meikyo_shisui')
    D0 = .25
    def dikil(al, t):
        u = ss(0, D0, t)
        _ayna(al, 0, u=u * .95 + .05)
        _sicrama(al, 1.0, u, 0, n=12, h=.4, kal=.06, z0=-1.05)
    T.parca('dikil', 6, D0, ((-1.7, -1.2, -1.3), (1.7, 1.2, 2.0)), .03, .025, dikil, adapt=.3, pay=.04, boya=BK)
    S = 1.2
    T.parca('ayna', 6, S, ((-1.5, -.4, -2.0), (1.5, .4, 2.0)), .03, .025, lambda al, t: _ayna(al, TP * t / S), dongu=True, adapt=.25, pay=.04, boya=BK)
    Dg = .45
    T.parca('dalga', 7, Dg, ((-1.5, -.6, -2.0), (1.5, 1.0, 2.0)), .03, .025, lambda al, t: [_ayna(al, 0, hal=ss(0, Dg, t)),
            _patla(al, ss(0, Dg * .5, t), ss(Dg * .4, Dg, t), R=.6, n=10, kal=.05, seed=161)], adapt=.3, pay=.04, boya=BK)
    C = .4
    def cok(al, t):
        u = ss(0, C, t)
        if u < .95:
            for i in range(30):
                a = i * TP / 30
                for k in range(5):
                    q = (k + .5) / 5
                    al.damga(np.array([np.cos(a) * 1.25 * q * (1 + .3 * u), .1 * np.sin(i), max(-1.0, np.sin(a) * 1.75 * q * (1 - u) - 2.1 * u * u)]), .1, .1 + .8 * (k == 4), .5, (0, 0, -4))
        _sicrama(al, 1.5, u, ss(C * .6, C, t), n=16, h=.5, kal=.07, z0=-1.05)
    T.parca('cok', 7, C, ((-2.1, -1.8, -1.3), (2.1, 1.8, 2.0)), .035, .03, cok, adapt=.3, pay=.05, boya=BP)
    T.iz(lambda x, y, r, a, g: ss(.95, .6, r + .1 * g(5, 3)))
    T.bitir()


# ================================================================ Dogō Tatsumaki
def _hortum(al, f, R=3.6, H=13.0, u=1.):
    """dev su hortumu: altta geniş, ortada belli, tepede açılan burgulu gövde; üstünde dönen koyu-açık bantlar, ak sarmal şeritler,
    dibinde dişli sıçrama eteği"""
    for j in range(40):
        v = j / 39.; z = H * v * u
        rr = R * (.62 - .2 * np.sin(np.pi * v) + .25 * v ** 3) * (1 + .05 * np.sin(v * 17 + f))
        cx = .35 * np.sin(v * 3 + f * .3)
        for i in range(30):
            a = i * TP / 30 + f + v * 4
            band = np.sin(a * 2 - v * 12 + f * 2) > .55
            al.damga(np.array([cx + np.cos(a) * rr, np.sin(a) * rr, z]), .45 * (rr / R + .3), .1 + .8 * band, .5, (-np.sin(a) * 4, np.cos(a) * 4, 2))
    for k in range(3):                                                                                        # ak sarmal şeritler
        w = np.linspace(0, 1, 50); a = w * TP * 2.2 + k * TP / 3 + f * 1.5
        rr = R * (.66 - .2 * np.sin(np.pi * w) + .25 * w ** 3)
        yol_damga(al, np.stack([np.cos(a) * rr, np.sin(a) * rr, H * w * u], 1), .16, .95, (-np.sin(a[0]), np.cos(a[0]), 1))
    for i in range(24):                                                                                       # etek
        a = i * TP / 24 + f; w = np.linspace(0, 1, 5)
        yol_damga(al, np.stack([np.cos(a) * (R * .9 + w * 1.2), np.sin(a) * (R * .9 + w * 1.2), w * 1.5 * (1 - w) * 2 * (.6 + .4 * fr(i * .37))], 1), .2 * (1 - w) + .04, .6 + .4 * w, (-np.sin(a), np.cos(a), 2))


def j_suiton_dogo_tatsumaki():
    """'kalk' yerden kabarıp hortum olur (0.5 sn); 'hortum' döngü (merkez yer); 'yut' içine giren atış sıçraması; 'dagil' hortum yere yığılır, halka dalga."""
    T = Teknik('suiton_dogo_tatsumaki')
    K0 = .5
    T.parca('kalk', 8, K0, ((-5.6, -5.6, -.3), (5.6, 5.6, 14.5)), .12, .1, lambda al, t: _hortum(al, TP * t / .6, u=ss(0, K0, t) * .95 + .05), adapt=.3, pay=.1, boya=BF)
    S = .6
    T.parca('hortum', 10, S, ((-5.6, -5.6, -.3), (5.6, 5.6, 14.5)), .12, .1, lambda al, t: _hortum(al, TP * t / S), dongu=True, adapt=.3, pay=.1, boya=BF)
    Y = .4
    T.parca('yut', 6, Y, ((-1.3, -1.3, -1.3), (1.3, 1.3, 1.3)), .025, .02, lambda al, t: _patla(al, ss(0, Y * .5, t), ss(Y * .4, Y, t), R=.8, n=12, kal=.07, seed=162), adapt=.35, pay=.03, boya=BP)
    C = .9
    def dagil(al, t):
        u = ss(0, C * .55, t); son = ss(C * .5, C, t)
        if u < .97:
            _hortum(al, TP * t / S, H=13.0 * (1 - u), R=3.6 * (1 + .6 * u))
        _sicrama(al, 5.0, u, son, n=34, h=3.0, kal=.25)
        for i in range(56):
            a = i * TP / 56; r = 2.0 + 9.0 * ss(0, C, t)
            al.damga(np.array([np.cos(a) * r, np.sin(a) * r, .1]), .22 * (1 - son) + .03, .8, .5, (np.cos(a), np.sin(a), 0))
    T.parca('dagil', 10, C, ((-11.6, -11.6, -.3), (11.6, 11.6, 14.5)), .13, .11, dagil, adapt=.35, pay=.1, boya=BP)
    T.iz(lambda x, y, r, a, g: ss(.9, .5, r + .15 * g(5, 3)))
    T.bitir()


# ================================================================ Teppōkyū
def _mercek(al, f, o=1.):
    """akıntının başı: ileri (+Y) bakan dönen mercek (iç içe halkalar) ve yana savrulan dört kıvrık kol"""
    for k in range(4):
        r = (.25 + .17 * k) * o
        for i in range(22):
            a = i * TP / 22 + f * (1 if k % 2 else -1)
            al.damga(np.array([np.cos(a) * r, .12 * k * o - .2, np.sin(a) * r]), .09 * o, .1 + .85 * (k == 3) + .5 * (np.sin(a * 3) > .8), .5, (0, 3, 0))
    al.damga(np.array([0, .2, 0]), .2 * o, .9, .5, (0, 3, 0))
    for k in range(4):
        a0 = k * TP / 4 + f; w = np.linspace(0, 1, 9); a = a0 + w * 1.6
        yol_damga(al, np.stack([np.cos(a) * (.7 + .7 * w) * o, (-.3 - 1.0 * w) * o, np.sin(a) * (.7 + .7 * w) * o], 1), (.12 * (1 - w) + .03) * o, .2 + .8 * w, (np.cos(a[0]), -2, np.sin(a[0])))


def j_suiton_teppunokyu():
    """'bas' mercek ve kollar (döngü, ileri +Y); 'govde' arkasındaki burgulu akıntı (yol boyunca bükülür, döngü);
    'sar' hedefi saran dönen su sarmalı; 'patla' sonunda dağılan akıntı."""
    T = Teknik('suiton_teppunokyu')
    S = .4
    T.parca('bas', 7, S, ((-1.6, -1.6, -1.6), (1.6, .7, 1.6)), .04, .03, lambda al, t: _mercek(al, TP * t / S), dongu=True, adapt=.3, pay=.05, boya=BK)
    L = 7.; S2 = .5
    kal = lambda w: np.interp(w, [0, .1, .5, 1], [.62, .55, .3, .06])
    def govde(al, t):
        n = int(L / .14); w = np.linspace(0, 1, n); f = TP * t / S2
        yol_damga(al, np.stack([0 * w, -L * w, 0 * w], 1), kal(w), .08 + .1 * w, (0, -2, 0), 0, 1)
        for k in range(2):                                                                                    # ak köpük sarmalları
            a = w * TP * 4 + f + k * np.pi
            yol_damga(al, np.stack([np.cos(a) * kal(w) * 1.05, -L * w, np.sin(a) * kal(w) * 1.05], 1), .07 * (1 - w) + .02, .95, (0, -2, 0), 0, 1)
    T.parca('govde', 8, S2, ((-1.0, -L - .5, -1.0), (1.0, .5, 1.0)), .04, .03, govde, dongu=True, adapt=.4, pay=.2,
            boya=dict(akis=0, eksen=(0, 0, 1), sik=(1.3, .38, 2.6, 0), yat=(0, 0, 0, 0), dil_boy=.03, katman=0, yol_boy=L))
    Sr = .6
    def sar(al, t):
        u = ss(0, Sr * .4, t); son = ss(Sr * .55, Sr, t)
        for k in range(2):
            w = np.linspace(0, u, 30); a = w * TP * 2.4 + k * np.pi + t * 10
            yol_damga(al, np.stack([np.cos(a) * .75 * (1 + .4 * son), np.sin(a) * .75 * (1 + .4 * son), w * 2.3], 1), .14 * (1 - son) + .02, .2 + .7 * (w > u - .15), (0, 0, 3))
        _patla(al, u, son, R=1.4, n=14, kal=.08, seed=163)
    T.parca('sar', 7, Sr, ((-2.0, -2.0, -1.6), (2.0, 2.0, 3.2)), .035, .03, sar, adapt=.3, pay=.05, boya=BP)
    P = .55
    T.parca('patla', 8, P, ((-3.0, -3.0, -3.0), (3.0, 3.0, 3.0)), .05, .04, lambda al, t: _patla(al, ss(0, P * .45, t), ss(P * .4, P, t), R=2.4, n=26, kal=.14, seed=164), adapt=.35, pay=.06, boya=BP)
    T.bitir()


# ================================================================ Teppōkyū Kaiten
def _girdap(al, f):
    """yapanın çevresinde dönen su girdabı (yer 0): bele kadar burgulu halka, dışında savrulan kılıç ağzı yayı"""
    for j in range(10):
        v = j / 9.; z = .1 + 1.6 * v; rr = 1.0 + .5 * np.sin(np.pi * v)
        for i in range(26):
            a = i * TP / 26 + f + v * 3
            if np.sin(a * 1 + v * 4 - f) < -.3: continue                                                        # açık kesitli: içi görünür
            al.damga(np.array([np.cos(a) * rr, np.sin(a) * rr, z]), .12, .1 + .8 * (np.sin(a * 3 - f * 2) > .6), .5, (-np.sin(a) * 5, np.cos(a) * 5, 1))
    w = np.linspace(0, 1, 26); a = f + w * 2.6                                                               # dönen kılıç ağzı: ince keskin yay
    yol_damga(al, np.stack([np.cos(a) * (1.9 + .2 * w), np.sin(a) * (1.9 + .2 * w), 1.0 + 0 * w], 1), .1 * np.sin(np.pi * w) + .015, .4 + .55 * w, (-np.sin(a[-1]) * 6, np.cos(a[-1]) * 6, 0))


def j_suiton_teppunokyu_kaiten():
    """'topla' yerden ayaklara toplanan su; 'girdap' (döngü, merkez yapanın ayağı); 'tac' sonda yere çarpan taç ve halka."""
    T = Teknik('suiton_teppunokyu_kaiten')
    G = .4
    def topla(al, t):
        u = ss(0, G, t)
        for i in range(18):
            a = i * TP / 18; w = np.linspace(0, 1, 8); st = 3.0 * (1 - .8 * u)
            yol_damga(al, np.stack([np.cos(a + w) * st * (1 - w), np.sin(a + w) * st * (1 - w), w * 1.2 * u], 1), .1 + .05 * np.sin(np.pi * w), .2 + .6 * (w > .8), (-np.cos(a), -np.sin(a), 1))
    T.parca('topla', 6, G, ((-3.4, -3.4, -.3), (3.4, 3.4, 1.6)), .04, .035, topla, adapt=.3, pay=.05, boya=BF)
    S = .35
    T.parca('girdap', 7, S, ((-2.4, -2.4, -.3), (2.4, 2.4, 2.2)), .04, .035, lambda al, t: _girdap(al, TP * t / S), dongu=True, adapt=.3, pay=.05, boya=BF)
    C = .55
    def tac(al, t):
        u = ss(0, C * .5, t); son = ss(C * .45, C, t)
        _sicrama(al, 2.6, u, son, n=24, h=1.6, kal=.14)
        for i in range(40):
            a = i * TP / 40; r = 1.0 + 3.0 * ss(0, C, t)
            al.damga(np.array([np.cos(a) * r, np.sin(a) * r, .08]), .12 * (1 - son) + .02, .8, .5, (np.cos(a), np.sin(a), 0))
    T.parca('tac', 8, C, ((-4.4, -4.4, -.3), (4.4, 4.4, 2.6)), .05, .04, tac, adapt=.35, pay=.05, boya=BP)
    T.iz(lambda x, y, r, a, g: ss(.9, .5, r + .15 * g(5, 3)))
    T.bitir()


# ================================================================ Ketsueki Henkan
def j_ketsueki_henkan_no_jutsu():
    """'akis' kanın ince iki ipi (yol boyunca bükülür: baş avuçta, kuyruk kurbanda; döngü);
    'kure' avuçta büyüyen berrak su küresi (döngü); 'damla' kurbandan sızan kan damlaları; 'patla' küre dağılır."""
    T = Teknik('ketsueki_henkan_no_jutsu')
    L = 5.; S = .4
    def akis(al, t):
        n = int(L / .06); w = np.linspace(0, 1, n); f = TP * t / S
        for k in (0, np.pi):
            a = w * 14 + f + k
            yol_damga(al, np.stack([np.cos(a) * .09, -L * w, np.sin(a) * .09], 1), .035 + .012 * np.sin(w * 30 + f), .05 + .9 * (np.sin(w * 22 - f * 2) > .85), (0, 2, 0), 0, 1)
    T.parca('akis', 6, S, ((-.4, -L - .3, -.4), (.4, .3, .4)), .012, .01, akis, dongu=True, adapt=.3, pay=.06,
            boya=dict(akis=0, eksen=(0, 0, 1), sik=(1.3, .38, 2.6, 0), yat=(0, 0, 0, 0), dil_boy=.01, katman=0, yol_boy=L))
    Sk = .5
    def kure(al, t):
        f = TP * t / Sk
        for i in range(18):
            a = i * TP / 18
            for k in range(7):
                th = -np.pi / 2 + np.pi * (k + .5) / 7
                al.damga(np.array([np.cos(a) * np.cos(th), np.sin(a) * np.cos(th), np.sin(th)]) * .5 * (1 + .05 * np.sin(a * 3 + f)), .11, .1 + .8 * (np.sin(a * 2 + th * 2 + f) > .7), .5, (-np.sin(a), np.cos(a), 0))
    T.parca('kure', 6, Sk, ((-.8, -.8, -.8), (.8, .8, .8)), .02, .016, kure, dongu=True, adapt=.3, pay=.03, boya=BK)
    Dm = .5
    def damla(al, t):
        rng = np.random.default_rng(165)
        for _ in range(10):
            p = rng.uniform((-.3, -.3, -.4), (.3, .3, .5)); ph = rng.uniform(0, 1)
            q = fr(t / Dm + ph); w = np.linspace(0, 1, 3)
            yol_damga(al, np.stack([p[0] + 0 * w, p[1] + 0 * w, p[2] - q * 1.1 - w * .12], 1), .035 * (1 - w) + .01, .2, (0, 0, -3))
    T.parca('damla', 5, Dm, ((-.5, -.5, -1.7), (.5, .5, .7)), .012, .01, damla, dongu=True, adapt=.3, pay=.03, boya=BK)
    P = .45
    T.parca('patla', 7, P, ((-2.2, -2.2, -2.2), (2.2, 2.2, 2.2)), .035, .03, lambda al, t: _patla(al, ss(0, P * .45, t), ss(P * .4, P, t), R=1.6, n=22, kal=.09, seed=166), adapt=.35, pay=.04, boya=BP)
    T.bitir()


if __name__ == '__main__':
    calistir(globals())
