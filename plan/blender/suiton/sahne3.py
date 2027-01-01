"""Suiton grup 3 önizleme sahneleri: python sahne3.py [id...]  (Godot ekseni: y yukarı, -z ileri)"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import onizle_su as O
import importlib.util as _iu
_sp = _iu.spec_from_file_location('su_sahne1', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'sahne1.py')); _s1 = _iu.module_from_spec(_sp); _sp.loader.exec_module(_s1)
bakis, CIK = _s1.bakis, _s1.CIK


def s_suiton_suishoha():
    def sahne(t):
        L = []
        if t < .5: L.append(('dokum', t, (0, 1.5, -.2), 1, 0, dict(isik=0)))
        if t < 1.4: L.append(('girdap', t, (0, 0, 0), 1, 0, dict(isik=0)))
        return L
    y = ((16, 7, 12), (0, 1, 0)); o = ((2, 3, 5), (0, 1, -1)); u = ((0, 18, 10), (0, 0, 0))
    return dict(ad='Suiton: Suishōha', sahne=sahne, anlar=[(.2, o), (.45, y), (.7, y), (.9, u), (1.2, y)], kaynak='_tmp/suiton/kaynak/suiton_suishoha.jpg', hedef=(0, 0, -6),
                notlar=['Ağızdan yere dökülen su yapanın çevresinde yatay şeritler hâlinde döner; halkalar dışa açılıp yükselir.'])


def s_suiton_suihachi():
    M = (0, 0, -9)
    def sahne(t):
        if t < .7: return [('kalk', t, M, 1, 0, dict(isik=0))]
        if t < 2.7: return [('sik', (t - .7) % .5, M, 1, 0, dict(isik=0))]
        return [('birak', t - 2.7, M, 1, 0, dict(isik=0))]
    y = ((12, 5, -4), (0, 1.5, -9)); o = ((2, 3, 3), (0, 1.5, -8)); u = ((-4, 3, -18), (0, 1.5, -9))
    return dict(ad='Suiton: Suihachi', sahne=sahne, anlar=[(.25, y), (.5, o), (.8, y), (1.2, u), (2.9, y)], kaynak='_tmp/suiton/kaynak/suiton_suihachi.jpg', hedef=(0, 0, -9),
                notlar=['Hedefin dibinden koyu deniz suyu dalga eli yükselir; köpüklü parmaklar hedefin üstüne kapanıp sıkar.'])


def s_suiton_hahonryu():
    def sahne(t):
        L = []
        if t < .3: L.append(('avuc', t, (.3, 1.3, -.6), 1, 0, dict(isik=0)))
        if .25 <= t < .95: L.append(('burgu', (t - .25) % .25, (.3, 1.3, -.6 - 34 * (t - .25) * .6), 1, 0, dict(isik=0)))
        if t >= .95: L.append(('patla', t - .95, (.3, 1.3, -15), 1, 0, dict(isik=0)))
        return L
    y = ((10, 3, -4), (0, 1.3, -6)); o = ((1.6, 2, 2), (.3, 1.3, -1)); u = ((-3, 3, -21), (0, 1.3, -14))
    return dict(ad='Suiton: Hahonryū', sahne=sahne, anlar=[(.15, o), (.28, o), (.5, y), (.7, y), (1.1, u)], kaynak='_tmp/suiton/kaynak/suiton_hahonryu.jpg', hedef=(0, 0, -15),
                notlar=['Avuçta dönen küçük girdap burgulu akıntıya dönüşüp fırlar; çarpınca sarmal savrulan su.'])


def s_suiton_suidan_no_jutsu():
    def sahne(t):
        L = []
        if t < .2: L.append(('agiz', t, (0, 1.5, -.2), 1, 0, dict(isik=0)))
        if .05 <= t < .7: L.append(('sivri', (t - .05) % .25, (0, 1.5, -.2 - 30 * (t - .05) * .6 - 1), 1, 0, dict(isik=0)))
        if t >= .7: L.append(('tac', t - .7, (0, 0, -12), 1, 0, dict(isik=0)))
        return L
    y = ((10, 3, -3), (0, 1.4, -6)); o = ((1.6, 2.2, 2.5), (0, 1.5, -2)); u = ((4, 4, -6), (0, 0, -12))
    return dict(ad='Suiton: Suidan no Jutsu', sahne=sahne, anlar=[(.1, o), (.3, y), (.5, y), (.8, u), (1.0, u)], kaynak='_tmp/suiton/kaynak/suiton_suidan_no_jutsu.jpg', hedef=(0, 0, -12),
                notlar=['Ağızdan fışkıran, ucu kalın geriye incelen beyaz su sivrisi; vurduğu yerde sivri taçlı sıçrama.'])


def s_mizudeppo_no_jutsu():
    def sahne(t):
        L = []
        if t < .18: L.append(('parmak', t, (.3, 1.35, -.7), 1, 0, dict(isik=0)))
        if .15 <= t < .5: L.append(('tane', (t - .15) % .2, (.3, 1.35, -.7 - 40 * (t - .15) * .4), 1, 0, dict(isik=0)))
        if t >= .5: L.append(('sicra', t - .5, (.3, 1.35, -6.3), 1, 0, dict(isik=0)))
        return L
    o = ((1.2, 1.7, .8), (.3, 1.35, -1)); y = ((4, 2, -3), (.3, 1.35, -4)); u = ((2.5, 2.2, -4), (.3, 1.35, -6.3))
    return dict(ad='Mizudeppō no Jutsu', sahne=sahne, anlar=[(.08, o), (.17, o), (.3, y), (.55, u), (.75, u)], kaynak='_tmp/suiton/kaynak/mizudeppo_no_jutsu.jpg', hedef=(.3, 1.35, -6.3),
                notlar=['Parmak ucunda biriken tek berrak su tanesi ince kuyrukla fırlar; çarpınca küçük berrak sıçrama.'])


if __name__ == '__main__': O.calistir(globals(), CIK)
