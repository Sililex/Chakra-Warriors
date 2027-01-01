"""Suiton grup 15: Araumi Shibuki, Sentō, Suichū Hōgeki (Yagura'nın sopası), Kaisui Hōdan, Suijun.
Birim metre, ileri = +Y, yukarı = +Z. blender -b --python grup15.py -- [id]
Kaynak: Narutopedia + anime (Yagura / Mizukage, Road to Ninja; Suijun: Kiri ninjası) — sopa darbesiyle kabaran hırçın deniz dalgası,
su sarılı sopa, kancayla havaya atılan rakibe dört yandan yassı su şeritleri; rakibin üstünde toplanan deniz suyu kütlesi;
fırlatılan su topunun açıldığı sarmal su kalkanı."""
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


def _halka(al, R, k, son, z=.06, n=40, kal=.12):
    for i in range(n):
        a = i * TP / n
        al.damga(np.array([np.cos(a) * R, np.sin(a) * R, z]), kal * (1 - son) + .02, .8, .5, (np.cos(a), np.sin(a), 0))


# ================================================================ Araumi Shibuki
def _dalga(al, f, H=4.2, W=6.0, kir=0.):
    """öne devrilen hırçın dalga: dalga_kesit boyunca iki yana süpürülmüş kütle; tepe dudağı beyaz köpük, arkası lacivert"""
    K = dalga_kesit(18, kivrim=1.0 + .6 * kir)
    for j, x in enumerate(np.linspace(-W / 2, W / 2, 26)):
        e = 1 - (abs(x) / (W / 2)) ** 3                                                                       # iki uçta alçalır
        for q, (y, z) in enumerate(K):
            u = q / (len(K) - 1.)
            zz = z * H * e * (1 - .55 * kir * u) + .05 * np.sin(f + j * .7 + q)
            yy = y * H * .55 + kir * u * 1.6
            isi = .1 + .85 * (u > .72) + .3 * (np.sin(x * 2.3 + f + q * .4) > .7) * (u > .5)
            al.damga(np.array([x, yy, max(.05, zz)]), (.32 - .14 * u) * (.6 + .4 * e), isi, .5, (0, 3 + 4 * u, -2 * kir * u))


def j_araumi_shibuki():
    """Araumi Shibuki: sopa yere iner, önünden hırçın bir dalga kabarır ve ileri koşar; ucunda rakibin üstüne kırılır.
    'kabar' sopa darbesinden öne fışkıran su; 'dalga' ileri koşan kıvrık dalga (döngü); 'kir' dudağı öne çöküp taç gibi patlar."""
    T = Teknik('araumi_shibuki')
    K0 = .45
    def kabar(al, t):
        u = ss(0, K0 * .5, t); son = ss(K0 * .45, K0, t)
        _halka(al, .4 + 1.6 * u, 0, son)
        for i in range(14):
            a = -1.2 + 2.4 * i / 13; w = np.linspace(0, 1, 6)
            d = np.array([np.sin(a) * .6, np.cos(a), .9]); d /= np.linalg.norm(d)
            yol_damga(al, np.outer(w * (1.2 + 1.6 * u), d) - np.outer(w ** 2 * son, [0, 0, 1]), (.18 * (1 - w) + .03) * (1 - .6 * son), .4 + .6 * w, d * 5)
    T.parca('kabar', 8, K0, ((-2.6, -1.0, -.3), (2.6, 3.6, 3.0)), .05, .04, kabar, adapt=.3, pay=.06, boya=BP)
    S = .5
    T.parca('dalga', 8, S, ((-3.4, -2.6, -.2), (3.4, 2.6, 4.8)), .07, .06, lambda al, t: _dalga(al, TP * t / S), dongu=True, adapt=.3, pay=.08, boya=BF)
    C = .7
    def kir(al, t):
        u = ss(0, C * .5, t); son = ss(C * .5, C, t)
        if son < .95:
            _dalga(al, TP * t / C, H=4.2 * (1 - .75 * u), kir=u)
        _sicrama(al, 3.2, u, son, n=26, h=2.4, kal=.2)
        _halka(al, 1.0 + 4.0 * u, 0, son, kal=.16, n=48)
    T.parca('kir', 10, C, ((-5.4, -5.4, -.3), (5.4, 5.6, 5.0)), .08, .07, kir, adapt=.35, pay=.08, boya=BP)
    T.iz(lambda x, y, r, a, g: ss(.95, .5, np.abs(x) * .8 + .15 * g(5, 3)) * ss(-1, -.7, y))
    T.bitir()


