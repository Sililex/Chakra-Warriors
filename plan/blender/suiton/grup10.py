"""Suiton grup 10 - Mizukagami, Shimogakure, Iryō Mizukamakiri, Hōmatsu Hiromori, Hōmatsu Tadayoi. Birim metre, ileri = +Y, yukarı = +Z.
blender -b --python grup10.py -- [id...]   (kaynak kareleri: _tmp/vs/s_mizukagami, s_shimo, s_kamakiri, s_hiromori, s_tadayoi; suiton.mp4)"""
import sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from su_akisi import *

BK = dict(akis=0, eksen=(0, 0, 1), sik=(1.0, .4, 1.4, 0), yat=(0, 0, 0, 0), dil_boy=.01, katman=0)
fr = lambda x: x - np.floor(x)


# ================================================================ Mizukagami
def j_suiton_mizukagami_no_jutsu():
    """Mizukagami (suiton.mp4 1:34-1:40): kol / sopa dik bir daire çizer, ardından yırtık kenarlı açık camgöbeği su halkası kalır
    (içinde koyu yeşil-mavi gölge lekeleri, kopan damlalar); halkanın içi girdaplı su diskine döner (parlak açık orta, dönen koyu yırtık
    şeritler), en dışta ince beyaz çizgi; ayna rakibin yansımasını verir. Yansımanın vuruşu: suyun öne savrulan hilali, sonunda sıçrar."""
    T = Teknik('suiton_mizukagami_no_jutsu')
    R = 1.45
    rng = np.random.default_rng(10)
    C = .4
    def cizim(al, t):                                                                                           # dik daire çizilir: baş kalın, kuyruk incelir
        u = ss(0, C * .8, t); a1 = -np.pi / 2 - u * TP * 1.02; n = max(3, int(80 * u))
        a = np.linspace(-np.pi / 2, a1, n); q = np.linspace(0, 1, n)
        rr = R + .05 * np.sin(a * 7 + 1.3) + .04 * np.sin(a * 13)
        P3 = np.stack([np.cos(a) * rr, 0 * a, np.sin(a) * rr], 1)
        kal = (.07 + .07 * q ** 2) * (1 + .35 * np.sin(a * 9) ** 2) * (1 - .35 * ss(.8, 1, u))
        yol_damga(al, P3, kal, .1 + .7 * (q > .93), np.outer(np.ones(n), [0, 0, 0]))
        h = P3[-1]
        for i in range(7):                                                                                     # başın dışına savrulan damlalar
            g = (i * .37) % 1
            d = np.array([np.cos(a1), 0, np.sin(a1)]) * (1 + .4 * g) + np.array([0, (g - .5) * .6, 0])
            al.damga(h + d * (.15 + .5 * fr(u * 3 + g)), .045 * (1 - fr(u * 3 + g)) + .01, .4, .5, (0, 0, 0))
    T.parca('cizim', 12, C, ((-1.95, -.5, -1.95), (1.95, .5, 1.95)), .03, .022, cizim, adapt=.4, pay=.03, boya=dict(BK, yirt_bas=.85))
    D = .8
    def disk(al, t):                                                                                            # ince, hafif dalgalı dik su diski
        f = TP * t / D
        for rk in np.arange(0, R - .02, .08):
            n = max(1, int(TP * rk / .08))
            for i in range(n):
                a = i * TP / n + rk
                al.damga(np.array([np.cos(a) * rk, .018 * np.sin(rk * 5 - f * 2 + a * 2), np.sin(a) * rk]), .06, .0, .5, (0, 0, 0))
    T.parca('disk', 8, D, ((-1.6, -.2, -1.6), (1.6, .2, 1.6)), .03, .02, disk, dongu=True, adapt=.45, pay=.02, boya=dict(BK, yirt_bas=.99))
    H = .6
    def halka(al, t):                                                                                           # kenar halkası: yırtık su yalımları halka boyunca döner
        f = TP * t / H; n = 120; a = np.linspace(0, TP, n, endpoint=False)
        for i in range(n):
            rr = R + .035 * np.sin(a[i] * 6 - f) + .02 * np.sin(a[i] * 15 + f * 2)
            al.damga(np.array([np.cos(a[i]) * rr, 0, np.sin(a[i]) * rr]), .06 + .02 * np.sin(a[i] * 9 + f), .05, .5, (0, 0, 0))
        for k in range(9):                                                                                     # dışa sivrilen yırtık dil
            b = k * TP / 9 + f / 6; s = np.linspace(0, 1, 6)
            P3 = np.stack([np.cos(b - s * .35) * (R + .05 + .28 * s), 0 * s, np.sin(b - s * .35) * (R + .05 + .28 * s)], 1)
            yol_damga(al, P3, .055 * (1 - s) + .012, .1, (0, 0, 0))
    T.parca('halka', 8, H, ((-1.9, -.25, -1.9), (1.9, .25, 1.9)), .025, .018, halka, dongu=True, adapt=.4, pay=.02, boya=dict(BK, yirt_bas=.99))
    V = .35
    def vurus(al, t):                                                                                           # yansımanın vuruşu: öne savrulan su hilali, sonunda sıçrar
        u = ss(0, V * .6, t); v = ss(V * .45, V, t); n = 40
        a = np.linspace(-1.2, 1.2, n) * (.3 + .7 * u); q = np.linspace(-1, 1, n)
        P3 = np.stack([np.sin(a) * 1.1, .4 * u + np.cos(a) * 1.1 - 1.1 + .9 * v, q * .25], 1)
        kal = (.13 * (1 - q ** 2) ** .8 + .012) * (1 - .6 * v)
        yol_damga(al, P3, kal, .15, (0, 1, 0))
        for i in range(12):                                                                                    # sıçrayan parçalar
            if v <= .02: break
            g = (i * .618) % 1; b = (g - .5) * 2.4
            al.damga(np.array([np.sin(b) * 1.1 * (1 + .6 * v), .9 + 1.4 * v * (.6 + g), (g - .5) * .5 + .3 * v * np.sin(i)]), .07 * (1 - v) + .02, .3, .5, (0, 1, 0))
    T.parca('vurus', 8, V, ((-2.2, -.5, -.9), (2.2, 2.6, .9)), .035, .025, vurus, adapt=.4, pay=.03, boya=dict(BK, yirt_bas=.6))
    B = .55
    def dagil(al, t):                                                                                           # ayna çözülür: su perdesi aşağı çöker, yerde yayılır
        u = ss(0, B, t)
        for rk in np.arange(0, R, .14):
            n = max(1, int(TP * rk / .14))
            for i in range(n):
                a = i * TP / n + rk; x = np.cos(a) * rk * (1 + .3 * u); z = np.sin(a) * rk * (1 - .4 * u)
                z = z - 4.5 * (u * (1 + .3 * fr(a * 3))) ** 2
                if z < -1.5: z = -1.5; x *= 1 + .6 * u
                al.damga(np.array([x, .1 * u * np.sin(a * 3), z]), .085 * (1 - .4 * u), .1 + .4 * u, .5, (0, 0, -1))
    T.parca('dagil', 10, B, ((-2.6, -.6, -1.7), (2.6, .6, 1.6)), .04, .03, dagil, adapt=.4, pay=.03, boya=dict(BK, yirt_bas=.55))
    T.damla(.2, .0, 4, .5)
    T.iz(lambda x, y, r, a, g: ss(.95, .6, r + .08 * g(3, 8)) * (.3 + .2 * ss(.3, .7, g(6, 3))), ton=(.04, .06, .07))
    T.bitir()


