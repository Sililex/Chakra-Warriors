"""ss_aiiro_kunoichi: Aiiro Kunoichi (yalnız kadın) — 2026-12-29, sıfırdan, kendi tasarımımız
  - çivit mavisi, boyna kadar çıkan çapraz kapanışlı kolsuz kısa üst (hardal şerit), sırt ve omuz açık; göğüs altında kuşak
  - yanda düğümlü, iki ucu sarkan hardal kuşak; sol önü yırtmaçlı kısa etek, hilal işareti; altında koyu şort
  - dirsekte bol kumaş + ön kolda file + bileklik, sağ uylukta sargı ve çanta, dize çıkan siyah çizme
python y_ss_aiiro_kunoichi.py f"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kanon_k import *
import dar
from scipy.ndimage import gaussian_filter1d
from scipy.interpolate import PchipInterpolator

H = K.hexc
KIR, KIR_A, KIR_G = H("24365C"), H("314776"), H("141F38"); PEM, PEM_G = H("B8924A"), H("7C5F2C"); LEY, LEY_A, LEY_G = H("66748C"), H("7C8AA2"), H("414C61")
SIY, SIY_A = H("242428"), H("3C3C42"); BEYAZ = H("E6E4E1"); FILE_ = H("3A343B"); GRI = H("9B8F96"); METAL_ = H("A4A7AE"); ICK = H("151A26")


def ton(h, orta, acik, golge):
    h = np.clip(h, -1, 1)[:, None]; return np.where(h > 0, orta + (acik - orta) * h, orta + (golge - orta) * -h)


def cokgen(noktalar):
    """çokgenlerin işaretli uzaklığı (içi < 0)"""
    L = [np.asarray(p, float) for p in noktalar]
    def f(u, w):
        u, w = np.asarray(u, float), np.asarray(w, float); sonuc = np.full(u.shape, 9.0)
        for P in L:
            d = np.full(u.shape, 9.0); ic = np.zeros(u.shape, bool)
            for a, b in zip(P, np.roll(P, -1, 0)):
                e = b - a; t = np.clip(((u - a[0]) * e[0] + (w - a[1]) * e[1]) / (e @ e), 0, 1); d = np.minimum(d, np.hypot(u - a[0] - t * e[0], w - a[1] - t * e[1]))
                if a[1] != b[1]: ic ^= ((a[1] > w) != (b[1] > w)) & (u < (b[0] - a[0]) * (w - a[1]) / (b[1] - a[1]) + a[0])
            sonuc = np.minimum(sonuc, np.where(ic, -d, d))
        return sonuc
    return f


_a = np.radians(np.linspace(-125, 125, 26)); HILAL = cokgen([np.r_[np.c_[-.9 * np.cos(_a), .9 * np.sin(_a)], np.c_[.30 - .72 * np.cos(_a[::-1]), .72 * np.sin(_a[::-1])]]])


def ten(G):
    """açıkta kalan bütün ten tek parça: boyun, omuz, kol, karın, bacak"""
    T, o = G.T, G.o; t = np.where(T.v[:, 0] > 0, T.kol_t(T.v, "Left")[0], T.kol_t(T.v, "Right")[0]); y = T.v[:, 1]
    v, f, W, n = K.kes(T.v, T.f, np.where(T.kolW > .5, (1.99 - t) * .2, np.minimum(np.minimum(G.boyun + .055 - y, y - G.ay - .02 * o), np.maximum(y - G.j["Hips"][1] - .02 * o, G.kalca - .092 * o - y))), T.W, T.n); T.ekle("ten", v + nrm(n) * .0004, f, TEN, W, nrm(n))


def kabuk(G, ad, s_, pay, renk, hd, kal=.0030, duz=8, kivrim=None, koyu=None):
    """bedenden kesilip şişirilen dar parça (kol, bacak): pay köşe başına dışarı uzaklık"""
    T, o = G.T, G.o; v, f, W, n, p = K.kes(T.v, T.f, s_, T.W, T.n, np.broadcast_to(np.asarray(pay, float), (len(T.v),))[:, None].copy()); v = K.duzle(v + nrm(n) * p * o, f, duz); v = K.kenar_duz(v, f, sig=.005); n = K.normaller(v, f)
    k = np.zeros(len(v)) if kivrim is None else kivrim(v); v = v + n * (k * .0024 * o)[:, None]; V2, F2, src, ast = K.kenarla(v, f, kal, .012, adim=3)
    T.ekle(ad, V2, F2, np.where((ast > .6)[:, None], renk * .62 if koyu is None else koyu, ton(k * .4, renk, renk * 1.12, renk * .72)[src]), W[src]); G.hedef[ad] = hd; return v, f, W


def sert(G, ad, b, c, w0): G.T.ekle(ad, b[0], b[1], c, np.repeat(w0[None], len(b[0]), 0))


def ust(G):
    o, T, j = G.o, G.T, G.j; ny, nz = j["Neck"][1], j["Neck"][2]; alt = ny - .262 * o
    def alan(p): return T.Y.isaretli(p, 8)[0] - .0068 * o
    v, f = K.sdf_ag(alan, [-.24, alt - .03, -.2], [.24, ny + .01, .25], h=.0075, yum=1.8, duz=6); ax = lambda v: np.abs(v[:, 0]) / o
    on = lambda v: ss(nz - .01, nz + .04, v[:, 2]); tepe = lambda v: ny + o * (on(v) * np.maximum(-.004 - 1.9 * np.maximum(ax(v) - .045, 0), -.118) - .124 * (1 - on(v)))
    v, f = K.kes(v, f, tepe(v) - v[:, 1]); v, f = K.kes(v, f, v[:, 1] - alt)
    for sd, y_ in Y.YON.items(): t, d = T.kol_t(v, sd); v, f = K.kes(v, f, np.where(v[:, 0] * y_ > .08, .118 * o - v[:, 0] * y_ + .35 * np.maximum(ny - .13 * o - v[:, 1], 0), .05))
    v, f = K.en_buyuk(v, f); v = K.kenar_duz(v, f, sig=.006); n = K.normaller(v, f); k = np.sin((v[:, 1] - alt) / o * 95 + 16 * v[:, 0] / o) * ss(alt + .075 * o, alt + .035 * o, v[:, 1]); v = v + n * (k * .0014 * o)[:, None]
    W = K.agirlik(v, f, T.Y, T.W, 14); V2, F2, src, ast = K.kenarla(v, f, .0036, .012); c = ton(k * .4, KIR, KIR_A, KIR_G); G.T.ekle("ust", V2, F2, np.where((ast > .6)[:, None], KIR_G, c[src]), W[src]); G.hedef["ust"] = 3000; G.carp.append((v, f)); G.yuzey(v, f, W); G._kum = (v, f)
    Yq = K.Yuzey(v, f)                                                                      # çapraz kapanış: sağ boyundan sol koltuk altına hardal şerit
    for q in Y.kesit(v, f, v[:, 1] - (ny - .035 * o - 1.05 * (v[:, 0] + .035 * o))):
        q = np.asarray(q[0]); on_ = q[:, 2] > nz + .022
        if on_.any() and not on_.all(): k = int(np.flatnonzero(~on_)[0]); q = np.roll(q, -k, 0); on_ = np.roll(on_, -k)
        q = q[on_]                                                                          # yalnız ön yüz
        if len(q) > 14: G.giy("dikis", *Y.serit(Yq, q, .0110 * o, .0034, False, yum=1.5)[:2], PEM)
    P, N = G.halka("kusak", alt + .008 * o, .032, .0062, PEM); G.halka("kusak", alt + .021 * o, .0030, .0074, PEM_G); G.halka("kusak", alt - .005 * o, .0030, .0074, PEM_G); p, X_, Z_ = G._yer(P, N, 0); W0 = Y.agirlik_kop(T, p[None], v, W)[0]
    G.hedef.update(kusak=600, dikis=300)
    e = G.kv, G.kW; G.kv, G.kW = T.v, T.W                                                       # boyun askıları: üstten ense ortasına
    for y_ in (1, -1):
        Q = np.array([[.050, -.040, .3], [.052, -.026, .3], [.053, -.014, .2], [.052, -.008, .06], [.044, .010, -.03], [.024, .012, -.2], [0, .010, -.3]]) * o; Q[:, 0] *= y_; Q = Q + [0, ny, nz]
        Q2 = np.stack([np.interp(np.linspace(0, 6, 60), np.arange(7), gaussian_filter1d(Q[:, c], .4, mode="nearest")) for c in range(3)], 1); O = np.array([0, 0, nz]) + Q2 * [0, 1, 0]; d = nrm((Q2 - O) * [1, 0, 1])
        P = T.Y.yakin(np.where((np.arange(60) < 32)[:, None], np.c_[Q2[:, 0], Q2[:, 1], T_z(T, Q2, nz)], O + d * .055 * o))[0]; k = np.r_[np.arange(0, 20), np.arange(42, 60)]                   # omuz kıvrımı iki yandan yumuşak birleşir
        P = np.stack([PchipInterpolator(k, P[k, c])(np.arange(60)) for c in range(3)], 1)
        for _ in range(3): P = gaussian_filter1d(T.Y.yakin(P)[0], 2.5, axis=0, mode="nearest")
        G.giy("aski", *Y.serit(T.Y, P, .0250 * o, .0052, False, yum=2.0)[:2], PEM)
    G.kv, G.kW = e; G.hedef["aski"] = 500


def T_z(T, Q, nz):
    """önden arkaya ışın: o x, y'de bedenin ön yüzü"""
    t = T.Y.isin(np.c_[Q[:, 0], Q[:, 1], np.full(len(Q), .5)], np.tile([0, 0, -1.0], (len(Q), 1)), .6)[0]; z = .5 - t; k = np.isfinite(z); return np.interp(np.arange(len(Q)), np.flatnonzero(k), z[k])


