"""Grup 1 - ağızdan üflenenler (birim metre, çıkış noktası = ağız, ileri = +Y, yukarı = +Z)"""
import sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from alev_akisi import *

# yanan yağ / yağın kendisi: koyu amber gövde, krem parlama (alev renkleri değil)
def yag(eksen, **k):
    return dict(dict(akis=0, eksen=eksen, sik=(1.6, .35, 5.0, .3), yat=(0, 0, 0, 0), dil_boy=.015, katman=1, isi=-.15, boya=(.55, 1.0, .1, .45), yirt_bas=.8,
                c_beyaz=(2.4, 1.75, .55), c_sari=(.80, .38, .035), c_turuncu=(.36, .135, .012), c_kizil=(.16, .05, .008), c_kor=(.06, .02, .006)), **k)


def j_katon_endan():
    """Endan: topu olmayan sert soluk. Arkası ağza doğru sivri, önü geniş ve lime lime; çarpınca yüzeye yassılır."""
    T = Teknik('katon_endan')
    S = .5
    def soluk(al, t):
        n = 22; w = np.linspace(0, 1, n); y = -3.3 + 3.6 * w; f = 2 * np.pi * t / S
        for k in range(4):                                    # dört kol öne doğru açılır: önü tek yuvarlak değil, çatallı
            a = k * np.pi / 2 + .5; ac = .62 * w ** 1.6
            yol = np.stack([np.cos(a) * ac + .06 * np.sin(f + w * 7 + k), y - .35 * (k % 2) * w, np.sin(a) * ac + .06 * np.cos(f + w * 6 + k)], 1)
            yol_damga(al, yol, (.03 + .40 * w ** 1.1) * (1 - .35 * ss(.86, 1, w)), .62 + .50 * w, (0, 3, 0), sd=.2 + .2 * k)
    T.parca('soluk', 12, S, ((-1.9, -3.6, -1.9), (1.9, 1.4, 1.9)), .075, .05, soluk, dongu=True, sogu=.7,
            dil=diller(.62, 2.2, .85, (0, -1.5, .15), -3 / S * 1., per=3, burgu=.5), boya=dict(akis=0, eksen=(0, 0, 1), sik=(2.8, .9, 5.0, .9), yat=(0, .15, 1.2, 0), dil_boy=.34, katman=10))
    S2 = .75
    def carp(al, t):
        e = 1 - np.exp(-t * 9); so = 1 - ss(.3, S2, t)
        for i in range(26):
            a = i * GA; L = (1.0 + .9 * ((i * .618) % 1)) * e * 1.5
            w = np.linspace(0, 1, 9); r = w * L
            yol = np.stack([np.cos(a) * r, -.15 - .95 * (w ** 2) * e * ((i * .37) % 1), np.sin(a) * r + .5 * t * w], 1)
            yol_damga(al, yol, (.42 - .34 * w) * (.35 + .65 * so), 1.15 - .35 * w - .5 * ss(.2, S2, t), np.stack([np.cos(a) * w, 0 * w, np.sin(a) * w], 1) * 6 * np.exp(-t * 8), sd=.3)
    T.parca('carpma', 16, S2, ((-3.4, -2.2, -3.4), (3.4, .9, 3.6)), .095, .06, carp, us=1.3, sogu=.55,
            dil=diller_isin(.75, 4.2, .5, (0, .2, 0), lambda t: 3 * (1 - np.exp(-4 * t)) + t, yuk=.25, yir=lambda t: .8 * ss(.25, S2, t)),
            boya=dict(akis=1, eksen=(0, 0, 0), sik=(7.0, 1.3, 2.0, .15), yat=(0, .7, .3, 0), dil_boy=.36, katman=10))
    T.kor(.10, .22)
    isin = lambda a, r, g: gurultu(np.stack([np.cos(a) * 7, np.sin(a) * 7, r * 1.5], -1), 0, 8)
    T.iz(lambda x, y, r, a, g: ss(0, .16, .42 + 1.3 * (isin(a, r, g) - .45) - r) * ss(.02, .2, r + .1), lambda x, y, r, a, g: ss(.62, .75, isin(a, r, g)) * ss(.8, .3, r))
    T.bitir()


