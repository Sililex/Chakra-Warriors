"""ss_makimono_tsukai: Makimono Tsukai (erkek + kadın) — 2026-12-29 ikinci kez, KENDİ TASARIMIMIZ (kullanıcı: "bize özgü yap, ruloları çok seviyorum")
  - patlıcan moru çapraz kapanışlı kolsuz haori, kâğıt rengi yaka; altında kısa geniş kollu kömür üst, ön kolda kâğıt sargı
  - RULOLAR: belin arkasında boydan boya dev mühür rulosu, göğüste çapraz kayışta dört küçük rulo, iki yan parçada üçer orta rulo
  - kuşaktan öne sarkan açılmış rulo: üstünde 封 印 巻 yazılı, ucunda makarası (sallanır)
python y_ss_makimono_tsukai.py <m|f>"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kanon_k import *
import dar
from scipy.ndimage import gaussian_filter1d

H = K.hexc
KOM, KOM_A, KOM_G = H("33343B"), H("43444D"), H("1F2026"); MOR, MOR_A, MOR_G = H("4F2F4C"), H("634061"), H("321B30")
KAGIT, KAGIT_G = H("DCCFAE"), H("A3946F"); YESIM = H("3F7F73"); ALTIN = H("B08A3E"); CEVIZ = H("4A3226"); KORDON = H("A3402F"); MUREKKEP = H("26222A"); DERI2 = H("5A4334")
KOL = .98


def ton(h, orta, acik, golge):
    h = np.clip(h, -1, 1)[:, None]; return np.where(h > 0, orta + (acik - orta) * h, orta + (golge - orta) * -h)


def kol_t(G, p): return np.where(p[:, 0] > 0, G.T.kol_t(p, "Left")[0], G.T.kol_t(p, "Right")[0])


def koseli(G, w0, ad, b, c):
    """sert parça: tek noktanın ağırlığıyla bütün hareket eder"""
    G.T.ekle(ad, b[0], b[1], c, np.repeat(w0[None], len(b[0]), 0))


def ustluk(G):
    """dirsekte biten geniş kollu kömür üst"""
    o, T, j = G.o, G.T, G.j; alt = G.kalca - .010 * o; nz = j["Neck"][2]; kt = lambda p: kol_t(G, p); kolda = lambda p: (np.abs(p[:, 0]) > .14 * o) & ((p[:, 1] > G.belY + .04 * o) | (np.abs(p[:, 0]) > .22 * o))
    def alan(p): t = kt(p); g = kolda(p); return T.Y.isaretli(p, 8)[0] - (.0085 + g * (.006 * ss(.05, .4, t) + .022 * ss(.3, KOL, t))) * o
    v, f = K.sdf_ag(alan, [-.60, alt - .05, -.30], [.60, 1.45 * o, .32], h=.0085, yum=1.4, duz=5)
    v, f = K.kes(v, f, G.boyun + .002 * o - .30 * (v[:, 2] - nz) - v[:, 1]); v, f = K.kes(v, f, np.where(kolda(v), (KOL - kt(v)) * .24 * o, .05)); v, f = K.kes(v, f, np.where(np.abs(v[:, 0]) < .22 * o, v[:, 1] - alt, .05))
    v, f = K.en_buyuk(v, f); v = K.kenar_duz(v, f, sig=.007); t = np.where(kolda(v), kt(v), 0); n = K.normaller(v, f)
    k_ = np.sin(t * 14 + 34 * v[:, 2] / o) * ss(.25, .7, t); v = v + n * (k_ * .0026 * o)[:, None]; W = K.agirlik(v, f, T.Y, T.W, 24); V2, F2, src, ast = K.cift_yuz(v, f, .0042 * o, 1.3)
    T.ekle("ust", V2, F2, np.where((ast > .6)[:, None], KOM_G, ton(k_ * .5, KOM, KOM_A, KOM_G)[src]), W[src]); G.carp.append((v, f)); G.hedef["ust"] = 4600; Yu = K.Yuzey(v, f)
    for l in K.donguler(f):
        if len(l) > 24 and np.abs(v[l][:, 0].mean()) > .2: T.ekle("kolagzi", *(q := Y.serit(Yu, v[l], .0100 * o, .0032, True, yum=2))[:2], YESIM, Y.agirlik_kop(T, q[0], v, W)); G.hedef["kolagzi"] = 400


def haori(G):
    """çapraz kapanan kolsuz kısa haori; kâğıt rengi yaka göğüsten sol bele iner"""
    o, T, j = G.o, G.T, G.j; nz, ny = j["Neck"][2], G.boyun; alt = G.belY - .050 * o; U = K.Yuzey(*G.carp[-1])
    B = T.govde_boru(alt - .05, G.belY + .16 * o, lambda y, A: .0130 * o, sark=.10)
    def alan(p): return Y.smin(np.minimum(T.Y.isaretli(p, 8)[0] - .0150 * o, np.where(np.abs(p[:, 0]) < .16 * o, U.yakin(p)[3] - .0045 * o, 9)), T.boru_uzak(p, B), .012)
    v, f = K.sdf_ag(alan, [-.30, alt - .05, -.30], [.30, 1.46 * o, .34], h=.0085, yum=1.4, duz=5); v, f = K.kes(v, f, ny - .002 * o - .30 * (v[:, 2] - nz) - v[:, 1]); v, f = K.kes(v, f, v[:, 1] - alt)
    for sd, y_ in Y.YON.items():
        a, ax = G.omuz_ek(sd); e_ = nrm((j[sd + "LowerArm"] - a)[None])[0]; b_ = nrm((e_ - UP * 1.15)[None])[0]; m_ = R(-b_[1] * y_, b_[0] * y_, 0); P0 = a + R(-.012 * y_ * o, -.082 * o, 0)
        p_, q_ = (v - a) @ ax + .004 * o, (v - P0) @ m_; k = .030 * o; v, f = K.kes(v, f, np.where(v[:, 0] * y_ > .02, -.5 * (p_ + q_ - np.sqrt((p_ - q_) ** 2 + k * k)), .05))
    v, f = K.kes(v, f, np.where(v[:, 2] > nz + .01, np.abs(v[:, 0]) - .50 * np.maximum(v[:, 1] - ny + .125 * o, 0), .05)); v, f = K.en_buyuk(v, f); v = K.kenar_duz(v, f, sig=.008); n = K.normaller(v, f); by = (v[:, 1] - G.belY) / o
    k_ = np.sin(by * 60 + 20 * v[:, 0] / o) * ss(.14, .02, by) + .5 * np.sin(34 * v[:, 0] / o + by * 24) * ss(.05, .14, by); v = v + n * (k_ * .0024 * o)[:, None]; W = K.agirlik(v, f, T.Y, T.W, 28); V2, F2, src, ast = K.cift_yuz(v, f, .0045 * o, 1.35)
    T.ekle("haori", V2, F2, np.where((ast > .6)[:, None], MOR_G, ton(k_ * .45, MOR, MOR_A, MOR_G)[src]), W[src]); G.hedef["haori"] = 5000; G.carp.append((v, f)); G.yuzey(v, f, W); G._kum = (v, f); Yh = K.Yuzey(v, f); L = K.donguler(f); by_ = max(L, key=lambda l: v[l][:, 1].mean())
    q = v[by_]; ek = q - R(0, 0, nz); G.giy("yaka", *Y.serit(Yh, q - UP * .004 * o, .0230 * o, .0062, True, yum=2.5)[:2], KAGIT)
    u = np.linspace(0, 1, 50); pt = np.array([[.004, -.118], [.034, -.175], [.062, -.235], [.078, -.330]]); Q = np.c_[np.interp(u, np.linspace(0, 1, 4), pt[:, 0]), np.interp(u, np.linspace(0, 1, 4), pt[:, 1])]; Q = gaussian_filter1d(Q, 4, axis=0, mode="nearest") * o + [0, ny]; Q = Q[Q[:, 1] > alt + .02 * o]
    t = Yh.isin(np.c_[Q, np.full(len(Q), .5)], np.tile([0, 0, -1.0], (len(Q), 1)), .7)[0]; Q = np.c_[Q, .5 - t]; Q = Q[np.isfinite(t)]; Q = Q[Q[:, 2] > nz + .01]; G.giy("yaka", *Y.serit(Yh, Q, .0230 * o, .0060, False, yum=2)[:2], KAGIT)
    for l in L:
        if len(l) > 30 and np.abs(v[l][:, 0].mean()) > .06: G.giy("kenar", *Y.serit(Yh, v[l], .0085 * o, .0034, True, yum=2.5)[:2], MOR_G * .8)
    G.hedef.update(yaka=700, kenar=420); return v, f, W


def rulo(G, P0, X_, Z_, w0, R_=.0195, b=.044, ad="rulo", bag=(0,)):
    """yatay parşömen rulosu: bantlı gövde, iki ucunda makara başı, ortasında kumaş halka ve düğme"""
    o = G.o; R_ = R_ * o; b = b * o
    kademe = [(-1.16, .28, ALTIN), (-1.16, .46, ALTIN), (-1.10, .56, ALTIN), (-1.10, .40, CEVIZ), (-1.0, .40, CEVIZ), (-1.0, .84, CEVIZ), (-.99, .98, KAGIT), (-.86, 1.0, KAGIT), (-.86, 1.05, ALTIN), (-.80, 1.05, ALTIN), (-.80, 1.02, YESIM), (-.50, 1.02, YESIM), (-.50, 1.05, ALTIN), (-.44, 1.05, ALTIN), (-.44, 1.0, KAGIT), (0, 1.0, KAGIT)]
    kademe = kademe + [(-x, r, c) for x, r, c in kademe[-2::-1]]; Up = np.cross(Z_, X_); th = np.linspace(0, 2 * np.pi, 20, endpoint=False); C = P0 + Z_ * (R_ + .003 * o); V, Cc, F = [], [], []
    for x, r, c in kademe: V.append(C + X_ * x * b + (np.outer(np.cos(th), Z_) + np.outer(np.sin(th), Up)) * R_ * r); Cc.append(np.tile(c, (20, 1)))
    for i in range(len(kademe) - 1):
        a = np.arange(20); q = (a + 1) % 20; F += [np.c_[i * 20 + a, (i + 1) * 20 + a, (i + 1) * 20 + q], np.c_[i * 20 + a, (i + 1) * 20 + q, i * 20 + q]]
    n = len(kademe); V.append(np.array([C + X_ * kademe[0][0] * b, C + X_ * kademe[-1][0] * b])); Cc.append(np.tile(ALTIN, (2, 1))); a = np.arange(20); q = (a + 1) % 20
    F += [np.c_[np.full(20, n * 20), a, q], np.c_[np.full(20, n * 20 + 1), (n - 1) * 20 + q, (n - 1) * 20 + a]]; V, F = np.concatenate(V), np.concatenate(F)
    if (np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]) * (V[F].mean(1) - C)).sum() < 0: F = F[:, ::-1]
    koseli(G, w0, ad, (V, F), np.concatenate(Cc))
    for q in bag:                                                                          # kiremit kordon ve düğümü
        M = C + X_ * q * b + (np.outer(np.cos(th), Z_) + np.outer(np.sin(th), Up)) * R_; h = min(.0065 * o, R_ * .4); koseli(G, w0, ad if ad == "uc" else "halkasi", Y.supur(M, nrm(M - C), np.tile(X_, (20, 1)), [(-.001, -h), (.0032 * o, -h), (.0032 * o, h), (-.001, h)], True)[:2], KORDON)
        koseli(G, w0, ad if ad == "uc" else "halkasi", Y.kutu(C + X_ * q * b + Z_ * (R_ + .0040 * o), X_, Up, Z_, h * .9, h * .9, .0026 * o, .0016), KORDON * 1.15)


def capraz(G, v, f, W):
    """sol omuzdan sağ bele inen deri kayış, üstünde dört küçük rulo"""
    o, T, j = G.o, G.T, G.j; Yh = K.Yuzey(v, f); nz, ny = j["Neck"][2], G.boyun; A, B = np.array([.088, ny / o - .010]) * o, np.array([-.135 * o, G.belY + .025 * o]); d = nrm((B - A)[None])[0]; nn = np.array([-d[1], d[0]])
    for q, kapali in Y.kesit(v, f, (v[:, :2] - A) @ nn):
        if len(q) > 25: G.giy("kayis", *Y.serit(Yh, q, .0240 * o, .0062, kapali, yum=2.5)[:2], DERI2)
    G.hedef["kayis"] = 700; Kx = nrm(np.array([[d[1], -d[0], 0]]))[0]; Kx = Kx if Kx[0] > 0 else -Kx
    for s in (.24, .41, .58, .75):
        c = A + (B - A) * s; t = Yh.isin(np.array([[c[0], c[1], .5]]), np.array([[0, 0, -1.0]]), .7)[0][0]; p = R(c[0], c[1], .5 - t); q, fi, w, _ = Yh.yakin(p[None]); n = nrm(nrm(Yh.al(Yh.n, fi, w)) + [[0, 0, .5]])[0]; X_ = nrm((Kx - n * (Kx @ n))[None])[0]; w0 = Y.agirlik_kop(T, q, v, W)[0]; rulo(G, p + n * .0040 * o, X_, n, w0, .0135, .0300)


def yanlar(G):
    """kuşaktan iki yana inen sivri parçalar; her birinde üç orta rulo"""
    o, T, j = G.o, G.T, G.j; pv, pf, pW = G.pant[:3]; Yp = K.Yuzey(pv, pf); cz = j["Hips"][2]; na, nr = 40, 36; ust = G.belY - .030 * o
    for y_ in (1, -1):
        ac = np.radians(np.linspace(38, 132, na)) * y_; ek = np.linspace(0, 1, na); boy = (.262 + .070 * np.interp(ek, [0, .42, 1], [0, 1, 0])) * o; s = np.linspace(0, 1, nr); D = np.stack([np.sin(ac), 0 * ac, np.cos(ac)], 1); O = np.c_[0 * ac, 0 * ac, np.full(na, cz)]; Yy = ust - boy[:, None] * s; r = np.zeros((na, nr))
        for k in range(nr): t = Yp.isin(O + D * .45 + UP * Yy[:, k:k + 1], -D, .45)[0]; r[:, k] = .45 - np.where(np.isfinite(t), t, .32)
        r = np.maximum.accumulate(gaussian_filter1d(r, 1.5, axis=0, mode="nearest"), axis=1); r = gaussian_filter1d(gaussian_filter1d(r, 2, axis=1, mode="nearest"), 2, axis=0, mode="nearest") + (.009 + .016 * s) * o; P = O[:, None] + D[:, None] * r[:, :, None]; P[:, :, 1] = Yy
        G_ = P[::-1] if y_ > 0 else P; vv, ff = Y.levha(G_, .0052 * o); W = Y.agirlik_kop(T, vv, pv, pW); T.ekle("onluk", vv, ff, G.boya(vv, ff, MOR, .5, .010), W); G.hedef["onluk"] = 1700; e = G.kv, G.kW; G.kv, G.kW = pv, pW; Yo = K.Yuzey(G_.reshape(-1, 3), K.izgara_yuz(na, nr))
        G.giy("onlukd", *Y.serit(Yo, np.concatenate([P[1, 1:-2], P[2:-2, -2], P[-2, -2:0:-1]]), .0095 * o, .0034, False, yum=.8)[:2], KAGIT); G.hedef["onlukd"] = 500; i = int(na * .36)
        for s0 in (.21, .46, .71):
            k = int(s0 * nr); p = P[i, k]; X_ = nrm((P[i + 3, k] - P[i - 3, k])[None])[0]; Z_ = nrm((D[i] - X_ * (D[i] @ X_))[None])[0]; w0 = Y.agirlik_kop(T, p[None], pv, pW)[0]; X2 = nrm((X_ + UP * .14 * y_)[None])[0]; rulo(G, p, X2, nrm(np.cross(np.cross(X2, Z_), X2)[None])[0], w0, .0215, .0500)
        G.kv, G.kW = e


def kusak(G, v, f, W):
    """iki katlı kâğıt rengi kuşak + yeşim kordon; arkada dev rulo, önde açılmış rulo"""
    o, T, j = G.o, G.T, G.j; G.yuzey(v, f, W); G.hedef.update(kusak=800, kordon=500)
    for dy, en, kal, eg, c in ((.012, .036, .0105, (.015, .02), 1.0), (-.016, .034, .0125, (-.015, -.02), .93)): P, N = G.halka("kusak", G.belY + dy * o, en, kal * o, KOM_A * c, eg, na=100)
    P, N = G.halka("kordon", G.belY - .003 * o, .0100, .0165 * o, YESIM); p, X_, Z_ = G._yer(P, N, 180); w0 = Y.agirlik_kop(T, p[None], v, W)[0]
    X2 = nrm((X_ + UP * .13)[None])[0]; rulo(G, p + Z_ * .004 * o + UP * .012 * o, X2, Z_, w0, .0400, .1750, ad="dev", bag=(-.30, .30)); p, X_, Z_ = G._yer(P, N, 0); pv, pf = G.pant[0], G.pant[1]; Yp = K.Yuzey(pv, pf)
    nu, nv = 11, 40; s = np.linspace(0, 1, nv); w = np.linspace(-1, 1, nu); boy = .270 * o; M = np.stack([np.tile(w[:, None] * .0440 * o + p[0], (1, nv)), np.tile(p[1] - .004 * o - boy * s, (nu, 1)), np.zeros((nu, nv))], 2); z = np.full(nv, -9.0)
    for g in ((pv, pf), (v, f)): t = K.Yuzey(*g).isin(np.c_[M[..., 0].ravel(), M[..., 1].ravel(), np.full(nu * nv, .55)], np.tile([0, 0, -1.0], (nu * nv, 1)), .7)[0].reshape(nu, nv); z = np.maximum(z, np.where(np.isfinite(t), .55 - t, -9).max(0))
    z = np.where(z < -5, p[2], z); z = np.maximum(z, p[2] + .002 * o - .05 * o * s); z = gaussian_filter1d(z, 3, mode="nearest") + (.013 + .006 * np.sin(s * 7) * s) * o; M[..., 2] = z; M = M[::-1]; vv, ff = Y.levha(M, .0030 * o); G.giy("uc", vv, ff, G.boya(vv, ff, KAGIT, .4, .012)); g, gf = M.reshape(-1, 3), K.izgara_yuz(nu, nv)
    if K.normaller(g, gf)[:, 2].mean() < 0: gf = gf[:, ::-1]
    e = G.kv, G.kW; Yg = K.Yuzey(g, gf)
    for x in (.8, -.8): G.giy("uc", *Y.serit(Yg, M[int(round((x + 1) / 2 * (nu - 1))), 2:-2], .0055 * o, .0016, False, yum=1)[:2], YESIM)
    for ch, k in (("封", .20), ("印", .47), ("巻", .74)): G.desen(M[nu // 2, int(k * nv)], .0270, yazi_sdf(ch), MUREKKEP, ad="uc", yuzey=(g, gf), pay=.0012, kal=.0010, bol=3)
    q = M[nu // 2, -1]; rulo(G, q - UP * .006 * o - R(0, 0, .014 * o), R(1, 0, 0), R(0, 0, 1), Y.agirlik_kop(T, q[None], v, W)[0], .0165, .0530, ad="uc", bag=()); G.hedef["uc"] = 1500


def ss_makimono_tsukai(G):
    dar.tak(G, pay=(.0070, .0140, .0150, .0135, .0085)); G.alt(KOM, KOM, kol=.30, sargi=KAGIT * .88, pa=.55, bol=.012, yaka=.004); G.ten_kol(KOL - .15, 1.99); G.ten_gogus(G.boyun - .012 * G.o); G.kol_sargi(KAGIT * .92, 1.22, 1.96, 8, ("Left", "Right"), .0048)
    ustluk(G); v, f, W = haori(G); capraz(G, v, f, W); yanlar(G); kusak(G, v, f, W); G.yuzey(v, f, W); G.hedef.update(rulo=900, dev=2400, halkasi=160)


if __name__ == "__main__":
    g = sys.argv[1]; os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); G = Kn("ss_makimono_tsukai", g); ss_makimono_tsukai(G); G.yaz("ss_makimono_tsukai", "ozgun"); print("BITTI", g)
