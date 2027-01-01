"""Suiton grup 2 - Suidanha, Mizurappa, Suigadan, Daikōdan, Bakusui Shōha. Birim metre, ileri = +Y, yukarı = +Z.
blender -b --python grup2.py -- [id...]   (kaynak kareleri: _tmp/vs/s_suidanha, s_mizurappa, s_mizurappa2, s_suigadan, s_daikodan, s_bakusui; suiton.mp4)"""
import sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from su_akisi import *
from kopekbaligi import Kopekbaligi


def halka_n(R, ara): return max(6, int(TP * R / ara))


# ================================================================ Suidanha
def j_suiton_suidanha():
    """Suidanha (suiton.mp4 13:51-13:58, Tobirama): ağızdan çıkan iğne incesi, dümdüz basınçlı su jeti; boyunca ince kabuk,
    uzak ucunda kopup savrulan köpük tutamları; jet savrulup önündeki ağaçları biçer."""
    T = Teknik('suiton_suidanha')
    S = .3; L = 20.
    def jet(al, t):
        f = TP * t / S; w = np.linspace(0, 1, 160); y = L * w
        p = np.stack([.012 * np.sin(y * 3 - f), y, .012 * np.cos(y * 2.7 - f)], 1)
        yol_damga(al, p, .045 + .035 * w + .012 * np.sin(y * 5 - f * 2) ** 2, .05 + .25 * ss(.7, 1, w), (0, 30, 0))
        for i in range(140):                                                                                 # kabuk: çekirdeğe yapışık, uca doğru kabaran damlacık halkası
            u = (i + .5) / 140; yy = L * u; a = i * GA + f; rr = .05 + .22 * u ** 1.6 * (.6 + .4 * np.sin(i * 1.7 + f))
            al.damga(np.array([np.cos(a) * rr, yy, np.sin(a) * rr]), .03 + .045 * u, .3 + .55 * u ** 2, .5, (np.cos(a) * 2, 30, np.sin(a) * 2))
    T.parca('jet', 6, S, ((-.7, -.3, -.7), (.7, L + .4, .7)), .035, .022, jet, dongu=True, adapt=.45, pay=.12,
            boya=dict(akis=0, eksen=(0, 1, 0), sik=(1.2, .25, 6, 0), yat=(0, 0, 0, 0), dil_boy=.01, katman=0))
    def uc(al, t):                                                                                            # jetin ucu: kopan köpük tutamları + uçta sıçrayan diller
        f = TP * t / S
        for k in range(12):
            y0 = L - 7 + 7 * ((k * .618) % 1); a = k * 2.4 + f * .3; d = np.array([np.cos(a), .25, np.sin(a) * .7 + .3])
            w = np.linspace(0, 1, 8); q = (y0 - (L - 7)) / 7
            pts = np.array([0, y0, 0]) + np.outer(w, d * (.5 + 1.1 * q)) + np.outer(w ** 2, [0, -.8, .25])
            yol_damga(al, pts, (.06 + .07 * q) * (1 - .6 * w) + .015 * np.sin(w * 9 + f), .25 + .5 * w ** 2, d * 3)
        for i in range(10):
            a = i * GA + f * .5; d = np.array([np.cos(a) * .9, .6, np.sin(a) * .9]); w = np.linspace(0, 1, 7)
            yol_damga(al, np.array([0, L, 0]) + np.outer(w, d * (.4 + .5 * ((i * .37) % 1))), .05 * (1 - w) + .012, .3 + .5 * w, d * 6)
    T.parca('uc', 6, S, ((-2.2, L - 7.5, -2.2), (2.2, L + 1.6, 2.4)), .06, .04, uc, dongu=True, adapt=.45, pay=.2,
            boya=dict(akis=0, eksen=(0, 1, 0), sik=(1.2, .5, 2, 0), yat=(0, 0, 0, 0), dil_boy=.02, katman=0))
    A = .25
    def agiz(al, t):                                                                                          # ağızdan çıkış: kısa, sivri bir patlama halkası
        on = ss(0, .1, t); ar = ss(.08, A, t)
        for i in range(14):
            a = i * TP / 14; d = np.array([np.cos(a) * .45, 1, np.sin(a) * .45]); w = np.linspace(ar, on, 5)
            yol_damga(al, np.outer(w * .7, d), .035 * (1 - w) + .012, .3 + .5 * w, d * 5)
    T.parca('agiz', 6, A, ((-.7, -.2, -.7), (.7, 1.2, .7)), .03, .02, agiz, adapt=.4, pay=.12,
            boya=dict(akis=0, eksen=(0, 1, 0), sik=(2, .8, 5, 0), yat=(0, 0, 0, 0), dil_boy=.01, katman=0))
    T.damla(.11, .0, 5, .7)
    T.iz(lambda x, y, r, a, g: ss(.22, .06, abs(x) + .05 * (g(6, 3) - .5)) * ss(1., .8, abs(y)) * (.6 + .4 * ss(.3, .7, g(14, 8, .2, 1))))
    T.bitir()


