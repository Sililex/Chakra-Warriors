"""Kaplumbaga Ada govdesi: kabuk (plan/ada_kabuk.py), bas, boyun, yuzgecler ve kuyruk uzaklik alanindan orgulenir -> _tmp/ada/govde.npz
Kullanim: python plan/blender/ozel2/ada_govde.py    sonra blender ... ada.py"""
import sys, os, numpy as np
sys.path.insert(0, 'D:/Naruto 3D Game/plan'); from ada_kabuk import *
CIK = 'D:/Naruto 3D Game/_tmp/ada/govde.npz'


def ag(F, o, h):
    """uzaklik alani (icerisi eksi) -> dortgen yuzey (yuzey aglari)"""
    s = F < 0; c = np.zeros([n - 1 for n in F.shape], np.int8)
    K = [(a, b, d) for a in (0, 1) for b in (0, 1) for d in (0, 1)]; sl = lambda k: tuple(slice(k[i], F.shape[i] - 1 + k[i]) for i in range(3))
    for k in K: c += s[sl(k)]
    I = np.argwhere((c > 0) & (c < 8)); P = np.zeros((len(I), 3)); N = np.zeros(len(I))
    for a in K:
        for ax in range(3):
            if a[ax]: continue
            b = list(a); b[ax] = 1; f0, f1 = F[tuple((I + a).T)], F[tuple((I + b).T)]; m = (f0 < 0) != (f1 < 0); t = np.where(m, f0 / np.where(m, f0 - f1, 1), 0); q = np.array(a, float)[None] + np.eye(3)[ax][None] * t[:, None]; P[m] += q[m]; N[m] += 1
    V = (I + P / N[:, None]) * h + np.array(o); no = np.full(c.shape, -1, np.int32); no[tuple(I.T)] = np.arange(len(I)); Q = []
    for ax in range(3):
        u, v = (ax + 1) % 3, (ax + 2) % 3; a = [slice(1, -1)] * 3; a[ax] = slice(0, -1); b = list(a); b[ax] = slice(1, None); m = np.argwhere(s[tuple(a)] != s[tuple(b)]); off = np.ones(3, int); off[ax] = 0; m = m + off
        if not len(m): continue
        eu, ev = np.eye(3, dtype=int)[u], np.eye(3, dtype=int)[v]; q = np.stack([no[tuple((m - eu - ev).T)], no[tuple((m - ev).T)], no[tuple(m.T)], no[tuple((m - eu).T)]], 1); ters = ~s[tuple(m.T)]; q[ters] = q[ters][:, ::-1]; Q.append(q)
    return V, np.vstack(Q)


def izg(a, b, h): return np.meshgrid(*[np.arange(a[i], b[i] + h, h, dtype=np.float32) for i in range(3)], indexing='ij')


def el(X, Y, Z, c, r): return (np.sqrt(((X - c[0]) / r[0]) ** 2 + ((Y - c[1]) / r[1]) ** 2 + ((Z - c[2]) / r[2]) ** 2) - 1) * min(r)


def bir(a, b, k): q = np.clip(.5 + .5 * (b - a) / k, 0, 1); return b * (1 - q) + a * q - k * q * (1 - q)


def cik(a, b, k): return -bir(-a, b, k)   # a eksi b


def kap(X, Y, Z, a, b, ra, rb, ez=1.):
    a, b = np.array(a, float), np.array(b, float); d = b - a; t = np.clip(((X - a[0]) * d[0] + (Y - a[1]) * d[1] + (Z - a[2]) * d[2]) / d.dot(d), 0, 1); return np.sqrt((X - a[0] - d[0] * t) ** 2 + (Y - a[1] - d[1] * t) ** 2 + ((Z - a[2] - d[2] * t) / ez) ** 2) - (ra + (rb - ra) * t)


def pul(x, y, b, s=0):
    """hucre deseni: pul kenarina uzaklik 0..1"""
    i, j = np.floor(x / b), np.floor(y / b); d1 = np.full(x.shape, 9.); d2 = d1.copy()
    for a in (-1, 0, 1):
        for c in (-1, 0, 1): p = i + a; q = j + c; u = (p + .5 + .62 * (H_(p, q, s) - .5)) - x / b; v = (q + .5 + .62 * (H_(p, q, s + 3) - .5)) - y / b; d = np.sqrt(u * u + v * v); m = d < d1; d2 = np.where(m, d1, np.minimum(d2, d)); d1 = np.where(m, d, d1)
    return np.clip(d2 - d1, 0, 1)


def H_(i, j, s): n = np.sin(i * 127.1 + j * 311.7 + s * 74.7) * 43758.5453; return n - np.floor(n)


