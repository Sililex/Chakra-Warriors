"""Suiton grup 4 - Daibakuryū, Amearare, Suiben, Takitsubo no Jutsu, Suijinchū. Birim metre, ileri = +Y, yukarı = +Z.
blender -b --python grup4.py -- [id...]   (kaynak kareleri: _tmp/vs/s_daibakuryu, s_amearare, s_suiben, s_takitsubo, s_suijinchu; suiton.mp4)"""
import sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from su_akisi import *

BY = dict(akis=0, eksen=(0, 0, 1), sik=(.9, .35, 2.0, 0), yat=(0, 0, 0, 0), dil_boy=.03, katman=0)
BF = dict(akis=0, eksen=(0, 1, 0), sik=(1.2, .4, 2.0, 0), yat=(0, 0, 0, 0), dil_boy=.01, katman=0)
BP = dict(akis=1, eksen=(0, 0, 0), sik=(1.4, .5, 1.4, .3), yat=(0, 0, 0, 0), dil_boy=.02, katman=0)


# ================================================================ Daibakuryū
def j_suiton_daibakuryu():
    """Daibakuryū (suiton.mp4 1:51-1:56): yapanın önünden koyu deniz suyu akıntısı ileri doğru yayılır, yüzeyinde beyaz sarmal kollu
    girdaplar döner; içindekini sürükleyip savurur. Oyunda 9 m eninde 28 m boyunda yatak + beş kabaran akıntı dili."""
    T = Teknik('suiton_daibakuryu')
    W, LN = 4.5, 28.0
    def yatak(al, t, on, akis=0.):
        for j in range(int(LN / .5)):
            y = 1 + j * .5
            if y > 1 + LN * on: break
            on_k = ss(1 + LN * on - 1.5, 1 + LN * on, y)                                                       # ön kenar: kabaran beyaz sırt
            for i in range(19):
                x = -W + i * .5; ke = ss(W - .9, W, abs(x))
                z = .2 + .1 * np.sin(x * 1.3 + y * .7 - akis * 9) + .4 * on_k + .25 * ke
                al.damga(np.array([x, y, z]), .52 + .1 * on_k, .02 + .9 * on_k + .7 * ke * ss(.5, .9, np.sin(y * 3 + x) ** 2), .5, (0, 7, 0))
    D = 1.1
    T.parca('yatak', 14, D, ((-5.5, -.2, -.2), (5.5, LN + 2.2, 1.6)), .14, .09, lambda al, t: yatak(al, t, ss(0, D, t) ** .8), zemin=0, adapt=.5, pay=.3, boya=BY)
    A = .6
    T.parca('akis', 8, A, ((-5.5, -.2, -.2), (5.5, LN + 2.2, 1.6)), .14, .09, lambda al, t: yatak(al, t, 1.0, t / A), dongu=True, zemin=0, adapt=.5, pay=.3, boya=BY)
    L = .4
    def lob(al, t):                                                                                           # akıntı dili: öne kıvrılan kabarık su sırtı
        f = TP * t / L
        for i in range(9):
            x = -1.0 + i * .25; w = np.linspace(0, 1, 10)
            pts = np.stack([x + 0 * w, -1.6 + 2.0 * w + .3 * np.sin(np.pi * w) ** 2, .1 + 1.3 * np.sin(np.pi * w * .8) + .1 * np.sin(f + i)], 1)
            yol_damga(al, pts, (.42 - .2 * w) * (1 - .4 * abs(x)), .05 + .95 * ss(.6, 1, w), (0, 8, 2))
    T.parca('lob', 6, L, ((-1.8, -2.4, -.2), (1.8, 1.6, 2.2)), .06, .04, lob, dongu=True, adapt=.45, pay=.15, boya=BF)
    G = 1.0
    def girdap(al, t):                                                                                        # sonunda dönen girdap: ortası çukur çanak, beyaz sarmal kollar boyada
        n = 0
        for i in range(260):
            a = i * GA; rr = 4.2 * np.sqrt((i + .5) / 260)
            al.damga(np.array([np.cos(a) * rr, np.sin(a) * rr, .1 + .45 * ss(.4, 3.4, rr) + .12 * np.sin(a * 3 - TP * t / G + rr)]), .4, .03 + .6 * ss(3.6, 4.2, rr), .5, (-np.sin(a) * 5, np.cos(a) * 5, 0))
    T.parca('girdap', 8, G, ((-5, -5, -.2), (5, 5, 1.3)), .1, .065, girdap, dongu=True, zemin=0, adapt=.45, pay=.2, boya=BY)
    T.damla(.16, .0, 5, .55)
    T.iz(lambda x, y, r, a, g: ss(.95, .7, abs(x) * .9 + .12 * g(3, 8)) * (.6 + .4 * ss(.3, .7, g(5, 3))))
    T.bitir()


