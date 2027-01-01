"""Suiton grup 22 — Suien klanı (Takigakure, kutsal yeşim su) I: Suihonryū, Midori Uzu, Mikazuki Suijin, Wakimizu Hashira, Kiyome no Ike.
Birim metre, ileri = +Y, yukarı = +Z. blender -b --python grup22.py -- [id]
Kaynak: kullanıcının klan sayfası (Desktop/image.png, 2026-12-14): yeşim yeşili su; eski oyun kodu (suien_fx.gd) ölçüleri:
Suihonryū 10 m genişliğinde 5 m dalga + sırtta su ejderi; Midori Uzu 10 m girdap; Mikazuki 3 m hilal; Wakimizu 10 m sütun; Kiyome 5.5 m havuz."""
import sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from su_akisi import *
from grup21 import _sicrama, _patla, _halka, _ejder_bas, BK, BF, BP

fr = lambda x: x - np.floor(x)


# ================================================================ Suihonryū
def j_suien_suihonryu():
    """'dalga' öne (+Y) koşan 10 m genişliğinde, 5 m'lik kıvrık dalga; sırtından açık ağızlı su ejderi yükselir (döngü);
    'cok' dalga sonunda çöker (geniş sel sıçraması); iz: ıslak yeşil şerit."""
    T = Teknik('suien_suihonryu')
    S = .6
    def dalga(al, t):
        f = TP * t / S
        K = dalga_kesit(14, kivrim=1.0)
        for i in range(60):
            u = i / 59.; x = (u - .5) * 10.4
            hk = np.sin(np.pi * u) ** .6 * (1 + .06 * np.sin(u * 17 + f))
            for q, (y, z) in enumerate(K):
                v = q / (len(K) - 1.)
                al.damga(np.array([x, y * 1.8 * hk, z * 3.3 * hk]), .3 - .1 * v, .08 + .85 * (v > .72) + .2 * (np.sin(u * 30 - f * 2 + v * 6) > .85), .5, (0, 4, 1))
        for i in range(18):                                                                               # sırt köpük dilleri öne kıvrılır
            u = (i + .5) / 18; x = (u - .5) * 10; hk = np.sin(np.pi * u) ** .6; w = np.linspace(0, 1, 6)
            yol_damga(al, np.stack([x + 0 * w, (1.0 + 1.3 * w) * hk, (4.2 + .8 * np.sin(np.pi * w * .8) - 1.4 * w ** 2) * hk + .1 * np.sin(f + i)], 1), .14 * (1 - w) + .03, .7 + .3 * w, (0, 3, -1))
        for sx in (-1, 1):                                                                                # yanlarda sel
            for i in range(6):
                w = np.linspace(0, 1, 5); a = .3 + i * .18
                yol_damga(al, np.stack([sx * (5.2 + 1.8 * w), -.5 + np.cos(a) * w * 1.5, .3 + 1.2 * np.sin(np.pi * w) * (1 - i * .1)], 1), .12 * (1 - w) + .03, .6 + .4 * w, (sx * 2, 1, 1))
        _ejder_bas(_AlKaydir(al, (0, 1.4, 4.9)), f, 1.25)                                                # sırttan öne uzanan ejder başı
    T.parca('dalga', 10, S, ((-7.2, -3.0, -.4), (7.2, 5.2, 7.6)), .06, .05, dalga, dongu=True, adapt=.35, pay=.12, boya=BF)
    C = .8
    def cok(al, t):
        u = ss(0, C * .45, t); son = ss(C * .5, C, t)
        for k in range(5):
            al2 = _AlKaydir(al, np.array([(k - 2) * 2.3, 0, 0]))
            _sicrama(al2, 2.2, u, son, n=14, h=2.6, kal=.18)
        _patla(al, u, son, R=4.5, n=26, kal=.2, seed=221, gr=2.4, yon=(0, .6, 1.2))
    T.parca('cok', 8, C, ((-8.5, -6.0, -.3), (8.5, 7.5, 6.0)), .07, .06, cok, adapt=.35, pay=.07, boya=BP)
    T.iz(lambda x, y, r, a, g: ss(.92, .6, abs(x) * 1.6 + .12 * g(5, 3)))
    T.bitir()


