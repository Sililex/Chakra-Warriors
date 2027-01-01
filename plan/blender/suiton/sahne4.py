"""Suiton grup 4 önizleme sahneleri: python sahne4.py [id...]  (Godot ekseni: y yukarı, -z ileri)"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import onizle_su as O
import importlib.util as _iu
_sp = _iu.spec_from_file_location('su_sahne1', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'sahne1.py')); _s1 = _iu.module_from_spec(_sp); _sp.loader.exec_module(_s1)
bakis, CIK = _s1.bakis, _s1.CIK


def s_suiton_daibakuryu():
    def sahne(t):
        L = [('yatak', t, (0, 0, 0), 1, 0, dict(isik=0))] if t < 1.1 else [('akis', (t - 1.1) % .6, (0, 0, 0), 1, 0, dict(isik=0)), ('girdap', (t - 1.1) % 1.0, (0, 0, -24), 1, 0, dict(isik=0))]
        if t < 1.1:
            for k in range(5): L.append(('lob', t % .4, ((k - 2) * 1.6, .8, -1 - 24 * t), 1, 0, dict(isik=0)))
        return L
    y = ((22, 9, -6), (0, 0, -14)); o = ((3, 4, 6), (0, 0, -8)); u = ((0, 26, -10), (0, 0, -16))
    return dict(ad='Suiton: Daibakuryū', sahne=sahne, anlar=[(.3, o), (.6, y), (1.0, y), (1.6, u), (2.0, y)], kaynak='_tmp/suiton/kaynak/suiton_daibakuryu.jpg', hedef=(0, 0, -16),
                notlar=['Koyu deniz suyu akıntısı ileri yayılır, beş kabaran dil; sonunda beyaz sarmal kollu girdap.'])


def s_suiton_amearare():
    M = (0, 0, -12)
    def sahne(t):
        L = []
        if t < .5: L.append(('firlat', t % .2, (0, 1.5 + 30 * t * .8, 0), 1, 0, dict(R=bakis((0, 1, 0)), isik=0)))
        if .45 <= t < 1.15: L.append(('patla', t - .45, (0, 14, -4), 1, 0, dict(isik=0)))
        if t >= 1.0:
            for k in range(6): L.append(('carp', (t - 1.0 + k * .06) % .35, (M[0] + np.cos(k * 2.4) * 4 * ((k * .618) % 1), 0, M[2] + np.sin(k * 2.4) * 4), 1, 0, dict(isik=0)))
        return L
    y = ((16, 6, 6), (0, 6, -6)); u = ((6, 3, -2), (0, 1, -12))
    return dict(ad='Suiton: Amearare', sahne=sahne, anlar=[(.2, y), (.5, y), (.8, y), (1.1, u), (1.4, u)], kaynak='_tmp/suiton/kaynak/suiton_amearare.jpg', hedef=(0, 0, -12),
                notlar=['Göğe fırlatılan su öbeği yuvarlak su toplarına bölünür, toplar hedefin üstüne dolu gibi yağar.'])


def s_suiton_suiben():
    def sahne(t):
        L = []
        if t < .35: L.append(('kirbac', t, (.3, 1.2, -.2), 1, 0, dict(isik=0)))
        if t >= .33: L.append(('sak', t - .33, (6.9, 1.2, -1.4), 1, 0, dict(isik=0)))
        return L
    y = ((2, 9, 6), (0, 1, -4)); o = ((-3, 3, 5), (0, 1.2, -3))
    return dict(ad='Suiton: Suiben', sahne=sahne, anlar=[(.08, o), (.15, y), (.22, o), (.3, y), (.45, y)], kaynak='_tmp/suiton/kaynak/suiton_suiben.jpg', hedef=(0, 0, -6),
                notlar=['Elden uzanan beyaz burgulu su ipi yay çizerek soldan sağa savrulur, ucu şaklar.'])


def s_suiton_takitsubo_no_jutsu():
    M = (0, 0, -8)
    def sahne(t):
        L = [('dok', min(t, 1.19), M, 1, 0, dict(isik=0))] if t < 1.2 else []
        if .15 <= t < 1.05: L.append(('patla', t - .15, M, 1, 0, dict(isik=0)))
        return L
    y = ((14, 5, 4), (0, 4, -8)); u = ((-6, 2, -18), (0, 3, -8))
    return dict(ad='Suiton: Takitsubo no Jutsu', sahne=sahne, anlar=[(.1, y), (.3, y), (.5, u), (.8, y), (1.1, y)], kaynak='_tmp/suiton/kaynak/suiton_takitsubo_no_jutsu.jpg', hedef=(0, 0, -8),
                notlar=['Hedefin 9,5 m üstünde açılan ağızdan bantlı beyaz şelale iner; dipte sivri beyaz köpük patlaması.'])


def s_suiton_suijinchu():
    M = (0, 0, -10)
    def sahne(t):
        L = [('kutle', t, (0, 0, 0), 1, 0, dict(isik=0))] if t < .6 else []
        if t >= .2: L.append(('fiskir', t - .2, M, 1, 0, dict(isik=0)))
        return L
    y = ((16, 5, -2), (0, 2, -6)); o = ((3, 3, 5), (0, 1.5, -5)); u = ((-6, 3, -18), (0, 2, -10))
    return dict(ad='Suiton: Suijinchū', sahne=sahne, anlar=[(.1, o), (.2, y), (.35, y), (.5, u), (.8, y)], kaynak='_tmp/suiton/kaynak/suiton_suijinchu.jpg', hedef=(0, 0, -10),
                notlar=['Soluk camgöbeği dev su kütlesi ileri boşalır, arka kenarı sivri dilli; hedefte yukarı fışkırır.'])


if __name__ == '__main__': O.calistir(globals(), CIK)
