"""ai_kit.py — sıfırdan kurulan setlerin ortak ARAÇLARI (parça değil: her set kendi kesimini, desenini, ölçüsünü verir). 2026-12-30"""
from kanon_k import *
import dar
from scipy.ndimage import gaussian_filter1d as gf
from y_ss_nagisa import boru
from y_ss_yukemuri import kaplama, yumusak_w
H = K.hexc; Z3 = R(0, 0, 1); X3 = R(1, 0, 0)


def ton3(r, a, g):
    r, a, g = (np.asarray(q, float) for q in (r, a, g)); return lambda k: (lambda k: np.where(k > 0, r + (a - r) * k, r + (g - r) * -k))(np.clip(k, -1, 1)[..., None])


def temel(G, ic, pant, sargi, pa=.56, yaka=.030, kol=0, ten=True):
    """iç giysi + baldır sargısı + çıplak kol"""
    dar.tak(G, pay=(.0080, .0140, .0150, .0130, .0080)); G.alt(ic, pant, kol=kol, sargi=sargi, pa=pa, bol=.0, yaka=yaka); T = G.T
    if ten: t = kolt(G, T.v); v, f, W, n = K.kes(T.v, T.f, np.where(T.kolW > .12, np.minimum(1.99 - t, T.kolW - .12) * .2, -.05), T.W, T.n); T.ekle("ten", v + nrm(n) * .0004, f, TEN, W, nrm(n))


def kolt(G, p): return np.where(p[:, 0] > 0, G.T.kol_t(p, "Left")[0], G.T.kol_t(p, "Right")[0])


def salvar(G, renk, pa=.56, prof=(.058, .060, .086, .104, .106, .100, .092, .080, .072), kir=(), koyu=.0, golge=.42, derin=.0110, buzgu=5.0, ucgen=15000, ust_=.046):
    """bol pantolon: prof = paça altı, paça, +2.2, +6.5, diz, diz üstü, kasık, kalça, bel yarıçapları; kir = (açı0, yük0, açı1, yük1, genişlik, kavis) uzun sivri kırışıklar"""
    o, T, j = G.o, G.T, G.j; pa = G.ay + pa * (G.diz - G.ay); ust = G.kalca + ust_ * o; cat = j["LeftUpperLeg"][1] - .055 * o; ys = np.linspace(pa - .03 * o, ust, 60); BC = []; renk = np.asarray(renk, float)
    for sg in (1, -1): m = (T.kolW < .05) & (T.v[:, 0] * sg > .004); C = np.array([(lambda r: (r.max(0) + r.min(0)) / 2)(T.v[m & (np.abs(T.v[:, 1] - y) < .015 * o)]) for y in ys]); BC.append(gf(C[:, [0, 2]], 4, axis=0, mode="nearest"))
    yk = np.maximum.accumulate(np.array([pa - .03 * o, pa, pa + .022 * o, pa + .065 * o, G.diz, G.diz + .11 * o, cat, G.kalca, ust])) + np.arange(9) * 1e-5; rl = gf(np.interp(ys, yk, np.array(prof) * o), 1.2, mode="nearest")
    def fonk(p):
        d = []; rr = np.interp(p[:, 1], ys, rl); g = ss(cat - .01 * o, cat + .035 * o, p[:, 1])
        for sg, C in zip((1, -1), BC): cx = np.interp(p[:, 1], ys, C[:, 0]) + sg * .008 * o; cz = np.interp(p[:, 1], ys, C[:, 1]); d.append(np.maximum(np.hypot(p[:, 0] - cx, (p[:, 2] - cz) * .95) - rr, (.004 + .008 * ss(cat, G.diz, p[:, 1])) * o * (1 - g) - .05 * g - p[:, 0] * sg))
        kal = np.where(p[:, 1] > cat - .06 * o, T.Y.isaretli(p, 8)[0] - .0105 * o, 9.); return Y.smin(np.minimum(*d) + .05 * ss(cat + .02 * o, ust - .01 * o, p[:, 1]), kal, .022)
    v, f = K.sdf_ag(fonk, [-.36 * o, pa - .035 * o, -.34], [.36 * o, ust + .035 * o, .36], h=.0058, yum=1.4, duz=4); v, f = K.kes(v, f, np.minimum(ust - v[:, 1], v[:, 1] - pa)); v, f = K.en_buyuk(v, f, en_az=.2); v = K.kenar_duz(v, f, sig=.007); n = K.normaller(v, f); x, y, z = v.T; sg = np.where(x > 0, 1, -1); cx = np.where(x > 0, np.interp(y, ys, BC[0][:, 0]), np.interp(y, ys, BC[1][:, 0])); cz = np.interp(y, ys, (BC[0][:, 1] + BC[1][:, 1]) / 2); an = np.arctan2((x - cx) * sg, z - cz); u = (y - pa) / o; uk = (G.kalca - pa) / o; vd = np.zeros(len(v)); kb = np.zeros(len(v))
    for a0, u0, a1, u1, w0, kv in kir:
        q = np.linspace(0, 1, 40); A_ = a0 + (a1 - a0) * q + kv * 2 * np.sin(np.pi * q); U_ = (u0 + (u1 - u0) * q) * uk
        for tam in (0, 2 * np.pi, -2 * np.pi): D2 = ((an[:, None] + sg[:, None] * .10 + tam - A_[None]) * .10) ** 2 + (u[:, None] - U_[None]) ** 2; m = D2.argmin(1); d = np.sqrt(D2[np.arange(len(v)), m]); w = w0 * (1 - q[m]) ** .7 * ss(0, .1, q[m]) + 1e-5; vd = np.maximum(vd, np.clip(1 - d / (w * 1.6), 0, 1) * ss(0, .004, w)); kb = np.maximum(kb, np.exp(-((d - w * 2.6) / (w * 1.3 + .003)) ** 2) * ss(0, .005, w))
    buz = (1 - np.abs(np.sin(an * buzgu + .4 * np.sin(u * 20))) ** .55) * ss(.070, .010, u); g = ss(.004 * o, .03 * o, np.abs(x)) * ss(G.kalca + .02 * o, G.kalca - .03 * o, y); vd, kb = vd * g, kb * g; v = K.duzle(v + n * ((-derin * ss(0, .8, np.maximum(vd, buz)) + .0045 * kb * (1 - vd)) * o)[:, None], f, 1); c = renk * (1 + .05 * kb - koyu * ss(.22, .42, vd) - .2 * ss(.3, .9, buz))[:, None]; W = K.agirlik(v, f, T.Y, T.W, 34); Hh = np.zeros_like(W); Hh[:, T.P.ad.index("Hips")] = 1; k_ = ss(G.kalca - .02 * o, ust, v[:, 1])[:, None]; W = W * (1 - k_) + Hh * k_
    T.parca[:] = [q for q in T.parca if q["ad"] not in ("pant", "yan")]; V2, F2, src, ast = K.kenarla(v, f, .0034, .012, adim=3); T.ekle("pant", V2, F2, np.where((ast > .6)[:, None], renk * .5, c[src]), W[src]); G.carp.append((v, f)); G.hedef["pant"] = ucgen; G.pant = (v, f, W, K.Yuzey(v, f)); Yp = G.pant[3]; WP = lambda p: Y.agirlik_kop(T, p, v, W)
    # keskin kenarlı kıvrım gölgesi: yüzeye oturan, iki ucu sivrilen ince parça
    for sg_, C in zip((1, -1), BC):
        for a0, u0, a1, u1, w0, kv in kir:
            q = np.linspace(0, 1, 34); A_ = a0 + (a1 - a0) * q + kv * 2 * np.sin(np.pi * q) - sg_ * .10; yq = pa + (u0 + (u1 - u0) * q) * uk * o; tA, tY = np.gradient(A_) * .10, np.gradient(yq) / o; L_ = np.hypot(tA, tY) + 1e-9; w = w0 * .95 * (1 - q) ** .8 * ss(0, .22, q) + .0004; P = []
            for k in np.linspace(-1, 1, 5): da = -tY / L_ * w * k / .10; dy = tA / L_ * w * k * o; aa = (A_ + da) * sg_; yy = yq + dy; D_ = np.stack([np.sin(aa), 0 * aa, np.cos(aa)], 1); O_ = np.c_[np.interp(yy, ys, C[:, 0]), yy, np.interp(yy, ys, C[:, 1])]; r_ = isin_dis([Yp], O_, D_, .2 * o); r_ = np.where(np.sin(aa) * sg_ > -.45, r_, np.nan); P.append((O_, D_, r_))
            r_ = np.stack([x_[2] for x_ in P], 1); P = np.stack([x_[0] + x_[1] * (x_[2] + .0032 * o)[:, None] for x_ in P], 1); ok = np.isfinite(r_).all(1) & ((P[:, :, 0] * sg_).min(1) > .012 * o) & (np.nan_to_num(r_, nan=9).max(1) < 1.25 * max(prof) * o) & (np.abs(np.gradient(r_[:, 2])) < .02 * o) & (P[:, 2, 1] < G.kalca - .012 * o)
            if ok.sum() < 8: continue
            ip_ = np.flatnonzero(np.diff(np.r_[0, ok.astype(int), 0])); b0, b1 = max(zip(ip_[::2], ip_[1::2]), key=lambda t: t[1] - t[0])
            if b1 - b0 < 8: continue
            P = P[b0:b1]; q = np.linspace(0, 1, len(P)); tp = np.ones(len(P)); tp = tp * (ss(0, .28, q) if b0 > 0 else 1) * (ss(1, .6, q) if b1 < 34 else 1); P = P[:, 2:3] + (P - P[:, 2:3]) * np.maximum(tp, .03)[:, None, None]; vv, ff = Y.levha(P, .0010 * o); T.ekle("kivrim", vv, ff, renk * (1 - golge), WP(vv))
    G.hedef["kivrim"] = 5200; return G.pant


