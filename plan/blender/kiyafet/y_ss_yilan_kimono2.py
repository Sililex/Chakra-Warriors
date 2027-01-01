"""ss_yilan_kimono: Hebi Kimono (erkek) — referanstan baştan (2026-12-28). Kaynak: refs/outfits_ss/all/mitsuki_outfit/Mitsuki_1.jpg + catalog.json.
  - KİMONO: sağ yarısı (kol dahil) açık mavi, sol yarısı koyu mavi; dize iner; geniş BEYAZ çapraz yaka bandı kemerin altından eteğe devam eder; içte beyaz içlik
  - 15 cm enli panelli DERİ KEMER: kenar bantları, dikey kayış, BEYAZ HİLAL plaka; arkada çanta
  - lacivert pantolon + mavi dizlik, uzun siyah bot (yk_bitir.py), siyah parmaksız eldiven
python y_ss_yilan_kimono2.py m   sonra _tmp/kiyafet_bl/yk.sh"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, cv2, kit as K, yeni as Y, takim as TK
from kit import ss, nrm
from atolye import At
from scipy.ndimage import gaussian_filter1d as g1, map_coordinates
from scipy.spatial import cKDTree
g = sys.argv[1] if len(sys.argv) > 1 else "m"; T = Y.Terzi("ss_yilan_kimono", g); o = T.o; j = T.j; AD = T.P.ad; bi = AD.index
UP, ON = np.array([0, 1.0, 0]), np.array([0, 0, 1.0])
TUR = np.array([.035, .270, .620]); ACIK = np.array([.510, .700, .980]); TURK = TUR * .6; PANT = np.array([.045, .060, .150]); DIZ_ = np.array([.055, .115, .400]); BYZ = np.array([.780, .850, .970])
KAH = np.array([.390, .300, .285]); SYH = np.array([.075, .072, .090])
MT = np.array([.760, .770, .800]); TEN = np.array([.9, .72, .58])
boya = lambda v, f, c, cu=.9, le=.03, ol=.16, yum=8, e0=.0016: TK.boya(v, f, c, cukur=cu, leke=le, olcek=ol, yum=yum, e0=e0)[:, :3]
kalca = j["Hips"][1]; uc = j["UpperChest"][1]; ny = j["Neck"][1]; zn = j["Neck"][2]; diz = j["LeftLowerLeg"][1]; ay = j["LeftFoot"][1]; gy = j["Chest"][1]
cz = (j["Hips"][2] + zn) / 2; agz = ay + .046 * o                                                     # agz: ninja sandaletinin ağzı (ayak_bak takar)
S = o / 1.1109; et = diz - .020 * S; KY0, KY1 = kalca - .036 * S, kalca + .108 * S                        # etek ucu; geniş kemerin alt / üst kenarı
OB = (KY0 + KY1) / 2; OH = (KY1 - KY0) / 2; yz = uc + .034 * o; EGY = .46; EW = .049 * S               # V'nin dibi, eğimi; yaka bandının eni
bel = kalca + .048 * o; pa = ay + .41 * (diz - ay); BIL = 1.62                                          # pantolon ucu; kol ağzı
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
    tek(ad, vv, ff, boya(vv, ff, renk, .4, .008, yum=3), kopya(vv, vc, Wc)); HED[ad] = 700                    # düz parça: içe / yana bakan yüz yok (yaka ağzından bakınca görünmez)


# ================================================================ 1) KÖMÜR SİYAHI PANTOLON: düz paça, bedenden 8-11 mm (bol değil), baldırın ortasında biter
kb = T.govde_boru(j["LeftUpperLeg"][1] - .01, bel + .02, lambda y, A: .0085 * o, sark=.06)
def pay_p(y): return (.0092 + .0030 * ss(bel - .08, bel - .22, y) + .0110 * ss(diz + .16, pa, y)) * o
def alan_p(p): d, fi, w = T.Y.isaretli(p, 8); return Y.smin(d - pay_p(p[:, 1]), T.boru_uzak(p, kb), .008)
v, f = K.sdf_ag(alan_p, [-.30, pa - .04, -.22], [.30, bel + .03, .22], h=.0070, yum=1.3, duz=5); v, f = K.kes(v, f, bel - v[:, 1]); v, f = K.kes(v, f, v[:, 1] - pa); v, f = K.en_buyuk(v, f); v = K.kenar_duz(v, f)
n = K.normaller(v, f); x, y, z = v.T; ba = np.where(x > 0, 1, -1); YJ = [ay, diz, j["LeftUpperLeg"][1]]
lx = x - ba * np.interp(y, YJ, [abs(j["LeftFoot"][0]), abs(j["LeftLowerLeg"][0]), abs(j["LeftUpperLeg"][0])]); lz = z - np.interp(y, YJ, [j["LeftFoot"][2], j["LeftLowerLeg"][2], j["LeftUpperLeg"][2]]); an = np.arctan2(lx * ba, lz)   # 0 ön, + dış yan
h = .0012 * np.exp(-((y - pa - .060 * o) / (.040 * o)) ** 2) * np.sin((y - pa) / o * 140 + 1.3 * np.sin(an * 2 + ba) + .6 * np.sin(an * 3 + .4))   # duble paçanın üstünde yığılma
h += .0022 * np.exp(-((y - diz - .01) / .040) ** 2) * ss(.2, -.6, np.cos(an)) * np.sin((y - diz) * 80 + an * 1.4)                                 # diz arkası
h += .0012 * np.exp(-((y - diz - .02) / .05) ** 2) * ss(.3, .9, np.cos(an)) * np.sin((y - diz) * 60 + an * 2.1)                                   # diz önü
h += .0014 * ss(diz + .20 * o, kalca - .10 * o, y) * np.exp(-((an + .6) / .8) ** 2) * np.sin((y - .8 * lx * ba) / o * 85)                         # iç uylukta kasığa çapraz çekme
v = K.duzle(v + n * (h * o)[:, None], f, 1); Wp = K.agirlik(v, f, T.Y, T.W, 16); Wh = np.zeros_like(Wp); Wh[:, bi("Hips")] = 1; kb_ = ss(kalca - .035 * o, kalca + .025 * o, v[:, 1])[:, None]; Wp = Wp * (1 - kb_) + Wh * kb_
pv, pW, pf = v.copy(), Wp, f; Yp = K.Yuzey(v, f); V2, F2, src, ast = K.kenarla(v, f, .0030, .010, adim=3); tek("pant", V2, F2, np.where((ast > .6)[:, None], PANT * .70, boya(v, f, PANT, .8, .025, yum=12)[src]), Wp[src]); HED["pant"] = 4600
for sd, y_ in Y.YON.items():                                                                           # dış yan dikişi: paçadan kalçaya
    yy = np.linspace(pa + .004 * o, kalca - .02 * o, 120); a_, b_, c_ = j[sd + "Foot"], j[sd + "LowerLeg"], j[sd + "UpperLeg"]
    O = np.stack([np.interp(yy, [a_[1], b_[1], c_[1]], [a_[0], b_[0], c_[0]]), yy, np.interp(yy, [a_[1], b_[1], c_[1]], [a_[2], b_[2], c_[2]])], 1); dr = np.tile([y_ * 1.0, 0, 0], (len(yy), 1)); t_ = Yp.isin(O, dr, .3)[0]; ok = np.isfinite(t_)
    if ok.sum() < 20: print("PANT DİKİŞ YOK", sd); continue
    P = Y.yumusat(O[ok] + dr[ok] * t_[ok][:, None], 2.5); vv, ff = firca(Yp, P, uc_ince(P, .0010 * o), .0005); tek("dikis", vv, ff, PANT * .62, kopya(vv, pv, pW))

ds = np.minimum(np.minimum(diz - .045 * S - .010 * S * np.sin(an) - y, y - pa - .001), (np.cos(an - .20) + .20) * .045); bant_kes(pv, pf, pW, ds, DIZ_, "dizlik", .0024); HED["dizlik"] = 900; HED["hilal"] = 700
HED["dikis"] = 7000


# ================================================================ 3) CEKET: düz kesim, kalçanın ortasına iner; kollar bileğe kadar, hafif bol
B = T.govde_boru(et - .04, ny - .02 * o, lambda y, A: (.013 + .004 * ss(ny - .10 * o, uc, y) + .005 * ss(gy, OB + .06 * o, y) - .007 * ss(KY1 + .050 * o, KY1, y) * ss(KY0 - .05 * o, KY0, y) + .050 * ss(KY0, et, y) + .010 * ss(KY0, KY0 - .12 * o, y)) * o, sark=.05)
def kol_eks(p, sd):
    a, b, c = j[sd + "UpperArm"], j[sd + "LowerArm"], j[sd + "Hand"]; O = []
    for u, w in ((a, b), (b, c)): d = w - u; t = ((p - u) @ d) / (d @ d); O.append((t, p - u - np.clip(t, 0, 1)[:, None] * d))
    m = np.linalg.norm(O[0][1], axis=1) <= np.linalg.norm(O[1][1], axis=1)
    return np.where(m, np.minimum(O[0][0], 1), 1 + np.maximum(O[1][0], 0)), np.where(m[:, None], O[0][1], O[1][1])
def kol_r(t, r):
    da = np.linalg.norm(r, axis=1); alt = np.clip(-r[:, 1] / np.maximum(da, 1e-6), 0, 1)
    return (.045 + .014 * ss(.20, 1.10, t) + .012 * ss(1.0, 1.8, t) + .062 * ss(.60, 1.62, t) * alt ** 1.6) * o
def terimler(p):
    d, fi, w = T.Y.isaretli(p, 8); kw = T.Y.al(T.kolW, fi, w); kab = d - (.013 - .002 * ss(.6, .9, kw)) * o
    kab = np.where((kw > .5) & (kol_tmax(p) > BIL + .12), np.maximum(kab, .02), kab)                 # elin ötesi boş
    govde = Y.smin(kab, T.boru_uzak(p, B), .014); kol = np.full(len(p), 9.0)
    for sd, y_ in Y.YON.items():
        t, r = kol_eks(p, sd); da = np.linalg.norm(r, axis=1); k_ = np.where((p[:, 0] * y_ > .04) & (t > .05), da - kol_r(t, r), 9.0); k_ = np.where(t > BIL + .14, np.maximum(k_, .02), k_); kol = np.minimum(kol, k_)
    return govde, kol
def alan(p): gv, kl = terimler(p); return Y.smin(gv, kl, .034)
v, f = K.sdf_ag(alan, [-.80, et - .06, -.40], [.80, ny + .06 * o, .40], h=.0075, yum=1.5, duz=6)
yk = ny + .010 * o; v, f = K.kes(v, f, (yk - v[:, 1]) - .35 * (v[:, 2] - zn))                         # boyun ağzı (Çin yakası buradan çıkar)
v, f = K.kes(v, f, v[:, 1] - et + .006 * o * np.maximum(-np.cos(np.arctan2(v[:, 0], v[:, 2] - cz)), 0) ** 1.5)   # etek: düz, arkada az uzun
for sd, y_ in Y.YON.items():
    t, d = T.kol_t(v, sd); v, f = K.kes(v, f, np.where((v[:, 0] * y_ > .1) & (d < .190 * o), (BIL - t) * .2, .05))
v, f = K.kes(v, f, np.where((v[:, 2] > cz - .02) & (v[:, 1] > yz - .02), np.maximum(np.abs(v[:, 0]) - EGY * (v[:, 1] - yz), (yz - v[:, 1])), .05))   # V yaka
v, f = K.en_buyuk(v, f); v = K.kenar_duz(v, f, sig=.005)
n = K.normaller(v, f); x, y, z = v.T; an = np.arctan2(x, z - cz); kolda = ss(.30, .70, kolW_al(v))
kt_ = kol_tmax(v); ka = np.arctan2(z, np.abs(x) - .3)
govde_k = .0065 * o * ss(KY0, et, y) * np.sin(an * 9 + 1.3 * np.sin(an * 3 + .5))                     # etekte aşağı doğru açılan dik katlar
govde_k += .0024 * o * np.exp(-((y - KY1 - .024 * S) / (.030 * o)) ** 2) * np.sin(an * 13 + 1.7 * np.sin(an * 2 + .6))   # kuşağın üstünde büzgü
govde_k += .0022 * o * np.exp(-((y - KY0 + .060 * o) / (.026 * o)) ** 2) * np.sin(an * 15 + 1.1)
kol_k = .0034 * o * ss(.45, 1.35, kt_) * np.sin(ka * 5 + kt_ * 3)
kol_k += .0013 * o * np.exp(-((kt_ - 1.0) / .14) ** 2) * np.sin(ka * 7 + 1.1) 
v = K.duzle(v + n * (govde_k * (1 - kolda) + kol_k * kolda)[:, None], f, 7)
W0 = K.agirlik(v, f, T.Y, T.W, 30); y = v[:, 1]
tt = np.clip((kalca - y) / (kalca - diz), 0, 1); wl = (ss(0, 1, tt) * (1 - ss(-.02, .06, v[:, 2] - cz)) + ss(-.05, .50, tt) * ss(-.02, .06, v[:, 2] - cz)) * .96; sg = ss(-.10, .10, v[:, 0]); arka = ss(.03, -.10, v[:, 2] - cz); wd = ss(diz + .13, et + .04, y) * (.05 + .30 * arka); Hh = np.zeros_like(W0); Hh[:, bi("Hips")] = 1 - wl
for q_, s_ in (("Left", sg), ("Right", 1 - sg)): Hh[:, bi(q_ + "UpperLeg")] = wl * s_ * (1 - wd); Hh[:, bi(q_ + "LowerLeg")] = wl * s_ * wd
km = (ss(kalca - .02 * o, kalca - .09 * o, y) * (1 - kolda))[:, None]; W0 = W0 * (1 - km) + Hh * km
for sd, y_ in Y.YON.items():
    t, d = T.kol_t(v, sd); b_ = kolda * ss(.12, .36, t) * (v[:, 0] * y_ > .04); m = b_ > 1e-3                  # kol bandının bölgesi (t .38-.62) tamamen kola bağlı
    if not m.any(): continue
    Hk = np.zeros((m.sum(), W0.shape[1])); wq = ss(.62, 1.38, t[m]); Hk[:, bi(sd + "UpperArm")] = 1 - wq; Hk[:, bi(sd + "LowerArm")] = wq; W0[m] = W0[m] * (1 - b_[m, None]) + Hk * b_[m, None]
kv, kW, kf = v.copy(), W0, f; Yc = K.Yuzey(v, f)
def XB(y): u = np.clip((yz - y) / (yz - KY1), 0, 1); e = np.clip((KY0 - y) / (KY0 - et), 0, 1); return np.where(y > KY0, EW * .5 - .012 * o + .010 * S * ss(0, .10, y - yz) - .118 * S * u ** 1.10, -.128 * S - .046 * S * e)   # ön bandın orta çizgisi (renk sınırı altında kalır)
V2, F2, src, ast = K.kenarla(v, f, .0046, .064); SC = tek("palto", V2, F2, np.where((ast > .6)[:, None], .60, boya(v, f, np.ones(3), .85, .020, yum=12)[src]), W0[src]); SC = SC if isinstance(SC, dict) else T.parca[-1]
T.sade({"palto": 11000}); sv, sf = SC["v"], SC["f"]; nn_ = SC["n"] if SC.get("n") is not None else K.normaller(sv, sf); TUM = np.c_[nn_, SC["c"][:, :3], SC["W"]]; s0 = np.where(sv[:, 2] > cz, sv[:, 0] - XB(sv[:, 1]), sv[:, 0]); s0 = np.where(np.abs(sv[:, 0]) > .20 * o, sv[:, 0], s0)
T.parca[:] = [q_ for q_ in T.parca if q_ is not SC]
for rk, y_ in ((TUR, 1), (ACIK, -1)):
    vv, ff, H_ = K.kes(sv, sf, s0 * y_, TUM); k_, F_ = np.unique(ff, return_inverse=True); vv, H_ = vv[k_], H_[k_]; tek("palto", vv, F_.reshape(-1, 3), H_[:, 3:6] * rk, H_[:, 6:], nrm(H_[:, :3]))
HED["palto"] = 10 ** 7
print("ceket köşe", len(v), "kenar döngüleri", [(len(l), v[l].mean(0).round(2).tolist()) for l in K.donguler(f)])

def ortulu_sil():
    """ceketin HER ZAMAN örttüğü pantolonun arka yarısı silinir (koşuda içinden taşmasın)"""
    sil = 0
    for p in T.parca:
        if p["ad"] != "pant": continue
        vp = p["v"]; m0 = (vp[:, 1] > et + .055 * o) & (vp[:, 1] < bel + .07 * o) & ((vp[:, 2] < cz) | (vp[:, 1] > diz + .13 * o)); ort = np.zeros(len(vp), bool); I = np.flatnonzero(m0)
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
    yy = np.linspace(et + .030 * o, kolt, 150); O = np.c_[np.zeros(len(yy)), yy, np.full(len(yy), cz)]; dr = np.tile([s_ * 1.0, 0, 0], (len(yy), 1)); t_ = Yc.isin(O, dr, .6)[0]; ok = np.isfinite(t_) & (t_ < (.24 + .10 * ss(kalca, et, yy)) * o)
    if ok.sum() > 20: P = Y.yumusat(O[ok] + dr[ok] * t_[ok][:, None], 2.5); vv, ff = firca(Yc, P, uc_ince(P, .0010 * o), .0005); tek("dikis", vv, ff, (TUR if s_ > 0 else ACIK) * .58, kopya(vv, kv, kW))


# ================================================================ 4) ZEYTİN YAKA BANDI + OBİ
def bant(P, en, pay, renk, ad, yon, na=9, yum_=1.5, dik=True):
    """kumaşa oturan geniş bant: P orta çizgi, yon(q, n) enine yön; her sırası kumaşa ayrı izdüşer (omuzda da yapışık)"""
    P = Y.yumusat(Y.yeniden(P, max(12, int(np.linalg.norm(np.diff(P, axis=0), axis=1).sum() / .0055))), yum_); q, fi, w, _ = Yc.yakin(P); N = nrm(Yc.al(Yc.n, fi, w)); T_ = nrm(np.gradient(P, axis=0)); Bn = nrm(np.cross(N, T_)); Bn = Bn * yon
    s_ = np.linspace(-.5, .5, na); R_ = []
    for x_ in s_:
        r = P + Bn * (x_ * en); q2, f2, w2, _ = Yc.yakin(r); n2 = nrm(Yc.al(Yc.n, f2, w2)); R_.append(np.where((np.linalg.norm(q2 - r, axis=1) < .012)[:, None], q2, r) + n2 * (pay if np.ndim(pay) == 0 else np.interp(np.linspace(0, 1, len(P)), np.linspace(0, 1, len(pay)), pay)[:, None]))
    G2 = np.stack(R_, 1)
    for a_ in range(na): G2[:, a_] = g1(G2[:, a_], 3.5, axis=0, mode="nearest")
    n_ = len(P); vv = G2.reshape(-1, 3); a = np.arange(n_ - 1)[:, None] * na + np.arange(na - 1)[None]; a = a.ravel(); ff = np.r_[np.stack([a, a + 1, a + na + 1], 1), np.stack([a, a + na + 1, a + na], 1)]
    if (K.normaller(vv, ff) * np.repeat(N, na, 0)).sum() < 0: ff = ff[:, ::-1]
    w_ = kopya(vv, kv, kW); V2, F2, src, ast = K.kenarla(vv, ff, .0024, .004, adim=3); tek(ad, V2, F2, np.where((ast > .6)[:, None], renk * .6, boya(vv, ff, renk, .6, .02, yum=4)[src]), w_[src])
    for k_ in (1, na - 2) if dik else ():                                                                             # kenar dikişi
        u_, f_ = At.dikis(vv, ff, vv.reshape(n_, na, 3)[3:-3, k_], False, .0058, .0040, .0008, .0005); tek("dikis", u_, f_, renk * .55, kopya(u_, kv, kW))
    return vv.reshape(n_, na, 3)
def on_at(x, y):
    """önden bakınca (x, y) noktasının kumaştaki yeri"""
    O = np.c_[x, y, np.full(len(x), .6)]; t_ = Yc.isin(O, np.tile(-ON, (len(x), 1)), .9)[0]; ok = np.isfinite(t_); return (O - ON * np.where(ok, t_, 0)[:, None])[ok & (O[:, 2] - np.where(ok, t_, 9) > cz - .05)]


E_ = kv[max([l for l in K.donguler(kf) if kv[l][:, 1].max() > uc + .04 and np.abs(kv[l][:, 0]).max() < .2], key=len)]; i0 = E_[:, 1].argmin(); E_ = np.roll(E_, -i0, 0); E_ = E_ if E_[len(E_) // 6, 0] > 0 else np.r_[E_[:1], E_[:0:-1]]     # V dibinden: önce sol (+x) kenar, ense, sağ kenar
E_ = Y.yumusat(Y.yeniden(E_, 260), 2.0); q, fi, w, _ = Yc.yakin(E_); N = nrm(Yc.al(Yc.n, fi, w)); T_ = nrm(np.gradient(E_, axis=0)); dis = nrm(np.cross(T_, N)); me = E_.mean(0); dis = dis * np.sign(((E_ - me) * dis).sum(1).mean()); ORT = E_ + dis * EW * .40
yo = np.linspace(KY1 - .012 * S, yz + .004 * o, 40); SOL_ALT = on_at(XB(yo), yo)
SAG = ORT[len(ORT) // 2 - 9:]; SAG = SAG[SAG[:, 1] > yz + .008 * o]; ek_ = on_at(np.linspace(SAG[-1, 0], -.002 * o, 8)[1:], np.linspace(SAG[-1, 1], yz - .020 * o, 8)[1:]); SAG = np.r_[SAG, ek_]
bant(SAG, EW, .0056, BYZ, "eri", 1)                                                                     # sağ ön: altta, ucu sol bandın altına girer
SOL = ORT[:len(ORT) // 2 + 9]; SOL = SOL[(np.arange(len(SOL)) > 40) | (SOL[:, 1] > yz + .012 * o)]; bant(np.r_[SOL_ALT, SOL], EW, np.array([.0060, .0072, .0086, .0080, .0062, .0056, .0056]), BYZ, "eri", 1, yum_=5)
ye = np.linspace(et + .003 * o, KY0 + .012 * S, 60); ETK = on_at(XB(np.minimum(ye, KY0 - 1e-4)), ye); bant(ETK, EW * 1.25, .0026, BYZ, "eri", 1); HED["eri"] = 5200
# beyaz içlik: V'nin içinde, bedenin kendi yüzeyinden; küçük V boyunda
mi = ((T.kolW < .4) & (np.abs(T.v[:, 0]) < .13 * o) & (T.v[:, 1] > yz - .10 * o) & (T.v[:, 1] < ny + .09 * o))[T.f].all(1); ui, fi_ = np.unique(T.f[mi], return_inverse=True); vi, Wi, ni, fi_ = T.v[ui], T.W[ui], T.n[ui], fi_.reshape(-1, 3)
for _ in range(2): vi, fi_, Wi, ni = K.bol(vi, fi_, Wi, ni)
vi, fi_, Wi, ni = K.kes(vi, fi_, np.where(vi[:, 2] > zn - .01, np.minimum(vi[:, 1] - (yz - .060 * o), ny - .042 * o + .95 * np.sqrt(vi[:, 0] ** 2 + 1e-5) - vi[:, 1]), -1), Wi, ni); vi, fi_, Wi, ni = K.en_buyuk(vi, fi_, Wi, ni)
vi = vi + nrm(ni) * .0032 * o; vi = K.kenar_duz(K.duzle(vi, fi_, 3), fi_, sig=.003); V2, F2, src, ast = K.kenarla(vi, fi_, .0024, .006, adim=3); tek("ic", V2, F2, np.where((ast > .6)[:, None], BYZ * .7, boya(vi, fi_, BYZ * .97, .6, .01, yum=4)[src]), Wi[src])


# ================================================================ 5) BEL: gri kuşak + kahverengi kemer + gri hilal
def kusak(ad, alt, ust, pay, renk, kal, kes_=None, leke=.02):
    """alt / ust: x, z'ye bağlı kenar yükseklikleri; kumaşın kendi yüzeyinden kesilir"""
    m0 = (kolW_al(kv) < .5) & (np.abs(kv[:, 0]) < .24); vq = kv + K.normaller(kv, kf) * pay; F0 = kf[(m0 & (np.abs(kv[:, 1] - OB) < .20))[kf].all(1)]; u_, F0 = np.unique(F0, return_inverse=True); vq, F0, w_ = vq[u_], F0.reshape(-1, 3), kW[u_]
    vq = K.duzle(vq, F0, 26); vq, F0, w_ = K.bol(vq, F0, w_)[:3]
    for s_ in (lambda q: q[:, 1] - alt(q), lambda q: ust(q) - q[:, 1]) + ((kes_,) if kes_ else ()): vq, F0, w_ = K.kes(vq, F0, s_(vq), w_)
    vq, F0, w_ = K.en_buyuk(vq, F0, w_); vq = K.kenar_duz(vq, F0, sig=.0022); V2, F2, src, ast = K.kenarla(vq, F0, kal, .006, adim=4); tek(ad, V2, F2, np.where((ast > .6)[:, None], renk * .6, boya(vq, F0, renk, .5, leke, yum=4)[src]), w_[src]); return vq, F0, w_
