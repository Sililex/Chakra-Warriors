"""ss_kenpo: Kenpo Dogi (erkek + kadın) — 2026-12-29, sıfırdan. Kaynak: refs/kiyafet/ai/dovuscu.png (kullanıcının ürettirdiği özgün tasarım)
  - lacivert kolsuz dövüş tuniği: dik yaka, krem şeritli çapraz kapanış, sol yanda iki turuncu bağ
  - turuncu kuşak, sol önde fiyonk; önde sivri lacivert etek, yanlarda ve arkada halka desenli yeşil dilimler (içi turuncu)
  - sol pazıda düz levhalı bant, ön kollarda ve baldırlarda krem sargı; diz altında toplanan bol pantolon
python y_ss_kenpo.py <m|f>"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kanon_k import *
import dar
from scipy.ndimage import gaussian_filter1d
from scipy.interpolate import PchipInterpolator

H = K.hexc
LAC, LAC_A, LAC_G = H("25243A"), H("34334E"), H("151422"); KREM, KREM_G = H("CFC2A4"), H("958A70"); YES = H("465A40"); TRN, TRN_G = H("B8592A"), H("7C391A"); METAL2 = H("A9ACB2")


def ton(h, orta, acik, golge):
    h = np.clip(h, -1, 1)[:, None]; return np.where(h > 0, orta + (acik - orta) * h, orta + (golge - orta) * -h)


def halkalar(u, w):
    r = np.hypot(u, w + 1.0); return np.maximum(np.min([np.abs(r - q) - .062 for q in (.42, .78, 1.14, 1.50)], 0), np.maximum(-1.0 - w, np.abs(u) - 1.45))


def sert(G, ad, b, c, w0): G.T.ekle(ad, b[0], b[1], c, np.repeat(w0[None], len(b[0]), 0))


def one_vur(Yz, L):
    """(x, y) çizgisini kumaşın önüne indirir"""
    t = Yz.isin(np.c_[L, np.full(len(L), .5)], np.tile([0, 0, -1.0], (len(L), 1)), .7)[0]; k = np.isfinite(t); return np.c_[L, .5 - t][k]


def tunik(G):
    o, T, j = G.o, G.T, G.j; nz, ny = j["Neck"][2], G.boyun; alt = G.belY - .030 * o
    B = T.govde_boru(alt - .05, G.belY + .16 * o, lambda y, A: .0100 * o, sark=.10)
    def alan(p): return Y.smin(T.Y.isaretli(p, 8)[0] - .0115 * o, T.boru_uzak(p, B), .012)
    v, f = K.sdf_ag(alan, [-.30, alt - .05, -.30], [.30, 1.46 * o, .34], h=.0082, yum=1.4, duz=5)
    v, f = K.kes(v, f, ny - .004 * o - .30 * (v[:, 2] - nz) - v[:, 1]); v, f = K.kes(v, f, v[:, 1] - alt)
    for sd, y_ in Y.YON.items():
        a, ax = G.omuz_ek(sd); e_ = nrm((j[sd + "LowerArm"] - a)[None])[0]; b_ = nrm((e_ - UP * 1.15)[None])[0]; m_ = R(-b_[1] * y_, b_[0] * y_, 0); P0 = a + R(-.016 * y_ * o, -.088 * o, 0)
        p_, q_ = (v - a) @ ax + .020 * o, (v - P0) @ m_; k = .030 * o; v, f = K.kes(v, f, np.where(v[:, 0] * y_ > .02, -.5 * (p_ + q_ - np.sqrt((p_ - q_) ** 2 + k * k)), .05))
    v, f = K.en_buyuk(v, f); v = K.kenar_duz(v, f, sig=.009); n = K.normaller(v, f); by = (v[:, 1] - G.belY) / o
    k_ = np.sin(by * 62 + 24 * v[:, 0] / o) * ss(.15, .03, by) + .5 * np.sin(38 * v[:, 0] / o + by * 26) * ss(.05, .14, by) * ss(.30, .18, by); v = v + n * (k_ * .0024 * o)[:, None]
    W = K.agirlik(v, f, T.Y, T.W, 26); V2, F2, src, ast = K.cift_yuz(v, f, .0042 * o, 1.3); T.ekle("tunik", V2, F2, np.where((ast > .6)[:, None], LAC_G, ton(k_ * .45, LAC, LAC_A, LAC_G)[src]), W[src]); G.hedef["tunik"] = 5200; G.carp.append((v, f)); G.yuzey(v, f, W); G._kum = (v, f); Yt = K.Yuzey(v, f)
    for l in K.donguler(f):
        if len(l) > 30 and np.abs(v[l][:, 0].mean()) > .06: q = v[l]; G.giy("serit", *Y.serit(Yt, q + R(-.006 * np.sign(q[:, 0].mean()) * o, 0, 0), .0125 * o, .0040, True, yum=2.5)[:2], KREM)
    u = np.linspace(0, 1, 60); pts = np.array([[.010, .004], [-.030, -.080], [-.078, -.165], [-.098, -.225], [-.100, -.330]]); s_ = np.linspace(0, 1, 5)
    L = np.c_[np.interp(u, s_, pts[:, 0]), np.interp(u, s_, pts[:, 1])]; L = gaussian_filter1d(L, 5, axis=0, mode="nearest") * o + [0, ny]; L = L[L[:, 1] > alt + .02 * o]; Lq = one_vur(Yt, L); Lq = Lq[Lq[:, 2] > nz + .01]; G.giy("serit", *Y.serit(Yt, Lq, .0125 * o, .0042, False, yum=2)[:2], KREM)
    ys = np.linspace(ny - .150 * o, alt + .02 * o, 40); q = one_vur(Yt, np.c_[np.interp(ys, [ny - .215 * o, ny - .150 * o], [.092 * o, .116 * o]), ys]); q = q[np.r_[True, np.abs(np.diff(q[:, 2])) < .02]]; G.giy("serit", *Y.serit(Yt, q, .0085 * o, .0036, False, yum=2)[:2], KREM); G.hedef["serit"] = 520
    for y in (G.belY + .082 * o, G.belY + .050 * o):                                        # iki bağ: kordon + ortada düğme
        q = one_vur(Yt, np.c_[np.linspace(.048, .124, 24) * o, np.full(24, y)]); q = q[np.r_[True, np.abs(np.diff(q[:, 2])) < .02]]; G.giy("bag", *Y.serit(Yt, q, .0062 * o, .0068, False, yum=1.5)[:2], TRN)
        c, fi, w, _ = Yt.yakin(q[len(q) // 3][None]); N = nrm(Yt.al(Yt.n, fi, w))[0]; X_ = nrm(np.cross(UP, N)[None])[0]; sert(G, "dugme", Y.kutu(c[0] + N * .0075 * o, X_, np.cross(N, X_), N, .0068 * o, .0078 * o, .0050 * o, .0040), TRN * 1.12, Y.agirlik_kop(T, c, v, W)[0])
    G.hedef.update(bag=160, dugme=140); return v, f, W


def yaka(G, v, f, W):
    """dik yaka: tuniğin boyun kenarından kalkar, önde açık; üst kenarı ve ağzı krem şeritli"""
    o, T = G.o, G.T; nk = G.j["Neck"]; L = max(K.donguler(f), key=lambda l: v[l][:, 1].mean()); E0 = v[L]; a0 = np.arctan2(E0[:, 0], E0[:, 2] - nk[2]); q = np.argsort(a0); na, nr = 96, 14
    a = np.radians(np.linspace(9, 351, na)); aw = (a + np.pi) % (2 * np.pi) - np.pi; E = np.stack([np.interp(aw, a0[q], E0[q, c], period=2 * np.pi) for c in range(3)], 1); E = gaussian_filter1d(E, 1.5, axis=0, mode="nearest"); D = np.stack([np.sin(a), 0 * a, np.cos(a)], 1); on = .5 + .5 * np.cos(a)
    y1 = G.boyun + (.052 - .012 * on) * o; M = np.c_[0 * a, y1 - .012 * o, np.full(na, nk[2])]; t = T.Y.isin(M, D, .3)[0]; t = np.minimum(np.where(np.isfinite(t), t, .06), .075 * o); r1 = gaussian_filter1d(t, 5, mode="nearest") + .016 * o; U = np.c_[D[:, 0] * r1, y1, nk[2] + D[:, 2] * r1]
    N0 = E + D * .0035 * o - UP * .010 * o; N1 = E + D * .0030 * o + UP * .003 * o; N2 = E * .18 + U * .82 - UP * .026 * o; P = PchipInterpolator(np.array([0, .18, .58, 1.0]), np.stack([N0, N1, N2, U]))(np.linspace(0, 1, nr)).transpose(1, 0, 2)
    vv, ff = Y.levha(P, .0048 * o); T.ekle("yaka", vv, ff, G.boya(vv, ff, LAC, .4, .008), Y.agirlik_kop(T, vv, v, W)); g, gf = P.reshape(-1, 3), K.izgara_yuz(na, nr); Yg = K.Yuzey(g, gf)
    if (Yg.n * np.repeat(D, nr, 0)).sum() < 0: Yg = K.Yuzey(g, gf[:, ::-1])
    G.giy("serit", *Y.serit(Yg, np.concatenate([P[1, 2:-1], P[2:-2, -2], P[-2, -2:1:-1]]), .0095 * o, .0036, False, yum=.8)[:2], KREM); G.hedef["yaka"] = 1500


def etek(G):
    o, T, j = G.o, G.T, G.j; cz = j["Hips"][2]; pv, pf = G.pant[0], G.pant[3].f; Yp = K.Yuzey(pv, pf); ust = G.belY - .006 * o; e = G.kv, G.kW, G.Yt; O_ = []
    # (açılar, boylar, renk, astar, kat, desen açıları)
    for ac, boy, renk, kat, desen in (((22, 60, 100, 130, 174), (.330, .270, .225, .255, .330), YES, .004, (70, 138)), ((186, 230, 260, 300, 324), (.330, .255, .225, .270, .330), YES, .004, (222, 290)), ((-34, -4, 14, 27), (.235, .330, .295, .235), LAC, .0145, ())):
        na, nr = (64, 36) if desen else (34, 36); dg = np.linspace(ac[0], ac[-1], na); b = np.interp(dg, ac, boy) * o; a = np.radians(dg); s = np.linspace(0, 1, nr); D = np.stack([np.sin(a), 0 * a, np.cos(a)], 1); Of = np.c_[0 * a, 0 * a, np.full(na, cz)]; Yy = ust - b[:, None] * s; r = np.zeros((na, nr))
        for k in range(nr): t = Yp.isin(Of + D * .5 + UP * Yy[:, k:k + 1], -D, .5)[0]; r[:, k] = np.where(np.isfinite(t), .5 - t, 0)
        r = np.maximum.accumulate(r, 1); r = np.maximum(r, gaussian_filter1d(r, 5, axis=0, mode="nearest")); r = gaussian_filter1d(gaussian_filter1d(r, 4, axis=0, mode="nearest"), 2.5, axis=1, mode="nearest"); r = r + (kat + .008 + (.030 if desen else .032) * s + .0035 * np.sin(a * 7)[:, None] * s ** 1.3) * o
        P = Of[:, None] + D[:, None] * r[:, :, None]; P[:, :, 1] = Yy; vv, ff = Y.levha(P, .0050 * o); W = K.agirlik(vv, ff, T.Y, T.W, 50); W[:, G.kolI] = 0; W /= W.sum(1, keepdims=True); c = np.array(G.boya(vv, ff, renk, .5, .010)); m = na * nr
        dis = (np.linalg.norm((vv[:m] - Of[0])[:, [0, 2]], axis=1) - np.linalg.norm((vv[m:2 * m] - Of[0])[:, [0, 2]], axis=1)).mean() > 0; ic = slice(m, 2 * m) if dis else slice(0, m); c[ic] = TRN if desen else LAC_G
        T.ekle("palto", vv, ff, c, W); g = vv[:m] if dis else vv[m:2 * m]; gf = K.izgara_yuz(na, nr); Yg = K.Yuzey(g, gf)
        if (Yg.n * np.repeat(D, nr, 0)).sum() < 0: gf = gf[:, ::-1]; Yg = K.Yuzey(g, gf)
        G.kv, G.kW = vv, W; Q = g.reshape(na, nr, 3); G.giy("biye", *Y.serit(Yg, np.concatenate([Q[1, 2:-2], Q[2:-2, -2], Q[-2, -2:1:-1]]), .0110 * o, .0034, False, yum=.7)[:2], KREM); G.carp.append((g, gf)); O_.append((g, gf))
        for q in desen: i = int(np.argmin(np.abs(dg - q))); G.desen(Q[i, int(nr * .62)], .098, halkalar, KREM, ad="desen", yuzey=(g, gf), pay=.0020, kal=.0012)
    G.kv, G.kW, G.Yt = e; G.hedef.update(palto=1900, biye=600, desen=1100); return O_


def kusak(G, v, f, W, O_):
    o, T = G.o, G.T; G.yuzey(v, f, W); G.hedef["kusak"] = 900
    for dy, en, kal, eg, c in ((.020, .034, .0125, (.025, .02), 1.0), (-.004, .036, .0150, (-.02, -.03), .92), (-.024, .026, .0135, (.015, .02), 1.05)): P, N = G.halka("kusak", G.belY + dy * o, en, kal * o, TRN * c, eg, na=100)
    p, X_, Z_ = G._yer(P, N, 36); w0 = Y.agirlik_kop(T, p[None], v, W)[0]; c = p + Z_ * .020 * o + UP * .014 * o
    for s in (1, -1):                                                                      # fiyonk halkaları: ortadan açılan iki kulak
        q = np.linspace(0, 1, 9); w = np.linspace(-1, 1, 7); U = nrm((X_ * s - UP * .16)[None])[0]; Vv = np.cross(Z_, U); S = c + q[:, None, None] * .046 * o * U + (w[None, :] * (.0065 + .0135 * q[:, None] ** .8))[:, :, None] * o * Vv + ((.004 + .010 * np.sin(q * np.pi))[:, None] * (1 - .45 * w[None] ** 2))[:, :, None] * o * Z_
        vv, ff = Y.levha(S, .0110 * o); sert(G, "fiyonk", (vv, ff), G.boya(vv, ff, TRN, .5, .010), w0)
    sert(G, "fiyonk", Y.kutu(c + Z_ * .009 * o, X_, UP, Z_, .0105 * o, .0125 * o, .0095 * o, .0070), TRN * 1.10, w0); G.hedef["fiyonk"] = 260
    nu, nv = 7, 24; s = np.linspace(0, 1, nv); w = np.linspace(-1, 1, nu); an = np.arctan2(p[0], p[2] - G.j["Hips"][2]); cz = G.j["Hips"][2]
    for da, L_, cr in ((-.02, .150, 1.0), (.30, .118, .92)):
        A = an + da * s[None] ** .8 + w[:, None] * (.075 + .085 * s[None]) ; yy = c[1] - (.004 + (L_ + .012 * w[:, None]) * s[None]) * o; D = np.stack([np.sin(A), 0 * A, np.cos(A)], 2).reshape(-1, 3); O = np.c_[0 * A.ravel(), yy.ravel(), np.full(A.size, cz)]; r = np.zeros(A.size)
        for g in O_ + [(v, f)]: t = K.Yuzey(*g).isin(O + D * .5, -D, .5)[0]; r = np.maximum(r, np.where(np.isfinite(t), .5 - t, 0))
        r = r.reshape(A.shape).max(0); r = np.maximum(r, np.linalg.norm((p - R(0, 0, cz)) * [1, 0, 1]) + .006 * o); r = gaussian_filter1d(np.maximum.accumulate(r), 2, mode="nearest") + (.009 if cr == 1 else .015) * o
        S = (O + D * np.tile(r, nu)[:, None]).reshape(nu, nv, 3); vv, ff = Y.levha(S, .0042 * o); G.giy("uc", vv, ff, G.boya(vv, ff, TRN * cr, .5, .010))
    G.hedef["uc"] = 420


def kollar(G):
    o, T, j = G.o, G.T, G.j; G.kol_sargi(KREM, 1.20, 1.97, 9, ("Left", "Right"), .0045); e = G.kv, G.kW, G.Yt; G.kv, G.kW = T.v, T.W; m = (T.kolW[T.f].min(1) > .5) & (T.v[T.f][:, :, 0] > 0).all(1); Yb = K.Yuzey(T.v, T.f[m]); a, b = j["LeftUpperArm"], j["LeftLowerArm"]; ek = nrm((b - a)[None])[0]; c = a + (b - a) * .56
    vv, ff, _, P, N = Y.halka(T, Yb, c, ek, .058 * o, .0056, na=64, ic=.002); G.giy("pazi", vv, ff, G.boya(vv, ff, LAC, .4, .008)); d = nrm((R(.62, .2, .75) - ek * (R(.62, .2, .75) @ ek))[None])[0]; X_ = np.cross(ek, d); k = (N @ d) > .8; r = ((P[k] - c) @ d).max(); w0 = Y.agirlik_kop(T, (c + d * r)[None], T.v, T.W)[0]
    A = np.radians(np.linspace(-46, 46, 13)); u = np.linspace(-.0205, .0205, 4) * o; S = np.stack([c + (np.cos(A)[:, None] * d + np.sin(A)[:, None] * X_) * (r + .0095 * o) + ek * x for x in u], 1); S = S if np.cross(S[1, 0] - S[0, 0], S[0, 1] - S[0, 0]) @ d > 0 else S[::-1]; vv, ff = Y.levha(S, .0040 * o); sert(G, "levha", (vv, ff), METAL2, w0)
    for q in (-38, 38):
        for x in (-.013, 0, .013): dn = np.cos(np.radians(q)) * d + np.sin(np.radians(q)) * X_; sert(G, "levha", Y.kutu(c + dn * (r + .0102 * o) + ek * x * o, np.cross(ek, dn), ek, dn, .0021 * o, .0021 * o, .0013 * o, .0008), METAL2 * .6, w0)
    G.kv, G.kW, G.Yt = e; G.hedef.update(pazi=500, levha=220)


def ten(G):
    """içlik yerine tek parça ten: kollar, omuz, boyun (kolsuz tunikte omuz başı açık)"""
    T, o = G.T, G.o; print("ic:", [q["ad"] for q in T.parca]); T.parca[:] = [q for q in T.parca if not q["ad"].startswith("ic")]; t = np.where(T.v[:, 0] > 0, T.kol_t(T.v, "Left")[0], T.kol_t(T.v, "Right")[0]); y = T.v[:, 1]
    v, f, W, n = K.kes(T.v, T.f, np.where(T.kolW > .5, (1.99 - t) * .2, np.minimum(G.boyun + .055 - y, y - G.belY - .06 * o)), T.W, T.n); T.ekle("ten", v + nrm(n) * (.0004 - .0060 * ss(.125 * o, .105 * o, np.abs(v[:, 0])) * ss(G.boyun + .040 * o, G.boyun + .015 * o, v[:, 1]))[:, None], f, TEN, W, nrm(n))


def ss_kenpo(G):
    dar.tak(G, pay=(.0070, .0150, .0190, .0180, .0090)); G.alt(TEN, LAC, kol=0, sargi=None, pa=.84, bol=.034, yaka=.004); G.baldir_sargi(KREM, G.ay + .60 * (G.diz - G.ay)); ten(G)
    v, f, W = tunik(G); yaka(G, v, f, W); O_ = etek(G); kusak(G, v, f, W, O_); G.yuzey(v, f, W); kollar(G)


if __name__ == "__main__":
    g = sys.argv[1]; os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); G = Kn("ss_kenpo", g); ss_kenpo(G); G.yaz("ss_kenpo", "ozgun"); print("BITTI", g)
