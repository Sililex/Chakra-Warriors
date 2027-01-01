"""Suiton grup 13 - Kisame'nin köpekbalıkları ve su mermileri: Suirō Sameodori, Suikō Sandan, Hoshigaki Same, Mizu Shuriken, Suisandan.
Birim metre, ileri = +Y, yukarı = +Z. blender -b --python grup13.py -- [id...]   (kaynak: suiton.mp4 Suikōdan 6:12, Senshokukō 12:20, Goshokuzame 5:42)"""
import sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from su_akisi import *
from kopekbaligi import Kopekbaligi

BK = dict(akis=0, eksen=(0, 0, 1), sik=(1.0, .4, 1.4, 0), yat=(0, 0, 0, 0), dil_boy=.01, katman=0)
BF = dict(akis=0, eksen=(0, 1, 0), sik=(1.6, .35, 4.0, 0), yat=(0, 0, 0, 0), dil_boy=.03, katman=0)
BP = dict(akis=1, eksen=(0, 0, 0), sik=(1.4, .5, 1.4, .3), yat=(0, 0, 0, 0), dil_boy=.02, katman=0)
fr = lambda x: x - np.floor(x)


def _sicrama(al, R, u, son, n=16, h=.5, kal=.07):
    """yere / suya çarpan şeyin taç sıçraması"""
    for i in range(n):
        a = i * TP / n + .2 * fr(i * .618); w = np.linspace(0, 1, 5); rr = R * (.3 + .7 * u)
        hh = h * (.6 + .4 * fr(i * .37)) * np.sin(np.pi * min(1, u * 1.1))
        yol_damga(al, np.stack([np.cos(a) * (rr + w * .3), np.sin(a) * (rr + w * .3), w * hh], 1), (kal * (1 - w) + .015) * (1 - .6 * son), .5 + .5 * w, (np.cos(a), np.sin(a), 2))


# ================================================================ Suirō Sameodori
def j_suiro_sameodori_no_jutsu():
    """Suirō Sameodori (Kisame, Samehada ile birleşmiş): yapanın çevresinde yerden yükselen su, rakibi de içine alan dev bir su küresine
    döner; yapan içinde köpekbalığı gibi yüzer, rakip suda ağırlaşır ve tekniğini yoğuramaz. 'yuksel' yerden kabaran su duvarı
    küreyi kapatır; 'kure' dev su küresi (yüzeyi dalgalı, döngü); 'dagil' küre çöküp dışa taşar."""
    T = Teknik('suiro_sameodori_no_jutsu')
    R = 9.0
    Y = 1.2
    def yuksel(al, t):
        u = ss(0, Y, t); n = 70
        for i in range(n):
            a = i * TP / n
            for k in range(6):
                q = k / 5.; tet = -np.pi / 2 + np.pi * q * u                                                  # alttan üste kapanan küre kabuğu
                if tet > np.pi / 2 * u + .01: continue
                p = np.array([np.cos(a) * np.cos(tet) * R, np.sin(a) * np.cos(tet) * R, R + np.sin(tet) * R])
                al.damga(p, .9, .9 * (k == 5) + .1, .5, (0, 0, 4))
    T.parca('yuksel', 12, Y, ((-R - 1.5, -R - 1.5, -.5), (R + 1.5, R + 1.5, 2 * R + 1.5)), .22, .2, yuksel, adapt=.4, pay=.06, boya=BK)
    K = 3.0
    def kure(al, t):
        f = TP * t / K; n = 380
        for i in range(n):
            z = 1 - 2 * (i + .5) / n; r = np.sqrt(1 - z * z); a = i * GA
            d = np.array([np.cos(a) * r, np.sin(a) * r, z]); rr = R * (1 + .025 * np.sin(a * 4 + f) * np.cos(z * 5 - f))
            al.damga(np.array([0, 0, R]) + d * rr, .85, .2 + .7 * (np.sin(a * 6 + z * 9 + f * 2) > .85), .5, (0, 0, 0))
    T.parca('kure', 10, K, ((-R - 1.5, -R - 1.5, -1.5), (R + 1.5, R + 1.5, 2 * R + 1.5)), .22, .2, kure, dongu=True, adapt=.4, pay=.06, boya=BK)
    D = 1.0
    rng = np.random.default_rng(101)
    DP = [(rng.uniform(0, TP), rng.uniform(-1, 1)) for _ in range(220)]
    def dagil(al, t):
        u = ss(0, D, t)
        for a, z in DP:
            r = np.sqrt(1 - z * z); d = np.array([np.cos(a) * r, np.sin(a) * r, z])
            p = np.array([0, 0, R]) + d * R * (1 + .5 * u); p[2] = max(.1, p[2] - 2 * R * u * u)
            al.damga(p, .8 * (1 - .5 * u), .5, .5, (0, 0, -6))
        _sicrama(al, R * 1.6, u, ss(D * .6, D, t), n=24, h=2.0, kal=.25)
    T.parca('dagil', 10, D, ((-2 * R, -2 * R, -.5), (2 * R, 2 * R, 2 * R + 2)), .3, .26, dagil, adapt=.4, pay=.08, boya=BK)
    S = .5; Ln = 2.4
    def balik(al, t):                                                                                         # kürede yüzen köpekbalığı (Kisame'nin sürüsü)
        f = TP * t / S; K = Kopekbaligi(Ln, f, .12 + .1 * (np.sin(f) * .5 + .5), sallan=.07, en=.1, sirt=.24, kal=.04, v=(0, -3, 0))
        K.govde(al, isi=.12, burun_kopuk=.6)
        K.disler(al, boy=.04, n=8, sira=1)
    T.parca('balik', 8, S, ((-1.2, -2.4, -.8), (1.2, 1.6, 1.2)), .03, .022, balik, dongu=True, adapt=.2, pay=.2, boya=BF)
    T.bitir()


