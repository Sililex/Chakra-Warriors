"""Bağcıklı kapalı burunlu bez spor ayakkabı (kaynak: refs/outfits_ss/naruto_outfit_tracksuit.png): kızıl bez, beyaz kauçuk burun + kenar bandı, koyu dil + bağcık.
kur(g, ad) → _tmp/kiyafet_bl/ayak/<ad>.bin ; düz bacak duruşunda kurulur (ayakkabi.Ayak)"""
import numpy as np, kit as K, yeni as Y, ayakkabi as AY
from kit import ss, nrm
from atolye import At
from scipy.spatial import ConvexHull
from scipy.ndimage import gaussian_filter1d as g1
UP = np.array([0, 1.0, 0])


def cubuk(P, r, kapali=False):
    """eğri boyunca yassı bağcık"""
    T_ = nrm(np.gradient(P, axis=0)); N = nrm(np.cross(T_, np.where(np.abs(T_[:, 1:2]) > .9, [[1.0, 0, 0]], [[0, 1.0, 0]]))); B = np.cross(N, T_); a = np.linspace(0, 2 * np.pi, 8, endpoint=False)
    v, f = Y.supur(P, N, B, np.stack([np.cos(a) * r * .62, np.sin(a) * r], 1), kapali)[:2]; m = np.repeat(P, 8, 0)
    return v, f if ((K.normaller(v, f)[:len(m)] * (v[:len(m)] - m)).sum() > 0) else f[:, ::-1]