KIR1 = ((1.5, .88, .35, .40, .0125, .10), (.95, .98, -.25, .56, .0110, .08), (.10, .92, -.75, .62, .0095, .06), (2.3, .74, 1.0, .26, .0125, .12), (-.9, .52, .25, .22, .0125, -.10), (1.3, .36, .45, .10, .0110, .06), (3.0, .86, 2.1, .44, .0120, .10), (3.6, .66, 2.6, .24, .0120, .10), (4.6, .46, 3.7, .16, .0115, .08))
KIR2 = ((.7, .97, .9, .52, .011, .05), (-.3, .95, .3, .58, .012, -.06), (1.7, .80, .7, .48, .013, .08), (-1.0, .60, .1, .34, .013, -.08), (1.4, .44, .1, .24, .013, .05), (-.7, .30, .5, .14, .012, -.05), (2.7, .92, 2.4, .5, .012, .05), (3.8, .82, 3.0, .42, .013, -.07), (2.2, .42, 3.3, .20, .013, .06), (4.7, .60, 4.0, .28, .012, .05))
KIR3 = ((1.25, .93, .35, .60, .012, .05), (.35, .97, -.15, .74, .009, .04), (.85, .60, -.35, .42, .013, .06), (1.75, .62, 1.2, .30, .012, .05), (1.0, .34, -.1, .20, .012, .05), (2.2, .90, 1.7, .56, .012, .05), (3.4, .88, 2.6, .60, .012, .05), (2.5, .52, 3.4, .32, .012, -.05), (3.7, .36, 2.8, .18, .011, .05))


def boyun_ten(G, y0=-.075):
    """açık yakalı içliğin üstünde kalan boyun / köprücük teni"""
    T, o = G.T, G.o; v, f, W, n = K.kes(T.v, T.f, np.where(T.kolW < .5, np.minimum(T.v[:, 1] - G.boyun - y0 * o, .16 * o - np.abs(T.v[:, 0])), -.05), T.W, T.n); T.ekle("ten", v + nrm(n) * .0004, f, TEN, W, nrm(n))


def kollar(G): return [(G.j[s + "UpperArm"], G.j[s + "LowerArm"], G.j[s + "Hand"]) for s in ("Left", "Right")]


