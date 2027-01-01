"""Terzilik parçaları: hepsi alttaki yüzeye ışınla oturur, kesiti olan gerçek geometridir."""
import numpy as np
from scipy.ndimage import gaussian_filter1d, gaussian_filter
import kit as K
from kit import ss, nrm


def egri(P, n=None, ad=None, kapali=False, yum=0):
    """noktalardan eşit aralıklı Catmull eğrisi"""
    P = np.asarray(P, float)
    if kapali: Q = np.concatenate([P[-1:], P, P[:2]])
    else: Q = np.concatenate([2 * P[:1] - P[1:2], P, 2 * P[-1:] - P[-2:-1]])
    S = []
    for i in range(1, len(Q) - 2):
        t = np.linspace(0, 1, 24, False)[:, None]; a, b, c, d = Q[i - 1:i + 3]; S.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    S = np.concatenate(S + [Q[-2:-1]]); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(S, axis=0), axis=1))]
    if n is None: n = max(int(round(L[-1] / ad)) + 1, 4)
    u = np.linspace(0, L[-1], n + (1 if kapali else 0)); R = np.stack([np.interp(u, L, S[:, k]) for k in range(3)], 1); return R[:-1] if kapali else R


def supur(P, U, Nn, kesit, kapali=False, uc=True, olcek=None):
    """P eğrisi boyunca kapalı kesit süpürme; kesit [(yan, normal)], U yan yönü, Nn normal. uc: uçları kapat"""
    m = len(P); r = len(kesit); ks = np.array(kesit); o = np.ones(m) if olcek is None else np.asarray(olcek)
    V = (P[:, None] + U[:, None] * ks[None, :, :1] * o[:, None, None] + Nn[:, None] * ks[None, :, 1:]).reshape(-1, 3); i, j = np.meshgrid(np.arange(m if kapali else m - 1), np.arange(r), indexing="ij"); i, j = i.ravel(), j.ravel(); i2 = (i + 1) % m; j2 = (j + 1) % r
    a, b, c, d = i * r + j, i2 * r + j, i2 * r + j2, i * r + j2; F = np.concatenate([np.stack([a, b, c], 1), np.stack([a, c, d], 1)])
    if uc and not kapali:
        V = np.concatenate([V, V[:r].mean(0)[None], V[-r:].mean(0)[None]]); q = np.arange(r); q2 = (q + 1) % r; F = np.concatenate([F, np.stack([np.full(r, m * r), q, q2], 1), np.stack([np.full(r, m * r + 1), (m - 1) * r + q2, (m - 1) * r + q], 1)])
    return yonle(V, F)


def yonle(V, F):
    """kapalı ağın yüzleri dışa baksın"""
    p = V[F]; h = np.einsum("ij,ij->i", p[:, 0], np.cross(p[:, 1], p[:, 2])).sum(); return V, (F if h > 0 else F[:, ::-1])


def kesit_yassi(en, kal, kose=3, alt=0.0015):
    """yassı kayış kesiti: üst köşeleri yuvarlak, altı gömülü"""
    r = min(kal * 0.75, en * 0.3); a = np.linspace(0, np.pi / 2, kose); L = [(-en / 2, -alt)] + [(-en / 2 + r - r * np.cos(t), kal - r + r * np.sin(t)) for t in a] + [(en / 2 - r + r * np.sin(t), kal - r + r * np.cos(t)) for t in a] + [(en / 2, -alt)]
    return L


