"""Suishō — kullanıcının kendi görseli (c919c59f). Mor dik yakalı ceket, baklava düğmeler; sol kol omuzdan bileğe pembe kristal pullu, sağ kol kısa, altında fileli içlik ve boş plakalı bant;
önde düğümlü leylak kuşak, solda mor etek parçası; koyu cepli pantolon, leylak baldır sargısı, koyu sandalet. (Görseldeki dev kristal kalkan jutsudur, kıyafete girmez.)"""
from ai_kit import *
MOR, MOR_A, MOR_G = H("3a2446"), H("4d3160"), H("241530"); LEY, LEY_A, LEY_G = H("8f74a0"), H("a68cb6"), H("665076"); GRI = H("38343d"); PEM = [H("b75fc4"), H("cf7fd6"), H("9a4bb0"), H("e2a6e6"), H("a85fd0")]; GUM = H("c9c6d2"); LEV = H("a9acb4"); FILE = H("1c181e"); KOYU = R(.082, .076, .086)


def ss_suisho(G):
    temel(G, MOR_G, GRI, LEY, pa=.46, yaka=.028); o, T = G.o, G.T; WT = lambda p: Y.agirlik_kop(T, p, T.v, T.W); salvar(G, GRI, pa=.46, prof=(.050, .053, .072, .088, .092, .092, .086, .078, .070), kir=KIR3, golge=.42); sandalet(G, KOYU, KOYU, ek=.0120)
    U = ust(G, "ust", MOR, MOR_A, MOR_G, kol=(1.86, .46), rl=((.056, .006, 1.5), (.061, .016, 1.2)), alt=-.004, pay=.0170, etek_ac=.014, kivrim=.0050, tur=65, kes=lambda v: np.where(np.abs(v[:, 0]) < .168 * o, v[:, 1] - G.belY - (.016 - .018 * ss(.05, .13, np.abs(v[:, 0]) / o)) * o, .05)); izd = lambda q: on_nok(G, [U.Yg], q[:, 0] * o, G.belY + q[:, 1] * o)
    yk, D, WC = yaka(G, U, MOR, MOR_G * 1.3, d0=12, boy=.088, ac=lambda s: .020 + .020 * ss(100, 12, s), kose=.010, us=1.3); kenarlar(G, U, lambda P: P[:, 1] < G.boyun - .06 * o, .0040, .0022, MOR_G, "dikis"); y = np.linspace(.022, .335, 40); P, N = izd(np.c_[.016 + 0 * y, y]); boru(G, "dikis", P + N * .0008 * o, .0028 * o, MOR_G, U.WC); G.hedef["dikis"] = 1800
    for yk_ in (.250, .180, .112, .046): p, N = izd(np.array([[.016, yk_]])); X_ = nrm((X3 - N[0] * (X3 @ N[0]))[None])[0]; U_ = np.cross(N[0], X_); d = (X_ + U_) / 2 ** .5; e = np.cross(N[0], d); kutu(G, "dugme", p[0], d, e, N[0], 0, 0, .0030, .0085, .0085, .0040, GUM, U.WC, .0032)
    G.hedef["dugme"] = 500
    # göğüste ışık kırılması: yatık açık mor yüzeyler
    for q in ([(.050, .215), (.074, .262), (.082, .240), (.060, .180)], [(.092, .190), (.112, .232), (.108, .170)], [(.046, .098), (.082, .128), (.074, .086)], [(.088, .110), (.108, .134), (.106, .078), (.094, .066)]): cokgen(G, "isik", q, izd, H("6a4784"), U.WC, .0014, bol=3)
    for q, c in (([(.054, .208), (.072, .248), (.075, .240), (.057, .200)], H("7fb0c8")), ([(.057, .200), (.075, .240), (.078, .232), (.060, .192)], H("d59a6a"))): cokgen(G, "isik", q, izd, c, U.WC, .0026, bol=2)
    G.hedef["isik"] = 700
    # kristal pullar: omuzdan bileğe büyüyüp kalkar
    r = np.random.default_rng(7); Yk = [kol_kumas(G, U, "Left")]; tt = np.linspace(.16, 1.76, 19)
    for i, t in enumerate(tt):
        k = i / 18; n = 8 if t > .3 else 5
        for q in np.linspace(-1.35, 2.15, n) + (i % 2) * .24 - .12:
            if r.random() < .07 + .20 * (1 - k): continue
            P, D, ek, _ = kol_nok(G, "Left", np.array([t]), np.array([q + r.uniform(-.06, .06)]), Yk, .0005); e = np.cross(ek[0], D[0]); b = r.uniform(.85, 1.2); yon = nrm((ek[0] + e * r.uniform(-.18, .18))[None])[0]; kristal(G, "kristal", P[0], yon, np.cross(D[0], yon), D[0], (.030 + .024 * k) * b, (.0085 + .0045 * k) * b, .0045 + .0170 * k ** 1.5 * r.uniform(.6, 1.3), .0050 + .002 * k, PEM[r.integers(5)], U.WC)
    for x, y in ((.062, .300), (.082, .312), (.100, .296), (.118, .306), (.074, .280), (.096, .270), (.120, .276), (.052, .276), (.110, .250), (.134, .262)): p, N = izd(np.array([[x, y]])); X_ = nrm((X3 * .8 - UP * .6 - N[0] * ((X3 * .8 - UP * .6) @ N[0]))[None])[0]; kristal(G, "kristal", p[0], X_, np.cross(N[0], X_), N[0], .024, .0072, .003, .0045, PEM[r.integers(5)], U.WC)
    G.hedef["kristal"] = 9000
    # sağ kol: file + bant + boş plaka
    Yr = [kol_yuz(G)]; s = np.linspace(0, 1, 60)
    for k in range(9):
        for yon in (1, -1): P, D, _, _ = kol_nok(G, "Right", .34 + .62 * s, 2 * np.pi * k / 9 + yon * s * 3.4, Yr, .0016); boru(G, "file", P, .0014 * o, FILE, WT)
    kol_halka(G, "Right", .97, .0036, Yr, .0030, .0026, FILE, "bant2", WT); G.hedef["file"] = 5200
    for t in (.63, .70, .77): kol_halka(G, "Right", t, .0135, Yr, .0062, .0040, H("2c2832"), "bant2", WT)
    G.hedef["bant2"] = 900; kol_plaka(G, "Right", .605, .795, .45, .72, Yr, WT, LEV, pay=.0125)
    # leylak kuşak, düğüm, uçlar, soldaki mor parça
    WW = sabit(G, Hips=.80, Spine=.20); y0 = G.belY - .040 * o; Ys = [G.pant[3], T.Y]; na, nr = 200, 26; aa = np.linspace(0, 2 * np.pi, na, endpoint=False)[:, None]; s = np.linspace(0, 1, nr)[None]; ph = lambda a, s: s * 2.6 + .34 * np.sin(a + 1.6) + .12 * np.sin(3 * a); C = ton3(LEY, LEY_A, LEY_G)(np.cos(2 * np.pi * ph(aa, s)) * .7)
    E = etek(G, Ys, y0 - .004 * o, [(48, 122, lambda d: .098 + .020 * ss(60, 120, d), .012, .020, 44)], MOR, MOR_A, MOR_G, dal=.004, kalca=.3, ucgen=2200)[0]; boru(G, "dikis", E.P[:, -1], .0026 * o, MOR_G, E.WC)
    halka_bel(G, Ys + [E.Y], y0, .066, nr, lambda a, s: .003 + .0060 * np.abs(np.sin(np.pi * ph(a, s))) ** .55, C, "kusak", WW, pay=.0150, egim=.004); G.hedef["kusak"] = 4200; Yb = [K.Yuzey(q["v"], q["f"]) for q in T.parca if q["ad"] == "kusak"]; p, D = govde_nok(G, Yb, [-20], y0 + .004 * o, .0080); N = D[0]; X_ = np.cross(UP, N); th = np.linspace(-1, 1, 9)
    for an, gn in ((1.3, .0170), (-.35, .0155)): d = X_ * np.cos(an) + UP * np.sin(an); boru(G, "dugum", p[0] + d * (th * .028 * o)[:, None] + N * ((1 - th ** 2) * .008 * o)[:, None], gn * (1 - .5 * th ** 2) * o, LEY, WW)
    G.hedef["dugum"] = 900; Wu = pant_w(G, y0, WW); [uc(G, [G.pant[3]] + Yb, g0, g1, y0 - .002 * o, L_, en, LEY, Wu, pay=.0150, dal=.007, faz=fz, egri=.5, nv=48) for g0, g1, L_, en, fz in ((-23, -30, .33, .030, .3), (-17, -20, .42, .023, 2.0))]; G.hedef["serit"] = 2400
    # sol uyluk paneli + dikişler
    WP = lambda p: Y.agirlik_kop(T, p, G.pant[0], G.pant[2]); Yp = [G.pant[3]]; dz = R(.052, .050, .058)
    for sg in (1, -1): kx = abs(G.j["LeftLowerLeg"][0]); q = np.array([(-.042, .060), (.050, .085), (.054, .155), (-.030, .140)]) * o; q = np.r_[q, q[:1]]; L = np.concatenate([a + (b - a) * np.linspace(0, 1, 14, endpoint=False)[:, None] for a, b in zip(q[:-1], q[1:])]); P, N = on_nok(G, Yp, sg * (kx + L[:, 0]), G.diz + L[:, 1], .0008); boru(G, "pdikis", P, .0021 * o, dz, WP, True)
    G.hedef["pdikis"] = 1200


if __name__ == "__main__": calistir("ss_suisho", ss_suisho)
