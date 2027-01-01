"""Grup 4 - alan ve duvar (ileri +Y, yukarı +Z; metre)"""
import sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from alev_akisi import *
from grup2 import ayna_top, dis_sirasi, cene, yele, govde, BAS


def j_katon_goka_mekkyaku():
    """Gōka Mekkyaku: kıyı dalgası gibi tepesi öne devrilen dev cephe; tepede ejder ağzını andıran kıvrımlar. Model 40 x 13 m."""
    T = Teknik('katon_goka_mekkyaku'); S = 1.1
    def dalga(al, t):
        f = 2 * np.pi * t / S
        for x in np.linspace(-19, 19, 45):
            u = x / 20; kn = 1 - .62 * u * u; gr = -6.0 * u * u; fa = np.sin(x * .62 + f) * .5 + np.sin(x * 1.31 - f + 1) * .35
            H = 11.0 * kn * (1 + .10 * fa); kv = 2.6 + .8 * np.sin(x * .9 + f) + .5 * np.sin(x * 2.1)               # kvrılma açısı
            s = np.linspace(0, 1, 20); ark = np.clip((s - .62) / .38, 0, 1); R = 2.3 * kn
            y = gr - 5.2 * (1 - s / .62).clip(0) ** 1.5 + np.sin(ark * kv) * R + .6 * fa * s; z = np.where(s < .62, H * .80 * (s / .62) ** 1.15, H * .80 + R * (1 - np.cos(ark * kv)) * .9)
            r = (1.55 * (1 - .5 * s) - .55 * ark) * kn * (.85 + .15 * np.sin(s * 9 + x * 3 - f)) + .06
            yol_damga(al, np.stack([x + .5 * np.sin(s * 5 + x - f), y, z], 1), r, 1.22 - .62 * s, np.stack([0 * s, 4 * np.cos(ark * kv), 5 - 6 * ark], 1), 0, 1)
        for k, x in enumerate([-13.5, -8.2, -2.8, 2.6, 8.4, 13.2]):                                                    # cepheden öne fışkıran, ucu burulan boynuzlar
            u = x / 20; kn = 1 - .62 * u * u; w = np.linspace(0, 1, 26); b = 4.4 * w; R = (2.5 - 1.7 * w) * kn * (1 + .12 * np.sin(f + k)); sg = -1 if k % 2 else 1
            yol_damga(al, np.stack([x + sg * np.cos(b) * R, -6 * u * u + 1.2 + 1.9 * w, 3.4 * kn + 1.2 * (k % 3) + np.sin(b) * R], 1), (1.05 * (1 - w) ** .8 + .08) * kn, 1.3 - .45 * w, (0, 4, 1))
        for x in np.linspace(-18, 18, 25): al.damga(np.array([x, -6 * (x / 20) ** 2 + .9 + .5 * np.sin(x * 2 + f), .7]), 1.25 * (1 - .5 * (x / 20) ** 2), 1.15, .5, (0, 5, 0))
    T.parca('dalga', 14, S, ((-22.5, -14, -.3), (22.5, 5.6, 16.6)), .36, .20, dalga, dongu=True, sogu=.12, zemin=0, adapt=.5, pay=2.6,
            dil=diller(2.4, .42, .22, (0, -.75, 1.0), 2 / S, eks=2, per=2, ince=.4, maske=lambda P, t: ss(1.5, 7, P[:, 2])), boya=dict(akis=0, eksen=(0, 1, 0), sik=(.95, .42, 3.0, 0), yat=(0, 1.0, .6, 0), dil_boy=1.05, katman=11, isi=-.16, boya=(1.45, .6, .38, .34)))
    def deniz(al, t):                                                                                                 # dalganın ardında kalan yanan zemin (12 x 12 m yama)
        f = 2 * np.pi * t / S; n = 34; nok = [(np.cos(i * GA) * 5.6 * np.sqrt((i + .5) / n), np.sin(i * GA) * 5.6 * np.sqrt((i + .5) / n)) for i in range(n)]
        yer_atesi(al, t, S, np.array(nok), 1.7 + .9 * np.cos(np.arange(n) * 2.1), .62, egik=(0, .28), genis=1.6)
    T.parca('deniz', 10, S, ((-7.6, -7.6, -.15), (7.6, 8.4, 4.6)), .26, .15, deniz, dongu=True, sogu=.35, zemin=0, adapt=.55, pay=1.1, dil=diller(.8, 1.0, .5, (0, -.3, 1.2), 2 / S, eks=2, per=2, maske=lambda P, t: ss(.1, 1, P[:, 2])),
            boya=dict(akis=0, eksen=(0, 1, 0), sik=(1.3, .5, 2.6, 0), yat=(0, 1.2, -.3, 0), dil_boy=.5, katman=7, isi=-.1, boya=(1.35, .55, .42, .3)))
    def nefes(al, t):                                                                                                 # ağızdan cepheye: boyu 1 birim, oyunda cepheye kadar uzar
        f = 2 * np.pi * t / .5
        for k in range(5):
            w = np.linspace(0, 1, 30); a = k * 2 * np.pi / 5 + w * 1.4; e = 1.6 * w ** 1.5
            yol_damga(al, np.stack([np.cos(a) * e + .1 * w * np.sin(f - 9 * w + k), 10 * w, np.sin(a) * e * .7 + .1 * w * np.cos(f - 9 * w)], 1), .10 + 1.0 * w ** 1.3, 1.3 - .3 * w, (0, 9, 0))
    T.parca('nefes', 8, .5, ((-3.6, -.2, -3.0), (3.6, 11.4, 3.0)), .15, .09, nefes, dongu=True, sogu=.4, adapt=.5, pay=.6, dil=diller(.6, 1.4, .4, (0, -1, .2), 2 / .5, per=2), boya=dict(akis=0, eksen=(0, 0, -1), sik=(1.8, .5, 6, .3), yat=(0, .2, .9, 0), dil_boy=.35, katman=7, isi=-.05, boya=(1.35, .6, .42, .3)))
    T.kor(.12, .10)
    T.iz(lambda x, y, r, a, g: ss(.30, .62, .45 * g(3, 8) + .45 * g(8, 4, 1.6, .4) + .30 * ss(1, .5, r)) * ss(1., .82, np.maximum(abs(x), abs(y))), lambda x, y, r, a, g: (1 - ss(0, .035, abs(g(5, 9) - .5))) * ss(.45, .6, g(3, 7)))
    T.bitir()


