"""Grup 7 önizleme sahneleri (mühür ve hayalet)"""
import sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sahne1 import calistir
from sahne2 import donus
from sahne4 import V, sm
TP = 2 * np.pi; KZ = (1., .12, .05)


def s_katon_tenro():
    H = V(0, 0, -3)
    def sahne(t):
        L = [('#bant_%02d' % i, t, H + V(0, 1.22, 0), 1, 0, dict(isik=0, renk=(.42, .10, .2) if t < 2 else (2.4, .6, .08))) for i in range(8) if t > .1 + i * .07]
        if t < .55: L.append(('cicek', t, H + V(0, 1.25, .3), 1, 0, dict(hale=1.6, hale_yer=H + V(0, 1.25, .4), hale_guc=.5, hale_renk=KZ, isik=.6)))
        if t > 2: L += [('icyan', t, H, 1, 0, dict(hale=2.6, hale_yer=H + V(0, 1.2, 0), hale_guc=.3, isik=1))]
        return L
    k = ((2.2, 1.9, -.9), (0, 1.2, -3)); o = ((1.4, 2.2, 1.4), (0, 1.2, -3)); d = ((.5, 1.5, -1.2), (0, 1.15, -3))
    return dict(ad='Katon: Tenrō', sahne=sahne, anlar=[(.06, k), (.2, o), (1.2, d), (2.2, o), (2.5, k)], kaynak='refs/tenro/Tenrou1.png', hedef=(0, 0, -3), notlar=['Avuçtan sivri kızıl alev çiçeği, gövdeye sarılan çapraz damga bandı; ateşlenince hedef içten yanar.'])


def s_katon_goka_tenro():
    H = V(0, 0, -7); o_ = V(2.6, 5.2, 2.6)
    def sahne(t):
        if t < .45: return [('avuc', t, V(.3, 1.5, -.5), 1.4, 0, dict(hale=1.2, hale_guc=.5, hale_renk=KZ, isik=.5))]
        L = [('damga', t - .45, H + V(0, 3, 2.6), 1.5, 0, dict(hale=7, hale_guc=.3, hale_renk=KZ, isik=1.5))]
        L.append(('kefen', t, H, o_, 0, dict(hale=6, hale_yer=H + V(0, 2.6, 0), hale_guc=.2, hale_renk=KZ, isik=1))); return L
    c = ((1.3, 1.9, -2.0), (.3, 1.5, -.4)); o = ((3, 3.6, 7), (0, 2.8, -7)); y = ((12, 5, 1), (0, 2.8, -7))
    return dict(ad='Katon: Gōka Tenrō', sahne=sahne, anlar=[(.2, c), (.55, o), (.75, o), (1.1, y), (1.7, y)], kaynak=None, hedef=(0, 0, -7), notlar=['Tenrō\'nun büyüğü, ayrı anime karesi yok: avuçta kızıl girdap, temasta dev damga çemberi, dev hedefi saran kızıl kefen (burada 5 m\'lik hedef).'])


