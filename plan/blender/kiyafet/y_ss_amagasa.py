"""ss_amagasa: Amagasa (erkek + kadın) — 2026-12-29, sıfırdan. Kaynak: refs/kiyafet/ai/yagmur.png (kullanıcının ürettirdiği tasarım; köy işareti alınmadı)
  - başta şemsiye kapüşon: 12 çelik tel, teller arasında çöken erik rengi kumaş, içi hardal, tel uçlarında damla boncuk / çıngırak
  - yandan üç klipsle kapanan, yanları yırtmaçlı diz üstü yağmurluk (yırtmaçtan hardal astar), göğüste fermuarlı hardal cep, sol pazıda işaretsiz levha
  - koyu uzun kollu içlik + el üstü koruyucu, lacivert bol pantolon, koyu baldır sargısı
python y_ss_amagasa.py <m|f>"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kanon_k import *
import dar
from scipy.ndimage import gaussian_filter1d, gaussian_filter

H = K.hexc
ER, ER_A, ER_G = H("4A3152"), H("6F5478"), H("2C1C33"); HAR, HAR_G = H("C9992A"), H("8E6A1C"); TEL = H("5F8E98"); KOY, KOY_A = H("26242B"), H("3A3841"); LAC = H("38456A"); MET = H("B4B8BE")


def lev(G, ad, P, D, kal, dis, ic, ken, w):
    m = P.shape[0] * P.shape[1]; vv, ff = Y.levha(P, kal); s = ((vv[:m] - vv[m:2 * m]) * D).sum() > 0; g = lambda c: np.tile(c, (m, 1)) if np.ndim(c) == 1 else c.reshape(-1, 3); A, B_ = g(dis), g(ic); i_ = np.arange(m).reshape(P.shape[:2]); L = np.concatenate([i_[:, 0], i_[-1, 1:], i_[-2::-1, -1], i_[0, -2:0:-1]]); q = len(vv) - 2 * m
    if len(w) != m: w = np.repeat(w[:1], m, 0)
    G.T.ekle(ad, vv, ff, np.r_[A if s else B_, B_ if s else A, np.tile(ken, (q, 1))], np.r_[w, w, w[np.resize(L, q)]])


def ton(k): k = np.clip(k, -1, 1)[..., None]; return np.where(k > 0, ER + (ER_A - ER) * k, ER + (ER_G - ER) * -k)


def mont(G):
    o, T, j = G.o, G.T, G.j; nz, ny = j["Neck"][2], G.boyun; alt = G.belY - .050 * o; B = T.govde_boru(alt - .05, G.belY + .16 * o, lambda y, A: .010 * o, sark=.06)
    def sdf(p): t = np.where(p[:, 0] > 0, T.kol_t(p, "Left")[0], T.kol_t(p, "Right")[0]); d, fi, w = T.Y.isaretli(p, 8); kw = T.Y.al(T.kolW, fi, w); return Y.smin(d - (.0165 + .022 * ss(.2, .95, t) * ss(.3, .7, kw)) * o, T.boru_uzak(p, B), .013)
    v, f = K.sdf_ag(sdf, [-.55, alt - .05, -.32], [.55, 1.46 * o, .36], h=.0085, yum=1.6, duz=5); v, f = K.kes(v, f, v[:, 1] - alt); v, f = K.kes(v, f, ny + .008 * o - .30 * (v[:, 2] - nz) - v[:, 1]); _, fi, w = T.Y.isaretli(v, 8); kw = T.Y.al(T.kolW, fi, w); t = np.where(v[:, 0] > 0, T.kol_t(v, "Left")[0], T.kol_t(v, "Right")[0]); v, f = K.kes(v, f, np.where(kw > .35, (.96 - t) * .25, .05)); v, f = K.en_buyuk(v, f); v = K.kenar_duz(v, f, sig=.008); n = K.normaller(v, f)
    by = (v[:, 1] - G.belY) / o; k = np.sin(by * 52 + 24 * v[:, 0] / o) * ss(.17, .01, by); v = v + n * (k * .0032 * o)[:, None]; W = K.agirlik(v, f, T.Y, T.W, 24); isl = ss(.75, .98, np.sin(v[:, 0] * 130 + 2.5 * np.sin(v[:, 1] * 18))) * .55; V2, F2, src, ast = K.cift_yuz(v, f, .0046 * o, 1.3); G.T.ekle("mont", V2, F2, np.where((ast > .6)[:, None], HAR_G, ton(k * .5 + isl)[src]), W[src]); G.hedef["mont"] = 9000; G.carp.append((v, f)); G.yuzey(v, f, W); G._kum = (v, f); Yt = K.Yuzey(v, f)
    def on(x, y): x, y = np.broadcast_arrays(np.atleast_1d(x).astype(float), y); t = Yt.isin(np.c_[x, y, np.full(len(x), .5)], np.tile([0, 0, -1.0], (len(x), 1)), .7)[0]; P = np.c_[x, y, .5 - t][np.isfinite(t)]; return P[P[:, 2] > nz - .02]
    ys = np.linspace(ny - .050 * o, alt + .004 * o, 60); xs = lambda y: -.030 * o - .020 * o * ss(ny, alt, y); G.giy("dikis", *Y.serit(Yt, on(xs(ys), ys), .0075 * o, .0036, False, yum=2)[:2], ER_G)
    for y in (ny - .095 * o, ny - .185 * o, ny - .275 * o):                                                                      # üç klips
        p = on(xs(np.array([y])) + .004 * o, np.array([y])); 
        if not len(p): continue
        c, fi, w, _ = Yt.yakin(p); N = nrm(Yt.al(Yt.n, fi, w))[0]; X_ = nrm(np.cross(UP, N)[None])[0]; U_ = np.cross(N, X_); w0 = Y.agirlik_kop(T, c, v, W)[0]
        for dx, hx, hy, c_ in ((0, .0290, .0095, KOY), (.012, .0100, .0060, KOY_A)): b = Y.kutu(c[0] + X_ * dx * o + N * (.0060 if dx == 0 else .0098) * o, X_, U_, N, hx * o, hy * o, .0042 * o, .0026); T.ekle("klips", b[0], b[1], c_, np.repeat(w0[None], len(b[0]), 0))
    p = on(.066 * o, np.array([ny - .160 * o]))
    if len(p): G.desen(p[0], .050, lambda u, w: np.maximum(np.abs(u) - .60, np.abs(w) - 1.0), HAR, ad="cep", yuzey=(v, f), pay=.0040, kal=.0030, bol=2); G.desen(p[0] + R(-.012, .002, 0) * o, .040, lambda u, w: np.maximum(np.abs(u) - .085, np.abs(w) - .95), KOY, ad="cep", yuzey=(v, f), pay=.0078, kal=.0014, bol=3); G.desen(p[0] + R(-.012, .034, 0) * o, .0065, lambda u, w: np.maximum(np.abs(u) - .8, np.abs(w) - 1.4), MET, ad="cep", yuzey=(v, f), pay=.0100, kal=.0020, bol=3)
    G.hedef.update(dikis=300, klips=500, cep=1500); return v, f, W


def etek(G):
    """ön ve arka parça; iki yan yırtmaçta hardal astar"""
    o, T, j = G.o, G.T, G.j; cz = j["Hips"][2]; Yp = K.Yuzey(G.pant[0], G.pant[3].f); ust = G.belY - .022 * o
    for g0, g1, L0 in ((-84, 84, .330), (96, 264, .385)):
        na, nr = 110, 44; dg = np.linspace(g0, g1, na); a = np.radians(dg); s = np.linspace(0, 1, nr); D = np.stack([np.sin(a), 0 * a, np.cos(a)], 1); x = np.linspace(-1, 1, na); y = ust - (L0 + .050 * np.abs(x) ** 3 - (.05 * ss(.12, 0, np.abs(x + .22)) if g0 < 0 else 0))[:, None] * o * s; r = np.zeros((na, nr)); O = np.c_[0 * a, 0 * a, np.full(na, cz)]
        for k in range(nr): t = Yp.isin(O + D * .5 + UP * y[:, k:k + 1], -D, .5)[0]; r[:, k] = np.where(np.isfinite(t), .5 - t, 0)
        r = np.maximum.accumulate(r, 1); r = np.maximum(r, gaussian_filter1d(r, 7, axis=0, mode="nearest")); r = gaussian_filter(r, (5, 2), mode="nearest") + (.010 + .030 * s + (.010 * np.sin(np.radians(dg * 6)))[:, None] * s ** 1.3 + .014 * (np.abs(x) ** 6)[:, None] * s) * o; P = O[:, None] + D[:, None] * r[..., None]; P[..., 1] = y; kv = np.sin(np.radians(dg * 6))[:, None] * (.25 + .5 * s) + .5 * ss(.8, 1, np.sin(dg * .8))[:, None] * (1 - s)
        C = ton(kv); C[(np.abs(x) > .965)] = ER_G; C[:, -2:] = ER_G; w = K.agirlik(P.reshape(-1, 3), K.izgara_yuz(na, nr), T.Y, T.W, 50); w[:, G.kolI] = 0; w = w / w.sum(1, keepdims=True); lev(G, "palto", P, np.repeat(D, nr, 0), .0046 * o, C, HAR, ER_G, w)
    G.hedef["palto"] = 8000


def kapuson(G):
    """şemsiye kapüşon: tepe başın üstünde; önü alında, yanları çenede, arkası ensede. Altında boyuna inen etek"""
    o, T, j = G.o, G.T, G.j; bi = T.P.ad.index; ih, iu, ib = bi("Head"), bi("UpperChest"), bi("Neck"); hv = T.v[T.W[:, ih] > .6]; ty, ay = hv[:, 1].max(), hv[:, 1].min(); hh = ty - ay; hx = np.percentile(np.abs(hv[:, 0]), 98); hz = (hv[:, 2].max() + hv[:, 2].min()) / 2 - .012; dz = np.ptp(hv[:, 2]) / 2; print("KAFA %.3f %.3f hx %.3f hz %.3f dz %.3f" % (ty, ay, hx, hz, dz))
    wh = np.zeros((1, T.W.shape[1])); wh[0, ih] = 1; N_, kb = 12, 12; na, nr = N_ * kb + 1, 40; dg = np.linspace(0, 360, na) + 15; a = np.radians(dg); tel = np.linspace(0, N_, na); cok = np.sin((tel % 1) * np.pi); s = np.linspace(0, 1, nr); D = np.stack([np.sin(a), 0 * a, np.cos(a)], 1); on = (.5 + .5 * np.cos(a)); yan = np.abs(np.sin(a))
    R0 = np.maximum(hx, dz) + (.118 + .105 * yan ** 2 + .015 * on) * o; dip = ty - hh * (.26 + .46 * (1 - on ** 1.5) + .10 * yan * (1 - on)); tepe = ty + .092 * o; S = (1 - .085 * cok * (1 - .5 * on ** 3))[:, None] * s; rr = R0[:, None] * np.sin(S * 1.36) / np.sin(1.36); yy = tepe - (tepe - dip)[:, None] * (1 - np.cos(S * 1.36)) / (1 - np.cos(1.36)); rr = rr - (.012 * o * cok)[:, None] * np.sin(S * np.pi); P = np.stack([np.sin(a)[:, None] * rr, yy, hz + np.cos(a)[:, None] * rr], -1); Dn = np.repeat(D * .7 + UP * .7, nr, 0); kv = .45 * np.cos((tel % 1) * 2 * np.pi)[:, None] * s - .35 * s + .45 * ss(.55, .2, np.abs(s - .35))[None] * (np.sin(tel * 9) > .3)[:, None]
    C = ton(kv); C[:, -2:] = ER_G; lev(G, "kapuson", P, Dn, .0040 * o, C, HAR, ER_G, wh); th = np.linspace(0, 2 * np.pi, 7, endpoint=False)
    for k in range(N_):
        i = k * kb; q = P[i]; X_ = np.cross(UP, D[i]); u = nrm((q[-1] - q[-4])[None])[0]; L = np.r_[q[2::3], (q[-1] + u * .016 * o)[None]] + (UP * .7 + D[i] * .5) * .0042 * o; t = np.gradient(L, axis=0); X2 = np.tile(X_, (len(L), 1)); vv, ff, _ = Y.supur(L, nrm(np.cross(t, X2)), X2, np.array([np.c_[np.cos(th), np.sin(th)] * .0036 * o] * len(L)), False); G.T.ekle("tel", vv, ff, TEL, np.repeat(wh, len(vv), 0)); e = L[-1]
        ph = np.linspace(.02, np.pi - .02, 9); cg = k in (2, 3, 8, 9); rb = (.0125 if cg else .0058) * o; me = e - UP * ((.030 * o) if cg else 0); M = me + UP * (np.cos(ph) * rb)[:, None]; b8 = np.linspace(0, 2 * np.pi, 12, endpoint=False); vv, ff, _ = Y.supur(M, np.tile(R(0, 0, 1.0), (9, 1)), np.tile(X1, (9, 1)), np.array([np.c_[np.cos(b8), np.sin(b8)] * r for r in np.sin(ph) * rb]), False); c = np.tile(MET, (len(vv), 1)); c[np.abs(vv[:, 1] - me[1]) < .0016 * o] = KOY; G.T.ekle("cingirak", vv, ff, c if cg else MET, np.repeat(wh, len(vv), 0))
        if cg: b = Y.kutu((e + me) / 2 + UP * .006 * o, X1, UP, R(0, 0, 1.0), .0016 * o, .012 * o, .0016 * o, .0008); G.T.ekle("cingirak", b[0], b[1], KOY, np.repeat(wh, len(b[0]), 0))
    b = Y.kutu(R(0, tepe + .006 * o, hz), X1, R(0, 0, 1.0), UP, .010 * o, .010 * o, .014 * o, .006); G.T.ekle("tel", b[0], b[1], TEL, np.repeat(wh, len(b[0]), 0))
    na, nr = 90, 26; dg = np.linspace(52, 308, na); a = np.radians(dg); D = np.stack([np.sin(a), 0 * a, np.cos(a)], 1); s = np.linspace(0, 1, nr); on = np.clip(np.cos(a), 0, 1); y0, y1 = ay + hh * .62, G.boyun - .030 * o; nz = j["Neck"][2]; r0, r1 = np.maximum(hx, dz) + .070 * o, .105 * o; y = y0 + (y1 - .045 * o * on - y0)[:, None] * s; r = r0 + (r1 - r0) * ss(.25, 1, s)[None] + .006 * o * np.sin(np.radians(dg * 9))[:, None] * s; q = T.Y.isin(np.c_[0 * a, np.full(na, G.boyun - .02 * o), np.full(na, nz)], D, .3)[0]; r = np.maximum(r, np.minimum(np.where(np.isfinite(q), q, 0), .12 * o)[:, None] * ss(.6, 1, s) + .020 * o); z0 = hz + (nz - hz) * s; P = np.stack([np.sin(a)[:, None] * r, y, z0 + np.cos(a)[:, None] * r], -1); w = np.zeros((na * nr, T.W.shape[1])); g = np.repeat(ss(.35, .95, s)[None], na, 0).ravel(); w[:, ih] = 1 - g; w[:, iu] = g; lev(G, "kapuson", P, np.repeat(D, nr, 0), .0044 * o, ton(.5 * np.sin(np.radians(dg * 9))[:, None] * s - .1), HAR, ER_G, w)
    na, nr = 70, 14; q = np.linspace(0, 2 * np.pi, na); D = np.stack([np.sin(q), 0 * q, np.cos(q)], 1); on = .5 + .5 * np.cos(q); t = T.Y.isin(np.c_[0 * q, np.full(na, G.boyun - .012 * o), np.full(na, nz)], D, .3)[0]; r0 = gaussian_filter1d(np.minimum(np.where(np.isfinite(t), t, .07), .10 * o), 4, mode="wrap"); s = np.linspace(0, 1, nr); kub = np.sin(s * np.pi); P = R(0, 0, nz) + D[:, None] * (r0[:, None] + (.012 + .034 * kub + .014 * s) * o)[..., None]; P[..., 1] = G.boyun + (.034 - .030 * on[:, None] - .074 * s - .030 * on[:, None] * s) * o; w1 = np.zeros((1, T.W.shape[1])); w1[0, iu] = 1; lev(G, "boyunluk", P, np.repeat(D, nr, 0), .0046 * o, ton(.7 * kub[None] - .3 + .2 * np.sin(q * 5)[:, None]), HAR, ER_G, w1)      # boyunda toplanan kumaş
    G.hedef.update(kapuson=13000, tel=2600, cingirak=2600, boyunluk=1500)


def pazi(G, v, f, W):
    o, T, j = G.o, G.T, G.j; a, e = j["LeftUpperArm"], j["LeftLowerArm"]; ek = nrm((e - a)[None])[0]; L_ = np.linalg.norm(e - a); d = R(.62, .12, .78); d = nrm((d - ek * (d @ ek))[None])[0]; x = np.cross(ek, d); Yt = K.Yuzey(v, f); w0 = Y.agirlik_kop(T, (a + ek * .5 * L_)[None], v, W)[0][None]
    def r_(t, D): tt = Yt.isin(a + ek * t * L_ + D * .13, -D, .13)[0]; ok = np.isfinite(tt); return gaussian_filter1d(np.interp(np.arange(len(D)), np.where(ok)[0], .13 - tt[ok]), 3, mode="nearest")
    q = np.linspace(0, 2 * np.pi, 61); D = np.cos(q)[:, None] * d + np.sin(q)[:, None] * x; t = np.linspace(.42, .62, 7); P = np.stack([a + ek * s * L_ + D * (r_(s, D) + .004 * o)[:, None] for s in t], 1); lev(G, "pazibant", P, np.repeat(D, 7, 0), .0045 * o, KOY, KOY, KOY_A, w0); q = np.linspace(-.46, .46, 17); D = np.cos(q)[:, None] * d + np.sin(q)[:, None] * x; t = np.linspace(.40, .64, 5); rr = np.mean([r_(s, D).mean() for s in t]) + .012 * o; P = np.stack([a + ek * s * L_ + D * rr for s in t], 1); lev(G, "levha", P, np.repeat(D, 5, 0), .0045 * o, MET, MET * .6, MET * .8, w0)
    for i in (2, 14):
        for s in (1, 3): n = D[i]; b = Y.kutu(P[i, s] + n * .0045 * o, np.cross(ek, n), ek, n, .0026 * o, .0026 * o, .0016 * o, .0010); T.ekle("levha", b[0], b[1], MET * .55, np.repeat(w0, len(b[0]), 0))
    G.hedef.update(pazibant=500, levha=420)


def ss_amagasa(G):
    o = G.o; dar.tak(G, pay=(.0070, .0170, .0230, .0210, .0088)); G.alt(KOY, LAC, kol=1.95, sargi=KOY_A, pa=.66, bol=.032, yaka=.030); G.kolluk(KOY_A, 1.70, 1.98, (), pay=.0085); v, f, W = mont(G); etek(G); G.yuzey(v, f, W); G.halka("kemer", G.belY - .012 * o, .024, .0080 * o, ER_G); pazi(G, v, f, W); kapuson(G)


if __name__ == "__main__":
    g = sys.argv[1]; os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); G = Kn("ss_amagasa", g); ss_amagasa(G); G.yaz("ss_amagasa", "ozgun"); print("BITTI", g)
