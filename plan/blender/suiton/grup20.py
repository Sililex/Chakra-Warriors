"""Suiton grup 20: Abare Kurage, Funato Suisairin, Bashōsen Mizu no Maki, Hōzuki Mizu Muchi, Hoshigaki Gyojin.
Birim metre, ileri = +Y, yukarı = +Z. blender -b --python grup20.py -- [id]
Kaynak: Narutopedia + anime — Abare Kurage: sudan toplanan, dokunaçlı denizanaları hedefe süzülüp üstüne kapanır;
Suisairin (Funato): Shiomaneki kıskacından seri fırlayan pul gibi keskin su bıçakları; Bashōsen Mizu no Maki (Kinkaku/Ginkaku):
yelpaze savuruşuyla kalkan, 24 m genişliğinde ileri koşan dev dalga duvarı; Hōzuki Mizu Muchi (Suigetsu/Mangetsu): elden uzanan,
rakibe dolanan su kırbacı, Raiton varsa içinden şimşek akar; Gyojin (Kisame, Samehada ile kaynaşma): su sarmalı içinde
köpekbalığı-insana dönüşüm: köpekbalığı başı, sırt ve kol yüzgeçleri, kuyruk."""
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


# ================================================================ Abare Kurage
def _kurage(al, f, ac=0.):
    """denizanası: +Y'ye bakan çan (kalın kenarlı, üstünde dört yonca deseni), arkaya (-Y) dalgalanan sekiz dokunaç ve dört ağız kolu"""
    nab = .5 + .5 * np.sin(f)
    for i in range(28):
        a = i * TP / 28
        for k in range(8):
            th = np.pi / 2 * (k + .5) / 8
            r = .7 * (1 + .12 * nab * (1 - k / 8) + .6 * ac)
            p = np.array([np.cos(a) * np.cos(th) * r, np.sin(th) * .6 * (1 - .4 * nab) * (1 - .7 * ac), np.sin(a) * np.cos(th) * r])
            yonca = (np.sin(a * 2) > .6) and k > 3
            al.damga(p, .08, .1 + .7 * (k == 0) + .6 * yonca, .5, (0, 2, 0))
    for i in range(8):
        a = i * TP / 8; w = np.linspace(0, 1, 14)
        yol_damga(al, np.stack([np.cos(a) * (.68 + .15 * w) * (1 + .6 * ac) + .08 * np.sin(f - w * 6), -w * 1.6 * (1 - .5 * ac), np.sin(a) * (.68 + .15 * w) * (1 + .6 * ac) + .08 * np.cos(f - w * 6)], 1),
                  .035 * (1 - w) + .01, .2 + .6 * (w > .8), (0, -2, 0))
    for i in range(4):
        a = i * TP / 4 + .4; w = np.linspace(0, 1, 10)
        yol_damga(al, np.stack([np.cos(a) * .2 + .12 * np.sin(f + w * 5 + i), -w * 1.1, np.sin(a) * .2 + .12 * np.cos(f + w * 4 + i)], 1), .09 * (1 - w) + .02, .2 + .5 * w, (0, -2, 0))


