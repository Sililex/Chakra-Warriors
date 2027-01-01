"""ss_buz_kimono2: Hyōsetsu Yukata v2 (erkek + kadın) — 2026-12-28. ÖZGÜN TASARIM: kar izcisi. Yapı aynı: diz boyu, kısa kollu, çapraz kapanan kuşaklı yukata.
  - omuzda kar beyazı, eteğe doğru buz mavisine dönen kumaş; etekte kar kristalleri, koyu petrol şeritler, önde hareket yırtmacı
  - ninja takımı: boyun atkısı (arkada iki uç), ön kol sargısı, dar tayt, uylukta kunai kılıfı, arkada kese, baldır sargısı, sandalet
python y_ss_buz_kimono2.py <m|f>"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kanon_k import *
import dar
from y_ss_kabuk_cocuk import ton
from scipy.ndimage import gaussian_filter

H = K.hexc
KAR, KAR_A, KAR_G = H("DCE4EA"), H("EEF3F6"), H("A3B3C2"); BUZ = H("6FA3C4"); PETROL, PETROL_A, PETROL_G = H("1D3D4C"), H("2F596B"), H("10252F"); ATKI, ATKI_A, ATKI_G = H("2E7F8C"), H("46A0AB"), H("1B535E"); TAYT = H("23262F"); SARGI_ = H("CFC8B8"); IP = H("E3DCC8")


def kristal(u, w):
    """altı kollu kar kristali, her kolda bir çift dal"""
    r, a = np.hypot(u, w), np.arctan2(w, u); a = np.abs((a + np.pi / 6) % (np.pi / 3) - np.pi / 6); x, y = r * np.cos(a), r * np.sin(a)
    d = np.maximum(np.abs(y) - .062, x - .95); t = np.clip((x - .50) * .5 + y * .866, 0, .34); return np.minimum(np.minimum(d, np.hypot(x - .50 - t * .5, y - t * .866) - .058), r - .17)


def yukata(G):
    o, T, j = G.o, G.T, G.j; nz, cz, KOL = j["Neck"][2], j["Hips"][2], 1.02; et = G.diz + .030 * o; ky = G.kalca - .020 * o
    kt = lambda p: np.where(p[:, 0] > 0, T.kol_t(p, "Left")[0], T.kol_t(p, "Right")[0]); kolda = lambda v: (np.abs(v[:, 0]) > .13 * o) & ((v[:, 1] > G.belY + .035 * o) | (np.abs(v[:, 0]) > .20 * o + .5 * np.maximum(G.belY - v[:, 1], 0)))      # ön kol aşağı indikçe yana açılır
    B = T.govde_boru(et - .05, G.belY + .10 * o, lambda y, A: (.016 + .040 * ss(G.kalca + .02 * o, et, y) * (.75 + .25 * np.cos(A))) * o, sark=.05)
    def alan(p): t = kt(p); g = ss(.35, KOL, t) * (np.abs(p[:, 0]) > .12 * o) * (p[:, 1] > G.belY + .035 * o); d = T.Y.isaretli(p, 8)[0] - (.0165 + .026 * g) * o; return Y.smin(np.where(p[:, 1] < G.kalca - .02 * o, np.maximum(d, .02), d), T.boru_uzak(p, B), .012)
    v, f = K.sdf_ag(alan, [-.62, et - .05, -.38], [.62, 1.45 * o, .40], h=.0092, yum=1.5, duz=6); v, f = K.kes(v, f, G.boyun - .006 * o - .42 * (v[:, 2] - nz) - v[:, 1]); v, f = K.kes(v, f, np.where(kolda(v), KOL - kt(v), .5)); v, f = K.kes(v, f, np.where(np.abs(v[:, 0]) < .30 * o, v[:, 1] - et, .05))
    yir = lambda v: np.where((v[:, 2] > cz) & (v[:, 1] < ky + .03), np.abs(v[:, 0] - .045 * o) - .34 * np.maximum(ky - v[:, 1], -.02), .05); v, f = K.kes(v, f, yir(v)); v, f = K.en_buyuk(v, f); v = K.kenar_duz(v, f, sig=.007); v = G.it(v, .0080, 3); n = K.normaller(v, f)
    a = np.arctan2(v[:, 0], v[:, 2] - cz); kd = kolda(v); t = np.where(kd, kt(v), 0); h = np.cos(a * 11 + .6 * np.sin(a * 3)) * ss(G.kalca + .03 * o, et, v[:, 1]) + np.sin((v[:, 1] + .7 * v[:, 0]) / o * 110) * np.exp(-((v[:, 1] - G.belY - .06 * o) / (.035 * o)) ** 2) * ~kd; v = v + n * (h * .0034 * o)[:, None]
    W = K.agirlik(v, f, T.Y, T.W, 30); et_ = (ss(G.kalca + .02 * o, G.kalca - .10 * o, v[:, 1]) * ~kd)[:, None]; W = W * (1 - et_) + K.agirlik(v, f, T.Y, T.W, 160) * et_      # etek ucu iki bacak arasında yırtılmasın
    V2, F2, src, ast = K.cift_yuz(v, f, .0048 * o, 1.35); gec = np.maximum(.80 * ss(G.belY, et, v[:, 1]) * ~kd, .60 * ss(.45, KOL, t))[:, None]; c = ton(h * .45, KAR, KAR_A, KAR_G) * (1 - gec) + BUZ * (1 + .10 * h[:, None]) * gec; c = np.where((ast > .6)[:, None], PETROL_G, c[src]); Wp = W[src]
    kap = v[:, 0] - (-.066 * o + .50 * (G.boyun - v[:, 1])); kap2 = -v[:, 0] - (-.066 * o + .50 * (G.boyun - v[:, 1])); on = (v[:, 2] > nz) & (v[:, 1] > G.belY - .02 * o) & ~kd; arka_ = (v[:, 2] <= nz) & ~kd
    for s_, d_, r_ in ((np.where(on, np.minimum(.0165 * o - np.abs(kap2), kap), -.05), .0018, PETROL), (np.where(on, .0175 * o - np.abs(kap), -.05), .0030, PETROL),
                       (np.where(kd, -.05, .024 * o - (v[:, 1] - et)), .0018, PETROL), (np.where(kd, .022 * o - (KOL - t) * .24 * o, -.05), .0018, PETROL), (np.where(v[:, 2] > cz, np.where(v[:, 1] < ky + .02, .012 * o - yir(v), -.05), -.05), .0024, PETROL)):
        q, qf, qW, qn = K.kes(v, f, s_, W, n)
        if len(qf): k0 = len(V2); V2 = np.r_[V2, q + nrm(qn) * d_ * o]; F2 = np.r_[F2, qf + k0]; c = np.r_[c, np.tile(r_, (len(q), 1))]; Wp = np.r_[Wp, qW]
    T.ekle("palto", V2, F2, c, Wp); G.hedef["palto"] = 9000; G.carp.append((v, f)); G.yuzey(v, f, W)
    for ac, y, b in ((-34, .105, .036), (-72, .150, .028), (58, .115, .034), (92, .180, .026), (128, .100, .036), (166, .160, .030), (-154, .090, .034), (-116, .170, .026), (-52, .215, .020), (146, .225, .020), (-172, .235, .018)):
        yy = et + y * o; m = np.flatnonzero((np.abs(v[:, 1] - yy) < .012 * o) & (np.abs((np.degrees(a) - ac + 180) % 360 - 180) < 7) & ~kd)
        if len(m): G.desen(v[m[np.argmax(np.hypot(v[m, 0], v[m, 2] - cz))]], b, kristal, KAR_A, ad="palto", yuzey=(v, f), pay=.0050, aci=ac * 1.7, bol=2)
    G.hedef["palto"] = 9000
    return v


def sarma_kusak(G):
    """iki kez dolanmış kumaş kuşak: katlar önde hafif çapraz iner"""
    o, T, j = G.o, G.T, G.j; cz = j["Hips"][2]; nu, nv = 150, 16; A = np.linspace(-np.pi, np.pi, nu, endpoint=False); t = np.linspace(0, 1, nv); Q = G.carp[-1][0]; Q = Q[np.abs(Q[:, 0]) < .21 * o]; qa, qr = np.arctan2(Q[:, 0], Q[:, 2] - cz), np.hypot(Q[:, 0], Q[:, 2] - cz); ys = G.belY + (-.036 + .072 * t) * o
    r = np.array([[qr[(np.abs((qa - a + np.pi) % (2 * np.pi) - np.pi) < .07) & (np.abs(Q[:, 1] - y) < .010 * o)].max(initial=0) for y in ys] for a in A]); r = np.where(r > 0, r, np.nanmedian(np.where(r > 0, r, np.nan), 0)); r = gaussian_filter(r, (3, 2), mode=("wrap", "nearest")); U, S = np.meshgrid(A, t, indexing="ij")
    kat = np.abs(np.sin(S * 7.5 + .8 * np.cos(U))) ** .6; r = r + (.0045 + .0042 * kat) * o; P = np.stack([np.sin(U) * r, np.tile(ys, (nu, 1)), cz + np.cos(U) * r], -1).reshape(-1, 3); f = K.izgara_yuz(nv, nu, True); f = (f % nu) * nv + f // nu; f = f if (K.normaller(P, f) * (P - R(0, 0, cz)) * R(1, 0, 1)).sum() > 0 else f[:, ::-1]
    W = K.agirlik(P, f, T.Y, T.W, 40); V2, F2, src, ast = K.cift_yuz(P, f, .0046 * o, 1.3); T.ekle("kusak", V2, F2, np.where((ast > .2)[:, None], PETROL_G, ton(kat.ravel() * 1.8 - 1.0, PETROL, PETROL_A, PETROL_G)[src]), W[src]); G.hedef["kusak"] = 2200; G.yuzey(P, f, W)


def atki(G):
    """boyna dolanan kalın atkı + sırta düşen iki uç"""
    o, T, j = G.o, G.T, G.j; nz = j["Neck"][2]; y0 = G.boyun + .006 * o
    def alan(p):
        x, z = p[:, 0] / 1.08, p[:, 2] - nz - .004 * o; a = np.arctan2(x, z); R_ = .074 * o; yy = p[:, 1] - y0 + .020 * o * np.cos(a); d = 9.
        for k, (dy, dr, rr) in enumerate(((-.012, .012, .024), (.014, .000, .021))): d = np.minimum(d, np.hypot(np.hypot(x, z) - R_ - dr * o, (yy - (dy + .008 * np.sin(a + k * 2.4)) * o)) - (rr + .0022 * np.sin(a * 7 + k + yy / o * 60)) * o)
        return d
    v, f = K.sdf_ag(alan, [-.17, y0 - .09, nz - .17], [.17, y0 + .08, nz + .17], h=.0062, yum=.8, duz=3); v, f = K.en_buyuk(v, f); W = K.agirlik(v, f, T.Y, T.W, 40); W[:, G.kolI] *= .15; W /= W.sum(1, keepdims=True); h = np.sin(np.arctan2(v[:, 0], v[:, 2] - nz) * 7 + v[:, 1] / o * 60); T.ekle("atki", v, f, ton(h * .7, ATKI, ATKI_A, ATKI_G), W); G.hedef["atki"] = 2600
    b = G.carp[0][0]; b = np.concatenate([q["v"] for q in T.parca if q["ad"] == "palto"]); nu, nv = 9, 46
    for x0, boy, en, eg in ((-.028, .250, .030, -.05), (.030, .195, .028, .07)):
        X, S = np.meshgrid(np.linspace(-1, 1, nu), np.linspace(0, 1, nv), indexing="ij"); ys = y0 - .012 * o - S[0] * boy * o; xs = (x0 + eg * S[0]) * o; z = np.array([b[(np.abs(b[:, 1] - y) < .014 * o) & (np.abs(b[:, 0] - x) < .035 * o)][:, 2].min(initial=nz - .06 * o) for y, x in zip(ys, xs)]); z = np.minimum(gaussian_filter(z, 3, mode="nearest"), nz - .070 * o) - (.010 + .012 * S[0]) * o
        z[:4] = np.minimum(z[:4], nz - .088 * o); w = en * o * (.65 + .45 * S[0]); P = np.stack([xs + X * w, np.tile(ys, (nu, 1)), z - .004 * o * np.cos(X * 5 + 2 * S)], -1).reshape(-1, 3); g_ = K.izgara_yuz(nv, nu, False); g_ = (g_ % nu) * nv + g_ // nu; g_ = g_ if K.normaller(P, g_)[:, 2].mean() < 0 else g_[:, ::-1]
        W = K.agirlik(P, g_, T.Y, T.W, 40); W[:, G.kolI] *= .1; W /= W.sum(1, keepdims=True); V2, F2, src, ast = K.cift_yuz(P, g_, .0040 * o, 1.2); s_ = S.ravel(); c = ton(.8 * np.cos(X.ravel() * 5 + 2 * s_), ATKI, ATKI_A, ATKI_G); c = np.where(((s_ > .80) & (s_ < .90))[:, None], KAR_A, c)
        T.ekle("atkiuc", V2, F2, np.where((ast > .6)[:, None], ATKI_G, c[src]), W[src])
    G.hedef["atkiuc"] = 700


def ss_buz_kimono2(G):
    o, T, j = G.o, G.T, G.j; dar.tak(G); G.ic(TAYT, kol=.36, yaka=.036); G.pantolon(TAYT, G.ay + .74 * (G.diz - G.ay), 0, False, False); G.ten_bacak(G.ay + .02 * o, G.ay + .80 * (G.diz - G.ay)); G.ten_kol(.34, 1.99); G.kilif(SARGI_, PETROL_G); G.kol_sargi(SARGI_, 1.22, 1.93, 11); G.baldir_sargi(SARGI_, G.ay + .64 * (G.diz - G.ay))
    G.dis(G.kalca - .25 * o, True); G._dn = None; G.yz(); yukata(G); sarma_kusak(G); G._dn = None; G.yz()
    P, N = G.halka("ip", G.belY + .002 * o, .0100, .0060, IP); p, X_, Z_ = G._yer(P, N, 26); G.uclar(p + Z_ * .005 * o, X_, Z_, IP, boylar=((-1, .130, .10), (1, .175, .05)), en=.0085); G.bP, G.bN = P, N; G.kese(PETROL_G * 1.6, 155); atki(G)


if __name__ == "__main__":
    g = sys.argv[1]; os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); G = Kn("ss_buz_kimono2", g); ss_buz_kimono2(G); G.yaz("ss_buz_kimono2", "ozgun"); print("BITTI ss_buz_kimono2", g)
