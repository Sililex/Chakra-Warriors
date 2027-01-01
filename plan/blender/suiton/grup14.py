"""Suiton grup 14: Jōki Bōi, Iryō Suiton Mizukurage, Kakuremino, Mizu Arare, Taihōdan.
Birim metre, ileri = +Y, yukarı = +Z. blender -b --python grup14.py -- [id]   (kaynak: suiton.mp4 Jōki Bōi 10:27, 13:22; Mizukurage 10:46;
Kakuremino 6:35; Amearare 2:29)"""
import sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from su_akisi import *

BK = dict(akis=0, eksen=(0, 0, 1), sik=(1.0, .4, 1.4, 0), yat=(0, 0, 0, 0), dil_boy=.01, katman=0)
BF = dict(akis=0, eksen=(0, 1, 0), sik=(1.6, .35, 4.0, 0), yat=(0, 0, 0, 0), dil_boy=.03, katman=0)
BP = dict(akis=1, eksen=(0, 0, 0), sik=(1.4, .5, 1.4, .3), yat=(0, 0, 0, 0), dil_boy=.02, katman=0)
fr = lambda x: x - np.floor(x)


def _sicrama(al, R, u, son, n=16, h=.5, kal=.07):
    for i in range(n):
        a = i * TP / n + .2 * fr(i * .618); w = np.linspace(0, 1, 5); rr = R * (.3 + .7 * u)
        hh = h * (.6 + .4 * fr(i * .37)) * np.sin(np.pi * min(1, u * 1.1))
        yol_damga(al, np.stack([np.cos(a) * (rr + w * .3), np.sin(a) * (rr + w * .3), w * hh], 1), (kal * (1 - w) + .015) * (1 - .6 * son), .5 + .5 * w, (np.cos(a), np.sin(a), 2))


def _birikinti(al, R, f=0., halka=3, isi=.15):
    """yere serilmiş yassı su: kenarı köpüklü, üstünde halka halka dalga"""
    for i in range(int(18 * R) + 6):
        a = i * TP / (int(18 * R) + 6)
        for q in np.linspace(0, 1, max(3, int(R * 5))):
            r = R * q; z = .02 + .02 * np.sin(r * 9 - f * halka)
            al.damga(np.array([np.cos(a) * r, np.sin(a) * r, z]), .09 + .03 * (1 - q), isi + .7 * (q > .9) + .4 * (np.sin(r * 9 - f * halka) > .8), .5, (0, 0, 0))


# ================================================================ Jōki Bōi
def _boi(al, t, S, olc=1.0, yur=1.0, buh=.0):
    """Gengetsu'nun buhar adamı: kısa kalın bacaklar, su kabağı gibi iki boğumlu gövde (altı su, üstü buhar), maskeli küçük baş, kısa kollar"""
    f = TP * t / S; o = olc
    for s in (-1, 1):                                                                                          # bacaklar: adım
        st = s * np.sin(f) * .22 * yur
        yol_damga(al, np.stack([np.full(5, s * .36), np.linspace(0, st, 5), np.linspace(.75, 0, 5)], 1) * o, .26 * o, .12, (0, 0, -2))
    b = .05 * np.abs(np.sin(f)) * yur                                                                         # yürürken gövde iner kalkar
    for z, r, isi in ((1.2, .78, .1), (1.62, .44, .18), (2.05, .55, .55), (2.62, .33, .8)):
        al.damga(np.array([0, 0, z + b]) * o, r * o, isi + buh, .5, (0, 0, 1))
    for s in (-1, 1):                                                                                          # kollar
        sw = -s * np.sin(f) * .2 * yur
        yol_damga(al, np.stack([np.linspace(.58, .86, 5) * s, np.linspace(0, .12 + sw, 5), np.linspace(2.0, 1.32, 5) + b], 1) * o, .15 * o, .5, (0, 0, -1))
    for s in (-1, 1):                                                                                          # maske: göz yarıkları koyu oyuk
        al.damga(np.array([s * .11, .3, 2.68 + b]) * o, .055 * o, -.6, .5, (0, 1, 0))
    yol_damga(al, np.stack([np.linspace(-.12, .12, 5), np.full(5, .31), 2.52 + b + .03 * np.cos(np.linspace(-1.4, 1.4, 5))], 1) * o, .03 * o, -.6, (0, 1, 0))
    for i in range(7):                                                                                         # tepede kabaran buhar
        a = i * TP / 7 + f * .3
        al.damga(np.array([np.cos(a) * .2, np.sin(a) * .2, 2.92 + .08 * np.sin(f * 2 + i) + b]) * o, (.13 + .04 * np.sin(f + i)) * o, .95, .5, (0, 0, 2))