def kayis(Y, P, en, kal=0.003, ad=0.010, pay=0.0008, kapali=False, yum=3, bombe=0.0, kose=3, sark=None, orta=0):
    """yüzeyde giden kayış: P yaklaşık yol. Yüzey kırışığını köprüler (yum)."""
    P = egri(P, ad=ad, kapali=kapali); q, fi, w, d = Y.yakin(P); n = nrm(Y.al(Y.n, fi, w)); h = ((P - q) * n).sum(1) * 0; Q = q + n * pay; md = "wrap" if kapali else "nearest"
    n = nrm(gaussian_filter1d(n, 2.0 + yum, axis=0, mode=md)); S = gaussian_filter1d(Q, yum, axis=0, mode=md) if yum else Q
    if not kapali: S[0], S[-1] = Q[0], Q[-1]
    dis = ((Q - S) * n).sum(1); S = S + n * np.maximum(gaussian_filter1d(np.maximum(dis, 0), 1.5, mode=md), 0)[:, None]
    T = nrm(np.roll(S, -1, 0) - np.roll(S, 1, 0)) if kapali else nrm(np.gradient(S, axis=0)); n = nrm(n - T * (n * T).sum(1, keepdims=True)); U = np.cross(n, T)
    # enine eğim: kayışın iki yanı da yüzeyin üstünde kalsın
    for sg in (-1, 1):
        q2, fi, w, _ = Y.yakin(S + U * sg * en / 2); dd = ((q2 - S - U * sg * en / 2) * n).sum(1); S = S + n * np.maximum(gaussian_filter1d(np.maximum(dd, 0), 2, mode=md), 0)[:, None] * 0.9
    ks = kesit_yassi(en, kal, kose)
    if bombe: ks = [(a, b + bombe * (1 - (2 * a / en) ** 2)) if b > 0 else (a, b) for a, b in ks]; m = len(ks) // 2; ks = ks[:m] + [(0, kal + bombe)] + ks[m:]
    if orta:                                                                                        # boyuna dikiş oluğu
        pass
    v, f = supur(S, U, n, ks, kapali); return v, f, S, T, n, U


def isin_ice(Y, o, d, uzak):
    """o'dan d yönüne ilk yüzey; bulunmayanı komşudan doldurur (ızgara biçimli)"""
    sh = o.shape[:-1]; t, fi, w = Y.isin(o.reshape(-1, 3), d.reshape(-1, 3), uzak); return t.reshape(sh), fi.reshape(sh), w.reshape(sh + (3,))


def halka(Y, o, e, u, h, R0=0.12, nt=48, yum=2.5, yumh=1.0, egim=0.0, faz=0.0, oy=None, genis=0.0):
    """eksen çevresinde alttaki yüzeyi dışardan ölçer. h: eksen boyunca yükseklikler. Döner: fonk(hi, k) nokta ızgarası için r tablosu, yön"""
    e = nrm(np.asarray(e, float)); u = nrm(np.asarray(u, float) - e * (np.asarray(u) @ e)); w = np.cross(e, u); th = np.linspace(0, 2 * np.pi, nt, False); D = np.cos(th)[:, None] * u + np.sin(th)[:, None] * w
    H = np.asarray(h)[:, None] + egim * np.cos(th - faz)[None]; C = np.asarray(o) + H[..., None] * e; t, _, _ = isin_ice(Y, C + D[None] * R0, np.broadcast_to(-D[None], C.shape), R0); r = np.where(np.isfinite(t), R0 - t, np.nan)
    for i in range(len(r)):
        k = np.isnan(r[i])
        if k.all(): r[i] = np.nanmean(r)
        elif k.any(): x = np.arange(nt); r[i, k] = np.interp(x[k], x[~k], r[i, ~k], period=nt)
    s = gaussian_filter(r, (yumh, yum), mode=("nearest", "wrap")); r = np.maximum(s, 0.5 * s + 0.5 * r) + genis; return C, D, r, th


def bilezik(Y, o, e, u, h0, h1, kal=0.003, pay=0.001, nt=48, kademe=None, profil=None, **kw):
    """h0..h1 arası kapalı bant. profil: [(0..1 yükseklik, kalınlık)] ; uçlar gömülür"""
    pr = profil or [(0, -0.003), (0.0, kal * 0.5), (0.10, kal), (0.5, kal * 1.12), (0.90, kal), (1.0, kal * 0.5), (1.0, -0.003)]
    h = np.array([h0 + (h1 - h0) * a for a, _ in pr]); C, D, r, th = halka(Y, o, e, u, h, nt=nt, **kw); k = np.array([b for _, b in pr])
    if callable(kademe): r = r + kademe(np.array([a for a, _ in pr])[:, None], th[None])
    V = C + D[None] * (r + pay + k[:, None])[..., None]; F = K.izgara_yuz(len(h), nt, True); V = V.reshape(-1, 3); m = V.mean(0); t = V[F]
    if (np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]) * (t.mean(1) - m)).sum() < 0: F = F[:, ::-1]
    return V, F


