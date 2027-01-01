"""Grup 1 önizleme sahneleri: python sahne1.py [id...]  (zaman ve yerler oyundaki akışla aynı)"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import onizle as O
CIK = os.path.join(O.K, 'Ekran görüntüleri', '2026-12-20_katon')
A = (0, 1.55, -.45)


def s_katon_endan():
    def sahne(t):
        L = []
        for k in range(3):
            u = t - k * .14; s = 1 - .15 * k; v = 30 * u; d = 11.5
            if 0 <= u and v < d: L.append(('soluk', u + k * .13, (0, 1.55, -.6 - v), s * min(1, .25 + u * 7), 0, dict(tohum=.2 + k * .3, hale=3.0 * s, hale_guc=.22, isik=.6)))
            w = u - d / 30
            if 0 <= w: L.append(('carpma', w, (0, 1.4, -12.4), s, 0, dict(tohum=.5 + k * .2, hale=4.5 * s, hale_guc=.4 * max(0, 1 - w / .5), isik=max(0, 1 - w / .7))))
        return L
    y = ((8.5, 2.6, -5.5), (0, 1.5, -6.5)); o = ((1.1, 2.5, 4.2), (0, 1.5, -8)); b = ((5.5, 2.2, -7.5), (0, 1.6, -11.5))
    return dict(ad='Katon: Endan', sahne=sahne, anlar=[(.12, y), (.26, o), (.34, y), (.45, b), (.62, b)], kaynak='_tmp/katon/b/03_0.png', hedef=(0, 0, -12.6), notlar=['Topu olmayan üç sert soluk: arkası ağza sivri, önü çatallı ve lime lime; çarpınca yassılıp açılır.'])


def s_katon_dai_endan():
    sahne = lambda t: [('yag', t + .40, A, 1, 0, dict(isik=0)), ('gol', t - .5, (0, 0, -12), 1, 0, dict(tohum=.6, isik=.7)), ('sel', t, A, 1, 0, dict(hale=7, hale_yer=(0, 2, -9), hale_guc=.25, isik=1.4))]
    y = ((19, 5.5, -7), (0, 1.8, -9.5)); o = ((1.3, 3.0, 5.0), (0, 1.5, -10)); b = ((9, 2.5, -17.5), (0, 2, -9))
    return dict(ad='Katon: Dai Endan', sahne=sahne, anlar=[(-.06, y), (.16, y), (.5, y), (.6, o), (.8, b), (1.35, y), (2.2, b)], kaynak='_tmp/katon/b/29_2.png', hedef=(0, 0, -19), notlar=['Koridoru dolduran ağır, yağlı alev sütunu; önü iri yuvarlak, altından yanan yağ damlar.'])


def s_katon_goen_no_jutsu():
    sahne = lambda t: [('perde', t, A, 1, 0, dict(hale=10, hale_yer=(0, 3, -9), hale_guc=.22, isik=1.5))]
    y = ((21, 6.5, -3), (0, 2.4, -8.5)); o = ((1.3, 3.0, 5.5), (0, 2.8, -10)); b = ((-12, 3.0, -24), (0, 2.4, -8))
    return dict(ad='Katon: Gōen no Jutsu', sahne=sahne, anlar=[(.2, y), (.45, o), (.75, y), (.95, b), (1.5, y)], kaynak='_tmp/katon/b/15_1.png', hedef=(0, 0, -16), notlar=['Dokuz alev kolu tepede açılır, perde gibi dökülür, yere değince birleşip akar.'])


def s_gamayu_endan():
    sahne = lambda t: [('yag', t + .40, (-4, 5, 2), 1, -.46, dict(isik=0)), ('yagsel', t + .12, (0, 0, -6), 1, 0, dict(isik=0))] + [('gol', t - .5 - .1 * k, (0, 0, -8 - 7 * k), 1, 0, dict(tohum=.2 + .3 * k, isik=.7)) for k in range(3)] + [('sel', t, (0, 1.55, -.45), 1, 0, dict(hale=9, hale_yer=(0, 2, -11), hale_guc=.22, isik=1.5))]
    y = ((20, 6.0, -5), (0, 1.6, -10.5)); o = ((1.6, 3.6, 6.0), (0, 1.3, -11)); b = ((10, 2.2, -23), (0, 1.8, -10))
    return dict(ad='Katon: Gamayu Endan', sahne=sahne, anlar=[(0.02, y), (.2, y), (.5, o), (.75, y), (1.0, b), (1.8, y), (2.6, y)], kaynak='_tmp/katon/b/23_2.png', hedef=(0, 0, -20), notlar=['Yağın üstünden koşan alçak sarı sel; kabaran önü hedefi yutar, sonunda yağ gölü yanar.'])


def calistir(g):
    for k, f in list(g.items()):
        if k.startswith('s_') and (len(sys.argv) < 2 or k[2:] in sys.argv[1:]):
            d = f(); p = O.sayfa(k[2:], d['ad'], d['sahne'], d['anlar'], None, os.path.join(CIK, 'b_%s.png' % k[2:]), d.get('hedef'), d.get('notlar', ()), kaynak=d.get('kaynak')); print(p.encode('ascii', 'ignore').decode())


if __name__ == '__main__': calistir(globals())
