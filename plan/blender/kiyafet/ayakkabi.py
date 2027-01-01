"""Ortak ayakkabı + baldır sargısı (kendi çizimimiz). Bir kez kurulur, ayakkabısı bu türe uyan bütün kıyafetlere takılır.
Ayakkabı: ucu açık, bileği saran kumaş üst; burunda sivri dil, topukta dikişli deri parça, dış yanda yırtmaç + üç kopça, iki katlı taban.
Sargı: tur tur üst üste binen düz bant; arada boşluk yok, alt ucu ayakkabı ağzının İÇİNE girer (ağız sargıdan geniş).
python ayakkabi.py <m|f> [ayak rengi hex] [sargı üstü 0..1] → _tmp/kiyafet_bl/ayak/acik_<g>.bin
Bacak düz duruşta (bacak=0) modellenir: yana açık bacakta kurulan taban geri çevrilince yatık kalıyordu."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, kit as K, yeni as Y, takim as TK
from kit import ss, nrm
from atolye import At
from scipy.spatial import ConvexHull
from scipy.ndimage import gaussian_filter1d as g1, gaussian_filter
UP = np.array([0, 1.0, 0]); METAL = np.array([.74, .73, .68])
boya = lambda v, f, c, cu=.6, le=.015, ol=.16, yum=6, e0=.0016: TK.boya(v, f, c, cukur=cu, leke=le, olcek=ol, yum=yum, e0=e0)[:, :3]


class Ayak:
    def __init__(s, g, ust=(.165, .205, .37), sargi=(.90, .88, .81), taban=(.10, .095, .105), ara=None):
        s.g = g; s.T = T = Y.Terzi("ayak", g, bacak=0); s.o, s.j = T.o, T.j; s.ad = T.P.ad; s.UST = np.array(ust, float); s.SAR = np.array(sargi, float); s.TAB = np.array(taban, float); s.ARA = np.array(ara if ara is not None else s.TAB * 1.9 + .03, float)
        s.ay = s.j["LeftFoot"][1]; s.diz = s.j["LeftLowerLeg"][1]; s.pz = T.P.parmak_z; s.zf = s.j["LeftFoot"][2]; s.agz = s.ay + .046 * s.o          # agz: ayakkabı ağzının yüksekliği
    def bi(s, k): return s.ad.index(k)
    def ek(s, ad, v, f, c, W, n=None): return s.T.ekle(ad, v, f, c, W, n)
    def ayak_W(s, sd, v):
        """taban gibi sert parçanın ağırlığı: topuk ayak kemiğine, ön uç parmak kemiğine"""
        W = np.zeros((len(v), len(s.ad))); z = s.j[sd + "Toes"][2]; k = ss(z - .034, z + .010, v[:, 2]); W[:, s.bi(sd + "Foot")] = 1 - k; W[:, s.bi(sd + "Toes")] = k; return W

    # ------------------------------------------------------------ bacağın yarıçap haritası
    def bacak(s, sd, y0, y1, na=44, adim=.006):
        T = s.T; a, b = s.j[sd + "LowerLeg"], s.j[sd + "Foot"]; H = np.arange(y0, y1 + adim, adim); A = np.arange(na) * 2 * np.pi / na; d = np.stack([np.sin(A), np.zeros(na), np.cos(A)], 1); M = np.array([b + (a - b) * (y - b[1]) / (a[1] - b[1]) for y in H]); R = np.zeros((len(H), na))
        for i, m in enumerate(M):
            t, _, _ = T.Y.isin(np.tile(m, (na, 1)), d, .16); ok = np.isfinite(t); R[i] = np.interp(np.arange(na), np.flatnonzero(ok), t[ok], period=na)
        R = np.maximum(R, gaussian_filter(R, (1.5, 2.5), mode=("nearest", "wrap"))); return H, A, d, M, gaussian_filter(R, (2.0, 1.4), mode=("nearest", "wrap"))

    def sargi(s, sd, ust_y, adim=.0235, bin_=.32, kal=.0026, taban_pay=.0040, egim=(.13, .05)):
        """adim: turun görünen eni, bin_: üst turun alttakine binme payı. Bütün turlar aynı yöne yatık → kenarlar paralel, aralık yok"""
        o = s.o; adim, kal, tp = adim * o, kal * o, taban_pay * o; y0 = s.agz - .020 * o; H, A, d, M, R = s.bacak(sd, y0 - .03, ust_y + .05); na = len(A); n_ = max(2, int(round((ust_y - y0) / adim - bin_))); adim = (ust_y - y0) / (n_ + bin_); yn = Y.YON[sd]
        def har(y, k):                                                                              # y: tur boyunca yükseklik (na,), k: deriden uzaklık
            i = np.clip((y - H[0]) / (H[1] - H[0]), 0, len(H) - 1.001); i0 = i.astype(int); t = i - i0; q = np.arange(na); r = R[i0, q] * (1 - t) + R[i0 + 1, q] * t; m = M[i0] * (1 - t)[:, None] + M[i0 + 1] * t[:, None]; k = k * (1 - .75 * ss(s.agz + .004 * o, s.agz - .008 * o, y)); return m * [1, 0, 1] + UP * y[:, None] + d * (r + k)[:, None]          # ağzın içinde deriye yaslanır, kumaşı delmez
        prof = [(0.0, -.0010, .80), (0.0, kal * .70, .96), (.05, kal, 1.0), (.30, kal * .98, 1.0), (.58, kal * .72, .97), (.72, kal * .45, .80), (1.0, -.0004, .74)]                                   # (bant boyunca 0 alt … 1 üst, kalınlık, ton)
        for i in range(n_):
            en = adim * (1 + bin_); e1 = egim[0] + .018 * np.sin(i * 2.4); e2 = egim[1] + .014 * np.cos(i * 1.7); yy = y0 + i * adim + .045 * o * (np.cos(A) * e1 + np.sin(A) * yn * e2) + .0006 * np.sin(A * 3 + i); P = np.concatenate([har(yy + en * u, tp + k) for u, k, _ in prof]); m = len(prof)
            v = P; q = np.arange(na); r = (q + 1) % na; F = []
            for a in range(m - 1): F += [np.stack([a * na + q, a * na + r, (a + 1) * na + r], 1), np.stack([a * na + q, (a + 1) * na + r, (a + 1) * na + q], 1)]
            f = np.concatenate(F); f = f if (K.normaller(v, f) * np.tile(d, (m, 1))).sum() > 0 else f[:, ::-1]; ton = np.repeat([p[2] for p in prof], na) * (1 - .022 * (i % 2)); W = s.sargi_W(sd, v); s.ek("sargi", v, f, s.SAR * ton[:, None], W)
        return y0, n_
    def sargi_W(s, sd, v):
        """sargı baldır kemiğiyle gider; bileğe doğru ayakkabı ağzının payı kadar ayağa bağlanır (ağızla birlikte bükülür)"""
        W = np.zeros((len(v), len(s.ad))); k = .35 * ss(s.agz + .030 * s.o, s.agz - .020 * s.o, v[:, 1]); W[:, s.bi(sd + "LowerLeg")] = 1 - k; W[:, s.bi(sd + "Foot")] = k; return W

    # ------------------------------------------------------------ kumaş üst
    def ust(s, sd, yirtmac=True, bol=.0062):
        T, o, ay, zf, pz = s.T, s.o, s.ay, s.zf, s.pz; x0 = s.j[sd + "Foot"][0]; yn = Y.YON[sd]
        def alan(p): d, fi, w = T.Y.isaretli(p, 8); return d - (.0042 + .0010 * ss(.050, .012, p[:, 1]) + bol * ss(ay + .004 * o, ay + .034 * o, p[:, 1])) * o
        lo, hi = [x0 - .10, -.012, -.17], [x0 + .10, s.agz + .045 * o, pz + .07]; v, f = K.sdf_ag(alan, lo, hi, h=.0046, yum=1.5, duz=8)
        k_ag = lambda q: s.agz + .010 * o * ss(zf + .01, zf - .06, q[:, 2]) - .004 * o * ss(zf + .02, zf + .06, q[:, 2]) - q[:, 1]
        fx = [q for q in T.v if abs(q[0] - x0) < .09 and q[1] < .05 and abs(q[2] - pz) < .012]; fx = np.array(fx); mx, hw = (fx[:, 0].min() + fx[:, 0].max()) / 2, np.ptp(fx[:, 0]) / 2
        def k_bur(q): u = np.clip((q[:, 0] - mx) / hw, -1.1, 1.1); return pz + (.011 * np.maximum(np.cos(u * np.pi / 2), 0) ** 1.5 - .003 + .004 * u * yn * -1) * o * ss(.010, .030, q[:, 1]) - .002 * ss(.030, .010, q[:, 1]) - q[:, 2]          # ortada sivrilen dil
        v, f = K.kes(v, f, k_ag(v)); v, f = K.kes(v, f, k_bur(v)); v, f = K.kes(v, f, v[:, 1] - .0035); v, f = K.en_buyuk(v, f); v = K.kenar_duz(v, f, sig=.005)
        Wb = K.agirlik(v, f, T.Y, T.W, 6); m = ss(.050, .018, v[:, 1])[:, None]; W = Wb * (1 - m) + s.ayak_W(sd, v) * m          # tabana değen yer tabanla birebir bükülür
        c = boya(v, f, s.UST); V2, F2, src, ast = K.kenarla(v, f, .0030, .010, adim=3); s.ek("ayak_ust", V2, F2, np.where((ast > .6)[:, None], s.UST * .5, c[src]), W[src]); Yz = K.Yuzey(v, f); s.yz = (Yz, v, W); al = lambda q: (lambda r: Yz.al(W, r[1], r[2]))(Yz.yakin(q))
        for L in K.donguler(f):                                                                      # ağız ve burun kenarına kumaş biye
            P = v[L]
            if P[:, 1].mean() < .012: continue
            agiz = P[:, 1].min() > ay * .8
            if not agiz: P = P[P[:, 1] > .0075]; P = P[np.argsort(np.arctan2(P[:, 1] - .004, (P[:, 0] - mx)))]
            P = Y.yumusat(Y.yeniden(P, 56 if agiz else 34, agiz), 1.6, agiz); q, fi, w, _ = Yz.yakin(P); N = nrm(Yz.al(Yz.n, fi, w)); T_ = nrm(np.roll(P, -1, 0) - np.roll(P, 1, 0)) if agiz else nrm(np.gradient(P, axis=0)); en = .0095 if agiz else .0066; B = nrm(np.cross(N, T_)); ic = nrm((np.array([x0, -.2, zf]) if agiz else np.array([mx, .02, zf]))[None] - P); B = B * np.sign((B * ic).sum()); vv, ff, _ = Y.supur(q, N, B, [(-.0016, -.0012), (.0014, -.0014), (.0023, .0004), (.0023, en - .0012), (.0014, en), (-.0010, en)], agiz); s.ek("ayak_biye", vv, ff, s.UST * .74, al(vv))
        # topuk parçası: arkayı saran, yanlarda öne doğru alçalan deri
        t_ust = lambda q: (.058 - .030 * ss(zf - .020, zf + .062, q[:, 2])) * o - q[:, 1]; hv, hf, hW = K.kes(v, f, t_ust(v), W); hv, hf, hW = K.kes(hv, hf, zf + .064 - hv[:, 2], hW); hv = K.kenar_duz(hv, hf, sig=.004); hn = K.normaller(hv, hf); V2, F2, src, ast = K.kenarla(hv + hn * .0017, hf, .0018, .004, adim=3); s.ek("ayak_topuk", V2, F2, s.UST * .62, hW[src])
        Ls = [hv[L] for L in K.donguler(hf)]; P = max(Ls, key=len); P = P[P[:, 1] > .014]; P = P[np.argsort(np.arctan2(P[:, 0] - x0, -(P[:, 2] - zf - .02)))]; P = Y.yumusat(Y.yeniden(P, 60), 2.0) - UP * .0032; Yh = K.Yuzey(hv + hn * .0017, hf); q, _, _, _ = Yh.yakin(P); vv, ff = At.dikis(hv + hn * .0017, hf, q, False, .0046, .0030, .0009, .0005); s.ek("ayak_dikis", vv, ff, np.clip(s.UST * 1.5 + .12, 0, 1), al(vv))
        if not yirtmac:                                                                                # uzun konç: yırtmaç / kopça yok, dış yanda boydan dikiş
            yy = np.linspace(s.agz - .020 * o, .070 * o, 60); P = np.stack([np.full(60, x0 + yn * .09), yy, np.full(60, zf - .006 * o)], 1); q, _ = At.at(Yz, P, np.array([yn, 0, 0.0]), .02); q = Y.yumusat(q, 2.0)
            for dx in (-.0030, .0030): vv, ff = At.dikis(v, f, q + np.array([0, 0, dx * o]), False, .0050, .0034, .0008, .0005); s.ek("ayak_dikis", vv, ff, np.clip(s.UST * 1.5 + .12, 0, 1), al(vv))
            return v
        # dış yanda yırtmaç çizgisi + üç kopça
        yy = np.linspace(s.agz - .004, .060 * o, 26); zc = zf - .010 * o + .006 * o * np.linspace(0, 1, 26); P = np.stack([np.full(26, x0 + yn * .09), yy, zc], 1); q, n = At.at(Yz, P, np.array([yn, 0, 0.0]), .02); vv, ff, _ = Y.serit(Yz, q, .0046, .0013, yum=1.2, adim=.004); s.ek("ayak_yirtmac", vv, ff, s.UST * .60, al(vv))
        for t in (.16, .47, .78):
            i = int(t * 25); N = nrm(n[i][None])[0]; X = nrm(np.cross(UP, N)[None])[0]; Yy = np.cross(N, X); vv, ff = Y.kutu(q[i] + N * .0020, X, Yy, N, .0068 * o, .0034 * o, .0011, r=.0008)[:2]; s.ek("ayak_kopca", vv, ff, METAL, np.tile(al(q[i:i + 1]), (len(vv), 1)))
        return v

    # ------------------------------------------------------------ iki katlı taban
    def bel(s, P, q, adim=.004):
        """taban hattı ayağın kendi hattını izler (kullanıcı 2026-12-24: "taban fazla geniş, ördek gibi"): dışbükey zarf ayağın iç boşluğunu dolduruyordu, orta burada incelir"""
        z = np.arange(q[:, 1].min(), q[:, 1].max() + adim, adim); L, R = np.full(len(z), np.nan), np.full(len(z), np.nan)
        for i, t in enumerate(z):
            x = q[np.abs(q[:, 1] - t) < .009, 0]
            if len(x) > 3: L[i], R[i] = x.min(), x.max()
        k = np.isfinite(L); L, R = np.interp(z, z[k], L[k]), np.interp(z, z[k], R[k]); L, R = np.minimum(g1(L, 2.6), g1(np.minimum(L, g1(L, 3)), 2)), np.maximum(g1(R, 2.6), g1(np.maximum(R, g1(R, 3)), 2)); u = ss(z[0] + .012, z[0] + .034, P[:, 1]) * ss(z[-1] - .012, z[-1] - .034, P[:, 1])      # topuk ve burun yuvarlağı zarftan
        x = np.clip(P[:, 0], np.interp(P[:, 1], z, L), np.interp(P[:, 1], z, R)); return np.c_[P[:, 0] * (1 - u) + x * u, P[:, 1]]
    def taban(s, sd, uv, n=84):
        T, o = s.T, s.o; x0 = s.j[sd + "Foot"][0]; fw = T.W[:, [s.bi(sd + "Foot"), s.bi(sd + "Toes")]].sum(1); a = T.v[(fw > .5) & (T.v[:, 1] < .045)][:, [0, 2]]; b = uv[uv[:, 1] < .020][:, [0, 2]]; q = np.r_[a, b]; H = q[ConvexHull(q).vertices]
        P = Y.yeniden(H, 240, True); P = g1(P, 4, axis=0, mode="wrap"); P = s.bel(P, q); alan = lambda p: .5 * abs((p[:, 0] * np.roll(p[:, 1], -1) - np.roll(p[:, 0], -1) * p[:, 1]).sum()); P = Y.yeniden(P, n, True); t = np.roll(P, -1, 0) - np.roll(P, 1, 0); N = nrm(np.c_[t[:, 1], -t[:, 0]]); N = N * np.sign((N * (P - P.mean(0))).sum()); pad = .0016 * o + max(0.0, float(np.percentile([((p - P) * N)[np.linalg.norm(P - p, axis=1).argmin()].sum() for p in q], 99.5)))
        kat = [(-.0050, .0040, 0), (-.0040, .0012, 0), (-.0022, .0, 0), (.0022, .0, 0), (.0032, .0010, 0), (.0035, .0024, 2), (.0042, .0024, 2), (.0046, .0010, 1), (.0056, .0002, 1), (.0088, .0002, 1), (.0100, .0014, 1), (.0104, .0036, 1)]; ren = [s.TAB, s.ARA, s.TAB * .45]
        V = np.concatenate([np.c_[P[:, 0] + N[:, 0] * (pad - i), np.full(n, y), P[:, 1] + N[:, 1] * (pad - i)] for y, i, _ in kat]); c = np.concatenate([np.tile(ren[k], (n, 1)) for _, _, k in kat]); q = np.arange(n); r = (q + 1) % n; F = []
        for a in range(len(kat) - 1): F += [np.stack([a * n + q, a * n + r, (a + 1) * n + r], 1), np.stack([a * n + q, (a + 1) * n + r, (a + 1) * n + q], 1)]
        mr = np.array([[P[:, 0].mean(), kat[0][0], P[:, 1].mean()], [P[:, 0].mean(), kat[-1][0], P[:, 1].mean()]]); V = np.r_[V, mr]; c = np.r_[c, [s.TAB * .8, s.ARA * .8]]; k = len(kat) * n; F += [np.stack([np.full(n, k), r, q], 1), np.stack([np.full(n, k + 1), (len(kat) - 1) * n + q, (len(kat) - 1) * n + r], 1)]; F = np.concatenate(F)
        F = F if np.einsum("ij,ij->i", V[F[:, 0]] - mr[0], np.cross(V[F[:, 1]] - mr[0], V[F[:, 2]] - mr[0])).sum() > 0 else F[:, ::-1]
        # kapaklar tek noktaya yelpaze: ayak uzun olduğundan ön/arka ucun ağırlığı köşe başına verilir, ortada kırılma tabanın altında kalır
        s.ek("ayak_taban", V, F, c, s.ayak_W(sd, V)); C = np.c_[P[:, 0] + N[:, 0] * (pad + .0001), np.full(n, .0072), P[:, 1] + N[:, 1] * (pad + .0001)]; vv, ff = At.dikis(V, F, Y.yeniden(C, 150, True), True, .0052, .0034, .0011, .0006); s.ek("ayak_tdikis", vv, ff, np.clip(s.ARA * 1.9 + .10, 0, 1), s.ayak_W(sd, vv)); return pad

    def kur(s, sargi_ust=.40, sargi=True):
        for sd in Y.YON:
            uv = s.ust(sd); pad = s.taban(sd, uv)
            if sargi: y0, n = s.sargi(sd, s.ay + sargi_ust * (s.diz - s.ay)); print(sd, "taban payı %.1f mm" % (pad * 1000), "sargı turu", n)
        return s


if __name__ == "__main__":
    g = sys.argv[1]; r = K.hexc(sys.argv[2]) if len(sys.argv) > 2 else (.165, .205, .37); u = float(sys.argv[3]) if len(sys.argv) > 3 else .40; A = Ayak(g, r).kur(u, u > 0); ag = {}
    for p in A.T.parca: ag[p["ad"]] = ag.get(p["ad"], 0) + len(p["f"])
    print("üçgen", sum(ag.values()), ag); A.T.sade(dict(ayak_ust=1000, ayak_topuk=420)); print("hafif", sum(len(p["f"]) for p in A.T.parca)); A.T.yaz(("acik_" if u > 0 else "yalin_") + g, "ayak")