def etek(G):
    o, T, j = G.o, G.T, G.j; hy, hz = j["Hips"][1], j["Hips"][2]; ust_, alt = hy + .052 * o, hy - .172 * o; na, nr = 150, 34; s = np.linspace(0, 1, nr); ys = ust_ + (alt - ust_) * s; yir = np.radians(38.0); T.kolW
    m = T.kolW[T.f].max(1) < .3; Yb = K.Yuzey(T.v, T.f[m]); A = np.linspace(-np.pi, np.pi, 180, endpoint=False); D = np.stack([np.sin(A), 0 * A, np.cos(A)], 1); r = np.zeros((180, nr))
    for k, y in enumerate(ys): t = Yb.isin(D * .45 + [0, y, hz], -D, .45)[0]; q = .45 - t; ok = np.isfinite(q); r[:, k] = np.interp(np.arange(180), np.flatnonzero(ok), q[ok], period=180)
    r = np.maximum.accumulate(r, 1); r = np.maximum(r, gaussian_filter1d(r, 7, axis=0, mode="wrap")); r = gaussian_filter1d(r, 3.0, axis=0, mode="wrap"); r = gaussian_filter1d(r, 2.0, axis=1, mode="nearest")
    dk = .012 + .17 * np.clip((s - .12) / .88, 0, 1) ** 1.1; u = np.linspace(0, 1, na); a = yir + dk[None] + u[:, None] * (2 * np.pi - 2 * dk[None])                                      # yırtmaç aşağı açılır
    rr = np.stack([np.interp((a[:, k] + np.pi) % (2 * np.pi) - np.pi, A, r[:, k], period=2 * np.pi) for k in range(nr)], 1); kv = np.sin(a * 9 + 1.2 * np.sin(a * 2)); rr = rr + (.0095 + .030 * s ** 1.2 + .0050 * kv * s ** 1.4) * o
    a, rr, kv = a[::-1], rr[::-1], kv[::-1]                                                    # levhanın kalınlığı içe doğru (desen ve pervaz dış yüze)
    P = np.stack([np.sin(a) * rr, np.tile(ys, (na, 1)), np.cos(a) * rr + hz], 2); vv, ff = Y.levha(P, .0045 * o); 
    W = K.agirlik(vv, ff, T.Y, T.W, 60); W[:, G.kolI] = 0; W /= W.sum(1, keepdims=True); Hh = np.zeros_like(W); Hh[:, T.P.i("Hips")] = 1; W = .62 * W + .38 * Hh; T.ekle("etek", vv, ff, G.boya(vv, ff, KIR, .55, .012), W); G.hedef["etek"] = 4200; e = G.kv, G.kW, G.Yt; G.kv, G.kW = vv, W; WE = W
    gf = K.izgara_yuz(na, nr); gv = P.reshape(-1, 3); Yg = K.Yuzey(gv, gf)
    if (nrm(Yg.n)[:, [0, 2]] * nrm(gv - [0, 0, hz])[:, [0, 2]]).sum() < 0: gf = gf[:, ::-1]; Yg = K.Yuzey(gv, gf)
    for i in (4, na - 5): G.giy("pervaz", *Y.serit(Yg, P[i], .0070 * o, .0042, False, yum=1.0)[:2], PEM)
    G.giy("pervaz", *Y.serit(Yg, P[3:-3, nr - 2], .0040 * o, .0022, False, yum=1.0)[:2], KIR_G); G.hedef["pervaz"] = 700
    k = int(nr * .56); i = int(np.argmin(np.abs((a[:, k] + np.pi) % (2 * np.pi) - np.pi - np.radians(-34)))); G.desen(P[i, k], .052, HILAL, PEM, ad="desen", yuzey=(gv, gf), pay=.0030, aci=-12)
    G.yuzey(gv, gf, WE[:len(gv)]); P2, N2 = G.halka("kemer", ust_ - .012 * o, .046, .0075, PEM)                                  # kalça kemeri, tokası sağ önde
    for dy in (.016, -.016): G.halka("kemer", ust_ + (dy - .012) * o, .0030, .0088, PEM_G)
    p, X_, Z_ = G._yer(P2, N2, -62); W0 = Y.agirlik_kop(T, p[None], G.kv, G.kW)[0]; sert(G, "toka", Y.kutu(p + Z_ * .013 * o, X_, UP, Z_, .0170 * o, .0230 * o, .0090 * o, .0070), PEM, W0)   # yanda düğüm, iki ucu sarkar
    for g_, son in ((-55, 25), (-69, 21)): i = int(np.argmin(np.abs((a[:, 6] + np.pi) % (2 * np.pi) - np.pi - np.radians(g_)))); G.giy("pervaz", *Y.serit(Yg, P[i, 5:son], .0200 * o, .0050, False, yum=1.0)[:2], PEM)
    G.kv, G.kW, G.Yt = e; G.hedef.update(kemer=600)


