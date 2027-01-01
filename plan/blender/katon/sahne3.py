"""Grup 3 önizleme sahneleri (çoklu mermiler)"""
import sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import onizle as O
from sahne1 import calistir
from sahne2 import donus
V = lambda *a: np.array(a, float)
DUZ = np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0]], float)     # modelin yukarısı ileri


def don_z(t, h=28):
    c, s = np.cos(t * h), np.sin(t * h); return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])


def s_katon_housenka():
    def sahne(t):
        L = []
        for k in range(5):
            a = np.radians(-24 + 12 * k); v = 22; T = .62; q = t; w = min(1, q / T); son = V(.5 * (k - 2) * .4, 1.2, -13.5)
            yol = lambda w: V(0, 1.55, -.6) + V(np.sin(a) * 13 * w * (1 - w) * 1.9, 1.1 * np.sin(np.pi * w) * (.5 + .3 * (k % 2)), 0) + (son - V(0, 1.55, -.6)) * w
            if w < 1:
                p = yol(w); d = yol(w + .02) - yol(w - .02); R = donus(d); L += [('tohum', t + .07 * k, p, .95 * min(1, .3 + q * 8), 0, dict(R=R, tohum=.2 * k, hale=1.8, hale_guc=.2, isik=.4)), ('yildiz', 0, p, 1, 0, dict(R=R @ don_z(t) @ np.eye(3), isik=0))]
            else: L.append(('carpma', q - T, son, 1, 0, dict(R=donus(yol(1) - yol(.95)), tohum=.2 * k, hale=2.6, hale_guc=.3, isik=.5)))
        return L
    y = ((10, 4, -5), (0, 1.7, -7)); o = ((1.1, 2.6, 4.2), (0, 1.5, -8)); k = ((2.6, 2.6, -8.6), (0.6, 1.9, -5.6)); b = ((5, 2.4, -10.5), (0, 1.3, -13.5))
    return dict(ad='Katon: Hōsenka no Jutsu', sahne=sahne, anlar=[(.22, o), (.36, y), (.3, k), (.72, b), (.9, b)], kaynak='refs/auto/katon_housenka.png', hedef=(0, 0, -13.5), notlar=['Yassı, uzun kuyruklu alev tohumları ayrı yaylarda açılıp hedefe kıvrılır; içinde dönen şuriken var.'])


def s_katon_hosenka_tsumabeni():
    def sahne(t):
        L = []
        for k in range(6):
            q = t - .07 * k; a = (k - 2.5) * .17
            if q < 0: continue
            d = V(np.sin(a), .06 + .05 * (k % 3), -np.cos(a)); p0 = V(0, 1.6, -.9); p = lambda s: p0 + d * 20 * s + V(0, -2 * s * s, 0); R = donus(d)
            if q < .45: L.append(('kanca', t + k * .1, p(q), 1.0 * min(1, .3 + q * 6), 0, dict(R=R, tohum=.15 * k, hale=1.9, hale_guc=.25, isik=.4)))
            else: L.append(('carpma', q - .45, p(.45), 1, 0, dict(tohum=.2 * k, hale=2.2, hale_guc=.3, isik=.4)))
            if q < .28: L.append(('yildiz', 0, p(q), 1.1, 0, dict(R=R @ don_z(t, 35), isik=0)))
            else:
                s = p(.28); h = V(0, 1.2, -15); w = (q - .28) * 38 / np.linalg.norm(h - s)
                if w < 1: e = V(d[0] * 4 * w * (1 - w), 0, 0); x = s + (h - s) * w + e; Q = donus(h - s); L += [('yildiz', 0, x, 1.1, 0, dict(R=Q @ don_z(t, 35), isik=0)), ('giysi', t, x, 1.1, 0, dict(R=Q, hale=1.2, hale_guc=.2, isik=.2))]
        return L
    y = ((9, 4, -5), (0, 1.7, -7)); o = ((1.1, 2.6, 4.2), (0, 1.5, -8)); k = ((1.8, 2.4, -8.6), (0.4, 1.7, -4.6)); b = ((7, 3.0, -9), (0, 1.4, -10.5))
    return dict(ad='Katon: Hōsenka Tsumabeni', sahne=sahne, anlar=[(.3, o), (.36, y), (.32, k), (.52, b), (.6, b)], kaynak='refs/auto/katon_hosenka_tsumabeni.png', hedef=(0, 0, -15), notlar=['Her şurikeni saran kanca alevler; şuriken sıyrılıp ince alev kuyruğuyla hedefe kıvrılır, kancalar havada çiçek gibi patlar.'])