def sargi(Y, o, e, u, h0, h1, tur, kal=0.0028, bin_=1.45, egim=0.006, nt=40, tohum=1, **kw):
    """üst üste binen bez sargı: her tur eğik ayrı bant, kenarı kalkık"""
    rs = np.random.RandomState(tohum); V, F, nv = [], [], 0; ad = (h1 - h0) / tur
    for i in range(tur):
        a = h0 + ad * i; g = ad * bin_; eg = egim * rs.uniform(0.6, 1.4) * (1 if rs.rand() > 0.25 else -1); fz = rs.uniform(0, 6.28)
        pr = [(0, -0.003), (0.0, kal * 0.7), (0.08, kal * 1.25), (0.35, kal * 0.95), (0.7, kal * 0.6), (1.0, -0.0025)]
        v, f = bilezik(Y, o, e, u, a, a + g, kal, pay=kw.get("pay", 0.001) + 0.0004 * (i % 2), nt=nt, profil=pr, egim=eg, faz=fz, **{k: q for k, q in kw.items() if k != "pay"}); V.append(v); F.append(f + nv); nv += len(v)
    return np.concatenate(V), np.concatenate(F)


def yama(Y, o, u, w, hat, kal=0.006, bombe=0.0, d=None, nu=18, nv=18, kose=0.010, uzak=0.2, yum=1.5, pay=0.001, sekil=None, kenar=0.0):
    """yüzeye oturan kalın parça (cep, plaka). o merkez (yüzeyin dışında), u/w yan/dik birim, hat(a,b)->... ; a,b ∈ [-1,1].
    hat: (en, boy) ya da işlev (a,b)->(x,y)."""
    a, b = np.meshgrid(np.linspace(-1, 1, nu), np.linspace(-1, 1, nv), indexing="ij"); u, w = nrm(np.asarray(u, float)), nrm(np.asarray(w, float)); d = np.cross(u, w) if d is None else nrm(np.asarray(d, float))
    if callable(hat): x, y = hat(a, b)
    else:                                                                                                  # köşesi yuvarlak dikdörtgen
        en, boy = hat[0] / 2, hat[1] / 2; x, y = a * en, b * boy; cx, cy = np.maximum(np.abs(x) - (en - kose), 0), np.maximum(np.abs(y) - (boy - kose), 0); r = np.maximum(np.hypot(cx, cy), 1e-9); q = np.minimum(1, np.maximum(cx, cy) / r); q = np.where((cx > 0) & (cy > 0), q, 1); x = np.sign(x) * (np.minimum(np.abs(x), en - kose) + cx * q); y = np.sign(y) * (np.minimum(np.abs(y), boy - kose) + cy * q)
    P = np.asarray(o) + x[..., None] * u + y[..., None] * w; t, fi, bw = isin_ice(Y, P + d * uzak / 2, np.broadcast_to(-d, P.shape), uzak); t = np.where(np.isfinite(t), t, np.nan); t = np.where(np.isnan(t), np.nanmedian(t), t); s = gaussian_filter(t, yum, mode="nearest"); t = np.minimum(s, 0.4 * s + 0.6 * t); S = P + d * (uzak / 2 - t + pay)[..., None]
    nn = np.cross(np.gradient(S, axis=0), np.gradient(S, axis=1)); nn = nrm(nn); nn = np.where((nn @ d)[..., None] < 0, -nn, nn); nn = nrm(gaussian_filter(nn, (1.5, 1.5, 0), mode="nearest"))
    kk = kal + bombe * (1 - a ** 2) ** 0.5 * (1 - b ** 2) ** 0.5 + (sekil(a, b) if sekil else 0); U = S + nn * kk[..., None]; i = np.arange(nu * nv).reshape(nu, nv); ck = np.concatenate([i[:-1, 0], i[-1, :-1], i[1:, -1][::-1], i[0, 1:][::-1]]); V = [U.reshape(-1, 3)]; F = K.izgara_yuz(nu, nv)
    p = V[0][F]; F = F if (np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]) @ d).sum() > 0 else F[:, ::-1]; Ue = V[0][ck]; Se = S.reshape(-1, 3)[ck]; ne = nn.reshape(-1, 3)[ck]; dis = nrm(np.cross(nrm(np.roll(Ue, -1, 0) - np.roll(Ue, 1, 0)), ne)); dis = np.where(((dis * (Ue - Ue.mean(0))).sum(1) < 0)[:, None], -dis, dis)
    ke = kk.reshape(-1)[ck][:, None]; satir = [ck]; m = len(ck); nvv = nu * nv
    for g, y_ in ((0.22, 0.86), (0.36, 0.55), (0.36 + kenar, 0.0), (0.30 + kenar, -0.0025 / max(kal, 1e-4))): V.append(Se + ne * ke * y_ + dis * ke * g); satir.append(np.arange(m) + nvv); nvv += m
    FF = [F]
    for A, B in zip(satir[:-1], satir[1:]):
        A2, B2 = np.roll(A, -1), np.roll(B, -1); q = np.concatenate([np.stack([A, B, B2], 1), np.stack([A, B2, A2], 1)]); p = np.concatenate(V)[q]; q = q if ((np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0])) * np.concatenate([dis, dis])).sum() > 0 else q[:, ::-1]; FF.append(q)
    return np.concatenate(V), np.concatenate(FF), S, nn


