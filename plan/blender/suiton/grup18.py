"""Suiton grup 18: Shabondama no Jutsu, Ameshiko, Mizutoge, Chigiri Kyūshū, Hōmatsu Rappa.
Birim metre, ileri = +Y, yukarı = +Z. blender -b --python grup18.py -- [id]
Kaynak: Narutopedia + anime — Shabondama (Utakata): ağızdan çıkan iri, salınan aside sabun köpükleri; Ameshiko (Kisame): göğe
fışkıran sütundan yağan köpekbalıkları; Mizutoge: rakibin altında ıslanan yerden fırlayan sivri su dikenleri; Chigiri Kyūshū:
kanlı kılıçtan yayılan kızıl sis, yaralılardan yapana akan kan ipleri; Hōmatsu Rappa: ağızdan püsküren köpük seli, yerde yığılan
köpük ve havada salınan kabarcıklar."""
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


def _kabuk(al, c, R, f, kal=.05, n=20, m=10, isik=True):
    """içi boş baloncuk kabuğu (kalın kontur) + yanında parlak pencere lekesi"""
    c = np.asarray(c, float)
    for i in range(n):
        a = i * TP / n
        for k in range(m):
            th = -np.pi / 2 + np.pi * (k + .5) / m
            r = R * (1 + .04 * np.sin(a * 2 + f + k))
            p = np.array([np.cos(a) * np.cos(th), np.sin(a) * np.cos(th), np.sin(th)]) * r
            pen = isik and p[0] < -R * .4 and p[2] > R * .3
            al.damga(c + p, kal, .1 + .85 * pen + .3 * (np.sin(a * 3 + th * 2 + f) > .8), .5, (0, 0, 0))


# ================================================================ Shabondama
def j_shabondama_no_ninjutsu():
    """'kabarcik' salınan sabun köpüğü (döngü, r 1); 'pat' köpük patlar, aside damlacık halkası; 'puf' ağızdan dökülen köpük köpük."""
    T = Teknik('shabondama_no_ninjutsu')
    S = .8
    T.parca('kabarcik', 6, S, ((-1.3, -1.3, -1.3), (1.3, 1.3, 1.3)), .02, .016, lambda al, t: _kabuk(al, (0, 0, 0), 1.0, TP * t / S, kal=.06, n=24, m=12), dongu=True, adapt=.25, pay=.03, boya=BK)
    P = .35
    def pat(al, t):
        u = ss(0, P * .4, t); son = ss(P * .4, P, t)
        if u < .5: _kabuk(al, (0, 0, 0), 1.0 + .3 * u, 0, kal=.05 * (1 - 2 * u) + .01)
        _patla(al, u, son, R=1.4, n=20, kal=.06, seed=181, gr=.6)
    T.parca('pat', 6, P, ((-2.0, -2.0, -2.0), (2.0, 2.0, 2.0)), .03, .025, pat, adapt=.3, pay=.03, boya=BP)
    Pf = .4
    def puf(al, t):
        u = ss(0, Pf, t)
        rng = np.random.default_rng(182)
        for _ in range(9):
            p = rng.uniform((-.2, 0, -.15), (.2, .4, .15)); r = rng.uniform(.04, .09)
            _kabuk(al, p + np.array([0, u * .8, -u * u * .6]), r * (1 - .5 * u), 0, kal=.015, n=10, m=6, isik=False)
    T.parca('puf', 5, Pf, ((-.5, -.3, -1.0), (.5, 1.6, .5)), .01, .008, puf, adapt=.3, pay=.02, boya=BK)
    T.bitir()


