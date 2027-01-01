"""Suiton grup 6 - Senshokukō, Mizuame Nabara, Suirō no Jutsu, Tate Eboshi (Gōsuiwan'da su yok: kaynakta yalnız kas şişer). Birim metre, ileri = +Y, yukarı = +Z.
blender -b --python grup6.py -- [id...]   (kaynak kareleri: _tmp/vs/s_senshoku, s_mizuame, s_suiro, s_eboshi, s_gosuiwan; suiton.mp4)"""
import sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from su_akisi import *

BY = dict(akis=0, eksen=(0, 0, 1), sik=(.9, .35, 2.0, 0), yat=(0, 0, 0, 0), dil_boy=.03, katman=0)
BF = dict(akis=0, eksen=(0, 1, 0), sik=(1.2, .4, 2.0, 0), yat=(0, 0, 0, 0), dil_boy=.01, katman=0)
BP = dict(akis=1, eksen=(0, 0, 0), sik=(1.4, .5, 1.4, .3), yat=(0, 0, 0, 0), dil_boy=.02, katman=0)
BD = dict(akis=0, eksen=(0, 0, 1), sik=(.4, .2, .4, 0), yat=(0, 0, 0, 0), dil_boy=.01, katman=0)
fr = lambda x: x - np.floor(x)


def kopekbaligi(al, b, f, L, agiz=.35, isi=.25, kiv=0.):
    """tek köpekbalığı: b = gövde ortası, f = burnun yönü, L = boy. Sivri burun, açık çene, sırt yüzgeci, iki loblu kuyruk, yan yüzgeçler."""
    f = np.asarray(f, float); f /= np.linalg.norm(f)
    u = np.array([0, 0, 1.]) - f * f[2]; u = u / np.linalg.norm(u) if np.linalg.norm(u) > .1 else np.array([0, 1., 0])
    s = np.cross(f, u)
    w = np.linspace(0, 1, 13)                                                                              # 0 burun, 1 kuyruk kökü
    r = L * (.03 + .12 * np.sin(np.pi * np.clip(w ** .75 * 1.02, 0, 1)) ** .8) * (1 - .55 * w ** 3)
    yan = np.outer(np.sin(w * 3.2) * w, s) * L * .06 * kiv                                                 # yüzerken gövde kıvrımı
    c = b + np.outer((.5 - w) * L, f) + yan
    for j in range(13):
        if w[j] < .26 and agiz > .02:                                                                       # çene: burunda üst ve alt çene ayrılır
            a = (.26 - w[j]) / .26 * agiz * L * .55
            al.damga(c[j] + u * (a * .45 + r[j] * .15), r[j] * .62, isi + .1, .5, f * 3)
            al.damga(c[j] - u * (a * .75 + r[j] * .2), r[j] * .5, isi + .1, .5, f * 3)
        else:
            al.damga(c[j], r[j], isi, .5, f * 3)
    q = np.linspace(0, 1, 6)
    yol_damga(al, c[5] + u * r[5] * .7 + np.outer(q, u * L * .26 - f * L * .14), L * (.07 * (1 - q) + .008), isi, f * 3)        # sırt yüzgeci
    k = c[-1]
    yol_damga(al, k + np.outer(q, u * L * .24 - f * L * .2), L * (.045 * (1 - q) + .007), isi, f * 3)                          # kuyruk üst lob
    yol_damga(al, k + np.outer(q, -u * L * .15 - f * L * .12), L * (.04 * (1 - q) + .007), isi, f * 3)                        # alt lob
    for sg in (1, -1):
        yol_damga(al, c[4] - u * r[4] * .5 + np.outer(q, s * sg * L * .2 - f * L * .1 - u * L * .08), L * (.04 * (1 - q) + .006), isi, f * 3)