def j_katon_goka_messhitsu():
    """Gōka Messhitsu: tek jetten yere vuran, kök gibi dallanan kızıl alev denizi; önü kabarır, arkası korlaşır."""
    T = Teknik('katon_goka_messhitsu'); S = 2.2; KIZIL = dict(c_beyaz=(2.9, 1.5, .03), c_sari=(1.5, .42, .006), c_turuncu=(1.0, .15, .006), c_kizil=(.55, .045, .010), c_kor=(.16, .014, .012))
    R = np.random.RandomState(11); dal = []
    def buyu(a, r0, kal, ku):
        u = np.linspace(0, 1, 26); r1 = min(26, r0 + R.uniform(8, 13)); aa = a + ku * u + .10 * np.sin(u * 7 + a * 9); rr = r0 + (r1 - r0) * u; dal.append((aa, rr, kal * (1 - .18 * u)))
        if r1 < 23:
            for s in (-1, 1): buyu(np.clip(aa[-1] + s * R.uniform(.09, .17), -1.02, 1.02), r1, kal * .9, s * R.uniform(.02, .12))
    for a in np.linspace(-.86, .86, 7): buyu(a, 1.2, 1.15, R.uniform(-.08, .08))
    def den(al, t):
        on = 3 + 23 * (1 - (1 - np.clip(t / 1.1, 0, 1)) ** 2); so = ss(1.25, S, t)
        for k, (a, r, kl) in enumerate(dal):
            m = r < on
            if m.sum() < 2: continue
            a, r, kl = a[m], r[m], kl[m]; on_y = np.exp(-((on - r) / 3.4) ** 2); h = (.35 + 3.6 * on_y * ss(0, .8, t / 1.1) * (1 - so)) * (.8 + .3 * np.sin(r * 1.2 + k)); isi = .72 + .5 * on_y - .55 * so - .12 * ss(6, 16, on - r)
            yol_damga(al, np.stack([np.sin(a) * r, np.cos(a) * r, .25 + 0 * r], 1), kl * (.75 + .2 * np.sin(r * 2 - t * 7)) * (1 - .55 * so), isi, np.stack([np.sin(a) * 5, np.cos(a) * 5, 0 * r], 1) * (1 - t / S), k % 2, k % 2 + r[-1] * .3)
            for i in range(0, len(r), 2):
                if h[i] > .7: w = np.linspace(0, 1, 7); yol_damga(al, np.stack([np.sin(a[i]) * (r[i] + .9 * h[i] * .5 * w ** 1.5), np.cos(a[i]) * (r[i] + .9 * h[i] * .5 * w ** 1.5), .3 + h[i] * w], 1), kl[i] * .85 * (1 - w) ** .7 + .04, isi[i] + .1 - .45 * w, (np.sin(a[i]) * 5, np.cos(a[i]) * 5, 2))
        if t < 1.25:                                                                                                  # ağızdan yere inen kök
            g = 1 - ss(.95, 1.25, t); w = np.linspace(0, min(1, t * 8), 18); yol_damga(al, np.stack([0 * w, .1 + 4.2 * w, 1.5 - 1.2 * w ** 1.4], 1), (.12 + .85 * w) * g + .02, 1.3 - .2 * w, (0, 9, -2))
    T.parca('deniz', 30, S, ((-24.5, -.6, -.15), (24.5, 29, 6.6)), .33, .19, den, us=1.2, sogu=.16, zemin=0, adapt=.55, pay=1.6,
            dil=diller(1.25, .75, .42, (0, -.25, 1.15), 2.6, eks=2, ince=.45, maske=lambda P, t: ss(.1, 1.2, P[:, 2])), boya=dict(akis=0, eksen=(0, 1, 0), sik=(.95, .4, 2.6, 0), yat=(0, 1.15, 0, .25), dil_boy=.7, katman=9, isi=-.02, boya=(1.35, .6, .42, .32), **KIZIL))
    T.kor(.16, .14)
    def kok(x, y, r, a, g):                                                                                           # yelpaze içinde dallanan yanık damarlar (resim yukarısı ileri, kök altta)
        yy = y + 1; rr = np.hypot(x, yy) / 2; aa = np.arctan2(x, yy + 1e-6); d = np.abs(np.sin(aa * (4 + 8 * ss(.2, .9, rr)) + 2.2 * (g(3, 8) - .5)))
        return rr, aa, d
    T.iz(lambda x, y, r, a, g: (lambda q: np.clip(ss(.75, .25, q[2]) + .35, 0, 1) * ss(1.06, .92, abs(q[1])) * ss(1, .9, q[0]) * ss(0, .06, q[0]))(kok(x, y, r, a, g)), lambda x, y, r, a, g: (lambda q: ss(.22, .03, q[2]) * ss(1.0, .9, abs(q[1])) * ss(.95, .8, q[0]))(kok(x, y, r, a, g)), n=640)
    T.bitir()


