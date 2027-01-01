"""Grup 4 önizleme sahneleri (alan ve duvar)"""
import sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import onizle as O
from sahne1 import calistir
from sahne2 import donus, ejder
V = lambda *a: np.array(a, float)
sm = lambda a, b, x: (lambda q: q * q * (3 - 2 * q))(min(1, max(0, (x - a) / (b - a))))


def s_katon_goka_mekkyaku():
    def sahne(t):
        k = min(1, t / 2.8); re = 6 + min(1, k * 1.25) * 59; w = 5 + 75 * min(1, k * 1.5); h = 4 + 22 * min(1, k * 1.7); z = -re
        L = [('dalga', t, V(0, 0, z), V(w / 40, h / 13, (w / 40 + h / 13) / 2), 0, dict(hale=w * .42, hale_yer=V(0, h * .45, z + 2), hale_guc=.22, isik=2.))]
        if t < 2.6: L.append(('nefes', t, V(0, 1.55, -.45), V(1 + k, 1 + k, (re - 3) / 10), 0, dict(isik=1.)))
        for i, d in enumerate((8, 17, 27, 38, 50)):
            for x in (-1, 0, 1):
                if re > d + 6: L.append(('deniz', t + i * .3 + x * .4, V(x * d * .5, 0, -d), 1.0 + d * .02, i + x, dict(tohum=(i * .3 + x * .2) % 1, isik=.5 if x == 0 else 0)))
        return L
    y = ((48, 15, 6), (0, 7, -24)); o = ((2.2, 3.2, 7), (0, 5.5, -14)); b = ((-20, 5, -46), (4, 8, -22)); u = ((34, 26, 24), (0, 5, -28))
    return dict(ad='Katon: Gōka Mekkyaku', sahne=sahne, anlar=[(.5, o), (1.05, y), (1.15, b), (1.5, o), (2.2, u)], kaynak='_tmp/katon/b/00_0.png', hedef=(0, 0, -44), notlar=['Kıyı dalgası gibi öne devrilen dev alev cephesi; içinden ucu burulan boynuzlar fışkırır, ardında yanan zemin kalır.'])


def s_katon_goka_messhitsu():
    sahne = lambda t: [('deniz', t, V(0, 0, 0), 1, 0, dict(hale=18, hale_yer=V(0, 2.5, -14), hale_guc=.2, isik=2.))]
    y = ((26, 14, 10), (0, 1, -13)); o = ((1.6, 3.2, 6), (0, 2, -10)); b = ((-9, 4, -31), (2, 2, -10)); u = ((2, 26, 8), (0, 0, -14))
    return dict(ad='Katon: Gōka Messhitsu', sahne=sahne, anlar=[(.3, o), (.6, y), (.85, u), (1.1, b), (1.7, y)], kaynak='_tmp/katon/b/16_1.png', hedef=(0, 0, -15), notlar=['Duvar değil taban: ağızdan yere vuran alev kök gibi dallanır, önü kabarır, arkası kızıl kora döner.'])


def s_katon_enryuheki():
    M = V(0, 0, -3); R = 5.2; yol = lambda s: M + V(np.sin(-s / R + 2.9) * R, 1.5 + .55 * np.sin(s * .55), np.cos(-s / R + 2.9) * R)
    def sahne(t):
        L = ejder(yol, t, 30, 1.15, 14, .4, .4, .8, 3) if t < 3.2 else []
        for i in range(6):
            a = -(i + .5) * np.pi / 3 + 2.9; t0 = (i + .5) * np.pi / 3 * R / 30
            if t > t0: g = sm(0, .25, t - t0); L.append(('duvar', t + i * .37, M, V(1, g, 1), a + np.pi, dict(tohum=.17 * i, isik=.5 if i % 2 else 0, hale=3.5, hale_yer=M + V(np.sin(a) * R, 1.5, np.cos(a) * R), hale_guc=.2)))
        return L
    y = ((12, 8.5, 6), (0, 1, -3)); b = ((9, 3.4, 5.5), (0, 1.6, -3)); k = ((4.4, 3.4, 5.8), (2.4, 1.5, 1.0)); u = ((1, 17, 5), (0, 0, -3))
    return dict(ad='Katon: Enryūheki', sahne=sahne, anlar=[(.45, y), (.62, y), (1.05, b), (1.5, u), (2.2, b)], kaynak='_tmp/katon/b/30_2.png', hedef=(0, 0, -5), notlar=['Yelpaze kulaklı yılan ejder çemberi çizer; geçtiği yerden dolgun alev duvarı yükselir.'])


