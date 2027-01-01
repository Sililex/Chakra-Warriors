"""ss_raitei: Raitei (erkek + kadın) — 2026-12-29, sıfırdan. Kaynak: refs/kiyafet/ai/yildirim_omuz.png (kullanıcının ürettirdiği özgün tasarım)
  - sağ omuzda üç katlı, uçları yıldırım gibi dişli kemik rengi omuzluk; göğüsten sol yana zikzak inen kalın kuşak, kenarı bakır; birleşimde kendi bakır düğmemiz
  - fitilli koyu mavi atlet, çıplak kollar; sağ kolda üç kalın bakır halkalı siyah kolluk; geniş siyah bel sargısı + sarı düğüm
  - dizde toplanan bol gri pantolon, siyah tozluk üstünde yıldırım parçası
python y_ss_raitei.py <m|f>"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kanon_k import *
import dar
from scipy.ndimage import gaussian_filter1d

H = K.hexc
MAV, MAV_G = H("1F3D59"), H("122436"); KEM, KEM_G = H("DDD3BE"), H("A79B84"); BAK, BAK_A = H("A8683C"), H("C98A56"); SIY, SIY_A = H("1E1E23"), H("34343C"); GRI = H("464B5C"); SAR = H("D2A32C")


def cokgen(N):
    """köşe listesinden işaretli uzaklık (içi eksi)"""
    N = np.asarray(N, float)
    def g(u, w):
        p = np.c_[u, w]; d = np.full(len(p), 9.0); ic = np.zeros(len(p), bool)
        for a, b in zip(N, np.roll(N, -1, 0)):
            e = b - a; q = p - a; t = np.clip(q @ e / (e @ e), 0, 1); d = np.minimum(d, np.linalg.norm(q - t[:, None] * e, axis=1)); k = (a[1] > p[:, 1]) != (b[1] > p[:, 1]); ic ^= k & (p[:, 0] < e[0] * (p[:, 1] - a[1]) / (e[1] if abs(e[1]) > 1e-9 else 1e-9) + a[0])
        return np.where(ic, -d, d)
    return g


def atlet(G):
    """fitilli atlet: fitiller gerçek kabartma"""
    o, T, j = G.o, G.T, G.j; nz, ny = j["Neck"][2], G.boyun; alt = G.belY - .06 * o; B = T.govde_boru(alt - .05, G.belY + .16 * o, lambda y, A: .007 * o, sark=.05); v, f = K.sdf_ag(lambda p: Y.smin(T.Y.isaretli(p, 8)[0] - .0085 * o, T.boru_uzak(p, B), .010), [-.30, alt - .05, -.30], [.30, 1.46 * o, .34], h=.0065, yum=1.2, duz=4); G._ham = (v.copy(), f.copy()); v, f = K.kes(v, f, v[:, 1] - alt)
    v, f = K.kes(v, f, ny + .006 * o - (.030 + .070 * ss(nz - .03, nz + .05, v[:, 2])) * o * np.exp(-(v[:, 0] / (.062 * o)) ** 4) - v[:, 1])
    _, fi, w = T.Y.isaretli(v, 8); v, f = K.kes(v, f, .30 - T.Y.al(T.kolW, fi, w))                    # kollar bütünüyle dışarıda, askı kalır
    v, f = K.en_buyuk(v, f); v = K.kenar_duz(v, f, sig=.009); n = K.normaller(v, f); fit = np.sin(np.arctan2(v[:, 0], (v[:, 2] - nz + .02) * 1.25) * 46); v = v + n * (.0011 * o * fit)[:, None]; W = K.agirlik(v, f, T.Y, T.W, 22); V2, F2, src, ast = K.cift_yuz(v, f, .0036 * o, 1.3); c = MAV + (MAV_G - MAV) * np.clip(.5 - .9 * fit, 0, 1)[:, None]
    G.T.ekle("atlet", V2, F2, np.where((ast > .6)[:, None], MAV_G, c[src]), W[src]); G.hedef["atlet"] = 13000; G.carp.append((v, f)); G.yuzey(v, f, W); G._kum = (v, f); return v, f, W


def yuzey_kes(G, ad, v, f, W, sinir, pay, kal, renk, kenar=.0085):
    """gövde yüzeyinden sınırla kesilen kalın parça + çevresinde bakır kenar"""
    o = G.o; n = K.normaller(v, f)
    for i in range(3): n = nrm(n + K.komsu_ort(n, f)) if hasattr(K, "komsu_ort") else n
    q = v + n * pay
    for _ in range(2): q, f = K.bol(q, f)
    k = kenar * o; n_ = K.normaller(q, f)
    for sn, c_, ek in ((lambda x: sinir(x) + k * .90, renk, 0), (lambda x: np.maximum(sinir(x), -(sinir(x) + k)), BAK, .0022 * o)):      # iç kumaş + ayrı bakır kenar
        vv, ff = K.kes(q + n_ * ek, f, -sn(q)); vv, ff = K.en_buyuk(vv, ff); vv = K.kenar_duz(vv, ff, sig=.0035); V2, F2, src, ast = K.cift_yuz(vv, ff, kal + ek * 2, 1.0); G.T.ekle(ad if ek == 0 else ad + "_kenar", V2, F2, np.where((ast > .6)[:, None], KEM_G * .8, c_), Y.agirlik_kop(G.T, V2, G.T.v, G.T.W))
    return vv, ff


def kusak(G, v, f, W):
    """sağ omuzdan sol yana inen yıldırım kuşak (önde zikzak, arkada düz çapraz)"""
    o, nz, ny = G.o, G.j["Neck"][2], G.boyun; on = cokgen([(-.150, .06), (-.050, .06), (-.036, -.085), (-.062, -.155), (.060, -.205), (.200, -.262), (.200, -.350), (.072, -.292), (.066, -.262), (-.128, -.205), (-.082, -.100), (-.140, -.045)]); ar = cokgen([(-.155, .06), (-.050, .06), (.200, -.262), (.200, -.350), (-.155, -.060)])
    s = lambda p: np.where(p[:, 2] > nz - .012, on(p[:, 0] / o, (p[:, 1] - ny) / o), ar(p[:, 0] / o, (p[:, 1] - ny) / o)) * o; s = (lambda s0: lambda p: np.maximum(s0(p), G.belY + .034 * o - p[:, 1]))(s)
    vh, fh = G._ham; m = (np.abs(vh[:, 0]) < .23 * o) & (vh[:, 1] > G.belY - .05 * o) & ~((vh[:, 1] > ny - .030 * o) & (vh[:, 2] > nz + .055 * o)); fh = fh[m[fh].all(1)]; u_, i_ = np.unique(fh, return_inverse=True); yuzey_kes(G, "kusak", vh[u_], i_.reshape(-1, 3), None, s, .0070 * o, .0060 * o, KEM); G.hedef.update(kusak=5000, kusak_kenar=5000)


def omuzluk(G, W, v):
    """üç kat plaka; dış uçları yıldırım gibi basamaklı, kollara doğru kalkık"""
    o, T, j = G.o, G.T, G.j; a, e = j["RightUpperArm"], j["RightLowerArm"]; ek = nrm((e - a)[None])[0]; L = np.linalg.norm(e - a); d = nrm((UP - ek * (UP @ ek) - R(.20, 0, 0) + ek * (ek[0] * .20))[None])[0]; X_ = np.cross(ek, d); na, nr = 97, 26; A = np.radians(np.linspace(-92, 92, na)); D = np.cos(A)[:, None] * d + np.sin(A)[:, None] * X_; w0 = Y.agirlik_kop(T, (a - ek * .02 * o + d * .04 * o)[None], v, W)[0] * .55 + Y.agirlik_kop(T, (a + ek * .35 * L)[None], T.v, T.W)[0] * .45
    x = np.linspace(-1, 1, na); dis = np.interp(x, [-1, -.56, -.50, -.02, .06, .50, .58, 1], [.00, .36, .08, .56, .12, .40, .06, .00])
    for i, (t0, t1, k0, k1) in enumerate(((.24, .44, .056, .080), (.02, .24, .060, .092), (-.26, .04, .050, .104))):
        S = np.linspace(0, 1, nr); u = t0 + (t1 - t0 + dis[:, None] * (.85 + .15 * i)) * S; r = (k0 + (k1 - k0) * S ** 1.5)[None] * np.ones((na, 1)) * o + (.012 * i) * o; r = r * (1 + .10 * np.cos(A)[:, None] * S); P = a + ek * (u * L)[..., None] + D[:, None] * r[..., None]
        m = na * nr; vv, ff = Y.levha(P, .0070 * o); Dn = np.repeat(D, nr, 0); dd = ((vv[:m] - vv[m:2 * m]) * Dn).sum() > 0; ken = (S[None] > .90) | (np.abs(x)[:, None] > .955) | ((np.abs(np.gradient(dis))[:, None] > .035) & (S[None] > .72)); C = np.where(ken[..., None], BAK, KEM + (KEM_G - KEM) * (.30 * (1 - S))[None, :, None]).reshape(-1, 3); I = np.tile(KEM_G * .75, (m, 1)); G.T.ekle("omuzluk", vv, ff, np.r_[C if dd else I, I if dd else C, np.tile(BAK, (len(vv) - 2 * m, 1))], np.repeat(w0[None], len(vv), 0))
    G.hedef["omuzluk"] = 5400


def dugme(G, v, f, W):
    """omuzluk ile kuşağın birleştiği bakır düğme; üstünde kendi işaretimiz: üç çatallı kıvılcım"""
    o = G.o; Yt = G.T.Y; p0 = R(-.092 * o, G.boyun - .045 * o, .5); t = Yt.isin(p0[None], np.array([[0, 0, -1.0]]), .8)[0][0]; p = p0 - R(0, 0, t); c, fi, w, _ = Yt.yakin(p[None]); N = nrm(Yt.al(G.T.n, fi, w))[0]; X_ = nrm(np.cross(UP, N)[None])[0]; U_ = np.cross(N, X_); w0 = Y.agirlik_kop(G.T, p[None], v, W)[0]; q = np.linspace(0, 2 * np.pi, 28, endpoint=False); c = c[0] + N * .026 * o
    for r, h, c_ in ((.032, .0050, BAK), (.0255, .0068, BAK * .72)): P = np.stack([c + (np.cos(q)[:, None] * X_ + np.sin(q)[:, None] * U_) * r * o * s + N * h * o * (1 if s < 1 else .2) for s in (1.0, .96, .5, .02)], 1); P = np.concatenate([P, P[:1]]); vv, ff = Y.levha(P, .003 * o); G.T.ekle("dugme", vv, ff, c_, np.repeat(w0[None], len(vv), 0))
    for a in range(0, 360, 60):                                                                      # kıvılcım: uzun-kısa altı ışın
        d = np.cos(np.radians(a + 90)) * X_ + np.sin(np.radians(a + 90)) * U_; l = .0085 if a % 120 == 0 else .0050; b = Y.kutu(c + (d * (.005 + l) + N * .0088) * o, d, np.cross(N, d), N, l * o, .0019 * o, .0016 * o, .0008); G.T.ekle("dugme", b[0], b[1], BAK_A * 1.15, np.repeat(w0[None], len(b[0]), 0))
    G.hedef["dugme"] = 1500


def bel(G, v, f, W):
    o = G.o; G.yuzey(v, f, W)
    for i, (dy, h) in enumerate(((-.034, .030), (-.012, .030), (.012, .030))): G.halka("obi", G.belY + dy * o, h, (.0068 + .0012 * (i % 2)) * o, SIY_A if i == 1 else SIY)
    Yt = K.Yuzey(v, f); p0 = R(.018 * o, G.belY - .010 * o, .5); t = Yt.isin(p0[None], np.array([[0, 0, -1.0]]), .8)[0][0]; p = p0 - R(0, 0, t - .011 * o); w0 = Y.agirlik_kop(G.T, p[None], v, W)[0]
    for k in range(9): b = Y.kutu(p + UP * (k - 4) * .0092 * o, X1, UP, R(0, 0, 1), .0125 * o, .0052 * o, .0055 * o, .0030); G.T.ekle("dugum", b[0], b[1], SAR * (1 if k % 2 else .86), np.repeat(w0[None], len(b[0]), 0))
    G.hedef.update(obi=700, dugum=900)


def tozluk(G):
    """siyah tozluğun önünde yıldırım parçası"""
    o, T = G.o, G.T; z = cokgen([(.05, 1.0), (.42, 1.0), (.36, .30), (.16, .30), (.12, -.25), (-.08, -.25), (-.12, -1.0), (-.36, -1.0), (-.30, -.05), (-.10, -.05), (-.06, .45), (.10, .45)]); e = G.kv, G.kW, G.Yt; G.kv, G.kW = T.v, T.W; y0, y1 = G.ay + .06 * o, G.ay + .74 * (G.diz - G.ay)
    for y_ in (1, -1): m = (T.v[:, 0] * y_ > 0) & (np.abs(T.v[:, 1] - (y0 + y1) / 2) < .03 * o) & (T.kolW < .3); r = T.v[m]; G.desen(R(r[:, 0].mean() + .010 * y_ * o, (y0 + y1) / 2, r[:, 2].max()), (y1 - y0) / o * .5, z, KEM, ad="desen", yuzey=(T.v, T.f), pay=.0135, kal=.0040, bol=2, ayna=y_ < 0)
    G.kv, G.kW, G.Yt = e; G.hedef["desen"] = 1400


def ten(G):
    T, o = G.T, G.o; T.parca[:] = [q for q in T.parca if not q["ad"].startswith("ic")]; t = np.where(T.v[:, 0] > 0, T.kol_t(T.v, "Left")[0], T.kol_t(T.v, "Right")[0]); y = T.v[:, 1]; v, f, W, n = K.kes(T.v, T.f, np.where(T.kolW > .5, (1.99 - t) * .2, np.minimum(G.boyun + .055 - y, y - G.belY - .06 * o)), T.W, T.n); T.ekle("ten", v + nrm(n) * .0004, f, TEN, W, nrm(n))


def ss_raitei(G):
    dar.tak(G, pay=(.0070, .0170, .0230, .0210, .0085)); G.alt(TEN, GRI, kol=0, sargi=SIY, pa=.80, bol=.036, yaka=.004); tozluk(G); ten(G); G.kolluk(SIY, 1.17, 1.97, (), ("Right",), pay=.0080); [G.kolluk(BAK_A, t, t + .11, (), ("Right",), pay=.0150) for t in (1.22, 1.52, 1.82)]; v, f, W = atlet(G); kusak(G, v, f, W); bel(G, v, f, W); omuzluk(G, W, v); dugme(G, v, f, W)


if __name__ == "__main__":
    g = sys.argv[1]; os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); G = Kn("ss_raitei", g); ss_raitei(G); G.yaz("ss_raitei", "ozgun"); print("BITTI", g)
