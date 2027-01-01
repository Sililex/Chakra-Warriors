"""Suiton grup 5 - Suichū, Daikaisuidan, Haran Banshō, Ja no Kuchi, Mizudeppō Nichō. Birim metre, ileri = +Y, yukarı = +Z.
blender -b --python grup5.py -- [id...]   (kaynak kareleri: _tmp/vs/s_suichu, s_daikaisuidan, s_haran, s_janokuchi, s_nicho; suiton.mp4)"""
import sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from su_akisi import *

BY = dict(akis=0, eksen=(0, 0, 1), sik=(.9, .35, 2.0, 0), yat=(0, 0, 0, 0), dil_boy=.03, katman=0)
BF = dict(akis=0, eksen=(0, 1, 0), sik=(1.2, .4, 2.0, 0), yat=(0, 0, 0, 0), dil_boy=.01, katman=0)
BP = dict(akis=1, eksen=(0, 0, 0), sik=(1.4, .5, 1.4, .3), yat=(0, 0, 0, 0), dil_boy=.02, katman=0)
fr = lambda x: x - np.floor(x)


# ================================================================ Suichū
def j_suiton_suichu():
    """Suichū (suiton.mp4 6:49-6:58, Kajika): yerden dimdik, düz, ince beyaz-mavi su sütunu fışkırır; gövdesi dikine akan çizgili,
    dibinde beyaz taç gibi sıçrayan sivri diller. Oyunda hedefin altından 10,5 m yükselir, 0,5 sn durur, tepeden çöker."""
    T = Teknik('suiton_suichu')
    K = .3
    def kabar(al, t):                                                                                         # hazırlık: yerde kabaran koyu su, içe büzülen köpük halkası
        u = t / K; Rf = 2.6 - 1.5 * u
        for i in range(70):
            a = i * GA; rr = 2.7 * np.sqrt((i + .5) / 70)
            al.damga(np.array([np.cos(a) * rr, np.sin(a) * rr, .04 + .35 * u * ss(2.4, 0, rr)]), .34, .02 + .9 * ss(.35, 0, abs(rr - Rf)), .5, (-np.cos(a) * 2, -np.sin(a) * 2, 1))
    T.parca('kabar', 6, K, ((-3.3, -3.3, -.2), (3.3, 3.3, 1.0)), .07, .05, kabar, zemin=0, adapt=.45, pay=.12, boya=BY)
    H = 10.5; D = 1.4
    def sutun(al, t):
        ust = H * (1 - (1 - ss(0, .35, t)) ** 2) * (1 - .92 * ss(.85, D, t) ** 1.3)                               # 0,35 sn'de çıkar, 0,5 sn durur, sonra tepeden çöker
        inc = 1 - .45 * ss(.85, D, t)
        n = max(2, int(ust / .4))
        for j in range(n + 1):
            z = ust * j / n; u = z / max(.1, ust)
            R = (1.0 + .55 * ss(1.4, 0, z) + .06 * np.sin(z * 2.3 + t * 9)) * inc
            for i in range(14):
                a = i * TP / 14 + .25 * np.sin(z * .9 + i)
                al.damga(np.array([np.cos(a) * R, np.sin(a) * R, z]), .36 * inc, .03 + .9 * ss(.9, 1, u) + .5 * ss(.6, 0, z), .5, (0, 0, 14))
        for i in range(9):                                                                                     # tepedeki köpüklü baş
            a = i * GA; al.damga(np.array([np.cos(a) * .5, np.sin(a) * .5, ust - .1]), .5 * inc, .9, .5, (0, 0, 8))
    T.parca('sutun', 16, D, ((-2.3, -2.3, -.2), (2.3, 2.3, H + 1.2)), .11, .075, sutun, zemin=0, adapt=.5, pay=.2,
            boya=dict(akis=0, eksen=(0, 0, 1), sik=(.6, .25, 3.0, 0), yat=(0, 0, 0, 0), dil_boy=.03, katman=0))
    E = .4
    def etek(al, t):                                                                                          # dipte sürekli sıçrayan beyaz taç: sivri diller dışa ve yukarı
        for i in range(22):
            a = i * TP / 22 + .3 * np.sin(i * 3.1); k = fr(t / E + i * .618); w = np.linspace(0, 1, 7)
            d = np.array([np.cos(a) * .8, np.sin(a) * .8, 1.0]); d /= np.linalg.norm(d)
            L = (.6 + .9 * ((i * .37) % 1)) * ss(0, .35, k) * (1 - .5 * ss(.6, 1, k))
            b = np.array([np.cos(a) * 1.4, np.sin(a) * 1.4, .1])
            yol_damga(al, b + np.outer(w * L, d) - np.outer(w ** 2, [0, 0, .5 * ss(.5, 1, k)]) + np.outer(w ** 2, [np.cos(a), np.sin(a), 0]) * .3 * k,
                      (.16 - .14 * w) * (1 - .6 * ss(.7, 1, k)) + .012, .5 + .5 * w, d * 4)
        for i in range(18):
            a = i * TP / 18; al.damga(np.array([np.cos(a) * 1.5, np.sin(a) * 1.5, .1]), .28, .7, .5, (np.cos(a) * 3, np.sin(a) * 3, 1))
    T.parca('etek', 8, E, ((-3.4, -3.4, -.2), (3.4, 3.4, 2.2)), .05, .035, etek, dongu=True, zemin=0, adapt=.4, pay=.1, boya=BP)
    T.damla(.15, .0, 5, .6)
    T.iz(lambda x, y, r, a, g: ss(.95, .6, r + .15 * g(4, 8)) * (.6 + .4 * ss(.3, .7, g(6, 3))))
    T.bitir()


