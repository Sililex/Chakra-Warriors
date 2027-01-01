"""Grup 5 - hortum, ip, kırbaç, ağ (ileri +Y, yukarı +Z; metre)"""
import sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from alev_akisi import *
from grup2 import ayna_top, govde, BAS
TP = 2 * np.pi


def j_katon_goka_senpu():
    """Gōka Senpū: 15 m'lik huni; üç kalın alev kolu burularak açılır, tepede boynuz gibi dışa savrulur, içinde kaya döner."""
    T = Teknik('katon_goka_senpu'); S = .9
    def f(al, t):
        d = TP / 3 * t / S
        for k in range(3):
            w = np.linspace(0, 1, 110); a = k * TP / 3 + d + w * 9.2; R = .9 + 3.2 * w ** 1.2 + 1.6 * np.clip((w - .86) / .14, 0, 1) ** 1.5
            z = .3 + 14.2 * w ** .92 - .9 * np.clip((w - .9) / .1, 0, 1) ** 2; r = (.24 + .60 * w ** .8) * np.clip((1 - w) * 7, .04, 1) ** .6 * (1 + .14 * np.sin(w * 46 - TP * t / S + k * 2))
            yol_damga(al, np.stack([np.cos(a) * R, np.sin(a) * R, z], 1), r, 1.2 - .5 * w, np.stack([-np.sin(a) * 7, np.cos(a) * 7, 0 * a + 4], 1), 0, 4)
            for i in range(4):                                                                                        # koldan kopup teğet savrulan kancalar
                j = 30 + i * 22; q = np.linspace(0, 1, 9); a1 = a[j] + q * .62; R1 = R[j] + 1.7 * q ** 1.4; yol_damga(al, np.stack([np.cos(a1) * R1, np.sin(a1) * R1, z[j] + 1.1 * q], 1), .55 * r[j] * (1 - q) ** .7 + .03, 1.0 - .5 * q, (-np.sin(a[j]) * 7, np.cos(a[j]) * 7, 3), .5, .6)
            for i in range(3):                                                                                        # hortumda dönen koyu kaya
                a2 = k * TP / 3 + d + i * 2.1 + .9; z2 = 3.2 + i * 3.9; R2 = 2.9 + i * .95
                for o in range(3): al.damga(np.array([np.cos(a2) * R2, np.sin(a2) * R2, z2]) + np.array([np.cos(o * 2.1 + i), np.sin(o * 2.1 + i), .5 * np.cos(o * 3.)]) * .20, .26 + .04 * o, -.9, .5, (0, 0, 0), 0, 1)
        for k in range(6):                                                                                            # tabanda yere yatık girdap
            w = np.linspace(0, 1, 26); a = k * TP / 6 + d - 1.5 * w; R = 1.1 + 4.2 * w; yol_damga(al, np.stack([np.cos(a) * R, np.sin(a) * R, .25 + .9 * np.clip(w - .55, 0, 1) ** 1.2 * 2], 1), .36 * (1 - w) ** .6 + .03, 1.15 - .6 * w, np.stack([-np.sin(a) * 6, np.cos(a) * 6, 0 * a], 1), 0, 1)
    T.parca('hortum', 12, S, ((-7.6, -7.6, -.15), (7.6, 7.6, 17.4)), .2, .07, f, dongu=True, sogu=.35, zemin=0, adapt=.5, pay=1.2, dil=diller(.5, 1.1, .5, (0, 0, 1.1), 2 / S, eks=2, per=2, ince=.4),
            boya=dict(akis=2, sik=(1.2, 1.3, 3.6, .5), yat=(0, .7, 0, -.8), c_kor=(.085, .030, .022), dil_boy=.34, katman=9, isi=-.12, boya=(1.35, .6, .42, .32)))
    T.kor(.09, .26)
    T.iz(lambda x, y, r, a, g: np.clip(ss(.4, .62, .5 + .5 * np.sin(3 * a - r * 12 + g(3, 5))) * ss(.98, .8, r) + ss(.35, .15, r), 0, 1), lambda x, y, r, a, g: ss(.85, .99, np.sin(3 * a - r * 12 + g(3, 5))) * ss(.9, .5, r) * ss(.4, .55, g(7, 3)))
    T.bitir()


