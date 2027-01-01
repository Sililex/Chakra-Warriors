"""Suiton grup 9 - Kanchi Suikyū. Birim metre, ileri = +Y, yukarı = +Z.
blender -b --python grup9.py -- [id...]   (kaynak kareleri: _tmp/vs/s_kanchi; suiton.mp4 2:44-2:54)"""
import sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from su_akisi import *

BK = dict(akis=0, eksen=(0, 0, 1), sik=(1.0, .4, 1.4, 0), yat=(0, 0, 0, 0), dil_boy=.01, katman=0)
fr = lambda x: x - np.floor(x)


# ================================================================ Kanchi Suikyū
def j_kanchi_suikyu():
    """Kanchi Suikyū (suiton.mp4 2:47-2:50): yerdeki sudan toplanan, avuç üstünde duran iri saydam su küresi; küre camgibi saydam,
    kıyısı açık camgöbeği, alt yarısında koyu mavi su ve onun yassı yüzeyi; yüzünde bakana dönük iç içe ince beyaz halkalar (algı dalgası,
    halkalar boyada). Algı açılınca yerde dışa yayılan ince su halkası; algılanan rakibin ayağında küçük halka; bitince küre dağılıp yere iner."""
    T = Teknik('kanchi_suikyu')
    K = 1.0
    def kure(al, t):                                                                                            # hafif soluk alan küre (iç su ve halkalar boyada)
        f = TP * t / K
        al.damga(np.zeros(3), .5, .0, .5, (0, 0, 0))
        for i in range(6):                                                                                      # yüzeyde yavaş dolaşan hafif kabarma
            a = i * TP / 6 + f; z = .18 * np.sin(f + i * 1.7)
            d = np.array([np.cos(a), np.sin(a), z]); d /= np.linalg.norm(d)
            al.damga(d * .1, .43, .0, .5, (0, 0, 0))
    T.parca('kure', 8, K, ((-.66, -.66, -.66), (.66, .66, .66)), .025, .02, kure, dongu=True, adapt=.45, pay=.03, boya=dict(BK, yirt_bas=.99))
    P = .6
    rng = np.random.default_rng(9)
    IP = [(rng.uniform(0, TP), rng.uniform(1.1, 1.9), rng.uniform(.0, .25)) for _ in range(7)]
    UST = np.array([.2, .45, 1.45])                                                                                 # avuç üstü (oyuncunun sağ eli)
    def topla(al, t):                                                                                           # yerden sarmal ince su iplikleri avuca toplanır
        u = t / P; q = np.linspace(0, 1, 14)
        for a0, R, g in IP:
            v = np.clip((u - g) / (1 - g), 0, 1)
            if v <= .02: continue
            s = q * v                                                                                           # ipliğin ucu yukarı ilerler
            a = a0 + s * 4.2; r = R * (1 - s) ** 1.3
            P3 = np.stack([UST[0] * s + r * np.cos(a), UST[1] * s + r * np.sin(a), UST[2] * s ** .8], 1)
            yol_damga(al, P3, .035 * (1 - .5 * q) + .012 * (1 - v), .1 + .5 * (q > .9), (0, 0, 1))
        al.damga(UST, .05 + .2 * ss(.5, 1, u), .2, .5, (0, 0, 0))
    T.parca('topla', 10, P, ((-2.1, -2.1, -.1), (2.1, 2.1, 1.8)), .03, .022, topla, adapt=.4, pay=.03, boya=dict(BK, yirt_bas=.88))
    D = 1.8
    def dalga(al, t):                                                                                           # algı dalgası: yerde dışa yayılan ince su halkası (8 m; oyunda 2 katı)
        u = ss(0, D, t); R = .3 + 7.7 * u ** .7; n = int(60 + 380 * u)
        for k, (gr, kal) in enumerate(((0., .07), (-.45, .04))):                                                 # önde kalın, ardında ince ikinci halka
            r = R + gr * (1 + u)
            if r <= .1: continue
            for i in range(n):
                a = i * TP / n
                al.damga(np.array([np.cos(a) * r, np.sin(a) * r, .02 + .03 * (1 - u)]), kal * (1 - .5 * u) + .02, .3 if k == 0 else .1, .5, (np.cos(a), np.sin(a), 0))
    T.parca('dalga', 9, D, ((-8.3, -8.3, -.15), (8.3, 8.3, .2)), .05, .04, dalga, adapt=.4, pay=.06, boya=dict(BK, yirt_bas=.75))
    I = .8
    def isaret(al, t):                                                                                          # algılanan rakibin ayağında: içten dışa iki ince halka
        for o in (0., .5):
            u = fr(t / I + o); R = .25 + .85 * u; n = int(40 + 90 * u)
            for i in range(n):
                a = i * TP / n
                al.damga(np.array([np.cos(a) * R, np.sin(a) * R, .02]), .03 * (1 - .7 * u) + .006, .4, .5, (np.cos(a), np.sin(a), 0))
    T.parca('isaret', 8, I, ((-1.2, -1.2, -.08), (1.2, 1.2, .1)), .014, .011, isaret, dongu=True, adapt=.4, pay=.02, boya=dict(BK, yirt_bas=.99))
    B = .45
    def dagil(al, t):                                                                                           # bitiş: küre sönüp aşağı akar, tabanda yayılır
        u = ss(0, B, t)
        al.damga(np.array([0, 0, -1.0 * u * u]), .45 * (1 - u) + .04, .1 + .4 * u, .5, (0, 0, -1))
        for i in range(10):
            a = i * TP / 10 + .3
            al.damga(np.array([np.cos(a) * .35 * u, np.sin(a) * .35 * u, -.3 - 1.0 * u ** 1.5]), .1 * (1 - .5 * u), .3, .5, (np.cos(a), np.sin(a), -2))
    T.parca('dagil', 7, B, ((-.8, -.8, -1.5), (.8, .8, .7)), .025, .02, dagil, adapt=.4, pay=.03, boya=dict(BK, yirt_bas=.6))
    T.damla(.2, .0, 4, .5)
    T.iz(lambda x, y, r, a, g: ss(.95, .75, r + .07 * g(3, 8)) * (.2 + .18 * ss(.3, .7, g(6, 3))), ton=(.05, .07, .09))
    T.bitir()