# ================================================================ Mizurappa
def j_suiton_mizurappa():
    """Mizurappa (suiton.mp4 5:00-5:08 Raging Waves, 12:59-13:08 Water Trumpet): ağızdan çıkan su, önde açılan, kenarları testere dişi
    gibi sivri, parlak turkuaz bir borazan akıntısı; yere vurduğu yerde sivri turkuaz taç ve halka halka yayılan su."""
    T = Teknik('suiton_mizurappa')
    S = .35; LB = 8.
    def boru(al, t):                                                                                          # ağızdan (0,0,0) +Y boyunca 8 m; uçta 2.6 m enli yassı yelpaze
        f = TP * t / S
        for y in np.arange(0, LB + .01, .14):
            u = y / LB; en = .12 + 2.6 * u ** 1.5; kal = .14 + .42 * u; n = max(1, int(en / .16))
            for j in range(n + 1):
                x = (j / n * 2 - 1) * en * (.5 + .5 * np.sin(np.pi * .5)) if n else 0; e = abs(x) / max(en, .01)
                al.damga(np.array([x, y, .06 * np.sin(y * 2 - f + x)]), kal * (1 - .45 * e ** 2) + .04, .1 + .5 * e ** 3, .5, (x * 3, 18, 0))
        for i in range(36):                                                                                   # iki yanda geriye yatık testere dişleri
            u = .15 + .85 * ((i * .618) % 1); y = u * LB; en = .12 + 2.6 * u ** 1.5; s = 1 if i % 2 else -1
            w = np.linspace(0, 1, 6); Lc = (.5 + 1.4 * u) * (.6 + .4 * np.sin(i * 2.1 + f) ** 2)
            pts = np.stack([s * (en + Lc * w), y - Lc * .8 * w, .25 * np.sin(i) * w], 1)
            yol_damga(al, pts, (.18 + .16 * u) * (1 - w) + .02, .3 + .7 * w, (s * 6, 12, 0))
    T.parca('boru', 8, S, ((-4.6, -.3, -.8), (4.6, LB + .6, .8)), .06, .04, boru, dongu=True, adapt=.45, pay=.2,
            boya=dict(akis=0, eksen=(0, 1, 0), sik=(.9, .3, 3.0, 0), yat=(0, 0, 0, 0), dil_boy=.02, katman=0))
    TS = .45
    def tepe(al, t):                                                                                          # yere vurduğu yer: öne yatık sivri turkuaz taç (en 7 m)
        f = TP * t / TS
        for i in range(48):
            a = i * TP / 48 + .05 * np.sin(i * 3); R = 1.5 + .4 * np.sin(i * 1.7)
            on = .5 + .5 * max(0, np.sin(a))                                                                  # önde (+Y) uzun, arkada kısa
            Hh = (1.0 + 1.6 * ((i * .618) % 1)) * (.55 + .45 * on) * (.85 + .15 * np.sin(f + i))
            w = np.linspace(0, 1, 7); d = np.array([np.cos(a) * .45, np.sin(a) * .45 + .35, 1])
            pts = np.array([np.cos(a) * R, np.sin(a) * R, 0]) + np.outer(w * Hh, d)
            yol_damga(al, pts, (.26 - .23 * w) * (.7 + .3 * on), .15 + .9 * w ** 1.5, d * 8)
        for i in range(halka_n(1.9, .3)):                                                                     # dip: kabarık su halkası
            a = i * TP / halka_n(1.9, .3); al.damga(np.array([np.cos(a) * 1.9, np.sin(a) * 1.9 + .3, .2]), .42, .2 + .4 * ss(.6, .9, np.sin(i * 1.3 + f) ** 2), .5, (np.cos(a) * 4, np.sin(a) * 4, 2))
    T.parca('tepe', 10, TS, ((-4.2, -4.2, -.2), (4.2, 5.8, 3.4)), .07, .045, tepe, dongu=True, zemin=0, adapt=.45, pay=.25,
            boya=dict(akis=0, eksen=(0, 0, 1), sik=(1.0, .4, 2.5, 0), yat=(0, 0, 0, 0), dil_boy=.02, katman=0))
    T.damla(.15, .0, 5, .6)
    T.iz(lambda x, y, r, a, g: ss(.95, .7, r + .1 * g(3, 8)) * (.55 + .45 * ss(.25, .05, abs(np.sin(r * 14 + g(4, 2) * 2)))))
    T.bitir()