def kabuk():
    h = 1.; X, Y, Z = izg((-168, -126, -14), (168, 126, 78), h); x, y = X[:, :, 0].astype(float), Y[:, :, 0].astype(float); H = KAB(x, y); f = np.sqrt((x / A) ** 2 + (y / B) ** 2); k, _ = kenar_levha(x, y); r = np.hypot(x, y) / np.maximum(f, 1e-3)
    dis = DIS - .028 * ss(3.2, 0, k * 36); u = 2.2 - 16 * np.clip((dis - f) / .085, 0, 1) ** .7   # alt yuz: kenardan ice dogru denize iner
    H = np.where(f < dis, H, 0); g = np.maximum(Z - H[:, :, None], u[:, :, None] - Z); g = np.maximum(g, ((f - dis) * r)[:, :, None]); return ag(g.astype(np.float32), (-168, -126, -14), h)


def bas():
    h = .55; o = (128, -27, -13); X, Y, Z = izg(o, (238, 27, 37), h); W = np.abs(Y); E = lambda c, r: el(X, W, Z, c, r)
    kr = E((200, 0, 17), (22, 14.6, 12.4)); kr = bir(kr, E((215, 0, 14.6), (15.5, 9.4, 8.2)), 5.); kr = bir(kr, E((228, 0, 12.4), (5.6, 4.2, 5.2)), 4.); kr = bir(kr, E((231.6, 0, 8.4), (2.3, 2.3, 4.2)), 2.4)   # kafatasi, burun, gaga
    kr = bir(kr, E((194, 11, 13), (12, 7.5, 9)), 4.)   # yanak kasi
    al = bir(E((207, 0, 6), (20, 10.6, 5.2)), E((221, 0, 5.8), (7.6, 5., 3.2)), 4.)   # alt cene
    d = np.minimum(kr, al); zm = 8.6 + .9 * np.sin((X - 200) * .11) + .10 * np.maximum(X - 214, 0) - .22 * np.maximum(X - 225, 0); yar = np.maximum(np.abs(Z - zm) - .62, 196 - X); d = bir(kr, al, 1.2); d = cik(d, np.maximum(yar, -(d + 2.4)), .5)   # agiz cizgisi
    d = bir(d, kap(X, W, Z, (199, 10.6, 27.4), (220, 8.2, 23.4), 2.8, 1.7), 2.4)   # kas cikintisi
    d = cik(d, E((211.6, 13.6, 18.4), (6.6, 4.6, 5.4)), 1.2); kp = np.maximum(E((211.2, 8.2, 18.4), (6.5, 6.5, 6.5)), -(Z - 20.9 - .14 * (X - 211.2))); d = bir(d, kp, .7)   # goz yuvasi + yari kapali ust kapak
    d = bir(d, np.maximum(E((211.2, 8.2, 18.2), (6.35, 6.35, 6.35)), Z - 14.9), .7)   # alt kapak
    d = cik(d, E((230.6, 2.3, 15.4), (1.5, .8, .9)), .5)   # burun deligi
    t = np.clip((X - 128) / 66, 0, 1); by = 17.5 - 2.5 * t; bz = -1 + 15 * t * t * (3 - 2 * t); kv = 1.1 * np.abs(np.sin((X + .25 * Z + .12 * W) * .30)) ** .6 * ss(196, 180, X); yn = np.sqrt((W / 1.04) ** 2 + (Z - bz) ** 2) - by - kv; yn = np.maximum(yn, X - 199); d = bir(d, yn, 6.)   # boyun + deri kivrimlari
    p = pul(X.astype(float) + .4 * Z, W.astype(float) + Z * 1.0, 5.6, 5); d = d - .5 * ss(.04, .22, p) * ss(-1, 3, Z - 12 - .1 * (X - 200))   # tepe pullari
    return ag(d.astype(np.float32), o, h)


def yuzgec(P, G, T, s, on):
    """P: orta cizgi (x,y,z), G: yari genislik, T: yari kalinlik; s = yan"""
    P = np.array(P, float); h = .8; a = P.min(0) - max(G) - 4; b = P.max(0) + max(G) + 4; a[2], b[2] = P[:, 2].min() - max(T) - 3, P[:, 2].max() + max(T) + 3; X, Y, Z = izg(a, b, h); x, y = X[:, :, 0], Y[:, :, 0]; D = np.full(x.shape, 1e9); gg, tt, zz, ta, yn = [np.zeros(x.shape) for _ in range(5)]
    N = 40; q = np.linspace(0, len(P) - 1, N); C = np.stack([np.interp(q, range(len(P)), P[:, i]) for i in range(3)], 1); K = np.array([1, 2, 3, 2, 1.]) / 9
    for i in range(3): C[2:-2, i] = np.convolve(C[:, i], K, 'valid')
    g = np.interp(q, range(len(P)), G); t_ = np.interp(q, range(len(P)), T)
    for i in range(N - 1):
        d = C[i + 1, :2] - C[i, :2]; t = np.clip(((x - C[i, 0]) * d[0] + (y - C[i, 1]) * d[1]) / d.dot(d), 0, 1); u = np.hypot(x - C[i, 0] - d[0] * t, y - C[i, 1] - d[1] * t); G_ = g[i] + (g[i + 1] - g[i]) * t; m = u / G_ < D; D = np.where(m, u / G_, D)
        for A_, v in ((gg, G_), (tt, t_[i] + (t_[i + 1] - t_[i]) * t), (zz, C[i, 2] + (C[i + 1, 2] - C[i, 2]) * t), (ta, (i + t) / (N - 1)), (yn, np.sign(d[0] * (y - C[i, 1] - d[1] * t) - d[1] * (x - C[i, 0] - d[0] * t)))): A_[:] = np.where(m, v, A_)
    onk = np.clip(yn * -s, -1, 1) * D; kal = tt * (1 + .55 * ss(.1, .9, onk) - .25 * ss(.1, .9, -onk))   # on kenar kalin, arka kenar ince
    p = pul(x.astype(float), y.astype(float), 5.2, 7 + on); kab = .5 * ss(.05, .25, p) * ss(.95, .6, D) + .25 * np.sin(ta * 46) * ss(.2, .8, onk)
    prof = kal * np.sqrt(np.maximum(1 - D ** 2.4, 0)) + kab; F = np.maximum(np.abs(Z - zz[:, :, None]) - prof[:, :, None], ((D - 1) * gg)[:, :, None]); return ag(F.astype(np.float32), tuple(a), h)


