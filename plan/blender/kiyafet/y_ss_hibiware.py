"""Hibiware — kullanıcının kendi görseli (d8399bba). Omuzu taşan kolsuz koyu yelek, solunda kor kırmızısı çatlaklar; turuncu dik yaka, üç yatay bant kapama;
hardal kuşak + eğik demir toka, gri kenarlı kısa etek; kızıl bol şalvar, koyu baldır sargısı; iplerle bağlı kemik kolluklar, sol pazıda boş plakalı bant"""
from ai_kit import *
KARA, KARA_A, KARA_G = H("2b2426"), H("3a3133"), H("191416"); KOR = H("d8391f"); TUR = H("b5411f"); GRI = H("6a6364"); HAR, HAR_A, HAR_G = H("b88f42"), H("cda759"), H("8a662a"); KIZIL = H("7c2425"); KEMIK = H("d8c9a8"); PAS = H("7a4a28"); SARG = H("2f2b2d"); IP = R(.07, .062, .062); DEMIR = H("5b5250"); LEV = H("a7a9ae"); KOYU = R(.085, .078, .080)
GOV = [[(650, 212), (652, 238), (645, 262), (638, 295), (625, 325), (612, 372), (605, 400), (585, 425), (575, 450)], [(618, 232), (650, 240)], [(652, 238), (690, 242), (712, 216)], [(690, 242), (694, 262), (716, 254)], [(694, 262), (690, 300)], [(640, 290), (600, 292), (565, 318)], [(612, 372), (580, 385), (550, 388)], [(605, 400), (640, 398), (670, 412), (682, 435), (694, 464)], [(640, 398), (668, 375), (660, 345), (650, 338)], [(668, 375), (690, 362)], [(682, 435), (655, 458)]]
ETK = [[(606, 560), (632, 590), (636, 618), (624, 640), (642, 672)], [(636, 618), (662, 626), (690, 606), (686, 572)], [(690, 606), (712, 626), (722, 604)], [(712, 626), (704, 652), (716, 676)], [(704, 652), (690, 660)]]


def kirikli(L, r, n=6):
    """köşeler arasında hafif zikzak: çatlak çizgisi"""
    L = np.asarray(L, float); O = []
    for a, b in zip(L[:-1], L[1:]): t = np.linspace(0, 1, n, endpoint=False)[:, None]; d = b - a; O.append(a + d * t + np.array([-d[1], d[0]]) / (np.linalg.norm(d) + 1e-9) * r.uniform(-1, 1, (n, 1)) * 1.3 * (t > 0))
    return np.r_[np.concatenate(O), L[-1:]]