# ================================================================ Suigadan
def j_suiton_suigadan():
    """Suigadan (suiton.mp4 9:55-10:03, 'su dişleri'): hedefin çevresinde yerde dönen koyu kuyular açılır, her birinden kendi
    ekseninde burgulu, sivri su dişi fırlar; dişler ortada buluşunca yukarı ve aşağı açılan su çiçeği."""
    T = Teknik('suiton_suigadan')
    K = .35
    def kuyu(al, t):                                                                                          # yerde dönen girdap (r 1 m), sonda ortası kabarır
        f = TP * t / K * .6; kab = ss(.2, K, t)
        for k in range(3):
            w = np.linspace(0, 1, 22); a = k * TP / 3 + w * 4.2 - f * 2; R = 1.05 * (1 - w) + .1
            yol_damga(al, np.stack([np.cos(a) * R, np.sin(a) * R, .04 + kab * .6 * w ** 2], 1), .10 + .05 * w, .35 + .65 * (1 - w) ** 2, np.stack([-np.sin(a) * 4, np.cos(a) * 4, 0 * w], 1))
        al.damga(np.array([0, 0, .05 + .2 * kab]), .25 + .35 * kab, .2, .5, (0, 0, 2))
    T.parca('kuyu', 8, K, ((-1.5, -1.5, -.15), (1.5, 1.5, 1.2)), .045, .03, kuyu, zemin=0, adapt=.4, pay=.15,
            boya=dict(akis=0, eksen=(0, 0, 1), sik=(1.4, .5, 2.0, 0), yat=(0, 0, 0, 0), dil_boy=.02, katman=0))
    D = .3; LD = 4.6
    def dis(al, t):                                                                                           # burgulu sivri diş: dip y=0, uç y=LD; üç sarmal sırt
        f = TP * t / D
        w = np.linspace(0, 1, 40)
        yol_damga(al, np.stack([0 * w, w * LD, 0 * w], 1), .30 * (1 - w) ** 1.2 + .015, .05 + .6 * ss(.75, 1, w), (0, 10, 0))
        for k in range(3):
            a = k * TP / 3 + w * 11 + f; R = .30 * (1 - w) ** 1.2 + .015
            yol_damga(al, np.stack([np.cos(a) * R, w * LD, np.sin(a) * R], 1), .085 * (1 - w) + .012, .25 + .75 * ss(.6, 1, w), np.stack([-np.sin(a) * 5, 0 * w + 10, np.cos(a) * 5], 1))
        for i in range(14):                                                                                   # dipten kopan damla izi
            a = i * GA + f; y = -.2 - 1.4 * ((i * .618 + t / D) % 1); rr = .25 + .25 * ((i * .37) % 1)
            al.damga(np.array([np.cos(a) * rr, y, np.sin(a) * rr]), .07 * (1 + y / 2), .6, .5, (0, 6, 0))
    T.parca('dis', 6, D, ((-.7, -1.9, -.7), (.7, LD + .3, .7)), .035, .024, dis, dongu=True, adapt=.45, pay=.12,
            boya=dict(akis=0, eksen=(0, 1, 0), sik=(1.6, .4, 2.0, 0), yat=(0, 0, 0, 0), dil_boy=.01, katman=0))
    C = .8
    def cicek(al, t):                                                                                         # dişlerin buluştuğu yer: yukarı ve aşağı açılan sivri su yaprakları
        on = 1 - np.exp(-t * 8); dus = ss(.35, C, t)
        for i in range(56):
            a = i * GA * 1.0; z = 1 if i % 3 else -1; L = (1.0 + 1.8 * ((i * .618) % 1)) * on; w = np.linspace(0, 1, 8)
            d = np.array([np.cos(a) * .8, np.sin(a) * .8, z * (.6 + .4 * ((i * .37) % 1))])
            pts = np.outer(w * L, d) - np.outer(w ** 2, [0, 0, dus * 1.4])
            yol_damga(al, pts, (.11 - .10 * w) * (1 - .5 * dus) + .01, .2 + .8 * w, d * 7)
        al.damga(np.array([0, 0, 0]), .7 * (1 - on) + .3 * (1 - dus), .3, .5, (0, 0, 0))
    T.parca('cicek', 12, C, ((-3.2, -3.2, -3.0), (3.2, 3.2, 3.2)), .06, .04, cicek, us=1.2, adapt=.45, pay=.2,
            boya=dict(akis=1, eksen=(0, 0, 0), sik=(1.6, .5, 1.6, .3), yat=(0, 0, 0, 0), dil_boy=.02, katman=0))
    T.damla(.13, .0, 5, .6)
    T.iz(lambda x, y, r, a, g: ss(.9, .5, r + .15 * (g(4, 8) - .5)) * (.6 + .4 * ss(.3, .05, abs(np.sin(a * 3 + r * 6)))))
    T.bitir()