def s_katon_kaenbu():
    def sahne(t):
        return [('tutus', t, V(0, 0, 0), 1, 0, dict(isik=.5))] if t < .5 else [('dans', t - .5, V(0, 0, 0), 1, (t - .5) * .8, dict(hale=6.5, hale_yer=V(0, 1.6, 0), hale_guc=.22, isik=1.2))]
    y = ((9.5, 4.2, 7), (0, 1.6, 0)); u = ((5, 10, 5), (0, 0, 0)); o = ((1.2, 2.8, 8), (0, 1.8, 0))
    return dict(ad='Katon: Kaenbu', sahne=sahne, anlar=[(.14, y), (.36, y), (.75, y), (1.2, o), (1.6, u)], kaynak='_tmp/katon/b/24_5.png', hedef=(0, 0, -4), notlar=['Önce ince kızıl gaz lifleri döner, içten tutuşur; beş boynuz gibi kıvrılan alev kolu çevrede dans eder.'])


def s_katon_bakufu_ranbu():
    R0 = 10.0; P = V(0, 0, -24); c1 = V(0, 9.1, -6); m = V(0, 1.6, -1.8)
    def sahne(t):
        L = []; DUZ = np.eye(3)
        def z(a): c, s = np.cos(a), np.sin(a); return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
        if t < 1: e = 1 - (1 - t) ** 2.2; L.append(('sarmal', t, m + (c1 - m) * sm(0, 1, t), .14 + .86 * e, 0, dict(R=z(-6.5 * t), hale=10 * e + 2, hale_guc=.2, isik=1.5)))
        elif t < 1.6: q = (t - 1) / .6; e = q * q * (3 - 2 * q); L.append(('sarmal', t, c1 + (P + V(0, 5.5, 2) - c1) * e, 1 + .15 * q, 0, dict(R=z(-6.5 * t), hale=13, hale_guc=.2, isik=2)))
        elif t < 1.9: q = (t - 1.6) / .3; L.append(('sarmal', t, P + V(0, 5.5 - 4 * q, 2 - 2 * q), 1.15 - .95 * q * q, 0, dict(R=donus(V(0, -.75 * q, -1 + .75 * q)) @ z(-10 * t), hale=10, hale_guc=.3, isik=2)))
        else: L += [('disk', t - 1.9, P, 1, 0, dict(isik=0)), ('yelpaze', t - 1.9, P, 1, 0, dict(hale=13, hale_yer=P + V(0, 4, 0), hale_guc=.3, isik=2)), ('yer', t, P, 1, 0, dict(isik=0))]
        return L
    y = ((30, 10, 4), (0, 6.5, -13)); o = ((2, 3.0, 9), (0, 7.5, -10)); b = ((12, 5, -4), (0, 5, -24))
    return dict(ad='Katon: Bakufū Ranbu', sahne=sahne, anlar=[(.7, o), (1.2, o), (1.5, y), (2.05, b), (2.9, b)], kaynak='_tmp/katon/b/09_5.png', hedef=(0, 0, -24), notlar=['Gökte galaksi gibi dönen alev sarmalı hedefe çöker, yerde tavus kuyruğu gibi dokuz uzun kol açar.'])


if __name__ == '__main__': calistir(globals())
