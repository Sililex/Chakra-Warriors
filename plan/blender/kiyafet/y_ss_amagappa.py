"""Amagappa — kullanıcının kendi görseli (c91931ca). Sarı yağmurluk: arkada duran kapüşon, sağda üç iri gri düğme, dışa kıvrık geniş lacivert kol ağzı, sağ kolda boş plaka;
etekte kat kat katlanmış kâğıt gibi sivri parçalar; dokulu lacivert kemer, lacivert dik yakalı içlik, bol şalvar ve baldır sargısı, koyu sandalet"""
from ai_kit import *
SARI, SARI_A, SARI_G = H("d99e12"), H("e8b32c"), H("a87208"); LAC, LAC_A, LAC_G = H("26284a"), H("33365c"), H("181a33"); GRI = H("6e727c"); GUM = H("a4a8b2"); KOYU = R(.080, .078, .088)


def kapuson(G, U):
    """arkaya düşmüş kapüşon: enseden çıkıp sırta torba gibi iner, ağzı omuzlara açılır"""
    from scipy.interpolate import CubicSpline
    o, j = G.o, G.j; ny, nz = G.boyun, j["Neck"][2]; na, nr = 110, 26; dg = np.linspace(58, 302, na); a = np.radians(dg); D = np.stack([np.sin(a), 0 * a, np.cos(a)], 1); w = ss(58, 150, 180 - np.abs(180 - dg)); u = np.linspace(0, 1, nr); P = np.zeros((na, nr, 3))
    for i in range(na):
        k = w[i]; rr = np.array([.070, .084 + .020 * k, .098 + .042 * k, .094 + .056 * k, .086 + .044 * k, .080 + .026 * k]); yy = np.array([-.020, .018 + .010 * k, .022 + .012 * k, .000 - .022 * k, -.018 - .075 * k, -.030 - .128 * k - .022 * np.exp(-((dg[i] - 180) / 22) ** 2)]); s = np.linspace(0, 1, 6); P[i] = R(0, 0, nz) + D[i] * (CubicSpline(s, rr)(u) * o)[:, None]; P[i, :, 1] = ny + CubicSpline(s, yy)(u) * o
    P += (D[:, None] * (np.sin(a * 9)[:, None] * .0035 * np.sin(np.pi * u)[None] * o)[..., None])
    for _ in range(5): q = P.reshape(-1, 3); d, fi, wq = U.Y.isaretli(q, 8); P = (q + nrm(U.Y.al(U.Y.n, fi, wq)) * (np.maximum(.008 * o - d, 0) * (d > -.06 * o))[:, None]).reshape(P.shape); P = np.stack([gf(gf(P[..., k], 1.2, axis=0, mode="nearest"), .8, axis=1, mode="nearest") for k in range(3)], 2)
    KW = np.isin(np.arange(U.W.shape[1]), G.kolI); WC = lambda p: (lambda w: w / np.maximum(w.sum(1, keepdims=True), 1e-6))(np.where(KW[None], 0, U.WC(p))); C1, C2 = np.gradient(P, axis=0), np.gradient(P, axis=1); N = nrm(np.cross(C1, C2).reshape(-1, 3)); N = N * np.sign((N * np.repeat(D, nr, 0)).sum()); kaplama(G, "kapuson", P, N, .0060 * o, ton3(SARI, SARI_A, SARI_G)(np.sin(a * 9)[:, None] * .5 * np.ones((1, nr))), SARI_G, WC); G.hedef["kapuson"] = 4200; boru(G, "dikis", P[:, 2], .0032 * o, SARI_G, WC)


