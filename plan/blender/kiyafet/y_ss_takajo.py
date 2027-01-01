"""Takajō — kullanıcının kendi görseli (d97db85c). Kısa kollu, önü açık uzun lacivert gri üst (astarı hardal), sağ kolun arkasında çizgili tüy biçimli parçalar, sağ kolda boş plaka;
önde düğümlü, uçları sırta düşen turuncu boyun bağı; sol elde kalın deri şahinci eldiveni (kayış, püskül), sağda siyah ön kol sargısı; kemer, deri kese, ipli düdük; koyu kahve şalvar, gri baldır sargısı"""
from ai_kit import *
LAC, LAC_A, LAC_G = H("343a50"), H("434a63"), H("212537"); HAR = H("a87a22"); TUR, TUR_A, TUR_G = H("a8421f"), H("c0552c"), H("742a12"); SIY = R(.080, .072, .076); KAH = H("332a2a"); SARG = H("55525a"); DERI, DERI_A, DERI_G = H("6a3a24"), H("80492f"), H("432314"); GUM = H("a9acb4"); ALT = H("c99a34"); ACIK = H("6d7590"); BEYAZ = H("c5c8d2"); KOYU = R(.082, .074, .078)


def tuyler(G, U):
    """sağ kolun arkasından sarkan üst üste dört tüy: ortası damarlı, kenarları açık çizgili"""
    o, T = G.o, G.T; Yr = [kol_kumas(G, U, "Right")]
    for k, (t, q0, L_, en, yz) in enumerate(((.62, -.95, .27, .031, .00), (.50, -1.15, .29, .030, .10), (.38, -1.30, .27, .029, .20), (.26, -1.45, .24, .027, .30))):
        P, D, ek, _ = kol_nok(G, "Right", np.array([t]), np.array([q0]), Yr, .0060 + .0035 * k); w0 = U.WC(P); WS = lambda p, w0=w0: np.repeat(w0, len(p), 0); yon = nrm(R(-.30 + yz, -1, -.34)[None])[0]; X_ = nrm(np.cross(yon, D[0])[None])[0]; N = np.cross(X_, yon); N = N * np.sign(N @ D[0]); s = np.linspace(0, 1, 64); u = np.linspace(-1, 1, 13); g = en * (np.minimum(s / .16, 1) ** .6 * .75 + .25) * np.clip((1 - s) / .30, 0, 1) ** .62 + .0006; bk = P[0] + N * .004 * o + yon * (s[:, None] * L_ * o) - N * ((s ** 1.8) * .020 * o)[:, None]; Q = bk[:, None] + X_[None, None] * (u[None, :, None] * g[:, None, None] * o) + N * ((1 - u[None, :, None] ** 2) * .0045 * o); cz = ((s[:, None] * 15 - np.abs(u)[None] * 1.4) % 1 < .30) & (np.abs(u)[None] > .22) & (np.abs(u)[None] < .92) & (s[:, None] > .22) & (s[:, None] < .90); C = np.where(cz[..., None], BEYAZ, LAC_A * (1 - .06 * k)); C = np.where((np.abs(u)[None] < .10)[..., None], LAC_G, C); vv, ff = Y.levha(Q, .0030 * o); m = Q.shape[0] * Q.shape[1]; cc = np.r_[C.reshape(-1, 3), C.reshape(-1, 3), np.tile(LAC_G, (len(vv) - 2 * m, 1))]; T.ekle("tuy", vv, ff, cc, WS(vv))
    G.hedef["tuy"] = 12000