sab = lambda y0: (lambda q: np.full(len(q), y0)); on_x = lambda a, b: (lambda q: np.where(q[:, 2] > cz, np.minimum(q[:, 0] - a * S, b * S - q[:, 0]), -1)); Hk1 = lambda n_: np.eye(len(AD))[bi("Hips")][None].repeat(n_, 0)
bv, bf, bw_ = kusak("kusak", sab(KY0), sab(KY1), .0062 * o, KAH, .0050, leke=.06)
for a_, b_ in ((KY0 - .001 * S, KY0 + .013 * S), (KY1 - .013 * S, KY1 + .001 * S)): kusak("kusak", sab(a_), sab(b_), .0088 * o, KAH * .80, .0040, leke=.04)      # alt / üst kenar bandı
kusak("kusak", sab(KY0 - .002 * S), sab(KY1 + .002 * S), .0108 * o, KAH * .72, .0044, kes_=on_x(-.200, -.098), leke=.04)                                       # sağda koyu panel
kusak("kusak", sab(KY0 - .002 * S), sab(KY1 + .002 * S), .0112 * o, KAH * .80, .0044, kes_=on_x(.002, .030), leke=.04)                                        # dikey kayış
kusak("kusak", sab(KY0 - .002 * S), sab(KY1 + .002 * S), .0108 * o, KAH * .80, .0044, kes_=on_x(.138, .150), leke=.04)
def kemerde(x, y): t_ = K.Yuzey(bv, bf).isin(np.array([[x * S, y, .6]]), np.array([[0, 0, -1.0]]), .9)[0][0]; return np.array([x * S, y, .6 - t_])
hc = kemerde(.034, OB); hilal = lambda u, w: np.maximum(np.maximum(np.hypot(u, w) - .98, .36 - np.hypot(u + .02, w)), -u)
for pay_, rk, sd_ in ((.0070, BYZ * .55, lambda u, w: hilal(u, w) - .045), (.0095, BYZ, hilal), (.0095, KAH * .40, lambda u, w: np.maximum(np.hypot(u, w) - .30, -u))): arma_bas(bv, bf, bw_, sd_, hc, [.12, 0, 1.0], UP, .050 * S / o, rk, "hilal", pay=pay_, nbol=2)
for x_, y_ in ((-.116, KY0 + .026 * S), (-.116, KY1 - .026 * S), (.016, KY0 + .024 * S), (.016, KY1 - .024 * S)):                                             # perçinler
    c_ = kemerde(x_, y_); q, fi, w, _ = K.Yuzey(bv, bf).yakin(c_[None]); n_ = nrm(K.normaller(bv, bf)[bf[fi[0]]].mean(0)[None])[0]; vv, ff = disk(c_ + n_ * .0088 * o, n_, .0048 * S, .0026); tek("esya", vv, ff, np.tile(MT * .8, (len(vv), 1)), kopya(vv, kv, kW))
