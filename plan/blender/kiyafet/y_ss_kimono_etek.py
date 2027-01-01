"""ss_kimono_etek: Shiro Kimono Hakama v2 (yalnız kadın) — 2026-12-28. ÖZGÜN TASARIM: turna.
  - kolsuz, çapraz kapanan beyaz kimono üst; siyah dik boyunlu içlik, çıplak omuz, uzun siyah eldiven
  - dizde toplanan bol mürekkep rengi hakama, altında baldır zırhı
  - belden arkaya açılan beyaz kumaş tüyler (uçları siyah), geniş siyah obi + kızıl kordon, göğüste ve sırtta çapraz kızıl tasuki
corap(), fiyonk(): başka setler de kullanır.
python y_ss_kimono_etek.py f"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kanon_k import *
import dar
from y_ss_kabuk_cocuk import ton

H = K.hexc
BEYAZ_, BEYAZ_A, BEYAZ_G = H("DDDDDA"), H("ECECE8"), H("A4A8B2"); MUR, MUR_A, MUR_G = H("20232F"), H("343A4C"), H("11131B"); KIZIL, KIZIL_G = H("B3261E"), H("701812"); CELIK, CELIK_A = H("474C57"), H("7A818E")


from scipy.ndimage import gaussian_filter, gaussian_filter1d

def corap(G, renk, y0, y1, pay=.0040):
    """bacağı saran ince uzun çorap: y0..y1 (dizin üstüne çıkabilir), üst kenarı koyu bant"""
    o, T = G.o, G.T; y_ = T.v[:, 1]
    s_ = np.where(T.kolW < .05, np.minimum(y_ - y0, y1 - y_), -1); v, f, W, n = K.kes(T.v, T.f, s_, T.W, T.n); n = nrm(n)
    v = K.duzle(v + n * (pay * o), f, 6); V2, F2, src, ast = K.kenarla(v, f, .0030, .012, adim=3)
    G.T.ekle("cizme", V2, F2, np.where((ast > .6)[:, None], renk * .70, G.boya(v, f, renk)[src]), W[src]); G.carp.append((v, f)); G.hedef["cizme"] = 2000


def fiyonk(G, D, X_, Z_, renk, L=.075, en=.055, kal=.0040, uc_boy=.110, ad="fiyonk"):
    """D: düğüm yeri (yüzeyde), X_ yana, Z_ dışa. İki kanat (yana uzanan yassı halka), ortada düğüm, aşağı sarkan iki uç"""
    o = G.o; L, en, uc_boy = L * o, en * o, uc_boy * o
    def prof(w): return np.stack([np.c_[np.full(4, 0.0) + [-kal / 2, kal / 2, kal / 2, -kal / 2], wi * np.array([-.5, -.5, .5, .5])] for wi in w])
    th = np.linspace(0, 2 * np.pi, 72, endpoint=False); a_, b_ = L / 2, .022 * o
    for s_ in (-1, 1):                                                                          # kanatlar: düğümde dar, uçta geniş, ucu hafif sarkık
        C = D + X_ * s_ * (a_ + .004 * o) + Z_ * .020 * o; u = (1 - np.cos(th)) / 2
        P = C - np.outer(np.cos(th), X_ * s_ * a_) + np.outer(np.sin(th), Z_ * b_) - np.outer(u ** 1.5, UP * .014 * o)
        N = nrm(-np.outer(np.cos(th) / a_, X_ * s_) + np.outer(np.sin(th) / b_, Z_)); B = np.tile(UP, (len(th), 1))
        vv, ff, _ = Y.supur(P, N, B, prof(en * (.40 + .60 * u)), True); G.giy(ad, vv, ff, renk)
    ph = np.linspace(0, 2 * np.pi, 48, endpoint=False); C = D + Z_ * .012 * o                    # düğüm
    P = C + np.outer(np.cos(ph), UP * .015 * o) + np.outer(np.sin(ph), Z_ * .015 * o); N = nrm(np.outer(np.cos(ph), UP) + np.outer(np.sin(ph), Z_))
    vv, ff, _ = Y.supur(P, N, np.tile(X_, (len(ph), 1)), prof(np.full(len(ph), .024 * o)), True); G.giy(ad, vv, ff, renk * .90)
    for s_, ek in ((-1, 1.0), (1, .85)):                                                       # uçlar
        u = np.linspace(0, 1, 20); P = D + Z_ * (.026 * o + .008 * o * np.sin(np.pi * u))[:, None] - np.outer(u * uc_boy * ek, UP) + np.outer((.006 + .030 * u) * o * s_, X_)
        vv, ff, _ = Y.supur(P, np.tile(Z_, (20, 1)), np.tile(X_, (20, 1)), prof(en * (.55 + .10 * u)), False); G.giy(ad, vv, ff, renk * .96)


def ust_(G):
    """gövdeye oturan kolsuz kimono üst; obinin altında biter"""
    o, T, j = G.o, G.T, G.j; nz, bel, y0 = j["Neck"][2], G.belY, G.belY - .028 * o
    v, f = K.sdf_ag(lambda p: T.Y.isaretli(p, 8)[0] - .0135 * o, [-.36, y0 - .04, -.32], [.36, 1.45 * o, .34], h=.0085, yum=1.5, duz=7)
    v, f = K.kes(v, f, G.boyun - .010 * o - .42 * (v[:, 2] - nz) - v[:, 1]); v, f = K.kes(v, f, v[:, 1] - y0)
    for sd, y_ in Y.YON.items(): v, f = K.kes(v, f, np.where(v[:, 0] * y_ > .04, G.kol_evi(v, sd), .05)); v, f = K.kes(v, f, .150 * o - v[:, 0] * y_)
    v, f = K.en_buyuk(v, f); v = K.kenar_duz(v, f, sig=.007); v = G.it(v, .0066, 3); n = K.normaller(v, f)
    h = np.sin((v[:, 1] + .7 * v[:, 0]) / o * 120) * np.exp(-((v[:, 1] - bel - .060 * o) / (.040 * o)) ** 2); v = v + n * (h * .0026 * o)[:, None]
    W = K.agirlik(v, f, T.Y, T.W, 30); V2, F2, src, ast = K.cift_yuz(v, f, .0046 * o, 1.35); c = np.where((ast > .2)[:, None], MUR, (K.komsu(f, len(v)) @ ton(h, BEYAZ_, BEYAZ_A, BEYAZ_G))[src]); Wp = W[src]
    kap = v[:, 0] - (-.062 * o + .50 * (G.boyun - v[:, 1])); on = v[:, 2] > nz
    for s_, r_, d_ in ((np.where(on, .0170 * o - np.abs(kap), -.05), MUR, .0018),):      # geniş siyah yaka
        q, qf, qW, qn = K.kes(v, f, s_, W, n); k0 = len(V2); V2 = np.r_[V2, q + nrm(qn) * d_ * o]; F2 = np.r_[F2, qf + k0]; c = np.r_[c, np.tile(r_, (len(q), 1))]; Wp = np.r_[Wp, qW]
    T.ekle("ust", V2, F2, c, Wp); G.carp.append((v, f)); G.yuzey(v, f, W); G.hedef["ust"] = 5500


def hakama_(G):
    """bol hakama: uylukta açılır, dizin altında toplanıp baldıra oturur"""
    o, T, j = G.o, G.T, G.j; ub = G.kalca + .045 * o; pa = G.ay + .66 * (G.diz - G.ay); kas = j["LeftUpperLeg"][1] - .075 * o
    kb = T.govde_boru(kas, ub + .02, lambda y, A: .013 * o, sark=.07); xm = lambda y: np.interp(y, [G.ay, G.diz, j["LeftUpperLeg"][1]], [abs(j[k][0]) for k in ("LeftFoot", "LeftLowerLeg", "LeftUpperLeg")]); zm = lambda y: np.interp(y, [G.ay, G.diz, j["LeftUpperLeg"][1]], [j[k][2] for k in ("LeftFoot", "LeftLowerLeg", "LeftUpperLeg")])
    aci = lambda p: np.arctan2((np.abs(p[:, 0]) - xm(p[:, 1])), p[:, 2] - zm(p[:, 1]))
    def alan(p):
        y = p[:, 1]; b = .012 + .046 * ss(G.kalca + .01, G.diz + .06 * o, y) ** .8 * ss(pa - .002, pa + .075 * o, y); pli = np.cos(aci(p) * 9) * .0052 * ss(G.kalca, G.kalca - .10 * o, y)
        d = Y.smin(T.Y.isaretli(p, 8)[0] - (b + pli) * o, T.boru_uzak(p, kb), .014); return np.where(y < kas + .02, np.maximum(d, (.0045 * o - np.abs(p[:, 0])) * ss(kas + .02, kas - .02, y) - .02 * (1 - ss(kas + .02, kas - .02, y))), d)
    v, f = K.sdf_ag(alan, [-.38, pa - .04, -.30], [.38, ub + .03, .30], h=.0088, yum=1.2, duz=4); v, f = K.kes(v, f, ub - v[:, 1]); v, f = K.kes(v, f, v[:, 1] - pa); v, f = K.en_buyuk(v, f); v = K.kenar_duz(v, f)
    h = np.cos(aci(v) * 9); kk = ss(.09 * o, .03 * o, np.abs(v[:, 0])) * ss(kas - .03, kas + .03, v[:, 1]); W = K.agirlik(v, f, T.Y, T.W, 26); V2, F2, src, ast = K.cift_yuz(v, f, .0042 * o, 1.3)
    T.ekle("hakama", V2, F2, np.where((ast > .2)[:, None], MUR_G, ton(h * .95 * (1 - kk), MUR, MUR_A, MUR_G)[src]), W[src]); G.carp.append((v, f)); G.hedef["hakama"] = 6500
    return v


def tuyler(G, hv):
    """belden arkaya açılan kumaş tüyler: sivri uçlu, ucu siyah, ortası damarlı"""
    o, T, j = G.o, G.T, G.j; cz = j["Hips"][2]; y0 = G.belY - .010 * o; R0, A0 = np.hypot(hv[:, 0], hv[:, 2] - cz), np.arctan2(hv[:, 0], hv[:, 2] - cz); Yb = K.Yuzey(hv, G.carp[-1][1])
    for sira, (a, boy, en) in enumerate(((104, .25, .036), (-104, .25, .036), (127, .35, .040), (-127, .35, .040), (150, .44, .042), (-150, .44, .042), (171, .52, .040), (-171, .52, .040))):
        a = np.radians(a); kat = sira // 2; nu, nv = 17, 84; X, S = np.meshgrid(np.linspace(-1, 1, nu), np.linspace(0, 1, nv), indexing="ij"); sp = S[0]; ys = y0 - boy * o * sp
        w = en * o * (.62 + .50 * np.sin(np.pi * np.clip(sp * .80, 0, 1))) * np.sqrt(np.clip(1 - ss(.72, 1.0, sp) * .985, 0, 1)); yon = R(np.sin(a), 0, np.cos(a)); yan = np.cross(UP, yon)
        fark_ = np.abs((A0 - a + np.pi) % (2 * np.pi) - np.pi) < .30; r = np.array([R0[fark_ & (np.abs(hv[:, 1] - y) < .02)].max(initial=0) for y in ys]); r = np.maximum.accumulate(np.where(r > 0, r, 0)); r = gaussian_filter1d(r, 3, mode="nearest") + (.010 + .0035 * kat + .050 * sp ** 1.5) * o
        P = R(0, 0, cz) + (yon[None, None] * (r - .010 * o * (X ** 2) * (1 - sp))[..., None]) + yan[None, None] * (X * w)[..., None] + UP * ys[None, :, None]; P = P.reshape(-1, 3)
        f = K.izgara_yuz(nv, nu, False); f = (f % nu) * nv + f // nu; f = f if (K.normaller(P, f) @ yon).mean() > 0 else f[:, ::-1]; n = K.normaller(P, f)
        W = K.agirlik(P, f, T.Y, T.W, 60); hp = np.zeros(W.shape[1]); hp[T.P.i("Hips")] = 1; W = W * .22 + hp * .78; V2, F2, src, ast = K.cift_yuz(P, f, .0036 * o, 1.2); x, s_ = X.ravel(), S.ravel()
        c = np.where((ast > .6)[:, None], np.where((S.ravel()[src] > .66)[:, None], MUR_G, BEYAZ_G), np.where((ast > .2)[:, None], np.where((S.ravel()[src] > .62)[:, None], MUR, BEYAZ_A), ton(.9 * np.cos(x * 3.0) - .3, BEYAZ_, BEYAZ_A, BEYAZ_G)[src])); Wp = W[src]
        for alan_, renk in ((s_ - .70 + .09 * np.abs(x), MUR), (np.minimum(.055 - np.abs(x), .62 - s_) * .05, BEYAZ_G)):                    # siyah uç + orta damar
            q, qf, qW, qn = K.kes(P, f, alan_, W, n)
            if len(qf): k0 = len(V2); V2 = np.r_[V2, q + nrm(qn) * .0016 * o]; F2 = np.r_[F2, qf + k0]; c = np.r_[c, np.tile(renk, (len(q), 1))]; Wp = np.r_[Wp, qW]
        T.ekle("palto", V2, F2, c, Wp)
    G.hedef["palto"] = 850


def obi(G):
    """bedene oturan geniş kuşak: altındaki bütün katların dışından geçer"""
    o, T, j = G.o, G.T, G.j; cz = j["Hips"][2]; nu, nv = 160, 14; A = np.linspace(-np.pi, np.pi, nu, endpoint=False); ys = np.linspace(G.belY - .046 * o, G.belY + .040 * o, nv)
    Q = np.concatenate([np.asarray(p["v"]) for p in T.parca if p["ad"] in ("ust", "hakama", "tasuki", "palto")]); Q = Q[(Q[:, 1] > ys[0] - .012) & (Q[:, 1] < ys[-1] + .012)]; qa, qr = np.arctan2(Q[:, 0], Q[:, 2] - cz), np.hypot(Q[:, 0], Q[:, 2] - cz); r = np.zeros((nu, nv))
    for i, a in enumerate(A):
        m = np.abs((qa - a + np.pi) % (2 * np.pi) - np.pi) < .06
        for k, y in enumerate(ys): r[i, k] = qr[m & (np.abs(Q[:, 1] - y) < .010 * o)].max(initial=0)
    r = np.where(r > 0, r, np.nanmedian(np.where(r > 0, r, np.nan), 0)); r = gaussian_filter(r, (3, 2), mode=("wrap", "nearest")) + .0055 * o; U, V = np.meshgrid(A, ys, indexing="ij"); t = np.linspace(0, 1, nv)[None]
    kat = np.sin(t * 19 + .9 * np.sin(U * 2)); r = r + .0016 * o * kat; P = np.stack([np.sin(U) * r, V, cz + np.cos(U) * r], -1).reshape(-1, 3); f = K.izgara_yuz(nv, nu, True); f = (f % nu) * nv + f // nu
    f = f if (K.normaller(P, f) * (P - R(0, 0, cz)) * R(1, 0, 1)).sum() > 0 else f[:, ::-1]; W = K.agirlik(P, f, T.Y, T.W, 40); V2, F2, src, ast = K.cift_yuz(P, f, .0050 * o, 1.35)
    T.ekle("kusak", V2, F2, np.where((ast > .2)[:, None], MUR_G, ton(kat.ravel() * .8, MUR, MUR_A, MUR_G)[src]), W[src]); G.hedef["kusak"] = 2200; G.carp.append((P, f)); G.yuzey(P, f, W)


def baldir_levha(G):
    """baldırın önüne oturan levha: deri ağından kesilir"""
    o, T, j = G.o, G.T, G.j; v = T.v; n = nrm(T.n); y0, y1 = G.ay + .16 * (G.diz - G.ay), G.diz - .010 * o
    s = np.where(T.kolW < .05, np.minimum(np.minimum(v[:, 1] - y0, y1 - v[:, 1]) * .25, (n[:, 2] - .20) * .06), -1)
    for sg in (1, -1):
        q, f, W, qn = K.kes(v, T.f, np.where(v[:, 0] * sg > .01, s, -1), T.W, n); q, f, W, qn = K.en_buyuk(q, f, W, qn)[:4]; q = K.duzle(q + nrm(qn) * .0135 * o, f, 14); q = K.kenar_duz(q, f, sig=.006)
        x = q[:, 0] - np.interp(q[:, 1], np.sort(q[:, 1])[::9], gaussian_filter1d(q[np.argsort(q[:, 1]), 0], 40)[::9]); q = q + R(0, 0, 1) * (.0050 * o * np.exp(-(x / (.012 * o)) ** 2))[:, None]                    # ortada sırt
        V2, F2, src, ast = K.cift_yuz(q, f, .0055 * o, 1.2); T.ekle("kavalk", V2, F2, np.where((ast > .6)[:, None], MUR_G, np.where((ast > .2)[:, None], CELIK_A, CELIK)), W[src])
    G.hedef["kavalk"] = 2200


def ten_temiz(G):
    """çıplak kolda yalnız en büyük parça kalır (omuz dibindeki kopuk deri kırıntısı gider)"""
    for q in G.T.parca:
        if q["ad"] == "ten":
            r = K.en_buyuk(q["v"], q["f"], q["c"], q["W"], q["n"], en_az=.5) if q.get("n") is not None else K.en_buyuk(q["v"], q["f"], q["c"], q["W"], en_az=.5); q.update(zip(("v", "f", "c", "W", "n"), r))


def ss_kimono_etek(G):
    o, T, j = G.o, G.T, G.j; dar.tak(G); G.ic(MUR, kol=.36, yaka=.052); G.pantolon(MUR, G.ay + .06 * o, 0, False, False); G.ten_kol(.31, .74); ten_temiz(G); G.ten_kol(1.84, 1.99); G.kolluk(MUR, .66, 1.94, (), pay=.0050)
    baldir_levha(G)
    G.dis(G.kalca - .25 * o, True); G._dn = None; G.yz(); hv = hakama_(G); ust_(G)
    G.capraz_bant(KIZIL, en=.0105, kal=.0040, ad="tasuki"); G.capraz_bant(KIZIL, en=.0105, ters=True, kal=.0050, ad="tasuki")
    tuyler(G, hv); obi(G); G._dn = None; G.yz()
    P, N = G.halka("kordon", G.belY - .004 * o, .0110, .0060, KIZIL); G.halka("kordon", G.belY + .014 * o, .0060, .0050, KIZIL)
    p, X_, Z_ = G._yer(P, N, 24); G.uclar(p + Z_ * .004 * o, X_, Z_, KIZIL, boylar=((-1, .150, .10), (1, .200, .04)), en=.0100); 


if __name__ == "__main__":
    g = sys.argv[1]; os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); G = Kn("ss_kimono_etek", g); ss_kimono_etek(G); G.yaz("ss_kimono_etek", "ozgun"); print("BITTI ss_kimono_etek", g)
