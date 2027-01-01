"""Kuchiyose sahne efektleri, ÖZGÜN: çağrı sisi, köpek izli yer sisi, toprak kabarması, mühür şeritleri, zehir sisi, kül pulları, kapı yarığı.
Her biri kendi maddesinde (duz / murekkep / koyu / kul). blender -b --python kgrup4.py -- [ad ...]   ardından: python renk.py"""
import sys, os
B = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, B); sys.path.insert(0, os.path.join(B, '..', 'katon'))
import numpy as np
import alev_akisi as A
from alev_akisi import Teknik, yol_damga, ss, GA, calistir
import madde
from kgrup1 import topak, TOZ
A.CIK = os.path.join(A.KOK, 'godot', 'assets', 'fx_bl', 'kuchiyose')
A.VERI = os.path.join(A.KOK, 'godot', 'data', 'kuchiyose_madde.json')
A.ONZ = os.path.join(A.KOK, '_tmp', 'kuchiyose', 'npz')
SIS = ('FBF7F1', 'E6DED8', 'C9BFC4', 'A096A6', '6C6178')        # soluk leylak: çağrının kendi sisi (toprak tozu değil)
ZEH = ('E9F0C4', 'B9C77A', '7F8E4A', '56486A', '2E2236')         # küf yeşili, morumsu dip
KUL = ('F4EEE6', 'BDB4AA', '857B72', '4F4842', '24201E')
MUR = ('2A2230', '231C29', '1B1520', '140F18', '0C080E')


def tirtik(hiz, s1=1.1, s2=2.6, a=.40):
    def f(P, e, t):
        q = P * 1.0; q[:, 2] -= t * hiz; return a * (A.gurultu(q * s1, 0, 3) - .35) + a * .5 * (A.gurultu(q * s2, 0, 9) - .4)
    return f


def j_cagri_sis():
    """mühürden üç kat hâlinde açılır: önce yere yatan halka değil, dönerek kalkan kalın kollar; tepede yayvanlaşıp dağılır (boy 1 = 4 m'lik hayvan)"""
    T = Teknik('cagri_sis'); S = 1.5; g = np.random.default_rng(3); K = []
    for i in range(30):
        K.append((i * GA, g.uniform(.6, 1.0), g.uniform(0, .25), g.uniform(.8, 1.25), (i * .37) % 1, i % 3))
    def ciz(al, t):
        for a, r0, t0, sk, sd, kat in K:
            u = (t - t0) / (S - t0)
            if u <= 0 or u >= 1: continue
            q = 1 - (1 - u) ** 2; aa = a + 1.6 * q * (1 if kat != 1 else -1); R = r0 * (1.2 + 2.2 * q); z = (.5 + 1.2 * kat) * q * sk + 4.2 * q * q * (kat == 2)
            rr = (.55 + .45 * kat) * sk * (.3 + .9 * ss(0, .25, u)) * (1 - .9 * ss(.55, 1, u))
            if rr > .08: al.damga(np.array([np.cos(aa) * R, np.sin(aa) * R, z + rr * .6]), rr, 1.0 - .35 * u - .1 * kat, sd, (np.cos(aa) * 2, np.sin(aa) * 2, 2.5))
    T.parca('sis', 26, S, ((-5, -5, -.2), (5, 5, 7)), .14, .1, ciz, dil=tirtik(1.3), sogu=.6, zemin=0, adapt=.3, pay=.6, boya=madde.duz(SIS, leke=.6, sogu=.75, yum=.35))
    T.bitir()