def biye(v, f, en=0.011, kal=0.0025, sec=None, ad=0.008, ic=0.010, yum=2.0, bol_=None):
    """ağın sınırını saran biye bandı"""
    n = K.normaller(v, f); Y = K.Yuzey(v, f, n); V, F, nv = [], [], 0
    for L in K.donguler(f):
        if len(L) < 10 or (sec is not None and not sec(v[L])): continue
        P = egri(gaussian_filter1d(v[L], yum, axis=0, mode="wrap"), ad=ad, kapali=True); q, fi, w, _ = Y.yakin(P); N = nrm(gaussian_filter1d(Y.al(n, fi, w), 2, axis=0, mode="wrap")); T = nrm(np.roll(P, -1, 0) - np.roll(P, 1, 0)); D = nrm(np.cross(T, N)); q2, fi, w, _ = Y.yakin(P - D * en); N2 = nrm(Y.al(n, fi, w)); D2 = nrm(P - q2)
        D2 = nrm(gaussian_filter1d(D2, 2, axis=0, mode="wrap")); sat = [q2 - N2 * 0.0015, q2 + D2 * en * 0.06 + N2 * kal * 0.9, P * 0.5 + q2 * 0.5 + N * kal * 1.15, P + N * kal * 0.8 + D * kal * 0.3, P + D * kal * 0.95 - N * kal * 0.4, P - N * kal * 2.0, P - D * ic * 0.6 - N * kal * 2.0]
        m = len(P); G = np.stack(sat).reshape(-1, 3); Fk = K.izgara_yuz(len(sat), m, True); p = G[Fk]; o = np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]); N_ = np.tile(N, (len(sat) - 1, 1)); k3 = Fk[:, 0] // m == 1; Fk = Fk if (o[k3] * N[Fk[k3][:, 0] % m]).sum() > 0 else Fk[:, ::-1]
        V.append(G); F.append(Fk + nv); nv += len(G)
    return np.concatenate(V), np.concatenate(F)


def yaka_fitil(iz, r=0.0032, ad=0.006, n=8):
    """yaka ızgarasının (satır x sütun x 3) ön kenar + üst kenar + ön kenarı boyunca TEK parça, eşit kalınlıkta fitil biye"""
    L = np.concatenate([iz[:-1, 0], iz[-1, :], iz[:-1, -1][::-1]]); P = egri(L, ad=ad); P = np.concatenate([P[:1], gaussian_filter1d(P, 1.6, axis=0, mode="nearest")[1:-1], P[-1:]]); return boru(P, r, n)