# ================================================================ Sentō
def j_sento():
    """Sentō: Yagura'nın sopası su sarılı darbeler indirir, sonunda kanca rakibi takıp başının üstünden savurur.
    'sarili' sopanın gövdesine dolanan dönen su (döngü, 1.6 m boy +Y); 'sap' darbede yayvan sıçrama; 'kanca' kancanın çizdiği su yayı."""
    T = Teknik('sento')
    S = .3
    def sarili(al, t):
        f = TP * t / S
        for s in (0, np.pi):
            w = np.linspace(0, 1, 26); a = w * TP * 3.2 + f + s
            yol_damga(al, np.stack([np.cos(a) * .13, w * 1.6, np.sin(a) * .13], 1), .045 + .015 * np.sin(w * 9 + f), .2 + .7 * (np.sin(a * .5) > .6), (0, 2, 0))
        for i in range(6):                                                                                    # uçtan savrulan damlalar
            a = i * TP / 6 + f; w = np.linspace(0, 1, 3)
            yol_damga(al, np.stack([np.cos(a) * (.15 + .25 * w), 1.6 + .1 * w, np.sin(a) * (.15 + .25 * w)], 1), .03 * (1 - w) + .01, .6, (np.cos(a), 1, np.sin(a)))
    T.parca('sarili', 6, S, ((-.6, -.2, -.6), (.6, 2.0, .6)), .02, .016, sarili, dongu=True, adapt=.3, pay=.03, boya=BF)
    P = .32
    rng = np.random.default_rng(151)
    D = [rng.normal(size=3) * (1, .5, 1) + (0, -.6, .2) for _ in range(16)]
    def sap(al, t):
        u = ss(0, P * .5, t); son = ss(P * .4, P, t)
        al.damga(np.zeros(3), .3 * (1 - u) + .05, .6, .5, (0, 0, 0))
        for d in D:
            d = d / np.linalg.norm(d); w = np.linspace(0, 1, 5)
            yol_damga(al, np.outer(.1 + w * (.3 + 1.0 * u), d) - np.outer(w ** 2 * son * .4, [0, 0, 1]), (.07 * (1 - w) + .012) * (1 - .6 * son), .4 + .6 * w, d * 5)
    T.parca('sap', 7, P, ((-1.4, -1.6, -1.2), (1.4, 1.0, 1.4)), .025, .02, sap, adapt=.35, pay=.04, boya=BP)
    H = .4
    def kanca(al, t):
        u = ss(0, H * .55, t); son = ss(H * .5, H, t)
        n = 18; w = np.linspace(0, u, n)
        a = -np.pi * .15 + np.pi * 1.2 * w                                                                    # yerden önden yukarı, baş üstünden arkaya
        P3 = np.stack([0 * w, np.cos(a) * 1.4, .9 + np.sin(a) * 1.4], 1)
        yol_damga(al, P3, (.12 * np.sin(np.pi * np.clip(w / max(u, .01), 0, 1)) + .02) * (1 - .7 * son), .3 + .6 * (w > u - .2), (0, -np.sin(a[-1]), np.cos(a[-1])))
    T.parca('kanca', 7, H, ((-.5, -1.8, -.4), (.5, 1.8, 2.6)), .03, .025, kanca, adapt=.3, pay=.04, boya=BF)
    T.bitir()