def j_joki_boi():
    """Jōki Bōi (Hōzuki Gengetsu): su + yağdan yapılmış buhar adamı. 'olus' birikintiden yükselir; 'yuru' rakibe yürür (döngü);
    'patla' içindeki su buharlaşıp dikenli beyaz buhar patlaması olur; 'buzul' patlamadan sonra eski boyuna büzülür (yeniden patlamaya hazır)."""
    T = Teknik('joki_boi')
    O = .9
    def olus(al, t):
        u = ss(0, O * .85, t)
        _birikinti(al, 1.4 * (1 - .5 * u), f=TP * t / O)
        if u > .02:
            _boi(al, 0, .6, olc=.15 + .85 * u, yur=0)
    T.parca('olus', 10, O, ((-1.6, -1.6, -.3), (1.6, 1.6, 3.4)), .045, .04, olus, adapt=.3, pay=.08, boya=BK)
    S = .6
    T.parca('yuru', 8, S, ((-1.3, -1.0, -.3), (1.3, 1.0, 3.4)), .045, .04, lambda al, t: _boi(al, t, S), dongu=True, adapt=.3, pay=.08, boya=BK)
    P = .8
    rng = np.random.default_rng(14)
    DK = [rng.normal(size=3) * (1, 1, .7) + (0, 0, .25) for _ in range(34)]
    def patla(al, t):
        u = ss(0, P * .35, t); son = ss(P * .4, P, t)
        al.damga(np.array([0, 0, 1.5]), 1.6 * u * (1 - .7 * son) + .2, .7, .5, (0, 0, 0))
        for i, d in enumerate(DK):                                                                            # sivri buhar dilleri (kaynaktaki beyaz diken)
            d = d / np.linalg.norm(d); w = np.linspace(0, 1, 7); L = (2.2 + 1.4 * fr(i * .61)) * u
            yol_damga(al, np.array([0, 0, 1.5]) + np.outer(w * L, d), (.34 * (1 - w) ** 1.6 + .02) * (1 - .8 * son), .6 + .4 * w, d * 5)
    T.parca('patla', 10, P, ((-4.2, -4.2, -1.8), (4.2, 4.2, 5.4)), .07, .06, patla, adapt=.35, pay=.06, boya=BP)
    B = .7
    def buzul(al, t):
        u = ss(0, B, t)
        _boi(al, 0, .6, olc=1.35 - .35 * u, yur=0, buh=.25 * (1 - u))
    T.parca('buzul', 8, B, ((-1.8, -1.4, -.3), (1.8, 1.4, 4.2)), .05, .045, buzul, adapt=.3, pay=.08, boya=BK)
    T.bitir()


