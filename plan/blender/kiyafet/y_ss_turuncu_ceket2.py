"""ss_turuncu_ceket: Daidai Uwagi (erkek) — EN BAŞTAN, referanstan (2026-12-28). Kaynak: _tmp/ref/turuncu/ (Naruto_epilogue tam boy, Naruto_Part_III yaka + fermuar,
Naruto_Boruto_Movie kol ağzı + el sargısı, Naruto_and_Boruto_fist_bump sırt + etek) + tam.jpg.
  - CEKET: turuncu, düz kesim; etekte 3 siyah şerit (aralarında turuncu), en alttaki etek ucu; kol ağzında da 3 siyah şerit
  - ÖN: fermuar yaka dibinden şeritlerin üstüne iner, oradan aşağısı ters V açılır; metal çekecek
  - YAKA: alçak dik, önde çentikli; içi koyu turuncu. SIRT: koyu kırmızı dolu daire + sarmal çizgi
  - PANTOLON: kömür siyahı düz paça, baldırda iki katlı duble. BOT: uzun açık burunlu ninja botu. SAĞ EL: parmaklarla sargılı
Taban yöntem y_ss_siyah_ceket.py'den. python y_ss_turuncu_ceket2.py m   sonra python _tmp/kiyafet_bl/tc_bitir.py"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, cv2, kit as K, yeni as Y, takim as TK
from kit import ss, nrm
from atolye import At
from scipy.ndimage import gaussian_filter1d as g1, map_coordinates
from scipy.spatial import cKDTree
g = sys.argv[1] if len(sys.argv) > 1 else "m"; T = Y.Terzi("ss_siyah_ceket", g); o = T.o; j = T.j; AD = T.P.ad; bi = AD.index
UP, ON = np.array([0, 1.0, 0]), np.array([0, 0, 1.0])
TUR = np.array([.930, .470, .130]); TURK = TUR * np.array([.66, .50, .42]); KURO = np.array([.120, .120, .135]); PANT = np.array([.165, .165, .180])
KIR = np.array([.620, .110, .130]); KIRK = np.array([.330, .045, .065]); SAR = np.array([.880, .885, .890]); MT = np.array([.720, .735, .765]); TEN = np.array([.9, .72, .58])
boya = lambda v, f, c, cu=.9, le=.03, ol=.16, yum=8, e0=.0016: TK.boya(v, f, c, cukur=cu, leke=le, olcek=ol, yum=yum, e0=e0)[:, :3]
kalca = j["Hips"][1]; uc = j["UpperChest"][1]; ny = j["Neck"][1]; zn = j["Neck"][2]; diz = j["LeftLowerLeg"][1]; ay = j["LeftFoot"][1]; gy = j["Chest"][1]
cz = (j["Hips"][2] + zn) / 2; agz = ay + .046 * o                                                     # agz: ninja sandaletinin ağzı (ayak_bak takar)
et = kalca - .105 * o; BN = .0285 * o; yv = et + 5 * BN                                                 # etek ucu, bir şeridin eni, ters V yırtmacın tepesi (şeritlerin üstü)
bel = kalca + .048 * o; pa = ay + .56 * (diz - ay); PH = .040 * o; PA = .020 * o                       # duble paça: üst kat PH, altından çıkan ince kat PA
BIL = 1.90; KLEN = np.linalg.norm(j["LeftHand"] - j["LeftLowerArm"]); BK = .0200 * o / KLEN            # kol ağzı; bir kol şeridinin eni (kol ekseni birimi)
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
def pay_p(y): return (.0090 + .0014 * ss(bel - .06, bel - .20, y) + .0010 * ss(diz + .10, diz - .02, y) + .0012 * ss(diz - .02, pa + .06 * o, y)) * o
def alan_p(p): d, fi, w = T.Y.isaretli(p, 8); return Y.smin(d - pay_p(p[:, 1]), T.boru_uzak(p, kb), .008)
v, f = K.sdf_ag(alan_p, [-.30, pa - .05, -.22], [.30, bel + .03, .22], h=.0070, yum=1.3, duz=5); v, f = K.kes(v, f, bel - v[:, 1]); v, f = K.kes(v, f, v[:, 1] - (pa - PA + .006 * o)); v, f = K.en_buyuk(v, f); v = K.kenar_duz(v, f)
n = K.normaller(v, f); x, y, z = v.T; ba = np.where(x > 0, 1, -1); YJ = [ay, diz, j["LeftUpperLeg"][1]]
lx = x - ba * np.interp(y, YJ, [abs(j["LeftFoot"][0]), abs(j["LeftLowerLeg"][0]), abs(j["LeftUpperLeg"][0])]); lz = z - np.interp(y, YJ, [j["LeftFoot"][2], j["LeftLowerLeg"][2], j["LeftUpperLeg"][2]]); an = np.arctan2(lx * ba, lz)   # 0 ön, + dış yan
h = .0020 * np.exp(-((y - pa - .062 * o) / (.040 * o)) ** 2) * np.sin((y - pa) / o * 140 + 1.3 * np.sin(an * 2 + ba) + .6 * np.sin(an * 3 + .4))   # duble paçanın üstünde yığılma
h += .0022 * np.exp(-((y - diz - .01) / .040) ** 2) * ss(.2, -.6, np.cos(an)) * np.sin((y - diz) * 80 + an * 1.4)                                 # diz arkası
h += .0012 * np.exp(-((y - diz - .02) / .05) ** 2) * ss(.3, .9, np.cos(an)) * np.sin((y - diz) * 60 + an * 2.1)                                   # diz önü
h += .0014 * ss(diz + .20 * o, kalca - .10 * o, y) * np.exp(-((an + .6) / .8) ** 2) * np.sin((y - .8 * lx * ba) / o * 85)                         # iç uylukta kasığa çapraz çekme
v = K.duzle(v + n * (h * o)[:, None], f, 1); Wp = K.agirlik(v, f, T.Y, T.W, 16); Wh = np.zeros_like(Wp); Wh[:, bi("Hips")] = 1; kb_ = ss(kalca - .035 * o, kalca + .025 * o, v[:, 1])[:, None]; Wp = Wp * (1 - kb_) + Wh * kb_
pv, pW, pf = v.copy(), Wp, f; Yp = K.Yuzey(v, f); V2, F2, src, ast = K.kenarla(v, f, .0030, .010, adim=3); tek("pant", V2, F2, np.where((ast > .6)[:, None], PANT * .70, boya(v, f, PANT, .8, .025, yum=12)[src]), Wp[src]); HED["pant"] = 5200
for sd, y_ in Y.YON.items():                                                                           # dış yan dikişi: paçadan kalçaya
    yy = np.linspace(pa + PH + .006 * o, kalca - .02 * o, 120); a_, b_, c_ = j[sd + "Foot"], j[sd + "LowerLeg"], j[sd + "UpperLeg"]
    O = np.stack([np.interp(yy, [a_[1], b_[1], c_[1]], [a_[0], b_[0], c_[0]]), yy, np.interp(yy, [a_[1], b_[1], c_[1]], [a_[2], b_[2], c_[2]])], 1); dr = np.tile([y_ * 1.0, 0, 0], (len(yy), 1)); t_ = Yp.isin(O, dr, .3)[0]; ok = np.isfinite(t_)
    if ok.sum() < 20: print("PANT DİKİŞ YOK", sd); continue
    P = Y.yumusat(O[ok] + dr[ok] * t_[ok][:, None], 2.5); vv, ff = firca(Yp, P, uc_ince(P, .0010 * o), .0005); tek("dikis", vv, ff, PANT * .62, kopya(vv, pv, pW))

# ---- iki katlı duble paça: içte ince kat (altından çıkar), dışta geniş kat
for y0_, y1_, pp, kat_ in ((pa - PA, pa + .008 * o, .0030, .7), (pa, pa + PH, .0066, 1.0)):
    v, f = K.sdf_ag(lambda p: alan_p(p) - pp * o, [-.30, y0_ - .015, -.22], [.30, y1_ + .015, .22], h=.0040, yum=1.4, duz=5); v, f = K.kes(v, f, v[:, 1] - y0_); v, f = K.kes(v, f, y1_ - v[:, 1])
    n = K.normaller(v, f); u = (v[:, 1] - y0_) / (y1_ - y0_); an = np.arctan2(v[:, 0] - np.sign(v[:, 0]) * abs(j["LeftLowerLeg"][0]), v[:, 2])
    v = v + n * ((.0012 * np.sin(np.pi * u) + .0007 * np.sin(an * 5 + np.sign(v[:, 0]) * 1.3) * np.sin(np.pi * u)) * o * kat_)[:, None]
    cW = kopya(v, pv, pW); V2, F2, src, ast = K.kenarla(v, f, .0030, .006, adim=6); tek("pant", V2, F2, np.where((ast > .6)[:, None], PANT * .72, boya(v, f, PANT * (1.10 if kat_ == 1 else .95), .7, .02, yum=4)[src]), cW[src])
HED["dikis"] = 7000


# ================================================================ 3) CEKET: düz kesim, kalçanın ortasına iner; kollar bileğe kadar, hafif bol
B = T.govde_boru(et - .04, ny - .02 * o, lambda y, A: (.014 + .004 * ss(ny - .10 * o, uc, y) + .020 * ss(gy, et, y) * (.80 + .20 * np.cos(A) ** 2)) * o, sark=.05)
def kol_eks(p, sd):
    a, b, c = j[sd + "UpperArm"], j[sd + "LowerArm"], j[sd + "Hand"]; O = []
    for u, w in ((a, b), (b, c)): d = w - u; t = ((p - u) @ d) / (d @ d); O.append((t, p - u - np.clip(t, 0, 1)[:, None] * d))
    m = np.linalg.norm(O[0][1], axis=1) <= np.linalg.norm(O[1][1], axis=1)
    return np.where(m, np.minimum(O[0][0], 1), 1 + np.maximum(O[1][0], 0)), np.where(m[:, None], O[0][1], O[1][1])
def kol_r(t, r):
    da = np.linalg.norm(r, axis=1); alt = np.clip(-r[:, 1] / np.maximum(da, 1e-6), 0, 1)
    return (.041 + .004 * ss(.20, 1.10, t) + .003 * ss(1.40, 1.90, t) + .002 * ss(1.20, 1.70, t) * alt ** 2) * o
def terimler(p):
    d, fi, w = T.Y.isaretli(p, 8); kw = T.Y.al(T.kolW, fi, w); kab = d - (.013 - .002 * ss(.6, .9, kw)) * o
    kab = np.where((kw > .5) & (kol_tmax(p) > BIL + .03), np.maximum(kab, .02), kab)                 # elin ötesi boş
    govde = Y.smin(kab, T.boru_uzak(p, B), .014); kol = np.full(len(p), 9.0)
    for sd, y_ in Y.YON.items():
        t, r = kol_eks(p, sd); da = np.linalg.norm(r, axis=1); k_ = np.where((p[:, 0] * y_ > .04) & (t > .05), da - kol_r(t, r), 9.0); k_ = np.where(t > BIL + .05, np.maximum(k_, .02), k_); kol = np.minimum(kol, k_)
    return govde, kol
def alan(p): gv, kl = terimler(p); return Y.smin(gv, kl, .034)
v, f = K.sdf_ag(alan, [-.80, et - .06, -.40], [.80, ny + .06 * o, .40], h=.0075, yum=1.5, duz=6)
yk = ny + .010 * o; v, f = K.kes(v, f, (yk - v[:, 1]) - .35 * (v[:, 2] - zn))                         # boyun ağzı (Çin yakası buradan çıkar)
v, f = K.kes(v, f, v[:, 1] - et + .006 * o * np.maximum(-np.cos(np.arctan2(v[:, 0], v[:, 2] - cz)), 0) ** 1.5)   # etek: düz, arkada az uzun
for sd, y_ in Y.YON.items():
    t, d = T.kol_t(v, sd); v, f = K.kes(v, f, np.where((v[:, 0] * y_ > .1) & (d < .30), (BIL - t) * .2, .05))
hw = np.where(v[:, 0] > 0, .040, .030) * o * (yv - v[:, 1]) / (yv - et); v, f = K.kes(v, f, np.where(v[:, 2] > cz, np.abs(v[:, 0]) - hw, .05))   # ters V yırtmaç: şeritlerin üstünden eteğe
v, f = K.en_buyuk(v, f); v = K.kenar_duz(v, f, sig=.005)
n = K.normaller(v, f); x, y, z = v.T; an = np.arctan2(x, z - cz); kolda = ss(.30, .70, kolW_al(v))
kt_ = kol_tmax(v); ka = np.arctan2(z, np.abs(x) - .3)
govde_k = .0018 * o * ss(kalca + .06 * o, et, y) * np.sin(an * 9 + 1.2 * np.sin(an * 3)) * ss(1.2, 2.2, np.abs(an))                                 # arka eteğe doğru dikey yumuşak kat
govde_k += .0012 * o * np.exp(-((y - kalca - .090 * o) / (.040 * o)) ** 2) * ss(.9, 1.4, np.abs(an)) * (1 - ss(2.2, 2.7, np.abs(an))) * np.sin(y / o * 140 + an)   # bel yanında yatay kırışık
kol_k = .0026 * o * ss(1.35, 1.62, kt_) * (1 - ss(1.66, 1.72, kt_)) * np.sin(kt_ * 38 + 1.6 * np.sin(ka * 2 + .5))                                  # kol ağzının üstünde yığılma
kol_k += .0013 * o * np.exp(-((kt_ - 1.0) / .14) ** 2) * np.sin(ka * 7 + 1.1) 
v = K.duzle(v + n * (govde_k * (1 - kolda) + kol_k * kolda)[:, None], f, 7)
W0 = K.agirlik(v, f, T.Y, T.W, 30); y = v[:, 1]
tt = np.clip((kalca - y) / max(.05, kalca - et), 0, 1); wl = np.minimum(tt * 1.6, 1) * (.62 + .35 * ss(.045, .115, np.abs(v[:, 0]))); sg = ss(-.075, .075, v[:, 0]); Hh = np.zeros_like(W0); Hh[:, bi("Hips")] = 1 - wl; Hh[:, bi("LeftUpperLeg")] = wl * sg; Hh[:, bi("RightUpperLeg")] = wl * (1 - sg)
km = (ss(kalca - .04 * o, kalca - .10 * o, y) * (1 - kolda))[:, None]; W0 = W0 * (1 - km) + Hh * km
for sd, y_ in Y.YON.items():
    t, d = T.kol_t(v, sd); b_ = kolda * ss(.12, .36, t) * (v[:, 0] * y_ > .04); m = b_ > 1e-3                  # kol bandının bölgesi (t .38-.62) tamamen kola bağlı
    if not m.any(): continue
    Hk = np.zeros((m.sum(), W0.shape[1])); wq = ss(.62, 1.38, t[m]); Hk[:, bi(sd + "UpperArm")] = 1 - wq; Hk[:, bi(sd + "LowerArm")] = wq; W0[m] = W0[m] * (1 - b_[m, None]) + Hk * b_[m, None]
kv, kW, kf = v.copy(), W0, f; Yc = K.Yuzey(v, f)
V2, F2, src, ast = K.kenarla(v, f, .0046, .042); c = boya(v, f, TUR, .85, .020, yum=12)
c = np.where((ast > .6)[:, None], TURK, c[src]); tek("ceket", V2, F2, c, W0[src]); T.sade({"ceket": 9000}); SC = [q_ for q_ in T.parca if q_["ad"] == "ceket"][-1]   # şeritler sadeleşmiş ağın kendisinden kesilir (ayrı sadeleşince kumaş şeridi deliyordu)
print("ceket köşe", len(v), "kenar döngüleri", sorted([len(l) for l in K.donguler(f)])[::-1][:6])

def ortulu_sil():
    """ceketin HER ZAMAN örttüğü pantolonun arka yarısı silinir (koşuda içinden taşmasın)"""
    sil = 0
    for p in T.parca:
        if p["ad"] != "pant": continue
        vp = p["v"]; m0 = (vp[:, 1] > et + .05 * o) & (vp[:, 1] < bel + .07 * o) & (vp[:, 2] < cz); ort = np.zeros(len(vp), bool); I = np.flatnonzero(m0)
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
L_et = min(K.donguler(kf), key=lambda l: kv[l][:, 1].mean()); P = kv[L_et] + UP * .016 * o; q, fi, w, _ = Yc.yakin(P)
vv, ff = At.dikis(kv, kf, q, True, .0060, .0040, .0009, .0005); tek("dikis", vv, ff, KURO * 2.0, kopya(vv, kv, kW))


# ================================================================ 4) SİYAH ŞERİTLER: etekte ve kol ağzında üçer (siyah / turuncu / siyah / turuncu / siyah uç)
sv, sf, sW = SC["v"], SC["f"], SC["W"]; kd = kolW_al(sv); kt_ = kol_tmax(sv)
yh = sv[:, 1] - et + .006 * o * np.maximum(-np.cos(np.arctan2(sv[:, 0], sv[:, 2] - cz)), 0) ** 1.5          # eteğin kendi ucundan yükseklik (arkada az uzun)
nn_ = SC["n"] if SC.get("n") is not None else K.normaller(sv, sf); TUM = np.c_[nn_, SC["c"][:, :3], sW]            # normal, renk, ağırlık birlikte bölünür
def bol_serit(ft, h_):
    """kumaşı şerit çizgilerinden BÖLER: siyah şerit kumaşın kendisi olur (üste binen kat yok → eğilince turuncu delmez)"""
    kal = [(sv, sf[ft], h_[0], h_[1])]; ek = []                                                          # h_: (yükseklik, şerit eni)
    v0, f0, H0 = sv, sf[ft], np.c_[TUM, h_[0]]
    for k in range(5):                                                                                 # 0 siyah uç, 1 turuncu, 2 siyah, 3 turuncu, 4 siyah; kalan turuncu
        sn = (k + 1) * h_[1]; va, fa, Ha = K.kes(v0, f0, sn - H0[:, -1], H0); ek.append((va, fa, Ha[:, :-1], k % 2 == 0)); v0, f0, H0 = K.kes(v0, f0, H0[:, -1] - sn, H0)
    ek.append((v0, f0, H0[:, :-1], False)); return ek
gm = (kd[sf] < .5).all(1); km_ = ((kd > .5) & (np.abs(sv[:, 0]) > .1))[sf].all(1); PR = bol_serit(gm, (yh, BN)) + bol_serit(km_, ((BIL - kt_) * KLEN, BK * KLEN)) + [(sv, sf[~gm & ~km_], TUM, False)]
T.parca[:] = [q_ for q_ in T.parca if q_ is not SC]
for siyah in (False, True):
    vv, ff, hh, n0 = [], [], [], 0
    for va, fa, Ha, si in PR:
        if si == siyah and len(fa): k, F = np.unique(fa, return_inverse=True); vv.append(va[k]); hh.append(Ha[k]); ff.append(F.reshape(-1, 3) + n0); n0 += len(k)
    vv, ff, hh = np.concatenate(vv), np.concatenate(ff), np.concatenate(hh); cc = boya(vv, ff, KURO, .3, .010, yum=4) if siyah else hh[:, 3:6]
    tek("cizgi" if siyah else "ceket", vv, ff, cc, hh[:, 6:], nrm(hh[:, :3])); print("ceket", "siyah" if siyah else "turuncu", len(vv), len(ff))
HED["ceket"] = HED["cizgi"] = 10 ** 7


# ================================================================ 5) SIRT: koyu kırmızı dolu daire + sarmal çizgi
GIR = girdap_sdf(lw=.034); p = np.array([0, uc - .030 * o, -.6]); t_, fi, w = Yc.isin(p[None], ON[None], 1.2); c0 = p + ON * t_[0]; nq = nrm(Yc.al(K.normaller(kv, kf), fi, w))[0]
arma_bas(kv, kf, kW, lambda u, ww: np.hypot(u, ww) - 1.0, c0, nq, UP, .052, KIR, "kanji", pay=.0009, nbol=2)
arma_bas(kv, kf, kW, GIR, c0, nq, UP, .050, KIRK, "kanji", pay=.0017, nbol=3)


# ================================================================ 7) DİK YAKA: önde çentikli, arkada yüksek, içi koyu turuncu
Ln = [l for l in K.donguler(kf) if kv[l][:, 1].mean() > uc]; ln = max(Ln, key=lambda l: kv[l][:, 1].mean()); P0 = kv[ln]
bcn = P0[:, 2].mean(); ang = np.arctan2(P0[:, 0], P0[:, 2] - bcn); o_ = np.argsort(ang); P0, ang = P0[o_], ang[o_]
af = np.linspace(-np.pi, np.pi, 240, endpoint=False); BF = g1(np.stack([np.interp(af, ang, P0[:, k], period=2 * np.pi) for k in range(3)], 1), 2.0, axis=0, mode="wrap")
G0, GR = .075, .75; NA_Y = 200; s_ = .5 - .5 * np.cos(np.pi * np.linspace(0, 1, NA_Y)); th = G0 + s_ * (2 * np.pi - 2 * G0); aa = np.where(th > np.pi, th - 2 * np.pi, th)   # +G0 (sol ön) → arka → −G0 (sağ ön)
B0 = np.stack([np.interp(aa, af, BF[:, k], period=2 * np.pi) for k in range(3)], 1) - UP * .007 * o
rad = nrm(np.c_[B0[:, 0], np.zeros(NA_Y), B0[:, 2] - bcn]); ab = np.abs(aa); kose = np.clip((ab - G0) / GR, 0, 1); kh = .42 + .58 * ss(0, 1, kose)
HY = (.036 + .010 * ss(.4, 2.6, ab)) * o * np.maximum(kh, .10); FL = .0075 * o; KY = .0042 * o; NT = 16; tq = np.linspace(0, 1, NT)
ofs = FL * tq[None] ** 1.5 + .0022 * o * ss(.80, 1.0, tq)[None] ** 2 + np.zeros((NA_Y, 1)); hgt = HY[:, None] * tq[None] - .0030 * o * ss(.85, 1.0, tq)[None] ** 2 * kh[:, None]
prof = np.concatenate([np.stack([ofs + KY / 2, hgt], 2), np.stack([ofs - KY / 2, hgt], 2)[:, ::-1]], 1)
yav, yaf, _ = Y.supur(B0, rad, np.tile(UP, (NA_Y, 1)), prof, False); m_ = prof.shape[1]; pi_ = np.arange(len(yav)) % m_; ic_y = pi_ >= NT; thh = np.r_[tq, tq[::-1]][pi_]
Wb = kopya(np.repeat(B0, m_, 0), kv, kW); Wn = np.zeros_like(Wb); Wn[:, bi("Neck")] = .45; Wn[:, bi("UpperChest")] = .55; Wy = Wb * (1 - .65 * thh[:, None]) + Wn * .65 * thh[:, None]; Wy = Wy / Wy.sum(1, keepdims=True)
tek("yaka", yav, yaf, np.where(ic_y[:, None], TURK, boya(yav, yaf, TUR, .7, .015, yum=4)), Wy); HED["yaka"] = 3200
Yk = K.Yuzey(yav, yaf); G_ = yav.reshape(NA_Y, m_, 3)
vv, ff = At.dikis(yav, yaf, G_[4:-4, 3], False, .0052, .0036, .0008, .0004); tek("dikis", vv, ff, TUR * .58, kopya(vv, yav, Wy))          # yaka dibinde dikiş


# ================================================================ 8) FERMUAR: yaka dibinden yırtmacın tepesine; koyu kumaş payı + dişli metal + çekecek
yy = np.linspace(yv + .001 * o, ny + .02 * o, 260); O = np.c_[np.zeros(len(yy)), yy, np.full(len(yy), .6)]; t_, fi, w = Yc.isin(O, np.tile(-ON, (len(yy), 1)), .9); ok = np.isfinite(t_)
q = O - ON * np.where(ok, t_, 0)[:, None]; ok &= q[:, 2] > cz; Pz = Y.yumusat(q[ok], 3.0)
vv, ff, _ = Y.serit(Yc, Pz, .0105 * o, .0016, yuk=.0006, yum=2.0, adim=.003); tek("biye", vv, ff, boya(vv, ff, TURK, .4, .01, yum=2), kopya(vv, kv, kW))
vv, ff, no = Y.serit(Yc, Pz, .0050 * o, .0026, yuk=.0010, yum=2.0, adim=.0017); tek("fermuar", vv, ff, MT * np.where(np.asarray(no) % 4 < 2, 1.0, .62)[:, None], kopya(vv, kv, kW)); HED["fermuar"] = 9000; HED["biye"] = 2000
for x_ in (.0115, -.0115): vv, ff = At.dikis(kv, kf, Pz + np.array([x_ * o, 0, 0]), False, .0056, .0040, .0008, .0004); tek("dikis", vv, ff, TUR * .58, kopya(vv, kv, kW))
qz, fz, wz, _ = Yc.yakin(Pz[-3:-2]); nz = nrm(Yc.al(Yc.n, fz, wz))[0]; Xz = nrm(np.cross(UP, nz)[None])[0]; Uz = np.cross(nz, Xz); Wz = kopya(qz, kv, kW)
for dy, bx, by, bz, rk, hz in ((0, .0052, .0050, .0022, .80, .0040), (-.0190, .0036, .0130, .0012, 1.0, .0056)):
    vv, ff = Y.kutu(qz[0] + nz * hz + Uz * dy * o, Xz, Uz, nz, bx * o, by * o, bz, .0009); tek("toka", vv, ff, np.minimum(MT * rk, 1), np.repeat(Wz, len(vv), 0))
HED["toka"] = 1200


# ================================================================ 12) SAĞ EL SARGISI: elin kendi yüzeyinden 1-2 mm dışarı, her parmakta kendi ekseninde üst üste binen turlar; bileğin üstü kol ağzının içinde
HB = [bi(a_) for a_ in AD if a_.startswith("Right") and (a_.endswith("Hand") or any(q_ in a_ for q_ in ("Thumb", "Index", "Middle", "Ring", "Little")))]
tr, _ = T.kol_t(T.v, "Right"); wh = T.W[:, HB].sum(1); hm = (T.v[:, 0] < -.15) & ((wh > .2) | ((tr > 1.76) & (T.kolW > .5))); lo, hi = T.v[hm].min(0) - .008, T.v[hm].max(0) + .008
print("el sargısı kutusu", lo.round(3), hi.round(3))
wr = j["RightHand"]; ax = nrm((j["RightMiddleProximal"] - wr)[None])[0]; lat = nrm(np.cross(ax, ON)[None])[0]; BD = .0092 * o
ZN = [(wr - ax * .070 * o, j["RightMiddleProximal"], True, 0.0)]                                            # (baş, son, el sırtı mı): bilek + el, sonra her parmak kendi zinciri
for pm in ("Thumb", "Index", "Middle", "Ring", "Little"):
    ad3 = ["RightThumbMetacarpal", "RightThumbProximal", "RightThumbDistal"] if pm == "Thumb" else ["Right%s%s" % (pm, q_) for q_ in ("Proximal", "Intermediate", "Distal")]
    P3 = [j[q_] for q_ in ad3]; P3.append(P3[-1] + (P3[-1] - P3[-2]) * .95)
    for k in range(3): ZN.append((P3[k], P3[k + 1], False, sum(np.linalg.norm(P3[q_ + 1] - P3[q_]) for q_ in range(k))))
def sargi_u(p):
    """bandaj turunun sırası: en yakın kemik parçası boyunca uzunluk / tur eni (el sırtında çapraz)"""
    best = np.full(len(p), 9.0); u = np.zeros(len(p))
    for i, (a0, a1, el, s0) in enumerate(ZN):
        d = a1 - a0; L = np.linalg.norm(d); t = np.clip(((p - a0) @ d) / (L * L), 0, 1); r = np.linalg.norm(p - a0 - t[:, None] * d, axis=1)
        uu = (s0 + t * L) / BD + (.45 * ((p - wr) @ lat) / BD if el else 0) + .37 * (i // 3); m = r < best; best[m] = r[m]; u[m] = uu[m]
    return u
fm = T.f[hm[T.f].all(1)]; ix = np.unique(fm); re_ = -np.ones(len(T.v), int); re_[ix] = np.arange(len(ix)); v, f, Wsh = T.v[ix].copy(), re_[fm], T.W[ix].copy()   # elin KENDİ yüzeyi: her parmak ayrı kalır
for _ in range(2): v, f, Wsh = K.bol(v, f, Wsh)
v = K.duzle(v, f, 5); tq, _ = T.kol_t(v, "Right"); v, f, Wsh = K.kes(v, f, tq - 1.80, Wsh); v, f, Wsh = K.en_buyuk(v, f, Wsh)
u = sargi_u(v); fr = u - np.floor(u); v = K.duzle(v + K.normaller(v, f) * ((.0010 + .0007 * fr) * o)[:, None], f, 1)
tek("ksargi", v, f, SAR * .97 * np.clip(boya(v, f, np.ones(3), .35, .01, yum=8), .86, 1), Wsh); HED["ksargi"] = 6500
# sargı turlarının kenarı: ince koyu çizgi, elin yüzeyinden kesilir (kaynak: tek tek turlar, el sırtında çapraz iki yön)
u2 = np.full(len(v), np.nan); p0, p1 = ZN[0][0], ZN[0][1]; el_ = ((v - p0) @ ax) > .055 * o; u2[el_] = (((v - p0) @ ax) / (BD * 1.5) - .85 * ((v - wr) @ lat) / (BD * 1.5))[el_]; u2[Wsh[:, bi("RightHand")] < .6] = np.nan
nq_ = K.normaller(v, f)
for uu in (u, u2):
    for k in np.unique(np.floor(uu[np.isfinite(uu)])).astype(int):
        uf = uu[f]; m = np.isfinite(uf).all(1) & (np.ptp(np.where(np.isfinite(uf), uf, 0), axis=1) < .5) & (uf.min(1) < k + .06) & (uf.max(1) > k - .06)
        kb_ = v[f]; uz = np.linalg.norm(kb_ - np.roll(kb_, 1, 1), axis=2).max(1); m &= np.ptp(np.where(np.isfinite(uf), uf, 0), axis=1) / uz > .30 / BD   # sıranın yavaş değiştiği yerde çizgi lekeye dönüyor
        if m.sum() < 3: continue
        q, F = np.unique(f[m], return_inverse=True); vv, ff, ww = K.kes(v[q] + nq_[q] * .0007, F.reshape(-1, 3), uu[q] - k + .055, np.c_[Wsh[q], uu[q]])
        if len(ff) < 2: continue
        vv, ff, ww = K.kes(vv, ff, k + .055 - ww[:, -1], ww)
        if len(ff) < 2: continue
        k_, F = np.unique(ff, return_inverse=True); tek("ksargi", vv[k_], F.reshape(-1, 3), np.tile(SAR * .42, (len(k_), 1)), ww[k_, :-1])
print("el sargısı y %.3f..%.3f" % (v[:, 1].min(), v[:, 1].max()))


# ================================================================ 13) TEN: boyun (yakanın içi) + sol bilek (kol ağzından ele): oyun takımın altında gövdeyi gizler
tv, tf, tW = [], [], []
t, _ = T.kol_t(T.v, "Left")
for s_ in (np.where((T.v[:, 0] > .05) & (T.kolW > .3), np.minimum(t - 1.80, 1.99 - t), -1), np.where((T.kolW < .1) & (T.W[:, bi("Head")] < .5) & (np.abs(T.v[:, 0]) < .09 * o), np.minimum(T.v[:, 1] - (ny - .030 * o), (ny + .090 * o) - T.v[:, 1]), -1)):
    q, fq, Wq, nq = K.kes(T.v, T.f, s_, T.W, T.n); q, fq, Wq, nq = K.en_buyuk(q, fq, Wq, nq); tv.append(q + nrm(nq) * .0006); tf.append(fq + sum(len(x_) for x_ in tv[:-1])); tW.append(Wq)
tv, tf, tW = np.concatenate(tv), np.concatenate(tf), np.concatenate(tW); tek("ten", tv, tf, np.tile(TEN, (len(tv), 1)), tW)


def say_yaz(ad):
    ag = {}
    for p in T.parca:
        if not np.isfinite(p["v"]).all(): print("SONLU DEĞİL", p["ad"], int((~np.isfinite(p["v"])).any(1).sum()))
        ag[p["ad"]] = ag.get(p["ad"], 0) + len(p["f"])
    print(ad, "üçgen", sum(ag.values()), sorted(ag.items(), key=lambda q: -q[1])[:24]); T.sade(HED)
    os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); T.yaz(ad + "_" + g, "ozgun"); print("YAZILDI", ad, g)
say_yaz("ss_turuncu_ceket")
print("BITTI ss_turuncu_ceket", g)