def j_katon_enryuheki():
    """Enryūheki: yelpaze kulaklı yılan ejder yerde çember çizer; geçtiği yerden dolgun alev duvarı yükselir."""
    T = Teknik('katon_enryuheki'); S = .8
    def bas(al, t):
        f = 2 * np.pi * t / S; C = cene(.30 + .10 * np.sin(f))
        for p, r in [((0, -.5, .05), .42), ((0, -.1, .12), .42), ((0, .35, .10), .36), ((0, .8, .04), .30), ((0, 1.15, .0), .24)]: al.damga(np.array(p), r, .85, .5, (0, 0, 0), 0, 1)
        ayna_top(al, (.31, .25, .24), .12, -.35); ayna_top(al, (.35, .28, .25), .07, 1.9); ayna_top(al, (.12, 1.33, .10), .07, 1.0)
        cizgi(al, [(.10, 1.0, .25), (.26, .5, .38), (.40, .05, .44), (.52, -.45, .62)], .085, .02, [.9, 1.1, .7], ayna=True)
        for i in range(5):                                                                                            # yelpaze kulak: beş ışınlı yüzgeç
            b = -.5 + .42 * i; L = 1.15 - .12 * abs(i - 2); cizgi(al, [(.36, -.35, .12), (.36 + .55 * L * np.cos(b), -.55 - .35 * L, .12 + .55 * L * np.sin(b)), (.36 + .95 * L * np.cos(b), -.9 - .75 * L, .12 + .9 * L * np.sin(b) + .06 * np.sin(f + i))], .10, .014, [.9, .5], sert=.8, ayna=True)
        cizgi(al, [(.35, 0, -.08), (.29, .6, -.10), (.16, 1.1, -.12), (0, 1.36, -.12)], .07, .06, 1.0, ayna=True); dis_sirasi(al, [(.22, .9, -.14), (.12, 1.2, -.16), (.06, 1.32, -.16)], 3, .30, .05, (0, 0, -1))
        for p, r in [((0, 0, -.22), .28), ((0, .5, -.24), .22), ((0, .95, -.22), .16)]: al.damga(np.array(C([p])[0]), r, .8, .5, (0, 0, 0), 0, 1)
        al.damga(np.array([0, .1, -.1]), .18, 1.8, .5, (0, 0, 0)); cizgi(al, [(0, .3, .45), (0, -.3, .80), (0, -1.0, .72)], .12, .03, [1.0, .6], sert=.8)
        yele(al, 9, -.4, .32, 1.0, t, S, r=.16, ust=.1)
    T.parca('kafa', 10, S, ((-1.55, -2.2, -1.2), (1.55, 1.6, 1.5)), .05, .032, bas, dongu=True, sogu=.5, adapt=.5, pay=.3, dil=diller(.2, 2.8, 1., (0, -.9, .1), -2 / S, per=2, maske=lambda P, t: ss(-.5, -1., P[:, 1])), boya=BAS)
    govde(T, 'boyun', 14, lambda w: np.interp(w, [0, .1, .5, 1], [.42, .50, .40, .04]), .8, 26, kutu=1.35, h=.105, sir_boy=.5, dilk=.4)
    S2 = 1.0; R0 = 5.2; N = 11
    def duvar(al, t):                                                                                                 # 60 derecelik yay parçası: altı tanesi çemberi kapatır
        f = 2 * np.pi * t / S2
        for i in range(N):
            a = np.radians(-30 + 60 * (i + .5) / N); b = np.array([np.sin(a) * R0, np.cos(a) * R0, 0]); al.damga(b + [0, 0, .5], .72 + .1 * np.sin(f + i * 2), 1.15, .5, (0, 0, 2)); al.damga(b * .97 + [0, 0, 1.25], .62 + .1 * np.sin(f + i * 3.1), 1.0, .5, (0, 0, 2))
            w = np.linspace(0, 1, 9); H = 3.4 * (.8 + .28 * np.sin(f * (1 + i % 2) + i * 1.9)); eg = .55 * np.sin(i * 1.3)
            yol_damga(al, np.stack([b[0] * (1 - .05 * w) + np.cos(a) * eg * w ** 1.6, b[1] * (1 - .05 * w) - np.sin(a) * eg * w ** 1.6, .6 + H * w], 1), .62 * (1 - w) ** .75 + .03, 1.1 - .6 * w, (0, 0, 3))
    T.parca('duvar', 12, S2, ((-4.0, 2.9, -.15), (4.0, 6.9, 6.0)), .13, .085, duvar, dongu=True, sogu=.35, zemin=0, adapt=.5, pay=1.1, dil=diller(.85, 1.3, .55, (0, 0, 1.25), 2 / S2, eks=2, per=2, ince=.4, maske=lambda P, t: ss(.1, .9, P[:, 2])), boya=dict(akis=0, eksen=(0, 1, 0), sik=(1.6, .55, 2.8, 0), yat=(0, 1.3, 0, 0), dil_boy=.42, katman=8, isi=-.08, boya=(1.3, .6, .42, .3)))
    def isir(al, t):                                                                                                  # mermiyi kapan iki çene gibi alev
        k = np.sin(np.pi * np.clip(t / .45, 0, 1)); w = np.linspace(-1, 1, 17)
        for s in (1, -1): yol_damga(al, np.stack([np.sin(w * 1.2) * 1.2, .3 * np.cos(w * 1.2), s * (.15 + .75 * k * np.cos(w * 1.4))], 1), .24 * (1 - abs(w)) ** .5 * k + .02, 1.25, (0, 0, -s * 2))
        for i in range(6): a = i * 1.05; u = np.linspace(.2, 1, 7); yol_damga(al, np.stack([np.cos(a) * u * 1.7 * k, 0 * u, np.sin(a) * u * 1.7 * k], 1), .16 * (1 - u) + .02, 1.3 - .6 * u, (0, 0, 0))
    T.parca('isir', 8, .45, ((-2.1, -.8, -1.9), (2.1, .9, 1.9)), .06, .04, isir, sogu=.8, adapt=.4, pay=.25, dil=diller(.16, 4, 1, (0, 0, .8), 3, eks=2), boya=dict(akis=1, eksen=(0, 0, 0), sik=(6, 1, 2, 0), yat=(0, .4, 0, 0), dil_boy=.12, katman=5))
    T.kor(.08, .20)
    T.iz(lambda x, y, r, a, g: ss(.17, .05, abs(r - .84 - .05 * np.sin(a * 9 + 3 * g(3, 5)))) * (.65 + .35 * g(8, 8)), lambda x, y, r, a, g: ss(.05, .01, abs(r - .84 - .03 * np.sin(a * 13))) * ss(.4, .55, g(6, 3)), n=512)
    T.bitir()