HED["kusak"] = 2600

# ================================================================ 6) ARKADA ÇANTA
t_ = Yc.isin(np.array([[0, OB - .012 * S, cz]]), np.array([[0, 0, -1.0]]), .4)[0][0]; cz_ = cz - t_ - .034 * S; CC = np.array([0, OB - .022 * S, cz_]); KA = KAH * .92
def kutu(c_, yari, r, ad, renk, egr=0.0, h=.0042):
    """yuvarlak köşeli deri kutu; egr: bele göre içbükey sarılma"""
    yari = np.array(yari) * S; r = r * S
    def al_(p): q = p - c_; q = np.c_[q[:, 0], q[:, 1], q[:, 2] - egr * q[:, 0] ** 2 / S]; e = np.abs(q) - (yari - r); return np.linalg.norm(np.maximum(e, 0), axis=1) + np.minimum(e.max(1), 0) - r
    pd = yari + [.012, .012, .012 + abs(egr) * yari[0] ** 2 / S]; vv, ff = K.sdf_ag(al_, list(c_ - pd), list(c_ + pd), h=h, yum=.8, duz=3); tek(ad, vv, ff, boya(vv, ff, renk, .7, .06, ol=.05, yum=4), Hk1(len(vv))); return vv, ff
kutu(CC, (.092, .058, .028), .014, "esya", KA, 2.4); kutu(CC + [0, .018 * S, -.006 * S], (.096, .040, .028), .012, "esya", KA * .84, 2.4)               # gövde + kapak
for s_ in (-1, 1):
    x0 = s_ * .046 * S; kutu(CC + [x0, .004 * S, -.010 * S + 2.4 * x0 ** 2 / S], (.0095, .058, .0285), .005, "esya", KA * .55, 0, .0032)
    vv, ff = disk(CC + [x0, -.034 * S, -.0385 * S + 2.4 * x0 ** 2 / S], [0, 0, -1.0], .0062 * S, .0030); tek("esya", vv, ff, np.tile(MT, (len(vv), 1)), Hk1(len(vv)))