# ================================================================ Suichū Hōgeki
def j_suiton_suichu_hogeki():
    """Suichū Hōgeki: kanca rakibi havaya atar, dört yandan yerden kalkan geniş, yassı, kıvrık su şeritleri ona çarpar.
    'kanca' kanca yayı; 'serit' yerden (0,0,0) hedefe (0, 3.2, 3.0) kıvrılarak uzanan yassı şerit; 'patla' hedefte ıslak patlama."""
    T = Teknik('suiton_suichu_hogeki')
    H = .35
    def kanca(al, t):
        u = ss(0, H * .6, t); son = ss(H * .5, H, t)
        n = 14; w = np.linspace(0, u, n)
        P3 = np.stack([0 * w, np.sin(w * np.pi) * .6 - .3, -1.0 + 2.6 * w], 1)
        yol_damga(al, P3, (.1 * np.sin(np.pi * np.clip(w / max(u, .01), 0, 1)) + .02) * (1 - .7 * son), .5 + .4 * w, (0, 0, 4))
    T.parca('kanca', 6, H, ((-.5, -.8, -1.3), (.5, .8, 1.8)), .025, .02, kanca, adapt=.3, pay=.04, boya=BF)
    S = .55
    def serit(al, t):
        u = ss(0, S * .45, t); son = ss(S * .55, S, t)
        n = 22; w = np.linspace(0, 1, n)
        uc = np.clip(w / max(u, .01), 0, 1)
        P3 = np.stack([.35 * np.sin(w * np.pi * 1.5), 3.2 * w, 3.0 * w + .9 * np.sin(np.pi * w)], 1)        # yerden kalkıp hedefe kıvrılan yay
        for x in np.linspace(-.55, .55, 7):                                                                   # yassı: yan yana yedi iz
            m = w <= u
            if m.sum() < 2: continue
            Q = P3[m] + np.array([x, 0, 0]) * (1 - .5 * w[m])[:, None]
            yol_damga(al, Q - np.outer(w[m] * son * 1.2, [0, 0, 1]), (.12 - .05 * abs(x)) * (1 - .6 * son) + .02, .15 + .8 * (abs(x) > .45) + .5 * (uc[m] > .85), (0, 3, 3))
        _sicrama(al, .9, u, son, n=12, h=.8, kal=.08)
    T.parca('serit', 9, S, ((-1.6, -1.2, -.3), (1.6, 4.0, 4.6)), .045, .04, serit, adapt=.3, pay=.06, boya=BF)
    P = .4
    rng = np.random.default_rng(152)
    D = [rng.normal(size=3) for _ in range(22)]
    def patla(al, t):
        u = ss(0, P * .45, t); son = ss(P * .4, P, t)
        al.damga(np.zeros(3), .6 * u * (1 - son) + .08, .6, .5, (0, 0, 0))
        for d in D:
            d = d / np.linalg.norm(d); w = np.linspace(0, 1, 5)
            yol_damga(al, np.outer(.2 + w * (.4 + 1.4 * u), d) - np.outer(w ** 2 * son * .8, [0, 0, 1]), (.1 * (1 - w) + .02) * (1 - .6 * son), .4 + .6 * w, d * 5)
    T.parca('patla', 8, P, ((-2.3, -2.3, -2.3), (2.3, 2.3, 2.3)), .04, .035, patla, adapt=.35, pay=.05, boya=BP)
    T.bitir()