def j_katon_kaenbu():
    """Kaenbu: önce ince kızıl gaz lifleri döner, içten tutuşur; beş boynuz gibi kıvrılan alev kolu dans eder."""
    T = Teknik('katon_kaenbu'); S = 1.2
    def kol(al, t, buy=1.0, ince=1.0, isi=0.):
        f = 2 * np.pi * t / S
        for k in range(5):                                                                                            # dış kollar: yerden kalkıp öne kıvrılan boynuz
            w = np.linspace(0, 1, 34); a0 = k * 2 * np.pi / 5 + f / 5.; R = (3.6 - .6 * w + .9 * np.sin(w * 3.0)) * (.5 + .5 * buy); a = a0 + 1.35 * w; H = (3.0 + .5 * np.sin(f + k * 2)) * buy; kv = np.clip((w - .6) / .4, 0, 1) * 3.6
            z = H * np.minimum(w / .6, 1) ** .8 + .62 * np.sin(kv); R = R - .62 * (1 - np.cos(kv))
            yol_damga(al, np.stack([np.cos(a) * R, np.sin(a) * R, .2 + z], 1), (.30 * (1 - w) ** .6 + .02) * ince, 1.15 - .6 * w + isi, np.stack([-np.sin(a) * 4, np.cos(a) * 4, 0 * w + 1], 1), 0, 1)
            for j in range(9):                                                                                        # kol boyunca dizilen yukarı yalayan alev dilleri
                i = 2 + j * 3; q = np.linspace(0, 1, 14); u = (1.5 + .9 * np.sin(j * 2.3 + k) + .35 * np.sin(f + j * 1.9 + k)) * buy; sa = .30 * np.sin(q * 4.2 - f + j + k) * q
                yol_damga(al, np.stack([np.cos(a[i]) * R[i] - np.sin(a[i]) * (sa + .55 * q * q), np.sin(a[i]) * R[i] + np.cos(a[i]) * (sa + .55 * q * q), .15 + z[i] * .9 + u * q], 1), (.30 * (1 - q) ** .8 * (.5 + q) + .012) * ince, 1.2 - 1.1 * q + isi, (0, 0, 3), 0, 1)
        for k in range(4):                                                                                            # iç kollar ters yöne
            w = np.linspace(0, 1, 22); a = k * np.pi / 2 - f / 4. - 1.6 * w; R = 1.6 + .5 * w
            yol_damga(al, np.stack([np.cos(a) * R, np.sin(a) * R, .15 + 1.7 * buy * np.sin(w * 2.2)], 1), (.26 * (1 - w) ** .7 + .025) * ince, 1.2 - .6 * w + isi, np.stack([np.sin(a) * 3, -np.cos(a) * 3, 0 * w + 1], 1), 0, 1)
    T.parca('dans', 14, S, ((-5.8, -5.8, -.15), (5.8, 5.8, 6.4)), .13, .035, lambda al, t: kol(al, t), dongu=True, sogu=.45, zemin=0, adapt=.5, pay=.9, dil=diller(.6, 1.3, .6, (0, 0, 1.15), 2 / S, eks=2, per=2, ince=.4), boya=dict(akis=2, sik=(1.6, 2.4, 2.8, .7), yat=(0, 1.0, 0, -.3), dil_boy=.36, katman=8, isi=-.06, boya=(1.3, .6, .42, .3)))
    S2 = .5
    def tut(al, t): q = t / S2; kol(al, 0., .35 + .65 * ss(.1, 1, q), .16 + .84 * ss(.45, 1, q), -.75 + .75 * ss(.35, .95, q))
    T.parca('tutus', 9, S2, ((-5.8, -5.8, -.15), (5.8, 5.8, 5.6)), .13, .05, tut, sogu=.45, zemin=0, adapt=.5, pay=.5, dil=diller(.3, 1.3, .6, (0, 0, 1.1), 2 / S, eks=2, ince=.4), boya=dict(akis=2, sik=(1.6, 2.4, 2.8, .7), yat=(0, 1.0, 0, -.3), dil_boy=.2, katman=5, isi=-.06, boya=(1.3, .6, .42, .3), yirt_bas=.99))
    T.parca('dans', 14, S, ((-5.8, -5.8, -.15), (5.8, 5.8, 5.6)), .16, .095, lambda al, t: kol(al, t), dongu=True) if 0 else None
    T.kor(.06, .30)
    T.iz(lambda x, y, r, a, g: ss(.35, .6, .5 + .45 * np.sin(5 * a - r * 7) * ss(.1, .4, r) + .5 * (g(5, 8) - .5)) * ss(1, .78, r), lambda x, y, r, a, g: ss(.75, .95, np.sin(5 * a - r * 7)) * ss(.9, .6, r) * ss(.4, .6, g(7, 3)))
    T.bitir()