def j_suiton_abare_kurage():
    """'topla' havadan çekilen damlalar toplanır (0.3 sn, r 1); 'kurage' süzülen denizanası (döngü, +Y uç); 'carp' çan açılıp kapanır, su aşağı boşalır."""
    T = Teknik('suiton_abare_kurage')
    G = .3
    def topla(al, t):
        u = ss(0, G, t)
        rng = np.random.default_rng(201)
        for _ in range(14):
            d = rng.normal(size=3); d /= np.linalg.norm(d); w = np.linspace(0, 1, 4)
            yol_damga(al, np.outer(1.0 * (1 - u) + .1 + w * .3 * (1 - u), d), .05 * (1 - w) + .02, .2, -d * 3)
        al.damga(np.zeros(3), .35 * u + .02, .2, .5, (0, 0, 0))
    T.parca('topla', 5, G, ((-1.6, -1.6, -1.6), (1.6, 1.6, 1.6)), .02, .016, topla, adapt=.3, pay=.03, boya=BK)
    S = .6
    T.parca('kurage', 6, S, ((-1.4, -1.9, -1.4), (1.4, .8, 1.4)), .025, .02, lambda al, t: _kurage(al, TP * t / S), dongu=True, adapt=.3, pay=.04, boya=BK)
    C = .5
    def carp(al, t):
        u = ss(0, C * .35, t); son = ss(C * .35, C, t)
        if son < .9:
            for i in range(30):
                a = i * TP / 30
                for k in range(6):
                    th = np.pi / 2 * (k + .5) / 6
                    r = 1.6 * (1 + .6 * u) * np.cos(th)
                    al.damga(np.array([np.cos(a) * r, np.sin(a) * r, 1.2 + np.sin(th) * .5 * (1 - u) - son * 1.2]), .12, .1 + .7 * (k == 0), .5, (0, 0, -3))
        for i in range(24):
            a = i * TP / 24; w = np.linspace(0, 1, 6)
            yol_damga(al, np.stack([np.cos(a) * (1.4 + .4 * w), np.sin(a) * (1.4 + .4 * w), 1.2 - w * 1.2 * (u + son)], 1), (.07 * (1 - w) + .02) * (1 - .5 * son), .2 + .6 * w, (0, 0, -4))
        _halka(al, .6 + 2.4 * ss(0, C, t), son, n=30, kal=.08)
    T.parca('carp', 7, C, ((-3.4, -3.4, -.3), (3.4, 3.4, 2.2)), .035, .03, carp, adapt=.3, pay=.04, boya=BP)
    T.bitir()


# ================================================================ Funato Suisairin
def j_funato_suisairin():
    """'pul' yassı, keskin, hilal biçimli su bıçağı (döngü, +Y uç, yüz Z); 'kesik' isabette çapraz iki ince kesik + püskürtü; 'agiz' kıskaç ağzında püskürme."""
    T = Teknik('funato_suisairin')
    S = .2
    def pul(al, t):
        f = TP * t / S
        for j in range(16):
            v = j / 15.; a = -1.1 + 2.2 * v
            r0 = .42; kal = .07 * np.sin(np.pi * v) + .01
            p = np.array([np.sin(a) * r0, np.cos(a) * r0 - .3, 0])
            al.damga(p, kal, .1 + .85 * (abs(a) < .3), .5, (0, 5, 0))
            al.damga(p * .85 + np.array([0, -.03, 0]), kal * .8, .1, .5, (0, 5, 0))
        w = np.linspace(0, 1, 8)
        yol_damga(al, np.stack([.05 * np.sin(f + w * 6), -.2 - w * .8, 0 * w], 1), .03 * (1 - w) + .005, .5, (0, 4, 0))
    T.parca('pul', 2, S, ((-.6, -1.2, -.2), (.6, .3, .2)), .008, .006, pul, dongu=True, adapt=.3, pay=.02, boya=BK)
    K = .3
    def kesik(al, t):
        u = ss(0, K * .3, t); son = ss(K * .3, K, t)
        for s in (1, -1):
            w = np.linspace(-1, 1, 16) * u
            yol_damga(al, np.stack([w * .6, .05 * s + 0 * w, w * .6 * s], 1), (.03 * (1 - np.abs(w)) + .005) * (1 - son), .9, (1, 0, s))
        _patla(al, u, son, R=.8, n=10, kal=.04, seed=202, yon=(0, 1.5, 0))
    T.parca('kesik', 4, K, ((-1.2, -.6, -1.2), (1.2, 1.4, 1.2)), .01, .008, kesik, adapt=.3, pay=.02, boya=BP)
    A = .25
    T.parca('agiz', 4, A, ((-1.0, -.3, -1.0), (1.0, 2.0, 1.0)), .015, .012, lambda al, t: _patla(al, ss(0, A * .4, t), ss(A * .3, A, t), R=1.2, n=10, kal=.05, seed=203, gr=.4, yon=(0, 2.5, 0)), adapt=.3, pay=.02, boya=BP)
    T.bitir()