class _AlKaydir:
    """damga / murekkep çağrılarını sabit bir ötelemeyle aktarır (ejder başı dalganın sırtında)"""
    def __init__(s, al, o): s.al, s.o = al, np.array(o, float)
    def damga(s, p, *a, **k): return s.al.damga(np.asarray(p, float) + s.o, *a, **k)
    def murekkep(s, P, *a, **k): return s.al.murekkep(np.asarray(P, float) + s.o, *a, **k)
    def __getattr__(s, n): return getattr(s.al, n)


# ================================================================ Midori Uzu
def j_suien_midori_uzu():
    """'girdap' 10 m yeşil girdap (döngü): zeminde içe kıvrılan dört kol, dış kenarda 4.5 m dönen su duvarı, ortada 7 m burgulu
    iç sütun; 'serpinti' duvarın tepesinden teğet savrulan su."""
    T = Teknik('suien_midori_uzu')
    S = 1.0
    R = 10.
    def girdap(al, t):
        f = TP * t / S
        for k in range(4):                                                                                # zeminde içe kıvrılan kollar
            w = np.linspace(0, 1, 40); r = R * (1 - w * .92); a = k * TP / 4 - f * .5 + w * 4.2
            yol_damga(al, np.stack([np.cos(a) * r, np.sin(a) * r, .08 + 0 * w], 1), .55 * (1 - w * .6), .1 + .85 * (np.sin(w * 30 - f * 3) > .7), (0, 0, 0))
        for i in range(16):                                                                               # dış kıyı: yatık kıvrılan dalga dilleri
            a0 = i * TP / 16 - f * .25; w = np.linspace(0, 1, 14)
            a = a0 + w * 1.6; r = R * (.98 - .22 * w ** 1.5)
            yol_damga(al, np.stack([np.cos(a) * r, np.sin(a) * r, 2.6 * np.sin(np.pi * w * .8) * (1 + .1 * np.sin(i * 1.7 + f))], 1), .32 * (1 - .7 * w) + .04, .08 + .9 * (w > .7), (-np.sin(a0) * 3, np.cos(a0) * 3, 2))
        for i in range(7):                                                                                # iç burgu: ortada dönen ince sarmal
            a0 = i * TP / 7 - f * .5; w = np.linspace(0, 1, 22)
            a = a0 + w * 4.0; r = 3.6 * (1 - .7 * w)
            yol_damga(al, np.stack([np.cos(a) * r, np.sin(a) * r, 6.0 * w], 1), .26 * (1 - .6 * w) + .03, .1 + .85 * (np.sin(w * 12 + i) > .7), (-np.sin(a0) * 3, np.cos(a0) * 3, 3))
    T.parca('girdap', 10, S, ((-11.2, -11.2, -.4), (11.2, 11.2, 8.2)), .16, .14, girdap, dongu=True, adapt=.35, pay=.15, boya=BF)
    P = .8
    def serpinti(al, t):
        u = ss(0, P * .5, t); son = ss(P * .4, P, t)
        rng = np.random.default_rng(222)
        for _ in range(10):
            w = np.linspace(0, 1, 6); s = rng.uniform(-.5, .5)
            yol_damga(al, np.stack([s + w * 0, w * 3.0 * u, w * 1.2 * u - w ** 2 * son * 2.0], 1), (.14 * (1 - w) + .03) * (1 - .6 * son), .4 + .6 * w, (0, 4, 0))
    T.parca('serpinti', 5, P, ((-1.0, -.4, -2.4), (1.0, 3.6, 1.6)), .03, .025, serpinti, adapt=.3, pay=.03, boya=BP)
    T.bitir()


