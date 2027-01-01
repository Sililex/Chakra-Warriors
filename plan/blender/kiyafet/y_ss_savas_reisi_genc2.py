"""ss_savas_reisi_genc: Shura Wakate (m + f) — referanstan baştan (2026-12-28). Kaynak: refs/outfits_ss/all/madara_outfit_young_ver/Madara_Young_1.png + catalog.json.
  - PALTO: koyu mor, baldıra iner; önü kapalı, obinin altından yırtmaç; çeneye çıkan geniş dik yaka; bilekte genişleyen kollar; içi lila-mavi astar; sırtta yelpaze arması
  - ÜÇ KATLI leylak-gri obi, koyu lacivert pantolon, beyaz bacak sargısı, bilek halkalı parmak arası sandalet (srg_bitir.py)
python y_ss_savas_reisi_genc2.py <m|f>   sonra _tmp/kiyafet_bl/srg.sh"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, cv2, kit as K, yeni as Y, takim as TK
from kit import ss, nrm
from atolye import At
from scipy.ndimage import gaussian_filter1d as g1, gaussian_filter, map_coordinates
from scipy.spatial import cKDTree
g = sys.argv[1] if len(sys.argv) > 1 else "m"; T = Y.Terzi("ss_savas_reisi_genc", g); o = T.o; j = T.j; AD = T.P.ad; bi = AD.index
UP, ON = np.array([0, 1.0, 0]), np.array([0, 0, 1.0])
MOR = np.array([.200, .140, .330]); AST = np.array([.330, .335, .600]); PANT = np.array([.075, .075, .200]); OBR = np.array([.460, .460, .650]); SAR = np.array([.720, .765, .920]); KIZ = np.array([.690, .060, .095]); BYZ = np.array([.720, .765, .930]); TEN = np.array([.86, .70, .51])
boya = lambda v, f, c, cu=.9, le=.03, ol=.16, yum=8, e0=.0016: TK.boya(v, f, c, cukur=cu, leke=le, olcek=ol, yum=yum, e0=e0)[:, :3]
kalca = j["Hips"][1]; uc = j["UpperChest"][1]; ny = j["Neck"][1]; zn = j["Neck"][2]; diz = j["LeftLowerLeg"][1]; ay = j["LeftFoot"][1]; gy = j["Chest"][1]
cz = (j["Hips"][2] + zn) / 2; agz = ay + .046 * o                                                     # agz: ninja sandaletinin ağzı (ayak_bak takar)
S = o / 1.1109; YM = lambda m_: kalca + (m_ - .995) * S                                                  # referanstan ölçülen yükseklik (metre) → bu beden
YB = lambda m_: ay + (m_ - .110) / (.564 - .110) * (diz - ay)                                           # diz altı ölçüsü
et = YB(.325); pa = YB(.345); bel = YM(1.045); BIL = 1.90; SU = YB(.190); O0, O1 = YM(.962), YM(1.100)          # etek ucu, paça, kol ağzı, sargının altı, obinin altı / üstü
hw = lambda y: S * np.interp(y, [et, YB(.51), YM(.73), O0], [.112, .070, .034, .004])                             # yırtmacın yarısı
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
def pay_p(y): return (.0092 + .0040 * ss(bel - .08, bel - .22, y) + .0060 * ss(diz + .16, pa + .04, y)) * o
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
B = T.govde_boru(et - .04, ny - .02 * o, lambda y, A: (.017 + .004 * ss(ny - .10 * o, uc, y) + .008 * ss(O1 + .05, O1 + .015, y) * -1 + .012 * ss(O0, YM(.80), y) + .060 * ss(YM(.90), et, y)) * o, sark=.05)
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
v, f = K.sdf_ag(alan, [-.80, et - .06, -.40], [.80, ny + .06 * o, .40], h=.0075, yum=1.5, duz=6); v, f = K.en_buyuk(v, f)
ZY = zn - .004 * o; RX, RZ = .092 * o * (1 if g == "m" else .92), .068 * o * (1 if g == "m" else .92); v, f = K.kes(v, f, np.where(v[:, 1] > uc, np.hypot(v[:, 0] / RX, (v[:, 2] - ZY) / RZ) - 1, 1.0) * .08)                         # boyun ağzı (Çin yakası buradan çıkar)
v, f = K.kes(v, f, v[:, 1] - et + .006 * o * np.maximum(-np.cos(np.arctan2(v[:, 0], v[:, 2] - cz)), 0) ** 1.5)   # etek: düz, arkada az uzun
for sd, y_ in Y.YON.items():
    t, d = T.kol_t(v, sd); v, f = K.kes(v, f, np.where((v[:, 0] * y_ > .200 * S) & (d < .180 * o), (BIL - t) * .2, .05))
v, f = K.en_buyuk(v, f); v = K.kenar_duz(v, f, sig=.005)
n = K.normaller(v, f); x, y, z = v.T; an = np.arctan2(x, z - cz); kolda = ss(.30, .70, kolW_al(v))
kt_ = kol_tmax(v); ka = np.arctan2(z, np.abs(x) - .3)
govde_k = .0060 * o * ss(kalca + .05, et, y) * np.sin(an * 7 + 1.3 * np.sin(an * 3 + .5))
govde_k += .0018 * o * np.exp(-((y - YM(1.09)) / (.05 * o)) ** 2) * ss(.9, 1.4, np.abs(an)) * np.sin(y / o * 100 + 2 * an)
kol_k = .0030 * o * ss(1.1, 1.8, kt_) * np.sin(ka * 4 + kt_ * 2) + .0014 * o * ss(.35, .60, kt_) * np.sin(kt_ * 17 + 1.8 * np.sin(ka * 2 + .5)) * ss(.96, .80, kt_)
kol_k += .0013 * o * np.exp(-((kt_ - 1.0) / .14) ** 2) * np.sin(ka * 7 + 1.1) 
v = K.duzle(v + n * (govde_k * (1 - kolda) + kol_k * kolda)[:, None], f, 7)
W0 = K.agirlik(v, f, T.Y, T.W, 30); y = v[:, 1]
MK = [kalca, (j["Spine"][1] + gy) / 2, (gy + uc) / 2, (uc + ny) / 2]; Hg = np.zeros_like(W0)                 # gövde: ağırlık boyca yumuşak geçer, eğilince kumaş göğüs altında katlanmaz
for i_, q_ in enumerate(("Hips", "Spine", "Chest", "UpperChest")): Hg[:, bi(q_)] = np.interp(y, MK, np.eye(4)[i_])
km = (.85 * ss(uc + .06, uc - .03, y) * ss(kalca - .02 * o, kalca + .07 * o, y) * ss(.150 * o, .105 * o, np.abs(v[:, 0])) * (1 - kolda))[:, None]; W0 = W0 * (1 - km) + Hg * km
tt = np.clip((kalca - y) / (kalca - diz), 0, 1); onp = ss(-.01, .06, v[:, 2] - cz); wl = (ss(0, 1, tt) * (1 - onp) + ss(0, .42, tt) * onp) * .97; sg = ss(-.12, .12, v[:, 0]) * (1 - onp) + ss(-.045, .045, v[:, 0]) * onp; arka = ss(.03, -.10, v[:, 2] - cz); wd = ss(diz + .13, et + .04, y) * (.10 + .82 * arka); Hh = np.zeros_like(W0); Hh[:, bi("Hips")] = 1 - wl
for q_, s_ in (("Left", sg), ("Right", 1 - sg)): Hh[:, bi(q_ + "UpperLeg")] = wl * s_ * (1 - wd); Hh[:, bi(q_ + "LowerLeg")] = wl * s_ * wd
km = (ss(kalca - .02 * o, kalca - .09 * o, y) * (1 - kolda))[:, None]; W0 = W0 * (1 - km) + Hh * km
for sd, y_ in Y.YON.items():
    t, d = T.kol_t(v, sd); b_ = kolda * ss(.12, .36, t) * (v[:, 0] * y_ > .04); m = b_ > 1e-3                  # kol bandının bölgesi (t .38-.62) tamamen kola bağlı
    if not m.any(): continue
    Hk = np.zeros((m.sum(), W0.shape[1])); wq = ss(.62, 1.38, t[m]); Hk[:, bi(sd + "UpperArm")] = 1 - wq; Hk[:, bi(sd + "LowerArm")] = wq; W0[m] = W0[m] * (1 - b_[m, None]) + Hk * b_[m, None]
Ln = [l for l in K.donguler(f) if v[l][:, 1].mean() > uc and np.abs(v[l][:, 0]).max() < .16 * o]; P0 = v[max(Ln, key=len)].copy(); print("boyun ağzı", len(Ln), P0.min(0).round(3), P0.max(0).round(3))
Yk0 = K.Yuzey(v.copy(), f); kv0, kf0, kW0 = v.copy(), f, W0.copy()                                                                                  # yırtmaç açılmadan önceki kumaş (obi buna oturur)
v, f, W0 = K.kes(v, f, np.where((v[:, 2] > cz) & (v[:, 1] < O0), np.abs(v[:, 0] - .004 * S) - hw(v[:, 1]), .05), W0); v, f, W0 = K.en_buyuk(v, f, W0); v = K.kenar_duz(v, f, sig=.004)
kv, kW, kf = v.copy(), W0, f; Yc = K.Yuzey(v, f); V2, F2, src, ast = K.kenarla(v, f, .0040, .012); tek("palto", V2, F2, np.where((ast > .6)[:, None], AST * .8, boya(v, f, MOR, .85, .030, yum=12)[src]), W0[src])
T.sade({"palto": 13000}); SC = [q_ for q_ in T.parca if q_["ad"] == "palto"][-1]; HED["palto"] = 10 ** 7
sv, sf = SC["v"], SC["f"]; ns = K.normaller(sv, sf); kd = kolW_al(sv); m_ = ((sv[:, 1] < O0) & (kd < .5))[sf].all(1) | ((kd > .5) & (kol_tmax(sv) > 1.30))[sf].all(1); m_ &= ~(SC["c"][:, 1] > .20)[sf].any(1); u_, F = np.unique(sf[m_], return_inverse=True)            # lila-mavi astar: eteğin ve kol ağzının içi
tek("palto", sv[u_] - ns[u_] * .0034, F.reshape(-1, 3)[:, ::-1], boya(sv[u_], F.reshape(-1, 3), AST, .4, .01, yum=4), SC["W"][u_]); print("palto", len(kv), "sade", len(sf), "astar", int(m_.sum()))

def ortulu_sil():
    """ceketin HER ZAMAN örttüğü pantolonun arka yarısı silinir (koşuda içinden taşmasın)"""
    sil = 0
    for p in T.parca:
        if p["ad"] != "pant": continue
        vp = p["v"]; m0 = (vp[:, 1] > et + .16 * o) & (vp[:, 1] < bel + .07 * o) & ((vp[:, 2] < cz) | (np.abs(vp[:, 0]) > np.where(vp[:, 1] < O0, hw(vp[:, 1]), 0) + .045 * S)); ort = np.zeros(len(vp), bool); I = np.flatnonzero(m0)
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
    yy = np.linspace(et + .02 * S, O0 - .01, 160); O = np.c_[np.zeros(len(yy)), yy, np.full(len(yy), cz)]; dr = np.tile([s_ * 1.0, 0, 0], (len(yy), 1)); t_ = Yc.isin(O, dr, .6)[0]; ok = np.isfinite(t_)
    if ok.sum() > 20: P = Y.yumusat(O[ok] + dr[ok] * t_[ok][:, None], 2.5); vv, ff = firca(Yc, P, uc_ince(P, .0010 * o), .0005); tek("dikis", vv, ff, MOR * .5, kopya(vv, kv, kW))


# ================================================================ 4) ÜÇ KATLI OBİ: her kat alttakinin üstüne biner, araları koyu çizgi
KT = np.linspace(O0, O1, 4)
def kat_ag(y0, y1, pay, ton, kal=.0034):
    v, f = K.sdf_ag(lambda p: terimler(p)[0] - pay * o, [-.26, y0 - .03, -.26], [.26, y1 + .03, .28], h=.0050, yum=2.0, duz=8); eg = lambda q: .0045 * S * np.sin(np.arctan2(q[:, 0], q[:, 2] - cz) + .6)
    v, f = K.kes(v, f, v[:, 1] - y0 - eg(v)); v, f = K.kes(v, f, y1 + eg(v) - v[:, 1]); v, f = K.kes(v, f, .02 - alan_kol(v)); v, f = K.en_buyuk(v, f); v = K.kenar_duz(v, f, sig=.004)
    n = K.normaller(v, f); an = np.arctan2(v[:, 0], v[:, 2] - cz); u = (v[:, 1] - y0) / (y1 - y0); v = v + n * (.0010 * o * np.sin(np.pi * np.clip(u, 0, 1)) + .0008 * o * np.sin(an * 5 + u * 3 + y0 * 90))[:, None]
    w = kopya(v, kv0, kW0); Hk = np.zeros_like(w); Hk[:, bi("Hips")] = np.interp(v[:, 1], [O0, O1], [.85, .15]); Hk[:, bi("Spine")] = 1 - Hk[:, bi("Hips")]; w = w * .25 + Hk * .75
    V2, F2, src, ast = K.kenarla(v, f, kal, .008, adim=4); tek("obi", V2, F2, np.where((ast > .02)[:, None], OBR * .34, boya(v, f, OBR * ton, .6, .05, ol=.09, yum=5)[src]), w[src]); return v, f
alan_kol = lambda p: np.where(kolW_al(p) > .5, .05, 0.0)
for k_, (pay_, ton_) in enumerate(((.0092, .97), (.0066, 1.0), (.0040, 1.03))): kat_ag(KT[k_] - (.004 * S if k_ else 0), KT[k_ + 1], pay_, ton_)
HED["obi"] = 6000


# ================================================================ 5) GENİŞ DİK YAKA: kapalı halka, çeneye çıkar, yukarı doğru açılır; içi koyu
bcn = P0[:, 2].mean(); ang = np.arctan2(P0[:, 0], P0[:, 2] - bcn); o_ = np.argsort(ang); P0, ang = P0[o_], ang[o_]; NA_Y, NT = 128, 14; af = np.linspace(-np.pi, np.pi, NA_Y, endpoint=False)
B0 = g1(np.stack([np.interp(af, ang, P0[:, k], period=2 * np.pi) for k in range(3)], 1), 2.0, axis=0, mode="wrap"); r_ = nrm(np.c_[B0[:, 0], np.zeros(NA_Y), B0[:, 2] - bcn]); B0 = B0 - UP * .010 * o; tq = np.linspace(0, 1, NT); ab = np.abs(af)
UY = YM(1.518) + .006 * S * ss(1.0, 1.6, ab) * ss(2.6, 1.8, ab) + .004 * S * ss(2.0, 3.0, ab); hgt = (UY - B0[:, 1])[:, None] * tq[None]; r0 = np.hypot(B0[:, 0], B0[:, 2] - bcn)
ofs = (.026 * tq ** 1.5 + .0045 * np.sin(np.pi * tq) * -1)[None] * o * np.ones((NA_Y, 1)) + .0035 * o * (np.exp(-((ab - 1.25) / .16) ** 2) * -1)[:, None] * np.exp(-((tq - .16) / .14) ** 2)[None]          # yanlarda dipte kıvrım
bas = T.v[(T.v[:, 1] > ny - .03) & (T.v[:, 1] < YM(1.56)) & (np.abs(T.v[:, 0]) < .13) & (T.kolW < .1)]; ba_, br_ = np.arctan2(bas[:, 0], bas[:, 2] - bcn), np.hypot(bas[:, 0], bas[:, 2] - bcn); need = np.full((NA_Y, NT), -1.0)
for i_ in range(NA_Y):
    m_a = np.abs((ba_ - af[i_] + np.pi) % (2 * np.pi) - np.pi) < .2
    for k_ in range(3, NT): m_ = m_a & (np.abs(bas[:, 1] - B0[i_, 1] - hgt[i_, k_]) < .012); need[i_, k_] = br_[m_].max() + .010 * o - r0[i_] if m_.any() else -1
ofs = np.maximum(ofs, np.minimum(need, .05 * o)); ofs = g1(g1(ofs, 4, axis=0, mode="wrap"), 1.0, axis=1, mode="nearest"); KY = .0050
prof = np.concatenate([np.stack([ofs + KY * o / 2, hgt], 2), np.stack([ofs - KY * o / 2, hgt], 2)[:, ::-1]], 1); yav, yaf, _ = Y.supur(B0, r_, np.tile(UP, (NA_Y, 1)), prof, True); m_ = prof.shape[1]; pi_ = np.arange(len(yav)) % m_; ic_y = pi_ >= NT; thh = np.r_[tq, tq[::-1]][pi_]
Wb = kopya(np.repeat(B0, m_, 0), kv, kW); Wn = np.zeros_like(Wb); Wn[:, bi("Neck")] = .45; Wn[:, bi("UpperChest")] = .55; Wy = Wb * (1 - .8 * thh[:, None]) + Wn * .8 * thh[:, None]; Wy /= Wy.sum(1, keepdims=True); tek("yaka", yav, yaf, np.where(ic_y[:, None], MOR * .55, boya(yav, yaf, MOR, .7, .02, yum=4)), Wy); HED["yaka"] = 10 ** 7


# ================================================================ 6) SIRTTA YELPAZE ARMASI (katalog: "Uchiha Clan logo on the back"): kumaşın kendi yüzeyinden kesilir
t_ = Yc.isin(np.array([[0, YM(1.270), cz]]), np.array([[0, 0, -1.0]]), .4)[0][0]; AC = np.array([0, YM(1.270), cz - t_]); dair = lambda u, w: np.hypot(u, w - .28) - .72
arma_bas(kv, kf, kW, lambda u, w: np.maximum(dair(u * .80, w), .30 - w), AC, [0, .05, -1.0], UP, .066 * S / o, KIZ, "armak", pay=.0012)
arma_bas(kv, kf, kW, lambda u, w: np.minimum(np.maximum(dair(u * .80, w), w - .27), np.maximum(np.abs(u) - .15, np.abs(w + .68) - .32)), AC, [0, .05, -1.0], UP, .066 * S / o, BYZ, "armab", pay=.0012)


# ================================================================ 8) BEYAZ BACAK SARGISI: paçanın içinden bota
v, f = K.sdf_ag(lambda p: T.Y.isaretli(p, 8)[0] - .0060 * o, [-.30, SU - .02, -.22], [.30, pa + .05, .22], h=.0055, yum=1.0, duz=4); v, f = K.kes(v, f, v[:, 1] - SU); v, f = K.kes(v, f, pa + .035 * o - v[:, 1]); v, f = K.en_buyuk(v, f, en_az=.4); sW = K.agirlik(v, f, T.Y, T.W, 10); Ysr = K.Yuzey(v, f)
V2, F2, src, ast = K.kenarla(v, f, .0026, .005, adim=4); tek("sargi", V2, F2, boya(v, f, SAR, .7, .03, yum=4)[src], sW[src]); HED["sargi"] = 2400
for sd, y_ in Y.YON.items():
    a_, b_ = j[sd + "Foot"], j[sd + "LowerLeg"]
    for eg, tur, yb, f0_ in ((1, 5.4, 0, .3),):
        th = np.linspace(0, 2 * np.pi * tur, 150); yy = SU + .006 + yb + (pa + .020 * o - SU - .008 - yb) * th / th[-1]; k = (yy - a_[1]) / (b_[1] - a_[1]); O = a_ + k[:, None] * (b_ - a_); dr = np.c_[np.cos(eg * th + f0_), np.zeros(150), np.sin(eg * th + f0_)]; t_ = Ysr.isin(O, dr, .12)[0]; ok = np.isfinite(t_)
        if ok.sum() < 20: print("SARGI YOK", sd); continue
        P = Y.yumusat(O[ok] + dr[ok] * t_[ok][:, None], 1.5); vv, ff = firca(Ysr, P, uc_ince(P, .0011 * S), .0006); tek("dikis", vv, ff, SAR * .42, kopya(vv, v, sW))
HED["dikis"] = 9000


# ================================================================ 13) TEN: boyun + bilekler
tv, tf, tW = [], [], []
t, _ = T.kol_t(T.v, "Left"); tR, _ = T.kol_t(T.v, "Right")
for s_ in (np.where((T.v[:, 0] > .05) & (T.kolW > .3), np.minimum(t - 1.60, 1.99 - t), -1), np.where((T.v[:, 0] < -.05) & (T.kolW > .3), np.minimum(tR - 1.60, 1.99 - tR), -1), np.where((T.kolW < .5) & (T.W[:, bi("Head")] < .5) & (np.abs(T.v[:, 0]) < .150 * o), np.minimum(T.v[:, 1] - (ny - .085 * o), (ny + .090 * o) - T.v[:, 1]), -1)):
    q, fq, Wq, nq = K.kes(T.v, T.f, s_, T.W, T.n); q, fq, Wq, nq = K.en_buyuk(q, fq, Wq, nq); tv.append(q + nrm(nq) * .0006); tf.append(fq + sum(len(x_) for x_ in tv[:-1])); tW.append(Wq)
tv, tf, tW = np.concatenate(tv), np.concatenate(tf), np.concatenate(tW); tek("ten", tv, tf, np.tile(TEN, (len(tv), 1)), tW)


def say_yaz(ad):
    ag = {}
    for p in T.parca:
        if not np.isfinite(p["v"]).all(): print("SONLU DEĞİL", p["ad"], int((~np.isfinite(p["v"])).any(1).sum()))
        ag[p["ad"]] = ag.get(p["ad"], 0) + len(p["f"])
    print(ad, "üçgen", sum(ag.values()), sorted(ag.items(), key=lambda q: -q[1])[:24]); T.sade(HED)
    os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); T.yaz(ad + "_" + g, "ozgun"); print("YAZILDI", ad, g)
say_yaz("ss_savas_reisi_genc")
print("BITTI ss_savas_reisi_genc", g)