def j_katon_dai_endan():
    """Dai Endan: koridoru dolduran yağlı alev sütunu. Önü iri yuvarlak, gövdesi ağır kabarır, altından yanan damlalar sarkar."""
    T = Teknik('katon_dai_endan')
    Y = .55
    def yagf(al, t):                                          # önce yağ: ağızdan fışkırıp sarkan kalın amber ip, yere çarpınca yayılır
        on = np.clip(t / .34, 0, 1); ar = ss(.40, .55, t); w = np.linspace(ar * .9, max(on, ar * .9 + .03), 30)
        p = np.stack([.08 * np.sin(w * 14 - t * 20), 13 * w, -1.45 * w ** 2.2 + .08 * np.sin(w * 19 - t * 24)], 1)
        yol_damga(al, p, (.15 + .20 * w) * (1 + .25 * np.sin(w * 26 - t * 16)), .75, (0, 14, -1))
        for i in range(12):
            d = t - .30
            if d > 0: a = i * GA; L = (1 - np.exp(-d * 9)) * (1.2 + 1.6 * ((i * .37) % 1)); al.damga(np.array([np.cos(a) * L, 12.4 + np.sin(a) * L * 1.3, -1.45]), .34, .7, .3, (0, 0, 0))
    T.parca('yag', 12, Y, ((-3.2, -.3, -1.75), (3.2, 16.5, .9)), .13, .08, yagf, zemin=-1.5, adapt=.35, pay=.3, boya=yag((0, 0, -1)))
    S = 1.75
    def sel(al, t):
        on = 19.5 * (1 - np.exp(-t * 3.6)) + .4; ar = 21 * ss(.85, 1.7, t) ** 1.3       # ön uç / kopan arka
        n = 46; y = np.linspace(min(ar, on - .5), on, n); w = y / 20.; u = (y - y[0]) / max(.1, on - y[0])
        r = (.30 + 2.35 * ss(0, .42, w) ) * np.sqrt(np.clip(1 - (np.clip((y - (on - 2.6)) / 2.6, 0, 1)) ** 2, 0, 1) * .9 + .1) * (.06 + .94 * ss(0, .55, u) ** 1.3 if ar > .2 else 1)
        r = r * (1 - .55 * ss(1.25, S, t))
        yol = np.stack([.35 * np.sin(y * .55 - t * 5) * w * 2, y, .25 * np.sin(y * .8 - t * 6) * w - .6 * w + .35 * ss(1, S, t) * 2], 1)
        yol_damga(al, yol, r, 1.12 - .30 * w - .45 * ss(.95, S, t), (0, 9 * np.exp(-t * 2.5) + 1.5, .2), sd=.5)
        for i in range(22):                                   # yüzeyde ağır topaklar
            a = i * GA; q = ((i * .618 + t * .55) % 1); yy = y[0] + (on - y[0]) * q; k = int(q * (n - 1)); rr = r[k]
            al.damga(yol[k] + np.array([np.cos(a), 0, np.sin(a)]) * rr * .72, rr * .42 + .02, 1.0 - .3 * w[k] - .45 * ss(.95, S, t), .4, (0, 4, 0))
        for i in range(14):                                   # yağ damlaları: sarkar, uzar, düşer
            q = (i * .618) % 1; yy = 3 + 15 * q; t0 = yy / 24 + .1; d = t - t0
            if 0 < d < .9:
                z = -1.6 * ss(3, 9, yy) - 5 * d * d; x = 1.1 * np.sin(i * 5.1)
                yol_damga(al, [[x, yy + 2 * d, max(-1.5, z + .9 * j / 5)] for j in range(6)], [.13 + .10 * np.sin(np.pi * j / 5.) for j in range(6)][::-1], .95 - .4 * d, (0, 2, -3))
    T.parca('sel', 30, S, ((-3.8, -.3, -1.75), (3.8, 23.5, 4.4)), .24, .13, sel, us=1.25, sogu=.35, zemin=-1.5, adapt=.5, pay=1.9,
            dil=diller(2.3, .95, .42, (0, -1.15, .8), 3.2, ince=.42, burgu=.12, maske=lambda P, t: ss(.1, 4.5, P[:, 1])),
            boya=dict(akis=0, eksen=(0, 0, -1), sik=(1.35, .42, 5.0, .16), yat=(0, .8, .7, 0), dil_boy=.62, katman=13, isi=-.24, boya=(1.35, .55, .40, .34)))
    G = 1.0                       # yağ gölü: kalın, ağır, alçak yanan tümsekler (yarıçap 4 m)
    nok = np.array([[np.cos(i * GA) * 3.7 * np.sqrt((i + .5) / 24), np.sin(i * GA) * 3.7 * np.sqrt((i + .5) / 24)] for i in range(24)])
    T.parca('gol', 12, G, ((-5.6, -5.6, -.15), (5.6, 5.6, 3.4)), .17, .13, lambda al, t: yer_atesi(al, t, G, nok, 1.5 + .6 * np.cos(np.arange(24) * 1.7), .40, genis=1.5), dongu=True, sogu=.5, zemin=0, adapt=.5, pay=.8,
            dil=diller(.75, 1.5, .6, (0, -.1, 1.25), 2 / G, eks=2, per=2, maske=lambda P, t: ss(.1, .6, P[:, 2])), boya=dict(akis=0, eksen=(0, 1, 0), sik=(1.7, .7, 2.2, 0), yat=(0, 1.2, 0, 0), dil_boy=.3, katman=7, isi=-.12, boya=(1.3, .6, .5, .3)))
    T.kor(.22, .05, uc=.55)
    T.iz(lambda x, y, r, a, g: ss(0, .12, .60 + .75 * (g(3.2, 8) - .5) - r), lambda x, y, r, a, g: (1 - ss(0, .06, abs(g(5, 9) - .5))) * ss(.7, .3, r))
    T.bitir()


