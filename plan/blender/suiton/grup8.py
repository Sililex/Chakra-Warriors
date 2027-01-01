"""Suiton grup 8 - Mizufūsen, Kugutsu Suiton Yōame no Mai, Ame Kakure, Suigun Suima, Ukojizai. Birim metre, ileri = +Y, yukarı = +Z.
blender -b --python grup8.py -- [id...]   (kaynak kareleri: _tmp/vs/s_mizuf, s_yoame, s_amek (+ z_amek yakın), s_suigun, s_ukoji; suiton.mp4)"""
import sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from su_akisi import *

BY = dict(akis=0, eksen=(0, 0, 1), sik=(.9, .35, 2.0, 0), yat=(0, 0, 0, 0), dil_boy=.03, katman=0)
BF = dict(akis=0, eksen=(0, 1, 0), sik=(1.2, .4, 2.0, 0), yat=(0, 0, 0, 0), dil_boy=.01, katman=0)
BP = dict(akis=1, eksen=(0, 0, 0), sik=(1.4, .5, 1.4, .3), yat=(0, 0, 0, 0), dil_boy=.02, katman=0)
BD = dict(akis=0, eksen=(0, 0, 1), sik=(.4, .2, .4, 0), yat=(0, 0, 0, 0), dil_boy=.01, katman=0)
fr = lambda x: x - np.floor(x)
nrm = lambda v: np.asarray(v, float) / np.linalg.norm(v)


def kure_yon(i, n):
    a = i * GA; b = np.arccos(1 - 2 * (i + .5) / n)
    return np.array([np.sin(b) * np.cos(a), np.sin(b) * np.sin(a), np.cos(b)])


def dikenler(al, n, R, L, kal, isi, yuk=0., tohum=0.):
    """merkezden dışa sivri dikenler (kalın dip, iğne uç): R iç yarıçap, L diken boyu, yuk = yukarı yığılma"""
    q = np.linspace(0, 1, 7)
    for i in range(n):
        d = kure_yon(i, n)
        d = nrm(d + [0, 0, yuk])
        l = L * (.55 + .7 * fr(i * .618 + tohum))
        yol_damga(al, np.outer(R + q * l, d), kal * (1 - q) ** 1.3 + .012, isi + .4 * q ** 2, d * 2)


# ================================================================ Mizufūsen
def j_mizufusen_no_jutsu():
    """Mizufūsen (suiton.mp4 11:35-11:52): avuçtan saydam, gökkuşağı kıyılı su balonları kabarır; yassı-yuvarlak balon titreyerek süzülür,
    çevresinde küçük kabarcıklar; değdiği yerde balon patlar, krem-bej sivri dişli patlama (kaynağın sonu) yükselir."""
    T = Teknik('mizufusen_no_jutsu')
    B = .6
    def balon(al, t):                                                                                           # titreyen balon: yassılaşıp uzayan yuvarlak
        f = TP * t / B; w = .09 * np.sin(f)
        al.damga(np.zeros(3), .46, .02, .5, (0, 2, 0))
        for d, s in (((1, 0, 0), 1 + w), ((-1, 0, 0), 1 + w), ((0, 1, 0), 1 + .5 * w), ((0, -1, 0), 1 + .5 * w), ((0, 0, 1), 1 - w), ((0, 0, -1), 1 - w)):
            al.damga(np.array(d, float) * .12 * s, .44, .02, .5, (0, 2, 0))
    T.parca('balon', 8, B, ((-.8, -.8, -.8), (.8, .8, .8)), .03, .022, balon, dongu=True, adapt=.45, pay=.04, boya=dict(BF, yirt_bas=.99))
    K = 1.2
    rng = np.random.default_rng(8)
    KB = [(rng.uniform(-.6, .6), rng.uniform(-1.2, .2), rng.uniform(-.4, .5), rng.uniform(.05, .17), rng.uniform(0, 1)) for _ in range(11)]
    def kabarcik(al, t):                                                                                        # balonun ardında süzülen küçük kabarcıklar (yukarı-geri)
        for x, y, z, r, o in KB:
            u = fr(t / K + o)
            al.damga(np.array([x + .05 * np.sin(TP * u + o * 9), y - .5 * u, z + .55 * u]), r * (.4 + .6 * ss(0, .2, u)) * (1 - ss(.85, 1, u)) + .001, .02, .5, (0, -1, 1))
    T.parca('kabarcik', 8, K, ((-.9, -2.0, -.6), (.9, .5, 1.3)), .02, .015, kabarcik, dongu=True, adapt=.45, pay=.03, boya=dict(BF, yirt_bas=.99))
    P = .5
    def patla(al, t):                                                                                           # krem-bej sivri dişli patlama, üste yığılır
        u = ss(0, P * .5, t); v = ss(P * .5, P, t)
        E = np.array([2.3, 2.3, 1.7]) * (.25 + .75 * u) * (1 - .25 * v); q = np.linspace(0, 1, 6)
        for i in range(70):                                                                                     # yere oturan geniş kubbe gövde
            d = kure_yon(i, 140)
            al.damga(d * E * .72, .42 * (.4 + .6 * u), .05, .5, d * 2)
        for i in range(130):                                                                                    # kıyıda sık, kısa, kalın dipli sivri dişler
            d = kure_yon(i, 260); d = nrm(d * [1, 1, .9] + [0, 0, .08])
            if d[2] < -.05: continue
            l = (.35 + .8 * fr(i * .618)) * (.4 + .6 * u) * (1 - .3 * v)
            yol_damga(al, d * E * .85 + np.outer(q * l, d), .2 * (1 - q) ** 1.2 * (1 - .3 * v) + .013, .05 + .3 * q ** 3, d * 2)
    T.parca('patla', 9, P, ((-3.4, -3.4, -.3), (3.4, 3.4, 3.2)), .055, .04, patla, adapt=.45, pay=.08, boya=dict(BP, yirt_bas=.6))
    T.damla(.16, .0, 5, .5)
    T.iz(lambda x, y, r, a, g: ss(.85, .55, r + .1 * g(4, 8)) * (.6 + .4 * ss(.3, .7, g(6, 3))))
    T.bitir()


