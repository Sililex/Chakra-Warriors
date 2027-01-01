"""ss_yukemuri: Yukemuri (erkek + kadın) — 2026-12-29, sıfırdan. Kaynak: refs/kiyafet/ai/323fc975 (kullanıcının ürettirdiği özgün tasarım; köy işareti alınmadı)
  - siyah kısa haori: dik açık yaka, dirseği geçen bol kollar; etek, kol ağzı ve sol önde kıvrımlı kaplıca taraçası deseni (bakır, krem, su yeşili)
  - koyu içlik üstünde file göğüs, geniş kuşak + düz metal toka, koyu sargı üstünde yarıklı bakır bileklik
  - dizde toplanan bol pantolon, koyu baldır sargısı
python y_ss_yukemuri.py <m|f>"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kanon_k import *
import dar
from scipy.ndimage import gaussian_filter1d as gf

H = K.hexc
SIY, SIY_A, SIY_G = H("26232B"), H("393541"), H("17151B"); PAN = H("37323B"); KREM, BAK, YES, TAS = H("DCCDAC"), H("8A4A2C"), H("28776D"), H("978B78"); BKR, BKR_A = H("96603F"), H("AE7650"); MET = H("AEB2BA"); SAR = H("2A272F"); TH = np.linspace(0, 2 * np.pi, 8, endpoint=False)


def kaplama(G, ad, P, D, kal, dis, ic, W):
    m = P.shape[0] * P.shape[1]; vv, ff = Y.levha(P, kal); s = ((vv[:m] - vv[m:2 * m]) * D).sum() > 0; g = lambda c: np.tile(c, (m, 1)) if np.ndim(c) == 1 else c.reshape(-1, 3); a, b = g(dis), g(ic)
    w = np.array(W(vv)); w[:m] = w[m:2 * m] = (w[:m] + w[m:2 * m]) / 2; i_ = np.arange(m).reshape(P.shape[:2]); w[2 * m:] = w[np.concatenate([i_[:, 0], i_[-1, 1:], i_[-2::-1, -1], i_[0, -2:0:-1]])]
    G.T.ekle(ad, vv, ff, np.r_[a if s else b, b if s else a, np.tile(np.mean(b, 0), (len(vv) - 2 * m, 1))], w); return vv, ff, w


def yumusak_w(P, Wf, sig=9):
    """etek ızgarasının ağırlığı çevre boyunca yumuşar: iki bacağın ortasında yırtılmaz"""
    na, nr = P.shape[:2]; w = np.asarray(Wf(P.reshape(-1, 3))).reshape(na, nr, -1); w = gf(gf(w, sig, axis=0, mode="nearest"), 2, axis=1, mode="nearest"); w = (w / w.sum(2, keepdims=True)).reshape(na * nr, -1)
    return lambda vv: np.r_[w, w, np.zeros((len(vv) - 2 * len(w), w.shape[1]))]


def desen(q, b, tohum, ust, kvr=1.0):
    """kaplıca taraçası: eşyükselti alanı (metre). q: çevre (0..1, dönüşlü), b: yukarıdan aşağı uzaklık (m), ust(q): desenin başladığı yer (m). Kıvrım, düz artışı yer yer tersine çevirir: kapalı gölcük ve adalar doğar"""
    rs = np.random.default_rng(tohum); F = b - ust; w = 0 * F
    for kq, kb, g in ((1, 9, .017), (2, 17, .015), (3, 26, .012), (5, 38, .008), (7, 58, .0045)): f1, f2, f3 = rs.uniform(0, 6.28, 3); w = w + g * np.sin(2 * np.pi * kq * q + f1 + 1.3 * np.sin(kb * b + f2)) * np.cos(kb * b * .8 + f3)
    return F + w * kvr


BANT = ((0, .026, BAK), (.026, .058, YES), (.058, .070, TAS), (.070, .100, BAK), (.100, .134, YES), (.134, .160, BAK), (.160, .5, YES))


def desen_giy(G, P, D, F, gecer, W, ad, ck=.0034, kat=.0014, kap=.0020):
    """P: kumaş yüzü ızgarası (na, nr, 3), D: dışa yön, F: desen alanı. Krem kat kumaşın üstünde, renkli yamalar onun üstünde; aradaki krem = çizgi"""
    o = G.o; na, nr = P.shape[:2]; f = K.izgara_yuz(na, nr); V = P.reshape(-1, 3); d = D.reshape(-1, 3); n0 = np.cross(V[f[:, 1]] - V[f[:, 0]], V[f[:, 2]] - V[f[:, 0]])
    if (n0 * d[f[:, 0]]).sum() < 0: f = f[:, ::-1]
    da = np.linalg.norm(np.gradient(P, axis=0), axis=2) + 1e-6; db = np.linalg.norm(np.gradient(P, axis=1), axis=2) + 1e-6; g = np.hypot(np.gradient(F, axis=0) / da, np.gradient(F, axis=1) / db); g = gf(gf(np.maximum(g, .35), 1.5, axis=0, mode="nearest"), 1.5, axis=1, mode="nearest"); u = gecer.reshape(-1)
    def yama(s, kalk, renk, ad_):
        v, ff, w = K.kes(V + d * kalk * o, f, np.minimum(s.reshape(-1), u), W)
        if len(ff) > 8: G.T.ekle(ad_, v, ff, renk, w)
    yama(F / g + ck * o, kat, KREM, ad + "k")
    for a, b, c in BANT: yama(np.minimum(F - a * o, b * o - F) / g - ck * o * .5, kat + kap, c, ad)


def kenar(G, L, N, W, en=.0040, kal=.0030, ad="katkenar"):
    """krem kenar: açık desen katlarının ağzını örter"""
    o = G.o; tg = nrm(np.gradient(gf(L, 1.0, axis=0, mode="nearest"), axis=0)); N = nrm(N - tg * (N * tg).sum(1, keepdims=True)); vv, ff, _ = Y.supur(L, N, np.cross(tg, N), np.array([np.c_[np.cos(TH) * en, np.sin(TH) * kal] * o] * len(L)), False); G.T.ekle(ad, vv, ff, KREM, W(vv) if callable(W) else np.repeat(W, len(TH), 0) if len(vv) == len(W) * len(TH) else Y.agirlik_kop(G.T, vv, L, W))


def kol_w(w, kol):
    """kol ağzı kenarı yalnız kolla oynar: gövdeye bağlı kalan köşe koşuda belden geriliyordu"""
    m = np.zeros(w.shape[1], bool); m[kol] = True; k = np.where(m, w, 0); t = k.sum(1, keepdims=True); ort = k.sum(0) / k.sum(); return np.where(t > .10, k / np.maximum(t, 1e-6), ort)


def haori(G):
    o, T, j = G.o, G.T, G.j; nz, ny = j["Neck"][2], G.boyun; alt = G.belY - .030 * o; B = T.govde_boru(alt - .05, G.belY + .20 * o, lambda y, A: .0165 * o, sark=.06)
    def kol(p): return np.where(p[:, 0] > 0, T.kol_t(p, "Left")[0], T.kol_t(p, "Right")[0])
    def sdf(p): t = kol(p); d, fi, w = T.Y.isaretli(p, 8); kw = T.Y.al(T.kolW, fi, w); return Y.smin(d - (.0165 + .050 * ss(.15, 1.15, t) * ss(.3, .7, kw)) * o, T.boru_uzak(p, B), .014)
    v, f = K.sdf_ag(sdf, [-.62, alt - .06, -.34], [.62, 1.46 * o, .38], h=.0085, yum=1.6, duz=5); v, f = K.kes(v, f, np.where(np.abs(v[:, 0]) < .20 * o, v[:, 1] - alt, .05)); v, f = K.kes(v, f, ny + .010 * o - .30 * (v[:, 2] - nz) - v[:, 1]); h = np.clip((v[:, 1] - G.belY) / (ny - G.belY), 0, 1)
    v, f = K.kes(v, f, np.where((v[:, 2] > nz) & (v[:, 1] > G.belY), np.abs(v[:, 0]) - (.006 + .068 * h ** 1.15) * o, .05)); _, fi, w = T.Y.isaretli(v, 8); kw = T.Y.al(T.kolW, fi, w); v, f = K.kes(v, f, np.where(kw > .35, (1.12 - kol(v)) * .25, .05)); v, f = K.en_buyuk(v, f); v = K.kenar_duz(v, f, sig=.008)
    n = K.normaller(v, f); k = np.sin(v[:, 1] / o * 26 + 20 * np.abs(v[:, 0]) / o); v = v + n * (k * .0018 * o)[:, None]; W = K.agirlik(v, f, T.Y, T.W, 24); s = np.clip(k * .5, -1, 1)[:, None]; c = np.where(s > 0, SIY + (SIY_A - SIY) * s, SIY + (SIY_G - SIY) * -s); V2, F2, src, ast = K.cift_yuz(v, f, .0046 * o, 1.3)
    T.ekle("ceket", V2, F2, np.where((ast > .6)[:, None], SIY_G, c[src]), W[src]); G.hedef["ceket"] = 7000; G.carp.append((v, f)); G.yuzey(v, f, W); G._kum = (v, f); Yt = K.Yuzey(v, f)
    ys = np.linspace(ny - .004 * o, G.belY + .020 * o, 40); hh = np.clip((ys - G.belY) / (ny - G.belY), 0, 1)                        # ön kenarda krem biye
    for sx in (1, -1):
        x = sx * (.006 + .068 * hh ** 1.15 + .0045) * o; t = Yt.isin(np.c_[x, ys, np.full(40, .5)], np.tile([0, 0, -1.0], (40, 1)), .7)[0]; P = np.c_[x, ys, .5 - t][np.isfinite(t)]; P = P[P[:, 2] > nz]
        if len(P) > 6: G.giy("biye", *Y.serit(Yt, P, .0048 * o, .0030, False, yum=1.5)[:2], KREM)
    n = K.normaller(v, f); _, fi, w_ = T.Y.isaretli(v, 8); kw = K.duzle(np.repeat(T.Y.al(T.kolW, fi, w_)[:, None], 3, 1), f, 6)[:, 0]; kn = K.duzle(n, f, 2); kn /= np.linalg.norm(kn, axis=1, keepdims=True) + 1e-9
    for sd, y_ in Y.YON.items():                                                                                                 # kol ağzı deseni kolun kendi kumaşından kesilir: kolla birebir oynar
        a, e, hd = j[sd + "UpperArm"], j[sd + "LowerArm"], j[sd + "Hand"]; ek = nrm((e - a)[None])[0]; L_ = np.linalg.norm(e - a); d = nrm((R(0, .1, 1) - ek * (R(0, .1, 1) @ ek))[None])[0]; x = np.cross(ek, d); yan = v[:, 0] * y_ > .03; t = T.kol_t(v, sd)[0]; h = v - a; h = h - (h @ ek)[:, None] * ek; q = (np.arctan2(h @ x, h @ d) / 2 / np.pi) % 1; rad = np.maximum(np.linalg.norm(h, axis=1), .03); bb = (t - .66) * L_
        Fn = lambda q_, b_: desen(q_, b_, 21 + (y_ > 0), (.030 + .012 * np.sin(2 * np.pi * q_ + .6) + .006 * np.sin(4 * np.pi * q_)) * o, .72)
        F = Fn(q, bb); g = np.maximum(np.hypot((Fn(q, bb + .001) - Fn(q, bb - .001)) / .002, (Fn(q + .003, bb) - Fn(q - .003, bb)) / (.006 * 2 * np.pi * rad)), .35); u = np.where(yan, np.minimum((kw - .5) * .08, (t - .62) * L_), -.05); ck = .0034
        def yama(s_, kalk, renk, ad_):
            vv, ff, ww = K.kes(v + kn * kalk * o, f, s_, W)
            if len(ff) > 8: T.ekle(ad_, vv, ff, renk, ww)
        yama(np.minimum(F / g + ck * o, u), .0032, KREM, "kolkatk")
        for a0, b0, c0 in BANT: yama(np.minimum(np.minimum(F - a0 * o, b0 * o - F) / g - ck * o * .5, u - ck * o), .0054, c0, "kolkat")
        ed = np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]); _, ix, sy = np.unique(np.sort(ed, 1), axis=0, return_index=True, return_counts=True); ed = ed[ix[sy == 1]]; ed = ed[yan[ed].all(1) & (kw[ed].min(1) > .35) & (t[ed].min(1) > .95)]; son = dict(map(tuple, ed)); yol = []                        # kol ağzının gerçek kenarı
        while son:
            z = [next(iter(son))]
            while z[-1] in son: z.append(son.pop(z[-1]))
            if len(z) > len(yol): yol = z
        print("AGIZ", sd, len(yol)); L = v[yol]; L = gf(L, 1.2, axis=0, mode="wrap"); kenar(G, L + kn[yol] * .0010 * o, kn[yol], W[yol], .0042, .0042)
    cz = j["Hips"][2]; na, nr = 70, 46; q = np.linspace(0, 1, na); a_ = np.radians(3 + 80 * q); D = np.stack([np.sin(a_), 0 * a_, np.cos(a_)], 1); ys = G.belY + np.linspace(.115, .046, nr) * o; P = np.full((na, nr, 3), np.nan)      # kuşağın üstünde sol önde aynı desen
    for k in range(nr): O = np.c_[0 * a_, np.full(na, ys[k]), np.full(na, cz)]; t = Yt.isin(O, D, .4)[0]; P[:, k] = O + D * (t + .0062 * o)[:, None]
    ok = np.isfinite(P[..., 0]); r = np.where(ok, np.linalg.norm(P - np.stack([np.tile([0, y, cz], (na, 1)) for y in ys], 1), axis=2), np.nan)
    for k in range(nr): m = ok[:, k]; r[:, k] = np.interp(np.arange(na), np.where(m)[0], r[m, k]) if m.sum() > 3 else np.nan
    if np.isfinite(r).all():
        P = np.stack([np.c_[0 * a_, np.full(na, y), np.full(na, cz)] for y in ys], 1) + D[:, None] * r[..., None]; hh = np.clip((ys - G.belY) / (ny - G.belY), 0, 1); gec = P[..., 0] - (.006 + .068 * hh ** 1.15 + .008) * o; qq = np.tile(q[:, None], (1, nr)); bb = np.tile(np.linspace(0, .069, nr) * o, (na, 1))
        F = desen(qq * .5, bb, 8, (.052 - .040 * np.sin(np.pi * np.clip(qq * 1.05, 0, 1)) ** .8 + .10 * ss(.80, 1.0, qq)) * o, .5); desen_giy(G, P, np.repeat(D[:, None], nr, 1), F, gec, Y.agirlik_kop(T, P.reshape(-1, 3), v, W), "onkat"); G.hedef.update(onkat=1600, onkatk=900)
    G.hedef.update(kolkat=9000, kolkatk=5000, biye=900); return v, f, W


def etek(G, v, f, W):
    """kalçaya inen etek: önü açık, altında taş katmanları"""
    o, T, j = G.o, G.T, G.j; cz = j["Hips"][2]; pv, pf = G.pant[0], G.pant[3].f; Yp = K.Yuzey(pv, pf); Yc = K.Yuzey(v, f); ust = G.belY + .012 * o; na = 240; dg = np.arange(na) * 360 / na; a = np.radians(dg); D = np.stack([np.sin(a), 0 * a, np.cos(a)], 1); O = np.c_[0 * a, 0 * a, np.full(na, cz)]; nr = 96
    boy = (.285 + .012 * np.cos(a)) * o; sk = np.linspace(0, 1, nr); yk = ust - boy[:, None] * sk; r = np.zeros((na, nr)); tu = Yc.isin(O + UP * ust + D * .5, -D, .5)[0]; r0 = np.where(np.isfinite(tu), .5 - tu, np.nan); r0 = np.interp(np.arange(na), np.where(np.isfinite(r0))[0], r0[np.isfinite(r0)])
    for k in range(nr):
        for q_ in (Yp, Yc) if sk[k] < .22 else (Yp,): t = q_.isin(O + D * .5 + UP * yk[:, k:k + 1], -D, .5)[0]; z = np.where(np.isfinite(t), .5 - t, 0); r[:, k] = np.maximum(r[:, k], np.where(z < .30 * o, z, 0))
    r = np.maximum(r, r0[:, None] - .012 * o); r = np.maximum.accumulate(r, 1); y1 = lambda x, s_: gf(x, s_, axis=0, mode="wrap"); r = gf(y1(np.maximum(r, y1(r, 6)), 5), 5, axis=1, mode="nearest"); kiv = np.sin(a * 9)[:, None]; r = r + (.0125 + (.026 + .012 * np.exp(-((dg - 180) / 38) ** 2)[:, None]) * sk + .0050 * kiv * sk ** 1.3) * o
    np_ = 281; q = np.linspace(0, 1, np_); yir = 1.5 + 8.5 * sk ** .9; A = yir + (360 - 2 * yir) * q[:, None]; ks = np.r_[dg, 360]; al = lambda x: np.stack([np.interp(A[:, k], ks, np.r_[x[:, k], x[:1, k]]) for k in range(nr)], 1); rr, yy = al(r), al(yk); ar = np.radians(A); DD = np.stack([np.sin(ar), 0 * ar, np.cos(ar)], 2); P = DD * rr[..., None]; P[..., 1] = yy; P[..., 2] += cz      # önü yukarıdan aşağı açılan yırtmaç
    w = Y.agirlik_kop(T, P.reshape(-1, 3), pv, K.agirlik(pv, pf, T.Y, T.W, 10)); w[:, G.kolI] = 0; w = (w / w.sum(1, keepdims=True)).reshape(np_, nr, -1); w = gf(gf(w, 16, axis=0, mode="nearest"), 5, axis=1, mode="nearest"); w = (w / w.sum(2, keepdims=True)).reshape(np_ * nr, -1)
    zem = np.repeat((SIY + (SIY_A - SIY) * np.clip(np.sin(ar[:, :1] * 9), 0, 1) * .6)[:, None], nr, 1); kaplama(G, "palto", P - DD * .0075 * o, DD.reshape(-1, 3), .0040 * o, SIY_G, SIY_G, lambda vv: np.r_[w, w, np.zeros((len(vv) - 2 * len(w), w.shape[1]))]); G.carp.append((P.reshape(-1, 3), K.izgara_yuz(np_, nr)))
    qq = np.tile(q[:, None], (1, nr)); bb = np.tile(sk * .285 * o, (np_, 1)); F = desen(qq, bb, 12, (.150 - .055 * np.sin(2 * np.pi * qq + .9) - .020 * np.sin(6 * np.pi * qq + 1.0) + .012 * np.cos(4 * np.pi * qq)) * o, 1.9); dis = P + DD * .0012 * o; f_ = K.izgara_yuz(np_, nr); V_ = P.reshape(-1, 3); n_ = np.cross(V_[f_[:, 1]] - V_[f_[:, 0]], V_[f_[:, 2]] - V_[f_[:, 0]]); f_ = f_ if (n_ * DD.reshape(-1, 3)[f_[:, 0]]).sum() > 0 else f_[:, ::-1]
    vu, fu, wu, cu = K.kes(V_, f_, .008 * o - F.reshape(-1), w, zem.reshape(-1, 3)); G.T.ekle("serit", vu, fu, cu, wu); desen_giy(G, dis, DD, F, np.full(F.shape, .01), w, "desen")
    i_ = np.arange(np_ * nr).reshape(np_, nr); L_ = np.concatenate([i_[0, :-1], i_[:, -1], i_[-1, -2::-1]]); kenar(G, (P + DD * .0008 * o).reshape(-1, 3)[L_], DD.reshape(-1, 3)[L_], w[L_], .0040, .0042, ad="cizgi"); G.hedef.update(palto=8000, desen=20000, desenk=11000, serit=9000, cizgi=3000, katkenar=6000)   # adlar salla.py UZER listesinde: astar, kumaş, desen ve kenar oyunda aynı zincirle sallanır


def yaka(G, v, W):
    """boynu çevreleyen dik, önü açık geniş yaka + krem kenar"""
    o, T = G.o, G.T; nz, ny = G.j["Neck"][2], G.boyun; na, nr = 160, 9; dg = np.linspace(42, 318, na); a = np.radians(dg); D = np.stack([np.sin(a), 0 * a, np.cos(a)], 1); on = .5 + .5 * np.cos(a); q = T.Y.isin(np.c_[0 * a, np.full(na, ny), np.full(na, nz)], D, .3)[0]; r0 = gf(np.minimum(np.where(np.isfinite(q), q, .06), .085 * o), 12, mode="nearest"); s = np.linspace(0, 1, nr)
    r = r0[:, None] + (.017 + (.016 + .016 * on[:, None]) * s + .004 * np.sin(s * np.pi)) * o; P = R(0, 0, nz) + D[:, None] * r[..., None]; P[..., 1] = ny + (-.030 - .020 * on[:, None] + s * (.076 + .016 * on[:, None])) * o; Wf = lambda x: Y.agirlik_kop(T, x, v, W); kaplama(G, "yaka", P, np.repeat(D, nr, 0), .0060 * o, SIY, SIY_G, Wf)
    L = np.concatenate([P[0, :-1], P[:, -1], P[-1, -2::-1]]); N = np.concatenate([D[:1].repeat(nr - 1, 0), D, D[-1:].repeat(nr - 1, 0)]); tg = nrm(np.gradient(gf(L, 1.0, axis=0, mode="nearest"), axis=0)); N = nrm(N - tg * (N * tg).sum(1, keepdims=True)); vv, ff, _ = Y.supur(L, N, np.cross(tg, N), np.array([np.c_[np.cos(TH) * .0046, np.sin(TH) * .0034] * o] * len(L)), False); T.ekle("yakabiye", vv, ff, KREM, Wf(vv)); G.hedef.update(yaka=1800, yakabiye=1600)


def file(G):
    """göğüs açıklığında file: içliğin üstünde ten rengi kat ve iplikler"""
    o, T = G.o, G.T; ic = [q for q in T.parca if q["ad"].startswith("ic")][0]; V, F, Wb = ic["v"], ic["f"], ic["W"]; nz, ny = G.j["Neck"][2], G.boyun; e = G.kv, G.kW, G.Yt; G.yuzey(V, F, Wb); Yi = K.Yuzey(V, F); y0 = ny - .135 * o
    m = lambda p: np.minimum(p[:, 1] - y0 - .8 * p[:, 0] ** 2 / o, np.minimum(.105 * o - np.abs(p[:, 0]), p[:, 2] - nz)); v, f = K.kes(V, F, m(V)); n = K.normaller(v, f); _, fi, w = T.Y.isaretli(v, 8); T.ekle("ten", v + n * .0012, f, TEN, Y.agirlik_kop(T, v, V, Wb)); G.carp.append((v + n * .0012, f)); Yf = K.Yuzey(v + n * .0012, f)
    for sg in (1, -1):
        for c in np.arange(-.30, .30, .0165):
            s_ = np.linspace(-.12, .12, 60); L = np.c_[s_, ny - .06 + sg * s_ * 1.0 + c, np.full(60, .5)] * [o, 1, 1]; t = Yf.isin(L, np.tile([0, 0, -1.0], (60, 1)), .6)[0]; q = L - np.c_[0 * s_, 0 * s_, np.where(np.isfinite(t), t, 0)]; ok = np.isfinite(t) & (m(q) > .001)
            if ok.sum() > 5: q = q[ok]; tg = nrm(np.gradient(q, axis=0)); N = np.tile(R(0, 0, 1.0), (len(q), 1)); N = nrm(N - tg * (N * tg).sum(1, keepdims=True)); vv, ff, _ = Y.supur(q + N * .0006, N, np.cross(tg, N), np.array([np.c_[np.cos(TH[::2]), np.sin(TH[::2])] * .0014 * o] * len(q)), False); T.ekle("file", vv, ff, SIY_G, Y.agirlik_kop(T, vv, V, Wb))
    G.hedef["file"] = 5000; G.kv, G.kW, G.Yt = e


def kusak(G, v, f, W):
    m_ = W[:, G.kolI].sum(1) < .02; f = f[m_[f].all(1)]; W = W.copy(); W[:, G.kolI] = 0; W = W / np.maximum(W.sum(1, keepdims=True), 1e-6); kul = np.unique(f); yn = np.zeros(len(v), int); yn[kul] = np.arange(len(kul)); v, W, f = v[kul], W[kul], yn[f]      # kemer yalnız gövdeyle oynar, kolla çekilmez
    o, T = G.o, G.T; Yt = K.Yuzey(*G.carp[-1]); Yc = K.Yuzey(v, f); cz = G.j["Hips"][2]; a = np.linspace(0, 2 * np.pi, 121); D = np.stack([np.sin(a), 0 * a, np.cos(a)], 1); r = np.zeros(121)
    for y in (-.020, 0, .020, .040):
        for q in (Yc, Yt): z = q.isin(np.c_[0 * a, np.full(121, G.belY + y * o), np.full(121, cz)] + D * .5, -D, .5)[0]; r = np.maximum(r, np.where(np.isfinite(z), .5 - z, 0))
    r = np.where(r > .05, r, np.median(r)); r = gf(r[:-1], 3, mode="wrap"); r = np.r_[r, r[:1]]
    def halka(y0, h, pay, ad, renk): P = np.stack([R(0, 0, cz) + UP * (G.belY + (y0 + s * h) * o) + D * (r + pay * o)[:, None] for s in np.linspace(-.5, .5, 6)], 1); kaplama(G, ad, P, np.repeat(D, 6, 0), .0046 * o, renk, SIY_G, lambda x: Y.agirlik_kop(T, x, v, W))
    halka(.012, .066, .0060, "obi", SIY_A); halka(.036, .006, .0085, "obi", SIY_G); halka(-.012, .006, .0085, "obi", SIY_G); G.hedef["obi"] = 1500; p = R(0, G.belY + .012 * o, cz + (r[0] + .0135 * o)); w0 = Y.agirlik_kop(T, p[None], v, W)[0]; S = lambda c, x, y, z, rd, k: T.ekle("toka", *Y.kutu(c, X1, UP, R(0, 0, 1.0), x * o, y * o, z * o, rd)[:2], k, np.repeat(w0[None], len(Y.kutu(c, X1, UP, R(0, 0, 1.0), x * o, y * o, z * o, rd)[0]), 0))
    S(p, .052, .029, .0045, .004, MET); S(p + R(0, 0, .0035) * o, .046, .023, .0020, .002, MET * 1.06)
    for sx in (-1, 1):
        for sy in (-1, 1): S(p + R(sx * .0415, sy * .0185, .0055) * o, .0034, .0034, .0024, .0014, MET * .62)
        for k in (0, 1): S(p + R(sx * (.068 + .016 * k), 0, -.006 - .004 * k) * o, .0045, .031, .0034, .0016, SIY_G)


def kollar(G):
    """çıplak ön kol, koyu sargı, üstünde yarıklı bakır bileklik"""
    o, T, j = G.o, G.T, G.j; t = np.where(T.v[:, 0] > 0, T.kol_t(T.v, "Left")[0], T.kol_t(T.v, "Right")[0]); v, f, W, n = K.kes(T.v, T.f, np.where(T.kolW > .5, np.minimum(1.99 - t, t - .60) * .2, -.05), T.W, T.n); T.ekle("ten", v + nrm(n) * .0004, f, TEN, W, nrm(n)) if False else T.ekle("ten", v + nrm(n) * .0004, f, TEN, W)
    for sd, y_ in Y.YON.items():
        e, h = j[sd + "LowerArm"], j[sd + "Hand"]; ek = nrm((h - e)[None])[0]; L2 = np.linalg.norm(h - e); d = nrm((R(0, .1, 1) - ek * (R(0, .1, 1) @ ek))[None])[0]; x = np.cross(ek, d); m = T.v[:, 0] * y_ > .03; Yk = K.Yuzey(T.v, T.f[m[T.f].all(1)]); q = np.linspace(0, 2 * np.pi, 61); D = np.cos(q)[:, None] * d + np.sin(q)[:, None] * x; Wf = lambda p: Y.agirlik_kop(T, p, T.v, T.W)
        kolm = (T.kolW > .5) & (T.v[:, 0] * y_ > .03); Vk = T.v[kolm]; tk = (Vk - e) @ ek / L2; us = np.linspace(.15, .97, 12); Cn = []                # kolun gerçek ortası (kemik ortada değil): kesitlerin orta noktasından geçen doğru
        for w_ in us: q_ = Vk[np.abs(tk - w_) < .05]; ax, bx = (q_ - e) @ d, (q_ - e) @ x; Cn.append([(np.percentile(ax, 3) + np.percentile(ax, 97)) / 2, (np.percentile(bx, 3) + np.percentile(bx, 97)) / 2])
        Cn = np.array(Cn); fa, fb = np.polyfit(us, Cn[:, 0], 1), np.polyfit(us, Cn[:, 1], 1); print("KOL ORTA", sd, np.round(Cn.mean(0) / o, 4)); e0 = e; e = e0 + d * fa[1] + x * fb[1]; ek = ek * L2 + d * fa[0] + x * fb[0]; L2 = np.linalg.norm(ek); ek = ek / L2; d = nrm((d - ek * (d @ ek))[None])[0]; x = np.cross(ek, d); D = np.cos(q)[:, None] * d + np.sin(q)[:, None] * x
        Yk = K.Yuzey(T.v, T.f[kolm[T.f].all(1)])
        def yari(u): z = Yk.isin(e + ek * u * L2 + D * .10, -D, .10)[0]; r = np.where(np.isfinite(z), .10 - z, np.nan); r = np.interp(np.arange(61), np.where(np.isfinite(r))[0], r[np.isfinite(r)]); r = np.minimum(r, np.median(r) * 1.5); r = gf(r[:-1], 1.5, mode="wrap"); return np.r_[r, r[:1]]
        u = np.linspace(.20, .97, 61); ry = np.stack([yari(k) for k in u], 1); ry = gf(ry, 2, axis=1, mode="nearest"); tur = (u - .20) / .77 * 9; P = e + ek * (u * L2)[None, :, None] + D[:, None] * (ry + (.0050 + .0022 * ((tur[None] + q[:, None] / 2 / np.pi) % 1)) * o)[..., None]; P[-1] = P[0]; kaplama(G, "sargi", P, np.repeat(D, 61, 0), .0030 * o, SAR, SIY_G, Wf)
        u0, u1 = .50, .90; ub = np.linspace(u0, u1, 11); rb = np.stack([np.interp(ub, u, ry[i]) for i in range(61)]); duz = np.polyval(np.polyfit(ub, np.percentile(rb, 80, axis=0), 1), ub); duz = duz.mean() + (duz - duz.mean()) * .75; rb = np.maximum(duz + .45 * (rb.mean(1) - rb.mean())[:, None], rb + .001 * o) + .0085 * o      # düz, uzun silindir
        P = e + ek * (ub * L2)[None, :, None] + D[:, None] * rb[..., None]; P[-1] = P[0]; kaplama(G, "bakir", P, np.repeat(D, 11, 0), .0046 * o, BKR, BKR * .45, Wf)
        yer = lambda i, u_: (e + ek * u_ * L2 + D[i] * np.interp(u_, ub, rb[i]), D[i]); th = np.linspace(0, 2 * np.pi, 20, endpoint=False)
        for u_ in (u0 + .014, u1 - .014):                                                                                        # ince düz kenar bandı
            L = np.stack([yer(i, u_)[0] for i in range(60)]); vv, ff, _ = Y.supur(L + D[:60] * .0004 * o, D[:60], np.tile(ek, (60, 1)), np.array([np.c_[np.cos(TH) * .0020, np.sin(TH) * .0062] * o] * 60), True); T.ekle("bakir", vv, ff, BKR_A, Wf(vv))
        for k in range(8):                                                                                                       # yuvarlak uçlu uzun buhar yarıkları: ince kabartma çerçeve + koyu iç
            i = int(round(k * 7.5 + 3)) % 60; hl, hw = .118 * L2, .0044 * o; kap = np.c_[np.cos(th) * hw, np.sin(th) * hw + np.where(np.sin(th) >= 0, 1, -1) * (hl - hw)]
            def yuz(K_, kalk): u_ = .70 + K_[:, 1] / L2; c = np.stack([yer(i, w_)[0] for w_ in u_]); return c + np.cross(ek, D[i]) * K_[:, :1] + D[i] * kalk * o
            A = yuz(kap, .0013); vv = np.r_[A, A.mean(0)[None], yuz(kap, -.0010)]; n_ = len(kap); ff = np.array([(x_, (x_ + 1) % n_, n_) for x_ in range(n_)] + [(x_, n_ + 1 + x_, (x_ + 1) % n_) for x_ in range(n_)] + [((x_ + 1) % n_, n_ + 1 + x_, n_ + 1 + (x_ + 1) % n_) for x_ in range(n_)])
            if (np.cross(vv[ff[0, 1]] - vv[ff[0, 0]], vv[ff[0, 2]] - vv[ff[0, 0]]) @ D[i]) < 0: ff = ff[:, ::-1]
            T.ekle("yarik", vv, ff, SIY_G * .7, Wf(vv)); C_ = yuz(kap * [1.12, 1.012], .0008); tg = nrm(np.roll(C_, -1, 0) - np.roll(C_, 1, 0)); N = np.tile(D[i], (n_, 1)); vv, ff, _ = Y.supur(C_, N, np.cross(tg, N), np.array([np.c_[np.cos(TH[::2]), np.sin(TH[::2])] * .0010 * o] * n_), True); T.ekle("yarik", vv, ff, BKR * .7, Wf(vv))
        for i in (0, 15, 30, 45):                                                                                                # köşelerde birer perçin
            for u_ in (u0 + .050, u1 - .050): p, d_ = yer((i + 7) % 60, u_); b = Y.kutu(p + d_ * .0008 * o, np.cross(ek, d_), ek, d_, .0024 * o, .0024 * o, .0018 * o, .0014); T.ekle("bakir", b[0], b[1], BKR_A, Wf(b[0]))
    G.hedef["yarik"] = 6000
    G.hedef.update(sargi=3000, bakir=9000)


def ss_yukemuri(G):
    dar.tak(G, pay=(.0070, .0185, .0245, .0225, .0088)); G.alt(SIY_A, PAN, kol=.70, sargi=SAR, pa=.72, bol=.040, yaka=.004); kollar(G); file(G); v, f, W = haori(G); etek(G, v, f, W); yaka(G, v, W); kusak(G, v, f, W)


if __name__ == "__main__":
    g = sys.argv[1]; os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); G = Kn("ss_yukemuri", g); ss_yukemuri(G); G.yaz("ss_yukemuri", "ozgun"); print("BITTI", g)
