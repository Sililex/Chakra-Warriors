"""ss_sunakaze: Sunakaze (erkek + kadın) — 2026-12-29, sıfırdan. Kaynak: refs/kiyafet/col_gezgini/ref.png (kullanıcının ürettirdiği özgün tasarım)
  - bej kısa ceket: sağ kolu geniş ve kiremit kanat desenli, sol kolu yok; çapraz kapanır, üç kiremit bağ; altında file içlik
  - boyunda iki kat petrol yeşili atkı, çatallı iki ucu sırtta sallanır; kiremit kuşak, sol önde düğüm ve iki uzun uç
  - önü açık, sivri etekli bej önlük; sağ kalçada çanta; bol lacivert pantolon, koyu baldır sargısı
  - sol kolda pazı sargısı, ön kolda koyu sargı üstünde dört kiremit levha
python y_ss_sunakaze.py <m|f>"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kanon_k import *
import dar
from scipy.ndimage import gaussian_filter1d
from scipy.interpolate import PchipInterpolator

H = K.hexc
BEJ, BEJ_A, BEJ_G = H("CDB88F"), H("DDCBA6"), H("9C8862"); KIR, KIR_G = H("9C3D2C"), H("6E281D"); PET, PET_A, PET_G = H("1F5654"), H("2C6B67"), H("123836")
LACI, SARGI2 = H("33344C"), H("4A4148"); ICLIK2, FILE2 = H("57494F"), H("2A242A"); CANTA, CANTA_G = H("7E6C57"), H("55473A"); METAL2 = H("B9B2A4"); KOYU = H("302C38")
KOL = 1.66


def ton(h, orta, acik, golge):
    h = np.clip(h, -1, 1)[:, None]; return np.where(h > 0, orta + (acik - orta) * h, orta + (golge - orta) * -h)


def cokgen(noktalar):
    L = [np.asarray(p, float) for p in noktalar]
    def f(u, w):
        u, w = np.asarray(u, float), np.asarray(w, float); son = np.full(u.shape, 9.0)
        for P in L:
            d = np.full(u.shape, 9.0); ic = np.zeros(u.shape, bool)
            for a, b in zip(P, np.roll(P, -1, 0)):
                e = b - a; t = np.clip(((u - a[0]) * e[0] + (w - a[1]) * e[1]) / (e @ e), 0, 1); d = np.minimum(d, np.hypot(u - a[0] - t * e[0], w - a[1] - t * e[1]))
                if a[1] != b[1]: ic ^= ((a[1] > w) != (b[1] > w)) & (u < (b[0] - a[0]) * (w - a[1]) / (b[1] - a[1]) + a[0])
            son = np.minimum(son, np.where(ic, -d, d))
        return son
    return f


# kanat: aşağıdan yelpaze gibi açılan altı tüy
KANAT = cokgen([[(-.75, -.95), (-.75 + 1.75 * r * np.cos(a - .13), -.95 + 1.75 * r * np.sin(a - .13)), (-.75 + 1.9 * b * np.cos(a), -.95 + 1.9 * b * np.sin(a)), (-.75 + 1.75 * r * np.cos(a + .13), -.95 + 1.75 * r * np.sin(a + .13))]
                for a, r, b in ((np.radians(q), r_, b_) for q, r_, b_ in ((8, .45, .72), (24, .52, .88), (40, .58, 1.02), (56, .60, 1.10), (72, .58, 1.04), (88, .50, .90)))])


def sert(G, ad, b, c, w0): G.T.ekle(ad, b[0], b[1], c, np.repeat(w0[None], len(b[0]), 0))
def kt(G, p, sd): return G.T.kol_t(p, sd)[0]


def iclik(G):
    """kolsuz file içlik: karında ve göğüs açıklığında görünür"""
    o, T, j = G.o, G.T, G.j; alt = G.kalca - .02 * o; nz = j["Neck"][2]
    v, f = K.sdf_ag(lambda p: T.Y.isaretli(p, 8)[0] - .0075 * o, [-.26, alt - .04, -.26], [.26, G.boyun + .03, .28], h=.008, yum=1.5, duz=5)
    v, f = K.kes(v, f, G.boyun - .012 * o - v[:, 1]); v, f = K.kes(v, f, v[:, 1] - alt)
    for sd, y_ in Y.YON.items(): v, f = K.kes(v, f, np.where(v[:, 0] * y_ > .08, .135 * o - v[:, 0] * y_ + .25 * np.maximum(G.boyun - .12 * o - v[:, 1], 0), .05))
    v, f = K.en_buyuk(v, f); W = K.agirlik(v, f, T.Y, T.W, 16); V2, F2, src, ast = K.kenarla(v, f, .0030, .010); T.ekle("iclik", V2, F2, ICLIK2, W[src]); G.hedef["iclik"] = 2600; G.carp.append((v, f)); G.yuzey(v, f, W); G.halka_yuz = (v, f, W)
    a = np.arctan2(v[:, 0], v[:, 2] - nz + .01); y = (v[:, 1] - alt) / o; Yi = K.Yuzey(v, f)
    for sg in (1, -1):                                                                     # file: iki yöne eğik ipler, yalnız ön ve yan
        for L in Y.kesit(v, f, np.sin(13 * a + sg * 100 * y)):
            q = L[0]; m = (np.abs(np.arctan2(q[:, 0], q[:, 2] - nz + .01)) < 2.9) & (q[:, 1] < G.boyun - .03 * o)
            if m.all() and len(q) > 10: G.giy("file", *Y.serit(Yi, q, .0022 * o, .0012, False, yum=1.2, adim=.009)[:2], FILE2)
    G.hedef["file"] = 260


def ceket(G):
    o, T, j = G.o, G.T, G.j; nz = j["Neck"][2]; alt = G.belY + .068 * o; a_, b_, c_ = (j["Right" + k] for k in ("UpperArm", "LowerArm", "Hand")); sag = lambda p: (p[:, 0] < -.13 * o) & ((p[:, 1] > alt + .02) | (p[:, 0] < -.20 * o))
    B = T.govde_boru(alt - .06, alt + .20 * o, lambda y, A: .0150 * o, sark=.05)
    def alan(p):
        t = kt(G, p, "Right"); g = ss(.10, KOL, t) * sag(p); d = T.Y.isaretli(p, 8)[0]; q = a_ + np.clip(t, 0, 1)[:, None] * (b_ - a_) + np.clip(t - 1, 0, 1)[:, None] * (c_ - b_)
        kol = np.linalg.norm((p - q + UP * (.016 * g * o)[:, None]), axis=1) - (.052 + .036 * g) * o; kol = np.where(sag(p) & (t > .12), kol, 9)
        return Y.smin(Y.smin(d - (.0135 + .006 * ss(0, .3, t) * sag(p)) * o, T.boru_uzak(p, B), .012), kol, .014)
    v, f = K.sdf_ag(alan, [-.72, alt - .08, -.32], [.30, 1.46 * o, .34], h=.0088, yum=1.5, duz=5); on = lambda v: v[:, 2] > nz + .01
    v, f = K.kes(v, f, G.boyun + .008 * o - .25 * (v[:, 2] - nz) - v[:, 1]); v, f = K.kes(v, f, np.where(sag(v), (KOL - kt(G, v, "Right")) * .24 * o, .05))
    ete = lambda v: alt + o * (-.012 * ss(.02, -.12, v[:, 0] / o) + .022 * ss(-.03, .05, v[:, 0] / o) * ss(nz - .05, nz + .05, v[:, 2]))                                    # alt kenar sağda uzun, solda kısa
    v, f = K.kes(v, f, np.where((v[:, 0] > -.20 * o), v[:, 1] - ete(v), .05))
    a, ax = G.omuz_ek("Left"); e_ = nrm((j["LeftLowerArm"] - a)[None])[0]; b2 = nrm((e_ - UP * 1.15)[None])[0]; m_ = R(-b2[1], b2[0], 0); P0 = a + R(-.012 * o, -.082 * o, 0)
    p_, q_ = (v - a) @ ax + .006 * o, (v - P0) @ m_; k = .030 * o; v, f = K.kes(v, f, np.where(v[:, 0] > .02, -.5 * (p_ + q_ - np.sqrt((p_ - q_) ** 2 + k * k)), .05))
    ny = G.boyun; V_ = cokgen([[(-.005, .03), (.075, .03), (.080, -.075), (.052, -.118), (.020, -.075)]])                                          # göğüs açıklığı: çapraz önün üstünde
    v, f = K.kes(v, f, np.where(on(v), V_(v[:, 0] / o, (v[:, 1] - ny) / o) * o, .05)); v, f = K.en_buyuk(v, f); v = K.kenar_duz(v, f, sig=.011); n = K.normaller(v, f); s_ = sag(v); t = np.where(s_, kt(G, v, "Right"), 0); by = (v[:, 1] - alt) / o
    k_ = np.sin(t * 9 + 26 * v[:, 2] / o) * ss(.3, .9, t) + .8 * np.sin((t - 1) * 32 + 14 * v[:, 2] / o) * np.exp(-((t - .98) / .16) ** 2) + .5 * np.sin(by * 40 + 26 * v[:, 0] / o) * ss(.12, .02, by) * ~s_
    v = v + n * (k_ * .0030 * o)[:, None]; W = K.agirlik(v, f, T.Y, T.W, 30); V2, F2, src, ast = K.cift_yuz(v, f, .0045 * o, 1.35)
    T.ekle("ceket", V2, F2, np.where((ast > .6)[:, None], BEJ_G, ton(k_ * .35, BEJ, BEJ_A, BEJ_G)[src]), W[src]); G.hedef["ceket"] = 6000; G.carp.append((v, f)); G.yuzey(v, f, W); G._kum = (v, f); Yc = K.Yuzey(v, f)
    A, B_ = R(.022, -.080, 0) * o, R(-.062, -.255, 0) * o; u = np.linspace(0, 1, 40); L = A + np.outer(u, B_ - A) + R(0, ny, 0); L = L[L[:, 1] > alt + .004 * o]; tz = Yc.isin(np.c_[L[:, :2], np.full(len(L), .5)], np.tile([0, 0, -1.0], (len(L), 1)), .6)[0]; ok = np.isfinite(tz); L = np.c_[L[:, :2], .5 - tz][ok]
    G.giy("dikis", *Y.serit(Yc, L, .0042 * o, .0030, False, yum=2)[:2], BEJ_G * .75); T_ = nrm((B_ - A)[None])[0]; Xb = R(-T_[1], T_[0], 0)
    for s in (.10, .42, .74):                                                              # üç bağ: kapanışa dik kısa çubuklar
        p = L[int(s * (len(L) - 1))]; q, fi, w, _ = Yc.yakin(p[None]); N = nrm(Yc.al(Yc.n, fi, w))[0]; X_ = nrm((Xb - N * (Xb @ N))[None])[0]; w0 = Y.agirlik_kop(T, q, v, W)[0]; sert(G, "bag", Y.kutu(q[0] + N * .0050 * o, X_, np.cross(N, X_), N, .0230 * o, .0068 * o, .0045 * o, .0030), KIR, w0)
        for x in (-.0165, .0165): sert(G, "bag", Y.kutu(q[0] + X_ * x * o + N * .0098 * o, X_, np.cross(N, X_), N, .0024 * o, .0024 * o, .0012 * o, .0008), KIR_G, w0)
    for l in K.donguler(f):                                                                # kenar dikişi
        if len(l) > 40: q = v[l]; c = Yc.yakin(q - nrm(q - np.roll(q, 9, 0)) * 0)[0]; G.giy("dikis", *Y.serit(Yc, c, .0050 * o, .0024, True, yum=2)[:2], BEJ_G)
    G.hedef.update(dikis=420, bag=160); m = b_ + (c_ - b_) * .10; d = nrm(R(-.30, .22, .92)[None])[0]; tz = Yc.isin((m + d * .4)[None], -d[None], .5)[0][0]; G.desen(m + d * (.4 - tz), .108, KANAT, KIR, ad="desen", yuzey=(v, f), pay=.0022, aci=-38, kal=.0012)
    return v, f, W


def atki(G):
    """omuza oturan iki bol kat + sırtta çatallı iki uç"""
    o, T, j = G.o, G.T, G.j; na = 96; a = np.linspace(0, 2 * np.pi, na, endpoint=False); D = np.stack([np.sin(a), 0 * a, np.cos(a)], 1); nk = j["Neck"]; Yk = K.Yuzey(G.kv, G.Yt.f); G.hedef["atki"] = 2200; O = R(0, G.boyun, nk[2])
    for i, (y0, on_, r0, h, kl, eg) in enumerate(((-.022, .036, .094, .034, .021, .10), (.022, .020, .076, .036, .019, -.09))):
        yy = G.boyun + o * (y0 - on_ * np.cos(a) + eg * .16 * np.sin(a)); mer = np.c_[0 * a, yy, np.full(na, nk[2] + .004)]; t = T.Y.isin(mer, D, .3)[0]; t = np.where(np.isfinite(t), t, .06); r = gaussian_filter1d(np.minimum(np.maximum(t + (.016 - .004 * i) * o, r0 * .80 * o), r0 * 1.12 * o), 5, mode="wrap")
        P = mer + D * r[:, None]; th = np.linspace(0, 2 * np.pi, 26, endpoint=False); pr = []
        for x in a: kv = 1 + .13 * np.sin(3 * th + 2 * x + i) + .08 * np.sin(5 * th - 3 * x); pr.append(np.c_[np.cos(th) * kl * o * kv, np.sin(th) * h * o * kv])
        vv, ff, _ = Y.supur(P, D, np.tile(UP, (na, 1)), np.array(pr), True); G.giy("atki", vv, ff, G.boya(vv, ff, PET if i == 0 else PET_A * .94, .8, .010))
    for x0, L_, gen, kay, r_ in ((.030, .430, .040, .030, PET), (-.018, .340, .036, -.022, PET_A * .92)):                     # uçlar
        nu, nv = 13, 34; s = np.linspace(0, 1, nv); w = np.linspace(-1, 1, nu); Px = x0 + kay * s ** 1.3 + w[:, None] * gen * (.55 + .55 * s); boy = L_ * (1 - .17 * (1 - np.abs(w)) * 1.0)[:, None] * s; Py = G.boyun / o + .012 - boy; q = np.stack([Px * o, Py * o, 0 * Px], 2)
        tb = np.full(q.shape[:2], 9.0)
        for c in G.carp:
            t = K.Yuzey(*c).isin(np.c_[q[..., 0].ravel(), q[..., 1].ravel(), np.full(nu * nv, -.5)], np.tile([0, 0, 1.0], (nu * nv, 1)), .7)[0].reshape(nu, nv); tb = np.minimum(tb, np.where(np.isfinite(t), t, 9))
        z = np.where(tb < 8, -.5 + tb, np.nan); z = np.array([np.interp(np.arange(nv), np.flatnonzero(np.isfinite(l)), l[np.isfinite(l)]) if np.isfinite(l).any() else np.full(nv, -.12) for l in z]); z = np.minimum.accumulate(z, 1); z = gaussian_filter1d(gaussian_filter1d(z, 2, axis=1, mode="nearest"), 1.5, axis=0, mode="nearest")
        z = z - (.014 + (.010 if x0 > 0 else 0) + .005 * np.sin(w[:, None] * 4 + s * 5) * s) * o; k = ss(.02, .22, s); q[..., 2] = z * k + (nk[2] - .082 * o) * (1 - k);   # kökü atkının içinden çıkar
        vv, ff = Y.levha(q[::-1], .0040 * o); G.giy("atki_uc", vv, ff, G.boya(vv, ff, r_, .5, .010))
    G.hedef["atki_uc"] = 900


def onluk(G):
    """kuşağın altından inen önü açık etek: yanlarda sivri, arkada iki dilimli"""
    o, T, j = G.o, G.T, G.j; cz = j["Hips"][2]; pv, pf = G.pant[0], G.pant[3].f; Yp = K.Yuzey(pv, pf); na, nr = 170, 40; dg = np.linspace(26, 346, na); a = np.radians(dg); ust = G.belY - .010 * o
    boy = np.interp(dg, [26, 60, 100, 135, 160, 180, 200, 228, 262, 300, 330, 346], [.150, .235, .345, .270, .330, .250, .330, .270, .370, .250, .300, .165]); boy = boy * o; s = np.linspace(0, 1, nr)
    D = np.stack([np.sin(a), 0 * a, np.cos(a)], 1); O = np.c_[0 * a, 0 * a, np.full(na, cz)]; r = np.zeros((na, nr)); Yy = ust - boy[:, None] * s
    for k in range(nr): t = Yp.isin(O + D * .5 + UP * Yy[:, k:k + 1], -D, .5)[0]; r[:, k] = np.where(np.isfinite(t), .5 - t, 0)
    r = np.maximum.accumulate(r, 1); r = np.maximum(r, gaussian_filter1d(r, 5, axis=0, mode="nearest")); r = gaussian_filter1d(gaussian_filter1d(r, 4, axis=0, mode="nearest"), 2.5, axis=1, mode="nearest"); kv = np.sin(a * 8 + .8 * np.sin(3 * a))[:, None] * s ** 1.2
    r = r + (.011 + .026 * s + .0045 * kv) * o; P = O[:, None] + D[:, None] * r[:, :, None]; P[:, :, 1] = Yy; P = P if True else P[::-1]; vv, ff = Y.levha(P, .0045 * o); e = G.kv, G.kW, G.Yt
    W = K.agirlik(vv, ff, T.Y, T.W, 50); W[:, G.kolI] = 0; W /= W.sum(1, keepdims=True); T.ekle("palto", vv, ff, G.boya(vv, ff, BEJ, .5, .010), W); G.hedef["palto"] = 4200; gv, gf = P.reshape(-1, 3), K.izgara_yuz(na, nr); G.kv, G.kW = vv, W; Yg = K.Yuzey(gv, gf)
    if (Yg.n * np.repeat(D, nr, 0)).sum() < 0: Yg = K.Yuzey(gv, gf[:, ::-1])
    G.giy("biye", *Y.serit(Yg, np.concatenate([P[2, 2:-3], P[2:-2, -3], P[-3, -3:1:-1]]), .0032 * o, .0022, False, yum=.8)[:2], BEJ_G); G.hedef["biye"] = 700; G.carp.append((gv, Yg.f)); G.kv, G.kW, G.Yt = e; return P, dg, (vv, W)


def kusak(G, P, dg, E):
    o, T, j = G.o, G.T, G.j; G.yuzey(*G.halka_yuz); G.hedef["kusak"] = 1100
    for dy, en, kal, eg, c in ((.034, .040, .0165, (.03, .035), 1.0), (.006, .042, .0195, (-.02, -.05), .92), (-.022, .038, .0175, (.02, .03), 1.04)): Pp, N = G.halka("kusak", G.belY + dy * o, en, kal * o, KIR * c, eg, na=110)
    p, X_, Z_ = G._yer(Pp, N, 22); w0 = Y.agirlik_kop(T, p[None], G.kv, G.kW)[0]; c = p + Z_ * .026 * o + UP * .022 * o; sert(G, "dugum", Y.kutu(c, nrm((X_ + UP * .25)[None])[0], UP, Z_, .0190 * o, .0235 * o, .0130 * o, .0095), KIR * 1.06, w0)
    nu, nv = 9, 30; s = np.linspace(0, 1, nv); w = np.linspace(-1, 1, nu)
    for x0, L_, gen, kay, cr in ((.004, .355, .034, .030, 1.0), (-.010, .270, .036, -.050, .90)):                              # iki uzun uç, eğik kesik ağız
        M = c[0] + (x0 + kay * s + w[:, None] * gen * (.42 + .58 * s ** .7)) * o; yy = c[1] - (.012 + (L_ + .030 * w[:, None]) * s) * o; tb = np.full(M.shape, 9.0)
        for q in G.carp[-3:] + [(G.pant[0], G.pant[3].f)] + G.carp[-5:-3]:
            t = K.Yuzey(*q).isin(np.c_[M.ravel(), yy.ravel(), np.full(nu * nv, .55)], np.tile([0, 0, -1.0], (nu * nv, 1)), .7)[0].reshape(nu, nv); tb = np.minimum(tb, np.where(np.isfinite(t), t, 9))
        z = np.where(tb < 8, .55 - tb, -9).max(0); z = np.where(z > -5, z, c[2] - .02); z = gaussian_filter1d(np.maximum(z, z.max() - .10 * o * s - .01), 2.5, mode="nearest"); q = np.stack([M, yy, z + (.012 + (.008 if cr == 1 else 0) + .006 * np.sin(w[:, None] * 4 + 3 * s) * s) * o], 2)
        vv, ff = Y.levha(q, .0045 * o)
        G.giy("uc", vv, ff, G.boya(vv, ff, KIR * cr, .5, .010))
    G.hedef.update(uc=700, dugum=200); i = int(np.argmin(np.abs(dg - 290))); k = 10; p = P[i, k]; Z_ = nrm((p * [1, 0, 1] - R(0, 0, j["Hips"][2]))[None])[0]; X_ = np.cross(UP, Z_); w0 = Y.agirlik_kop(T, p[None], *E)[0]; c = p + Z_ * .013 * o         # sağ kalça çantası
    sert(G, "canta", Y.kutu(c, X_, UP, Z_, .0370 * o, .0430 * o, .0160 * o, .0070), CANTA, w0); sert(G, "canta", Y.kutu(c + UP * .020 * o + Z_ * .0035 * o, X_, UP, Z_, .0385 * o, .0250 * o, .0165 * o, .0060), CANTA * 1.12, w0); sert(G, "canta", Y.kutu(c + UP * .004 * o + Z_ * .0205 * o, X_, UP, Z_, .0045 * o, .0045 * o, .0022 * o, .0015), METAL2, w0)
    G.hedef["canta"] = 200


def sol_kol(G):
    o, T, j = G.o, G.T, G.j; e = G.kv, G.kW, G.Yt; G.kv, G.kW = T.v, T.W; m = (T.kolW[T.f].min(1) > .5) & (T.v[T.f][:, :, 0] > 0).all(1); Yb = K.Yuzey(T.v, T.f[m]); a, b, c = (j["Left" + k] for k in ("UpperArm", "LowerArm", "Hand"))
    ek = nrm((b - a)[None])[0]
    for i, t in enumerate((.50, .585, .67)): G.giy("bant", *Y.halka(T, Yb, a + (b - a) * t, ek, .0270 * o, .0042 + .0008 * (i % 2), na=60, egim=(.05 * (-1) ** i, .07), ic=.002)[:2], KOYU * (1 + .12 * (i % 2)))
    G.kv, G.kW, G.Yt = e; G.kol_sargi(KOYU, 1.02, 1.95, 9, ("Left",), .0050); ek = nrm((c - b)[None])[0]; G.kv, G.kW = T.v, T.W; d0 = R(.80, .25, .55)
    for t in (.24, .41, .58, .75):                                                         # dış yanda üst üste binen dört levha
        m_ = b + (c - b) * t; d = nrm((d0 - ek * (d0 @ ek))[None])[0]; q_ = T.v[(T.kolW > .5) & (T.v[:, 0] > 0)] - m_; h_ = q_ @ ek; q_ = q_ - h_[:, None] * ek; l_ = np.linalg.norm(q_, axis=1); l_ = l_[(np.abs(h_) < .034 * o) & (q_ @ d > .5 * l_) & (l_ < .08)]; r0 = Yb.isin(m_[None], d[None], .2)[0][0]; r = max(np.percentile(l_, 85) if len(l_) else 0, r0 if np.isfinite(r0) else 0, .022 * o); X_ = np.cross(ek, d); A = np.radians(np.linspace(-58, 58, 15)); u = np.array([-.0290, -.012, .010, .0290]) * o * .92
        S = np.stack([m_ + (np.cos(A)[:, None] * d + np.sin(A)[:, None] * X_) * (r + (.0125 + .0040 * (k / 3)) * o) + ek * x for k, x in enumerate(u)], 1)
        vv, ff = Y.levha(S if np.cross(S[1, 0] - S[0, 0], S[0, 1] - S[0, 0]) @ d > 0 else S[::-1], .0055 * o); w0 = Y.agirlik_kop(T, (m_ + d * r)[None], T.v, T.W)[0]; sert(G, "levha", (vv, ff), G.boya(vv, ff, KIR, .4, .010), w0)
        for s_ in (-34, 34): q = np.radians(s_); dn = np.cos(q) * d + np.sin(q) * X_; sert(G, "levha", Y.kutu(m_ + dn * (r + .0160 * o) + ek * .006 * o, np.cross(ek, dn), ek, dn, .0026 * o, .0026 * o, .0016 * o, .0010), METAL2 * .7, w0)
    G.kv, G.kW, G.Yt = e; G.hedef.update(bant=500, levha=260)


def ss_sunakaze(G):
    o = G.o; dar.tak(G, pay=(.0070, .0160, .0190, .0175, .0090)); G.alt(ICLIK2, LACI, kol=0, sargi=SARGI2, pa=.66, bol=.034, yaka=.004); G.ten_kol(-.4, 1.99)
    iclik(G); v, f, W = ceket(G); P, dg, E = onluk(G); kusak(G, P, dg, E); G.yuzey(v, f, W); atki(G); sol_kol(G)


if __name__ == "__main__":
    g = sys.argv[1]; os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); G = Kn("ss_sunakaze", g); ss_sunakaze(G); G.yaz("ss_sunakaze", "ozgun"); print("BITTI", g)