# ================================================================ Shimogakure
def j_shimogakure_no_jutsu():
    """Shimogakure (suiton.mp4 3:05-3:14): dua mühründen sonra her yer soluk mavimsi beyaza döner; yer, kristal kırağı örtüsüyle kaplanır,
    çevrede yukarıdan aşağı akan ince beyaz kırağı perdeleri (şelale gibi dikey çizgiler), dipte alçak soğuk sis; yapan saydamlaşıp kaybolur."""
    T = Teknik('shimogakure_no_jutsu')
    rng = np.random.default_rng(11)
    O = 2.0
    TOP = [(rng.uniform(0, TP), np.sqrt(rng.uniform(.0, 1)) * 5.6, rng.uniform(.25, .55), rng.uniform(0, TP)) for _ in range(90)]
    def ortu(al, t):                                                                                            # kırağı örtüsü (oyunda küçükten büyür): kıyısı dişli kristal kabuk, yumrular hafifçe soluk alır
        f = TP * t / O; Rr = 6.0; n0 = 400
        for i in range(n0):                                                                                     # gövde: yassı damgalar
            a = i * GA; r = Rr * np.sqrt((i + .5) / n0) * (1 + .07 * np.sin(a * 7))
            al.damga(np.array([np.cos(a) * r, np.sin(a) * r, -.04]), .32, .0, .5, (0, 0, 0))
        for a0, r0, h, o in TOP:                                                                                # üstünde küçük kristal yumrular
            al.damga(np.array([np.cos(a0) * r0, np.sin(a0) * r0, .02]), .07 * h / .4 * (1 + .15 * np.sin(f + o)), .2, .5, (0, 0, 0))
        n = 190
        for i in range(n):                                                                                     # dişli kıyı: dışa sivri, yatık buz iğneleri
            a = i * TP / n + .2; s = np.linspace(0, 1, 4); L = .25 + .2 * fr(i * .618)
            P3 = np.stack([np.cos(a) * (Rr + L * s), np.sin(a) * (Rr + L * s), .02 + 0 * s], 1)
            yol_damga(al, P3, .05 * (1 - s) + .012, .1, (0, 0, 0))
    T.parca('ortu', 4, O, ((-6.5, -6.5, -.4), (6.5, 6.5, .25)), .1, .06, ortu, dongu=True, adapt=.4, pay=.03, boya=dict(BK, yirt_bas=.99))
    P = 1.0
    SP = [(rng.uniform(-1.2, 1.2), rng.uniform(-.12, .12), rng.uniform(2.6, 4.8), rng.uniform(0, 1)) for _ in range(16)]
    def perde(al, t):                                                                                           # bir kırağı perdesi (oyunda çevreye dizilir): yukarıdan aşağı akan ince dikey teller
        u = t / P
        for x, y, h, g in SP:
            for k in range(2):
                ph = fr(u + g + k * .5); z0 = h * (1 - ph) + .4; L = .9 + .7 * g
                s = np.linspace(0, 1, 7); z = np.clip(z0 - s * L, 0, h)
                P3 = np.stack([x + .04 * k + 0 * s, y + .03 * np.sin(s * 3 + g * 6), z], 1)
                yol_damga(al, P3, .03 * (1 - .6 * s) * (1 - .4 * ph) + .014, .1, (0, 0, -1))
    T.parca('perde', 8, P, ((-1.45, -.35, -.1), (1.45, .35, 5.1)), .022, .016, perde, dongu=True, adapt=.4, pay=.02, boya=dict(BK, yirt_bas=.99))
    S = 1.6
    SB = [(rng.uniform(0, TP), rng.uniform(1.0, 5.0), rng.uniform(.4, .8), rng.uniform(0, TP)) for _ in range(26)]
    def sis(al, t):                                                                                             # alçak soğuk sis: yere yapışık, yavaş dönen yassı kümeler
        f = TP * t / S
        for a, r, s, o in SB:
            b = a + .25 * np.sin(f + o)
            al.damga(np.array([np.cos(b) * r, np.sin(b) * r, .25 + .12 * np.sin(f + o * 2)]), s * (1 + .12 * np.sin(f + o)), .0, .5, (0, 0, 0))
    T.parca('sis', 8, S, ((-6.2, -6.2, -.4), (6.2, 6.2, 1.4)), .09, .08, sis, dongu=True, adapt=.4, pay=.03, boya=dict(BK, yirt_bas=.99))
    G = .6
    def gizlen(al, t):                                                                                          # bedenin çevresinde kırağı sarmalı: aşağıdan yukarı sarıp dağılır
        u = ss(0, G, t); q = np.linspace(0, 1, 40)
        for k in range(3):
            a = q * TP * 2 + k * TP / 3 + u * 3; z = q * 2.0 * (.3 + .7 * u)
            r = .55 + .25 * u
            P3 = np.stack([np.cos(a) * r, np.sin(a) * r, z], 1)
            yol_damga(al, P3, .045 * (1 - q) * (1 - .6 * u) + .015, .2, (0, 0, 1))
    T.parca('gizlen', 8, G, ((-1.1, -1.1, -.1), (1.1, 1.1, 2.3)), .025, .018, gizlen, adapt=.4, pay=.02, boya=dict(BK, yirt_bas=.55))
    T.damla(.12, .0, 3, .4)
    T.iz(lambda x, y, r, a, g: ss(1., .85, r + .05 * g(3, 8)) * (.25 + .2 * ss(.3, .7, g(8, 3))), ton=(.62, .68, .74))
    T.bitir()


