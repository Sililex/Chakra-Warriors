"""Grup 2 - ejderler. Baş: burun ucu +Y, tepe +Z, boyun -Y. Boyun modeli 0..-L düz, oyunda başın izlediği yola bükülür."""
import sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from alev_akisi import *
TP = 2 * np.pi


def ayna_top(al, p, r, isi, sert=1.0):
    for s in (1, -1): al.damga(np.array(p, float) * [s, 1, 1], r, isi, .5, (0, 0, 0), 0, sert)


def dis_sirasi(al, kenar, n, boy, r, yon, isi=1.5, us=1.0):
    """kenar eğrisi boyunca dişler; yon = dişin baktığı yön"""
    y = egri(kenar, n); yon = np.array(yon, float)
    for i, p in enumerate(y):
        b = boy * (1.35 if i in (n - 2, n - 3) else 1 - .35 * i % 2 * .5)
        for s in (1, -1): yol_damga(al, np.stack([(p + yon * b * u + [0, -.05 * u * b, 0]) * [s, 1, 1] for u in np.linspace(0, 1, 5)]), np.linspace(r, .013, 5), isi, (0, 0, 0), sert=1)


def cene(a):
    """alt çene: menteşe (0,-.1,-.05) çevresinde a radyan açılır"""
    c, s = np.cos(a), np.sin(a); m = np.array([0, -.1, -.05])
    return lambda P: [tuple(m + [q[0], (q[1] - m[1]) * c + (q[2] - m[2]) * s, -(q[1] - m[1]) * s + (q[2] - m[2]) * c]) for q in np.atleast_2d(np.array(P, float))]


def yele(al, n, y0, r0, boy, t, S, r=.2, isi=.95, ust=.25, sd=0):
    """kafatasının arkasından geriye yatan alev tutamları"""
    for i in range(n):
        a = i / n * 2 * np.pi + .3; f = 2 * np.pi * (t / S * (1 + i % 2) + i * .37); L = boy * (.7 + .5 * ((i * .618 + sd) % 1)); w = np.linspace(0, 1, 9)
        d = np.array([np.cos(a), 0, np.sin(a)])
        p = np.stack([d[0] * (r0 + .32 * L * w), y0 - L * w, d[2] * (r0 + .32 * L * w) + ust * L * w ** 2], 1) + np.stack([np.sin(f - w * 5), 0 * w, np.cos(f - w * 5)], 1) * .13 * w[:, None] * L
        yol_damga(al, p, r * (1 - w) ** .7 + .02, isi - .45 * w, (0, -2, .5))


def govde(T, ad, L, kal, S, sirt, isi=.95, kutu=1.5, h=.12, boya=None, per=4, burgu=0., kol=1, sir_boy=.6, kirp=.04, dilk=.55):
    """boyun: 0..-L; kal(w) = kalınlık, sırt boyunca öne eğik sivri alev yüzgeçler, kol > 1 ise örgü"""
    def f(al, t):
        n = int(L / .17); w = np.linspace(0, 1, n); y = -L * w
        for k in range(kol):
            a = k * 2 * np.pi / kol + w * burgu * 2 * np.pi - 2 * np.pi * t / S * (1 if kol > 1 else 0); e = kal(w) * (.85 if kol > 1 else 0)
            yol_damga(al, np.stack([np.cos(a) * e, y, np.sin(a) * e], 1), kal(w) * (.62 if kol > 1 else 1), isi - .25 * w, (0, -2, 0), 0, 1)
        for i in range(sirt):
            u = (i + .5) / sirt; b = sir_boy * kal(u) / kal(.3) * (1 + .2 * np.sin(2 * np.pi * (t / S + u * 2))); q = np.linspace(0, 1, 6)
            yol_damga(al, np.stack([0 * q, -L * u - .55 * b * q ** 1.4, kal(u) * .7 + b * q], 1), .20 * b * (1 - q) + .015, 1.15 - .6 * q, (0, -1, 0), u, u, sert=.75)
    T.parca(ad, 12, S, ((-kutu, -L - .6, -kutu), (kutu, .35, kutu + .3)), h, h * .7, f, dongu=True, sogu=.5, adapt=.5, pay=.8,
            dil=diller(dilk, 1.5, per / (S * 4.) * 1.0, (0, -1.1, .3), -per / S, per=per, maske=lambda P, t: ss(0, -.8, P[:, 1])), boya=dict(dict(akis=0, eksen=(0, 0, -1), sik=(1.9, .6, -4, 0), yat=(0, .3, 1.1, 0), dil_boy=.36, katman=7, isi=-.06, boya=(1.3, .6, .30, .3), yol_boy=L), **(boya or {})))


BAS = dict(akis=0, eksen=(0, 0, -1), sik=(2.6, 1.0, -3.4, 0), yat=(0, .3, 1.0, 0), dil_boy=.26, katman=7, isi=-.02, boya=(1.1, .55, .48, .28))