def kollar(G):
    o, T, j = G.o, G.T, G.j
    for sd, y_ in Y.YON.items():
        t = T.kol_t(T.v, sd)[0]; kol = (T.v[:, 0] * y_ > .08) & (T.kolW > .5); ar = lambda a, b: np.where(kol, np.minimum(t - a, b - t) * .24 * o, -1)
        fv, ff, fW = kabuk(G, "filealt", ar(1.16, 1.86), .0022, GRI, 700, kal=.0015, duz=3); a, b = j[sd + "LowerArm"], j[sd + "Hand"]; ek = nrm((b - a)[None])[0]; X_ = nrm(np.cross(ek, R(0, .3, 1))[None])[0]; Z2 = np.cross(ek, X_)
        iv, jf = fv, ff
        for _ in range(3): iv, jf = K.bol(iv, jf)[:2]                                    # sık ağda çizilir: seyrek üçgende ip kırılıyordu
        uo = (iv - a) @ ek; kb = np.linspace(uo.min(), uo.max(), 9); m_ = np.array([iv[np.abs(uo - x) < .012 * o].mean(0) for x in kb]); eksen = np.stack([np.interp(uo, kb, gaussian_filter1d(m_[:, c], 1.0, mode="nearest")) for c in range(3)], 1)   # açı kolun gerçek ortasından
        q = iv - a; aci = np.arctan2((iv - eksen) @ Z2, (iv - eksen) @ X_); u = q @ ek / o; e = G.kv, G.kW; G.kv, G.kW = fv, fW; Yf = K.Yuzey(fv, ff)                                  # file: iki yöne dönen eşit aralıklı ipler
        for sg in (1, -1):
            for L in Y.kesit(iv, jf, np.sin(5 * aci + sg * 118 * u)):
                if len(L[0]) > 6: G.giy("file", *Y.serit(Yf, L[0], .0021 * o, .0013, False, yum=1.6)[:2], FILE_)
        G.kv, G.kW = e; G.hedef["file"] = 260
        kabuk(G, "dirsek", ar(.70, 1.30), .0065 + .0150 * np.exp(-((t - 1.06) / .17) ** 2), LEY, 1300, duz=6, kivrim=lambda v: 1.5 * np.sin(T.kol_t(v, sd)[0] * 30 + 30 * v[:, 2] / o) * ss(.72, .85, T.kol_t(v, sd)[0]) * ss(1.30, 1.18, T.kol_t(v, sd)[0]))
        kabuk(G, "bilek", ar(1.80, 1.95), .0060, LEY_G, 420, duz=4)


