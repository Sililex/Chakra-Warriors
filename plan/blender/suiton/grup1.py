"""Suiton grup 1 - Suiryūdan, Suijinheki, Suikōdan, Daibakufu, Teppōdama. Birim metre, ileri = +Y, yukarı = +Z.
blender -b --python grup1.py -- [id...]   (kaynak kareleri: _tmp/vs/s_*.jpg, suiton.mp4 BViVO8uOpcE)"""
import sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from su_akisi import *
from kopekbaligi import Kopekbaligi


def ayna(al, p, r, k, sd=.5, v=(0, 0, 0)):
    for s in (1, -1): al.damga(np.array(p, float) * [s, 1, 1], r, k, sd, v)


def cene(a, m=(0, -.15, -.05)):
    """alt çene: menteşe çevresinde a radyan açılır (+Y burun, +Z tepe)"""
    c, s = np.cos(a), np.sin(a); m = np.array(m, float)
    return lambda P: np.array([m + [q[0], (q[1] - m[1]) * c + (q[2] - m[2]) * s, -(q[1] - m[1]) * s + (q[2] - m[2]) * c] for q in np.atleast_2d(np.array(P, float))])


def tutam(al, kok, yon, L, r0, t, S, faz=0., dal=.18, k0=.15, k1=1.0, n=10, kiv=0.):
    """geriye akan su tutamı (yele, boynuz, bıyık): kökte berrak, ucunda köpük; dalgası zamanla kuyruğa koşar"""
    kok = np.array(kok, float); yon = np.array(yon, float); yon /= np.linalg.norm(yon)
    yan = np.cross(yon, [0, 0, 1.]); yan = yan / (np.linalg.norm(yan) + 1e-6) if np.linalg.norm(yan) > 1e-3 else np.array([1., 0, 0]); ust = np.cross(yan, yon)
    w = np.linspace(0, 1, n); f = TP * t / S + faz
    p = kok + np.outer(w * L, yon) + np.outer(dal * L * w ** 1.4 * np.sin(f - w * 5.5), yan) + np.outer(dal * .6 * L * w ** 1.4 * np.cos(f - w * 4.5) + kiv * L * w ** 2, ust)
    yol_damga(al, p, r0 * (1 - w) ** .75 + .018, k0 + (k1 - k0) * w ** 1.6, -yon * 1.5)


