"""Suiton grup 7 - Mizuame Bakujō, Mizuame Teppō, Nensuikai, Uramiame, Sensatsu Suishō. Birim metre, ileri = +Y, yukarı = +Z.
blender -b --python grup7.py -- [id...]   (kaynak kareleri: _tmp/vs/s_bakujo, s_teppo, s_nensui, s_urami, s_sensatsu; suiton.mp4)"""
import sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from su_akisi import *

BY = dict(akis=0, eksen=(0, 0, 1), sik=(.9, .35, 2.0, 0), yat=(0, 0, 0, 0), dil_boy=.03, katman=0)
BF = dict(akis=0, eksen=(0, 1, 0), sik=(1.2, .4, 2.0, 0), yat=(0, 0, 0, 0), dil_boy=.01, katman=0)
BP = dict(akis=1, eksen=(0, 0, 0), sik=(1.4, .5, 1.4, .3), yat=(0, 0, 0, 0), dil_boy=.02, katman=0)
BD = dict(akis=0, eksen=(0, 0, 1), sik=(.4, .2, .4, 0), yat=(0, 0, 0, 0), dil_boy=.01, katman=0)
fr = lambda x: x - np.floor(x)
nrm = lambda v: np.asarray(v, float) / np.linalg.norm(v)


def ip_parca(T, ad, B, r=.045):
    """elden / ağızdan hedefe uzanan şurup ipi: +Y boyunca 1 m (oyunda boyu uzatılır)"""
    def ip(al, t):
        f = TP * t / B; q = np.linspace(0, 1, 14)
        pts = np.stack([.02 * np.sin(q * 9 - f), q, .02 * np.cos(q * 7 - f) - .03 * np.sin(np.pi * q)], 1)
        yol_damga(al, pts, r + .012 * np.sin(q * 14 - f * 2), .03, (0, 3, 0))
    T.parca(ad, 6, B, ((-.2, -.15, -.25), (.2, 1.15, .2)), .016, .012, ip, dongu=True, adapt=.4, pay=.03, boya=BF)


