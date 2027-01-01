"""Grup 5 önizleme sahneleri (hortum, ip, kırbaç, ağ)"""
import sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sahne1 import calistir
from sahne4 import V, sm
TP = 2 * np.pi


def s_katon_goka_senpu():
    P = V(0, 0, -11)
    def sahne(t): g = sm(0, .35, t) * .85 + .15; b = 1 + .4 * sm(2.8, 3.2, t); return [('hortum', t, P, V(g * b, g, g * b), -t * 7, dict(hale=15, hale_yer=P + V(0, 7, 0), hale_guc=.2, isik=2))]
    o = ((2, 3.2, 8), (0, 6.5, -11)); y = ((24, 9, 4), (0, 7, -11)); a = ((6, 2.2, -2), (0, 6, -11)); u = ((8, 25, 0), (0, 3, -11))
    return dict(ad='Katon: Gōka Senpū', sahne=sahne, anlar=[(.18, o), (.8, o), (1.2, y), (1.7, a), (2.2, u)], kaynak='refs/auto/katon_goka_senpu.png', hedef=(0, 0, -11), notlar=['On beş metrelik huni: üç kalın alev kolu burularak açılır, tepede boynuz gibi savrulur, içinde kaya parçaları döner.'])


def s_katon_kaen_senpu():
    def sahne(t):
        if t < 1.5: g = sm(0, .35, t) * .85 + .15; return [('gul', t, V(0, 0, 0), g, -t * 4, dict(hale=7, hale_yer=V(0, 5, 0), hale_guc=.22, isik=1.5))]
        return [('patla', t - 1.5, V(0, 0, 0), 1, 0, dict(hale=6, hale_yer=V(0, 1, 0), hale_guc=.3, isik=1.5))]
    o = ((1.5, 3.4, 12), (0, 3.8, 0)); y = ((9, 3, 6.5), (0, 3.6, 0)); u = ((3, 14, 5), (0, 3, 0)); p = ((7, 4, 6), (0, 1, 0))
    return dict(ad='Katon: Kaen Senpū', sahne=sahne, anlar=[(.2, o), (.7, y), (1.1, u), (1.62, p), (1.85, p)], kaynak='refs/auto/katon_kaen_senpu.png', hedef=(0, 0, -4), notlar=['Yerde halka, kullanıcıyı saran ince sarmallar ve üstte gül goncası gibi dönen alev; sonunda fırıldak gibi açılır.'])


def s_katon_hobaku_en():
    E = V(.35, 1.35, -.4); H = V(0, 1.1, -8); M = V(0, 0, -8)
    def sahne(t):
        u = min(1, t / .22); w = np.linspace(0, 1, 24); L = []
        if t < 2: p = E + (H + V(.8, 0, .2) - E) * (w * u)[:, None]; p[:, 1] += .55 * np.sin(w * np.pi * 2 + t * 9) * np.sin(w * np.pi); p[:, 0] += .4 * np.cos(w * 7 + t * 7) * np.sin(w * np.pi); L.append(('ip', t, (0, 0, 0), 1, 0, dict(yol=p, isik=.4)))
        if .2 < t < 2: g = sm(.2, .42, t); L.append(('sargi', t, M, V(1.5 - .5 * g, .2 + .8 * g, 1.5 - .5 * g), (1 - g) * 4, dict(hale=2.4, hale_yer=M + V(0, 1, 0), hale_guc=.3, isik=1)))
        if t >= 2: L.append(('kop', t - 2, M, 1, 0, dict(hale=3, hale_yer=M + V(0, 1, 0), hale_guc=.3, isik=1)))
        return L
    o = ((1.6, 2.4, 3.2), (0, 1.1, -6)); y = ((6.5, 2.4, -3), (0, 1, -4.6)); k = ((2.6, 1.9, -5.4), (0, 1.0, -8))
    return dict(ad='Katon: Hōbaku-en', sahne=sahne, anlar=[(.14, y), (.5, o), (.9, y), (1.3, k), (2.12, k)], kaynak='refs/auto/katon_hobaku_en.png', hedef=(0, 0, -8), notlar=['Elden uzanan altın sarısı alev ipi hedefe dolanıp sıkar, sonunda kopup savrulur.'])


def s_katon_enben():
    def yol(u):
        sw = -1.1 + 2.2 * sm(.1, .75, u); s = np.linspace(0, 1, 24); a = sw - s * .75 * np.sin(u * np.pi); r = 13 * s * np.array([sm(0, .25, u + x * .05) * (1 - sm(.82, 1, u) * x) for x in s])
        return V(0, 1.3, -.5) + np.stack([np.sin(a) * r, np.sin(s * 6 + u * 12) * .45 * s - .6 * s, -np.cos(a) * r], 1)
    def sahne(t):
        L = [('kirbac', t, (0, 0, 0), 1, 0, dict(yol=yol(min(1, t / .7)), isik=.5))]
        if .40 < t < .8: L.append(('sak', t - .40, V(0, 1.1, -9), 1.2, 0, dict(hale=3, hale_yer=V(0, 1.1, -9), hale_guc=.35, isik=1)))
        return L
    o = ((1.4, 3.6, 5), (0, 1, -6)); y = ((13, 6, 2), (0, 1, -6)); k = ((4.5, 2.6, -4), (0, 1, -8))
    return dict(ad='Katon: Enben', sahne=sahne, anlar=[(.2, o), (.32, y), (.42, o), (.46, k), (.55, y)], kaynak=None, hedef=(0, 0, -9), notlar=['Ayrı anime kaynağı yok, yorum bana ait: sapta kalın, ucu yılan dili gibi çatallı alev kırbacı; değdiği yerde hilal biçimli şaklama açar.'])


def s_katon_beni_jigumo():
    P = V(0, 0, -6); E = V(.35, 1.3, -.4)
    def sahne(t):
        L = []
        if t < .6: u = min(1, t / .2); w = np.linspace(0, 1, 24) * u; p = E + (P + V(0, .1, 0) - E) * w[:, None]; p[:, 1] += np.sin(w * np.pi); L.append(('iplik', t, (0, 0, 0), 1, 0, dict(yol=p, isik=.3)))
        if t > .2: g = sm(.2, .6, t); L.append(('ag', t, P, V(.05 + .95 * g, .3 + .7 * g, .05 + .95 * g), 0, dict(hale=7, hale_yer=P + V(0, .6, 0), hale_guc=.16, isik=1)))
        if t > .35: g = sm(.35, .7, t); L.append(('orumcek', t, P, .05 + .95 * g, 0, dict(hale=3.6, hale_yer=P + V(0, 1.2, 0), hale_guc=.16, isik=.5)))
        return L
    o = ((1.6, 4.2, 4), (0, .6, -5)); y = ((9, 5, 0), (0, .3, -6)); u = ((0, 13, -3), (0, 0, -6)); k = ((2.9, 2.0, -10.4), (0, 1.0, -6.2))
    return dict(ad='Katon: Beni Jigumo', sahne=sahne, anlar=[(.36, y), (.9, o), (1.3, u), (1.6, k), (2.2, y)], kaynak='refs/auto/katon_beni_jigumo.png', hedef=(0, 0, -6), notlar=['Kızıl alevden yer ağı açılır, kenarında alevler dizilir, ortasında ateşten örümcek durur.'])


if __name__ == '__main__': calistir(globals())