def dikis(Y, P, boy=0.0065, ara=0.005, en=0.0013, kal=0.0011, pay=0.0002, kapali=False):
    """yüzeye basan ip dikişleri"""
    P = egri(P, ad=boy + ara, kapali=kapali); q, fi, w, _ = Y.yakin(P); n = nrm(Y.al(Y.n, fi, w)); T = nrm(np.gradient(q, axis=0)); U = np.cross(n, T); c = q + n * pay; b = boy / 2
    t = np.stack([c - T * b, c - U * en * .5, c + U * en * .5, c + T * b, c + n * kal, c - n * 0.001], 1); V = t.reshape(-1, 3); k = np.array([[0, 1, 4], [1, 3, 4], [3, 2, 4], [2, 0, 4]]); F = (np.arange(len(P))[:, None, None] * 6 + k[None]).reshape(-1, 3)
    p = V[F]; o = (np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]) * np.repeat(n, 4, 0)).sum(1); F = np.where((o < 0)[:, None], F[:, ::-1], F); return V, F


def dondur(prof, o, eks, u=None, n=20):
    """tornalanmış parça: prof [(r, h)]"""
    e = nrm(np.asarray(eks, float)); u = nrm(np.cross(e, [0.3, 0.9, 0.2] if abs(e[1]) < .9 else [1, 0, 0])); w = np.cross(e, u); th = np.linspace(0, 2 * np.pi, n, False); V = [np.asarray(o) + e * h + r * (np.cos(th)[:, None] * u + np.sin(th)[:, None] * w) for r, h in prof]; return yonle_ac(np.concatenate(V), K.izgara_yuz(len(prof), n, True), o)


def yonle_ac(V, F, o=None):
    m = V.mean(0); p = V[F]; return V, (F if (np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]) * (p.mean(1) - m)).sum() > 0 else F[:, ::-1])


def boru(P, r, n=8, kapali=False, uc=True, burgu=0, dis=0.0, yassi=1.0, nn=None):
    """yuvarlak ip / boru; burgu: ip bükümü (tur/m), dis: büküm derinliği"""
    P = np.asarray(P, float); T = nrm(np.roll(P, -1, 0) - np.roll(P, 1, 0)) if kapali else nrm(np.gradient(P, axis=0)); N = [nrm(np.cross(T[0], [0.31, 0.2, 0.93]))] if nn is None else None
    if nn is None:
        for t in T[1:]: a = N[-1] - t * (N[-1] @ t); N.append(a / np.linalg.norm(a))
        N = np.array(N)
    else: N = nrm(nn - T * (nn * T).sum(1, keepdims=True))
    B = np.cross(T, N); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; th = np.linspace(0, 2 * np.pi, n, False); r = np.broadcast_to(r, len(P)); rr = r[:, None] * (1 + dis * np.cos(3 * (th[None] - burgu * 2 * np.pi * L[:, None])))
    V = (P[:, None] + rr[..., None] * (np.cos(th)[None, :, None] * N[:, None] * yassi + np.sin(th)[None, :, None] * B[:, None])).reshape(-1, 3); m = len(P); i, j = np.meshgrid(np.arange(m if kapali else m - 1), np.arange(n), indexing="ij"); i, j = i.ravel(), j.ravel(); i2, j2 = (i + 1) % m, (j + 1) % n; F = np.concatenate([np.stack([i * n + j, i2 * n + j, i2 * n + j2], 1), np.stack([i * n + j, i2 * n + j2, i * n + j2], 1)])
    p = V[F]; mer = P[np.r_[i, i]]; F = F if (np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]) * (p.mean(1) - mer)).sum() > 0 else F[:, ::-1]
    if uc and not kapali:
        V = np.concatenate([V, (P[0] - T[0] * r[0] * .6)[None], (P[-1] + T[-1] * r[-1] * .6)[None]]); q = np.arange(n); q2 = (q + 1) % n; s = np.array([[m * n, a, b] for a, b in zip(q, q2)] + [[m * n + 1, (m - 1) * n + b, (m - 1) * n + a] for a, b in zip(q, q2)]); p = V[s]; o = (np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]) * np.r_[np.tile(-T[0], (n, 1)), np.tile(T[-1], (n, 1))]).sum(1); s = np.where((o < 0)[:, None], s[:, ::-1], s); F = np.concatenate([F, s])
    return V, F


def birlestir(*L):
    V, F, n = [], [], 0
    for q in L: V.append(q[0]); F.append(q[1] + n); n += len(q[0])
    return np.concatenate(V), np.concatenate(F)