def j_katon_goen_no_jutsu():
    """Gōen: ağızdan çıkan alev tepede açılır, yan yana dokuz iri kol hâlinde perde gibi dökülür, yere değince birleşip akar."""
    T = Teknik('katon_goen_no_jutsu')
    S = 2.1; K = 9
    yollar = []
    for k in range(K):
        a = (k - 4) / 4. * .48; L = 15.5 + 2.2 * np.cos(k * 2.1); sx, sy = np.sin(a), np.cos(a)
        yollar.append(egri([(0, 0, 0), (sx * L * .22, sy * L * .22, 2.2), (sx * L * .52, sy * L * .52, 4.9 + .5 * np.sin(k * 1.7)), (sx * L * .82, sy * L * .82, 2.6), (sx * L, sy * L, -1.3), (sx * (L + 3.2), sy * (L + 3.2), -1.45)], 60))
    def perde(al, t):
        for k in range(K):
            g = .05 * abs(k - 4); on = np.clip((t - g) / .62, 0, 1) ** .85; ar = ss(1.05, 1.95, t - g * .5)
            i0, i1 = int(ar * 56), int(on * 59)
            if i1 - i0 < 2: continue
            s = np.arange(i0, i1 + 1); u = s / 59.; v = (s - i0) / max(1, i1 - i0)
            r = (.38 + .84 * ss(0, .45, u)) * (1 - .25 * ss(.5, .75, u)) * np.sqrt(np.clip(1 - (2 * np.clip(v - .5, 0, 1)) ** 6, .05, 1)) * (.06 + .94 * ss(0, .5, v) if ar > 0 else 1)
            p = yollar[k][s] + np.stack([.18 * np.sin(s * .35 - t * 9 + k), 0 * s, .15 * np.cos(s * .3 - t * 8 + k * 2)], 1)
            tg = np.gradient(yollar[k], axis=0)[s]; tg /= np.linalg.norm(tg, axis=1)[:, None]
            yol_damga(al, p, r, 1.12 - .28 * u - .5 * ss(1.1, S, t), tg * 7, 18 * u[0], 18 * u[-1], sd=(k * .37) % 1)
    T.parca('perde', 30, S, ((-12, -.3, -1.75), (12, 20.5, 7.6)), .31, .16, perde, us=1.15, sogu=.35, zemin=-1.5, adapt=.5, pay=1.7,
            dil=diller(1.9, 1.05, .5, (0, -.3, 1.2), 2.5, eks=2, ince=.42, maske=lambda P, t: ss(.3, 5, P[:, 1])),
            boya=dict(akis=2, sik=(1.5, .75, 5.0, .55), yat=(0, .55, 0, -.75), dil_boy=.55, katman=13, isi=-.30, boya=(1.35, .6, .40, .34)))
    T.kor(.07, .30)
    # iz: yan yana akmış kolların paralel kavruk şeritleri (resmin yukarısı = ileri)
    T.iz(lambda x, y, r, a, g: ss(.42, .62, .5 + .42 * np.cos(x * 9 * np.pi * .9) * ss(1.0, .2, abs(y)) + .7 * (g(4, 8, 2.2, .5) - .5)) * ss(1., .7, abs(y) + .25 * g(6, 3, 1, .1)) * ss(1., .8, abs(x)), lambda x, y, r, a, g: ss(.62, .74, g(8, 9, 1.6, .35)) * ss(.8, .2, abs(y)), n=512)
    T.bitir()