def kur(g, ad, BEZ, LAS, KOYU, TAB=(.30, .055, .070)):
    A = AY.Ayak(g, BEZ); T, o = A.T, A.o; BEZ, LAS, KOYU, TAB = (np.array(x, float) for x in (BEZ, LAS, KOYU, TAB))
    for sd in Y.YON:
        x0 = A.j[sd + "Foot"][0]; zf = A.zf; fw = T.W[:, [A.bi(sd + "Foot"), A.bi(sd + "Toes")]].sum(1) > .5; fv = T.v[fw]; zt = fv[:, 2].max(); on = fv[fv[:, 2] > zt - .06]; mx = (on[:, 0].min() + on[:, 0].max()) / 2; hw = np.ptp(on[:, 0]) / 2
        cb, sb = np.array([mx, .019 * o, zt - .042 * o]), np.array([hw + .0065 * o, .0285 * o, .0505 * o])                  # kapalı yuvarlak burun
        def alan(p):
            d = T.Y.isaretli(p, 8)[0] - (.0062 + .0052 * ss(A.ay - .004 * o, A.ay + .034 * o, p[:, 1])) * o; q = (p - cb) / sb; e = (np.linalg.norm(q, axis=1) - 1) * sb.min(); return Y.smin(d, e, .016)
        v, f = K.sdf_ag(alan, [x0 - .11, -.03, -.18], [x0 + .11, A.agz + .05 * o, zt + .06], h=.0046, yum=1.6, duz=8)
        v, f = K.kes(v, f, A.agz - .006 * o + .012 * o * ss(zf + .01, zf - .06, v[:, 2]) - v[:, 1]); v, f = K.kes(v, f, v[:, 1] - .004); v, f = K.en_buyuk(v, f); v = K.kenar_duz(v, f, sig=.005)
        m = ss(.050, .018, v[:, 1])[:, None]; W = K.agirlik(v, f, T.Y, T.W, 10) * (1 - m) + A.ayak_W(sd, v) * m; Yz = K.Yuzey(v, f); nv = K.normaller(v, f)
        al = lambda q: (lambda r: Yz.al(W, r[1], r[2]))(Yz.yakin(q))
        V2, F2, src, ast = K.kenarla(v, f, .0034, .018, adim=3); A.ek("ayak_ust", V2, F2, np.where((ast > .6)[:, None], BEZ * .45, AY.boya(v, f, BEZ)[src]), W[src])
        def kat(s, pay, renk, ad_):
            a, b, w = K.kes(v + nv * pay, f, s, W); k, F = np.unique(b, return_inverse=True); a, w, b = a[k], w[k], F.reshape(-1, 3); a = K.kenar_duz(a, b, sig=.004); a2, b2, s2, _ = K.kenarla(a, b, .0014, .004, adim=3); A.ek(ad_, a2, b2, renk, w[s2])
        u = np.clip((v[:, 0] - mx) / hw, -1.2, 1.2); kat(v[:, 2] - (zt - .046 * o - .016 * o * u ** 2 + .010 * o), .0018, LAS, "ayak_burun")               # beyaz burun
        kat(np.minimum(zf - .030 * o - v[:, 2] + .30 * (v[:, 1] - A.ay), .014 * o - np.abs(v[:, 0] - x0)), .0016, BEZ * .62, "ayak_topuk")                 # topukta dik şerit
        # dil + bağcık: ayak sırtının orta çizgisi
        z = np.linspace(zt - .052 * o, zf - .01, 160); xc = np.interp(z, [zf, zt - .05], [x0, mx]); t = Yz.isin(np.c_[xc, np.full(160, .32), z], np.tile(-UP, (160, 1)), .4)[0]; C = np.c_[xc, .32 - t, z]; k = np.isfinite(t) & (C[:, 1] < A.agz - .008 * o) & (C[:, 1] > .02); k &= np.cumsum(~k) == 0; C = Y.yumusat(Y.yeniden(C[k], 60), 2)
        vv, ff, _ = Y.serit(Yz, C, .0230 * o, .0016, yuk=.0004, yum=1.5, adim=.004); A.ek("ayak_dil", vv, ff, KOYU * 1.25, al(vv))
        q, fi, w, _ = Yz.yakin(C); N = nrm(Yz.al(Yz.n, fi, w)); Tg = nrm(np.gradient(q, axis=0)); X = nrm(np.cross(N, Tg))
        sira = np.linspace(4, 55, 6).astype(int); uclar = []
        for i in sira:
            L = np.linspace(-1, 1, 11)[:, None]; P = q[i] + X[i] * L * .0165 * o; p2, fi, w, _ = Yz.yakin(P); n2 = nrm(Yz.al(Yz.n, fi, w)); P = p2 + n2 * (.0024 + .0014 * (1 - L ** 2)); vv, ff = cubuk(Y.yumusat(P, 1), .0027 * o); A.ek("ayak_bag", vv, ff, KOYU, np.tile(al(q[i:i + 1]), (len(vv), 1))); uclar.append((p2[0] + n2[0] * .003, p2[-1] + n2[-1] * .003, N[i]))
        for a, b in zip(uclar[:-1], uclar[1:]):                                                                                                     # çapraz geçişler
            for p, r in ((a[0], b[1]), (a[1], b[0])): L = np.linspace(0, 1, 11)[:, None]; P = p * (1 - L) + r * L; p2, fi, w, _ = Yz.yakin(P); P = p2 + nrm(Yz.al(Yz.n, fi, w)) * .0030; vv, ff = cubuk(P, .0022 * o); A.ek("ayak_bag", vv, ff, KOYU * .9, al(vv))
        i = sira[-1]; c0 = q[i] + N[i] * .0050; Wd = al(q[i:i + 1])
        for s_ in (1, -1):                                                                                                                         # fiyonk: iki halka + iki uç
            a = np.linspace(0, 2 * np.pi, 26); r = .5 - .5 * np.cos(a); P = c0 + X[i] * s_ * (r * .024 * o)[:, None] + Tg[i] * (-np.sin(a) * .0070 * o - r * .008 * o)[:, None] + N[i] * (np.sin(a / 2) * .004 * o)[:, None]; vv, ff = cubuk(P, .0022 * o); A.ek("ayak_bag", vv, ff, KOYU, np.tile(Wd, (len(vv), 1)))
            L = np.linspace(0, 1, 12)[:, None]; P = c0 + X[i] * s_ * L * .017 * o - Tg[i] * L * .020 * o; p2, fi, w, _ = Yz.yakin(P); P = p2 + nrm(Yz.al(Yz.n, fi, w)) * .0050; vv, ff = cubuk(P, .0020 * o); A.ek("ayak_bag", vv, ff, KOYU, np.tile(Wd, (len(vv), 1)))
        # kauçuk kenar: koyu taban, beyaz bant, ince kızıl çizgi
        q = v[v[:, 1] < .022][:, [0, 2]]; H = q[ConvexHull(q).vertices]; n = 90; P = A.bel(g1(Y.yeniden(H, 240, True), 4, axis=0, mode="wrap"), q); P = Y.yeniden(P, n, True); t = np.roll(P, -1, 0) - np.roll(P, 1, 0); N2 = nrm(np.c_[t[:, 1], -t[:, 0]]); N2 *= np.sign((N2 * (P - P.mean(0))).sum()); pad = .0016 * o + max(0., float(np.percentile([((p - P) * N2)[np.linalg.norm(P - p, axis=1).argmin()].sum() for p in q], 99)))
        L_ = [(-.0060, .0040, KOYU), (-.0050, .0010, KOYU), (-.0020, 0, KOYU), (-.0019, 0, LAS), (.0105, .0002, LAS), (.0106, .0002, TAB), (.0132, .0004, TAB), (.0133, .0004, LAS), (.0190, .0010, LAS), (.0212, .0026, LAS), (.0214, .0075, LAS)]
        V = np.concatenate([np.c_[P[:, 0] + N2[:, 0] * (pad - i), np.full(n, y), P[:, 1] + N2[:, 1] * (pad - i)] for y, i, _ in L_]); c = np.concatenate([np.tile(r, (n, 1)) for *_, r in L_]); a = np.arange(n); r = (a + 1) % n; F = []
        for k in range(len(L_) - 1): F += [np.stack([k * n + a, k * n + r, (k + 1) * n + r], 1), np.stack([k * n + a, (k + 1) * n + r, (k + 1) * n + a], 1)]
        V = np.r_[V, [[P[:, 0].mean(), L_[0][0], P[:, 1].mean()]]]; c = np.r_[c, [KOYU]]; F.append(np.stack([np.full(n, len(V) - 1), r, a], 1)); F = np.concatenate(F); m0 = V[-1] + UP * .01
        F = F if np.einsum("ij,ij->i", V[F[:, 0]] - m0, np.cross(V[F[:, 1]] - m0, V[F[:, 2]] - m0)).sum() > 0 else F[:, ::-1]; A.ek("ayak_taban", V, F, c, A.ayak_W(sd, V)); print(sd, "taban payı %.1f mm" % (pad * 1000), "bağcık", len(C))
    T.sade(dict(ayak_ust=1500, ayak_burun=500, ayak_topuk=250)); T.yaz(ad, "ayak"); return A