def j_pati_sis():
    """ninken: diz boyu yere yapışık sis, köpeğin çıktığı yerden ileri doğru uzar; yerde pati izleri kalır"""
    T = Teknik('pati_sis'); S = 1.2; g = np.random.default_rng(5); K = [(g.uniform(-.9, .9), g.uniform(0, 3.2), g.uniform(.25, .5), (i * .41) % 1) for i in range(26)]
    def ciz(al, t):
        for x, y, r, sd in K:
            u = t / S - y / 12
            if u <= 0 or u >= 1: continue
            rr = r * (.4 + 1.1 * ss(0, .3, u)) * (1 - ss(.5, 1, u)); al.damga(np.array([x * (1 + u), y + 1.5 * u, rr * .45]), rr, .9 - .4 * u, sd, (0, 2, .3))
    T.parca('sis', 20, S, ((-2.2, -.6, -.1), (2.2, 5.6, 1.3)), .08, .06, ciz, dil=tirtik(.5, 2., 4., .3), sogu=.6, zemin=0, adapt=.3, pay=.3, boya=madde.duz(SIS, leke=.6, sogu=.75, yum=.35))
    def iz(x, y, r, a, gu):                                  # dört parmak + taban: iki sıra, sağlı sollu
        v = 0
        for k in range(6):
            cx = (.28 if k % 2 else -.28) + .05 * np.sin(k); cy = -.75 + .3 * k
            d = np.hypot(x - cx, (y - cy) * 1.2); v = np.maximum(v, ss(.075, .05, d))
            for j in range(4): v = np.maximum(v, ss(.035, .02, np.hypot(x - cx - (j - 1.5) * .045, y - cy - .085 - .02 * (j in (1, 2)))))
        return v * (.7 + .3 * gu(9, 2))
    T.iz(iz, ton=(.22, .19, .16)); T.bitir()


def j_kabarti():
    """Tsūga: yer altından koşan köpeklerin kabarttığı sırt; kopan topaklar zeminin renginde (oyunda boyanır)"""
    T = Teknik('kabarti'); S = 1.0; g = np.random.default_rng(9); K = [(g.uniform(-.5, .5), i / 34. * 11, g.uniform(.3, .6), (i * .29) % 1) for i in range(34)]
    def ciz(al, t):
        for x, y, r, sd in K:
            u = (t - y / 14) / .5
            if u <= 0 or u >= 1: continue
            rr = r * ss(0, .25, u) * (1 - ss(.6, 1, u)); al.damga(np.array([x + .8 * np.sign(x) * u, y, .15 + 1.1 * u * (1 - u)]), rr, .9 - .4 * u, sd, (np.sign(x), 3, 2))
    T.parca('toz', 20, S, ((-2.2, -.6, -.2), (2.2, 12.5, 2.4)), .09, .07, ciz, dil=tirtik(1.4), sogu=.5, zemin=0, adapt=.3, pay=.3, boya=madde.duz(TOZ, leke=.75, sogu=.7, yum=.3))
    T.kati('topak', [topak(.16 + .05 * (i % 4), 40 + i) for i in range(6)], 25)
    T.iz(lambda x, y, r, a, gu: ss(.32, .18, abs(x) + .12 * (gu(4, 3) - .5)) * ss(1., .85, abs(y)), ton=(.30, .25, .20)); T.bitir()


def j_serit():
    """ters çağrı: mühür yazılı mürekkep şeritleri yapanın çevresinde içe doğru sarılıp kapanır"""
    T = Teknik('serit'); S = .9
    def ciz(al, t):
        for k in range(7):
            a0 = k * GA; u = np.clip((t - k * .03) / (S * .85), 0, 1); n = 50; w = np.linspace(0, 1, n)
            R = 2.6 * (1 - u) + .55; z = .2 + 1.9 * w; a = a0 + 3.2 * w + 4.0 * u
            g = np.sin(np.pi * np.clip(w * 1.1 - (1 - u) * .2, 0, 1)) ** .6
            for j in range(3):
                yol_damga(al, np.stack([R * np.cos(a), R * np.sin(a), z + .05 * j], 1), .05 * g + .005, 1. - .2 * j - .3 * u, (0, 0, 3), sd=(k * .3) % 1)
    T.parca('serit', 22, S, ((-3.4, -3.4, 0), (3.4, 3.4, 2.6)), .055, .02, ciz, adapt=.15, pay=.1, boya=madde.murekkep(MUR, leke=.6, kontur=.4, kopuk=.55, firca=.5))
    T.bitir()