def j_katon_kaen_senpu():
    """Kaen Senpū: yerde halka, üç ince sarmal ip ve üstünde gül goncası gibi sarılı dönen alev; sonunda fırıldak gibi açılır."""
    T = Teknik('katon_kaen_senpu'); S = .7
    def f(al, t):
        d = TP / 5 * t / S
        for k in range(5):                                                                                            # gonca: beş yaprak birbirini sarar
            w = np.linspace(0, 1, 46); a = k * TP / 5 + d + 4.4 * w; R = np.interp(w, [0, .12, .38, .6, .85, 1], [1.1, 1.5, 2.2, 1.85, .75, .06]); z = 2.9 + 4.9 * w
            yol_damga(al, np.stack([np.cos(a) * R, np.sin(a) * R, z], 1), np.interp(w, [0, .25, .5, .8, 1], [.08, .36, .42, .24, .02]), 1.25 - .6 * w, np.stack([-np.sin(a) * 6, np.cos(a) * 6, 0 * a + 3], 1), 0, 1)
            q = np.linspace(0, 1, 12); a1 = k * TP / 5 + d + 1.6 + q * .9; R1 = 2.1 + .9 * q; yol_damga(al, np.stack([np.cos(a1) * R1, np.sin(a1) * R1, 4.6 + 1.0 * q ** 1.6], 1), .22 * (1 - q) ** .7 + .02, 1 - .5 * q, (-np.sin(a1[0]) * 6, np.cos(a1[0]) * 6, 2), .4, .5)
            w = np.linspace(0, 1, 30); a = k * TP / 5 + d + 3.0 * w + 2; R = np.interp(w, [0, .25, .7, 1], [2.1, 1.5, 1.3, 1.1]); yol_damga(al, np.stack([np.cos(a) * R, np.sin(a) * R, .15 + 3.1 * w], 1), .08 + .05 * w, 1.15 - .1 * w, np.stack([-np.sin(a) * 6, np.cos(a) * 6, 0 * a + 3], 1), 0, 1)
            w = np.linspace(0, 1, 18); a = k * TP / 5 + d - 1.25 * w; R = 2.0 + .95 * w; yol_damga(al, np.stack([np.cos(a) * R, np.sin(a) * R, .18 + .85 * np.sin(w * 1.5) ** 2.2], 1), .22 * (1 - w) ** .6 + .02, 1.15 - .55 * w, np.stack([np.sin(a) * 5, -np.cos(a) * 5, 0 * a], 1), 0, 1)
    T.parca('gul', 12, S, ((-3.9, -3.9, -.1), (3.9, 3.9, 9.0)), .09, .03, f, dongu=True, sogu=.5, zemin=0, adapt=.45, pay=.8, dil=diller(.24, 1.9, .9, (0, 0, 1.05), 2 / S, eks=2, per=2, ince=.4),
            boya=dict(akis=2, sik=(2.2, 1.4, 4.0, .5), yat=(0, .5, 0, -.8), dil_boy=.24, katman=7, isi=-.06, boya=(1.25, .6, .45, .3)))
    S2 = .62
    def p(al, t):
        on = 1 - np.exp(-t * 9); so = ss(.22, S2, t)
        for j in range(11):                                                                                           # fırıldak: teğet kıvrılan diller
            w = np.linspace(0, 1, 20); a = j * TP / 11 + .9 * w + 1.2 * on; R = (.5 + (3.6 + .7 * np.cos(j * 2.4)) * w) * on + .1; yol_damga(al, np.stack([np.cos(a) * R, np.sin(a) * R, 1.0 + (.7 * np.sin(j * 1.9) + .5) * w * on], 1), (.27 * np.sin(np.pi * (w * .85 + .15)) ** .7) * (1 - .85 * so) + .02, 1.3 - .5 * w - .5 * so, np.stack([np.cos(a) * 8 * (1 - on) , np.sin(a) * 8 * (1 - on), 0 * a + 1], 1), 0, 1)
    T.parca('patla', 11, S2, ((-5.4, -5.4, -.1), (5.4, 5.4, 3.6)), .1, .035, p, us=1.3, sogu=.5, adapt=.45, pay=.5, dil=diller_isin(.4, 6, .6, (0, 0, 1), lambda t: 3 * t, yuk=.2), boya=dict(akis=1, eksen=(0, 1, 0), sik=(5, .6, 3, 0), yat=(0, .6, 0, 0), dil_boy=.24, katman=7, boya=(1.3, .6, .42, .3)))
    T.kor(.06, .30)
    T.iz(lambda x, y, r, a, g: ss(.16, .04, abs(r - .72 - .05 * np.sin(5 * a + 3))) * (.6 + .4 * g(6, 4)) + .55 * ss(.45, .7, .5 + .5 * np.sin(5 * a - r * 9)) * ss(.7, .4, r), lambda x, y, r, a, g: ss(.05, .01, abs(r - .72 - .05 * np.sin(5 * a + 3))) * ss(.4, .55, g(6, 3)), n=512)
    T.bitir()