# ================================================================ Daikōdan
def j_suiton_daikodan_no_jutsu():
    """Daikōdan (suiton.mp4 14:25-14:35, Kisame): iki yumruğun önünde toplanan su, ağzı ardına kadar açık, sıra sıra dişli dev
    köpekbalığı olur; gövdesi arkada uzun hız çizgili bir sel gibi akar. Hedefe kapanınca dişler birbirine çarpar, su patlar."""
    T = Teknik('suiton_daikodan_no_jutsu')
    G = .35
    def rahim(al, t):                                                                                         # yumrukların önünde (y 2.2, z 1.5) dönen dört kol bir küreye toplanır
        on = ss(0, .22, t); yas = ss(.22, G, t); c = np.array([0, 2.2, 0])
        for k in range(4):
            w = np.linspace(0, 1, 18); a = k * TP / 4 + w * 3 + t * 14; R = 1.9 * (1 - w * on) + .15
            yol_damga(al, c + np.stack([np.cos(a) * R, -1.2 * (1 - w), np.sin(a) * R], 1), .14 + .08 * w, .3 + .3 * w, np.stack([-np.sin(a) * 6, 0 * w + 3, np.cos(a) * 6], 1))
        al.damga(c, (1.4 * on) * (1 - .3 * yas), .1, .5, (0, 0, 0))
        al.damga(c + [0, .6, 0], 1.2 * on * yas, .2, .5, (0, 6, 0))
    T.parca('rahim', 8, G, ((-2.4, -.4, -2.4), (2.4, 4.6, 2.4)), .07, .045, rahim, adapt=.45, pay=.2,
            boya=dict(akis=0, eksen=(0, 1, 0), sik=(1.2, .5, 2.0, 0), yat=(0, 0, 0, 0), dil_boy=.02, katman=0))
    S = .5
    L9 = 9.0
    def sk(t, A=None):                                                                                         # dev köpekbalığı: ağız ardına kadar açık, kuyruk salınır
        f = TP * t / S
        return Kopekbaligi(L9, f, .62 + .08 * np.sin(f) if A is None else A, sallan=.045, en=.11, sirt=.2, v=(0, 14, 0)), f
    def kopek(al, t):
        K, f = sk(t); K.govde(al, isi=.08, burun_kopuk=.9)
        tl = K.P(1.)
        for k in range(10):                                                                                   # arkada hız çizgili su izi: kuyruktan geriye uzanan akıntı telleri
            a = k * GA * 1.3; rr = .3 + 1.3 * np.sqrt((k + .5) / 10); w = np.linspace(0, 1, 14); Lw = 3.5 + 3 * ((k * .618) % 1)
            pts = np.stack([tl[0] * (1 - w) + np.cos(a) * rr * (1 + .6 * w), tl[1] - .4 - Lw * w, tl[2] + np.sin(a) * rr * (1 + .4 * w) + .15 * np.sin(w * 5 - f + k)], 1)
            yol_damga(al, pts, .11 - .08 * w, .1 + .8 * ss(.5, 1, w) * ((k % 3) == 0), (0, 14, 0))
        n0 = K.P(.03)
        for i in range(12):                                                                                   # burun ve çene altından geriye savrulan köpük
            a = -1 + 2 * i / 11; w2 = np.linspace(0, 1, 7); L2 = 1.2 + .7 * ((i * .618) % 1)
            yol_damga(al, np.stack([n0[0] + np.sin(a) * (.4 + L2 * w2), n0[1] - .3 - L2 * 1.6 * w2 - abs(a) * .6, n0[2] - .5 - .4 * w2 + .25 * np.sin(f + i - w2 * 4) * w2], 1), .07 * (1 - w2) + .02, .9 + .3 * w2, (0, -5, 0))
    T.parca('kopek', 8, S, ((-2.9, -11, -2.5), (2.9, 4.9, 3.2)), .06, .04, kopek, dongu=True, adapt=.35, pay=.2,
            boya=dict(akis=0, eksen=(0, 1, 0), sik=(.8, .3, 3.0, 0), yat=(0, 0, 0, 0), dil_boy=.03, katman=0))
    T.parca('dis', 8, S, ((-1.5, 1.2, -2.6), (1.5, 4.8, 1.4)), .03, .02, lambda al, t: sk(t)[0].disler(al, boy=.075, n=11, sira=2), dongu=True, adapt=.3, pay=.08,
            boya=dict(akis=0, eksen=(0, 0, 1), sik=(1, 1, 0, 0), yat=(0, 0, 0, 0), dil_boy=.0, katman=0))
    B = .9
    def isirma(al, t):                                                                                        # çeneler kapanır (0.12 sn), sonra dev su patlaması: dört yana ışınlar + yükselen sütun
        kap = ss(0, .12, t); pat = ss(.12, B, t); on = 1 - np.exp(-max(0, t - .12) * 6)
        if t < .2: sk(0, .62 * (1 - kap))[0].govde(al, isi=.08 + .4 * kap)
        for i in range(110):                                                                                  # her yana ince su ışınları
            a = i * GA; z = ((i + .5) / 110) * 1.4 - .5; d = np.array([np.cos(a) * np.sqrt(1 - z * z), np.sin(a) * np.sqrt(1 - z * z) * .8 + .25, z]); d /= np.linalg.norm(d)
            L = (3.0 + 5.5 * ((i * .37) % 1)) * on; w = np.linspace(0, 1, 9)
            pts = np.array([0, 2.0, 0]) + np.outer(.6 + w * L, d) - np.outer(w ** 2, [0, 0, pat * 3.0])
            yol_damga(al, pts, (.34 - .3 * w) * (1 - .4 * pat) + .02, .1 + .9 * w ** 1.5, d * 9)
        if t >= .12:
            al.damga(np.array([0, 2.0, 0]), 2.4 * (1 - on) + .25, .3, .5, (0, 0, 0))
            for i in range(36):                                                                               # yerde taç: halka boyunca dışa kıvrılarak yükselen su dilleri
                a = i * TP / 36; R = 1.2 + 4.5 * on; w = np.linspace(0, 1, 8); H = (2.2 + 1.2 * ((i * .618) % 1)) * on * (1 - .5 * pat)
                pts = np.stack([np.cos(a) * (R + .8 * w ** 2), 2.0 + np.sin(a) * (R + .8 * w ** 2), -1.55 + H * w], 1)
                yol_damga(al, pts, (.3 - .25 * w) * (1 - .3 * pat) + .02, .2 + .8 * w, (np.cos(a) * 4, np.sin(a) * 4, 3))
    T.parca('isirma', 14, B, ((-10, -7, -6), (10, 12, 9.5)), .13, .085, isirma, us=1.2, adapt=.45, pay=.3,
            boya=dict(akis=1, eksen=(0, 0, 0), sik=(1.0, .4, 1.0, .3), yat=(0, 0, 0, 0), dil_boy=.04, katman=0))
    Y = .4
    def yut(al, t):                                                                                           # yutulan mermi: ağız önünde dönüp içe çekilen su
        on = ss(0, Y, t)
        for k in range(5):
            w = np.linspace(0, 1, 12); a = k * TP / 5 + w * 4 + t * 16; R = 1.0 * (1 - w) * (1 - on) + .1
            yol_damga(al, np.stack([np.cos(a) * R, -w * 1.2 * on, np.sin(a) * R], 1), .12 * (1 - on * .6), .4 + .4 * w, np.stack([-np.sin(a) * 5, 0 * w - 4, np.cos(a) * 5], 1))
    T.parca('yut', 6, Y, ((-1.4, -1.6, -1.4), (1.4, .4, 1.4)), .05, .035, yut, adapt=.4, pay=.15,
            boya=dict(akis=0, eksen=(0, 1, 0), sik=(1.2, .5, 2.0, 0), yat=(0, 0, 0, 0), dil_boy=.02, katman=0))
    T.damla(.18, .0, 5, .55)
    T.iz(lambda x, y, r, a, g: ss(.95, .55, r + .2 * (g(3, 8) - .5)) * (.6 + .4 * ss(.3, .7, g(8, 4))))
    T.bitir()