# ================================================================ Kugutsu Suiton: Yōame no Mai
def j_kugutsu_suiton_yoame():
    """Yōame no Mai (suiton.mp4 13:38-13:48): parmaklardan ince mavi çakra ipleri uzanır, kuklanın kolundan beyaz, sivri dişli su jeti fışkırır;
    gökte dağılan su, ipin yönettiği keskin damlalar olup iner, düştüğü yerde beyaz sivri sıçrama."""
    T = Teknik('kugutsu_suiton_yoame')
    J = .4
    def fiskin(al, t):                                                                                          # uçan jet: önde sivri dişli taç, ardında incelen gövde
        f = TP * t / J; q = np.linspace(0, 1, 16)
        yol_damga(al, np.stack([.03 * np.sin(q * 8 - f), -q * 2.2, .03 * np.cos(q * 6 - f)], 1), .17 * (1 - q) ** .7 + .03, .35 + .4 * q, (0, 3, 0))
        qq = np.linspace(0, 1, 7)
        for i in range(26):                                                                                     # önde açılan geniş, sivri dişli beyaz yelpaze
            a = i * TP / 26 + .4 * np.sin(i * 2.3) + .25 * np.sin(f + i); k = .55 + .45 * fr(i * .618 + t / J); e = .5 + .5 * fr(i * .37)
            d = nrm([np.cos(a) * e, .75, np.sin(a) * e])
            yol_damga(al, np.array([0, -.15, 0]) + np.outer(qq * 1.25 * k, d), .11 * (1 - qq) ** 1.3 + .013, .4 + .5 * qq, d * 2)
    T.parca('fiskin', 6, J, ((-1.25, -2.5, -1.25), (1.25, 1.3, 1.25)), .032, .024, fiskin, dongu=True, adapt=.45, pay=.04, boya=dict(BF, yirt_bas=.99))
    P = .5
    def tepe(al, t):                                                                                            # gökte dağılma: beyaz sivri dişli yıldız
        u = ss(0, P * .45, t); v = ss(P * .4, P, t)
        al.damga(np.zeros(3), (.3 + .4 * u) * (1 - .8 * v), .4, .5, (0, 0, 0))
        dikenler(al, 34, .25 + .6 * u, (.5 + 1.5 * u) * (1 - .4 * v), .16 * (1 - .5 * v), .4, yuk=0., tohum=.2)
    T.parca('tepe', 8, P, ((-3, -3, -3), (3, 3, 3)), .05, .038, tepe, adapt=.45, pay=.06, boya=dict(BP, yirt_bas=.6))
    I = .5
    def tel(al, t):                                                                                             # parmaklardan uzanan beş çakra ipi (+Y boyunca 1 m, oyunda uzatılır)
        f = TP * t / I; q = np.linspace(0, 1, 30)
        for i in range(5):
            x0 = (i - 2) * .025
            pts = np.stack([x0 * (1 - q) + .012 * np.sin(q * 11 + f + i), q, .012 * np.cos(q * 9 - f + i * 2) - .02 * np.sin(np.pi * q)], 1)
            yol_damga(al, pts, .014, .0, (0, 3, 0))
    T.parca('tel', 6, I, ((-.1, -.05, -.07), (.1, 1.05, .06)), .007, .005, tel, dongu=True, adapt=.4, pay=.01, boya=dict(BF, yirt_bas=.99))
    C = .35
    def sicra(al, t):                                                                                           # damlanın düştüğü yerde beyaz sivri taç
        u = ss(0, C * .5, t); v = ss(C * .45, C, t); q = np.linspace(0, 1, 6)
        for i in range(11):
            a = i * TP / 11 + .35 * np.sin(i * 3.1); d = nrm([np.cos(a) * (.5 + .3 * fr(i * .7)), np.sin(a) * (.5 + .3 * fr(i * .7)), 1])
            yol_damga(al, np.array([np.cos(a) * .08, np.sin(a) * .08, 0]) + np.outer(q * (.25 + .35 * fr(i * .618)) * u * (1 - .5 * v), d), .04 * (1 - q) ** 1.3 + .008, .4 + .5 * q, d)
    T.parca('sicra', 7, C, ((-.7, -.7, -.1), (.7, .7, .75)), .02, .015, sicra, adapt=.4, pay=.03, boya=dict(BY, yirt_bas=.8))
    T.damla(.05, .0, 5, 1.4)
    T.iz(lambda x, y, r, a, g: ss(.95, .8, r + .08 * g(3, 8)) * (.3 + .25 * ss(.3, .7, g(6, 3))), ton=(.05, .07, .08))
    T.bitir()