def ust(G, ad, renk, acikr, golge, kol=(0, 0), r=(.058, .026, 1.5), rl=None, alt=0.0, ac=None, boyun=.006, pay=.0150, etek_ac=0.0, sark=.0, dus=.0, kivrim=.0036, koltuk=.0, ucgen=10000, ic=None, desen=None, omuz=0.0, kes=None, tur=80, yan_pay=.016):
    """gövde + isteğe göre kollu üst. kol = (sol, sağ) kol ucu (0 kolsuz; 1 dirsek; 1.9 bilek); r = (omuz, genişleme, üs); ac(y_metre/o) -> öndeki açıklığın (sol sınır, sağ sınır) x'i (o ile çarpılmamış) ya da None"""
    o, T, j = G.o, G.T, G.j; ny, nz = G.boyun, j["Neck"][2]; alt = G.belY + alt * o; KL = kollar(G); rl = rl or (r, r); TN = ton3(renk, acikr, golge)
    def kt(p):
        """kol boyunca yer (sol, sağ)"""
        O = []
        for a, e, h in KL: ek = nrm((h - a)[None])[0]; O.append(np.where(p[:, 0] * np.sign(e[0]) > 0, (p - a) @ ek / np.linalg.norm(e - a), -9))
        return np.maximum(*O)
    def kol_(p):
        d = np.full(len(p), 9.0)
        for (a, e, h), te, (r0, r1, us) in zip(KL, kol, rl):
            if te <= 0: continue
            L1 = np.linalg.norm(e - a); q = np.full(len(p), 9.0)
            for A, B, t0 in ((a, e, 0), (e, h, 1)):
                ek = nrm((B - A)[None])[0]; L_ = np.linalg.norm(B - A); s = (p - A) @ ek / L_; t = s + t0; c = np.clip(s, -.3 if t0 == 0 else 0, 1.3 if t0 else 1); tg, kO = kol_orta(G, "Left" if a[0] > 0 else "Right"); kay_ = np.stack([np.interp(t, tg, kO[:, i]) for i in range(3)], 1) * ss(.45, .85, t)[:, None]; m = A + ek * (c * L_)[:, None] + kay_ - UP * (sark * o * np.clip(t, 0, 2) ** 1.6)[:, None]; ra = (r0 + r1 * np.clip(t, 0, 2) ** us) * o; d_ = nrm((UP - ek * (ek @ UP))[None])[0]; k_ = p - m + d_ * (dus * (ra - r0 * o))[:, None]; e_ = np.sqrt(k_[:, 0] ** 2 + k_[:, 2] ** 2 + (k_[:, 1] / (1 + 1.1 * sark / r0 * np.clip(t, 0, 2))) ** 2); q = np.minimum(q, np.where((s > -.3) & ((s < 1.02) | (t0 == 1)), e_ - ra, 9.0) if te > 1.05 or t0 == 0 else 9.0)
            d = np.minimum(d, np.maximum(q, (-.15 * L1) - (p - a) @ nrm((e - a)[None])[0]))
        return d
    def sdf(p): b = T.Y.isaretli(p, 8)[0] - (pay + etek_ac * ss(G.belY + .10 * o, alt, p[:, 1])) * o; b = np.maximum(b, np.abs(p[:, 0]) - .28 * o); return Y.smin(b, kol_(p), .012) if max(kol) > 0 else b
    gen = .62 if max(kol) <= 1.3 else .92; v, f = K.sdf_ag(sdf, [-gen * o, alt - .045, -.36], [gen * o, 1.47 * o, .38], h=.0074, yum=1.5, duz=5)
    for i, sg in ((0, 1), (1, -1)):
        t = kt(v); yan = v[:, 0] * sg > .05 * o
        if kol[i] > 0: v, f = K.kes(v, f, np.where((v[:, 0] * sg > .168 * o) & (t > .2), (kol[i] - t) * .22, .05))
        else: a = KL[i][0]; d = (np.abs(v[:, 0]) - (np.abs(a[0]) - .008 * o + omuz * o * ss(a[1] - .02 * o, a[1] + .05 * o, v[:, 1]) - .012 * o * ss(a[1] + .02 * o, a[1] - .06 * o, v[:, 1]))); v, f = K.kes(v, f, np.where(yan, np.maximum(-d, np.minimum(a[1] - (.088 + koltuk) * o - v[:, 1], np.abs(a[0]) + yan_pay * o - np.abs(v[:, 0]))), .05))
    v, f = K.kes(v, f, np.where((kt(v) < .10) | (np.abs(v[:, 0]) < .17 * o), v[:, 1] - alt, .05)); v, f = K.kes(v, f, np.where(np.abs(v[:, 0]) < .10 * o, ny + boyun * o - .25 * (v[:, 2] - nz) - v[:, 1], .05))
    if ac is not None: L_, R_ = ac((v[:, 1] - G.belY) / o); v, f = K.kes(v, f, np.where((v[:, 2] > nz + .005) & (np.abs(v[:, 0]) < .2 * o), np.maximum(v[:, 0] - L_ * o, R_ * o - v[:, 0]), .05))
    if kes is not None: v, f = K.kes(v, f, kes(v))
    v, f = K.en_buyuk(v, f, en_az=.12); v = K.kenar_duz(K.duzle(v, f, 3), f, sig=.011); n = K.normaller(v, f); t = kt(v); y = (v[:, 1] - alt) / o; a = KL[0][0]; an = np.arctan2(v[:, 2] - a[2], v[:, 1] - a[1]); k = ss(.15, .6, t) * np.sin(an * 5 + t * 5) + ss(-.05, -.2, t) * np.sin(np.arctan2(v[:, 0], v[:, 2] - nz) * 11 + 12 * y) * ss(.24, .03, y) + np.exp(-((t - .02) / .10) ** 2) * np.sin(an * 7) * (max(kol) > 0) + np.exp(-((t - 1.02) / .16) ** 2) * np.sin(t * 34 + an * 2)
    v = v + n * (k * kivrim * o)[:, None]; W = K.agirlik(v, f, T.Y, T.W, tur); V2, F2, src, ast = K.cift_yuz(v, f, .0044 * o, 1.3); c = TN(k * .6); c = desen(v, c) if desen is not None else c; T.ekle(ad, V2, F2, np.where((ast > .6)[:, None], np.asarray(golge if ic is None else ic), c[src]), W[src]); G.hedef[ad] = ucgen; G.carp.append((v, f)); G.yuzey(v, f, W); G._kum = (v, f)
    U = type("U", (), {})(); U.v, U.f, U.W, U.Y, U.alt, U.t = v, f, W, K.Yuzey(v, f), alt, t; gm = (np.abs(v[:, 0]) < .160 * o) | (t < .12) & (np.abs(v[:, 0]) < .185 * o); U.Yg = K.Yuzey(v, f[gm[f].all(1)]); U.kt = kt; U.WC = lambda p: Y.agirlik_kop(T, p, v, W); U.n = K.normaller(v, f); return U


def kenarlar(G, U, secici, d, r, c, ad="biye", yum=1.5):
    """üstün kesik kenarından d kadar içeride koşan şerit. secici(orta noktalar) -> hangi kenar"""
    o = G.o; Lp = [np.asarray(L) for L in K.donguler(U.f)]
    for L in Lp:
        P = U.v[L]; m = secici(P)
        if m.sum() < 6: continue
        if m.all(): par = [np.arange(len(L))]; kap = True
        else: s = int(np.argmin(m)); ii = np.roll(np.arange(len(L)), -s); mm = m[ii]; ip = np.flatnonzero(np.diff(np.r_[0, mm.astype(int), 0])); par = [ii[a:b] for a, b in zip(ip[::2], ip[1::2]) if b - a > 6]; kap = False
        for q in par:
            C = P[q]; N = U.n[L[q]]; tg = nrm(np.gradient(C, axis=0)); dis = nrm(np.cross(tg, N)); mer = nrm(U.n[L[q]]); ic = C - dis * d * o; ic2 = C + dis * d * o; C = ic if U.Y.yakin(ic)[3].mean() < U.Y.yakin(ic2)[3].mean() + 1e-9 and np.abs(U.Y.yakin(ic)[3]).mean() <= np.abs(U.Y.yakin(ic2)[3]).mean() else ic2; C, fi, w, _ = U.Y.yakin(C); C = gf(C, yum, axis=0, mode="wrap" if kap else "nearest"); C, fi, w, _ = U.Y.yakin(C); N = nrm(U.Y.al(U.Y.n, fi, w)); u = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]; k = max(int(u[-1] / .009), 8); g = np.linspace(0, u[-1], k, endpoint=not kap); C, N = (np.stack([np.interp(g, u, X[:, i]) for i in range(3)], 1) for X in (C, N)); boru(G, ad, C + N * r * .35 * o, r * o, c, U.WC, kap)
    G.hedef[ad] = 7000


def isin_dis(Ys, O, D, uz=.5):
    """dıştan içe ışın: O ekseninden D yönünde en dış yüzeye uzaklık (nan = yok)"""
    r = np.full(len(O), np.nan)
    for q in Ys: t = q.isin(O + D * uz, -D, uz)[0]; r = np.fmax(r, np.where(np.isfinite(t), uz - t, np.nan))
    return r


def govde_nok(G, Ys, g, y, pay=0.0, yum=0):
    """gövde çevresinde açı (derece, 0 ön, + sol) ve yükseklik → yüzeydeki nokta + yön"""
    a = np.radians(np.atleast_1d(np.asarray(g, float))); y = np.broadcast_to(np.asarray(y, float), a.shape).copy(); D = np.stack([np.sin(a), 0 * a, np.cos(a)], 1); O = np.c_[0 * a, y, np.full(len(a), G.j["Hips"][2] * .5 + G.j["Neck"][2] * .5)]; r = isin_dis(Ys, O, D, .3); ok = np.isfinite(r); r = np.interp(np.arange(len(a)), np.flatnonzero(ok), r[ok]) if ok.any() else np.full(len(a), .12); r = gf(r, yum, mode="nearest") if yum else r; return O + D * (r + pay * G.o)[:, None], D