# ================================================================ Amearare
def j_suiton_amearare():
    """Amearare (suiton.mp4 2:29-2:34): göğe fırlatılan su öbeği patlayıp irili ufaklı yuvarlak su toplarına bölünür, toplar
    hedefin üstüne dolu gibi yağar (her topun içinde kıvrık açık iz, üstte ışık lekesi)."""
    T = Teknik('suiton_amearare')
    F = .2
    def firlat(al, t):                                                                                        # yukarı giden damla: baş +Y'de (uçuş yönü)
        f = TP * t / F; w = np.linspace(0, 1, 22)
        yol_damga(al, np.stack([.05 * np.sin(w * 9 - f) * w, .3 - 3.6 * w ** 1.2, .05 * np.cos(w * 7 - f) * w], 1), .75 * (1 - w) ** 1.3 + .05, .05 + .4 * ss(.7, 1, w), (0, 10, 0))
    T.parca('firlat', 4, F, ((-1.1, -3.8, -1.1), (1.1, 1.3, 1.1)), .05, .035, firlat, dongu=True, adapt=.4, pay=.12, boya=BF)
    P = .7
    def patla(al, t):                                                                                         # 46 top dışa açılır, yavaşlayıp asılı kalır
        on = 1 - np.exp(-t * 5)
        for i in range(46):
            a = i * GA; b = np.arccos(1 - 2 * ((i * .618) % 1)); R = (2.5 + 4.5 * ((i * .37) % 1)) * on
            d = np.array([np.sin(b) * np.cos(a), np.sin(b) * np.sin(a), np.cos(b) * .6])
            al.damga(d * R - np.array([0, 0, .8 * t * t]), (.18 + .42 * ((i * .71) % 1) ** 2) * (.4 + .6 * ss(0, .15, t)), .05, .5, d * 3)
    T.parca('patla', 10, P, ((-7.6, -7.6, -5.4), (7.6, 7.6, 5.4)), .07, .05, patla, us=1.0, adapt=.4, pay=.15, boya=BP)
    C = .35
    def carp(al, t):                                                                                          # yere düşen tanenin küçük tacı
        on = 1 - np.exp(-t * 12); dus = ss(.12, C, t)
        for i in range(10):
            a = i * TP / 10; w = np.linspace(0, 1, 5); R = .2 + .25 * on
            pts = np.array([np.cos(a) * R, np.sin(a) * R, 0]) + np.outer(w * (.45 * on * (1 - .7 * dus)), [np.cos(a) * .5, np.sin(a) * .5, 1])
            yol_damga(al, pts, .06 * (1 - w) + .012, .3 + .7 * w, (np.cos(a) * 2, np.sin(a) * 2, 3))
    T.parca('carp', 6, C, ((-.8, -.8, -.1), (.8, .8, .7)), .02, .014, carp, zemin=0, adapt=.35, pay=.06, boya=BY)
    T.damla(.22, .0, 5, .3)
    T.iz(lambda x, y, r, a, g: ss(.95, .6, r + .15 * g(4, 8)) * (.5 + .5 * ss(.45, .6, g(9, 2))))
    T.bitir()


