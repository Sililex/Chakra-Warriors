"""Suiton grup 2 önizleme sahneleri: python sahne2.py [id...]  (Godot ekseni: y yukarı, -z ileri; zaman ve yerler oyundaki akışla aynı)"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import onizle_su as O
import importlib.util as _iu
_sp = _iu.spec_from_file_location('su_sahne1', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'sahne1.py')); _s1 = _iu.module_from_spec(_sp); _sp.loader.exec_module(_s1)
bakis, CIK = _s1.bakis, _s1.CIK


def s_suiton_suidanha():
    def sahne(t):
        L = []
        if t < .25: L.append(('agiz', t, (0, 1.5, -.2), 1, 0, dict(isik=0)))
        if t < .95:
            a = -.5 + 1.0 * min(1, t / .8); d = (np.sin(a) * -1, -.03, -np.cos(a)); R = bakis(d)
            L += [('jet', t, (0, 1.5, -.2), 1, 0, dict(R=R, isik=0)), ('uc', t, (0, 1.5, -.2), 1, 0, dict(R=R, isik=0))]
        return L
    y = ((16, 6, -6), (0, 1.5, -12)); o = ((1.2, 2.3, 3.5), (0, 1.4, -10)); u = ((-6, 3.5, -26), (0, 1.5, -16))
    return dict(ad='Suiton: Suidanha', sahne=sahne, anlar=[(.08, o), (.3, o), (.45, y), (.6, u), (.8, y)], kaynak='_tmp/suiton/kaynak/suiton_suidanha.jpg', hedef=(0, 0, -18),
                notlar=['Ağızdan iğne incesi basınçlı su jeti; uzak ucunda kopan köpük tutamları; jet yatay savrulup önündekini biçer.'])


def s_suiton_mizurappa():
    def sahne(t):
        L = []
        if t < 1.0:
            cz = -2 - 16 * t; L.append(('tepe', t, (0, 0, cz), 1, 0, dict(isik=0)))
            d = np.array([0, .6 - 1.5, cz + .8 + .2]); R = bakis(d); L.append(('boru', t, (0, 1.5, -.2), 1, 0, dict(R=R, isik=0)))
        return L
    y = ((14, 5, -2), (0, 1, -6)); o = ((1.5, 2.6, 4), (0, 1, -6)); u = ((-5, 4, -14), (0, 1, -6))
    return dict(ad='Suiton: Mizurappa', sahne=sahne, anlar=[(.15, o), (.3, y), (.36, u), (.5, y)], kaynak='_tmp/suiton/kaynak/suiton_mizurappa.jpg', hedef=(0, 0, -10),
                notlar=['Ağızdan çıkan, önde açılan, kenarı testere dişli parlak turkuaz su borazanı; yere vurduğu yerde sivri turkuaz taç.'])


def s_suiton_suigadan():
    M = np.array([0, 0, -12.])
    def sahne(t):
        L = []
        for k in range(6):
            a = k * np.pi * 2 / 6; q = M + [np.cos(a) * 3, 0, np.sin(a) * 3]; t0 = .2 + k * .03
            if t < t0 + .1: L.append(('kuyu', min(t, .34), tuple(q), 1, 0, dict(isik=0)))
            if t0 <= t < t0 + .25:
                g = M + [0, 1, 0]; d = g - q; u = (t - t0) / .25; p = q - d / np.linalg.norm(d) * .6 + (g - q + d / np.linalg.norm(d) * .6) * u ** 2
                L.append(('dis', t - t0, tuple(p), 1, 0, dict(R=bakis(d), isik=0)))
        if t >= .45: L.append(('cicek', t - .45, tuple(M + [0, 1, 0]), 1, 0, dict(isik=0)))
        return L
    y = ((10, 5, -4), (0, 1, -12)); o = ((4, 2, -6), (0, 1, -12))
    return dict(ad='Suiton: Suigadan', sahne=sahne, anlar=[(.15, o), (.3, y), (.38, o), (.5, y), (.7, o)], kaynak='_tmp/suiton/kaynak/suiton_suigadan.jpg', hedef=(0, 0, -12),
                notlar=['Hedefin çevresinde yerde dönen kuyular; her birinden burgulu sivri su dişi fırlar, ortada buluşunca su çiçeği.'])


def s_suiton_daikodan_no_jutsu():
    def sahne(t):
        L = []
        if t < .35: L.append(('rahim', t, (0, 1.5, 0), 1, 0, dict(isik=0)))
        if .3 <= t < 1.0: L += [(q, t, (0, 1.6, -2 - 20 * (t - .3)), 1, 0, dict(isik=0)) for q in ('kopek', 'dis')]
        if t >= 1.0: L.append(('isirma', t - 1.0, (0, 1.6, -16), 1, 0, dict(isik=0)))
        return L
    y = ((16, 5, -3), (0, 1.6, -8)); o = ((2, 3, 5), (0, 1.6, -6)); f = ((3, 2.5, -24), (0, 1.6, -10)); h = ((10, 4, -24), (0, 1.6, -16))
    return dict(ad='Suiton: Daikōdan', sahne=sahne, anlar=[(.2, o), (.45, f), (.55, ((13, 1.8, -10), (0, 1.6, -9))), (.7, ((8, 7, -6), (0, 1.6, -11))), (1.1, h), (1.4, h)], kaynak='_tmp/suiton/kaynak/suiton_daikodan_no_jutsu.jpg', hedef=(0, 0, -16),
                notlar=['Yumrukların önünde toplanan su, ağzı ardına kadar açık, sıra sıra dişli dev köpekbalığı olur; gövdesi arkada hız çizgili sel.'])


def s_suiton_bakusui_shoha():
    def sahne(t):
        L = []
        if t < 1.15: L.append(('selale', t, (0, 1.5, -.3), 1, 0, dict(isik=0)))
        if .1 <= t < 1.5: L.append(('dag', t - .1, (0, 0, -3.5), 1, 0, dict(isik=0)))
        if t >= .6: L.append(('deniz', t - .6, (0, 0, -7), 1, 0, dict(isik=0)))
        if t >= 1.6: L.append(('kabarma', (t - 1.6) % .9, (3, 0, -12), 1, 0, dict(isik=0)))
        return L
    y = ((22, 9, 4), (0, 1, -7)); o = ((2, 3.4, 5), (0, 1, -4)); u = ((0, 16, 14), (0, 0, -7))
    return dict(ad='Suiton: Bakusui Shōha', sahne=sahne, anlar=[(.2, o), (.45, y), (.8, y), (1.3, u), (2.0, y), (2.3, u)], kaynak='_tmp/suiton/kaynak/suiton_bakusui_shoha.jpg', hedef=(0, 0, -7),
                notlar=['Ağızdan öne-aşağı boşalan kalın sel; düştüğü yerde kabaran kubbe, kıyısı sivri köpük; çevreyi kaplayan ışınsal çizgili deniz.'])


if __name__ == '__main__': O.calistir(globals(), CIK)