# ================================================================ Iryō Mizukamakiri
def j_iryo_suiton_mizukamakiri():
    """Iryō Mizukamakiri (suiton.mp4 4:41-4:52): dua mühründen sonra her önkoldan cam gibi saydam su yükselir; bilekte kalın, yukarı çıkıp
    öne kıvrılan boğum boğum peygamberdevesi kolu, iç kenarı dişli orak ucu; savrulunca ince su hilali uçar, değdiği yer kesilir."""
    T = Teknik('iryo_suiton_mizukamakiri')
    def kol_yolu(v=1.0):
        s = np.linspace(0, 1, 40)
        P3 = np.stack([0 * s, .05 + .55 * np.sin(np.pi * .55 * s) ** 1.5 + .35 * ss(.6, 1, s), .95 * np.sin(np.pi * .75 * s)], 1)   # yukarı çıkıp öne kıvrılır
        return s[s <= v + 1e-6], P3[s <= v + 1e-6]
    K = .6
    def tirpan(al, t):                                                                                          # orak kol: boğumlu, iç kenarı dişli, hafif salınır
        f = TP * t / K; s, P3 = kol_yolu(); P3 = P3.copy()
        P3[:, 0] += .03 * np.sin(f + s * 4) * s
        P3[:, 1] += .02 * np.sin(f * 1 + s * 3) * s
        kal = .075 * (1 - .75 * s ** 1.3) + .012 + .018 * np.cos(s * 9 * np.pi) ** 8 * (1 - s)
        yol_damga(al, P3, kal, .05, (0, 0, 0), s0=0, s1=1)
        for k in range(5):                                                                                     # iç kenarda dişler (alta / geriye bakan)
            w = .55 + k * .08; i = int(w * 39); p = P3[i]
            d = P3[min(i + 1, 39)] - P3[i]; d /= np.linalg.norm(d) + 1e-6
            ic = np.cross(d, [1, 0, 0]); ic /= np.linalg.norm(ic) + 1e-6
            if ic[2] > 0: ic = -ic
            yol_damga(al, np.stack([p, p + ic * .1 - d * .05]), np.array([.026, .012]), .1, (0, 0, 0))
        al.damga(np.array([0, .02, -.12]), .1, .05, .5, (0, 0, 0))                                               # bilekte toplanan su kalıbı
    T.parca('tirpan', 8, K, ((-.4, -.3, -.4), (.4, 1.2, 1.15)), .018, .013, tirpan, dongu=True, adapt=.45, pay=.02, boya=dict(BK, yirt_bas=.99))
    O = .3
    def olus(al, t):                                                                                            # bilekten sarmal su yükselip kola döner
        u = ss(0, O * .9, t); s, P3 = kol_yolu(u)
        if len(s) < 2: s, P3 = kol_yolu(.06)
        P3 = P3 + np.stack([.06 * np.cos(s * 18) * (1 - u), .06 * np.sin(s * 18) * (1 - u), 0 * s], 1)
        yol_damga(al, P3, .07 * (1 - .7 * s) + .015, .2, (0, 0, 1))
        al.damga(np.array([0, .02, -.12]), .06 + .05 * u, .3, .5, (0, 0, 0))
    T.parca('olus', 8, O, ((-.4, -.3, -.4), (.4, 1.2, 1.15)), .02, .015, olus, adapt=.4, pay=.02, boya=dict(BK, yirt_bas=.9))
    S = .3
    def kesik(al, t):                                                                                           # savrulan ince su hilali: yay boyunca süpürür, uçları incelir
        u = ss(0, S * .55, t); v = ss(S * .4, S, t); n = 46
        a = np.linspace(-1.3, 1.3, n); q = np.linspace(-1, 1, n)
        on = (q + 1) / 2 <= u + .02
        if on.sum() < 2: on[:2] = True
        Rr = 1.5 + .4 * v
        P3 = np.stack([np.sin(a) * Rr, np.cos(a) * Rr - .6 + .5 * v, 0 * a], 1)[on]
        kal = ((.06 * (1 - q ** 2) ** 1.2 + .012) * (1 - .5 * v))[on]
        yol_damga(al, P3, kal, .1, (0, 1, 0))
    T.parca('kesik', 8, S, ((-2.2, -1.2, -.3), (2.2, 2.1, .3)), .025, .018, kesik, adapt=.4, pay=.02, boya=dict(BK, yirt_bas=.55))
    T.damla(.18, .0, 4, .5)
    T.bitir()


