"""Suiton grup 17: Gōsuikyaku, Mujin Meisai, Mizu Tatsumaki, Dekisui Suihō, Suika Bakusō.
Birim metre, ileri = +Y, yukarı = +Z. blender -b --python grup17.py -- [id]
Kaynak: Narutopedia + anime — Gōsuikyaku (Suigetsu): su bacaklara pompalanır, kaslar şişer, tek tekmede su konisi;
Mujin Meisai: yapanın bedenini ince bir su zarı kaplar, ışığı kırıp görünmez eder; Mizu Tatsumaki: yapanın çevresinde dönen
su hortumu, dışa yıkılır; Dekisui Suihō (Suigetsu): koldan kopan su boncukları başa akıp kese olur, içinde kaçan kabarcıklar;
Suika Bakusō: beden suya erir, yerde akan göl olur, hedefin altında kubbe gibi kabarıp patlar."""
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


# ================================================================ Gōsuikyaku
def j_suiton_gosuikyaku_no_jutsu():
    """'boncuk' gövdeden (z 0.9-1.5) bacaklara süzülen su boncukları (merkez yer); 'damla' şişkin baldırlardan damlayan su (döngü);
    'itki' sıçrarken ayağın arkasına (-Y) fışkıran su; 'koni' tekmenin önüne (+Y) açılan su konisi."""
    T = Teknik('suiton_gosuikyaku_no_jutsu')
    B = .3
    rng = np.random.default_rng(171)
    BN = [(rng.uniform(-.3, .3), rng.uniform(-.25, .25), rng.uniform(.9, 1.5), .18 if k % 2 == 0 else -.18, rng.uniform(0, .25)) for k in range(12)]
    def boncuk(al, t):
        u = ss(0, B, t)
        for x0, y0, z0, fx, gec in BN:
            q = np.clip((t - gec * .4) / (B * .7), 0, 1); q = q * q
            if q >= 1: continue
            p = np.array([x0 + (fx - x0) * q, y0 * (1 - q), z0 + (.35 - z0) * q])
            yol_damga(al, np.stack([p, p + (0, 0, .12)]), .06, .2, (0, 0, -3))
        _halka(al, .2 + 1.1 * ss(B * .7, B, t), ss(B * .8, B, t), n=24, kal=.06)
    T.parca('boncuk', 6, B, ((-1.5, -1.5, -.3), (1.5, 1.5, 1.8)), .015, .012, boncuk, adapt=.3, pay=.03, boya=BK)
    D = .5
    def damla(al, t):
        for k, (x, ph) in enumerate([(.18, 0), (-.18, .5), (.2, .25), (-.16, .75)]):
            q = fr(t / D + ph); w = np.linspace(0, 1, 3)
            yol_damga(al, np.stack([x + 0 * w, .05 + 0 * w, .55 - q * .55 - w * .08], 1), .03 * (1 - w) + .01, .2, (0, 0, -3))
    T.parca('damla', 4, D, ((-.4, -.3, -.2), (.4, .3, .7)), .01, .008, damla, dongu=True, adapt=.3, pay=.02, boya=BK)
    I = .5
    T.parca('itki', 7, I, ((-2.2, -3.4, -.3), (2.2, 1.0, 2.6)), .035, .03, lambda al, t: [_patla(al, ss(0, I * .4, t), ss(I * .4, I, t), R=2.4, n=20, kal=.1, seed=172, gr=1.0, yon=(0, -2.2, 1.2)),
            _halka(al, .3 + 2.0 * ss(0, I, t), ss(I * .5, I, t), n=32, kal=.1)], adapt=.35, pay=.04, boya=BP)
    K = .4
    def koni(al, t):
        u = ss(0, K * .5, t); son = ss(K * .4, K, t)
        for i in range(30):
            a = i * TP / 30
            w = np.linspace(0, 1, 7); rr = w * (.3 + 1.3 * u)
            yol_damga(al, np.stack([np.cos(a) * rr, w * (.4 + 2.2 * u), np.sin(a) * rr], 1), (.09 * (1 - w) + .02) * (1 - .6 * son), .15 + .8 * (w > .7), (np.cos(a), 4, np.sin(a)))
        _patla(al, u, son, R=1.6, n=14, kal=.07, seed=173, yon=(0, 2.5, 0))
    T.parca('koni', 7, K, ((-2.0, -.5, -2.0), (2.0, 3.6, 2.0)), .03, .025, koni, adapt=.35, pay=.04, boya=BP)
    T.bitir()


