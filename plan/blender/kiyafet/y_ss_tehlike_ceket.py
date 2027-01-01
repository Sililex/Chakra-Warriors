"""ss_tehlike_ceket: Kiken Haori v4 (yalnız kadın) — 2026-12-28. ÖZGÜN TASARIM: iz sürücü / tuzakçı kunoichi.
  - vücuda oturan kömür rengi takım, baldır sargısı, uylukta kılıf
  - çapraz kapanan KOLSUZ kısa haori (yosun yeşili, yanları yırtmaçlı, kalçada biter), ince kemer + arka kese
  - çöken boyun atkısı; sırtta kehribar-siyah uyarı şeritli iki uç
  - sol omuzda üç katlı zırh, iki önkolda levhalı kolluk
python y_ss_tehlike_ceket.py f"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kanon_k import *
import dar
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter
from y_ss_kabuk_cocuk import ton

H = K.hexc
KOMUR, YOSUN, YOSUN_A, YOSUN_G = H("22232A"), H("3E4A35"), H("52603F"), H("2A3325")
ATKI, ATKI_A, ATKI_G = H("5A2A22"), H("74392C"), H("3B1A16")
KEHRIBAR, CELIK, CELIK_A, DERI_, SARGI_ = H("D0912F"), H("4A4F57"), H("717780"), H("3A2A20"), H("9A9588")


def haori(G):
    o, T, j = G.o, G.T, G.j; nz, cz, bel = j["Neck"][2], j["Hips"][2], G.belY; et = G.kalca - .100 * o
    B = T.govde_boru(et - .05, 1.17 * o, lambda y, A: (.015 - .005 * np.exp(-((y - bel) / (.05 * o)) ** 2) + .016 * ss(bel, et, y)) * o, sark=.06)
    v, f = K.sdf_ag(lambda p: Y.smin(T.Y.isaretli(p, 8)[0] - .0140 * o, T.boru_uzak(p, B), .014), [-.40, et - .05, -.34], [.40, 1.45 * o, .36], h=.0085, yum=1.4, duz=6)
    v, f = K.kes(v, f, G.boyun - .006 * o - .34 * (v[:, 2] - nz) - v[:, 1])
    for sd, y_ in Y.YON.items(): v, f = K.kes(v, f, np.where(v[:, 0] * y_ > .04, G.kol_evi(v, sd), .05)); v, f = K.kes(v, f, .175 * o - v[:, 0] * y_)
    yy = G.kalca + .020 * o; v, f = K.kes(v, f, np.where((np.abs(v[:, 0]) > .06) & (v[:, 1] < yy), np.abs(v[:, 2] - cz - .008) - .003 * o - .10 * np.maximum(yy - v[:, 1], 0), .05))
    kap = lambda v: v[:, 0] - (-.070 * o + .52 * (G.boyun - v[:, 1]))
    v, f = K.kes(v, f, np.where(v[:, 2] > cz, v[:, 1] - et - .55 * np.maximum(-(v[:, 0] - .02), 0), v[:, 1] - et - .025 * o)); v, f = K.en_buyuk(v, f)
    v = K.kenar_duz(v, f, sig=.007); v = G.it(v, .0068, 3); a = np.arctan2(v[:, 0], v[:, 2] - cz)
    h = np.sin((v[:, 1] - .55 * v[:, 0]) / o * 125) * np.exp(-((v[:, 1] - bel - .035 * o) / (.040 * o)) ** 2) + .8 * np.sin(a * 9 + 1) * ss(G.kalca, et, v[:, 1])
    n = K.normaller(v, f); v = v + n * (h * .0030 * o)[:, None]; W = K.agirlik(v, f, T.Y, T.W, 30); V2, F2, src, ast = K.cift_yuz(v, f, .0048 * o, 1.35)
    c = K.komsu(f, len(v)) @ ton(h, YOSUN, YOSUN_A, YOSUN_G); c = np.where((ast > .6)[:, None], KOMUR, np.where((ast > .2)[:, None], YOSUN_G, c[src])); Wp = W[src]
    s_ = np.where((v[:, 2] > nz) & (v[:, 1] > bel - .01), .0135 * o - np.abs(kap(v)), -.05); q, qf, qW, qn = K.kes(v, f, s_, W, n)       # çapraz yaka bandı
    k0 = len(V2); V2 = np.r_[V2, q + nrm(qn) * .0022 * o]; F2 = np.r_[F2, qf + k0]; c = np.r_[c, np.tile(KOMUR, (len(q), 1))]; Wp = np.r_[Wp, qW]
    T.ekle("haori", V2, F2, c, Wp); G.carp.append((v, f)); G.yuzey(v, f, W); G.hedef["haori"] = 9000


def ag_(P, nu, nv, G, kapali):
    f = K.izgara_yuz(nv, nu, kapali); f = (f % nu) * nv + f // nu; n = K.normaller(P, f); d = P - G.j["Neck"]; d[:, 1] = 0; return f if (n * d).sum() > 0 else f[:, ::-1]


def atki(G):
    o, T, N = G.o, G.T, G.j["Neck"]; A = T.P; ek = np.zeros(T.W.shape[1]); ek[A.i("Neck")] = .40; ek[A.i("UpperChest")] = .60; nu, nv = 130, 24; sar = lambda a: np.mod(a + np.pi, 2 * np.pi) - np.pi
    for i, (y0, r0, en, tas) in enumerate(((-.012, .070, .070, .034), (.030, .058, .062, .028))):                 # iki çökmüş kat
        r = np.random.RandomState(4 + i); U, S = np.meshgrid(np.linspace(0, 2 * np.pi, nu, endpoint=False), np.linspace(0, 1, nv), indexing="ij"); kv = np.zeros_like(U)
        for _ in range(9): e = r.uniform(-1.6, 1.6); kv += r.choice([-1, 1]) * np.exp(-(sar(U - r.uniform(0, 6.28) - e * (S - .5)) / r.uniform(.08, .15)) ** 2)
        kv = np.clip(kv, -1, 1) * np.sin(np.pi * S) ** .6; on = np.exp(-(sar(U) / .8) ** 2)
        R_ = (r0 + tas * np.sin(np.pi * S ** 1.4) ** .85 + .0055 * kv) * o; y = G.boyun + (y0 + en * (.5 - S) - .028 * on * (.3 + .7 * S) + .006 * np.sin(U * 2 + i)) * o
        P = np.stack([np.sin(U) * R_ * 1.08, y, N[2] + .004 + np.cos(U) * R_], -1).reshape(-1, 3); f = ag_(P, nu, nv, G, True); P = K.duzle(P, f, 2)
        V2, F2, src, ast = K.cift_yuz(P, f, .0048 * o, 1.4); c = ton(kv.ravel(), ATKI, ATKI_A, ATKI_G); T.ekle("atki", V2, F2, np.where((ast > .6)[:, None], ATKI_G, c[src]), np.tile(ek, (len(V2), 1)))
    G.hedef["atki"] = 2800; Yh = K.Yuzey(*G.carp[-1])
    for sg, boy, x0 in ((-1, .36, .020), (1, .27, .034)):                                              # sırtta iki uç
        nu, nv = 12, 64; X, S = np.meshgrid(np.linspace(-1, 1, nu), np.linspace(0, 1, nv), indexing="ij"); x = sg * (x0 + .035 * S) * o + X * (.020 + .014 * S) * o; y = G.boyun + (.008 - boy * S - .018 * X * sg * S ** 3) * o
        hv = G.carp[-1][0]; hv = hv[hv[:, 2] < N[2] - .02]; _, ii = cKDTree(hv[:, :2]).query(np.stack([x.ravel(), y.ravel()], 1), k=6)
        z = gaussian_filter(hv[ii, 2].min(1).reshape(nu, nv), (2, 4), mode="nearest"); z = np.minimum(z, N[2] - .080 * o * (1 - ss(.05, .25, S))) - (.012 + .014 * S + .004 * np.cos(X * 4 + S * 9)) * o
        P = np.stack([x, y, z], -1).reshape(-1, 3); f = K.izgara_yuz(nv, nu, False); f = (f % nu) * nv + f // nu; f = f if K.normaller(P, f)[:, 2].mean() < 0 else f[:, ::-1]
        sb = S.ravel(); W = np.tile(ek * 0, (len(P), 1)); W[:, A.i("UpperChest")] = 1 - .8 * ss(.3, 1, sb); W[:, A.i("Spine")] = .8 * ss(.3, 1, sb)
        n = K.normaller(P, f); V2, F2, src, ast = K.cift_yuz(P, f, .0040 * o, 1.3); c = np.where((ast > .6)[:, None], ATKI_G, ton(np.cos(X * 4).ravel() * .8, ATKI, ATKI_A, ATKI_G)[src]); Wp = W[src]
        for bant, renk in ((np.minimum(sb - .70, .93 - sb), KEHRIBAR), (np.minimum(np.minimum(sb - .70, .93 - sb), (np.abs(np.mod(sb * boy / .052 + X.ravel() * .42, 1) - .5) - .25) * .1), KOMUR)):
            q, qf, qW, qn = K.kes(P, f, bant, W, n); k0 = len(V2); V2 = np.r_[V2, q + nrm(qn) * (.0016 if renk is KEHRIBAR else .0028) * o]; F2 = np.r_[F2, qf + k0]; c = np.r_[c, np.tile(renk, (len(q), 1))]; Wp = np.r_[Wp, qW]
        T.ekle("atki_uc", V2, F2, c, Wp)
    G.hedef["atki_uc"] = 2400


def levha(G, sd, t0, t1, pay, ad, renk, yari, yon):
    """uzvun dış yüzünü örten sert levha: deri ağından kesilir, dışarı kaldırılır; yon = örttüğü taraf (x: dışarı)"""
    yon = (yon[0] * Y.YON[sd], yon[1], yon[2])
    o, T = G.o, G.T; t = T.kol_t(T.v, sd)[0]; n = nrm(T.n); s = np.minimum(np.minimum(t - t0, t1 - t) * .25, (n @ nrm(np.array(yon, float)[None])[0] - yari) * .06)
    s = np.where((T.v[:, 0] * Y.YON[sd] > .05) & (T.kolW > .35), s, -1); v, f, W, n = K.kes(T.v, T.f, s, T.W, n); v, f, W, n = K.en_buyuk(v, f, W, n)[:4]; n = nrm(n)
    v = K.duzle(v + n * pay * o, f, 14); v = K.kenar_duz(v, f, sig=.006); V2, F2, src, ast = K.cift_yuz(v, f, .0060 * o, 1.2); T.ekle(ad, V2, F2, np.where((ast > .6)[:, None], KOMUR, np.where((ast > .2)[:, None], CELIK_A, np.tile(renk, (len(V2), 1)))), W[src]); G.hedef[ad] = 1500


def ss_tehlike_ceket(G):
    o = G.o; dar.tak(G); G.alt(KOMUR, KOMUR * 1.05, kol=1.30, sargi=SARGI_, pa=.42, bol=.003, kilif=True, yaka=.040);
    for q in G.T.parca:                                                                                # uyluk sargısı pantolonun kıvrımına gömülmesin
        if q["ad"] == "bant": q["v"] = q["v"] + nrm((q["v"] - q["v"].mean(0)) * R(1, 0, 1)) * .0026 * o
    G.ten_kol(1.25, 1.99)
    G.kolluk(DERI_, 1.20, 1.94, (.28, .88), pay=.0060)
    for sd in ("Left", "Right"): levha(G, sd, 1.32, 1.84, .0165, "plaka", CELIK, .25, (.7, .7, 0))
    for t0, t1, p in ((.42, .72, .0140), (.24, .54, .0220), (.02, .36, .0310)): levha(G, "Left", t0, t1, p, "omuz", CELIK, -.05, (.7, .7, 0))
    G.dis(G.kalca - .25 * o, True); G._dn = None; G.yz(); haori(G); G._dn = None; G.yz(); G.kemer(DERI_, .024, -.010); G.kese(DERI_ * 1.25, 200); atki(G)


if __name__ == "__main__":
    g = sys.argv[1]; os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); G = Kn("ss_tehlike_ceket", g); ss_tehlike_ceket(G); G.yaz("ss_tehlike_ceket", "ozgun"); print("BITTI ss_tehlike_ceket", g)
