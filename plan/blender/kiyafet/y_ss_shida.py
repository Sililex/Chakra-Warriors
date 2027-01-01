"""ss_shida: Shida (erkek + kadın) — 2026-12-29, sıfırdan. Kaynak: refs/kiyafet/ai/egrelti.png (kullanıcının ürettirdiği tasarım; köy işareti alınmadı)
  - fermuarlı kolsuz koyu yeşil yelek, açık dik yaka; sol göğse çapraz büyüyen eğrelti yaprağı (kendi çizimimiz)
  - sol omuzdan sağ bele çift turuncu tırmanma ipi, belde düğümlü ip + sekiz biçimli metal halka
  - omuzda gerçek file, çıplak kol, ön kolda yeşil sargı + düz metal levha, yanları cepli bol pantolon, baldır sargısında ip bağ
python y_ss_shida.py <m|f>"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kanon_k import *
import dar
from scipy.ndimage import gaussian_filter1d

H = K.hexc
YES, YES_A, YES_G = H("2C4A38"), H("3E6349"), H("1A2F24"); YAP = H("A9C795"); TUR, TUR_G = H("C9652A"), H("8A401A"); FIL = H("2B211E"); PAN, PAN_A, PAN_G = H("3A3539"), H("4C464B"), H("29252A"); SAR = H("34523F"); MET = H("AEB3B8"); KOY = H("211F23")
TH = np.linspace(0, 2 * np.pi, 9)[:-1]


def ip(L, N, r, kapali, adim=None):
    """burgulu ip: kesiti dönen iki loplu boru; renk burguya göre açık / koyu"""
    na = len(L); t = np.gradient(L, axis=0) if not kapali else np.roll(L, -1, 0) - np.roll(L, 1, 0); t = nrm(t); N = nrm(N - t * (N * t).sum(1, keepdims=True)); X_ = np.cross(t, N); bo = np.r_[0, np.cumsum(np.linalg.norm(np.diff(L, axis=0), axis=1))]; top = bo[-1] + (np.linalg.norm(L[0] - L[-1]) if kapali else 0); don = 2 * np.pi * max(1, round(top / (r * 5.5))); fz = bo / top * don; pr = np.array([np.c_[np.cos(TH), np.sin(TH)] * (r * (1 + .17 * np.cos(2 * TH + x)))[:, None] for x in fz]); vv, ff, _ = Y.supur(L, N, X_, pr, kapali); p = (.5 + .5 * np.cos(2 * TH[None] + fz[:, None])).ravel(); c = TUR_G + (TUR - TUR_G) * np.clip(.15 + 1.1 * p, 0, 1)[:, None]; return vv, ff, np.r_[c, np.tile(TUR_G, (max(0, len(vv) - len(c)), 1))][:len(vv)]


def sik(L, n): bo = np.r_[0, np.cumsum(np.linalg.norm(np.diff(L, axis=0), axis=1))]; x = np.linspace(0, bo[-1], n); return np.stack([np.interp(x, bo, L[:, k]) for k in range(3)], 1)


def egrelti(u, w):
    s = np.clip((w + 1) / 2, 0, 1); eg = .10 * np.sin(s * 2.6); F = [np.maximum(np.abs(u - eg) - .024 * (1.25 - s), np.abs(w) - 1.0)]
    for k in range(9):
        t = .04 + .92 * (k / 8.0) ** .92; L_ = .58 * (1 - t) ** .75 * min(1, .55 + t * 3) + .055; x0, y0 = .10 * np.sin(t * 2.6), -1 + 2 * t
        for sg in (1, -1):
            a = np.radians(38 + 14 * t); c, s_ = np.cos(a), np.sin(a); p = (u - x0) * sg * c + (w - y0) * s_; q = -(u - x0) * sg * s_ + (w - y0) * c; e = np.clip(p / L_, 0, 1); gen = .066 * (L_ / .5) ** .55 * np.sin(np.pi * np.clip(e, 0, 1) ** .62) * (1 + .14 * np.sin(e * 22)); F.append(np.maximum(np.abs(q) - gen, np.maximum(-p, p - L_)))
    return np.min(F, 0)


def yelek(G):
    o, T, j = G.o, G.T, G.j; nz, ny = j["Neck"][2], G.boyun; alt = G.belY - .070 * o; B = T.govde_boru(alt - .05, G.belY + .16 * o, lambda y, A: .010 * o, sark=.07); v, f = K.sdf_ag(lambda p: Y.smin(T.Y.isaretli(p, 8)[0] - .0135 * o, T.boru_uzak(p, B), .012), [-.30, alt - .05, -.30], [.30, 1.46 * o, .34], h=.0075, yum=1.3, duz=5); v, f = K.kes(v, f, v[:, 1] - alt)
    v, f = K.kes(v, f, ny + .006 * o - .30 * (v[:, 2] - nz) - v[:, 1]); on = ss(nz + .01, nz + .05, v[:, 2]); v, f = K.kes(v, f, (ny - .070 * o + 1.7 * np.abs(v[:, 0]) - v[:, 1]) * on + .05 * (1 - on)); _, fi, w = T.Y.isaretli(v, 8); v, f = K.kes(v, f, .36 - T.Y.al(T.kolW, fi, w)); v, f = K.en_buyuk(v, f); v = K.kenar_duz(v, f, sig=.009); n = K.normaller(v, f); by = (v[:, 1] - G.belY) / o
    k = np.sin(by * 50 - 26 * v[:, 0] / o) * ss(.16, .0, by); v = v + n * (k * .0026 * o)[:, None]; W = K.agirlik(v, f, T.Y, T.W, 24); dok = .5 + .5 * np.sin(v[:, 0] * 280) * np.sin(v[:, 1] * 280); s = np.clip(k * .55, -1, 1)[:, None]; c = np.where(s > 0, YES + (YES_A - YES) * s, YES + (YES_G - YES) * -s) * (1 - .10 * dok)[:, None]; V2, F2, src, ast = K.cift_yuz(v, f, .0044 * o, 1.3); T.ekle("yelek", V2, F2, np.where((ast > .6)[:, None], YES_G, c[src]), W[src]); G.hedef["yelek"] = 9000; G.carp.append((v, f)); G.yuzey(v, f, W); G._kum = (v, f); Yt = K.Yuzey(v, f)
    ys = np.linspace(ny - .078 * o, alt + .004 * o, 70); t = Yt.isin(np.c_[0 * ys, ys, np.full(70, .5)], np.tile([0, 0, -1.0], (70, 1)), .7)[0]; P = np.c_[0 * ys, ys, .5 - t][np.isfinite(t)]; P = P[P[:, 2] > nz]; G.giy("fermuar", *Y.serit(Yt, P, .0085 * o, .0026, False, yum=2)[:2], YES_G); G.giy("fermuar", *Y.serit(Yt, P, .0034 * o, .0046, False, yum=2)[:2], MET); b = Y.kutu(P[1] + R(0, -.010, .007) * o, X1, UP, R(0, 0, 1.0), .0036 * o, .0110 * o, .0022 * o, .0014); T.ekle("fermuar", b[0], b[1], MET, Y.agirlik_kop(T, b[0], v, W)); G.hedef["fermuar"] = 700
    q = R(.082 * o, G.belY + .120 * o, .5); t = Yt.isin(q[None], np.array([[0, 0, -1.0]]), .8)[0][0]; G.desen(q - R(0, 0, t), .150, egrelti, YAP, ad="desen", yuzey=(v, f), pay=.0024, kal=.0012, aci=-20, bol=4); G.hedef["desen"] = 9000
    na, nr = 96, 11; a = np.radians(np.linspace(26, 334, na)); D = np.stack([np.sin(a), 0 * a, np.cos(a)], 1); on = .5 + .5 * np.cos(a); q = T.Y.isin(np.c_[0 * a, np.full(na, ny), np.full(na, nz)], D, .3)[0]; r0 = gaussian_filter1d(np.minimum(np.where(np.isfinite(q), q, .06), .085 * o), 6, mode="nearest"); s = np.linspace(0, 1, nr); r = r0[:, None] + (.016 + .022 * s ** 1.3) * o; P = R(0, 0, nz) + D[:, None] * r[..., None]; P[..., 1] = ny + (-.026 - .042 * on[:, None] ** 2 + s * (.070 + .010 * on[:, None])) * o; vv, ff = Y.levha(P, .0050 * o); T.ekle("yaka", vv, ff, YES * .92, Y.agirlik_kop(T, vv, v, W)); G.hedef["yaka"] = 1600; return v, f, W


def ipler(G, v, f, W):
    o, T, j = G.o, G.T, G.j; Yt = K.Yuzey(v, f); nz = j["Neck"][2]; ny = G.boyun; A0, A1 = R(-.135 * o, G.belY + .075 * o, 0), R(.072 * o, ny - .004 * o, 0); d1 = nrm((A1 - A0)[None])[0]; yp = np.cross(R(0, 0, 1.0), d1); c0 = (A0 + A1) / 2 + R(0, 0, nz + .01); q = np.linspace(0, 2 * np.pi, 150, endpoint=False); D = np.cos(q)[:, None] * d1 + np.sin(q)[:, None] * R(0, 0, 1.0)
    for of in (-.0135, .0135):                                                                                       # göğüste iki sıra çapraz ip
        c = c0 + yp * of * o; t = Yt.isin(c + D * .5, -D, .5)[0]; ok = np.isfinite(t); r = np.interp(np.arange(150), np.where(ok)[0], .5 - t[ok], period=150); r = np.maximum(r, gaussian_filter1d(r, 4, mode="wrap")); r = gaussian_filter1d(r, 2, mode="wrap") + .0088 * o; L = c + D * r[:, None]; L = sik(np.r_[L, L[:1]], 261)[:-1]; N = nrm(L - c); vv, ff, C = ip(L, N, .0092 * o, True); G.giy("ip", vv, ff, C)
    cz = j["Hips"][2]; a = np.linspace(0, 2 * np.pi, 120, endpoint=False); D = np.stack([np.sin(a), 0 * a, np.cos(a)], 1); y = G.belY + (-.030 - .014 * np.sin(a)) * o; O = np.c_[0 * a, y, np.full(120, cz)]; t = Yt.isin(O + D * .5, -D, .5)[0]; ok = np.isfinite(t); r = gaussian_filter1d(np.interp(np.arange(120), np.where(ok)[0], .5 - t[ok], period=120), 2, mode="wrap") + .0088 * o; L = sik(np.r_[O + D * r[:, None], (O + D * r[:, None])[:1]], 221)[:-1]; vv, ff, C = ip(L, nrm((L - R(0, 0, cz)) * [1, 0, 1]), .0092 * o, True); G.giy("ip", vv, ff, C)
    i = int(np.argmin(np.abs(np.degrees(a) - 34))); p = (O + D * r[:, None])[i]; d = D[i]; X_ = np.cross(UP, d); w0 = Y.agirlik_kop(T, p[None], v, W)[0]; wf = lambda n: np.repeat(w0[None], n, 0); q = np.linspace(0, 2 * np.pi, 40, endpoint=False); c = p + d * .010 * o
    for ax, ay, eg, on_ in ((.024, .014, .5, .004), (.022, .015, -.6, .008), (.012, .022, .1, .012)): L = c + (X_[None] * (np.cos(q) * ax * np.cos(eg) - np.sin(q) * ay * np.sin(eg))[:, None] + UP * (np.cos(q) * ax * np.sin(eg) + np.sin(q) * ay * np.cos(eg))[:, None] + d * (on_ + .004 * np.sin(2 * q))[:, None]) * o; vv, ff, C = ip(L, np.tile(d, (40, 1)), .0078 * o, True); T.ekle("dugum", vv, ff, C, wf(len(vv)))
    s = np.linspace(0, 1, 34); L = c + (X_ * (.016 + .012 * s)[:, None] - UP * (.012 + .125 * s)[:, None] + d * (.004 + .028 * s)[:, None]) * o; vv, ff, C = ip(L, np.tile(d, (34, 1)), .0080 * o, False); T.ekle("dugum", vv, ff, C, wf(len(vv))); b = Y.kutu(L[-1], X_, UP, d, .0100 * o, .0065 * o, .0100 * o, .004); T.ekle("dugum", b[0], b[1], TUR_G, wf(len(b[0])))
    m = c + (-X_ * .010 - UP * .030 + d * .010) * o                                                                  # sekiz biçimli iniş halkası
    for dy, rr in ((-.018, .0200), (-.052, .0150)): L = m + (X_[None] * (np.cos(q) * rr)[:, None] + UP * (dy + np.sin(q) * rr * 1.08)[:, None]) * o; Nn = nrm(L - (m + UP * dy * o)); vv, ff, _ = Y.supur(L, Nn, np.tile(d, (40, 1)), np.array([np.c_[np.cos(TH), np.sin(TH)] * .0050 * o] * 40), True); T.ekle("halka8", vv, ff, MET, wf(len(vv)))
    G.hedef.update(ip=11000, dugum=2600, halka8=900)


def kollar(G):
    """çıplak kol + omuzda iplikten örülü file + sargı üstünde metal levha"""
    o, T, j = G.o, G.T, G.j; t = np.where(T.v[:, 0] > 0, T.kol_t(T.v, "Left")[0], T.kol_t(T.v, "Right")[0]); y = T.v[:, 1]; T.parca[:] = [q for q in T.parca if not q["ad"].startswith("ic")]; v, f, W, n = K.kes(T.v, T.f, np.where(T.kolW > .5, (1.99 - t) * .2, np.minimum(G.boyun + .055 - y, y - G.belY - .06 * o)), T.W, T.n); T.ekle("ten", v + nrm(n) * .0004, f, TEN, W, nrm(n)); n0_ = len(T.parca); G.kol_sargi(SAR, 1.22, 1.80, 9); sv, sf, b_ = [], [], 0
    for q_ in T.parca[n0_:]: sv.append(q_["v"]); sf.append(np.asarray(q_["f"]) + b_); b_ += len(q_["v"])
    sv, sf = np.concatenate(sv), np.concatenate(sf); print("SARGI", len(sv))
    G.kolluk(KOY, 1.80, 1.98, (), pay=.0075); t4 = np.linspace(0, 2 * np.pi, 5)[:-1]
    for sd, y_ in Y.YON.items():
        a, e, h = j[sd + "UpperArm"], j[sd + "LowerArm"], j[sd + "Hand"]; ek = nrm((e - a)[None])[0]; L_ = np.linalg.norm(e - a); u = nrm(np.cross(ek, [0, 0, 1.0])[None])[0]; w_ = np.cross(ek, u); m = (T.v[:, 0] * y_ > .03); Yk = K.Yuzey(T.v, T.f[m[T.f].all(1)])
        def yer(tt, q):
            D = np.cos(q)[:, None] * u + np.sin(q)[:, None] * w_; O = a + ek * (tt * L_)[:, None]; x = Yk.isin(O + D * .10, -D, .10)[0]; ok = np.isfinite(x) & (.10 - np.nan_to_num(x) < .075 * o); r = np.interp(np.arange(len(q)), np.where(ok)[0], .10 - x[ok]) if ok.sum() > 3 else np.full(len(q), .045 * o); return O + D * (gaussian_filter1d(r, 1, mode="nearest") + .0034 * o)[:, None], D
        for sg in (1, -1):
            for k in range(16): s = np.linspace(0, 1, 22); L, D = yer(-.12 + .66 * s, 2 * np.pi * k / 16 + sg * 1.9 * s); tg = nrm(np.gradient(L, axis=0)); N = nrm(D - tg * (D * tg).sum(1, keepdims=True)); vv, ff, _ = Y.supur(L, N, np.cross(tg, N), np.array([np.c_[np.cos(t4), np.sin(t4)] * .0015 * o] * 22), False); T.ekle("file", vv, ff, FIL, Y.agirlik_kop(T, vv, T.v, T.W))
        q = np.linspace(0, 2 * np.pi, 40, endpoint=False); L, D = yer(np.full(40, .55), q); vv, ff, _ = Y.supur(L + D * .002 * o, D, np.tile(ek, (40, 1)), np.array([np.c_[np.cos(TH), np.sin(TH)] * [.0036 * o, .0075 * o]] * 40), True); T.ekle("file", vv, ff, KOY, Y.agirlik_kop(T, vv, T.v, T.W))
        ek = nrm((h - e)[None])[0]; L2 = np.linalg.norm(h - e); d = R(.80 * y_, .2, .45); d = nrm((d - ek * (d @ ek))[None])[0]; x_ = np.cross(ek, d); qs = np.linspace(-.62, .62, 13); D = np.cos(qs)[:, None] * d + np.sin(qs)[:, None] * x_; us = np.linspace(.34, .70, 7); us = np.linspace(.32, .66, 9); mk = sv[:, 0] * y_ > 0; Ys = K.Yuzey(sv, sf[mk[sf].all(1)]); vs = sv[mk]; tt = (vs - e) @ ek / L2; C0 = np.array([[(vs[np.abs(tt - s) < .05][:, k].min() + vs[np.abs(tt - s) < .05][:, k].max()) / 2 for k in range(3)] for s in (us[0], us[-1])])   # sargının gerçek ortası
        eks = nrm((C0[1] - C0[0])[None])[0]; Ln = np.linalg.norm(C0[1] - C0[0]); d = nrm((d - eks * (d @ eks))[None])[0]; x_ = np.cross(eks, d); D = np.cos(qs)[:, None] * d + np.sin(qs)[:, None] * x_; ws = np.linspace(0, Ln, 9); r = .11 - np.array([Ys.isin(C0[0] + eks * ws[:, None] + dd * .11, np.tile(-dd, (9, 1)), .11)[0] for dd in D]); ok = np.isfinite(r); Q, U = np.meshgrid(qs, ws, indexing="ij"); A_ = lambda m: np.stack([np.ones(m.sum()), U[m], Q[m], Q[m] ** 2], 1); hep = np.ones_like(ok); kt = np.linalg.lstsq(A_(ok), r[ok], rcond=None)[0]; fr = (A_(hep) @ kt).reshape(r.shape); fr = fr + np.nanpercentile(r - fr, 88); print("LEVHA", sd, "isabet", int(ok.sum()), "/", ok.size, "yaricap", np.round(np.nanmin(r), 4), np.round(np.nanmax(r), 4), "bosluk en cok", np.round(np.nanmax(fr - r), 4)); P = C0[0] + eks * ws[None, :, None] + D[:, None] * (fr + .0020 * o)[..., None]; ek = eks; w0 = Y.agirlik_kop(T, (e + ek * .5 * L2)[None], T.v, T.W)[0]; vv, ff = Y.levha(P, .0045 * o); T.ekle("levha", vv, ff, MET, np.repeat(w0[None], len(vv), 0))
        for i in (2, 10):
            for k in (1, 7): n = D[i]; b = Y.kutu(P[i, k] + n * .0042 * o, np.cross(ek, n), ek, n, .0026 * o, .0026 * o, .0016 * o, .0010); T.ekle("levha", b[0], b[1], MET * .55, np.repeat(w0[None], len(b[0]), 0))
    G.hedef.update(file=16000, levha=700)


def alt(G):
    """yan cepler + baldır sargısında ip bağ"""
    o, T = G.o, G.T; pv, pf = G.pant[0], G.pant[3].f; Wp = K.agirlik(pv, pf, T.Y, T.W, 10); e = G.kv, G.kW, G.Yt; G.kv, G.kW = pv, Wp; ku = lambda a, b: (lambda u, w: np.maximum(np.abs(u) - a, np.abs(w) - b)); q = np.linspace(0, 2 * np.pi, 60, endpoint=False)
    for y_ in (1, -1):
        m = (pv[:, 0] * y_ > 0) & (np.abs(pv[:, 1] - G.diz - .115 * o) < .02 * o); r = pv[m]; p = r[np.argmax(r[:, 0] * y_ + .35 * r[:, 2])]; G.desen(p, .068, ku(.80, 1.0), PAN_A, ad="cep", yuzey=(pv, pf), pay=.0045, kal=.0040, bol=2); G.desen(p + UP * .046 * o, .068, ku(.88, .34), PAN_G, ad="cep", yuzey=(pv, pf), pay=.0095, kal=.0030, bol=2)
        yb = G.ay + .46 * (G.diz - G.ay); m = (T.v[:, 0] * y_ > 0) & (T.kolW < .3); Yb = K.Yuzey(T.v, T.f[m[T.f].all(1)]); rr = T.v[m & (np.abs(T.v[:, 1] - yb) < .012 * o)]; c = R((rr[:, 0].min() + rr[:, 0].max()) / 2, yb, (rr[:, 2].min() + rr[:, 2].max()) / 2); D = np.stack([np.sin(q), 0 * q, np.cos(q)], 1); t = Yb.isin(c + D * .12, -D, .12)[0]; r = np.where(np.isfinite(t), .12 - t, .05 * o); L = c + D * (gaussian_filter1d(r, 2, mode="wrap") + .0165 * o)[:, None]; w0 = Y.agirlik_kop(T, c[None], T.v, T.W)[0]; vv, ff, C = ip(L, D, .0055 * o, True); T.ekle("bag", vv, ff, C, np.repeat(w0[None], len(vv), 0)); p = L[3]
        for sx in (-1, 1): s = np.linspace(0, 1, 14); K_ = p + R(0, 0, .005 * o) + np.c_[sx * (.004 + .011 * s) * o, (-.006 - .042 * s) * o, .006 * s * o]; vv, ff, C = ip(K_, np.tile(R(0, 0, 1.0), (14, 1)), .0042 * o, False); T.ekle("bag", vv, ff, C, np.repeat(w0[None], len(vv), 0))
    G.kv, G.kW, G.Yt = e; G.hedef.update(cep=1600, bag=2600)


def ss_shida(G):
    dar.tak(G, pay=(.0070, .0185, .0250, .0225, .0088)); G.alt(TEN, PAN, kol=0, sargi=SAR, pa=.62, bol=.036, yaka=.004); kollar(G); alt(G); v, f, W = yelek(G); ipler(G, v, f, W)


if __name__ == "__main__":
    g = sys.argv[1]; os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); G = Kn("ss_shida", g); ss_shida(G); G.yaz("ss_shida", "ozgun"); print("BITTI", g)