# ================================================================ Mujin Meisai
def _zar(al, u, f, kalk=0.):
    """bedeni saran ince su zarı: başın üstünden (z 2.0) ayaklara inen, yer yer ışık kıran kesik şeritli kabuk"""
    for j in range(22):
        v = j / 21.; z = 2.0 - 2.0 * v
        if v > u: continue
        rr = (.2 + .22 * np.sin(np.pi * min(1, v * 1.3)) + .06 * (v > .45)) * (1 + .3 * kalk)
        for i in range(20):
            a = i * TP / 20
            serit = np.sin(a * 3 + z * 6 + f) > .5
            if not serit and (i + j) % 2: continue                                                            # açık örgü: içi görünür
            al.damga(np.array([np.cos(a) * rr, np.sin(a) * rr * .8, z + kalk * .3 * np.sin(a * 2 + f)]), .05, .1 + .85 * serit, .5, (0, 0, -2))


def j_mujin_meisai():
    """'ort' su zarı baştan ayağa iner ve kaplar; 'sil' zar ışıkla birlikte yukarı dağılır (görünmez olunca); 'cik' yeniden belirirken zar düşer."""
    T = Teknik('mujin_meisai')
    O = .5
    T.parca('ort', 6, O, ((-.9, -.9, -.3), (.9, .9, 2.4)), .015, .012, lambda al, t: _zar(al, ss(0, O, t), TP * t / O), adapt=.3, pay=.03, boya=BK)
    S = .5
    def sil(al, t):
        u = ss(0, S, t)
        if u < .9:
            _zar(al, 1, TP * t / S, kalk=u * 2)
        rng = np.random.default_rng(174)
        for _ in range(26):
            p = rng.uniform((-.5, -.4, 0), (.5, .4, 2.0)); w = np.linspace(0, 1, 3)
            yol_damga(al, np.stack([p[0] * (1 + u) + 0 * w, p[1] * (1 + u) + 0 * w, p[2] + u * 1.2 + w * .1], 1), .025 * (1 - u) + .006, .9, (0, 0, 3))
    T.parca('sil', 6, S, ((-1.2, -1.2, -.3), (1.2, 1.2, 3.6)), .015, .012, sil, adapt=.3, pay=.03, boya=BK)
    C = .45
    def cik(al, t):
        u = ss(0, C, t)
        _zar(al, 1 - u, TP * t / C)
        _halka(al, .3 + 1.2 * u, ss(C * .6, C, t), n=24, kal=.06)
    T.parca('cik', 6, C, ((-1.7, -1.7, -.3), (1.7, 1.7, 2.4)), .015, .012, cik, adapt=.3, pay=.03, boya=BK)
    T.bitir()


# ================================================================ Mizu Tatsumaki
def _girdap(al, f, R=2.6, H=5.0, u=1.):
    """yapanın çevresinde dönen su sütunu: dipte geniş, yukarı daralan; içe kıvrık köpük bantları, tepeden savrulan dil"""
    for j in range(24):
        v = j / 23.; z = H * v * u
        rr = R * (1 - .35 * v) * (1 + .06 * np.sin(v * 12 + f))
        for i in range(28):
            a = i * TP / 28 + f * 1.4 + v * 3
            band = np.sin(a * 3 - v * 9 + f * 2) > .55
            al.damga(np.array([np.cos(a) * rr, np.sin(a) * rr, z]), .3, .1 + .8 * band, .5, (-np.sin(a) * 5, np.cos(a) * 5, 1.5))
    for i in range(12):
        a = i * TP / 12 + f * 1.4; w = np.linspace(0, 1, 6)
        yol_damga(al, np.stack([np.cos(a + w * .8) * R * .65 * (1 + .5 * w), np.sin(a + w * .8) * R * .65 * (1 + .5 * w), H * u + w * .8 - w * w * 1.2], 1), .12 * (1 - w) + .03, .6 + .4 * w, (-np.sin(a), np.cos(a), 1))
    for i in range(20):
        a = i * TP / 20 + f; w = np.linspace(0, 1, 5)
        yol_damga(al, np.stack([np.cos(a) * (R + w * .6), np.sin(a) * (R + w * .6), w * .9 * (1 - w) * 2], 1), .12 * (1 - w) + .03, .6 + .4 * w, (-np.sin(a), np.cos(a), 2))


