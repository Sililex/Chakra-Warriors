"""Grup 6 önizleme sahneleri (patlama ve bulut)"""
import sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sahne1 import calistir
from sahne4 import V, sm
TP = 2 * np.pi


def s_katon_enshin_bakuha():
    P = V(0, 0, -11)
    def sahne(t): return [('fiskiye', t, P, sm(0, .5, t), 0, dict(hale=6, hale_yer=P, hale_guc=.2, isik=2))] if t < .7 else [('sutun', t - .7, P, 1, 0, dict(hale=12, hale_yer=P + V(0, 6, 0), hale_guc=.25, isik=2))] + [('#kaya_%02d' % (i % 8), t, P + V(np.cos(i * 2.4) * (1 + (2 + i % 3) * (t - .7)), max(.2, (9 + 1.1 * (i % 7)) * (t - .7) - 6 * (t - .7) ** 2), np.sin(i * 2.4) * (1 + (2 + i % 3) * (t - .7))), 1.0 + .25 * (i % 4), i * 1.3 + 3 * t, dict(isik=0, renk=(.42, .13, .05))) for i in range(18)]
    o = ((2, 3.2, 8), (0, 5, -11)); y = ((19, 6, 2), (0, 5, -11)); a = ((5, 2, -3), (0, 1, -11))
    return dict(ad='Katon: Enshin Bakuha', sahne=sahne, anlar=[(.5, a), (.8, o), (1.0, y), (1.25, o), (1.7, y)], kaynak='_tmp/katon/b/37_1.png', hedef=(0, 0, -11), notlar=['Yer çatlar, yarıklardan ince alev sızar; sonra 12 metrelik sütun kaya levhalarıyla fışkırıp tepede açılır.'])


def s_katon_suyaki():
    P = V(0, 0, -8); K = V(16, 0, -8)
    def sahne(t):
        g = sm(0, .3, t); L = [('ocak', t, P, V(1, g, 1), 0, dict(hale=5, hale_yer=P + V(0, 1.2, 0), hale_guc=.2, isik=1.5)), ('ic', t, K, V(4.4, 3.4, 4.4), 0, dict(isik=2)), ('yarik', t, K, V(4.6, 3.6, 4.6), 0, dict(hale=6, hale_yer=K + V(0, 2.6, 0), hale_guc=.15, isik=0))]
        L += [('#toprak_%02d' % i, t, P, V(3.0, 2.5 * g, 3.0), 0, dict(isik=0, renk=(.40, .16, .075))) for i in range(18)]
        return L + [('#dilim_%02d' % i, t, K, V(4.8, 3.6, 4.8), 0, dict(isik=0)) for i in range(16)]
    o = ((1.6, 3, 2.5), (0, 1, -8)); y = ((6, 4, -2.5), (0, 1.2, -8)); k = ((16, 4.5, 4.5), (16, 1.7, -8)); k2 = ((25, 8, -3), (16, 1.7, -8))
    return dict(ad='Katon: Suyaki', sahne=sahne, anlar=[(.2, o), (.8, y), (1.4, o), (1., k), (1.6, k2)], kaynak='refs/auto/katon_suyaki.png', hedef=(0, 0, -8), notlar=['Yerden pişmiş toprak dilimler kabarıp hedefin çevresinde yarım fırın kurar, içi yanar (ilk üç kare). Raiton kafesi varsa animedeki kil fırın kurulur (son iki kare).'])


def s_katon_hiuchi_yagura():
    P = V(0, 0, -11); E = V(.4, 1.3, -.5)
    def sahne(t):
        if t < .35: q = t / .35; p = E + (P - E) * q + V(0, 1.0 * np.sin(q * np.pi), 0); c, s = np.cos(t * 22), np.sin(t * 22); return [('#cakmak_00', t, p, 1, 0, dict(R=np.array([[1, 0, 0], [0, c, -s], [0, s, c]]), isik=0, renk=(.42, .44, .5)))]
        if t < 2.75: g = sm(.35, .7, t); return [('huni', t, P, V(.5 + .5 * g, g, .5 + .5 * g), 0, dict(hale=11, hale_yer=P + V(0, 6, 0), hale_guc=.22, isik=2)), ('halka', t, P, V(1, g, 1), 0, dict(isik=0))]
        return [('cokus', t - 2.75, P, 1, 0, dict(hale=8, hale_yer=P + V(0, 1.5, 0), hale_guc=.25, isik=2))]
    o = ((2, 3.2, 7), (0, 5.2, -11)); y = ((19, 6, 2), (0, 5.6, -11)); u = ((8, 9, -2), (0, 1, -11)); c = ((1.1, 1.75, -.2), (.2, 1.6, -3.2))
    return dict(ad='Katon: Hiuchi Yagura', sahne=sahne, anlar=[(.1, c), (.55, o), (1.2, y), (2.9, y), (3.15, u)], kaynak='_tmp/katon/b/36_4.png', hedef=(0, 0, -11), notlar=['Atılan çakmaktan huni doğar, çevresinde ak-sarı yaylar döner; sonunda çöküp halka gibi yayılır.'])


def s_sarutobi_haisekisho():
    M = V(0, 1.5, -.4)
    def sahne(t): return [('kul', t, M, 1, 0, dict(isik=0))] if t < 1.5 else ([('kul', t, M, .97, 0, dict(isik=0))] if t < 1.75 else []) + [('patla', t - 1.5, M, 1, 0, dict(hale=13, hale_yer=V(0, 3, -8), hale_guc=.3, isik=2))]
    o = ((2.6, 2.6, 4), (0, 1.8, -7)); y = ((19, 5, 1), (0, 2, -7))
    return dict(ad='Katon: Haisekishō', sahne=sahne, anlar=[(.35, y), (1.2, o), (1.62, y), (1.9, o), (2.45, y)], kaynak='_tmp/katon/b/05_4.png', hedef=(0, 0, -9), notlar=['Ağızdan kül kabarır; dişler çakınca aynı bulut önden arkaya tutuşup sarı alev kubbesine döner.'])


def s_katon_haijingakure_no_jutsu():
    sahne = lambda t: [('kul', t, V(0, 0, 0), 1, 0, dict(isik=.5))]
    o = ((2, 3.4, 9), (0, 1.6, 0)); y = ((9, 4, 6), (0, 1.4, 0)); u = ((1, 13, 3), (0, 0, 0))
    return dict(ad='Katon: Haijingakure', sahne=sahne, anlar=[(.2, y), (.6, o), (1.4, u), (2.6, y), (3.4, o)], kaynak='_tmp/katon/b/21_0.png', hedef=None, notlar=['İçi kor damarlı kül bulutu merkezden açılıp kullanıcıyı örter, kenarları közlenerek dağılır.'])


if __name__ == '__main__': calistir(globals())