def goz(s):   # goz kuresi: disari bakan kutuplu, halkalar iris sinirinda
    c = np.array([211.2, s * 8.2, 18.4]); n = np.array([.42, s * .88, -.02]); n /= np.linalg.norm(n); u = np.cross(n, (0, 0, 1.)); u /= np.linalg.norm(u); v = np.cross(u, n); an = np.radians([0, 12, 12.01, 20, 34, 34.01, 40, 40.01, 60, 80, 100]); V, R = [], []; m = 28
    renk = [(.03, .02, .02)] * 2 + [(.98, .72, .18), (.90, .52, .10), (.62, .28, .05)] + [(.10, .05, .02)] * 2 + [(.80, .74, .56)] * 4
    for i, a in enumerate(an):
        for k in range(m): f = 2 * np.pi * k / m; e = 1. if i > 1 else 1.55; V.append(c + 5.75 * (n * np.cos(a) + np.sin(a) * (u * np.cos(f) / (e if i in (1, 2) else 1) + v * np.sin(f) * (e if i in (1, 2) else 1)))); R.append(renk[i])
    Q = [[i * m + k, i * m + (k + 1) % m, (i + 1) * m + (k + 1) % m, (i + 1) * m + k] for i in range(len(an) - 1) for k in range(m)]; Q = np.array(Q); V = np.array(V); a, b, d = V[Q[40, 0]], V[Q[40, 1]], V[Q[40, 2]]
    if np.dot(np.cross(b - a, d - a), n) < 0: Q = Q[:, ::-1]
    # isik noktasi
    p = c + 5.95 * (n * .955 + (-u * s * .16 + v * .25)); L = len(V); V = np.vstack([V, [p + .85 * (u * np.cos(j * np.pi / 4) + v * np.sin(j * np.pi / 4)) for j in range(8)]]); R += [(1., .98, .92)] * 8; q = np.array([[L, L + 1, L + 2, L + 3], [L, L + 3, L + 4, L + 7], [L + 4, L + 5, L + 6, L + 7]]); a, b, d = V[q[0, 0]], V[q[0, 1]], V[q[0, 2]]
    return V, np.vstack([Q, q if np.dot(np.cross(b - a, d - a), n) > 0 else q[:, ::-1]]), np.array(R)


if __name__ == '__main__':
    d = {}; d['kabuk_v'], d['kabuk_f'] = kabuk(); d['bas_v'], d['bas_f'] = bas()
    for s, n in ((1, 'a'), (-1, 'b')):
        d['on%s_v' % n], d['on%s_f' % n] = yuzgec([(92, s * 74, -2), (106, s * 104, 1), (108, s * 132, 2.6), (92, s * 160, 2.4), (66, s * 182, .6), (48, s * 190, -1)], [16, 17, 17, 15, 9, 3], [7, 6, 4.6, 3.6, 2.4, 1], s, 1)
        d['ar%s_v' % n], d['ar%s_f' % n] = yuzgec([(-104, s * 62, -2), (-122, s * 84, .8), (-142, s * 100, 2.), (-164, s * 108, 1), (-176, s * 110, -.6)], [14, 15, 15, 11, 4], [6, 4.8, 3.6, 2.4, 1], s, 0); d['goz%s_v' % n], d['goz%s_f' % n], d['goz%s_c' % n] = goz(s)
    d['kuy_v'], d['kuy_f'] = yuzgec([(-140, 0, 0), (-168, 2, 1.6), (-186, 7, .6), (-200, 14, -1.)], [10, 7, 4, 1.5], [6, 4.4, 2.6, 1], 1, 0)
    np.savez_compressed(CIK, **d); print({k: v.shape for k, v in d.items() if k.endswith('_f')})
