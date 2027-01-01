"""Uzaklik alanindan kaya yuzeyi (numpy, surface nets): siginagin dis kayasi ve ic magarasi tek parca, dolu ve yirtiksiz cikar.
f(X, Y, Z) < 0 = kaya. Yuzey hava tarafina bakar. Golge (kose karanligi) ayni alandan olculur."""
import numpy as np

_p = np.random.RandomState(7).permutation(256); _p = np.concatenate([_p, _p, _p]); _g = np.random.RandomState(9).normal(size=(256, 3)); _g /= np.linalg.norm(_g, axis=1)[:, None]


def gur(x, y, z):   # perlin, ~-1..1
    x, y, z = np.broadcast_arrays(np.asarray(x, float), np.asarray(y, float), np.asarray(z, float)); i, j, k = (np.floor(q).astype(int) for q in (x, y, z)); a, b, c = x - i, y - j, z - k; s = lambda t: t * t * t * (t * (t * 6 - 15) + 10); u, v, w = s(a), s(b), s(c); r = 0.
    for di in (0, 1):
        for dj in (0, 1):
            for dk in (0, 1):
                g = _g[_p[_p[_p[(i + di) & 255] + ((j + dj) & 255)] + ((k + dk) & 255)]]
                r = r + (g[..., 0] * (a - di) + g[..., 1] * (b - dj) + g[..., 2] * (c - dk)) * (u if di else 1 - u) * (v if dj else 1 - v) * (w if dk else 1 - w)
    return r * 1.6


def birles(a, b, k):   # yumusak birlesim
    h = np.clip(.5 + .5 * (b - a) / k, 0, 1); return b * (1 - h) + a * h - k * h * (1 - h)


def cikar(a, b, k=.4): return -birles(a, -b, k)   # a'dan b'yi oy
def kutu(X, Y, Z, o, b, r=0.):
    q = [np.abs(p - c) - e + r for p, c, e in zip((X, Y, Z), o, b)]; return np.sqrt(sum(np.maximum(t, 0) ** 2 for t in q)) + np.minimum(np.maximum(np.maximum(q[0], q[1]), q[2]), 0) - r
def elips(X, Y, Z, o, r): n = np.sqrt(sum(((p - c) / e) ** 2 for p, c, e in zip((X, Y, Z), o, r))); return (n - 1) * min(r)
def cubuk(X, Y, Z, a, b, ra, rb):   # iki yaricapli kapsul
    a, b = np.array(a, float), np.array(b, float); d = b - a; t = np.clip(((X - a[0]) * d[0] + (Y - a[1]) * d[1] + (Z - a[2]) * d[2]) / (d @ d), 0, 1); return np.sqrt((X - a[0] - t * d[0]) ** 2 + (Y - a[1] - t * d[1]) ** 2 + (Z - a[2] - t * d[2]) ** 2) - ra - (rb - ra) * t


def ag(f, lo, hi, v):
    """-> kose (N,3), dortgen (M,4), yon (N,3), golge (N)"""
    ek = [np.arange(l, h + v, v) for l, h in zip(lo, hi)]; X, Y, Z = np.meshgrid(*ek, indexing='ij'); d = f(X, Y, Z); ic = d < 0; n = np.array(d.shape); say = np.zeros(n - 1); top = np.zeros((*(n - 1), 3))
    kose = [(a, b, c) for a in (0, 1) for b in (0, 1) for c in (0, 1)]; al = lambda A, k: A[k[0]:n[0] - 1 + k[0], k[1]:n[1] - 1 + k[1], k[2]:n[2] - 1 + k[2]]
    for p in kose:
        for e in range(3):
            if p[e]: continue
            q = tuple(1 if i == e else p[i] for i in range(3)); a, b = al(d, p), al(d, q); m = (a < 0) != (b < 0); t = np.where(m, a / np.where(m, a - b, 1), 0); say += m
            for i in range(3): top[..., i] += m * (p[i] + (t if i == e else 0))
    var = say > 0; no = np.full(n - 1, -1); no[var] = np.arange(var.sum()); V = (top[var] / say[var][:, None] + np.argwhere(var)) * v + np.array(lo); F = []
    for e in range(3):
        b, c = (e + 1) % 3, (e + 2) % 3; s0 = [slice(None)] * 3; s1 = [slice(None)] * 3; s0[e] = slice(0, -1); s1[e] = slice(1, None); g = ic[tuple(s0)] != ic[tuple(s1)]; I = np.argwhere(g); I = I[(I[:, b] > 0) & (I[:, c] > 0) & (I[:, b] < n[b] - 1) & (I[:, c] < n[c] - 1)]; yon = ic[tuple(s0)][tuple(I.T)]; Q = []
        for db, dc in ((1, 1), (0, 1), (0, 0), (1, 0)): J = I.copy(); J[:, b] -= db; J[:, c] -= dc; Q.append(no[tuple(J.T)])
        Q = np.stack(Q, 1); Q[~yon] = Q[~yon][:, ::-1]; F.append(Q)
    F = np.concatenate(F); F = F[(F >= 0).all(1)]; h = v * .5; N = np.stack([f(*(V + np.eye(3)[i] * h).T) - f(*(V - np.eye(3)[i] * h).T) for i in range(3)], 1); N /= np.linalg.norm(N, axis=1)[:, None] + 1e-9
    G = np.mean([np.clip(f(*(V + N * k).T) / k, 0, 1) for k in (.7, 1.6, 3.4)], 0); return V, F, N, G