# ================================================================ Kaisui Hōdan
def _kutle(al, f, R=2.6, o=1.0):
    """iri deniz suyu kütlesi: yassıca küre, yüzeyde dönen köpük bantları, alt yüzeyden sarkan damlalar"""
    R *= o
    for i in range(30):
        a = i * TP / 30
        for k in range(11):
            th = -np.pi / 2 + np.pi * (k + .5) / 11
            r = R * (1 + .06 * np.sin(a * 4 + f + k) + .04 * np.sin(th * 5 - f * 2))
            p = np.array([np.cos(a) * np.cos(th) * r, np.sin(a) * np.cos(th) * r, np.sin(th) * r * .88])
            band = np.sin(a * 2 + th * 3 + f) > .6
            al.damga(p, .34 * o, .1 + .8 * band, .5, (-np.sin(a) * 2, np.cos(a) * 2, 0))
    for i in range(9):
        a = i * TP / 9 + f * .2; w = np.linspace(0, 1, 4)
        yol_damga(al, np.stack([np.cos(a) * R * .5 + 0 * w, np.sin(a) * R * .5 + 0 * w, -R * .86 - w * .7 * o], 1), (.14 * (1 - w) + .03) * o, .3, (0, 0, -3))


def j_suiton_kaisui_hodan():
    """Kaisui Hōdan: rakibin üstünde dört yandan akan sularla dev bir deniz suyu kütlesi toplanır, sonra üstüne iner.
    'topla' (merkez 0) çevreden içe akan on akıntı; 'kutle' dönen kütle (döngü); 'cok' yere çarpıp yayvan çöküş + taç + halka dalga."""
    T = Teknik('suiton_kaisui_hodan')
    G = .5
    def topla(al, t):
        u = ss(0, G, t)
        for i in range(10):
            a = i * TP / 10; w = np.linspace(0, 1, 10)
            st = 6.0 * (1 - u * .85)
            P3 = np.stack([np.cos(a + w * .8) * st * (1 - w), np.sin(a + w * .8) * st * (1 - w), np.sin(w * np.pi) * 1.2 * np.cos(i)], 1)
            yol_damga(al, P3, .16 + .1 * np.sin(np.pi * w), .2 + .6 * (w < .15), (-np.cos(a), -np.sin(a), 0))
        al.damga(np.zeros(3), 2.4 * u + .2, .15, .5, (0, 0, 0))
    T.parca('topla', 8, G, ((-6.6, -6.6, -2.8), (6.6, 6.6, 2.8)), .09, .08, topla, adapt=.3, pay=.08, boya=BK)
    S = 1.0
    T.parca('kutle', 8, S, ((-3.2, -3.2, -3.4), (3.2, 3.2, 2.8)), .08, .07, lambda al, t: _kutle(al, TP * t / S), dongu=True, adapt=.3, pay=.08, boya=BK)
    C = .8
    def cok(al, t):
        u = ss(0, C * .4, t); son = ss(C * .5, C, t)
        if u < .98:
            for i in range(26):
                a = i * TP / 26
                for k in range(6):
                    q = k / 5.; r = 2.8 * (1 + .9 * u) * q
                    al.damga(np.array([np.cos(a) * r, np.sin(a) * r, (1 - u) * 2.0 * np.cos(q * 1.4) + .1]), (.4 - .15 * q) * (1 - .4 * u), .15 + .8 * (q > .85), .5, (np.cos(a) * 3, np.sin(a) * 3, -2))
        _sicrama(al, 3.6, u, son, n=30, h=2.2, kal=.2)
        _halka(al, 2.0 + 6.0 * ss(0, C, t), 0, son, kal=.2, n=56)
    T.parca('cok', 10, C, ((-8.4, -8.4, -.3), (8.4, 8.4, 4.4)), .1, .09, cok, adapt=.35, pay=.08, boya=BP)
    T.iz(lambda x, y, r, a, g: ss(.9, .5, r + .15 * g(5, 3)))
    T.bitir()


# ================================================================ Suijun
def _disk(al, f, R=1.55, o=1.0):
    """dikey (X-Z düzleminde, yüzü +Y) dönen su diski: içe kıvrılan dört köpük kolu, kalın köpüklü kenar"""
    R *= o
    for i in range(36):
        a = i * TP / 36
        for k in range(7):
            q = (k + .5) / 7; r = R * q
            kol = np.sin(a * 4 - q * 7 + f) > .55                                                             # sarmal kollar
            p = np.array([np.cos(a) * r, .04 * np.sin(a * 3 + f), np.sin(a) * r])
            al.damga(p, .14 * o, .1 + .8 * kol + .9 * (k == 6), .5, (-np.sin(a) * 3, 0, np.cos(a) * 3))
    al.damga(np.zeros(3), .22 * o, .9, .5, (0, 0, 0))