# ================================================================ Hōmatsu Hiromori
def j_homatsu_hiromori():
    """Hōmatsu Hiromori (suiton.mp4 5:27-5:30): patlamanın ortasında yapanı içine alan iri, neredeyse görünmez sabun zarı; kıyısında
    gökkuşağı bandı, zarda yıldız parıltıları. Ağızdaki borudan küçük köpük olarak çıkıp hızla şişer; dağılırken zar yırtılıp damlalara ayrılır."""
    T = Teknik('homatsu_hiromori')
    R = 2.8
    K = 1.2
    def kubbe(al, t):                                                                                           # iri zar: yavaşça soluyan, yüzeyinde dolaşan hafif kabarma
        f = TP * t / K
        al.damga(np.zeros(3), R * (1 + .012 * np.sin(f)), .0, .5, (0, 0, 0))
        for i in range(5):
            a = i * TP / 5 + f; d = np.array([np.cos(a), np.sin(a), .4 * np.sin(f + i * 1.3)]); d /= np.linalg.norm(d)
            al.damga(d * .25, R * .93, .0, .5, (0, 0, 0))
    T.parca('kubbe', 8, K, ((-3.3, -3.3, -3.3), (3.3, 3.3, 3.3)), .07, .05, kubbe, dongu=True, adapt=.45, pay=.05, boya=dict(BK, yirt_bas=.99))
    A = .35
    def acil(al, t):                                                                                            # borudan çıkan köpük şişer (yarı çap 0.1 -> 2.8)
        u = ss(0, A, t) ** .8; r = .1 + (R - .1) * u
        al.damga(np.array([0, (1 - u) * -2.2, 0]), r, .0, .5, (0, 1, 0))
        al.damga(np.array([0, (1 - u) * -2.2 - r * .2, 0]), r * .9, .0, .5, (0, 1, 0))
    T.parca('acil', 8, A, ((-3.3, -5.6, -3.3), (3.3, 3.3, 3.3)), .07, .05, acil, adapt=.45, pay=.05, boya=dict(BK, yirt_bas=.97))
    P = .45
    rng = np.random.default_rng(12)
    PD = [rng.normal(size=3) for _ in range(70)]
    def patla(al, t):                                                                                           # zar yırtılır: yüzeyindeki parçalar dışa savrulup düşen damlalara döner
        u = ss(0, P, t)
        for d in PD:
            d = d / np.linalg.norm(d); p = d * R * (1 + .35 * u) + np.array([0, 0, -2.4 * u * u])
            q = np.stack([p, p - d * (.35 * (1 - u) + .05)])
            yol_damga(al, q, np.array([.07, .03]) * (1 - .5 * u) + .012, .2 + .4 * u, (0, 0, -1))
    T.parca('patla', 8, P, ((-4.1, -4.1, -4.9), (4.1, 4.1, 4.1)), .06, .04, patla, adapt=.4, pay=.03, boya=dict(BK, yirt_bas=.6))
    T.damla(.2, .0, 4, .5)
    T.bitir()