# ================================================================ Senshokukō
def j_suiton_senshokuko():
    """Senshokukō (suiton.mp4 12:20-12:26, Kisame/Mist): yapanın altından kabaran koyu lacivert su, 30 m'lik dev duvara açılır;
    duvarın önünde zikzak beyaz köpük çizgisi ve üstünde serpinti benekleri (boya), tepesi sayısız küçük köpekbalığı yüzgeci;
    duvarın önünden açık mavi köpekbalıkları sıçrayıp suya dalar. Sonunda alçak sele çöküp yayılır."""
    T = Teknik('suiton_senshokuko')
    H0 = 7.5; W0 = 15.
    ks = dalga_kesit(11, .6)

    def duvar(al, t, gen, boy, f, ileri=0.):
        nx = max(8, int(2 * gen / .55))
        for i in range(nx + 1):
            x = -gen + 2 * gen * i / nx; e = np.sin(np.pi * i / nx) ** .3
            h = boy * e * (1 + .06 * np.sin(x * .33 + f) + .04 * np.sin(x * .9 - f * 2))
            if h < .2: continue
            for j, (y, z) in enumerate(ks):
                al.damga(np.array([x, y * 2.2 + ileri, max(.1, z * h)]), .55 + .15 * (1 - j / 11), .03 + .85 * ss(.15, 0, z) * ss(-.2, .3, y), .5, (0, 5, 0))
            if e > .5:                                                                            # tepe: sıra sıra küçük köpekbalığı yüzgeçleri
                q = np.linspace(0, 1, 5); tp = np.array([x + .2 * np.sin(i * 1.7), .05 * 2.2 + ileri - .2, h * .98])
                L = (.9 + .8 * fr(i * .618)) * min(1, boy / H0)
                yol_damga(al, tp + np.outer(q, [0, -.25 * L, L]), .16 * (1 - q) + .02, .35, (0, 5, 0))
        for i in range(int(gen / .45)):                                                                          # önde alçak köpüklü sel
            x = -gen * .95 + 1.9 * gen * i / max(1, int(gen / .45) - 1)
            al.damga(np.array([x, 1.2 + ileri + .3 * np.sin(x * .7 + f), .3]), .5, .9, .5, (0, 8, 0))

    P = .45
    def dogus(al, t):                                                                                           # kabarıp iki yana açılan duvar
        u = ss(0, P, t)
        duvar(al, t, 3 + (W0 - 3) * u ** .7, H0 * (.15 + .85 * u), 9 * t)
    T.parca('dogus', 8, P, ((-16.5, -5.5, -.2), (16.5, 4.5, 10.5)), .24, .15, dogus, zemin=0, adapt=.45, pay=.2, boya=dict(BF, yirt_bas=.99))
    D = .6
    def duvar_d(al, t):
        duvar(al, t, W0, H0, TP * t / D)
    T.parca('duvar', 10, D, ((-16.5, -5.5, -.2), (16.5, 4.5, 10.5)), .24, .15, duvar_d, dongu=True, zemin=0, adapt=.45, pay=.2, boya=BF)
    S = .9
    def sura(al, t):                                                                                            # duvarın önünden sıçrayıp dalan köpekbalıkları
        for i in range(8):
            k = fr(t / S + i * .381); x = -12 + 24 * fr(i * .618 + .1)
            L = 3.6 + 1.0 * fr(i * .37)
            y = -.3 + 4.6 * k; z = H0 * .8 + 2.4 * np.sin(np.pi * k) - 5.4 * k ** 2
            v = np.array([0, 4.6, 2.4 * np.pi * np.cos(np.pi * k) - 10.8 * k]); v /= np.linalg.norm(v)
            if .04 < k < .96: kopekbaligi(al, np.array([x, y, z]), v, L, agiz=.25 + .2 * np.sin(np.pi * k * 2) ** 2, isi=.15, kiv=np.sin(k * 9 + i))
            for g in (0, 1):                                                                                    # çıkış ve dalış yerinde köpük
                kk = k if g == 0 else k - .85
                if 0 <= kk < .15:
                    for m in range(5):
                        a = m * TP / 5; al.damga(np.array([x + np.cos(a) * .6, (-.3 if g == 0 else 4.0) + np.sin(a) * .4, (H0 * .8 if g == 0 else 1.0) + kk * 4]), .4 * (1 - kk * 5), .95, .5, (0, 2, 3))
    T.parca('sura', 12, S, ((-15.5, -3.5, -.2), (15.5, 7.5, 10.6)), .17, .11, sura, dongu=True, adapt=.45, pay=.15, boya=BF)
    C = .7
    def cok(al, t):                                                                                             # duvar çöküp öne yayılan alçak sel
        u = ss(0, C, t)
        duvar(al, t, W0 * (1 + .15 * u), H0 * (1 - .88 * u), 9 * t, ileri=4.5 * u)
    T.parca('cok', 9, C, ((-18.5, -5.5, -.2), (18.5, 9.5, 10.5)), .24, .15, cok, zemin=0, adapt=.45, pay=.2, boya=BF)
    T.damla(.17, .0, 5, .55)
    T.iz(lambda x, y, r, a, g: ss(.98, .8, np.maximum(abs(x), abs(y) * .9) + .1 * g(3, 8)) * (.6 + .4 * ss(.3, .7, g(6, 3))))
    T.bitir()


