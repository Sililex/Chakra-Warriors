"""Su asinmasi: yagmur suyunun topladigi alan kadar oyulan vadiler + yamac kaymasi (Braun-Willett akis gucu, ortuk cozum). numba ister."""
import numpy as np, heapq
from numba import njit


@njit(cache=True)
def akis(h, sabit):   # cukur doldurarak alicilar + isleme sirasi (priority-flood)
    n, m = h.shape; al = np.full(n * m, -1, np.int64); sira = np.empty(n * m, np.int64); gor = np.zeros(n * m, np.bool_); q = [(0., 0)]; q.pop(); c = 0
    for i in range(n):
        for j in range(m):
            if sabit[i, j]: heapq.heappush(q, (h[i, j], i * m + j)); gor[i * m + j] = True; al[i * m + j] = i * m + j
    while q:
        y, k = heapq.heappop(q); sira[c] = k; c += 1; i, j = k // m, k % m
        for di in (-1, 0, 1):
            for dj in (-1, 0, 1):
                a, b = i + di, j + dj
                if (di or dj) and 0 <= a < n and 0 <= b < m and not gor[a * m + b]: gor[a * m + b] = True; al[a * m + b] = k; heapq.heappush(q, (max(h[a, b], y + 1e-4), a * m + b))
    # en dik inis: doldurulmus siraya uyan komsular icinden
    yer = np.empty(n * m, np.int64)
    for s in range(c): yer[sira[s]] = s
    for s in range(c):
        k = sira[s]; i, j = k // m, k % m
        if al[k] == k: continue
        en = 0.; hd = al[k]
        for di in (-1, 0, 1):
            for dj in (-1, 0, 1):
                a, b = i + di, j + dj
                if (di or dj) and 0 <= a < n and 0 <= b < m and yer[a * m + b] < s:
                    e = (h[i, j] - h[a, b]) / (1.4142 if di and dj else 1.)
                    if e > en: en = e; hd = a * m + b
        al[k] = hd
    return al, sira


@njit(cache=True)
def oy(h, yuk, sabit, dx, K, mm, D, tal, adim, dt):
    n, m = h.shape; alan = np.zeros(n * m)
    for t in range(adim):
        for i in range(n):
            for j in range(m):
                if not sabit[i, j]: h[i, j] += yuk[i, j] * dt
        al, sira = akis(h, sabit); alan[:] = dx * dx
        for s in range(n * m - 1, -1, -1):
            k = sira[s]
            if al[k] != k: alan[al[k]] += alan[k]
        for s in range(n * m):
            k = sira[s]; r = al[k]
            if r == k: continue
            i, j = k // m, k % m; a, b = r // m, r % m; L = dx * (1.4142 if i != a and j != b else 1.); f = K * dt * alan[k] ** mm / L; y = (h[i, j] + f * h[a, b]) / (1 + f)
            if y < h[i, j]: h[i, j] = y
        for w in range(6):   # yamac: yayilma + sev acisini asan kayar
            g = h.copy()
            for i in range(1, n - 1):
                for j in range(1, m - 1):
                    if sabit[i, j]: continue
                    v = D * (g[i - 1, j] + g[i + 1, j] + g[i, j - 1] + g[i, j + 1] - 4 * g[i, j])
                    for a, b in ((i - 1, j), (i + 1, j), (i, j - 1), (i, j + 1)):
                        e = g[i, j] - g[a, b]; lim = tal[i, j] * dx
                        if e > lim: v -= .08 * (e - lim)
                        elif e < -lim: v += .08 * (-e - lim)
                    h[i, j] += v
    return h, alan.reshape(n, m)