# ================================================================ Suiryūdan
def j_suiton_suiryuudan():
    """Suiryūdan (suiton.mp4 0:19-0:43, 10:11): gölden yükselen su, uzun ejder; soluk yeşilimsi mavi gövde, içinden akan beyaz damarlar,
    beyaz kontur, sarı göz; geriye yatık boynuz-yüzgeçler ve akan yele. Hedefe dalınca dev su sıçraması."""
    T = Teknik('suiton_suiryuudan'); S = .9
    def bas(al, t):
        f = TP * t / S; C = cene(.30 + .14 * np.sin(f))
        for p, r in [((0, -.55, .12), .56), ((0, -.15, .18), .52), ((0, .30, .16), .42), ((0, .72, .12), .32), ((0, 1.08, .10), .26), ((0, 1.40, .10), .23), ((0, 1.62, .12), .17)]:
            al.damga(np.array(p, float), r, .08, .5, (0, 0, 0))
        ayna(al, (.30, -.20, .05), .30, .10); ayna(al, (.16, 1.50, .26), .10, .25)                            # yanak, burun kanadı
        ayna(al, (.30, .42, .36), .15, .12)                                                                    # göz kemeri
        cizgi(al, [(.12, 1.25, .34), (.22, .80, .42), (.33, .40, .50), (.42, -.05, .62)], .085, .03, [.25, .35, .55], ayna=True, sert=0)
        for k in (1, -1):                                                                                     # iki uzun boynuz-yüzgeç, geriye yatık, ucu köpük
            tutam(al, (.26 * k, -.25, .55), (.22 * k, -1, .55), 2.3, .16, t, S, faz=k, dal=.06, k0=.2, k1=1.05, n=14, kiv=.12)
            tutam(al, (.36 * k, -.55, .30), (.55 * k, -1, .25), 1.5, .11, t, S, faz=1 + k, dal=.10, k0=.2, k1=1.0, n=12)
        for i in range(11):                                                                                   # yele: kafatasının arkasından akan su tutamları
            a = -.9 + 1.8 * i / 10; L = 1.5 + .7 * ((i * .618) % 1)
            tutam(al, (np.sin(a) * .42, -.75, .25 + np.cos(a) * .32), (np.sin(a) * .5, -1, np.cos(a) * .35 + .1), L, .14, t, S, faz=i * .9, dal=.16, k0=.15, k1=.95)
        for k in (1, -1):                                                                                     # bıyık
            tutam(al, (.18 * k, 1.45, -.02), (.75 * k, -.35, -.3), 2.4, .055, t, S, faz=2 * k, dal=.22, k0=.3, k1=1.0, n=16)
        for i, y in enumerate(np.linspace(.15, 1.45, 8)):                                                     # üst diş sırası: beyaz
            for k in (1, -1): cizgi(al, [(k * (.30 - .14 * (y - .15)), y, -.06), (k * (.28 - .14 * (y - .15)), y + .02, -.22 - .04 * (i % 2))], .045, .012, 1.0, sert=0)
        for p, r in [((0, -.05, -.24), .27), ((0, .35, -.28), .23), ((0, .75, -.27), .19), ((0, 1.10, -.23), .15), ((0, 1.32, -.20), .12)]:
            al.damga(C([p])[0], r, .10, .5, (0, 0, 0))
        for i, y in enumerate(np.linspace(.25, 1.25, 6)):
            for k in (1, -1): cizgi(al, C([(k * (.22 - .1 * (y - .25)), y, -.12), (k * (.21 - .1 * (y - .25)), y + .02, .03)]), .04, .012, 1.0, sert=0)
        for k in (1, -1): tutam(al, tuple(C([(.0, 1.2, -.38)])[0]), (.15 * k, -.6, -1), .9, .06, t, S, faz=k, dal=.2, k0=.3, k1=.95)   # sakal
        for k in (1, -1):                                                                                     # göz çukuru çizgisi + burun deliği
            th = np.linspace(0, TP, 26); al.murekkep(np.stack([k * (.335 + .02 * np.cos(th)), .47 + .14 * np.cos(th), .36 + .07 * np.sin(th)], 1), .012)
            al.murekkep(np.array([[k * .12, 1.55, .32], [k * .17, 1.48, .34], [k * .20, 1.40, .32]]), .014)
    T.parca('kafa', 10, S, ((-1.55, -3.2, -1.4), (1.55, 2.1, 2.1)), .05, .032, bas, dongu=True, adapt=.45, pay=.3,
            boya=dict(akis=0, eksen=(0, 0, 1), sik=(1.4, .45, 1.8, 0), yat=(0, 0, 0, 0), dil_boy=.05, katman=0))
    T.parca('goz', 2, S, ((-.6, .1, .1), (.6, .8, .6)), .02, .012, lambda al, t: [ayna(al, (.35, .47, .37), .075, 1.4), ayna(al, (.36, .53, .37), .06, 1.4)], dongu=True, adapt=.2, pay=.1,
            boya=dict(akis=0, eksen=(0, 0, 1), sik=(1, 1, 0, 0), yat=(0, 0, 0, 0), dil_boy=.0, katman=0))
    L = 16.; S2 = .9
    kal = lambda w: np.interp(w, [0, .05, .3, .65, .9, 1], [.62, .70, .78, .55, .22, .05])
    def govde(al, t):
        n = int(L / .16); w = np.linspace(0, 1, n); f = TP * t / S2
        yol_damga(al, np.stack([.05 * np.sin(f - w * 9), -L * w, .04 * np.cos(f - w * 7)], 1), kal(w), .06 + .1 * w, (0, -2, 0), 0, 1)
        for i in range(30):                                                                                   # sırt yüzgeçleri: ince, uzun, geriye yatık, ucu köpük
            u = (i + .4) / 30; b = 1.25 * kal(u) / .78 * (1 + .25 * np.sin(f + u * 14)); q = np.linspace(0, 1, 9)
            yol_damga(al, np.stack([.08 * np.sin(f + i) * q, -L * u - 1.3 * b * q ** 1.2, kal(u) * .8 + .75 * b * q - .25 * b * q ** 3], 1), .15 * b * (1 - q) ** 1.1 + .035, .15 + .8 * q ** 1.5, (0, -1, 0), u, u)
        for k in (1, -1):                                                                                     # yan saçaklar
            for i in range(10):
                u = (i + .7) / 12; b = .8 * kal(u) / .78; q = np.linspace(0, 1, 8)
                yol_damga(al, np.stack([k * (kal(u) * .85 + .8 * b * q), -L * u - 1.1 * b * q, -.2 * kal(u) - .3 * b * q ** 2 + .12 * np.sin(f + i * 1.7) * q], 1), .10 * (1 - q) ** 1.1 + .03, .2 + .8 * q ** 1.5, (0, -1, 0), u, u)
        q = np.linspace(0, 1, 10)                                                                             # kuyruk yüzgeci
        for k in (1, -1): yol_damga(al, np.stack([k * 1.1 * q + .2 * np.sin(f) * q, -L - .1 - .9 * q, .3 * q * np.sin(f + k)], 1), .14 * (1 - q) + .02, .3 + .7 * q, (0, -1, 0), 1, 1)
    T.parca('boyun', 12, S2, ((-2.1, -L - 1.3, -1.6), (2.1, .4, 2.6)), .07, .045, govde, dongu=True, adapt=.5, pay=.3,
            boya=dict(akis=0, eksen=(0, 0, 1), sik=(1.3, .38, 2.6, 0), yat=(0, 0, 0, 0), dil_boy=.04, katman=0, yol_boy=L))
    K1 = 1.25
    def kaynak(al, t):                                                                                        # yerden kabaran su, burularak göğe sütun olur
        sis = ss(0, .3, t); yuk = ss(.18, .75, t); dus = ss(.85, K1, t)
        for i in range(18):
            a = i * GA; R = (1.2 + 1.6 * ((i * .618) % 1)) * (.4 + .6 * sis); al.damga(np.array([np.cos(a) * R, np.sin(a) * R, .1]), (.55 + .3 * sis) * (1 - .6 * dus), .12 + .45 * ss(.7, 1, R / 2.8), .5, (np.cos(a) * 2, np.sin(a) * 2, 0))
        for k in range(3):
            w = np.linspace(0, 1, 30); a = k * TP / 3 + w * 4.0 + t * 7; H = 6.5 * yuk * (1 - .55 * dus); R = (1.3 - .9 * w) * (1 - .4 * yuk)
            yol_damga(al, np.stack([np.cos(a) * R, np.sin(a) * R, H * w], 1), (.55 - .35 * w) * (.3 + .7 * sis) * (1 - .7 * dus), .1 + .8 * w ** 3, np.stack([-np.sin(a) * 5, np.cos(a) * 5, 0 * w + 8], 1), k / 3, k / 3 + .3)
        for i in range(14):                                                                                   # dökülen dış halka köpüğü
            a = i * TP / 14 + .2; d = max(0, t - .5); R = 2.4 + 3 * d; z = max(0, 1.6 * np.sin(np.pi * min(1, d / .7)))
            if d > 0: al.damga(np.array([np.cos(a) * R, np.sin(a) * R, z]), .24 * (1 - dus * .7), .8, .3, (np.cos(a) * 4, np.sin(a) * 4, 2))
    T.parca('kaynak', 18, K1, ((-5.6, -5.6, -.2), (5.6, 5.6, 7.4)), .13, .08, kaynak, zemin=0, adapt=.5, pay=.3,
            boya=dict(akis=0, eksen=(0, 1, 0), sik=(1.2, .5, 2.4, .6), yat=(0, 0, 0, 0), dil_boy=.04, katman=0))
    K2 = 1.7
    def carp(al, t):                                                                                          # ejderin çöküşü: ortada göğe fışkıran sütun, çevresinde taç gibi açılan su perdeleri, yerde yayılan halka
        on = 1 - np.exp(-t * 4.5); dus = ss(.55, K2, t); u = np.linspace(0, 1, 12)
        H = 7.5 * np.sin(np.pi * min(1, t / 1.1)) ** .7
        yol_damga(al, np.stack([.15 * np.sin(u * 9 + t * 8), .15 * np.cos(u * 7), H * u], 1), (1.5 - .9 * u) * (1 - .6 * dus) * on, .2 + .8 * u ** 2, (0, 0, 9 - 16 * t))
        for i in range(34):                                                                                   # taç perdeleri: halkadan dışa-yukarı fışkırıp dışa devrilir
            a = i * TP / 34 + .3 * np.sin(i * 2.7); R0 = 1.6 + 1.2 * on; h = (3.8 + 1.8 * ((i * .618) % 1)) * on * (1 - .5 * dus); w = np.linspace(0, 1, 10)
            R = R0 + (1.2 + 1.8 * w ** 1.5) * on * w + 2.2 * dus * w; z = h * np.sin(np.pi * .5 * w) - (2.6 * dus * w ** 2 + 1.5 * w ** 3 * dus)
            yol_damga(al, np.stack([np.cos(a) * R, np.sin(a) * R, np.maximum(z, .05)], 1), (.42 - .30 * w) * (1 - .45 * dus), .3 + .75 * w ** 1.4, np.stack([np.cos(a) * 6 * w, np.sin(a) * 6 * w, 5 - 12 * t + 0 * w], 1), (i % 2) * .5, .5)
        for i in range(64):                                                                                   # yerde yayılan halka dalga (kesintisiz)
            a = i * TP / 64; R = 2 + 7.5 * (1 - np.exp(-t * 2.0)); rr = (.18 + .34 * np.sin(i * .83 + 1) ** 2 + .1 * np.sin(i * 2.9)) * (1 - .8 * dus); al.damga(np.array([np.cos(a) * R, np.sin(a) * R, .05]), rr, .5 + .45 * np.sin(i * 1.3) ** 2, .4, (np.cos(a) * 5, np.sin(a) * 5, 0)); al.damga(np.array([np.cos(a) * R * .8, np.sin(a) * R * .8, -.05]), rr * .8, .1, .4, (np.cos(a) * 4, np.sin(a) * 4, 0))
    T.parca('carpma', 22, K2, ((-9.5, -9.5, -.2), (9.5, 9.5, 8.4)), .2, .12, carp, us=1.2, zemin=0, adapt=.5, pay=.3,
            boya=dict(akis=1, eksen=(0, 0, 0), sik=(2.2, .7, 1.6, .2), yat=(0, 0, 0, 0), dil_boy=.04, katman=0))
    T.damla(.15, .0, 5, .6)
    T.iz(lambda x, y, r, a, g: ss(.95, .55, r + .25 * (g(3, 8) - .5)) * (.65 + .35 * ss(.4, .6, g(9, 3))) + .4 * ss(.7, .2, abs(np.sin(7 * a + g(4, 2) * 3))) * ss(.3, .9, r) * ss(1., .8, r))
    T.bitir()