def s_katon_onidoro():
    R = np.random.RandomState(5); F = [(TP * i / 12 + R.uniform(-.2, .2), R.uniform(2, 3.6), R.uniform(.8, 3.4), R.uniform(0, TP)) for i in range(12)]; P = V(0, 0, -14)
    def sahne(t):
        L = []
        for i, (a, r, h, b) in enumerate(F):
            t0 = 1.35 + (i // 4) * .42; p = V(np.cos(a + t * .55) * r, h + .25 * np.sin(t * 2.4 + b), np.sin(a + t * .55) * r) * (.4 + .6 * sm(0, .7, t)); d = V(0, 0, -1)
            if t > t0:
                q = (t - t0) / .75; e = P + V((i % 4 - 1.5) * .9, 1, 0)
                if q > 1:
                    if q < 2.2 and i % 2 == 0: L.append(('sutun', (q - 1) * .75, e * V(1, 0, 1), 1, 0, dict(hale=4, hale_guc=.2, hale_renk=KZ, isik=1)))
                    continue
                m = p + V((i % 4 - 1.5) * 1.6, 1.8, -5); y = lambda q: p * (1 - q) ** 2 + m * 2 * q * (1 - q) + e * q * q; d = y(q + .02) - y(q - .02); d = d / np.linalg.norm(d); p = y(q)
            k = sm(.35, .85, t)
            L.append(('yuz', t + i * .13, p, (.55 + .5 * k) * sm(0, .4, t), 0, dict(R=donus(d), isi=k - 1, tohum=i / 12, hale=1.3, hale_guc=.10, hale_renk=KZ, isik=.15)))
        return L
    o = ((2, 3.2, 8.5), (0, 1.8, 0)); n = ((2.2, 2.6, -6.5), (0, 1.8, 0)); y = ((12, 5, -3), (0, 1.6, -8))
    return dict(ad='Katon: Onidōrō', sahne=sahne, anlar=[(.3, o), (1.2, n), (1.75, n), (2.0, y), (2.35, y)], kaynak=_oni(), hedef=tuple(P), notlar=['Saydam kızıl alevler çevrede süzülür, içlerinde boynuzsuz hayalet yüz belirir; yüzler havada asılı bekler, sürü hâlinde uçar.'])


def _oni():
    import glob; f = sorted(glob.glob('D:/Naruto 3D Game/refs/demon_lantern/*.png') + glob.glob('D:/Naruto 3D Game/refs/demon_lantern/*.jpg')); return f[-1].replace('D:/Naruto 3D Game/', '').replace('\\', '/') if f else None


def s_katon_karura():
    P = V(0, 0, -24)
    def sahne(t):
        if t < .4: return [('jet', t, V(0, 1.55, -.45), V(1, 1, .3 + 1.8 * t), 0, dict(hale=1.5, hale_guc=.3, hale_renk=KZ, isik=.6))]
        q = (t - .4) / 1.4
        if q < 1: g = .25 + .75 * sm(0, .25, t - .4); p = V(0, 2.0 + 1.4 * np.sin(q * 3.1), -2.5 - 20 * q); return [('kus', t, p, g, 0, dict(R=donus(V(.0, .12 * np.cos(q * 3.1), -1)), hale=6, hale_guc=.16, hale_renk=KZ, isik=1.5))]
        return [('patla', t - 1.8, P, 1, 0, dict(hale=11, hale_yer=P + V(0, 3.5, 0), hale_guc=.22, hale_renk=KZ, isik=2))]
    o = ((2.4, 4.4, 5), (0, 2.2, -6)); n = ((5.5, 4.6, -16.5), (0, 2.6, -8.5)); y = ((15, 5, -5), (0, 2.6, -12)); b = ((15, 7, -6), (0, 3.4, -24)); c = ((3, 2.4, 2), (0, 1.5, -1.5))
    return dict(ad='Katon: Karura', sahne=sahne, anlar=[(.3, c), (.75, o), (1.0, n), (2.0, b), (2.45, b)], kaynak='_tmp/katon/b/08_2.png', hedef=tuple(P), notlar=['Üç kızıl ışın birleşip dişli gagalı alev kuşuna döner; çarpınca iki dev kanat gibi açılan patlama.'])


def s_katon_hikakure():
    def sahne(t): return [('kapan', t, V(0, 0, 0), 1, 0, dict(hale=3, hale_yer=V(0, 1.2, 0), hale_guc=.25, isik=1))] if t < .8 else [('acil', t - .8, V(0, 0, 0), 1, 0, dict(hale=3, hale_yer=V(0, 1., 0), hale_guc=.25, isik=1))]
    o = ((1.4, 2.4, 5.4), (0, 1.2, 0)); y = ((4.6, 1.8, 3), (0, 1.2, 0))
    return dict(ad='Katon: Hikakure', sahne=sahne, anlar=[(.08, o), (.2, y), (.4, o), (.6, y), (1.0, o)], kaynak='refs/auto/katon_hikakure.png', hedef=None, notlar=['Sıcak hava kullanıcının çevresinde titrer, dipten iki ince hilal yükselir; serap durulunca kullanıcı görünmez olur.'])


if __name__ == '__main__': calistir(globals())