def on_nok(G, Ys, x, y, pay=0.0, arka=False):
    """önden (arkadan) izdüşüm: x, y (metre) → yüzey noktası + normal"""
    x, y = np.asarray(x, float), np.asarray(y, float); s = -1.0 if arka else 1.0; O = np.c_[x, y, np.zeros(len(x))]; b, N = np.full(len(x), -9.0), np.tile(Z3 * s, (len(x), 1)).astype(float)
    for q in Ys: t, fi, w = q.isin(O + Z3 * s * .5, np.tile(-Z3 * s, (len(x), 1)), .5); zz = np.where(np.isfinite(t), .5 - t, -9); m = zz > b; b = np.where(m, zz, b); N[m] = nrm(q.al(q.n, fi[m], w[m])) if m.any() else N[m]
    ok = b > -5; b = np.interp(np.arange(len(x)), np.flatnonzero(ok), b[ok]) if ok.any() else np.zeros(len(x)); return np.c_[x, y, s * b] + N * pay * G.o, N


def kol_yuz(G):
    """yalnız kolun kendi yüzeyi: bilek ışını kalçaya çarpmasın"""
    if not hasattr(G, "_kY"): T = G.T; m = (T.kolW > .35) | ((np.abs(T.v[:, 0]) > .235 * G.o) & (T.v[:, 1] > .80 * G.o)); G._kY = K.Yuzey(T.v, T.f[m[T.f].all(1)])
    return G._kY


def kol_orta(G, sd):
    """kol kesitinin gerçek ortası: t -> eksene göre kayma (3)"""
    if not hasattr(G, "_kO"): G._kO = {}
    if sd not in G._kO:
        j = G.j; a, e, h = (j[sd + k] for k in ("UpperArm", "LowerArm", "Hand")); V = kol_yuz(G); V = V.v[np.unique(V.f)]; V = V[V[:, 0] * a[0] > 0]; tg = np.linspace(.3, 2.0, 35); O = []
        for t in tg:
            A, B = (a, e) if t < 1 else (e, h); ek = nrm((B - A)[None])[0]; c = A + (B - A) * (t - (t >= 1)); u = (V - c) @ ek; q = V[(np.abs(u) < .016 * G.o) & (np.linalg.norm(V - c, axis=1) < .11 * G.o)] - c; q = q - (q @ ek)[:, None] * ek; X_ = nrm(np.cross(ek, UP)[None])[0]; Y_ = np.cross(X_, ek); O.append(sum(b * ((q @ b).max() + (q @ b).min()) / 2 for b in (X_, Y_)) if len(q) > 5 else np.zeros(3))
        G._kO[sd] = (tg, gf(np.array(O), 1.5, axis=0, mode="nearest"))
    return G._kO[sd]


def kol_nok(G, sd, t, q, Ys, pay=0.0, uz=.24):
    """kolda t (0 omuz, 1 dirsek, 2 bilek), q açısı (0 üst, + öne) → yüzey noktası, dış yön, eksen"""
    j = G.j; a, e, h = (j[sd + k] for k in ("UpperArm", "LowerArm", "Hand")); t, q = np.broadcast_arrays(np.asarray(t, float), np.asarray(q, float)); sh = t.shape; t, q = t.ravel(), q.ravel(); on = t < 1; A = np.where(on[:, None], a, e); ek = np.where(on[:, None], nrm((e - a)[None]), nrm((h - e)[None])); L_ = np.where(on, np.linalg.norm(e - a), np.linalg.norm(h - e)); O = A + ek * ((t - ~on) * L_)[:, None]; tg, kO = kol_orta(G, sd); O = O + np.stack([np.interp(t, tg, kO[:, i]) for i in range(3)], 1); d = nrm(UP - ek * (ek @ UP)[:, None]); x = np.cross(ek, d); x = x * np.sign(x[:, 2:3] + 1e-9); D = np.cos(q)[:, None] * d + np.sin(q)[:, None] * x; r = isin_dis(Ys, O, D, uz * G.o); m = np.nanmedian(r) if np.isfinite(r).any() else .04; r = np.where(np.isfinite(r), r, m); return O + D * (r + pay * G.o)[:, None], D, ek, sh


def kol_halka(G, sd, t, en, Ys, pay, kal, c, ad, WW, egim=0.0, na=61, bom=0.0, tavan=1.35):
    """kolu saran yassı halka / bant (en: eksen boyunca yarı genişlik, t biriminde değil metre/o)"""
    j = G.j; a, e, h = (j[sd + k] for k in ("UpperArm", "LowerArm", "Hand")); L_ = np.linalg.norm((e - a) if t < 1 else (h - e)); q = np.linspace(0, 2 * np.pi, na); s = np.linspace(-1, 1, 5); P = []; RR = []
    for k in s: C, D, ek, _ = kol_nok(G, sd, np.full(na, t) + egim * np.cos(q) + k * en * G.o / L_, q, Ys); P.append(C); O = C.mean(0); RR.append((C, D))
    P = np.stack(P, 1); mer = P[:-1].mean(0); rr = np.linalg.norm(P - mer[None], axis=2); rr = np.minimum(rr, np.median(rr) * tavan).max(1); rr = np.r_[gf(rr[:-1], 2.5, mode="wrap"), 0]; rr[-1] = rr[0]; Dn = nrm((P - mer[None]).reshape(-1, 3)).reshape(P.shape); P = mer[None] + Dn * (rr[:, None] + (pay + bom * (1 - s[None] ** 2)) * G.o)[..., None]; vv, ff = Y.levha(P, kal * G.o); G.T.ekle(ad, vv, ff, c, WW(vv)); return P, Dn


def kol_plaka(G, sd, t0, t1, q0, yari, Ys, WW, c, pay=.0045, ad="levha", civi=True, kal=.0042):
    """kolda / omuzda boş metal levha + köşe perçinleri"""
    q = np.linspace(q0 - yari, q0 + yari, 15); t = np.linspace(t0, t1, 7); Tt, Qq = np.meshgrid(t, q); P, D, ek, sh = kol_nok(G, sd, Tt, Qq, Ys); P = P.reshape(15, 7, 3); D = D.reshape(15, 7, 3); O = P.mean(0); C, _, _, _ = kol_nok(G, sd, Tt, Qq, Ys, -9); r = ((P - C.reshape(15, 7, 3)) * D).sum(2); r = gf(np.minimum(r, np.median(r) * 1.2).max(1), 2, mode="nearest"); P = C.reshape(15, 7, 3) + D * (r[:, None] + pay * G.o)[..., None]; vv, ff = Y.levha(P, kal * G.o); G.T.ekle(ad, vv, ff, c, WW(vv)); G.hedef[ad] = 700
    if civi:
        for i in (1, 13):
            for k in (1, 5): e_ = nrm((P[i, 6] - P[i, 0])[None])[0]; b = Y.kutu(P[i, k] + D[i, k] * .0008 * G.o, np.cross(e_, D[i, k]), e_, D[i, k], .0022 * G.o, .0022 * G.o, .0016 * G.o, .0012); G.T.ekle("civi", b[0], b[1], np.asarray(c) * .5, WW(b[0]))
        G.hedef["civi"] = 300
    return P, D


