"""ss_hibiki: Hibiki (erkek + kadın) — 2026-12-29, sıfırdan. Kaynak: refs/kiyafet/ai/yanki.png (kullanıcının ürettirdiği tasarım; köy işareti alınmadı)
  - önü açık kısa mor ceket: dirsekte çan gibi açılan kollar, kol ağzında ses dalgası çizgisi, önde metal fermuar dişleri, fitilli yaka
  - ön kolda deri koruyucu, üstünde gerçek metal diyapazonlar; sol pazıda işaretsiz levha
  - toka kemer, sağda mürdüm çanta, sol uylukta çapraz iki kayış, bol siyah pantolon, mor baldır sargısı
python y_ss_hibiki.py <m|f>"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kanon_k import *
import dar
from scipy.ndimage import gaussian_filter1d

H = K.hexc
MOR, MOR_A, MOR_G = H("6A4A86"), H("8664A4"), H("452E5C"); KOY, KOY_A = H("201E25"), H("34313B"); PAN = H("28262D"); DAL = H("E8DDBE"); MET = H("B9BBC2"); MUR, MUR_A = H("5E2546"), H("7B355C"); LIL = H("8D75A6"); KEM = H("40324E"); SAR = H("4A2D5E"); TH = np.linspace(0, 2 * np.pi, 9)[:-1]


def kaplama(G, ad, P, D, kal, dis, ic, W):
    m = P.shape[0] * P.shape[1]; vv, ff = Y.levha(P, kal); s = ((vv[:m] - vv[m:2 * m]) * D).sum() > 0; g = lambda c: np.tile(c, (m, 1)) if np.ndim(c) == 1 else c.reshape(-1, 3); a, b = g(dis), g(ic); G.T.ekle(ad, vv, ff, np.r_[a if s else b, b if s else a, np.tile(np.mean(b, 0), (len(vv) - 2 * m, 1))], W(vv))


def ceket(G):
    o, T, j = G.o, G.T, G.j; nz, ny = j["Neck"][2], G.boyun; alt = G.belY + .085 * o; B = T.govde_boru(alt - .05, G.belY + .22 * o, lambda y, A: .017 * o, sark=.05)
    def sdf(p): t = np.where(p[:, 0] > 0, T.kol_t(p, "Left")[0], T.kol_t(p, "Right")[0]); d, fi, w = T.Y.isaretli(p, 8); kw = T.Y.al(T.kolW, fi, w); return Y.smin(d - (.0165 + .052 * ss(.25, 1.0, t) ** 1.4 * ss(.3, .7, kw)) * o, T.boru_uzak(p, B), .014)
    v, f = K.sdf_ag(sdf, [-.58, alt - .06, -.34], [.58, 1.46 * o, .38], h=.0085, yum=1.6, duz=5); v, f = K.kes(v, f, np.where(np.abs(v[:, 0]) < .20 * o, v[:, 1] - alt, .05)); v, f = K.kes(v, f, ny + .010 * o - .30 * (v[:, 2] - nz) - v[:, 1]); h = np.clip((v[:, 1] - alt) / (ny - alt), 0, 1); v, f = K.kes(v, f, np.where((v[:, 2] > nz) & (v[:, 1] > alt - .02), np.abs(v[:, 0]) - (.050 + .030 * (1 - h)) * o, .05))
    _, fi, w = T.Y.isaretli(v, 8); kw = T.Y.al(T.kolW, fi, w); t = np.where(v[:, 0] > 0, T.kol_t(v, "Left")[0], T.kol_t(v, "Right")[0]); v, f = K.kes(v, f, np.where(kw > .35, (.93 - t) * .25, .05)); v, f = K.en_buyuk(v, f); v = K.kenar_duz(v, f, sig=.008); n = K.normaller(v, f); k = np.sin(v[:, 1] / o * 30 + 24 * np.abs(v[:, 0]) / o); v = v + n * (k * .0018 * o)[:, None]
    W = K.agirlik(v, f, T.Y, T.W, 24); dok = .5 + .5 * np.sin(v[:, 0] * 260 + v[:, 1] * 260); s = np.clip(k * .5, -1, 1)[:, None]; c = np.where(s > 0, MOR + (MOR_A - MOR) * s, MOR + (MOR_G - MOR) * -s) * (1 - .06 * dok)[:, None]; V2, F2, src, ast = K.cift_yuz(v, f, .0046 * o, 1.3); T.ekle("ceket", V2, F2, np.where((ast > .6)[:, None], MOR_G, c[src]), W[src]); G.hedef["ceket"] = 8000; G.carp.append((v, f)); G.yuzey(v, f, W); G._kum = (v, f); Yt = K.Yuzey(v, f)
    ys = np.linspace(ny - .045 * o, alt + .008 * o, 34)                                                                       # fermuar: kumaş bandı + tek tek dişler
    for sx in (1, -1):
        hh = np.clip((ys - alt) / (ny - alt), 0, 1); x = sx * (.050 + .030 * (1 - hh) + .0045) * o; t = Yt.isin(np.c_[x, ys, np.full(34, .5)], np.tile([0, 0, -1.0], (34, 1)), .7)[0]; P = np.c_[x, ys, .5 - t][np.isfinite(t)]; P = P[P[:, 2] > nz]
        if len(P) < 6: continue
        G.giy("fermuar", *Y.serit(Yt, P, .0060 * o, .0028, False, yum=1.5)[:2], KOY); _, fi, w, _ = Yt.yakin(P); N = nrm(Yt.al(Yt.n, fi, w))
        for p, n_ in zip(P, N): X_ = nrm(np.cross(UP, n_)[None])[0]; b = Y.kutu(p + n_ * .0038 * o - X_ * sx * .0030 * o, X_, np.cross(n_, X_), n_, .0050 * o, .0024 * o, .0020 * o, .0008); T.ekle("fermuar", b[0], b[1], MET, np.repeat(Y.agirlik_kop(T, p[None], v, W), len(b[0]), 0))
    b = Y.kutu(P[-1] + R(0, -.006, .006) * o, X1, UP, R(0, 0, 1.0), .0042 * o, .0110 * o, .0024 * o, .0014); T.ekle("fermuar", b[0], b[1], MET, Y.agirlik_kop(T, b[0], v, W)); G.hedef["fermuar"] = 6500
    q = R(-.105 * o, ny - .120 * o, .5); t = Yt.isin(q[None], np.array([[0, 0, -1.0]]), .8)[0][0]
    if np.isfinite(t): G.desen(q - R(0, 0, t), .030, lambda u, w: np.maximum(np.abs(u) - 1.0, np.abs(w) - .34), MOR_G, ad="cep", yuzey=(v, f), pay=.0035, kal=.0022, bol=3); G.hedef["cep"] = 300
    rs = np.random.default_rng(11)                                                                                             # kol ağzında ses dalgası
    for sd, y_ in Y.YON.items():
        a, e = j[sd + "UpperArm"], j[sd + "LowerArm"]; ek = nrm((e - a)[None])[0]; L_ = np.linalg.norm(e - a); d = R(.72 * y_, .10, .70); d = nrm((d - ek * (d @ ek))[None])[0]; x = np.cross(ek, d); kn = 27; qk = np.linspace(-1.75, 1.75, kn); gen = (.022 + .085 * np.exp(-(qk / .75) ** 2)) * rs.uniform(.45, 1.0, kn) * np.where(np.arange(kn) % 2, 1, -1); q = np.linspace(-1.75, 1.75, 420); tt = .70 + np.interp(q, qk, gen) * 1.15; D = np.cos(q)[:, None] * d + np.sin(q)[:, None] * x; O = a + ek * (tt * L_)[:, None]; z = Yt.isin(O + D * .16, -D, .16)[0]; ok = np.isfinite(z)
        if ok.sum() < 100: print("DALGA YOK", sd); continue
        P = O + D * np.interp(np.arange(420), np.where(ok)[0], .16 - z[ok])[:, None]; G.giy("biye", *Y.serit(Yt, P, .0042 * o, .0026, False, yum=.25)[:2], DAL)
    G.hedef["biye"] = 5200; return v, f, W


def yaka(G, v, W):
    """fitilli kısa dik yaka"""
    o, T = G.o, G.T; nz, ny = G.j["Neck"][2], G.boyun; na, nr = 220, 9; dg = np.linspace(33, 327, na); a = np.radians(dg); D = np.stack([np.sin(a), 0 * a, np.cos(a)], 1); on = .5 + .5 * np.cos(a); q = T.Y.isin(np.c_[0 * a, np.full(na, ny), np.full(na, nz)], D, .3)[0]; r0 = gaussian_filter1d(np.minimum(np.where(np.isfinite(q), q, .06), .085 * o), 12, mode="nearest"); s = np.linspace(0, 1, nr); fit = np.sin(np.radians(dg * 42)); r = r0[:, None] + (.018 + .012 * s + .0016 * fit[:, None] + .004 * np.sin(s * np.pi)) * o; P = R(0, 0, nz) + D[:, None] * r[..., None]; P[..., 1] = ny + (-.026 - .026 * on[:, None] + s * .062) * o
    C = (MOR_G + (MOR_G * .55 - MOR_G) * np.clip(.5 - .7 * fit, 0, 1)[:, None])[:, None] * np.ones((1, nr, 1)); kaplama(G, "yaka", P, np.repeat(D, nr, 0), .0060 * o, C, KOY, lambda x: Y.agirlik_kop(T, x, v, W)); G.hedef["yaka"] = 5000


def kollar(G):
    """çıplak ön kol, deri koruyucu ve üstünde metal diyapazonlar"""
    o, T, j = G.o, G.T, G.j; t = np.where(T.v[:, 0] > 0, T.kol_t(T.v, "Left")[0], T.kol_t(T.v, "Right")[0]); v, f, W, n = K.kes(T.v, T.f, np.where(T.kolW > .5, np.minimum(1.99 - t, t - .60) * .2, -.05), T.W, T.n); T.ekle("ten", v + nrm(n) * .0004, f, TEN, W, nrm(n)); G.kolluk(KOY, 1.26, 1.90, (), pay=.0085); G.kolluk(KOY_A, 1.26, 1.31, (), pay=.0115); G.kolluk(KOY_A, 1.85, 1.90, (), pay=.0115)
    for sd, y_ in Y.YON.items():
        e, h = j[sd + "LowerArm"], j[sd + "Hand"]; ek = nrm((h - e)[None])[0]; L2 = np.linalg.norm(h - e); d = R(.72 * y_, .20, .62); d = nrm((d - ek * (d @ ek))[None])[0]; x = np.cross(ek, d); m = T.v[:, 0] * y_ > .03; Yk = K.Yuzey(T.v, T.f[m[T.f].all(1)]); w0 = Y.agirlik_kop(T, (e + ek * .55 * L2)[None], T.v, T.W)[0]
        qq = np.linspace(-.8, .8, 9); Dq = np.cos(qq)[:, None] * d + np.sin(qq)[:, None] * x; rm = []
        for u_ in (.32, .52, .74): z = .08 - Yk.isin(e + ek * u_ * L2 + Dq * .08, -Dq, .08)[0]; z = z[np.isfinite(z) & (z < .046 * o)]; rm.append(np.median(z) if len(z) else np.nan)
        rm = np.array(rm); rm = np.where(np.isfinite(rm), rm, np.nanmean(rm) if np.isfinite(rm).any() else .032 * o); pf_ = np.polyfit([.32, .52, .74], rm, 1)
        def yer(q, u): D = np.cos(q)[:, None] * d + np.sin(q)[:, None] * x; return e + ek * (u * L2)[:, None] + D * (np.polyval(pf_, u) + .0160 * o)[:, None], D          # düz koni: parçalar dağılmaz
        for q0, u0, b in ((-.36, .56, 1.0), (.42, .50, .72)):                                                                    # biri büyük biri küçük
            g, bo, sa = .21 * b, .21 * b, .17 * b; y = np.linspace(0, np.pi, 14); K1 = np.c_[np.r_[np.full(10, g), g * np.cos(y), np.full(10, -g)], np.r_[np.linspace(-bo, 0, 11)[:-1], .045 * b * np.sin(y), np.linspace(0, -bo, 11)[1:]]]; K2 = np.c_[np.zeros(12), np.linspace(.045 * b, .045 * b + sa, 12)]
            for Kk, rr in ((K1, .0040), (K2, .0036)):
                P, D = yer(q0 + Kk[:, 0], u0 + Kk[:, 1]); tg = nrm(np.gradient(P, axis=0)); N = nrm(D - tg * (D * tg).sum(1, keepdims=True)); vv, ff, _ = Y.supur(P, N, np.cross(tg, N), np.array([np.c_[np.cos(TH), np.sin(TH)] * rr * b ** .5 * o] * len(P)), False); T.ekle("diyapazon", vv, ff, MET, np.repeat(w0[None], len(vv), 0))
            for q_, u_ in ((q0, u0 + .045 * b + sa), (q0 + g, u0 - bo), (q0 - g, u0 - bo)): P, D = yer(np.array([q_]), np.array([u_])); b_ = Y.kutu(P[0], np.cross(ek, D[0]), ek, D[0], .0052 * b * o, .0052 * b * o, .0050 * b * o, .0024); T.ekle("diyapazon", b_[0], b_[1], MET, np.repeat(w0[None], len(b_[0]), 0))
    G.hedef["diyapazon"] = 7000


def pazi(G, v, f, W):
    o, T, j = G.o, G.T, G.j; a, e = j["LeftUpperArm"], j["LeftLowerArm"]; ek = nrm((e - a)[None])[0]; L_ = np.linalg.norm(e - a); d = R(.70, .12, .70); d = nrm((d - ek * (d @ ek))[None])[0]; x = np.cross(ek, d); Yt = K.Yuzey(v, f); w0 = Y.agirlik_kop(T, (a + ek * .35 * L_)[None], v, W)[0]; wf = lambda vv: np.repeat(w0[None], len(vv), 0)
    def r_(t, D): z = Yt.isin(a + ek * t * L_ + D * .14, -D, .14)[0]; ok = np.isfinite(z); return gaussian_filter1d(np.interp(np.arange(len(D)), np.where(ok)[0], .14 - z[ok]), 3, mode="nearest")
    q = np.linspace(0, 2 * np.pi, 61); D = np.cos(q)[:, None] * d + np.sin(q)[:, None] * x; t = np.linspace(.27, .44, 7); kaplama(G, "pazibant", np.stack([a + ek * s * L_ + D * (r_(s, D) + .004 * o)[:, None] for s in t], 1), np.repeat(D, 7, 0), .0042 * o, KOY, KOY, wf); q = np.linspace(-.48, .48, 17); D = np.cos(q)[:, None] * d + np.sin(q)[:, None] * x; t = np.linspace(.27, .44, 5); P = np.stack([a + ek * s * L_ + D * (r_(s, D).mean() + .0115 * o) for s in t], 1); kaplama(G, "levha", P, np.repeat(D, 5, 0), .0045 * o, MET, MET * .6, wf)
    for i in (2, 14):
        for s in (1, 3): n = D[i]; b = Y.kutu(P[i, s] + n * .0045 * o, np.cross(ek, n), ek, n, .0026 * o, .0026 * o, .0016 * o, .0010); T.ekle("levha", b[0], b[1], MET * .55, wf(b[0]))
    G.hedef.update(pazibant=500, levha=420)


def bel(G):
    o, T = G.o, G.T; pv, pf = G.pant[0], G.pant[3].f; Wp = K.agirlik(pv, pf, T.Y, T.W, 10); ic = [q for q in T.parca if q["ad"].startswith("ic")][0]; V, F, Wb = np.r_[pv, ic["v"]], np.r_[pf, ic["f"] + len(pv)], np.r_[Wp, ic["W"]]; G.yuzey(V, F, Wb); Yt = K.Yuzey(V, F); cz = G.j["Hips"][2]; a = np.radians(np.linspace(0, 360, 91)); D = np.stack([np.sin(a), 0 * a, np.cos(a)], 1)
    def halka(y0, h, pay, ad, renk): O = np.c_[0 * a, np.full(91, G.belY + y0 * o), np.full(91, cz)]; z = Yt.isin(O + D * .5, -D, .5)[0]; r = gaussian_filter1d(np.where(np.isfinite(z), .5 - z, .12 * o)[:-1], 3, mode="wrap"); r = np.r_[r, r[:1]] + pay * o; kaplama(G, ad, np.stack([O + UP * s * h * o + D * r[:, None] for s in np.linspace(-.5, .5, 5)], 1), np.repeat(D, 5, 0), .0050 * o, renk, renk * .6, lambda x: Y.agirlik_kop(T, x, V, Wb)); return r
    halka(.018, .058, .0045, "obi", KOY_A * .85); r = halka(-.028, .026, .0090, "kemer", KEM)
    def yer(dg, y0): d = R(np.sin(np.radians(dg)), 0, np.cos(np.radians(dg))); return R(0, G.belY + y0 * o, cz) + d * np.interp(dg % 360, np.degrees(a), r), d
    p, d = yer(4, -.028); X_ = np.cross(UP, d); w0 = Y.agirlik_kop(T, p[None], V, Wb)[0]
    for ax, bx, cx, dx in ((0, .019, .021, .0036), (0, -.019, .021, .0036), (.0190, 0, .0036, .021), (-.0190, 0, .0036, .021), (.004, 0, .013, .0022)): b = Y.kutu(p + d * .009 * o + (X_ * ax + UP * bx) * o, X_, UP, d, cx * o, dx * o, .0030 * o, .0016); T.ekle("toka", b[0], b[1], MET, np.repeat(w0[None], len(b[0]), 0))
    for dg in (-34, 40, 120, 240): p, d = yer(dg, -.028); b = Y.kutu(p + d * .006 * o, np.cross(UP, d), UP, d, .0075 * o, .0185 * o, .0032 * o, .002); T.ekle("toka", b[0], b[1], KEM * .75, np.repeat(Y.agirlik_kop(T, p[None], V, Wb), len(b[0]), 0))
    p, d = yer(-64, -.062); X_ = np.cross(UP, d); w0 = Y.agirlik_kop(T, p[None], V, Wb)[0]; c = p + d * .024 * o
    for of, hx, hy, hz, rd, kk in ((0 * UP, .038, .046, .019, .006, MUR), (UP * .024 + d * .003, .0400, .0250, .0205, .005, MUR_A), (UP * .004 + d * .0245, .0050, .0050, .0025, .0022, MET)): b = Y.kutu(c + of * o, X_, UP, d, hx * o, hy * o, hz * o, rd); T.ekle("canta", b[0], b[1], kk, np.repeat(w0[None], len(b[0]), 0))
    G.hedef.update(obi=600, kemer=700, toka=1100, canta=700); u = G.j["LeftUpperLeg"]; Yp = K.Yuzey(pv, pf[(pv[:, 0] > .004)[pf].all(1)]); q = np.linspace(0, 2 * np.pi, 81); D = np.stack([np.sin(q), 0 * q, np.cos(q)], 1); dz = G.diz
    for y0, eg in ((.60, .075), (.47, -.012)):                                                                                     # sol uylukta biri eğik biri düz kayış, dış yanda toka
        ym = dz + y0 * (u[1] - dz); m = (pv[:, 0] > .004) & (np.abs(pv[:, 1] - ym) < .015 * o); c = R(pv[m][:, 0].mean(), ym, pv[m][:, 2].mean()); O = c + UP * (eg * np.sin(q) * o)[:, None]; z = Yp.isin(O + D * .2, -D, .2)[0]; ok = np.isfinite(z); r = np.interp(np.arange(81), np.where(ok)[0], .2 - z[ok]); r = np.minimum(r, np.median(r) * 1.18); r = gaussian_filter1d(r[:-1], 2, mode="wrap"); r = np.r_[r, r[:1]] + .0045 * o; P = np.stack([O + UP * s * o + D * r[:, None] for s in np.linspace(-.0125, .0125, 5)], 1); kaplama(G, "uybant", P, np.repeat(D, 5, 0), .0040 * o, LIL, LIL * .6, lambda x: Y.agirlik_kop(T, x, pv, Wp)); i = 14; p, d = P[i, 2], D[i]; X_ = np.cross(UP, d); w0 = Y.agirlik_kop(T, p[None], pv, Wp)[0]
        for ax, bx, cx, dx in ((0, .017, .012, .003), (0, -.017, .012, .003), (.0105, 0, .003, .018), (-.0105, 0, .003, .018)): b = Y.kutu(p + d * .0062 * o + (X_ * ax + UP * bx) * o, X_, UP, d, cx * o, dx * o, .0026 * o, .0014); T.ekle("toka", b[0], b[1], KOY_A, np.repeat(w0[None], len(b[0]), 0))
    G.hedef["uybant"] = 1200


def ss_hibiki(G):
    dar.tak(G, pay=(.0070, .0185, .0245, .0225, .0088)); G.alt(KOY, PAN, kol=.70, sargi=SAR, pa=.72, bol=.038, yaka=.032); kollar(G); bel(G); v, f, W = ceket(G); yaka(G, v, W); pazi(G, v, f, W)


if __name__ == "__main__":
    g = sys.argv[1]; os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); G = Kn("ss_hibiki", g); ss_hibiki(G); G.yaz("ss_hibiki", "ozgun"); print("BITTI", g)