# ================================================================ Daikaisuidan
def j_suiton_daikaisuidan():
    """Daikaisuidan (suiton.mp4 9:31-9:44): ağız önünde ak ışıkla toplanan su, soluk gri-beyaz dev bir küreye döner; küre yüzünde iç içe
    dönen ince halka çizgileri, ardında denizi yaran beyaz iz. Çarpınca ışınsal sivri dillerle yayılan gri-beyaz patlama."""
    T = Teknik('suiton_daikaisuidan')
    P = .4
    def topla(al, t):                                                                                         # ağızda toplanan küre + dört yandan akıp gelen su
        u = ss(0, P, t); R = .25 + 1.1 * u
        for i in range(60):
            a = i * GA; b = np.arccos(1 - 2 * ((i * .618) % 1)); d = np.array([np.sin(b) * np.cos(a), np.sin(b) * np.sin(a), np.cos(b)])
            al.damga(d * R * .8, .35 + .3 * u, .03 + .5 * ss(.6, 1, d[1]), .5, d * 2)
        for i in range(5):                                                                                     # yüzeyde içe dönen sarmal su kolları (toplanma)
            w = np.linspace(0, 1, 16); a = i * TP / 5 + w * 2.2 + t * 9; el = (w - .5) * 2.4
            pts = np.stack([np.cos(a) * np.cos(el), np.sin(el) * .3, np.sin(a) * np.cos(el)], 1) * (R * .95 + .35 * (1 - u) * (1 - w))[:, None]
            yol_damga(al, pts, .12 + .1 * u, .6, (0, 0, 0))
    T.parca('topla', 8, P, ((-3.6, -3.6, -3.6), (3.6, 3.6, 3.6)), .07, .05, topla, adapt=.45, pay=.15, boya=BF)
    K = .5; R0 = 2.4
    def kure(al, t):                                                                                          # dev küre + ardında geriye savrulan beyaz iz dilleri
        f = TP * t / K
        for i in range(230):
            a = i * GA; b = np.arccos(1 - 2 * ((i + .5) / 230)); d = np.array([np.sin(b) * np.cos(a), np.sin(b) * np.sin(a), np.cos(b)])
            on = d[1]; R = R0 * (1 + .05 * np.sin(a * 3 + f) * np.sin(b * 2) - .06 * ss(0, -1, on))
            al.damga(d * R * .86, .55, .03 + .85 * ss(.75, 1, on) + .3 * ss(-.5, -1, on), .5, (0, -6, 0))
        n = 26                                                                                                 # iz: kürenin arkasından incelerek uzayan damla kuyruğu
        for j in range(n):
            u = (j + 1) / n; y = -R0 * .55 - 5.5 * u; Rt = R0 * .8 * (1 - u) ** 1.3 + .1
            for i in range(10):
                a = i * TP / 10 + u * 3 + f * .3; rr = Rt * (1 + .12 * np.sin(a * 2 + f + u * 9))
                al.damga(np.array([np.cos(a) * rr, y, np.sin(a) * rr]), .32 * (1 - .6 * u) + .06, .2 + .8 * ss(.3, .9, u), .5, (0, -8, 0))
    T.parca('kure', 8, K, ((-3.6, -9.0, -3.6), (3.6, 3.6, 3.6)), .12, .08, kure, dongu=True, adapt=.5, pay=.2, boya=BF)
    B = 1.0
    def patla(al, t):                                                                                         # yere yayılan basık kubbe + yer boyu ışınsal sivri diller
        on = 1 - np.exp(-t * 6); dus = ss(.3, B, t)
        Rk = 1.8 + 3.0 * on; Hk = 3.4 * (1 - dus) * (.5 + .5 * ss(0, .1, t))
        for i in range(130):
            a = i * GA; b = np.arccos(1 - ((i + .5) / 130)); d = np.array([np.sin(b) * np.cos(a), np.sin(b) * np.sin(a), np.cos(b)])
            al.damga(np.array([d[0] * Rk, d[1] * Rk, d[2] * Hk]) * .85, .6, .1 + .5 * ss(.4, 1, d[2]), .5, d * 3)
        for i in range(64):
            a = i * TP / 64 + .05 * np.sin(i * 5.3); w = np.linspace(0, 1, 9); L = (1.6 + 4.2 * ((i * .618) % 1) ** 1.5) * on
            d = np.array([np.cos(a), np.sin(a), .12 + .22 * ((i * .37) % 1)])
            yol_damga(al, np.array([np.cos(a), np.sin(a), .15]) * Rk * .85 + np.outer(w * L, d) - np.outer(w ** 2, [0, 0, .9 * dus]), (.22 - .215 * w ** .7) * (1 - .5 * dus) + .008, .5 + .5 * w, d * 6)
    T.parca('patla', 12, B, ((-11.5, -11.5, -.2), (11.5, 11.5, 4.6)), .14, .095, patla, zemin=0, adapt=.5, pay=.2, boya=BP)
    T.damla(.2, .0, 5, .5)
    T.iz(lambda x, y, r, a, g: ss(.95, .65, r + .12 * g(3, 8) + .08 * np.cos(a * 20)) * (.6 + .4 * ss(.3, .7, g(6, 3))))
    T.bitir()