# ================================================================ Santōka
def j_santoka():
    """Santōka (suiton.mp4 3:38-3:45): ağızdan (borudan) üflenen saydam, gri konturlu, kıyısı hafif yanardöner sabun kabarcıkları süzülür;
    değdiği yerde zemin zeytin-kahve asit çamuruna döner, çamurda dışa açılan iç içe kıvrık halka sırtları dolanır; erittiği yerden
    beyaz, gri konturlu ince buhar kıvrımları yükselir, çamurdan küçük kabarcıklar çıkar."""
    T = Teknik('santoka')
    K = .8
    KB = ((np.zeros(3), .3, 0.), (np.array([.3, -.2, .16]), .2, 1.7), (np.array([-.26, -.3, -.1]), .16, 3.1))
    def kabarcik(al, t):                                                                                        # üç kabarcıklık küme, her biri ayrı titrer
        f = TP * t / K
        for p, r, o in KB:
            w = .08 * np.sin(f + o)
            for d, sk in (((1, 0, 0), 1 + w), ((-1, 0, 0), 1 + w), ((0, 0, 1), 1 - w), ((0, 0, -1), 1 - w), ((0, 1, 0), 1), ((0, -1, 0), 1)):
                al.damga(p + np.array(d, float) * r * .2 * sk, r * .85, .02, .5, (0, 2, 0))
    T.parca('kabarcik', 8, K, ((-.6, -.7, -.5), (.6, .5, .5)), .02, .016, kabarcik, dongu=True, adapt=.45, pay=.03, boya=dict(BK, yirt_bas=.99))
    H = 1.2
    def havuz(al, t):                                                                                           # asit çamuru: yassı gölcük + dışa kayan kıvrık halka sırtları
        f = t / H
        for i in range(140):                                                                                    # gölcük gövdesi (kıyısı tırtıklı)
            a = i * GA; r = 1.45 * np.sqrt((i + .5) / 140) * (1 + .05 * np.sin(a * 5))
            al.damga(np.array([np.cos(a) * r, np.sin(a) * r, -.15]), .18, .0, .5, (0, 0, 0))
        for k in range(4):                                                                                      # sırtlar: sarmal kıvrık halkalar, dışa açılır
            R0 = .25 + (k + f) * .33
            if R0 > 1.5: continue
            n = int(30 + 60 * R0)
            for i in range(n):
                a = i * TP / n; r = R0 + .06 * np.sin(a * 3 + k * 2 + f * TP)
                al.damga(np.array([np.cos(a) * r, np.sin(a) * r, .03]), .055 * (1 - .3 * R0 / 1.5), .05, .5, (np.cos(a), np.sin(a), 0))
        al.damga(np.zeros(3) + [0, 0, .02], .1, .1, .5, (0, 0, 0))                                               # ortada küçük çukur ağzı
    T.parca('havuz', 8, H, ((-1.8, -1.8, -.36), (1.8, 1.8, .2)), .03, .024, havuz, dongu=True, adapt=.4, pay=.03, boya=dict(BK, yirt_bas=.99))
    B = 1.0
    def buhar(al, t):                                                                                           # ince beyaz buhar kıvrımı yükselir, tepesi incelip kopar
        u = ss(0, B * .7, t); v = ss(B * .5, B, t); q = np.linspace(0, 1, 18)
        if u < .03: return
        z = q * 1.3 * u
        P3 = np.stack([.12 * np.sin(q * 7 + t * 4) * q, .1 * np.cos(q * 5 + t * 3) * q, z], 1)
        yol_damga(al, P3, (.07 * (1 - .6 * q) + .015) * (1 - .4 * v), .1 + .3 * q, (0, 0, 1))
    T.parca('buhar', 9, B, ((-.4, -.4, -.05), (.4, .4, 1.5)), .018, .014, buhar, adapt=.4, pay=.02, boya=dict(BK, yirt_bas=.55))
    T.damla(.3, .0, 4, .3)
    T.iz(lambda x, y, r, a, g: ss(.97, .8, r + .06 * g(3, 8)) * (.35 + .25 * ss(.3, .7, g(6, 3))), ton=(.11, .10, .05))
    T.bitir()


if __name__ == '__main__': calistir(globals())