def boyunbagi(G, U):
    o, T, j = G.o, G.T, G.j; ny, nz = G.boyun, j["Neck"][2]; KW = np.isin(np.arange(U.W.shape[1]), G.kolI); WC = lambda p: (lambda w: w / np.maximum(w.sum(1, keepdims=True), 1e-6))(np.where(KW[None], 0, U.WC(p))); a = np.linspace(0, 2 * np.pi, 90, endpoint=False); on = np.maximum(np.cos(a - .25), 0) ** 3
    for dy, r0, kal, fz in ((.006, .074, .0165, 0), (-.012, .084, .0175, 1.3), (-.028, .092, .0150, 2.6)):
        C = np.stack([np.sin(a) * (r0 + .004 * np.sin(a * 5 + fz)) * o, ny + (dy - (.052 + .5 * abs(dy)) * on + .004 * np.sin(a * 3 + fz)) * o, nz + np.cos(a) * (r0 + .022 * on) * o], 1)
        for _ in range(4): d, fi, w = U.Y.isaretli(C, 8); C = C + nrm(U.Y.al(U.Y.n, fi, w)) * (np.maximum(.006 * o - d, 0) * (d > -.05 * o))[:, None]
        C = gf(C, 1.5, axis=0, mode="wrap"); boru(G, "atki", C, kal * (1 + .10 * np.sin(a * 7 + fz)) * o, TUR * (1 - .06 * (fz > 2)), WC, True)
    p, N = on_nok(G, [U.Y], np.array([.022 * o]), np.array([ny - .072 * o]), .020); p, N = p[0], N[0]; th = np.linspace(-1, 1, 9)
    for an, gn in ((.4, .0165), (-1.0, .0145)): d = X3 * np.cos(an) + UP * np.sin(an); boru(G, "atki", p + d * (th * .024 * o)[:, None], gn * (1 - .45 * th ** 2) * o, TUR_A, WC)
    for x1, L_, fz in ((-.012, .070, 0), (.050, .062, 2)): q = np.linspace(0, 1, 16); k = np.linspace(-1, 1, 7); x = p[0] + (x1 - .022) * q * o; y = p[1] - L_ * q * o; Q, Nn = on_nok(G, [U.Y], x, y, .010); w = (.006 + .016 * q) * o; Pz = Q[:, None] + X3 * (k[None, :, None] * w[:, None, None]) + Nn[:, None] * (np.cos(k * 3 + fz)[None, :, None] * .003 * o); vv, ff = Y.levha(Pz, .0032 * o); T.ekle("atki", vv, ff, TUR, WC(vv))
    G.hedef["atki"] = 5200
    # sırta düşen iki yırtık uç
    p, N = on_nok(G, [U.Y], np.array([.0]), np.array([ny - .030 * o]), .020, arka=True); boru(G, "atki", p[0] + X3 * (th * .022 * o)[:, None], .0170 * (1 - .4 * th ** 2) * o, TUR_A, WC)
    for x0, x1, L_, en, fz in ((.010, .060, .36, .030, .2), (-.012, -.040, .30, .028, 1.9)):
        q = np.linspace(0, 1, 46); k = np.linspace(-1, 1, 15); x = (x0 + (x1 - x0) * q + .008 * np.sin(q * 6 + fz)) * o; y = ny - (.030 + L_ * q) * o; Q, Nn = on_nok(G, [U.Yg], x, y, 0, arka=True); z = gf(np.minimum.accumulate(Q[:, 2]), 3, mode="nearest") - (.016 + .010 * np.sin(q * 7 + fz) * q + .010 * q) * o; w = en * (.45 + .55 * ss(0, .3, q)) * o; yr = np.abs(((k * 3.1 + fz) % 1) - .5) * .085 + .018 * k; Pz = np.stack([np.stack([x + kk * w, y - ss(.72, 1, q) * yy * o, z - .0045 * o * np.sin(kk * 4 + q * 8 + fz)], 1) for kk, yy in zip(k, yr)], 1); vv, ff = Y.levha(Pz, .0032 * o); T.ekle("serit", vv, ff, G.boya(vv, ff, TUR, .7, .010), WC(vv))
    G.hedef["serit"] = 2800


