"""Grup 2 önizleme sahneleri (ejderler)"""
import sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import onizle as O
from sahne1 import calistir


def donus(d):
    """modelin ilerisi (-Z) d yönüne"""
    d = np.array(d, float); d /= np.linalg.norm(d); x = np.cross(d, [0, 1, 0]); x /= np.linalg.norm(x) + 1e-9; u = np.cross(x, d); return np.stack([x, u, -d], 1)


def ejder(yol, t, v, s, L, tohum=.3, boyun_geri=.45, isik=1., hale=4.):
    """yol(u metre) -> nokta; baş t*v metrede"""
    U = t * v; p = yol(U); d = yol(U + .3) - yol(U - .3); d = d / np.linalg.norm(d)
    Y = np.array([yol(max(-.2 * (1 + i * .02), U - boyun_geri * s - i / 23 * min(L * s, max(.8, U)))) for i in range(24)]) / s
    g = min(1, .3 + t * 4)
    return [('boyun', t + 1, (0, 0, 0), s, 0, dict(yol=Y, tohum=tohum, isik=0)), ('kafa', t + 1, p, s * g, 0, dict(R=donus(d), tohum=tohum, hale=hale * s, hale_guc=.22, isik=isik))]


def s_katon_karyuu():
    S = 1.45
    yol = lambda u: np.array([1.5 * np.sin(u * .42) * min(1, u / 4), 1.9 + 2.3 * np.sin(min(u, 22) / 22 * 3.0) + .4 * np.sin(u * .55), -1.2 - u * .93])
    def sahne(t):
        if t < 1.5: return ejder(yol, t, 15, S, 16)
        return [('carpma', t - 1.5, (0, 0, -22), 1, 0, dict(hale=9, hale_yer=(0, 2.5, -22), hale_guc=.35, isik=1.5))]
    y = ((14, 5, -8), (0, 2.6, -10)); k = ((5.2, 4.8, -19.6), (0.6, 3.4, -14.6)); o = ((1.2, 2.6, 5), (0, 2.6, -8)); b = ((11, 4.5, -11), (0, 2.8, -22))
    return dict(ad='Katon: Karyū Endan', sahne=sahne, anlar=[(.45, o), (.9, y), (1.12, k), (1.85, b), (2.45, b)], kaynak='refs/auto/katon_karyuu.png' if os.path.exists(os.path.join(O.K, 'refs/auto/katon_karyuu.png')) else '_tmp/katon/b/25_3.png', hedef=(0, 0, -22), notlar=['Geyik boynuzlu, bıyıklı, uzun burunlu tek ejder; çarpınca hedefi sarıp göğe burulur.'])


def s_katon_goryuka_no_jutsu():
    S = 1.9
    def sahne(t):
        L = []
        for k in range(3):
            T0 = .18 * k; yan = (k - 1) * 3.2
            yol = lambda u, yan=yan: np.array([yan * np.sin(min(1, u / 24) * 2.6) * 1.1, 2.0 + 6.6 * np.sin(min(1, u / 25) * 2.95), -1.2 - u * .86])
            q = t - T0
            if q < 0: continue
            if q < 1.25: L += ejder(yol, q, 19, S, 10, .2 + .3 * k, .5, .9, 4)
            else: L.append(('carpma', q - 1.25, (yan * .5, 0, -22 + 1.2 * k), .9, 0, dict(hale=9, hale_guc=.35, isik=1.2, tohum=.3 * k)))
        return L
    y = ((21, 8, -9), (0, 4.0, -11)); o = ((1.5, 2.4, 6.5), (0, 4.4, -8)); k = ((6.5, 6.0, -17.8), (0.6, 6.2, -10.5)); b = ((14, 5, -8), (0, 3, -21))
    return dict(ad='Katon: Gōryūka no Jutsu', sahne=sahne, anlar=[(.55, o), (.75, y), (.82, k), (1.55, b), (2.0, b)], kaynak='_tmp/katon/b/gor_13.png', hedef=(0, 0, -22), notlar=['Üç dev ejder: gövde parlak alev, ejder-aslan yüzü, yelesi ve sarmalları üstüne koyu kızıl-kahve fırça çizgisiyle çizili; çizgiler baştan kuyruğa akar.'])


