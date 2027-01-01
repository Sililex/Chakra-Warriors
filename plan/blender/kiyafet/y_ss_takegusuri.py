"""ss_takegusuri: Takegusuri (erkek + kadın) — 2026-12-29, sıfırdan. Kaynak: refs/kiyafet/ai/e03659bd (kullanıcının ürettirdiği tasarım; kol levhasındaki işaret alınmadı)
  - bambu dilimlerinden örme göğüs zırhı: boğumlu yarım kamışlar, üç sıra siyah ip ve düğümler, iki omuz askısı
  - mürdüm kolsuz boğazlı içlik, omuza dökülen krem atkı + sırtta ucu; hardal kuşak, düğüm ve uç; bol mürdüm pantolon
  - sol ön kolda kapağı açık ahşap ilaç kutusu (dört şişe), pazıda düz levha; baldır sargısında bambu ateller
python y_ss_takegusuri.py <m|f>"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kanon_k import *
import dar
from y_ss_yukemuri import kaplama, yumusak_w
from y_ss_sumigaki import boru, oval
from scipy.ndimage import gaussian_filter1d as gf

H = K.hexc
MUR, MUR_A, MUR_G = H("4A2A40"), H("613A55"), H("2D1826"); BAM, BAM_A, BAM_G = H("6E7F3A"), H("8C9C50"), H("48562A"); UCB = H("CDBB82"); KRE, KRE_A, KRE_G = H("CFC7B6"), H("E4DDCE"), H("938A7A"); HAR, HAR_A, HAR_G = H("B08A32"), H("C8A24A"), H("745818"); SIY, SIY_G = H("25232A"), H("141318"); AHS, AHS_A, AHS_G = H("5E3A24"), H("7A4F32"), H("37211A"); MET = H("AEB2B8"); PIR = H("B5934E"); SAR = H("29262E"); TH = np.linspace(0, 2 * np.pi, 8, endpoint=False)


def torna(p, eks, d, prof, renk, G, ad, w0, n=14):
    """eksen çevresinde döndürülmüş parça (şişe, boğum, perçin)"""
    th = np.linspace(0, 2 * np.pi, n, endpoint=False); x = np.cross(eks, d); m = len(prof); vv = np.concatenate([p + (np.cos(th)[:, None] * d + np.sin(th)[:, None] * x) * a * G.o + eks * b * G.o for a, b in prof]); i = np.arange(n); i2 = (i + 1) % n; ff = np.concatenate([np.concatenate([np.c_[k * n + i, (k + 1) * n + i, (k + 1) * n + i2], np.c_[k * n + i, (k + 1) * n + i2, k * n + i2]]) for k in range(m - 1)]); ar = np.linalg.norm(np.cross(vv[ff[:, 1]] - vv[ff[:, 0]], vv[ff[:, 2]] - vv[ff[:, 0]]), axis=1); ff = ff[ar > 1e-12]
    c_ = vv.mean(0); N = np.cross(vv[ff[:, 1]] - vv[ff[:, 0]], vv[ff[:, 2]] - vv[ff[:, 0]]); ff = ff if ((vv[ff].mean(1) - c_) * N).sum() > 0 else ff[:, ::-1]; G.T.ekle(ad, vv, ff, renk, np.repeat(w0, len(vv), 0))


def govde(G):
    ic = [q for q in G.T.parca if q["ad"].startswith("ic")][0]; W = ic["W"].copy(); W[:, G.kolI] = 0; W = W / np.maximum(W.sum(1, keepdims=True), 1e-6); return ic["v"], ic["f"], W


def zirh(G):
    o, T, j = G.o, G.T, G.j; V, F, Wb = govde(G); pv, pf = G.pant[0], G.pant[3].f; Yi = K.Yuzey(np.r_[V, pv], np.r_[F, pf + len(V)]); Wf = lambda p: Y.agirlik_kop(T, p, V, Wb); cz = (V[:, 2].min() + V[:, 2].max()) / 2; ny = G.boyun; ky = j["LeftUpperArm"][1]; na = 180; a = np.linspace(0, 2 * np.pi, na, endpoint=False); D = np.stack([np.sin(a), 0 * a, np.cos(a)], 1); nh = 16; y0 = G.belY + .040 * o; y1 = ky - .005 * o; yy = np.linspace(y0, y1, nh); r = np.zeros((na, nh))
    for k, y in enumerate(yy): z = Yi.isin(np.c_[0 * a, np.full(na, y), np.full(na, cz)] + D * .21 * o, -D, .21 * o)[0]; q = np.where(np.isfinite(z), .21 * o - z, np.nan); q = np.interp(np.arange(na), np.where(np.isfinite(q))[0], q[np.isfinite(q)], period=na); r[:, k] = q
    yan = np.abs(np.sin(a)) > .86
    for k in range(nh): r[yan, k] = np.minimum(r[yan, k], np.median(r[yan, :6]) * 1.10)                                           # koltuk altında kola tırmanmaz
    r = np.maximum(r, gf(r, 5, axis=0, mode="wrap")); r = gf(gf(r, 3, axis=0, mode="wrap"), 1.5, axis=1, mode="nearest") + .0125 * o; r[:, 0] += .004 * o; r[:, -1] = np.minimum(r[:, -1], r[:, -2] + .004 * o); cev = 2 * np.pi * np.median(r); N = 2 * int(round(cev / (.0275 * o) / 2)); rs = np.random.default_rng(4); print("KAMIS", N)
    def rad(ac, y): i = (ac % (2 * np.pi)) / (2 * np.pi) * na; i0 = np.floor(i).astype(int) % na; t = i - np.floor(i); k = np.clip((y - y0) / (y1 - y0), 0, 1) * (nh - 1); k0 = np.minimum(k.astype(int), nh - 2); u = k - k0; g = lambda i_: r[i_ % na, k0] * (1 - u) + r[i_ % na, k0 + 1] * u; return g(i0) * (1 - t) + g(i0 + 1) * t
    def nok(ac, y, kal=0): ac, y = np.broadcast_arrays(np.asarray(ac, float), np.asarray(y, float)); d = np.stack([np.sin(ac), 0 * ac, np.cos(ac)], -1); q = d * (rad(ac, y) + kal)[..., None]; q[..., 1] = y; q[..., 2] += cz; return q, d
    tepe = lambda ac: y1 - .062 * o * np.exp(-((np.abs(np.sin(ac)) - 1) / .22) ** 2) - .012 * o * np.cos(ac) ** 2                                         # koltuk altında alçak
    kat = np.array([.13, .46, .80]); en = cev / N * .50
    for i in range(N):
        ac = 2 * np.pi * (i + .5) / N; ya, yb = y0 + rs.uniform(-.006, .004) * o, tepe(ac) + rs.uniform(-.006, .006) * o; m = 24; s = np.linspace(0, 1, m); y = ya + (yb - ya) * s; L, d = nok(np.full(m, ac), y); tg = nrm(np.gradient(L, axis=0)); Nn = nrm(d - tg * (d * tg).sum(1, keepdims=True)); bog = rs.uniform(.25, .75); kab = 1 + .10 * np.exp(-((s - bog) / .022) ** 2); prf = np.array([np.c_[np.cos(TH) * .0096 * o, np.sin(TH) * en] * k_ for k_ in kab]); vv, ff, _ = Y.supur(L, Nn, np.cross(tg, Nn), prf, False); tn = rs.uniform(-.7, .7); c0 = BAM + ((BAM_A if tn > 0 else BAM_G) - BAM) * abs(tn)
        c = np.tile(c0, (len(vv), 1)); si = np.argmin(np.abs((vv @ UP)[:, None] - y[None]), 1); c = np.where((np.abs(s[si] - bog) < .025)[:, None], c0 * .72, c); c = np.where((s[si] < .012)[:, None] | (s[si] > .988)[:, None], UCB, c); T.ekle("kamis", vv, ff, c, Wf(vv)); w0 = Wf(L[[0, -1]])
        for e_, sg in ((0, -1), (-1, 1)): torna(L[e_], tg[e_] * sg, Nn[e_], [(.0078, -.001), (.0078, .0012), (.0056, .0016), (0, .0004)], UCB, G, "kamisuc", w0[[e_]], 8)
        for q_ in kat[1:] if abs(np.sin(ac)) > .8 else kat:                                                                        # her kamışı saran ip ilmeği
            yk = y0 + (y1 - .02 * o - y0) * q_
            if yk > yb - .010 * o: continue
            if i % 4 == 0: p, d_ = nok(np.array([ac + np.pi / N]), np.array([yk]), .0115 * o); X_ = np.cross(UP, d_[0]); b = [Y.kutu(p[0], nrm((X_ + UP * z_)[None])[0], nrm((UP - X_ * z_)[None])[0], d_[0], .0100 * o, .0036 * o, .0044 * o, .0024 * o) for z_ in (.8, -.8)]; [T.ekle("dugum", b_[0], b_[1], SIY, np.repeat(Wf(p), len(b_[0]), 0)) for b_ in b]
    for q_ in kat:                                                                                                               # üç sıra ip: kamışların üstünden dalgalı geçer
        ac = np.linspace(0, 2 * np.pi, N * 6, endpoint=False); yk = np.minimum(y0 + (y1 - .02 * o - y0) * q_, np.array([tepe(x_) for x_ in ac]) - .012 * o); L, d = nok(ac, yk + .0012 * o * np.sin(ac * N / 2), (.0070 + .0040 * np.abs(np.sin(ac * N / 2))) * o)
        for dy in (-.0028, .0028): vv, ff = boru(L + UP * dy * o, d, oval(.0030 * o, .0032 * o, len(L)), True); T.ekle("ip", vv, ff, SIY, Wf(vv))
    def it(P, pay):
        """noktaları kamışların dışına iter; zırhın üst kenarına doğru yumuşak biter"""
        sh = P.shape; Q = P.reshape(-1, 3).copy(); q = Q - R(0, 0, cz); ac = np.arctan2(q[:, 0], q[:, 2]); h = np.hypot(q[:, 0], q[:, 2]); ust = tepe(ac); k = ss(ust + .045 * o, ust + .006 * o, Q[:, 1]); ek = np.maximum(rad(ac, np.minimum(Q[:, 1], y1)) + pay * o - h, 0) * k; Q[:, 0] += np.sin(ac) * ek; Q[:, 2] += np.cos(ac) * ek; return Q.reshape(sh)
    G._it = it; Yt = T.Y                                                                                                  # omuz askıları: önden sırta omzun üstünden
    for sx in (1, -1):
        x_ = sx * .082 * o; f0, _ = nok(np.array([np.arcsin(np.clip(x_ / rad(np.array([.6]), np.array([y1]))[0], -1, 1))]), np.array([y1 - .040 * o])); g0 = np.array([np.pi - np.arcsin(np.clip(x_ / rad(np.array([np.pi - .6]), np.array([y1]))[0], -1, 1))]); b0, _ = nok(g0, np.array([y1 - .040 * o])); q = np.linspace(0, np.pi, 40); zc = (f0[0][2] + b0[0][2]) / 2; O = np.c_[np.full(40, x_), np.full(40, y1 - .040 * o), np.full(40, zc)]; dd = np.stack([0 * q, np.sin(q), np.cos(q)], 1); z = Yt.isin(O + dd * .165 * o, -dd, .165 * o)[0]; rr = np.where(np.isfinite(z), .165 * o - z, np.nan); rr = np.interp(np.arange(40), np.where(np.isfinite(rr))[0], rr[np.isfinite(rr)]); uc = np.maximum(ss(6, 0, np.arange(40.)), ss(33, 39, np.arange(40.))); rr = gf(rr + (.0085 + .016 * uc) * o, 1.2, mode="nearest"); L = O + dd * rr[:, None]; e_ = np.linspace(-1, 1, 5); P = L[:, None] + X1 * (e_ * .0165 * o)[None, :, None]; kaplama(G, "aski", P, np.repeat(dd, 5, 0), .0046 * o, SIY * 1.15, SIY_G, Wf)
    G.hedef.update(kamis=17000, kamisuc=3600, dugum=2600, ip=7000, aski=1200)


def atki(G):
    """boyna dolanıp omuza dökülen atkı + sırtta sallanan uç"""
    o, T, j = G.o, G.T, G.j; nz, ny = j["Neck"][2], G.boyun; na, nr = 217, 26; dg = np.linspace(0, 360, na); a = np.radians(dg); D = np.stack([np.sin(a), 0 * a, np.cos(a)], 1); on = .5 + .5 * np.cos(a); q = T.Y.isin(np.c_[0 * a, np.full(na, ny + .01 * o), np.full(na, nz)], D, .3)[0]; r0 = gf(np.minimum(np.where(np.isfinite(q), q, .055), .070 * o), 8, mode="wrap"); s = np.linspace(0, 1, nr); don = .5 + .5 * np.sin(a + .5)
    r = r0[:, None] + (.022 + (.046 + .024 * on[:, None] ** 2) * ss(.12, 1, s) + .012 * np.sin(np.pi * np.clip(s * 2.2, 0, 1))) * o; yk = ny + (.040 - .014 * on[:, None] - (.058 + .046 * on[:, None] ** 2.2 + .012 * don[:, None]) * s ** 1.15) * o; P = R(0, 0, nz) + D[:, None] * r[..., None]; P[..., 1] = yk; sh = P.shape; P = P.reshape(-1, 3)
    for _ in range(4): d, fi, w = T.Y.isaretli(P, 8); n_ = nrm(T.Y.al(T.Y.n, fi, w)); P = P + n_ * np.maximum(.0170 * o - d, 0)[:, None]
    P = G._it(P.reshape(sh), .030); P = gf(gf(P, 2.5, axis=0, mode="wrap"), 1.2, axis=1, mode="nearest"); P[-1] = P[0]; du, dv = np.gradient(P, axis=0), np.gradient(P, axis=1); N = nrm(np.cross(du, dv).reshape(-1, 3)).reshape(sh); N = N if (N * D[:, None]).sum() > 0 else -N; faz = s[None] * 21 + 1.7 * np.sin(a + .6)[:, None] + .8 * np.sin(2 * a)[:, None]; kv = np.sin(faz); P = P + N * ((.0062 * kv) * np.sin(np.pi * np.clip(s * .9 + .08, 0, 1)) ** .5 * o)[..., None]; P[-1] = P[0]; P = G._it(P, .0215); P[-1] = P[0]; k_ = np.clip(kv, -1, 1)[..., None]
    Wk = T.W.copy(); Wk[:, G.kolI] *= .35; Wk /= np.maximum(Wk.sum(1, keepdims=True), 1e-6); Wf = lambda p: Y.agirlik_kop(T, p, T.v, Wk); kaplama(G, "atki", P, N.reshape(-1, 3), .0050 * o, np.where(k_ > 0, KRE + (KRE_A - KRE) * k_, KRE + (KRE_G - KRE) * -k_ * .8), KRE_G, yumusak_w(P, Wf, 5)); G.hedef["atki"] = 8500
    V, F, Wb = govde(G); gz = np.r_[[q_["v"] for q_ in T.parca if q_["ad"] == "kamis"][0]]; Vk = np.concatenate([q_["v"] for q_ in T.parca if q_["ad"] == "kamis"]); s_ = np.linspace(0, 1, 40); nw = 11; e_ = np.linspace(-1, 1, nw); g0 = np.radians(152); d0 = R(np.sin(g0), 0, np.cos(g0)); X_ = np.cross(UP, d0); i0 = int(round(152 / 360 * (na - 1))); p0 = P[i0, int(nr * .55)]; sirt = max(((Vk - R(0, 0, nz)) @ d0).max(), ((V - R(0, 0, nz)) @ d0).max())      # sırt ucu
    yol = np.maximum(((p0 - R(0, 0, nz)) @ d0) + .006 * o, 0) + (np.maximum(sirt - (p0 - R(0, 0, nz)) @ d0, 0) + .012 * o) * ss(0, .22, s_) + .020 * o * s_; L = R(0, 0, nz) + d0 * yol[:, None] + X_ * ((p0 - R(0, 0, nz)) @ X_); L[:, 1] = p0[1] + .004 * o - .330 * o * s_; kiv = np.sin(e_[None] * 3.4 + s_[:, None] * 6); P2 = L[:, None] + X_ * (e_[None] * (.022 + .014 * s_[:, None]) * o)[..., None] + d0 * (.0065 * kiv * (.3 + s_[:, None]) * o)[..., None]; P2[..., 1] += .016 * o * e_[None] * s_[:, None] ** 3; k_ = np.clip(kiv, -1, 1)[..., None]; kaplama(G, "atkiuc", P2, np.repeat(d0[None], 40 * nw, 0), .0044 * o, np.where(k_ > 0, KRE + (KRE_A - KRE) * k_ * .7, KRE + (KRE_G - KRE) * -k_ * .6), KRE_G, yumusak_w(P2, lambda p: Y.agirlik_kop(T, p, V, Wb), 4)); G.hedef["atkiuc"] = 1800


def kusak(G):
    o, T, j = G.o, G.T, G.j; pv, pf = G.pant[0], G.pant[3].f; Wp = K.agirlik(pv, pf, T.Y, T.W, 10); V, F, Wb = govde(G); Va, Fa, Wa = np.r_[pv, V], np.r_[pf, F + len(pv)], np.r_[Wp, Wb]; Wa = Wa.copy(); Wa[:, G.kolI] = 0; Wa /= np.maximum(Wa.sum(1, keepdims=True), 1e-6); Ya, Yp, cz = K.Yuzey(Va, Fa), K.Yuzey(pv, pf), j["Hips"][2]; Wf = lambda p: Y.agirlik_kop(T, p, Va, Wa)
    def Wq(p): w = Y.agirlik_kop(T, p, pv, Wp); w[:, G.kolI] = 0; return w / w.sum(1, keepdims=True)
    na = 145; a = np.linspace(0, 2 * np.pi, na); D = np.stack([np.sin(a), 0 * a, np.cos(a)], 1)
    def cev(y): z = Ya.isin(np.c_[0 * a, np.full(na, y), np.full(na, cz)] + D * .20 * o, -D, .20 * o)[0]; r = np.where(np.isfinite(z), .20 * o - z, np.nan); return np.interp(np.arange(na), np.where(np.isfinite(r))[0], r[np.isfinite(r)])
    s = np.linspace(-1, 1, 13); r = np.max([cev(G.belY + k * o) for k in (-.02, .005, .03)], 0); r = np.r_[gf(r[:-1], 3, mode="wrap"), 0]; r[-1] = r[0]; kat = np.sin(s[None] * 7 + 1.1 * np.sin(a * 2 + .5)[:, None]); P = np.stack([R(0, 0, cz) + UP * (G.belY + (.008 + .030 * s_) * o) + D * (r + (.0120 + .0030 * (1 - s_ ** 2) + .0022 * kat[:, i]) * o)[:, None] for i, s_ in enumerate(s)], 1); k_ = np.clip(kat, -1, 1)[..., None]; kaplama(G, "obi", P, np.repeat(D, 13, 0), .0050 * o, np.where(k_ > 0, HAR + (HAR_A - HAR) * k_, HAR + (HAR_G - HAR) * -k_ * .8), HAR_G, Wf)
    g = np.radians(-14 % 360); d_ = R(np.sin(g), 0, np.cos(g)); X_ = np.cross(UP, d_); p = R(0, G.belY + .008 * o, cz) + d_ * (np.interp(g, a, r) + .0260 * o); w0 = Wf((p - d_ * .02 * o)[None]); th = np.linspace(0, 2 * np.pi, 20, endpoint=False)
    vv, ff = boru(p + (np.cos(th)[:, None] * UP * .0140 + np.sin(th)[:, None] * d_ * .0085 + X_ * (.005 * np.sin(2 * th))[:, None]) * o, np.cos(th)[:, None] * UP + np.sin(th)[:, None] * d_, oval(.0085 * o, .0150 * o, 20), True); T.ekle("dugum2", vv, ff, HAR_A, np.repeat(w0, len(vv), 0))
    for g0, g1, boy, e0, e1, ofs in ((-17, -27, .285, .015, .040, 0), (-10, -8, .150, .013, .030, .006)):                              # biri uzun biri kısa uç
        s_ = np.linspace(0, 1, 34); nw = 11; e_ = np.linspace(-1, 1, nw); gg = np.radians(g0 + (g1 - g0) * s_); yk = G.belY - .004 * o - boy * s_ * o; Dm = np.stack([np.sin(gg), 0 * gg, np.cos(gg)], 1); t = Yp.isin(np.c_[0 * gg, yk, np.full(34, cz)] + Dm * .5, -Dm, .5)[0]; rr = np.where(np.isfinite(t), .5 - t, 0); rr = np.maximum(np.maximum.accumulate(rr), np.interp(np.radians(g0 % 360), a, r)); rr = gf(rr, 3, mode="nearest") + (.0230 + ofs + .014 * s_) * o; Xt = np.cross(UP, Dm); kv = np.sin(e_[None] * 3.6 + s_[:, None] * 5); P = (np.c_[0 * gg, yk, np.full(34, cz)] + Dm * rr[:, None])[:, None] + Xt[:, None] * (e_[None] * (e0 + (e1 - e0) * s_[:, None] ** .8) * o)[..., None] + Dm[:, None] * (kv * .0055 * (.35 + s_[:, None]) * o)[..., None]; P[..., 1] += e_[None] * .018 * s_[:, None] ** 3 * o; k_ = np.clip(kv, -1, 1)[..., None]
        kaplama(G, "kusakuc", P, np.repeat(Dm, nw, 0), .0042 * o, np.where(k_ > 0, HAR + (HAR_A - HAR) * k_ * .8, HAR + (HAR_G - HAR) * -k_ * .7), HAR_G, yumusak_w(P, Wq, 6))
    G.hedef.update(obi=3000, dugum2=500, kusakuc=2400)


def kollar(G):
    """çıplak kollar; sol pazıda düz levha, sol ön kolda ilaç kutusu"""
    o, T, j = G.o, G.T, G.j; t = np.where(T.v[:, 0] > 0, T.kol_t(T.v, "Left")[0], T.kol_t(T.v, "Right")[0]); v, f, W, n = K.kes(T.v, T.f, np.where(T.kolW > .10, np.minimum(1.99 - t, t + .25) * .2, -.05), T.W, T.n); T.ekle("ten", v + nrm(n) * .0004, f, TEN, W); km = (T.kolW > .5) & (T.v[:, 0] > .03); Yk = K.Yuzey(T.v, T.f[km[T.f].all(1)]); Wf = lambda p: Y.agirlik_kop(T, p, T.v, T.W); q = np.linspace(0, 2 * np.pi, 61)
    def kesit(p0, p1, u, ref):
        ek = nrm((p1 - p0)[None])[0]; L_ = np.linalg.norm(p1 - p0); d = nrm((ref - ek * (ref @ ek))[None])[0]; x = np.cross(ek, d); Vk = T.v[km]; tk = (Vk - p0) @ ek; q_ = Vk[np.abs(tk - u * L_) < .012 * o]; c = p0 + ek * u * L_; ax, bx = (q_ - c) @ d, (q_ - c) @ x; c = c + d * (ax.min() + ax.max()) / 2 + x * (bx.min() + bx.max()) / 2; D = np.cos(q)[:, None] * d + np.sin(q)[:, None] * x; z = Yk.isin(c + D * .12, -D, .12)[0]; r = np.where(np.isfinite(z), .12 - z, np.nan); r = np.interp(np.arange(61), np.where(np.isfinite(r))[0], r[np.isfinite(r)]); r = np.minimum(r, np.median(r) * 1.35); r = np.r_[gf(r[:-1], 2, mode="wrap"), 0]; r[-1] = r[0]; return c, ek, d, x, D, r
    def bant(k, h, kal, c, ad): cc, ek, d, x, D, r = k; kaplama(G, ad, np.stack([cc + ek * y * o + D * (r + kal * o)[:, None] for y in np.linspace(-h, h, 5)], 1), np.repeat(D, 5, 0), .0036 * o, c, SIY_G, Wf)
    a_, e_, h_ = j["LeftUpperArm"], j["LeftLowerArm"], j["LeftHand"]; k = kesit(a_, e_, .52, R(.8, .25, .45)); bant(k, .017, .0045, SIY, "pazibant"); c, ek, d, x, D, r = k; w0 = Wf((c + d * r[0])[None]); gq = np.linspace(-.62, .62, 13); rr = np.interp(gq % (2 * np.pi), q, r) + .0092 * o; Dq = np.cos(gq)[:, None] * d + np.sin(gq)[:, None] * x; P = np.stack([c + ek * y * o + Dq * rr[:, None] for y in np.linspace(-.0225, .0225, 5)], 1); kaplama(G, "levha", P, np.repeat(Dq, 5, 0), .0044 * o, MET, MET * .5, lambda p: np.repeat(w0, len(p), 0))
    for i in (1, 11):
        for y in (-.016, .016): b = Y.kutu(c + ek * y * o + Dq[i] * (rr[i] + .0008 * o), np.cross(ek, Dq[i]), ek, Dq[i], .0022 * o, .0022 * o, .0014 * o, .0011 * o); T.ekle("levha", b[0], b[1], MET * .6, np.repeat(w0, len(b[0]), 0))
    ref = R(.80, .10, .55)                                                                                                        # kutu: kolun dış yüzünde
    for u in (.34, .50, .74): bant(kesit(e_, h_, u, ref), .0075, .0040, SIY, "kolkayis")
    c, ek, d, x, D, r = kesit(e_, h_, .55, ref); w0 = Wf((c + d * r[0])[None]); hx, hy, hz = .0270, .0520, .0150; p = c + d * (r[0] + (.0050 + hz) * o); S = lambda m, a1, a2, a3, x1, y1, z1, rd, cl, ad="kutu": (lambda b: T.ekle(ad, b[0], b[1], cl, np.repeat(w0, len(b[0]), 0)))(Y.kutu(m, a1, a2, a3, x1 * o, y1 * o, z1 * o, rd * o))
    S(p - d * (hz - .0025) * o, x, ek, d, hx, hy, .0025, .0010, AHS); [S(p + x * sg * (hx - .002) * o, x, ek, d, .0022, hy, hz, .0008, AHS) for sg in (1, -1)]; [S(p + ek * sg * (hy - .002) * o, x, ek, d, hx, .0022, hz, .0008, AHS) for sg in (1, -1)]; S(p - d * .004 * o, x, ek, d, hx - .003, hy - .003, .0015, .0004, AHS_G)
    sg = 1 if x[1] > 0 else -1; men = p + x * sg * hx * o + d * hz * o; ax = nrm((d * .94 + x * sg * .34)[None])[0]; an = nrm(np.cross(ek, ax)[None])[0]; S(men + ax * hx * o, ax, ek, an, hx, hy, .0026, .0010, AHS_A); [S(men + ax * hx * o + ek * s2 * (hy - .004) * o, ax, ek, an, hx - .001, .0030, .0042, .0010, AHS) for s2 in (1, -1)]; [S(men + ek * s2 * .030 * o, x, ek, d, .0036, .0052, .0036, .0014, PIR) for s2 in (1, -1)]; S(p - x * sg * (hx + .0010) * o + d * .004 * o, x, ek, d, .0014, .0060, .0050, .0008, PIR)
    TUR, YES = H("C26A1E"), H("4E9A34")
    for i, cl in enumerate((TUR, YES, TUR, YES)):                                                                                   # dört şişe
        m = p + ek * (-.0345 + .0230 * i) * o + d * .0060 * o; yn = nrm((x * -sg)[None])[0] * -1; torna(m - yn * .0175 * o, yn, d, [(0, 0), (.0082, 0), (.0092, .002), (.0092, .017), (.0080, .0205), (.0052, .0225), (.0052, .0260), (0, .0260)], cl, G, "sise", w0); torna(m - yn * .0175 * o, yn, d, [(0, .0255), (.0060, .0255), (.0060, .0325), (0, .0330)], UCB * .9, G, "sise", w0, 10)
    G.hedef.update(pazibant=500, levha=900, kolkayis=900, kutu=2600, sise=2600)


def atel(G):
    """baldır sargısının önünde iki bambu çıta, üç yerden iple bağlı"""
    o, T, j = G.o, G.T, G.j; S = [q for q in T.parca if q["ad"].startswith("sargi")]; V = np.concatenate([q["v"] for q in S]) if S else T.v; pv = G.pant[0]; Fs, b0 = [], 0
    for q in S: Fs.append(np.asarray(q["f"]) + b0); b0 += len(q["v"])
    Fs = np.concatenate(Fs) if S else T.f
    for sd, y_ in Y.YON.items():
        a_, b_ = j[sd + "LowerLeg"], j[sd + "Foot"]; hem = pv[pv[:, 0] * y_ > .004][:, 1].min(); alt = b_[1] + .075 * o; yy = np.linspace(alt, hem - .012 * o, 14); m = V[:, 0] * y_ > .004; Ys = K.Yuzey(V, Fs[m[Fs].all(1)])
        def yer(g, y, kal): c = b_ + (a_ - b_) * ((y - b_[1]) / (a_[1] - b_[1])); d = R(np.sin(g) * y_, 0, np.cos(g)); z = [Ys.isin((c + UP * dy * o + d * .12)[None], -d[None], .12)[0][0] for dy in (-.006, 0, .006)]; z = [.12 - x_ for x_ in z if np.isfinite(x_)]; return c + d * ((max(z) if z else .05) + kal * o), d
        for g in (.10, .52):
            L = np.array([yer(g, y, .0075)[0] for y in yy]); d = yer(g, yy[5], 0)[1]; t = np.linspace(0, 1, 14); L = np.stack([np.polyval(np.polyfit(t, L[:, k], 2), t) for k in range(3)], 1); vv, ff = boru(L, np.tile(d, (14, 1)), oval(.0056 * o, .0088 * o, 14)); T.ekle("cita", vv, ff, BAM_A * .7 + UCB * .3, Y.agirlik_kop(T, vv, T.v, T.W))
            for e in (0, -1): torna(L[e], UP * (1 if e else -1), d, [(.0062, -.001), (.0062, .0012), (0, .0010)], UCB, G, "cita", Y.agirlik_kop(T, L[[e]], T.v, T.W), 8)
        for u in (.14, .52, .88):
            y = yy[0] + (yy[-1] - yy[0]) * u; q = np.linspace(0, 2 * np.pi, 48, endpoint=False); L = np.array([yer(g, y, .0032 + .0120 * np.exp(-(((g + np.pi - .31) % (2 * np.pi) - np.pi) / .42) ** 4))[0] for g in q]); L = gf(L, 1.2, axis=0, mode="wrap"); D = nrm((L - L.mean(0)) * [1, 0, 1])
            for dy in (-.0030, .0030): vv, ff = boru(L + UP * dy * o, D, oval(.0026 * o, .0032 * o, 48), True); T.ekle("citaip", vv, ff, SIY_G, Y.agirlik_kop(T, vv, T.v, T.W))
    G.hedef.update(cita=1600, citaip=4600)


def ss_takegusuri(G):
    dar.tak(G, pay=(.0070, .0185, .0250, .0225, .0088)); G.alt(MUR, H("4C3450"), kol=0, sargi=SAR, pa=.74, bol=.046, yaka=.036); kollar(G); atel(G); zirh(G); atki(G); kusak(G)


if __name__ == "__main__":
    g = sys.argv[1]; os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); G = Kn("ss_takegusuri", g); ss_takegusuri(G); G.yaz("ss_takegusuri", "ozgun"); print("BITTI", g)
