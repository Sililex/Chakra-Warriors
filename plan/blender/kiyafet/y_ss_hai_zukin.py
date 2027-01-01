"""ss_hai_zukin: Haiiro Zukin (erkek + kadın) — 2026-12-29, sıfırdan. Kaynak: refs/kiyafet/fan_erkek/ref.png (kullanıcının fan art'ı)
  - açık gri, önü fermuarlı kapüşonlu üst (fermuar eteğe yakın açılır, kapüşon boynu sarıp sırta yatar), lacivert bol kısa kol
  - bilekten dirsek altına düz koyu kolluk; baldır boyu koyu kahve pantolon; sağ uylukta lacivert çizgili beyaz sargı; siyah sandalet (ayak_bak)
python y_ss_hai_zukin.py <m|f>"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kanon_k import *
import dar
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import gaussian_filter1d

H = K.hexc
GRI, GRI_A, GRI_G = H("C3C4CA"), H("D3D4D9"), H("8E8D97"); LACI, LACI_A, LACI_G = H("34324A"), H("423F5A"), H("222033")
PANT = H("302C27"); KOLL = H("3E3E42"); BEYAZ = H("E4E2DF"); FERM = H("45464D"); ASTAR = H("8F857F"); ICLIK = H("1E1D24")
KOL = .88                                                                          # kol ağzı (0 omuz, 1 dirsek)


def ton(h, orta, acik, golge):
    h = np.clip(h, -1, 1)[:, None]; return np.where(h > 0, orta + (acik - orta) * h, orta + (golge - orta) * -h)


def govde(G):
    """bol gövde + geniş kısa kol tek ağ; kol omuz dikişinden ayrı renk, keskin sınırla kesilir"""
    o, T, j = G.o, G.T, G.j; nz = j["Neck"][2]; alt = G.kalca - .075 * o
    kt = lambda p: np.where(p[:, 0] > 0, T.kol_t(p, "Left")[0], T.kol_t(p, "Right")[0])
    kolda = lambda p: (np.abs(p[:, 0]) > .13 * o) & ((p[:, 1] > G.belY + .04 * o) | (np.abs(p[:, 0]) > .22 * o))
    B = T.govde_boru(alt - .05, G.belY + .16 * o, lambda y, A: (.017 + .010 * ss(G.belY, alt, y)) * o, sark=.14)
    def alan(p):
        g = np.clip((kt(p) - .20) / (KOL - .20), 0, 1.25) * kolda(p); return Y.smin(T.Y.isaretli(p, 8)[0] - (.0145 + .0200 * g) * o, T.boru_uzak(p, B), .014)
    v, f = K.sdf_ag(alan, [-.62, alt - .05, -.34], [.62, 1.45 * o, .36], h=.0085, yum=1.5, duz=6)
    v, f = K.kes(v, f, G.boyun + .001 * o - .32 * (v[:, 2] - nz) - .046 * o * np.exp(-(v[:, 0] / (.034 * o)) ** 2) * (v[:, 2] > nz) - v[:, 1])       # yaka önde V'ye iner
    v, f = K.kes(v, f, np.where(kolda(v), (KOL - kt(v)) * .24 * o, .05)); v, f = K.kes(v, f, np.where(np.abs(v[:, 0]) < .22 * o, v[:, 1] - alt, .05))
    yar = lambda v: np.where(v[:, 2] > nz, np.abs(v[:, 0]) - .34 * np.maximum(alt + .085 * o - v[:, 1], 0) - np.where(v[:, 1] < alt + .085 * o, 0, -.05), .05)
    v, f = K.kes(v, f, yar(v)); v, f = K.en_buyuk(v, f); v = K.kenar_duz(v, f, sig=.006); v = G.it(v, .0070, 3)
    t = np.where(kolda(v), kt(v), 0); n = K.normaller(v, f); by = (v[:, 1] - G.belY) / o; an = np.arctan2(v[:, 0], v[:, 2] - nz)
    k_ = np.sin(by * 78 + 2.6 * np.abs(v[:, 0]) / o * 6 + .8 * np.sin(an * 3)) * np.exp(-((by - .01) / .055) ** 2) * (t < .1)                          # bel kırışığı
    k_ += .55 * np.sin(an * 7 + by * 14) * ss(.02, -.10, by) * (t < .1) + .9 * np.sin(t * 17 + 34 * v[:, 2] / o) * ss(.15, .45, t) * ss(KOL, KOL - .12, t)
    v = v + n * (k_ * .0034 * o)[:, None]; v = K.duzle(v, f, 1); W = K.agirlik(v, f, T.Y, T.W, 30); n = K.normaller(v, f)
    ks = np.full(len(v), -.1)                                                          # > 0: kol. Omuz düzlemi + koltuk altından kolla gövdenin ortasına inen düzlem
    for sd, y_ in Y.YON.items():
        a, ax = G.omuz_ek(sd); e_ = nrm((j[sd + "LowerArm"] - a)[None])[0]; b_ = nrm((e_ - UP * 1.15)[None])[0]; m_ = R(-b_[1] * y_, b_[0] * y_, 0); P0 = a + R(-.004 * y_ * o, -.075 * o, 0)
        p_, q_ = (v - a) @ ax - .004 * o, (v - P0) @ m_; k = .020 * o; sm = .5 * (p_ + q_ - np.sqrt((p_ - q_) ** 2 + k * k)); ks = np.where(v[:, 0] * y_ > .02, sm, ks)
    for ad, s_, renk, koyu in (("ust", -ks, (GRI, GRI_A, GRI_G), GRI_G), ("kol", ks, (LACI, LACI_A, LACI_G), LACI_G)):
        q, qf, qW, qk = K.kes(v, f, s_, W, k_[:, None])
        V2, F2, src, ast = K.cift_yuz(q, qf, .0045 * o, 1.3); T.ekle(ad, V2, F2, np.where((ast > .6)[:, None], koyu, ton(qk[:, 0] * .45, *renk)[src]), qW[src])
        G.hedef[ad] = 5200 if ad == "ust" else 2600
    on = (v[:, 2] > nz) & (t < .1); ust = v[on & (np.abs(v[:, 0]) < .012 * o), 1].max()
    G.carp.append((v, f)); G.yuzey(v, f, W); Yq = K.Yuzey(v, f); ys = np.linspace(alt + .088 * o, ust - .004 * o, 60)                                      # fermuar: patı + dişleri + iki yan dikişi
    P = Yq.yakin(np.c_[0 * ys, ys, np.interp(ys, *(lambda q: (q[np.argsort(q[:, 1]), 1], q[np.argsort(q[:, 1]), 2]))(v[on & (np.abs(v[:, 0]) < .010 * o)]))])[0]; P[:, 0] = 0; P = gaussian_filter1d(P, 2.0, axis=0, mode="nearest")
    for ad, dx, en, kal, r_, hd in (("pat", 0, .0230, .0030, GRI * .90, 500), ("fermuar", 0, .0085, .0056, FERM, 400), ("fermuar", -.0145, .0022, .0026, GRI_G, 400), ("fermuar", .0145, .0022, .0026, GRI_G, 400)):
        G.giy(ad, *Y.serit(Yq, P + R(dx * o, 0, 0), en * o, kal, False, yum=1.0)[:2], r_); G.hedef[ad] = hd
    kc = (KOL - np.where(kolda(v), kt(v), 9)) * .24 * o - .016 * o
    for F_, en, r_ in ((ks, .0042, LACI_G), (kc, .0030, LACI_G), (np.where(np.abs(v[:, 0]) < .22 * o, v[:, 1] - alt - .016 * o, .2), .0026, GRI_G)):                # omuz, kol ağzı ve etek dikişleri
        for q in Y.kesit(v, f, F_):
            Q = q[0]; kapali = np.linalg.norm(Q[0] - Q[-1]) < .012
            if F_ is not kc and F_ is not ks: tut = np.ones(len(Q), bool)
            else:                                                                        # koltuk altında dikiş görünmez; kıvrımda ip gibi sarkıyordu
                c, fi, bw, _ = Yq.yakin(Q); tut = Q[:, 1] > a[1] - .058 * o if F_ is ks else Yq.al(ks[:, None], fi, bw)[:, 0] > .022 * o
            if not tut.all():
                kapali = False; b0 = int(np.argmin(tut)); Q, tut = np.roll(Q, -b0, 0), np.roll(tut, -b0); k0 = np.flatnonzero(np.diff(np.r_[0, tut.astype(int), 0])).reshape(-1, 2)
                if not len(k0): continue
                u0, u1 = k0[np.argmax(k0[:, 1] - k0[:, 0])]; Q = Q[u0:u1]
            if len(Q) > 12 and np.linalg.norm(np.diff(Q, axis=0), axis=1).sum() > .08: G.giy("dikis", *Y.serit(Yq, Q, en * o, .0022, bool(kapali), yum=1.5)[:2], r_)
    G.hedef["dikis"] = 420; G._kum = (v, f); return v, f, W, ust


def kapuson(G, v, f, W, ust):
    """boynu saran, önde fermuarın başında birleşen, sırta torba gibi yatan kapüşon: açıya göre dört noktalı kesit"""
    o, j = G.o, G.j; nk = j["Neck"]; Yc = K.Yuzey(v, f); Nv = K.normaller(v, f); na, nr = 96, 26
    L = max(([l for l in K.donguler(f)]), key=lambda l: v[l][:, 1].mean()); E0 = v[L]; a0 = np.arctan2(E0[:, 0], E0[:, 2] - nk[2]); s_ = np.argsort(a0)
    A = np.linspace(.035, 2 * np.pi - .035, na); aw = (A + np.pi) % (2 * np.pi) - np.pi
    E = np.stack([np.interp(aw, a0[s_], E0[s_, c], period=2 * np.pi) for c in range(3)], 1); E = gaussian_filter1d(E, 1.6, axis=0, mode="nearest")
    D = np.stack([np.sin(A), 0 * A, np.cos(A)], 1); w = .5 - .5 * np.cos(A); w2 = w ** 2
    def yuzde(P, y):                                                              # kumaşın y kadar dışına oturt
        c, fi, bw, _ = Yc.yakin(P); return c + nrm(Yc.al(Nv, fi, bw)) * np.asarray(y)[:, None]
    E = E - D * ((.004 + .010 * w) * o)[:, None]; A_ = E - D * .004 * o - UP * .012 * o
    B_ = E + D * (.004 + .010 * w)[:, None] * o + UP * ((.006 + .036 * w) * o)[:, None]
    B2 = B_ + D * (.009 + .011 * w)[:, None] * o - UP * (.005 * o)
    C_ = yuzde(E + D * ((.022 + .024 * w) * o)[:, None] - UP * ((.018 + .062 * w2) * o)[:, None], (.0085 + .019 * w2) * o)
    Dn = yuzde(E + D * ((.032 + .020 * w) * o)[:, None] - UP * ((.034 + .125 * w2 * w) * o)[:, None], (.0035 + .004 * w) * o)
    s = np.array([0, .20, .38, .70, 1.0]); G_ = PchipInterpolator(s, np.stack([A_, B_, B2, C_, Dn]))(np.linspace(0, 1, nr))            # nr x na x 3
    G_ = gaussian_filter1d(gaussian_filter1d(G_, 1.0, axis=0, mode="nearest"), 1.4, axis=1, mode="nearest"); G_ = G_.transpose(1, 0, 2)
    q = G_.reshape(-1, 3); c, fi, bw, _ = Yc.yakin(q); nn = nrm(Yc.al(Nv, fi, bw)); sd = ((q - c) * nn).sum(1); ic_ = np.tile(np.arange(nr) > nr * .45, na)
    q = q + nn * (np.maximum(.0035 * o - sd, 0) * ic_ * (np.linalg.norm(q - c, axis=1) < .03))[:, None]
    n0 = np.tile(np.linspace(0, 1, nr), na); A2 = np.repeat(A, nr); kv = (np.sin(A2 * 7 + n0 * 6) + 1.5 * np.sin(n0 * 15 + 1.6 * np.cos(A2 * 3))) * (.25 + .75 * np.repeat(w, nr)) * ss(.28, .5, n0) * ss(1.0, .86, n0)
    q = q + nrm(q - (nk + UP * -.02)) * (kv * .0026 * o)[:, None]; vv, ff = Y.levha(q.reshape(na, nr, 3), .0060 * o); Wq = Y.agirlik_kop(G.T, vv, G.kv, G.kW)
    Wq[:, G.kolI] *= .35; Wq /= Wq.sum(1, keepdims=True); k = len(vv) // (na * nr)
    r = G.boya(vv, ff, GRI, .5, .010); G.T.ekle("kapuson", vv, ff, r, Wq); G.hedef["kapuson"] = 3800
    e = G.kv, G.kW; G.kv, G.kW = vv, Wq                                            # ağız kıvrımının dikişi
    P = q.reshape(na, nr, 3)[:, int(nr * .30)]; Nq = nrm(P - (nk + UP * -.05 * o)); m = np.arange(4, na - 4)
    G.kv, G.kW = e
    p = v[(np.abs(v[:, 0]) < .012 * o) & (v[:, 2] > nk[2])]; p = p[np.argmax(p[:, 1])]                                              # fermuar çekeceği
    Z_ = nrm(R(0, .25, 1)[None])[0]; X_ = R(1, 0, 0); Up = np.cross(Z_, X_)
    for bx in ((p - UP * .030 * o + Z_ * .006 * o, .0055, .0075, .0030), (p - UP * .049 * o + Z_ * .006 * o, .0034, .0125, .0018)): G.giy("cekecek", *Y.kutu(bx[0], X_, Up, Z_, bx[1] * o, bx[2] * o, bx[3] * o, .0010), FERM * 1.25)
    G.hedef["cekecek"] = 200


def ss_hai_zukin(G):
    o, T, j = G.o, G.T, G.j; pa = G.ay + .46 * (G.diz - G.ay)
    dar.tak(G, pay=(.0170, .0165, .0140, .0125, .0080)); G.ic(ICLIK, kol=.30, yaka=.010); G.pantolon(PANT, pa, bol=.004); G.ten_kol(.70, 1.99); G.ten_bacak(G.ay + .02 * o, pa + .015 * o)
    for t, en, r, kal in ((.36, .034, BEYAZ, .0040), (.43, .034, BEYAZ * .97, .0046), (.50, .026, LACI, .0056), (.56, .034, BEYAZ, .0044)): G.uyluk_bant("Right", (t,), en, r, kal=kal, egim=.05)
    G.kolluk(KOLL, 1.20, 1.94, (), pay=.0075)
    G.dis(G.kalca - .25 * o, True); G._dn = None; G.yz(); v, f, W, ust = govde(G); G._dn = None; G.yz(); G.yuzey(v, f, W); kapuson(G, v, f, W, ust)


if __name__ == "__main__":
    g = sys.argv[1]; os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); G = Kn("ss_hai_zukin", g); ss_hai_zukin(G); G.yaz("ss_hai_zukin", "ozgun"); print("BITTI", g)