HED["esya"] = 900


# ================================================================ 7) PARMAKSIZ ELDİVEN: elin kendi yüzeyinden; parmak dibinde ve başparmak boğumunda biter, kolun içine uzanır
for sd in ("Left", "Right"):
    t, _ = T.kol_t(T.v, sd); H_, M_ = j[sd + "Hand"], j[sd + "MiddleProximal"]; ax = M_ - H_; u = (T.v - H_) @ ax / (ax @ ax); tw = sum(T.W[:, bi(sd + q)] for q in ("ThumbProximal", "ThumbDistal", "ThumbMetacarpal")); a_ = j[sd + "ThumbProximal"]; tx = j[sd + "ThumbDistal"] - a_; ut = (T.v - a_) @ tx / (tx @ tx)
    s_ = np.where(tw > .5, (.55 - ut) * .03, (1.16 - u) * .07); s_ = np.where((T.v[:, 0] * Y.YON[sd] > .1) & (T.kolW > .3), np.minimum(s_, (t - 1.30) * .2), -1)
    q, fq, Wq, nq = K.kes(T.v, T.f, s_, T.W, T.n); q, fq, Wq, nq = K.en_buyuk(q, fq, Wq, nq); q = q + nrm(nq) * .0016 * o; V2, F2, src, ast = K.kenarla(q, fq, .0016, .003, adim=2); tek("ksargi", V2, F2, np.where((ast > .6)[:, None], SYH * .6, boya(q, fq, SYH, .5, .02, yum=4)[src]), Wq[src])
