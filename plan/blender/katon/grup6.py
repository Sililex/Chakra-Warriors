"""Grup 6 - patlama ve bulut (ileri +Y, yukarı +Z; metre)"""
import sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from alev_akisi import *
TP = 2 * np.pi


def j_katon_enshin_bakuha():
    """Enshin Bakuha: yer çatlar, yarıklardan 12 m'lik alev sütunu fışkırır, tepesi şemsiye gibi açılır; içinde koyu kaya levhaları savrulur."""
    T = Teknik('katon_enshin_bakuha'); S = 1.5
    R = np.random.RandomState(4); tas = [(R.uniform(0, TP), R.uniform(3.5, 7.0), R.uniform(9, 17), R.uniform(.32, .78), R.uniform(0, 6)) for _ in range(20)]
    def f(al, t):
        on = 1 - np.exp(-t * 7); so = ss(.65, S, t); H = 12.0 * on; dus = 3.0 * so
        for j in range(9):                                                                                            # dıştaki fıskiye kolları: taban 2 m, tepede dışa devrilir
            w = np.linspace(0, 1, 34); a = j * TP / 9 + .5 * w + .3 * np.sin(j * 2.2); h = H * (.72 + .28 * np.sin(j * 1.9 + 1) ** 2); ac = (2.1 + .5 * w + 2.9 * np.clip((w - .66) / .34, 0, 1) ** 1.8 * on); z = h * np.sin(w * 1.75) / 1. - dus * w
            yol_damga(al, yig([np.cos(a) * ac, np.sin(a) * ac, .1 + z], 1), (1.12 * (1 - .42 * w) * np.clip((1 - w) * 5, .05, 1) ** .6) * (1 - .75 * so), 1.3 - .55 * w - .6 * so, yig([np.cos(a) * 2 * w, np.sin(a) * 2 * w, 13 * (1 - on) + 3 + 0 * w], 1), 0, 2)
        w = np.linspace(0, 1, 30); yol_damga(al, yig([.4 * np.sin(w * 5 + t * 6), .4 * np.cos(w * 5 + t * 6), H * 1.04 * w], 1), 1.9 * (1 - .45 * w) * (1 - .8 * so), 1.4 - .4 * w - .6 * so, (0, 0, 10), 0, 2)
        for j in range(12):                                                                                           # çatlak çevresinde dışa yatan kısa alev perdesi
            a = j * TP / 12 + .2; q = np.linspace(0, 1, 12); b = (2.4 + 1.0 * np.sin(j * 2.6)) * on * (1 - .8 * so); rr = 2.6 + 2.6 * q ** 1.4 * on; yol_damga(al, yig([np.cos(a + .25 * q) * rr, np.sin(a + .25 * q) * rr, b * np.sin(q * 2.0)], 1), .62 * (1 - q) ** .6 * (1 - .7 * so) + .02, 1.2 - .5 * q - .6 * so, yig([np.cos(a) * 3, np.sin(a) * 3, 0 * q[0] + 4]), 0, 1)
    T.parca('sutun', 24, S, ((-8, -8, -.15), (8, 8, 14.6)), .22, .075, f, us=1.35, sogu=.22, zemin=0, adapt=.5, pay=1.1, dil=diller_isin(.75, 6, .28, (0, 0, -2), lambda t: 4 * t, yuk=.6, yir=lambda t: 1.0 * ss(.8, S, t)),
            boya=dict(akis=0, eksen=(0, 1, 0), sik=(1.5, .45, 5, .2), yat=(0, .9, 0, 0), c_kor=(.085, .030, .022), dil_boy=.46, katman=9, isi=-.12, boya=(1.35, .6, .42, .32), yirt_bas=.7))
    S2 = .5
    def fis(al, t):                                                                                                   # patlamadan önce çatlaklardan sızan ince fıskiyeler
        g = TP * t / S2
        for j in range(13): a = j * GA; r = .5 + 3.6 * np.sqrt(j / 13.); b = 1.1 * (.65 + .45 * np.sin(g * (1 + j % 2) + j * 2)); q = np.linspace(0, 1, 9); yol_damga(al, yig([np.cos(a) * r + .12 * np.sin(q * 5 + g + j), np.sin(a) * r + .12 * np.cos(q * 5 + g + j), b * q], 1), .15 * (1 - q) ** .8 + .014, 1.35 - .6 * q, (0, 0, 4))
    T.parca('fiskiye', 8, S2, ((-4.8, -4.8, -.1), (4.8, 4.8, 2.0)), .075, .025, fis, dongu=True, sogu=.9, zemin=0, adapt=.5, pay=.25, dil=diller(.12, 3, 1., (0, 0, 1.1), 2 / S2, eks=2, per=2), boya=dict(akis=0, eksen=(0, 1, 0), sik=(4, 1, 4, 0), yat=(0, .7, 0, 0), dil_boy=.12, katman=5))
    P = []                                                                                                            # köşeli kızıl kaya levhaları: oyunda savrulur
    for k in range(8):
        rg = np.random.RandomState(30 + k); n = 7; a = np.sort(rg.uniform(0, TP, n)); rr = rg.uniform(.38, .62, n); V = []; F = []; C = []
        for z, q in ((-.30, .82), (-.12, 1.), (.16, .94), (.30, .70)):
            for i_ in range(n): V.append((np.cos(a[i_]) * rr[i_] * q * 1.25, np.sin(a[i_]) * rr[i_] * q, z * (.8 + .3 * rg.rand()))); t_ = .75 + .3 * (z > 0); C.append((.36 * t_, .105 * t_, .045 * t_))
        for l in range(3):
            for i_ in range(n): F.append((l * n + i_, l * n + (i_ + 1) % n, (l + 1) * n + (i_ + 1) % n, (l + 1) * n + i_))
        F += [tuple(range(n))[::-1], tuple(range(3 * n, 4 * n))]; P.append((V, F, C))
    T.kati('kaya', P, aci=12); T.kor(.09, .26)
    def ct(x, y, r, a, g): q = a + .55 * (g(3.5, 8) - .5) * 2 * r; k = np.abs(np.sin(q * 4.5)) * (r + .02); h = np.abs((r * 3.2 + .5 * (g(4, 3) - .5)) % 1 - .5) + .35 * ss(.3, 0, np.abs(np.sin(q * 9))); return np.minimum(k * .55, .12 + .3 * h * (g(5, 12) > .52))
    T.iz(lambda x, y, r, a, g: np.clip(ss(.10, .02, ct(x, y, r, a, g)) * ss(1, .85, r) + ss(.42, .25, r) * .9, 0, 1), lambda x, y, r, a, g: ss(.045, .008, ct(x, y, r, a, g)) * ss(.98, .6, r), n=640)
    T.bitir()