# ================================================================ Mikazuki Suijin
def j_suien_mikazuki_suijin():
    """'hilal' yatay, öne (+Y) bombeli 3 m su hilali; uçları incelir, arka kenarından su lifleri kopar (döngü); 'dagil' çarpınca dağılır."""
    T = Teknik('suien_mikazuki_suijin')
    S = .3
    def hilal(al, t):
        f = TP * t / S
        for i in range(60):
            u = i / 59.; a = (u - .5) * 2.4
            kal = .22 * np.sin(np.pi * u) ** .8 + .02
            p = np.array([np.sin(a) * 1.6, np.cos(a) * 1.6 - 1.3, 0])
            for s in np.linspace(-1, 1, 4):
                q = p + np.array([np.sin(a), np.cos(a), 0]) * s * kal * 1.4
                al.damga(q, kal * .6 + .02, .1 + .85 * (s > .5) + .3 * (np.sin(u * 24 - f * 2) > .8), .5, (0, 6, 0))
        for i in range(10):                                                                                # arka kenardan kopan lifler
            u = (i + .5) / 10; a = (u - .5) * 2.2; w = np.linspace(0, 1, 5)
            p = np.array([np.sin(a) * 1.4, np.cos(a) * 1.4 - 1.3, 0])
            yol_damga(al, np.stack([p[0] * (1 + .05 * w), p[1] - w * (.7 + .3 * fr(i * .37 + t / S)), 0 * w], 1), .06 * (1 - w) + .015, .5 + .5 * w, (0, -3, 0))
    T.parca('hilal', 6, S, ((-1.9, -1.6, -.4), (1.9, .7, .4)), .02, .016, hilal, dongu=True, adapt=.3, pay=.03, boya=BF)
    D = .6
    T.parca('dagil', 6, D, ((-2.2, -2.2, -2.2), (2.2, 2.2, 2.0)), .03, .025, lambda al, t: _patla(al, ss(0, D * .4, t), ss(D * .4, D, t), R=1.6, n=20, kal=.1, seed=223, gr=1.4, yon=(0, -1, .3)), adapt=.3, pay=.03, boya=BP)
    T.bitir()


# ================================================================ Wakimizu Hashira
def j_suien_wakimizu_hashira():
    """'halka' fışkırmadan önce zeminde açılan köpük halkası (uyarı, 0.4 sn); 'sutun' yerden 10 m fışkıran, tepesinden taşan yeşim su
    sütunu (0.14 sn çıkar, 0.45 sn durur, 0.35 sn çöker)."""
    T = Teknik('suien_wakimizu_hashira')
    H = .4
    def halka(al, t):
        u = ss(0, H, t)
        _halka(al, .6 + 2.6 * u, ss(H * .7, H, t) * .5, z=.06, n=36, kal=.12)
        for i in range(8):
            a = i * TP / 8 + .3; w = np.linspace(0, 1, 3)
            yol_damga(al, np.stack([np.cos(a) * .3 * w, np.sin(a) * .3 * w, w * .5 * u], 1), .05, .8, (0, 0, 2))
    T.parca('halka', 4, H, ((-3.6, -3.6, -.3), (3.6, 3.6, .8)), .03, .025, halka, adapt=.3, pay=.03, boya=BP)
    Su = .94
    def sutun(al, t):
        f = TP * t / .3
        cik = ss(0, .14, t); cok = ss(.59, Su, t)
        Hh = 10.0 * cik * (1 - cok * .97) + .1
        r0 = 1.0 * (1 + .4 * cok)
        n = int(max(4, Hh / .3))
        for j in range(n):
            v = j / (n - 1.); z = Hh * v
            rr = r0 * (1 - .35 * v) * (1 + .07 * np.sin(v * 20 - f))
            for i in range(12):
                a = i * TP / 12 + v * 4 - f * .4
                al.damga(np.array([np.cos(a) * rr, np.sin(a) * rr, z]), .3, .08 + .85 * (np.sin(a * 2 - v * 14 + f) > .8), .5, (0, 0, 6))
        for i in range(14):                                                                                # tepeden taşan su
            a = i * TP / 14 + .2; w = np.linspace(0, 1, 7); rr = r0 * .65
            yol_damga(al, np.stack([np.cos(a) * (rr + w * 1.8), np.sin(a) * (rr + w * 1.8), Hh + 1.0 * np.sin(np.pi * w * .7) - w ** 2 * 2.6 * (.5 + cok)], 1), (.16 * (1 - w) + .04) * (1 - .5 * cok), .6 + .4 * w, (np.cos(a), np.sin(a), -2))
        _sicrama(al, 1.8, cik, cok, n=12, h=1.2, kal=.14)
    T.parca('sutun', 8, Su, ((-3.2, -3.2, -.3), (3.2, 3.2, 11.6)), .06, .05, sutun, adapt=.35, pay=.06, boya=BF)
    T.bitir()