# ================================================================ Mizuame Bakujō
def j_mizuame_bakujo():
    """Mizuame Bakujō (suiton.mp4 2:01-2:06): ağızdan krem sarısı kalın şurup fışkırır; hedefe yassı bir topak olarak çarpar,
    sonra ayaktan omuza üst üste kalın halkalar olup sarar (krem, altı koyu bej, üstünde beyaz parlak hilal); bırakınca yere çöker."""
    T = Teknik('mizuame_bakujo')
    A = .25
    def agiz(al, t):                                                                                            # ağızda kabarıp öne sarkan şurup
        u = ss(0, A, t)
        al.damga(np.array([0, .05 + .1 * u, 0.]), .05 + .12 * u, .05, .5, (0, 2, 0))
        q = np.linspace(0, 1, 6)
        yol_damga(al, np.array([0, .12 + .08 * u, -.02]) + np.outer(q, [0, .04, -.2 * u - .02]), (.06 * (1 - q) + .02) * (.3 + .7 * u), .05, (0, 0, -2))
    T.parca('agiz', 6, A, ((-.35, -.25, -.45), (.35, .55, .35)), .018, .013, agiz, adapt=.4, pay=.05, boya=dict(BY, yirt_bas=.99))
    B = .5
    def top(al, t):                                                                                             # uçan şurup topağı: yuvarlak ön, arkaya sünen kuyruk, sarkan damlalar
        f = TP * t / B
        al.damga(np.array([.02 * np.sin(f), 0, .02 * np.cos(f)]), .26 * (1 + .06 * np.sin(f * 2)), .05, .5, (0, 3, 0))
        q = np.linspace(0, 1, 12)
        yol_damga(al, np.stack([.05 * np.sin(q * 5 - f), -q * .95, -.1 * q ** 2 + .03 * np.sin(q * 7 - f * 2)], 1), .22 * (1 - q) ** 1.2 + .03, .03, (0, 2, 0))
        for i in range(2):
            k = fr(t / B + i * .5); x = .08 * (i - .5); y0 = -.25 - .3 * i
            yol_damga(al, np.array([[x, y0, -.1], [x, y0 - .05 * k, -.2 - .25 * k]]), [.05, .03 + .03 * (1 - k)], .03, (0, 0, -2))
    T.parca('top', 8, B, ((-.5, -1.3, -.75), (.5, .45, .45)), .03, .022, top, dongu=True, adapt=.45, pay=.06, boya=BF)
    ip_parca(T, 'ip', .5)

    PZ = np.array([[0, .2], [.35, .24], [.8, .33], [1.15, .37], [1.4, .31], [1.62, .24]])
    prof = lambda z: np.interp(z, PZ[:, 0], PZ[:, 1])
    def halka(al, lo, hi, f=0., dal=0., cok=0.):
        """ayaktan omuza üst üste kalın halkalar (sıkı sarmal): halka aralığı ~boru kalınlığı, birbirine yaslanır"""
        if hi - lo < .05: return
        n = int(160 * (hi - lo)) + 4; w = np.linspace(lo, hi, n); a = w / .23 * TP
        rad = prof(w) * (1 + .9 * cok) + .02 * np.sin(a * .5)
        rr = .095 * (1 + dal * np.sin(w * 7 - f)) * (1 + .9 * cok)
        yol_damga(al, np.stack([np.cos(a) * rad, np.sin(a) * rad, w * (1 - .88 * cok) + .03], 1), rr, .04 + .08 * (np.sin(a) > .6), (0, 0, 1))
    S = .35
    def sar(al, t):                                                                                             # önce yassı topak çarpar, sonra ortadan aşağı-yukarı halkalanır
        u = ss(.06, S, t)
        if t < S * .45:
            g = ss(0, S * .45, t)
            for i in range(40):
                a = i * GA; rr = .5 * np.sqrt((i + .5) / 40) * (.4 + .8 * g) * (1 + .15 * np.sin(a * 5))
                al.damga(np.array([np.cos(a) * rr, .45 * (1 - g) + .1, .95 + np.sin(a) * rr * 1.3]), .13, .04, .5, (0, -3, 0))
        halka(al, .9 - .9 * u, .9 + .72 * u)
    T.parca('sar', 8, S, ((-.95, -.95, -.2), (.95, .95, 2.0)), .03, .022, sar, zemin=0, adapt=.45, pay=.06, boya=dict(BY, yirt_bas=.99))
    D = 1.0
    def sar_d(al, t):                                                                                           # sıkan halkalar: yukarı yürüyen kabarma
        halka(al, 0, 1.62, TP * t / D, .1)
    T.parca('sar_d', 8, D, ((-.95, -.95, -.2), (.95, .95, 2.0)), .03, .022, sar_d, dongu=True, zemin=0, adapt=.45, pay=.06, boya=BD)
    E = .6
    def erime(al, t):                                                                                           # halkalar yere çöküp yayılır
        u = ss(0, E, t)
        halka(al, 0, 1.62 * (1 - .5 * u), 0, 0, u)
        for i in range(30):
            a = i * GA; rr = (.3 + .7 * u) * np.sqrt((i + .5) / 30)
            al.damga(np.array([np.cos(a) * rr, np.sin(a) * rr, .02]), .14, .03, .5, (np.cos(a), np.sin(a), 0))
    T.parca('erime', 8, E, ((-1.4, -1.4, -.2), (1.4, 1.4, 2.0)), .035, .026, erime, zemin=0, adapt=.45, pay=.06, boya=BP)
    T.damla(.2, .0, 5, .5)
    T.iz(lambda x, y, r, a, g: ss(.9, .65, r + .1 * g(3, 8) + .05 * np.cos(a * 6)) * (.7 + .3 * ss(.3, .7, g(6, 3))), ton=(.10, .075, .04))
    T.bitir()