# ================================================================ Suijinheki
def j_suiton_suijinheki():
    """Suijinheki (suiton.mp4 0:47-0:53, 6:03): ağızdan yere püskürtülen su, yapanın çevresinde göğe yükselen sed olur;
    açık gök mavisi, tepesi kabarık köpük sırtı, gövdede yatay beyaz dalga çizgisi. Biterken dışa devrilip yere yayılır."""
    T = Teknik('suiton_suijinheki')
    P1 = .45
    def puskur(al, t):                                                                                        # ağızdan (0,0,0) öne-aşağı kalın su yayı; yerde (z=-1.5) yayılır
        on = np.clip(t / .18, 0, 1); ar = ss(.28, P1, t); w = np.linspace(ar * .9, max(on, ar * .9 + .04), 24)
        p = np.stack([.05 * np.sin(w * 13 - t * 30), 1.3 * w + .5 * np.sin(np.pi * w), -1.5 * w ** 1.7], 1)
        yol_damga(al, p, (.10 + .14 * w) * (1 + .2 * np.sin(w * 22 - t * 30)), .1 + .3 * w, (0, 3, -4))
        d = max(0, t - .12)
        for i in range(16):
            a = i * TP / 16; R = .3 + 2.2 * (1 - np.exp(-d * 6)); al.damga(np.array([np.cos(a) * R, 1.3 + np.sin(a) * R, -1.45]), .18 * (1 - ar * .6) + .03 * np.sin(i * 2), .75, .5, (np.cos(a) * 4, np.sin(a) * 4, 0))
    T.parca('puskurme', 10, P1, ((-3, -1.2, -1.75), (3, 4.2, .4)), .07, .045, puskur, zemin=-1.5, adapt=.4, pay=.3,
            boya=dict(akis=0, eksen=(0, 0, -1), sik=(1.6, .5, 3.5, .3), yat=(0, 0, 0, 0), dil_boy=.03, katman=0))
    RR = 2.8; HH = 5.2
    def halka(al, t, boy, ac=0., dus=0.):
        f = TP * t
        for z in np.arange(.1, HH * boy + .01, .32):
            u = z / HH; R0 = RR + .35 * u ** 2 + ac * u + .12 * np.sin(z * 2.1 - f * 1.5)
            n = int(TP * R0 / .38)
            for i in range(n):
                a = i * TP / n + .08 * np.sin(z * 1.3 + f)
                if z > HH * boy * tepe(a, f) - .05: continue
                R = R0 + .9 * kabar(a, z, f) + .25 * np.sin(z * 1.3 + a * 2 + f * .5)
                al.damga(np.array([np.cos(a) * R, np.sin(a) * R, z - dus * u * 2.5]), .34 + .06 * np.sin(a * 5 + z * 3 - f), .05 + .12 * u, .5, (-np.sin(a) * 3, np.cos(a) * 3, 4))
        for i in range(54):                                                                                   # dış yüzde kabaran iri yumrular (bulut gibi)
            a = i * GA * 1.3 + f * .08; z = (.15 + .75 * ((i * .618) % 1)) * HH * boy; u = z / HH
            if z > HH * boy * tepe(a, f) - .4: continue
            R = RR + .35 * u ** 2 + ac * u + .9 * kabar(a, z, f) + .45
            al.damga(np.array([np.cos(a) * R, np.sin(a) * R, z - dus * u * 2.5]), .85 + .5 * np.sin(i * 2.1) ** 2, .1 + .2 * u, .5, (-np.sin(a) * 3, np.cos(a) * 3, 3))
        zt = HH * boy - dus * 2.5
        n = 40
        for i in range(n):                                                                                    # tepe köpük sırtı: kabarık topaklar, dönerek akar
            a = i * TP / n + f * .15; R = RR + .35 + ac + .25 * np.sin(i * 1.7) + .9 * kabar(a, zt, f); k = .52 + .35 * np.sin(i * 2.3 + f * 2) ** 2; zz = zt * tepe(a, f)
            al.damga(np.array([np.cos(a) * R, np.sin(a) * R, zz + .15 + .25 * np.sin(i * .9 + f)]), k * min(1, boy * 1.5), 1.05, .4, (-np.sin(a) * 3, np.cos(a) * 3, 1))
            if i % 2 == 0:                                                                                    # tepeden göğe savrulan köpük dilleri
                w = np.linspace(0, 1, 6); L = .8 + .7 * np.sin(i * 1.3 + f) ** 2
                yol_damga(al, np.stack([np.cos(a) * (R + .5 * w), np.sin(a) * (R + .5 * w), zz + .3 + L * w * min(1, boy * 1.5)], 1), .16 * (1 - w) + .03, 1.0, (np.cos(a), np.sin(a), 4))
        for k in range(3):                                                                                    # gövdeye sarılan üç kabarık akış şeridi (aşağıdan yukarı dolanır)
            w = np.linspace(0, 1, 40); a = k * TP / 3 + w * 3.2 + f * .5; z = w * HH * boy * .95 - dus * w * 2.5
            yol_damga(al, np.stack([np.cos(a) * (RR + .38 + ac * w), np.sin(a) * (RR + .38 + ac * w), z], 1), .18 + .06 * np.sin(w * 20 - f * 3), .25 + .5 * w ** 3, np.stack([-np.sin(a) * 4, np.cos(a) * 4, 0 * w + 5], 1), k / 3, k / 3 + .3)
    Y = .55
    tepe = lambda a, f: 1 + .16 * np.sin(3 * a + .8 * np.sin(f)) + .09 * np.sin(7 * a + 1.3)
    kabar = lambda a, z, f: np.sin(4 * a + z * .45 + .3 * np.sin(f)) * .5 + .5 * np.sin(7 * a - z * .7 + 2) * .4
    T.parca('yuksel', 10, Y, ((-6.3, -6.3, -.2), (6.3, 6.3, 7.2)), .1, .065, lambda al, t: halka(al, t, ss(0, Y, t) * .97 + .03), zemin=0, adapt=.5, pay=.3,
            boya=dict(akis=0, eksen=(0, 1, 0), sik=(1.1, .5, 2.2, 0), yat=(0, 0, 0, 0), dil_boy=.03, katman=0))
    T.parca('sed', 10, 1.0, ((-6.3, -6.3, -.2), (6.3, 6.3, 7.2)), .1, .065, lambda al, t: halka(al, t, 1.0), dongu=True, zemin=0, adapt=.5, pay=.3,
            boya=dict(akis=0, eksen=(0, 1, 0), sik=(1.1, .5, 2.2, 0), yat=(0, 0, 0, 0), dil_boy=.03, katman=0))
    C = .75
    T.parca('cokus', 12, C, ((-10, -10, -.2), (10, 10, 7.2)), .14, .09, lambda al, t: halka(al, t, 1 - .75 * ss(0, C, t), ac=3.5 * ss(0, C, t) ** 1.3, dus=ss(.1, C, t) * .6), zemin=0, adapt=.5, pay=.3,
            boya=dict(akis=0, eksen=(0, 1, 0), sik=(1.1, .5, 2.2, 0), yat=(0, 0, 0, 0), dil_boy=.03, katman=0))
    T.damla(.15, .0, 5, .6)
    T.iz(lambda x, y, r, a, g: ss(.92, .7, r + .15 * (g(4, 8) - .5)) * ss(.2, .45, r) + .35 * ss(.4, .2, r) * ss(.4, .6, g(6, 2)))
    T.bitir()