ALTIN = dict(c_beyaz=(4.2, 3.2, .60), c_sari=(2.9, 1.45, .05), c_turuncu=(1.9, .55, .010), c_kizil=(1.1, .17, .010))


def j_katon_hobaku_en():
    """Hōbaku-en: elden uzanan altın sarısı alev ipi hedefe dolanır, sıkar, sonunda kopup savrulur."""
    T = Teknik('katon_hobaku_en'); S = .6; n = 130; L = 11.
    def ip(al, t):
        w = np.linspace(0, 1, n * 2); y = -L * w; f = TP * t / S
        for k in range(2): yol_damga(al, np.stack([.065 * np.cos(y * 4 + f + k * np.pi), y, .065 * np.sin(y * 4 + f + k * np.pi)], 1), .05 * (1 + .25 * np.sin(y * 3 + f)), 1.35, (0, -4, 0), 0, 4)
        for i in range(16): u = (i + (t / S) * 1.) / 16; q = np.linspace(0, 1, 7); a = i * GA; yol_damga(al, np.stack([np.cos(a) * (.1 + .34 * q ** 1.3), -L * u - .75 * q, np.sin(a) * (.1 + .34 * q ** 1.3)], 1), .045 * (1 - q) + .012, 1.15 - .5 * q, (0, -4, 0), u * 4, u * 4)
    T.parca('ip', 10, S, ((-.75, -L - 1.1, -.75), (.75, .3, .75)), .05, .014, ip, dongu=True, sogu=.9, adapt=.4, pay=.3, boya=dict(akis=0, eksen=(0, 0, -1), sik=(4, .7, -5, 0), yat=(0, .2, .6, 0), dil_boy=.10, katman=5, isi=.04, boya=(1.0, .5, .5, .2), yol_boy=L, **ALTIN))
    S2 = .8
    def sar(al, t):                                                                                                   # 3.5 tur sarmal (yarıçap .78, boy 1.9) + iki çapraz ilmek
        f = TP * t / S2; w = np.linspace(0, 1, 190); a = w * TP * 4; R = .80 + .035 * np.sin(a * 3 - f) - .10 * np.sin(np.pi * w) ** 2
        yol_damga(al, np.stack([np.sin(a) * R, -np.cos(a) * R, .22 + 1.5 * w + .05 * np.sin(a * 2 + f)], 1), .055 * (1 + .25 * np.sin(a * 2.0 - f)), 1.35, np.stack([np.cos(a) * 3, np.sin(a) * 3, 0 * a], 1), 0, 5)
        for s in (1, -1): w = np.linspace(0, 1, 80); a = w * TP; yol_damga(al, np.stack([np.sin(a) * .84, -np.cos(a) * .84, 1.0 + s * .55 * np.cos(a + .4)], 1), .042, 1.25, np.stack([np.cos(a) * 3, np.sin(a) * 3, 0 * a], 1), 0, 4)
        for i in range(15):                                                                                           # ipten yalayan kısa kancalar
            a = i * GA; z = .25 + 1.5 * ((i * .618) % 1); b = .42 * (.75 + .3 * np.sin(f + i * 1.7)); q = np.linspace(0, 1, 7); a1 = a + q * .55; R1 = .84 + .20 * np.sin(q * 2.6); yol_damga(al, np.stack([np.sin(a1) * R1, -np.cos(a1) * R1, z + b * q], 1), .07 * (1 - q) ** .7 + .012, 1.2 - .5 * q, (0, 0, 2))
    T.parca('sargi', 10, S2, ((-1.3, -1.3, 0), (1.3, 1.3, 2.6)), .05, .012, sar, dongu=True, sogu=.8, adapt=.4, pay=.25, dil=diller(.10, 4, 1.5, (0, 0, 1), 2 / S2, eks=2, per=2), boya=dict(akis=2, sik=(4, 1.6, 5, 0), yat=(0, .5, 0, -.4), dil_boy=.10, katman=5, isi=.04, boya=(1.0, .5, .5, .2), **ALTIN))
    S3 = .5
    def kop(al, t):
        on = 1 - np.exp(-t * 10); so = ss(.15, S3, t)
        for j in range(9): w = np.linspace(0, 1, 22); a = j * TP / 9 + w * 1.5; R = .7 + (.5 + 1.5 * on) * w * on + .35 * on; yol_damga(al, np.stack([np.sin(a) * R, -np.cos(a) * R, .3 + 1.5 * ((j * .618) % 1) + .4 * np.sin(w * 6 + j) * on], 1), .085 * np.sin(np.pi * (.1 + .9 * w)) ** .6 * (1 - .8 * so) + .014, 1.35 - .4 * w - .5 * so, np.stack([np.sin(a) * 5, -np.cos(a) * 5, 0 * a], 1), 0, 1)
    T.parca('kop', 9, S3, ((-3.3, -3.3, -.3), (3.3, 3.3, 2.8)), .05, .016, kop, us=1.3, sogu=.8, adapt=.4, pay=.3, dil=diller(.12, 3, 1.5, (0, 0, .8), 2, eks=2), boya=dict(akis=1, eksen=(0, 1, 0), sik=(6, 1.2, 4, 0), yat=(0, .5, 0, 0), dil_boy=.10, katman=5, **ALTIN))
    T.kor(.035, .42)
    T.iz(lambda x, y, r, a, g: ss(.10, .03, abs(r - .62 - .14 * np.sin(a * .5) - .03 * np.sin(a * 5))) * (.6 + .4 * g(6, 4)), lambda x, y, r, a, g: ss(.04, .01, abs(r - .62 - .14 * np.sin(a * .5) - .03 * np.sin(a * 5))), n=384)
    T.bitir()