# ================================================================ Ame Kakure
def j_ame_kakure():
    """Ame Kakure (suiton.mp4 14:16-14:18): dar bir alana ince uzun soluk yağmur çizgileri iner, yerde parlak ıslak bir yayvan leke;
    kişi yağmurun içinde çizgi çizgi çözülüp kaybolur, süre bitince yağmur çizgileri yukarı toplanıp bedeni yeniden kurar."""
    T = Teknik('ame_kakure')
    RG = 1.5
    def gol(al, R, f=0.):
        n = 150
        for i in range(n):
            a = i * GA; rr = R * .92 * np.sqrt((i + .5) / n); x, y = np.cos(a) * rr, np.sin(a) * rr
            z = -.21 + .015 * np.sin(np.hypot(x, y) * 9 - f)
            al.damga(np.array([x, y, z]), .24, .0, .5, (np.cos(a), np.sin(a), 0))
    G = 1.0
    def gol_d(al, t): gol(al, RG, TP * t / G)
    T.parca('gol', 8, G, ((-1.8, -1.8, -.3), (1.8, 1.8, .2)), .04, .03, gol_d, dongu=True, zemin=0, adapt=.3, pay=.04, boya=BD)
    rng = np.random.default_rng(5)
    CZ = [(rng.uniform(0, TP), rng.uniform(.08, .3), rng.uniform(0, 1.85), rng.uniform(.25, .6)) for _ in range(46)]
    def cizgiler(al, ac):                                                                                       # beden boyunda dikey yağmur çizgileri; ac 0 = beden, 1 = yere akmış
        for a, r, z, L in CZ:
            zz = z - ac * (z + .1) * (1.2 + .5 * np.sin(a * 3)); ll = L * (1 - .7 * ac) + .06
            if zz + ll < .02: continue
            x, y = np.cos(a) * r * (1 + .6 * ac), np.sin(a) * r * (1 + .6 * ac)
            yol_damga(al, np.array([[x, y, max(zz, .02)], [x, y, max(zz, .02) + ll]]), [.024, .016], .1, (0, 0, -3))
    C = .7
    def cozul(al, t):
        u = ss(0, C, t)
        cizgiler(al, u)
        if u > .5: gol(al, .4 + .9 * (u - .5) * 2, 0)
    T.parca('cozul', 9, C, ((-1.5, -1.5, -.3), (1.5, 1.5, 2.6)), .018, .013, cozul, zemin=0, adapt=.4, pay=.03, boya=dict(BY, yirt_bas=.95))
    K = .5
    def kurul(al, t): cizgiler(al, 1 - ss(0, K * .9, t))
    T.parca('kurul', 8, K, ((-1.5, -1.5, -.3), (1.5, 1.5, 2.6)), .018, .013, kurul, zemin=0, adapt=.4, pay=.03, boya=dict(BY, yirt_bas=.95))
    T.damla(.012, .0, 3, .2)
    T.iz(lambda x, y, r, a, g: ss(.9, .6, r + .1 * g(3, 8)) * (.7 + .3 * ss(.3, .7, g(6, 3))))
    T.bitir()


