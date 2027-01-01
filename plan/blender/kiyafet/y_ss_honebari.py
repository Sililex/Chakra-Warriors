"""Honebari — kullanıcının kendi görseli (refs/kiyafet/ai/4be88ce4...png). Yalnız kıyafet, arma yok.
  - kolsuz bordo kısa yelek: krem biye, önü krem çizgili, yanları tırtıklı kenarlı siyah bağcıklı; geniş dik yaka, içi krem
  - gri mavi burma halat kuşak, kemik düğme, iki püsküllü uç; altından krem kenarlı bordo sivri parça
  - koyu bol şalvar, bordo baldır sargısı + krem dikey dikişler, siyah kayışlı kolluk; sol kolda üç kemik diken
"""
from ai_kit import *
BORDO, BORDO_A, BORDO_G = H("611a2c"), H("782537"), H("43111f"); KREM = H("d9cdb4"); SIY = R(.070, .064, .070); GRI = H("3b363b"); HALAT = H("54658c"); KEMIK = H("e6dcc2"); PERC = H("9a9aa2"); KOYU = R(.082, .076, .080)


def yan_aci(G, v): return np.degrees(np.arctan2(np.abs(v[:, 0]), v[:, 2] - (G.j["Hips"][2] + G.j["Neck"][2]) * .5))


def yelek(G):
    o = G.o; alt = .035; ust_y = G.j["LeftUpperArm"][1] - .092 * o; y0 = G.belY + alt * o
    def yari(y): s = np.clip((y - y0) / (ust_y - y0), 0, 1); return 13 + 7 * np.abs(np.sin(np.pi * 4 * s)) ** .7 * -1 + 7 + 3 * s
    def kes(v): g = (np.abs(yan_aci(G, v) - 97) - yari(v[:, 1])) * np.pi / 180 * .12 * o; return np.where((np.abs(v[:, 0]) > .05 * o) & (v[:, 1] < ust_y + .03 * o), np.maximum(g, v[:, 1] - ust_y), .05)
    U = ust(G, "ust", BORDO, BORDO_A, BORDO_G, alt=alt, pay=.0170, ic=BORDO_G, kivrim=.0030, omuz=.008, ac=lambda y: (.050 * ss(.20, .34, y) - .004, -.050 * ss(.20, .34, y) + .004), kes=kes, tur=50)
    kenarlar(G, U, lambda P: (P[:, 1] < G.boyun - .040 * o) | (np.abs(P[:, 0]) > .088 * o), .0050, .0036, KREM); Ys = [U.Y, G.T.Y]
    y = np.linspace(y0 + .006 * o, y0 + .212 * o, 40); P, N = on_nok(G, [U.Y], 0 * y, y, .0030); boru(G, "biye", P, .0030 * o, KREM, U.WC)
    # yan bağcık: iki kenar arasında çapraz ip + madenî delikler
    ys = np.linspace(y0 + .018 * o, ust_y - .016 * o, 6)
    for sg in (1, -1):
        A_ = []
        for yk in ys:
            w = yari(np.array([yk]))[0]; q, d = govde_nok(G, Ys, [sg * (97 - w - 5), sg * (97 + w + 5)], yk, .010); A_.append((q, d))
            for p, dd in zip(q, d): X_ = nrm(np.cross(UP, dd)[None])[0]; th = np.linspace(0, 2 * np.pi, 10, endpoint=False); boru(G, "delik", p - dd * .002 * o + (np.cos(th)[:, None] * X_ + np.sin(th)[:, None] * UP) * .0042 * o, .0016 * o, PERC, U.WC, True)
        for k in range(5):
            for a, b in ((0, 1), (1, 0)):
                p, r = A_[k][0][a], A_[k + 1][0][b]; q = np.linspace(0, 1, 9)[:, None]; L = p + (r - p) * q; L = L + (A_[k][1][0] + A_[k][1][1]) * .5 * np.sin(np.pi * q) * .010 * o; boru(G, "bagcik", L, .0024 * o, R(.17, .155, .17), U.WC)
        p, r = A_[0][0]; q = np.linspace(0, 1, 9)[:, None]; boru(G, "bagcik", p + (r - p) * q + (A_[0][1].sum(0) * .5) * np.sin(np.pi * q) * .010 * o, .0024 * o, R(.17, .155, .17), U.WC)
    G.hedef.update(delik=1600, bagcik=2200); P, D, WC = yaka(G, U, BORDO, KREM * .93, d0=26, boy=.088, ac=lambda s: .026 + .030 * ss(95, 26, s), kose=.022, us=1.35)
    for L in (P[:, -1], P[0], P[-1]): boru(G, "biye", L, .0036 * o, KREM, WC)
    return U


