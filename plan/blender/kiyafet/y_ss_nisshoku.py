"""Nisshoku — kullanıcının kendi görseli (58eef6bf). Krem, kısa ve geniş kollu gömlek; sırtında turuncu halkalı, altın ışınlı kara güneş; siyah dik yaka,
kat kat siyah kuşak üstünde burgulu kiremit kuşak (uçları saçaklı), iki yanı yırtmaçlı etek; koyu bol şalvar, krem baldır sargısı, kahve ön kol sargısı, siyah parmaksız eldiven, sağ kolda boş plaka"""
from ai_kit import *
KREM, KREM_A, KREM_G = H("b8a78c"), H("c9b99f"), H("8a7a63"); SIY, SIY_A, SIY_G = H("232023"), H("332f33"), H("141214"); KIR, KIR_A, KIR_G = H("8e3622"), H("a5462f"), H("632213"); GRI = H("352c2d"); SARG = H("d8c9ab"); KAH = H("4a2c22"); TUR = H("d8641f"); ALT = H("d99a2b"); LEV = H("a9acb2"); KOYU = R(.080, .072, .074)


def gunes(G, U):
    o = G.o; m = np.array([0, G.belY + .186 * o]); izd = lambda q: on_nok(G, [U.Yg], q[:, 0], q[:, 1], .0004, arka=True); a = np.linspace(0, 2 * np.pi, 48, endpoint=False); R_ = .056 * o
    cokgen(G, "gunes", m + np.c_[np.cos(a), np.sin(a)] * R_, izd, SIY_G, U.WC, .0036, bol=7)
    P, N = izd(m + np.c_[np.cos(a), np.sin(a)] * R_ * 1.03); boru(G, "halka2", P + N * .0014 * o, .0044 * o, TUR, U.WC, True)
    for k in range(22):
        b = 2 * np.pi * k / 22; u, w = np.array([np.cos(b), np.sin(b)]), np.array([-np.sin(b), np.cos(b)]); r0, r1 = R_ * 1.16, R_ * (1.92 if k % 2 == 0 else 1.62); g = .0040 * o; q = m + np.array([u * r0 - w * g * .55, u * (r0 + (r1 - r0) * .3) - w * g, u * r1, u * (r0 + (r1 - r0) * .3) + w * g, u * r0 + w * g * .55]); cokgen(G, "isin", q, izd, ALT, U.WC, .0030, bol=3)
    G.hedef.update(gunes=1500, isin=2200, halka2=700)