def j_gamayu_endan():
    """Gamayu Endan: yağ ipi önce yol alır, alev onun üstünden koşar; seli alçak ve sarı, sırtı kabarır, sonunda yağ gölü yanar."""
    T = Teknik('gamayu_endan')
    Y = .8
    def agizdan(al, t):                                       # kurbağanın ağzından yaylanan kalın yağ (9 m ileri, 4.5 m aşağı)
        on = np.clip(t / .28, 0, 1); ar = ss(.5, .8, t) * .95; w = np.linspace(ar, max(on, ar + .02), 28)
        for k in range(3):
            p = np.stack([.22 * np.cos(k * 2.1 + w * 5 - t * 9), 9 * w, -4.5 * w ** 1.9 + .22 * np.sin(k * 2.1 + w * 5 - t * 9)], 1)
            yol_damga(al, p, (.30 + .18 * w) * (1 + .22 * np.sin(w * 21 - t * 15 + k)), .75, (0, 12, -5))
    T.parca('yag', 13, Y, ((-1.3, -.6, -5.1), (1.3, 10, .9)), .12, .10, agizdan, pay=.3, boya=yag((0, -.45, -.9)))
    Y2 = 1.15
    def yagsel(al, t):                                        # yerde koşan yağ: yuvarlak önlü, dalgalı, parlak
        on = 22 * (1 - np.exp(-t * 6)) + .4; n = 40; y = np.linspace(0, on, n)
        for k in range(5):
            x = (k - 2) * .85 * (.35 + .65 * ss(0, 7, y)) + .25 * np.sin(y * .6 + k * 1.9); r = (.42 + .12 * np.sin(y * 1.7 + k * 2 - t * 7)) * np.sqrt(np.clip((on - y) / 1.1, .02, 1)) * (1 - ss(.9, Y2, t) * .8)
            yol_damga(al, np.stack([x, y, .05 + 0 * y], 1), r, .7, (0, 5 * np.exp(-3 * t), 0))
    T.parca('yagsel', 12, Y2, ((-3.4, -.9, -.15), (3.4, 23.5, .9)), .17, .16, yagsel, zemin=0, adapt=.4, pay=.3, boya=yag((0, 0, -1), sik=(.9, .3, 3., 0)))
    S = 2.3
    def sel(al, t):
        on = 23 * np.clip(t / .55, 0, 1) ** .9; ar = 20 * ss(1.1, 2.2, t)
        for k in range(5):
            x0 = (k - 2) * .95; n = 44; y = np.linspace(min(ar, on - .4), max(on, .5), n) * (1 - .04 * abs(k - 2)); w = y / 23.
            yuk = ss(0, .25, w); tepe = np.exp(-((y - on + 3) / 3.2) ** 2)
            z = .9 * (1 - ss(0, .18, w)) * 1.2 - .9 + .55 * tepe
            r = (.16 + 1.0 * yuk + .75 * tepe * yuk) * (1 - .7 * ss(1.5, S, t)) * np.sqrt(np.clip((on - y) / 1.2, .02, 1)) * (.05 + .95 * ss(0, 7, y - y[0]) if ar > .1 else 1)
            p = np.stack([x0 * (.10 + 1.25 * w ** .8) + .3 * np.sin(y * .7 + k * 2 - t * 6) * w, y, z + .2 * np.sin(y + k - t * 7) * w], 1)
            yol_damga(al, p, r, 1.2 - .25 * w - .5 * ss(1.3, S, t), (0, 8 * np.exp(-2 * t) + 1, .5), sd=.2 * k)
    T.parca('sel', 32, S, ((-6.2, -.3, -1.75), (6.2, 25.5, 5.2)), .27, .14, sel, us=1.2, sogu=.32, zemin=-1.5, adapt=.5, pay=2.2,
            dil=diller(2.7, .95, .55, (0, -.7, 1.1), 2.2, eks=1, ince=.45, maske=lambda P, t: ss(.5, 6, P[:, 1]) * ss(-1.6, .4, P[:, 2])),
            boya=dict(akis=0, eksen=(0, 1, 0), sik=(1.15, .55, 3.2, 0), yat=(0, 1.35, .35, 0), dil_boy=.62, katman=13, isi=-.16, boya=(1.35, .5, .42, .30)))
    G = .9; N = 30; nok = np.array([[np.cos(i * GA) * 3.4 * np.sqrt((i + .5) / N), np.sin(i * GA) * 3.4 * np.sqrt((i + .5) / N)] for i in range(N)]); d = np.hypot(*nok.T)
    T.parca('gol', 12, G, ((-5.2, -5.2, -.15), (5.2, 5.2, 4.4)), .17, .12, lambda al, t: yer_atesi(al, t, G, nok, 2.3 - .42 * d + .5 * np.cos(np.arange(N) * 2.3), .40), dongu=True, sogu=.45, zemin=0, adapt=.5, pay=.8,
            dil=diller(.55, 1.6, .7, (0, -.15, 1.25), 2 / G, eks=2, per=2, maske=lambda P, t: ss(.1, .7, P[:, 2])), boya=dict(akis=0, eksen=(0, 1, 0), sik=(1.9, .6, 2.6, 0), yat=(0, 1.3, 0, 0), dil_boy=.32, katman=7, isi=0., boya=(1.3, .55, .5, .28)))
    T.kor(.16, .12)
    T.iz(lambda x, y, r, a, g: ss(0, .2, .72 + .9 * (g(2.4, 8) - .5) - r), lambda x, y, r, a, g: (1 - ss(0, .04, abs(g(6, 9) - .5))) * ss(.75, .4, r) * ss(.4, .6, g(3, 4)))
    T.bitir()


if __name__ == '__main__': calistir(globals())