def bel(G, U):
    o, T = G.o, G.T; WW = sabit(G, Hips=.8, Spine=.2); y0 = G.belY - .030 * o; Yp = G.pant[3]; Ys = [Yp, T.Y]; WP = pant_w(G, y0, WW)
    # teni gösteren ince bel aralığı
    for q in [q for q in T.parca if q["ad"] in ("ic", "atlet")]:
        for yon in (1,): sv = np.abs(q["v"][:, 1] - G.belY - .020 * o) - .021 * o; tut = (sv[q["f"]] > 0).any(1); q["f"] = q["f"][tut]
    v, f, W, n = K.kes(T.v, T.f, np.where(T.kolW < .1, .024 * o - np.abs(T.v[:, 1] - G.belY - .020 * o), -.05), T.W, T.n); T.ekle("ten", v + nrm(n) * .0095 * o, f, TEN, W, nrm(n))
    # sivri bordo parça
    p2 = np.array([[-.036, .0], [.052, .0], [.050, -.066], [-.018, -.122]]) * o + [0, y0 - .010 * o]; p2[:, 0] *= -1; izd = lambda q: on_nok(G, Ys, q[:, 0], q[:, 1], .011); cokgen(G, "arma", p2, izd, BORDO, WP, .0040); kn = np.r_[p2[1:], p2[:1]]; L2 = np.concatenate([a + (b - a) * np.linspace(0, 1, 14, endpoint=False)[:, None] for a, b in ((p2[1], p2[2]), (p2[2], p2[3]), (p2[3], p2[0]))]); q, N = izd(L2); boru(G, "biye", q + N * .003 * o, .0034 * o, KREM, WP)
    # halat: beş sarım, hepsi ayrı eğimle
    a = np.arange(180, 540, 4.0)
    for dy, eg, fz, pay in ((.029, .006, .3, .012), (.015, .008, 1.4, .018), (.001, .009, 2.6, .021), (-.013, .008, 3.8, .020), (-.027, .006, .9, .016)):
        P, D = govde_nok(G, Ys, a, y0 + (dy + eg * np.sin(np.radians(a) + fz)) * o, 0); r = np.linalg.norm((P - P.mean(0))[:, [0, 2]], axis=1); r = gf(np.maximum(r, gf(r, 6, mode="wrap")), 3, mode="wrap"); m = P.mean(0); Q = np.c_[m[0], 0, m[2]] + D * (r + pay * o)[:, None]; Q[:, 1] = P[:, 1]; ip(G, "halat", Q, .0088 * o, HALAT, WW, True, burgu=.050 * o)
    # iki uç
    for x0, x1, L_, fz in ((-.034, -.058, .235, 0), (-.018, -.022, .285, 1.4)):
        q = np.linspace(0, 1, 40); x = (x0 + (x1 - x0) * q ** .8 + .005 * np.sin(q * 5 + fz)) * o; y = y0 + (.004 - L_ * q) * o; P, N = on_nok(G, Ys, x, y, 0); z = P[:, 2]; z = np.maximum(z, gf(z, 5, mode="nearest")); z = gf(z, 3, mode="nearest") + (.030 * ss(.35, 0, q) + .013) * o; Q = np.c_[x, y, z]; ip(G, "halat", Q, .0092 * o, HALAT, WP, burgu=.046 * o); u = Q[-1]; wu = WP(u[None]); WU = lambda p, wu=wu: np.repeat(wu, len(p), 0); s = np.linspace(0, 1, 9); Lt = u - UP * (s[:, None] * .058 * o) + Z3 * .002 * o; boru(G, "puskul", Lt, np.interp(s, [0, .12, .2, .3, 1], [.0125, .0135, .0095, .0135, .0165]) * o, HALAT * .92, WU)
        for th in np.linspace(0, 2 * np.pi, 10, endpoint=False): d = R(np.cos(th), 0, np.sin(th)); boru(G, "puskul", u - UP * (np.linspace(.018, .064, 5)[:, None] * o) + d * np.linspace(.0125, .0170, 5)[:, None] * o, .0026 * o, HALAT * .74, WU)
    # kemik düğme
    P, N = on_nok(G, Ys, np.array([-.026 * o]), np.array([y0 + .006 * o]), .062); p = P[0]
    for d, L_ in ((nrm(R(.25, 1, 0)[None])[0], .033), (nrm(R(1, -.22, 0)[None])[0], .027)): s = np.linspace(-1, 1, 13); boru(G, "kemik", p + d * (s * L_ * o)[:, None], (.0062 + .0042 * np.abs(s) ** 3 * (1 - .6 * ss(.9, 1, np.abs(s)))) * o, KEMIK, WW)
    G.hedef.update(halat=11000, puskul=6000, arma=900)