def j_katon_karyuu():
    """Karyū Endan: uzun burunlu, geyik boynuzlu, bıyıklı tek ejder; çenesi açılıp kapanır. Çarpınca hedefi sarıp göğe burulur."""
    T = Teknik('katon_karyuu'); S = .8
    def bas(al, t):
        f = 2 * np.pi * t / S; C = cene(.42 + .13 * np.sin(f))
        for p, r, q in [((0, -.45, .14), .48, .8), ((0, -.05, .20), .46, .82), ((0, .35, .17), .36, .85), ((0, .75, .14), .28, .85), ((0, 1.1, .12), .24, .88), ((0, 1.38, .12), .22, .92)]: al.damga(np.array(p), r, q, .5, (0, 0, 0), 0, 1)
        ayna_top(al, (.30, -.1, .02), .27, .78); ayna_top(al, (.14, 1.48, .25), .105, 1.0)                       # yanak, burun kanadı
        cizgi(al, [(.13, 1.2, .36), (.20, .75, .42), (.30, .35, .56), (.44, -.1, .68), (.60, -.55, .98)], .10, .02, [.9, 1.0, 1.15, .6], ayna=True)   # kaş sırtı
        ayna_top(al, (.31, .42, .33), .12, -.35); ayna_top(al, (.345, .45, .345), .072, 1.9)                  # göz çukuru, göz
        cizgi(al, [(.36, -.05, -.06), (.31, .5, -.07), (.24, 1.1, -.05), (.08, 1.55, .02)], .085, .075, 1.0, ayna=True)
        dis_sirasi(al, [(.30, .35, -.10), (.26, .9, -.10), (.13, 1.46, -.08)], 7, .23, .05, (0, 0, -1))
        for p, r in [((0, 0, -.22), .26), ((0, .4, -.27), .21), ((0, .8, -.26), .17), ((0, 1.12, -.22), .14)]: al.damga(np.array(C([p])[0]), r, .8, .5, (0, 0, 0), 0, 1)
        cizgi(al, C([(.30, .0, -.14), (.25, .5, -.15), (.18, .95, -.12), (.05, 1.24, -.10)]), .065, .06, 1.0, ayna=True)
        dis_sirasi(al, C([(.23, .45, -.12), (.18, .85, -.10), (.08, 1.18, -.06)]), 5, .19, .042, (0, .1, 1))
        cizgi(al, C([(0, 1.1, -.34), (0, 1.0, -.62), (0, .8, -.82)]), .10, .015, [.9, .3])                  # sakal
        al.damga(np.array([0, .12, -.10]), .20, 1.8, .5, (0, 0, 0))                                         # gırtlak ışığı
        cizgi(al, [(.20, -.25, .58), (.36, -.7, 1.0), (.38, -1.25, 1.38), (.30, -1.75, 1.55)], .115, .018, [1.0, 1.3, .9], ayna=True)
        cizgi(al, [(.37, -.85, 1.12), (.58, -.95, 1.42), (.64, -1.2, 1.66)], .07, .015, 1.2, ayna=True)
        for k in (1, -1):                                                                                  # bıyık dalgalanır
            w = np.linspace(0, 1, 26); p = egri([(.2 * k, 1.35, .05), (.62 * k, 1.25, .22), (.98 * k, .6, .42), (1.12 * k, -.3, .2), (1.2 * k, -1.2, .42)], 26); p[:, 2] += .16 * w * np.sin(f - w * 6); p[:, 0] += .08 * w * np.cos(f - w * 6) * k
            yol_damga(al, p, .055 * (1 - w) + .016, 1.3 - .7 * w, (0, 0, 0), sert=.8)
        yele(al, 16, -.35, .42, 1.5, t, S)
    T.parca('kafa', 10, S, ((-1.6, -2.7, -1.5), (1.6, 1.85, 2.1)), .052, .032, bas, dongu=True, sogu=.5, adapt=.5, pay=.35, dil=diller(.24, 2.6, 1.0, (0, -.9, .2), -2 / S, per=2, maske=lambda P, t: ss(-.45, -1.0, P[:, 1])), boya=BAS)
    govde(T, 'boyun', 16, lambda w: np.interp(w, [0, .06, .35, .75, 1], [.50, .58, .66, .40, .04]), .8, 22)
    S2 = 1.35
    def carp(al, t):                                                                                        # ejder hedefin çevresinde burularak göğe çıkar
        on = 1 - np.exp(-t * 4.2); so = ss(.65, S2, t)
        for k in range(3):
            w = np.linspace(.02 + .8 * so, 1, 40); a = k * 2.094 + w * 6.0 + t * 3.4; R = (3.5 - 1.3 * w) * on * (.55 + .45 * w ** .3); z = 6.4 * w ** 1.25 * on
            yol_damga(al, np.stack([np.cos(a) * R, np.sin(a) * R, z], 1), (.66 - .50 * w) * (1 - .6 * so) * np.sqrt(np.clip((w - w[0]) * 9 + .1, 0, 1)), 1.2 - .5 * w - .5 * so, np.stack([-np.sin(a) * 4, np.cos(a) * 4, 0 * a + 3], 1), k / 3)
        for i in range(16):
            a = i * GA; L = on * (2.2 + 1.5 * ((i * .618) % 1)); w = np.linspace(0, 1, 7); yol_damga(al, np.stack([np.cos(a) * L * w, np.sin(a) * L * w, .2 + .8 * w ** 2 * on], 1), (.55 - .4 * w) * (1 - .8 * so), 1.1 - .5 * w - .5 * so)
    T.parca('carpma', 24, S2, ((-5.6, -5.6, -.2), (5.6, 5.6, 8.2)), .19, .11, carp, us=1.25, sogu=.4, zemin=0, adapt=.5, pay=1.5,
            dil=diller(1.0, 1.2, .55, (.0, 0, 1.2), 2.4, eks=2, ince=.4), boya=dict(akis=0, eksen=(0, 1, 0), sik=(1.3, .6, 3.4, .5), yat=(0, 1.1, 0, .4), dil_boy=.5, katman=10, isi=-.12, boya=(1.35, .55, .42, .32)))
    T.kor(.09, .25)
    T.iz(lambda x, y, r, a, g: ss(.42, .6, .5 + .5 * np.sin(3 * a + r * 11 + g(4, 8) * 2) * ss(.1, .3, r) + ss(.35, .1, r)) * ss(.95, .7, r + .3 * g(5, 9)), lambda x, y, r, a, g: (1 - ss(0, .25, abs(np.sin(1.5 * a + r * 5.5)))) * ss(.8, .3, r) * ss(.4, .6, g(8, 3)))
    T.bitir()