HED["ksargi"] = 10 ** 7


# ================================================================ 13) TEN: boyun (yakanın içi) + sol bilek (kol ağzından ele): oyun takımın altında gövdeyi gizler
tv, tf, tW = [], [], []
t, _ = T.kol_t(T.v, "Left")
tR, _ = T.kol_t(T.v, "Right")
for s_ in (np.where((T.kolW < .3) & (T.W[:, bi("Head")] < .5) & (np.abs(T.v[:, 0]) < .150 * o), np.minimum(T.v[:, 1] - (yz - .030 * o), (ny + .090 * o) - T.v[:, 1]), -1),):
    q, fq, Wq, nq = K.kes(T.v, T.f, s_, T.W, T.n); q, fq, Wq, nq = K.en_buyuk(q, fq, Wq, nq); tv.append(q + nrm(nq) * .0006); tf.append(fq + sum(len(x_) for x_ in tv[:-1])); tW.append(Wq)
tv, tf, tW = np.concatenate(tv), np.concatenate(tf), np.concatenate(tW); tek("ten", tv, tf, np.tile(TEN, (len(tv), 1)), tW)


def say_yaz(ad):
    ag = {}
    for p in T.parca:
        if not np.isfinite(p["v"]).all(): print("SONLU DEĞİL", p["ad"], int((~np.isfinite(p["v"])).any(1).sum()))
        ag[p["ad"]] = ag.get(p["ad"], 0) + len(p["f"])
    print(ad, "üçgen", sum(ag.values()), sorted(ag.items(), key=lambda q: -q[1])[:24]); T.sade(HED)
    os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); T.yaz(ad + "_" + g, "ozgun"); print("YAZILDI", ad, g)
say_yaz("ss_yilan_kimono")
print("BITTI ss_yilan_kimono", g)
