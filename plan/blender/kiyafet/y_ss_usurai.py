"""Usurai — kullanıcının kendi görseli (cee9694b). Lacivert, yandan kapanan ceket: sol yarısı gümüş / buz mavisi kırık parçalar;
sağ kol uzun, sol kol kısa; dik geniş yaka içi buz mavisi; altıgen tokalı kemer, yan çanta; koyu pantolon, açık gri baldır sargısı, solda siyah kol sargısı"""
from ai_kit import *
LAC, LAC_A, LAC_G = H("1f2348"), H("2b3060"), H("121530"); BUZ = H("6fc0cc"); GUM = H("9cadcc"); GUM2 = H("8293b6"); BEYAZ = H("c6d2e4"); GRI = H("37353d"); SARG = H("b9b8bd"); KOYU = R(.082, .076, .080); KEM = H("2b2a30"); SIY = R(.07, .068, .075)


def ss_usurai(G):
    temel(G, SIY, GRI, SARG, pa=.50, yaka=.034); G.kol_sargi(H("26242b"), 1.30, 1.96, 7, yanlar=("Left",)); salvar(G, GRI, pa=.50, prof=(.050, .053, .070, .086, .088, .088, .084, .077, .070), kir=KIR2); sandalet(G, KOYU, KOYU * 1.05, ek=.0120); o, T = G.o, G.T
    U = ust(G, "ust", LAC, LAC_A, LAC_G, kol=(.86, 1.90), rl=((.055, .018, 1.4), (.049, .003, 1.5)), alt=-.030, pay=.0150, kivrim=.0050, tur=70); izd = aci_izd(G, [U.Yg]); sx = lambda y: .004 + .030 * ss(.02, .30, y)
    E = etek(G, [U.Y], G.belY - .019 * o, [(-172, 6, lambda d: .168 + .012 * ss(-20, 6, d), .010, .012, 96), (-14, 192, lambda d: .158 + .040 * np.exp(-((d + 14) / 45) ** 2) + .010 * ss(80, 190, d), .017, .014, 110)], LAC, LAC_A, LAC_G, dal=.0055, kalca=.25)
    RN = [GUM, GUM2, BEYAZ, GUM, BUZ, GUM2, BEYAZ]
    kirik(G, "buz", (0, .34, .02, .40), lambda m: (m[:, 0] > sx(m[:, 1]) + .010) & (m[:, 0] < .24) & (m[:, 1] > .022) & (m[:, 1] < np.where(m[:, 0] > .15, .13, .315)) & (m[:, 0] > sx(m[:, 1]) + .012 + .016 * np.abs(np.sin(m[:, 1] * 26))), izd, U.WC, RN, .034, tohum=4)
    ez = etek_izd(G, E[1]); kirik(G, "buz", (-.02, .30, .03, .20), lambda m: (m[:, 0] > -.020) & (m[:, 0] < .235) & (m[:, 1] > .034) & (m[:, 1] < .138 + .036 * np.exp(-((m[:, 0] + .03) / .06) ** 2)), ez, E[1].WC, RN, .034, tohum=9, kay=-.8, pay_=.0060)
    Yk = [U.Y]
    def kizd(q): P, D, ek, _ = kol_nok(G, "Left", q[:, 1], q[:, 0] / .062, Yk); y = U.Y; fi = y.yakin(P); N = nrm(y.al(y.n, fi[1], fi[2])); return P, np.where(((N * D).sum(1) < 0)[:, None], -N, N)
    kiz2 = lambda q: kizd(np.c_[np.clip(q[:, 0], -.10, .10), np.clip(q[:, 1] / .20, .02, .815)]); kirik(G, "buz", (-.09, .10, .0, .165), lambda m: (m[:, 1] > .012) & (m[:, 1] < .158) & (np.abs(m[:, 0] - .004) < .080), kiz2, U.WC, RN, .034, tohum=5)
    # kapanış çizgisi + mandallar + etek kenarı
    y = np.linspace(.03, .352, 50); P, N = izd(np.c_[sx(y), y]); boru(G, "biye", P + N * .0030 * o, .0032 * o, GUM, U.WC)
    for k in (.335, .272, .205, .110): P, N = izd(np.array([[sx(k) - .010, k], [sx(k) + .004, k]])); X_ = nrm((P[1] - P[0])[None])[0]; kutu(G, "tokak", P[0], X_, np.cross(N[0], X_), N[0], 0, 0, .0045, .0155, .0052, .0030, GUM, U.WC); kutu(G, "tokak", P[0], X_, np.cross(N[0], X_), N[0], .010, 0, .0070, .0030, .0032, .0020, GUM2 * .6, U.WC)
    Pe = E[1].P; n = Pe.shape[0]; L = np.r_[Pe[0, 2:], Pe[1:76, -1]]; boru(G, "biye", L + nrm(L * [1, 0, 1]) * .001 * o, .0034 * o, GUM, E[1].WC)
    yk, D, WC = yaka(G, U, LAC, BUZ, d0=9, boy=.088, ac=lambda s: .020 + .018 * ss(100, 9, s), kose=.010, us=1.3); boru(G, "biye", yk[0], .0030 * o, GUM, WC)
    # kemer + altıgen toka + çanta
    WW = sabit(G, Hips=.75, Spine=.25); Ys = [U.Yg] + [e.Y for e in E]; y0 = G.belY - .010 * o; Pb, r, _, _, _ = halka_bel(G, Ys, y0, .034, 7, lambda a, s: .0015 * np.sin(np.pi * s), KEM, "kemer", WW, pay=.0100); G.hedef["kemer"] = 1800; Yb = [K.Yuzey(q["v"], q["f"]) for q in T.parca if q["ad"] == "kemer"]
    a = np.arange(6) * np.pi / 3; p, N = on_nok(G, Yb, np.array([.004 * o]), np.array([y0]), .0040); N = nrm((N * [1, 0, 1]))[0]; bz = duz_izd(p[0], np.cross(UP, N), UP, N)
    for r_, k_, c_ in ((.028, .0050, GUM2), (.0205, .0085, BEYAZ)): cokgen(G, "tokak", np.c_[np.cos(a), np.sin(a)] * r_ * o, bz, c_, WW, k_, bol=2)
    canta(G, Yb, -78, y0 - .030 * o, .026, .040, .015, H("2a282d"), WW, dugme=GUM); G.hedef["tokak"] = 1800


if __name__ == "__main__": calistir("ss_usurai", ss_usurai)