def sarmal(o, n, r, tur, ucu=.12, yon=1, bas=0., m=34):
    """fırça sarmalı: o ortası, n yüzey dikmesi; dışta başlar içe kıvrılır"""
    n = np.array(n, float); n /= np.linalg.norm(n); e1 = np.cross(n, [0, 0, 1.]); e1 /= np.linalg.norm(e1); e2 = np.cross(n, e1); w = np.linspace(0, 1, m); a = bas + yon * w * tur * TP; R = r * (1 - (1 - ucu) * w)
    return np.array(o, float) + np.outer(np.cos(a) * R, e1) + np.outer(np.sin(a) * R, e2)


def kivrik(kok, dis, L, egim, f, kiv, n=20):
    """geriye yatan alev tutamı; kiv > 0 ise ucu dışa doğru sarmal kıvrılır (ukiyo-e alevi)"""
    u = np.linspace(0, 1, n); th = egim + .22 * np.sin(f - u * 4.5) * u + kiv * np.clip(u - .42, 0, 1) ** 1.1 * 9.5; ds = L / (n - 1) * (1 - .45 * u * (kiv > 0)); d = np.outer(np.cos(th) * ds, [0, -1, 0]) + np.outer(np.sin(th) * ds, dis)
    return np.array(kok, float) + np.vstack([[0, 0, 0], np.cumsum(d, 0)[:-1]])


