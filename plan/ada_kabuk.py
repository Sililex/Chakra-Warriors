"""Kaplumbaga Ada kabugunun bicimi: model (plan/blender/ozel2/ada_govde.py) ile esya dikimi (plan/parseller/p10_hakikat_selalesi.py) AYNI formulu kullanir.
Model uzayi: x basa dogru, y yana, z yukari (deniz yuzu 0). Her levha basamakli bir yesil teras; levha aralarindaki oluklar patika."""
import numpy as np
A, B, KEN, DIS = 150., 112., .86, 1.10   # kabuk yari eksenleri, kenar levhalarinin basladigi ve bittigi elips orani
LEV = np.array([(-108, 0), (-55, 0), (0, 0), (55, 0), (106, 0), (-84, 62), (-29, 68), (29, 68), (84, 62), (-84, -62), (-29, -68), (29, -68), (84, -62)], float)
# patika: levha tepelerine cikan rampalar + oluk baglantilari (x, y); yukseklik iki uc arasinda duzgun artar
RAMPA = [((30, -123), (29, -93)), ((29, -93), (28, -68)), ((20, -56), (6, -42)), ((6, -42), (2, -22)), ((-20, -15), (-48, -8)), ((20, -15), (48, -8)), ((82, 4), (102, 1)), ((-82, 4), (-102, 1)), ((-52, -26), (-34, -52)), ((56, -26), (78, -46))]
DUZLUK = [(44, -70, 11.), (-55, 3, 9.), (106, 0, 7.), (-32, -72, 9.5)]   # han, tapinak, seyir tasi, konak yeri: duz avlu (x, y, yaricap)
HAVUZ = (0., -4., 10., 6.4)   # Kabuk Pinari'nin dokuldugu havuz: merkez x, y, yari eksenler; su dort basamaktan iner, onu -y'ye (iskeleye) bakar


