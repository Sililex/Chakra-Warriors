"""Birden çok takımda işe yarayan gövde ölçümü ve kalıp yardımcıları (kesim değil: kesim her takımın kendi dosyasında)."""
import numpy as np
import kit as K, parca as P
from kit import ss, nrm
YS = (("l", 1.0), ("r", -1.0))


def kol_ek(T, s):
    """omuz, dirsek, bilek noktaları ve önkol / üst kol eksenleri"""
    o, d, b = T.b("kol_" + s), T.b("onkol_" + s), T.b("el_" + s); return o, d, b, nrm(d - o), nrm(b - d)


def kol_s(T, p, s):
    """kol boyunca konum: omuz 0, dirsek 0.22, bilek 0.47 (metre)"""
    o, d, b, a1, a2 = kol_ek(T, s); L1 = np.linalg.norm(d - o); u = (p - d) @ nrm(a1 + a2); return np.where(u < 0, L1 + (p - d) @ a1, L1 + (p - d) @ a2)


def kol_uzat(T, p, prof, wkol):
    """kol kumaşını boyuna uzatır (dinlenme biçimi): prof(s) = birikmiş fazlalık (m)"""
    r = p.copy()
    for s, g in YS:
        o, d, b, a1, a2 = kol_ek(T, s); q = kol_s(T, p, s); t = ss(0.17, 0.27, q)[:, None]; m = (p[:, 0] * g > 0) * wkol; r = r + (a1 * (1 - t) + a2 * t) * (prof(q) * m)[:, None]
    return r


def birikim(noktalar, n=200):
    """[(s, yoğunluk)] → birikmiş fazlalık işlevi"""
    x = np.linspace(noktalar[0][0], noktalar[-1][0], n); y = np.interp(x, *zip(*noktalar)); c = np.r_[0, np.cumsum((y[1:] + y[:-1]) / 2 * np.diff(x))]; return lambda s: np.interp(s, x, c)


def ayak_taban(T, s, pay=0.010, h=0.006, ust=0.016, alt=-0.008, burun=0.0):
    """ayağın kendi izinden kalın taban"""
    from scipy.spatial import cKDTree
    g = 1 if s == "l" else -1; v = T.v[(T.v[:, 1] < 0.045) & (T.v[:, 0] * g > 0)]; f = T.G.f; c = T.v[f].mean(1); c = c[(c[:, 1] < 0.045) & (c[:, 0] * g > 0)]; iz = np.concatenate([v, c])[:, [0, 2]]; t = cKDTree(iz); lo, hi = iz.min(0) - 0.03, iz.max(0) + 0.03
    def fk(p):
        d = t.query(p[:, [0, 2]])[0] - pay; y = np.maximum(p[:, 1] - ust, alt - p[:, 1]); return np.maximum(d, y) if False else np.where((d > 0) & (y > 0), np.hypot(np.maximum(d, 0), np.maximum(y, 0)), np.maximum(d, y))
    return K.sdf_ag(fk, (lo[0], alt - 0.02, lo[1]), (hi[0], ust + 0.02, hi[1]), h, 0.8, 3)


def cizme(T, s, pay, ust_y, h=0.0065, yum=1.3, pay_ust=None):
    """ayağı parmaklar birleşik saran ayakkabı gövdesi, ust_y'de açık"""
    g = 1 if s == "l" else -1; m = T.v[:, 1] < ust_y + 0.05; m &= T.v[:, 0] * g > 0; lo, hi = T.v[m].min(0) - 0.035, T.v[m].max(0) + 0.035
    def fk(p): d = T.Y.isaretli(p, 6)[0]; return d - (pay if pay_ust is None else pay + (pay_ust - pay) * ss(0.06, ust_y, p[:, 1]))
    v, f = K.sdf_ag(fk, (lo[0], -0.03, lo[2]), (hi[0], ust_y + 0.03, hi[2]), h, yum, 4); v[:, 1] = np.maximum(v[:, 1], -0.002); v, f = K.kes(v, f, ust_y - v[:, 1]); return K.en_buyuk(v, f)