def cokgen(G, ad, P2, izd, c, WW, kal=.0024, bol=6, kenar=None, bomb=0.0):
    """düzlemde verilen çokgeni (n,2) izd(p2)->(nokta, normal) ile yüzeye oturtur: ortadan yelpaze, sık bölünmüş, kalınlıklı"""
    P2 = np.asarray(P2, float); n = len(P2); m = P2.mean(0); s = np.linspace(0, 1, bol + 1); cev = np.concatenate([P2[i] + (P2[(i + 1) % n] - P2[i]) * np.linspace(0, 1, bol, endpoint=False)[:, None] for i in range(n)]); k = len(cev); V = np.concatenate([m + (cev - m) * q for q in s[1:]] + [m[None]]); F = []; i = np.arange(k); r = (i + 1) % k
    for h in range(bol - 1): a, b = h * k, (h + 1) * k; F += [np.stack([a + i, b + i, b + r], 1), np.stack([a + i, b + r, a + r], 1)]
    F.append(np.stack([np.full(k, bol * k), i, r], 1)); F = np.concatenate(F); Q, N = izd(V); d = np.r_[np.repeat(1 - s[1:], k), 1.0]; ustt = Q + N * ((kal + bomb * d) * G.o)[:, None]; altt = Q - N * .0012 * G.o; e = (bol - 1) * k + i; e2 = (bol - 1) * k + r; nv = len(V); no = np.cross(ustt[F[:, 1]] - ustt[F[:, 0]], ustt[F[:, 2]] - ustt[F[:, 0]]); F = F if (no * N[F[:, 0]]).sum() > 0 else F[:, ::-1]; ters = (np.cross(ustt[F[:, 1]] - ustt[F[:, 0]], ustt[F[:, 2]] - ustt[F[:, 0]]) * N[F[:, 0]]).sum()
    y1 = np.concatenate([np.stack([e, e + nv, e2 + nv], 1), np.stack([e, e2 + nv, e2], 1)]); VV = np.r_[ustt, altt]; no = np.cross(VV[y1[:, 1]] - VV[y1[:, 0]], VV[y1[:, 2]] - VV[y1[:, 0]]); dis = VV[y1[:, 0]] - ustt.mean(0); y1 = y1 if (no * dis).sum() > 0 else y1[:, ::-1]; c = np.asarray(c, float); C = np.tile(c, (2 * nv, 1)) if c.ndim == 1 else np.r_[c, c]
    if kenar is not None: C[(bol - 1) * k:bol * k] = kenar; C[nv + (bol - 1) * k:nv + bol * k] = kenar
    G.T.ekle(ad, VV, np.r_[F, y1], C, WW(VV))


def halka_bel(G, Ys, y0, h, nr, sek, c, ad, WW, kal=.0050, pay=.004, na=200, yum=3, egim=0.0, faz=0.0, sinir=.20):
    """beli her yükseklikte kendi yarıçapıyla saran kuşak / kemer; sek(a, s) -> ek kabarma (o ile çarpılmamış). döner P, r, D"""
    o = G.o; cz = G.j["Hips"][2]; a = np.linspace(0, 2 * np.pi, na, endpoint=False); D = np.stack([np.sin(a), 0 * a, np.cos(a)], 1); s = np.linspace(0, 1, nr); r = np.zeros((na, nr)); yy = y0 + (s - .5) * h * o; ek = egim * o * np.sin(a + faz)
    for k in range(nr): z = isin_dis(Ys, np.c_[0 * a, yy[k] + ek, np.full(na, cz)], D, .5); r[:, k] = np.where(np.isfinite(z) & (z < sinir * o), z, 0)
    r = np.where(r > .05 * o, r, np.median(r, 0)[None]); r = gf(np.maximum(r, gf(r, 5, axis=0, mode="wrap")), yum, axis=0, mode="wrap"); r = gf(r, max(nr / 10, .6), axis=1, mode="nearest") + pay * o; aa = np.r_[np.arange(na), 0]; b = sek(a[:, None], s[None]) * np.ones_like(r); P = R(0, 0, cz) + D[aa][:, None] * (r + b * o)[aa][..., None]; P[..., 1] = yy[None] + ek[aa][:, None]; vv, ff = Y.levha(P, kal * o); cc = np.asarray(c, float)
    if cc.ndim == 3: cc = np.r_[cc[aa].reshape(-1, 3), cc[aa].reshape(-1, 3)]; cc = np.r_[cc, np.tile(cc.mean(0), (len(vv) - len(cc), 1))]
    G.T.ekle(ad, vv, ff, cc, WW(vv)); return P, r + b * o, D, cz, yy


def sabit(G, **k): T = G.T; WB = np.zeros((1, T.W.shape[1])); [WB.__setitem__((0, T.P.ad.index(a)), b) for a, b in k.items()]; return lambda p: np.repeat(WB, len(p), 0)


def kutu(G, ad, p, X_, U_, N, x, y, z, w, h, d, c, WW, b=.0022): o = G.o; q = Y.kutu(p + (X_ * x + U_ * y + N * z) * o, X_, U_, N, w * o, h * o, d * o, b * o); G.T.ekle(ad, q[0], q[1], c, WW(q[0]))


def toka(G, p, X_, U_, N, w, h, c, WW, k=.0028, ad="tokak", dil=True):
    for x, y, a, b in ((-w, 0, k, h), (w, 0, k, h), (0, h, w, k), (0, -h, w, k)) + (((.1 * w, 0, w * .9, k * .65),) if dil else ()): kutu(G, ad, p, X_, U_, N, x, y, 0, a, b, .0026, c, WW, .0014)
    G.hedef[ad] = 900


def etek(G, Ys, y0, panolar, renk, acikr, golge, ic=None, ns=40, ad="palto", ucgen=12000, dalga=9, dal=.0075, kalca=0.0):
    """kuşağın altından inen paneller. panolar: (açı0, açı1, boy(derece), pay, açılma, adet)"""
    o, T, j = G.o, G.T, G.j; cz = j["Hips"][2]; pv, pf, Wp, Yp = G.pant; O_ = []; TN = ton3(renk, acikr, golge)
    def Wf(vv): w = Y.agirlik_kop(T, vv, pv, Wp); w[:, G.kolI] = 0; w = w / w.sum(1, keepdims=True) * (1 - kalca); w[:, T.P.ad.index("Hips")] += kalca; return w
    for d0, d1, boyf, pay, ac, na in panolar:
        dg = np.linspace(d0, d1, na); a = np.radians(dg); D = np.stack([np.sin(a), 0 * a, np.cos(a)], 1); O = np.c_[0 * a, 0 * a, np.full(na, cz)]; s = np.linspace(0, 1, ns); yk = y0 - (boyf(dg) * o)[:, None] * s; r0 = isin_dis(list(Ys) + [Yp], O + UP * y0, D, .5); r0 = np.where(np.isfinite(r0) & (r0 < .24 * o), r0, np.nanmedian(r0)); r = np.stack([np.nan_to_num(isin_dis([Yp], O + UP * yk[:, k:k + 1], D, .5)) for k in range(ns)], 1); r = np.where(r < .32 * o, r, 0); r = np.maximum(r, r0[:, None] - .008 * o); r = np.maximum.accumulate(r, 1); r = np.maximum(r, gf(np.maximum(r, gf(r, 6, axis=0, mode="nearest")), 5, axis=0, mode="nearest")); r = gf(gf(r, 3, axis=0, mode="nearest"), 2.5, axis=1, mode="nearest"); kiv = np.sin(a * dalga + .6); r = r + (pay + ac * s ** 1.2 + dal * kiv[:, None] * s ** 1.1) * o; P = O[:, None] + D[:, None] * r[..., None]; P[..., 1] = yk
        Wq = yumusak_w(P, Wf, 11); kaplama(G, ad, P, np.repeat(D, ns, 0), .0044 * o, TN(np.repeat((kiv * .6)[:, None], ns, 1) * s), golge if ic is None else ic, Wq); w = Wq(np.zeros((2 * na * ns, 3)))[:na * ns]; fq = K.izgara_yuz(na, ns); q = K.Yuzey(P.reshape(-1, 3), fq); q = q if (q.n * np.repeat(D, ns, 0)).sum() > 0 else K.Yuzey(P.reshape(-1, 3), fq[:, ::-1]); O_.append(type("E", (), dict(P=P, dg=dg, Y=q, w=w, WC=staticmethod(lambda p, V=P.reshape(-1, 3), w=w: Y.agirlik_kop(T, p, V, w)))))
    G.hedef[ad] = ucgen; return O_


