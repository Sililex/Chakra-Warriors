"""ss_kabuk_cocuk: Kara Sodenashi v2 — 2026-12-28, EN BAŞTAN. Kaynak: Kawaki (refs/anime/kawaki.jpg) + oyundaki tanım
("yeşil tişört ve kahve kemer üstüne dize inen kolsuz mavi palto (açık mavi geniş yaka), siyah kapri").
  - PALTO ("palto"): kolsuz, önü açık, dize inen mavi; çift yüzlü kumaş, yan yırtmaç, düşey kıvrımlar; ön kenarlarda AÇIK MAVİ PERVAZ
    (göğüste geniş, basamakla daralır — referanstaki yaka kırımı)
  - YAKA ("yaka"): ayrı huni dik yaka; boyun döngüsünden yükselir, yukarı açılır, önde çeneye yakın; DIŞI MAVİ, İÇİ AÇIK MAVİ
  - pervazda BEYAZ DÜĞMELER (yaka ucunda + göğüste), yeşil tişört, kahve kemer, siyah kapri
python y_ss_kabuk_cocuk.py <m|f>  → _tmp/kiyafet_bl/ozgun/ss_kabuk_cocuk_<g>.bin, sonra oz_bitir + ayak_bak"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kanon_k import *
import dar

H = K.hexc
MAVI, MAVI_A, MAVI_G, MAVI_D, IC_YUZ = H("2E5A96"), H("3F6EAD"), H("22487B"), H("183559"), H("27497A")
AMAVI, AMAVI_G = H("B3C7E6"), H("8FA4C6")
YESIL, SIYAH, KAHVE, BEYAZ_ = H("4F7A3A"), H("1C1B20"), H("5C3A22"), H("EEEEF0")
sar = lambda a: np.mod(a + np.pi, 2 * np.pi) - np.pi


def ton(h, orta, acik, koyu, derin=None):
    k, a = ss(-.15, -.55, h)[:, None], ss(.35, .75, h)[:, None]; c = orta * (1 - k) + koyu * k; c = c * (1 - a) + acik * a
    if derin is not None: d = ss(-.65, -.95, h)[:, None]; c = c * (1 - d) + derin * d
    return c


def kivrim(a, y, y0, y1, tohum):
    """düşey kumaş kıvrımları (-1..1); yukarıda sığ, etekte derin"""
    r = np.random.RandomState(tohum); g = ss(y0, y1, y); h = np.zeros(len(a))
    for c in np.linspace(-np.pi, np.pi, 13, endpoint=False):
        c = c + r.uniform(-.12, .12); en = r.uniform(.10, .17); bas = r.uniform(0, .40); kay = r.uniform(-.10, .10); d = sar(a - c - kay * g) / (en * (1 + .4 * g))
        h += (1 if r.rand() < .6 else -1) * np.exp(-d * d) * ss(bas, bas + .45, g) * r.uniform(.6, 1.0)
    return np.clip(h, -1, 1)


def palto(G):
    o, T, j = G.o, G.T, G.j; nz = j["Neck"][2]; cz = j["Hips"][2]; et = G.diz - .005 * o; bel = G.belY; kol = .26; kd = 1 if G.g == "m" else .90
    B = T.govde_boru(et - .05, 1.17 * o, lambda y, A: (.022 - .005 * np.exp(-((y - bel) / (.07 * o)) ** 2) + .030 * ss(bel - .02, et, y)) * o, sark=.10)
    def alan(p):
        d, fi, w = T.Y.isaretli(p, 8); kw = T.Y.al(T.kolW, fi, w); t = np.where(p[:, 0] > 0, T.kol_t(p, "Left")[0], T.kol_t(p, "Right")[0])
        pay = .0170 + .006 * np.exp(-((t - kol + .02) / .07) ** 2) * ss(.2, .6, kw)
        return Y.smin(d - pay * o + .3 * kw * ss(kol + .10, kol + .20, t), T.boru_uzak(p, B), .016)
    v, f = K.sdf_ag(alan, [-.62, et - .06, -.36], [.62, 1.45 * o, .38], h=.0090, yum=1.5, duz=6)
    yk = lambda v: G.boyun + .002 * o - .30 * (v[:, 2] - nz)
    v, f = K.kes(v, f, yk(v) - v[:, 1])                                                                # boyun ağzı (yaka buradan yükselir)
    s0 = G.evi, G.koltuk; G.evi, G.koltuk = .030, (.092 if G.g == "m" else .070)
    for sd, y_ in Y.YON.items(): v, f = K.kes(v, f, np.where(v[:, 0] * y_ > .04, G.kol_evi(v, sd), .05))
    G.evi, G.koltuk = s0
    on = lambda y: np.interp(y, [et, G.kalca, bel, 1.24 * o, 1.40 * o], np.array([.120, .090, .070, .082, .086]) * kd * o)
    v, f = K.kes(v, f, np.where(v[:, 2] > cz, np.abs(v[:, 0]) - on(v[:, 1]), .05))                      # önü açık
    yy = G.kalca - .02 * o
    v, f = K.kes(v, f, np.where((np.abs(v[:, 0]) > .07) & (v[:, 1] < yy), np.abs(v[:, 2] - cz - .010) - .003 * o - .060 * np.maximum(yy - v[:, 1], 0), .05))   # yan yırtmaç
    v, f = K.en_buyuk(v, f); v = K.kenar_duz(v, f, sig=.008); v = G.it(v, .0085, 3)
    a = np.arctan2(v[:, 0], v[:, 2] - cz); h = kivrim(a, v[:, 1], 1.20 * o, et, 4); gb = ss(1.24 * o, bel, v[:, 1]); alt = ss(bel, et, v[:, 1])
    n = K.normaller(v, f); v = v + n * ((h * (.0025 * gb + .0100 * alt)) * o)[:, None]; v = K.duzle(G.it(v, .0068, 2), f, 2)
    a = np.arctan2(v[:, 0], v[:, 2] - cz); uc = et + .020 * o * ss(-.2, .6, np.cos(a)) + .003 * o * np.sin(a * 4 + .7)        # ön etek bir tık kısa
    v, f, h = K.kes(v, f, v[:, 1] - uc, h); v, f, h = K.en_buyuk(v, f, h)[:3]
    W = K.agirlik(v, f, T.Y, T.W, 45); hp = np.zeros(W.shape[1]); hp[T.P.i("Hips")] = 1; a = np.arctan2(v[:, 0], v[:, 2] - cz)
    ob = (ss(G.kalca + .03 * o, G.kalca - .10 * o, v[:, 1]) * (.38 + .42 * np.exp(-(v[:, 0] / (.060 * o)) ** 2)) * np.where(np.cos(a) < 0, 1, .45))[:, None]; W = W * (1 - ob) + hp * ob
    # açık mavi pervaz: ön kenardan içe bant; göğüste geniş, 1.19 o'da basamakla daralır
    ben = np.where(v[:, 1] > 1.19 * o, .052, .030) * kd * o; ben = gaussian_filter1d_y(v, ben)
    V2, F2, src, ast = K.cift_yuz(v, f, .0050 * o, 1.35); c = ton(h * (.35 + .65 * ss(bel + .15, G.kalca, v[:, 1])), MAVI, MAVI_A, MAVI_G, MAVI_D); c = K.komsu(f, len(v)) @ c
    c = np.where((ast > .6)[:, None], IC_YUZ, np.where((ast > .2)[:, None], MAVI_A, c[src]))
    sp = np.where(v[:, 2] > cz, ben - (np.abs(v[:, 0]) - on(v[:, 1])), -.05)                          # pervaz: ayrı ince kat, keskin kenar
    c = np.where(((ast > .2) & (ast < .6) & (sp[src] > -.004 * o))[:, None], AMAVI, c)                # ön kenarın kıvrımı da pervaz renginde
    nv_ = K.normaller(v, f); pq, pf_, pW, pn, ph = K.kes(v, f, sp, W, nv_, h); pq = pq + nrm(pn) * .0016 * o
    cp = ton(ph * .5, AMAVI, AMAVI * 1.04, AMAVI_G); m0 = len(V2)
    V2 = np.r_[V2, pq]; F2 = np.r_[F2, pf_ + m0]; c = np.r_[c, cp]; Wp = np.r_[W[src], pW]
    pv = sp > 0
    T.ekle("palto", V2, F2, c, Wp); G.carp.append((v, f)); G.yuzey(v, f, W); G.hedef["palto"] = 10000
    return v, f, W, on, pv, yk


def gaussian_filter1d_y(v, ben):
    """basamak kenarını 1 cm yumuşat (y'ye göre)"""
    i = np.argsort(v[:, 1]); b = ben[i].astype(float); y = v[i, 1]; out = np.empty_like(b); k = .010
    cs = np.searchsorted(y, y - k), np.searchsorted(y, y + k); c = np.r_[0, np.cumsum(b)]; out = (c[cs[1]] - c[cs[0]]) / np.maximum(cs[1] - cs[0], 1)
    r = np.empty_like(out); r[i] = out; return r


def yaka(G, pv, pf, on, yk):
    """huni dik yaka: paltonun boyun ağzındaki gerçek yarıçaptan yükselir, yukarı ve dışa açılır; önde (çeneye doğru) yüksek"""
    o, T, j = G.o, G.T, G.j; N = j["Neck"]; nz = N[2]; kd = 1 if G.g == "m" else .92
    # palto boyun ağzı: kenar halkalarından yarıçap(açı)
    ay = np.arctan2(pv[:, 0], pv[:, 2] - nz); yr = yk(pv); yak = np.abs(pv[:, 1] - yr) < .012 * o
    a0 = np.arcsin(np.clip((on(G.boyun) + .002 * o) / (.080 * o), -1, 1)) + .05                       # öndeki açıklık (palto önü kadar)
    nu, nv = 120, 22; U = np.linspace(a0, 2 * np.pi - a0, nu); S = np.linspace(0, 1, nv)
    rb = np.empty(nu)
    for i, u in enumerate(U):
        m = yak & (np.abs(sar(ay - u)) < .10); rb[i] = np.percentile(np.hypot(pv[m, 0], pv[m, 2] - nz), 85) if m.sum() > 3 else np.nan
    ok = np.isfinite(rb); rb = np.interp(U, U[ok], rb[ok]); rb = np.convolve(np.r_[rb[:3][::-1], rb, rb[-3:][::-1]], np.ones(7) / 7, "valid")
    UU, SS = np.meshgrid(U, S, indexing="ij"); onluk = np.cos(UU)                                        # 1 önde, -1 arkada
    uc = ss(.0, .30, np.minimum(UU - a0, 2 * np.pi - a0 - UU))                                          # ön uçlara yakın 0
    boy = (.070 + .028 * ss(-.2, .9, onluk)) * kd * o * (.86 + .14 * uc)                               # önde çeneye doğru yüksek
    acil = (.014 + .016 * ss(-.2, .9, onluk)) * kd * o * SS ** 1.25 + .012 * kd * o * (1 - uc) * SS     # yukarı açılır; uçta dışa devrilir
    R0 = rb[:, None] + .004 * o + acil
    x = np.sin(UU) * R0; z = nz + np.cos(UU) * R0; yb = G.boyun + .002 * o - .30 * (z - nz) - .004 * o
    y = yb + boy * SS - .010 * o * (1 - uc) * SS ** 2                                                  # uç köşe yuvarlanır
    P = np.stack([x, y, z], -1).reshape(-1, 3)
    f = K.izgara_yuz(nv, nu, False); f = (f % nu) * nv + f // nu
    nn = K.normaller(P, f); d_ = P - N; d_[:, 1] = 0
    if (nn * d_).sum() < 0: f = f[:, ::-1]
    P = K.duzle(P, f, 2)
    W = K.agirlik(P, f, T.Y, T.W, 30); A = T.P; ek = np.zeros(W.shape[1]); s_ = SS.ravel()
    ek[A.i("Neck")] = .30; ek[A.i("UpperChest")] = .70; b = (.55 + .35 * s_)[:, None]; W = W * (1 - b) + ek * b
    kol_ = [x_ for x_, ad in enumerate(A.ad) if "Arm" in ad or "Hand" in ad]; W[:, kol_] *= .2; W /= W.sum(1, keepdims=True)
    V2, F2, src, ast = K.cift_yuz(P, f, .0060 * o, 1.4)
    kv = ss(.92, 1.0, s_) * .6                                                                          # dış yüzde ağız kenarı hafif aydınlık
    c_dis = MAVI * (1 - kv[:, None]) + MAVI_A * kv[:, None]; c_ic = AMAVI * (.92 + .08 * s_)[:, None]
    c = np.where((ast > .6)[:, None], c_ic[src], np.where((ast > .2)[:, None], AMAVI, c_dis[src]))
    T.ekle("yaka", V2, F2, c, W[src]); G.carp.append((P, f)); G.hedef["yaka"] = 3200
    return P, f, W


def dugmeler(G, pv, pf, on, yP, yF):
    o = G.o; kd = 1 if G.g == "m" else .90; n_ = K.normaller(pv, pf); cz = G.j["Hips"][2]
    hedef = []
    for a in (-1, 1):
        for y, ek in ((1.300, .030), (1.215, .030), (1.120, .016)): hedef.append((a, y * G.o, ek))
    for a, y, ek in hedef:
        m = (pv[:, 2] > cz) & (pv[:, 0] * a > 0); x0 = a * (on(y) + ek * kd * o)
        i = np.argmin(np.where(m, (pv[:, 0] - x0) ** 2 + (pv[:, 1] - y) ** 2, 9)); q = pv[i]; Z_ = nrm(n_[i][None])[0]
        if Z_[2] < 0: Z_ = -Z_
        X_ = nrm(np.cross(UP, Z_)[None])[0]; Yy = np.cross(Z_, X_); G.disk(q + Z_ * .0050 * o, X_, Yy, Z_, .0080 * o, .0045, BEYAZ_)
    yn = K.normaller(yP, yF); N = G.j["Neck"]                                                           # yaka ucu (iç yüz) düğmeleri
    for a in (-1, 1):
        d = yP - N; m = (yP[:, 0] * a > 0) & (d[:, 2] > 0); s = yP[:, 1]
        i = np.argmax(np.where(m, s - 4 * np.abs(np.abs(yP[:, 0]) - (on(G.boyun) + .030 * o)), -9)); q = yP[i]
        Z_ = yn[i] * (1 if (yn[i] * (q - N))[[0, 2]].sum() < 0 else -1); Z_ = nrm(Z_[None])[0]                 # içe bakan yüz
        q = q - UP * .018 * o; X_ = nrm(np.cross(UP, Z_)[None])[0]; Yy = np.cross(Z_, X_); G.disk(q + Z_ * .0065 * o, X_, Yy, Z_, .0075 * o, .0040, BEYAZ_)


def ss_kabuk_cocuk(G):
    o, T, j = G.o, G.T, G.j; son = lambda ad: [q for q in T.parca if q["ad"] == ad][-1]
    dar.tak(G); G.ten_kol(.40, 1.99); G.ten_bacak(G.ay + .010 * o, G.ay + .45 * (G.diz - G.ay))
    G.ic(YESIL, kol=.46, yaka=.012)
    hem = G.ay + .40 * (G.diz - G.ay); G.pantolon(SIYAH, hem, 0, False, False)
    G.dis(G.kalca - .25 * o, True); G._dn = None; G.yz(); G.kemer(KAHVE, .030, -.030)
    pv, pf, W, on, pmask, yk = palto(G)
    yP, yF, _ = yaka(G, pv, pf, on, yk)
    dugmeler(G, pv, pf, on, yP, yF)


if __name__ == "__main__":
    g = sys.argv[1]; os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); G = Kn("ss_kabuk_cocuk", g); ss_kabuk_cocuk(G); G.yaz("ss_kabuk_cocuk", "ozgun"); print("BITTI ss_kabuk_cocuk", g)