def j_katon_enben():
    """Enben: sapta kalın, uçta yılan dili gibi çatallı alev kırbacı; sırtında savrulan kancalar; vurduğu yerde şaklar."""
    T = Teknik('katon_enben')
    L = 13.
    def f(al, t):
        S = .6; fz = TP * t / S; w = np.linspace(0, 1, 210); y = -L * w; k = np.interp(w, [0, .06, .3, .85, 1], [.08, .19, .17, .08, .015])
        for j in range(2): yol_damga(al, np.stack([np.cos(y * 2.2 + fz + j * np.pi) * k * .62, y, np.sin(y * 2.2 + fz + j * np.pi) * k * .62], 1), k * .85 * (1 + .18 * np.sin(y * 5 - fz)), 1.3 - .3 * w, (0, -6, 0), 0, 4)
        for i in range(26):
            u = (i + .5) / 26; b = np.interp(u, [0, .2, 1], [.5, .95, .45]) * (1 + .2 * np.sin(fz + i * 1.9)); q = np.linspace(0, 1, 9); a = i * GA; h = b * (.75 * np.sin(q * 2.3)); yol_damga(al, np.stack([np.cos(a) * h, -L * u - 1.15 * b * q, np.sin(a) * h], 1), .10 * (1 - .5 * u) * (1 - q) ** .7 + .014, 1.15 - .55 * q, (0, -6, 0), u * 4, u * 4)
        for s in (1, -1): q = np.linspace(0, 1, 12); yol_damga(al, np.stack([s * .5 * np.sin(q * 2.2), -L + .5 - 1.3 * q, .2 * np.sin(q * 4 + fz)], 1), .11 * (1 - q) + .012, 1.2 - .4 * q, (0, -6, 0), 4, 4)
    T.parca('kirbac', 10, .6, ((-1.4, -L - 1.5, -1.4), (1.4, .4, 1.4)), .07, .02, f, dongu=True, sogu=.5, adapt=.45, pay=.5, dil=diller(.12, 2.8, .5, (0, -1.1, .2), -4 / .6, per=4, maske=lambda P, t: ss(0, -1.2, P[:, 1])), boya=dict(akis=0, eksen=(0, 0, -1), sik=(3.0, .5, -7, 0), yat=(0, .2, 1.0, 0), dil_boy=.18, katman=6, isi=.0, boya=(1.2, .6, .45, .28), yol_boy=L))
    def sak(al, t):                                                                                                   # şaklama: hilal iz + dört dişli yıldız
        on = 1 - np.exp(-t * 14); so = ss(.1, .42, t); w = np.linspace(-1, 1, 30)
        yol_damga(al, np.stack([np.sin(w * 1.7) * 1.5 * on, .3 + np.cos(w * 1.7) * 1.1 * on, .25 * w], 1), .26 * (1 - w ** 2) ** .8 * (1 - .8 * so) + .015, 1.4 - .4 * so, np.stack([np.sin(w * 1.7) * 4, np.cos(w * 1.7) * 4, 0 * w], 1))
        for j in range(7): q = np.linspace(0, 1, 11); a = j * 2.4; e = np.array([np.sin(a) * .9, .5 * np.cos(j * 1.3) + .3, np.cos(a) * .9]); yol_damga(al, e * q[:, None] * (1.3 + .5 * np.sin(j * 4)) * on, .20 * (1 - q) * (1 - .8 * so) + .014, 1.4 - .6 * q - .4 * so, e * 5)
    T.parca('sak', 8, .42, ((-2.3, -1.0, -2.0), (2.3, 2.3, 2.0)), .055, .016, sak, us=1.4, sogu=.7, adapt=.4, pay=.3, dil=diller(.14, 3.5, 1.4, (0, .3, .8), 2, eks=2), boya=dict(akis=1, eksen=(0, 0, 0), sik=(6, 1.2, 4, 0), yat=(0, .4, 0, 0), dil_boy=.12, katman=5))
    T.kor(.05, .34)
    T.iz(lambda x, y, r, a, g: ss(.12, .03, abs(y + .35 * x * x - .25 - .06 * g(3, 5))) * ss(.98, .7, abs(x)) * (.6 + .4 * g(6, 4)), lambda x, y, r, a, g: ss(.03, .005, abs(y + .35 * x * x - .25 - .06 * g(3, 5))) * ss(.9, .5, abs(x)), n=512)
    T.bitir()