# ================================================================ Suikōdan
def j_suiton_suikoudan():
    """Suikōdan (suiton.mp4 6:14-6:23, Kisame): yerden burulup toplanan su, saydam parlak mavi köpekbalığına döner; ağzı dişli,
    burnunda ve altında beyaz köpük. Isırınca şişip suya çözülür."""
    T = Teknik('suiton_suikoudan'); S = .5; Ln = 4.4
    def balik(al, t):                                                                                         # ince uzun, ağzı hafif aralık su köpekbalığı; burun / karın altında köpük
        f = TP * t / S; K = Kopekbaligi(Ln, f, .06 + .05 * (np.sin(f) * .5 + .5), sallan=.06, en=.095, sirt=.24, kal=.045, v=(0, -3, 0))
        K.govde(al, isi=.12, burun_kopuk=.8)
        K.disler(al, boy=.05, n=9, sira=1)
        n0 = K.P(.04)
        for i in range(8):
            a = -.6 + 1.2 * i / 7; w2 = np.linspace(0, 1, 7); L2 = .8 + .5 * ((i * .618) % 1)
            p = np.stack([n0[0] + np.sin(a) * (.25 + L2 * w2), n0[1] - .2 - L2 * 1.4 * w2 ** 1.2, n0[2] - .2 - .3 * w2 + .2 * np.sin(f + i - w2 * 4) * w2], 1)
            yol_damga(al, p, .06 * (1 - w2) + .02, .8 + .3 * w2, (0, -4, 0))
    T.parca('balik', 8, S, ((-1.9, -3.9, -1.3), (1.9, 2.7, 1.9)), .035, .025, balik, dongu=True, adapt=.2, pay=.25,
            boya=dict(akis=0, eksen=(0, 0, 1), sik=(1.6, .35, 4.0, 0), yat=(0, 0, 0, 0), dil_boy=.03, katman=0))
    T.parca('goz', 1, S, ((-.8, .8, -.4), (.8, 2.3, .5)), .02, .012, lambda al, t: ayna(al, (.26, 1.71, .09), .06, 1.4), dongu=True, adapt=.2, pay=.1,
            boya=dict(akis=0, eksen=(0, 0, 1), sik=(1, 1, 0, 0), yat=(0, 0, 0, 0), dil_boy=0., katman=0))
    G = .4
    def cikis(al, t):                                                                                         # yerden üç kol burularak ele (1 m ileri, 1.3 m yukarı) toplanır
        u = ss(0, G, t)
        for k in range(3):
            w = np.linspace(u * .85, 1, 26); a = k * TP / 3 + w * 5 + t * 14; R = (1.4 * (1 - w) + .15) * (1 - .3 * u)
            yol_damga(al, np.stack([np.cos(a) * R, 1 + np.sin(a) * R, 1.3 * w], 1), (.18 + .1 * (1 - w)) * (1 - .5 * u), .15 + .5 * (1 - w), np.stack([-np.sin(a) * 4, np.cos(a) * 4, 0 * w + 4], 1))
        al.damga(np.array([0, 1, 1.3]), .2 + .5 * u, .2, .5, (0, 0, 0))
        for i in range(14):
            a = i * TP / 14; R = 1.6 + 1.5 * u; al.damga(np.array([np.cos(a) * R, 1 + np.sin(a) * R, .05]), .2 * (1 - u), .6, .5, (np.cos(a) * 3, np.sin(a) * 3, 0))
    T.parca('cikis', 8, G, ((-3.5, -2.5, -.2), (3.5, 4.5, 2.2)), .07, .045, cikis, zemin=0, adapt=.4, pay=.3,
            boya=dict(akis=0, eksen=(0, 1, 0), sik=(1.5, .6, 3, .4), yat=(0, 0, 0, 0), dil_boy=.03, katman=0))
    B = 1.0
    def carp(al, t):                                                                                          # ısırık: köpekbalığı şişip öne doğru dağılır
        on = 1 - np.exp(-t * 7); dus = ss(.35, B, t)
        for i in range(40):
            a = i * GA; d = np.array([np.cos(a) * np.sqrt(1 - ((i + .5) / 40 * 2 - 1) ** 2), .6 + ((i + .5) / 40 * 2 - 1) * .4 + .5, ((i + .5) / 40 * 2 - 1)]); d /= np.linalg.norm(d)
            w = np.linspace(0, 1, 8); L = (2.2 + 1.6 * ((i * .618) % 1)) * on
            p = np.outer(.5 + w * L, d) + np.outer(w ** 2 * dus * 2.5, [0, 0, -1])
            yol_damga(al, p, (.45 - .33 * w) * (1 - .6 * dus), .25 + .75 * w, np.outer(w * 0 + 1, d * 7 + [0, 0, -6 * t]))
    T.parca('carpma', 14, B, ((-4.6, -3.2, -3.6), (4.6, 6.4, 4.6)), .1, .065, carp, us=1.2, adapt=.45, pay=.3,
            boya=dict(akis=1, eksen=(0, 0, 0), sik=(2.0, .6, 2.2, .3), yat=(0, 0, 0, 0), dil_boy=.03, katman=0))
    T.damla(.14, .0, 5, .6)
    T.iz(lambda x, y, r, a, g: ss(.9, .5, r + .2 * (g(4, 8) - .5)) * (.6 + .4 * ss(.3, .7, g(10, 4))))
    T.bitir()