def ss(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


def _h(i, j, s): n = np.sin(i * 127.1 + j * 311.7 + s * 74.7) * 43758.5453; return n - np.floor(n)


def gur(x, y, s=0):   # yumusak deger gurultusu 0..1
    i, j = np.floor(x), np.floor(y); u, v = x - i, y - j; u, v = u * u * (3 - 2 * u), v * v * (3 - 2 * v)
    return (_h(i, j, s) * (1 - u) + _h(i + 1, j, s) * u) * (1 - v) + (_h(i, j + 1, s) * (1 - u) + _h(i + 1, j + 1, s) * u) * v


def levha(x, y):
    """(levha no, levha kenarina uzaklik m, elips orani)"""
    x, y = np.asarray(x, float), np.asarray(y, float); f = np.sqrt((x / A) ** 2 + (y / B) ** 2)
    u, v = x + 7 * (gur(x / 21, y / 21, 1) - .5), y + 7 * (gur(x / 21, y / 21, 2) - .5)
    D = np.stack([(u - a) ** 2 + (v - b) ** 2 for a, b in LEV]); n = D.argmin(0); d1 = D.min(0); e = np.full(x.shape, 1e9)
    for k, c in enumerate(LEV): m = np.hypot(LEV[n, 0] - c[0], LEV[n, 1] - c[1]); e = np.where(n == k, e, np.minimum(e, (D[k] - d1) / (2 * np.maximum(m, 1))))
    r = np.hypot(x, y) / np.maximum(f, 1e-4); return n, np.minimum(e, (KEN - f) * r), f


def kenar_levha(x, y):   # 24 kenar levhasi: aradaki oluga uzaklik (m)
    a = np.arctan2(np.asarray(y, float) / B, np.asarray(x, float) / A) / (2 * np.pi) * 24; return np.abs(a - np.floor(a) - .5) * -1 + .5, np.floor(a)


def _ham(x, y):
    x, y = np.asarray(x, float), np.asarray(y, float); n, e, f = levha(x, y); d = 42 * np.maximum(1 - f * f, 0) ** .62
    e_ = e + 1.6 * (gur(x / 6, y / 6, 5) - .5); boy = .85 + .3 * _h(n * 1., n * 2., 9)
    T = (2.3 * ss(2.8, 4.2, e_) + 2.1 * ss(7.6, 9.2, e_) + 2.3 * ss(13.4, 15.2, e_)) * boy + 2.6 * ss(15, 34, e_) + .7 * (gur(x / 13, y / 13, 6) - .5)
    ic = d + T - .6 * ss(2.4, 0, e)
    k, _ = kenar_levha(x, y); w = k * 36.; o = ss(0, 2.6, w); t = np.clip((f - KEN) / (DIS - KEN), 0, 1)
    dis = 15.6 - 12.4 * t ** 1.7 + (2.6 * ss(.04, .14, t) + 1.3 * ss(.42, .5, t) * ss(1., .8, t)) * o - 1.2 * (1 - o)
    return np.where(f < KEN, ic, dis)


ISKELE = 1.   # ilk rampanin dibi: iskele tasinin ustu 2.6 m; rampa tasin altindan baslar, kabuk kenari (y=-121) 2.1 m kalir, basamak olmaz


def _uc():   # rampa uclari: ilki iskele hizasindan, 4 ve 5 zirve duzlugunden baslar
    dz = float(_ham(0., -4.)); H = {0: ISKELE, 4: dz, 5: dz}
    return [(np.array(a, float), np.array(b, float), H.get(i, float(_ham(*a))), dz if i == 3 else float(_ham(*b))) for i, (a, b) in enumerate(RAMPA)]


_U = None


def su_yolu(y): return 4.6 * np.sin((np.asarray(y, float) - 1) * .2)   # pinarin kivrilan yatagi: y -> x


def tepe(x, y):   # kabugun zirvesindeki kaya tepe: 0..1; uc ayri kaya kumesi, basamaklari birbirini tutmaz (dugun pastasi gibi halka olmasin)
    x, y = np.asarray(x, float), np.asarray(y, float); g = .30 * (gur(x / 17, y / 17, 41) - .5) + .16 * (gur(x / 7, y / 7, 43) - .5) + .06 * (gur(x / 2.8, y / 2.8, 44) - .5); en = np.zeros(np.broadcast(x, y).shape)
    for a, b, rx, ry, boy, kat, kay in ((1, 34, 33, 32, 1., 4, 0.), (-25, 38, 24, 21, .66, 3, .35), (26, 31, 22, 19, .46, 2, .2), (9, 55, 27, 20, .78, 3, .6)):
        c, s_ = np.cos(kay), np.sin(kay); u, v = (x - a) * c + (y - b) * s_, (y - b) * c - (x - a) * s_; r = np.hypot(u / rx, v / ry) + g
        k = np.clip((1 - r) / .80, 0, 1) * kat; f = np.floor(k); m = k - f; bas = .18 * (gur(x / 9 + a, y / 9, 46) - .5); en = np.maximum(en, np.minimum((f + .16 * m + .84 * ss(.42 + bas, .9 + bas * .5, m)) / kat, 1) * boy)
    return en


def KAB(x, y):
    """kabugun ust yuksekligi (m, deniz yuzunden)"""
    global _U; _U = _U or _uc(); x, y = np.asarray(x, float), np.asarray(y, float); h = _ham(x, y)
    def ramp(h, a, b, ha, hb, ek=False):   # ek: onceki rampanin devami, basinda yuvarlak ucu yok (birlesme yerinde basamak yapiyordu)
        d = b - a; ht = ((x - a[0]) * d[0] + (y - a[1]) * d[1]) / d.dot(d); t = np.clip(ht, 0, 1); u = np.hypot(x - a[0] - d[0] * t, y - a[1] - d[1] * t); return h + ((ha + (hb - ha) * t) - h) * ss(5.2, 2.8, u) * (ss(-.04, 0, ht) if ek else 1.)
    for i, q in enumerate(_U): h = h if i in (4, 5) else ramp(h, *q, i in (1, 3))
    for a, b, r in DUZLUK: h = h + (float(_ham(float(a), float(b))) - h) * ss(r + 5, r, np.hypot(x - a, y - b))
    dz = float(_ham(0., -4.)); a = np.hypot(np.maximum(np.abs(x) - 22, 0), np.maximum(np.abs(y + 6) - 13, 0)); h = h + (dz - h) * ss(9, 1, a); h = ramp(ramp(h, *_U[4]), *_U[5]); t = tepe(x, y); h = h + (dz + 21.5 - h) * t   # havuzun onundeki duzluk + tepe
    c = np.abs(x - su_yolu(y)); h = h - .75 * ss(4.4, 2.7, c) * ss(-1, 2, y) * ss(36, 32, y); e = np.hypot((x - HAVUZ[0]) / HAVUZ[2], (y - HAVUZ[1]) / HAVUZ[3]); return h - 1.15 * ss(1.06, .8, e) + .3 * ss(1.02, 1.12, e) * ss(1.34, 1.2, e)   # su yatagi, havuz ve kenar taslari


def yol(x, y):
    """en yakin rampaya uzaklik (m)"""
    x, y = np.asarray(x, float), np.asarray(y, float); m = np.full(x.shape, 1e9)
    for a, b in RAMPA: a, b = np.array(a, float), np.array(b, float); d = b - a; t = np.clip(((x - a[0]) * d[0] + (y - a[1]) * d[1]) / d.dot(d), 0, 1); m = np.minimum(m, np.hypot(x - a[0] - d[0] * t, y - a[1] - d[1] * t))
    return m
