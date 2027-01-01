"""ss_tsunokage: Tsunokage (erkek + kadın) — 2026-12-29. Kaynak: refs/kiyafet/ai/c6cc0519 (kullanıcının ürettirdiği görsel), yalnız kıyafet
  - koyu yeşil açık önlü yelek: gri biyeli, dışa açılan yüksek yaka (içi koyu), kemerin altında kısa etek; sol omuzda kemik rengi geyik boynuzu işlemeli geniş omuz parçası
  - boğazlı dar siyah içlik (dirsek altı kol), sol pazıda BOŞ köy plakası (kural 29), parmaksız eldiven
  - hardal kemer + beşgen kemik toka, solda deri çanta; bol kömür pantolon, yosun baldır sargısı
python y_ss_tsunokage.py <m|f>"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kanon_k import *
import dar
from scipy.ndimage import gaussian_filter1d as gf

H = K.hexc
YES, YES_A, YES_G = H("2F4A33"), H("3D5C40"), H("1C2E21"); GRI = H("9A9C8E"); SIY, SIY_A, SIY_G = H("232227"), H("302E35"), H("141317"); PAN = H("37323A"); HAR, HAR_G = H("7C5526"), H("533716"); KEM = H("E2D6B8"); DER, DER_G = H("6E3B26"), H("44231A"); PIR = H("B08A45"); SARG = H("66774F"); MET = H("AEB2BA")
TH = np.linspace(0, 2 * np.pi, 8, endpoint=False)
DALLAR = [([(-.95, -.88), (-.55, -.52), (-.10, -.22), (.30, .05), (.58, .42), (.66, .90)], .105, .022), ([(-.42, -.44), (-.50, -.08), (-.74, .24)], .062, .014), ([(-.50, -.12), (-.36, .14)], .040, .012), ([(-.02, -.18), (-.06, .22), (-.30, .62)], .068, .014), ([(-.07, .20), (.12, .56)], .044, .012), ([(.34, .08), (.66, .16), (.98, .44)], .060, .014), ([(.60, .46), (.36, .74)], .042, .012)]


def boynuz(u, w):
    """tek geyik boynuzu: uca doğru incelen ana kol ve kıvrık çatallar"""
    r = np.full_like(np.asarray(u, float), 9.0)
    for P, r0, r1 in DALLAR:
        P = np.array(P); q = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; t = np.linspace(0, q[-1], 26); from scipy.interpolate import PchipInterpolator as PI; C = PI(q, P)(t)
        for i in range(25):
            a, b = C[i], C[i + 1]; ab = b - a; h = np.clip(((u - a[0]) * ab[0] + (w - a[1]) * ab[1]) / (ab @ ab), 0, 1); r = np.minimum(r, np.hypot(u - a[0] - h * ab[0], w - a[1] - h * ab[1]) - (r0 + (r1 - r0) * (i + h) / 25))
    return r


def biye(G, L, N, en, kal, c, W, ad="biye", kapali=False):
    tg = nrm(np.gradient(L, axis=0)); N = nrm(N - tg * (N * tg).sum(1, keepdims=True)); vv, ff, _ = Y.supur(L, N, np.cross(tg, N), np.array([np.c_[np.cos(TH) * en, np.sin(TH) * kal] * G.o] * len(L)), kapali); G.T.ekle(ad, vv, ff, c, Y.agirlik_kop(G.T, vv, *W))


def kt(T, v): return np.where(v[:, 0] > 0, T.kol_t(v, "Left")[0], T.kol_t(v, "Right")[0])
def ikiyuz(P, D, kal, dis, ic):
    """ızgaradan kalınlıklı levha; dış ve iç yüzü ayrı renk"""
    m = P.shape[0] * P.shape[1]; vv, ff = Y.levha(P, kal); s = ((vv[:m] - vv[m:2 * m]) * D).sum() > 0; g = lambda c: np.tile(c, (m, 1)); return vv, ff, np.r_[g(dis if s else ic), g(ic if s else dis), np.tile(np.asarray(ic, float), (len(vv) - 2 * m, 1))]


def iclik(G):
    """dirseğin altında biten dar kol: dirsekte birikme kırışığı; altı çıplak ön kol"""
    T, o = G.T, G.o; t = kt(T, T.v); v, f, W, n = K.kes(T.v, T.f, np.where(T.kolW > .5, np.minimum(1.99 - t, t - 1.16) * .2, -.05), T.W, T.n); T.ekle("ten", v + nrm(n) * .0004, f, TEN, W, nrm(n))
    v, f, W, n = K.kes(T.v, T.f, np.where(T.kolW > .12, np.minimum(1.26 - t, T.kolW - .12) * .2, -.05), T.W, T.n); n = nrm(n); t = kt(T, v); an = np.arctan2(v[:, 1] - G.boyun, v[:, 2]); kr = np.exp(-((t - 1.0) / .16) ** 2) * np.sin(t * 58 + 1.6 * np.sin(an * 2)) + .5 * np.exp(-((t - .25) / .15) ** 2) * np.sin(t * 40 + an)
    v = K.duzle(v + n * ((.0050 + .0016 * kr) * o)[:, None], f, 3); v = K.kenar_duz(v, f, sig=.004); V2, F2, src, ast = K.kenarla(v, f, .0034, .008); T.ekle("kol", V2, F2, np.where((ast > .6)[:, None], SIY_G, G.boya(v, f, SIY)[src]), W[src]); G.hedef["kol"] = 3000


def yelek(G):
    o, T, j = G.o, G.T, G.j; nz, ny = j["Neck"][2], G.boyun; alt = G.belY - .088 * o; B = T.govde_boru(alt - .05, G.belY + .16 * o, lambda y, A: (.0120 + .016 * ss(G.belY - .01, alt, y)) * o, sark=.05)
    v, f = K.sdf_ag(lambda p: Y.smin(T.Y.isaretli(p, 8)[0] - .0150 * o, T.boru_uzak(p, B), .013), [-.32, alt - .06, -.34], [.32, 1.46 * o, .38], h=.0080, yum=1.5, duz=5); v, f = K.kes(v, f, v[:, 1] - alt - .006 * o * np.cos(v[:, 0] / o * 9)); v, f = K.kes(v, f, ny + .004 * o - .30 * (v[:, 2] - nz) - v[:, 1])
    h = np.clip((v[:, 1] - alt) / (ny - alt), 0, 1); gen = np.interp(h, [0, .25, .7, 1], [.060, .040, .046, .058]); v, f = K.kes(v, f, np.where(v[:, 2] > nz - .01, np.maximum(np.abs(v[:, 0]) - gen * o, -.05), .05)); _, fi, w = T.Y.isaretli(v, 8); kw = K.duzle(np.repeat(T.Y.al(T.kolW, fi, w)[:, None], 3, 1), f, 8)[:, 0]
    v, f = K.kes(v, f, (.40 - kw) * .10); v, f = K.en_buyuk(v, f); v = K.kenar_duz(v, f, sig=.010); n = K.normaller(v, f); y = (v[:, 1] - G.belY) / o; k = np.sin(y * 66 + 20 * np.abs(v[:, 0]) / o) * np.exp(-((y - .035) / .035) ** 2) + .7 * np.sin(np.arctan2(v[:, 0], v[:, 2] - nz) * 10) * ss(0, -.05, y); v = v + n * (k * .0020 * o)[:, None]
    W = K.agirlik(v, f, T.Y, T.W, 24); q = np.clip(k * .5, -1, 1)[:, None]; c = np.where(q > 0, YES + (YES_A - YES) * q, YES + (YES_G - YES) * -q); V2, F2, src, ast = K.cift_yuz(v, f, .0046 * o, 1.3); T.ekle("yelek", V2, F2, np.where((ast > .6)[:, None], YES_G, c[src]), W[src]); G.hedef["yelek"] = 7000; G.carp.append((v, f)); G.yuzey(v, f, W); G._kum = (v, f); n = K.normaller(v, f); Yt = K.Yuzey(v, f)
    for l in K.donguler(f):
        if len(l) > 40: P = gf(v[l], 1.5, axis=0, mode="wrap"); kol = abs(P[:, 0].mean()) > .07; biye(G, P + n[l] * .0006, n[l], .0038, .0032, YES_G if kol else GRI, (v, W), kapali=True)
    ys = np.linspace(alt + .012 * o, ny - .085 * o, 40)                                             # göğüsten eteğe inen panel dikişleri, sırtta orta dikiş ve omuz robası
    def dik(L, z):
        t = Yt.isin(L, np.tile([0, 0, -1.0 * z], (len(L), 1)), .8)[0]; ok = np.isfinite(t) & (.5 - t > .01); L = L.copy(); L[:, 2] -= z * np.where(ok, t, 0); L = L[ok]
        if len(L) > 6: biye(G, gf(L, 1.2, axis=0, mode="nearest") + 0, nrm(Yt.al(n, *Yt.yakin(L)[1:3])), .0015, .0011, YES_G, (v, W), "cizgi")
    for sx in (-1, 1): dik(np.c_[sx * (.088 + .012 * np.sin(np.linspace(0, 3, 40))) * o, ys, np.full(40, .5)], 1); dik(np.c_[np.full(40, sx * .070 * o), ys, np.full(40, -.5)], -1)
    dik(np.c_[np.linspace(-.12, .12, 40) * o, ny - .080 * o - .012 * o * np.cos(np.linspace(-1.5, 1.5, 40)), np.full(40, -.5)], -1); G.hedef.update(biye=2600, cizgi=700); return v, f, W


def yaka(G, v, W):
    """dışa açılan yüksek yaka: önde sivri uçlu, dışı yeşil içi koyu, kenarı gri biyeli"""
    o, T = G.o, G.T; nz, ny = G.j["Neck"][2], G.boyun; na, nr = 130, 11; a = np.radians(np.linspace(42, 318, na)); D = np.stack([np.sin(a), 0 * a, np.cos(a)], 1); on = .5 + .5 * np.cos(a); t = T.Y.isin(np.c_[0 * a, np.full(na, ny), np.full(na, nz)], D, .3)[0]; r0 = gf(np.minimum(np.where(np.isfinite(t), t, .06), .080 * o), 9, mode="nearest"); s = np.linspace(0, 1, nr)
    P = R(0, 0, nz) + D[:, None] * (r0[:, None] + (.0150 + .010 * s + .036 * s ** 1.6 * (.40 + .60 * ss(.2, .8, on))[:, None]) * o)[..., None]; P[..., 1] = ny + (-.022 - .040 * ss(.5, .87, on)[:, None] + s * (.068 + .024 * ss(.5, .87, on)[:, None])) * o; vv, ff, c = ikiyuz(P, np.repeat(D, nr, 0), .0050 * o, YES, SIY_A); Wk = Y.agirlik_kop(T, vv, v, W); T.ekle("yaka", vv, ff, c, Wk)
    L = np.r_[P[0, :-1], P[:, -1], P[-1, -2::-1]]; N = np.r_[np.repeat(D[:1], nr - 1, 0), D, np.repeat(D[-1:], nr - 1, 0)]; biye(G, gf(L, .8, axis=0, mode="nearest"), N, .0034, .0036, GRI, (v, W), "yakab"); G.hedef.update(yaka=1800, yakab=900)


def omuzluk(G, v0, W0):
    """sol omuzu örten geniş parça: yaka dibinden omuz başının dışına taşar, ön ucu göğse iner; üstünde geyik boynuzu"""
    o, T, j = G.o, G.T, G.j; nz, ny = j["Neck"][2], G.boyun
    def sdf(p): d, fi, w = T.Y.isaretli(p, 8); t = T.kol_t(p, "Left")[0]; kw = T.Y.al(T.kolW, fi, w); return d - (.0225 + .020 * ss(.02, .30, t) * ss(.3, .7, kw)) * o
    v, f = K.sdf_ag(sdf, [.0, ny - .24 * o, -.24], [.34, ny + .12 * o, .28], h=.0075, yum=1.6, duz=6); t = T.kol_t(v, "Left")[0]; _, fi, w = T.Y.isaretli(v, 8); kw = T.Y.al(T.kolW, fi, w); x, y, z = v[:, 0] / o, (v[:, 1] - ny) / o, v[:, 2] - nz
    on_ = ss(-.02, .03, z); s = np.minimum(x - (.060 + .010 * on_), (.30 - t) * .25 + .2 * (kw < .3)); s = np.minimum(s, y + (.150 - .45 * np.clip(x - .06, 0, .13)) * on_ + (.115 - .20 * np.clip(x - .06, 0, .13)) * (1 - on_)); s = np.minimum(s, .030 - y); v, f = K.kes(v, f, s); v, f = K.en_buyuk(v, f, en_az=.6); v = K.kenar_duz(v, f, sig=.010); n = K.normaller(v, f)
    W = K.agirlik(v, f, T.Y, T.W, 30); kI = [i for i in G.kolI if "Shoulder" not in T.P.ad[i]]; sh = T.P.ad.index("LeftShoulder"); al = W[:, kI].sum(1) * .35; W[:, kI] *= .65; W[:, sh] += al; V2, F2, src, ast = K.cift_yuz(v, f, .0052 * o, 1.4); T.ekle("omuzluk", V2, F2, np.where((ast > .6)[:, None], SIY, G.boya(v, f, YES * .80, .5, .01)[src]), W[src]); G.hedef["omuzluk"] = 3200
    for l in K.donguler(f):
        if len(l) > 40: biye(G, gf(v[l], 1.5, axis=0, mode="wrap") + n[l] * .0006, n[l], .0040, .0034, GRI, (v, W), kapali=True)
    d = nrm(R(.10, .42, 1.0)[None])[0]; hed = R(.118 * o, ny - .040 * o, nz) + d * .3; q = K.Yuzey(v, f).isin(hed[None], -d[None], .6)[0][0]; e = (G.kv, G.kW, G.Yt); G.kv, G.kW = v, W; G.desen(hed - d * q, .076 * o, boynuz, KEM, ad="desen", yuzey=(v, f), pay=.0028, kal=.0015, bol=3); G.kv, G.kW, G.Yt = e; G.hedef["desen"] = 5200


def kemer(G, v, f, W):
    o, T = G.o, G.T; pv, pf = G.pant[0], G.pant[3].f; ic = [q for q in T.parca if q["ad"].startswith("ic")][0]; YS = [K.Yuzey(v, f), K.Yuzey(pv, pf), K.Yuzey(ic["v"], ic["f"])]; cz = G.j["Hips"][2]; na = 140; a = np.linspace(0, 2 * np.pi, na, endpoint=False); D = np.stack([np.sin(a), 0 * a, np.cos(a)], 1); r = np.zeros(na)
    for y in (-.012, 0, .012):
        for q in YS: t = q.isin(np.c_[0 * a, np.full(na, G.belY + y * o), np.full(na, cz)] + D * .5, -D, .5)[0]; z = np.where(np.isfinite(t), .5 - t, 0); r = np.maximum(r, np.where(z < .26 * o, z, 0))
    r = np.maximum(gf(r, 5, mode="wrap"), r) ; r = gf(r, 2, mode="wrap"); s = np.linspace(-.5, .5, 7); hb = R(0, 0, 0); WH = np.zeros((1, T.W.shape[1])); WH[0, T.P.ad.index("Hips")] = .6; WH[0, T.P.ad.index("Spine")] = .4; w_ = lambda x: np.repeat(WH, len(x), 0)
    aa = np.r_[np.arange(na), 0]; P = R(0, 0, cz) + UP * (G.belY + s * .034 * o)[None, :, None] + D[aa][:, None] * (r[aa][:, None] + (.0062 + .0010 * (1 - (2 * s) ** 2)[None]) * o)[..., None]; vv, ff = Y.levha(P, .0050 * o); T.ekle("kemer", vv, ff, G.boya(vv, ff, HAR, .5, .01), w_(vv)); G.hedef["kemer"] = 1500
    d = D[0]; X_ = nrm(np.cross(UP, d)[None])[0]; m = R(0, G.belY, cz) + d * (r[0] + .0105 * o)                                       # beşgen kemik toka
    K5 = np.array([(-.021, -.024), (.021, -.024), (.017, .014), (0, .025), (-.017, .014)]); V = [m + X_ * x * o * k + UP * y * o * k + d * z * o for z, k in ((-.003, 1.0), (.0030, 1.0), (.0058, .80)) for x, y in K5] + [m + d * .0062 * o, m - d * .003 * o]; F = []
    for r_ in (0, 1):
        for i in range(5): i2 = (i + 1) % 5; F += [[r_ * 5 + i, r_ * 5 + i2, r_ * 5 + 5 + i2], [r_ * 5 + i, r_ * 5 + 5 + i2, r_ * 5 + 5 + i]]
    F += [[10 + i, 10 + (i + 1) % 5, 15] for i in range(5)] + [[(i + 1) % 5, i, 16] for i in range(5)]; V, F = np.array(V), np.array(F); V2 = V[F].reshape(-1, 3); T.ekle("toka", V2, np.arange(len(V2)).reshape(-1, 3), KEM, w_(V2)); G.hedef["toka"] = 200
    i = int(na * 68 / 360); d = nrm((D[i] * [1, 0, 1])[None])[0]; X_ = nrm(np.cross(UP, d)[None])[0]; yy = [q.isin((R(0, G.belY + dy * o, cz) + d * .5)[None], -d[None], .5)[0][0] for q in YS[:2] for dy in (-.03, -.09)]; rr = max([r[i]] + [.5 - q for q in yy if np.isfinite(q)]); m = R(0, G.belY - .060 * o, cz) + d * (rr + .0215 * o)      # deri çanta: gövde, kapak, düğme, iki askı
    WH2 = np.zeros((1, T.W.shape[1])); WH2[0, T.P.ad.index("Hips")] = 1
    def S(c, x, y, z, rd, k, ad="canta"): b = Y.kutu(c, X_, UP, d, x * o, y * o, z * o, rd); T.ekle(ad, b[0], b[1], k, np.repeat(WH2, len(b[0]), 0))
    S(m, .0265, .0460, .0130, .005, DER); S(m + UP * .026 * o + d * .0030 * o, .0285, .0215, .0132, .005, DER * 1.10); S(m + UP * .0050 * o + d * .0165 * o, .0265, .0014, .0010, .0006, DER_G); S(m + UP * .011 * o + d * .0168 * o, .0042, .0042, .0022, .0020, PIR)
    for sx in (-1, 1): S(m + X_ * sx * .0165 * o + UP * .058 * o - d * .0070 * o, .0045, .0240, .0030, .0014, DER_G)
    G.hedef["canta"] = 1400


def plaka(G):
    """sol pazıda içliğin üstünde kavisli boş levha + dört perçin"""
    o, T, j = G.o, G.T, G.j; a, e = j["LeftUpperArm"], j["LeftLowerArm"]; ek = nrm((e - a)[None])[0]; L_ = np.linalg.norm(e - a); d = R(.62, .20, .74); d = nrm((d - ek * (d @ ek))[None])[0]; x = np.cross(ek, d); w0 = Y.agirlik_kop(T, (a + ek * .55 * L_)[None], T.v, T.W)[0]; wf = lambda q: np.repeat(w0[None], len(q), 0); m = T.v[:, 0] > .03; Yt = K.Yuzey(T.v, T.f[m[T.f].all(1)])
    def r_(t, D): z = Yt.isin(a + ek * t * L_ + D * .12, -D, .12)[0]; ok = np.isfinite(z); return gf(np.interp(np.arange(len(D)), np.where(ok)[0], .12 - z[ok]), 2, mode="wrap")
    yon = lambda q: np.cos(q)[:, None] * d + np.sin(q)[:, None] * x; D = yon(np.linspace(0, 2 * np.pi, 61)); t = np.linspace(.50, .72, 6); P = np.stack([a + ek * s * L_ + D * (r_(s, D) + .0105 * o)[:, None] for s in t], 1); vv, ff = Y.levha(P, .0036 * o); T.ekle("pazibant", vv, ff, SIY_G, wf(vv))
    D = yon(np.linspace(-.95, .95, 19)); t = np.linspace(.51, .71, 5); rr = np.mean([r_(s, D).mean() for s in t]) + .0185 * o; P = np.stack([a + ek * s * L_ + D * rr for s in t], 1); vv, ff = Y.levha(P, .0042 * o); T.ekle("levha", vv, ff, MET, wf(vv))
    for i in (1, 17):
        for s in (0, 4): n = D[i]; c = P[i, s] * .84 + P[i, 2] * .16; b = Y.kutu(c + n * .0030 * o, np.cross(ek, n), ek, n, .0024 * o, .0024 * o, .0016 * o, .0010); T.ekle("levha", b[0], b[1], MET * .55, wf(b[0]))
    G.hedef.update(pazibant=400, levha=460)


def eldiven(G):
    """bileği saran parmaksız eldiven, bilekte katlı kenar"""
    o, T, j = G.o, G.T, G.j
    for sd, y_ in Y.YON.items():
        e, h = j[sd + "LowerArm"], j[sd + "Hand"]; ek = nrm((h - e)[None])[0]; q = (T.v - h) @ ek; yer = (T.v[:, 0] * y_ > .1) & (T.kolW > .3); v, f, W, n = K.kes(T.v, T.f, np.where(yer, np.minimum(.080 * o - q, q + .052 * o), -.05), T.W, T.n); v, f, W, n = K.en_buyuk(v, f, W, n); q = (v - h) @ ek; v = v + nrm(n) * ((.0026 + .0030 * ss(-.026, -.036, q / o)) * o)[:, None]; V2, F2, src, ast = K.kenarla(v, f, .0020, .004); T.ekle("eldiven", V2, F2, np.where(((ast > .6) | (np.abs(q[src] / o + .030) < .003))[:, None], SIY_G, SIY_A), W[src])
    G.hedef["eldiven"] = 3600


def ss_tsunokage(G):
    dar.tak(G, pay=(.0070, .0190, .0265, .0225, .0090)); G.alt(SIY, PAN, kol=0, sargi=SARG, pa=.62, bol=.040, yaka=.040); iclik(G); v, f, W = yelek(G); yaka(G, v, W); omuzluk(G, v, W); kemer(G, v, f, W); plaka(G); eldiven(G)


if __name__ == "__main__":
    g = sys.argv[1]; os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); G = Kn("ss_tsunokage", g); ss_tsunokage(G); G.yaz("ss_tsunokage", "ozgun"); print("BITTI", g)