# ================================================================ Mizuame Teppō
def j_mizuame_teppo():
    """Mizuame Teppō (suiton.mp4 2:21-2:28): ağızdan beyaza yakın gri, kalın, yuvarlak başlı şurup kütlesi fırlar; üstünde boyuna keskin
    beyaz parlak şeritler. Çarpınca kenarı sivri dişli sıçrama olur, hedefi delikli (içi kara) düzensiz kütleyle kaplar; altından ağır damlalar sarkar."""
    T = Teknik('mizuame_teppo')
    A = .3
    def agiz(al, t):                                                                                            # ağız önünde kabarıp öne patlayan kalın şurup
        u = ss(0, A * .6, t); v = ss(A * .5, A, t)
        al.damga(np.array([0, .1 + .5 * v, 0]), .1 + .2 * u - .08 * v, .05, .5, (0, 3, 0))
        for i in range(7):
            a = i * TP / 7 + .3; q = np.linspace(0, 1, 5); L = (.15 + .25 * fr(i * .618)) * u * (1 - .7 * v)
            d = nrm([np.cos(a) * .6, .5, np.sin(a) * .6])
            yol_damga(al, np.array([0, .15, 0]) + np.outer(q * L, d), .07 * (1 - q) + .02, .05, d * 2)
    T.parca('agiz', 7, A, ((-.7, -.3, -.7), (.7, 1.2, .7)), .03, .022, agiz, adapt=.4, pay=.06, boya=dict(BF, yirt_bas=.99))
    B = .4
    def top(al, t):                                                                                             # ağır şurup kütlesi: yuvarlak baş, kalın sünen gövde, alttan sarkan damlalar
        f = TP * t / B; q = np.linspace(0, 1, 16)
        yol_damga(al, np.stack([.06 * np.sin(q * 4 - f), -q * 2.4, .04 * np.sin(q * 5 - f) - .12 * q ** 2], 1),
                  .42 * (1 - .78 * q ** .8) * (1 + .05 * np.sin(q * 9 - f * 2)) + .03, .02, (0, 4, 0))
        al.damga(np.array([0, .05, 0]), .43, .02, .5, (0, 4, 0))
        for i in range(3):
            k = fr(t / B + i / 3); y0 = -.5 - .6 * i; q2 = np.linspace(0, 1, 5)
            yol_damga(al, np.array([.1 * (i - 1), y0 - .4 * k, -.22 + .05 * i]) + np.outer(q2, [0, -.1, -.35 * (.4 + k)]), .08 * (1 - q2 * .6) + .02, .02, (0, 0, -2))
    T.parca('top', 8, B, ((-.8, -3.0, -1.1), (.8, .7, .7)), .045, .032, top, dongu=True, adapt=.45, pay=.08, boya=BF)
    S = .5
    def sicra(al, t):                                                                                           # çarpma: uçuş yönüne dik açılan sivri dişli taç, uçlarından kopan topaklar
        u = ss(0, S * .5, t); v = ss(S * .45, S, t)
        al.damga(np.zeros(3), .3 + .2 * u - .1 * v, .03, .5, (0, 0, 0))
        q = np.linspace(0, 1, 9)
        for i in range(22):
            a = i * TP / 22 + .3 * np.sin(i * 2.3); d = nrm([np.cos(a), -.5 + .6 * fr(i * .37), np.sin(a)])
            L = (.7 + 1.2 * fr(i * .618)) * u * (1 - .3 * v)
            yol_damga(al, np.outer(q * L, d) - np.outer(q ** 2, [0, 0, .3 * v]), .13 * (1 - q) ** 1.1 + .015, .03 + .3 * q ** 3, d * 3)
            if v > .05: al.damga(d * (L + .3 * v) - [0, 0, .5 * v * v], .07, .2, .5, d * 2)
    T.parca('sicra', 9, S, ((-2.3, -1.3, -2.3), (2.3, 1.0, 2.3)), .055, .04, sicra, adapt=.45, pay=.08, boya=dict(BF, yirt_bas=.85))
    K = .9
    def kapla(al, t):                                                                                           # hedefi saran düzensiz kütle: gövde boyunca topaklar, tepede kabarık taç, altta sarkan damlalar
        f = TP * t / K
        for i in range(60):
            z = .3 + 1.4 * fr(i * .618 + .05); a = i * GA; rr = .36 + .06 * np.sin(i * 1.7 + f) + .05 * (z > 1.2)
            al.damga(np.array([np.cos(a) * rr, np.sin(a) * rr, z + .03 * np.sin(f + i)]), .27 + .1 * fr(i * .37), .03, .5, (0, 0, -1))
        for i in range(9):                                                                                      # tepede yukarı kalkık sivri kenarlar
            a = i * TP / 9 + .3; q = np.linspace(0, 1, 5); d = nrm([np.cos(a) * .5, np.sin(a) * .5, 1])
            yol_damga(al, np.array([np.cos(a) * .42, np.sin(a) * .42, 1.65]) + np.outer(q * (.25 + .2 * fr(i * .7)), d), .12 * (1 - q) + .02, .05, d)
        for i in range(8):                                                                                      # alttan sarkan ağır damlalar
            a = i * TP / 8 + .2; k = fr(t / K + i * .29); q = np.linspace(0, 1, 5); L = .15 + .35 * k
            yol_damga(al, np.array([np.cos(a) * .45, np.sin(a) * .45, .35]) - np.outer(q * L, [0, 0, 1]), (.1 * (1 - .5 * q) + .02) * (1 - .3 * k), .03, (0, 0, -2))
    T.parca('kapla', 8, K, ((-1.05, -1.05, -.3), (1.05, 1.05, 2.15)), .04, .03, kapla, dongu=True, adapt=.45, pay=.06, boya=BD)
    G = .4
    def golcuk(al, t, R, f=0.):
        n = int(30 + 90 * (R / 2.) ** 2)
        for i in range(n):
            a = i * GA; rr = R * .9 * np.sqrt((i + .5) / n)
            al.damga(np.array([np.cos(a) * rr, np.sin(a) * rr, -.28 + .02 * np.sin(rr * 3 - f)]), .42, .02, .5, (np.cos(a), np.sin(a), 0))
        for i in range(64):                                                                                     # loblu kalın kenar
            a = i * TP / 64; rr = R * (1 + .1 * np.sin(a * 7 + .8) + .05 * np.sin(a * 13) + .01 * np.sin(f + a * 3))
            al.damga(np.array([np.cos(a) * rr, np.sin(a) * rr, -.06]), .26, .05, .5, (np.cos(a) * 2, np.sin(a) * 2, 0))
    def gol(al, t): golcuk(al, t, .4 + 1.6 * (1 - (1 - ss(0, G, t)) ** 2))
    T.parca('gol', 7, G, ((-2.5, -2.5, -.2), (2.5, 2.5, .5)), .07, .05, gol, zemin=0, adapt=.2, pay=.08, boya=dict(BP, yirt_bas=.99))
    D = 1.2
    def gol_d(al, t): golcuk(al, t, 2.0, TP * t / D)
    T.parca('gol_d', 7, D, ((-2.5, -2.5, -.2), (2.5, 2.5, .5)), .07, .05, gol_d, dongu=True, zemin=0, adapt=.2, pay=.08, boya=BD)
    T.damla(.22, .0, 5, .45)
    T.iz(lambda x, y, r, a, g: ss(.92, .7, r + .1 * g(3, 8) + .06 * np.cos(a * 7)) * (.7 + .3 * ss(.3, .7, g(6, 3))), ton=(.50, .51, .47))
    T.bitir()