def j_katon_goryuka_no_jutsu():
    """Gōryūka (katon.mp4 2:42-2:54): parlak turuncu alev gövde; ejder-aslan yüzü, yelesi, kıvrımları ÜSTÜNE koyu kızıl-kahve fırça çizgisiyle çizili."""
    T = Teknik('katon_goryuka_no_jutsu'); S = .9; AY = np.array([1, 1, 1]), np.array([-1, 1, 1])
    def bas(al, t):
        f = TP * t / S; C = cene(.66 + .12 * np.sin(f)); D = lambda p, r, q, s=0.: al.damga(np.array(p, float), r, q, .5, (0, 0, 0), 0, s)
        def ciz(pts, w0, w1, n=26, orta=1.): y = egri(pts, n); u = np.linspace(0, 1, n); [al.murekkep(y * m, (w0 + (w1 - w0) * u) * (.35 + .65 * np.sin(np.pi * (.12 + .80 * u)) ** .6) * orta) for m in AY]
        for p, r in [((0, -.7, .15), .80), ((0, -.1, .22), .76), ((0, .42, .16), .60), ((0, .85, .10), .52), ((0, 1.14, .10), .43)]: D(p, r, .78)
        for m in AY:
            D(m * [.55, -.05, -.02], .42, .75); D(m * [.24, 1.12, .06], .30, .85); D(m * [.14, 1.50, .30], .15, .95); D(m * [.36, .58, .56], .20, .80)                                   # yanak, aslan dudağı, burun, kaş kemiği
            D(m * [.46, .48, .42], .225, 1.75)                                                                                                                                             # göz akı
        D((0, 1.52, .33), .16, .9)
        for p, r in [((0, 0, -.40), .42), ((0, .45, -.46), .30), ((0, .88, -.42), .24)]: D(C([p])[0], r, .75)
        for m in AY: D(np.array(C([(.17, 1.0, -.38)])[0]) * m, .19, .8)
        J = np.array(C([(0, 1.2, -.26), (0, 0, -.26)])); jy = J[0] - J[1]; jy /= np.linalg.norm(jy); jn = np.array([0, -jy[2], jy[1]])                                                            # iki çene arasında kalan her yer: ağız karanlığı
        al.mbolge = lambda P: np.maximum.reduce([P[:, 2] + .10, -((P - J[1]) @ jn) + .05, .12 - P[:, 1], abs(P[:, 0]) - .50 + .18 * P[:, 1]])
                                                             # ağız içi koyu
        def dis(kenar, n, boy, r, yon):
            for i, p in enumerate(egri(kenar, n)):
                b = boy * (1.7 if i == n - 2 else .8 + .25 * (i % 2)); u = np.linspace(0, 1, 6)
                for m in AY: yol_damga(al, np.stack([(p + np.array(yon) * b * k) * m for k in u]), r * (1 - u) ** .7 + .012, 1.7, (0, 0, 0))
        dis([(.50, .30, -.10), (.46, .80, -.16), (.36, 1.22, -.18), (.12, 1.48, -.14)], 7, .24, .075, (0, 0, -1)); dis(C([(.40, .40, -.14), (.36, .80, -.12), (.26, 1.08, -.12), (.08, 1.20, -.12)]), 6, .20, .065, (0, .1, 1))
        # --- mürekkep: göz (iç içe halka), kaş, burun, dudak, yanak sarmalı, alın alevi
        N = (.80, .42, .40); E = np.array([.60, .55, .48])
        for m in AY: al.murekkep(sarmal(E, N, .20, 1.0, 1., m=36) * m, .030); al.murekkep(np.array([E + [.04, .04, -.02], E + [.04, .041, -.02]]) * m, .080)                                # göz: halka + göz bebeği
        ciz([(.08, 1.02, .50), (.26, .84, .58), (.46, .70, .66), (.66, .46, .66), (.84, .14, .70), (.98, -.14, .82), (1.04, -.40, 1.04)], .105, .040)                                                          # gözün üstüne çöken çatık kaş
        ciz([(.07, 1.40, .50), (.10, 1.14, .54), (.09, .90, .64), (.14, .58, .84), (.30, .10, 1.00)], .034, .016)
        for k, y in enumerate((1.14, .94)): al.murekkep(egri([(-.20 - .02 * k, y - .08, .44), (0, y + .05, .60), (.20 + .02 * k, y - .08, .44)], 16), .024 * np.sin(np.pi * np.linspace(.12, .88, 16)))                # burun kırışığı
        for m in AY: al.murekkep(sarmal((.17, 1.54, .31), (.62, .72, .2), .105, 1.35, .2, bas=2.) * m, .026)
        al.murekkep(egri([(-.17, 1.66, .20), (0, 1.60, .12), (.17, 1.66, .20)], 14), .030); al.murekkep(egri([(0, 1.62, .12), (0, 1.58, -.04)], 6), .024)
        ciz([(.02, 1.56, -.04), (.22, 1.50, -.10), (.44, 1.22, -.12), (.55, .82, -.06), (.62, .36, .02), (.82, -.02, .10), (.98, -.22, .30)], .046, .030, 40)                                      # üst dudak
        ciz(C([(.02, 1.26, -.20), (.24, 1.16, -.20), (.38, .80, -.22), (.44, .40, -.22), (.60, .0, -.14)]), .036, .026, 34)
        ciz([(.30, 1.36, .14), (.48, 1.04, .18), (.60, .70, .14), (.74, .34, .16)], .032, .012)
        for m in AY: al.murekkep(sarmal((.96, -.12, .02), (1, .1, .0), .27, 2.1, .12, bas=1.2, m=46) * m, np.linspace(.048, .020, 46))
        al.murekkep(egri([(0, .52, .80), (.10, .25, .96), (0, -.20, 1.02), (-.10, .25, .96), (0, .52, .80)], 30), .026)
        for k in (1, -1):                                                                                                                                                                         # iki uzun bıyık: baştan sona mürekkep
            w = np.linspace(0, 1, 110); p = egri([(.36 * k, 1.34, .02), (.95 * k, 1.26, .12), (1.38 * k, .60, .40), (1.50 * k, -.35, .30), (1.80 * k, -1.2, .60), (1.72 * k, -1.65, 1.0), (1.45 * k, -1.50, 1.0)], 110); p[:, 2] += .15 * w * np.sin(f - w * 6); p[:, 0] += .10 * w * np.cos(f - w * 6) * k
            yol_damga(al, p, .030 * (1 - w) + .020 + .028 * np.sin(np.pi * np.clip(w * 1.6, 0, 1)), .1, (0, 0, 0), sert=.95 * 0 + .88)
        for i in range(30):                                                                                                                                                                       # yele: yarısı sivri, yarısı sarmal uçlu; ortasından fırça çizgisi
            h = i % 3; a = i * TP / 30 + .1; dis_ = np.array([np.cos(a), 0, np.sin(a)]); r0 = (.62, .78, .70)[h]; L = (1.5, 2.9, 1.9)[h] * (.85 + .3 * ((i * .618) % 1)); kk = h == 1
            p = kivrik(dis_ * r0 + [0, (-.25, -.65, -1.0)[h], .12], dis_, L, (.62, .42, .30)[h], TP * (t / S + i * .37), 1. if kk else 0.); u = np.linspace(0, 1, len(p)); yol_damga(al, p, (.19 * (1 - u) ** .5 * (1 - .25 * u) if kk else .27 * (1 - u) ** .95) + (.045 if kk else .012), .72 - .34 * u, (0, -2, .3)); al.murekkep(p[2:-1] + dis_ * .16, np.linspace(.034, .016, len(p) - 3), .5)
    T.parca('kafa', 8, S, ((-2.75, -3.6, -2.45), (2.75, 1.95, 2.7)), .054, .026, bas, dongu=True, sogu=.2, adapt=.04, pay=.3, boya=dict(BAS, sik=(1.5, .55, -3.0, .12), isi=0., dil_boy=.40, katman=3))
    BL = 12.; PR = 3.
    def boy(al, t):                                                                                         # boyun: çizgiler ve sarmallar baştan kuyruğa akar (her turda bir aralık)
        n = 72; w = np.linspace(0, 1, n); K = lambda w: np.interp(w, [0, .08, .45, .8, 1], [.74, .90, .82, .46, .05]); yol_damga(al, np.stack([0 * w, -BL * w, 0 * w], 1), K(w), .85 - .15 * w, (0, -3, 0), 0, 1); ky = t / S * PR
        yuz = lambda s, a: np.stack([np.cos(a) * K(s / BL) * 1.02, -s, np.sin(a) * K(s / BL) * 1.02], 1)
        for j in range(8):                                                                                 # uzun, kopuk kopuk fırça vuruşları
            for m in range(-1, 5):
                s0 = m * PR + ky + (j * .618 % 1) * PR; s = np.linspace(s0, s0 + 2.35, 24)
                if s[-1] < .3 or s[0] > BL - .5: continue
                s = np.clip(s, .05, BL - .2); fz = TP * (s - ky) / PR; al.murekkep(yuz(s, j * TP / 8 + .30 * np.sin(fz + j * 1.9)), (.050 + .022 * np.sin(j * 2.2)) * np.sin(np.pi * np.linspace(.05, .97, 24)) ** .7 * K(s / BL).clip(.2, 1))
        for m in range(-1, 5):
            for j, a0 in enumerate((.35, 2.6, 4.3)):                                                          # sarmallar
                s0 = m * PR + ky + j * 1.1
                if not .9 < s0 < BL - 2.2: continue
                q = np.linspace(0, 1, 40); R = .60 * (1 - .86 * q) * K(s0 / BL) / .8; b = q * 1.7 * TP; al.murekkep(yuz(s0 + R * np.cos(b), a0 + R * np.sin(b) / K(s0 / BL)), np.linspace(.052, .026, 40))
        for m in range(-1, 5):
            for j in range(7):                                                                              # gövdeden kopup kıvrılan alev uçları
                s0 = m * PR + ky + (j * .618 % 1) * PR
                if not .2 < s0 < BL - .8: continue
                a = j * GA; g = min(1, (s0 - .2) / .8, (BL - .8 - s0) / 1.2); d = np.array([np.cos(a), 0, np.sin(a)]); kk = K(s0 / BL); p = kivrik(d * kk * .75 + [0, -s0, 0], d, 1.55 * g * (.6 + .5 * kk), .60, TP * t / S + j * 2, float(j % 2)); u = np.linspace(0, 1, len(p)); yol_damga(al, p, (.24 * (1 - u) ** .6 + .03 if j % 2 else .34 * (1 - u)) * g * (.5 + .6 * kk) + .012, .8 - .3 * u, (0, -3, 0), s0 / BL, s0 / BL); al.murekkep(p[2:-1] + d * .12, .026, .4)
    T.parca('boyun', 10, S, ((-2.3, -BL - .7, -2.3), (2.3, .9, 2.3)), .088, .038, boy, dongu=True, sogu=.2, adapt=.04, pay=.3, boya=dict(BAS, isi=-.02, dil_boy=.42, katman=3, sik=(1.1, .4, -3.4, 0), yol_boy=BL))
    S2 = 1.4
    def carp(al, t):                                                                                        # dışa savrulan sarmal uçlu alev kolları + ortadan fışkıran direk; hepsi fırça çizgili
        on = 1 - np.exp(-t * 4.6); so = ss(.65, S2, t); w = np.linspace(0, 1, 22)
        for i in range(13):
            a = i * TP / 13 + .2 * np.sin(i * 3.); L = 8.6 * on * (.75 + .4 * ((i * .618) % 1)); d = np.array([np.cos(a), np.sin(a), 0]); th = .80 - .9 * w * (i % 2) + (.0 if i % 2 else 1.) * np.clip(w - .45, 0, 1) * 7.5; ds = L / 21 * (1 - .35 * w)
            p = np.vstack([[0, 0, 0], np.cumsum(np.outer(np.cos(th) * ds, d) + np.outer(np.sin(th) * ds, [0, 0, 1]), 0)[:-1]]); p[:, 2] = np.maximum(p[:, 2], .1) - 1.2 * so * w; r = (1.15 * (1 - w) ** (.95 if i % 2 else .6) + .10 * (1 - i % 2)) * on * (1 - .8 * so) + .03; yol_damga(al, p, r, 1.05 - .45 * w - .5 * so, np.outer(1 - w, d) * 5 + [0, 0, 2], 0, 1)
            e = np.array([-d[1], d[0], 0]); al.murekkep(p[2:] + e * r[2:, None] * .7, np.linspace(.085, .04, 20) * (1 - .6 * so), .9); al.murekkep(p[2:] - e * r[2:, None] * .7 + [0, 0, .1], np.linspace(.075, .035, 20) * (1 - .6 * so), .9)
        yol_damga(al, np.stack([.4 * np.sin(w * 5 + t * 5) * w, .4 * np.cos(w * 5 + t * 5) * w, 7.6 * w * on], 1), (1.45 - 1.2 * w) * (1 - .75 * so) + .03, 1.25 - .5 * w - .5 * so, (0, 0, 5))
        for j in range(7): q = np.linspace(.04, .95, 30); b = j * TP / 7 + q * 2.6 + t * 5; R = (1.5 - 1.2 * q) * (1 - .75 * so); al.murekkep(np.stack([np.cos(b) * R, np.sin(b) * R, 7.4 * q * on], 1), .075 * np.sin(np.pi * np.linspace(.08, .95, 30)) * (1 - .5 * so), 1.0)
    T.parca('carpma', 14, S2, ((-9.6, -9.6, -.2), (9.6, 9.6, 9.4)), .22, .08, carp, us=1.3, sogu=.25, zemin=0, adapt=.02, pay=.6, boya=dict(akis=0, eksen=(0, 1, 0), sik=(.7, .4, 2.6, .15), yat=(0, 1.0, 0, .3), dil_boy=.8, katman=3, isi=0.))
    T.kor(.18, .06, uc=.6)
    T.iz(lambda x, y, r, a, g: np.clip(ss(.10, .0, abs(r - .52 - .12 * (g(4, 8) - .5))) * .9 + ss(.55, .2, r) * .75 + ss(.6, .72, gurultu(np.stack([np.cos(a) * 6, np.sin(a) * 6, r], -1), 0, 4)) * ss(1, .55, r), 0, 1), lambda x, y, r, a, g: (1 - ss(0, .05, abs(g(5, 9) - .5))) * ss(.65, .3, r))
    def yer(al, t):                                                                                         # çarptığı yerde süren, ucu kıvrık küçük alevler
        f = TP * t / .8
        for k in range(8):
            a = k * GA; R = .25 + 1.25 * ((k * .618) % 1); q = np.linspace(0, 1, 20); H = 1.7 - .5 * R; th = 1.45 + .25 * np.sin(f + k * 2 - q * 4) * q + (k % 2) * np.clip(q - .5, 0, 1) * 8; d = np.array([np.cos(a), np.sin(a), 0]); ds = H / 19 * (1 - .4 * q * (k % 2)); p = d * R + np.vstack([[0, 0, 0], np.cumsum(np.outer(np.cos(th) * ds, d) + np.outer(np.sin(th) * ds, [0, 0, 1]), 0)[:-1]]); yol_damga(al, p, .30 * (1 - q) ** .6 + .03, 1.05 - .5 * q, (0, 0, 2), 0, 1)
            e = np.array([-d[1], d[0], 0]); [al.murekkep(p[1:-1] + e * s * .14, .024, .4) for s in (1, -1)]
    T.parca('yer', 10, .8, ((-2.4, -2.4, -.1), (2.4, 2.4, 2.6)), .080, .030, yer, dongu=True, sogu=.2, zemin=0, adapt=.06, pay=.25, boya=dict(akis=0, eksen=(0, 1, 0), sik=(1.6, .7, 2.8, .3), yat=(0, .8, 0, 0), dil_boy=.22, katman=2))
    T.bitir()