def j_suiton_suijun():
    """Suijun: fırlatılan su topu önde açılır, dikey dönen sarmal su kalkanı olur; gelen atışı yutar, sonunda yere çöker.
    'top' küçük atılan top (döngü); 'kalkan' disk (döngü, yüz +Y); 'yut' diskte yutma sıçraması; 'cokus' disk yere dökülüp birikinti olur."""
    T = Teknik('suiton_suijun')
    S = .3
    def top(al, t):
        f = TP * t / S
        for i in range(14):
            a = i * TP / 14
            for k in range(5):
                th = -np.pi / 2 + np.pi * (k + .5) / 5
                al.damga(np.array([np.cos(a) * np.cos(th), np.sin(a) * np.cos(th), np.sin(th)]) * .45, .12, .15 + .7 * (np.sin(a * 2 + f) > .7), .5, (0, 2, 0))
    T.parca('top', 5, S, ((-.7, -.7, -.7), (.7, .7, .7)), .02, .016, top, dongu=True, adapt=.3, pay=.03, boya=BK)
    K = .8
    T.parca('kalkan', 8, K, ((-1.9, -.5, -1.9), (1.9, .5, 1.9)), .04, .035, lambda al, t: _disk(al, TP * t / K), dongu=True, adapt=.3, pay=.06, boya=BF)
    Y = .3
    rng = np.random.default_rng(153)
    D = [rng.normal(size=3) * (1, .3, 1) + (0, .7, 0) for _ in range(14)]
    def yut(al, t):
        u = ss(0, Y * .5, t); son = ss(Y * .4, Y, t)
        for i in range(24):
            a = i * TP / 24; r = .2 + .9 * u
            al.damga(np.array([np.cos(a) * r, .1, np.sin(a) * r]), .07 * (1 - son) + .015, .8, .5, (np.cos(a), 1, np.sin(a)))
        for d in D:
            d = d / np.linalg.norm(d); w = np.linspace(0, 1, 4)
            yol_damga(al, np.outer(.05 + w * (.2 + .6 * u), d), (.05 * (1 - w) + .01) * (1 - .6 * son), .5 + .5 * w, d * 4)
    T.parca('yut', 6, Y, ((-1.3, -.4, -1.3), (1.3, 1.2, 1.3)), .02, .016, yut, adapt=.35, pay=.03, boya=BP)
    C = .6
    def cokus(al, t):
        u = ss(0, C * .7, t); son = ss(C * .6, C, t)
        if u < .9:
            for i in range(30):
                a = i * TP / 30
                for k in range(5):
                    q = (k + .5) / 5; r = 1.55 * q * (1 - .3 * u)
                    z = 1.1 + np.sin(a) * r - u * u * 2.2 * (1 + .3 * q)
                    al.damga(np.array([np.cos(a) * r * (1 + .4 * u), .3 * u * np.sin(i), max(.05, z)]), .13 * (1 - .4 * u), .2 + .7 * (k == 4), .5, (0, 0, -4))
        for i in range(30):                                                                                   # birikinti
            a = i * TP / 30
            for q in np.linspace(0, 1, 5):
                r = 1.7 * u * q
                al.damga(np.array([np.cos(a) * r, np.sin(a) * r, .03]), .1 * (1 - son * .5), .15 + .7 * (q > .9), .5, (0, 0, 0))
    T.parca('cokus', 8, C, ((-2.4, -2.4, -.3), (2.4, 2.4, 2.9)), .04, .035, cokus, adapt=.3, pay=.06, boya=BP)
    T.bitir()


if __name__ == '__main__':
    calistir(globals())
