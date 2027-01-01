"""ss_yilan_zirh: Hebi Yoroi (erkek) — referanstan baştan (2026-12-28). Kaynak: refs/outfits_ss/all/mitsuki_battle_garb/Mitsuki_Garb_1.png + catalog.json.
  - koyu mor-gri bol ÜNİFORMA (bileğe kol, kalçanın altında etek), diz altında biten düz pantolon, burnu açık uzun koyu bot (yz_bitir.py)
  - AÇIK GRİ ZIRH (kalın plaka): ortadan ikiye ayrılan göğüs, iki karın bandı, kasığa inen altıgen plaka, vidalı dik boyunluk, dışa uzanan vidalı omuzluklar, sırt plakaları
python y_ss_yilan_zirh2.py m   sonra _tmp/kiyafet_bl/yz.sh"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, cv2, kit as K, yeni as Y, takim as TK
from kit import ss, nrm
from atolye import At
from scipy.ndimage import gaussian_filter1d as g1, gaussian_filter, grey_dilation, distance_transform_edt, map_coordinates
from scipy.spatial import cKDTree
g = sys.argv[1] if len(sys.argv) > 1 else "m"; T = Y.Terzi("ss_yilan_zirh", g); o = T.o; j = T.j; AD = T.P.ad; bi = AD.index
UP, ON = np.array([0, 1.0, 0]), np.array([0, 0, 1.0])
TUR = np.array([.180, .178, .285]); TURK = TUR * .5; PANT = TUR * .92; PLK = np.array([.540, .625, .890]); SYH = np.array([.060, .058, .085])
MT = np.array([.760, .770, .800]); TEN = np.array([.9, .72, .58])
boya = lambda v, f, c, cu=.9, le=.03, ol=.16, yum=8, e0=.0016: TK.boya(v, f, c, cukur=cu, leke=le, olcek=ol, yum=yum, e0=e0)[:, :3]
kalca = j["Hips"][1]; uc = j["UpperChest"][1]; ny = j["Neck"][1]; zn = j["Neck"][2]; diz = j["LeftLowerLeg"][1]; ay = j["LeftFoot"][1]; gy = j["Chest"][1]
cz = (j["Hips"][2] + zn) / 2; agz = ay + .046 * o                                                     # agz: ninja sandaletinin ağzı (ayak_bak takar)
S = o / 1.1109; et = kalca - .110 * o; OB = kalca + .10 * S; OH = .05 * S                                 # etek ucu
bel = kalca + .048 * o; pa = ay + .53 * (diz - ay); BIL = 1.80                                          # pantolon ucu; kol ağzı
HED = {}


def tek(ad, v, f, c, W=None, n=None): return T.ekle(ad, v, f, c, W, n)
def kopya(vv, kv, kW): return Y.agirlik_kop(T, vv, kv, kW)
def kol_tmax(p): return np.maximum(T.kol_t(p, "Left")[0] * (p[:, 0] > 0), T.kol_t(p, "Right")[0] * (p[:, 0] < 0))
def kolW_al(p): _, fi, w = T.Y.isaretli(p, 8); return T.Y.al(T.kolW, fi, w)
def firca(Yz, P, w, kal=.0004):
    """yüzeydeki eğri boyunca uçları incelen dikiş çizgisi"""
    q, fi, w_, _ = Yz.yakin(P); N = nrm(Yz.al(Yz.n, fi, w_)); Tg = nrm(np.gradient(q, axis=0)); Bn = nrm(np.cross(N, Tg))
    prof = np.stack([np.stack([np.full_like(w, -.0004), -w], 1), np.stack([np.full_like(w, kal), -w], 1), np.stack([np.full_like(w, kal), w], 1), np.stack([np.full_like(w, -.0004), w], 1)], 1)
    return Y.supur(q + N * .0003, N, Bn, prof)[:2]
def uc_ince(P, w0): return w0 * np.minimum(1, np.minimum(np.arange(len(P)), np.arange(len(P))[::-1]) / 6 + .2)
def disk(c, n, r, h, na=24):
    """düğme: alt yüzü kumaşa gömülü, kenarı yuvarlak, ortası hafif çukur yassı disk"""
    n = nrm(np.atleast_2d(n))[0]; X = nrm(np.cross(UP if abs(n[1]) < .9 else ON, n)[None])[0]; Yv = np.cross(n, X); A = np.linspace(0, 2 * np.pi, na, endpoint=False)
    hal = [(r * .90, -.0008), (r, h * .45), (r * .86, h), (r * .45, h * .86)]; V = [c - n * .0010]
    for rr, hh in hal: V += list(c + n * hh + np.outer(np.cos(A) * rr, X) + np.outer(np.sin(A) * rr, Yv))
    V.append(c + n * h * .80); V = np.array(V); F = []; i = np.arange(na); i2 = (i + 1) % na
    F += list(np.stack([np.zeros(na, int), 1 + i2, 1 + i], 1))
    for k in range(len(hal) - 1): a0, a1 = 1 + k * na, 1 + (k + 1) * na; F += list(np.stack([a0 + i, a0 + i2, a1 + i2], 1)) + list(np.stack([a0 + i, a1 + i2, a1 + i], 1))
    s = 1 + (len(hal) - 1) * na; F += list(np.stack([s + i, s + i2, np.full(na, len(V) - 1)], 1)); F = np.array(F)
    if np.einsum("ij,ij->i", K.normaller(V, F), V - c).mean() < 0: F = F[:, ::-1]
    return V, F
def bant_kes(vc, fc, Wc, s, renk, ad, pay=.0009):
    """giysinin kendi yüzeyinden temiz kenarlı renk bandı (s > 0 kalır): kenarı ağa değil çizgiye göre kesilir"""
    m = (s > -.05)[fc].any(1); u, F = np.unique(fc[m], return_inverse=True); vq = vc[u] + K.normaller(vc, fc)[u] * pay; vv, ff, ww = K.kes(vq, F.reshape(-1, 3), s[u], Wc[u])
    k, F = np.unique(ff, return_inverse=True); vv, ww, ff = vv[k], ww[k], F.reshape(-1, 3); vv = K.kenar_duz(vv, ff, sig=.004); tek(ad, vv, ff, boya(vv, ff, renk, .4, .010, yum=6), ww); return vv, ff


# ================================================================ girdap (Uzumaki) arması: çizilir, işaretli uzaklığa çevrilir (−1..1, içi < 0)
def girdap_sdf(N=640, lw=.050):
    from PIL import Image as I_, ImageDraw as D_
    im = I_.new("L", (N, N), 0); dr = D_.Draw(im); c = N / 2; R = N * .47; w = max(2, int(N * lw))
    dr.ellipse([c - R + w / 2, c - R + w / 2, c + R - w / 2, c + R - w / 2], outline=255, width=w)
    th = np.linspace(0, 2.30 * 2 * np.pi, 900); r = (R - w * .9) * (th / th[-1]) ** .92; a = -th - .55 * np.pi             # merkezden dışa, dış halkaya kavuşur
    dr.line(list(zip(c + r * np.cos(a), c + r * np.sin(a))), fill=255, width=w, joint="curve"); dr.ellipse([c - w * .6, c - w * .6, c + w * .6, c + w * .6], fill=255)
    A = (np.array(im) > 127).astype(np.uint8); d = cv2.distanceTransform(1 - A, cv2.DIST_L2, 5) - cv2.distanceTransform(A, cv2.DIST_L2, 5); h = N / 2
    return lambda u, ww: map_coordinates(d / h, [c - ww * h, c + u * h], order=1, mode="nearest")
def arma_bas(vc, fc, Wc, sdf, c0, n, yukari, boy, renk, ad, pay=.0010, nbol=3):
    """armayı yüzeyin kendisinden keser: c0 merkez, n yüzey normali, yukari armanın üst yönü, boy yarı boy (o biriminde)"""
    nv = K.normaller(vc, fc); n = nrm(np.atleast_2d(n))[0]; X_ = nrm(np.cross(yukari, n)[None])[0]; Y_ = np.cross(n, X_); sz = boy * o
    d = vc - c0; u, ww, h = d @ X_ / sz, d @ Y_ / sz, d @ n
    ok = (np.abs(h) < .05 * o) & ((nv * n).sum(1) > .25) & (np.maximum(np.abs(u), np.abs(ww)) < 1.3); fq = fc[ok[fc].all(1)]
    uq0, F0 = np.unique(fq, return_inverse=True); vq, f1 = vc[uq0] + nv[uq0] * pay, F0.reshape(-1, 3)
    for _ in range(nbol): vq, f1 = K.bol(vq, f1)[:2]
    d = vq - c0; u, ww = d @ X_ / sz, d @ Y_ / sz; vv, ff = K.kes(vq, f1, -sdf(u, ww) * sz)[:2]
    uq, F2 = np.unique(ff, return_inverse=True); vv, ff = vv[uq], F2.reshape(-1, 3); vv = K.kenar_duz(vv, ff, sig=.0008)
    tek(ad, vv, ff, boya(vv, ff, renk, .4, .008, yum=3), kopya(vv, vc, Wc)); HED[ad] = 4000                    # düz parça: içe / yana bakan yüz yok (yaka ağzından bakınca görünmez)


# ================================================================ 1) KÖMÜR SİYAHI PANTOLON: düz paça, bedenden 8-11 mm (bol değil), baldırın ortasında biter
kb = T.govde_boru(j["LeftUpperLeg"][1] - .01, bel + .02, lambda y, A: .0085 * o, sark=.06)
def pay_p(y): return (.0092 + .0030 * ss(bel - .08, bel - .22, y) + .0120 * ss(diz + .22, pa, y)) * o
def alan_p(p): d, fi, w = T.Y.isaretli(p, 8); return Y.smin(d - pay_p(p[:, 1]), T.boru_uzak(p, kb), .008)
v, f = K.sdf_ag(alan_p, [-.30, pa - .04, -.22], [.30, bel + .03, .22], h=.0070, yum=1.3, duz=5); v, f = K.kes(v, f, bel - v[:, 1]); v, f = K.kes(v, f, v[:, 1] - pa); v, f = K.en_buyuk(v, f); v = K.kenar_duz(v, f)
n = K.normaller(v, f); x, y, z = v.T; ba = np.where(x > 0, 1, -1); YJ = [ay, diz, j["LeftUpperLeg"][1]]
lx = x - ba * np.interp(y, YJ, [abs(j["LeftFoot"][0]), abs(j["LeftLowerLeg"][0]), abs(j["LeftUpperLeg"][0])]); lz = z - np.interp(y, YJ, [j["LeftFoot"][2], j["LeftLowerLeg"][2], j["LeftUpperLeg"][2]]); an = np.arctan2(lx * ba, lz)   # 0 ön, + dış yan
h = .0026 * np.exp(-((y - pa - .090 * o) / (.060 * o)) ** 2) * np.sin((y - pa) / o * 140 + 1.3 * np.sin(an * 2 + ba) + .6 * np.sin(an * 3 + .4))   # duble paçanın üstünde yığılma
h += .0022 * np.exp(-((y - diz - .01) / .040) ** 2) * ss(.2, -.6, np.cos(an)) * np.sin((y - diz) * 80 + an * 1.4)                                 # diz arkası
h += .0012 * np.exp(-((y - diz - .02) / .05) ** 2) * ss(.3, .9, np.cos(an)) * np.sin((y - diz) * 60 + an * 2.1)                                   # diz önü
h += .0014 * ss(diz + .20 * o, kalca - .10 * o, y) * np.exp(-((an + .6) / .8) ** 2) * np.sin((y - .8 * lx * ba) / o * 85)                         # iç uylukta kasığa çapraz çekme
v = K.duzle(v + n * (h * o)[:, None], f, 1); Wp = K.agirlik(v, f, T.Y, T.W, 16); Wh = np.zeros_like(Wp); Wh[:, bi("Hips")] = 1; kb_ = ss(kalca - .035 * o, kalca + .025 * o, v[:, 1])[:, None]; Wp = Wp * (1 - kb_) + Wh * kb_
pv, pW, pf = v.copy(), Wp, f; Yp = K.Yuzey(v, f); V2, F2, src, ast = K.kenarla(v, f, .0030, .010, adim=3); tek("pant", V2, F2, np.where((ast > .6)[:, None], PANT * .70, boya(v, f, PANT, .8, .025, yum=12)[src]), Wp[src]); HED["pant"] = 5200
for sd, y_ in Y.YON.items():                                                                           # dış yan dikişi: paçadan kalçaya
    yy = np.linspace(pa + .004 * o, kalca - .02 * o, 120); a_, b_, c_ = j[sd + "Foot"], j[sd + "LowerLeg"], j[sd + "UpperLeg"]
    O = np.stack([np.interp(yy, [a_[1], b_[1], c_[1]], [a_[0], b_[0], c_[0]]), yy, np.interp(yy, [a_[1], b_[1], c_[1]], [a_[2], b_[2], c_[2]])], 1); dr = np.tile([y_ * 1.0, 0, 0], (len(yy), 1)); t_ = Yp.isin(O, dr, .3)[0]; ok = np.isfinite(t_)
    if ok.sum() < 20: print("PANT DİKİŞ YOK", sd); continue
    P = Y.yumusat(O[ok] + dr[ok] * t_[ok][:, None], 2.5); vv, ff = firca(Yp, P, uc_ince(P, .0010 * o), .0005); tek("dikis", vv, ff, PANT * .62, kopya(vv, pv, pW))

HED["dikis"] = 7000


# ================================================================ 3) CEKET: düz kesim, kalçanın ortasına iner; kollar bileğe kadar, hafif bol
B = T.govde_boru(et - .04, ny - .02 * o, lambda y, A: (.013 + .004 * ss(ny - .10 * o, uc, y) + .006 * ss(gy, kalca, y) + .008 * ss(kalca + .05, et, y)) * o, sark=.05)
def kol_eks(p, sd):
    a, b, c = j[sd + "UpperArm"], j[sd + "LowerArm"], j[sd + "Hand"]; O = []
    for u, w in ((a, b), (b, c)): d = w - u; t = ((p - u) @ d) / (d @ d); O.append((t, p - u - np.clip(t, 0, 1)[:, None] * d))
    m = np.linalg.norm(O[0][1], axis=1) <= np.linalg.norm(O[1][1], axis=1)
    return np.where(m, np.minimum(O[0][0], 1), 1 + np.maximum(O[1][0], 0)), np.where(m[:, None], O[0][1], O[1][1])
def kol_r(t, r):
    da = np.linalg.norm(r, axis=1); alt = np.clip(-r[:, 1] / np.maximum(da, 1e-6), 0, 1)
    return (.045 + .009 * ss(.20, 1.10, t) + .006 * ss(1.1, 1.8, t) + .016 * ss(.8, 1.8, t) * alt ** 2) * o
def terimler(p):
    d, fi, w = T.Y.isaretli(p, 8); kw = T.Y.al(T.kolW, fi, w); kab = d - (.013 - .002 * ss(.6, .9, kw)) * o
    kab = np.where((kw > .5) & (kol_tmax(p) > BIL + .10), np.maximum(kab, .02), kab)                 # elin ötesi boş
    govde = Y.smin(kab, T.boru_uzak(p, B), .014); kol = np.full(len(p), 9.0)
    for sd, y_ in Y.YON.items():
        t, r = kol_eks(p, sd); da = np.linalg.norm(r, axis=1); k_ = np.where((p[:, 0] * y_ > .04) & (t > .05), da - kol_r(t, r), 9.0); k_ = np.where(t > BIL + .12, np.maximum(k_, .02), k_); kol = np.minimum(kol, k_)
    return govde, kol
def alan(p): gv, kl = terimler(p); return Y.smin(gv, kl, .034)
v, f = K.sdf_ag(alan, [-.80, et - .06, -.40], [.80, ny + .06 * o, .40], h=.0075, yum=1.5, duz=6)
yk = ny + .006 * o; v, f = K.kes(v, f, (yk - v[:, 1]) - .35 * (v[:, 2] - zn))                         # boyun ağzı (Çin yakası buradan çıkar)
v, f = K.kes(v, f, v[:, 1] - et + .006 * o * np.maximum(-np.cos(np.arctan2(v[:, 0], v[:, 2] - cz)), 0) ** 1.5)   # etek: düz, arkada az uzun
for sd, y_ in Y.YON.items():
    t, d = T.kol_t(v, sd); v, f = K.kes(v, f, np.where((v[:, 0] * y_ > .1) & (d < .150 * o), (BIL - t) * .2, .05))
v, f = K.en_buyuk(v, f); v = K.kenar_duz(v, f, sig=.005)
n = K.normaller(v, f); x, y, z = v.T; an = np.arctan2(x, z - cz); kolda = ss(.30, .70, kolW_al(v))
kt_ = kol_tmax(v); ka = np.arctan2(z, np.abs(x) - .3)
govde_k = .0024 * o * ss(kalca + .04, et, y) * np.sin(an * 7 + 1.2 * np.sin(an * 3))
govde_k += .0020 * o * np.exp(-((y - kalca - .07 * o) / (.05 * o)) ** 2) * ss(.9, 1.4, np.abs(an)) * np.sin(y / o * 120 + 2 * an)
kol_k = .0042 * o * ss(.35, .75, kt_) * np.sin(kt_ * 21 + 1.8 * np.sin(ka * 2 + .5)) * (.5 + .5 * np.sin(ka + kt_ * 4)) * ss(1.82, 1.60, kt_)
kol_k += .0013 * o * np.exp(-((kt_ - 1.0) / .14) ** 2) * np.sin(ka * 7 + 1.1) 
v = K.duzle(v + n * (govde_k * (1 - kolda) + kol_k * kolda)[:, None], f, 7)
W0 = K.agirlik(v, f, T.Y, T.W, 30); y = v[:, 1]
tt = np.clip((kalca - y) / max(.05, kalca - et), 0, 1); wl = np.minimum(tt * 1.6, 1) * (.62 + .35 * ss(.045, .115, np.abs(v[:, 0]))); sg = ss(-.075, .075, v[:, 0]); Hh = np.zeros_like(W0); Hh[:, bi("Hips")] = 1 - wl; Hh[:, bi("LeftUpperLeg")] = wl * sg; Hh[:, bi("RightUpperLeg")] = wl * (1 - sg)
km = (ss(kalca - .04 * o, kalca - .10 * o, y) * (1 - kolda))[:, None]; W0 = W0 * (1 - km) + Hh * km
for sd, y_ in Y.YON.items():
    t, d = T.kol_t(v, sd); b_ = kolda * ss(.12, .36, t) * (v[:, 0] * y_ > .04); m = b_ > 1e-3                  # kol bandının bölgesi (t .38-.62) tamamen kola bağlı
    if not m.any(): continue
    Hk = np.zeros((m.sum(), W0.shape[1])); wq = ss(.62, 1.38, t[m]); Hk[:, bi(sd + "UpperArm")] = 1 - wq; Hk[:, bi(sd + "LowerArm")] = wq; W0[m] = W0[m] * (1 - b_[m, None]) + Hk * b_[m, None]
YM = lambda m_: kalca + (m_ - .995) * S                                                                 # referanstan ölçülen yükseklik (metre) → bu beden
def cokgen(P, r):
    """köşeleri r yarıçapla yuvarlatılmış çokgenin işaretli uzaklığı (içi < 0); P köşeler, metre"""
    P = np.asarray(P, float); al = .5 * (P[:, 0] * np.roll(P[:, 1], -1) - np.roll(P[:, 0], -1) * P[:, 1]).sum(); P = P if al > 0 else P[::-1]
    e = nrm(np.roll(P, -1, 0) - P); n_ = np.c_[e[:, 1], -e[:, 0]]; m_ = np.roll(n_, 1, 0) + n_; m_ = m_ / (1 + (np.roll(n_, 1, 0) * n_).sum(1))[:, None]; Q = P - m_ * r
    def al_(q):
        dm, ic = np.full(len(q), 9.0), np.zeros(len(q), bool)
        for a, b in zip(Q, np.roll(Q, -1, 0)):
            w, k = q - a, b - a; h = np.clip((w @ k) / (k @ k), 0, 1); dm = np.minimum(dm, np.linalg.norm(w - h[:, None] * k, axis=1)); k1 = (a[1] <= q[:, 1]) != (b[1] <= q[:, 1]); ic ^= k1 & (q[:, 0] < a[0] + (q[:, 1] - a[1]) / np.where(b[1] == a[1], 1e-9, b[1] - a[1]) * k[0])
        return np.where(ic, -dm, dm) - r
    return al_
def sabit(D): w_ = np.zeros(len(AD)); [w_.__setitem__(bi(k), q) for k, q in D.items()]; return lambda v_: np.tile(w_, (len(v_), 1))
Wg = sabit(dict(UpperChest=.65, Chest=.35)); Wb1 = sabit(dict(Chest=.85, UpperChest=.15)); Wb2 = sabit(dict(Spine=.55, Chest=.45))
def Wk(v_):                                                                                             # kasık plakası: kalçayla gider, alt ucu bacaklarla az öne açılır
    t_ = ss(YM(1.02), YM(.87), v_[:, 1]) * .96; sg_ = ss(-.075, .075, v_[:, 0]); w_ = np.zeros((len(v_), len(AD))); w_[:, bi("Hips")] = 1 - t_; w_[:, bi("LeftUpperLeg")] = t_ * sg_; w_[:, bi("RightUpperLeg")] = t_ * (1 - sg_); return w_
PL = []                                                                                                 # plakalar: (köşeler, yön, pay, ağırlık, köşe yuvarlaklığı)
for e_ in (1, -1):
    ay_ = lambda P: [(e_ * x_, y_) for x_, y_ in P]
    PL.append((ay_([(.0012, 1.426), (.050, 1.426), (.075, 1.446), (.118, 1.446), (.128, 1.405), (.148, 1.375), (.148, 1.305), (.115, 1.270), (.0012, 1.270)]), 1, .0100, Wg, .006))              # göğüs
    PL.append((ay_([(.0012, 1.440), (.118, 1.446), (.150, 1.375), (.150, 1.300), (.112, 1.262), (.0012, 1.262)]), -1, .0135, Wg, .006))      # sırt
for yon in (1, -1):
    for (a_, b_), W_ in (((1.181, 1.252 if yon > 0 else 1.247), Wb1), ((1.092, 1.166), Wb2)): PL.append(([(-.112, a_), (.112, a_), (.112, b_), (-.112, b_)], yon, .0065, W_, .009))      # karın / bel bantları
PL.append(([(-.120, 1.072), (.120, 1.072), (.158, 1.000), (.076, .772), (-.076, .772), (-.158, 1.000)], 1, .0150, Wk, .014))                         # kasık plakası
PL.append(([(-.112, 1.072), (.112, 1.072), (.145, 1.010), (.105, .905), (-.105, .905), (-.145, 1.010)], -1, .0090, sabit(dict(Hips=1.0)), .014))      # arkada kısa eşi
def plaka_uzak(P, r, v_): P = np.array(P, float); return cokgen(np.c_[P[:, 0] * S, YM(P[:, 1])], r * S)(v_[:, :2])
ORTU = np.full(len(v), 9.0); nz_ = K.normaller(v, f)[:, 2]
for P, yon, pay, W_, r in PL:                                                                          # plakanın altındaki kumaş plakayla birebir gider: kenardan taşmaz
    q_ = np.where((nz_ * yon > .05) & ((v[:, 2] - cz) * yon > .01), plaka_uzak(P, r, v), 9.0); b_ = ss(.034 * S, .004 * S, q_)[:, None]; W0 = W0 * (1 - b_) + W_(v) * b_; ORTU = np.minimum(ORTU, q_) if W_ in (Wg, Wk) else ORTU
kv, kW, kf = v.copy(), W0, f; Yc = K.Yuzey(v, f)
V2, F2, src, ast = K.kenarla(v, f, .0046, .046); c = boya(v, f, TUR, .85, .020, yum=12); ko_ = (kolW_al(v) > .5) & (np.abs(v[:, 0]) > .2)
c = np.where((ast > .6)[:, None], np.where(ko_[src][:, None], TURK, TURK), c[src]); F2 = F2[~((ORTU[src] < -.030 * S) & (ast < .01))[F2].all(1)]; tek("ceket", V2, F2, c, W0[src]); HED["ceket"] = 10000
print("ceket köşe", len(v), "kenar döngüleri", [(len(l), v[l].mean(0).round(2).tolist()) for l in K.donguler(f)])

def ortulu_sil():
    """ceketin HER ZAMAN örttüğü pantolonun arka yarısı silinir (koşuda içinden taşmasın)"""
    sil = 0
    for p in T.parca:
        if p["ad"] != "pant": continue
        vp = p["v"]; m0 = (vp[:, 1] > et + .07 * o) & (vp[:, 1] < bel + .07 * o) & (vp[:, 2] < cz); ort = np.zeros(len(vp), bool); I = np.flatnonzero(m0)
        if len(I):
            d = vp[I] - np.c_[np.zeros(len(I)), vp[I, 1], np.full(len(I), cz)]; d[:, 1] = 0; r = np.linalg.norm(d, axis=1); d = d / np.maximum(r, 1e-6)[:, None]; ort[I] = np.isfinite(Yc.isin(vp[I] + d * .002, d, .14)[0])
            if (~ort).any() and ort.any(): dd = cKDTree(vp[~ort]).query(vp[ort])[0]; io = np.flatnonzero(ort); ort[io[dd < .025 * o]] = False
        m = ~ort[p["f"]].all(1); sil += int((~m).sum()); k = np.unique(p["f"][m]); yy = np.full(len(vp), -1); yy[k] = np.arange(len(k))
        for q in ("v", "n", "c", "W"):
            if p.get(q) is not None and len(p[q]) == len(vp): p[q] = p[q][k]
        p["f"] = yy[p["f"][m]]
    T.parca[:] = [p for p in T.parca if len(p["f"])]; print("ceketin örttüğü pantolon (arka) silindi", sil)
ortulu_sil()

# ---- dikişler: yanlar (koltuk altından eteğe), omuz (boyundan omuz başına), etekte üst dikiş
kolt = j["LeftUpperArm"][1] - .140 * o
for s_ in (1, -1):
    yy = np.linspace(et + .030 * o, kolt, 150); O = np.c_[np.zeros(len(yy)), yy, np.full(len(yy), cz)]; dr = np.tile([s_ * 1.0, 0, 0], (len(yy), 1)); t_ = Yc.isin(O, dr, .6)[0]; ok = np.isfinite(t_) & (t_ < .24 * o)
    if ok.sum() > 20: P = Y.yumusat(O[ok] + dr[ok] * t_[ok][:, None], 2.5); vv, ff = firca(Yc, P, uc_ince(P, .0010 * o), .0005); tek("dikis", vv, ff, TUR * .58, kopya(vv, kv, kW))


# ================================================================ 4) ZIRH: kumaşın yükseklik alanından düzgün, kalın plakalar
gm_ = (kolW_al(kv) < .5)[kf].all(1); Yg = K.Yuzey(kv, kf[gm_]); GX, GY = np.linspace(-.20, .20, 101) * S, np.linspace(YM(.72), YM(1.53), 203)
def yukseklik(yon):
    X_, Y_ = np.meshgrid(GX, GY); O = np.c_[X_.ravel(), Y_.ravel(), np.full(X_.size, yon * .6)]; t_ = Yg.isin(O, np.tile(-ON * yon, (len(O), 1)), .9)[0].reshape(X_.shape); D_ = .6 - t_; D_[~np.isfinite(t_) | (D_ < -.02)] = np.nan          # yön doğrultusunda derinlik
    ix = distance_transform_edt(np.isnan(D_), return_distances=False, return_indices=True); D_ = D_[tuple(ix)]; return gaussian_filter(grey_dilation(D_, size=(9, 7)), (5, 4))
ALN = {1: yukseklik(1), -1: yukseklik(-1)}
def derin(x, y, yon): return map_coordinates(ALN[yon], [np.interp(y, GY, np.arange(len(GY))), np.interp(x, GX, np.arange(len(GX)))], order=1)
def kalip(V_, F_, s_, W_, ad, renk=PLK, kal=.0060, yon=None):
    vv, ff, sd = K.kes(V_, F_, -s_, s_); vv = K.kenar_duz(vv, ff, sig=.0020); n_ = K.normaller(vv, ff)
    if (n_ * (yon(vv) if callable(yon) else yon)).sum() < 0: ff = ff[:, ::-1]; n_ = -n_
    pah = ss(-.0110 * S, -.0020 * S, sd); vv = vv - n_ * (pah * .0030 * S)[:, None]                         # kenarda pah
    V2, F2, src, ast = K.kenarla(vv, ff, kal, .010, adim=3); c_ = boya(vv, ff, renk, .35, .03, yum=4) * (1 - .10 * ss(-.0125 * S, -.0085 * S, sd) * ss(-.0035 * S, -.0075 * S, sd))[:, None]; tek(ad, V2, F2, np.where((ast > .6)[:, None], renk * .45, c_[src]), W_(V2)); return vv, ff
def plaka(P, yon, pay, W_, ad="zirh", r=.012, h=.0042, **k):
    P = np.array(P, float); P = np.c_[P[:, 0] * S, YM(P[:, 1])]; lo, hi = P.min(0) - .01, P.max(0) + .01; xs, ys = np.arange(lo[0], hi[0], h), np.arange(lo[1], hi[1], h); X_, Y_ = np.meshgrid(xs, ys); q = np.c_[X_.ravel(), Y_.ravel()]
    V_ = np.c_[q, yon * (derin(q[:, 0], q[:, 1], yon) + pay * S)]; nx = len(xs); a = (np.arange(len(ys) - 1)[:, None] * nx + np.arange(nx - 1)[None]).ravel(); F_ = np.r_[np.stack([a, a + 1, a + nx + 1], 1), np.stack([a, a + nx + 1, a + nx], 1)]
    return kalip(V_, F_, cokgen(P, r * S)(q), W_, ad, yon=ON * yon, **k)
def vida(c_, n_, r=.0062):
    vv, ff = disk(c_, n_, r * S, .0024); tek("zdugme", vv, ff, np.tile(PLK * .34, (len(vv), 1)), HW(vv)); vv, ff = disk(c_ + n_ * .0016, n_, r * .62 * S, .0018); tek("zdugme", vv, ff, np.tile(PLK * .62, (len(vv), 1)), HW(vv))
for P, yon, pay, W_, r in PL: plaka(P, yon, pay, W_, r=r)
HED["zirh"] = 1300
# ---- plakaları bağlayan siyah kayışlar + koltuk altında yan plaka
def kusak(ad, alt, ust, pay, renk, kal, kes_=None):
    m0 = (kolW_al(kv) < .5) & (np.abs(kv[:, 0]) < .24); vq = kv + K.normaller(kv, kf) * pay; F0 = kf[(m0 & (kv[:, 1] > alt - .05) & (kv[:, 1] < ust + .05))[kf].all(1)]; u_, F0 = np.unique(F0, return_inverse=True); vq, F0, w_ = vq[u_], F0.reshape(-1, 3), kW[u_]; vq = K.duzle(vq, F0, 14)
    for s_ in (lambda q: q[:, 1] - alt, lambda q: ust - q[:, 1]) + ((kes_,) if kes_ else ()): vq, F0, w_ = K.kes(vq, F0, s_(vq), w_)
    vq = K.kenar_duz(vq, F0, sig=.0025); V2, F2, src, ast = K.kenarla(vq, F0, kal, .006, adim=4); tek(ad, V2, F2, np.where((ast > .6)[:, None], renk * .6, boya(vq, F0, renk, .5, .02, yum=4)[src]), w_[src])
for a_, b_ in ((1.200, 1.236), (1.112, 1.146), (1.022, 1.052)): kusak("kusak", YM(a_), YM(b_), .0035 * S, SYH, .0026)
HED["kusak"] = 1500; HED["yplaka"] = 1200

# ---- VİDALI BOYUNLUK: önü V açık, uçları göğse oturur, yanda ve arkada dik
Ln = [l for l in K.donguler(kf) if kv[l][:, 1].mean() > uc]; P0 = kv[max(Ln, key=lambda l: kv[l][:, 1].mean())]; bcn = P0[:, 2].mean(); ang = np.arctan2(P0[:, 0], P0[:, 2] - bcn); o_ = np.argsort(ang); P0, ang = P0[o_], ang[o_]; af = np.linspace(-np.pi, np.pi, 240, endpoint=False); BF = g1(np.stack([np.interp(af, ang, P0[:, k], period=2 * np.pi) for k in range(3)], 1), 3.0, axis=0, mode="wrap")
NA, NT = 150, 20; R_ = []
for tq in np.linspace(0, 1, NT):
    G_ = .30 + .34 * tq ** 1.2; th = np.linspace(G_, 2 * np.pi - G_, NA); aa = (th + np.pi) % (2 * np.pi) - np.pi; ab = np.abs(aa); b_ = np.stack([np.interp(aa, af, BF[:, k], period=2 * np.pi) for k in range(3)], 1); r_ = nrm(np.c_[b_[:, 0], np.zeros(NA), b_[:, 2] - bcn]); on = ss(1.75, .55, ab)
    alt_ = b_ + r_ * (.018 + .034 * on)[:, None] * S - UP * (.012 + .032 * on)[:, None] * S; q, fi, w, _ = Yg.yakin(alt_); alt_ = q + nrm(Yg.al(Yg.n, fi, w)) * (.0090 + .0110 * on)[:, None] * S
    ust_ = b_ + r_ * (.024 + .020 * on)[:, None] * S; ust_[:, 1] = YM(1.500) - .014 * S * ss(1.9, 3.0, ab) - .004 * S * on; R_.append(alt_ * (1 - tq) + ust_ * tq + r_ * (.006 * np.sin(np.pi * tq) * S))
G2 = np.stack(R_, 0); G2 = g1(g1(G2, 1.5, axis=1, mode="nearest"), 1.0, axis=0, mode="nearest"); V_ = G2.reshape(-1, 3); a = (np.arange(NT - 1)[:, None] * NA + np.arange(NA - 1)[None]).ravel(); F_ = np.r_[np.stack([a, a + 1, a + NA + 1], 1), np.stack([a, a + NA + 1, a + NA], 1)]
yk_ = np.minimum.outer(np.minimum(np.arange(NT), np.arange(NT)[::-1]) * .0046, np.full(NA, 9.0)); yk_ = np.minimum(yk_, np.minimum(np.arange(NA), np.arange(NA)[::-1])[None] * .0036) * S
HW = sabit(dict(UpperChest=.80, Neck=.20)); dv = V_ - [0, 0, bcn]; dv[:, 1] = 0; kalip(V_, F_, .0004 * S - yk_.ravel(), HW, "boyunluk", yon=lambda q: nrm((q - [0, 0, bcn]) * [1, 0, 1])); HED["boyunluk"] = 2200
NV = K.normaller(V_, F_); NV = NV * np.sign((NV * dv).sum(1).mean())
for i_ in (9, NA - 10): k_ = 8 * NA + i_; vida(V_[k_] + NV[k_] * .0052, NV[k_], .0070)

# ---- OMUZLUKLAR: boyunluğun yanından omzun dışına uzanan, ucu yuvarlak kalın levha; üç vida
for sd, y_ in Y.YON.items():
    xs, zs = np.arange(.086, .276, .0045) * S, np.arange(-.080, .081, .0045) * S; X_, Z_ = np.meshgrid(xs, zs); q = np.c_[X_.ravel(), Z_.ravel()]; zc = j[sd + "UpperArm"][2] - .004
    O = np.c_[q[:, 0] * y_, np.full(len(q), 1.9), q[:, 1] + zc]; t_ = Yc.isin(O, np.tile(-UP, (len(O), 1)), 1.2)[0]; ku = np.where(np.isfinite(t_), 1.9 - t_, 0)
    u_ = np.clip((q[:, 0] / S - .095) / .16, -.1, 1.1); yy = YM(1.484) - .074 * S * np.maximum(u_, 0) ** 1.35 - .013 * S * (q[:, 1] / (.066 * S)) ** 2; A_ = yy.reshape(X_.shape); ek = np.where((np.abs(q[:, 1]) < .045 * S) & (q[:, 0] < .235 * S), ku + .010 * S - yy, 0).max(); print(sd, "omuzluk kaldırma", round(float(max(ek, 0)), 4)); yy = yy + max(ek, 0)
    V_ = np.c_[q[:, 0] * y_, yy, q[:, 1] + zc]; nx = len(xs); a = (np.arange(len(zs) - 1)[:, None] * nx + np.arange(nx - 1)[None]).ravel(); F_ = np.r_[np.stack([a, a + 1, a + nx + 1], 1), np.stack([a, a + nx + 1, a + nx], 1)]
    HW = sabit({sd + "Shoulder": .78, sd + "UpperArm": .22}); kalip(V_, F_, cokgen(np.array([(.096, -.046), (.150, -.064), (.222, -.064), (.250, -.044), (.262, -.014), (.262, .014), (.250, .044), (.222, .064), (.150, .064), (.096, .046)]) * S, .012 * S)(q), HW, "omuzluk", kal=.0085, yon=UP)
    for vx, vz in ((.116, .030), (.116, -.030), (.232, .0)): k_ = np.linalg.norm(q - np.array([vx, vz]) * S, axis=1).argmin(); n_ = K.normaller(V_, F_); n_ = n_ * np.sign(n_[:, 1].mean()); vida(V_[k_] + n_[k_] * .0004, n_[k_])
HED["omuzluk"] = 1500


# ================================================================ 6) BOĞAZLI İÇLİK
mi = ((T.kolW < .4) & (np.abs(T.v[:, 0]) < .14 * o) & (T.v[:, 1] > ny - .12 * o) & (T.v[:, 1] < ny + .10 * o))[T.f].all(1); ui, fi_ = np.unique(T.f[mi], return_inverse=True); vi, Wi, ni, fi_ = T.v[ui], T.W[ui], T.n[ui], fi_.reshape(-1, 3); vi, fi_, Wi, ni = K.bol(vi, fi_, Wi, ni)
vi, fi_, Wi, ni = K.kes(vi, fi_, np.minimum(ny + .038 * o - .25 * (vi[:, 2] - zn) - vi[:, 1], vi[:, 1] - (ny - .085 * o)), Wi, ni); vi, fi_, Wi, ni = K.en_buyuk(vi, fi_, Wi, ni); vi = vi + nrm(ni) * .0030 * o; vi = K.kenar_duz(vi, fi_, sig=.003)
V2, F2, src, ast = K.kenarla(vi, fi_, .0024, .006, adim=3); tek("ic", V2, F2, np.where((ast > .6)[:, None], SYH * .7, boya(vi, fi_, SYH * 1.3, .5, .01, yum=4)[src]), Wi[src])


# ================================================================ 13) TEN: boyun (yakanın içi) + sol bilek (kol ağzından ele): oyun takımın altında gövdeyi gizler
tv, tf, tW = [], [], []
t, _ = T.kol_t(T.v, "Left")
tR, _ = T.kol_t(T.v, "Right")
for s_ in (np.where((T.v[:, 0] > .05) & (T.kolW > .3), np.minimum(t - 1.55, 1.99 - t), -1), np.where((T.v[:, 0] < -.05) & (T.kolW > .3), np.minimum(tR - 1.55, 1.99 - tR), -1), np.where((T.kolW < .1) & (T.W[:, bi("Head")] < .5) & (np.abs(T.v[:, 0]) < .115 * o), np.minimum(T.v[:, 1] - (ny - .02 * o), (ny + .090 * o) - T.v[:, 1]), -1)):
    q, fq, Wq, nq = K.kes(T.v, T.f, s_, T.W, T.n); q, fq, Wq, nq = K.en_buyuk(q, fq, Wq, nq); tv.append(q + nrm(nq) * .0006); tf.append(fq + sum(len(x_) for x_ in tv[:-1])); tW.append(Wq)
tv, tf, tW = np.concatenate(tv), np.concatenate(tf), np.concatenate(tW); tek("ten", tv, tf, np.tile(TEN, (len(tv), 1)), tW)


def say_yaz(ad):
    ag = {}
    for p in T.parca:
        if not np.isfinite(p["v"]).all(): print("SONLU DEĞİL", p["ad"], int((~np.isfinite(p["v"])).any(1).sum()))
        ag[p["ad"]] = ag.get(p["ad"], 0) + len(p["f"])
    print(ad, "üçgen", sum(ag.values()), sorted(ag.items(), key=lambda q: -q[1])[:24]); T.sade(HED)
    os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); T.yaz(ad + "_" + g, "ozgun"); print("YAZILDI", ad, g)
say_yaz("ss_yilan_zirh")
print("BITTI ss_yilan_zirh", g)