def uc(G, Ys, g0, g1, y0, L_, en, c, WW, ad="serit", pay=.0125, dal=.004, faz=0.0, yirt=0.0, nv=44, nw=11, egri=.4, kal=.0032):
    """kuşaktan sarkan bez uç: yüzeyin üstünden iner"""
    o = G.o; cz = G.j["Hips"][2]; q = np.linspace(0, 1, nv); w = np.linspace(-1, 1, nw); ga = np.radians(g0 + (g1 - g0) * q); D = np.stack([np.sin(ga), 0 * ga, np.cos(ga)], 1); yy = y0 - L_ * q * o; rq = np.zeros(nv)
    for dg in (-.16, 0, .16): Dd = np.stack([np.sin(ga + dg), 0 * ga, np.cos(ga + dg)], 1); z = np.nan_to_num(isin_dis(Ys, np.c_[0 * q, yy, np.full(nv, cz)], Dd, .6)); rq = np.maximum(rq, np.where(z < .36 * o, z, 0))
    rq = np.where(rq > .05 * o, rq, np.nan); ok = np.isfinite(rq); rq = np.interp(np.arange(nv), np.flatnonzero(ok), rq[ok]); rq = np.maximum(rq, gf(rq, 2, mode="nearest")); rq = gf(rq, 1.5, mode="nearest") + pay * o; tn = np.cross(UP, D); gen = en * (.55 + .45 * ss(0, .35, q)) * o; yr = yirt * np.abs(((w * 2.7 + .3 + faz) % 1) - .5) * 2; P = np.stack([R(0, 0, cz) + D * (rq + dal * o * np.sin(k * 4 + q * 7 + faz))[:, None] + UP * yy[:, None] + tn * (k * gen)[:, None] - UP * (ss(.75, 1, q) * ((k * .5 + .5) * egri * en * 2 + y_) * o)[:, None] for k, y_ in zip(w, yr)], 1); vv, ff = Y.levha(P, kal * o); G.T.ekle(ad, vv, ff, G.boya(vv, ff, c, .7, .010), WW(vv)); G.hedef[ad] = 1600; return P


def etek_w(G, ust_y, WW, ad="palto"):
    """uçların ağırlığı: üstte kuşak, altta eteğin kendi ağırlığı"""
    V = np.concatenate([q["v"] for q in G.T.parca if q["ad"] == ad]); W = np.concatenate([q["W"] for q in G.T.parca if q["ad"] == ad]); return lambda p: (lambda k: WW(p) * (1 - k) + Y.agirlik_kop(G.T, p, V, W) * k)(ss(ust_y, ust_y - .06 * G.o, p[:, 1])[:, None])


def pant_w(G, ust_y, WW):
    """önde sarkan uç: bacak ağırlığı iki bacak arasında yumuşak geçer (yırtılmaz)"""
    ad = G.T.P.ad; L_ = [i for i, a in enumerate(ad) if a.startswith("Left") and "Leg" in a]; R_ = [ad.index(ad[i].replace("Left", "Right")) for i in L_]
    def f(p):
        k = ss(ust_y, ust_y - .10 * G.o, p[:, 1])[:, None] * .55; w = Y.agirlik_kop(G.T, p, G.pant[0], G.pant[2]); t = w[:, L_] + w[:, R_]; m = ss(-.075 * G.o, .075 * G.o, p[:, 0])[:, None]; w[:, L_] = t * m; w[:, R_] = t * (1 - m); return WW(p) * (1 - k) + w * k
    return f


def yaka(G, U, renk, ic, d0=17, boy=.09, on_boy=0.0, alt=-.034, ac=.030, us=1.5, kal=.0065, d1=None, on_alt=-.010, ad="yaka", na=150, nr=20, kose=0.0, rmax=.098, itme=0.0):
    """dik / dışa yatan yaka; d0: öndeki açıklığın yarı açısı"""
    o, j = G.o, G.j; ny, nz = G.boyun, j["Neck"][2]; d1 = 360 - d0 if d1 is None else d1; dg = np.linspace(d0, d1, na); a = np.radians(dg); D = np.stack([np.sin(a), 0 * a, np.cos(a)], 1); on = .5 + .5 * np.cos(a); sv = np.abs((dg + 180) % 360 - 180); al = ny + (alt + on_alt * on - .012 * ss(130, 180, sv) + .016 * np.exp(-((sv - 92) / 40) ** 2)) * o; b = (boy + on_boy * on ** 2 + kose * ss(55, d0, sv)) * o; s = np.linspace(0, 1, nr); r0 = isin_dis([U.Y], np.c_[0 * a, al, np.full(na, nz)], D, .4); ok = np.isfinite(r0); r0 = np.interp(np.arange(na), np.flatnonzero(ok), r0[ok]); r0 = gf(np.minimum(r0, rmax * o), 12, mode="nearest") + .005 * o; r = r0[:, None] * (1 - .07 * np.sin(np.pi * np.minimum(s * 1.25, 1)))[None] + (np.broadcast_to(ac(sv) if callable(ac) else ac, (na,)))[:, None] * o * s[None] ** us; P = R(0, 0, nz) + D[:, None] * r[..., None]; P[..., 1] = al[:, None] + b[:, None] * s
    for _ in range(5 if itme else 0): q_ = P.reshape(-1, 3); dd, fi, w = U.Y.isaretli(q_, 8); P = (q_ + nrm(U.Y.al(U.Y.n, fi, w)) * (np.maximum(itme * o * np.tile(ss(0, .3, s), na) - dd, 0) * (dd > -.06 * o))[:, None]).reshape(P.shape); P = np.stack([gf(P[..., k], 1.5, axis=0, mode="nearest") for k in range(3)], 2)
    KW = np.isin(np.arange(U.W.shape[1]), G.kolI)
    WC = lambda p: (lambda w: w / np.maximum(w.sum(1, keepdims=True), 1e-6))(np.where(KW[None], 0, U.WC(p))); kaplama(G, ad, P, np.repeat(D, nr, 0), kal * o, renk, ic, WC); G.hedef[ad] = 4500; return P, D, WC