# ================================================================ Mizukurage
def j_iryo_suiton_mizukurage():
    """Iryō Suiton: Mizukurage (Kiri ninjası): göğse yapışan su denizanası; çanın üstünde dört yapraklı açık desen, kenardan sarkan
    ince dokunaçlar yarayı sarar. 'olus' avuçtan çıkıp büyür; 'kurage' atan çan (döngü); 'dagil' iyileştirme bitince suya çözülür."""
    T = Teknik('iryo_suiton_mizukurage')
    def kurage(al, t, S=1.0, o=1.0):
        f = TP * t / S; p = 1 + .08 * np.sin(f)
        R = .34 * o * p; H = .26 * o / p
        for i in range(22):
            a = i * TP / 22
            for k in range(5):
                q = k / 4.; th = q * np.pi / 2
                r = np.cos(th) * R; z = np.sin(th) * H
                al.damga(np.array([np.cos(a) * r, np.sin(a) * r, z]), .07 * o, .15 + .5 * (k == 0), .5, (0, 0, 0))
        for j in range(4):                                                                                    # dört yapraklı desen (Kiri işareti gibi)
            a0 = j * TP / 4 + np.pi / 4; w = np.linspace(0, 1, 6)
            P3 = np.stack([np.cos(a0) * R * .55 * np.sin(w * np.pi) + np.cos(a0) * R * .1, np.sin(a0) * R * .55 * np.sin(w * np.pi) + np.sin(a0) * R * .1, H * .98 + 0 * w], 1)
            yol_damga(al, P3, .03 * o, .95, (0, 0, 0))
        for i in range(10):                                                                                   # dokunaçlar
            a = i * TP / 10 + .2; w = np.linspace(0, 1, 9)
            P3 = np.stack([np.cos(a) * R * (.9 - .2 * w) + .04 * np.sin(w * 6 + f + i), np.sin(a) * R * (.9 - .2 * w) + .04 * np.cos(w * 5 + f + i), -w * .6 * o * (.8 + .4 * fr(i * .37))], 1)
            yol_damga(al, P3, .022 * o * (1 - .5 * w) + .006, .35 + .4 * w, (0, 0, -1))
    T.parca('olus', 8, .5, ((-.5, -.5, -.8), (.5, .5, .4)), .012, .01, lambda al, t: kurage(al, 0, o=.15 + .85 * ss(0, .45, t)), adapt=.25, pay=.04, boya=BP)
    T.parca('kurage', 10, 1.0, ((-.5, -.5, -.8), (.5, .5, .4)), .012, .01, kurage, dongu=True, adapt=.25, pay=.04, boya=BP)
    D = .45
    def dagil(al, t):
        u = ss(0, D, t)
        for i in range(14):
            a = i * TP / 14; w = np.linspace(0, 1, 4)
            yol_damga(al, np.stack([np.cos(a) * (.2 + .5 * u) * (.5 + w), np.sin(a) * (.2 + .5 * u) * (.5 + w), .1 - u * u * .5 - w * .1], 1), .05 * (1 - u) + .01, .4 + .5 * w, (np.cos(a), np.sin(a), -1))
    T.parca('dagil', 7, D, ((-1, -1, -.8), (1, 1, .4)), .015, .012, dagil, adapt=.3, pay=.03, boya=BP)
    T.bitir()


# ================================================================ Kakuremino
def j_suiton_kakuremino():
    """Suiton: Kakuremino (su saklanma): yapan suya çözülüp birikintiye karışır, birikintinin içinde durur; çıkarken birikinti
    fışkırıp sıçrayışla saldırır. 'erime' gövde boyu su sütunu birikintiye çöker; 'birikinti' içinde saklandığı halkalı su (döngü);
    'cik' birikintiden fışkıran sütun ve taç sıçrama."""
    T = Teknik('suiton_kakuremino')
    E = .6
    def erime(al, t):
        u = ss(0, E, t)
        H = 1.7 * (1 - u)
        for k in range(9):
            q = k / 8.
            al.damga(np.array([.03 * np.sin(k * 2 + u * 8), 0, q * H]), (.28 - .06 * q) * (1 + .6 * u), .1 + .7 * (q > .85), .5, (0, 0, -3))
        _birikinti(al, .4 + .8 * u, f=TP * t / E)
    T.parca('erime', 9, E, ((-1.4, -1.4, -.3), (1.4, 1.4, 2.0)), .03, .025, erime, adapt=.3, pay=.06, boya=BK)
    S = 1.2
    T.parca('birikinti', 8, S, ((-1.4, -1.4, -.2), (1.4, 1.4, .3)), .025, .02, lambda al, t: _birikinti(al, 1.2, f=TP * t / S), dongu=True, adapt=.3, pay=.06, boya=BK)
    C = .7
    def cik(al, t):
        u = ss(0, C * .45, t); son = ss(C * .45, C, t)
        _birikinti(al, 1.2 * (1 - son), f=TP * t / C)
        for k in range(10):
            q = k / 9.
            al.damga(np.array([0, 0, q * 2.6 * u]), (.32 - .14 * q) * (1 - .7 * son) + .02, .2 + .7 * (q > .8), .5, (0, 0, 5))
        _sicrama(al, 1.2, u, son, n=18, h=.9, kal=.08)
    T.parca('cik', 10, C, ((-2, -2, -.3), (2, 2, 3.2)), .035, .03, cik, adapt=.3, pay=.06, boya=BP)
    T.bitir()


