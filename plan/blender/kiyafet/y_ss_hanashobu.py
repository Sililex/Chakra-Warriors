"""ss_hanashobu: Hanashōbu (erkek + kadın) — 2026-12-29. Kaynak: refs/kiyafet/ai/5335488a (kullanıcının ürettirdiği görsel), yalnız kıyafet
  - gece laciverti tunik: kısa dik yaka, çapraz kapanan ön, dirsek boyu geniş kol, kemer altında yırtmaçlı etek; etekten sol göğse tırmanan süsen (iris) işlemesi
  - ön kolda gerçek file + leylak bilek sargısı, sol kolda BOŞ köy plakası (kural 29)
  - kahverengi kemer, kare toka, solda deri çanta; dar kömür pantolon, mor baldır sargısı
python y_ss_hanashobu.py <m|f>"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kanon_k import *
import dar
from scipy.ndimage import gaussian_filter1d as gf
from scipy.interpolate import PchipInterpolator as PI

H = K.hexc
LAC, LAC_A, LAC_G = H("23234A"), H("30305F"), H("14142C"); PAN = H("3A3434"); KAH, KAH_G = H("4E3B34"), H("2C201C"); GUM = H("B4B4B8"); MOR = H("3C3462"); LEY = H("9484B4"); FIL = H("2A2224"); MET = H("AEB2BA")
TAC, TAC_K, TAC_A, SAR = H("8474BE"), H("5E4E9C"), H("B0A2DA"), H("E6CF86"); YAP, YAP_K = H("8C9F62"), H("657A48")
TH = np.linspace(0, 2 * np.pi, 8, endpoint=False)


def tac(cx, cy, der, L, W, sis=.7, dal=.08):
    """dalgalı kenarlı tek taç yaprağı: dipten der yönüne L boyunda, en geniş yeri uca yakın"""
    a = np.radians(der); ca, sa = np.cos(a), np.sin(a)
    def s(u, w): x, y = (u - cx) * ca + (w - cy) * sa, -(u - cx) * sa + (w - cy) * ca; q = np.clip(x / L, 0, 1); return np.maximum(np.abs(y) - W * np.sin(np.pi * q ** (1 / sis)) ** .75 * (1 + dal * np.sin(q * 26 + np.sign(y))) , np.maximum(-x, x - L))
    return s


def yol(P, r0, uc=1.0):
    """uçlarda incelen kıvrık yaprak / sap"""
    P = np.array(P, float); q = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; t = np.linspace(0, 1, 34); C = PI(q / q[-1], P)(t); rr = r0 * ((1 - uc) + uc * np.sin(np.pi * np.clip(t * .93 + .05, 0, 1)) ** .7)
    def s(u, w):
        r = np.full_like(np.asarray(u, float), 9.0)
        for i in range(33):
            a, b = C[i], C[i + 1]; ab = b - a; h = np.clip(((u - a[0]) * ab[0] + (w - a[1]) * ab[1]) / (ab @ ab), 0, 1); r = np.minimum(r, np.hypot(u - a[0] - h * ab[0], w - a[1] - h * ab[1]) - (rr[i] + (rr[i + 1] - rr[i]) * h))
        return r
    return s


SAP = yol([(-.46, -.90), (-.30, -.45), (-.08, .02), (.14, .40), (.30, .72)], .020, .3)
YAPA = birlesim(yol([(-.52, -.95), (-.44, -.40), (-.22, .06), (.06, .22)], .040), yol([(-.16, -.14), (.10, .20), (.14, .44), (-.10, .56), (-.22, .50)], .034), yol([(.10, .30), (.26, .46), (.52, .55)], .034))
YAPB = birlesim(yol([(-.40, -.80), (-.24, -.36), (.04, -.12), (.24, -.08)], .036), yol([(-.02, .08), (.22, .26), (.50, .30)], .032), yol([(-.50, -.70), (-.52, -.20), (-.36, .14)], .028))
DIK = birlesim(tac(0, -.05, 90, .98, .27), tac(-.03, -.02, 128, .82, .22), tac(.03, -.02, 52, .82, .22))                  # dik duran üç yaprak
SARK = birlesim(tac(-.02, .06, 197, .98, .34), tac(.02, .06, -17, .98, .34), tac(0, .04, -92, 1.02, .33))              # sarkan üç yaprak
GOZ = birlesim(tac(-.05, .05, 197, .52, .085, 1.0, 0), tac(.05, .05, -17, .52, .085, 1.0, 0), tac(0, 0, -92, .55, .085, 1.0, 0))
DAM = birlesim(*[yol([(x0, y0), ((x0 + x1) / 2 + .02, (y0 + y1) / 2 + .02), (x1, y1)], .013) for x0, y0, x1, y1 in ((-.40, .06, -.80, -.02), (-.36, -.12, -.72, -.28), (.40, .06, .80, -.02), (.36, -.12, .72, -.28), (-.10, -.40, -.16, -.78), (.10, -.40, .14, -.78), (0, .30, 0, .78), (-.18, .28, -.40, .56), (.18, .28, .40, .56))])


def ip(G, L, N, en, kal, c, W, ad="biye", kapali=False, th=TH):
    tg = nrm(np.gradient(L, axis=0)); N = nrm(N - tg * (N * tg).sum(1, keepdims=True)); vv, ff, _ = Y.supur(L, N, np.cross(tg, N), np.array([np.c_[np.cos(th) * en, np.sin(th) * kal] * G.o] * len(L)), kapali); G.T.ekle(ad, vv, ff, c, Y.agirlik_kop(G.T, vv, *W))


def kt(T, v): return np.where(v[:, 0] > 0, T.kol_t(v, "Left")[0], T.kol_t(v, "Right")[0])


def file_(G):
    """çıplak ön kol + iki yönde sarılan gerçek ip örgü"""
    T, o, j = G.T, G.o, G.j; t = kt(T, T.v); v, f, W, n = K.kes(T.v, T.f, np.where(T.kolW > .5, np.minimum(1.99 - t, t - .72) * .2, -.05), T.W, T.n); T.ekle("ten", v + nrm(n) * .0004, f, TEN, W, nrm(n))
    for sd, y_ in Y.YON.items():
        a, h = j[sd + "LowerArm"], j[sd + "Hand"]; ek = nrm((h - a)[None])[0]; L2 = np.linalg.norm(h - a); d = nrm(np.cross(ek, UP)[None])[0]; x = np.cross(ek, d); m = T.v[:, 0] * y_ > .03; Yk = K.Yuzey(T.v, T.f[m[T.f].all(1)]); s = np.linspace(-.12, .84, 30); na = 48; q = np.arange(na) * 2 * np.pi / na; D = np.cos(q)[:, None] * d + np.sin(q)[:, None] * x
        va = T.v[m & (T.kolW > .5)]; qa = (va - a) @ ek / L2; C = []                          # kolun gerçek ortası: kesitin orta noktası (kemik çizgisi ortadan geçmiyor)
        for u in s: k_ = va[np.abs(qa - u) < .05]; k_ = k_ - ek * ((k_ - a) @ ek)[:, None]; C.append(sum((lambda z: (z.max() + z.min()) / 2 * e_)(k_ @ e_) for e_ in (d, x)) + ek * ((a + ek * u * L2) @ ek))
        C = gf(np.array(C), 2, axis=0, mode="nearest"); rr = np.stack([Yk.isin(np.repeat(c_[None], na, 0), D, .10)[0] for c_ in C]); rr[~np.isfinite(rr)] = np.nan; med = np.nanmedian(rr, 1)[:, None]; rr = np.where(np.isfinite(rr) & (np.abs(rr - med) < .45 * med), rr, med); rr = gf(gf(rr, .7, axis=0, mode="nearest"), .7, axis=1, mode="wrap")
        for yon in (1, -1):
            for k in range(13):
                q_ = (k * 2 * np.pi / 13 + yon * s * 4.4) % (2 * np.pi); i = q_ / (2 * np.pi) * na; i0 = i.astype(int) % na; w = i % 1; r = rr[np.arange(30), i0] * (1 - w) + rr[np.arange(30), (i0 + 1) % na] * w; N = np.cos(q_)[:, None] * d + np.sin(q_)[:, None] * x; ip(G, C + N * (r + .0012 * o)[:, None], N, .0012, .0010, FIL, (T.v, T.W), "file", th=TH[::2])
    G.hedef["file"] = 9000


def tunik(G):
    o, T, j = G.o, G.T, G.j; nz, ny = j["Neck"][2], G.boyun; alt = G.belY - .135 * o; B = T.govde_boru(alt - .05, G.belY + .16 * o, lambda y, A: (.0110 + .018 * ss(G.belY - .01, alt, y)) * o, sark=.05)
    def sdf(p): d, fi, w = T.Y.isaretli(p, 8); kw = T.Y.al(T.kolW, fi, w); t = kt(T, p); return Y.smin(d - (.0145 + .034 * ss(.25, 1.05, t) ** 1.3 * ss(.3, .7, kw)) * o, T.boru_uzak(p, B), .014)
    v, f = K.sdf_ag(sdf, [-.62, alt - .06, -.34], [.62, 1.46 * o, .38], h=.0085, yum=1.6, duz=5); v, f = K.kes(v, f, np.where(np.abs(v[:, 0]) < .21 * o, v[:, 1] - alt, .05)); v, f = K.kes(v, f, ny + .006 * o - .30 * (v[:, 2] - nz) - v[:, 1])
    _, fi, w = T.Y.isaretli(v, 8); kw = T.Y.al(T.kolW, fi, w); t = kt(T, v); v, f = K.kes(v, f, np.where(kw > .35, (1.06 - t) * .25, .05)); v, f = K.kes(v, f, np.where((v[:, 2] > nz) & (v[:, 1] < G.belY - .012 * o), np.abs(v[:, 0] - .010 * o) - np.maximum(.002 + .16 * (G.belY - .030 * o - v[:, 1]), -.02), .05)); v, f = K.en_buyuk(v, f); v = K.kenar_duz(v, f, sig=.008); n = K.normaller(v, f)
    x, y = v[:, 0] / o, (v[:, 1] - G.belY) / o; _, fi, w = T.Y.isaretli(v, 8); kw = T.Y.al(T.kolW, fi, w); t = kt(T, v); gov = ss(.5, .2, kw); k = gov * (np.sin(y * 62 + 22 * np.abs(x)) * np.exp(-((y - .040) / .040) ** 2) + .6 * np.sin(np.arctan2(v[:, 0], v[:, 2] - nz) * 9) * ss(0, -.06, y)) + (1 - gov) * .9 * np.sin(t * 24 + 2 * np.arctan2(v[:, 2] - nz, v[:, 1] - ny)) * ss(.2, .6, t); v = v + n * (k * .0021 * o)[:, None]
    W = K.agirlik(v, f, T.Y, T.W, 24); q = np.clip(k * .5, -1, 1)[:, None]; c = np.where(q > 0, LAC + (LAC_A - LAC) * q, LAC + (LAC_G - LAC) * -q); V2, F2, src, ast = K.cift_yuz(v, f, .0046 * o, 1.3); T.ekle("tunik", V2, F2, np.where((ast > .6)[:, None], LAC_G, c[src]), W[src]); G.hedef["tunik"] = 9000; G.carp.append((v, f)); G.yuzey(v, f, W); G._kum = (v, f); n = K.normaller(v, f); Yt = K.Yuzey(v, f)
    for l in K.donguler(f):
        if len(l) > 40: ip(G, gf(v[l], 1.5, axis=0, mode="wrap") + n[l] * .0006, n[l], .0032, .0028, LAC_G, (v, W), kapali=True)
    P = PI([0, .30, .42, 1], np.array([(.010 * o, ny - .012 * o), (-.042 * o, ny - .062 * o), (-.060 * o, ny - .098 * o), (-.060 * o, G.belY)]))(np.linspace(0, 1, 60)); L = np.c_[P, np.full(60, .5)]; z = Yt.isin(L, np.tile([0, 0, -1.0], (60, 1)), .8)[0]; L[:, 2] -= np.where(np.isfinite(z), z, .5 - nz); ok = np.isfinite(z); L = gf(L[ok], 1.2, axis=0, mode="nearest"); N = nrm(Yt.al(n, *Yt.yakin(L)[1:3]))       # çapraz kapanma: biye + köşede kopça
    ip(G, L + N * .0006, N, .0034, .0028, LAC_G, (v, W)); i = 20; b = Y.kutu(L[i] + N[i] * .0040 * o, nrm(np.cross(UP, N[i])[None])[0], np.cross(N[i], nrm(np.cross(UP, N[i])[None])[0]), N[i], .0085 * o, .0034 * o, .0026 * o, .0016); T.ekle("kopca", b[0], b[1], KAH, Y.agirlik_kop(T, b[0], v, W)); G.hedef.update(biye=2400); return v, f, W


def yaka(G, v, W):
    o, T = G.o, G.T; nz, ny = G.j["Neck"][2], G.boyun; na, nr = 120, 9; a = np.radians(np.linspace(9, 351, na)); D = np.stack([np.sin(a), 0 * a, np.cos(a)], 1); on = .5 + .5 * np.cos(a); t = T.Y.isin(np.c_[0 * a, np.full(na, ny + .010 * o), np.full(na, nz)], D, .3)[0]; r0 = gf(np.minimum(np.where(np.isfinite(t), t, .06), .080 * o), 8, mode="nearest"); s = np.linspace(0, 1, nr)
    P = R(0, 0, nz) + D[:, None] * (r0[:, None] + (.0135 + .004 * s) * o)[..., None]; P[..., 1] = ny + (-.022 - .026 * on[:, None] + s * (.062 + .008 * on[:, None])) * o; vv, ff = Y.levha(P, .0052 * o); T.ekle("yaka", vv, ff, G.boya(vv, ff, LAC, .4, .006), Y.agirlik_kop(T, vv, v, W)); L = np.r_[P[0, :-1], P[:, -1], P[-1, -2::-1]]; N = np.r_[np.repeat(D[:1], nr - 1, 0), D, np.repeat(D[-1:], nr - 1, 0)]; ip(G, L, N, .0030, .0034, LAC_G, (v, W), "yakab"); G.hedef.update(yaka=1300, yakab=700)


def isleme(G, v, f):
    """etekten sol göğse tırmanan süsen: sap ve yapraklar, üstünde katmanlı çiçek"""
    o = G.o; Yt = K.Yuzey(v, f)
    def nok(x, y): q = R(x * o, y, .5); return q - R(0, 0, Yt.isin(q[None], R(0, 0, -1.0)[None], .8)[0][0])
    p = nok(0, G.belY + .055 * o); c = nok(.062, G.belY + .212 * o)
    for i, (b, q, s, r) in enumerate(((.190, p, YAPB, YAP_K), (.190, p, YAPA, YAP), (.190, p, SAP, YAP_K), (.066, c, DIK, TAC_A), (.066, c, SARK, TAC), (.066, c, DAM, TAC_K), (.066, c, GOZ, SAR))): G.desen(q, b * o, s, r, ad="desen", yuzey=(v, f), pay=.0024 + .0009 * i, kal=.0009, bol=3 if b < .1 else 2)
    G.hedef["desen"] = 11000


def kemer(G, v, f):
    o, T = G.o, G.T; YS = [K.Yuzey(v, f), K.Yuzey(G.pant[0], G.pant[3].f)]; cz = G.j["Hips"][2]; na = 140; a = np.linspace(0, 2 * np.pi, na, endpoint=False); D = np.stack([np.sin(a), 0 * a, np.cos(a)], 1); r = np.zeros(na); hi = T.P.ad.index
    for y in (-.012, 0, .012):
        for q in YS: t = q.isin(np.c_[0 * a, np.full(na, G.belY + y * o), np.full(na, cz)] + D * .5, -D, .5)[0]; z = np.where(np.isfinite(t), .5 - t, 0); r = np.maximum(r, np.where(z < .26 * o, z, 0))
    r = gf(np.maximum(gf(r, 5, mode="wrap"), r), 2, mode="wrap"); s = np.linspace(-.5, .5, 7); WB, WH = np.zeros((2, 1, T.W.shape[1])); WB[0, hi("Hips")] = .6; WB[0, hi("Spine")] = .4; WH[0, hi("Hips")] = 1; w_ = lambda x, W_=WB: np.repeat(W_, len(x), 0)
    aa = np.r_[np.arange(na), 0]; P = R(0, 0, cz) + UP * (G.belY + s * .032 * o)[None, :, None] + D[aa][:, None] * (r[aa][:, None] + .0072 * o)[..., None]; vv, ff = Y.levha(P, .0046 * o); T.ekle("kemer", vv, ff, G.boya(vv, ff, KAH, .5, .01), w_(vv)); G.hedef["kemer"] = 1500
    def kut(m, X_, d, x, y, z, rd, k, ad, W_=WB): b = Y.kutu(m, X_, UP, d, x * o, y * o, z * o, rd); T.ekle(ad, b[0], b[1], k, w_(b[0], W_))
    i = int(na * 5 / 360); d = D[i]; X_ = np.cross(UP, d); m = R(0, G.belY, cz) + d * (r[i] + .0115 * o)                      # küçük kare toka (işaretsiz)
    for x, y, a_, b_ in ((0, .0185, .0215, .0030), (0, -.0185, .0215, .0030), (-.0185, 0, .0030, .0215), (.0185, 0, .0030, .0215)): kut(m + X_ * x * o + UP * y * o, X_, d, a_, b_, .0026, .0014, GUM, "toka")
    kut(m + X_ * .004 * o + d * .0014 * o, X_, d, .0150, .0020, .0018, .0010, GUM * .85, "toka"); G.hedef["toka"] = 500
    i = int(na * 58 / 360); d = D[i]; X_ = np.cross(UP, d); yy = [q.isin((R(0, G.belY + dy * o, cz) + d * .5)[None], -d[None], .5)[0][0] for q in YS for dy in (-.03, -.07, -.10)]; rr = max([r[i]] + [.5 - q for q in yy if np.isfinite(q)]); m = R(0, G.belY - .046 * o, cz) + d * (rr + .0205 * o)       # deri çanta
    kut(m, X_, d, .0300, .0530, .0125, .005, KAH * .92, "canta", WH); kut(m + UP * .030 * o + d * .0032 * o, X_, d, .0315, .0245, .0122, .005, KAH * 1.12, "canta", WH); kut(m + UP * .0060 * o + d * .0156 * o, X_, d, .0300, .0014, .0010, .0006, KAH_G, "canta", WH); kut(m + UP * .013 * o + d * .0162 * o, X_, d, .0040, .0040, .0022, .0019, GUM, "canta", WH); G.hedef["canta"] = 1000


def plaka(G, v, f, W):
    """sol kolun üstünde koyu tutucu şerit ve kavisli boş levha"""
    o, T, j = G.o, G.T, G.j; a, e = j["LeftUpperArm"], j["LeftLowerArm"]; ek = nrm((e - a)[None])[0]; L_ = np.linalg.norm(e - a); d = R(.62, .22, .74); d = nrm((d - ek * (d @ ek))[None])[0]; x = np.cross(ek, d); Yt = K.Yuzey(v, f); w0 = Y.agirlik_kop(T, (a + ek * .45 * L_ + d * .06 * o)[None], v, W)[0]; wf = lambda q: np.repeat(w0[None], len(q), 0)
    def r_(t, D): z = Yt.isin(a + ek * t * L_ + D * .16, -D, .16)[0]; ok = np.isfinite(z); return gf(np.interp(np.arange(len(D)), np.where(ok)[0], .16 - z[ok]), 2, mode="nearest")
    yon = lambda q: np.cos(q)[:, None] * d + np.sin(q)[:, None] * x; D = yon(np.linspace(0, 2 * np.pi, 61)); t = np.linspace(.36, .60, 7); P = np.stack([a + ek * s * L_ + D * (r_(s, D) + .0040 * o)[:, None] for s in t], 1); vv, ff = Y.levha(P, .0036 * o); T.ekle("pazibant", vv, ff, H("1C1A24"), wf(vv))
    q = np.linspace(-.85, .85, 19); D = yon(q); t = np.linspace(.38, .58, 5); R0 = np.array([r_(s, D) for s in t]); pf_ = np.polyfit(t, R0.mean(1), 1); P = np.stack([a + ek * s * L_ + D * (np.polyval(pf_, s) + max(0, (R0 - np.polyval(pf_, t)[:, None]).max()) * .8 + .0105 * o) for s in t], 1); vv, ff = Y.levha(P, .0042 * o); T.ekle("levha", vv, ff, MET, wf(vv))
    for i in (1, 17):
        for s in (0, 4): n = D[i]; c = P[i, s] * .84 + P[i, 2] * .16; b = Y.kutu(c + n * .0030 * o, np.cross(ek, n), ek, n, .0024 * o, .0024 * o, .0016 * o, .0010); T.ekle("levha", b[0], b[1], MET * .55, wf(b[0]))
    G.hedef.update(pazibant=500, levha=460)


def ss_hanashobu(G):
    dar.tak(G, pay=(.0070, .0130, .0165, .0140, .0085)); G.alt(LAC_G, PAN, kol=0, sargi=MOR, pa=.55, bol=.022, yaka=.004); file_(G); v, f, W = tunik(G); yaka(G, v, W); isleme(G, v, f); kemer(G, v, f); plaka(G, v, f, W); G.kol_sargi(LEY, 1.76, 1.97, 4)


if __name__ == "__main__":
    g = sys.argv[1]; os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); G = Kn("ss_hanashobu", g); ss_hanashobu(G); G.yaz("ss_hanashobu", "ozgun"); print("BITTI", g)
