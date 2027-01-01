"""Suiton grup 7 önizleme sahneleri: python sahne7.py [id...]  (Godot ekseni: y yukarı, -z ileri)"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import onizle_su as O
import importlib.util as _iu
_sp = _iu.spec_from_file_location('su_sahne1', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'sahne1.py')); _s1 = _iu.module_from_spec(_sp); _sp.loader.exec_module(_s1)
bakis, CIK = _s1.bakis, _s1.CIK


def s_mizuame_bakujo():
    def sahne(t):
        L = []
        if t < .25: L.append(('agiz', t, (0, 1.5, -.2), 1, 0, dict(isik=0)))
        if .25 <= t < .55: L.append(('top', (t - .25) % .5, (0, 1.4, -1 - 26 * (t - .25)), 1, 0, dict(isik=0)))
        if .55 <= t < .9: L.append(('sar', t - .55, (0, 0, -9), 1, 0, dict(isik=0)))
        if .9 <= t < 2.5: L.append(('sar_d', (t - .9) % 1.0, (0, 0, -9), 1, 0, dict(isik=0)))
        if t >= 2.5: L.append(('erime', t - 2.5, (0, 0, -9), 1, 0, dict(isik=0)))
        return L
    y = ((4, 1.6, -5), (0, 1.0, -9)); a = ((2.5, 1.5, -1.5), (0, 1.3, -4))
    return dict(ad='Mizuame Bakujō', sahne=sahne, anlar=[(.2, a), (.4, a), (.7, y), (1.5, y), (2.8, y)], kaynak='_tmp/suiton/kaynak/mizuame_bakujo.jpg', hedef=(0, 0, -9),
                notlar=['Ağızdan krem sarısı şurup, uçan topak; hedef ayaktan omuza kalın şurup halkalarıyla sarılır, sonra yere çöker.'])


def s_mizuame_teppo():
    def sahne(t):
        L = []
        if t < .3: L.append(('agiz', t, (0, 1.5, -.2), 1, 0, dict(isik=0)))
        if .3 <= t < .7: L.append(('top', (t - .3) % .4, (0, 1.4, -1 - 24 * (t - .3)), 1, 0, dict(isik=0)))
        if .7 <= t < 1.2: L.append(('sicra', t - .7, (0, 1.2, -10), 1, 0, dict(isik=0)))
        if 1.15 <= t: L.append(('kapla', (t - 1.15) % .9, (0, 0, -10), 1, 0, dict(isik=0)))
        if .7 <= t < 1.1: L.append(('gol', t - .7, (0, 0, -10), 1, 0, dict(isik=0)))
        if 1.1 <= t: L.append(('gol_d', (t - 1.1) % 1.2, (0, 0, -10), 1, 0, dict(isik=0)))
        return L
    y = ((5, 2, -6), (0, 1.0, -10)); a = ((3.5, 1.8, -3), (0, 1.4, -6))
    return dict(ad='Mizuame Teppō', sahne=sahne, anlar=[(.25, a), (.5, a), (.85, y), (1.4, y), (2.0, ((0, 4, -5), (0, .6, -10)))], kaynak='_tmp/suiton/kaynak/mizuame_teppo.jpg', hedef=(0, 0, -10),
                notlar=['Gri-beyaz ağır şurup kütlesi, boyuna beyaz şeritler; çarpınca sivri dişli sıçrama, hedefi delikli kütle kaplar, yerde loblu gölet.'])


def s_nensuikai():
    def sahne(t):
        L = []
        if t < .25: L.append(('topla', t, (0, 2.2, -.3), 1, 0, dict(isik=0)))
        if .25 <= t < .65: L.append(('disk', (t - .25) % .6, (0, 1.6, -1 - 20 * (t - .25)), 1, 0, dict(isik=0)))
        if .65 <= t < 1.0: L.append(('yapis', t - .65, (0, 0, -9), 1, 0, dict(isik=0)))
        if 1.0 <= t < 2.6: L.append(('yapis_d', (t - 1.0) % 1.2, (0, 0, -9), 1, 0, dict(isik=0)))
        if t >= 2.6: L.append(('ak', t - 2.6, (0, 0, -9), 1, 0, dict(isik=0)))
        return L
    y = ((4, 1.8, -5), (0, 1.0, -9)); a = ((3, 3, -1), (0, 1.8, -3))
    return dict(ad='Nensuikai', sahne=sahne, anlar=[(.2, a), (.45, a), (.8, y), (1.6, y), (2.9, y)], kaynak='_tmp/suiton/kaynak/nensuikai.jpg', hedef=(0, 0, -9),
                notlar=['Yarı saydam soluk gri yapışkan su merceği; hedefin boynundan aşağı çan gibi sarkıp kaplar, sonra yere akar.'])


def s_uramiame():
    def sahne(t):
        L = []
        if t < .8: L.append(('bulut_ac', t, (0, 16, -12), 1, 0, dict(isik=0)))
        else: L.append(('bulut', (t - .8) % 3., (0, 16, -12), 1, 0, dict(isik=0)))
        if .6 <= t < 1.8: L.append(('sel_dogus', t - .6, (0, 0, -12), 1, 0, dict(isik=0)))
        if t >= 1.8: L.append(('sel', (t - 1.8) % 1.6, (0, 0, -12), 1, 0, dict(isik=0)))
        if t >= 1.0:
            for i in range(6): L.append(('sicra', (t + i * .13) % .35, (-5 + 2 * i, .02, -9 - (i % 3)), 1, 0, dict(isik=0)))
        return L
    y = ((14, 5, 2), (0, 6, -12)); alt = ((2, 1.6, -6), (0, 12, -12)); u = ((0, 9, 0), (0, 0, -12))
    return dict(ad='Uramiame', sahne=sahne, anlar=[(.4, y), (1.2, y), (2.5, alt), (2.5, u), (3.0, y)], kaynak='_tmp/suiton/kaynak/uramiame.jpg', hedef=(0, 0, -12),
                notlar=['Gökte koyu kurşuni bulut, altında dönen sarmal; yerde açık camgöbeği su birikir, dallanan beyaz köpük çizgileri; damla taçları.', 'Yağmur oyunda tekniğin kendi damlasıyla yağar (önizlemede yok).'])


def s_sensatsu_suisho():
    rng = np.random.default_rng(3)
    D = [(lambda v: v / np.linalg.norm(v))(np.array([rng.uniform(-1, 1), rng.uniform(-.2, 1), rng.uniform(-1, 1)])) * rng.uniform(3.5, 5) for _ in range(60)]
    M = np.array([0, 1.0, -8])
    def sahne(t):
        L = []
        for i, d in enumerate(D):
            if t < .6: L.append(('igne', t, tuple(M + d), 1, 0, dict(isik=0, R=bakis(-d))))
            elif t < .75: L.append(('igne', t, tuple(M + d * (1 - ((t - .6) / .15) ** 2)), 1, 0, dict(isik=0, R=bakis(-d))))
        if t >= .75: L.append(('patla', t - .75, tuple(M), 1, 0, dict(isik=0)))
        return L
    y = ((9, 3, -2), (0, 1, -8)); a = ((1.5, 1.6, -5.5), (-1, 1.5, -9))
    return dict(ad='Sensatsu Suishō', sahne=sahne, anlar=[(.15, y), (.4, a), (.58, y), (.7, y), (.95, y)], kaynak='_tmp/suiton/kaynak/sensatsu_suisho.jpg', hedef=tuple(M),
                notlar=['Hedefin çevresinde 60 damla yoğuşup hedefe dönük ince su iğnesine uzar; hepsi merkeze saplanır, sivri kenarlı açık mavi patlama.'])


if __name__ == '__main__': O.calistir(globals(), CIK)