# ================================================================ Daibakufu
def j_suiton_daibakufu_no_jutsu():
    """Daibakufu (suiton.mp4 0:07-0:18, Kisame / Sasori arenası): önde yerden dev koyu girdap yükselir, öne devrilir ve önündeki her şeyi
    yutan sel dalgası olur; lacivert gövde, uzun ince beyaz akış telleri, önde gri çizgili kabarık köpük topakları."""
    T = Teknik('suiton_daibakufu_no_jutsu')
    S = 1.6; H = 16.
    def sutun(al, t):
        yuk = ss(0, .55, t); dev = ss(.8, S, t); f = t * 5
        for z in np.arange(.2, H * yuk + .01, .7):
            u = z / H; R0 = (2.6 + 2.4 * np.sin(np.pi * u) ** 1.5 - .8 * u) * (1 - .3 * dev)
            n = int(TP * R0 / .9)
            for i in range(n):
                a = i * TP / n + u * 4 + f; R = R0 * (1 + .18 * np.sin(3 * a - u * 9 + f * 2))
                c = np.array([np.cos(a) * R, np.sin(a) * R + dev * (z * .9 + 2) * u * 1.2, z * (1 - .55 * dev)])
                al.damga(c, .75, .05 + .1 * u, .5, (-np.sin(a) * 6, np.cos(a) * 6 + dev * 12, 6 - 14 * dev))
        for k in range(4):                                                                                    # girdap kaburgaları: dışa kabarık, beyaz tel
            w = np.linspace(0, yuk, 40); a = k * TP / 4 + w * 7 + f; u = w
            R = (2.6 + 2.4 * np.sin(np.pi * u) ** 1.5 - .8 * u) * (1 - .3 * dev) * 1.15 + .5
            yol_damga(al, np.stack([np.cos(a) * R, np.sin(a) * R + dev * (u * H * .9 + 2) * u * 1.2, u * H * (1 - .55 * dev)], 1), .55 + .15 * np.sin(w * 30), .15 + .9 * ss(.6, .9, np.sin(w * 23 + k) ** 2) * u, np.stack([-np.sin(a) * 6, np.cos(a) * 6, 0 * u + 6], 1), k / 4, k / 4 + .25)
        zt = H * yuk * (1 - .55 * dev)
        for i in range(26):                                                                                   # tepede kabaran köpük
            a = i * GA; rr = 3.2 * np.sqrt((i + .5) / 26)
            al.damga(np.array([np.cos(a) * (rr + 1.2), np.sin(a) * (rr + 1.2) + dev * 14, zt + .2 + .4 * np.sin(i)]), (.45 + .3 * ((i * .618) % 1)) * yuk, 1.0, .4, (0, 10 * dev, 3 - 10 * dev))
        for i in range(60):                                                                                   # dipte yere vuran halka
            a = i * TP / 60; R = 4.2 + 2.5 * yuk + 3 * dev; al.damga(np.array([np.cos(a) * R, np.sin(a) * R, .2]), (.7 + .25 * np.sin(i * 1.9)) * (.3 + .7 * yuk), .25 + .6 * ss(.5, 1, np.sin(i * 1.3) ** 2), .4, (np.cos(a) * 5, np.sin(a) * 5, 1))
    T.parca('sutun', 22, S, ((-9, -9, -.2), (9, 23, 19)), .3, .2, sutun, zemin=0, adapt=.5, pay=.4,
            boya=dict(akis=0, eksen=(0, 1, 0), sik=(.8, .32, 3.0, .35), yat=(0, 0, 0, 0), dil_boy=.04, katman=0))
    W = 8.; D = .9
    kes = dalga_kesit(26, 1.0)
    def dalga(al, t):                                                                                         # öne devrilen dev dalga cephesi (en 16 m, boy 4.6 m)
        f = TP * t / D; hh = 4.6
        for x in np.arange(-W, W + .01, .55):
            e = ss(W + .2, W - 2.5, abs(x)); hx = hh * (.35 + .65 * e) * (1 + .08 * np.sin(x * .7 + f))
            yz = kes * [hh * .9, hx]; yz[:, 0] += .4 * np.sin(x * .45 - f)
            for j, (yy, zz) in enumerate(yz):
                u = j / (len(yz) - 1); al.damga(np.array([x, yy, zz]), (.62 - .3 * u) * (.5 + .5 * e), .05 + .8 * ss(.86, .98, u) * (.5 + .5 * np.sin(x * 1.7 + j) ** 2), .5, (0, 9, 0))
            for k in range(3):                                                                                # tepe köpüğü: kabarık topaklar
                yy, zz = yz[-6 + k * 2]
                if (int(x * 2) + k) % 2: al.damga(np.array([x + .25 * np.sin(x * 3 + k), yy + .2, zz + .2]), (.30 + .2 * np.sin(x * 2.3 + k * 2 + f) ** 2) * (.4 + .6 * e), 1.1, .4, (0, 9, 0))
            for k in range(8):                                                                                # arkada kalan sel
                al.damga(np.array([x, -1.5 - k * .9, .25]), (.65 - .03 * k) * (.6 + .4 * e), .05 + .3 * (k == 0), .5, (0, 9, 0))
    T.parca('dalga', 10, D, ((-W - 1.6, -10, -.2), (W + 1.6, 5.2, 6.4)), .16, .1, dalga, dongu=True, zemin=0, adapt=.5, pay=.3,
            boya=dict(akis=0, eksen=(0, 0, -1), sik=(.9, .35, 6.0, 0), yat=(0, 0, 0, 0), dil_boy=.04, katman=0))
    SE = 1.2
    def sel(al, t):                                                                                           # dalganın ardında akan sel yatağı (16 x 8 m), döngü
        f = TP * t / SE
        for x in np.arange(-W, W + .01, .7):
            for y in np.arange(-4, 4.01, .7):
                e = ss(W + .2, W - 2, abs(x)) * ss(4.2, 2.5, abs(y))
                al.damga(np.array([x, y, .1 + .12 * np.sin(x * .9 + y * 1.3 - f)]), .5 * (.4 + .6 * e), .05 + .9 * ss(.70, .82, gurultu(np.array([[x * .35, y * .35 - t / SE * 2.8, 3.]]), 0, 3)[0]) * (.4 + .6 * e), .5, (0, 4, 0))
    T.parca('sel', 10, SE, ((-W - 1, -5, -.3), (W + 1, 5, 1.0)), .15, .1, sel, dongu=True, zemin=-.05, adapt=.5, pay=.3,
            boya=dict(akis=0, eksen=(0, 0, -1), sik=(1.0, .4, 3.0, 0), yat=(0, 0, 0, 0), dil_boy=.03, katman=0))
    T.damla(.17, .0, 5, .55)
    T.iz(lambda x, y, r, a, g: ss(.95, .8, abs(x) + .1 * g(3, 8)) * ss(.98, .85, abs(y)) * (.7 + .3 * ss(.35, .65, g(5, 3))))
    T.bitir()