# ================================================================ Suikō Sandan
def j_suiton_suikosandan_no_jutsu():
    """Suikō Sandan: beş su köpekbalığı yerin içinde yüzer gibi ilerler (yalnız sırt yüzgeci ve arkasındaki yarık iz görünür), hedefe
    varınca yerden fırlayıp tepesine dalar. 'yuzgec' toprağı yaran sırt yüzgeci + iki yana savrulan iz (döngü); 'atla' yerden fırlayan,
    ağzı açık köpekbalığı yay çizip iner, düştüğü yerde taç."""
    T = Teknik('suiton_suikosandan_no_jutsu')
    S = .4
    def yuzgec(al, t):
        f = TP * t / S
        A, B, C = np.array([0, .5, 0]), np.array([0, -.4, 0]), np.array([0, -.1, .9])
        for i in range(10):
            for j in range(10 - i):
                a, b = i / 9., j / 9.; p = A + (B - A) * a + (C - A) * b; al.damga(p, .07 * (1 - b * .6), .1 + .6 * b, .5, (0, 0, 0))
        for sd in (-1, 1):                                                                                    # iki yana savrulan iz dilleri
            for k in range(6):
                ph = fr(t / S + k / 6.); w = np.linspace(0, 1, 5)
                P3 = np.stack([sd * (.15 + ph * .9 + w * .2), -.2 - ph * 2.2 + 0 * w, w * .45 * np.sin(np.pi * ph)], 1)
                yol_damga(al, P3, .06 * (1 - w) * (1 - ph) + .015, .5 + .5 * w, (sd * 2, -3, 2))
    T.parca('yuzgec', 8, S, ((-1.6, -3.0, -.3), (1.6, .9, 1.2)), .03, .025, yuzgec, dongu=True, adapt=.35, pay=.04, boya=BF)
    J = .7; Ln = 2.6
    def atla(al, t):
        u = ss(0, J, t); f = TP * t / .4
        y = -2.0 + 4.0 * u; z = 3.2 * np.sin(np.pi * u)
        K = Kopekbaligi(Ln, f, .35 + .2 * np.sin(np.pi * u), sallan=.07, en=.1, sirt=.22, kal=.04, v=(0, -3, 0))
        th = np.arctan2(3.2 * np.pi * np.cos(np.pi * u), 4.0)
        Rx = np.array([[1, 0, 0], [0, np.cos(th), -np.sin(th)], [0, np.sin(th), np.cos(th)]])
        class Al2:
            def damga(s2, p, r, isi, sd, v, *a, **k): al.damga(Rx @ np.asarray(p) + np.array([0, y, z]), r, isi, sd, v, *a, **k)
            def murekkep(s2, P, r, *a, **k): al.murekkep((Rx @ np.asarray(P).T).T + np.array([0, y, z]), r, *a, **k)
        K.govde(Al2(), isi=.12, burun_kopuk=.8)
        K.disler(Al2(), boy=.04, n=8, sira=1)
        _sicrama(al, 1.0, ss(0, .25, t), ss(.2, .45, t), n=12, h=.8)
    T.parca('atla', 12, J, ((-2.2, -4.0, -.5), (2.2, 4.4, 5.2)), .04, .03, atla, adapt=.25, pay=.2, boya=BF)
    T.bitir()


