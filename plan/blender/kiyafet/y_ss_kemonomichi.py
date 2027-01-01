"""ss_kemonomichi: Kemonomichi (erkek + kadın) — 2026-12-29. Kaynak: refs/kiyafet/ai/c1aa48fa (kullanıcının ürettirdiği görsel), yalnız kıyafet
  - bordo kolsuz yelek: V önü pirinç levha tokayla kapanır, altı açılır; ucu sivri ve yırtık etek, kenarı ton üstü dikişli, sol göğüste üç krem pençe izi
  - omuzlara yayılan koyu kabarık kürk (uçları açık), fitilli koyu içlik, sağ pazıda BOŞ köy plakası (kural 29)
  - ön kolda koyu şerit sargı + parmaksız eldiven ve deri bilek kayışı, yan cepli bol koyu pantolon, koyu baldır sargısı
python y_ss_kemonomichi.py <m|f>"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kanon_k import *
import dar
from scipy.ndimage import gaussian_filter1d as gf
from scipy.spatial import cKDTree

H = K.hexc
YOS, YOS_A, YOS_G = H("58212A"), H("6A2A33"), H("35131A"); KREM_ = H("E3D3B0"); DIK = H("85484A"); KUM_, KES_ = H("9A7E66"), H("2E2726"); ICL, ICL_G = H("2B2A30"), H("1A191D"); PAN, PAN_A, PAN_G = H("302C2F"), H("3B3639"), H("1E1B1E"); DERI_ = H("5A4638"); PIR = H("A98644"); SARG = H("2E2A2E"); MET = H("AEB2BA")
TH = np.linspace(0, 2 * np.pi, 8, endpoint=False); RNG = np.random.default_rng(29)


def pence(u, w):
    """sol omuzdan sağ alta inen üç paralel yırtık: uçları sivri, kenarları çentikli"""
    ca, sa = np.cos(.62), np.sin(.62); x, y = u * ca + w * sa, -u * sa + w * ca; r = 9.0 * np.ones_like(u)
    for y0, x0, b in ((.42, .06, .74), (0.0, .0, .82), (-.42, -.04, .70)):
        q = np.clip((x - x0) / b, -1, 1); en = .115 * (1 - np.abs(q) ** 1.7) * (1 + .30 * np.sin(x * 23 + y0 * 9) + .18 * np.sin(x * 51)); r = np.minimum(r, np.maximum(np.abs(y - y0 - .03 * np.sin(x * 7 + y0)) - en, np.abs(x - x0) - b))
    return r


def ip(G, L, N, en, kal, c, W, ad="biye", kapali=False):
    tg = nrm(np.gradient(L, axis=0)); N = nrm(N - tg * (N * tg).sum(1, keepdims=True)); vv, ff, _ = Y.supur(L, N, np.cross(tg, N), np.array([np.c_[np.cos(TH) * en, np.sin(TH) * kal] * G.o] * len(L)), kapali); G.T.ekle(ad, vv, ff, c, Y.agirlik_kop(G.T, vv, *W))


def iclik(G):
    """kolun açık yeri: dirseğin üstünden aşağısı deri; içlik kolu fitilli"""
    T = G.T; t = np.where(T.v[:, 0] > 0, T.kol_t(T.v, "Left")[0], T.kol_t(T.v, "Right")[0]); v, f, W, n = K.kes(T.v, T.f, np.where(T.kolW > .5, np.minimum(1.99 - t, t - .58) * .2, -.05), T.W, T.n); T.ekle("ten", v + nrm(n) * .0004, f, TEN, W, nrm(n))
    s_ = np.where(T.kolW > .12, np.minimum(.68 - t, T.kolW - .12) * .2, -.05); v, f, W, n = K.kes(T.v, T.f, s_, T.W, T.n); n = nrm(n)
    v = K.duzle(v + n * .0052 * G.o, f, 4); v = K.kenar_duz(v, f, sig=.004); V2, F2, src, ast = K.kenarla(v, f, .0034, .008); t2 = np.where(v[:, 0] > 0, T.kol_t(v, "Left")[0], T.kol_t(v, "Right")[0]); c = G.boya(v, f, ICL) * (1 - .22 * (np.sin(t2 * 95) > .55))[:, None]
    T.ekle("kol", V2, F2, np.where((ast > .6)[:, None], ICL_G, c[src]), W[src]); G.hedef["kol"] = 2600


def yelek(G):
    o, T, j = G.o, G.T, G.j; nz, ny = j["Neck"][2], G.boyun; alt = G.belY - .215 * o; B = T.govde_boru(alt - .05, G.belY + .16 * o, lambda y, A: (.0135 + .020 * ss(G.belY, alt, y)) * o, sark=.05)
    v, f = K.sdf_ag(lambda p: Y.smin(T.Y.isaretli(p, 8)[0] - .0165 * o, T.boru_uzak(p, B), .014), [-.32, alt - .06, -.34], [.32, 1.46 * o, .38], h=.0080, yum=1.5, duz=5)
    x, z = v[:, 0] / o, v[:, 2]; on_ = ss(nz - .06, nz + .02, z); tes = lambda k_, h_: np.abs(((x * k_ + h_) % 1) * 2 - 1); et = alt + (on_ * np.minimum(1.15 * np.abs(x - .040), .085) + (1 - on_) * (.070 + .010 * np.sin(x * 25)) + .011 * tes(26, .2) + .008 * tes(61, .5)) * o      # ucu sol önde sivri, yırtık
    v, f = K.kes(v, f, v[:, 1] - et); v, f = K.kes(v, f, ny + .004 * o - .30 * (v[:, 2] - nz) - v[:, 1])
    h = (v[:, 1] - (G.belY + .150 * o)) / (ny - G.belY - .150 * o); hb = (G.belY + .075 * o - v[:, 1]) / (G.belY + .075 * o - alt); gen = np.where(h > 0, .060 * np.clip(h, 0, 1) ** .9, 0) + .050 * np.clip(hb, 0, 1) ** 1.0 - .004
    v, f = K.kes(v, f, np.where(v[:, 2] > nz - .01, np.maximum(np.abs(v[:, 0] + .012 * o) - gen * o, -.05), .05))
    _, fi, w = T.Y.isaretli(v, 8); kw = K.duzle(np.repeat(T.Y.al(T.kolW, fi, w)[:, None], 3, 1), f, 8)[:, 0]; v, f = K.kes(v, f, (.42 - kw) * .10); v, f = K.en_buyuk(v, f); v = K.kenar_duz(v, f, sig=.006); n = K.normaller(v, f); y = (v[:, 1] - G.belY) / o; x = v[:, 0] / o
    k = np.sin(y * 52 + 26 * np.abs(x)) * ss(.12, .02, np.abs(y - .02)) + .8 * np.sin(np.arctan2(v[:, 0], v[:, 2] - nz) * 9) * ss(-.02, -.12, y); v = v + n * (k * .0022 * o)[:, None]
    W = K.agirlik(v, f, T.Y, T.W, 24); dok = .5 + .5 * np.sin(v[:, 0] * 300) * np.sin(v[:, 1] * 300); q = np.clip(k * .5, -1, 1)[:, None]; c = np.where(q > 0, YOS + (YOS_A - YOS) * q, YOS + (YOS_G - YOS) * -q) * (1 - .07 * dok)[:, None]; V2, F2, src, ast = K.cift_yuz(v, f, .0050 * o, 1.3)
    T.ekle("yelek", V2, F2, np.where((ast > .6)[:, None], YOS_G, c[src]), W[src]); G.hedef["yelek"] = 7500; G.carp.append((v, f)); G.yuzey(v, f, W); G._kum = (v, f); n = K.normaller(v, f)
    for l in K.donguler(f):                                                                      # kenar ipi + içeride kesik hardal dikiş
        if len(l) < 40: continue
        P = gf(v[l], 1.5, axis=0, mode="wrap"); kol = abs(P[:, 0].mean()) > .07; ip(G, P + n[l] * .0006, n[l], .0040, .0034, YOS_G, (v, W), kapali=True)
        if kol: continue
        Yt = K.Yuzey(v, f); L = np.r_[P, P[:1]]; s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(L, axis=0), axis=1))]; u = np.arange(0, s[-1], .017 * o); O = np.stack([np.interp(u, s, L[:, i]) for i in range(3)], 1); tg = nrm(np.roll(O, -1, 0) - np.roll(O, 1, 0)); _, fi, w, _ = Yt.yakin(O); N = nrm(Yt.al(n, fi, w)); ic_ = np.cross(N, tg); mer = O + ic_ * .011 * o
        if np.median(Yt.yakin(mer)[3]) > .004 * o: ic_ = -ic_; mer = O + ic_ * .011 * o
        c2, fi, w, d2 = Yt.yakin(mer)[:4]; N = nrm(Yt.al(n, fi, w))
        for p, n_, t_, d_ in zip(c2, N, tg, np.linalg.norm(mer - c2, axis=1)):
            if d_ > .005 * o or p[1] > ny - .05 * o: continue
            t_ = nrm((t_ - n_ * (t_ @ n_))[None])[0]; b = Y.kutu(p + n_ * .0008 * o, t_, np.cross(n_, t_), n_, .0046 * o, .0011 * o, .0010 * o, .0006); T.ekle("dikis", b[0], b[1], DIK, Y.agirlik_kop(T, b[0], v, W))
    G.hedef.update(biye=2600, dikis=5200); return v, f, W


def kapama(G, v, f, W):
    """göğüste hafif eğik, uçları yuvarlak pirinç levha toka: iki perçin, ortada yarık, altında deri dil"""
    o, T = G.o, G.T; Yt = K.Yuzey(v, f); q = np.linspace(-1, 1, 31); O = np.c_[(-.014 + .052 * q) * o, G.belY + (.142 + .010 * q) * o, np.full(31, .5)]; t = Yt.isin(O, np.tile([0, 0, -1.0], (31, 1)), .8)[0]; ok = np.isfinite(t); zz = .5 - np.interp(q, q[ok], t[ok]); O[:, 2] = gf(np.maximum(zz, np.interp(q, [-1, 1], [zz[0], zz[-1]])), 4, mode="nearest") + .0042 * o
    tg = nrm(np.gradient(O, axis=0)); N = nrm(np.cross(tg, UP)); N = N * np.sign(N[:, 2:3]); B_ = np.cross(N, tg); w_ = np.linspace(-1, 1, 7); W_ = lambda x: Y.agirlik_kop(T, x, v, W)
    def lev(ad, i0, i1, en, ek, kal, renk): r = np.arange(i0, i1); u = np.linspace(-1, 1, len(r)); g = en * np.sqrt(np.clip(1 - np.abs(u) ** 7 * .8, .1, 1)); P = O[r][:, None] + N[r][:, None] * ek * o + B_[r][:, None] * (w_[None] * g[:, None] * o)[..., None]; vv, ff = Y.levha(P, kal * o); T.ekle(ad, vv, ff, G.boya(vv, ff, renk, .5, .01), W_(vv))
    lev("kayis", 0, 31, .0125, 0, .0034, DERI_); lev("pirinc", 3, 28, .0150, .0030, .0040, PIR); lev("pirinc", 11, 24, .0030, .0055, .0014, PIR * .45)
    for i in (6, 26): b = Y.kutu(O[i] + N[i] * .0062 * o, tg[i], B_[i], N[i], .0040 * o, .0040 * o, .0020 * o, .0019); T.ekle("pirinc", b[0], b[1], PIR * 1.22, W_(b[0]))
    G.hedef.update(kayis=500, pirinc=1400)


def kurk(G, v, f, W):
    """boynu ve omuz başını saran dolgun kürk halka: önde açık, uçları göğse incelir; üstünde kat kat taranmış yassı tutamlar, uçları kum rengi"""
    o, T, j = G.o, G.T, G.j; nz, ny = j["Neck"][2], G.boyun; na, nr = 150, 20; a = np.radians(np.linspace(13, 347, na)); on = .5 + .5 * np.cos(a); yan = np.abs(np.sin(a)); m = T.kafaW < .3 if hasattr(T, "kafaW") else np.ones(len(T.v), bool); Yb = K.Yuzey(np.r_[T.v, v], np.r_[T.f[m[T.f].all(1)], f + len(T.v)])
    q = np.linspace(0, 1, na); uc = ss(0, .16, q) * ss(1, .84, q); rr = (.0145 + .0290 * uc) * o; C = np.c_[np.sin(a) * .110 * o, 0 * a, nz + np.where(np.cos(a) > 0, .074, .052) * np.cos(a) * o]
    t = Yb.isin(np.c_[C[:, 0], np.full(na, ny + .035 * o), C[:, 2]], np.tile(-UP, (na, 1)), .3)[0]; y = np.where(np.isfinite(t), ny + .035 * o - t, ny - .05 * o); alt_ = ny - (.020 + .060 * ss(.55, 1.0, on)) * o; y = np.clip(y + rr * .55, alt_, ny + .030 * o); C[:, 1] = gf(y, 6, mode="nearest")
    f_ = np.cos(a) > .35; tz = Yb.isin(np.c_[C[:, 0], C[:, 1], np.full(na, .5)], np.tile([0, 0, -1.0], (na, 1)), .7)[0]; C[:, 2] = np.where(f_ & np.isfinite(tz), np.maximum(C[:, 2], .5 - tz + rr * .45), C[:, 2]); C = gf(C, 5, axis=0, mode="nearest"); tg = nrm(np.gradient(C, axis=0)); dis = nrm((C - R(0, 0, nz - .005)) * [1, 0, 1]); dis = nrm(dis - tg * (dis * tg).sum(1, keepdims=True)); ust = np.cross(tg, dis); ust = ust * np.sign(ust[:, 1:2])
    th = np.linspace(0, 2 * np.pi, nr, endpoint=False); P = C[:, None] + dis[:, None] * (np.cos(th)[None] * rr[:, None] * 1.18)[..., None] + ust[:, None] * (np.sin(th)[None] * rr[:, None] * .92)[..., None]; vv, ff, _ = Y.supur(C, dis, ust, np.stack([np.c_[np.cos(th) * r_ * 1.18, np.sin(th) * r_ * .92] for r_ in rr]), False)
    Ws = W.copy(); kI = [i for i in G.kolI if "Shoulder" not in T.P.ad[i]] if hasattr(T.P, "ad") else G.kolI; Ws[:, kI] *= .25; Ws /= np.maximum(Ws.sum(1, keepdims=True), 1e-6); Wk = lambda x: Y.agirlik_kop(T, x, v, Ws); T.ekle("kurkalt", vv, ff, KES_ * .66, Wk(vv)); G.hedef["kurkalt"] = 2400; V, F, Cc = [], [], []; b0 = 0
    for th0, th1, boy, en, n_ in ((-1.10, -.25, .050, .0165, 290), (-.35, .55, .054, .0165, 330), (.45, 1.35, .052, .0155, 330), (1.25, 2.25, .038, .0135, 290), (2.15, 2.95, .025, .0105, 180)):     # dış alttan boyun içine beş sıra
        I = np.clip(RNG.uniform(0, na, n_).astype(int), 0, na - 1); h = RNG.uniform(th0, th1, n_); n0 = nrm(dis[I] * (np.cos(h) * .92)[:, None] + ust[I] * (np.sin(h) * 1.18)[:, None]); p = C[I] + dis[I] * (np.cos(h) * rr[I] * 1.18)[:, None] + ust[I] * (np.sin(h) * rr[I] * .92)[:, None]; asa = dis[I] * np.sin(h)[:, None] - ust[I] * np.cos(h)[:, None]; asa = np.where((h > 2.0)[:, None], -asa, asa); us = np.sign(q[I] - .5)[:, None] * (1 - uc[I])[:, None]
        d = nrm(asa + tg[I] * (us * .9 + RNG.normal(0, .28, n_)[:, None]) + n0 * RNG.uniform(.35, .70, n_)[:, None]); L_ = boy * o * RNG.uniform(.75, 1.25, n_) * (.62 + .38 * uc[I]); w = nrm(np.cross(n0, d)); mm = np.cross(d, w); mm *= np.sign((mm * n0).sum(1, keepdims=True)); E = en * o * RNG.uniform(.8, 1.2, n_)
        k1 = p - n0 * .0025 * o; o1 = p + d * (L_ * .5)[:, None]; R_ = [k1 - w * E[:, None] * .7, k1 + mm * E[:, None] * .42, k1 + w * E[:, None] * .7, o1 - w * E[:, None] * .62, o1 + mm * E[:, None] * .46, o1 + w * E[:, None] * .62, p + d * L_[:, None] - UP * .005 * o - n0 * (L_ * .16)[:, None] + w * (E * RNG.normal(0, .35, n_))[:, None]]
        X = np.stack(R_, 1); f0 = np.array([[0, 3, 4], [0, 4, 1], [1, 4, 5], [1, 5, 2], [2, 5, 3], [2, 3, 0], [3, 6, 4], [4, 6, 5], [5, 6, 3]]); fa = X[0][f0]; nr_ = np.cross(fa[0, 1] - fa[0, 0], fa[0, 2] - fa[0, 0]); f0 = f0 if nr_ @ (fa[0].mean(0) - X[0].mean(0)) > 0 else f0[:, ::-1]
        ton = RNG.uniform(.88, 1.10, n_)[:, None, None]; u = np.array([0, .06, 0, .14, .24, .14, .95])[None, :, None] * np.clip(.55 + .45 * np.sin(h), .30, 1)[:, None, None]; V.append(X.reshape(-1, 3)); Cc.append(np.clip((KES_ * (1 - u) + KUM_ * u) * ton, 0, 1).reshape(-1, 3)); F.append((f0[None] + np.arange(n_)[:, None, None] * 7 + b0).reshape(-1, 3)); b0 += 7 * n_
    V, F, Cc = np.concatenate(V), np.concatenate(F), np.concatenate(Cc); T.ekle("kurk", V, F, Cc, Wk(V)); G.hedef["kurk"] = 16000


def plaka(G):
    """sağ pazıda koyu bant ve kavisli boş levha"""
    o, T, j = G.o, G.T, G.j; a, e = j["RightUpperArm"], j["RightLowerArm"]; ek = nrm((e - a)[None])[0]; L_ = np.linalg.norm(e - a); d = R(-.62, .20, .72); d = nrm((d - ek * (d @ ek))[None])[0]; x = np.cross(ek, d); w0 = Y.agirlik_kop(T, (a + ek * .45 * L_)[None], T.v, T.W)[0]; wf = lambda q: np.repeat(w0[None], len(q), 0); m = T.v[:, 0] < -.03; Yt = K.Yuzey(T.v, T.f[m[T.f].all(1)])
    def r_(t, D): z = Yt.isin(a + ek * t * L_ + D * .12, -D, .12)[0]; ok = np.isfinite(z); return gf(np.interp(np.arange(len(D)), np.where(ok)[0], .12 - z[ok]), 2, mode="wrap")
    yon = lambda q: np.cos(q)[:, None] * d + np.sin(q)[:, None] * x; D = yon(np.linspace(0, 2 * np.pi, 61)); t = np.linspace(.34, .58, 7); P = np.stack([a + ek * s * L_ + D * (r_(s, D) + (.0125 + .0010 * np.sin(k * 2.1)) * o)[:, None] for k, s in enumerate(t)], 1); vv, ff = Y.levha(P, .0042 * o); T.ekle("pazibant", vv, ff, G.boya(vv, ff, ICL_G, .4, .008), wf(vv))
    D = yon(np.linspace(-.95, .95, 19)); t = np.linspace(.36, .56, 5); rr = np.mean([r_(s, D).mean() for s in t]) + .0215 * o; P = np.stack([a + ek * s * L_ + D * rr for s in t], 1); vv, ff = Y.levha(P, .0042 * o); T.ekle("levha", vv, ff, MET, wf(vv))
    for i in (1, 17):
        for s in (0, 4): n = D[i]; c = P[i, s] * .86 + P[i, 2] * .14; b = Y.kutu(c + n * .0030 * o, np.cross(ek, n), ek, n, .0024 * o, .0024 * o, .0016 * o, .0010); T.ekle("levha", b[0], b[1], MET * .55, wf(b[0]))
    G.hedef.update(pazibant=500, levha=460)


def cepler(G):
    o = G.o; pv, pf = G.pant[0], G.pant[3].f; e = (G.kv, G.kW, G.Yt); G.kv, G.kW = pv, G.pant[2]; pv = K.duzle(pv, pf, 30); ku = lambda a, b: (lambda u, w: np.maximum(np.abs(u) - a, np.abs(w) - b)); m = (pv[:, 0] > 0) & (np.abs(pv[:, 1] - G.diz - .125 * o) < .02 * o); r = pv[m]; p = r[np.argmax(r[:, 0] + .28 * r[:, 2])]
    for dy, a, b, c, py in ((0, .80, 1.05, PAN_A, .0075), (.050, .90, .36, PAN_G, .0125)): G.desen(p + UP * dy * o, .066, ku(a, b), c, ad="cep", yuzey=(pv, pf), pay=py, kal=.0036, bol=2)
    G.kv, G.kW, G.Yt = e; G.hedef["cep"] = 4000


def eldiven(G):
    """parmaksız eldiven (parmak dibinde biter) + el üstünde deri bilek kayışı"""
    o, T, j = G.o, G.T, G.j
    for sd, y_ in Y.YON.items():
        e, h = j[sd + "LowerArm"], j[sd + "Hand"]; ek = nrm((h - e)[None])[0]; q = (T.v - h) @ ek; yer = (T.v[:, 0] * y_ > .1) & (T.kolW > .3); v, f, W, n = K.kes(T.v, T.f, np.where(yer, np.minimum(.082 * o - q, q + .030 * o), -.05), T.W, T.n); n = nrm(n); v, f, W, n = K.en_buyuk(v, f, W, n); v = v + n * .0026 * o; q = (v - h) @ ek; V2, F2, src, ast = K.kenarla(v, f, .0018, .004); c = np.where(((q > .004 * o) & (q < .024 * o))[:, None], DERI_, ICL)
        T.ekle("eldiven", V2, F2, np.where((ast > .6)[:, None], ICL_G, c[src]), W[src])
    G.hedef["eldiven"] = 3600


def ss_kemonomichi(G):
    o = G.o; dar.tak(G, pay=(.0070, .0190, .0260, .0215, .0090)); G.alt(ICL, PAN, kol=0, sargi=SARG, pa=.62, bol=.036, yaka=.004); iclik(G); v, f, W = yelek(G); kapama(G, v, f, W); G.yuzey(v, f, W); Yt = K.Yuzey(v, f)
    t = Yt.isin(R(.066 * o, G.belY + .088 * o, .5)[None], R(0, 0, -1.0)[None], .8)[0][0]; G.desen(R(.066 * o, G.belY + .088 * o, .5 - t), .068 * o, pence, KREM_, ad="desen", yuzey=(v, f), pay=.0030, kal=.0013)
    G.hedef["desen"] = 5000; kurk(G, v, f, W); plaka(G); cepler(G); G.kol_sargi(SARG, 1.20, 1.97, 9); eldiven(G)


if __name__ == "__main__":
    g = sys.argv[1]; os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); G = Kn("ss_kemonomichi", g); ss_kemonomichi(G); G.yaz("ss_kemonomichi", "ozgun"); print("BITTI", g)