# ================================================================ Ameshiko
def _kopek(al, f, L=2.6):
    """yüzen köpekbalığı (+Y burun): iğ gövde, kuyruk yüzgeci yana çırpar, sırt ve yan yüzgeçler; beyaz karın bandı, açık ağız"""
    n = 30; w = np.linspace(0, 1, n)
    kal = np.interp(w, [0, .08, .3, .6, .85, 1], [.08, .22, .33, .25, .1, .05]) * L / 2.6
    sal = .12 * np.sin(f - w * 4) * w * L / 2.6
    P = np.stack([sal, L * (.5 - w), 0 * w], 1)
    for j in range(n):
        for i in range(14):
            a = i * TP / 14
            if j < 3 and abs(np.sin(a) + .3) < .25: continue                                                    # ağız yarığı
            p = P[j] + np.array([np.cos(a) * kal[j] * .85, 0, np.sin(a) * kal[j]])
            al.damga(p, .07 * L / 2.6, .1 + .8 * (np.sin(a) < -.55), .5, (0, 3, 0))
    q = np.linspace(0, 1, 7)
    yol_damga(al, np.stack([P[10, 0] + 0 * q, P[10, 1] - .4 * q * L / 2.6, (kal[10] + .5 * q) * L / 2.6 / (L / 2.6)], 1), .08 * (1 - q) + .02, .15, (0, -1, 0))   # sırt yüzgeci
    for k in (1, -1):
        yol_damga(al, np.stack([P[9, 0] + k * (kal[9] + .45 * q), P[9, 1] - .35 * q, -.1 - .15 * q], 1), .06 * (1 - q) + .02, .15, (0, -1, 0))
        yol_damga(al, np.stack([sal[-1] + 0 * q, P[-1, 1] - .3 * q, k * (.1 + .45 * q)], 1), .07 * (1 - q) + .02, .2 + .6 * q, (0, -1, 0))   # kuyruk


def j_suiton_ameshiko():
    """'sutun' göğe fışkıran 10 m sütun (0.95 sn: çıkar, durur, tepeden dağılır); 'kopek' köpekbalığı (döngü, 2.6 m, +Y burun);
    'carp' köpekbalığı çarpıp su olur."""
    T = Teknik('suiton_ameshiko')
    S = .95
    def sutun(al, t):
        u = ss(0, .25, t); son = ss(.55, S, t)
        H = 10 * u
        for j in range(36):
            v = j / 35.; z = H * v * (1 - son * .6)
            if son > 0 and v > 1 - son: continue
            rr = (1.5 - .7 * v) * (1 + .08 * np.sin(v * 17 + t * 30))
            for i in range(20):
                a = i * TP / 20 + v * 3 + t * 12
                al.damga(np.array([np.cos(a) * rr + .25 * np.sin(v * 5), np.sin(a) * rr, z]), .32, .1 + .8 * (np.sin(a * 2 - v * 10 + t * 20) > .6), .5, (0, 0, 8))
        _patla(al, ss(.2, .6, t), son, R=3.0, n=22, kal=.18, seed=183, gr=2.0, yon=(0, 0, 1.2)) if t > .2 else None
        _sicrama(al, 1.8, u, son, n=20, h=1.2, kal=.14)
    T.parca('sutun', 10, S, ((-4.4, -4.4, -.3), (4.4, 4.4, 14.0)), .07, .06, lambda al, t: [sutun(al, t)], adapt=.3, pay=.08, boya=BF)
    K = .35
    T.parca('kopek', 6, K, ((-1.0, -1.9, -.8), (1.0, 1.7, 1.0)), .025, .02, lambda al, t: _kopek(al, TP * t / K), dongu=True, adapt=.3, pay=.04, boya=BK)
    C = .4
    T.parca('carp', 7, C, ((-2.0, -2.0, -2.0), (2.0, 2.0, 2.0)), .035, .03, lambda al, t: _patla(al, ss(0, C * .45, t), ss(C * .4, C, t), R=1.6, n=20, kal=.1, seed=184, yon=(0, 0, .5)), adapt=.35, pay=.04, boya=BP)
    T.bitir()