KIRM = dict(c_beyaz=(3.6, 1.35, .22), c_sari=(2.3, .42, .03), c_turuncu=(1.35, .10, .012), c_kizil=(.62, .022, .012), c_kor=(.15, .008, .010))


def j_katon_beni_jigumo():
    """Beni Jigumo: kızıl alevden yer ağı (8 ışın, 4 sarkık halka), kenarında dizilen alevler, ortasında ateşten örümcek."""
    T = Teknik('katon_beni_jigumo'); S = 1.2; RD = [1.15, 2.4, 3.7, 4.95]
    def ag(al, t):
        f = TP * t / S
        for i in range(8):
            a = TP * i / 8; w = np.linspace(0, 1, 70); R = 5.45 * w; s = .05 * np.sin(R * 2.2 - f + i); yol_damga(al, np.stack([np.sin(a) * R + np.cos(a) * s, np.cos(a) * R - np.sin(a) * s, .09 + 0 * w], 1), .105 * (1 + .25 * np.sin(R * 3 - 2 * f + i)) * (1 - .3 * w), 1.25 - .2 * w, (np.sin(a) * 2, np.cos(a) * 2, 0), 0, 3)
            for j, rr in enumerate(RD):
                u = np.linspace(0, 1, 14 + j * 10); aa = a + u * TP / 8; R = rr * (np.cos(TP / 16) / np.cos((u - .5) * TP / 8)) * (1 - .13 * np.sin(u * np.pi)) / np.cos(TP / 16); yol_damga(al, np.stack([np.sin(aa) * R, np.cos(aa) * R, .08 + 0 * u], 1), .075 * (1 + .25 * np.sin(u * 8 + f + i + j)), 1.1, (0, 0, .6), 0, 1)
                b = (.30 + .25 * j) * (.8 + .3 * np.sin(f + i * 2.1 + j)); q = np.linspace(0, 1, 9); x, y = np.sin(a) * rr, np.cos(a) * rr; e = .22 * b * np.sin(q * 3.2 + f + i) * q           # düğümde dil; kenarda en uzun
                yol_damga(al, np.stack([x + e, y + .18 * b * q ** 1.5 * np.cos(i), .08 + 1.25 * b * q], 1), .17 * (.6 + .25 * j) * (1 - q) ** .75 + .014, 1.2 - .6 * q, (0, 0, 2))
            for j in range(2): a2 = TP * (i + (j + 1) / 3) / 8; b = 1.0 * (.75 + .35 * np.sin(f + i * 1.3 + j * 3)); q = np.linspace(0, 1, 9); R = RD[3] * .90; yol_damga(al, np.stack([np.sin(a2) * R + .25 * b * np.sin(q * 3 + f + i + j) * q, np.cos(a2) * R + 0 * q, .08 + b * q], 1), .2 * (1 - q) ** .75 + .014, 1.15 - .6 * q, (0, 0, 2))
    T.parca('ag', 10, S, ((-5.9, -5.9, -.08), (5.9, 5.9, 2.5)), .07, .05, ag, dongu=True, sogu=.8, zemin=0, adapt=.5, pay=.3, dil=diller(.16, 3, 1.2, (0, 0, 1.1), 2 / S, eks=2, per=2, maske=lambda P, t: ss(.15, .5, P[:, 2])), boya=dict(akis=2, sik=(3, .9, 3.5, 0), yat=(0, .9, 0, 0), dil_boy=.13, katman=5, isi=-.02, boya=(1.1, .5, .5, .25), **KIRM))
    S2 = .8
    def oru(al, t):
        f = TP * t / S2; z0 = .95 + .06 * np.sin(f)
        for p, r, q in [((0, -1.25, .28), .78, .9), ((0, -1.75, .34), .55, .8), ((0, -.75, .12), .5, .9), ((0, -.1, 0), .42, 1.0), ((0, .3, -.02), .36, .95), ((0, .58, -.06), .27, 1.0)]: al.damga(np.array(p) + [0, 0, z0], r, q, .5, (0, -1, 1), 0, .85)
        ayna_top(al, (.13, .80, z0 + .06), .075, 1.95); ayna_top(al, (.26, .66, z0 + .13), .055, 1.9); ayna_top(al, (.08, .74, z0 + .2), .045, 1.8)
        cizgi(al, [(.12, .80, z0 - .14), (.17, 1.05, z0 - .30), (.08, 1.12, z0 - .58)], .085, .016, [1.0, 1.4], ayna=True)
        cizgi(al, [(.0, -.7, z0 + .86), (0, -1.2, z0 + 1.22), (0, -1.75, z0 + 1.05), (0, -2.1, z0 + .75)], .03, .03, 1.5); cizgi(al, [(.25, -1.0, z0 + .95), (.0, -1.25, z0 + 1.12), (.25, -1.55, z0 + .98)], .05, .05, 1.6, ayna=True)     # sırt damgası (kum saati)
        for i, (a, b) in enumerate([(.55, 2.05), (1.15, 1.75), (1.85, 1.85), (2.55, 2.5)]):                           # dört çift bacak: diz yüksek, sivri uç yerde, sırayla kalkar
            for s in (1, -1):
                k = np.clip(np.sin(f + i * np.pi / 2 + (0 if s > 0 else np.pi)), 0, 1); x, y = np.sin(a) * s, np.cos(a); cizgi(al, [(x * .32, .12 + y * .3, z0), (x * b * .42, .12 + y * b * .42, z0 + .75 + .15 * k), (x * b * .68, .12 + y * b * .68, z0 + .55 + .25 * k), (x * b * .9, .12 + y * b * .9, .5 + .3 * k), (x * b, .12 + y * b, .03 + .34 * k)], .15, .035, [1.0, .75, 1.0, 1.35], sert=1.)
                yol_damga(al, np.stack([x * b * .5 + 0 * np.linspace(0, 1, 6), .12 + y * b * .5 - .35 * np.linspace(0, 1, 6), z0 + .8 + .15 * k + .42 * np.linspace(0, 1, 6)], 1), .11 * (1 - np.linspace(0, 1, 6)) + .012, 1.1, (0, 0, 2), sert=.5)
        for i in range(9): q = np.linspace(0, 1, 8); a = -1.2 + .3 * i; yol_damga(al, np.stack([np.sin(a) * (.62 + .2 * q), -1.45 - .75 * q - .1 * np.cos(i * 2), z0 + .30 + np.cos(a) * .62 + .55 * q ** 1.3 * (1 + .25 * np.sin(f + i * 2))], 1), .17 * (1 - q) + .012, 1.1 - .5 * q, (0, -2, 1), sert=.3)
    T.parca('orumcek', 10, S2, ((-2.7, -3.1, -.05), (2.7, 2.5, 3.3)), .06, .038, oru, dongu=True, sogu=.5, adapt=.45, pay=.3, dil=diller(.16, 3, 1.2, (0, -.6, .9), 2 / S2, eks=2, per=2, maske=lambda P, t: ss(-1.0, -1.7, P[:, 1])), boya=dict(akis=0, eksen=(0, 0, -1), sik=(3, 1.2, -2, 0), yat=(0, .5, .6, 0), dil_boy=.12, katman=6, isi=-.02, boya=(1.1, .55, .5, .3), **KIRM))
    def iplik(al, t):
        S3 = .5; w = np.linspace(0, 1, 110); y = -7 * w; f = TP * t / S3
        for k in range(2): yol_damga(al, np.stack([.06 * np.cos(y * 5 + f + k * np.pi), y, .06 * np.sin(y * 5 + f + k * np.pi)], 1), .06, 1.3, (0, -4, 0), 0, 2)
    T.parca('iplik', 8, .5, ((-.35, -7.3, -.35), (.35, .3, .35)), .045, .035, iplik, dongu=True, sogu=.9, adapt=.4, pay=.15, boya=dict(akis=0, eksen=(0, 0, -1), sik=(5, .8, -5, 0), yat=(0, .2, .6, 0), dil_boy=.06, katman=4, boya=(1.0, .5, .5, .2), yol_boy=7., **KIRM))
    T.kor(.045, .34, ) ; AC = TP / 8
    def web(r, a): q = np.abs((a / AC + .5) % 1 - .5) * AC * np.maximum(r, .02); h = np.min([np.abs(r * (1 + .13 * np.sin(((a / AC) % 1) * np.pi)) - v / 5.6) for v in RD], 0); return np.minimum(q, h)
    T.iz(lambda x, y, r, a, g: ss(.075, .015, web(r, a) + .02 * (g(6, 4) - .5)) * ss(1, .93, r) + .30 * ss(1, .6, r), lambda x, y, r, a, g: ss(.022, .004, web(r, a)) * ss(1, .93, r) * .9, n=768)
    T.bitir()


if __name__ == '__main__': calistir(globals())