# ================================================================ Mizu Arare
def j_suiton_mizu_arare():
    """Mizu Arare (Amearare): birleşik avuçlardan dolu gibi seri, damla biçimli küçük su mermileri. 'mermi' damla (döngü);
    'carp' küçük sıçrama."""
    T = Teknik('suiton_mizu_arare')
    S = .2
    def mermi(al, t):
        f = TP * t / S; w = np.linspace(0, 1, 10)
        yol_damga(al, np.stack([.015 * np.sin(w * 8 + f) * w, -w * .5, .015 * np.cos(w * 6 + f) * w], 1), .09 * (1 - w) ** 1.4 + .01, .2 + .7 * w, (0, -8, 0))
        al.damga(np.array([0, .03, 0]), .095, .15, .5, (0, 8, 0))
    T.parca('mermi', 5, S, ((-.18, -.62, -.18), (.18, .18, .18)), .008, .006, mermi, dongu=True, adapt=.3, pay=.03, boya=BF)
    C = .3
    rng = np.random.default_rng(141)
    CD = [rng.normal(size=3) for _ in range(10)]
    def carp(al, t):
        u = ss(0, C * .5, t); son = ss(C * .45, C, t)
        al.damga(np.zeros(3), .12 * (1 - u) + .02, .5, .5, (0, 0, 0))
        for d in CD:
            d = d / np.linalg.norm(d); w = np.linspace(0, 1, 4)
            yol_damga(al, np.outer(.08 + w * (.15 + .35 * u), d) - np.outer(w ** 2 * son * .2, [0, 0, 1]), (.03 * (1 - w) + .007) * (1 - .6 * son), .4 + .6 * w, d * 4)
    T.parca('carp', 6, C, ((-.7, -.7, -.6), (.7, .7, .7)), .012, .01, carp, adapt=.35, pay=.03, boya=BP)
    T.bitir()


# ================================================================ Taihōdan
def j_suiton_taihodan():
    """Taihōdan (Isaribi, Amachi): ağızdan atılan iri basınçlı su topu; yüzeyinde dönen sarmal köpük bantları, arkasında kısa kuyruk.
    'top' döngü; 'carp' çarptığı yerde halka dalga + taç sıçrama; yerde ıslaklık izi."""
    T = Teknik('suiton_taihodan')
    S = .3
    def top(al, t):
        f = TP * t / S; R = .62
        for i in range(26):
            a = i * TP / 26
            for k in range(7):
                th = -np.pi / 2 + np.pi * (k + .5) / 7
                p = np.array([np.cos(a) * np.cos(th), np.sin(th), np.sin(a) * np.cos(th)]) * R
                band = np.sin(a * 3 + th * 2 + f) > .55                                                       # dönen sarmal köpük bandı
                al.damga(p, .16, .15 + .75 * band, .5, (0, -3, 0))
        w = np.linspace(0, 1, 10)
        yol_damga(al, np.stack([.06 * np.sin(w * 7 + f) * w, -R - w * 1.1, .06 * np.cos(w * 5 + f) * w], 1), .3 * (1 - w) ** 1.3 + .03, .3 + .6 * w, (0, -8, 0))
    T.parca('top', 6, S, ((-.95, -2.0, -.95), (.95, .95, .95)), .025, .02, top, dongu=True, adapt=.3, pay=.04, boya=BF)
    C = .6
    def carp(al, t):
        u = ss(0, C * .5, t); son = ss(C * .45, C, t)
        al.damga(np.array([0, 0, .4]), .7 * (1 - u) + .05, .5, .5, (0, 0, 0))
        _sicrama(al, 2.2, u, son, n=22, h=1.6, kal=.14)
        for i in range(40):                                                                                   # dışa açılan halka dalga
            a = i * TP / 40; r = .6 + 2.4 * u
            al.damga(np.array([np.cos(a) * r, np.sin(a) * r, .08]), .14 * (1 - son) + .02, .8, .5, (np.cos(a), np.sin(a), 0))
    T.parca('carp', 10, C, ((-3.4, -3.4, -.3), (3.4, 3.4, 2.4)), .045, .04, carp, adapt=.35, pay=.05, boya=BP)
    T.iz(lambda x, y, r, a, g: ss(.85, .4, r + .2 * g(5, 3)))
    T.bitir()


if __name__ == '__main__':
    calistir(globals())