def j_mizu_tatsumaki():
    """'kalk' ayak dibinden kabarıp hortum olur; 'girdap' (döngü, merkez yer); 'sek' dışarıdan çarpan atış seker; 'yikil' sütun dışa yıkılır."""
    T = Teknik('mizu_tatsumaki')
    K0 = .4
    T.parca('kalk', 8, K0, ((-3.8, -3.8, -.3), (3.8, 3.8, 6.4)), .06, .05, lambda al, t: _girdap(al, TP * t / .5, u=ss(0, K0, t) * .95 + .05), adapt=.3, pay=.06, boya=BF)
    S = .5
    T.parca('girdap', 8, S, ((-3.8, -3.8, -.3), (3.8, 3.8, 6.4)), .06, .05, lambda al, t: _girdap(al, TP * t / S), dongu=True, adapt=.3, pay=.06, boya=BF)
    Y = .35
    T.parca('sek', 5, Y, ((-1.2, -1.2, -1.2), (1.2, 1.2, 1.2)), .02, .016, lambda al, t: _patla(al, ss(0, Y * .5, t), ss(Y * .4, Y, t), R=.8, n=10, kal=.06, seed=175), adapt=.35, pay=.03, boya=BP)
    C = .6
    def yikil(al, t):
        u = ss(0, C * .55, t); son = ss(C * .5, C, t)
        if u < .97:
            _girdap(al, TP * t / S, R=2.6 * (1 + .7 * u), H=5.0 * (1 - u))
        _sicrama(al, 3.6, u, son, n=26, h=2.2, kal=.18)
        _halka(al, 2.0 + 6.0 * ss(0, C, t), son, kal=.16, n=48)
    T.parca('yikil', 9, C, ((-8.4, -8.4, -.3), (8.4, 8.4, 6.4)), .08, .07, yikil, adapt=.35, pay=.07, boya=BP)
    T.iz(lambda x, y, r, a, g: ss(.9, .5, r + .15 * g(5, 3)))
    T.bitir()


# ================================================================ Dekisui Suihō
def j_dekisui_suiho_no_jutsu():
    """'ucus' koldan kopmuş boncuk dizisi (döngü; baş +Y'de, 1 m kuyruk); 'kese' başı saran yumru su kesesi (döngü, merkez baş);
    'kabarcik' keseden kaçan hava kabarcıkları (döngü); 'patla' kese patlar, su omuzlardan yere dökülür."""
    T = Teknik('dekisui_suiho_no_jutsu')
    U = .2
    def ucus(al, t):
        f = TP * t / U
        for b in range(7):
            w = b / 6.
            al.damga(np.array([.05 * np.sin(f + b), -w * 1.1, .05 * np.cos(f + b * .7)]), .16 - .07 * w, .15 + .6 * (b == 0), .5, (0, 4, 0))
    T.parca('ucus', 4, U, ((-.4, -1.4, -.4), (.4, .4, .4)), .012, .01, ucus, dongu=True, adapt=.3, pay=.02, boya=BK)
    S = .8
    def kese(al, t):
        f = TP * t / S
        for i in range(24):
            a = i * TP / 24
            for k in range(9):
                th = -np.pi / 2 + np.pi * (k + .5) / 9
                r = .42 * (1 + .1 * np.sin(a * 3 + f) + .08 * np.sin(th * 4 - f))
                al.damga(np.array([np.cos(a) * np.cos(th) * r, np.sin(a) * np.cos(th) * r, np.sin(th) * r * 1.1 - .05]), .07, .05 + .8 * (np.sin(a * 2 + th * 3 + f) > .75), .5, (-np.sin(a), np.cos(a), 0))
    T.parca('kese', 6, S, ((-.7, -.7, -.7), (.7, .7, .7)), .015, .012, kese, dongu=True, adapt=.25, pay=.03, boya=BK)
    Kb = .5
    def kabarcik(al, t):
        rng = np.random.default_rng(176)
        for _ in range(6):
            p = rng.uniform((-.12, -.05, -.15), (.12, .15, .05)); ph = rng.uniform(0, 1); q = fr(t / Kb + ph)
            al.damga(np.array([p[0], p[1], p[2] + q * .45]), .035 + .02 * fr(ph * 7), .95, .5, (0, 0, 1))
    T.parca('kabarcik', 4, Kb, ((-.3, -.3, -.3), (.3, .3, .5)), .008, .006, kabarcik, dongu=True, adapt=.25, pay=.02, boya=BK)
    P = .5
    def patla(al, t):
        u = ss(0, P * .4, t); son = ss(P * .5, P, t)
        _patla(al, u, son, R=.7, n=16, kal=.06, seed=177, gr=1.4)
        for i in range(16):                                                                                   # omuzlardan dökülen su
            a = i * TP / 16; w = np.linspace(0, 1, 6)
            yol_damga(al, np.stack([np.cos(a) * (.35 + .15 * w), np.sin(a) * (.35 + .15 * w), -w * 1.6 * u], 1), .05 * (1 - son) + .01, .2 + .6 * w, (0, 0, -4))
        _halka(al, .3 + 1.2 * u, son, z=-1.55, n=24, kal=.07)
    T.parca('patla', 6, P, ((-1.8, -1.8, -1.8), (1.8, 1.8, 1.0)), .02, .016, patla, adapt=.3, pay=.03, boya=BP)
    T.bitir()