# ================================================================ Teppōdama
def j_suiton_teppodama():
    """Teppōdama (suiton.mp4 6:24-6:30, Jiraiya / Gamabunta): ağızdan tükürülen iri, tanecikli su topu; arkasında savrulan serpinti,
    çarpınca yıldız gibi tırtıklı sıçrama."""
    T = Teknik('suiton_teppodama')
    A = .3
    def agiz(al, t):
        on = ss(0, .12, t); ar = ss(.12, A, t)
        for i in range(22):
            a = i * GA; d = np.array([np.cos(a) * .25 * np.sqrt((i + .5) / 22), 1, np.sin(a) * .25 * np.sqrt((i + .5) / 22)]); w = np.linspace(ar, on, 6)
            yol_damga(al, np.outer(w * 2.4, d), .10 + .14 * w, .3 + .5 * w, np.outer(w * 0 + 1, d * 8))
    T.parca('agiz', 8, A, ((-1.2, -.4, -1.2), (1.2, 3.2, 1.2)), .05, .035, agiz, adapt=.4, pay=.25,
            boya=dict(akis=0, eksen=(0, 0, -1), sik=(2, .8, 5, 0), yat=(0, 0, 0, 0), dil_boy=.02, katman=0))
    S = .4
    def top(al, t):                                                                                           # topun önü +Y; arkası -Y'de savrulan tutamlar
        f = TP * t / S
        for i in range(30):
            a = i * GA; z = (i + .5) / 30 * 2 - 1; rr = np.sqrt(1 - z * z); d = np.array([np.cos(a) * rr, z * .9, np.sin(a) * rr])
            al.damga(d * (.85 + .12 * np.sin(f + i)), .62 + .1 * np.sin(f * 2 + i * 1.7), .15 + .1 * (d[1] < -.3), .5, (0, 0, 0))
        for i in range(20):
            a = i * GA; w = np.linspace(0, 1, 9); L = 1.4 + 1.3 * ((i * .618) % 1); rr = .55 + .4 * ((i * .37) % 1)
            p = np.stack([np.cos(a) * (rr + .5 * w), -.3 - L * w, np.sin(a) * (rr + .5 * w) + .15 * np.sin(f - w * 5 + i) * w], 1)
            yol_damga(al, p, .13 * (1 - w) ** 1.2 + .025, .3 + .6 * w, (0, -6, 0))
    T.parca('top', 8, S, ((-2.3, -3.6, -2.3), (2.3, 1.9, 2.3)), .055, .04, top, dongu=True, adapt=.45, pay=.3,
            boya=dict(akis=0, eksen=(0, 0, 1), sik=(1.6, .6, 6.0, 0), yat=(0, 0, 0, 0), dil_boy=.03, katman=0))
    B = .9
    def carp(al, t):                                                                                          # yıldız gibi tırtıklı sıçrama: dış kolları uzun ve sivri
        on = 1 - np.exp(-t * 9); dus = ss(.35, B, t)
        for i in range(44):
            a = i * TP / 44 + .1 * np.sin(i * 7); L = (1.2 + 2.8 * ((i * .618) % 1) ** 1.8) * on; w = np.linspace(0, 1, 9)
            p = np.stack([np.cos(a) * (.4 + L * w), .5 * w * np.sin(i * 2.3), np.sin(a) * (.4 + L * w) - dus * 1.5 * w ** 2], 1)
            yol_damga(al, p, (.22 - .20 * w) * (1 - .5 * dus) + .012, .2 + .7 * w, np.outer(w, [np.cos(a) * 8, 0, np.sin(a) * 8 - 6 * t]))
        al.damga(np.array([0, 0, 0]), 1.2 * (1 - .7 * on) + .3 * (1 - dus), .2, .5, (0, 0, 0))
    T.parca('carpma', 12, B, ((-5, -1.6, -4.4), (5, 1.6, 5)), .08, .05, carp, us=1.2, adapt=.45, pay=.3,
            boya=dict(akis=1, eksen=(0, 0, 0), sik=(2.2, .6, 2.2, .3), yat=(0, 0, 0, 0), dil_boy=.03, katman=0))
    T.damla(.15, .0, 5, .6)
    T.iz(lambda x, y, r, a, g: ss(.9, .4, r * (1 + .35 * np.sin(a * 9 + g(3, 3) * 4)) + .1 * g(6, 8)))
    T.bitir()


def j_suiton_isitma():
    isitma(['ejder', 'duvar', 'cam', 'derin', 'serpinti', 'basinc', 'turkuaz', 'burgu', 'kopek', 'deniz', 'serit', 'el', 'kasirga', 'fiskiye', 'inci', 'girdap', 'dolu', 'ip', 'selale', 'kutle', 'sutun', 'kure', 'kiyi', 'yilan', 'yildiz', 'sel', 'surup', 'hapis', 'kalkan', 'macun', 'kremsi', 'vizkoz', 'kin', 'tasan', 'igne', 'sabun', 'dikenli', 'fiskin', 'tel', 'parilti', 'perde', 'hortum', 'cise', 'algi', 'asit', 'ayna', 'kiragi', 'kamakiri', 'hiromori', 'tadayoi'])


if __name__ == '__main__': calistir(globals())