# ================================================================ Bashōsen Mizu no Maki
def _duvar(al, f, W=24.0, H=5.0, u=1.):
    """dev dalga duvarı: dalga_kesit boyunca 24 m'ye yayılmış, iki ucu alçalan; tepede ileri kıvrılan beyaz dudak, önünde savrulan dil"""
    K = dalga_kesit(16, kivrim=1.0)
    for x in np.linspace(-W / 2, W / 2, 70):
        ef = np.clip(min(x + W / 2, W / 2 - x) / 3.5, 0, 1); ef = ef * ef * (3 - 2 * ef)
        for q, (y, z) in enumerate(K):
            v = q / (len(K) - 1.)
            zz = z * H * ef * u * (1 + .08 * np.sin(x * .9 + f))
            isi = .1 + .85 * (v > .74) + .35 * (np.sin(x * 1.7 + f + q * .5) > .7) * (v > .4)
            al.damga(np.array([x, y * H * .5, max(.05, zz)]), (.42 - .18 * v) * (.5 + .5 * ef), isi, .5, (0, 4 + 4 * v, 0))
    for i in range(22):                                                                                       # dudaktan savrulan diller
        x = -W / 2 + 1.5 + (W - 3) * (i + .5) / 22; ef = np.clip(min(x + W / 2, W / 2 - x) / 3.5, 0, 1)
        w = np.linspace(0, 1, 6); ph = fr(i * .618)
        yol_damga(al, np.stack([x + 0 * w, H * .3 + w * (1.4 + ph), H * .86 * ef * u + w * .6 - w * w * 1.6], 1), (.16 * (1 - w) + .03) * ef, .7 + .3 * w, (0, 5, 1))


def j_bashosen_mizu_no_maki():
    """'savur' yelpaze savuruşunda tüylerden saçılan su (0.6 sn); 'dalga' dev dalga duvarı (döngü, 24 m); 'kir' dalga kırılıp çöker;
    'tac' dalga dibinde kabaran taç (0.6 sn)."""
    T = Teknik('bashosen_mizu_no_maki')
    Sv = .6
    T.parca('savur', 6, Sv, ((-2.0, -.5, -1.0), (2.0, 4.0, 2.4)), .03, .025, lambda al, t: _patla(al, ss(0, Sv * .4, t), ss(Sv * .4, Sv, t), R=2.6, n=22, kal=.09, seed=204, gr=1.2, yon=(0, 2.0, .6)), adapt=.3, pay=.04, boya=BP)
    S = .6
    T.parca('dalga', 10, S, ((-12.8, -3.4, -.3), (12.8, 4.6, 6.4)), .12, .1, lambda al, t: _duvar(al, TP * t / S), dongu=True, adapt=.3, pay=.1, boya=BF)
    C = .6
    def kir(al, t):
        u = ss(0, C * .6, t); son = ss(C * .5, C, t)
        if u < .96:
            _duvar(al, TP * t / C, H=5.0 * (1 - .85 * u))
        for k in range(9):
            x = -10 + 20 * k / 8
            for i in range(12):
                a = i * TP / 12; w = np.linspace(0, 1, 5)
                yol_damga(al, np.stack([x + np.cos(a) * (1 + 1.2 * u + .3 * w), np.sin(a) * (1 + 1.2 * u + .3 * w), w * 1.8 * np.sin(np.pi * min(1, u * 1.2))], 1), (.14 * (1 - w) + .03) * (1 - .6 * son), .5 + .5 * w, (np.cos(a), np.sin(a), 2))
    T.parca('kir', 10, C, ((-14.0, -4.0, -.3), (14.0, 5.0, 6.4)), .12, .1, kir, adapt=.35, pay=.1, boya=BP)
    Tc = .6
    T.parca('tac', 6, Tc, ((-2.6, -2.6, -.3), (2.6, 2.6, 2.0)), .035, .03, lambda al, t: _sicrama(al, 2.0, ss(0, Tc * .5, t), ss(Tc * .5, Tc, t), n=18, h=1.4, kal=.12), adapt=.3, pay=.04, boya=BP)
    T.iz(lambda x, y, r, a, g: ss(.9, .55, r + .15 * g(5, 3)))
    T.bitir()