# ================================================================ Hoshigaki Same
def j_hoshigaki_same():
    """Hoshigaki Same (Senshokukō / Goshokuzame ailesi): avını kovalayan küçük su köpekbalığı sürüsü; balıklar birbirinin çevresinde
    kıvrılarak ilerler. 'suru' altı küçük köpekbalığı (döngü, oyunda mermi gövdesi); 'isir' hedefte çevreden dalıp ısırır, suya çözülür."""
    T = Teknik('hoshigaki_same')
    S = .6; Ln = 1.3
    def suru(al, t):
        f = TP * t / S
        for i in range(6):
            a = i * TP / 6 + f * .5; o = np.array([np.cos(a) * .7, .3 * np.sin(a * 2), np.sin(a) * .5 + .7])
            K = Kopekbaligi(Ln, f + i, .1, sallan=.08, en=.1, sirt=.22, kal=.03, v=(0, -3, 0))
            class Al2:
                def damga(s2, p, r, isi, sd, v, *a2, **k): al.damga(np.asarray(p) + o, r, isi, sd, v, *a2, **k)
                def murekkep(s2, P, r, *a2, **k): al.murekkep(np.asarray(P) + o, r, *a2, **k)
            K.govde(Al2(), isi=.15, burun_kopuk=.7)
    T.parca('suru', 8, S, ((-1.4, -1.6, -.2), (1.4, 1.6, 1.8)), .025, .02, suru, dongu=True, adapt=.25, pay=.15, boya=BF)
    I = .5
    def isir(al, t):
        u = ss(0, I * .5, t); son = ss(I * .45, I, t)
        for i in range(10):
            a = i * TP / 10; w = np.linspace(0, 1, 6); R = 1.4 * (1 - u) + .2
            P3 = np.stack([np.cos(a + w) * R * (1 - .6 * w), np.sin(a + w) * R * (1 - .6 * w), .9 + .3 * np.sin(w * 3)], 1)
            yol_damga(al, P3, (.12 * (1 - w) + .03) * (1 - son), .3 + .6 * w, (0, 0, 0))
        if son > 0: _sicrama(al, 1.1, son, ss(I * .8, I, t), n=12, h=.6)
    T.parca('isir', 8, I, ((-2, -2, -.3), (2, 2, 1.9)), .03, .025, isir, adapt=.35, pay=.04, boya=BP)
    T.bitir()