# ================================================================ Nensuikai
def j_nensuikai():
    """Nensuikai (suiton.mp4 8:40-8:46): kalkık kolların üstünde yarı saydam, soluk gri, ortası kubbeli, kenarı kalın yuvarlak mercek gibi
    yapışkan su; değdiği şey içine gömülüp yavaşlar. Çarpınca hedefin boynundan aşağı çan gibi sarkıp onu kaplar (baş dışarıda); sonunda yere akar."""
    T = Teknik('nensuikai')
    R0 = 1.05
    def disk(al, f, ac=1., kal=1.):
        for i in range(70):
            a = i * GA; rr = R0 * .86 * np.sqrt((i + .5) / 70) * ac
            al.damga(np.array([np.cos(a) * rr, np.sin(a) * rr, .13 * (1 - (rr / R0) ** 2) * ac + .025 * np.sin(a * 3 + f) * rr / R0]), .15 * kal, .02, .5, (np.cos(a), np.sin(a), 0))
        for i in range(48):
            a = i * TP / 48; rr = R0 * ac * (1 + .05 * np.sin(a * 4 + f) + .03 * np.sin(a * 9 - f * 2))
            al.damga(np.array([np.cos(a) * rr, np.sin(a) * rr, .025 * np.sin(a * 3 - f)]), .12 * kal * (.5 + .5 * ac), .03, .5, (np.cos(a) * 2, np.sin(a) * 2, 0))
    A = .25
    def topla(al, t):                                                                                          # avuç üstünde toplanıp merceğe açılır
        u = ss(0, A, t); disk(al, 8 * t, .12 + .88 * u ** .8)
        for i in range(5):
            a = i * TP / 5; q = np.linspace(0, 1, 5)
            yol_damga(al, np.array([np.cos(a) * .15, np.sin(a) * .15, -.5 * (1 - u)]) + np.outer(q, [0, 0, .5 * (1 - u)]), .05 * (1 - u) + .01, .03, (0, 0, 2))
    T.parca('topla', 7, A, ((-1.35, -1.35, -.7), (1.35, 1.35, .45)), .035, .026, topla, adapt=.4, pay=.06, boya=dict(BY, yirt_bas=.99))
    B = .6
    def ucan(al, t):                                                                                            # uçan mercek: kenarı dalgalanır, alttan sünen ipler
        f = TP * t / B; disk(al, f)
        for i in range(4):
            a = i * TP / 4 + .5; k = fr(t / B + i * .25); q = np.linspace(0, 1, 6)
            p0 = np.array([np.cos(a) * R0 * .7, np.sin(a) * R0 * .7, -.05])
            yol_damga(al, p0 + np.outer(q, [0, -.3 - .2 * k, -.12 - .14 * k]), (.035 * (1 - .6 * q) + .01) * (1 - .4 * k), .03, (0, -1, -2))
    T.parca('disk', 8, B, ((-1.35, -1.35, -.8), (1.35, 1.35, .45)), .035, .026, ucan, dongu=True, adapt=.45, pay=.06, boya=BF)

    def can(al, u, f=0., ak=0.):
        """mercekten çana: u=0 baş hizasında yassı mercek, u=1 boyundan dize sarkan çan (tepesi baş için açık)"""
        K = 14
        for k in range(K + 1):
            h = k / K; z = 1.62 - h * (1.0 * u + .05) - 1.45 * ak * (1 - .4 * h)
            r = (R0 * (1 - .6 * h * (1 - u)) * (1 - u) + (.2 + .3 * h ** .6) * u) * (1 + .5 * ak * h + .03 * np.sin(f + h * 5))
            m = max(6, int(TP * r / .11))
            for i in range(m):
                a = i * TP / m + k * .37
                al.damga(np.array([np.cos(a) * r, np.sin(a) * r, max(.04, z)]), .085 + .03 * h + .05 * ak, .02 + .05 * (h > .9), .5, (0, 0, -1))
    S = .35
    def yapis(al, t): can(al, ss(0, S, t) ** .8)
    T.parca('yapis', 8, S, ((-1.35, -1.35, -.15), (1.35, 1.35, 1.95)), .035, .026, yapis, adapt=.45, pay=.06, boya=dict(BY, yirt_bas=.99))
    D = 1.2
    def yapis_d(al, t): can(al, 1., TP * t / D)
    T.parca('yapis_d', 8, D, ((-1.0, -1.0, -.15), (1.0, 1.0, 1.95)), .035, .026, yapis_d, dongu=True, adapt=.45, pay=.06, boya=BD)
    E = .6
    def ak(al, t):                                                                                              # çan aşağı kayıp yere yayılır
        u = ss(0, E, t); can(al, 1., 0., u * .8)
        for i in range(int(20 + 40 * u)):
            a = i * GA; rr = 1.2 * u * np.sqrt((i + .5) / (20 + 40 * u))
            al.damga(np.array([np.cos(a) * rr, np.sin(a) * rr, .03]), .14, .02, .5, (np.cos(a), np.sin(a), 0))
    T.parca('ak', 8, E, ((-1.7, -1.7, -.15), (1.7, 1.7, 1.95)), .04, .03, ak, zemin=0, adapt=.45, pay=.06, boya=BP)
    T.damla(.18, .0, 5, .5)
    T.iz(lambda x, y, r, a, g: ss(.85, .6, r + .1 * g(3, 8)) * (.6 + .4 * ss(.3, .7, g(6, 3))), ton=(.035, .045, .055))
    T.bitir()