# ================================================================ Mizuame Nabara
def j_suiton_mizuame_nabara():
    """Mizuame Nabara (suiton.mp4 12:40-12:43): mühürden ağızdan kalın şurup dökülür, yere bal rengi parlak ince bir örtü olup yayılır;
    yüzeyinde koyu camgöbeği akış çizgileri, kenarı kalın kabarık; basanın ayağına yapışıp uzayan teller."""
    T = Teknik('suiton_mizuame_nabara')
    P = .35
    def dok(al, t):                                                                                             # ağızdan (z 1,5) yere 5 m ileri yay çizen kalın şurup
        bas = ss(0, .14, t); son = ss(.18, P, t)
        n = 22; w = np.linspace(son, bas, n)
        pts = np.stack([.06 * np.sin(w * 7 + t * 20), .3 + 4.7 * w, 1.5 * (1 - w) ** 1.4 + 1.1 * w * (1 - w)], 1)
        yol_damga(al, pts, .09 + .22 * w ** 1.5, .02, (0, 6, -3))
        if bas > .95:                                                                                           # yere çarpan ağır topak, yassılaşır
            g = ss(.12, P, t)
            for i in range(10):
                a = i * GA; rr = 1.1 * g * np.sqrt((i + .5) / 10)
                al.damga(np.array([np.cos(a) * rr, 5 + np.sin(a) * rr, .12]), .38 - .1 * g, .04, .5, (np.cos(a), np.sin(a), 0))
    T.parca('dok', 8, P, ((-1.8, -.4, -.2), (1.8, 7., 2.2)), .06, .045, dok, zemin=0, adapt=.45, pay=.1, boya=BF)
    G = .5
    def gol(al, t):                                                                                             # yayılan örtü: ağır, kalın kenarlı
        R = .6 + 3.9 * (1 - (1 - ss(0, G, t)) ** 2)
        n = int(30 + 120 * (R / 4.5) ** 2)
        for i in range(n):
            a = i * GA; rr = R * .92 * np.sqrt((i + .5) / n)
            al.damga(np.array([np.cos(a) * rr, np.sin(a) * rr, -.3]), .5, .02, .5, (np.cos(a) * 2, np.sin(a) * 2, 0))
        for i in range(90):                                                                                    # kabarık dalgalı kenar
            a = i * TP / 90; rr = R * (1 + .07 * np.sin(a * 5 + 1.3) + .05 * np.sin(a * 11))
            al.damga(np.array([np.cos(a) * rr, np.sin(a) * rr, -.04]), .36, .05, .5, (np.cos(a) * 3, np.sin(a) * 3, 0))
    T.parca('gol', 8, G, ((-5.3, -5.3, -.2), (5.3, 5.3, .7)), .1, .08, gol, zemin=0, adapt=.2, pay=.1, boya=dict(BP, yirt_bas=.99))
    D = 1.6
    def gol_d(al, t):                                                                                           # duran göl: yavaş kabaran kalın sırtlar
        f = TP * t / D
        for i in range(150):
            a = i * GA; rr = 4.5 * .92 * np.sqrt((i + .5) / 150)
            al.damga(np.array([np.cos(a) * rr, np.sin(a) * rr, -.3 + .03 * np.sin(rr * 2.2 - f)]), .5, .02, .5, (np.cos(a), np.sin(a), 0))
        for k in range(3):                                                                                     # yavaş kabaran kalın şurup sırtları
            rk = 4.5 * (.42 + .26 * k); m = int(30 + 16 * k)
            for i in range(m):
                a = i * TP / m + k; rr = rk * (1 + .05 * np.sin(a * 4 + f + k))
                al.damga(np.array([np.cos(a) * rr, np.sin(a) * rr, -.08 + .04 * np.sin(f + a * 3)]), .24, .04, .5, (np.cos(a), np.sin(a), 0))
        for i in range(90):
            a = i * TP / 90; rr = 4.5 * (1 + .07 * np.sin(a * 5 + 1.3) + .05 * np.sin(a * 11) + .015 * np.sin(f + a * 2))
            al.damga(np.array([np.cos(a) * rr, np.sin(a) * rr, -.04]), .36, .05, .5, (np.cos(a), np.sin(a), 0))
    T.parca('gol_d', 8, D, ((-5.3, -5.3, -.2), (5.3, 5.3, .7)), .1, .08, gol_d, dongu=True, zemin=0, adapt=.2, pay=.1, boya=BD)
    E = .7
    def tel(al, t):                                                                                             # ayaktan yukarı uzayıp incelen, kopan teller
        for i in range(4):
            a = i * TP / 4 + .4; b = np.array([np.cos(a) * .22, np.sin(a) * .22, 0])
            hg = (.45 + .15 * (i % 2)) * ss(0, .3, t) + .35 * ss(.3, E, t); kop = ss(.42, .6, t + .03 * i)
            q = np.linspace(0, 1, 9); orta = 1 - .8 * ss(.1, .5, t)
            pts = b + np.outer(q, [np.cos(a) * .05, np.sin(a) * .05, hg])
            rr = (.06 + .03 * (1 - q)) * (1 - (1 - orta) * np.sin(np.pi * q)) * (1 - kop * ss(.35, .65, q) * ss(.75, .45, q)) + .006
            yol_damga(al, pts, rr, .02, (0, 0, 2))
            al.damga(b + [0, 0, .04], .16, .02, .5, (0, 0, 0))
    T.parca('tel', 7, E, ((-.7, -.7, -.1), (.7, .7, 1.2)), .025, .018, tel, zemin=0, adapt=.4, pay=.05, boya=BY)
    T.damla(.2, .0, 5, .45)
    T.iz(lambda x, y, r, a, g: ss(.95, .8, r + .08 * g(3, 8) + .04 * np.cos(a * 5)) * (.7 + .3 * ss(.3, .7, g(6, 3))), ton=(.11, .075, .03))
    T.bitir()