# ================================================================ Mizu Shuriken
def j_suiton_mizu_shuriken():
    """Mizu Shuriken: avuçta dönen dört kollu su shurikeni (kollar geriye kıvrık, ortası açık halka), uçarken kolların ucundan damla saçar.
    'shuriken' dönen su shurikeni (döngü); 'carp' değdiği yerde yassı yarık sıçrama."""
    T = Teknik('suiton_mizu_shuriken')
    S = .15
    def shuriken(al, t):
        f = TP * t / S
        for k in range(4):
            w = np.linspace(0, 1, 14); a = f + k * TP / 4 + w * .9
            R = .12 + .45 * w
            yol_damga(al, np.stack([np.cos(a) * R, np.sin(a) * R, 0 * w], 1), .07 * (1 - w) + .012, .2 + .7 * w, (0, 0, 0))
        a = np.linspace(0, TP, 25); yol_damga(al, np.stack([np.cos(a) * .12, np.sin(a) * .12, 0 * a], 1), .035, .9, (0, 0, 0))
    T.parca('shuriken', 6, S, ((-.7, -.7, -.15), (.7, .7, .15)), .012, .01, shuriken, dongu=True, adapt=.3, pay=.03, boya=BK)
    C = .35
    def carp(al, t):
        u = ss(0, C * .6, t); son = ss(C * .5, C, t)
        for i in range(12):
            a = (i - 5.5) * .22; w = np.linspace(0, 1, 5); d = np.array([np.sin(a), -np.cos(a) * .3, .6 + .3 * fr(i * .37)]); d /= np.linalg.norm(d)
            yol_damga(al, np.outer(w * (.4 + .7 * u), d) - np.outer(w ** 2 * son * .4, [0, 0, 1]), (.05 * (1 - w) + .01) * (1 - .6 * son), .4 + .6 * w, d * 4)
    T.parca('carp', 7, C, ((-1.3, -1.3, -.6), (1.3, 1.3, 1.4)), .02, .016, carp, adapt=.35, pay=.03, boya=BP)
    T.bitir()


# ================================================================ Suisandan
def j_suiton_suisandan():
    """Suisandan: ağızdan yelpaze gibi yayılan beş su mermisi; her biri arkasında kısa köpüklü kuyruk bırakan sıkı su topağı.
    'mermi' sivri burunlu su mermisi + kuyruk (döngü); 'carp' değdiği yerde yuvarlak patlama sıçraması."""
    T = Teknik('suiton_suisandan')
    S = .2
    def mermi(al, t):
        f = TP * t / S; w = np.linspace(0, 1, 16)
        yol_damga(al, np.stack([.03 * np.sin(w * 8 + f) * w, -w * 1.2, .03 * np.cos(w * 6 + f) * w], 1), .2 * (1 - w) ** 1.3 + .02, .2 + .7 * w, (0, -8, 0))
        al.damga(np.array([0, .08, 0]), .21, .1, .5, (0, 8, 0))
    T.parca('mermi', 5, S, ((-.35, -1.4, -.35), (.35, .4, .35)), .015, .012, mermi, dongu=True, adapt=.3, pay=.03, boya=BF)
    C = .4
    rng = np.random.default_rng(111)
    CD = [rng.normal(size=3) for _ in range(18)]
    def carp(al, t):
        u = ss(0, C * .5, t); son = ss(C * .45, C, t)
        al.damga(np.zeros(3), .3 * (1 - u) + .05, .5, .5, (0, 0, 0))
        for d in CD:
            d = d / np.linalg.norm(d); w = np.linspace(0, 1, 5)
            yol_damga(al, np.outer(.2 + w * (.4 + .8 * u), d) - np.outer(w ** 2 * son * .5, [0, 0, 1]), (.06 * (1 - w) + .012) * (1 - .6 * son), .4 + .6 * w, d * 4)
    T.parca('carp', 8, C, ((-1.6, -1.6, -1.4), (1.6, 1.6, 1.6)), .025, .02, carp, adapt=.35, pay=.03, boya=BP)
    T.bitir()


if __name__ == '__main__':
    calistir(globals())
