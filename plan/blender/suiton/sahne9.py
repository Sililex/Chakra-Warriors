"""Suiton grup 9 önizleme sahneleri: python sahne9.py [id...]  (Godot ekseni: y yukarı, -z ileri)"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import onizle_su as O
import importlib.util as _iu
_sp = _iu.spec_from_file_location('su_sahne1', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'sahne1.py')); _s1 = _iu.module_from_spec(_sp); _sp.loader.exec_module(_s1)
bakis, CIK = _s1.bakis, _s1.CIK


def s_kanchi_suikyu():
    def sahne(t):
        L = []
        if t < .6: L.append(('topla', t, (0, 0, 0), 1, 0, dict(isik=0)))
        if t >= .3: L.append(('kure', (t - .3) % 1.0, (.2, 1.75, -.45), 1.1, 0, dict(isik=0)))
        if t >= .6: L.append(('dalga', min(t - .6, 1.79), (0, .03, 0), 2, 0, dict(isik=0)))
        L.append(('isaret', t % .8, (0, .03, -6), 1, 0, dict(isik=0)))
        return L
    y = ((2.2, 1.9, 1.2), (.1, 1.4, -.6)); g = ((9, 6, 6), (0, 0, -3))
    return dict(ad='Kanchi Suikyū', sahne=sahne, anlar=[(.25, y), (.5, y), (.8, y), (1.3, g), (2.0, g)],
                kaynak='_tmp/suiton/kaynak/kanchi_suikyu.jpg', hedef=(0, 0, -6),
                notlar=['Saydam su küresi: alt yarısı koyu su, yüzünde bakana dönük iç içe beyaz halkalar.', 'Yerden sarmal iplikler avuca toplanır; yerde yayılan ince algı halkası; rakip ayağında halka.'])


def s_santoka():
    def sahne(t):
        L = []
        if t < .6: L.append(('kabarcik', t % .8, (0, 1.5, -1 - 14 * t), 1.4, 0, dict(isik=0)))
        else:
            L.append(('havuz', (t - .6) % 1.2, (0, .03, -9.4), 1.6, 0, dict(isik=0)))
            for i in range(3):
                a = i * 2.1
                if t - .7 - i * .3 > 0: L.append(('buhar', min(t - .7 - i * .3, .99), (np.cos(a), .05, -9.4 + np.sin(a)), 1, 0, dict(isik=0)))
        return L
    y = ((4, 2.2, -3), (0, 1.4, -7)); h = ((4, 3, -5), (0, .3, -9.4))
    return dict(ad='Santōka', sahne=sahne, anlar=[(.2, y), (.45, y), (.9, h), (1.3, h), (1.7, h)],
                kaynak='_tmp/suiton/kaynak/santoka.jpg', hedef=(0, 0, -9.4),
                notlar=['Saydam, gri konturlu, kıyısı yanardöner kabarcık kümesi.', 'Zeytin-kahve asit çamuru, dışa açılan kıvrık sırtlar; beyaz buhar kıvrımları.'])


if __name__ == '__main__': O.calistir(globals(), CIK)
