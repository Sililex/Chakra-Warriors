"""ss_yukimichi: Yukimichi (erkek + kadın) — 2026-12-29, sıfırdan. Kaynak: refs/kiyafet/ai/77338a23 (kullanıcının ürettirdiği özgün tasarım; köy işareti alınmadı)
  - çeneye kadar çıkan kapitone krem yaka: çapraz dikiş, iki metal halka, kırmızı ip ilmekler, düz levha
  - lacivert dağ ceketi: çapraz kapanış + gümüş düğmeler, dirsekte biten kol, dış kolda kırık kar şeridi, kısa etek
  - çift sıra kırmızı örgü ip + metal kanca; dirseğe kadar fitilli koyu eldiven; sağ uylukta çanta, dizde yama
  - krem fitilli tozluk, çivili kar botu
python y_ss_yukimichi.py <m|f>"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kanon_k import *
import dar
from y_ss_yukemuri import kaplama, yumusak_w
from scipy.ndimage import gaussian_filter1d as gf

H = K.hexc
LAC, LAC_A, LAC_G = H("272D4C"), H("38406A"), H("171B30"); KREM, KREM_G = H("E2DEDB"), H("A9A5AC"); KIR, KIR_G = H("B4302C"), H("7A1C1C"); ELD, ELD_G = H("2C2A35"), H("191820"); MET = H("B4B8C0"); TH = np.linspace(0, 2 * np.pi, 8, endpoint=False)


def ton(k): k = np.clip(k, -1, 1)[:, None]; return np.where(k > 0, LAC + (LAC_A - LAC) * k, LAC + (LAC_G - LAC) * -k)
def dugme(G, c, X_, U_, N, w):
    """yuvarlak metal düğme"""
    o = G.o; g = np.linspace(0, 2 * np.pi, 16, endpoint=False); H_ = [(.0078, 0), (.0078, .0030), (.0060, .0050), (.0025, .0058)]; vv = np.concatenate([c + (np.cos(g)[:, None] * X_ + np.sin(g)[:, None] * U_) * r * o + N * h * o for r, h in H_] + [(c + N * .0060 * o)[None]]); ff = [(k * 16 + i, k * 16 + (i + 1) % 16, (k + 1) * 16 + (i + 1) % 16) for k in range(3) for i in range(16)] + [(k * 16 + i, (k + 1) * 16 + (i + 1) % 16, (k + 1) * 16 + i) for k in range(3) for i in range(16)] + [(48 + i, 48 + (i + 1) % 16, 64) for i in range(16)]; ff = np.array(ff)
    if np.cross(vv[ff[-1, 1]] - vv[ff[-1, 0]], vv[ff[-1, 2]] - vv[ff[-1, 0]]) @ N < 0: ff = ff[:, ::-1]
    G.T.ekle("dugme", vv, ff, MET, np.repeat(w, len(vv), 0))


def boru(P, N, r, kapali=False): tg = nrm(np.gradient(P, axis=0) if not kapali else np.roll(P, -1, 0) - np.roll(P, 1, 0)); N = nrm(N - tg * (N * tg).sum(1, keepdims=True)); return Y.supur(P, N, np.cross(tg, N), np.array([np.c_[np.cos(TH), np.sin(TH)] * r] * len(P)), kapali)[:2]


def ceket(G):
    o, T, j = G.o, G.T, G.j; nz, ny = j["Neck"][2], G.boyun; alt = G.belY - .030 * o; B = T.govde_boru(alt - .05, G.belY + .20 * o, lambda y, A: .0145 * o, sark=.06)
    def kol(p): return np.where(p[:, 0] > 0, T.kol_t(p, "Left")[0], T.kol_t(p, "Right")[0])
    def sdf(p): t = kol(p); d, fi, w = T.Y.isaretli(p, 8); kw = T.Y.al(T.kolW, fi, w); return Y.smin(d - (.0150 + .026 * ss(.1, 1.0, t) * ss(.3, .7, kw)) * o, T.boru_uzak(p, B), .014)
    v, f = K.sdf_ag(sdf, [-.60, alt - .06, -.34], [.60, 1.46 * o, .38], h=.0085, yum=1.6, duz=5); v, f = K.kes(v, f, np.where(np.abs(v[:, 0]) < .20 * o, v[:, 1] - alt, .05)); v, f = K.kes(v, f, ny + .010 * o - .30 * (v[:, 2] - nz) - v[:, 1]); _, fi, w = T.Y.isaretli(v, 8); kw = T.Y.al(T.kolW, fi, w); v, f = K.kes(v, f, np.where(kw > .35, (1.02 - kol(v)) * .25, .05)); v, f = K.en_buyuk(v, f); v = K.kenar_duz(v, f, sig=.008)
    n = K.normaller(v, f); k = np.sin(v[:, 1] / o * 34 + 26 * np.abs(v[:, 0]) / o + 1.3 * np.sin(v[:, 2] * 22)); v = v + n * (k * .0021 * o)[:, None]; W = K.agirlik(v, f, T.Y, T.W, 24); V2, F2, src, ast = K.cift_yuz(v, f, .0046 * o, 1.3); T.ekle("ceket", V2, F2, np.where((ast > .6)[:, None], LAC_G, ton(k * .45)[src]), W[src]); G.hedef["ceket"] = 7500; G.carp.append((v, f)); G.yuzey(v, f, W); G._kum = (v, f); Yt = K.Yuzey(v, f)
    s_ = np.linspace(0, 1, 60); L = np.c_[(-.052 + .100 * s_ ** .8) * o, ny - .06 * o + (G.belY - ny + .06 * o) * s_, np.full(60, .5)]; t = Yt.isin(L, np.tile([0, 0, -1.0], (60, 1)), .7)[0]; P = np.c_[L[:, :2], .5 - t][np.isfinite(t)]; G.giy("dikis", *Y.serit(Yt, P, .0055 * o, .0030, False, yum=2)[:2], LAC_G); G.hedef["dikis"] = 400       # çapraz kapanış
    for u in (.16, .42, .68):
        p = P[int(u * (len(P) - 1))] + R(.016 * o, 0, .02); c, fi, w, _ = Yt.yakin(p[None]); N = nrm(Yt.al(Yt.n, fi, w))[0]; X_ = nrm(np.cross(UP, N)[None])[0]; dugme(G, c[0], X_, np.cross(N, X_), N, Y.agirlik_kop(T, c, v, W))
    for sd, y_ in Y.YON.items():                                                                                                 # dış kolda omuzdan inen, kırılarak genişleyen kar şeridi
        a, e = j[sd + "UpperArm"], j[sd + "LowerArm"]; ek = nrm((e - a)[None])[0]; L_ = np.linalg.norm(e - a); d = nrm((UP - ek * (UP @ ek))[None])[0]; x = np.cross(ek, d) * y_
        tt = np.linspace(-.02, .985, 90); on = np.interp(tt, [-.02, .30, .44, .47, .70, .73, .985], [.30, .34, .52, .26, .60, .36, .95]); ar = np.interp(tt, [-.02, .36, .39, .60, .63, .985], [-.26, -.42, -.22, -.52, -.30, -.70]); q = ar[:, None] + (on - ar)[:, None] * np.linspace(0, 1, 13); D = np.cos(q)[..., None] * d + np.sin(q)[..., None] * x; O = (a + ek * (tt * L_)[:, None])[:, None] + 0 * D; z = Yt.isin((O + D * .17).reshape(-1, 3), -D.reshape(-1, 3), .17)[0].reshape(q.shape); r = .17 - z
        for k in range(90): m = np.isfinite(r[k]); r[k] = np.interp(np.arange(13), np.where(m)[0], r[k][m]) if m.any() else r[k - 1]
        P = O + D * (r + .0028 * o)[..., None]; kaplama(G, "kolkat", P, D.reshape(-1, 3), .0026 * o, KREM, KREM_G, lambda p: Y.agirlik_kop(T, p, v, W))
    G.hedef.update(kolkat=5000, dugme=900); return v, f, W


def etek(G, v, f, W):
    """kalça boyu etek: önü kapanışın devamında açılır, sivri uçlu; iki yanda yırtmaç"""
    o, T, j = G.o, G.T, G.j; cz = j["Hips"][2]; pv, pf = G.pant[0], G.pant[3].f; Yp = K.Yuzey(pv, pf); Yc = K.Yuzey(v, f); ust = G.belY + .010 * o; Wp = K.agirlik(pv, pf, T.Y, T.W, 10)
    def Wf(vv): w = Y.agirlik_kop(T, vv, pv, Wp); w[:, G.kolI] = 0; return w / w.sum(1, keepdims=True)
    def pano(d0, d1, boyf, pay, na):
        dg = np.linspace(d0, d1, na); a = np.radians(dg); D = np.stack([np.sin(a), 0 * a, np.cos(a)], 1); O = np.c_[0 * a, 0 * a, np.full(na, cz)]; s = np.linspace(0, 1, 34); boy = boyf(dg) * o; yk = ust - boy[:, None] * s; tu = Yc.isin(O + UP * ust + D * .5, -D, .5)[0]; r0 = np.where(np.isfinite(tu), .5 - tu, .13 * o); r = np.zeros((na, 34))
        for k in range(34): t = Yp.isin(O + D * .5 + UP * yk[:, k:k + 1], -D, .5)[0]; r[:, k] = np.where(np.isfinite(t), .5 - t, 0)
        r = np.maximum(r, r0[:, None] - .012 * o); r = np.maximum.accumulate(r, 1); r = gf(gf(np.maximum(r, gf(r, 6, axis=0, mode="nearest")), 4, axis=0, mode="nearest"), 2.5, axis=1, mode="nearest"); kiv = np.sin(a * 8); ham_ = np.zeros_like(r); ham_[:] = r
        for k in range(34): t = Yp.isin(O + D * .5 + UP * yk[:, k:k + 1], -D, .5)[0]; ham_[:, k] = np.where(np.isfinite(t), .5 - t, 0)
        r = np.maximum(r, gf(np.maximum.accumulate(ham_, 1), 2, axis=0, mode="nearest") + .004 * o); r = r + (pay + .030 * s + .0045 * kiv[:, None] * s ** 1.3) * o; P = O[:, None] + D[:, None] * r[..., None]; P[..., 1] = yk
        kaplama(G, "palto", P, np.repeat(D, 34, 0), .0048 * o, np.repeat(ton(kiv * .4)[:, None], 34, 1), KREM_G, yumusak_w(P, Wf, 11)); Yg = K.Yuzey(P.reshape(-1, 3), K.izgara_yuz(na, 34)); Yg = Yg if (Yg.n * np.repeat(D, 34, 0)).sum() > 0 else K.Yuzey(P.reshape(-1, 3), K.izgara_yuz(na, 34)[:, ::-1]); G.carp.append((Yg.v, Yg.f))
        e = G.kv, G.kW, G.Yt; G.kv, G.kW = P.reshape(-1, 3), yumusak_w(P, Wf, 11)(np.zeros((2 * na * 34, 3)))[:na * 34]; G.giy("biye", *Y.serit(Yg, np.concatenate([P[2, 3:-2], P[2:-2, -3], P[-3, -2:2:-1]]), .0042 * o, .0024, False, yum=.8)[:2], LAC_G); G.kv, G.kW, G.Yt = e; return P, dg, Yg
    pano(26, 98, lambda g: np.interp(g, [26, 98], [.215, .185]), .010, 70); pano(100, 262, lambda g: np.interp(g, [100, 181, 262], [.185, .205, .185]), .010, 130); pano(264, 330, lambda g: np.interp(g, [264, 330], [.180, .195]), .010, 60)
    P, dg, Yg = pano(-32, 38, lambda g: np.interp(g, [-32, 0, 26, 38], [.175, .205, .270, .215]), .0200, 70)                                          # üstte kalan sivri ön
    i = int(np.argmin(np.abs(dg - 24))); p, N = P[i, 27], nrm(R(np.sin(np.radians(24)), 0, np.cos(np.radians(24)))[None])[0]; X_ = np.cross(UP, N); dugme(G, p, X_, UP, N, Wf(p[None])); G.hedef.update(palto=7000, biye=1600)


def yaka(G, v, W):
    """boynu saran kapitone huni yaka"""
    o, T, j = G.o, G.T, G.j; nz, ny = j["Neck"][2], G.boyun; na, nr = 289, 30; dg = np.linspace(0, 360, na); a = np.radians(dg); D = np.stack([np.sin(a), 0 * a, np.cos(a)], 1); on = .5 + .5 * np.cos(a); Yt = K.Yuzey(*G._kum); sv = (((dg + 180) % 360) - 180); m_ = Y.agirlik_kop
    alt = ny + (-.030 - .082 * np.exp(-((sv - 10) / 30) ** 2) + .034 * np.exp(-((np.abs(sv) - 92) / 34) ** 4)) * o; ust = ny + (.076 - .022 * on) * o; s = np.linspace(0, 1, nr); yy = alt[:, None] + (ust - alt)[:, None] * s; r = np.zeros((na, nr))
    for k in range(nr): q = np.c_[0 * a, np.minimum(yy[:, k], ny + .004 * o), np.full(na, nz)]; t = Yt.isin(q + D * .4, -D, .4)[0]; r[:, k] = np.where(np.isfinite(t), .4 - t, np.nan)
    tab = np.nanmedian(r[:, -1]); tab = tab if np.isfinite(tab) else .070 * o; r = np.where(np.isfinite(r), r, tab); r = np.minimum(r, np.where(np.abs(np.abs(sv) - 92) < 40, .112, .150)[:, None] * o); r = gf(gf(r, 6, axis=0, mode="wrap"), 2, axis=1, mode="nearest"); dik = np.maximum(r, .070 * o); hs = ss(ny - .030 * o, ny + .035 * o, yy); hed = (.086 + .012 * on)[:, None] * o; r = np.where(yy < ny - .03 * o, r + .012 * o, (r + .012 * o) * (1 - hs) + np.maximum(hed, tab + .006 * o) * hs) + .010 * o * np.sin(np.clip(s, 0, 1) * np.pi)
    faz = (dg[:, None] / 360 * 26 + (yy - ny) / o * 20) % 1; oluk = np.exp(-((np.minimum(faz, 1 - faz)) / .10) ** 2); r = r - .0046 * o * oluk + .0016 * o; P = R(0, 0, nz) + D[:, None] * r[..., None]; P[..., 1] = yy; P[-1] = P[0]; Wv = lambda x: Y.agirlik_kop(T, x, v, W); C = KREM + (KREM_G * .80 - KREM) * (np.clip(oluk * 1.3 - .3, 0, 1))[..., None]
    def Wy(x): w = Wv(x); w[:, G.kolI] = 0; return w / np.maximum(w.sum(1, keepdims=True), 1e-6)
    kaplama(G, "yaka", P, np.repeat(D, nr, 0), .0085 * o, C, KREM_G, Wy); G.hedef["yaka"] = 17000; L = P[:-1, -1]; vv, ff = boru(L, D[:-1], .0050 * o, True); T.ekle("yakabiye", vv, ff, KREM, Wy(vv)); L = P[:-1, 0]; vv, ff = boru(L, D[:-1], .0040 * o, True); T.ekle("yakabiye", vv, ff, KREM_G, Wy(vv)); G.hedef["yakabiye"] = 3000
    def yer(g, y): i = int(np.argmin(np.abs(dg - g % 360))); k = int(np.argmin(np.abs(yy[i] - y))); p = P[i, k]; X_ = np.cross(UP, D[i]); t_ = nrm((P[i, min(k + 4, nr - 1)] - P[i, max(k - 4, 0)])[None])[0]; N = nrm(np.cross(X_, t_)[None])[0]; N = N if N @ D[i] > 0 else -N; return p, X_, np.cross(N, X_) * (1 if np.cross(N, X_)[1] > 0 else -1), N
    p, X_, U_, N = yer(6, ny - .026 * o); w0 = Wy(p[None])
    for hx, hy, hz, rd, of, c in ((.034, .0165, .0032, .0060, .0045, MET), (.030, .0130, .0016, .0040, .0072, MET * 1.07)): b = Y.kutu(p + N * of * o, X_, U_, N, hx * o, hy * o, hz * o, rd * o); T.ekle("levha", b[0], b[1], c, np.repeat(w0, len(b[0]), 0))
    for sx in (-1, 1): b = Y.kutu(p + N * .0088 * o + X_ * sx * .0255 * o, X_, U_, N, .0022 * o, .0022 * o, .0014 * o, .0012 * o); T.ekle("levha", b[0], b[1], MET * .6, np.repeat(w0, len(b[0]), 0))
    th = np.linspace(0, 2 * np.pi, 24, endpoint=False)
    for g in (-38, 46):                                                                                                          # metal halka + sarkan ip ilmek
        p, X_, U_, N = yer(g, ny - .012 * o); w0 = Wy(p[None]); L = p + N * .0030 * o + (np.cos(th)[:, None] * X_ + np.sin(th)[:, None] * U_) * .0088 * o; vv, ff = boru(L, np.tile(N, (24, 1)), .0028 * o, True); T.ekle("halka", vv, ff, MET, np.repeat(w0, len(vv), 0)); b = Y.kutu(p + N * .0016 * o, X_, U_, N, .0066 * o, .0066 * o, .0016 * o, .0030 * o); T.ekle("halka", b[0], b[1], ELD_G, np.repeat(w0, len(b[0]), 0))
        u = np.linspace(0, 1, 40); L = p + N * (.0085 + .0190 * np.sin(u * np.pi)[:, None]) * o + X_ * (.0125 * np.sin(2 * np.pi * u) * np.sin(np.pi * u) ** .5)[:, None] * o + U_ * (-.064 * np.sin(np.pi * u) ** 1.0)[:, None] * o; vv, ff = boru(L, np.tile(N, (40, 1)), .0036 * o); T.ekle("ip", vv, ff, KIR, np.repeat(w0, len(vv), 0))
    G.hedef.update(halka=1400, levha=700)


def kemer(G, v, f, W):
    """çift sıra örgü ip + metal kanca"""
    o, T = G.o, G.T; W = W.copy(); W[:, G.kolI] = 0; W = W / np.maximum(W.sum(1, keepdims=True), 1e-6); Yt = [K.Yuzey(*c) for c in G.carp[-4:]] + [K.Yuzey(v[np.abs(v[:, 0]) < 9], f)]; cz = G.j["Hips"][2]; na = 240; a = np.linspace(0, 2 * np.pi, na, endpoint=False); D = np.stack([np.sin(a), 0 * a, np.cos(a)], 1); O = np.c_[0 * a, 0 * a, np.full(na, cz)]
    def cev(y):
        r = np.zeros(na)
        for q in Yt:
            for dy in (-.008, 0, .008): z = q.isin(O + UP * (y + dy * o) + D * .19 * o, -D, .19 * o)[0]; r = np.maximum(r, np.where(np.isfinite(z), .19 * o - z, 0))
        r = np.where(r > .05, r, np.median(r)); r = np.minimum(r, np.median(r) * 1.4); return gf(r, 4, mode="wrap")
    for y0 in (.016, -.012):
        y = G.belY + (y0 + .006 * np.cos(a - .4)) * o; r = cev(G.belY + y0 * o) + .0075 * o; P = O + D * r[:, None] + UP * y[:, None]; P = P[:, :]
        for fz in (0, 2 * np.pi / 3, 4 * np.pi / 3): u = a * 34 + fz; L = P + D * (np.sin(2 * u) * .0026 * o)[:, None] + UP * (np.sin(u) * .0050 * o)[:, None]; ni = np.linspace(0, na, na * 3, endpoint=False); L = np.stack([np.interp(ni, np.arange(na + 1), np.r_[L[:, c], L[:1, c]]) for c in range(3)], 1) if False else L; vv, ff = boru(L, D, .0041 * o, True); T.ekle("ip", vv, ff, KIR if fz else KIR * .86, Y.agirlik_kop(T, vv, v, W))
    r = cev(G.belY); i = int(round(26 / 360 * na)); p = O[i] + UP * (G.belY + .002 * o) + D[i] * (r[i] + .0140 * o); X_ = np.cross(UP, D[i]); w0 = Y.agirlik_kop(T, p[None], v, W)
    for ax, bx, cx, dx in ((-.0105, 0, .0042, .0250), (.0105, 0, .0042, .0250), (0, 0, .0085, .0046)): b = Y.kutu(p + (X_ * ax + UP * bx) * o, X_, UP, D[i], cx * o, dx * o, .0042 * o, .0022 * o); T.ekle("toka", b[0], b[1], MET, np.repeat(w0, len(b[0]), 0))
    G.hedef.update(ip=26000, toka=500)


def kollar(G):
    """dirseği geçen fitilli eldiven: kolun gerçek ortasına kurulur"""
    o, T, j = G.o, G.T, G.j
    for sd, y_ in Y.YON.items():
        e, h = j[sd + "LowerArm"], j[sd + "Hand"]; ek = nrm((h - e)[None])[0]; L2 = np.linalg.norm(h - e); d = nrm((R(0, .1, 1) - ek * (R(0, .1, 1) @ ek))[None])[0]; x = np.cross(ek, d); km = (T.kolW > .5) & (T.v[:, 0] * y_ > .03); Vk = T.v[km]; tk = (Vk - e) @ ek / L2; us = np.linspace(-.10, .97, 14); C = []
        for w_ in us: q_ = Vk[np.abs(tk - w_) < .05]; ax, bx = (q_ - e) @ d, (q_ - e) @ x; C.append([(np.percentile(ax, 3) + np.percentile(ax, 97)) / 2, (np.percentile(bx, 3) + np.percentile(bx, 97)) / 2])
        C = gf(np.array(C), 1, axis=0, mode="nearest"); na = 181; q = np.linspace(0, 2 * np.pi, na); D = np.cos(q)[:, None] * d + np.sin(q)[:, None] * x; Yk = K.Yuzey(T.v, T.f[km[T.f].all(1)]); u = np.linspace(-.06, .93, 30); r = np.zeros((na, 30)); O = e + ek * (u * L2)[:, None] + d * np.interp(u, us, C[:, 0])[:, None] + x * np.interp(u, us, C[:, 1])[:, None]
        for k in range(30): z = Yk.isin(O[k] + D * .11, -D, .11)[0]; rr = np.where(np.isfinite(z), .11 - z, np.nan); rr = np.interp(np.arange(na), np.where(np.isfinite(rr))[0], rr[np.isfinite(rr)]); rr = np.minimum(rr, np.median(rr) * 1.6); r[:, k] = np.r_[gf(rr[:-1], 3, mode="wrap"), 0]; r[-1, k] = r[0, k]
        fit = np.cos(q * 30); r = gf(r, 1.2, axis=1, mode="nearest") + (.0072 + .0014 * fit)[:, None] * o; P = O[None] + D[:, None] * r[..., None]; Wf = lambda p: Y.agirlik_kop(T, p, T.v, T.W); kaplama(G, "kolluk", P, np.repeat(D, 30, 0), .0032 * o, np.repeat((ELD + (ELD_G - ELD) * np.clip(-fit, 0, 1)[:, None])[:, None], 30, 1), ELD_G, Wf)
        ku = np.linspace(.86, .99, 6); Ok = e + ek * (ku * L2)[:, None] + d * np.interp(ku, us, C[:, 0])[:, None] + x * np.interp(ku, us, C[:, 1])[:, None]; rk = np.repeat(r[:, 27:28], 6, 1) * np.linspace(1, .97, 6) + (.0040 + .0040 * np.sin(np.linspace(0, np.pi, 6))) * o; kaplama(G, "manset", Ok[None] + D[:, None] * rk[..., None], np.repeat(D, 6, 0), .0040 * o, ELD * 1.12, ELD_G, Wf)
    t = np.where(T.v[:, 0] > 0, T.kol_t(T.v, "Left")[0], T.kol_t(T.v, "Right")[0]); v, f, W, n = K.kes(T.v, T.f, np.where(T.kolW > .5, (t - 1.86) * .2, -.05), T.W, T.n); T.ekle("eldiven", v + nrm(n) * .0024, f, ELD, W); G.hedef.update(kolluk=9000, manset=900, eldiven=4200)


def bacak(G):
    """diz yaması, uyluk kayışı + çanta, fitilli tozluk ağzı, bot çivileri"""
    o, T, j = G.o, G.T, G.j; pv, pf = G.pant[0], G.pant[3].f; Wp = K.agirlik(pv, pf, T.Y, T.W, 10); hexa = lambda u, w: np.maximum(np.maximum(np.abs(u) - .80, np.abs(w) - 1.0), np.abs(u) * .6 + np.abs(w) * .80 - 1.02)
    e = G.kv, G.kW, G.Yt; G.kv, G.kW = pv, Wp
    for sd, y_ in Y.YON.items():
        x0 = j[sd + "LowerLeg"][0]; p = R(x0 + .006 * y_, G.diz + .012 * o, .4); Yp = K.Yuzey(pv, pf); t = Yp.isin(p[None], np.array([[0, 0, -1.0]]), .6)[0][0]
        if np.isfinite(t): G.desen(p - R(0, 0, t), .062, hexa, LAC * .80, ad="yama", yuzey=(pv, pf), pay=.0040, kal=.0030, bol=3)
    G.kv, G.kW, G.Yt = e; G.hedef["yama"] = 1600; sg = pv[:, 0] < -.004; Yp = K.Yuzey(pv, pf[sg[pf].all(1)]); q = np.linspace(0, 2 * np.pi, 81); D = np.stack([np.sin(q), 0 * q, np.cos(q)], 1); ym = G.diz + .56 * (j["RightUpperLeg"][1] - G.diz); m = sg & (np.abs(pv[:, 1] - ym) < .015 * o); c = R(pv[m][:, 0].mean(), ym, pv[m][:, 2].mean())
    z = Yp.isin(c + D * .2, -D, .2)[0]; ok = np.isfinite(z); r = np.interp(np.arange(81), np.where(ok)[0], .2 - z[ok]); r = np.minimum(r, np.median(r) * 1.25); r = np.r_[gf(r[:-1], 2, mode="wrap"), 0]; r[-1] = r[0]; r = r + .0045 * o; kaplama(G, "uybant", np.stack([c + UP * k * o + D * r[:, None] for k in np.linspace(-.014, .014, 5)], 1), np.repeat(D, 5, 0), .0040 * o, ELD, ELD_G, lambda x: Y.agirlik_kop(T, x, pv, Wp))
    i = int(round((360 - 68) / 360 * 80)); d = D[i]; X_ = np.cross(UP, d); p = c + d * (r[i] + .015 * o); w0 = Y.agirlik_kop(T, (c + d * r[i])[None], pv, Wp)
    for of, hx, hy, hz, rd, kk in ((R(0, 0, 0) - UP * .012, .034, .052, .0160, .0050, ELD), (UP * .018 + d * .0030, .0358, .0260, .0172, .0050, ELD * 1.22), (UP * .001 + d * .0215, .0046, .0046, .0024, .0022, MET)): b = Y.kutu(p + of * o, X_, UP, d, hx * o, hy * o, hz * o, rd * o); T.ekle("canta", b[0], b[1], kk, np.repeat(w0, len(b[0]), 0))
    G.hedef.update(uybant=600, canta=600); V = np.concatenate([q_["v"] for q_ in T.parca if q_["ad"].startswith("sargi")] or [T.v]); 
    for sd, y_ in Y.YON.items():
        a_, b_ = j[sd + "LowerLeg"], j[sd + "Foot"]; m = V[:, 0] * y_ > .004; ust = pv[pv[:, 0] * y_ > .004][:, 1].min(); ym = ust - .012 * o; k = m & (np.abs(V[:, 1] - ym) < .012 * o); c = R((V[k][:, 0].min() + V[k][:, 0].max()) / 2, ym, (V[k][:, 2].min() + V[k][:, 2].max()) / 2); q = np.linspace(0, 2 * np.pi, 145); D = np.stack([np.sin(q), 0 * q, np.cos(q)], 1); an = np.arctan2(V[k][:, 0] - c[0], V[k][:, 2] - c[2]); rr = np.hypot(V[k][:, 0] - c[0], V[k][:, 2] - c[2]); r = np.array([np.max(rr[np.abs((an - t_ + np.pi) % (2 * np.pi) - np.pi) < .35], initial=np.median(rr)) for t_ in q]); r = gf(r, 4, mode="wrap"); r[-1] = r[0]; fit = np.cos(q * 26); r = r + (.0062 + .0014 * fit) * o
        P = np.stack([c + UP * h_ * o + D * (r + .0030 * o * np.sin(np.pi * (h_ + .022) / .044))[:, None] for h_ in np.linspace(-.022, .022, 6)], 1); kaplama(G, "tozluk", P, np.repeat(D, 6, 0), .0040 * o, np.repeat((KREM + (KREM_G - KREM) * np.clip(-fit, 0, 1)[:, None])[:, None], 6, 1), KREM_G, lambda x: Y.agirlik_kop(T, x, T.v, T.W))
        ay = T.v[(T.v[:, 0] * y_ > .004) & (T.v[:, 1] < .03)]; xm, hw = (ay[:, 0].min() + ay[:, 0].max()) / 2, np.ptp(ay[:, 0]) / 2; z0, z1 = ay[:, 2].min(), ay[:, 2].max()                                              # çivi
        for xs, zs in ((-.62, .97), (0, 1.03), (.62, .97), (-1.02, .74), (1.02, .74), (-.80, .10), (.80, .10)):
            yn_ = nrm(R(xs * hw, 0, (z1 - z0) * (zs - .72) * (1 if zs > .5 else 0))[None])[0]; p = R(xm + xs * hw, .0125, z0 + (z1 - z0) * zs) + yn_ * .0105; g = np.linspace(0, 2 * np.pi, 8, endpoint=False); vv = np.r_[p + np.stack([np.cos(g), 0 * g, np.sin(g)], 1) * .0062, (p + yn_ * .0075 + R(0, -.0120, 0))[None], (p + R(0, .004, 0) - yn_ * .003)[None]]; ff = np.array([(i_, (i_ + 1) % 8, 8) for i_ in range(8)] + [((i_ + 1) % 8, i_, 9) for i_ in range(8)]); T.ekle("civi", vv, ff, MET, np.repeat(Y.agirlik_kop(T, p[None], T.v, T.W), 10, 0))
    G.hedef.update(tozluk=2600, civi=600)


def ss_yukimichi(G):
    dar.tak(G, pay=(.0070, .0165, .0205, .0195, .0085)); G.alt(LAC_G, LAC, kol=.80, sargi=KREM, pa=.80, bol=.016, yaka=.020); kollar(G); bacak(G); v, f, W = ceket(G); etek(G, v, f, W); kemer(G, v, f, W); yaka(G, v, W)


if __name__ == "__main__":
    g = sys.argv[1]; os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); G = Kn("ss_yukimichi", g); ss_yukimichi(G); G.yaz("ss_yukimichi", "ozgun"); print("BITTI", g)