def j_katon_ryuen_hoka_no_jutsu():
    """Ryūen Hōka: yuvarlak gözlü, üçgen dişli, kısa kuyruklu küçük ejder başları sürüsü; çarpınca yıldız gibi dağılır."""
    T = Teknik('katon_ryuen_hoka_no_jutsu'); S = .5
    def bas(al, t):
        f = 2 * np.pi * t / S; ac = .50 + .22 * np.sin(f); C = cene(ac)
        for p, r in [((0, -.15, .12), .50), ((0, .25, .16), .40), ((0, .55, .14), .31), ((0, .82, .10), .22)]: al.damga(np.array(p), r, .95, .5, (0, 0, 0), 0, 1)
        ayna_top(al, (.27, .34, .36), .165, -.45); ayna_top(al, (.31, .39, .385), .115, 2.0)                  # iri yuvarlak göz
        cizgi(al, [(.12, .75, .36), (.28, .45, .60), (.50, .05, .72), (.72, -.45, 1.0)], .085, .015, 1.0, ayna=True)
        cizgi(al, [(.42, -.1, -.04), (.34, .4, -.05), (.18, .8, -.04), (0, .96, -.02)], .07, .06, 1.1, ayna=True)
        dis_sirasi(al, [(.36, .15, -.07), (.28, .55, -.08), (.10, .88, -.06)], 5, .30, .075, (0, 0, -1))
        for p, r in [((0, 0, -.26), .30), ((0, .35, -.26), .22), ((0, .62, -.22), .15)]: al.damga(np.array(C([p])[0]), r, .9, .5, (0, 0, 0), 0, 1)
        dis_sirasi(al, C([(.24, .2, -.12), (.18, .5, -.10), (.06, .72, -.08)]), 4, .25, .065, (0, 0, 1))
        al.damga(np.array([0, .0, -.12]), .22, 1.8, .5, (0, 0, 0))
        cizgi(al, [(.28, -.2, .5), (.42, -.6, .85), (.40, -1.05, 1.0)], .10, .015, 1.2, ayna=True)
        for i in range(7):                                                                                  # kuyruklu yıldız kuyruğu
            a = i * 2.4; w = np.linspace(0, 1, 12); L = 2.2 + .7 * np.sin(i * 2.); e = .30 * (1 - w) + .10
            yol_damga(al, np.stack([np.cos(a + w * 2) * e + .10 * w * np.sin(f - w * 7 + i), -.2 - L * w, np.sin(a + w * 2) * e + .10 * w * np.cos(f - w * 7 + i) + .1], 1), .26 * (1 - w) ** .8 + .015, 1.0 - .55 * w, (0, -3, 0))
    T.parca('kafa', 10, S, ((-1.15, -3.7, -1.15), (1.15, 1.2, 1.35)), .05, .032, bas, dongu=True, sogu=.5, adapt=.5, pay=.4, dil=diller(.34, 2.8, .9, (0, -1.1, .1), -2 / S, per=2, maske=lambda P, t: ss(-.2, -.8, P[:, 1])), boya=dict(BAS, isi=.06, dil_boy=.24, sik=(3.0, 1.1, -4.4, 0)))
    S2 = .8
    def carp(al, t):                                                                                        # sekiz sivri uçlu yıldız
        on = 1 - np.exp(-t * 8); so = ss(.3, S2, t)
        for i in range(14):
            z = 1 - 2 * (i + .5) / 14; a = i * GA; d = np.array([np.cos(a) * np.sqrt(1 - z * z), np.sin(a) * np.sqrt(1 - z * z), z]); L = (2.6 if i % 2 else 1.7) * on; w = np.linspace(so * .55, 1, 11)
            yol_damga(al, d * (L * w)[:, None] + [0, 0, .4 * t], .46 * (1 - w) ** 1.1 * (1 - .4 * so) + .02, 1.35 - .6 * w - .5 * so, d * 6 * np.exp(-t * 6))
        al.damga(np.zeros(3), .8 * (1 - so) + .05, 1.4 - so, .5, (0, 0, 0))
    T.parca('carpma', 16, S2, ((-3.6, -3.6, -3.4), (3.6, 3.6, 3.9)), .105, .055, carp, us=1.3, sogu=.5, adapt=.5, pay=.7,
            dil=diller_isin(.55, 5.5, .6, (0, 0, 0), lambda t: 3 * (1 - np.exp(-5 * t)) + t, yuk=.2, yir=lambda t: .8 * ss(.35, S2, t)), boya=dict(akis=1, eksen=(0, 0, 0), sik=(8, .9, 2.2, 0), yat=(0, .5, 0, 0), dil_boy=.32, katman=8, isi=0., boya=(1.3, .6, .45, .3)))
    T.kor(.12, .05, uc=1.1)
    T.iz(lambda x, y, r, a, g: ss(.0, .12, .30 + .55 * np.abs(np.cos(a * 4)) ** 6 - r + .12 * (g(8, 8) - .5)), lambda x, y, r, a, g: ss(.45, .1, r) * ss(.5, .62, g(9, 4)))
    T.bitir()