# ================================================================ Haran Banshō
def j_suiton_haran_bansho():
    """Haran Banshō (suiton.mp4 9:44-9:55): diz çöküp avuçlarını yere basanın çevresinde koyu su göleti açılır; gölden dört bir yana
    halka olup yayılan, tepesi sivri sivri kırılan açık mavi dalgalar fışkırır, sırayla üst üste biner."""
    T = Teknik('suiton_haran_bansho')
    G = 1.0
    def havuz(al, t):                                                                                         # yapanın altındaki koyu gölet: yavaş dönen kabarık su
        f = TP * t / G
        for i in range(200):
            a = i * GA; rr = 3.4 * np.sqrt((i + .5) / 200)
            al.damga(np.array([np.cos(a) * rr, np.sin(a) * rr, .06 + .14 * ss(.5, 3.0, rr) + .08 * np.sin(a * 4 - f + rr * 1.5)]), .38, .02 + .6 * ss(3.0, 3.4, rr), .5, (-np.sin(a) * 4, np.cos(a) * 4, 0))
    T.parca('havuz', 8, G, ((-4, -4, -.2), (4, 4, 1.0)), .1, .065, havuz, dongu=True, zemin=0, adapt=.45, pay=.15, boya=BY)
    D = .75; NA = 96
    def halka(al, t):                                                                                         # dışa yayılan kırılan dalga halkası (jetlerin gittiği yol: 0,7 sn'de ~13 m)
        r0 = 1.5 + 11.5 * ss(0, D * .95, t) ** .8; dus = ss(.45, D, t)
        ks = dalga_kesit(9, 1.0)
        for i in range(NA):
            a = i * TP / NA; o = np.array([np.cos(a), np.sin(a), 0])
            jag = .55 + .45 * abs(np.sin(a * 7 + 1.3)) * abs(np.sin(a * 3.1 + .4))                             # tepe çizgisi düzensiz: yer yer yüksek sivri kırılma
            Hc = 1.8 * jag * ss(0, .12, t) * (1 - .8 * dus)
            for y, z in ks:
                al.damga(o * (r0 + y * .9) + np.array([0, 0, z * Hc]), .26 + .08 * jag, .03 + .4 * ss(.8, 1.0, z) * ss(0, .4, y), .5, o * 8)
            for e in range(2):                                                                                 # tepeden yukarı-dışa fırlayan sivri açık mavi diller
                ae = a + e * TP / NA / 2; oe = np.array([np.cos(ae), np.sin(ae), 0]); h = (i * 2 + e) * .618 % 1
                w = np.linspace(0, 1, 7); d = oe * (.35 + .5 * h) + np.array([0, 0, 1.0]); L = (.6 + 2.2 * jag * h ** .7) * ss(0, .2, t) * (1 - .6 * dus)
                b = oe * (r0 + .2) + np.array([0, 0, .8 * Hc])
                yol_damga(al, b + np.outer(w * L, d) - np.outer(w ** 2, [0, 0, 1.0 * dus]), (.17 - .165 * w ** .8) + .008, .05 + .75 * ss(.7, 1, w), oe * 6)
    T.parca('halka', 12, D, ((-15.5, -15.5, -.2), (15.5, 15.5, 5.6)), .17, .11, halka, zemin=0, adapt=.5, pay=.2, boya=BY)
    C = .5
    def carp(al, t):                                                                                          # dalga ucunun çöküşünde sıçrayan taç
        on = 1 - np.exp(-t * 9); dus = ss(.2, C, t)
        for i in range(16):
            a = i * TP / 16; w = np.linspace(0, 1, 6); R = .4 + .6 * on
            d = np.array([np.cos(a) * .5, np.sin(a) * .5, 1]); d /= np.linalg.norm(d)
            pts = np.array([np.cos(a) * R, np.sin(a) * R, 0]) + np.outer(w * (1.3 * on * (1 - .6 * dus)), d) - np.outer(w ** 2, [0, 0, dus * .8])
            yol_damga(al, pts, .14 * (1 - w) + .015, .4 + .6 * w, d * 3)
    T.parca('carp', 6, C, ((-1.8, -1.8, -.2), (1.8, 1.8, 1.8)), .04, .028, carp, zemin=0, adapt=.35, pay=.08, boya=BP)
    T.damla(.17, .0, 5, .55)
    T.iz(lambda x, y, r, a, g: ss(.95, .55, r + .15 * g(4, 8)) * (.55 + .45 * ss(.3, .7, g(6, 3))))
    T.bitir()