# ================================================================ Hōzuki Mizu Muchi
def j_hozuki_mizu_muchi():
    """'kirbac' elden uzanan su kırbacı (yol, döngü); 'dolan' bedene dolanan sarmal (döngü, boy 1.25); 'simsek' kırbaç boyunca kırık
    şimşek (yol, döngü; yalnız Raiton bilen); 'sak' kırbaç ucunun yere şaklaması."""
    T = Teknik('hozuki_mizu_muchi')
    L = 9.; S = .3
    def kirbac(al, t):
        n = int(L / .07); w = np.linspace(0, 1, n); f = TP * t / S
        yol_damga(al, np.stack([.03 * np.sin(w * 25 + f), -L * w, .03 * np.cos(w * 19 + f)], 1), .085 - .035 * w, .1 + .8 * (np.sin(w * 30 - f * 2) > .75), (0, 2, 0), 0, 1)
    T.parca('kirbac', 5, S, ((-.3, -L - .3, -.3), (.3, .3, .3)), .015, .012, kirbac, dongu=True, adapt=.3, pay=.05,
            boya=dict(akis=0, eksen=(0, 0, 1), sik=(1.3, .38, 2.6, 0), yat=(0, 0, 0, 0), dil_boy=.01, katman=0, yol_boy=L))
    Sd = .5
    def dolan(al, t):
        f = TP * t / Sd
        w = np.linspace(0, 1, 50); a = w * TP * 3 + f
        yol_damga(al, np.stack([np.cos(a) * .5, np.sin(a) * .5, .35 + 1.25 * w], 1), .075 + .015 * np.sin(w * 20 + f), .1 + .8 * (np.sin(a * 2) > .7), (-np.sin(a[0]), np.cos(a[0]), 1))
    T.parca('dolan', 5, Sd, ((-.8, -.8, -.1), (.8, .8, 1.9)), .015, .012, dolan, dongu=True, adapt=.3, pay=.03, boya=BF)
    Ss = .12
    def simsek(al, t):
        rng = np.random.default_rng(205 + int(t / Ss * 3))
        n = 30; w = np.linspace(0, 1, n)
        j = rng.normal(size=(n, 2)) * .14 * np.sin(np.pi * w)[:, None]
        yol_damga(al, np.stack([j[:, 0], -L * w, j[:, 1]], 1), .025, .95, (0, 2, 0), 0, 1)
    T.parca('simsek', 3, Ss, ((-.5, -L - .3, -.5), (.5, .3, .5)), .012, .01, simsek, dongu=True, adapt=.3, pay=.04,
            boya=dict(akis=0, eksen=(0, 0, 1), sik=(1.3, .38, 2.6, 0), yat=(0, 0, 0, 0), dil_boy=.01, katman=0, yol_boy=L))
    K = .45
    T.parca('sak', 6, K, ((-1.6, -1.6, -.3), (1.6, 1.6, 1.4)), .025, .02, lambda al, t: [_sicrama(al, .8, ss(0, K * .4, t), ss(K * .4, K, t), n=14, h=.8, kal=.07),
            _halka(al, .2 + 1.2 * ss(0, K, t), ss(K * .5, K, t), n=24, kal=.06)], adapt=.3, pay=.03, boya=BP)
    T.bitir()