# ================================================================ Kiyome no Ike
def j_suien_kiyome_no_ike():
    """'havuz' 5.5 m kutsal havuz: yayılan halka dalgaları, kıyıda dönen alçak su seti, dipten yükselen kabarcıklar (döngü);
    'pinar' ortada 3.9 m yükselip taşan ince pınar (döngü)."""
    T = Teknik('suien_kiyome_no_ike')
    S = 2.0; R = 5.5
    def havuz(al, t):
        f = TP * t / S
        for x in np.arange(-R, R + .01, .42):
            for y in np.arange(-R, R + .01, .42):
                r = np.hypot(x, y)
                if r > R: continue
                k = np.sin(r * 2.2 - f * 2) * .5 + .5
                al.damga(np.array([x, y, .02 + .03 * k]), .32, .05 + .6 * (k > .9), .5, (0, 0, 0))
        for i in range(56):                                                                                # kıyı seti
            a = i * TP / 56 + f * .1
            al.damga(np.array([np.cos(a) * R, np.sin(a) * R, .18 + .08 * np.sin(a * 5 + f)]), .24, .8 * (i % 3 == 0) + .1, .5, (-np.sin(a), np.cos(a), 0))
        rng = np.random.default_rng(224)
        for _ in range(14):                                                                                # kabarcık
            p = rng.uniform(-R * .7, R * .7, 2); q = fr(rng.uniform() + t / S)
            al.damga(np.array([p[0], p[1], .1 + q * 1.4]), .07 * (1 - q) + .02, .95, .5, (0, 0, 2))
    T.parca('havuz', 8, S, ((-6.2, -6.2, -.3), (6.2, 6.2, 1.8)), .09, .08, havuz, dongu=True, adapt=.25, pay=.08, boya=BK)
    Sp = .5
    def pinar(al, t):
        f = TP * t / Sp
        for j in range(16):
            v = j / 15.; z = 3.9 * v; rr = .32 * (1 - .4 * v) * (1 + .1 * np.sin(v * 12 - f))
            for i in range(8):
                a = i * TP / 8 + v * 3 - f * .3
                al.damga(np.array([np.cos(a) * rr, np.sin(a) * rr, z]), .12, .1 + .85 * (np.sin(a * 2 - v * 10 + f) > .75), .5, (0, 0, 4))
        for i in range(10):
            a = i * TP / 10 + f * .1; w = np.linspace(0, 1, 7)
            yol_damga(al, np.stack([np.cos(a) * (.2 + w * 1.2), np.sin(a) * (.2 + w * 1.2), 3.9 + .4 * np.sin(np.pi * w * .6) - w ** 2 * 3.6], 1), .07 * (1 - w) + .025, .6 + .4 * w, (np.cos(a), np.sin(a), -2))
    T.parca('pinar', 6, Sp, ((-1.8, -1.8, -.2), (1.8, 1.8, 4.6)), .025, .02, pinar, dongu=True, adapt=.3, pay=.03, boya=BF)
    T.bitir()


if __name__ == '__main__':
    calistir(globals())