def ip(G, ad, L, r, c, WW, kapali=False, burgu=0, n=3):
    """düz ip ya da n telli burma halat"""
    if not burgu: return boru(G, ad, L, r, c, WW, kapali)
    u = np.r_[0, np.cumsum(np.linalg.norm(np.diff(L, axis=0), axis=1))]; m = max(int(u[-1] / (r * .75)), 12); g = np.linspace(0, u[-1], m, endpoint=not kapali); L = np.stack([np.interp(g, u, L[:, i]) for i in range(3)], 1); tg = nrm(np.gradient(L, axis=0)); N = nrm(np.cross(tg, UP + tg * .1 + X3 * .01)); B = np.cross(tg, N); tur = max(round(u[-1] / burgu), 1) if kapali else u[-1] / burgu
    for k in range(n): f = 2 * np.pi * (g / u[-1] * tur + k / n); boru(G, ad, L + (N * np.cos(f)[:, None] + B * np.sin(f)[:, None]) * r * .55, r * .60, np.asarray(c) * (1 - .10 * (k == 1)), WW, kapali)


def sandalet(G, koyu, bilek, kayislar=((.112, .0150, .20), (.062, .0140, .30)), bagl=((.004, .0120), (.036, .0110)), konc=.085, ek=.0078):
    """açık burunlu kayışlı sandalet; taban ayak_bak'taki koyu_sandalet"""
    o, T, j = G.o, G.T, G.j; fz = j["LeftFoot"][2]; y, z = T.v[:, 1], T.v[:, 2]; govde = T.kolW < .05
    def kes(s_, ad, pay, c, kal=None):
        v, f, W, n = K.kes(T.v, T.f, np.where(govde, s_, -1), T.W, T.n); v = v + nrm(n) * (pay * o)
        if kal: v = K.kenar_duz(K.duzle(v, f, 3), f, sig=.009); v, f, src, ast = K.cift_yuz(v, f, kal * o, 1.2); W = W[src]
        T.ekle(ad, v, f, c, W)
    kes(np.minimum(G.ay + .07 * o - y, y + 1), "ayakten", .0040, TEN)
    for z0, h, eg in kayislar: kes(np.minimum(np.minimum(h * o - np.abs(z - fz - z0 * o + eg * (y - .05 * o)), y - .003 * o), G.ay + .014 * o - y), "skayis", .0085, koyu, .0046)
    for y0, h in bagl: kes(h * o - np.abs(y - G.ay - y0 * o - .25 * (z - fz)), "skayis", ek + .0030, koyu, .0046)
    kes(np.minimum(np.minimum(.016 * o - np.abs(z - fz + .030 * o), y - .003 * o), G.ay - y), "skayis", .0085, koyu, .0046); kes(np.minimum(G.ay + konc * o - y, y - G.ay - .026 * o), "ayaksargi", ek, bilek); G.hedef.update(ayakten=2600, skayis=3000, ayaksargi=900)


def kirik(G, ad, kutu_, ic, izd, WW, renkler, boyut=.030, kay=.9, pay_=.0016, tohum=1, kal=.0030, bosluk=0.0, uz=1.7):
    """kırık cam / buz döşemesi: uzunca üçgen parçalar. kutu_ (x0,x1,y0,y1) metre/o; ic(merkez) -> bool; izd(p2 metre/o) -> nokta, normal"""
    from scipy.spatial import Delaunay
    izd2 = lambda q: (lambda a: (a[0] + a[1] * pay_ * G.o, a[1]))(izd(q)); r = np.random.default_rng(tohum); x0, x1, y0, y1 = kutu_; X, Y_ = np.meshgrid(np.arange(x0 - .08, x1 + .08, boyut), np.arange(y0 - .08, y1 + .08, boyut * uz)); P = np.c_[X.ravel(), Y_.ravel()]; P[:, 0] += (np.indices(X.shape)[0].ravel() % 2) * boyut * .5; P += r.uniform(-.36, .36, P.shape) * boyut * [1, uz]; Pk = P + np.c_[P[:, 1] * kay * 0, P[:, 0] * kay]; n = 0
    for t in Delaunay(P).simplices:
        q = Pk[t]; m = q.mean(0)
        if not ic(m[None])[0] or r.random() < bosluk: continue
        l_ = [np.linalg.norm(q[(i + 1) % 3] - q[(i + 2) % 3]) for i in range(3)]; per = sum(l_); al = abs(np.cross(q[1] - q[0], q[2] - q[0])) / 2; rin = 2 * al / per
        if rin < .0042: continue
        inc = (q * np.array(l_)[:, None]).sum(0) / per; q = inc + (q - inc) * (1 - .0019 / rin); c = np.asarray(renkler[r.integers(len(renkler))], float) * r.uniform(.92, 1.06); cokgen(G, ad, q, izd2, c, WW, kal, bol=3, bomb=.0012); n += 1
    print("kirik", ad, n); G.hedef[ad] = max(n * 34, G.hedef.get(ad, 0))


def aci_izd(G, Ys, yaricap=.125):
    """(yay uzunluğu, yükseklik-bel) metre/o → gövde yüzeyi"""
    def f(q): P, D = govde_nok(G, Ys, np.degrees(q[:, 0] / yaricap), G.belY + q[:, 1] * G.o); y = Ys[0]; fi = y.yakin(P); N = nrm(y.al(y.n, fi[1], fi[2])); N = np.where(((N * D).sum(1) < 0)[:, None], -N, N); return P, N
    return f


def duz_izd(p, X_, U_, N): return lambda q: (p + X_ * q[:, :1] + U_ * q[:, 1:2], np.tile(N, (len(q), 1)))


def etek_izd(G, E, yaricap=.125):
    """(yay, bel altı yol) metre/o → etek panosu yüzeyi"""
    from scipy.ndimage import map_coordinates as mc
    na, ns = E.P.shape[:2]; top = np.linalg.norm(np.diff(E.P, axis=1), axis=2).sum(1).mean() / G.o
    def f(q): a = np.interp(np.degrees(q[:, 0] / yaricap), E.dg, np.arange(na)); s = np.clip(q[:, 1] / top, 0, 1) * (ns - 1); P = np.stack([mc(E.P[..., k], [a, s], order=1) for k in range(3)], 1); b = np.radians(np.interp(a, np.arange(na), E.dg)); return P, np.stack([np.sin(b), 0 * b, np.cos(b)], 1)
    f.top = top; return f


def canta(G, Ys, g, y, w, h, d, c, WW, dugme=None, kapak=.45, pay=.012, ad="canta"):
    """kemerde duran kapaklı çanta: gövde + öne taşan kapak + düğme"""
    p, D = govde_nok(G, Ys, [g], y); N = D[0]; q_ = [govde_nok(G, list(Ys) + [G.pant[3]], [g - 9, g, g + 9], y + k * h * G.o)[0] for k in (-.9, -.3, .3)]; p = p + N * max(((q - p[0]) @ N).max() for q in q_); X_ = np.cross(UP, N); p = p[0] + N * (pay + d) * G.o
    kutu(G, ad, p, X_, UP, N, 0, 0, 0, w, h, d, c, WW, .0045); kutu(G, ad, p, X_, UP, N, 0, h * (1 - kapak) + .001, .0022, w * 1.07, h * kapak + .002, d * 1.05, np.asarray(c) * 1.12, WW, .0040)
    if dugme is not None: kutu(G, "tokak", p, X_, UP, N, 0, h * (1 - 1.5 * kapak), d + .0030, .0052, .0052, .0026, dugme, WW, .0020)
    G.hedef[ad] = 900; return p, X_, N


