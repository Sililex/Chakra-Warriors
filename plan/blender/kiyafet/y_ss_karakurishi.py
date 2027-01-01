"""ss_karakurishi: Karakurishi (erkek + kadın) — 2026-12-29, kaynak: kullanıcının kendi görseli (refs/kiyafet/ai/ec26b79b...), yalnız kıyafet
  - önü açık lacivert kısa ceket: dirsek boyu çan kol, çift krem çizgi; sağ omuzda BOŞ köy plakası (kural 29)
  - krem atkı + yırtık uç, sırtta pirinç kelepçeli katlanır ahşap çerçeve, omuz ve göğüs kayışları
  - koyu iç, iki kemer, sağ kalçada rulo çanta, önde alet kılıfları; turuncu şalvar, koyu kol ve baldır sargısı
python y_ss_karakurishi.py <m|f>"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kanon_k import *
import dar
from scipy.ndimage import gaussian_filter1d as gf
from y_ss_nagisa import boru

H = K.hexc
LAC, LAC_A, LAC_G = H("252C48"), H("323B5E"), H("151A2C"); IC = H("2A272C"); TUR = H("7E3A22"); KREM = H("AFA082"); KREM_G = H("9C8762"); CIZ = H("C6C2B4"); SARG = H("2C2A30"); DERI, DERI_A, DERI_G = H("7C4E28"), H("96632F"), H("3B2A22"); CAN, CAN_G = H("5A3127"), H("3C201A"); AHS, AHS_A, AHS_G = H("5C3C24"), H("73502F"), H("3E2614"); PIR = H("A8842F"); MET = H("9AA0A8")
Z3 = R(0, 0, 1); X3 = R(1, 0, 0)


def onz(Ys, x, y, geri=0.0):
    """verilen x, y için en öndeki yüzey (birden çok yüzeyin en dıştası)"""
    n = len(x); O = np.c_[x, y, np.full(n, .5)]; z = np.max([np.where(np.isfinite(t := q.isin(O, np.tile([0, 0, -1.0], (n, 1)), .5 - geri)[0]), .5 - t, -9) for q in Ys], 0); ok = z > -5; return np.interp(np.arange(n), np.where(ok)[0], z[ok])


def serit(G, ad, C, yan, N, en, kal, c, WW):
    """merkez çizgisi boyunca yassı kayış"""
    w = np.linspace(-1, 1, 5); P = np.stack([C + yan * (k * en) for k in w], 1); vv, ff = Y.levha(P, kal); G.T.ekle(ad, vv, ff, c, WW(vv))


def ceket(G):
    o, T, j = G.o, G.T, G.j; ny, nz = G.boyun, j["Neck"][2]; alt = G.belY + .004 * o; KOLL = [(j[s + "UpperArm"], j[s + "LowerArm"]) for s in ("Left", "Right")]
    def kol(p):
        r = np.full(len(p), 9.0)
        for a, e in KOLL: ek = nrm((e - a)[None])[0]; L_ = np.linalg.norm(e - a); t = (p - a) @ ek / L_; q = p - a - ek * ((p - a) @ ek)[:, None]; c = UP * (.014 * o); h = np.linalg.norm(q - c * np.clip(t, 0, 1.2)[:, None], axis=1); ra = (.060 + .030 * np.clip(t, 0, 1.2) ** 1.6) * o; r = np.minimum(r, np.maximum(h - ra, (-.15 - t) * L_))
        return r
    v, f = K.sdf_ag(lambda p: Y.smin(np.maximum(T.Y.isaretli(p, 8)[0] - (.0165 + .016 * ss(G.belY + .15 * o, alt, p[:, 1])) * o, np.abs(p[:, 0]) - .30 * o), kol(p), .012), [-.62 * o, alt - .04, -.34], [.62 * o, 1.46 * o, .36], h=.0085, yum=1.4, duz=5)
    tt = np.max([(v - a) @ nrm((e - a)[None])[0] / np.linalg.norm(e - a) for a, e in KOLL], 0); v, f = K.kes(v, f, (1.10 - tt) * .2); tt = lambda q: np.max([(q - a) @ nrm((e - a)[None])[0] / np.linalg.norm(e - a) for a, e in KOLL], 0)
    v, f = K.kes(v, f, np.where(tt(v) < .10, v[:, 1] - alt, .05)); on = v[:, 2] > nz + .005; v, f = K.kes(v, f, np.where(on, np.abs(v[:, 0]) - (.046 + .020 * ss(G.belY + .16 * o, alt, v[:, 1])) * o, .05)); v, f = K.kes(v, f, np.where(np.abs(v[:, 0]) < .09 * o, ny + .010 * o - .25 * (v[:, 2] - nz) - v[:, 1], .05)); v, f = K.en_buyuk(v, f, en_az=.3); v = K.kenar_duz(K.duzle(v, f, 3), f, sig=.016)
    n = K.normaller(v, f); t = tt(v); y = (v[:, 1] - alt) / o; an = np.arctan2(v[:, 2] - KOLL[0][0][2], v[:, 1] - KOLL[0][0][1]); k = ss(.15, .6, t) * np.sin(an * 5 + t * 3) + ss(-.05, -.2, t) * (.7 * np.sin(np.abs(v[:, 0]) / o * 55 + y * 14) * ss(.24, .02, y)) + np.exp(-((t - .02) / .10) ** 2) * np.sin(an * 7); v = v + n * (k * .0046 * o)[:, None]; W = K.agirlik(v, f, T.Y, T.W, 90); q = np.clip(k * .8, -1, 1)[:, None]; c = np.where(q > 0, LAC + (LAC_A - LAC) * q, LAC + (LAC_G - LAC) * -q)
    V2, F2, src, ast = K.cift_yuz(v, f, .0042 * o, 1.3); T.ekle("ceket", V2, F2, np.where((ast > .6)[:, None], LAC_G, c[src]), W[src]); G.hedef["ceket"] = 10000; G.carp.append((v, f)); G.yuzey(v, f, W); G._kum = (v, f); n = K.normaller(v, f); Yv = K.Yuzey(v, f); WW = lambda p: Y.agirlik_kop(T, p, v, W); t = tt(v)
    goz = ss(nz, nz + .02, v[:, 2]); gen = np.where(v[:, 2] > nz + .005, np.abs(v[:, 0]) / o - (.046 + .020 * ss(G.belY + .16 * o, alt, v[:, 1])), 9); ic_ = np.minimum(np.where(t < -.02, y, 9), gen); kolu = np.where(t > .1, 1.10 - t, 9)
    for sk, dd in ((ic_, (.016, .023)), (kolu, (.07, .10, .27))):
        for d_ in dd:
            for q in Y.kesit(v, f, np.clip(sk, -1, 1.5) - d_):
                L = np.asarray(q[0]); 
                if len(L) < 12: continue
                L = gf(L, 1.5, axis=0, mode="nearest"); u = np.r_[0, np.cumsum(np.linalg.norm(np.diff(L, axis=0), axis=1))]; m = max(int(u[-1] / .010), 6); L = np.stack([np.interp(np.linspace(0, u[-1], m), u, L[:, i]) for i in range(3)], 1); N = nrm(Yv.al(n, *Yv.yakin(L)[1:3])); boru(G, "cizgi", L + N * .0008 * o, .0017 * o, CIZ, WW)
    G.hedef["cizgi"] = 5000; return v, f, W, Yv, WW


def atki(G, v, W, Yv):
    """boyna üç kat sarılı bol atkı, solda göğse inen yırtık uç"""
    o, T = G.o, G.T; ny, nz = G.boyun, G.j["Neck"][2]; na, nr = 121, 46; a = np.linspace(0, 2 * np.pi, na); D = np.stack([np.sin(a), 0 * a, np.cos(a)], 1); WW = lambda p: Y.agirlik_kop(T, p, T.v, T.W); t = T.Y.isin(np.c_[0 * a, np.full(na, ny + .020 * o), np.full(na, nz)], D, .3)[0]; r0 = np.minimum(np.where(np.isfinite(t), t, .06), .068 * o); r0 = gf(r0[:-1], 8, mode="wrap")[np.r_[np.arange(na - 1), 0]]; s = np.linspace(0, 1, nr); on = .5 + .5 * np.cos(a)
    ph = s[None] * 3.1 + .28 * np.sin(a[:, None] + .8) + .10 * np.sin(a[:, None] * 3); b = np.abs(np.sin(np.pi * ph)) ** .7; r = r0[:, None] + (.014 + .062 * (1 - s[None]) ** 1.1 * (1 + .30 * on[:, None]) + .019 * b) * o; P = R(0, 0, nz) + D[:, None] * r[..., None]; P[..., 1] = ny + (-.052 - .030 * on[:, None] + s[None] * (.106 + .030 * on[:, None])) * o; vv, ff = Y.levha(P, .0062 * o); rr = np.hypot(vv[:, 0], vv[:, 2] - nz); T.ekle("atki", vv, ff, G.boya(vv, ff, KREM, .7, .010), WW(vv)); G.hedef["atki"] = 6500
    nv, nw = 46, 13; q = np.linspace(0, 1, nv); w = np.linspace(-1, 1, nw); xx = (.052 + .030 * q)[None] * o + w[:, None] * (.030 + .020 * q)[None] * o; yir = .030 * np.abs(((w * 2.3 + .2) % 1) - .5) + .020 * np.sin(w * 9); yy = ny - (.012 + (.223 + yir[:, None]) * q[None]) * o; z = np.stack([onz([Yv, T.Y], xx[i], yy[i]) for i in range(nw)]); z = np.maximum(z, gf(z.max(0), 4, mode="nearest")[None] - .006 * o); z = gf(z, 2, axis=0, mode="nearest") + (.021 + .0070 * np.sin(w * 7 + q[None].T.mean() * 2)[:, None] * ss(-.2, .3, q)[None] - .034 * ss(.17, .0, q)[None]) * o; P = np.stack([xx, yy, z], -1); vv, ff = Y.levha(P, .0034 * o); T.ekle("atkiuc", vv, ff, G.boya(vv, ff, KREM, .7, .010), Y.agirlik_kop(T, vv, v, W)); G.hedef["atkiuc"] = 1800


def cerceve(G, v, f, W, Yv, WC):
    """sırtta katlanır ahşap çerçeve + omuz ve göğüs kayışları"""
    o, T, j = G.o, G.T, G.j; ny, nz = G.boyun, j["Neck"][2]; hi = T.P.ad.index; WB = np.zeros((1, T.W.shape[1])); WB[0, hi("UpperChest")] = .7; WB[0, hi("Chest")] = .3; WW = lambda p: np.repeat(WB, len(p), 0); cy = (ny - .035 * o + G.belY + .015 * o) / 2; hy = (ny - .035 * o - G.belY - .015 * o) / 2 + .012 * o; yy = np.linspace(cy - hy, cy + hy, 14); arka = np.max([Yv.isin(np.c_[np.full(14, x * o), yy, np.full(14, -.5)], np.tile([0, 0, 1.0], (14, 1)), .8)[0] * -1 for x in (-.05, 0, .05)], 0); z0 = np.nanmin([-.5 - t if np.isfinite(t) else np.nan for t in arka]) - .004 * o
    def tahta(c, hx, hy_, hz, renk, ad="ahsap", b=.0022): q = Y.kutu(c, X3, UP, Z3, hx * o, hy_ if hy_ > .02 * o else hy_, hz * o, b * o); T.ekle(ad, q[0], q[1], renk * (1 + .06 * np.sin(q[0][:, 1:2] * 210 + q[0][:, :1] * 300)), WW(q[0]))
    for sx in (-1, 1):
        for i, (dz, dx) in enumerate(((.012, .078), (.030, .082), (.048, .078), (.066, .073))): tahta(R(sx * dx * o, cy + (.004 * (i % 2)) * o, z0 - dz * o), .0105, hy * (1 - .04 * (i % 2)), .0072, (AHS, AHS_A, AHS, AHS_A)[i])
        for dy in (.62, -.62):
            tahta(R(sx * .083 * o, cy + dy * hy, z0 - .039 * o), .0125, .0165 * o, .0400, PIR, "pirinc")
            for a_ in (-1, 1): tahta(R(sx * .0965 * o, cy + dy * hy + a_ * .009 * o, z0 - (.039 + a_ * .022) * o), .0016, .0026 * o, .0026, PIR * .55, "pirinc", .0010)
    for dy, dz in ((.86, .016), (.30, .016), (-.30, .016), (-.86, .016), (.86, .062), (0, .062), (-.86, .062)): tahta(R(0, cy + dy * hy, z0 - dz * o), .0700, .0085 * o, .0058, AHS_A if dz < .05 else AHS)
    tahta(R(0, cy, z0 - .038 * o), .0620, hy * .80, .0170, AHS_G, "ahsap")
    for sg in (-1, 1):                                                                             # çapraz çıtalar
        ax = nrm(R(.066 * o * sg, hy * .80, 0)[None])[0]; q = Y.kutu(R(0, cy, z0 - .0715 * o - .002 * o * sg), np.cross(ax, Z3), ax, Z3, .0070 * o, np.hypot(.062 * o, hy * .78), .0036 * o, .0016); T.ekle("ahsap", q[0], q[1], AHS_A, WW(q[0]))
    G.hedef.update(ahsap=2600, pirinc=900)
    ust = lambda x: ny - .012 * o - .10 * (abs(x) - .05 * o)
    for sx in (-1, 1):                                                                             # omuz kayışı: önde koltuk altına, arkada çerçeveye
        s = np.linspace(0, 1, 30); yf = np.linspace(ny - .035 * o, G.belY + .105 * o, 30); xf = sx * (.074 + .040 * s ** 1.6) * o; zf = np.max([onz([Yv], xf + k * o, yf) for k in (-.011, 0, .011)], 0); zf = gf(np.maximum(zf, gf(zf, 3, mode="nearest")), 3, mode="nearest") + .0075 * o; x0 = xf[0]; zz = np.linspace(zf[0] - .008 * o, z0 - .010 * o, 16)[1:]; t = Yv.isin(np.c_[np.full(15, x0), np.full(15, 1.6 * o), zz], np.tile([0, -1.0, 0], (15, 1)), .8)[0]; yt = np.where(np.isfinite(t), 1.6 * o - t, np.nan); ok = np.isfinite(yt); yt = np.interp(np.arange(15), np.where(ok)[0], yt[ok]) + .0080 * o; C = np.r_[np.c_[np.full(15, x0), yt, zz][::-1], np.c_[xf, yf, zf]]; C = gf(C, 1.3, axis=0, mode="nearest"); serit(G, "kayis", C, X3[None] * np.ones((len(C), 1)), None, .0115 * o, .0040 * o, DERI, WC)
        i = 24; b = Y.kutu(C[i] + Z3 * .0030 * o, X3, UP, Z3, .0150 * o, .0060 * o, .0030 * o, .0018); T.ekle("pirinc", b[0], b[1], PIR, WC(b[0]))
    s = np.linspace(0, 1, 44); xf = (-.090 + .205 * s) * o; yf = ny - (.075 + .125 * s) * o; zf = onz([Yv, T.Y], xf, yf); zf = gf(np.maximum(zf, gf(zf, 4, mode="nearest")), 3, mode="nearest") + .0085 * o; C = np.c_[xf, yf, zf]; tg = nrm(np.gradient(C, axis=0)); yan = nrm(np.cross(tg, Z3)); serit(G, "kayis", C, yan, None, .0125 * o, .0042 * o, DERI_A, WC); i = 14
    for a_, b_, w, h in ((0, .0165, .0110, .0024), (0, -.0165, .0110, .0024), (.0110, 0, .0024, .0165), (-.0110, 0, .0024, .0165), (0, 0, .0100, .0016)): b = Y.kutu(C[i] + (tg[i] * a_ + yan[i] * b_) * o + Z3 * .0048 * o, tg[i], yan[i], Z3, w * o, h * o, .0026 * o, .0014); T.ekle("pirinc", b[0], b[1], PIR, WC(b[0]))
    G.hedef["kayis"] = 2200


def kemerler(G):
    o, T = G.o, G.T; Yq = K.Yuzey(G.pant[0], G.pant[3].f); cz = G.j["Hips"][2]; na = 180; a = np.linspace(0, 2 * np.pi, na, endpoint=False); D = np.stack([np.sin(a), 0 * a, np.cos(a)], 1); yk = G.kalca + .030 * o; r = np.zeros(na); hi = T.P.ad.index; WB = np.zeros((1, T.W.shape[1])); WB[0, hi("Hips")] = 1; WW = lambda p: np.repeat(WB, len(p), 0)
    for q in (Yq, T.Y):
        for dy in (-.045, -.02, 0, .018): t = q.isin(np.c_[0 * a, np.full(na, yk + dy * o), np.full(na, cz)] + D * .5, -D, .5)[0]; z = np.where(np.isfinite(t), .5 - t, 0); r = np.maximum(r, np.where(z < .26 * o, z, 0))
    r = gf(np.maximum(gf(r, 5, mode="wrap"), r), 3, mode="wrap"); aa = np.r_[np.arange(na), 0]; s = np.linspace(-1, 1, 5); at = lambda g: int(round(np.radians(g) % (2 * np.pi) / (2 * np.pi) * na)) % na
    for ad, dy, eg, en, pay, c in (("kemer", .010, 0, .0190, .0065, DERI_G), ("kemer2", -.016, .020, .0125, .0125, DERI)): P = R(0, 0, cz) + UP * (yk + dy * o + eg * o * np.sin(a[aa] + .4)[:, None] + s[None] * en * o)[..., None] + D[aa][:, None] * (r[aa] + pay * o)[:, None, None]; vv, ff = Y.levha(P, .0050 * o); T.ekle(ad, vv, ff, c, WW(vv))
    def yer(g, dy, pay): i = at(g); return R(0, yk + dy * o, cz) + D[i] * (r[i] + pay * o), np.cross(UP, D[i]), D[i]
    def kutu(p, X_, Y_, Zz, x, y, z, w, h, d_, c, ad, b=.0024): q = Y.kutu(p + (X_ * x + Y_ * y + Zz * z) * o, X_, Y_, Zz, w * o, h * o, d_ * o, b * o); T.ekle(ad, q[0], q[1], c, WW(q[0]))
    for g, dy, pay, w, h in ((14, .010, .0125, .0170, .0215), (24, -.016 + .020 * np.sin(np.radians(24) + .4), .0180, .0125, .0155)):
        p, X_, Zz = yer(g, dy, pay); [kutu(p, X_, UP, Zz, x, y, 0, a_, b_, .0026, PIR, "tokak", .0014) for x, y, a_, b_ in ((-w, 0, .0028, h), (w, 0, .0028, h), (0, h, w, .0028), (0, -h, w, .0028), (.003, 0, w * .8, .0018))]
    p, X_, Zz = yer(-78, -.050, .0400)                                                              # rulo çanta
    kutu(p, X_, UP, Zz, -.004, 0, 0, .0480, .0340, .0250, CAN, "canta", .0090); kutu(p, X_, UP, Zz, -.004, .012, .0050, .0500, .0230, .0250, CAN * 1.15, "canta", .0080); kutu(p, X_, UP, Zz, -.004, .002, .0070, .0085, .0365, .0262, DERI_G, "canta", .0020); [kutu(p, X_, UP, Zz, -.004 + x, -.010 + y, .0345, w, h, .0020, PIR, "tokak", .0010) for x, y, w, h in ((-.011, 0, .0022, .010), (.011, 0, .0022, .010), (0, .010, .011, .0022), (0, -.010, .011, .0022))]
    u = np.linspace(0, 1, 70); th = u * 2 * np.pi * 2.6; ro = (.0060 + .0250 * u) * o; C = p + X_ * (.052 * o) ; w = np.linspace(-1, 1, 4); P = np.stack([C + UP * (np.cos(th) * ro)[:, None] + Zz * (np.sin(th) * ro)[:, None] + X_ * (k * .0120 * o) for k in w], 1); vv, ff = Y.levha(P, .0052 * o); T.ekle("canta", vv, ff, CAN * 1.05, WW(vv))
    for x in (-.030, .022): kutu(p, X_, UP, Zz, x, .044, -.018, .0075, .0220, .0040, DERI, "canta", .0016)
    for i, g in enumerate((-40, -31, -22)):                                                        # alet kılıfları
        p, X_, Zz = yer(g, -.026, .0210); kutu(p, X_, UP, Zz, 0, -.010, 0, .0095, .0250, .0080, DERI if i % 2 else CAN * 1.3, "canta", .0030); kutu(p, X_, UP, Zz, 0, -.002, .0010, .0102, .0040, .0084, DERI_G, "canta", .0016); boru(G, "alet", p + UP * (np.linspace(.010, .046 + .006 * i, 7) * o)[:, None], np.array([.0040, .0040, .0036, .0036, .0044, .0050, .0030]) * o, MET, WW)
    p, X_, Zz = yer(-9, -.040, .0215); th = np.linspace(0, 2 * np.pi, 26, endpoint=False); boru(G, "alet", p + X_ * (np.cos(th) * .0085 * o)[:, None] + UP * ((np.sin(th) * .0085) * o)[:, None], .0022 * o, MET, WW, True)
    for sg in (-1, 1): u = np.linspace(0, 1, 16); boru(G, "alet", p + X_ * ((sg * (.0105 * np.sin(np.pi * u) + .0015)) * o)[:, None] + UP * ((-.010 - .050 * u) * o)[:, None], (.0040 - .0016 * u) * o, MET * .92, WW)
    G.hedef.update(kemer=900, kemer2=900, tokak=900, canta=3000, alet=1400)


def plaka(G, v, f, W, Yv, WC):
    """sağ omuzda ceketin üstünde boş metal plaka"""
    o, T, j = G.o, G.T, G.j; a, e = j["RightUpperArm"], j["RightLowerArm"]; ek = nrm((e - a)[None])[0]; L_ = np.linalg.norm(e - a); d = R(-.2, .62, .74); d = nrm((d - ek * (d @ ek))[None])[0]; x = np.cross(ek, d); q = np.linspace(-.42, .42, 15); D = np.cos(q)[:, None] * d + np.sin(q)[:, None] * x; t = np.linspace(.12, .40, 7); r = np.stack([.3 - Yv.isin(a + ek * s * L_ + D * .3, -D, .3)[0] for s in t], 1); r = np.where(np.isfinite(r), r, np.nanmedian(r)); rr = gf(r.max(0), 2, mode="nearest") + .0045 * o; P = np.stack([a + ek * s * L_ + D * rr[i] for i, s in enumerate(t)], 1); vv, ff = Y.levha(P, .0042 * o); T.ekle("levha", vv, ff, MET * 1.12, WC(vv))
    for i in (1, 13):
        for k in (0, 6): b = Y.kutu(P[i, k] + D[i] * .0034 * o + ek * (.004 if k == 0 else -.004) * o, np.cross(ek, D[i]), ek, D[i], .0024 * o, .0024 * o, .0016 * o, .0012); T.ekle("civi", b[0], b[1], MET * .55, WC(b[0]))
    G.hedef.update(levha=500, civi=160)


def salvar(G):
    """bol şalvar sıfırdan: kalçadan inen iki geniş bacak, dizin altında şişip bileğe büzülür; derin çapraz kırışık + koyu gölge dilimleri"""
    o, T, j = G.o, G.T, G.j; pa = G.ay + .56 * (G.diz - G.ay); ust = G.kalca + .046 * o; cat = j["LeftUpperLeg"][1] - .055 * o; BC = []
    ys = np.linspace(pa - .03 * o, ust, 60)
    for sg in (1, -1):
        m = (T.kolW < .05) & (T.v[:, 0] * sg > .004); C = np.array([(lambda r: (r.max(0) + r.min(0)) / 2)(T.v[m & (np.abs(T.v[:, 1] - y) < .015 * o)]) for y in ys]); BC.append(gf(C[:, [0, 2]], 4, axis=0, mode="nearest"))
    yk = [pa - .03 * o, pa, pa + .022 * o, pa + .060 * o, G.diz - .01 * o, G.diz + .10 * o, cat, G.kalca, ust]; rk = np.array([.060, .062, .092, .112, .114, .102, .090, .080, .074]) * o; yk = np.maximum.accumulate(np.array(yk)) + np.arange(9) * 1e-5
    def fonk(p):
        d = []; r = gf(np.interp(ys, yk, rk), 1.2, mode="nearest"); rr = np.interp(p[:, 1], ys, r)
        for sg, C in zip((1, -1), BC): cx = np.interp(p[:, 1], ys, C[:, 0]) + sg * .012 * o; cz = np.interp(p[:, 1], ys, C[:, 1]); h = np.hypot(p[:, 0] - cx, (p[:, 2] - cz) * .94) - rr; ara = (.004 + .010 * ss(cat, G.diz, p[:, 1])) * o * ss(cat + .035 * o, cat - .01 * o, p[:, 1]) - .05 * ss(cat - .01 * o, cat + .035 * o, p[:, 1]); d.append(np.maximum(h, ara - p[:, 0] * sg))
        bacak = np.minimum(*d); kal = T.Y.isaretli(p, 8)[0] - .013 * o; kal = np.where(p[:, 1] > cat - .06 * o, kal, 9.); g = ss(cat + .02 * o, ust - .01 * o, p[:, 1]); return Y.smin(bacak + .05 * g, kal, .022)
    v, f = K.sdf_ag(fonk, [-.36 * o, pa - .035 * o, -.34], [.36 * o, ust + .035 * o, .36], h=.0066, yum=1.2, duz=4)
    v, f = K.kes(v, f, np.minimum(ust - v[:, 1], v[:, 1] - pa)); v, f = K.en_buyuk(v, f, en_az=.2); v = K.kenar_duz(v, f, sig=.007); n = K.normaller(v, f); x, y, z = v.T; sg = np.where(x > 0, 1, -1); cx = np.where(x > 0, np.interp(y, ys, BC[0][:, 0]), np.interp(y, ys, BC[1][:, 0])); cz = np.interp(y, ys, (BC[0][:, 1] + BC[1][:, 1]) / 2); an = np.arctan2((x - cx) * sg, z - cz)
    u = (y - pa) / o; uk = (G.kalca - pa) / o; vadi = np.zeros(len(v)); kab = np.zeros(len(v))
    # uzun, ucu sivrilen kumaş kırışıkları: (açı0, yükseklik0) kalın uç -> (açı1, yükseklik1) sivri uç, genişlik (m), kavis
    CIZ_ = [(1.5, .88, .35, .40, .0125, .10), (.95, .98, -.25, .56, .0110, .08), (.10, .92, -.75, .62, .0095, .06), (2.3, .74, 1.0, .26, .0125, .12), (-.9, .52, .25, .22, .0125, -.10), (-1.3, .34, -.1, .13, .0105, -.06), (1.3, .36, .45, .10, .0110, .06), (3.0, .86, 2.1, .44, .0120, .10), (3.6, .66, 2.6, .24, .0120, .10), (4.3, .90, 3.5, .50, .0105, .08), (4.6, .46, 3.7, .16, .0115, .08)]
    for L_ in CIZ_:
        a0, u0, a1, u1, w0, kv = L_; q = np.linspace(0, 1, 40); A_ = a0 + (a1 - a0) * q + kv * np.sin(np.pi * q) * 2; U_ = (u0 + (u1 - u0) * q) * uk
        for tam in (0, 2 * np.pi, -2 * np.pi):
            D2 = ((an[:, None] + sg[:, None] * .12 + tam - A_[None]) * .105) ** 2 + (u[:, None] - U_[None]) ** 2; m = D2.argmin(1); d = np.sqrt(D2[np.arange(len(v)), m]); w = w0 * (1 - q[m]) ** .7 * ss(0, .10, q[m]) + 1e-5; vadi = np.maximum(vadi, np.clip(1 - d / (w * 1.5), 0, 1) * ss(.0, .004, w)); kab = np.maximum(kab, np.exp(-((d - w * 2.6) / (w * 1.3 + .003)) ** 2) * ss(0, .005, w))
    buz = (1 - np.abs(np.sin(an * 4.5 + .5 * np.sin(u * 20))) ** .55) * ss(.075, .010, u); g = ss(.004 * o, .03 * o, np.abs(x)) * ss(G.kalca + .02 * o, G.kalca - .03 * o, y); vd = np.maximum(vadi * g, buz); v = K.duzle(v + n * ((-.0110 * ss(0, .8, vd) + .0050 * kab * g * (1 - vadi)) * o)[:, None], f, 1); gol = ss(.10, .55, vadi * g)[:, None] * .34 + ss(.3, .9, buz)[:, None] * .22; c = TUR * (1 + .05 * kab * g)[:, None] * (1 - gol); W = K.agirlik(v, f, T.Y, T.W, 34); hi = T.P.ad.index; Hh = np.zeros_like(W); Hh[:, hi("Hips")] = 1; k_ = ss(G.kalca - .02 * o, ust, v[:, 1])[:, None]; W = W * (1 - k_) + Hh * k_
    T.parca[:] = [q for q in T.parca if q["ad"] not in ("pant", "yan")]; V2, F2, src, ast = K.kenarla(v, f, .0034, .012, adim=3); T.ekle("pant", V2, F2, np.where((ast > .6)[:, None], TUR * .5, c[src]), W[src]); G.carp.append((v, f)); G.yuzey(v, f, W); G.hedef["pant"] = 14000; G.pant = (v, f, W, K.Yuzey(v, f))


def sandalet(G, ek=0.0):
    """açık kayışlı koyu sandalet: çıplak ayak, burunda ve ayak üstünde geniş kayış, bilekte kalın bağ"""
    o, T, j = G.o, G.T, G.j; fz = j["LeftFoot"][2]; y, z = T.v[:, 1], T.v[:, 2]; govde = T.kolW < .05; KOYU = H("232126")
    def kes(s_, ad, pay, c, kal=None):
        v, f, W, n = K.kes(T.v, T.f, np.where(govde, s_, -1), T.W, T.n); v = v + nrm(n) * (pay * o)
        if kal: v = K.kenar_duz(K.duzle(v, f, 3), f, sig=.009); v, f, src, ast = K.cift_yuz(v, f, kal * o, 1.2); W = W[src]
        T.ekle(ad, v, f, c, W)
    kes(np.minimum(G.ay + .07 * o - y, y + 1), "ayakten", .0040, TEN)
    for z0, h, eg in ((.112, .0150, .20), (.062, .0140, .30)): kes(np.minimum(np.minimum(h * o - np.abs(z - fz - z0 * o + eg * (y - .05 * o)), y - .003 * o), G.ay + .014 * o - y), "skayis", .0085, KOYU, .0046)
    for y0, h in ((.004, .0120), (.036, .0110)): kes(h * o - np.abs(y - G.ay - y0 * o - .25 * (z - fz)), "skayis", .0105, KOYU, .0046)
    kes(np.minimum(np.minimum(.016 * o - np.abs(z - fz + .030 * o), y - .003 * o), G.ay - y), "skayis", .0085, KOYU, .0046)
    kes(np.minimum(G.ay + .085 * o - y, y - G.ay - .026 * o), "ayaksargi", .0078 + ek, SARG); G.hedef.update(ayakten=2600, skayis=2600, ayaksargi=900)


def ic_boya(G, renk):
    """iç giysinin bacakta kalan kısmı şalvar renginde: iç uylukta koyu parça görünmez"""
    for q in G.T.parca:
        if q["ad"] in ("pant", "yan", "ten", "ayakten", "skayis") or "sarg" in q["ad"]: continue
        m = (q["v"][:, 1] < G.kalca - .01 * G.o) & (q["v"][:, 1] > G.ay + .30 * (G.diz - G.ay))
        if m.any(): c = np.asarray(q["c"], float); c = np.repeat(c[None], len(m), 0) if c.ndim == 1 else c.copy(); c[m, :3] = np.asarray(renk) * .80; q["c"] = c; print("ic boya", q["ad"], int(m.sum()))


def ss_karakurishi(G):
    dar.tak(G, pay=(.0080, .0140, .0150, .0130, .0080)); G.alt(IC, TUR, kol=0, sargi=SARG, pa=.60, bol=.0, yaka=.030); T = G.T
    t = np.where(T.v[:, 0] > 0, T.kol_t(T.v, "Left")[0], T.kol_t(T.v, "Right")[0]); v, f, W, n = K.kes(T.v, T.f, np.where(T.kolW > .12, np.minimum(1.99 - t, T.kolW - .12) * .2, -.05), T.W, T.n); T.ekle("ten", v + nrm(n) * .0004, f, TEN, W, nrm(n))
    G.kol_sargi(SARG, 1.42, 1.97, 7); salvar(G); sandalet(G); ic_boya(G, TUR); v, f, W, Yv, WC = ceket(G); atki(G, v, W, Yv); cerceve(G, v, f, W, Yv, WC); kemerler(G); plaka(G, v, f, W, Yv, WC)


if __name__ == "__main__":
    g = sys.argv[1]; os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); G = Kn("ss_karakurishi", g); ss_karakurishi(G); G.yaz("ss_karakurishi", "ozgun"); print("BITTI", g)
