"""Hacimden heykel: uzaklık alanı parçaları (yumuşak birleşim / oyma) → yüzey ağı. numpy yeter, Blender'da ve dışında çalışır."""
import numpy as np


def elips(P, c, r, don=None):
    q = P - np.array(c, float)
    if don is not None: q = q @ np.asarray(don, float)
    r = np.array(r, float); k0 = np.linalg.norm(q / r, axis=-1); k1 = np.linalg.norm(q / (r * r), axis=-1)
    return k0 * (k0 - 1.) / np.maximum(k1, 1e-6)


def cubuk(P, yol, R):
    """uç uca incelen çubuklar: yol noktaları, her noktada yarıçap"""
    d = np.full(P.shape[:-1], 1e9); yol = np.array(yol, float)
    for a, b, ra, rb in zip(yol[:-1], yol[1:], R[:-1], R[1:]):
        ab = b - a; t = np.clip(((P - a) @ ab) / (ab @ ab), 0, 1); d = np.minimum(d, np.linalg.norm(P - a - t[..., None] * ab, axis=-1) - (ra + (rb - ra) * t))
    return d


def ekle(a, b, k=.12):
    h = np.clip(.5 + .5 * (b - a) / k, 0, 1); return b + (a - b) * h - k * h * (1 - h)


def oy(a, b, k=.08):
    return -ekle(-a, b, k)


def don_z(a):
    c, s = np.cos(a), np.sin(a); return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.]])


def don_y(a):
    c, s = np.cos(a), np.sin(a); return np.array([[c, 0, s], [0, 1., 0], [-s, 0, c]])


def ag(f, alt, ust, adim):
    """surface nets"""
    eks = [np.arange(a, b + adim, adim) for a, b in zip(alt, ust)]; G = np.stack(np.meshgrid(*eks, indexing='ij'), -1); D = f(G); S = D < 0
    n = np.array(D.shape); K = [(i, j, k) for i in (0, 1) for j in (0, 1) for k in (0, 1)]
    c = np.stack([S[i:n[0] - 1 + i, j:n[1] - 1 + j, k:n[2] - 1 + k] for i, j, k in K], -1); ic = c.any(-1) & ~c.all(-1); idx = np.argwhere(ic)
    T = np.zeros((len(idx), 3)); W = np.zeros(len(idx)); no = -np.ones(ic.shape, int); no[ic] = np.arange(len(idx))
    for a in range(8):
        for e in range(3):
            if K[a][e]: continue
            b = list(K[a]); b[e] = 1; p = idx + K[a]; q = idx + b; da = D[tuple(p.T)]; db = D[tuple(q.T)]; m = (da < 0) != (db < 0); t = np.where(m, da / np.where(m, da - db, 1), 0)
            T += np.where(m[:, None], p + t[:, None] * (np.array(b) - K[a]), 0); W += m
    V = np.array(alt) + T / W[:, None] * adim; F = []
    for e in range(3):
        u, v = (e + 1) % 3, (e + 2) % 3; s0 = [slice(None)] * 3; s1 = [slice(None)] * 3; s0[e] = slice(0, -1); s1[e] = slice(1, None)
        d = S[tuple(s0)] != S[tuple(s1)]; p = np.argwhere(d); p = p[(p[:, u] > 0) & (p[:, v] > 0) & (p[:, u] < n[u] - 1) & (p[:, v] < n[v] - 1)]
        o = np.zeros((4, 3), int); o[1][u] = -1; o[2][u] = -1; o[2][v] = -1; o[3][v] = -1; q = np.stack([no[tuple((p + w).T)] for w in o], 1); ic_ = S[tuple(p.T)]
        q[~ic_] = q[~ic_][:, ::-1]; F.append(q)
    return V, np.vstack(F).tolist()