# ================================================================ Suiben
def j_suiton_suiben():
    """Suiben (suiton.mp4 4:16-4:24): elden uzanan beyaz, burgulu su ipi; yay çizerek 80° soldan sağa savrulur, ucu en sonda şaklar."""
    T = Teknik('suiton_suiben')
    K = .35
    def bas(k):                                                                                               # ucun yolu (oyundaki eski yolun aynısı): -80°→80°, 1→7 m
        a = np.radians(-80 + 160 * k); R = 1 + 6 * (np.sin(np.clip(k, 0, 1) * np.pi) * .5 + .5 * np.clip(k, 0, 1)); return a, R, .8 * np.sin(np.clip(k, 0, 1) * np.pi)
    def kirbac(al, t):
        k = t / K; w = np.linspace(0, 1, 40); pts = []
        for u in w:
            a, R, h = bas(k - .3 * u)                                                                          # kamçı: el önde, uç geriden gelir
            pts.append([np.sin(a) * R * u, np.cos(a) * R * u, h * u + .08 * np.sin(u * 14 - t * 40) * u])
        yol_damga(al, np.array(pts), .11 - .06 * w, .05 + .5 * ss(.85, 1, w), (0, 6, 0))
        for i in range(8):                                                                                    # ipten kopan su taneleri
            u = .3 + .7 * ((i * .618 + k) % 1); a, R, h = bas(k - .3 * u - .05)
            al.damga(np.array([np.sin(a) * R * u, np.cos(a) * R * u, h * u - .1]), .05, .8, .5, (0, 0, -2))
    T.parca('kirbac', 11, K, ((-7.6, -.8, -.6), (7.6, 7.6, 1.6)), .05, .035, kirbac, adapt=.4, pay=.12,
            boya=dict(akis=0, eksen=(0, 1, 0), sik=(1.2, .4, 2.0, 0), yat=(0, 0, 0, 0), dil_boy=.01, katman=0))
    S = .4
    def sak(al, t):                                                                                           # ucun şaklaması: yana savrulan ince su dilleri
        on = 1 - np.exp(-t * 12); dus = ss(.15, S, t)
        for i in range(18):
            a = i * GA; d = np.array([np.cos(a), np.sin(a) * .7, .5 + .5 * ((i * .618) % 1)]); d /= np.linalg.norm(d); w = np.linspace(0, 1, 6)
            yol_damga(al, np.outer(w * (.8 + .6 * ((i * .37) % 1)) * on, d) - np.outer(w ** 2, [0, 0, dus * .7]), .06 * (1 - w) + .01, .3 + .7 * w, d * 5)
    T.parca('sak', 8, S, ((-1.6, -1.4, -.8), (1.6, 1.4, 1.6)), .025, .017, sak, us=1.1, adapt=.35, pay=.08, boya=BP)
    T.damla(.1, .0, 5, .65)
    T.iz(lambda x, y, r, a, g: ss(.9, .5, r + .15 * g(4, 8)))
    T.bitir()


# ================================================================ Takitsubo no Jutsu
def j_suiton_takitsubo_no_jutsu():
    """Takitsubo (suiton.mp4 10:17-10:26, Yamato): hedefin 9,5 m üstünde su ağzı açılır, beyaz, dikine açık mavi bantlı şelale
    hedefin üstüne iner; dipte sivri beyaz köpük patlaması. Şelale kesilince kuyruğu yere düşer."""
    T = Teknik('suiton_takitsubo_no_jutsu')
    H = 9.5; D = 1.2
    def dok(al, t):
        alt = H * (1 - ss(0, .18, t) ** 1.6); ust = H * (1 - ss(.85, D, t) ** 1.4)                            # baş iner, sonra kuyruk iner
        lip = ss(0, .25, t) * (1 - ss(.85, D, t))
        n = 16
        for i in range(n):                                                                                     # ağız: tepede açılan köpüklü çanak
            a = i * TP / n; al.damga(np.array([np.cos(a) * 1.9 * lip, np.sin(a) * 1.9 * lip, H + .1]), .45 * lip + .01, .7, .5, (np.cos(a) * 2, np.sin(a) * 2, 0))
        if ust - alt > .2:
            for j in range(int((ust - alt) / .4) + 1):
                z = alt + (ust - alt) * j / max(1, int((ust - alt) / .4)); u = 1 - z / H
                R = .75 + .35 * u
                for i in range(12):
                    a = i * TP / 12 + .3 * np.sin(z * 1.3 + i); al.damga(np.array([np.cos(a) * R, np.sin(a) * R, z]), .36, .03 + .8 * ss(.75, 1, u) + .6 * ss(alt + .8, alt, z) * (alt > .2), .5, (0, 0, -14))
    T.parca('dok', 14, D, ((-2.6, -2.6, -.2), (2.6, 2.6, H + .8)), .12, .08, dok, zemin=0, adapt=.5, pay=.25,
            boya=dict(akis=0, eksen=(0, 0, -1), sik=(.6, .25, 3.0, 0), yat=(0, 0, 0, 0), dil_boy=.03, katman=0))
    P = .9
    def patla(al, t):                                                                                         # dipte sivri beyaz köpük patlaması: dışa ve yukarı açılan kalın sivri diller
        on = 1 - np.exp(-t * 7); dus = ss(.35, P, t)
        for i in range(34):
            a = i * GA; el = .25 + .9 * ((i * .618) % 1); d = np.array([np.cos(a) * np.cos(el), np.sin(a) * np.cos(el), np.sin(el)]); w = np.linspace(0, 1, 8)
            L = (2.2 + 2.2 * ((i * .37) % 1)) * on
            yol_damga(al, np.outer(w * L, d) - np.outer(w ** 2, [0, 0, dus * 2.4]), (.42 - .38 * w) + .02, .4 + .6 * w, d * 6)
        for i in range(16):
            a = i * TP / 16; al.damga(np.array([np.cos(a) * 1.8, np.sin(a) * 1.8, .3]), .7 * (1 - .5 * dus), .6, .5, (np.cos(a) * 5, np.sin(a) * 5, 2))
    T.parca('patla', 10, P, ((-5.4, -5.4, -.2), (5.4, 5.4, 5.0)), .08, .055, patla, zemin=0, adapt=.45, pay=.2, boya=BP)
    T.damla(.18, .0, 5, .55)
    T.iz(lambda x, y, r, a, g: ss(.95, .65, r + .12 * g(3, 8)) * (.6 + .4 * ss(.3, .7, g(6, 3))))
    T.bitir()