# ================================================================ Mizutoge
def j_suiton_mizutoge_no_jutsu():
    """'islak' halka içe çekilir, yer ıslanır (0.4 sn, r 3); 'diken' yerden fırlayan sivri su dikeni (0.55 sn: fırlar, durur, eriyip çöker; boy 4.2)."""
    T = Teknik('suiton_mizutoge_no_jutsu')
    I = .4
    def islak(al, t):
        u = ss(0, I, t)
        _halka(al, 3.2 - 2.6 * u, 0, n=48, kal=.1)
        for i in range(30):
            a = i * TP / 30
            for q in np.linspace(.15, 1, 5):
                al.damga(np.array([np.cos(a) * 3.0 * q, np.sin(a) * 3.0 * q, .03]), .1 * u + .01, .1, .5, (0, 0, 0))
    T.parca('islak', 5, I, ((-3.6, -3.6, -.3), (3.6, 3.6, .4)), .04, .035, islak, adapt=.3, pay=.04, boya=BK)
    D = .55
    def diken(al, t):
        u = ss(0, .08, t); er = ss(.3, D, t)
        H = 4.2 * u * (1 - er)
        n = 26; w = np.linspace(0, 1, n)
        for i in range(12):                                                                                   # dört kanatlı sivri kristal gövde
            a = i * TP / 12
            kan = .7 + .3 * np.cos(a * 2) ** 2
            yol_damga(al, np.stack([np.cos(a) * .42 * kan * (1 - w) ** 1.2 * (1 + er), np.sin(a) * .42 * kan * (1 - w) ** 1.2 * (1 + er), H * w], 1),
                      .1 * (1 - w) + .01, .1 + .8 * (np.cos(a * 2) > .9) + .6 * (w > .85), (0, 0, 6))
        _sicrama(al, .9 + 1.2 * er, u, er, n=14, h=.6, kal=.08)
        if er > 0:
            for i in range(20):
                a = i * TP / 20
                al.damga(np.array([np.cos(a) * 1.3 * er, np.sin(a) * 1.3 * er, .04]), .1, .2, .5, (0, 0, 0))
    T.parca('diken', 7, D, ((-2.0, -2.0, -.3), (2.0, 2.0, 4.6)), .03, .025, diken, adapt=.3, pay=.04, boya=BK)
    T.bitir()


# ================================================================ Chigiri Kyūshū
def _sis(al, f, R=12.0):
    """yere yakın, katı kenarlı kızıl sis bulutları: iç içe halkalarda kümelenen yuvarlak topaklar"""
    rng = np.random.default_rng(185)
    for _ in range(70):
        a = rng.uniform(0, TP); q = np.sqrt(rng.uniform(.04, 1)); r = R * q
        z = rng.uniform(.2, 1.6); ph = rng.uniform(0, TP)
        s = rng.uniform(.8, 1.5) * (1 + .1 * np.sin(f + ph))
        c = np.array([np.cos(a + .1 * np.sin(f + ph)) * r, np.sin(a + .1 * np.sin(f + ph)) * r, z])
        for k in range(9):                                                                                    # yassı, yayvan sis şeridi
            o = rng.normal(size=3) * (1.2, 1.2, .12) * s
            al.damga(c * (1, 1, .5) + o, .38 * s, .1 + .7 * (o[2] > .08) + .2 * (np.sin(o[0] * 3 + f) > .8), .5, (0, 0, .3))