# ================================================================ Suika Bakusō
def j_suiton_suika_bakuso_no_jutsu():
    """'eri' beden boyu su yere çöker (0.3 sn); 'gol' ileri (+Y) akan, önü kabarık yayvan göl (döngü); 'kubbe' hedefin altında
    kabaran su kubbesi (0.3 sn); 'patla' merkez fışkırma + dışa uçan iri kütleler + yana eğik altı fışkırma."""
    T = Teknik('suiton_suika_bakuso_no_jutsu')
    E = .3
    def eri(al, t):
        u = ss(0, E, t)
        for j in range(14):
            v = j / 13.
            for i in range(14):
                a = i * TP / 14
                rr = (.22 + .1 * np.sin(np.pi * v)) * (1 + 3 * u * u * (1 - v))
                al.damga(np.array([np.cos(a) * rr, np.sin(a) * rr * .7, max(.04, 1.8 * v * (1 - u))]), .1, .1 + .7 * (np.sin(a * 2 + v * 8) > .7), .5, (0, 0, -4))
        _sicrama(al, 1.0, u, ss(E * .6, E, t), n=12, h=.4, kal=.06)
    T.parca('eri', 6, E, ((-1.4, -1.4, -.3), (1.4, 1.4, 2.0)), .02, .016, eri, adapt=.3, pay=.03, boya=BK)
    S = .4
    def gol(al, t):
        f = TP * t / S
        for i in range(30):
            a = i * TP / 30
            for q in np.linspace(.1, 1, 6):
                x = np.cos(a) * 1.0 * q; y = np.sin(a) * 1.4 * q
                on = max(0, np.sin(a)) * q
                al.damga(np.array([x, y, .04 + .22 * on ** 2 + .03 * np.sin(q * 9 - f)]), .1, .1 + .8 * (q > .9) + .5 * (np.sin(q * 12 - f + a) > .8), .5, (0, 3, 0))
        for i in range(8):
            a = -1.0 + 2.0 * i / 7; w = np.linspace(0, 1, 4)
            yol_damga(al, np.stack([np.sin(a) * (1.0 + .3 * w), np.cos(a) * (1.4 + .5 * w), .25 + w * .4 * (1 - w) * 2], 1), .05 * (1 - w) + .015, .8, (0, 3, 1))
    T.parca('gol', 6, S, ((-1.6, -1.8, -.3), (1.6, 2.2, .8)), .025, .02, gol, dongu=True, adapt=.3, pay=.03, boya=BF)
    K = .3
    def kubbe(al, t):
        u = ss(0, K, t)
        for i in range(30):
            a = i * TP / 30
            for k in range(8):
                th = np.pi / 2 * (k + .5) / 8
                al.damga(np.array([np.cos(a) * np.cos(th) * 2.4, np.sin(a) * np.cos(th) * 2.4, np.sin(th) * 1.2 * (.05 + .95 * u)]), .2, .1 + .8 * (np.sin(a * 4 + th * 6 + t * 30) > .75), .5, (0, 0, 2))
    T.parca('kubbe', 6, K, ((-2.8, -2.8, -.3), (2.8, 2.8, 1.6)), .04, .035, kubbe, adapt=.3, pay=.04, boya=BK)
    P = .8
    def patla(al, t):
        u = ss(0, P * .4, t); son = ss(P * .5, P, t)
        w = np.linspace(0, 1, 20)                                                                             # merkez fışkırma
        for k in range(6):
            a = k * TP / 6
            yol_damga(al, np.stack([np.cos(a) * .4 * w, np.sin(a) * .4 * w, w * 7 * u - w * w * son * 3], 1), (.5 * (1 - w) + .08) * (1 - .5 * son), .1 + .8 * (w > .8), (0, 0, 6))
        for k in range(6):                                                                                    # yana eğik altı fışkırma
            a = k * TP / 6 + .5
            yol_damga(al, np.stack([np.cos(a) * 3.2 * w * u, np.sin(a) * 3.2 * w * u, w * 3.5 * u - w * w * (2 * son + 1.5 * u)], 1), (.3 * (1 - w) + .05) * (1 - .5 * son), .2 + .7 * (w > .75), (np.cos(a) * 3, np.sin(a) * 3, 3))
        _patla(al, u, son, R=5.0, n=26, kal=.3, seed=178, gr=3.0, yon=(0, 0, .6))
        _halka(al, 2.0 + 7.0 * ss(0, P, t), son, kal=.2, n=56)
    T.parca('patla', 10, P, ((-9.4, -9.4, -.3), (9.4, 9.4, 8.5)), .1, .09, patla, adapt=.35, pay=.08, boya=BP)
    T.iz(lambda x, y, r, a, g: ss(.9, .5, r + .15 * g(5, 3)))
    T.bitir()


if __name__ == '__main__':
    calistir(globals())
