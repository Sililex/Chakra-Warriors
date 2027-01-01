"""ss_fujikaze: Fujikaze (erkek + kadın) — 2026-12-29, sıfırdan. Kaynak: refs/kiyafet/ai/fed30a05 (kullanıcının ürettirdiği görsel); kendi tasarımımız: köy / klan işareti yok, sırt motifi sekiz mor salkım
  - kül grisi kolsuz antrenman yeleği: dik yaka, çivit biyeli kol evi ve gövde dikişleri; sırtta mor salkım halkası
  - geniş çivit kuşak, sol önde düz metal toka ve iki leylak püskül; dizde toplanan bol çivit pantolon
  - kül rengi baldır sargısı, bileklerde çift koyu bant
python y_ss_fujikaze.py <m|f>"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kanon_k import *
import dar
from scipy.ndimage import gaussian_filter1d as gf

H = K.hexc
KUL, KUL_A, KUL_G = H("A6A9B6"), H("B8BBC6"), H("70727F"); CIV, CIV_A, CIV_G = H("2B2950"), H("3B3868"), H("1A1834"); MOR, LEY = H("574A8C"), H("B79CC6"); SAR = H("BDB5A8"); BIL = H("2B2733"); MET = H("AEB2BA")
TH = np.linspace(0, 2 * np.pi, 8, endpoint=False)


def salkim(u, w):
    """ortada ince halka, çevresinde dışa sarkan sekiz mor salkım: her biri üçten bire incelen taç yaprakları"""
    r = np.hypot(u, w); s = np.abs(r - .27) - .024
    for k in range(8):
        a = np.pi / 8 + k * np.pi / 4; t, d = u * np.cos(a) - w * np.sin(a), u * np.sin(a) + w * np.cos(a)
        for x, y, q in ((-.125, .49, .074), (0, .46, .078), (.125, .49, .074), (-.068, .62, .070), (.068, .62, .070), (0, .74, .064), (0, .85, .046), (0, .935, .028)): s = np.minimum(s, np.hypot(t - x, (d - y) * .92) - q)
    return s


def tel(G, L, N, en, kal, c, W, ad="biye", kapali=False):
    tg = nrm(np.gradient(L, axis=0)); N = nrm(N - tg * (N * tg).sum(1, keepdims=True)); vv, ff, _ = Y.supur(L, N, np.cross(tg, N), np.array([np.c_[np.cos(TH) * en, np.sin(TH) * kal] * G.o] * len(L)), kapali); G.T.ekle(ad, vv, ff, c, Y.agirlik_kop(G.T, vv, *W))


def yelek(G):
    o, T, j = G.o, G.T, G.j; nz, ny = j["Neck"][2], G.boyun; alt = G.belY - .020 * o; B = T.govde_boru(alt - .05, G.belY + .13 * o, lambda y, A: .0085 * o, sark=.05)
    v, f = K.sdf_ag(lambda p: Y.smin(T.Y.isaretli(p, 8)[0] - .0105 * o, T.boru_uzak(p, B), .012), [-.30, alt - .05, -.30], [.30, 1.46 * o, .34], h=.0078, yum=1.4, duz=5)
    v, f = K.kes(v, f, ny + .002 * o - .30 * (v[:, 2] - nz) - v[:, 1]); v, f = K.kes(v, f, v[:, 1] - alt); _, fi, w = T.Y.isaretli(v, 8); kw = K.duzle(np.repeat(T.Y.al(T.kolW, fi, w)[:, None], 3, 1), f, 8)[:, 0]
    v, f = K.kes(v, f, (.30 - kw) * .10); v, f = K.en_buyuk(v, f); v = K.kenar_duz(v, f, sig=.012); n = K.normaller(v, f); by = (v[:, 1] - G.belY) / o; x = v[:, 0] / o
    k = np.sin(by * 74 + 30 * np.abs(x) + 1.4 * np.sin(x * 21)) * ss(.13, .02, by) + .45 * np.sin(by * 34 - 46 * np.abs(x)) * ss(.04, .10, by) * ss(.26, .16, by) * ss(.03, .08, np.abs(x)); v = v + n * (k * .0021 * o)[:, None]
    W = K.agirlik(v, f, T.Y, T.W, 24); q = np.clip(k * .5, -1, 1)[:, None]; c = np.where(q > 0, KUL + (KUL_A - KUL) * q, KUL + (KUL_G - KUL) * -q * .7); V2, F2, src, ast = K.cift_yuz(v, f, .0042 * o, 1.3); T.ekle("yelek", V2, F2, np.where((ast > .6)[:, None], KUL_G, c[src]), W[src]); G.hedef["yelek"] = 5600; G.carp.append((v, f)); G.yuzey(v, f, W); G._kum = (v, f); Yt = K.Yuzey(v, f); n = K.normaller(v, f)
    for l in K.donguler(f):                                                                      # kol evi biyesi
        if len(l) > 30 and abs(v[l][:, 0].mean()) > .06: tel(G, gf(v[l], 1.5, axis=0, mode="wrap") + n[l] * .0008, n[l], .0048, .0040, CIV, (v, W), kapali=True)
    ys = np.linspace(alt + .02 * o, G.belY + .262 * o, 46); h = np.linspace(0, 1, 46)
    for z in (1, -1):                                                                            # önde ve arkada kol evinden bele inen iki dikiş + orta dikiş
        for sx, xx, en, r in ((1, .078 + .030 * h ** 2, .0034, CIV), (-1, .078 + .030 * h ** 2, .0034, CIV), (1, 0 * h, .0014, KUL_G)):
            L = np.c_[sx * xx * o, ys, np.full(46, .5 * z)]; t = Yt.isin(L, np.tile([0, 0, -1.0 * z], (46, 1)), .7)[0]; m = np.isfinite(t) & ((.5 - t) > .01); L[:, 2] -= z * np.where(m, t, 0); L = L[m]
            if z == -1 and r is KUL_G: L = L[L[:, 1] < G.belY + .045 * o]
            if len(L) > 6: N = nrm(Yt.al(Yt.n, *Yt.yakin(L)[1:3])); tel(G, gf(L, 1.2, axis=0, mode="nearest") + N * .0006, N, en, .0026 if en > .002 else .0010, r, (v, W), "cizgi")
    G.hedef.update(biye=900, cizgi=500); return v, f, W


def yaka(G, v, W):
    """boynu saran dik yaka, önde hafif açık, üst kenarı çift dikişli"""
    o, T = G.o, G.T; nz, ny = G.j["Neck"][2], G.boyun; na, nr = 120, 10; a = np.radians(np.linspace(7, 353, na)); D = np.stack([np.sin(a), 0 * a, np.cos(a)], 1); on = .5 + .5 * np.cos(a); t = T.Y.isin(np.c_[0 * a, np.full(na, ny + .012 * o), np.full(na, nz)], D, .3)[0]; r0 = gf(np.minimum(np.where(np.isfinite(t), t, .06), .080 * o), 7, mode="nearest"); s = np.linspace(0, 1, nr)
    P = R(0, 0, nz) + D[:, None] * (r0[:, None] + (.0125 - .001 * s + .0030 * np.sin(s * np.pi)) * o)[..., None]; P[..., 1] = ny + (-.024 - .022 * on[:, None] + s * (.074 + .012 * on[:, None])) * o; vv, ff = Y.levha(P, .0056 * o); T.ekle("yaka", vv, ff, G.boya(vv, ff, KUL, .35, .006), Y.agirlik_kop(T, vv, v, W)); d = (.0028 + .0006) * o
    for k, en, r in ((-1, .0036, CIV), (-4, .0011, KUL_G)): L = P[:, k] + D * (d if k != -1 else 0); tel(G, L, D, en, .0036 if k == -1 else .0010, r, (v, W), "yakab")
    G.hedef.update(yaka=1500, yakab=900)


def kusak(G, v, f, W):
    o, T = G.o, G.T; Yc, Yp = K.Yuzey(v, f), K.Yuzey(G.pant[0], G.pant[3].f); cz = G.j["Hips"][2]; na = 120; a = np.linspace(0, 2 * np.pi, na + 1); D = np.stack([np.sin(a), 0 * a, np.cos(a)], 1); r = np.zeros(na + 1); s = np.linspace(-.5, .5, 9)
    for y in (-.036, -.018, 0, .018, .036):
        for q in (Yc, Yp): t = q.isin(np.c_[0 * a, np.full(na + 1, G.belY + y * o), np.full(na + 1, cz)] + D * .5, -D, .5)[0]; z = np.where(np.isfinite(t), .5 - t, 0); r = np.maximum(r, np.where(z < .26 * o, z, 0))
    r = gf(np.where(r > .05, r, np.median(r))[:-1], 3, mode="wrap"); r = np.r_[r, r[:1]]; Ww = W.copy(); Ww[:, G.kolI] = 0; Ww /= np.maximum(Ww.sum(1, keepdims=True), 1e-6); kat = .0012 * np.sin(s * 22 + 0)[None] + .0009 * np.sin(s * 40 + 3 * np.sin(a * 2)[:, None])
    P = np.stack([R(0, 0, cz) + UP * (G.belY + q * .078 * o) for q in s])[None] + D[:, None] * (r[:, None] + (.0068 + kat) * o)[..., None]; vv, ff = Y.levha(P, .0050 * o); T.ekle("obi", vv, ff, G.boya(vv, ff, CIV_A, .5, .008), Y.agirlik_kop(T, vv, v, Ww)); G.hedef["obi"] = 2600
    i = 9; X_ = nrm(np.cross(UP, D[i])[None])[0]; p = P[i, 4] + D[i] * .0065 * o; w0 = Y.agirlik_kop(T, p[None], v, Ww)[0]
    def S(c, x, y, z, rd, k, ad="toka"): b = Y.kutu(c, X_, UP, D[i], x * o, y * o, z * o, rd); T.ekle(ad, b[0], b[1], k, np.repeat(w0[None], len(b[0]), 0))
    S(p, .040, .025, .0046, .004, MET); S(p + D[i] * .0040 * o, .034, .019, .0016, .002, MET * 1.05)
    for sx in (-1, 1):
        for sy in (-1, 1): S(p + X_ * sx * .0335 * o + UP * sy * .0185 * o + D[i] * .0050 * o, .0028, .0028, .0022, .0012, MET * .62)
    for sx, boy in ((-.014, .128), (.016, .150)):                                               # iki leylak püskül: düğüm + açılan şerit
        c = p + X_ * sx * o - UP * .030 * o + D[i] * .002 * o; nv, nu = 20, 7; q = np.linspace(0, 1, nv); w_ = np.linspace(-1, 1, nu); yy = c[1] - q * boy * o; O = np.c_[0 * q, yy, np.full(nv, cz)]; cx = (c - [0, 0, cz]) * [1, 0, 1]; rc = np.linalg.norm(cx); dn = cx / rc; t = Yp.isin(O + dn * .5, np.tile(-dn, (nv, 1)), .5)[0]; rr = np.maximum(np.where(np.isfinite(t), .5 - t, 0) + .010 * o, rc); rr = gf(np.maximum.accumulate(rr), 2, mode="nearest"); Xs = nrm(np.cross(UP, dn)[None])[0]
        en = (.0050 + .0052 * ss(.18, 1, q)); Q = (O + dn * rr[:, None])[None] + (w_[:, None] * en[None] * o)[..., None] * Xs + ((1 - w_[:, None] ** 2) * .0035 * o * np.ones(nv))[..., None] * dn; vv, ff = Y.levha(Q, .0036 * o); T.ekle("uc", vv, ff, G.boya(vv, ff, LEY, .5, .008), Y.agirlik_kop(T, vv, G.pant[0], G.pant[2]))
        for dy, k_ in ((.004, .0082), (.020, .0066)): b = Y.kutu(c - UP * dy * o + dn * .003 * o, Xs, UP, dn, k_ * o, .0060 * o, .0066 * o, .0050); T.ekle("uc", b[0], b[1], LEY * 1.06, Y.agirlik_kop(T, b[0], G.pant[0], G.pant[2]))
    G.hedef["uc"] = 420


def ten_(G):
    """kolsuz: omuz, kol ve boyun derisi tek parça; yeleğin altında kalan yer içeri çekilir"""
    T, o = G.T, G.o; T.parca[:] = [q for q in T.parca if not q["ad"].startswith("ic")]; t = np.where(T.v[:, 0] > 0, T.kol_t(T.v, "Left")[0], T.kol_t(T.v, "Right")[0]); y = T.v[:, 1]; v, f, W, n = K.kes(T.v, T.f, np.where(T.kolW > .5, (1.99 - t) * .2, np.minimum(G.boyun + .055 - y, y - G.belY - .07 * o)), T.W, T.n); n = nrm(n); T.ekle("ten", v + n * (.0004 - .0050 * ss(.115 * o, .095 * o, np.abs(v[:, 0])) * ss(G.boyun + .030 * o, G.boyun + .005 * o, v[:, 1]))[:, None], f, TEN, W, n)


def ss_fujikaze(G):
    o = G.o; dar.tak(G, pay=(.0070, .0210, .0290, .0255, .0095)); G.alt(TEN, CIV, kol=0, sargi=SAR, pa=.70, bol=.046, yaka=.004); ten_(G); v, f, W = yelek(G); yaka(G, v, W); kusak(G, v, f, W); G.yuzey(v, f, W)
    c = K.Yuzey(v, f).isin(R(0, G.belY + .168 * o, -.5)[None], R(0, 0, 1.0)[None], .7)[0][0]; G.desen(R(0, G.belY + .168 * o, -.5 + c), .104 * o, salkim, MOR, ad="desen", yuzey=(v, f), pay=.0024, kal=.0012); G.hedef["desen"] = 9000
    for t0, t1 in ((1.80, 1.865), (1.885, 1.955)): G.kolluk(BIL, t0, t1, (), pay=.0062)


if __name__ == "__main__":
    g = sys.argv[1]; os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); G = Kn("ss_fujikaze", g); ss_fujikaze(G); G.yaz("ss_fujikaze", "ozgun"); print("BITTI", g)
