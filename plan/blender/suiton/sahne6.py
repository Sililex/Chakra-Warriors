"""Suiton grup 6 önizleme sahneleri: python sahne6.py [id...]  (Godot ekseni: y yukarı, -z ileri)"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import onizle_su as O
import importlib.util as _iu
_sp = _iu.spec_from_file_location('su_sahne1', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'sahne1.py')); _s1 = _iu.module_from_spec(_sp); _sp.loader.exec_module(_s1)
bakis, CIK = _s1.bakis, _s1.CIK


def s_suiton_senshokuko():
    def M(t): return (0, 0, -6 - 12.5 * max(0, t - .45))
    def sahne(t):
        if t < .45: return [('dogus', t, M(t), 1, 0, dict(isik=0))]
        if t < 2.85: return [('duvar', (t - .45) % .6, M(t), 1, 0, dict(isik=0)), ('sura', (t - .45) % .9, M(t), 1, 0, dict(isik=0))]
        return [('cok', t - 2.85, M(2.85), 1, 0, dict(isik=0))]
    y = ((24, 7, 0), (0, 3, -12)); o = ((4, 3.5, -40), (0, 3.5, -16)); u = ((18, 9, -30), (0, 3, -24)); c2 = ((20, 8, -26), (0, 2, -38))
    return dict(ad='Suiton: Senshokukō', sahne=sahne, anlar=[(.3, y), (.8, y), (1.3, o), (1.9, u), (3.2, c2)], kaynak='_tmp/suiton/kaynak/suiton_senshokuko.jpg', hedef=(0, 0, -20),
                notlar=['Koyu lacivert 30 m su duvarı, önünde zikzak beyaz köpük, tepesi yüzgeç sırası; önünden köpekbalıkları sıçrar, sonunda sele çöker.'])


def s_suiton_mizuame_nabara():
    def sahne(t):
        L = []
        if t < .35: L.append(('dok', t, (0, 0, 0), 1, 0, dict(isik=0)))
        if .3 <= t < .8: L.append(('gol', t - .3, (0, 0, -5), 1, 0, dict(isik=0)))
        if t >= .8: L.append(('gol_d', (t - .8) % 1.6, (0, 0, -5), 1, 0, dict(isik=0)))
        if 1.0 <= t < 1.7: L.append(('tel', t - 1.0, (1, .1, -4.5), 1, 0, dict(isik=0)))
        return L
    y = ((7, 3, 2), (0, .8, -3.5)); u = ((3, 7, -1), (0, 0, -5)); a = ((2.5, 1.0, -2.5), (1, .4, -4.5))
    return dict(ad='Suiton: Mizuame Nabara', sahne=sahne, anlar=[(.15, y), (.5, y), (1.0, u), (1.3, a), (1.45, a)], kaynak='_tmp/suiton/kaynak/suiton_mizuame_nabara.jpg', hedef=(0, 0, -5),
                notlar=['Ağızdan kalın şurup dökülür, yere bal rengi parlak örtü olup yayılır; basanın ayağına yapışan uzayıp kopan teller.'])


def s_suiro_no_jutsu():
    M = (0, 0, -6)
    def sahne(t):
        L = []
        if t < .3: L.append(('cik', t, M, 1, 0, dict(isik=0)))
        if .3 <= t < 2.0: L.append(('kure', (t - .3) % 1.0, (0, 1.3, -6), 1, 0, dict(isik=0)))
        if .6 <= t < 1.15: L.append(('nefes', t - .6, (0, 1.6, -6), 1, 0, dict(isik=0)))
        if 2.0 <= t: L.append(('cok', t - 2.0, M, 1, 0, dict(isik=0)))
        return L
    y = ((8, 2.5, -1), (0, 1.3, -6)); o = ((3, 2, -1), (0, 1.3, -6))
    return dict(ad='Suiton: Suirō no Jutsu', sahne=sahne, anlar=[(.15, y), (.28, y), (.8, o), (1.5, y), (2.3, y)], kaynak='_tmp/suiton/kaynak/suiro_no_jutsu.jpg', hedef=M,
                notlar=['Dipte beyaz su patlar, iki sarmal tel yükselip saydam küreye kapanır: kenarı koyu mavi, içinde dönen beyaz çizgiler; sonunda yere yığılır.'])


def s_suiton_tate_eboshi():
    def sahne(t):
        L = []
        if t < .45: L.append(('yuksel', t, (0, 0, -2), 1, 0, dict(isik=0)))
        if .45 <= t < 2.0: L.append(('kubbe', (t - .45) % 1.2, (0, 0, -2), 1, 0, dict(isik=0)))
        if 1.0 <= t < 1.35: L.append(('yut', t - 1.0, (1.5, 4, -7.2), 1, 0, dict(isik=0)))
        if t >= 2.0: L.append(('cok', t - 2.0, (0, 0, -2), 1, 0, dict(isik=0)))
        return L
    y = ((6, 5, -26), (0, 5, -2)); a = ((20, 6, -14), (0, 5, -2))
    return dict(ad='Suiton: Tate Eboshi', sahne=sahne, anlar=[(.2, y), (.4, y), (1.1, y), (1.6, a), (2.3, a)], kaynak='_tmp/suiton/kaynak/suiton_tate_eboshi.jpg', hedef=(0, 0, -10),
                notlar=['Sudan kalkan dev soluk gri-mavi yarı saydam kubbe: kenarda dışa bakan dikenler, tepede uzun sırt; yüzeyde beyaz kıvrık girdaplar.'])


if __name__ == '__main__': O.calistir(globals(), CIK)