def s_katon_ryuen_hoka_no_jutsu():
    S = 1.15
    def sahne(t):
        L = []
        for k in range(5):
            q = t - .12 * k; yan = (k - 2) * 1.9
            yol = lambda u, yan=yan: np.array([yan * np.sin(min(1, u / 20) * 2.9) * 1.2, 1.7 + (3.2 + .6 * abs(yan)) * np.sin(min(1, u / 20) * 2.9), -.8 - u * .85])
            if q < 0: continue
            if q < .85:
                u = q * 23; d = yol(u + .2) - yol(u - .2); L.append(('kafa', t + k * .1, yol(u), S * min(1, .3 + q * 5), 0, dict(R=donus(d), tohum=.2 * k, hale=2.4 * S, hale_guc=.25, isik=.5)))
            else: L.append(('carpma', q - .85, (yan * .25, 1.2, -17.6 + .3 * k), 1, 0, dict(hale=4, hale_guc=.3, tohum=.2 * k, isik=.6)))
        return L
    y = ((13, 5, -7), (0, 3.2, -9)); o = ((1.2, 2.5, 5), (0, 3.0, -8)); k = ((4.2, 4.6, -15.5), (0, 4.3, -9.5)); b = ((8.5, 3.0, -12), (0, 1.8, -17.5))
    return dict(ad='Katon: Ryūen Hōka no Jutsu', sahne=sahne, anlar=[(.5, o), (.62, y), (.6, k), (.98, b), (1.25, b)], kaynak='_tmp/katon/b/02_2.png', hedef=(0, 0, -17.6), notlar=['Yuvarlak gözlü, üçgen dişli küçük ejder başları sürüsü; çarpınca yıldız gibi dağılır.'])


def s_katon_karyudan():
    A = np.array([0, 1.58, -.35]); B = np.array([0, 1.1, -16.4]); d = (B - A) / np.linalg.norm(B - A)
    def sahne(t):
        L = [('kok', t, tuple(A), .75, 0, dict(R=donus(list(d)), hale=.8, hale_guc=.2, isik=.3, hale_renk=(.3, .55, 1.)))] if t < 1.1 else []
        for k in range(5):
            q = t - .2 - .16 * k; v = 30
            if 0 < q and q * v < 15.5: L.append(('mermi', t + k * .07, tuple(A + d * q * v), (1, 1, min(1, q * v / 5.)), 0, dict(R=donus(list(d)), tohum=.2 * k, hale=1.2, hale_guc=.2, isik=.4)))
            elif 0 < q: L.append(('carpma', q - 15.5 / v, tuple(B), .9, k * 1.3, dict(tohum=.2 * k, hale=3.5, hale_guc=.25, isik=.6)))
        return L
    y = ((8.5, 2.6, -5.0), (0, 1.5, -7.5)); o = ((1.2, 2.2, 2.6), (0, 1.3, -6)); k = ((2.2, 1.8, -1.4), (0, 1.5, -1.2)); b = ((6.5, 2.8, -12.5), (0, 1.4, -16))
    return dict(ad='Katon: Karyūdan', sahne=sahne, anlar=[(.22, k), (.42, k), (.62, y), (.85, o), (1.0, b)], kaynak='_tmp/katon/b/31_3.png', hedef=(0, 0, -17), notlar=['Ağızdaki mavi-beyaz kökten art arda çıkan dümdüz, bıçak gibi ince alev hatları; çarpınca uzun kavisli şeritler açılır.'])


def s_katon_ryuka():
    def sahne(t):
        u = min(1, t / .42); a, b = np.array([0, 1.55, -.4]), np.array([0, 1.1, -15.]); f = lambda w: a + (b - a) * w + np.array([0, -1.2 * w * (1 - w) * .5, 0])
        L = []
        if t < .75: L.append(('kosu', t, (0, 0, 0), 1, 0, dict(yol=np.array([f(u * (1 - w * (1 - ss(t)))) for w in np.linspace(0, 1, 24)]), isik=.0)))
        if t >= .42: L.append(('cicek', t - .42, (0, 1.1, -15), 1, 0, dict(hale=6.5, hale_guc=.35, isik=1.4)))
        return L
    ss = lambda t: np.clip((t - .42) / .33, 0, .95)
    y = ((11, 3.6, -5), (0, 1.5, -8)); o = ((1.1, 2.4, 4.0), (0, 1.5, -8)); b = ((8.5, 4.2, -9), (0, 1.8, -15))
    return dict(ad='Katon: Ryūka no Jutsu', sahne=sahne, anlar=[(.18, o), (.33, y), (.55, y), (.75, b), (1.15, b)], kaynak='_tmp/katon/b/26_2.png', hedef=(0, 0, -15), notlar=['Alev gergin tel boyunca koşar, önü kalınlaşır; telin ucunda yedi yapraklı alev çiçeği açar.'])


if __name__ == '__main__': calistir(globals())
