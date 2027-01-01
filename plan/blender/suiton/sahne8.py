"""Suiton grup 8 önizleme sahneleri: python sahne8.py [id...]  (Godot ekseni: y yukarı, -z ileri)"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import onizle_su as O
import importlib.util as _iu
_sp = _iu.spec_from_file_location('su_sahne1', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'sahne1.py')); _s1 = _iu.module_from_spec(_sp); _sp.loader.exec_module(_s1)
bakis, CIK = _s1.bakis, _s1.CIK


def s_mizufusen_no_jutsu():
    def sahne(t):
        L = []
        if t < .9:
            p = (0, 1.5 + .4 * t, -1 - 16 * t)
            L.append(('balon', t % .6, p, 1, 0, dict(isik=0)))
            L.append(('kabarcik', t % 1.2, p, 1, 0, dict(isik=0)))
        else: L.append(('patla', t - .9, (0, 0, -15.4), 1, 0, dict(isik=0)))
        return L
    y = ((5, 2.2, -4), (0, 1.6, -8)); a = ((2.2, 1.9, -2.5), (0, 1.7, -5))
    return dict(ad='Mizufūsen', sahne=sahne, anlar=[(.2, a), (.4, a), (.6, y), (1.05, ((7, 2.5, -11), (0, 1.5, -15.4))), (1.25, ((7, 2.5, -11), (0, 1.5, -15.4)))],
                kaynak='_tmp/suiton/kaynak/mizufusen_no_jutsu.jpg', hedef=(0, 0, -15.4),
                notlar=['Saydam, gökkuşağı kıyılı titreyen su balonu; ardında küçük kabarcıklar; çarpınca krem-bej sivri dişli patlama.'])


def s_kugutsu_suiton_yoame():
    def sahne(t):
        L = []
        if t < .5: L.append(('fiskin', t % .4, (0, 2 + 13 * t * .9, -.4 - 13 * t * .4), 1, 0, dict(isik=0, R=bakis(np.array([0, .9, -.4])))))
        if .5 <= t < 1.0: L.append(('tepe', t - .5, (0, 8.0, -3.0), 1, 0, dict(isik=0)))
        L.append(('tel', t % .5, (.3, 1.3, -.3), (1, 1, 9.5), 0, dict(isik=0, R=bakis(np.array([0, .62, -.78])))))
        if t >= .6:
            for i in range(5): L.append(('sicra', (t + i * .11) % .35, (-3 + 1.5 * i, .02, -9 - (i % 2)), 1, 0, dict(isik=0)))
        return L
    y = ((9, 3, -2), (0, 2, -7)); g = ((3, 2, 3), (0, 5, -4))
    return dict(ad='Yōame no Mai', sahne=sahne, anlar=[(.2, g), (.45, g), (.7, y), (1.0, ((3, 1.2, -6), (0, .3, -9.5))), (1.3, y)],
                kaynak='_tmp/suiton/kaynak/kugutsu_suiton_yoame.jpg', hedef=(0, 0, -9),
                notlar=['Beyaz sivri dişli su jeti göğe; gökte yıldız gibi dağılır; parmaklardan alana mavi çakra ipleri; düşen damlada sivri beyaz taç.', 'Keskin damla yağmuru oyunda tekniğin kendi damlasıyla (önizlemede yok).'])


def s_ame_kakure():
    def sahne(t):
        L = [('gol', t % 1.0, (0, 0, -3), 1, 0, dict(isik=0))]
        if t < .7: L.append(('cozul', t, (0, 0, -3), 1, 0, dict(isik=0)))
        elif 1.0 <= t < 1.5: L.append(('kurul', t - 1.0, (0, 0, -3), 1, 0, dict(isik=0)))
        return L
    y = ((3.5, 1.6, 0), (0, 1, -3))
    return dict(ad='Ame Kakure', sahne=sahne, anlar=[(.1, y), (.35, y), (.6, y), (1.2, y), (1.45, y)],
                kaynak='_tmp/suiton/kaynak/ame_kakure.jpg', hedef=(0, 0, -3),
                notlar=['Beden ince yağmur çizgilerine çözülüp yere akar; yerde soluk ıslak parıltı ve açılan halkalar; sonra çizgiler yukarı toplanır.', 'Dar yağmur sütunu oyunda tekniğin kendi damlasıyla (önizlemede yok).'])


def s_suiton_suigun_suima():
    def sahne(t):
        L = []
        for i, x in enumerate((-2.5, 2.5)):
            p = (x, 0, -5)
            if t < .35: L.append(('yuksel', t, p, 1, 0, dict(isik=0)))
            elif t < 1.3 or i == 1: L.append(('sutun', (t - .35) % 1.0, p, 1, 0, dict(isik=0)))
            elif t < 1.7: L.append(('vur', t - 1.3, p, 1, 0, dict(isik=0)))
            else: L.append(('cok', min(t - 1.7, .49), p, 1, 0, dict(isik=0)))
        return L
    y = ((8, 3, 1), (0, 2, -5))
    return dict(ad='Suigun Suima', sahne=sahne, anlar=[(.2, y), (.8, y), (1.45, y), (1.62, y), (1.9, y)],
                kaynak='_tmp/suiton/kaynak/suiton_suigun_suima.jpg', hedef=(0, 0, -8),
                notlar=['Camgöbeği-yeşil burgulu su sütunu, üstünde açık sarmal şerit; tepesi öne kıvrılıp iner, ucu taç gibi dağılır.'])


def s_ukojizai_no_jutsu():
    def sahne(t):
        L = []
        for i in range(7): L.append(('halka', (t + i * .13) % .45, (-3 + i, .02, -6 - (i % 3)), 1, 0, dict(isik=0)))
        if t < .25: L.append(('arayici', t % .3, (0, 1.2 + 8 * (1 - t / .25), -8), 1, 0, dict(isik=0, R=bakis(np.array([0, -1., 0]), (0, 0, 1)))))
        else: L.append(('dagil', min(t - .25, .34), (0, 1.2, -8), 1, 0, dict(isik=0)))
        return L
    y = ((4, 2, -3), (0, 1.2, -7))
    return dict(ad='Ukojizai', sahne=sahne, anlar=[(.1, y), (.2, y), (.32, y), (.45, y), (.55, ((1.5, 1.2, -5), (0, 1, -8)))],
                kaynak='_tmp/suiton/kaynak/ukojizai_no_jutsu.jpg', hedef=(0, 0, -8),
                notlar=['Yere düşen yağmur damlası ince halka açar; çakralı parlak damla hedefe iner, yıldız gibi dağılır.', 'Geniş ince gri yağmur oyunda tekniğin kendi damlasıyla.'])


if __name__ == '__main__': O.calistir(globals(), CIK)
