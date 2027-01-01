"""ss_lila_kapusonlu: Fuji Pāka v2 (yalnız kadın) — 2026-12-28. ÖZGÜN TASARIM: mor salkım (fuji) izcisi. Yapı eskisiyle aynı: kısa kollu kapüşonlu + uzun kollu içlik + etekten taşan iç kat + dize kadar şort + uzun baldırlık.
  - salkım moru kapüşonlu, koyu şeritler, ön cep, sırtta salkım arması, metal uçlu bağcıklar
  - ninja takımı: çapraz askı, ön kol sargısı + el üstü levhası, uylukta kunai kılıfı, arkada kese, kordonla bağlı baldırlık, sandalet
python y_ss_lila_kapusonlu.py f"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kanon_k import *
import dar
from y_ss_kabuk_cocuk import ton

H = K.hexc
MOR, MOR_A, MOR_G = H("8672B4"), H("A293CC"), H("56457F"); KOYU, KOYU_A = H("2A2338"), H("3D3452"); ACIK = H("DDD3EE"); KAT, KAT_A, KAT_G = H("CFC5DE"), H("E4DDEE"), H("9A8DB4"); SORT = H("343744"); SARGI_ = H("CFC8B8"); CELIK = H("6B7280"); DERI_ = H("3B2C2A")


def salkim(u, w):
    """mor salkım: aşağı doğru daralan yaprakçık dizisi, üstte iki yaprak"""
    d = np.full(np.shape(u), 9.0)
    for i, (n, y) in enumerate(((3, .46), (4, .27), (3, .08), (4, -.09), (3, -.25), (2, -.40), (3, -.54), (2, -.67), (1, -.79), (1, -.91))):
        r = .108 - .0045 * i
        for k in range(n): x = (k - (n - 1) / 2) * r * 1.95; d = np.minimum(d, np.hypot((u - x) * 1.08, (w - y) * .92) - r * .84)
    for s in (-1, 1): a, b = (u * s - .34) * .88 + (w - .76) * .47, -(u * s - .34) * .47 + (w - .76) * .88; d = np.minimum(d, (np.hypot(a / .34, b / .115) - 1) * .115)
    return d


def govde(G, ad, pay, alt, KOL, renk, sis=0.0, h=.0088, serit=True):
    o, T, j = G.o, G.T, G.j; nz, cz = j["Neck"][2], j["Hips"][2]; kt = lambda p: np.where(p[:, 0] > 0, T.kol_t(p, "Left")[0], T.kol_t(p, "Right")[0])
    B = T.govde_boru(alt - .05, G.belY + .12 * o, lambda y, A: pay * o, sark=.12)
    def alan(p): t = kt(p); g = ss(.25, .85, t) * (np.abs(p[:, 0]) > .12 * o) * ((p[:, 1] > G.belY + .035 * o) | (np.abs(p[:, 0]) > .21 * o)); return Y.smin(T.Y.isaretli(p, 8)[0] - (pay + sis * g) * o, T.boru_uzak(p, B), .012)
    v, f = K.sdf_ag(alan, [-.62, alt - .05, -.34], [.62, 1.45 * o, .36], h=h, yum=1.5, duz=6); v, f = K.kes(v, f, G.boyun - .004 * o - .36 * (v[:, 2] - nz) - v[:, 1]); kolda = lambda v: (np.abs(v[:, 0]) > .13 * o) & ((v[:, 1] > G.belY + .035 * o) | (np.abs(v[:, 0]) > .21 * o)); kol = lambda v: np.where(kolda(v), KOL - kt(v), .5)
    v, f = K.kes(v, f, kol(v)); v, f = K.kes(v, f, np.where(np.abs(v[:, 0]) < .21 * o, v[:, 1] - alt, .05)); v, f = K.en_buyuk(v, f); v = K.kenar_duz(v, f, sig=.007); v = G.it(v, pay * .5, 3); t = np.where(kolda(v), kt(v), 0); n = K.normaller(v, f)
    k_ = np.sin((v[:, 1] + .55 * v[:, 0]) / o * 95) * np.exp(-((v[:, 1] - G.belY - .03 * o) / (.045 * o)) ** 2) * (t < .1) + .8 * np.sin(t * 20 + 4 * v[:, 2] / o) * ss(.25, .5, t) * ss(KOL, KOL - .15, t); v = v + n * (k_ * .0028 * o)[:, None]
    W = K.agirlik(v, f, T.Y, T.W, 30); V2, F2, src, ast = K.cift_yuz(v, f, .0050 * o, 1.35); c = np.where((ast > .6)[:, None], KOYU, (K.komsu(f, len(v)) @ ton(k_ * .45, *renk))[src]); Wp = W[src]
    if serit:                                                                                       # etek, kol ağzı ve omuz şeritleri
        S = np.maximum(np.where(t < .1, .020 * o - (v[:, 1] - alt), -.05), np.where(t > .1, .020 * o - (KOL - t) * .24 * o, -.05)); s2 = np.where(t > .1, .039 * o - (KOL - t) * .24 * o, -.05)
        for s_, r_ in ((S, KOYU_A), (s2, ACIK)):
            q, qf, qW, qn = K.kes(v, f, s_, W, n)
            if s_ is s2: q, qf, qW, qn = K.kes(q, qf, (KOL - kt(q)) * .24 * o - .028 * o, qW, qn)      # tek kesimde dar şerit kesik kesik çıkıyordu
            if len(qf): k0 = len(V2); V2 = np.r_[V2, q + nrm(qn) * .0034 * o]; F2 = np.r_[F2, qf + k0]; c = np.r_[c, np.tile(r_, (len(q), 1))]; Wp = np.r_[Wp, qW]
    T.ekle(ad, V2, F2, c, Wp); G.carp.append((v, f)); G.hedef[ad] = 8500 if serit else 3000; return v, f, W


def baldirlik(G):
    """bacağa oturan uzun baldırlık (kyahan): dizin altından bileğe, üç kordonla bağlı, önde açık renk orta şerit"""
    o, T, j = G.o, G.T, G.j; v = T.v; n = nrm(T.n); y0, y1 = G.ay - .004 * o, G.diz - .012 * o
    for sd, sg in (("Left", 1), ("Right", -1)):
        s = np.where((T.kolW < .05) & (v[:, 0] * sg > .005), np.minimum(v[:, 1] - y0, y1 - v[:, 1]), -1); q, f, W, qn = K.kes(v, T.f, s, T.W, n); q, f, W, qn = K.en_buyuk(q, f, W, qn)[:4]; q = K.duzle(q + nrm(qn) * .0095 * o, f, 8); q = K.kenar_duz(q, f, sig=.006); nn = K.normaller(q, f)
        V2, F2, src, ast = K.cift_yuz(q, f, .0045 * o, 1.3); c = np.where((ast > .2)[:, None], KOYU, np.tile(KOYU_A, (len(V2), 1))); Wp = W[src]; a, b = j[sd + "LowerLeg"], j[sd + "Foot"]; xm = np.interp(q[:, 1], [b[1], a[1]], [b[0], a[0]])
        z, zf, zW, zn = K.kes(q, f, np.where(nn[:, 2] > 0, .0115 * o - np.abs(q[:, 0] - xm), -.05), W, nn); k0 = len(V2); V2 = np.r_[V2, z + nrm(zn) * .0018 * o]; F2 = np.r_[F2, zf + k0]; c = np.r_[c, np.tile(MOR, (len(z), 1))]; Wp = np.r_[Wp, zW]; T.ekle("kaval", V2, F2, c, Wp)
        e = G.kv, G.kW; G.kv, G.kW = q, W; Yq = K.Yuzey(q, f); ek = nrm((b - a)[None])[0]
        for t in (.16, .48, .80): G.giy("kavalb", *Y.halka(T, Yq, a + (b - a) * t, ek, .0085 * o, .0040, na=44, ic=.002)[:2], ACIK)
        G.kv, G.kW = e
    G.hedef.update(kaval=1500, kavalb=140)


def el_levha(G):
    o, T = G.o, G.T; n = nrm(T.n)
    for sd in ("Left", "Right"):
        t = T.kol_t(T.v, sd)[0]; s = np.where((T.v[:, 0] * Y.YON[sd] > .05) & (T.kolW > .35), np.minimum(np.minimum(t - 1.40, 1.80 - t) * .25, (n @ nrm(R(.35 * Y.YON[sd], 1, 0)[None])[0] - .35) * .06), -1); v, f, W, q = K.kes(T.v, T.f, s, T.W, n); v, f, W, q = K.en_buyuk(v, f, W, q)[:4]
        v = K.duzle(v + nrm(q) * .0150 * o, f, 14); v = K.kenar_duz(v, f, sig=.006); V2, F2, src, ast = K.cift_yuz(v, f, .0055 * o, 1.2); T.ekle("plaka", V2, F2, np.where((ast > .2)[:, None], KOYU, np.tile(CELIK, (len(V2), 1))), W[src])
    G.hedef["plaka"] = 900


def ss_lila_kapusonlu(G):
    o, T, j = G.o, G.T, G.j; dar.tak(G); pa = G.diz + .045 * o
    G.ic(KOYU, kol=1.40, yaka=.030); G.pantolon(SORT, pa, .006, False, True); G.ten_bacak(G.ay + .02 * o, pa + .015 * o); G.ten_kol(1.36, 1.99); G.kilif(SARGI_, KOYU); G.kol_sargi(SARGI_, 1.34, 1.93, 9); el_levha(G); baldirlik(G)
    G.dis(G.kalca - .25 * o, True); G._dn = None; G.yz()
    v, f, W = govde(G, "ickat", .0110, G.kalca - .060 * o, .30, (KAT, KAT_A, KAT_G), serit=False)
    v, f, W = govde(G, "ust", .0235, G.kalca - .012 * o, .86, (MOR, MOR_A, MOR_G), sis=.012); G.yuzey(v, f, W); G._dn = None; G.yz()
    G.desen(np.array([0, G.boyun - .270 * o, v[np.abs(v[:, 1] - G.boyun + .27 * o) < .02][:, 2].min()]), .078, salkim, ACIK, ad="ust", yuzey=(v, f), pay=.0062, bol=3); G.hedef["ust"] = 8500
    G.cep(0, G.belY + .022 * o, .135 * o, .070 * o, MOR_A * .97, kapak=False) ; G.capraz_bant(DERI_, en=.022, kal=.0050, toka=True)
    G.kv, G.kW, G.Yt = v, W, K.Yuzey(v, f); G.baslik_inik(MOR, KOYU, boy=.135)
    for a in (-13, 13):                                                                              # metal uçlu bağcık
        G.cizgi(np.linspace(a, a * 1.15, 8), np.linspace(G.boyun - .040 * o, G.boyun - .150 * o, 8), ACIK, .0060, .0040, "bagcik"); G.cizgi(np.linspace(a * 1.15, a * 1.17, 4), np.linspace(G.boyun - .150 * o, G.boyun - .168 * o, 4), CELIK, .0085, .0055, "bagcik")
    P, N = G.halka("kemer", G.kalca - .002 * o, .012, .0060, DERI_); G.bP, G.bN = P, N; G.kese(DERI_ * 1.3, 205)


if __name__ == "__main__":
    g = sys.argv[1]; os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); G = Kn("ss_lila_kapusonlu", g); ss_lila_kapusonlu(G); G.yaz("ss_lila_kapusonlu", "ozgun"); print("BITTI ss_lila_kapusonlu", g)