# ================================================================ Suirō no Jutsu
def j_suiro_no_jutsu():
    """Suirō no Jutsu (suiton.mp4 12:11-12:17, Kisame/Zabuza): hedefin dibinde beyaz su patlar, iki sarmal su teli onu sarıp yükselir ve
    açık mavi, kenarı koyu mavi, içinde beyaz kıvrık akış çizgileri dönen saydam küreye kapanır; atanın kolu küreye su teliyle bağlı.
    Bırakılınca küre yere yığılır."""
    T = Teknik('suiro_no_jutsu')
    R0 = 1.7; ZM = 1.3                                                                                     # küre merkezi yerden 1,3 m (hedefin gövdesi ortada)
    P = .3
    def cik(al, t):                                                                                             # yerde patlayan beyaz su + yükselen iki sarmal tel
        u = ss(0, P, t)
        for i in range(16):
            a = i * TP / 16; L = (.5 + .7 * fr(i * .618)) * ss(0, .15, t); q = np.linspace(0, 1, 5)
            d = np.array([np.cos(a) * .6, np.sin(a) * .6, 1.]); d /= np.linalg.norm(d)
            yol_damga(al, np.array([np.cos(a) * .7, np.sin(a) * .7, 0]) + np.outer(q * L, d), .12 * (1 - q) + .02, .95, d * 4)
        for k in range(2):
            n = 26; w = np.linspace(0, u, n); a = k * np.pi + w * TP * 1.3
            rr = 1.25 * (1 - .25 * w) * (1 - .6 * ss(.7, 1, u) * w)
            yol_damga(al, np.stack([np.cos(a) * rr, np.sin(a) * rr, w * (ZM + R0) * .95], 1), .16 + .04 * np.sin(w * 9), .3, (0, 0, 6))
        if u > .6:                                                                                              # tepede kapanmaya başlayan küre kabuğu
            g = ss(.6, 1, u)
            for i in range(60):
                a = i * GA; b = np.arccos(1 - 2 * ((i + .5) / 60)); d = np.array([np.sin(b) * np.cos(a), np.sin(b) * np.sin(a), np.cos(b)])
                if d[2] > 1 - 2 * g: al.damga(d * R0 * .85 + [0, 0, ZM], .36, .1, .5, (0, 0, 2))
    T.parca('cik', 7, P, ((-2.4, -2.4, -.2), (2.4, 2.4, ZM + R0 + .8)), .085, .06, cik, zemin=0, adapt=.45, pay=.12, boya=dict(BY, yirt_bas=.99))
    K = 1.0
    def kure(al, t):                                                                                            # titreyen hapis küresi (merkez 0)
        f = TP * t / K
        for i in range(170):
            a = i * GA; b = np.arccos(1 - 2 * ((i + .5) / 170)); d = np.array([np.sin(b) * np.cos(a), np.sin(b) * np.sin(a), np.cos(b)])
            R = R0 * (1 + .035 * np.sin(a * 3 + f) * np.sin(b * 2 + f) + .02 * np.sin(b * 5 - f * 2))
            al.damga(d * R * .87, .42, .03 + .5 * ss(.9, 1, d[2]), .5, (-d[1] * 3, d[0] * 3, 0))
    T.parca('kure', 10, K, ((-2.4, -2.4, -2.4), (2.4, 2.4, 2.4)), .085, .06, kure, dongu=True, adapt=.5, pay=.15,
            boya=dict(akis=0, eksen=(0, 0, 1), sik=(.8, .3, .6, .4), yat=(0, 0, 0, 0), dil_boy=.01, katman=0))
    B = .5
    def kol(al, t):                                                                                             # atanın elinden küreye uzanan su teli: +Y boyunca 1 m (oyunda boya uzatılır)
        f = TP * t / B; q = np.linspace(0, 1, 14)
        pts = np.stack([.025 * np.sin(q * 9 - f), q, .025 * np.cos(q * 7 - f)], 1)
        yol_damga(al, pts, .055 + .015 * np.sin(q * 14 - f * 2), .1, (0, 3, 0))
    T.parca('kol', 6, B, ((-.2, -.15, -.2), (.2, 1.15, .2)), .016, .012, kol, dongu=True, adapt=.4, pay=.03, boya=BF)
    N = .55
    def nefes(al, t):                                                                                           # basınç vuruşunda ağızdan kaçan hava kabarcıkları (küre tepesine)
        for i in range(6):
            k = t / N - i * .08
            if k <= 0: continue
            al.damga(np.array([.08 * np.sin(i * 2.1), .06 * np.cos(i * 1.7), k * 1.6]), .05 + .05 * k + .02 * (i % 2), .7, .5, (0, 0, 2))
    T.parca('nefes', 6, N, ((-.5, -.5, -.2), (.5, .5, 1.8)), .03, .022, nefes, adapt=.4, pay=.04, boya=BY)
    C = .65
    def cok(al, t):                                                                                             # küre yere yığılır: dibe akan kütle + taç sıçrama + yayılan gölcük
        d1 = ss(0, .35, t); R = R0 * (1 - .9 * d1); zc = R0 * (1 - d1)
        for i in range(80):
            a = i * GA; b = np.arccos(1 - 2 * ((i + .5) / 80)); d = np.array([np.sin(b) * np.cos(a), np.sin(b) * np.sin(a), np.cos(b)])
            if R > .2: al.damga(np.array([d[0] * (R + 1.2 * d1), d[1] * (R + 1.2 * d1), d[2] * R + zc]) * .9, .4, .1, .5, (d[0] * 3, d[1] * 3, -4))
        g = ss(.15, C, t); Rp = .8 + 2.6 * g
        for i in range(70):
            a = i * GA; rr = Rp * np.sqrt((i + .5) / 70)
            al.damga(np.array([np.cos(a) * rr, np.sin(a) * rr, .06]), .3, .1 + .6 * ss(Rp * .8, Rp, rr), .5, (np.cos(a) * 3, np.sin(a) * 3, 0))
        if t > .2:
            k = ss(.2, C, t)
            for i in range(24):
                a = i * TP / 24; q = np.linspace(0, 1, 9); L = (.7 + .5 * fr(i * .618)) * ss(0, .3, k) * (1 - .6 * ss(.6, 1, k))
                d = np.array([np.cos(a), np.sin(a), 1.4]); d /= np.linalg.norm(d)
                yol_damga(al, np.array([np.cos(a) * Rp, np.sin(a) * Rp, .1]) + np.outer(q * L, d) - np.outer(q ** 2, [0, 0, .4 * k]), .1 * (1 - q) + .015, .7 + .3 * q, d * 3)
    T.parca('cok', 9, C, ((-4.4, -4.4, -.2), (4.4, 4.4, 2 * R0 + .3)), .09, .065, cok, zemin=0, adapt=.45, pay=.12, boya=BP)
    T.damla(.15, .0, 5, .6)
    T.iz(lambda x, y, r, a, g: ss(.95, .7, r + .12 * g(4, 8)) * (.6 + .4 * ss(.3, .7, g(6, 3))))
    T.bitir()