def sahinci(G):
    """sol elde kalın deri eldiven: parmaklı el, dirseğe doğru açılan geniş konç, kayış, sarkan ip ve püskül"""
    o, T = G.o, G.T; WT = lambda p: Y.agirlik_kop(T, p, T.v, T.W); eldiven(G, DERI, uz=.30, geri=.050, pay=.0052, yanlar=("Left",), koyu=.7); Yk = [kol_yuz(G)]; na, nt = 49, 16; q = np.linspace(0, 2 * np.pi, na); t = np.linspace(1.30, 1.985, nt); Tt, Qq = np.meshgrid(t, q); P, D, ek, sh = kol_nok(G, "Left", Tt, Qq, Yk); pay = np.interp(t, [1.30, 1.45, 1.75, 1.985], [.034, .026, .013, .0075])
    P = P.reshape(na, nt, 3) + D.reshape(na, nt, 3) * ((pay[None] + .0030 * np.sin(q * 5)[:, None] * ss(1.8, 1.3, t)[None]) * o)[..., None]; P[-1] = P[0]; P = np.stack([gf(P[..., k], 1.0, axis=1, mode="nearest") for k in range(3)], 2); kaplama(G, "konc", P, D, .0070 * o, ton3(DERI, DERI_A, DERI_G)(np.sin(Qq * 5) * .5), DERI_G, WT); G.hedef["konc"] = 2600; boru(G, "kayis2", P[:-1, 1] + D.reshape(na, nt, 3)[:-1, 1] * .001 * o, .0034 * o, DERI_G, WT, True)
    i = 5
    for k_, r_ in ((11, .0050), (12, .0044)): boru(G, "kayis2", P[:-1, k_] + D.reshape(na, nt, 3)[:-1, k_] * .003 * o, r_ * o, DERI_G * 1.2, WT, True)
    m = P[8, 11] + D.reshape(na, nt, 3)[8, 11] * .010 * o; w0 = WT(m[None]); WS = lambda p: np.repeat(w0, len(p), 0); th = np.linspace(0, 2 * np.pi, 16, endpoint=False); d8 = D.reshape(na, nt, 3)[8, 11]; X_ = nrm(np.cross(UP, d8)[None])[0]; boru(G, "tokak", m + (X_ * np.cos(th)[:, None] + UP * np.sin(th)[:, None]) * .0100 * o, .0026 * o, ALT, WS, True); s = np.linspace(0, 1, 12); boru(G, "kayis2", m - UP * ((.010 + .055 * s) * o)[:, None] + X_ * (np.sin(s * 5) * .004 * o)[:, None], .0030 * o, DERI, WS); e = m - UP * .065 * o; boru(G, "tokak", e - UP * (np.linspace(0, .010, 4)[:, None] * o), .0062 * o, ALT, WS)
    for a in np.linspace(0, 2 * np.pi, 7, endpoint=False): dd = R(np.cos(a), 0, np.sin(a)); boru(G, "kayis2", e - UP * (np.linspace(.008, .056, 6)[:, None] * o) + dd * (np.linspace(.0030, .0085, 6)[:, None] * o), .0030 * o, DERI_A, WS)
    q = np.linspace(0, 1, 26); A, B = P[8, 11], P[8, 2]; boru(G, "kayis2", A + (B - A) * q[:, None] - UP * (np.sin(np.pi * q) * .040 * o)[:, None] + d8 * (np.sin(np.pi * q) ** .5 * .012 * o)[:, None], .0030 * o, DERI_G, WT); G.hedef["kayis2"] = 3600