def j_zehir():
    """Ibuse: ağızdan dökülen ağır zehir sisi; beş ayrı dil hâlinde yere çöker, yayılır, ucu kıvrılır, dipte morarır"""
    T = Teknik('zehir'); S = 2.0; g = np.random.default_rng(13); D = [(-.55 + .275 * k + g.uniform(-.06, .06), g.uniform(8, 12)) for k in range(5)]
    K = [(k, g.uniform(0, .45), g.uniform(.45, .85), (i * .53) % 1) for i in range(60) for k in [i % 5]]
    def ciz(al, t):
        for k, t0, r, sd in K:
            a, L = D[k]; u = (t - t0) / (S - t0)
            if u <= 0 or u >= 1: continue
            q = 1 - (1 - u) ** 2; d = 1.5 + L * q; z = max(r * .45, 2.8 * (1 - ss(0, .4, u)) * (1 - d / 14)); kv = .8 * np.sin(q * 3 + k)
            rr = r * (.5 + .9 * ss(0, .35, u)) * (1 - ss(.65, 1, u)); al.damga(np.array([np.sin(a) * d + kv * q, np.cos(a) * d, z]), rr, 1.0 - .4 * u, sd, (np.sin(a) * 3, 4, -2))
    T.parca('sis', 28, S, ((-9, -.5, -.2), (9, 14, 4.5)), .12, .09, ciz, dil=tirtik(-.6, 1.4, 3.2, .3), sogu=.5, zemin=0, adapt=.3, pay=.5, boya=madde.koyu(ZEH, leke=.6, catlak=.03, kivrim=.75))
    T.bitir()


def j_kul_pul():
    """Edo: sandıktan kalkan kül pulları yukarı burularak toplanır, beden boyunda bir kütle olur (oyunda pulların içinden beden belirir)"""
    T = Teknik('kul_pul'); S = 1.4; g = np.random.default_rng(17); K = [(g.uniform(0, 6.3), g.uniform(.2, 1.4), g.uniform(0, .5), g.uniform(.06, .14), (i * .61) % 1) for i in range(90)]
    def ciz(al, t):
        for a, r0, t0, r, sd in K:
            u = (t - t0) / (S - t0)
            if u <= 0 or u >= 1: continue
            q = ss(0, 1, u); aa = a + 5 * q; R = r0 * (1 - .7 * q) + .25; z = .3 + 1.6 * q * (.5 + .5 * r0 / 1.4)
            al.damga(np.array([np.cos(aa) * R, np.sin(aa) * R, z]), r * (1 - ss(.75, 1, u)), .95 - .3 * u, sd, (0, 0, 3))
    T.parca('pul', 22, S, ((-1.8, -1.8, 0), (1.8, 1.8, 2.4)), .035, .02, ciz, adapt=.15, pay=.1, boya=madde.kul(KUL, oyna=.4, kor=6., yarik=.3))
    T.bitir()


YARIK = ('806C5A', '6A5848', '56483A', '42362C', '2A221C')   # oyunda zemin rengiyle çarpılır (orta ton = doton gövde referansı)


def j_kapi_yarik():
    """Rashōmon: kapının çıktığı yerde toprak iki yana yarılır; kenar kalkar, topak döner, ince toz yatay kaçar"""
    T = Teknik('kapi_yarik'); S = 1.3; g = np.random.default_rng(21); K = [(g.choice([-1, 1]), g.uniform(-3.5, 3.5), g.uniform(.3, .7), (i * .37) % 1) for i in range(40)]
    def ciz(al, t):
        for s, x, r, sd in K:
            u = (t - .1 - abs(x) / 30) / .9
            if u <= 0 or u >= 1: continue
            rr = r * ss(0, .2, u) * (1 - ss(.55, 1, u)); al.damga(np.array([x, s * (.8 + 2.6 * u), .2 + .9 * u * (1 - u)]), rr, .9 - .4 * u, sd, (0, s * 4, 1))
    T.parca('toz', 24, S, ((-4.5, -4.2, -.2), (4.5, 4.2, 2)), .09, .07, ciz, dil=tirtik(.5), sogu=.5, zemin=0, adapt=.3, pay=.3, boya=madde.duz(YARIK, leke=.75, sogu=.7, yum=.3))   # yarılan toprak zeminin gövde renginde (açık toz rengi bej-beyaz çıkıyordu)
    T.kati('topak', [topak(.25 + .07 * (i % 4), 60 + i) for i in range(7)], 25)
    T.iz(lambda x, y, r, a, gu: ss(.20, .05, abs(y + .06 * (gu(5, 4) - .5))) * ss(1., .9, abs(x)) + .5 * ss(.42, .2, abs(y)) * ss(.9, .5, abs(x)) * gu(7, 2), ton=(.26, .22, .18)); T.bitir()


if __name__ == '__main__': calistir(globals())