def ss_hibiware(G):
    o, T = G.o, G.T; temel(G, KARA_G, KIZIL, SARG, pa=.54, yaka=-.012); boyun_ten(G); salvar(G, KIZIL, pa=.54, prof=(.060, .064, .092, .110, .112, .106, .096, .083, .071), kir=KIR3, golge=.34); sandalet(G, KOYU, KOYU, kayislar=((.105, .0230, .20), (.060, .0200, .30)), ek=.0125); T = G.T; r = np.random.default_rng(3)
    U = ust(G, "ust", KARA, KARA_A, KARA_G, alt=-.034, pay=.0180, omuz=.034, yan_pay=.020, kivrim=.0040, ac=lambda y: (.052 * ss(.30, .40, y) - .004, -.052 * ss(.30, .40, y) + .004), tur=50); izd = aci_izd(G, [U.Yg])
    E = etek(G, [U.Y], G.belY - .024 * o, [(-172, 5, lambda d: .150 + 0 * d, .012, .024, 96), (-10, 192, lambda d: .152 + 0 * d, .019, .024, 110)], KARA, KARA_A, KARA_G, dal=.0060, kalca=.25)
    for e in E: L = e.P[:, -1]; boru(G, "biye", L, .0052 * o, GRI, e.WC)
    boru(G, "biye", E[1].P[0], .0040 * o, GRI, E[1].WC); y = np.linspace(.02, .318, 44); P, N = izd(np.c_[0 * y, y]); boru(G, "biye", P + N * .001 * o, .0036 * o, GRI, U.WC)
    # çatlaklar
    ez = etek_izd(G, E[1])
    for L in GOV: q = kirikli(L, r); u = np.c_[(q[:, 0] - 520) / 220 * .172, .030 + (470 - q[:, 1]) / 260 * .292]; P, N = izd(u); s = np.linspace(0, 1, len(P)); boru(G, "catlak", P + N * .0006 * o, (.0040 - .0022 * s + .0008 * r.uniform(-1, 1, len(P))) * o, KOR, U.WC)
    for L in ETK: q = kirikli(L, r); P, N = ez(np.c_[(q[:, 0] - 512) / 220 * .172, (q[:, 1] - 545) / 136 * ez.top]); s = np.linspace(0, 1, len(P)); boru(G, "catlak", P + N * .0078 * o, (.0040 - .0018 * s) * o, KOR, E[1].WC)
    G.hedef["catlak"] = 5200
    # üç yatay bant
    for k in (.292, .190, .090):
        q = np.array([(x, k + dy) for x in np.linspace(-.034, .034, 11) for dy in (-.0125, -.004, .004, .0125)]); P, N = on_nok(G, [U.Yg], q[:, 0] * o, G.belY + q[:, 1] * o); P = (P + N * .0062 * o).reshape(11, 4, 3); vv, ff = Y.levha(P, .0040 * o); T.ekle("bant", vv, ff, GRI * .92, U.WC(vv))
    G.hedef["bant"] = 700; yaka(G, U, TUR, TUR * .72, d0=34, boy=.070, ac=lambda s: .018 + .020 * ss(90, 34, s), kose=.012, us=1.2, kal=.0075)
    # hardal kuşak
    WW = sabit(G, Hips=.72, Spine=.28); y0 = G.belY - .006 * o; Ys = [U.Y] + [e.Y for e in E]; ph = lambda a, s: s * 3.2 + .40 * np.sin(a + 1.2) + .18 * np.sin(2 * a + s * 3); na, nr = 200, 34; aa = np.linspace(0, 2 * np.pi, na, endpoint=False)[:, None]; ss_ = np.linspace(0, 1, nr)[None]; kk = np.cos(2 * np.pi * ph(aa, ss_)); C = ton3(HAR, HAR_A, HAR_G)(kk * .7)
    halka_bel(G, Ys, y0, .092, nr, lambda a, s: .0040 + .0065 * np.abs(np.sin(np.pi * ph(a, s))) ** .6 * np.sin(np.pi * np.clip(s, .06, .94)) ** .4, C, "kusak", WW, pay=.0110, egim=.006, faz=2.0); G.hedef["kusak"] = 5200; Yb = [K.Yuzey(q["v"], q["f"]) for q in T.parca if q["ad"] == "kusak"]
    p, D = govde_nok(G, Yb, [28], y0 + .004 * o, .0085); N = D[0]; X0 = np.cross(UP, N); c_, s_ = np.cos(-.28), np.sin(-.28); X_, U_ = X0 * c_ + UP * s_, UP * c_ - X0 * s_
    kutu(G, "tokak", p[0], X_, U_, N, 0, 0, .004, .0200, .0480, .0048, DEMIR, WW, .003); kutu(G, "tokak", p[0], X_, U_, N, -.017, -.018, .0035, .0150, .0230, .0046, DEMIR * .85, WW, .003)
    for x, yy in ((-.012, -.018), (.006, .010), (.004, -.034)): kutu(G, "tokak", p[0], X_, U_, N, x, yy, .0098, .0045, .0045, .0022, LEV, WW, .002)
    G.hedef["tokak"] = 900
    # kemik kolluk: siyah astar + üç sıra kemik parça + düğümlü ipler
    WT = lambda p: Y.agirlik_kop(T, p, T.v, T.W); Yk = [kol_yuz(G)]
    for sd in ("Left", "Right"):
        tt = np.linspace(1.36, 1.98, 9)
        for t in tt: kol_halka(G, sd, t, .0125, Yk, .0036, .0030, IP, "kollukic", WT, na=41)
        for i, (t0, t1) in enumerate(((1.35, 1.555), (1.575, 1.775), (1.795, 1.985))):
            for q0, qy in ((.15, .66), (1.62, .60), (-1.32, .60), (3.05, .60)):
                q = np.linspace(q0 - qy, q0 + qy, 11); t = np.linspace(t0, t1, 7); Tt, Qq = np.meshgrid(t, q); P, D, ek, sh = kol_nok(G, sd, Tt, Qq, Yk); w = np.linspace(-1, 1, 11)[:, None]; h = np.linspace(-1, 1, 7)[None]; kb = (.0085 + .0040 * (1 - w ** 4) * (1 - h ** 4) + .0008 * i); P = (P + D * (kb.ravel() * o)[:, None]).reshape(11, 7, 3); leke = np.clip(ss(.55, 1.0, np.maximum(np.abs(w), np.abs(h))) * r.uniform(0, 1.2, (11, 7)), 0, 1); C = KEMIK * (1 - leke[..., None] * .75) + PAS * leke[..., None] * .75; vv, ff = Y.levha(P, .0045 * o); cc = np.r_[C.reshape(-1, 3), C.reshape(-1, 3)]; T.ekle("kemik", vv, ff, np.r_[cc, np.tile(KEMIK, (len(vv) - len(cc), 1))], WT(vv))
        for t in (1.46, 1.675, 1.89):
            P, Dn = kol_halka(G, sd, t, .0032, Yk, .0150, .0040, IP, "ip", WT, na=49)
            for q0 in (.95,):
                C, D, ek, _ = kol_nok(G, sd, np.array([t]), np.array([q0]), Yk, .0185); X_ = np.cross(ek[0], D[0]); [kutu(G, "ip", C[0], X_ * np.cos(a) + ek[0] * np.sin(a), np.cross(D[0], X_ * np.cos(a) + ek[0] * np.sin(a)), D[0], 0, 0, 0, .0085, .0030, .0034, IP * 1.2, WT, .002) for a in (.7, -.7)]
    G.hedef.update(kemik=5200, ip=2200, kollukic=2600)
    # sol pazı bandı + boş plaka
    for t in (.50, .56, .62): kol_halka(G, "Left", t, .0125, Yk, .0046, .0036, H("3d2422"), "bant2", WT)
    G.hedef["bant2"] = 700; kol_plaka(G, "Left", .47, .65, .35, .62, Yk, WT, LEV, pay=.0105)


if __name__ == "__main__": calistir("ss_hibiware", ss_hibiware)