def j_katon_suyaki():
    """Suyaki: yerden içe kıvrılan on altı alev kaburgası hedefi fırın gibi kapatır. Raiton kafesi varsa gerçek kil fırın (16 dilim, yarıklarından ateş)."""
    T = Teknik('katon_suyaki'); S = 1.0
    def f(al, t):
        g = TP * t / S
        for j in range(9):
            a = j * TP / 9; w = np.linspace(0, 1, 26); H = 2.0 + .35 * np.sin(g + j * 1.9); r = 2.2 * np.cos(w * 1.28) ** .75 + .12; aa = a + .16 * np.sin(g + j * 2.4) * w + .35 * w ** 2
            yol_damga(al, yig([np.cos(aa) * r, np.sin(aa) * r, .1 + H * np.sin(w * 1.45)], 1), .22 * (1 - w) ** .6 * (1 + .2 * np.sin(w * 9 - g + j)) + .02, 1.25 - .7 * w, (0, 0, 3), 0, 1)
        for j in range(22): a = j * GA; r = 2.5 * np.sqrt((j + .5) / 22); b = .55 + .3 * np.sin(g + j * 2.2); q = np.linspace(0, 1, 7); yol_damga(al, yig([np.cos(a) * r, np.sin(a) * r, b * q], 1), .33 * (1 - q) ** .8 + .015, .85 - .55 * q, (0, 0, 2))
    T.parca('ocak', 12, S, ((-3.7, -3.7, -.1), (3.7, 3.7, 4.0)), .1, .035, f, dongu=True, sogu=.45, zemin=0, adapt=.5, pay=.5, dil=diller(.34, 2, .8, (0, 0, 1.15), 2 / S, eks=2, per=2, ince=.4), boya=dict(akis=0, eksen=(0, 1, 0), sik=(2.6, .8, 3, 0), yat=(0, .9, 0, 0), dil_boy=.22, katman=7, isi=-.04, boya=(1.2, .6, .45, .3)))
    def ic(al, t):                                                                                                    # kil fırının içindeki ateş (birim yarıçap, boy 1)
        g = TP * t / S
        for j in range(20): a = j * GA; r = .78 * np.sqrt((j + .5) / 20); b = .62 + .22 * np.sin(g + j * 2.2); q = np.linspace(0, 1, 8); yol_damga(al, yig([np.cos(a) * r * (1 - .3 * q), np.sin(a) * r * (1 - .3 * q), b * q], 1), .15 * (1 - q) ** .7 + .006, 1.35 - .6 * q, (0, 0, 1))
    T.parca('ic', 10, S, ((-1, -1, -.04), (1, 1, 1.15)), .036, .014, ic, dongu=True, sogu=1.2, zemin=0, adapt=.5, pay=.12, dil=diller(.08, 5, 2, (0, 0, 1.1), 2 / S, eks=2, per=2), boya=dict(akis=0, eksen=(0, 1, 0), sik=(5, 2, 3, 0), yat=(0, .9, 0, 0), dil_boy=.06, katman=5))
    def yarik(al, t):                                                                                                 # dört yarıktan ve tepeden taşan diller (kil kubbe ölçüsünde)
        g = TP * t / S
        for j in range(4):
            for i in range(5): a = j * TP / 4 + TP / 32 * 0 + (i - 2) * .055; q = np.linspace(0, 1, 8); b = .34 * (.75 + .35 * np.sin(g + i * 2.1 + j)); r = .86 + .20 * np.sin(q * 1.9); yol_damga(al, yig([np.cos(a) * r, np.sin(a) * r, .56 + b * q ** 1.2], 1), .05 * (1 - q) ** .7 + .006, 1.3 - .6 * q, (0, 0, 1))
        for i in range(7): a = i * GA; q = np.linspace(0, 1, 8); b = .5 * (.7 + .35 * np.sin(g + i * 1.7)); yol_damga(al, yig([np.cos(a) * .12 * (1 + q), np.sin(a) * .12 * (1 + q), .95 + b * q], 1), .065 * (1 - q) ** .7 + .006, 1.2 - .6 * q, (0, 0, 1))
    T.parca('yarik', 10, S, ((-1.25, -1.25, .4), (1.25, 1.25, 1.75)), .03, .010, yarik, dongu=True, sogu=1.2, adapt=.5, pay=.12, dil=diller(.06, 5, 2, (0, 0, 1.1), 2 / S, eks=2, per=2), boya=dict(akis=0, eksen=(0, 1, 0), sik=(5, 2, 3, 0), yat=(0, .9, 0, 0), dil_boy=.05, katman=5))
    P = []; rng = np.random.RandomState(2)                                                                            # kil dilimler: birim yarıçap, boy 1; her dördüncü dilimde yarık pencere, ortasında dikey nervür
    for k in range(16):
        V, F, C = [], [], []
        def blok(z0, z1, nz=8, na=5):
            o = len(V); U = np.linspace(-.5, .5, na) * .985
            for kat in (1.0, .90):
                for i in range(nz):
                    ph = z0 + (z1 - z0) * i / (nz - 1)
                    for u in U:
                        a = (k + u) * TP / 16; nr = 1 + (.035 * np.exp(-(u / .10) ** 2) - .022 * (abs(u) > .45)) * (kat == 1); rr = np.cos(ph * 1.47) ** .5 * kat * nr; V.append((np.cos(a) * rr, np.sin(a) * rr, np.sin(ph * 1.47) * (1 if kat == 1 else .95))); g = 1 - .35 * (abs(u) > .45) - .18 * (1 - ph) + .10 * rng.rand(); C.append((.34 * g, .37 * g, .43 * g) if kat == 1 else (.8, .28, .05))
            I = lambda q, i, j: o + (q * nz + i) * na + j
            for i in range(nz - 1):
                for j in range(na - 1): F.append((I(0, i, j), I(0, i, j + 1), I(0, i + 1, j + 1), I(0, i + 1, j))); F.append((I(1, i, j), I(1, i + 1, j), I(1, i + 1, j + 1), I(1, i, j + 1)))
            for i in range(nz - 1): F.append((I(0, i, 0), I(0, i + 1, 0), I(1, i + 1, 0), I(1, i, 0))); F.append((I(0, i, na - 1), I(1, i, na - 1), I(1, i + 1, na - 1), I(0, i + 1, na - 1)))
            for j in range(na - 1): F.append((I(0, 0, j), I(1, 0, j), I(1, 0, j + 1), I(0, 0, j + 1))); F.append((I(0, nz - 1, j), I(0, nz - 1, j + 1), I(1, nz - 1, j + 1), I(1, nz - 1, j)))
        if k % 4 == 0: blok(0, .40, 6); blok(.60, .95, 5)
        else: blok(0, .95, 10)
        P.append((V, F, C))
    T.kati('dilim', P); P = []; rng = np.random.RandomState(7)                                                        # kafes yokken: yerden kabaran pişmiş toprak dilimler (yarım fırın), tepeleri kırık
    for k in range(18):
        V, F, C = [], [], []; na, nz = 6, 7; ust = rng.uniform(.30, .62, na) * (1 if k % 3 else .72); U = np.linspace(-.47, .47, na)
        for kat in (1., .91):
            for i in range(nz):
                for j, u in enumerate(U): ph = ust[j] * i / (nz - 1); a = (k + u) * TP / 18; rr = np.cos(ph * 1.47) ** .5 * kat * (1 + .02 * np.sin(k * 5 + i * 2)); V.append((np.cos(a) * rr, np.sin(a) * rr, np.sin(ph * 1.47))); g = (.62 + .5 * i / nz) * (.85 + .3 * rng.rand()) * (.55 if abs(u) > .45 else 1); C.append((.36 * g, .135 * g, .065 * g) if kat == 1 else (1.0, .22 * (1.3 - ph), .03))
        I = lambda q, i, j: (q * nz + i) * na + j
        for i in range(nz - 1):
            for j in range(na - 1): F.append((I(0, i, j), I(0, i, j + 1), I(0, i + 1, j + 1), I(0, i + 1, j))); F.append((I(1, i, j), I(1, i + 1, j), I(1, i + 1, j + 1), I(1, i, j + 1)))
            F.append((I(0, i, 0), I(0, i + 1, 0), I(1, i + 1, 0), I(1, i, 0))); F.append((I(0, i, na - 1), I(1, i, na - 1), I(1, i + 1, na - 1), I(0, i + 1, na - 1)))
        for j in range(na - 1): F.append((I(0, nz - 1, j), I(0, nz - 1, j + 1), I(1, nz - 1, j + 1), I(1, nz - 1, j)))
        P.append((V, F, C))
    T.kati('toprak', P); T.kor(.06, .26)
    T.iz(lambda x, y, r, a, g: np.clip(ss(.98, .86, r) * (.55 + .5 * g(6, 4)) + ss(.06, .02, abs(r - .82)), 0, 1), lambda x, y, r, a, g: np.maximum(ss(.05, .01, abs(np.sin(a * 8)) * r) * ss(.15, .3, r) * ss(.85, .7, r), ss(.03, .005, abs(r - .80))) * ss(.35, .5, g(6, 3)), n=512)
    T.bitir()