# ================================================================ Ja no Kuchi
def j_suiton_ja_no_kuchi():
    """Ja no Kuchi (suiton.mp4 6:58-7:10): hedefin çevresinden koyu kurşuni mavi su yükselir, tepesi içe kıvrılıp çene gibi açılır,
    ağzı kapanınca hedefi kubbe biçimli koyu su kütlesinin içine hapseder; süre bitince kubbe yıkılıp dalga olarak yayılır."""
    T = Teknik('suiton_ja_no_kuchi')
    Y = .7; R0 = 2.3
    def yut(al, t):
        cik = ss(0, .3, t); kap = ss(.3, Y, t)
        H = (4.2 * cik ** .7) * (1 - .32 * kap)
        n = max(2, int(H / .35))
        for j in range(n + 1):
            u = j / n; z = H * u
            R = R0 * (1 - kap * u ** 2) ** .5 * (1 + .15 * ss(.2, 0, u)) - (1 - kap) * .9 * ss(.6, 1, u) ** 2   # tepe içe kıvrılır (çene), sonra kubbe kapanır
            for i in range(32):
                a = i * TP / 32 + .15 * np.sin(z * 1.1 + i); bas = 1 + .35 * (1 - kap) * ss(.2, 1, np.sin(a))   # arka yan (+Y, yapandan uzak) başlık gibi yüksek
                al.damga(np.array([np.cos(a) * R, np.sin(a) * R, z * bas]), .42, .02 + .6 * ss(.85, 1, u) * (1 - kap), .5, (0, 0, 8))
        if kap < .95:                                                                                          # çene dişleri: ağız kenarından içe sarkan kalın sivri diller
            for i in range(7):
                a = i * TP / 7 + .4; w = np.linspace(0, 1, 6)
                b = np.array([np.cos(a) * (R0 - .9), np.sin(a) * (R0 - .9), H])
                d = np.array([-np.cos(a) * .6, -np.sin(a) * .6, -.5 + .4 * np.sin(i * 2.1)])
                yol_damga(al, b + np.outer(w * (1.3 * cik * (1 - kap)), d), (.3 - .26 * w) + .015, .1 + .5 * w, d * 3)
    T.parca('yut', 12, Y, ((-3.3, -3.3, -.2), (3.3, 3.3, 6.6)), .1, .065, yut, zemin=0, adapt=.5, pay=.2, boya=BY)
    K = .8
    def tepe(al, t):                                                                                          # kapalı kubbe: için için çalkalanan koyu su, yüzeyde yavaş kabarmalar
        f = TP * t / K
        for j in range(9):
            u = j / 8; z = 2.85 * u
            for i in range(22):
                a = i * TP / 22 + u * .6
                R = R0 * (1 - u ** 2) ** .5 + .12 * np.sin(a * 3 + f + u * 4) * (1 - u) + .05
                al.damga(np.array([np.cos(a) * R, np.sin(a) * R, z]), .4, .02 + .25 * ss(.25, 0, u) * ss(.4, 1, np.sin(a * 5 - f) ** 2), .5, (-np.sin(a) * 2, np.cos(a) * 2, 1))
    T.parca('tepe', 8, K, ((-3.3, -3.3, -.2), (3.3, 3.3, 3.8)), .1, .065, tepe, dongu=True, zemin=0, adapt=.45, pay=.15, boya=BY)
    Yk = .6
    def yikil(al, t):                                                                                         # kubbe çöker, taban dalga olarak dışa yayılır
        dus = ss(0, .35, t) ** .8; on = 1 - np.exp(-t * 5)
        Hh = 2.85 * (1 - dus); Rr = R0 + 2.6 * on
        for j in range(7):
            u = j / 6
            for i in range(24):
                a = i * TP / 24 + .2 * u
                R = Rr * (1 - .75 * u * (1 - dus)) ; z = Hh * (1 - u ** 2) ** .5 * (1 - .3 * u) + .1
                al.damga(np.array([np.cos(a) * R * (1 - .5 * u * dus), np.sin(a) * R * (1 - .5 * u * dus), z * (1 - .7 * dus) + .25 * dus * ss(.6, 1, 1 - u) * (1 - ss(.3, Yk, t))]), .4, .03 + .9 * ss(.75, 1, 1 - u) * on, .5, (np.cos(a) * 4, np.sin(a) * 4, -3))
    T.parca('yikil', 8, Yk, ((-6, -6, -.2), (6, 6, 3.8)), .11, .075, yikil, zemin=0, adapt=.45, pay=.15, boya=BY)
    T.damla(.18, .0, 5, .55)
    T.iz(lambda x, y, r, a, g: ss(.95, .6, r + .15 * g(4, 8)) * (.6 + .4 * ss(.3, .7, g(6, 3))))
    T.bitir()