# ================================================================ Suigun Suima
def j_suiton_suigun_suima():
    """Suigun Suima (suiton.mp4 14:46-14:52): sudan kalın, burgulu su sütunları yükselir (camgöbeği-yeşil, üstünde dolanan açık
    sarmal şeritler), tepesi kıvrılıp hedefin üstüne yay çizerek iner; çarpınca sütunun ucu taç gibi dağılır."""
    T = Teknik('suiton_suigun_suima')
    H = 3.6
    def sutun(al, boy=1., f=0., bük=0., cok=0.):
        """taban (0,0,0)'dan yükselen burgulu sütun; bük 0..1: tepe +Y'ye doğru yay çizip yere iner"""
        n = 26; s = np.linspace(0, 1, n); L = H * boy
        th = s * bük * 3.0                                                                                      # eğilme açısı (dikeyden)
        ds = L / (n - 1)
        p = np.zeros((n, 3))
        for i in range(1, n):
            p[i] = p[i - 1] + ds * np.array([.08 * np.sin(f + s[i] * 4) * (1 - bük), np.sin(th[i]), np.cos(th[i])])
        p[:, 2] *= (1 - .9 * cok)
        r = (.5 - .16 * s + .06 * np.sin(s * 14 - f * 2)) * (1 + .8 * cok)
        yol_damga(al, p, r, .03 + .5 * ss(.85, 1, s) * (1 - bük * .3), (0, 0, 2))
        for i in range(0, n - 1, 2):                                                                           # kıyıda pürüz: sarmal boyunca kabaran topaklar
            a = s[i] * 13 - f * 1.5 + i
            al.damga(p[i] + np.array([np.cos(a), np.sin(a) * .7, np.sin(a) * .3]) * r[i] * .8, r[i] * .42, .1 + .4 * fr(i * .618), .5, (np.cos(a), np.sin(a), 0))
        for i in range(10):                                                                                     # taban köpük eteği
            a = i * TP / 10 + f * .3
            al.damga(np.array([np.cos(a) * .55, np.sin(a) * .55, .05]), .24 + .04 * np.sin(f + i), .8, .5, (np.cos(a), np.sin(a), 0))
        return p[-1]
    Y = .35
    def yuksel(al, t): sutun(al, .15 + .85 * ss(0, Y * .9, t), TP * t / 1.)
    T.parca('yuksel', 7, Y, ((-1.1, -1.1, -.2), (1.1, 1.1, 4.4)), .045, .034, yuksel, zemin=0, adapt=.4, pay=.05, boya=dict(BY, yirt_bas=.95))
    D = 1.0
    def sutun_d(al, t): sutun(al, 1., TP * t / D)
    T.parca('sutun', 8, D, ((-1.1, -1.1, -.2), (1.1, 1.1, 4.4)), .045, .034, sutun_d, dongu=True, zemin=0, adapt=.4, pay=.05, boya=BD)
    V = .4
    def vur(al, t):                                                                                             # tepe öne kıvrılıp iner, ucu taç gibi dağılır
        u = ss(0, V * .55, t); v = ss(V * .5, V, t)
        uc = sutun(al, 1., 0., u * .95)
        if v > 0:
            q = np.linspace(0, 1, 6)
            for i in range(14):
                a = i * TP / 14 + .3 * np.sin(i * 2.1); d = nrm([np.cos(a), np.sin(a), .7])
                yol_damga(al, uc + np.outer(q * (.4 + .5 * fr(i * .618)) * v, d), .09 * (1 - q) + .015, .5 + .4 * q, d)
    T.parca('vur', 8, V, ((-1.6, -1.2, -.3), (1.6, 4.2, 4.4)), .05, .038, vur, zemin=0, adapt=.4, pay=.05, boya=dict(BY, yirt_bas=.95))
    O = .5
    def cok(al, t):
        u = ss(0, O, t); sutun(al, 1 - .6 * u, 0, 0, u)
    T.parca('cok', 7, O, ((-1.5, -1.5, -.3), (1.5, 1.5, 4.4)), .05, .038, cok, zemin=0, adapt=.4, pay=.05, boya=dict(BP, yirt_bas=.9))
    T.damla(.16, .0, 5, .5)
    T.iz(lambda x, y, r, a, g: ss(.9, .6, r + .1 * g(3, 8)) * (.35 + .2 * ss(.3, .7, g(6, 3))), ton=(.05, .07, .07))
    T.bitir()