# ================================================================ Tate Eboshi
def j_suiton_tate_eboshi():
    """Tate Eboshi (suiton.mp4 9:00-9:08, Suigetsu): sudan beyaz bir kabarışla dev, soluk gri-mavi yarı saydam kubbe kalkar; kenar boyunca
    dışa bakan kalın su dikenleri, tepesinde uzun tek sırt dikeni; yüzeyinde beyaz kıvrık girdap çizgileri (boya). Sonunda yere boşalır."""
    T = Teknik('suiton_tate_eboshi')
    W, H, Dd = 8.5, 9.0, 6.0

    def kubbe(al, f, kh, kw, diken):
        for i in range(260):
            a = i * GA; b = np.arccos(1 - ((i + .5) / 260)); d = np.array([np.sin(b) * np.cos(a), np.sin(b) * np.sin(a), np.cos(b)])
            p = np.array([d[0] * W * kw, d[1] * Dd * kw, d[2] * H * kh]) * (1 + .025 * np.sin(a * 3 + f) * np.sin(b * 3)) * .9
            al.damga(p, .95, .03 + .7 * ss(.25, .05, d[2]) * ss(.6, 1, kw), .5, (0, 0, 3))
        if diken <= 0: return
        q = np.linspace(0, 1, 7)
        for k in range(13):                                                                                   # silüet boyunca dışa bakan dikenler, tepede uzun sırt
            ang = -1.45 + 2.9 * k / 12; top = k == 6
            p0 = np.array([np.sin(ang) * W * kw, 0, np.cos(ang) * H * kh]) * .92
            n = np.array([np.sin(ang) / W, 0, np.cos(ang) / H]); n /= np.linalg.norm(n); n = n + [0, 0, .2]; n /= np.linalg.norm(n)
            if top: n = np.array([0, -.08, 1.])
            L = (5.0 if top else 2.0 + 1.0 * fr(k * .618)) * diken; rb = .85 if top else .55
            yol_damga(al, p0 + np.outer(q * L, n) + np.outer(np.sin(q * np.pi * .8) * L * .04, [0, -1, 0]), rb * (1 - q) ** .9 + .03, .05, n * 2)
        for k in range(6):                                                                                    # önyüzde kısa dikenler
            a2 = -.9 + 1.8 * fr(k * .618 + .2); el = .3 + .45 * fr(k * .37 + .1)
            p0 = np.array([np.sin(a2) * W * .8 * np.cos(el * 1.2), Dd * .75 * np.cos(el), el * H]) * np.array([kw, kw, kh])
            n = np.array([np.sin(a2) * .4, 1., .5]); n /= np.linalg.norm(n)
            yol_damga(al, p0 + np.outer(q * (1.0 + .6 * fr(k * .7)) * diken, n), .3 * (1 - q) + .02, .05, n * 2)

    P = .45
    def yuksel(al, t):                                                                                         # sudan beyaz kabarış, kubbe kalkar
        u = ss(0, P, t); kh = .05 + .95 * (1 - (1 - u) ** 2.2) * (1 + .06 * np.sin(u * np.pi)); kw = .6 + .4 * ss(0, .6, u)
        kubbe(al, 9 * t, kh, kw, ss(.55, 1, u))
        for i in range(30):                                                                                    # tabanda dışa sıçrayan beyaz taç
            a = i * TP / 30; q = np.linspace(0, 1, 10); L = (1.4 + 1.2 * fr(i * .618)) * ss(0, .5, u) * (1 - .5 * ss(.7, 1, u))
            d = np.array([np.cos(a) * .7, np.sin(a) * .7, 1.]); d /= np.linalg.norm(d)
            b = np.array([np.cos(a) * W * kw * .95, np.sin(a) * Dd * kw * .95, .1])
            yol_damga(al, b + np.outer(q * L, d), .3 * (1 - q) + .03, .95, d * 4)
    T.parca('yuksel', 9, P, ((-12, -9, -.2), (12, 9, 15.5)), .2, .14, yuksel, zemin=0, adapt=.45, pay=.2, boya=dict(BY, yirt_bas=.99))
    K = 1.2
    def dur(al, t):
        f = TP * t / K
        kubbe(al, f, 1 + .015 * np.sin(f), 1 + .01 * np.cos(f), 1.)
        for i in range(96):                                                                                    # tabanı besleyen köpüklü su halkası
            a = i * TP / 96; rr = 1 + .04 * np.sin(a * 6 + f)
            al.damga(np.array([np.cos(a) * W * .93 * rr, np.sin(a) * Dd * .93 * rr, .2]), .5, .85, .5, (np.cos(a) * 2, np.sin(a) * 2, 0))
    T.parca('kubbe', 10, K, ((-12, -9, -.2), (12, 9, 15.5)), .2, .14, dur, dongu=True, zemin=0, adapt=.45, pay=.2,
            boya=dict(akis=0, eksen=(0, 0, 1), sik=(.5, .25, .8, .3), yat=(0, 0, 0, 0), dil_boy=.02, katman=0))
    C = .55
    def cok(al, t):                                                                                            # kubbe çöküp yere boşalır, dışa yayılan sel
        u = ss(0, C, t)
        kubbe(al, 9 * t, 1 - .95 * u, 1 + .3 * u, 1 - ss(0, .4, u))
        if u > .3:
            for i in range(48):
                a = i * TP / 48; q = np.linspace(0, 1, 10); L = (1.2 + 1.0 * fr(i * .618)) * ss(.3, .7, u) * (1 - .6 * ss(.8, 1, u))
                d = np.array([np.cos(a), np.sin(a), .7]); d /= np.linalg.norm(d)
                b = np.array([np.cos(a) * W * 1.25, np.sin(a) * Dd * 1.25, .15])
                yol_damga(al, b + np.outer(q * L, d), .25 * (1 - q) + .03, .9, d * 4)
    T.parca('cok', 8, C, ((-13.5, -10, -.2), (13.5, 10, 15.5)), .2, .14, cok, zemin=0, adapt=.45, pay=.2, boya=BP)
    Y = .35
    def yut(al, t):                                                                                            # yutulan mermi: kubbe yüzünde içe çöken su lokması (+Y dışa)
        k = ss(0, Y, t)
        for i in range(14):
            a = i * TP / 14; rr = .25 + 1.1 * k
            al.damga(np.array([np.cos(a) * rr, .1 * (1 - k), np.sin(a) * rr]), .16 * (1 - .6 * k), .7, .5, (np.cos(a) * 3, 0, np.sin(a) * 3))
        for i in range(6):
            a = i * TP / 6 + .4; q = np.linspace(0, 1, 4); L = .7 * ss(0, .4, k) * (1 - .7 * ss(.6, 1, k))
            d = np.array([np.cos(a) * .5, 1., np.sin(a) * .5]); d /= np.linalg.norm(d)
            yol_damga(al, np.outer(q * L, d), .07 * (1 - q) + .01, .8, d * 3)
    T.parca('yut', 6, Y, ((-1.8, -.6, -1.8), (1.8, 1.2, 1.8)), .05, .035, yut, adapt=.4, pay=.06, boya=BP)
    T.damla(.18, .0, 5, .55)
    T.iz(lambda x, y, r, a, g: ss(.95, .7, r + .1 * g(3, 8)) * (.6 + .4 * ss(.3, .7, g(6, 3))))
    T.bitir()


if __name__ == '__main__': calistir(globals())
