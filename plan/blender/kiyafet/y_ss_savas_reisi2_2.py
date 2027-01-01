"""ss_savas_reisi2: Shura Koromo (m + f) — referanstan baştan (2026-12-28). Kaynak: refs/outfits_ss/all/madara_outfit_2/Madara_2.jpg + catalog.json.
  - CÜBBE: buz beyazı, bileğin üstüne iner; sol panel sağın üstüne biner, sağ belde büzgü (üç kat çizgisi), sağ önde kısa yırtmaç; genişleyen kollar, içi siyah
  - HALKA BAŞLI MAGATAMALAR: yaka kenarında, kol ağzında ve etek ucunda dizi (kumaşın kendisinden kesilir)
  - omuzlara yayılan BORDO yaka (boyunda V, ensede dik), tam siyah eldiven, siyah pantolon, düz siyah çizme (sr2_bitir.py)
python y_ss_savas_reisi2_2.py <m|f>   sonra _tmp/kiyafet_bl/sr2.sh"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, cv2, kit as K, yeni as Y, takim as TK
from kit import ss, nrm
from atolye import At
from scipy.ndimage import gaussian_filter1d as g1, gaussian_filter, map_coordinates
from scipy.spatial import cKDTree
g = sys.argv[1] if len(sys.argv) > 1 else "m"; T = Y.Terzi("ss_savas_reisi2", g); o = T.o; j = T.j; AD = T.P.ad; bi = AD.index
UP, ON = np.array([0, 1.0, 0]), np.array([0, 0, 1.0])
MOR = np.array([.660, .740, .930]); AST = np.array([.060, .060, .088]); PANT = np.array([.050, .050, .078]); SYH = np.array([.052, .052, .078]); BOR = np.array([.190, .062, .072]); CIZ = np.array([.110, .110, .160]); SARI = np.array([.740, .780, .760]); TEN = np.array([.82, .70, .54])
boya = lambda v, f, c, cu=.9, le=.03, ol=.16, yum=8, e0=.0016: TK.boya(v, f, c, cukur=cu, leke=le, olcek=ol, yum=yum, e0=e0)[:, :3]
kalca = j["Hips"][1]; uc = j["UpperChest"][1]; ny = j["Neck"][1]; zn = j["Neck"][2]; diz = j["LeftLowerLeg"][1]; ay = j["LeftFoot"][1]; gy = j["Chest"][1]
cz = (j["Hips"][2] + zn) / 2; agz = ay + .046 * o                                                     # agz: ninja sandaletinin ağzı (ayak_bak takar)
S = o / 1.1109; YM = lambda m_: kalca + (m_ - .995) * S                                                  # referanstan ölçülen yükseklik (metre) → bu beden
YB = lambda m_: ay + (m_ - .110) / (.564 - .110) * (diz - ay)                                           # diz altı ölçüsü
et = YB(.225); pa = YB(.265); bel = YM(1.045); BIL = 1.90; SU = YB(.190); O0, O1 = YM(.945), YM(1.055)          # etek ucu, paça, kol ağzı, sargının altı, obinin altı / üstü
YX, YU = -.185 * S * (1 if g == "m" else .94), YB(.44)                                                   # yırtmacın yeri ve tepesi
def etek_ucu(p): a_ = np.abs(np.arctan2(p[:, 0], p[:, 2] - cz)); return et + .030 * S * ss(.5, 1.7, a_) + .006 * S * ss(1.8, 3.0, a_)
XQ = np.array([-.60, -.21, -.047, -.040, .21, .60]); YQ = np.array([.43, .410, .345, .303, .410, .43])
def yaka_y(p):
    """cübbenin üst kenarı: önde sağ kanat yüksek, sol kanat altından çapraz geçer; arkada düz"""
    onde = ss(-.02, .02, p[:, 2] - zn); x_ = p[:, 0] / S; return YM(1.0) + S * (onde * np.interp(x_, XQ, YQ) + (1 - onde) * np.interp(np.abs(x_), [0, .10, .21], [.372, .384, .410]))
BIN = np.array([[-.046, 1.300], [-.078, 1.250], [-.110, 1.200], [-.138, 1.150], [-.150, 1.105]])               # sol panelin bindiği kenar
KATL = [np.array([[-.150, 1.104], [-.080, 1.130], [0, 1.160], [.060, 1.184]]), np.array([[-.148, 1.098], [-.070, 1.080], [0, 1.066], [.058, 1.052]]), np.array([[-.148, 1.088], [-.118, 1.010], [-.060, .920], [.010, .845], [.094, .775]])]
def yol(P, n=140):
    P = np.asarray(P, float); t = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; u = np.linspace(0, t[-1], n); q = np.stack([np.interp(u, t, P[:, k]) for k in (0, 1)], 1); q = Y.yumusat(np.c_[q, np.zeros(n)], n * .06)[:, :2]; return np.c_[q[:, 0] * S * (1 if g == "m" else .94), YM(q[:, 1])]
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
def pay_p(y): return (.0092 + .0040 * ss(bel - .08, bel - .22, y) + .0050 * ss(diz - .02, pa + .06, y) * -1) * o
def alan_p(p): d, fi, w = T.Y.isaretli(p, 8); return Y.smin(d - pay_p(p[:, 1]), T.boru_uzak(p, kb), .008)
v, f = K.sdf_ag(alan_p, [-.30, pa - .04, -.22], [.30, bel + .03, .22], h=.0070, yum=1.3, duz=5); v, f = K.kes(v, f, bel - v[:, 1]); v, f = K.kes(v, f, v[:, 1] - pa); v, f = K.en_buyuk(v, f); v = K.kenar_duz(v, f)
n = K.normaller(v, f); x, y, z = v.T; ba = np.where(x > 0, 1, -1); YJ = [ay, diz, j["LeftUpperLeg"][1]]
lx = x - ba * np.interp(y, YJ, [abs(j["LeftFoot"][0]), abs(j["LeftLowerLeg"][0]), abs(j["LeftUpperLeg"][0])]); lz = z - np.interp(y, YJ, [j["LeftFoot"][2], j["LeftLowerLeg"][2], j["LeftUpperLeg"][2]]); an = np.arctan2(lx * ba, lz)   # 0 ön, + dış yan
h = .0016 * np.exp(-((y - pa - .060 * o) / (.040 * o)) ** 2) * np.sin((y - pa) / o * 100 + 1.3 * np.sin(an * 2 + ba) + .6 * np.sin(an * 3 + .4))   # duble paçanın üstünde yığılma
h += .0022 * np.exp(-((y - diz - .01) / .040) ** 2) * ss(.2, -.6, np.cos(an)) * np.sin((y - diz) * 80 + an * 1.4)                                 # diz arkası
h += .0012 * np.exp(-((y - diz - .02) / .05) ** 2) * ss(.3, .9, np.cos(an)) * np.sin((y - diz) * 60 + an * 2.1)                                   # diz önü
h += .0014 * ss(diz + .20 * o, kalca - .10 * o, y) * np.exp(-((an + .6) / .8) ** 2) * np.sin((y - .8 * lx * ba) / o * 85)                         # iç uylukta kasığa çapraz çekme
v = K.duzle(v + n * (h * o)[:, None], f, 1); Wp = K.agirlik(v, f, T.Y, T.W, 16); Wh = np.zeros_like(Wp); Wh[:, bi("Hips")] = 1; kb_ = ss(kalca - .035 * o, kalca + .025 * o, v[:, 1])[:, None]; Wp = Wp * (1 - kb_) + Wh * kb_
pv, pW, pf = v.copy(), Wp, f; Yp = K.Yuzey(v, f); V2, F2, src, ast = K.kenarla(v, f, .0030, .010, adim=3); tek("pant", V2, F2, np.where((ast > .6)[:, None], PANT * .70, boya(v, f, PANT, .8, .025, yum=12)[src]), Wp[src]); HED["pant"] = 5200
for sd, y_ in Y.YON.items():                                                                           # dış yan dikişi: paçadan kalçaya
    yy = np.linspace(pa + .100 * o, kalca - .02 * o, 120); a_, b_, c_ = j[sd + "Foot"], j[sd + "LowerLeg"], j[sd + "UpperLeg"]
    O = np.stack([np.interp(yy, [a_[1], b_[1], c_[1]], [a_[0], b_[0], c_[0]]), yy, np.interp(yy, [a_[1], b_[1], c_[1]], [a_[2], b_[2], c_[2]])], 1); dr = np.tile([y_ * 1.0, 0, 0], (len(yy), 1)); t_ = Yp.isin(O, dr, .3)[0]; ok = np.isfinite(t_)
    if ok.sum() < 20: print("PANT DİKİŞ YOK", sd); continue
    P = Y.yumusat(O[ok] + dr[ok] * t_[ok][:, None], 2.5); vv, ff = firca(Yp, P, uc_ince(P, .0010 * o), .0005); tek("dikis", vv, ff, PANT * .62, kopya(vv, pv, pW))

HED["dikis"] = 7000


# ================================================================ 3) CEKET: düz kesim, kalçanın ortasına iner; kollar bileğe kadar, hafif bol
B = T.govde_boru(et - .04, ny - .02 * o, lambda y, A: (.017 + .004 * ss(ny - .10 * o, uc, y) + .012 * ss(O0, YM(.80), y) + .060 * ss(YM(.90), et, y)) * o, sark=.05)
def kol_eks(p, sd):
    a, b, c = j[sd + "UpperArm"], j[sd + "LowerArm"], j[sd + "Hand"]; O = []
    for u, w in ((a, b), (b, c)): d = w - u; t = ((p - u) @ d) / (d @ d); O.append((t, p - u - np.clip(t, 0, 1)[:, None] * d))
    m = np.linalg.norm(O[0][1], axis=1) <= np.linalg.norm(O[1][1], axis=1)
    return np.where(m, np.minimum(O[0][0], 1), 1 + np.maximum(O[1][0], 0)), np.where(m[:, None], O[0][1], O[1][1])
def kol_r(t, r):
    da = np.linalg.norm(r, axis=1); alt = np.clip(-r[:, 1] / np.maximum(da, 1e-6), 0, 1)
    return (np.interp(t, [0, .5, 1, 1.5, 1.95], [.055, .054, .058, .068, .080]) + .022 * ss(.9, 1.9, t) * alt ** 1.6) * o
def terimler(p):
    d, fi, w = T.Y.isaretli(p, 8); kw = T.Y.al(T.kolW, fi, w); kab = d - .0155 * o
    kab = np.where((kw > .5) & (kol_tmax(p) > BIL + .12), np.maximum(kab, .02), kab)                 # elin ötesi boş
    govde = Y.smin(kab, T.boru_uzak(p, B), .014); kol = np.full(len(p), 9.0)
    for sd, y_ in Y.YON.items():
        t, r = kol_eks(p, sd); da = np.linalg.norm(r, axis=1); k_ = np.where((p[:, 0] * y_ > .04) & (t > .05), da - kol_r(t, r), 9.0); k_ = np.where(t > BIL + .14, np.maximum(k_, .02), k_); kol = np.minimum(kol, k_)
    uz_ = d > .19 * o; return np.where(uz_ & (p[:, 1] > kalca), np.maximum(govde, .02), govde), np.where(uz_, np.maximum(kol, .02), kol)
def alan(p): gv, kl = terimler(p); return Y.smin(gv, kl, .030)
v, f = K.sdf_ag(alan, [-.80, et - .06, -.40], [.80, ny + .06 * o, .40], h=.0075, yum=1.5, duz=6); v, f = K.en_buyuk(v, f, en_az=.4)
v, f = K.kes(v, f, yaka_y(v) - v[:, 1])                                                                  # geniş yaka ağzı
v, f = K.kes(v, f, v[:, 1] - etek_ucu(v))   # etek: düz, arkada az uzun
for sd, y_ in Y.YON.items():
    t, d = T.kol_t(v, sd); v, f = K.kes(v, f, np.where((v[:, 0] * y_ > .200 * S) & (d < .180 * o), (BIL - t) * .2, .05))
v, f = K.en_buyuk(v, f, en_az=.4); v = K.kenar_duz(v, f, sig=.005)
n = K.normaller(v, f); x, y, z = v.T; an = np.arctan2(x, z - cz); kolda = ss(.30, .70, kolW_al(v))
kt_ = kol_tmax(v); ka = np.arctan2(z, np.abs(x) - .3)
govde_k = .0060 * o * ss(kalca + .05, et, y) * np.sin(an * 7 + 1.3 * np.sin(an * 3 + .5))
govde_k += .0018 * o * np.exp(-((y - YM(1.09)) / (.05 * o)) ** 2) * ss(.9, 1.4, np.abs(an)) * np.sin(y / o * 100 + 2 * an)
kol_k = .0030 * o * ss(1.1, 1.8, kt_) * np.sin(ka * 4 + kt_ * 2) + .0014 * o * ss(.35, .60, kt_) * np.sin(kt_ * 17 + 1.8 * np.sin(ka * 2 + .5)) * ss(.96, .80, kt_)
kol_k += .0013 * o * np.exp(-((kt_ - 1.0) / .14) ** 2) * np.sin(ka * 7 + 1.1) 
v = K.duzle(v + n * (govde_k * (1 - kolda) + kol_k * kolda)[:, None], f, 7)
n = K.normaller(v, f); on_ = ss(cz + .02, cz + .05, v[:, 2]) * (kolW_al(v) < .5); bp = yol(BIN); xs = np.interp(v[:, 1], bp[::-1, 1], bp[::-1, 0]); ek = .0055 * o * ss(-.002, .003, v[:, 0] - xs) * ss(.060, .0, v[:, 0] - xs) * ss(bp[-1, 1] - .01, bp[-1, 1] + .03, v[:, 1])
for P_ in KATL:                                                                                         # büzgü: çizginin yanında kabaran kat, belden uzaklaştıkça söner
    q_ = yol(P_); dd, ii = cKDTree(q_).query(v[:, :2]); ek = ek + .0060 * o * np.exp(-((dd - .008) / .009) ** 2) * ss(-.005, .007, v[:, 1] - q_[ii, 1]) * (1 - ii / len(q_)) ** .7
v = K.duzle(v + n * (ek * on_)[:, None], f, 2)
W0 = K.agirlik(v, f, T.Y, T.W, 30); y = v[:, 1]
MK = [kalca, (j["Spine"][1] + gy) / 2, (gy + uc) / 2, (uc + ny) / 2]; Hg = np.zeros_like(W0)                 # gövde: ağırlık boyca yumuşak geçer, eğilince kumaş göğüs altında katlanmaz
for i_, q_ in enumerate(("Hips", "Spine", "Chest", "UpperChest")): Hg[:, bi(q_)] = np.interp(y, MK, np.eye(4)[i_])
km = (.85 * ss(uc + .06, uc - .03, y) * ss(kalca - .02 * o, kalca + .07 * o, y) * ss(.150 * o, .105 * o, np.abs(v[:, 0])) * (1 - kolda))[:, None]; W0 = W0 * (1 - km) + Hg * km
tt = np.clip((kalca - y) / (kalca - diz), 0, 1); onp = ss(-.01, .06, v[:, 2] - cz); wl = (ss(0, 1, tt) * (1 - onp) + ss(0, .42, tt) * onp) * .97; sg = ss(-.17, .17, v[:, 0]) * (1 - onp) + ss(-.16, .16, v[:, 0]) * onp; arka = ss(.03, -.10, v[:, 2] - cz); wd = ss(diz + .13, et + .04, y) * (.10 + .45 * arka); Hh = np.zeros_like(W0); Hh[:, bi("Hips")] = 1 - wl
for q_, s_ in (("Left", sg), ("Right", 1 - sg)): Hh[:, bi(q_ + "UpperLeg")] = wl * s_ * (1 - wd); Hh[:, bi(q_ + "LowerLeg")] = wl * s_ * wd
km = (ss(kalca - .02 * o, kalca - .09 * o, y) * (1 - kolda))[:, None]; W0 = W0 * (1 - km) + Hh * km
for sd, y_ in Y.YON.items():
    t, d = T.kol_t(v, sd); b_ = kolda * ss(.12, .36, t) * (v[:, 0] * y_ > .04); m = b_ > 1e-3                  # kol bandının bölgesi (t .38-.62) tamamen kola bağlı
    if not m.any(): continue
    Hk = np.zeros((m.sum(), W0.shape[1])); wq = ss(.62, 1.38, t[m]); Hk[:, bi(sd + "UpperArm")] = 1 - wq; Hk[:, bi(sd + "LowerArm")] = wq; W0[m] = W0[m] * (1 - b_[m, None]) + Hk * b_[m, None]
Yk0 = K.Yuzey(v.copy(), f); kv0, kf0, kW0 = v.copy(), f, W0.copy()                                                                                  # yırtmaç açılmadan önceki kumaş (obi buna oturur)
v, f, W0 = K.kes(v, f, np.where((v[:, 2] > cz) & (v[:, 1] < YU), np.abs(v[:, 0] - YX) - .003 * S - .026 * S * np.clip((YU - v[:, 1]) / (YU - et), 0, 1), .05), W0); v, f, W0 = K.en_buyuk(v, f, W0, en_az=.4); v = K.kenar_duz(v, f, sig=.004)
kv, kW, kf = v.copy(), W0, f; Yc = K.Yuzey(v, f); V2, F2, src, ast = K.kenarla(v, f, .0040, .012); tek("palto", V2, F2, np.where((ast > .6)[:, None], AST, boya(v, f, MOR, .70, .020, yum=12)[src]), W0[src])
T.sade({"palto": 15000}); SC = [q_ for q_ in T.parca if q_["ad"] == "palto"][-1]; HED["palto"] = 10 ** 7
sv, sf = SC["v"], SC["f"]; ns = K.normaller(sv, sf); kd = kolW_al(sv); m_ = (((sv[:, 1] < kalca) | (sv[:, 1] > YM(1.26))) & (kd < .5))[sf].all(1) | ((kd > .5) & (kol_tmax(sv) > -9))[sf].all(1); m_ &= (SC["c"][:, 1] > .30)[sf].all(1); u_, F = np.unique(sf[m_], return_inverse=True)            # lila-mavi astar: eteğin ve kol ağzının içi
tek("palto", sv[u_] - ns[u_] * .0034, F.reshape(-1, 3)[:, ::-1], boya(sv[u_], F.reshape(-1, 3), AST, .4, .01, yum=4), SC["W"][u_]); print("palto", len(kv), "sade", len(sf), "astar", int(m_.sum()))

def ortulu_sil():
    """ceketin HER ZAMAN örttüğü pantolonun arka yarısı silinir (koşuda içinden taşmasın)"""
    sil = 0
    for p in T.parca:
        if p["ad"] != "pant": continue
        vp = p["v"]; m0 = (vp[:, 1] > et + np.where(vp[:, 2] > cz - .01, .10, .34) * o) & (vp[:, 1] < bel + .07 * o) & ((vp[:, 2] < cz) | (np.abs(vp[:, 0]) > np.where(vp[:, 1] > YU + .04, -1.0, 9.0))); ort = np.zeros(len(vp), bool); I = np.flatnonzero(m0)
        if len(I):
            d = vp[I] - np.c_[np.zeros(len(I)), vp[I, 1], np.full(len(I), cz)]; d[:, 1] = 0; r = np.linalg.norm(d, axis=1); d = d / np.maximum(r, 1e-6)[:, None]; ort[I] = np.isfinite(Yc.isin(vp[I] + d * .002, d, .14)[0])
            if (~ort).any() and ort.any(): dd = cKDTree(vp[~ort]).query(vp[ort])[0]; io = np.flatnonzero(ort); ort[io[dd < .025 * o]] = False
        m = ~ort[p["f"]].all(1); sil += int((~m).sum()); k = np.unique(p["f"][m]); yy = np.full(len(vp), -1); yy[k] = np.arange(len(k))
        for q in ("v", "n", "c", "W"):
            if p.get(q) is not None and len(p[q]) == len(vp): p[q] = p[q][k]
        p["f"] = yy[p["f"][m]]
    T.parca[:] = [p for p in T.parca if len(p["f"])]; print("ceketin örttüğü pantolon (arka) silindi", sil)
ortulu_sil()

kolt = j["LeftUpperArm"][1] - .160 * o
for s_ in (1, -1):                                                                                      # yan dikiş
    yy = np.linspace(et + .05 * S, YM(1.06), 160); O = np.c_[np.zeros(len(yy)), yy, np.full(len(yy), cz)]; dr = np.tile([s_ * 1.0, 0, 0], (len(yy), 1)); t_ = Yc.isin(O, dr, .6)[0]; ok = np.isfinite(t_)
    if ok.sum() > 20: P = Y.yumusat(O[ok] + dr[ok] * t_[ok][:, None], 2.5); vv, ff = firca(Yc, P, uc_ince(P, .0010 * o), .0005); tek("dikis", vv, ff, MOR * .62, kopya(vv, kv, kW))


def on_at(x, y):
    O = np.c_[x, y, np.full(len(x), .6)]; t_ = Yc.isin(O, np.tile(-ON, (len(x), 1)), .9)[0]; ok = np.isfinite(t_); return (O - ON * np.where(ok, t_, 0)[:, None])[ok & (O[:, 2] - np.where(ok, t_, 9) > cz - .05)]
def cizgi(q, w, ince=True):
    P = on_at(q[:, 0], q[:, 1])
    if len(P) < 15: print("ÇİZGİ YOK", q[0]); return
    P = Y.yumusat(P, 5.0); u = np.linspace(0, 1, len(P)); w_ = w * S * np.where(ince, np.minimum(1, (1 - u) * 2.2 + .15) * np.minimum(1, u * 12 + .3), 1.0); vv, ff = firca(Yc, P, w_, .0006); tek("dikis", vv, ff, CIZ, kopya(vv, kv, kW))
cizgi(yol(BIN), .0015, False)
for P_ in KATL: cizgi(yol(P_), .0022)
cizgi(np.c_[np.linspace(-.150 * S, YX, 100), np.linspace(YM(1.075), YU, 100)], .0010, False)                      # yan ek dikişi: büzgüden yırtmaca
for s_ in (1, -1): cizgi(np.c_[s_ * S * np.interp(np.linspace(0, 1, 90), [0, .6, 1], [.198, .176, .162]), np.linspace(YM(1.398), YM(1.235), 90)], .0016, False)      # omuz kanadı


# ================================================================ 4) HALKA BAŞLI MAGATAMALAR: hepsi kumaşın kendi yüzeyinden tek seferde kesilir
def tomoe(N=512):
    from PIL import Image as I_, ImageDraw as D_
    im = I_.new("L", (N, N), 0); dr = D_.Draw(im); px = lambda P: [(N * (.5 + x_ * .42), N * (.5 - y_ * .42)) for x_, y_ in P]; dr.ellipse(px([(-.66, .98)]) + px([(.66, -.34)]), fill=255)
    t = np.linspace(0, 1, 40); bz = lambda a, b, c_: np.outer((1 - t) ** 2, a) + np.outer(2 * t * (1 - t), b) + np.outer(t ** 2, c_)
    dr.polygon(px(np.r_[bz((.66, .32), (.62, -.55), (-.18, -1.0)), bz((-.18, -1.0), (.10, -.62), (-.10, -.20))]), fill=255); A = (np.array(im) > 127).astype(np.uint8)
    q = (cv2.distanceTransform(1 - A, cv2.DIST_L2, 5) - cv2.distanceTransform(A, cv2.DIST_L2, 5)) / (N * .42); q = gaussian_filter(q, 2.0); return lambda u, w: map_coordinates(q, [N * (.5 - w * .42), N * (.5 + u * .42)], order=1, mode="nearest")
TM = tomoe(); MC, MN, MB = [], [], []
def koy(O, dr_, boy, mx=.6):
    t_, fi, w = Yc.isin(np.asarray(O, float), np.asarray(dr_, float), mx)[:3]; ok = np.isfinite(t_); P = (O + dr_ * np.where(ok, t_, 0)[:, None])[ok]; q, fi, w, _ = Yc.yakin(P); MC.extend(q); MN.extend(nrm(Yc.al(Yc.n, fi, w))); MB.extend([boy * S] * len(q)); return int((~ok).sum())
fx = 1 if g == "m" else .92; eks = 0
XY = np.array([(-.134, 1.336), (-.086, 1.314), (-.006, 1.262), (.050, 1.283), (.098, 1.303), (.138, 1.322)]); eks += koy(np.c_[XY[:, 0] * S * fx, YM(XY[:, 1]), np.full(6, .5)], np.tile(-ON, (6, 1)), .0225, .8)
bx = np.array([-.128, -.077, -.026, .026, .077, .128]); eks += koy(np.c_[bx * S * fx, YM(1.330 + .10 * np.maximum(np.abs(bx) - .06, 0)), np.full(6, -.5)], np.tile(ON, (6, 1)), .0225, .8)                      # arkada aynı dizi
aa = np.linspace(-np.pi, np.pi, 721)[:-1]; O = np.c_[np.zeros(720), np.zeros(720), np.full(720, cz)]; dr_ = np.c_[np.sin(aa), 0 * aa, np.cos(aa)]; O[:, 1] = etek_ucu(dr_ * .3 + [0, 0, cz]) + .050 * S; t_ = Yc.isin(O, dr_, .7)[0]; ok = np.isfinite(t_); R_ = np.interp(aa, aa[ok], t_[ok], period=2 * np.pi); P_ = np.c_[np.sin(aa) * R_, np.cos(aa) * R_]
b0 = int(np.argmin(np.where(np.cos(aa) > 0, np.abs(P_[:, 0] - YX), 9))); P_ = np.roll(P_, -b0, 0); a2 = np.roll(aa, -b0); L_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.r_[P_, P_[:1]], axis=0), axis=1))]; n_ = int(round((L_[-1] - .110 * S) / (.074 * S))); ii = np.searchsorted(L_, np.linspace(.055 * S, L_[-1] - .055 * S, n_ + 1)) % 720; sa = a2[ii]
dq = np.c_[np.sin(sa), 0 * sa, np.cos(sa)]; Oq = np.c_[np.zeros(len(sa)), etek_ucu(dq * .3 + [0, 0, cz]) + .050 * S, np.full(len(sa), cz)]; eks += koy(Oq, dq, .0240, .7)
for sd, y_ in Y.YON.items():
    a_, b_ = j[sd + "LowerArm"], j[sd + "Hand"]; ax = nrm((b_ - a_)[None])[0]; c_ = a_ + (b_ - a_) * (BIL - 1 - .19); e1 = nrm(np.cross(ax, ON)[None])[0]; e2 = np.cross(ax, e1); th = np.arange(8) * np.pi / 4 + .2; eks += koy(np.tile(c_, (8, 1)), np.outer(np.cos(th), e1) + np.outer(np.sin(th), e2), .0180, .25)
MC, MN, MB = np.array(MC), np.array(MN), np.array(MB); HX, HY = np.ones(len(MC)), np.ones(len(MC)); HY[:6] = 1.24; HX[6:12] = 1.16                      # kollar inince göğüs boyca, sırt ence sıkışır: önden pay
X_ = nrm(np.cross(UP, MN)); Y_ = np.cross(MN, X_)
for m_ in np.flatnonzero(np.abs(MC[:, 0]) > .22 * S):                                                      # kol ağzındakiler: kuyruk kol ağzına bakar
    if MC[m_, 1] > YM(.80): sd = "Left" if MC[m_, 0] > 0 else "Right"; e_ = nrm((j[sd + "LowerArm"] - j[sd + "Hand"])[None])[0]; Y_[m_] = nrm((e_ - MN[m_] * (e_ @ MN[m_]))[None])[0]; X_[m_] = np.cross(Y_[m_], MN[m_])
nv = K.normaller(kv, kf); TR_ = cKDTree(MC); dd, mi = TR_.query(kv); ok = (dd < 2.0 * MB[mi]) & ((nv * MN[mi]).sum(1) > .2); fq = kf[ok[kf].all(1)]; u_, F0 = np.unique(fq, return_inverse=True); vq, f1, wq = kv[u_] + nv[u_] * .0011, F0.reshape(-1, 3), kW[u_]
for _ in range(2): vq, f1, wq = K.bol(vq, f1, wq)[:3]
def yer(vq): dd, mi = TR_.query(vq); q = vq - MC[mi]; return (q * X_[mi]).sum(1) / MB[mi] / HX[mi], (q * Y_[mi]).sum(1) / MB[mi] / HY[mi], MB[mi]
for ad_, rk, fn, pay_ in (("magatama", SYH, lambda u, w: TM(u, w), 0), ("magatamag", SARI, lambda u, w: np.hypot(u, w - .32) - .19, .0007)):
    u, w, b = yer(vq); vv, ff, ww = K.kes(vq + K.normaller(vq, f1) * pay_, f1, -fn(u, w) * b, wq); k_, F = np.unique(ff, return_inverse=True); vv, ff, ww = vv[k_], F.reshape(-1, 3), ww[k_]; tek(ad_, vv, ff, np.tile(rk, (len(vv), 1)), ww)
HED.update(magatama=16000, magatamag=1500); print("magatama", len(MC), "boşa düşen", eks)


# ================================================================ 5) BORDO YAKA: omuzları örter, boyunda V, ensede dik ve dışa açılır
bcn = zn
def alan_b(p): d, fi, w = T.Y.isaretli(p, 8); return d - (.0095 + .0150 * ss(.115, .175, np.abs(p[:, 0]) / S) * ss(-.045, .005, p[:, 2] - zn) + .0200 * ss(YM(1.425), YM(1.500), p[:, 1]) * ss(.03, -.02, p[:, 2] - zn)) * o
v, f = K.sdf_ag(alan_b, [-.27, YM(1.24), -.20], [.27, YM(1.54), .20], h=.0058, yum=1.6, duz=8); v, f = K.kes(v, f, v[:, 1] - yaka_y(v) + .030 * S); v, f = K.kes(v, f, .225 * S - np.abs(v[:, 0]))
on_ = ss(-.02, .025, v[:, 2] - zn); ust_ = np.where(on_ > .5, YM(1.385) + 1.35 * np.abs(v[:, 0]), YM(1.487)); ust_ = np.minimum(ust_, YM(1.487)); v, f = K.kes(v, f, ust_ - v[:, 1]); v, f = K.en_buyuk(v, f); v = K.kenar_duz(v, f, sig=.006)
bW = K.agirlik(v, f, T.Y, T.W, 24); V2, F2, src, ast = K.kenarla(v, f, .0050, .014, adim=4); tek("yaka", V2, F2, np.where((ast > .6)[:, None], BOR * .7, boya(v, f, BOR, .8, .04, yum=8)[src]), bW[src]); HED["yaka"] = 5000


# ================================================================ 9) TAM SİYAH ELDİVEN + siyah iç kol
def tup(t0, t1, pay, renk, ad, kal=.0022):
    def al_(p): d_, fi, w = T.Y.isaretli(p, 8); return np.where((np.abs(p[:, 0]) > .10 * o) & (T.Y.al(T.kolW, fi, w) > .3) & (kol_tmax(p) > t0 - .2), d_ - pay * o, .02)
    v, f = K.sdf_ag(al_, [-.62, j["LeftHand"][1] - .12, -.20], [.62, j["LeftLowerArm"][1] + .10, .20], h=.0048, yum=1.4, duz=6)
    for sd, y_ in Y.YON.items(): t, _ = T.kol_t(v, sd); v, f = K.kes(v, f, np.where(v[:, 0] * y_ > 0, np.minimum(t1 - t, t - t0) * .25, .05))
    v, f = K.en_buyuk(v, f, en_az=.3); v = K.kenar_duz(v, f, sig=.004); w = K.agirlik(v, f, T.Y, T.W, 8); V2, F2, src, ast = K.kenarla(v, f, kal, .005, adim=3); tek(ad, V2, F2, np.where((ast > .6)[:, None], renk * .6, boya(v, f, renk, .6, .02, yum=5)[src]), w[src]); return v, f, w
tup(1.30, 2.06, .0050, SYH, "eldiven", .0020); HED["eldiven"] = 2600
for sd in ("Left", "Right"):
    t, _ = T.kol_t(T.v, sd); q, fq, Wq, nq = K.kes(T.v, T.f, np.where((T.v[:, 0] * Y.YON[sd] > .1) & (T.kolW > .3), (t - 1.97) * .2, -1), T.W, T.n); q, fq, Wq, nq = K.en_buyuk(q, fq, Wq, nq); q = q + nrm(nq) * .0030 * o; tek("elust", q, fq, boya(q, fq, SYH, .7, .03, yum=4), Wq)
HED["elust"] = 10 ** 7


# ================================================================ 13) TEN: boyun
q, fq, Wq, nq = K.kes(T.v, T.f, np.where((T.kolW < .5) & (T.W[:, bi("Head")] < .5) & (np.abs(T.v[:, 0]) < .150 * o), np.minimum(T.v[:, 1] - (ny - .085 * o), (ny + .090 * o) - T.v[:, 1]), -1), T.W, T.n); q, fq, Wq, nq = K.en_buyuk(q, fq, Wq, nq); tek("ten", q + nrm(nq) * .0006, fq, np.tile(TEN, (len(q), 1)), Wq)


def say_yaz(ad):
    ag = {}
    for p in T.parca:
        if not np.isfinite(p["v"]).all(): print("SONLU DEĞİL", p["ad"], int((~np.isfinite(p["v"])).any(1).sum()))
        ag[p["ad"]] = ag.get(p["ad"], 0) + len(p["f"])
    print(ad, "üçgen", sum(ag.values()), sorted(ag.items(), key=lambda q: -q[1])[:24]); T.sade(HED)
    os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); T.yaz(ad + "_" + g, "ozgun"); print("YAZILDI", ad, g)
say_yaz("ss_savas_reisi2")
print("BITTI ss_savas_reisi2", g)