def j_katon_bakufu_ranbu():
    """Bakufū Ranbu: gökte dönen galaksi sarmalı (yarıçap 10 m, ekseni ileri); çökünce tavus kuyruğu gibi uzun kollar açar."""
    T = Teknik('katon_bakufu_ranbu'); S = 1.0
    def sar(al, t):
        f = 2 * np.pi * t / S; n = 190
        for k in range(1):                                                                                            # tek kol, dışa doğru kalınlaşır, araları açık
            w = np.linspace(0, 1, n); a = -w * 2 * np.pi * 2.8; R = .4 + 8.9 * w ** 1.1; r = (.16 + .70 * w) * (1 + .16 * np.sin(w * 60 - 2 * f + k)) * np.clip((1 - w) * 9, .05, 1) ** .6
            yol_damga(al, np.stack([np.cos(a) * R, .45 * np.sin(w * 30 + f), np.sin(a) * R], 1), r, 1.2 - .35 * w, np.stack([np.sin(a) * 7, 0 * a, -np.cos(a) * 7], 1), 0, 6)
        al.damga(np.zeros(3), .5, 1.4, .5, (0, 0, 0))
    T.parca('sarmal', 10, S, ((-12, -2.4, -12), (12, 2.4, 12)), .24, .13, sar, dongu=True, sogu=.3, adapt=.5, pay=1.0, dil=diller_isin(.75, 9, .28, (0, 0, 0), lambda t: 0 * t, yuk=0.) , boya=dict(akis=2, sik=(1.2, 1.2, 4, .42), yat=(0, 0, 0, -.9), dil_boy=.36, katman=8, isi=-.10, boya=(1.35, .6, .4, .32)))
    S2 = 3.2
    def yel(al, t):
        on = 1 - np.exp(-t * 6.0); so = ss(1.9, S2, t)
        for j in range(9):
            q = j / 8. * 2 - 1; fi = q * 1.18; L = 11.5 * (1 - .22 * abs(q)) * on * (1 + .03 * np.sin(t * 5 + j * 2)); w = np.linspace(0, 1, 34); ph = fi * (.62 + .62 * w) + .06 * np.sin(t * 4 + j * 1.7 - 3 * w) * w; y = (.9 * np.sin(j * 2.3) + .25 * np.sin(t * 3 + j)) * w ** 1.3 * 2
            yol_damga(al, np.stack([np.sin(ph) * L * w, y, np.cos(ph) * L * w], 1), (.12 + .66 * np.sin(np.pi * np.clip(w * .95 + .05, 0, 1) ** .8) ** 1.1 * (1 - .35 * w)) * (1 - .78 * so) * on ** .5, 1.35 - .6 * w - .65 * so, np.stack([np.sin(ph) * 9 * np.exp(-5 * t), 0 * w, np.cos(ph) * 9 * np.exp(-5 * t) + .8], 1), 0, 1)
        for i in range(12): a = i * GA; R = 2.4 * np.sqrt(i / 12.) * on; al.damga(np.array([np.cos(a) * R, np.sin(a) * R, .2]), .7 * (1 - .8 * so), 1.2 - .6 * so, .5, (0, 0, 1))
    T.parca('yelpaze', 34, S2, ((-12.5, -4.6, -.15), (12.5, 4.6, 14)), .25, .13, yel, us=1.5, sogu=.3, zemin=0, adapt=.55, pay=1.0, dil=diller_isin(.7, 7, .26, (0, 0, -.5), lambda t: 2.6 * t, yuk=.3, yir=lambda t: 1.1 * ss(2.0, S2, t)), boya=dict(akis=2, sik=(1.5, 2.6, 3.2, .3), yat=(0, .7, 0, 0), dil_boy=.5, katman=9, isi=-.04, boya=(1.35, .6, .42, .32), yirt_bas=.8))
    S3 = .6
    def disk(al, t):                                                                                                  # çöken sarmalın yere yayılan son dönüşü
        on = 1 - np.exp(-t * 7); so = ss(.2, S3, t)
        for k in range(4): w = np.linspace(0, 1, 40); a = k * np.pi / 2 - w * 3.0 - t * 5; R = (1 + 8 * w) * on; yol_damga(al, np.stack([np.cos(a) * R, np.sin(a) * R, .5 + .5 * np.sin(w * 3)], 1), (1.0 * (1 - .6 * w)) * (1 - .8 * so) + .03, 1.25 - .5 * w - .6 * so, np.stack([np.cos(a) * 8, np.sin(a) * 8, 0 * a + 1], 1), 0, 2)
    T.parca('disk', 10, S3, ((-10.5, -10.5, -.15), (10.5, 10.5, 3.6)), .24, .13, disk, us=1.3, sogu=.35, zemin=0, adapt=.55, pay=.9, dil=diller(.8, 1., .5, (0, 0, 1.1), 2.5, eks=2), boya=dict(akis=2, sik=(1.3, 1.6, 3, .4), yat=(0, .8, 0, -.4), dil_boy=.45, katman=7, isi=-.06, boya=(1.35, .6, .42, .3)))
    G = .9; n = 26; nok = np.array([[np.cos(i * GA) * 4.4 * np.sqrt((i + .5) / n), np.sin(i * GA) * 4.4 * np.sqrt((i + .5) / n)] for i in range(n)])
    T.parca('yer', 10, G, ((-6.2, -6.2, -.15), (6.2, 6.2, 3.9)), .2, .12, lambda al, t: yer_atesi(al, t, G, nok, 1.4 + .7 * np.cos(np.arange(n) * 1.3), .42, egik=(.25, .1)), dongu=True, sogu=.45, zemin=0, adapt=.55, pay=.8, dil=diller(.6, 1.3, .6, (0, 0, 1.2), 2 / G, eks=2, per=2, maske=lambda P, t: ss(.1, .7, P[:, 2])), boya=dict(akis=0, eksen=(0, 1, 0), sik=(1.6, .6, 2.6, 0), yat=(0, 1.2, 0, 0), dil_boy=.36, katman=7, isi=-.06, boya=(1.3, .6, .45, .3)))
    T.kor(.07, .22)
    T.iz(lambda x, y, r, a, g: np.clip(ss(.45, .68, .5 + .5 * np.sin(2 * a + r * 15 + 1.5 * g(3, 5))) * ss(.98, .85, r) * .95 + ss(.28, .1, r), 0, 1), lambda x, y, r, a, g: ss(.86, .99, np.sin(2 * a + r * 15 + 1.5 * g(3, 5))) * ss(.9, .5, r) * ss(.4, .55, g(7, 3)), n=640)
    T.bitir()


if __name__ == '__main__': calistir(globals())