# ================================================================ Hoshigaki Gyojin
def j_hoshigaki_gyojin():
    """'sarmal' bedeni saran, yükselerek dönen iki su sarmalı (0.75 sn); 'bas' köpekbalığı başı: başın üstünden öne uzanan burun,
    iki sıra diş, göz ve solungaç (merkez baş kemiği, +Y ileri); 'sirt' sırt yüzgeci; 'kol' ön kol yüzgeci; 'kuyruk' kalçadan
    geriye sallanan kuyruk + hilal yüzgeç (döngü); 'cik' dönüşüm bitince saçılan su."""
    T = Teknik('hoshigaki_gyojin')
    Sr = .75
    def sarmal(al, t):
        u = ss(0, .45, t); son = ss(.45, Sr, t)
        for k in range(2):
            w = np.linspace(0, 1, 50); a = w * TP * 2.2 + k * np.pi + t * 8 * (1 if k == 0 else -1)
            r = .6 * (1.2 - .35 * u)
            yol_damga(al, np.stack([np.cos(a) * r, np.sin(a) * r, 2.0 * w * (.2 + .8 * u)], 1), .1 * (1 - son), .1 + .8 * (np.sin(a * 2) > .7), (-np.sin(a[0]), np.cos(a[0]), 2))
        _sicrama(al, 1.3, u, son, n=16, h=1.0, kal=.08)
    T.parca('sarmal', 6, Sr, ((-1.8, -1.8, -.3), (1.8, 1.8, 2.4)), .025, .02, sarmal, adapt=.3, pay=.03, boya=BF)
    def bas(al, t):
        w = np.linspace(0, 1, 16)                                                                             # üst burun: kafatası üstünden öne sivrilir
        P = np.stack([0 * w, -.12 + .58 * w, .06 + .06 * np.sin(w * 2.4)], 1)
        kal = np.interp(w, [0, .3, .7, 1], [.135, .125, .07, .012])
        yol_damga(al, P, kal, .1 + .1 * w, (0, 1, 0))
        w2 = np.linspace(0, 1, 10)                                                                            # alt çene, açık karın rengi
        yol_damga(al, np.stack([0 * w2, -.02 + .28 * w2, -.12 + .03 * w2], 1), np.interp(w2, [0, .6, 1], [.11, .08, .022]), .55, (0, 1, 0))
        for q in range(9):                                                                                    # iki sıra diş
            ang = (q - 4) * .28; tp = np.array([np.sin(ang) * .1, .24 - abs(q - 4) * .025, -.05])
            yol_damga(al, np.stack([tp, tp + (0, 0, -.06)]), np.array([.022, .004]), .98, (0, 0, -1))
            yol_damga(al, np.stack([tp + (0, -.02, -.07), tp + (0, -.02, -.02)]), np.array([.02, .004]), .98, (0, 0, 1))
        for sx in (-1, 1):
            al.murekkep(np.array([[sx * .112, .11, .06], [sx * .115, .13, .065], [sx * .112, .15, .06]]), .022)       # göz
            for g in range(3):
                al.murekkep(np.array([[sx * .15, -.02 - g * .04, .0], [sx * .15, -.02 - g * .04, -.08]]), .008)    # solungaç
    T.parca('bas', 1, 1.0, ((-.3, -.4, -.3), (.3, .6, .3)), .006, .005, bas, dongu=True, adapt=.2, pay=.02, boya=BK)
    def sirt(al, t):
        q = np.linspace(0, 1, 12)
        for x in np.linspace(-.03, .03, 3):
            yol_damga(al, np.stack([x + 0 * q, -.05 - .3 * q ** 1.4, .05 + .55 * q], 1), .2 * (1 - q) ** 1.2 + .012, .15 + .5 * (q > .8), (0, -1, 0))
    T.parca('sirt', 1, 1.0, ((-.3, -.6, -.2), (.3, .3, .8)), .008, .006, sirt, dongu=True, adapt=.2, pay=.02, boya=BK)
    def kol(al, t):
        q = np.linspace(0, 1, 10)
        yol_damga(al, np.stack([.06 + .02 * q, -.08 * q - .14 * q ** 2, .24 * q], 1), .1 * (1 - q) ** 1.2 + .008, .15 + .5 * (q > .8), (0, -1, 0))
    T.parca('kol', 1, 1.0, ((-.2, -.4, -.2), (.3, .2, .4)), .006, .005, kol, dongu=True, adapt=.2, pay=.02, boya=BK)
    Sk = .8
    def kuyruk(al, t):
        f = TP * t / Sk; w = np.linspace(0, 1, 18)
        sal = .3 * np.sin(f - w * 2) * w
        P = np.stack([sal, -1.05 * w, -.38 * w ** 1.2], 1)
        yol_damga(al, P, np.interp(w, [0, .33, .66, 1], [.12, .09, .05, .02]), .15, (0, -1, 0))
        e = P[-1]; q = np.linspace(0, 1, 8)
        yol_damga(al, np.stack([e[0] + 0 * q, e[1] - .2 * q, e[2] + .4 * q], 1), .06 * (1 - q) + .006, .2 + .5 * q, (0, -1, 0))
        yol_damga(al, np.stack([e[0] + 0 * q, e[1] - .16 * q, e[2] - .24 * q], 1), .05 * (1 - q) + .006, .2 + .5 * q, (0, -1, 0))
    T.parca('kuyruk', 6, Sk, ((-.6, -1.6, -.8), (.6, .3, .4)), .012, .01, kuyruk, dongu=True, adapt=.2, pay=.03, boya=BK)
    C = .6
    T.parca('cik', 6, C, ((-2.0, -2.0, -.3), (2.0, 2.0, 2.8)), .03, .025, lambda al, t: _patla(al, ss(0, C * .4, t), ss(C * .4, C, t), R=1.8, n=18, kal=.1, seed=206, gr=1.4, yon=(0, 0, 1.0)), adapt=.3, pay=.04, boya=BP)
    T.bitir()


if __name__ == '__main__':
    calistir(globals())