# ================================================================ Mizudeppō Nichō
def j_mizudeppo_nicho():
    """Mizudeppō Nichō (suiton.mp4 0:00-0:07, Gengetsu): iki elin işaret parmağından art arda soluk camgöbeği su kurşunu; ardında
    kopan damla çizgisi; isabette atana bakan, sivri dikenli düz su yıldızı açılır (içinde koyu benekler), geri damlalar saçılır."""
    T = Teknik('mizudeppo_nicho')
    M = .15
    def mermi(al, t):                                                                                         # baş +Y (uçuş yönü): damla gövde + geride kopan taneler
        f = TP * t / M; w = np.linspace(0, 1, 14)
        yol_damga(al, np.stack([.02 * np.sin(w * 8 - f) * w, .25 - 1.3 * w, .02 * np.cos(w * 7 - f) * w], 1), .14 * (1 - w) ** 1.4 + .02, .05 + .5 * ss(.6, 1, w), (0, 10, 0))
        for i in range(5):
            y = -1.2 - .35 * i - .3 * fr(t / M + i * .3); al.damga(np.array([.05 * np.sin(i * 2.3), y, .05 * np.cos(i * 1.7)]), .045 - .006 * i, .4, .5, (0, 6, 0))
    T.parca('mermi', 4, M, ((-.5, -3.4, -.5), (.5, .6, .5)), .025, .017, mermi, dongu=True, adapt=.35, pay=.06, boya=BF)
    N = .15
    def namlu(al, t):                                                                                         # parmak ucunda öne fışkıran kısa diller
        on = 1 - np.exp(-t * 18); dus = ss(.05, N, t)
        for i in range(8):
            a = i * TP / 8; w = np.linspace(0, 1, 5); d = np.array([np.cos(a) * .45, 1, np.sin(a) * .45]); d /= np.linalg.norm(d)
            yol_damga(al, np.outer(w * .5 * on, d), .05 * (1 - w) * (1 - .7 * dus) + .01, .3 + .6 * w, d * 4)
    T.parca('namlu', 4, N, ((-.6, -.3, -.6), (.6, .8, .6)), .015, .01, namlu, adapt=.3, pay=.05, boya=BP)
    S = .4
    def yildiz(al, t):                                                                                        # atana bakan düz dikenli yıldız (XZ düzlemi, Y kalınlık)
        on = 1 - np.exp(-t * 16); son = ss(.2, S, t)
        Rc = .45 * on
        for i in range(26):
            a = i * GA; rr = Rc * np.sqrt((i + .5) / 26); al.damga(np.array([np.cos(a) * rr, 0, np.sin(a) * rr]), .2 * (1 - .5 * son), .1, .5, (0, -1, 0))
        for i in range(15):
            a = i * TP / 15 + .2 * np.sin(i * 3.3); w = np.linspace(0, 1, 6); L = (.55 + .55 * ((i * .618) % 1) * (i % 2 + .4)) * on * (1 + .25 * son)
            d = np.array([np.cos(a), -.15, np.sin(a)])
            yol_damga(al, np.outer(w * L, d), (.15 - .14 * w) * (1 - .6 * son) + .008, .1 + .3 * w, d * 3)
    T.parca('yildiz', 8, S, ((-1.6, -.6, -1.6), (1.6, .6, 1.6)), .025, .017, yildiz, us=1.2, adapt=.35, pay=.06,
            boya=dict(akis=0, eksen=(0, 1, 0), sik=(1.2, .4, 2.0, 0), yat=(0, 0, 0, 0), dil_boy=.01, katman=0))
    T.damla(.12, .0, 5, .6)
    T.iz(lambda x, y, r, a, g: ss(.9, .5, r + .2 * g(4, 8)) * (.5 + .5 * ss(.4, .6, g(9, 2))))
    T.bitir()


if __name__ == '__main__': calistir(globals())
