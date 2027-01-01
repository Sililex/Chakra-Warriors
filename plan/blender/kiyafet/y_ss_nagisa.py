"""ss_nagisa: Nagisa (erkek + kadın) — 2026-12-29, kaynak: kullanıcının kendi görseli (refs/kiyafet/ai/4469a5fc...), yalnız kıyafet
  - göbek üstünde biten, yatay dikişli şişme petrol mavisi yelek: önü açık, iki metal toka, dik açık yaka, sol göğüste üç yarık
  - kolsuz koyu boğazlı iç, geniş mor şalvar, deri kemer; sağ kalçada kayışlı boynuz matara, yakaya çıkan saydam hortum
  - sol pazıda BOŞ köy plakası (kural 29), adaçayı yeşili baldır sargısı, açık burunlu koyu sandalet
python y_ss_nagisa.py <m|f>"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kanon_k import *
import dar
from scipy.ndimage import gaussian_filter1d as gf

H = K.hexc
PET, PET_A, PET_G = H("1D3E5C"), H("295274"), H("11263B"); IC, IC_G = H("2A2933"), H("19171C"); MOR = H("332F50"); SARG = H("5F8A80"); DERI, DERI_G = H("3A2C28"), H("241B19"); MET, MET_A, MET_G = H("808A98"), H("AEB8C6"), H("525A66"); TOKA = H("C9C2B4"); CAM = H("8FB0C4"); CYAN = H("4FB6C4"); KARA = H("0E1216"); PIR = H("9A7A34")
TH = np.linspace(0, 2 * np.pi, 12, endpoint=False)


def boru(G, ad, L, r, c, WW, kapali=False):
    n = len(L); r = np.broadcast_to(np.asarray(r, float), (n,)); tg = nrm(np.roll(L, -1, 0) - np.roll(L, 1, 0)) if kapali else nrm(np.gradient(L, axis=0)); N = np.zeros_like(L); N[0] = nrm(np.cross(tg[0], [.31, .52, .79])[None])[0]
    for i in range(1, n): q = N[i - 1] - tg[i] * (N[i - 1] @ tg[i]); N[i] = q / max(np.linalg.norm(q), 1e-9)
    vv, ff, _ = Y.supur(L, N, np.cross(tg, N), np.array([np.c_[np.cos(TH), np.sin(TH)] * q for q in r]), kapali); G.T.ekle(ad, vv, ff, c(vv) if callable(c) else c, WW(vv))


def onde(Yt, P):
    """ön yüze izdüşüm: x, y verilir, z bulunur"""
    P = np.asarray(P, float).copy(); P[:, 2] = .5; t = Yt.isin(P, np.tile([0, 0, -1.0], (len(P), 1)), .55)[0]; ok = np.isfinite(t); P[:, 2] = .5 - np.interp(np.arange(len(P)), np.where(ok)[0], t[ok]); return P


def kollar(G):
    T = G.T; t = np.where(T.v[:, 0] > 0, T.kol_t(T.v, "Left")[0], T.kol_t(T.v, "Right")[0]); v, f, W, n = K.kes(T.v, T.f, np.where(T.kolW > .12, np.minimum(1.99 - t, T.kolW - .12) * .2, -.05), T.W, T.n); T.ekle("ten", v + nrm(n) * .0004, f, TEN, W, nrm(n))


def yelek(G):
    o, T = G.o, G.T; ny, nz = G.boyun, G.j["Neck"][2]; alt = G.belY + .085 * o; v, f = K.sdf_ag(lambda p: T.Y.isaretli(p, 8)[0] - .0190 * o, [-.34, alt - .04, -.34], [.34, 1.46 * o, .36], h=.0078, yum=1.6, duz=5); on = v[:, 2] > nz - .01
    v, f = K.kes(v, f, v[:, 1] - alt - .012 * o * np.clip(np.abs(v[:, 0]) / (.15 * o), 0, 1)); on = v[:, 2] > nz + .005; v, f = K.kes(v, f, np.where(on, np.abs(v[:, 0]) - (.030 + .040 * ss(ny - .10 * o, ny, v[:, 1])) * o, .05)); v, f = K.kes(v, f, ny + .004 * o - .25 * (v[:, 2] - nz) - v[:, 1])
    _, fi, w = T.Y.isaretli(v, 8); kw = K.duzle(np.repeat(T.Y.al(T.kolW, fi, w)[:, None], 3, 1), f, 8)[:, 0]; v, f = K.kes(v, f, (.46 - kw) * .10); v, f = K.en_buyuk(v, f, en_az=.3); v = K.kenar_duz(v, f, sig=.010); n = K.normaller(v, f); y = (v[:, 1] - alt) / o
    duz = ss(.045, .055, v[:, 0] / o) * ss(nz, nz + .03, v[:, 2]) * ss(.125, .110, v[:, 0] / o); ph = np.pi * y / .036; b = np.abs(np.sin(ph)) ** .55; b = b * (1 - duz) + .55 * duz; k = b + .10 * np.sin(v[:, 0] / o * 60 + 4 * np.sin(ph * .5)) * (1 - duz); v = v + n * ((k - .35) * .0095 * o)[:, None]; W = K.agirlik(v, f, T.Y, T.W, 24); q = np.clip(b, 0, 1)[:, None]; c = np.where(q < .45, PET_G + (PET - PET_G) * q / .45, PET + (PET_A - PET) * (q - .45) / .55 * .8)
    V2, F2, src, ast = K.cift_yuz(v, f, .0070 * o, 1.4); T.ekle("yelek", V2, F2, np.where((ast > .6)[:, None], PET_G, c[src]), W[src]); G.hedef["yelek"] = 10000; G.carp.append((v, f)); G.yuzey(v, f, W); G._kum = (v, f); n = K.normaller(v, f)
    for l in K.donguler(f):
        if len(l) > 40: boru(G, "biye", gf(v[l], 2, axis=0, mode="wrap") + n[l] * .0010, .0042 * o, PET_G * 1.25, lambda p: Y.agirlik_kop(T, p, v, W), True)
    G.hedef["biye"] = 2600; return v, f, W


def yaka(G, v, W):
    """önü açık, dışa devrilen dik yaka"""
    o, T = G.o, G.T; ny, nz = G.boyun, G.j["Neck"][2]; na, nr = 90, 9; a = np.radians(np.linspace(38, 322, na)); D = np.stack([np.sin(a), 0 * a, np.cos(a)], 1); t = T.Y.isin(np.c_[0 * a, np.full(na, ny + .004 * o), np.full(na, nz)], D, .3)[0]; r0 = gf(np.minimum(np.where(np.isfinite(t), t, .06), .078 * o), 8, mode="nearest"); s = np.linspace(0, 1, nr); on = .5 + .5 * np.cos(a)
    P = R(0, 0, nz) + D[:, None] * (r0[:, None] + (.018 + .020 * s[None] ** 1.5 + .012 * on[:, None] * s[None]) * o)[..., None]; P[..., 1] = ny + (-.020 - .030 * on[:, None] + s[None] * (.070 + .010 * on[:, None])) * o; vv, ff = Y.levha(P, .0100 * o); T.ekle("yaka", vv, ff, G.boya(vv, ff, PET, .6, .01), Y.agirlik_kop(T, vv, v, W)); L = np.r_[P[0], P[1:-1, -1], P[-1][::-1]]; boru(G, "biye", gf(L, .8, axis=0, mode="nearest"), .0052 * o, PET_G * 1.25, lambda p: Y.agirlik_kop(T, p, v, W)); G.hedef["yaka"] = 1500


def tokalar(G, v, f, W):
    """önü kapatan iki metal köprü + göğüsteki üç yarık"""
    o, T = G.o, G.T; Yt = K.Yuzey(v, f); n = K.normaller(v, f); WW = lambda p: Y.agirlik_kop(T, p, v, W); alt = G.belY + .085 * o
    for dy in (.062, .122):
        y = alt + dy * o; e = onde(Yt, [[-.046 * o, y, 0], [.046 * o, y, 0]]); z = e[:, 2].max() + .0060 * o; Z_ = R(0, 0, 1); b = Y.kutu(R(0, y, z), R(1, 0, 0), UP, Z_, .0500 * o, .0085 * o, .0032 * o, .0024); T.ekle("toka", b[0], b[1], TOKA, WW(b[0]))
        for sx in (-1, 1): b = Y.kutu(R(sx * .040 * o, y, z + .0022 * o), R(1, 0, 0), UP, Z_, .0125 * o, .0108 * o, .0036 * o, .0024); T.ekle("toka", b[0], b[1], TOKA * .82, WW(b[0]))
    G.hedef["toka"] = 900; s = np.linspace(0, 1, 40)
    for i, dy in enumerate((.070, .105, .140)):
        x = (.058 + .064 * s) * o; orta = alt + (dy + .020 * s) * o; en = .0095 * np.sin(np.pi * s ** .85) * o; UST = onde(Yt, np.c_[x, orta + en, 0 * s]); ALT = onde(Yt, np.c_[x, orta - en, 0 * s]); w = np.linspace(0, 1, 7)[:, None, None]; m = max(UST[:, 2].max() - UST[:, 2].min(), 0); P = UST[None] * (1 - w) + ALT[None] * w; P[..., 2] = gf(np.maximum(P[..., 2], np.maximum(UST[:, 2], ALT[:, 2])[None]), 3, axis=1, mode="nearest") + .0022 * o
        vv, ff = Y.levha(P, .0018 * o); T.ekle("yarik", vv, ff, KARA, WW(vv)); L = np.r_[P[0], P[-1][::-1][1:-1]] + [0, 0, .0012 * o]; boru(G, "yarikk", L, .0021 * o, CYAN, WW, True)
    G.hedef.update(yarik=700, yarikk=1500)


def bel_toplanma(G):
    """iç giysinin kemer üstünde üst üste binen kumaş toplanması"""
    o, T = G.o, G.T; cz = G.j["Hips"][2]; na, nr = 161, 34; a = np.linspace(0, 2 * np.pi, na); D = np.stack([np.sin(a), 0 * a, np.cos(a)], 1); s = np.linspace(0, 1, nr); y0 = G.kalca + .040 * o; ys = y0 + s * (G.belY + .035 * o - y0); r = np.zeros((na, nr))
    for i, yy in enumerate(ys): t = T.Y.isin(np.c_[0 * a, np.full(na, yy), np.full(na, cz)] + D * .5, -D, .5)[0]; z = np.where(np.isfinite(t), .5 - t, 0); z = np.where(z < .24 * o, z, 0); r[:, i] = gf(np.maximum(gf(z[:-1], 5, mode="wrap"), z[:-1]), 3, mode="wrap")[np.r_[np.arange(na - 1), 0]]
    ph = s[None] * 3.2 + .30 * np.sin(a[:, None] * 2 + .7) + .14 * np.sin(a[:, None] * 5); k = 1 - np.abs(2 * (ph % 1) - 1) ** 1.5; P = R(0, 0, cz) + D[:, None] * (r + (.0050 + .0085 * k * np.sin(np.pi * np.clip(s, 0, 1))[None] ** .5) * o)[..., None]; P[..., 1] = ys[None]; vv, ff = Y.levha(P, .0034 * o); T.ekle("toplanma", vv, ff, G.boya(vv, ff, IC * 1.12, .6, .01), Y.agirlik_kop(T, vv, T.v, T.W)); G.hedef["toplanma"] = 4000


def salvar_kirisik(G):
    """dizde ve paçada iri düşüş kırışıkları: hazır pantolonun kendi yüzeyi üstünde"""
    o = G.o; q = next(p for p in G.T.parca if p["ad"] == "pant"); v, f = q["v"], q["f"]; n = K.normaller(v, f); y = v[:, 1]; sx = np.sign(v[:, 0]); an = np.arctan2(v[:, 0] - sx * .09 * o, v[:, 2] - G.j["Hips"][2]); pa = G.ay + .56 * (G.diz - G.ay); g = ss(pa + .010 * o, pa + .05 * o, y) * ss(G.kalca - .04 * o, G.diz + .05 * o, y); k = np.sin((y - .055 * o * np.cos(an + sx * .8)) / o * 62) * (.55 + .45 * np.sin(an * 2 + y / o * 9)); q["v"] = v + n * ((.5 + .5 * k) * g * .0095 * o * ss(.012 * o, .045 * o, np.abs(v[:, 0])))[:, None]; c = np.asarray(q["c"], float); c = np.repeat(c[None], len(v), 0) if c.ndim == 1 else c.copy(); c[:, :3] *= (1 + .16 * k * g)[:, None]; q["c"] = c


def kemer(G):
    o, T = G.o, G.T; Yq = K.Yuzey(G.pant[0], G.pant[3].f); cz = G.j["Hips"][2]; na = 160; a = np.linspace(0, 2 * np.pi, na, endpoint=False); D = np.stack([np.sin(a), 0 * a, np.cos(a)], 1); yk = G.kalca + .030 * o; r = np.zeros(na)
    for q in (Yq, T.Y):
        for dy in (-.014, 0, .014): t = q.isin(np.c_[0 * a, np.full(na, yk + dy * o), np.full(na, cz)] + D * .5, -D, .5)[0]; z = np.where(np.isfinite(t), .5 - t, 0); r = np.maximum(r, np.where(z < .26 * o, z, 0))
    r = gf(np.maximum(gf(r, 5, mode="wrap"), r), 2, mode="wrap"); hi = T.P.ad.index; WB = np.zeros((1, T.W.shape[1])); WB[0, hi("Hips")] = 1; WW = lambda p: np.repeat(WB, len(p), 0); aa = np.r_[np.arange(na), 0]; s = np.linspace(-1, 1, 5); P = R(0, 0, cz) + UP * (yk + s * .0190 * o)[None, :, None] + D[aa][:, None] * (r[aa] + .0070 * o)[:, None, None]; vv, ff = Y.levha(P, .0060 * o); T.ekle("kemer", vv, ff, DERI, WW(vv))
    c = R(0, yk, cz + r[0] + .0135 * o); X_ = R(1, 0, 0); Z_ = R(0, 0, 1)
    for px, py, w, h in ((-.021, 0, .0032, .0230), (.021, 0, .0032, .0230), (0, .0205, .0230, .0032), (0, -.0205, .0230, .0032), (.004, 0, .0170, .0022)): b = Y.kutu(c + R(px * o, py * o, 0), X_, UP, Z_, w * o, h * o, .0032 * o, .0018); T.ekle("tokak", b[0], b[1], MET, WW(b[0]))
    b = Y.kutu(R(0, 0, cz) + D[9] * (r[9] + .0125 * o) + UP * yk, np.cross(UP, D[9]), UP, D[9], .0100 * o, .0225 * o, .0040 * o, .0022); T.ekle("kemer", b[0], b[1], DERI_G, WW(b[0])); G.hedef.update(kemer=1100, tokak=500); return yk, r, cz, WW


def matara(G, v, f, W, kem):
    """sağ kalçada boynuz biçimli metal matara, iki deri kayış, ağzından yakaya çıkan hortum"""
    o, T = G.o, G.T; yk, r, cz, WW = kem; q0 = np.radians(-72); dn = R(np.sin(q0), 0, np.cos(q0)); X_ = np.cross(UP, dn); Yq = K.Yuzey(G.pant[0], G.pant[3].f); s = np.linspace(0, 1, 48); yy = yk - (.040 + .235 * s) * o; xx = (.018 - .070 * np.sin(np.pi * s ** .9) + .085 * s ** 3.2) * o * 1.0; rad = (.0165 + .0330 * np.sin(np.pi * np.clip(s * .86 + .06, 0, 1)) ** .9) * (1 - s ** 5) * o + .0012 * o
    O = np.c_[0 * s, yy, np.full(48, cz)]; rr = []
    for k in (-.03, 0, .03): t = Yq.isin(O + dn * .5 + X_ * (xx + k * o)[:, None], np.tile(-dn, (48, 1)), .5)[0]; rr.append(np.where(np.isfinite(t) & (t < .5), .5 - t, 0))
    m = gf(np.maximum(np.max(rr, 0), r[int(160 * 288 / 360)] * .9), 6, mode="nearest"); L = O + X_ * xx[:, None] + dn * (m + rad * .82 + .0060 * o)[:, None]; boru(G, "matara", L, rad, lambda p: MET * (1 + .12 * np.sin(p[:, 1] * 160 / o + p[:, 0] * 60))[:, None], WW)
    tg = nrm(np.gradient(L, axis=0))
    for i in (15, 31):
        N = nrm(np.cross(tg[i], dn)[None])[0]; B = np.cross(tg[i], N); th = np.linspace(0, 2 * np.pi, 41); D = np.cos(th)[:, None] * N + np.sin(th)[:, None] * B; w = np.linspace(-1, 1, 4); P = np.stack([L[i] + tg[i] * (k * .0100 * o) + D * (np.interp(i + k * 2.2, np.arange(48), rad) + .0030 * o) for k in w], 1); vv, ff = Y.levha(P, .0034 * o); T.ekle("kayis", vv, ff, DERI, WW(vv)); p = L[i] + dn * (rad[i] + .0075 * o); b = Y.kutu(p, N, tg[i], dn, .0090 * o, .0120 * o, .0026 * o, .0016); T.ekle("tokak", b[0], b[1], MET_A, WW(b[0]))
        u = np.linspace(0, 1, 10); k0 = L[i] + X_ * rad[i] * .8; k1 = R(0, yk, cz) + dn * (r[int(160 * 288 / 360)] + .012 * o) + X_ * (.030 + .012 * (i > 20)) * o; C = k0 + (k1 - k0) * u[:, None] + dn * (np.sin(np.pi * u) * .004 * o)[:, None]; P = np.stack([C + X_ * (k * .0085 * o) for k in (-1, 0, 1)], 1); vv, ff = Y.levha(P, .0034 * o); T.ekle("kayis", vv, ff, DERI_G * 1.2, WW(vv))
    d0 = -tg[0]; boru(G, "tapa", L[0] + d0 * (np.linspace(-.002, .018, 6) * o)[:, None], np.array([.0185, .0195, .0195, .0195, .0185, .0120]) * o, PIR, WW); boru(G, "tapa", L[0] + d0 * (np.linspace(.016, .034, 5) * o)[:, None], np.array([.0085, .0085, .0080, .0072, .0066]) * o, DERI_G, WW)
    # hortum: ağız → yan karın → yeleğin önü → boğaz
    ny, nz = G.boyun, G.j["Neck"][2]; bas = L[0] + d0 * .032 * o; alt = G.belY + .085 * o; yh = np.linspace(alt - .045 * o, ny + .010 * o, 34); u = np.linspace(0, 1, 34); xh = np.interp(u, [0, .12, .35, .65, .88, 1], [-.088, -.080, -.070, -.058, -.030, -.004]) * o; xh = gf(xh, 3, mode="nearest"); Yv = K.Yuzey(v, f)
    def zz(Yy): t = Yy.isin(np.c_[xh, yh, np.full(34, .5)], np.tile([0, 0, -1.0], (34, 1)), .5 - nz)[0]; return np.where(np.isfinite(t), .5 - t, -9)
    z = np.maximum(zz(Yv), zz(T.Y) + .0170 * o); z = gf(np.maximum(z, gf(z, 2, mode="nearest")), 2.5, mode="nearest") + .0105 * o; UST = np.c_[xh, yh, z]; k = np.linspace(0, 1, 16)[1:-1, None]; p1 = bas + d0 * .05 * o + dn * .012 * o; p2 = UST[0] - (UST[1] - UST[0]) * 5; ARA = (1 - k) ** 3 * bas + 3 * (1 - k) ** 2 * k * p1 + 3 * (1 - k) * k ** 2 * p2 + k ** 3 * UST[0]; C = gf(np.r_[bas[None], ARA, UST], 1.2, axis=0, mode="nearest"); Tp = [K.Yuzey(q["v"], q["f"]) for q in T.parca if q["ad"] in ("toplanma", "kemer")]
    for Yy in Tp: t = Yy.isin(np.c_[C[:, 0], C[:, 1], np.full(len(C), .5)], np.tile([0, 0, -1.0], (len(C), 1)), .5 - nz)[0]; C[2:, 2] = np.maximum(C[2:, 2], np.where(np.isfinite(t), .5 - t + .0095 * o, -9)[2:])
    C[2:] = gf(C, 1.5, axis=0, mode="nearest")[2:]; WH = lambda p: (lambda g, w1: w1 * (1 - g) + Y.agirlik_kop(T, p, v, W) * g)(ss(yk + .01 * o, alt, p[:, 1])[:, None], WW(p)); boru(G, "hortum", C, .0068 * o, CAM, WH); boru(G, "hortumi", C + [0, 0, .0036 * o], .0040 * o, MET_A * 1.15, WH)
    for i in (17, 30): t_ = nrm((C[i + 1] - C[i - 1])[None])[0]; boru(G, "kelepce", C[i] + t_ * (np.linspace(-.007, .007, 4) * o)[:, None], .0098 * o, DERI, WH)
    t_ = nrm((C[-1] - C[-3])[None])[0]; boru(G, "kelepce", C[-1] + t_ * (np.linspace(-.010, .010, 4) * o)[:, None], .0100 * o, MET_A, WH); G.hedef.update(matara=1300, kayis=1300, tapa=500, hortum=1300, hortumi=1000, kelepce=400)


def plaka(G):
    """sol pazıda koyu bant + boş metal plaka"""
    o, T, j = G.o, G.T, G.j; a, e = j["LeftUpperArm"], j["LeftLowerArm"]; ek = nrm((e - a)[None])[0]; L_ = np.linalg.norm(e - a); d = R(.62, .20, .74); d = nrm((d - ek * (d @ ek))[None])[0]; x = np.cross(ek, d); w0 = Y.agirlik_kop(T, (a + ek * .6 * L_)[None], T.v, T.W)[0]; wf = lambda q: np.repeat(w0[None], len(q), 0); m = T.v[:, 0] > .03; Yt = K.Yuzey(T.v, T.f[m[T.f].all(1)])
    def r_(t, D): z = Yt.isin(a + ek * t * L_ + D * .12, -D, .12)[0]; ok = np.isfinite(z); return gf(np.interp(np.arange(len(D)), np.where(ok)[0], .12 - z[ok]), 2, mode="nearest")
    yon = lambda q: np.cos(q)[:, None] * d + np.sin(q)[:, None] * x; D = yon(np.linspace(0, 2 * np.pi, 61)); t = np.linspace(.50, .76, 6); P = np.stack([a + ek * s * L_ + D * (gf(r_(s, D), 3, mode="nearest") + .0095 * o)[:, None] for s in t], 1); vv, ff = Y.levha(P, .0042 * o); T.ekle("pazibant", vv, ff, IC, wf(vv)); D = yon(np.linspace(-.95, .95, 19)); t = np.linspace(.525, .735, 5); rr = np.mean([r_(s, D).mean() for s in t]) + .0185 * o; P = np.stack([a + ek * s * L_ + D * rr for s in t], 1); vv, ff = Y.levha(P, .0042 * o); T.ekle("levha", vv, ff, MET_A * .92, wf(vv)); G.hedef.update(pazibant=400, levha=400)


def ss_nagisa(G):
    dar.tak(G, pay=(.0080, .0190, .0270, .0230, .0090)); G.alt(IC, MOR, kol=0, sargi=SARG, pa=.56, bol=.036, yaka=.040); kollar(G); v, f, W = yelek(G); yaka(G, v, W); tokalar(G, v, f, W); salvar_kirisik(G); bel_toplanma(G); kem = kemer(G); matara(G, v, f, W, kem); plaka(G)


if __name__ == "__main__":
    g = sys.argv[1]; os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); G = Kn("ss_nagisa", g); ss_nagisa(G); G.yaz("ss_nagisa", "ozgun"); print("BITTI", g)