def j_katon_hiuchi_yagura():
    """Hiuchi Yagura: yere düşen çakmaktan doğan, geniş bantlarla sarılı 11 m'lik huni; çevresinde beyaz-sarı halka yaylar döner, sonunda çöküp yayılır."""
    T = Teknik('katon_hiuchi_yagura'); S = .6
    def f(al, t):
        d = TP * t / S
        w = np.linspace(0, 1, 44); R0 = .45 + 1.35 * w ** 1.5; yol_damga(al, yig([.25 * np.sin(w * 6 - d), .25 * np.cos(w * 6 - d), .1 + 10.2 * w], 1), R0 * np.clip((1 - w) * 5, .2, 1) ** .4, 1.3 - .45 * w, (0, 0, 6), 0, 3)
        w = np.linspace(0, 1, 210); a = d + w * TP * 4.0; R = .62 + 2.25 * w ** 1.4; yol_damga(al, yig([np.cos(a) * R, np.sin(a) * R, .15 + 11.0 * w], 1), (.26 + .62 * w) * np.clip((1 - w) * 9, .04, 1) ** .7, 1.1 - .45 * w, yig([-np.sin(a) * 6, np.cos(a) * 6, 0 * a + 3], 1), 0, 9)
        for i in range(6):                                                                                            # tepede yalayan diller
            q = np.linspace(0, 1, 12); a = d + i * TP / 6 + q * 1.0; rr = 2.2 + 1.5 * q; yol_damga(al, yig([np.cos(a) * rr, np.sin(a) * rr, 9.8 + (1.6 + .7 * np.sin(i * 2.)) * q], 1), .5 * (1 - q) ** .7 + .03, .75 - .5 * q, (0, 0, 4))
    T.parca('huni', 10, S, ((-5, -5, -.12), (5, 5, 13.6)), .17, .06, f, dongu=True, sogu=.4, zemin=0, adapt=.5, pay=.9, dil=diller(.55, 1.2, .5, (0, 0, 1.1), 2 / S, eks=2, per=2, ince=.4), boya=dict(akis=2, sik=(1.5, 1.4, 4, .5), yat=(0, .8, 0, -.8), dil_boy=.34, katman=8, isi=-.06, boya=(1.3, .6, .42, .32)))
    def hal(al, t):                                                                                                   # üç eğik ak yay: ortası kalın, uçları iğne
        d = TP * t / S
        for k, (z, r, eg, u) in enumerate([(2.4, 3.1, .16, 4.2), (4.9, 3.9, -.14, 4.6), (7.4, 4.8, .12, 4.0)]): w = np.linspace(0, 1, 110); a = d * (1 if k != 1 else 1) + k * 2.2 + w * u; yol_damga(al, yig([np.cos(a) * r, np.sin(a) * r, z + np.sin(a - d) * r * eg], 1), .20 * np.sin(np.pi * w) ** .8 + .012, 1.5 - .25 * (1 - np.sin(np.pi * w)), yig([-np.sin(a) * 5, np.cos(a) * 5, 0 * a], 1), 0, 5)
    T.parca('halka', 10, S, ((-5.4, -5.4, 1.2), (5.4, 5.4, 8.8)), .085, .02, hal, dongu=True, sogu=.5, adapt=.5, pay=.25, dil=diller(.12, 2, 1.5, (0, 0, .7), 2 / S, eks=2, per=2), boya=dict(akis=2, sik=(3, .7, 5, 0), yat=(0, .3, 0, -.8), dil_boy=.10, katman=5, isi=.1, boya=(.9, .4, .5, .2)))
    S2 = .95
    def yik(al, t):                                                                                                   # çöküş: huni aşağı akar, taban halka gibi yuvarlanıp dışa yayılır
        ak = np.clip(t / .34, 0, 1); on = 1 - np.exp(-np.maximum(t - .12, 0) * 6); so = ss(.45, S2, t)
        if ak < 1: w = np.linspace(0, 1, 30); H = 10.5 * (1 - ak ** 1.6); yol_damga(al, yig([.5 * np.sin(w * 6 + t * 9), .5 * np.cos(w * 6 + t * 9), .3 + H * w], 1), (1.5 + .9 * w) * (1 - .35 * ak), 1.25 - .5 * w, (0, 0, -16))
        for j in range(26):
            a = j * TP / 26; R = .6 + 4.4 * on; q = np.linspace(0, 1, 12); b = (1.5 + .5 * np.sin(j * 2.7)) * (.35 + .65 * on) * (1 - .75 * so); ph = q * 4.0; r = R + .62 * b * np.cos(ph + 2.2) - .2; yol_damga(al, yig([np.cos(a + .10 * q) * r, np.sin(a + .10 * q) * r, .25 + .62 * b * (1 + np.sin(ph - .9))], 1), .48 * (1 - q) ** .5 * (1 - .75 * so) + .02, 1.25 - .6 * q - .6 * so, yig([np.cos(a) * 6, np.sin(a) * 6, 1]), 0, 1)
        for j in range(16): a = j * GA; r = 3.4 * on * np.sqrt(j / 16.); al.damga(np.array([np.cos(a) * r, np.sin(a) * r, .25]), .8 * (1 - .8 * so), 1.1 - .7 * so, .5, (0, 0, 1))
    T.parca('cokus', 18, S2, ((-7, -7, -.12), (7, 7, 13.4)), .19, .07, yik, us=1.2, sogu=.35, zemin=0, adapt=.5, pay=.8, dil=diller_isin(.5, 7, .5, (0, 0, 0), lambda t: 2.5 * t, yuk=.5, yir=lambda t: .8 * ss(.5, S2, t)), boya=dict(akis=1, eksen=(0, 0, 0), sik=(6, .6, 3, 0), yat=(0, .7, 0, 0), dil_boy=.34, katman=8, isi=-.04, boya=(1.3, .6, .42, .3)))
    def kutu(c, b, r): x, y, z = b; V = [(c[0] + sx * x / 2, c[1] + sy * y / 2, c[2] + sz * z / 2) for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)]; return V, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], [r] * 8
    V, F, C = [], [], []                                                                                              # çakmak: gövde, oluklar, açık kapak, çark, siperlik
    for c, b, r in [((0, 0, 0), (.10, .05, .13), (.42, .44, .50)), ((0, 0, -.045), (.104, .054, .012), (.22, .20, .16)), ((0, 0, .045), (.104, .054, .010), (.55, .42, .16)), ((.078, 0, .105), (.05, .05, .10), (.36, .38, .44)), ((-.012, 0, .085), (.05, .036, .04), (.60, .60, .62)), ((-.036, 0, .10), (.022, .022, .026), (.20, .20, .22))]:
        v, f_, r_ = kutu(c, b, r); o = len(V); V += v; F += [tuple(i + o for i in q) for q in f_]; C += r_
    T.kati('cakmak', [(V, F, C)]); T.kor(.065, .30)
    T.iz(lambda x, y, r, a, g: np.clip(ss(.45, .65, .5 + .5 * np.sin(a + r * 16 + g(3, 5))) * ss(.98, .85, r) + ss(.3, .12, r), 0, 1), lambda x, y, r, a, g: ss(.88, .99, np.sin(a + r * 16 + g(3, 5))) * ss(.95, .5, r) * ss(.4, .55, g(7, 3)))
    T.bitir()


