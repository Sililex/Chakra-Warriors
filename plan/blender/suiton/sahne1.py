"""Suiton grup 1 önizleme sahneleri: python sahne1.py [id...]  (Godot ekseni: y yukarı, -z ileri; zaman ve yerler oyundaki akışla aynı)"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import onizle_su as O
CIK = os.path.join(O.K, 'Ekran görüntüleri', '2026-12-21_elementler')


def bakis(f, ust=(0, 1, 0)):
    """model -Z ileri f yönüne baksın: dönme matrisi"""
    f = np.array(f, float); f /= np.linalg.norm(f); z = -f; x = np.cross(ust, z); x /= np.linalg.norm(x) + 1e-9; y = np.cross(z, x)
    return np.stack([x, y, z], 1)


def yol_ornek(P, s):
    """kırık çizgi P üzerinde baştan s metre"""
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; s = np.clip(s, 0, d[-1])
    return np.stack([np.interp(s, d, P[:, i]) for i in range(3)], -1), d[-1]


def s_suiton_suiryuudan():
    S = 1.6; Lw = 22.
    u = np.linspace(0, 1, 200)
    P = np.stack([4.5 * np.sin(u * np.pi * 1.4) * (1 - u), 2.6 + 9 * np.sin(np.pi * np.clip(u * 1.25, 0, 1)) ** .8 - 1.5 * u, -3.5 - 18 * u ** 1.15], 1)
    P = np.vstack([np.stack([0 * np.linspace(0, 1, 8), np.linspace(-1, 2.6, 8), np.full(8, -3.5)], 1), P])
    _, top = yol_ornek(P, 0)
    def sahne(t):
        L = [('kaynak', t, (0, 0, -3.5), 1, 0, dict(isik=0))]
        s = 26 * max(0, t - .15) ** 1.05 + 3
        if t > .15 and s < top:
            h, _ = yol_ornek(P, s); h2, _ = yol_ornek(P, s + .5); R = bakis(h2 - h)
            L += [('kafa', t, tuple(h), S, 0, dict(R=R, isik=0)), ('goz', t, tuple(h), S, 0, dict(R=R, isik=0))]
            yol = [yol_ornek(P, s - .6 - k / 23 * Lw)[0] for k in range(24)]
            L.append(('boyun', t, (0, 0, 0), S, 0, dict(yol=[tuple(q / S) for q in yol], isik=0)))
        tc = t - (top - 3) ** (1 / 1.05) / 26 - .15
        if tc > 0: L.append(('carpma', tc, (0, 0, -21.5), 1, 0, dict(isik=0)))
        return L
    y = ((22, 7, -6), (0, 5, -12)); o = ((2.5, 3.5, 6.5), (0, 5, -10)); b = ((-6, 9, -2), (0, 9, -9)); c = ((8, 6, -32), (0, 2, -20))
    return dict(ad='Suiton: Suiryūdan', sahne=sahne, anlar=[(.25, y), (.5, y), (.62, b), (.9, y), (1.5, c), (1.85, y)], kaynak='_tmp/suiton/kaynak/suiton_suiryuudan.jpg', hedef=(0, 0, -21.5),
                notlar=['Yerden kabaran sudan çıkan uzun ejder: soluk yeşilimsi mavi gövde, beyaz damarlar ve kontur, sarı göz, geriye yatık boynuz-yüzgeçler.'])


def s_suiton_suijinheki():
    def sahne(t):
        L = [('puskurme', t, (0, 1.5, -.35), 1, 0, dict(isik=0))]
        if .3 <= t < .85: L.append(('yuksel', t - .3, (0, 0, 0), 1, 0, dict(isik=0)))
        if .85 <= t < 3.2: L.append(('sed', t - .85, (0, 0, 0), 1, 0, dict(isik=0)))
        if t >= 3.2: L.append(('cokus', t - 3.2, (0, 0, 0), 1, 0, dict(isik=0)))
        return L
    y = ((13, 4, -9), (0, 2.5, 0)); o = ((1.5, 3.2, 6.5), (0, 2.5, -2)); d = ((0, 2.5, -14), (0, 2.6, 0))
    return dict(ad='Suiton: Suijinheki', sahne=sahne, anlar=[(.2, y), (.55, y), (1.4, y), (1.8, d), (2.4, o), (3.45, y)], kaynak='_tmp/suiton/kaynak/suiton_suijinheki.jpg', hedef=(0, 0, -9),
                notlar=['Ağızdan yere püskürtülen su yapanın çevresinde sed olur: açık mavi, tepesi kabarık köpük, gövdede yatay beyaz dalga çizgisi.'])


def s_suiton_suikoudan():
    def sahne(t):
        L = []
        if t < .45: L.append(('cikis', t, (0, 0, 0), 1, 0, dict(isik=0)))
        if .35 <= t < 1.4:
            z = -1 - 15 * (t - .35); L += [('balik', t, (0, 1.3, z), 1, 0, dict(isik=0)), ('goz', t, (0, 1.3, z), 1, 0, dict(isik=0))]
        if t >= 1.4: L.append(('carpma', t - 1.4, (0, 1.3, -16.8), 1, 0, dict(isik=0)))
        return L
    y = ((9, 3, -8), (0, 1.3, -9)); o = ((1.2, 2.6, 4.5), (0, 1.5, -8)); b = ((5, 1.6, -11), (0, 1.3, -7.5)); h = ((4, 3, -24), (0, 1.5, -16))
    return dict(ad='Suiton: Suikōdan', sahne=sahne, anlar=[(.5, o), (.8, b), (.9, ((7, 1.4, -10), (0, 1.3, -10))), (1.05, y), (1.2, ((3, 4.5, -12), (0, 1.3, -13.5))), (1.5, h)], kaynak='_tmp/suiton/kaynak/suiton_suikoudan.jpg', hedef=(0, 0, -17.5),
                notlar=['Yerden burulan su elde toplanıp saydam mavi köpekbalığı olur; dişli ağız, burnunda köpük; ısırınca suya çözülür.'])


def s_suiton_daibakufu_no_jutsu():
    def sahne(t):
        L = []
        if t < 1.6: L.append(('sutun', t, (0, 0, -14), 1, 0, dict(isik=0)))
        k = t - .8
        if 0 <= k < 1.0:
            L.append(('dalga', k, (0, 0, -(2 + 29 * k) - 3.2), 1, 0, dict(isik=0)))
        for j in range(4):
            a = .8 + (j * 7 + 4) / 29
            if a <= t < a + 2.6: L.append(('sel', t - a, (0, 0, -(4 + j * 7)), 1, 0, dict(isik=0)))
        return L
    y = ((30, 9, -8), (0, 5, -16)); o = ((1.5, 4, 7), (0, 4, -12)); b = ((-14, 5, -40), (0, 2, -18))
    return dict(ad='Suiton: Daibakufu no Jutsu', sahne=sahne, anlar=[(.3, y), (.7, o), (1.2, y), (1.3, o), (1.6, b), (2.4, y)], kaynak='_tmp/suiton/kaynak/suiton_daibakufu_no_jutsu.jpg', hedef=(0, 0, -24),
                notlar=['Önde yükselen dev koyu girdap öne devrilir, her şeyi yutan sel dalgası olur: lacivert gövde, beyaz teller, kabarık köpük.'])


def s_suiton_teppodama():
    def sahne(t):
        L = []
        if t < .3: L.append(('agiz', t, (0, 1.5, -.3), 1, 0, dict(isik=0)))
        if .12 <= t < 1.1: L.append(('top', t, (0, 1.6, -1.1 - 22 * (t - .12)), 1, 0, dict(isik=0)))
        if t >= 1.1: L.append(('carpma', t - 1.1, (0, 1.4, -22.6), 1, 0, dict(R=np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0.]]), isik=0)))
        return L
    y = ((10, 3, -9), (0, 1.6, -10)); o = ((1.1, 2.4, 4), (0, 1.5, -8)); h = ((6, 3, -30), (0, 1.5, -22))
    return dict(ad='Suiton: Teppōdama', sahne=sahne, anlar=[(.12, o), (.35, o), (.6, y), (1.0, y), (1.2, h), (1.5, h)], kaynak='_tmp/suiton/kaynak/suiton_teppodama.jpg', hedef=(0, 0, -23.5),
                notlar=['Ağızdan tükürülen iri tanecikli su topu; arkasında savrulan serpinti, çarpınca yıldız gibi tırtıklı sıçrama.'])


if __name__ == '__main__': O.calistir(globals(), CIK)