def ss_amagappa(G):
    temel(G, LAC, LAC, LAC * .82, pa=.50, yaka=.040); o, T = G.o, G.T; salvar(G, LAC, pa=.50, prof=(.054, .058, .090, .108, .108, .104, .095, .083, .071), kir=KIR2, golge=.42); sandalet(G, KOYU, KOYU, ek=.0120)
    U = ust(G, "ust", SARI, SARI_A, SARI_G, kol=(1.60, 1.60), rl=((.061, .020, 1.2),) * 2, sark=.012, alt=-.034, pay=.0190, kivrim=.0058, ac=lambda y: (.046 * ss(.24, .36, y) - .004, -.046 * ss(.24, .36, y) + .004), tur=70)
    yaka(G, U, SARI, SARI_G, d0=26, boy=.036, on_boy=-.030, alt=-.010, on_alt=-.024, ac=lambda s: .050 + .016 * np.exp(-((s - 55) / 30) ** 2), us=.9, kal=.0070, rmax=.086, itme=.0100); kapuson(G, U)
    izd = lambda q: on_nok(G, [U.Yg], q[:, 0] * o, G.belY + q[:, 1] * o); y = np.linspace(.03, .27, 40); x = -.030 - .034 * ss(.27, .20, y); P, N = izd(np.c_[x, y]); boru(G, "dikis", P + N * .0010 * o, .0030 * o, SARI_G, U.WC); G.hedef["dikis"] = 1800; th = np.linspace(0, 2 * np.pi, 20, endpoint=False)
    for yk in (.232, .160, .088):
        p, N = izd(np.array([[-.040, yk]])); X_ = nrm((X3 - N[0] * (X3 @ N[0]))[None])[0]; dz = duz_izd(p[0] + N[0] * .0010 * o, X_, np.cross(N[0], X_), N[0]); cokgen(G, "dugme", np.c_[np.cos(th), np.sin(th)] * .0155 * o, dz, GRI, U.WC, .0052, bol=3, bomb=.0010); boru(G, "dugme", p[0] + N[0] * .0062 * o + (X_ * np.cos(th)[:, None] + np.cross(N[0], X_) * np.sin(th)[:, None]) * .0125 * o, .0018 * o, GUM, U.WC, True)
    G.hedef["dugme"] = 1800
    for sd in ("Left", "Right"):
        Yk = [kol_kumas(G, U, sd)]; kol_halka(G, sd, 1.475, .036, Yk, .0085, .0060, LAC_A, "kolagzi", U.WC, bom=.0020, na=65, tavan=1.6)
        for dt in (-.115, .085): kol_halka(G, sd, 1.475 + dt, .0030, Yk, .0110, .0040, LAC_G, "kolagzi", U.WC, na=65, tavan=1.6)
    G.hedef["kolagzi"] = 2600; kol_plaka(G, "Right", .46, .68, .55, .50, [kol_kumas(G, U, "Right")], U.WC, GUM, pay=.0045)
    # etek: arka ve yanlar uzun, önü açık; üstünde katlanmış sivri parçalar
    sv = lambda d: np.abs((d + 180) % 360 - 180); E = etek(G, [U.Yg], G.belY - .020 * o, [(30, 330, lambda d: .165 + .200 * ss(40, 130, sv(d)), .013, .055, 150)], SARI, SARI_A, SARI_G, dal=.0060, kalca=.30)[0]; sat = lambda n, k: np.linspace(44 + k, 316 - k, n)
    origami(G, "origami", E, [(.78, sat(10, 34)), (.56, sat(11, 22)), (.34, sat(12, 10)), (.12, sat(13, 2))], SARI_A, SARI_G * 1.12, en=.034, boy=.098, kalk=.018)
    # kemer
    WW = sabit(G, Hips=.75, Spine=.25); y0 = G.belY; Ys = [U.Yg, E.Y]; halka_bel(G, Ys, y0, .046, 15, lambda a, s: .0010 + .0012 * np.abs(np.sin(np.pi * s * 5)), LAC, "kemer", WW, pay=.0100); G.hedef["kemer"] = 2600; Yb = [K.Yuzey(q["v"], q["f"]) for q in T.parca if q["ad"] == "kemer"]
    p, D = govde_nok(G, Yb, [6], y0, .0030); N = D[0]; X_ = np.cross(UP, N); toka(G, p[0], X_, UP, N, .0210, .0260, GUM, WW, k=.0040); G.hedef["tokak"] = 900
    for g in (-24, 26): p, D = govde_nok(G, Yb, [g], y0, .0022); kutu(G, "kopru", p[0], np.cross(UP, D[0]), UP, D[0], 0, 0, 0, .0065, .0260, .0030, LAC_G, WW, .002)


if __name__ == "__main__": calistir("ss_amagappa", ss_amagappa)
