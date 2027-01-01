"""Kumul dokusu: ruzgar kum dilimlerini tasir, golgede birakir, sev kayar (Werner modeli). Tekrarlayan 1024x1024 doku, 5 m -> _tmp/sehir/kumul.npy (m)"""
import numpy as np, scipy.ndimage as nd
from numba import njit


@njit
def es(h, n, tur, atla, L, tohum):
    np.random.seed(tohum)
    for _ in range(tur * n * n):
        i = np.random.randint(n); j = np.random.randint(n)
        if h[i, j] <= 0: continue
        g = 0   # ruzgar +j yonunde; golgedeki kum kalkmaz
        for q in range(1, 25):
            if h[i, (j - q) % n] - h[i, j] > q * .53 * 1.5: g = 1; break
        if g: continue
        h[i, j] -= 1; a = i; b = j; dus(h, n, a, b, -1)
        while True:
            b = (b + L) % n; s = 0
            for q in range(1, 25):
                if h[a, (b - q) % n] - h[a, b] > q * .53 * 1.5: s = 1; break
            if s or np.random.random() < (.6 if h[a, b] > 0 else .4): break
        h[a, b] += 1; dus(h, n, a, b, 1)


@njit
def dus(h, n, i, j, y):   # sev acisi: komsu fark 2 dilimi asarsa kayar
    for _ in range(40):
        en = 2; bi = -1; bj = -1
        for q in range(4):
            a = (i + (-1, 1, 0, 0)[q]) % n; b = (j + (0, 0, -1, 1)[q]) % n; f = (h[i, j] - h[a, b]) * y
            if f > en: en = f; bi = a; bj = b
        if bi < 0: return
        h[i, j] -= y; h[bi, bj] += y; i = bi; j = bj


n = 1024; R = np.random.default_rng(3); h = R.integers(5, 9, (n, n)).astype(np.int64); es(h, n, 260, 1, 5, 7); u = h.astype(float); u = nd.gaussian_filter(u, 1.1, mode='wrap') * 1.25; u -= np.percentile(u, 2); np.save('D:/Naruto 3D Game/_tmp/sehir/kumul.npy', u.astype('f4')); gy, gx = np.gradient(u, 5.); print('kumul yuk', np.percentile(u, [5, 50, 95, 100]).round(1), 'egim', np.percentile(np.hypot(gx, gy), [50, 90, 99]).round(2))
from PIL import Image; Image.fromarray((np.clip(.75 + 1.4 * gx + .5 * gy, 0, 1.3)[..., None] * [195, 165, 115]).clip(0, 255).astype('u1')).save('D:/Naruto 3D Game/_tmp/sehir/kumul.png')