# ================================================================ Hōmatsu Tadayoi
def j_homatsu_tadayoi():
    """Hōmatsu Tadayoi (suiton.mp4 5:30-5:41): borudan üflenen sabun kabarcıkları havada süzülür: saydam zar, kıyısında gökkuşağı,
    ince gri kontur, üstte pencere biçimli beyaz yansıma, dibine çökmüş ince köpük tortusu; değen rakipte patlar, süre bitince söner."""
    T = Teknik('homatsu_tadayoi')
    K = 1.0
    def kabarcik(al, t):                                                                                        # süzülen kabarcık: hafifçe yamulup soluyan zar
        f = TP * t / K
        al.damga(np.zeros(3), .62, .0, .5, (0, 0, 0))
        for d, w in (((1, 0, 0), np.sin(f)), ((-1, 0, 0), np.sin(f)), ((0, 0, 1), -np.sin(f)), ((0, 0, -1), -np.sin(f)), ((0, 1, 0), np.cos(f)), ((0, -1, 0), np.cos(f))):
            al.damga(np.array(d, float) * .12 * (1 + .5 * w), .56, .0, .5, (0, 0, 0))
    T.parca('kabarcik', 8, K, ((-.9, -.9, -.9), (.9, .9, .9)), .025, .02, kabarcik, dongu=True, adapt=.45, pay=.03, boya=dict(BK, yirt_bas=.99))
    P = .4
    rng = np.random.default_rng(13)
    PD = [rng.normal(size=3) for _ in range(30)]
    def patla(al, t):                                                                                           # değince patlar: zar köpüklü su taneleriyle dışa saçılır, ortada kabaran köpük
        u = ss(0, P, t)
        al.damga(np.zeros(3), .5 * (1 - u) * (.6 + .8 * ss(0, .3, u)) + .03, .9, .5, (0, 0, 0))
        for d in PD:
            d = d / np.linalg.norm(d); p = d * (.62 + 1.6 * u) + np.array([0, 0, -1.2 * u * u])
            yol_damga(al, np.stack([p, p - d * .25 * (1 - u)]), np.array([.06, .025]) * (1 - .5 * u) + .012, .3 + .6 * (d[2] > .3), (0, 0, -1))
    T.parca('patla', 8, P, ((-2.5, -2.5, -2.9), (2.5, 2.5, 2.5)), .035, .025, patla, adapt=.4, pay=.03, boya=dict(BK, yirt_bas=.55))
    S = .45
    def son(al, t):                                                                                             # süre biter: kabarcık büzülüp tek damla olarak düşer
        u = ss(0, S, t)
        al.damga(np.array([0, 0, -1.0 * u * u]), .62 * (1 - u) ** 1.5 + .05, .1 + .3 * u, .5, (0, 0, -1))
    T.parca('son', 6, S, ((-.9, -.9, -1.5), (.9, .9, .9)), .025, .02, son, adapt=.4, pay=.03, boya=dict(BK, yirt_bas=.7))
    T.damla(.16, .0, 4, .5)
    T.bitir()


if __name__ == '__main__': calistir(globals())