def loblar(n, sd, en=2.5, boy=11.5):
    """ağızdan ileri uzanan kül gövdesinin topakları: (yer, yarıçap, varış sn); Haisekishō'nun külü ve ateşi AYNI topakları kullanır"""
    R = np.random.RandomState(sd); o = []
    for i in range(n):
        u = ((i + .5) / n) ** .85; y = 1.2 + boy * u; g = en * (.35 + .9 * u ** .7) * (1 - .25 * ss(.85, 1, u)); a = R.uniform(0, TP); r = np.sqrt(R.uniform(0, 1)); o.append((np.array([np.cos(a) * r * g, y + R.uniform(-.5, .5), abs(.9 * u + np.sin(a) * r * g * .62) + .45]), R.uniform(.75, 1.25) * (.55 + .75 * u), u))
    return o


GRI = dict(c_beyaz=(.50, .48, .46), c_sari=(.34, .32, .31), c_turuncu=(.215, .205, .20), c_kizil=(.125, .118, .116), c_kor=(.055, .050, .050))


def j_sarutobi_haisekisho():
    """Haisekishō: ağızdan karnabahar gibi kabaran kül; dişler çakınca aynı topaklar önden arkaya tutuşup sarı alev kubbesine şişer, sonra delik deşik söner."""
    T = Teknik('sarutobi_haisekisho'); S = 1.9; LB = loblar(58, 5)
    def kul(al, t):
        for i, (p, r, u) in enumerate(LB):
            q = np.clip((t - .42 * u) / .38, 0, 1); q = 1 - (1 - q) ** 2.4
            if q <= .01: continue
            e = np.array([0, .3, 0]); y = e + (p - e) * q + [.12 * np.sin(t * 2 + i), .25 * max(0, t - .8), .10 * np.sin(t * 1.6 + i * 2) + .12 * t]; al.damga(y, r * (.18 + .82 * q) * (1 + .07 * np.sin(t * 2.4 + i * 1.7)), .60 + .26 * np.sin(i * 2.3) - .12 * (p[2] < 1), .5, (0, .5, .5))
        if t < .95: w = np.linspace(0, 1, 16); g = 1 - ss(.6, .95, t); yol_damga(al, yig([0 * w, .1 + 3.2 * w * min(1, t * 6), .05 * w + .15 * w * w], 1), (.12 + .75 * w) * g + .02, .6, (0, 6, 0))
    T.parca('kul', 26, S, ((-6, -.4, -1.7), (6, 15.6, 6.4)), .21, .10, kul, us=1.5, sogu=.05, adapt=.5, pay=.6, dil=diller_isin(.35, 5, .5, (0, 6, 0), lambda t: .6 * t, yuk=.3, alt=.3, ust=.7), boya=dict(akis=1, eksen=(0, .5, -6), sik=(5, .7, .6, 0), yat=(0, .15, 0, 0), dil_boy=.22, katman=6, isi=0, boya=(.55, .55, .10, .12), yirt_bas=.9, **GRI))
    S2 = 1.45; n = 34; D = [np.array([np.cos(i * GA) * np.sqrt(1 - ((i + .5) / n * 2 - 1) ** 2), np.sin(i * GA) * np.sqrt(1 - ((i + .5) / n * 2 - 1) ** 2), (i + .5) / n * 2 - 1]) for i in range(n)]
    def pat(al, t):
        so = ss(.55, S2, t)
        for i, (p, r, u) in enumerate(LB):
            q = np.clip((t - .30 * u) / .20, 0, 1); q = 1 - (1 - q) ** 2
            if q <= .01: continue
            k = (1.02 + .42 * np.sin(q * np.pi * .5)) * (1 - .62 * so); c = p + [0, .3, .2 + 1.4 * so * (.5 + .5 * np.sin(i))]; al.damga(c, r * k * .86, 1.30 - .62 * so - .12 * np.sin(i * 1.7), .5, (p[0] * .6, 1, 2.2))
            for j in range(3): d = D[(i * 3 + j * 11) % n]; d = d * [1, 1, .8]; al.damga(c + d * r * k * .74, r * k * (.40 + .10 * np.sin(i + j * 2)), 1.05 - .6 * so, .5, d * 3)
    T.parca('patla', 26, S2, ((-7.2, -1.6, -1.7), (7.2, 17, 8.6)), .23, .085, pat, us=1.35, sogu=.16, adapt=.5, pay=.7, dil=diller_isin(.42, 6, .5, (0, 6, -.5), lambda t: 1.6 * t, yuk=.4, yir=lambda t: 1.1 * ss(.65, S2, t)), boya=dict(akis=1, eksen=(0, 0, -6), sik=(6, .7, 2, 0), yat=(0, .5, 0, 0), dil_boy=.30, katman=8, isi=.02, boya=(1.35, .6, .42, .22), yirt_bas=.55))
    T.kor(.06, .24)
    T.iz(lambda x, y, r, a, g: ss(.35, .6, .5 + .6 * (g(4, 8) - .5) + .4 * (g(9, 3) - .5)) * ss(1, .75, np.hypot(x / (.45 + .4 * ss(-1, .4, y)), np.maximum(abs(y) - .1, 0) / .9)), lambda x, y, r, a, g: ss(.06, .01, abs(g(6, 5) - .5)) * ss(.8, .4, r), n=512)
    T.bitir()