def kolluk(G):
    o, T = G.o, G.T; WW = lambda p: Y.agirlik_kop(T, p, T.v, T.W); Ys = [kol_yuz(G)]
    for sd in ("Left", "Right"):
        for t in np.linspace(1.36, 1.84, 5): kol_halka(G, sd, t, .0098, Ys, .0048, .0040, SIY * 1.15, "kolluk", WW)
        G._halka = getattr(G, "_halka", {})
        for t in (1.27, 1.93): G._halka[(sd, t)] = kol_halka(G, sd, t, .0085, Ys, .0066, .0050, BORDO, "kolluk", WW, bom=.0015)
        for q in (.35, 2.4, 4.4):
            tq = np.linspace(1.25, 1.95, 14); P, D, ek, _ = kol_nok(G, sd, tq, np.full(14, q), Ys, .0105); boru(G, "kolluk", P, .0036 * o, BORDO, WW)
        for t in (1.27, 1.93):
            P, D, ek, _ = kol_nok(G, sd, np.full(5, t), np.linspace(0, 5.2, 5), Ys, .0118); H_ = G._halka[(sd, t)]; [kutu(G, "delik", H_[0][i, 2] + H_[1][i, 2] * .0006 * o, np.cross(ek[0], H_[1][i, 2]), ek[0], H_[1][i, 2], 0, 0, 0, .0026, .0026, .0016, PERC, WW, .001) for i in (3, 15, 27, 39, 51)]
    for t, L_ in ((1.34, .092), (1.58, .076), (1.80, .060)):
        P, D, ek, _ = kol_nok(G, "Left", np.array([t]), np.array([.35]), Ys, .0060); s = np.linspace(0, 1, 16); C = P[0] + D[0] * (s * L_ * o)[:, None] + ek[0] * (s ** 2 * L_ * .75 * o)[:, None]; boru(G, "kemik", C, (.0128 * (1 - s) ** .75 + .0006) * (L_ / .08) ** .5 * o, KEMIK, WW); th = np.linspace(0, 2 * np.pi, 14, endpoint=False); X_ = np.cross(ek[0], D[0]); boru(G, "kolluk", P[0] + D[0] * .003 * o + (np.cos(th)[:, None] * X_ + np.sin(th)[:, None] * ek[0]) * .0135 * o, .0034 * o, BORDO, WW, True)
    G.hedef.update(kolluk=7000, kemik=2200)


def baldir(G):
    """bordo sargının önünde ve yanında krem dikey dikiş, üstünde bordo kuşaklar"""
    o, T = G.o, G.T; WW = lambda p: Y.agirlik_kop(T, p, T.v, T.W); Ys = [K.Yuzey(q["v"], q["f"]) for q in T.parca if "sarg" in q["ad"] and q["ad"] != "ayaksargi"] + [T.Y]; ya, yb = G.ay + .088 * o, G.ay + .56 * (G.diz - G.ay)
    for sg, sd in ((1, "Left"), (-1, "Right")):
        A_, B_ = G.j[sd + "Foot"], G.j[sd + "LowerLeg"]
        def nok(a, y, pay): a = np.asarray(a, float); c = A_ + (B_ - A_) * ((y - A_[1]) / (B_[1] - A_[1]))[:, None]; D = np.stack([np.sin(a) * sg, 0 * a, np.cos(a)], 1); c[:, 1] = y; r = isin_dis(Ys, c, D, .11 * o); r = np.where(np.isfinite(r), r, np.nanmedian(r)); return c + D * (np.minimum(r, np.nanmedian(r) * 1.25) + pay * o)[:, None], D
        for y in np.linspace(ya + .014 * o, yb - .010 * o, 5): a = np.linspace(0, 2 * np.pi, 40, endpoint=False); P, D = nok(a, np.full(40, y) + .004 * o * np.sin(a), .0050); boru(G, "tozluk", P, .0050 * o, BORDO * 1.12, WW, True)
        for a0 in (.15, 1.65):
            yk = np.linspace(ya + .014 * o, yb - .010 * o, 5)
            for y0, y1 in zip(yk[:-1], yk[1:]):
                y = np.linspace(y0 + .007 * o, y1 - .007 * o, 6); V = np.stack([nok(np.full(6, a0 + d), y, .0085)[0] for d in (-.13, -.05, .05, .13)], 1); vv, ff = Y.levha(V, .0030 * o); T.ekle("biye", vv, ff, KREM, WW(vv))
    G.hedef["tozluk"] = 3600; G.hedef["biye"] = 9000


def ss_honebari(G):
    temel(G, SIY, GRI, BORDO * .86, pa=.56, yaka=.040); salvar(G, GRI, prof=(.056, .060, .096, .118, .120, .112, .098, .083, .071), kir=KIR1 + ((.2, .80, -.5, .50, .012, .05),)); sandalet(G, KOYU, KOYU * 1.05, ek=.0135); baldir(G); U = yelek(G); bel(G, U); kolluk(G)


if __name__ == "__main__": calistir("ss_honebari", ss_honebari)
