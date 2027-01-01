"""ss_yoiyami: Yoiyami (erkek + kadın) — 2026-12-29, sıfırdan, kendi tasarımımız (karakter / klan işareti yok)
  - koyu çelik mavisi, sol yandan iki tokayla kapanan kısa ceket; alçak yaka; sağ kol dirseğe kadar, sol omuzda üç katlı deri omuzluk
  - sol kolda bakır halkalı uzun deri kolluk, sağ kolda is grisi sargı; uyluklarda çapraz kayış; arkada iki parçalı yırtmaçlı kısa kuyruk
  - sırtta kendi çizdiğimiz tutulma işareti: ince halka + içinde kayan hilal
python y_ss_yoiyami.py <m|f>"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kanon_k import *
import dar
from scipy.ndimage import gaussian_filter1d

H = K.hexc
CEL, CEL_A, CEL_G = H("33475E"), H("435A75"), H("1E2B3B"); IS, IS_G = H("5B5C63"), H("3E3F46"); BAK, BAK_G = H("8E5A3A"), H("5E3A28"); DER, DER_A = H("33262A"), H("4A383B"); PAN = H("2C2F3A"); IC = H("24262E")


def tutulma(u, w):
    d = np.hypot(u, w); halka = np.abs(d - .90) - .055; hilal = np.maximum(np.hypot(u + .06, w + .04) - .66, .60 - np.hypot(u - .24, w - .20)); return np.minimum(halka, hilal)


def ceket(G):
    o, T, j = G.o, G.T, G.j; nz, ny = j["Neck"][2], G.boyun; alt = G.belY - .055 * o; B = T.govde_boru(alt - .05, G.belY + .16 * o, lambda y, A: .010 * o, sark=.08)
    v, f = K.sdf_ag(lambda p: Y.smin(T.Y.isaretli(p, 8)[0] - .0150 * o, T.boru_uzak(p, B), .012), [-.50, alt - .05, -.30], [.50, 1.46 * o, .34], h=.0085, yum=1.4, duz=5); v, f = K.kes(v, f, ny + .010 * o - .30 * (v[:, 2] - nz) - v[:, 1]); v, f = K.kes(v, f, v[:, 1] - alt)
    for sd, y_, son in (("Left", 1, .50), ("Right", -1, .96)):
        a_, e_ = j[sd + "UpperArm"], j[sd + "LowerArm"]; t = T.kol_t(v, sd)[0]; ek = nrm((e_ - a_)[None])[0]; dk = np.linalg.norm(v - a_ - ((v - a_) @ ek)[:, None] * ek, axis=1) * (v[:, 0] * y_ < .27 * o)      # yalnız kol borusu kesilir, gövdenin yanı kalır
        v, f = K.kes(v, f, np.where(v[:, 0] * y_ > .06, np.maximum((son - t) * .25, (dk - .088 * o) * 1.0), .05))
    v, f = K.en_buyuk(v, f); v = K.kenar_duz(v, f, sig=.008); n = K.normaller(v, f); k_ = np.sin((v[:, 1] - G.belY) / o * 55 - 26 * v[:, 0] / o) * ss(.16, .02, (v[:, 1] - G.belY) / o); v = v + n * (k_ * .0024 * o)[:, None]; W = K.agirlik(v, f, T.Y, T.W, 24)
    V2, F2, src, ast = K.cift_yuz(v, f, .0042 * o, 1.3); h = np.clip(k_ * .5, -1, 1)[:, None]; c = np.where(h > 0, CEL + (CEL_A - CEL) * h, CEL + (CEL_G - CEL) * -h); T.ekle("ceket", V2, F2, np.where((ast > .6)[:, None], CEL_G, c[src]), W[src]); G.hedef["ceket"] = 6000; G.carp.append((v, f)); G.yuzey(v, f, W); G._kum = (v, f); Yt = K.Yuzey(v, f)
    ys = np.linspace(ny - .050 * o, alt + .004 * o, 60); u = np.linspace(0, 1, 60); q = np.c_[(.052 + .034 * np.sin(u * np.pi / 2)) * o, ys]                                     # yandan kapanan kenar: boynun solundan bele iner
    t = Yt.isin(np.c_[q, np.full(60, .5)], np.tile([0, 0, -1.0], (60, 1)), .7)[0]; L = np.c_[q, .5 - t][np.isfinite(t)]; L = L[L[:, 2] > 0]; G.giy("biye", *Y.serit(Yt, L, .0070 * o, .0034, False, yum=2)[:2], BAK)
    for y in (ny - .150 * o, ny - .235 * o):                                                                                                                            # iki tokalı kayış
        x = np.linspace(.020, .125, 24) * o; t = Yt.isin(np.c_[x, np.full(24, y), np.full(24, .5)], np.tile([0, 0, -1.0], (24, 1)), .7)[0]; P = np.c_[x, np.full(24, y), .5 - t][np.isfinite(t)]; P = P[P[:, 2] > -.02]; G.giy("kayis", *Y.serit(Yt, P, .0130 * o, .0058, False, yum=1.5)[:2], DER_A)
        c, fi, w, _ = Yt.yakin(P[5][None]); N = nrm(Yt.al(Yt.n, fi, w))[0]; X_ = nrm(np.cross(UP, N)[None])[0]; b = Y.kutu(c[0] + N * .0075 * o, X_, np.cross(N, X_), N, .0085 * o, .0105 * o, .0030 * o, .0025); T.ekle("toka", b[0], b[1], BAK, np.repeat(Y.agirlik_kop(T, c, v, W)[0][None], len(b[0]), 0))
    G.hedef.update(biye=300, kayis=260, toka=140); return v, f, W, alt


def levha1(G, ad, P, D, kal, dis, ic, W):
    vv, ff = Y.levha(P, kal); m = P.shape[0] * P.shape[1]; s = ((vv[:m] - vv[m:2 * m]) * D).sum() > 0; c = np.array(G.boya(vv, ff, dis, .5, .008)); c[m:2 * m if s else m] = ic; w_ = W(vv, ff)
    if not s: c[:m] = ic
    G.T.ekle(ad, vv, ff, c, w_); g = vv[:m] if s else vv[m:2 * m]; F = K.izgara_yuz(*P.shape[:2]); S = K.Yuzey(g, F); return (S if (S.n * D).sum() > 0 else K.Yuzey(g, F[:, ::-1])), g.reshape(P.shape), vv, w_


def yaka(G, v, W):
    o, T = G.o, G.T; nz, ny = G.j["Neck"][2], G.boyun; na, nr = 90, 9; a = np.radians(np.linspace(38, 385, na)); D = np.stack([np.sin(a), 0 * a, np.cos(a)], 1); on = .5 + .5 * np.cos(a); q = T.Y.isin(np.c_[0 * a, np.full(na, ny), np.full(na, nz)], D, .3)[0]; r0 = gaussian_filter1d(np.minimum(np.where(np.isfinite(q), q, .06), .08 * o), 5, mode="nearest"); s = np.linspace(0, 1, nr)
    P = R(0, 0, nz) + D[:, None] * (r0[:, None] + (.018 + .008 * s) * o)[:, :, None]; P[:, :, 1] = ny + (-.024 - .024 * on[:, None] + s * .052) * o; Yk, Q, _, _ = levha1(G, "yaka", P, np.repeat(D, nr, 0), .0048 * o, CEL, IS_G, lambda x, y: Y.agirlik_kop(T, x, v, W)); G.giy("biye", *Y.serit(Yk, Q[2:-2, -2], .0055 * o, .0028, False, yum=.7)[:2], BAK); G.hedef["yaka"] = 1200


def omuzluk(G, v, f, W):
    """sol omuzda üst üste binen üç deri kat, her katın ucunda bakır kenar"""
    o, T, j = G.o, G.T, G.j; a, e = j["LeftUpperArm"], j["LeftLowerArm"]; ek = nrm((e - a)[None])[0]; L = np.linalg.norm(e - a); d = nrm((UP - ek * (UP @ ek) + R(.35, 0, 0) - ek * (ek[0] * .35))[None])[0]; X_ = np.cross(ek, d); S = K.Yuzey(v, f); A = np.radians(np.linspace(-82, 82, 34)); D = np.cos(A)[:, None] * d + np.sin(A)[:, None] * X_
    for i, (t0, t1) in enumerate(((.40, .72), (.18, .50), (-.10, .28))):
        U = np.linspace(t0, t1, 10); r = np.zeros((34, 10))
        for k, t in enumerate(U):
            q = S.isin(a + ek * L * t + D * .3, -D, .3)[0]; r[:, k] = np.where(np.isfinite(q), .3 - q, np.nan); m = np.isfinite(r[:, k]); r[:, k] = np.interp(np.arange(34), np.where(m)[0], r[m, k]) if m.any() else .055 * o
        r = np.minimum(r, .095 * o); r = np.maximum(r, gaussian_filter1d(r, 4, axis=0, mode="nearest")); r = gaussian_filter1d(gaussian_filter1d(r, 2, axis=0, mode="nearest"), 1.5, axis=1, mode="nearest") + (.007 + .0055 * i + .010 * np.linspace(0, 1, 10)) * o
        P = np.stack([a + ek * L * (U[k] + .05 * np.cos(A)[:, None]) + D * r[:, k:k + 1] for k in range(10)], 1); w0 = Y.agirlik_kop(T, (a + ek * L * max(t0, .25) + d * .05 * o)[None], v, W)[0]; Yo, Q, _, _ = levha1(G, "omuzluk", P, np.repeat(D, 10, 0), .0048 * o, DER_A, DER, lambda x, y: np.repeat(w0[None], len(x), 0)); s = Y.serit(Yo, Q[1:-1, -2], .0065 * o, .0030, False, yum=.7); T.ekle("omuzluk", s[0], s[1], BAK, np.repeat(w0[None], len(s[0]), 0))
    G.hedef["omuzluk"] = 900


def kuyruk(G):
    """arkada iki ayrı yırtmaçlı parça"""
    o, T, j = G.o, G.T, G.j; cz = j["Hips"][2]; Yp = K.Yuzey(G.pant[0], G.pant[3].f); ust = G.belY - .020 * o
    def W(vv, ff): w = K.agirlik(vv, ff, T.Y, T.W, 50); w[:, G.kolI] = 0; return w / w.sum(1, keepdims=True)
    for g0, g1, b0, b1 in ((96, 178, .17, .34), (182, 264, .34, .17)):
        na, nr = 46, 34; a = np.radians(np.linspace(g0, g1, na)); s = np.linspace(0, 1, nr); D = np.stack([np.sin(a), 0 * a, np.cos(a)], 1); O = np.c_[0 * a, 0 * a, np.full(na, cz)]; y = ust - np.linspace(b0, b1, na)[:, None] * o * s; r = np.zeros((na, nr))
        for k in range(nr): t = Yp.isin(O + D * .5 + UP * y[:, k:k + 1], -D, .5)[0]; r[:, k] = np.where(np.isfinite(t), .5 - t, 0)
        r = np.maximum.accumulate(r, 1); r = gaussian_filter1d(np.maximum(r, gaussian_filter1d(r, 5, axis=0, mode="nearest")), 3, axis=0, mode="nearest") + (.010 + .022 * s) * o; P = O[:, None] + D[:, None] * r[:, :, None]; P[:, :, 1] = y
        Yg, Q, vv, w_ = levha1(G, "palto", P, np.repeat(D, nr, 0), .0046 * o, CEL, IS_G, W); e = G.kv, G.kW, G.Yt; G.kv, G.kW = vv, w_
        G.giy("biye", *Y.serit(Yg, np.concatenate([Q[1, 2:-2], Q[2:-2, -2], Q[-2, -2:1:-1]]), .0055 * o, .0028, False, yum=.7)[:2], BAK_G); G.kv, G.kW, G.Yt = e
    G.hedef["palto"] = 3200


def ss_yoiyami(G):
    o = G.o; dar.tak(G, pay=(.0070, .0150, .0180, .0165, .0088)); G.alt(IC, PAN, kol=1.95, sargi=IS_G, pa=.52, bol=.018, yaka=.030)
    G.kolluk(DER_A, 1.02, 1.97, (), ("Left",), pay=.0085); [G.kolluk(BAK, t, t + .045, (), ("Left",), pay=.0115) for t in (1.09, 1.46, 1.86)]; G.kol_sargi(IS, 1.22, 1.95, 8, ("Right",))
    for sd, L in (("Left", ((.30, .05), (.42, -.05))), ("Right", ((.36, .05),))):
        for t, eg in L: G.uyluk_bant(sd, t, .017, DER_A, .0042, eg)
    v, f, W, alt = ceket(G); kuyruk(G); G.yuzey(v, f, W); G.halka("kemer", G.belY - .010 * o, .026, .0075 * o, DER); G.yuzey(v, f, W); yaka(G, v, W); omuzluk(G, v, f, W); G.yuzey(v, f, W)
    G.desen(R(0, G.boyun - .175 * o, -.5), .072, tutulma, BAK, ad="desen", yuzey=(v, f), pay=.0022, kal=.0012, bol=2); G.hedef["desen"] = 1500


if __name__ == "__main__":
    g = sys.argv[1]; os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); G = Kn("ss_yoiyami", g); ss_yoiyami(G); G.yaz("ss_yoiyami", "ozgun"); print("BITTI", g)