def j_chigiri_kyushu_no_jutsu():
    """'sis' yerde 12 m yayılan kızıl sis (döngü; düğüm ölçeğiyle büyür); 'damar' kılıçtan göğe uzanan kızıl damarlar;
    'ip' yaralıdan yapana akan kan ipi (yol); 'kan' avuçtan sıçrayan kan."""
    T = Teknik('chigiri_kyushu_no_jutsu')
    S = 3.0
    T.parca('sis', 8, S, ((-14.5, -14.5, -1.0), (14.5, 14.5, 3.2)), .16, .14, lambda al, t: _sis(al, TP * t / S), dongu=True, adapt=.25, pay=.1, boya=BK)
    D = .8
    def damar(al, t):
        u = ss(0, D * .5, t); son = ss(D * .5, D, t)
        rng = np.random.default_rng(186)
        for k in range(7):
            a = k * TP / 7 + rng.uniform(-.3, .3); n = 16; w = np.linspace(0, u, n)
            off = np.cumsum(rng.normal(size=(n, 3)) * .25, 0) * w[:, None]
            P = np.stack([np.cos(a) * w * 4, np.sin(a) * w * 4, w * 6], 1) + off
            yol_damga(al, P, (.08 * (1 - w) + .02) * (1 - son), .15 + .6 * (w > u - .1), (0, 0, 3))
    T.parca('damar', 7, D, ((-5.5, -5.5, -.5), (5.5, 5.5, 7.5)), .04, .035, damar, adapt=.3, pay=.05, boya=BK)
    L = 6.; Si = .4
    def ip(al, t):
        n = int(L / .07); w = np.linspace(0, 1, n); f = TP * t / Si
        yol_damga(al, np.stack([.04 * np.sin(w * 20 + f), -L * w, .04 * np.cos(w * 17 + f)], 1), .035 + .01 * np.sin(w * 25 - f), .1 + .8 * (np.sin(w * 18 - f * 2) > .85), (0, 2, 0), 0, 1)
    T.parca('ip', 5, Si, ((-.3, -L - .3, -.3), (.3, .3, .3)), .012, .01, ip, dongu=True, adapt=.3, pay=.05,
            boya=dict(akis=0, eksen=(0, 0, 1), sik=(1.3, .38, 2.6, 0), yat=(0, 0, 0, 0), dil_boy=.01, katman=0, yol_boy=L))
    K = .5
    T.parca('kan', 5, K, ((-1.0, -1.0, -1.2), (1.0, 1.0, 1.0)), .015, .012, lambda al, t: _patla(al, ss(0, K * .4, t), ss(K * .4, K, t), R=.7, n=14, kal=.035, seed=187, gr=1.2), adapt=.3, pay=.02, boya=BP)
    T.iz(lambda x, y, r, a, g: ss(.92, .6, r + .12 * g(5, 3)))
    T.bitir()


# ================================================================ Hōmatsu Rappa
def _kopuk_kume(al, f, R=1.0, n=14, seed=188):
    rng = np.random.default_rng(seed)
    for _ in range(n):
        p = rng.uniform((-R, -R, 0), (R, R, R * .7)) * (1, 1, 1); r = rng.uniform(.25, .45) * R
        p[2] = max(p[2], r * .6)
        al.damga(p + .03 * np.sin(f + p * 5), r, .75 + .25 * (p[2] > R * .4), .5, (0, 0, 0))


def j_suiton_homatsu_rappa():
    """'top' köpük topağı mermi başı (döngü); 'yigin' yerde kabaran, yavaşça sönen köpük yığını (2.6 sn); 'kabarcik' havada süzülen iri kabarcık (döngü)."""
    T = Teknik('suiton_homatsu_rappa')
    S = .4
    T.parca('top', 5, S, ((-1.0, -1.0, -.4), (1.0, 1.0, 1.2)), .025, .02, lambda al, t: _kopuk_kume(al, TP * t / S, R=.6, n=7), dongu=True, adapt=.3, pay=.03, boya=BK)
    Y = 2.6
    def yigin(al, t):
        u = ss(0, .3, t); son = ss(Y * .6, Y, t)
        _kopuk_kume(al, t * 3, R=1.0 * (.3 + .7 * u) * (1 - .7 * son) + .02, n=16)
    T.parca('yigin', 8, Y, ((-1.5, -1.5, -.3), (1.5, 1.5, 1.4)), .03, .025, yigin, adapt=.3, pay=.04, boya=BK)
    Kb = 1.0
    T.parca('kabarcik', 5, Kb, ((-1.3, -1.3, -1.3), (1.3, 1.3, 1.3)), .02, .016, lambda al, t: _kabuk(al, (0, 0, 0), 1.0, TP * t / Kb, kal=.05, n=22, m=11), dongu=True, adapt=.25, pay=.03, boya=BK)
    T.bitir()


if __name__ == '__main__':
    calistir(globals())