def s_katon_goenka():
    def sahne(t):
        L = []
        for k in range(8):
            q = t - .08 * k; son = V((k - 3.5) * 2.3 + .4 * np.sin(k * 3), .05, -14 - 3.2 * np.cos(k * 2.3)); p0 = V((k - 3.5) * .13, 1.6, -.7); T = .55
            if q < 0: continue
            yol = lambda w: p0 + (son - p0) * w + V(0, 2.6 * np.sin(np.pi * w), 0)
            if q < T: L.append(('top', t + k * .1, yol(q / T), min(1, .3 + q * 5), 0, dict(R=donus(yol(q / T + .02) - yol(q / T - .02)), tohum=.13 * k, hale=2.8, hale_guc=.2, isik=.5)))
            else: L.append(('cicek', q - T, son, .9, k * .8, dict(tohum=.13 * k, hale=4, hale_guc=.25, hale_yer=son + V(0, 1.2, 0), isik=.5)))
        return L
    y = ((14, 5, -6), (0, 2, -9)); o = ((1.3, 2.8, 4.6), (0, 1.6, -9)); b = ((9, 4.6, -7.5), (0, 1.2, -14)); k = ((3.5, 3.6, -6.0), (-1.5, 1.4, -13))
    return dict(ad='Katon: Gōenka', sahne=sahne, anlar=[(.45, o), (.55, y), (.95, b), (1.05, k), (1.35, b)], kaynak='_tmp/katon/b/13_4.png', hedef=(0, 0, -14), notlar=['Sekiz iri top iner; yere değen kat kat açılan alev çiçeği olur (dört sıra yaprak).'])


def s_katon_homuranagase():
    R = np.random.RandomState(3); Q = [(V(R.uniform(-5, 5), 0, -14 + R.uniform(-5, 5)), V(R.uniform(-4, 4), 16, R.uniform(-4, 4))) for _ in range(9)]
    def sahne(t):
        L = []
        for k in range(3):
            if t < .4: p = V(0, 1.6, -.3) + (V((k - 1) * 1.6, 14, .8 * (k % 2)) - V(0, 1.6, -.3)) * (t / .4); L.append(('top', t + k * .1, p, .75, 0, dict(R=donus(V((k - 1) * 1.6, 12.4, .5)), tohum=.2 * k, hale=2, hale_guc=.2, isik=.4)))
        for k, (q, e) in enumerate(Q):
            u = t - .6 - .12 * k
            if u < 0: continue
            if u < .35: w = (u / .35) ** 2; L.append(('top', t + k * .1, q + e * (1 - w) + V(0, .5, 0), 1.15, 0, dict(R=donus(-e), tohum=.1 * k, hale=2.8, hale_guc=.22, isik=.5)))
            else: L.append(('carpma', u - .35, q, .95, k, dict(tohum=.1 * k, hale=4, hale_guc=.25, hale_yer=q + V(0, 1, 0), isik=.6)))
        return L
    y = ((17, 6, -5), (0, 3.6, -11)); o = ((1.4, 2.6, 5.5), (0, 5.2, -9)); k = ((1.6, 5.4, 4.4), (0, 4.6, -1)); b = ((9.5, 4.0, -6), (0, 1.8, -14))
    return dict(ad='Katon: Homuranagase', sahne=sahne, anlar=[(.16, k), (1.05, o), (1.25, y), (1.5, b), (1.8, b)], kaynak='refs/auto/katon_homuranagase.png', hedef=(0, 0, -14), notlar=['Loblu iri toplar göğe atılır, üç ateş teliyle geri yağar; yerde loblu halka patlamalar açar.'])


def s_katon_homura_ryusei():
    R = np.random.RandomState(5); G = V(0, 22, -9); Q = [(V(*(np.sqrt(R.rand()) * 9 * V(np.cos(a), 0, np.sin(a)))) + V(0, 0, -15), V(R.uniform(-2.5, 2.5), R.uniform(-1, 1), R.uniform(-2.5, 2.5))) for a in R.rand(12) * 6.28]
    def sahne(t):
        L = []
        if t < .33: p = V(0, 1.6, -.5) + (G - V(0, 1.6, -.5)) * (1 - (1 - t / .33) ** 2); L.append(('alev', t, p, .8, 0, dict(R=donus(G - V(0, 1.6, -.5)), isik=.6, hale=3, hale_guc=.2)))
        else: L.append(('gok', t - .33, G, 1.2, 0, dict(hale=12, hale_guc=.35, isik=.8)))
        for k, (q, e) in enumerate(Q):
            u = t - .35 - .115 * k; s = G + e; h = q + V(0, .5, 0)
            if u < 0: continue
            if u < .5: p = s + (h - s) * (u / .5) ** 2; M = donus(h - s); L += [('alev', t + .1 * k, p, 1, 0, dict(R=M, tohum=.1 * k, hale=3.2, hale_guc=.2, isik=.5)), ('kaya', 0, p, 1.1, 0, dict(R=M @ don_z(t, 4), isik=0))]
            else: L.append(('carpma', u - .5, q, .95, k, dict(tohum=.1 * k, hale=4.5, hale_guc=.25, hale_yer=q + V(0, 1, 0), isik=.6)))
        return L
    y = ((26, 9, 2), (0, 8.5, -12)); o = ((1.5, 2.2, 8), (0, 8.5, -10)); k = ((6, 5.5, -6), (0, 5.5, -13)); b = ((13, 6, -4), (0, 1.8, -15))
    return dict(ad='Katon: Homura Ryūsei', sahne=sahne, anlar=[(.75, o), (1.0, y), (1.12, k), (1.5, b), (1.9, b)], hedef=(0, 0, -15), notlar=['Ayrı anime kaynağı yok, yorum bana ait: gökte ateşten göz açılır, kor çatlaklı kayalar uzun alevle iner, krater halkası koşar.'])


if __name__ == '__main__': calistir(globals())