# ================================================================ Uramiame
def j_uramiame():
    """Uramiame (suiton.mp4 11:03-11:20): mühürle gökte koyu kurşuni bulut toplanır, altında iç içe dönen sarmal çizgiler; yoğun yağmur
    yağar, yerde açık camgöbeği su birikip kabarır: üstünde dallanan beyaz köpük çizgileri; içindekinin chakrası çekilir (kaynak)."""
    T = Teknik('uramiame')
    RB = 9.
    def bulut(al, R, f=0., kal=1.):
        n = int(40 + 220 * (R / RB) ** 2)
        for i in range(n):
            a = i * GA; rr = R * .93 * np.sqrt((i + .5) / n)
            al.damga(np.array([np.cos(a) * rr, np.sin(a) * rr, .25 * np.sin(a * 3 + rr * .7) * kal]), .95 * kal, .03, .5, (0, 0, 0))
        for k in range(3):                                                                                      # alt yüzde dönen üç sarmal sırt
            w = np.linspace(.06, 1, 36); a = k * TP / 3 + w * TP * 1.4 + f; rr = R * w
            yol_damga(al, np.stack([np.cos(a) * rr, np.sin(a) * rr, -.55 * kal + 0 * w], 1), (.5 + .18 * np.sin(w * 13 + k)) * kal, .03, np.zeros(3))
        for i in range(40):                                                                                     # pürüzlü kenar
            a = i * TP / 40; rr = R * (1 + .06 * np.sin(a * 5 + 1.1))
            al.damga(np.array([np.cos(a) * rr, np.sin(a) * rr, .1 * np.sin(a * 4)]), .75 * kal, .03, .5, (0, 0, 0))
    A = .8
    def bulut_ac(al, t):
        u = ss(0, A, t); bulut(al, 1.5 + 7.5 * u ** .7, 2.5 * t, .5 + .5 * u)
    T.parca('bulut_ac', 8, A, ((-10.5, -10.5, -1.6), (10.5, 10.5, 1.4)), .25, .18, bulut_ac, adapt=.4, pay=.3, boya=dict(BD, yirt_bas=.99))
    D = 3.
    def bulut_d(al, t): bulut(al, RB, TP / 3 * t / D)
    T.parca('bulut', 8, D, ((-10.5, -10.5, -1.6), (10.5, 10.5, 1.4)), .25, .18, bulut_d, dongu=True, adapt=.4, pay=.3, boya=BD)
    RS = 8.5
    def sel(al, R, f=0., yuk=1.):
        n = int(40 + 560 * (R / RS) ** 2)
        for i in range(n):
            a = i * GA; rr = R * .92 * np.sqrt((i + .5) / n); x, y = np.cos(a) * rr, np.sin(a) * rr
            z = (-.35 + .1 * np.sin(x * .8 + f) * np.cos(y * .7 - f * .5) + .06 * np.sin(y * 1.9 + f * 2)) * yuk
            al.damga(np.array([x, y, z]), .62, .02 + .9 * ss(.82, 1, rr / R), .5, (np.cos(a), np.sin(a), 0))
        for i in range(96):                                                                                     # kabaran köpüklü kıyı
            a = i * TP / 96; rr = R * (1 + .04 * np.sin(a * 6 + f) + .03 * np.sin(a * 11))
            al.damga(np.array([np.cos(a) * rr, np.sin(a) * rr, -.12 * yuk]), .4, .95, .5, (np.cos(a) * 2, np.sin(a) * 2, 0))
    G = 1.2
    def sel_dogus(al, t):
        u = ss(0, G, t); sel(al, .8 + (RS - .8) * (1 - (1 - u) ** 2), 4 * t, .5 + .5 * u)
    T.parca('sel_dogus', 8, G, ((-9.6, -9.6, -.3), (9.6, 9.6, .7)), .2, .14, sel_dogus, zemin=0, adapt=.2, pay=.15, boya=dict(BP, yirt_bas=.99))
    D = 1.6
    def sel_d(al, t): sel(al, RS, TP * t / D)
    T.parca('sel', 8, D, ((-9.6, -9.6, -.3), (9.6, 9.6, .7)), .2, .14, sel_d, dongu=True, zemin=0, adapt=.2, pay=.15, boya=BD)
    C = .35
    def sicra(al, t):                                                                                           # damlanın suya düştüğü yerde küçük taç
        u = ss(0, C * .6, t); v = ss(C * .5, C, t); q = np.linspace(0, 1, 5)
        for i in range(9):
            a = i * TP / 9 + .3 * np.sin(i); d = nrm([np.cos(a) * .6, np.sin(a) * .6, 1])
            yol_damga(al, np.array([np.cos(a) * .12 * (1 + u), np.sin(a) * .12 * (1 + u), 0]) + np.outer(q * .32 * u * (1 - .6 * v), d), .035 * (1 - q) + .01, .5 + .5 * q, d)
        al.damga(np.array([0, 0, .15 * u * (1 - v)]), .05 * (1 - v) + .01, .9, .5, (0, 0, 2))
    T.parca('sicra', 7, C, ((-.6, -.6, -.15), (.6, .6, .55)), .02, .015, sicra, adapt=.4, pay=.03, boya=dict(BY, yirt_bas=.8))
    T.damla(.03, .0, 5, .3)
    T.iz(lambda x, y, r, a, g: ss(.97, .85, r + .06 * g(3, 8)) * (.6 + .4 * ss(.3, .7, g(6, 3))))
    T.bitir()