def ss_takajo(G):
    temel(G, SIY, KAH, SARG, pa=.52, yaka=-.020); o, T = G.o, G.T; boyun_ten(G); G.kol_sargi(SIY * 1.25, 1.28, 1.97, 8, yanlar=("Right",)); salvar(G, KAH, pa=.52, prof=(.055, .058, .092, .112, .113, .106, .096, .083, .071), kir=KIR1, golge=.42); sandalet(G, KOYU, KOYU, ek=.0120)
    U = ust(G, "ust", LAC, LAC_A, LAC_G, kol=(.72, .72), rl=((.060, .016, 1.2),) * 2, alt=-.034, pay=.0170, kivrim=.0050, ic=HAR, ac=lambda y: (.007 + .040 * ss(.13, .34, y), -.007 - .040 * ss(.13, .34, y)), tur=65)
    E = etek(G, [U.Yg], G.belY - .020 * o, [(6, 354, lambda d: .235 + .030 * ss(60, 180, 180 - np.abs(180 - d)), .012, .040, 220)], LAC, LAC_A, LAC_G, ic=HAR, dal=.0085, kalca=.25)[0]
    kenarlar(G, U, lambda P: (np.abs(P[:, 0]) < .075 * o) & (P[:, 2] > G.j["Neck"][2]) & (P[:, 1] < G.boyun - .03 * o), .0020, .0028, ACIK); [boru(G, "biye", E.P[i, 2:], .0028 * o, ACIK, E.WC) for i in (0, -1)]; boru(G, "dikis", E.P[:, -3], .0016 * o, LAC_G, E.WC); G.hedef["dikis"] = 1200
    yaka(G, U, LAC, LAC_G * 1.3, d0=36, boy=.050, ac=lambda s: .020 + .026 * ss(100, 36, s), kose=.010, us=1.1, alt=-.020, on_alt=-.040)
    kol_plaka(G, "Right", .30, .55, .25, .62, [kol_kumas(G, U, "Right")], U.WC, GUM, pay=.0045); tuyler(G, U); boyunbagi(G, U); sahinci(G)
    # kemer, toka, kese, düdük
    WW = sabit(G, Hips=.75, Spine=.25); y0 = G.belY; Ys = [U.Yg, E.Y]; halka_bel(G, Ys, y0, .032, 7, lambda a, s: .0014 * np.sin(np.pi * s), H("3a2a26"), "kemer", WW, pay=.0095); G.hedef["kemer"] = 1800; Yb = [K.Yuzey(q["v"], q["f"]) for q in T.parca if q["ad"] == "kemer"]; p, D = govde_nok(G, Yb, [2], y0, .0030); toka(G, p[0], X3, UP, Z3, .0200, .0205, GUM, WW, k=.0034)
    p, X_, N = canta(G, Yb + [E.Y], -52, y0 - .070 * o, .036, .038, .014, DERI, WW, kapak=.46); boru(G, "kayis2", p + X_ * .030 * o + UP * (np.linspace(.036, .078, 8)[:, None] * o) - N * (np.linspace(0, .010, 8)[:, None] * o), .0042 * o, DERI_G, WW); boru(G, "kayis2", p - X_ * .030 * o + UP * (np.linspace(.036, .078, 8)[:, None] * o) - N * (np.linspace(0, .010, 8)[:, None] * o), .0042 * o, DERI_G, WW); boru(G, "kayis2", p + N * .0185 * o + UP * (np.linspace(.006, -.022, 6)[:, None] * o), np.linspace(.0045, .0085, 6) * o, DERI_A, WW); kutu(G, "tokak", p, X_, UP, N, 0, .006, .0170, .0055, .0055, .0040, ALT, WW, .002)
    pp, D = govde_nok(G, Yb + [E.Y], [-19, -13, -16], np.array([y0 - .014 * o, y0 - .014 * o, y0 - .098 * o]), .0075); q = np.linspace(0, 1, 14)[:, None]; [boru(G, "kayis2", pp[i] + (pp[2] - pp[i]) * q + D[2] * np.sin(np.pi * q) * .006 * o, .0026 * o, DERI, WW) for i in (0, 1)]; e = pp[2]; boru(G, "tokak", e - UP * (np.linspace(0, .036, 7)[:, None] * o) + D[2] * .004 * o, np.array([.0050, .0085, .0085, .0085, .0085, .0085, .0080]) * o, ALT, WW); kutu(G, "tokak", e, np.cross(UP, D[2]), UP, D[2], 0, -.016, .0125, .0042, .0060, .0010, DERI_G, WW, .0005); G.hedef["tokak"] = 1800


if __name__ == "__main__": calistir("ss_takajo", ss_takajo)