# ================================================================ Bakusui Shōha
def j_suiton_bakusui_shoha():
    """Bakusui Shōha (suiton.mp4 11:52-12:01, 11:52 Kisame): yanakları şişen yapanın ağzından öne-aşağı kalın bir sel boşalır, düştüğü
    yerde kat kat kabaran bir su dağı olur ve çevreyi göl gibi kaplayan deniz yayılır; deniz kabarıp iner."""
    T = Teknik('suiton_bakusui_shoha')
    SL = 1.15
    def selale(al, t):                                                                                        # ağızdan (0,0,0) düşüş yeri (0, 3.2, -1.6)'ya kalınlaşan sel
        uz = ss(0, .2, t); inc = ss(SL - .3, SL, t); nab = 1 + .1 * np.sin(t * 40)
        w = np.linspace(0, uz, 30)
        p = np.stack([.06 * np.sin(w * 9 - t * 30), 3.2 * w + 1.2 * w * (1 - w), -1.6 * w ** 1.8], 1)
        yol_damga(al, p, ((.26 + 1.05 * w ** 2) * nab * (1 - .85 * inc) + .03), .05 + .25 * w ** 3, (0, 8, -6))
        for i in range(20):                                                                                   # yüzeyden kopan ince tutamlar
            u = ((i * .618) % 1) * uz; c = np.array([.06 * np.sin(u * 9), 3.2 * u + 1.2 * u * (1 - u), -1.6 * u ** 1.8]); a = i * 2.4
            d = np.array([np.cos(a), .4, np.sin(a) * .6 - .3]); ww = np.linspace(0, 1, 5)
            yol_damga(al, c + np.outer(ww * (.4 + .6 * u), d) + np.outer(ww, [0, 0, 0]) * 0, (.08 + .08 * u) * (1 - ww) * (1 - inc), .5 + .5 * ww, d * 4)
    T.parca('selale', 14, SL, ((-1.8, -.4, -2.0), (1.8, 5.4, .5)), .06, .04, selale, zemin=-1.6, adapt=.45, pay=.2,
            boya=dict(akis=0, eksen=(0, 1, -1), sik=(.8, .3, 3.0, 0), yat=(0, 0, 0, 0), dil_boy=.02, katman=0))
    DG = 1.4
    def dag(al, t):                                                                                           # düştüğü yerde kabarıp dışa yayılan alçak su kubbesi; kıyısı sivri köpük taç
        on = ss(0, .6, t); cok = ss(DG - .5, DG, t); f = t * 3
        R = 2.2 + 6.8 * on; H = 3.6 * (1 - .45 * on) * (1 - .75 * cok)
        for rr in np.arange(0, R + .01, .75):
            n = halka_n(max(rr, .4), .8)
            for i in range(n):
                a = i * TP / n + rr * .3; z = H * max(0, 1 - (rr / R) ** 2) ** .7
                al.damga(np.array([np.cos(a) * rr, np.sin(a) * rr, z + .2]), .85, .05 + .25 * ss(.8, 1, rr / R), .5, (np.cos(a) * 6, np.sin(a) * 6, 1 - 3 * cok))
        n = halka_n(R, .4)
        for i in range(n):                                                                                    # kıyıdaki sivri köpük taç: dışa ve yukarı savrulur
            a = i * TP / n + .04 * np.sin(i * 5); L = (.8 + 1.6 * ((i * .618) % 1)) * (.5 + .5 * on) * (1 - .6 * cok); w = np.linspace(0, 1, 6)
            d = np.array([np.cos(a) * .7, np.sin(a) * .7, .7])
            yol_damga(al, np.array([np.cos(a) * R, np.sin(a) * R, .3]) + np.outer(w * L, d), (.28 - .24 * w) + .02, .5 + .7 * w, d * 7)
    T.parca('dag', 16, DG, ((-11.5, -11.5, -.2), (11.5, 11.5, 5.4)), .16, .1, dag, zemin=0, adapt=.5, pay=.3,
            boya=dict(akis=0, eksen=(0, 0, 1), sik=(.7, .3, 3.0, 0), yat=(0, 0, 0, 0), dil_boy=.03, katman=0))
    DN = 2.0; RD = 14.
    def deniz(al, t):                                                                                         # göl gibi deniz (yarıçap 14 m), kabarıp inen uzun dalgalar, kıyısı köpük
        f = TP * t / DN
        for x in np.arange(-RD, RD + .01, .9):
            for y in np.arange(-RD, RD + .01, .9):
                r = np.hypot(x, y)
                if r > RD: continue
                e = ss(RD, RD - 2.5, r); z = (.35 + .25 * np.sin(x * .45 + y * .3 - f) + .15 * np.sin(y * .7 - x * .2 + f * 2)) * e
                al.damga(np.array([x, y, z]), .62 * (.55 + .45 * e), .05 + .5 * ss(.52, .58, z) * e, .5, (0, 0, 0))
        n = halka_n(RD - .6, .55)
        for i in range(n):                                                                                    # kıyı: dışa devrilen sivri köpük kıvrımları
            a = i * TP / n + .05 * np.sin(i * 3.1); L = .9 + .9 * ((i * .618) % 1) * (.7 + .3 * np.sin(f + i)); w = np.linspace(0, 1, 6)
            d = np.array([np.cos(a) * .8, np.sin(a) * .8, .6 - 1.1 * w[-1]])
            pts = np.array([np.cos(a) * (RD - .8), np.sin(a) * (RD - .8), .2]) + np.outer(w * L, [np.cos(a), np.sin(a), 0]) + np.outer(np.sin(np.pi * w) * L * .5, [0, 0, 1])
            yol_damga(al, pts, (.3 - .26 * w) + .02, .6 + .6 * w, (np.cos(a) * 3, np.sin(a) * 3, 0))
    T.parca('deniz', 10, DN, ((-RD - 1.6, -RD - 1.6, -.3), (RD + 1.6, RD + 1.6, 1.8)), .2, .13, deniz, dongu=True, zemin=-.05, adapt=.5, pay=.3,
            boya=dict(akis=0, eksen=(0, 0, 1), sik=(.6, .3, 1.5, 0), yat=(0, 0, 0, 0), dil_boy=.03, katman=0))
    KB = .9
    def kabarma(al, t):                                                                                       # denizde kabarıp köpürerek inen tümsek
        u = np.sin(np.pi * ss(0, KB, t))
        for i in range(40):
            a = i * GA; rr = 2.6 * np.sqrt((i + .5) / 40)
            al.damga(np.array([np.cos(a) * rr, np.sin(a) * rr, 1.6 * u * (1 - (rr / 2.8) ** 2)]), .7, .1 + .9 * ss(.5, .9, u) * ss(1.8, .5, rr), .5, (0, 0, 3 * (1 - 2 * t / KB)))
    T.parca('kabarma', 8, KB, ((-3.6, -3.6, -.2), (3.6, 3.6, 2.6)), .1, .065, kabarma, zemin=0, adapt=.45, pay=.25,
            boya=dict(akis=0, eksen=(0, 0, 1), sik=(.8, .3, 2.0, 0), yat=(0, 0, 0, 0), dil_boy=.02, katman=0))
    T.damla(.19, .0, 5, .55)
    T.iz(lambda x, y, r, a, g: ss(1., .8, r + .1 * g(2, 8)) * (.7 + .3 * ss(.3, .7, g(5, 3))))
    T.bitir()


if __name__ == '__main__': calistir(globals())
