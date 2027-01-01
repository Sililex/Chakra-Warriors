"""Grup 8 önizleme sahneleri (küçükler)"""
import sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sahne1 import calistir
from sahne2 import donus
from sahne4 import V, sm
TP = 2 * np.pi


def s_katon_enshodan():
    A = V(0, 1.58, -.4); E = V(0, 1.1, -13)
    def sahne(t):
        L = []
        for k in range(4):
            q = (t - .2 - k * .1) / .75; M = V((k - 1.5) * 2.6, 6.2, -6); y = lambda q: A * (1 - q) ** 2 + M * 2 * q * (1 - q) + E * q * q
            if 0 < q < 1: d = y(q + .02) - y(q - .02); L.append(('top', t + k * .1, tuple(y(q)), 1.15, 0, dict(R=donus(list(d / np.linalg.norm(d))), tohum=k * .25, hale=1.6, hale_guc=.35, isik=.6)))
            elif 1 <= q < 1.8: L.append(('patla', (q - 1) * .75, tuple(E + V((k - 1.5) * .5, 0, 0)), .9, k, dict(tohum=k * .2, hale=2.6, hale_guc=.3, isik=.7)))
        return L
    y = ((9, 4.2, -4), (0, 2.8, -6)); n = ((3.4, 3.6, -1.6), (-.6, 3.4, -5)); b = ((4.5, 2.6, -8.5), (0, 1.2, -13)); o = ((1.6, 2.8, 3), (0, 2.4, -6))
    return dict(ad='Katon: Enshōdan', sahne=sahne, anlar=[(.5, o), (.62, n), (.7, y), (1.05, b), (1.2, b)], kaynak='refs/auto/katon_enshodan.png', hedef=tuple(E * V(1, 0, 1)), notlar=['Turuncu çatlaklarla bölünmüş akkor toplar yükselip tepeden dalar, hücre hücre dağılır.'])


def s_katon_enarare():
    P = V(0, 0, -10); R = np.random.RandomState(2); Y = [(i * .08 / 3., R.uniform(-4, 4), R.uniform(-4, 4), R.uniform(0, 1)) for i in range(66)]; d = V(.12, -1, -.35); d = d / np.linalg.norm(d)
    def sahne(t):
        L = []
        for t0, x, z, h in Y:
            q = (t - t0) / .24; e = P + V(x, .1, z)
            if 0 < q < 1: L.append(('ok', t + h, tuple(e - d * 11 * (1 - q * q)), 1.5, 0, dict(R=donus(list(d)), tohum=h, isik=.1)))
            elif 1 <= q < 3: L.append(('sacil', (q - 1) * .24, tuple(e), 1, h * 6, dict(tohum=h, isik=.15)))
        return L
    o = ((2, 3, 2), (0, 2.6, -10)); n = ((3.5, 1.4, -4), (0, 3.4, -10)); y = ((13, 4, -6), (0, 3.4, -10))
    return dict(ad="Katon: En'arare", sahne=sahne, anlar=[(.5, o), (.9, n), (1.1, y), (1.4, n), (1.6, o)], kaynak='refs/auto/katon_enarare.png', hedef=tuple(P), notlar=['Gökten ok biçimli, çengelli küçük alevler eğik yağar; saplandığı yerde kısa yassı sıçrama.'])


def s_katon_kibaku_enjin():
    P = V(0, 0, -11); T_ = [(r, i * TP / n + r) for r, n in ((1.3, 10), (2.1, 17), (2.9, 23), (3.7, 30)) for i in range(n)]
    def sahne(t):
        L = []
        for i, (r, a) in enumerate(T_):
            u = sm(0, 1, np.clip((t - i * .004) / .42, 0, 1)); s = V(.3, 1.2, -.4); e = P + V(np.cos(a) * r, .03, np.sin(a) * r); m = (s + e) / 2 + V(np.sin(i) * 1.5, 2.4, 0); p = s * (1 - u) ** 2 + m * 2 * u * (1 - u) + e * u * u
            if t < 1.1: w = 6 * (1 - u); c, z = np.cos(w), np.sin(w); L.append(('#etiket_00', t, tuple(p), 1, 0, dict(R=np.array([[np.cos(a + 1.57), 0, np.sin(a + 1.57)], [0, 1, 0], [-np.sin(a + 1.57), 0, np.cos(a + 1.57)]]) @ np.array([[1, 0, 0], [0, c, -z], [0, z, c]]), isik=0, renk=(.8, .74, .56))))
        for k in range(10):
            q = t - .85 - k * .03; a = k * TP / 10
            if 0 < q < .5: L.append(('pat', q, tuple(P + V(np.cos(a) * 3.3, 0, np.sin(a) * 3.3)), 1, k, dict(tohum=k * .1, isik=.4, hale=1.8, hale_guc=.15)))
        if t > 1.15: L.append(('sutun', t - 1.15, tuple(P), 1, 0, dict(hale=9, hale_yer=P + V(0, 3, 0), hale_guc=.2, isik=1.5)))
        return L
    k = ((2.5, 3.6, -4.5), (0, .4, -11)); o = ((2, 3.4, 7), (0, 4, -11)); y = ((17, 5, 0), (0, 4, -11))
    return dict(ad='Katon: Kibaku Enjin', sahne=sahne, anlar=[(.3, k), (.7, k), (1.05, o), (1.4, o), (2.1, y)], kaynak='refs/auto/katon_kibaku_enjin.png', hedef=tuple(P), notlar=['Seksen patlayıcı kâğıt yere halka halka dizilir, sırayla patlar; ortada isli kara dumanı yaran kor sütun yükselir.'])


def s_katon_tenka():
    H = V(0, 0, -5)
    def sahne(t): return ([('nokta', t, H + V(0, 1, .4), 1, 0, dict(hale=.9, hale_yer=H + V(0, 1, .4), hale_guc=.5, hale_renk=(.4, .6, 1.), isik=.2))] if t < .25 else []) + ([('alev', t - .12, H, 1, 0, dict(hale=2, hale_yer=H + V(0, 1, 0), hale_guc=.15, hale_renk=(.5, .5, 1.), isik=.5))] if .12 < t < 1.27 else [])
    k = ((1.6, 1.8, -1.8), (0, 1.2, -5)); o = ((1.2, 2.4, 1.2), (0, 1.2, -5))
    return dict(ad='Katon: Tenka', sahne=sahne, anlar=[(.1, k), (.3, k), (.55, k), (.75, o), (1.1, k)], kaynak=None, hedef=tuple(H), notlar=['Animede görseli yok, kendi yorumumuz: mermisiz tutuşma; gövdeye sarılan saydam, mavi köklü mum alevi.'])


if __name__ == '__main__': calistir(globals())