def bacaklar(G):
    o, T, j = G.o, G.T, G.j; y = T.v[:, 1]; bac = T.kolW < .05; y1 = G.diz - .030 * o
    kabuk(G, "cizme", np.where(bac, np.minimum(y - G.ay + .004 * o, y1 - y), -1), .0062 + .0020 * ss(y1 - .03 * o, y1, y), SIY, 2600, kal=.0045, duz=6, kivrim=lambda v: np.sin(v[:, 1] / o * 120 + 20 * v[:, 0] / o) * ss(G.ay + .10 * o, G.ay + .03 * o, v[:, 1]))
    e = G.kv, G.kW; G.kv, G.kW = T.v, T.W; m = T.kolW[T.f].max(1) < .3; a, b = j["RightUpperLeg"], j["RightLowerLeg"]; ek = nrm((b - a)[None])[0]; m &= (T.v[T.f][:, :, 0] < 0).all(1); Yb = K.Yuzey(T.v, T.f[m])
    for i, t in enumerate((.385, .425, .465, .505)): vv, ff, _, P, N = Y.halka(T, Yb, a + (b - a) * t, ek, .0195 * o, .0034 + .0007 * (i % 2), na=60, egim=(.05 * (-1) ** i, .06), ic=.002); G.giy("bant", vv, ff, BEYAZ * (1 - .04 * (i % 2)))
    k = int(np.argmin(P[:, 0] + .3 * np.abs(P[:, 2]))); Z_ = nrm((N[k] * [1, 0, 1])[None])[0]; Up = -ek; X_ = nrm(np.cross(Up, Z_)[None])[0]; p = P[k] + Z_ * .0150 * o + Up * .034 * o; w0 = Y.agirlik_kop(T, P[k][None], T.v, T.W)[0]
    sert(G, "canta", Y.kutu(p, X_, Up, Z_, .0220 * o, .0440 * o, .0105 * o, .0040), SIY, w0); sert(G, "canta", Y.kutu(p + Up * .024 * o + Z_ * .0032 * o, X_, Up, Z_, .0232 * o, .0190 * o, .0100 * o, .0035), SIY_A, w0); G.kv, G.kW = e


def ss_aiiro_kunoichi(G):
    o = G.o; ten(G); dar.dar_pantolon(G, ICK, G.kalca - .105 * o, 0.0, False, False, (.0035, .0035, .0035, .0035, .0040)); G.carp.clear(); ust(G); etek(G); kollar(G); bacaklar(G)


if __name__ == "__main__":
    g = sys.argv[1]; os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); G = Kn("ss_aiiro_kunoichi", g); ss_aiiro_kunoichi(G); G.yaz("ss_aiiro_kunoichi", "ozgun"); print("BITTI", g)