def eldiven(G, renk, uz=.080, geri=.045, pay=.0028, yanlar=("Left", "Right"), koyu=.65):
    """parmaksız eldiven: el gövdesinin kendi yüzeyinden"""
    o, T, j = G.o, G.T, G.j; renk = np.asarray(renk, float)
    for sd in yanlar:
        sg = 1 if sd == "Left" else -1; e, h = j[sd + "LowerArm"], j[sd + "Hand"]; ek = nrm((h - e)[None])[0]; q = (T.v - h) @ ek; yer = (T.v[:, 0] * sg > .1) & (T.kolW > .3); v, f, W, n = K.kes(T.v, T.f, np.where(yer, np.minimum(uz * o - q, q + geri * o), -.05), T.W, T.n); v, f, W, n = K.en_buyuk(v, f, W, nrm(n)); v = v + n * pay * o; V2, F2, src, ast = K.kenarla(v, f, .0018, .004); T.ekle("eldiven", V2, F2, np.where((ast > .6)[:, None], renk * koyu, renk), W[src])
    G.hedef["eldiven"] = 1900 * len(yanlar)


def kol_kumas(G, U, sd):
    """giysinin yalnız kol parçası (ışın gövdeye çarpmasın)"""
    sg = 1 if sd == "Left" else -1; gm = (U.v[:, 0] * sg > .165 * G.o) & (U.t > .10); return K.Yuzey(U.v, U.f[gm[U.f].all(1)])


def bacak_nok(G, sd, a, y, pay, Ys, uz=.11):
    """baldır çevresi: a 0 ön, + dış; y metre"""
    A_, B_ = G.j[sd + "Foot"], G.j[sd + "LowerLeg"]; sg = 1 if sd == "Left" else -1; a, y = (np.asarray(q, float) for q in np.broadcast_arrays(a, y)); c = A_ + (B_ - A_) * ((y - A_[1]) / (B_[1] - A_[1]))[:, None]; D = np.stack([np.sin(a) * sg, 0 * a, np.cos(a)], 1); c[:, 1] = y; r = isin_dis(Ys, c, D, uz * G.o); m = np.nanmedian(r); r = np.where(np.isfinite(r), r, m); return c + D * (np.minimum(r, m * 1.25) + pay * G.o)[:, None], D


def firca(G, ad, L, en, izd, c, WW, kal=.0020, pay=.0020, tel=0, tohum=1, n=46):
    """fırça darbesi: 2B yol üstünde değişen genişlikte şerit; ucu tel tel ayrılır. en(q 0..1) metre/o"""
    from scipy.interpolate import CubicSpline
    L = np.asarray(L, float); u = np.r_[0, np.cumsum(np.linalg.norm(np.diff(L, axis=0), axis=1))]; q = np.linspace(0, 1, n); S = CubicSpline(u / u[-1], L); r = np.random.default_rng(tohum); C = S(q); t = S(q, 1); t /= np.linalg.norm(t, axis=1)[:, None] + 1e-9; N2 = np.c_[-t[:, 1], t[:, 0]]
    def serit(C, w, ad_): P = np.stack([(lambda a: a[0] + a[1] * pay * G.o)(izd(C + N2[:len(C)] * (w * k)[:, None])) for k in np.linspace(-1, 1, 7)], 1); vv, ff = Y.levha(P, kal * G.o); G.T.ekle(ad_, vv, ff, c, WW(vv))
    w = np.asarray(en(q), float) * (1 + .10 * gf(r.normal(0, 1, n), 1.2)); serit(C, np.maximum(w, .0003), ad)
    for k in range(tel): f = r.uniform(-1.15, 1.15); q0 = r.uniform(.30, .60); m = q > q0; m = m if m.sum() > 6 else q > .5; C2 = C[m] + N2[m] * (en(np.full(m.sum(), .55)) * f)[:, None]; s = np.linspace(0, 1, m.sum()); P, Nn = izd(C2); boru(G, ad, P + Nn * pay * G.o, (.0022 * (1 - s) + .0003) * G.o, c, WW)


def leke(G, ad, merkez, r, izd, c, WW, tohum=1, kal=.0022):
    rs = np.random.default_rng(tohum); a = np.linspace(0, 2 * np.pi, 11, endpoint=False); cokgen(G, ad, np.asarray(merkez) + np.c_[np.cos(a), np.sin(a)] * (r * rs.uniform(.78, 1.2, 11))[:, None], izd, c, WW, kal, bol=2)


def kristal(G, ad, a, yon, en, N, boy, gen, kalk, sirt, c, WW):
    """yüzeye yatan, ucu kalkık sivri kristal / pul (düz yüzlü): a başlangıç, yon uzunluk yönü, en yan yön"""
    o = G.o; A = a + N * .0005 * o; C = a + yon * boy * o + N * kalk * o; m = a + yon * boy * .42 * o; B, D = m + en * gen * o + N * (.0008 + kalk * .35) * o, m - en * gen * o + N * (.0008 + kalk * .35) * o; M = m + N * (sirt + kalk * .45) * o; F = [(A, B, M), (B, C, M), (C, D, M), (D, A, M), (B, A, D), (D, C, B)]; ton_ = (1.0, 1.22, .92, .80, .7, .7); V, f, cc = [], [], []
    ters = np.cross(B - A, M - A) @ N < 0
    for (p, q, r), t in zip(F, ton_): i = len(V); V += [p, q, r]; f.append((i, i + 2, i + 1) if ters else (i, i + 1, i + 2)); cc += [np.clip(np.asarray(c) * t, 0, 1)] * 3
    V = np.array(V); G.T.ekle(ad, V, np.array(f), np.array(cc), np.repeat(WW(np.mean([A, C], 0)[None]), len(V), 0))


def origami(G, ad, E, satirlar, c1, c2, en=.030, boy=.095, kalk=.020, tohum=2):
    """etek panosu üstünde aşağı bakan katlanmış sivri parçalar. satirlar: (s, açı listesi)"""
    o = G.o; f = etek_izd(G, E); r = np.random.default_rng(tohum); u = np.linspace(-1, 1, 9); v = np.linspace(0, 1, 13)
    for s, acl in satirlar:
        for g in acl:
            w = en * r.uniform(.9, 1.12); L = boy * r.uniform(.9, 1.15); kay = r.uniform(-.25, .25); U_, V_ = np.meshgrid(u, v, indexing="ij"); x = np.radians(g) * .125 + w * U_ * (1 - V_) ** .92 + kay * w * V_; y = s * f.top + L * V_; P, N = f(np.c_[x.ravel(), np.minimum(y.ravel(), f.top)]); P = P - UP * (np.maximum(y.ravel() - f.top, 0) * o)[:, None] + N * ((.0060 + kalk * V_.ravel() + .0065 * (1 - np.abs(U_.ravel())) * (1 - V_.ravel() * .5)) * o)[:, None]; P = P.reshape(9, 13, 3)
            for a, b, c in ((0, 5, c1), (4, 9, c2)): vv, ff = Y.levha(P[a:b], .0024 * o); G.T.ekle(ad, vv, ff, np.asarray(c) * r.uniform(.94, 1.05), E.WC(vv))
    G.hedef[ad] = 9000


def calistir(sid, fonk):
    g = sys.argv[1]; os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); G = Kn(sid, g); fonk(G); G.yaz(sid, "ozgun"); print("BITTI", g)