# ================================================================ Sensatsu Suishō
def j_sensatsu_suisho():
    """Sensatsu Suishō (suiton.mp4 11:22-11:35, Haku): tek el mühürle havadaki nem hedefin çevresinde damla damla yoğuşur, her damla
    hedefe dönük ince keskin su iğnesine uzar; hepsi bir anda merkeze saplanır, sivri kenarlı açık mavi su patlaması."""
    T = Teknik('sensatsu_suisho')
    O = .8
    def igne(al, t):                                                                                            # tek iğne: damla yoğuşur, ucu +Y'ye bakan iğneye uzar
        u = ss(.02, .3, t); v = ss(.28, .6, t)
        if v < .03:
            al.damga(np.zeros(3), .025 + .055 * u, .2, .5, (0, 1, 0)); return
        L = .1 + .8 * v; q = np.linspace(0, 1, 16)
        r = (.06 * (1 - v) + .03) * np.sin(np.pi * np.clip(q * 1.04, 0, 1)) ** .55 * (1.15 - .75 * q) + .005
        yol_damga(al, np.outer(q * L - L * .45, [0, 1, 0]), r, .1 + .7 * q ** 5, (0, 3, 0))
    T.parca('igne', 10, O, ((-.17, -.6, -.17), (.17, .62, .17)), .01, .007, igne, adapt=.4, pay=.03, boya=dict(BF, yirt_bas=.995))
    P = .5
    def patla(al, t):                                                                                           # merkezde sivri kenarlı, delikli su patlaması
        u = ss(0, P * .55, t); R = .4 + 1.8 * u ** .7
        for i in range(40):
            a = i * GA; b = np.arccos(1 - 2 * (i + .5) / 40); d = np.array([np.sin(b) * np.cos(a), np.sin(b) * np.sin(a), np.cos(b)])
            al.damga(d * R * (.6 + .25 * fr(i * .618)), (.62 + .2 * fr(i * .37)) * (1 - .3 * u), .05, .5, d * 2)
        q = np.linspace(0, 1, 6)
        for i in range(26):
            a = i * GA * 1.3 + .7; b = np.arccos(1 - 2 * (i + .5) / 26); d = np.array([np.sin(b) * np.cos(a), np.sin(b) * np.sin(a), np.cos(b)])
            L = (.5 + .6 * fr(i * .618)) * (.4 + .6 * u)
            yol_damga(al, np.outer(R * .8 + q * L * 1.4, d), .22 * (1 - q) ** 1.2 + .015, .05 + .6 * q ** 3, d * 3)
    T.parca('patla', 9, P, ((-3.3, -3.3, -3.3), (3.3, 3.3, 3.3)), .07, .055, patla, adapt=.45, pay=.1, boya=dict(BP, yirt_bas=.6))
    T.damla(.14, .0, 5, .6)
    T.iz(lambda x, y, r, a, g: ss(.8, .5, r + .12 * g(4, 8)) * (.6 + .4 * ss(.3, .7, g(6, 3))))
    T.bitir()


if __name__ == '__main__': calistir(globals())