def j_katon_karyudan():
    """Karyūdan (31_3, 31_5): ağızda mavi-beyaz kök, dümdüz ince bıçak gibi alev hattı; çarptığı yerde uzun kavisli alev şeritleri."""
    T = Teknik('katon_karyudan'); S3 = .4
    def kok(al, t):
        w = np.linspace(0, 1, 20); f = TP * t / .4
        yol_damga(al, np.stack([.012 * np.sin(w * 9 - f), 1.5 * w, .012 * np.cos(w * 9 - f)], 1), .035 + .075 * np.sin(np.pi * w ** .6), 1.35 - .5 * w, (0, 4, 0))
    T.parca('kok', 8, .4, ((-.4, -.2, -.4), (.4, 1.8, .4)), .026, .010, kok, dongu=True, sogu=.5, adapt=.4, pay=.2, boya=dict(akis=0, eksen=(0, 0, -1), sik=(7, .8, 6, .2), yat=(0, 0, -1.1, 0), dil_boy=.05, katman=1))
    def bicak(al, t):
        w = np.linspace(0, 1, 60); f = TP * t / S3
        yol_damga(al, np.stack([.03 * np.sin(w * 7 + f) * w, 1.2 - 5.4 * w, .03 * np.cos(w * 6 + f) * w], 1), .095 * np.sin(np.pi * np.clip(.04 + .96 * w, 0, 1) ** .55) + .008, 1.35 - .75 * w, (0, -4, 0))
        for k in range(3): q = np.linspace(0, 1, 18); y0 = -1.0 - 1.1 * k; a = k * 2.1 + f; yol_damga(al, np.stack([np.cos(a) * (.05 + .16 * q), y0 - 1.3 * q, np.sin(a) * (.05 + .16 * q)], 1), .045 * (1 - q) + .006, .9 - .5 * q, (0, -3, 0))
    T.parca('mermi', 8, S3, ((-.45, -4.6, -.45), (.45, 1.5, .45)), .036, .012, bicak, dongu=True, sogu=.4, adapt=.5, pay=.2, boya=dict(akis=0, eksen=(0, 0, -1), sik=(3.6, .5, -5, .2), yat=(0, 0, .6, 0), dil_boy=.06, katman=1))
    S2 = .65
    def carp(al, t):
        on = 1 - np.exp(-t * 10); so = ss(.22, S2, t)
        for i in range(9):
            w = np.linspace(so * .7, 1, 30); a = i * GA; L = (2.4 + 1.8 * ((i * .618) % 1)) * on; R = (.1 + 1.7 * np.sin(w * 1.9)) * on; b = a + w * 1.1
            yol_damga(al, np.stack([np.cos(b) * R, L * w - .2, np.sin(b) * R], 1), .15 * np.sin(np.pi * np.clip(.15 + .85 * w, 0, 1)) * (1 - .6 * so) + .010, 1.35 - .6 * w - .5 * so, (0, 6 * np.exp(-6 * t), 0))
        al.damga(np.array([0, .1, 0]), .45 * on * (1 - .9 * so) + .02, 1.4 - so, .5, (0, 2, 0))
    T.parca('carpma', 14, S2, ((-2.6, -.9, -2.6), (2.6, 4.8, 2.6)), .07, .02, carp, us=1.25, sogu=.4, adapt=.5, pay=.35, boya=dict(akis=0, eksen=(0, 0, -1), sik=(2.4, .6, 5, .2), yat=(0, .2, -1.1, 0), dil_boy=.08, katman=1))
    T.kor(.07, .10)
    T.iz(lambda x, y, r, a, g: ss(0, .1, .13 + .06 * g(6, 8) - np.abs(x) * (1.2 - .5 * y)) * ss(1., .6, abs(y)), lambda x, y, r, a, g: ss(.06, .01, abs(x + .02 * np.sin(y * 12))) * ss(.9, .4, abs(y)))
    T.bitir()