def ss_nisshoku(G):
    temel(G, SIY_G, GRI, SARG, pa=.52, yaka=.030); o, T = G.o, G.T; G.kol_sargi(KAH, 1.16, 1.86, 8); eldiven(G, SIY, uz=.074, geri=.060); salvar(G, GRI, pa=.52, prof=(.055, .058, .092, .114, .116, .108, .096, .083, .071), kir=KIR2); sandalet(G, KOYU, KOYU, ek=.0120)
    U = ust(G, "ust", KREM, KREM_A, KREM_G, kol=(1.02, 1.02), rl=((.058, .044, 1.35),) * 2, sark=.030, alt=-.034, pay=.0165, kivrim=.0052, tur=70); gunes(G, U)
    E = etek(G, [U.Yg], G.belY - .020 * o, [(-80, 80, lambda d: .212 + .016 * ss(30, 80, np.abs(d)), .012, .022, 110), (104, 256, lambda d: .214 + .010 * ss(180, 250, d), .012, .022, 100)], KREM, KREM_A, KREM_G, dal=.0065, kalca=.25)
    for e in E:
        w_ = e.P[:, -4]; boru(G, "dikis", w_ + nrm(w_ * [1, 0, 1]) * .0062 * o * 0 + 0, .0016 * o, KREM_G, e.WC); [boru(G, "dikis", e.P[i, 1:], .0030 * o, KREM_G, e.WC) for i in (0, -1)]; boru(G, "dikis", e.P[:, -1], .0032 * o, KREM_G, e.WC)
    yk, D, WC = yaka(G, U, SIY, SIY_G, d0=13, boy=.082, ac=lambda s: .012 + .012 * ss(110, 13, s), kose=.006, us=1.3); y = np.linspace(G.belY + .02 * o, G.boyun - .040 * o, 44); P, N = on_nok(G, [U.Yg], 0 * y, y, .0010); boru(G, "dikis", P, .0026 * o, KREM_G, U.WC); G.hedef["dikis"] = 4200
    # kuşaklar
    WW = sabit(G, Hips=.72, Spine=.28); y0 = G.belY; Ys = [U.Yg] + [e.Y for e in E]; na, nr = 200, 34; aa = np.linspace(0, 2 * np.pi, na, endpoint=False)[:, None]; s = np.linspace(0, 1, nr)[None]; ph = lambda a, s: s * 4 + .35 * np.sin(a + 2.2) + .12 * np.sin(3 * a); C = ton3(SIY, SIY_A, SIY_G)(np.cos(2 * np.pi * ph(aa, s)) * .7)
    halka_bel(G, Ys, y0, .098, nr, lambda a, s: .003 + .0068 * np.abs(np.sin(np.pi * ph(a, s))) ** .55, C, "kusak", WW, pay=.0060, egim=.006, faz=1.0); Yb = [K.Yuzey(q["v"], q["f"]) for q in T.parca if q["ad"] == "kusak"]
    ph2 = lambda a, s: s * 1.6 + a * 1.9; C2 = ton3(KIR, KIR_A, KIR_G)(np.cos(2 * np.pi * ph2(aa, s)) * .8); halka_bel(G, Yb, y0 - .012 * o, .036, nr, lambda a, s: .002 + .0085 * np.sin(np.pi * np.clip(s, .04, .96)) ** .6 * (.72 + .28 * np.abs(np.sin(np.pi * ph2(a, s)))), C2, "kusak2", WW, pay=.0030, egim=.014, faz=2.4); G.hedef.update(kusak=5200, kusak2=4200)
    # sağ arkada düğüm + saçaklı iki uç
    Yb2 = Yb + [K.Yuzey(q["v"], q["f"]) for q in T.parca if q["ad"] == "kusak2"]; p, D = govde_nok(G, Yb2, [-138], y0 - .010 * o, .008); N = D[0]; X_ = np.cross(UP, N); th = np.linspace(-1, 1, 9)
    for an, gn in ((.9, .0165), (-.7, .0150)): d = X_ * np.cos(an) + UP * np.sin(an); boru(G, "dugum", p[0] + d * (th * .026 * o)[:, None] + N * ((1 - th ** 2) * .008 * o)[:, None], gn * (1 - .55 * th ** 2) * o, KIR, WW)
    G.hedef["dugum"] = 900; Wu = etek_w(G, y0 - .02 * o, WW); S2 = [e.Y for e in E] + [G.pant[3]] + Yb
    for g0, g1, L_, en, fz in ((-134, -122, .46, .034, 0), (-146, -152, .37, .031, 1.7)):
        P = uc(G, S2, g0, g1, y0 - .012 * o, L_, en, KIR, Wu, pay=.0165, dal=.006, faz=fz, yirt=.050, egri=.35, nw=17, nv=54)
    G.hedef["serit"] = 3200
    # sağ üst kolda bant + boş plaka (gömleğin üstünde)
    gm = (U.v[:, 0] < -.172 * o) & (U.t > .12); Yk = [K.Yuzey(U.v, U.f[gm[U.f].all(1)])]
    for t in (.50, .575, .65): kol_halka(G, "Right", t, .0150, Yk, .0040, .0036, SIY, "bant2", U.WC, na=61)
    G.hedef["bant2"] = 900; kol_plaka(G, "Right", .48, .67, -.15, .46, Yk, U.WC, LEV, pay=.0125)


if __name__ == "__main__": calistir("ss_nisshoku", ss_nisshoku)