# ================================================================ Ukojizai
def j_ukojizai_no_jutsu():
    """Ukojizai (suiton.mp4 3:56-4:07, Pain): kurşuni göğün altında geniş alana ince, seyrek gri yağmur çizgileri iner; yere düşen her damla
    ince bir halka açar. Yağmurdaki çakra hedefi bulur: parlak bir damla hedefin tepesinden iner, değince yıldız gibi dağılır."""
    T = Teknik('ukojizai_no_jutsu')
    Hk = .45
    def halka(al, t):                                                                                           # ince halka: dışa açılıp söner
        u = ss(0, Hk, t); R = .06 + .4 * u; n = int(30 + 150 * u)
        for i in range(n):
            a = i * TP / n
            al.damga(np.array([np.cos(a) * R, np.sin(a) * R, .01]), .028 * (1 - .6 * u) + .008, .3, .5, (np.cos(a), np.sin(a), 0))
    T.parca('halka', 7, Hk, ((-.6, -.6, -.12), (.6, .6, .12)), .012, .009, halka, adapt=.4, pay=.02, boya=dict(BY, yirt_bas=.8))
    A = .3
    def arayici(al, t):                                                                                         # çakralı damla: iri yuvarlak ön (+Y), arkada ince iz
        f = TP * t / A; q = np.linspace(0, 1, 12)
        al.damga(np.zeros(3), .14, .5, .5, (0, 3, 0))
        yol_damga(al, np.stack([.01 * np.sin(q * 7 - f), -q * 1.1, .01 * np.cos(q * 5 - f)], 1), .12 * (1 - q) ** 1.6 + .01, .4 + .5 * q, (0, 3, 0))
    T.parca('arayici', 6, A, ((-.3, -1.3, -.3), (.3, .3, .3)), .015, .011, arayici, dongu=True, adapt=.4, pay=.02, boya=dict(BF, yirt_bas=.99))
    S = .35
    def dagil(al, t):                                                                                           # yıldız gibi dağılma: ince ışınlar
        u = ss(0, S * .5, t); v = ss(S * .4, S, t); q = np.linspace(0, 1, 6)
        al.damga(np.zeros(3), .12 * (1 - v) + .02, .6, .5, (0, 0, 0))
        for i in range(16):
            d = kure_yon(i, 16); L = (.3 + .5 * fr(i * .618)) * u
            yol_damga(al, np.outer(.08 + q * L, d) - np.outer(q * q * .15 * v, [0, 0, 1]), .03 * (1 - q) + .006, .5 + .4 * q, d)
    T.parca('dagil', 7, S, ((-1, -1, -1), (1, 1, 1)), .02, .015, dagil, adapt=.4, pay=.03, boya=dict(BP, yirt_bas=.7))
    T.damla(.022, .0, 3, .2)
    T.iz(lambda x, y, r, a, g: ss(.97, .85, r + .05 * g(3, 8)) * (.18 + .17 * ss(.3, .7, g(6, 3))), ton=(.06, .075, .085))
    T.bitir()


if __name__ == '__main__': calistir(globals())