def j_katon_ryuka():
    """Ryūka: gergin tel boyunca koşan, öne doğru kalınlaşan alev; telin ucunda yedi iri loblu alev çiçeği açar."""
    T = Teknik('katon_ryuka')
    def kos(al, t):
        S = .5; w = np.linspace(0, 1, 70); f = 2 * np.pi * t / S; r = np.interp(w, [0, .04, .16, .5, 1], [.10, .46, .40, .20, .07])
        for k in range(2): a = w * 14 + k * np.pi + f; yol_damga(al, np.stack([np.cos(a) * r * .45, -10 * w, np.sin(a) * r * .45 + r * .25], 1), r, 1.25 - .5 * w, (0, -3, .6))
    T.parca('kosu', 10, .5, ((-1.2, -10.6, -.9), (1.2, .8, 1.7)), .095, .06, kos, dongu=True, sogu=.5, adapt=.5, pay=.6, dil=diller(.5, 2.4, .6, (0, -1.0, .6), -3 / .5, per=3), boya=dict(akis=0, eksen=(0, 0, -1), sik=(2.6, .7, -6, 0), yat=(0, .7, .9, 0), dil_boy=.28, katman=8, isi=.02, boya=(1.3, .55, .45, .3), yol_boy=10.))
    def tel(al, t): w = np.linspace(0, 1, 420); yol_damga(al, np.stack([.018 * np.cos(w * 300), -10 * w, .018 * np.sin(w * 300)], 1), .022, .7, (0, 0, 0), sert=.8)
    T.parca('tel', 1, 1., ((-.09, -10.1, -.09), (.09, .1, .09)), .016, .01, tel, dongu=True, sogu=0, adapt=.3, pay=.02, boya=dict(akis=0, eksen=(0, 0, 1), sik=(1, 2, 0, 0), yat=(0, 0, 0, 0), dil_boy=0., katman=1, isi=0, boya=(.3, 1.2, 0, 0), yol_boy=10., c_beyaz=(2.2, 2.3, 2.5), c_sari=(.9, .95, 1.05), c_turuncu=(.35, .37, .42), c_kizil=(.1, .1, .13), c_kor=(.04, .04, .05)))
    S2 = 1.25
    def cicek(al, t):
        on = 1 - np.exp(-t * 6); so = ss(.5, S2, t)
        for i in range(7):                                                                                  # dış yapraklar: geniş, ucu kıvrık
            a = i * 2 * np.pi / 7; w = np.linspace(0, 1, 13); R = 3.2 * on * w; z = (1.9 * np.sin(w * 2.6) * on + .5 * t) * (1 - .3 * so)
            for q in (-1, 0, 1):
                b = a + q * .24 * np.sin(np.pi * w ** .8); yol_damga(al, np.stack([np.cos(b) * R, np.sin(b) * R, z], 1), (.66 * np.sin(np.pi * (.12 + .86 * w)) ** .7 + .02) * (1 - .75 * so), 1.2 - .5 * w - .6 * so, np.stack([np.cos(a) * 4 * np.exp(-5 * t) + 0 * w, np.sin(a) * 4 * np.exp(-5 * t) + 0 * w, 0 * w + .5], 1))
        for i in range(5):                                                                                  # göbek: dik iç yapraklar
            a = i * 2 * np.pi / 5 + .5; w = np.linspace(0, 1, 11); yol_damga(al, np.stack([np.cos(a) * (.3 + .9 * w) * on, np.sin(a) * (.3 + .9 * w) * on, 2.9 * w * on], 1), (.6 * (1 - w) ** .7 + .03) * (1 - .8 * so), 1.45 - .5 * w - .7 * so, (0, 0, 3 * np.exp(-4 * t)))
    T.parca('cicek', 22, S2, ((-5, -5, -1.0), (5, 5, 5.2)), .155, .085, cicek, us=1.25, sogu=.45, adapt=.5, pay=.9,
            dil=diller_isin(.8, 4.4, .5, (0, 0, -.5), lambda t: 2.6 * (1 - np.exp(-4 * t)) + t, yuk=.5, yir=lambda t: .9 * ss(.6, S2, t)), boya=dict(akis=1, eksen=(0, -.3, 0), sik=(5.5, .7, 2.2, 0), yat=(0, .7, 0, 0), dil_boy=.36, katman=9, isi=-.08, boya=(1.3, .6, .42, .3)))
    T.kor(.06, .20)
    T.iz(lambda x, y, r, a, g: ss(0, .1, .38 + .42 * np.abs(np.cos(a * 3.5)) ** .8 - r + .16 * (g(6, 8) - .5)), lambda x, y, r, a, g: ss(.1, .02, abs(np.sin(a * 3.5))) * ss(.75, .2, r))
    T.bitir()


if __name__ == '__main__': calistir(globals())