def j_katon_haijingakure_no_jutsu():
    """Haijingakure: içi kor damarlı kül bulutu merkezden ışınsal dilimlerle açılır, kullanıcıyı örter; kenarları közlenerek dağılır."""
    T = Teknik('katon_haijingakure_no_jutsu'); S = 3.9; R = np.random.RandomState(9)
    KL = dict(c_beyaz=(2.3, .70, .04), c_sari=(1.35, .22, .015), c_turuncu=(.21, .185, .175), c_kizil=(.115, .100, .097), c_kor=(.045, .038, .037)); LB = [(R.uniform(0, TP), np.sqrt(R.uniform(.02, 1)) * 4.0, R.uniform(.75, 1.3), R.uniform(0, 1)) for _ in range(52)]
    def f(al, t):
        on = 1 - np.exp(-t * 3.6); so = ss(2.5, S, t)
        for i, (a, r, b, h) in enumerate(LB):
            a = a + .16 * t * (1 - r / 6); rr = r * on + .35 * t * .4; z = (.5 + 2.3 * h * (1 - .45 * r / 4)) * (.35 + .65 * on) + .18 * t; al.damga(np.array([np.cos(a) * rr, np.sin(a) * rr, z]), b * (.3 + .7 * on) * (1 - .55 * so), .18 + .14 * np.sin(i * 2.1), .5, (np.cos(a), np.sin(a), .5))
        for j in range(11):                                                                                           # közlü damarlar: topakların arasından çıkan ince ışınsal diller
            a = j * TP / 11 + .2 * np.sin(j * 3.) + .12 * t; w = np.linspace(0, 1, 26); q = on * (3.9 + .4 * np.sin(j * 2)); aa = a + .16 * np.sin(w * 7 + j + t); yol_damga(al, yig([np.cos(aa) * (.6 + q * w), np.sin(aa) * (.6 + q * w), .18 + 1.7 * np.sin(w * 2.6) * (.4 + .6 * np.sin(j * 1.8) ** 2)], 1), (.055 * np.sin(np.pi * (.08 + .9 * w)) ** .7) * (1 - .6 * so) + .015, 1.0 - .2 * w, (0, 0, 1.2), 0, 2)
    T.parca('kul', 34, S, ((-7, -7, -.1), (7, 7, 5.2)), .17, .045, f, us=1.5, sogu=.0, zemin=0, adapt=.5, pay=.6, dil=diller_isin(.38, 5, .5, (0, 0, -1), lambda t: .8 * t, yuk=.4, alt=.3, ust=.7), boya=dict(akis=1, eksen=(0, -1, 0), sik=(6, .6, .6, 0), yat=(0, .25, 0, 0), dil_boy=.26, katman=6, isi=0, boya=(.42, .40, .06, .10), yirt_bas=.72, **KL))
    T.kor(.05, .16)
    T.iz(lambda x, y, r, a, g: .75 * ss(1, .5, r) * (.6 + .5 * g(5, 4)), lambda x, y, r, a, g: ss(.05, .008, np.abs(np.sin(a * 3.5 + 1.4 * (g(3, 8) - .5) * r)) * r * .5) * ss(.95, .6, r) * ss(.05, .15, r), n=512)
    T.bitir()


if __name__ == '__main__': calistir(globals())