# ================================================================ Suijinchū
def j_suiton_suijinchu():
    """Suijinchū (suiton.mp4 10:08-10:11, Mei): ağızdan / avuçtan soluk camgöbeği dev su kütlesi ileri boşalır; önü yuvarlak, arka
    kenarı sivri dilli; hedefte dikilip yukarı fışkırır (oyunda hedefi havaya atar). Kütle 10 m boyda yapıldı, oyunda boyu hedefe göre."""
    T = Teknik('suiton_suijinchu')
    LN = 10.0; K = .6
    def kutle(al, t):
        on = ss(0, .2, t); ger = ss(.25, K, t)                                                                 # ön 0,2 sn'de hedefe; sonra arka hedefe toplanır
        y1 = LN * on; y0 = LN * ger * .9
        n = max(2, int((y1 - y0) / .45))
        for j in range(n + 1):
            y = y0 + (y1 - y0) * j / n; u = (y - y0) / max(.01, y1 - y0)
            R = .5 + 1.9 * np.sin(np.pi * .5 * u) ** .45                                                     # önde yuvarlak şişkin baş, geriye incelir
            for i in range(12):
                a = i * TP / 12 + y * .4; rr = R * (.55 + .45 * ((i * .618) % 1))
                al.damga(np.array([np.cos(a) * rr, y, 1.6 + np.sin(a) * rr * .8]), .5 + .2 * u, .03 + .5 * ss(.94, 1, u), .5, (0, 14, 0))
        for i in range(26):                                                                                    # arka kenarda geriye savrulan ince sivri köpük dilleri
            a = i * TP / 26; w = np.linspace(0, 1, 5); rb = .55 + .3 * ((i * .618) % 1); b = np.array([np.cos(a) * rb, y0 + .2, 1.6 + np.sin(a) * rb * .8])
            d = np.array([np.cos(a) * .9, -1, np.sin(a) * .7]); d /= np.linalg.norm(d)
            yol_damga(al, b + np.outer(w * (.5 + .5 * ((i * .37) % 1)) * (1 - ger * .6), d), .09 * (1 - w) + .015, .4 + .6 * w, d * 4)
    T.parca('kutle', 12, K, ((-3.4, -1.6, -1.0), (3.4, LN + 3.0, 4.2)), .11, .075, kutle, adapt=.5, pay=.25,
            boya=dict(akis=0, eksen=(0, 1, 0), sik=(.7, .3, 2.0, 0), yat=(0, 0, 0, 0), dil_boy=.03, katman=0))
    P = .9
    def fiskir(al, t):                                                                                        # hedefte dikilip yukarı fışkıran sütun, tepesi sivri dilli
        on = ss(0, .2, t); dus = ss(.45, P, t); Hh = 6.0 * on * (1 - .7 * dus)
        for j in range(int(Hh / .5) + 1):
            z = j * .5; u = z / max(.5, Hh); R = 1.5 * (1 - .35 * u)
            for i in range(10):
                a = i * TP / 10 + z * .6; al.damga(np.array([np.cos(a) * R, np.sin(a) * R, z]), .45, .03 + .8 * ss(.85, 1, u), .5, (0, 0, 10))
        for i in range(12):
            a = i * TP / 12; w = np.linspace(0, 1, 6); d = np.array([np.cos(a) * .6, np.sin(a) * .6, 1]); d /= np.linalg.norm(d)
            yol_damga(al, np.array([0, 0, Hh]) + np.outer(w * 2.0 * on, d) - np.outer(w ** 2, [0, 0, dus * 1.5]), .2 * (1 - w) + .02, .5 + .5 * w, d * 5)
    T.parca('fiskir', 12, P, ((-3.6, -3.6, -.2), (3.6, 3.6, 8.8)), .1, .065, fiskir, zemin=0, adapt=.45, pay=.2, boya=BY)
    T.damla(.16, .0, 5, .55)
    T.iz(lambda x, y, r, a, g: ss(.95, .65, r + .12 * g(3, 8)))
    T.bitir()


if __name__ == '__main__': calistir(globals())
