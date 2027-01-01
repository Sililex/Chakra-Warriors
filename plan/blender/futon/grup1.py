"""Fūton grup 1: Daitoppa. Birim metre, ileri = +Y, yukarı = +Z; merkez = atanın ayağının altı (ağız z 1.5).
blender -b --python plan/blender/futon/grup1.py -- fuuton_daitoppa
Kaynak (_tmp/futon_yeni/KAYNAK.md, gerçek fırtına görüntüleri; Yaburi Kaze tasarımı DEĞİL):
 - hava kendini değil taşıdığını gösterir: görünen akış az ve ince, işi toz ve parça görür (C);
 - toz önce alçak ve geniş doğar, sonra boyları farklı 3-4 baş yükselir, inerken yayılıp kalır: önce yükseklik ölür (A);
 - hızlı çıkış, kısa tepe, uzun kuyruk (B); tozun altı zemine oturur, üstü yırtık (D); üstü açık krem, dibi koyu (F);
 - yerde geniş halı değil, dar ve aralıklı sıyrık izleri (Baas-Sherman).
Kanon: Daitoppa ağızdan patlayan geniş fırtına; önündekini savurur, yeri süpürür."""
import sys, os, numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'suiton'))
from su_akisi import *

BF = dict(akis=0, eksen=(0, 1, 0), sik=(1.6, .35, 4.0, 0), yat=(0, 0, 0, 0), dil_boy=.03, katman=0)
BK = dict(akis=0, eksen=(0, 0, 1), sik=(1.0, .4, 1.4, 0), yat=(0, 0, 0, 0), dil_boy=.01, katman=0)
fr = lambda x: x - np.floor(x)
AGIZ = np.array([0., .3, 1.5])


def _yumru(al, p, r, isi, sd):
    """toz kütlesi: tek küre değil, boyları farklı 5 alt yumru (üstü kabarık, kenarı karnabahar gibi girintili)"""
    for n in range(5):
        o = np.array([fr(sd * .618 + n * .31) - .5, fr(sd * .377 + n * .53) - .5, fr(sd * .713 + n * .19) * .8 - .2]) * r * 1.3
        al.damga(p + o, r * (.35 + .35 * fr(sd * .29 + n * .77)), isi + .25 * o[2] / max(r, .05), .5, (0, 2, 0))


def j_fuuton_daitoppa():
    T = Teknik('fuuton_daitoppa')
    S = .8

    def nefes(al, t):
        """ağızdan açılan ince akış çizgileri: ön kenar hızla 18 m'ye, kuyruk ağızdan kopup arkadan sıyrılır; uçta dışa kıvrılır"""
        F = 18 * ss(0, .42, t); kuy = 14 * ss(.18, .8, t); son = ss(.5, .8, t)
        for i in range(18):
            a = (fr(i * .618) - .5) * .95; e = (fr(i * .377) - .5) * .32 - .02; L = F * (.7 + .3 * fr(i * .21))
            if L - kuy < .6: continue
            u = np.linspace(kuy / max(L, 1e-3), 1, 14); y = u * L
            yan = np.sin(a) * y * (1 + .25 * u) + np.sign(a) * .9 * u ** 3 * (1 + fr(i * .7))
            z = AGIZ[2] + e * y - .9 * u ** 2 * (fr(i * .53) < .45) * (AGIZ[2] - .3)
            P = np.stack([yan, AGIZ[1] + y, np.maximum(z, .15) + .5 * u ** 3 * (fr(i * .91) - .3)], 1)
            r = (.025 + .045 * np.sin(np.pi * np.clip(u, 0, 1)) * (.6 + .4 * fr(i * .33))) * (1 - .7 * son)
            yol_damga(al, P, r, .3 + .7 * u, (0, 6, 0))

    T.parca('nefes', 16, S, ((-7, -.5, -.2), (7, 19.5, 3.6)), .045, .04, nefes, adapt=.3, pay=.06, boya=BF)

    D = 2.8
    BAS = [(4.5, 2.0, .0), (7.5, 3.3, .12), (10.5, 2.5, .05), (14., 3.9, .2)]   # (ileri, tepe boyu, gecikme) — boylar ve aralar eşit değil

    def toz(al, t):
        """alçak geniş bant -> farklı boyda dört baş -> yükseklik ölür, kütle yayılıp kalır; dipten fırlayan kesek ve taş"""
        F = 2 + 16 * ss(.05, .6, t); son = ss(1.9, D, t)
        rng = np.random.default_rng(5)
        for j in range(70):                                       # yere yapışık bant
            y = 1.6 + fr(j * .618) * 16
            if y > F: continue
            g = ss(y, y + 2, F)
            w = (.8 + .42 * y) * (fr(j * .377) - .5) * 2
            yay = 1 + .5 * ss(.8, D, t)
            r = (.35 + .35 * fr(j * .91)) * g * (1 - .55 * son)
            _yumru(al, np.array([w * yay, y + 1.4 * ss(.1, 1.5, t), .1 + r * .5]), r * .75, .15, j)
        for k, (y0, H, gec) in enumerate(BAS):                    # yükselen başlar
            u = ss(.25 + gec, 1.2 + gec, t); dus = ss(1.2 + gec, 2.2 + gec, t)
            if u <= 0 or y0 > F + 1: continue
            h = H * u * (1 - .33 * dus); yay = 1 + .6 * dus
            for m in range(16):
                q = m / 15.; z = .3 + h * q
                for s in (-1, 1):
                    x = s * (.9 + 1.1 * fr(m * .7 + k)) * (1.6 + .9 * q) * yay + (k - 1.5) * .8
                    r = (.55 - .1 * q + .25 * fr(m * .37 + k * .1)) * (1 + .4 * dus) * (1 - .6 * son)
                    _yumru(al, np.array([x, y0 + .9 * q + 1.2 * ss(.3, 2, t), z]), r, .1 + .9 * q, m * 7 + k * 31 + (s > 0))
        for k in range(16):                                       # kesek ve taş: dipten çıkar, uçar, düşer
            p0 = np.array([(fr(k * .618) - .5) * 4, 2 + fr(k * .41) * 5, .1]); v = np.array([(fr(k * .27) - .5) * 4, 9 + 6 * fr(k * .73), 3 + 3 * fr(k * .19)])
            tt = max(0, t - .08 - .03 * k); p = p0 + v * tt + np.array([0, 0, -6 * tt * tt]); p[1] = min(p[1], 21)
            if p[2] < .05: p[2] = .05; p[1] = min(p[1], p0[1] + v[1] * v[2] / 6)
            al.damga(p, .09 + .06 * fr(k * .5), .0, .5, (0, 0, 0), sert=.0)

    T.parca('toz', 28, D, ((-9, 0, -.4), (9, 22, 7.5)), .11, .09, toz, adapt=.3, pay=.12, boya=BK)

    def yan(x, y, r, a, g):
        """dar, aralıklı sıyrık izleri: atış yönünde (y) uzanan ince çizgiler, ağıza yakın yerde başlar"""
        yy = (y + 1) / 2; cizgi = (np.abs(np.sin(x * 9 + g(3, 2) * 2)) > .86)
        return cizgi * ss(.05, .2, yy) * (1 - ss(.8, 1., yy)) * (np.abs(x) < .15 + .5 * yy) * (.6 + .4 * g(6, 7))
    T.iz(yan)
    T.bitir()


if __name__ == '__main__': calistir(globals())
