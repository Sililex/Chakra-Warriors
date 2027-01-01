"""ss_su_elbise: Mizu Doresu (m + f) — referanstan baştan (2026-12-28). Kaynak: refs/outfits_ss/all/mei_outfit/Mei_Costume.jpg + catalog.json (Mei).
  - OMZU AÇIK MAVİ ELBİSE: V yaka, ortadan inip sağ bele kırılan beyaz biye; uzun kol, ağzı fırfırlı; önde sola binen uzun kanat, sağ bacakta bele kadar açık, içi lacivert astar
  - KREM KEMER + beyaz toka; altta lacivert MİNİ ETEK; boğazlı FİLE ÜST + file tayt (altı koyu kumaş); LİLA uzun çizme, ayakta bantlı burnu açık sandalet (se_bitir.py)
python y_ss_su_elbise2.py <m|f>   sonra _tmp/kiyafet_bl/se.sh"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, cv2, kit as K, yeni as Y, takim as TK
from kit import ss, nrm
from atolye import At
from scipy.ndimage import gaussian_filter1d as g1, gaussian_filter, map_coordinates
from scipy.spatial import cKDTree
g = sys.argv[1] if len(sys.argv) > 1 else "m"; T = Y.Terzi("ss_su_elbise", g); o = T.o; j = T.j; AD = T.P.ad; bi = AD.index
UP, ON = np.array([0, 1.0, 0]), np.array([0, 0, 1.0])
MAV = np.array([.075, .150, .560]); LAC = np.array([.085, .092, .225]); FT = np.array([.330, .285, .370]); FIL = np.array([.050, .040, .070]); KRM = np.array([.700, .650, .560]); BYZ = np.array([.700, .740, .900]); LIL = np.array([.430, .430, .740]); MOR = np.array([.200, .140, .330])
MT = np.array([.760, .770, .800]); TEN = np.array([.86, .70, .51])
boya = lambda v, f, c, cu=.9, le=.03, ol=.16, yum=8, e0=.0016: TK.boya(v, f, c, cukur=cu, leke=le, olcek=ol, yum=yum, e0=e0)[:, :3]
kalca = j["Hips"][1]; uc = j["UpperChest"][1]; ny = j["Neck"][1]; zn = j["Neck"][2]; diz = j["LeftLowerLeg"][1]; ay = j["LeftFoot"][1]; gy = j["Chest"][1]
cz = (j["Hips"][2] + zn) / 2; agz = ay + .046 * o                                                     # agz: ninja sandaletinin ağzı (ayak_bak takar)
S = o / 1.1109; YM = lambda m_: kalca + (m_ - .995) * S                                                  # referanstan ölçülen yükseklik (metre) → bu beden
YB = lambda m_: ay + (m_ - .110) / (.564 - .110) * (diz - ay)                                           # diz altı ölçüsü
et = YM(.995) * 0 + YB(.262); bel = YM(1.052); BIL = 1.86                                                                # eteğin en alçak ucu, kemer ortası, kol ağzı
xf = lambda y: S * np.interp(y, [YB(.262), YM(1.013)], [.012, -.120])                                                  # ön kanadın kenarı: belden aşağı ortaya yaklaşır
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



# ================================================================ 1) FİLE: koyu ince kumaş + üstünde ağ (boğazlı üst ve tayt)
mi = ((T.kolW < .6) & (np.abs(T.v[:, 0]) < .15 * S) & (T.v[:, 1] > YM(1.17)) & (T.v[:, 1] < ny + .12 * o) & (T.W[:, bi("Head")] < .9))[T.f].all(1); ui, fi_ = np.unique(T.f[mi], return_inverse=True); vi, fi_, Wi, ni = K.bol(T.v[ui], fi_.reshape(-1, 3), T.W[ui], T.n[ui])
def yaka_y(p):
    """elbisenin üst kenarı: önde V, arkada düz"""
    onde = ss(-.02, .02, p[:, 2] - zn); ax_ = np.abs(p[:, 0]) / S; return YM(1.0) + S * (onde * np.interp(ax_, [0, .045, .11, .16, .21], [.284, .304, .337, .356, .366]) + (1 - onde) * np.interp(ax_, [0, .11, .16, .21], [.332, .345, .358, .366]))
yaka_s = lambda p: ny + .046 * S - .38 * (p[:, 2] - zn) - p[:, 1]; kenar_s = lambda p: S * np.interp(p[:, 1], [YM(1.24), YM(1.33), YM(1.42)], [.128, .114, .106]) - np.abs(p[:, 0])
vi, fi_, Wi, ni = K.kes(vi, fi_, np.minimum(np.minimum(yaka_s(vi), vi[:, 1] - yaka_y(vi) + .030 * S), kenar_s(vi)), Wi, ni); vi, fi_, Wi, ni = K.en_buyuk(vi, fi_, Wi, ni); vi = K.duzle(vi + nrm(ni) * .0036 * o, fi_, 6); vi = K.kenar_duz(vi, fi_, sig=.006)
V2, F2, src, ast = K.kenarla(vi, fi_, .0024, .006, adim=3); tek("ic", V2, F2, np.where((ast > .6)[:, None], LAC * .6, boya(vi, fi_, FT, .7, .02, yum=6)[src]), Wi[src]); HED["ic"] = 5200
for s_, w_, ad_ in ((.0055 * S - kenar_s(vi), LAC * 1.3, "biye"), (.024 * S - yaka_s(vi), FIL * 1.2, "biye")): bant_kes(vi, fi_, Wi, s_, w_, ad_, .0014)
Yi = K.Yuzey(vi, fi_); Yi.n = K.duzle(Yi.n, fi_, 5)
v, f = K.sdf_ag(lambda p: T.Y.isaretli(p, 8)[0] - .0042 * o, [-.30, YB(.47), -.22], [.30, YM(.90), .22], h=.0062, yum=1.1, duz=5); v, f = K.kes(v, f, v[:, 1] - YB(.49)); v, f = K.kes(v, f, YM(.85) - v[:, 1]); v, f = K.en_buyuk(v, f, en_az=.3); v = K.kenar_duz(v, f)
tW = K.agirlik(v, f, T.Y, T.W, 12); tek("ic", v, f, boya(v, f, FT, .7, .02, yum=8), tW); tv_, tf_ = v, f; Ytt = K.Yuzey(v, f)
def ip(Yz, vk, Wk, P, w=.00125, kal=.0013):
    q, fi, w_, _ = Yz.yakin(P); N = nrm(Yz.al(Yz.n, fi, w_)); T_ = nrm(np.gradient(q, axis=0)); Bn = nrm(np.cross(N, T_)); q = q + N * .0005
    vv, ff = Y.supur(q, N, Bn, [(-.0008, -w), (kal, -w * .5), (kal, w * .5), (-.0008, w)])[:2]; m_ = np.repeat(N, 4, 0); ff = ff if (K.normaller(vv, ff)[:len(m_)] * m_).sum() > 0 else ff[:, ::-1]; tek("file", vv, ff, FIL, kopya(vv, vk, Wk))
def parcala_yol(P, en=.020):
    """zıplayan yerde böler: ip omuz üstünden atlamaz"""
    k = np.flatnonzero(np.linalg.norm(np.diff(P, axis=0), axis=1) > en) + 1; return [q for q in np.split(P, k) if len(q) > 4]
AR = .0215 * S; YA, YU = YM(1.255), ny + .050 * S
for yn_ in (1, -1):
    for e_ in (1, -1):
        for c_ in np.arange(-22, 23) * AR:
            y = np.linspace(YA, YU, 120); x = e_ * (y - (YA + YU) / 2) + c_; m_ = np.abs(x) < .125 * S; x, y = x[m_], y[m_]
            if len(x) < 6: continue
            O = np.c_[x, y, np.full(len(x), .5 * yn_)]; t_ = Yi.isin(O, np.tile(-ON * yn_, (len(x), 1)), .8)[0]; ok = np.isfinite(t_); P = O[ok] - ON * yn_ * t_[ok][:, None]; P = P[(yaka_s(P) > .022 * S) & (kenar_s(P) > .004 * S) & (P[:, 1] > yaka_y(P) - .026 * S)] if len(P) else P
            for q in parcala_yol(P): ip(Yi, vi, Wi, Y.yumusat(q, 1.0))
sd = "Right"; a_, b_, c_ = j[sd + "UpperLeg"], j[sd + "LowerLeg"], j[sd + "Foot"]; RT = .082 * S; NH = 22                                                       # tayt: bacağın çevresinde iki yönlü sarmal
for e_ in (1, -1):
    for k in range(NH):
        y = np.linspace(YB(.495), YM(.842), 130); O = np.stack([np.interp(y, [b_[1], a_[1]], [b_[0], a_[0]]), y, np.interp(y, [b_[1], a_[1]], [b_[2], a_[2]])], 1); th = k * 2 * np.pi / NH + e_ * (y - y[0]) / RT; dr = np.c_[np.sin(th), 0 * th, np.cos(th)]; t_ = Ytt.isin(O, dr, .16)[0]; ok = np.isfinite(t_); P = O[ok] + dr[ok] * t_[ok][:, None]; P = P[P[:, 0] < .004]
        for q in parcala_yol(P): ip(Ytt, tv_, tW, Y.yumusat(q, 1.2))
HED["file"] = 10 ** 7


# ================================================================ 2) LACİVERT MİNİ ETEK
def etek_W(v, W0, sg_on):
    y = v[:, 1]; tt = np.clip((kalca - y) / (kalca - diz), 0, 1); onp = ss(-.01, .06, v[:, 2] - cz); wl = (ss(0, 1, tt) * (1 - onp) + ss(0, .42, tt) * onp) * .97; sg = ss(-.10, .10, v[:, 0]) * (1 - onp) + ss(sg_on[0] * S, sg_on[1] * S, v[:, 0]) * onp; arka = ss(.03, -.10, v[:, 2] - cz); wd = ss(diz + .13, YB(.40), y) * (.10 + .88 * arka); Hh = np.zeros_like(W0); Hh[:, bi("Hips")] = 1 - wl
    for q_, s_ in (("Left", sg), ("Right", 1 - sg)): Hh[:, bi(q_ + "UpperLeg")] = wl * s_ * (1 - wd); Hh[:, bi(q_ + "LowerLeg")] = wl * s_ * wd
    return Hh
Bm = T.govde_boru(YM(.74), bel + .03, lambda y, A: (.0085 + .012 * ss(kalca, YM(.80), y)) * o, sark=.06); emk = YM(.776)
v, f = K.sdf_ag(lambda p: Y.smin(T.Y.isaretli(p, 8)[0] - .0080 * o, T.boru_uzak(p, Bm), .010), [-.32, emk - .03, -.26], [.32, bel + .04, .26], h=.0065, yum=1.4, duz=6); v, f = K.kes(v, f, v[:, 1] - emk - .010 * S * np.sin(v[:, 0] * 9)); v, f = K.kes(v, f, bel + .008 - v[:, 1]); v, f = K.en_buyuk(v, f); v = K.kenar_duz(v, f)
W0 = K.agirlik(v, f, T.Y, T.W, 24); km = ss(kalca - .01 * o, kalca - .08 * o, v[:, 1])[:, None]; mW = W0 * (1 - km) + etek_W(v, W0, (-.045, .045)) * km
V2, F2, src, ast = K.kenarla(v, f, .0034, .012, adim=4); tek("etekic", V2, F2, np.where((ast > .6)[:, None], LAC * .6, boya(v, f, LAC, .8, .02, yum=10)[src]), mW[src]); HED["etekic"] = 3000


# ================================================================ 3) ELBİSE: omzu açık üst + uzun kol + yırtmaçlı uzun etek
B = T.govde_boru(et - .05, YM(1.30), lambda y, A: (.0105 + .006 * ss(bel, kalca, y) + .012 * ss(kalca, YM(.80), y) + .046 * ss(YM(.90), et, y)) * o, sark=.05)
def kol_eks(p, sd):
    a, b, c = j[sd + "UpperArm"], j[sd + "LowerArm"], j[sd + "Hand"]; O = []
    for u, w in ((a, b), (b, c)): d = w - u; t = ((p - u) @ d) / (d @ d); O.append((t, p - u - np.clip(t, 0, 1)[:, None] * d))
    m = np.linalg.norm(O[0][1], axis=1) <= np.linalg.norm(O[1][1], axis=1)
    return np.where(m, np.minimum(O[0][0], 1), 1 + np.maximum(O[1][0], 0)), np.where(m[:, None], O[0][1], O[1][1])
def kol_r(t, r): return S * np.interp(t, [0, .5, 1, 1.4, 1.60, 1.74, 1.92], [.057, .054, .050, .044, .041, .046, .064])
def terimler(p):
    d, fi, w = T.Y.isaretli(p, 8); kw = T.Y.al(T.kolW, fi, w); kab = d - .0105 * o; kab = np.where((kw > .5) & (kol_tmax(p) > BIL + .10), np.maximum(kab, .02), kab)
    govde = Y.smin(kab, T.boru_uzak(p, B), .012); kol = np.full(len(p), 9.0)
    for sd, y_ in Y.YON.items(): t, r = kol_eks(p, sd); da = np.linalg.norm(r, axis=1); k_ = np.where((p[:, 0] * y_ > .04) & (t > .05), da - kol_r(t, r), 9.0); kol = np.minimum(kol, np.where(t > BIL + .12, np.maximum(k_, .02), k_))
    uz_ = d > .13 * o; return np.where(uz_ & (p[:, 1] > kalca), np.maximum(govde, .02), govde), np.where(uz_, np.maximum(kol, .02), kol)
def alan(p): gv, kl = terimler(p); return Y.smin(gv, kl, .022)
v, f = K.sdf_ag(alan, [-.62, et - .06, -.40], [.62, ny + .06 * o, .40], h=.0072, yum=1.4, duz=6); v, f = K.en_buyuk(v, f)
HY = yaka_y(v); v, f = K.kes(v, f, HY - v[:, 1])            # V yaka, omuz açık
def etek_ucu(p): a_ = np.arctan2(p[:, 0] - .012 * S, p[:, 2] - cz); return YB(.262) + (YB(.345) - YB(.262)) * ss(.0, 1.7, np.abs(a_)) + .012 * S * ss(1.7, 2.8, np.abs(a_))
v, f = K.kes(v, f, v[:, 1] - etek_ucu(v))
for sd, y_ in Y.YON.items(): t, d = T.kol_t(v, sd); v, f = K.kes(v, f, np.where((v[:, 0] * y_ > .200 * S) & (d < .150 * o), (BIL - t) * .2, .05))
v, f = K.en_buyuk(v, f); v = K.kenar_duz(v, f, sig=.005)
n = K.normaller(v, f); x, y, z = v.T; an = np.arctan2(x, z - cz); kolda = ss(.30, .70, kolW_al(v)); kt_ = kol_tmax(v); ka = np.zeros(len(v))
for sd, y_ in Y.YON.items(): t, r = kol_eks(v, sd); e_ = nrm((j[sd + "Hand"] - j[sd + "LowerArm"])[None])[0]; u_ = nrm(np.cross(e_, ON)[None])[0]; m_ = x * y_ > 0; ka[m_] = np.arctan2(r @ u_, r @ np.cross(e_, u_))[m_]
govde_k = .0055 * o * ss(kalca, et, y) * np.sin(an * 6 + 1.2 * np.sin(an * 3 + .5)) + .0016 * o * np.exp(-((y - YM(1.10)) / (.04 * o)) ** 2) * ss(.8, 1.4, np.abs(an)) * np.sin(y / o * 110 + 2 * an)
kol_k = .0020 * o * np.exp(-((kt_ - 1.0) / .16) ** 2) * np.sin(kt_ * 42 + 1.6 * np.sin(ka)) + .0085 * o * ss(1.62, 1.86, kt_) ** 1.4 * np.sin(ka * 8 + .8 * np.sin(ka * 3)) + .0012 * o * ss(.15, .4, kt_) * ss(.75, .6, kt_) * np.sin(kt_ * 30 + ka * 2)
v = K.duzle(v + n * (govde_k * (1 - kolda) + kol_k * kolda)[:, None], f, 5)
W0 = K.agirlik(v, f, T.Y, T.W, 30); y = v[:, 1]
MK = [kalca, (j["Spine"][1] + gy) / 2, (gy + uc) / 2, (uc + ny) / 2]; Hg = np.zeros_like(W0)
for i_, q_ in enumerate(("Hips", "Spine", "Chest", "UpperChest")): Hg[:, bi(q_)] = np.interp(y, MK, np.eye(4)[i_])
km = (.85 * ss(uc + .06, uc - .03, y) * ss(kalca - .02 * o, kalca + .07 * o, y) * ss(.150 * o, .105 * o, np.abs(v[:, 0])) * (1 - kolda))[:, None]; W0 = W0 * (1 - km) + Hg * km
km = (ss(kalca - .01 * o, kalca - .08 * o, y) * (1 - kolda))[:, None]; W0 = W0 * (1 - km) + etek_W(v, W0, (-.230, -.090)) * km
for sd, y_ in Y.YON.items():
    t, d = T.kol_t(v, sd); b_ = kolda * ss(.12, .36, t) * (v[:, 0] * y_ > .04); m = b_ > 1e-3
    if not m.any(): continue
    Hk = np.zeros((m.sum(), W0.shape[1])); wq = ss(.62, 1.38, t[m]); Hk[:, bi(sd + "UpperArm")] = 1 - wq; Hk[:, bi(sd + "LowerArm")] = wq; W0[m] = W0[m] * (1 - b_[m, None]) + Hk * b_[m, None]
Yk_ = K.Yuzey(v.copy(), f); kv0, kW0 = v.copy(), W0.copy()                                                                                       # açılmadan önceki kumaş (kemer buna oturur)
s_ = np.where(v[:, 1] > bel - .004, .05, np.maximum(np.maximum(v[:, 0] - xf(v[:, 1]), cz - .012 - v[:, 2]), v[:, 1] - bel + .004)); s_ = np.where(kolda > .5, .05, s_); v, f, W0 = K.kes(v, f, s_, W0); v, f, W0 = K.en_buyuk(v, f, W0); v = K.kenar_duz(v, f, sig=.004)
kv, kW, kf = v.copy(), W0, f; Yc = K.Yuzey(v, f); V2, F2, src, ast = K.kenarla(v, f, .0036, .012); tek("palto", V2, F2, np.where((ast > .6)[:, None], LAC * .8, boya(v, f, MAV, .85, .025, yum=12)[src]), W0[src])
T.sade({"palto": 11000}); SC = [q_ for q_ in T.parca if q_["ad"] == "palto"][-1]; HED["palto"] = 10 ** 7
sv, sf = SC["v"], SC["f"]; ns = K.normaller(sv, sf); kd = kolW_al(sv); m_ = ((sv[:, 1] < bel - .01) & (kd < .5))[sf].all(1) | ((kd > .5) & (kol_tmax(sv) > 1.60))[sf].all(1); u_, F = np.unique(sf[m_], return_inverse=True)            # lacivert astar: eteğin ve kol ağzının içi
tek("palto", sv[u_] - ns[u_] * .0030, F.reshape(-1, 3)[:, ::-1], boya(sv[u_], F.reshape(-1, 3), LAC, .4, .01, yum=4), SC["W"][u_]); print("elbise", len(kv), "sade", len(sf), "astar", int(m_.sum()))
def on_at(x, y):
    O = np.c_[x, y, np.full(len(x), .6)]; t_ = Yc.isin(O, np.tile(-ON, (len(x), 1)), .9)[0]; ok = np.isfinite(t_); return (O - ON * np.where(ok, t_, 0)[:, None])[ok & (O[:, 2] - np.where(ok, t_, 9) > cz - .05)]
QX = np.array([0, 0, 0, -.030, -.066, -.095, -.117, -.131, -.138]) * S * (1 if g == "m" else .93); QY = YM(1.0) + S * np.array([.281, .235, .190, .170, .148, .128, .108, .088, .066]); uq = np.r_[0, np.cumsum(np.hypot(np.diff(QX), np.diff(QY)))]; uu = np.linspace(0, uq[-1], 160)
Pz = on_at(np.interp(uu, uq, QX), np.interp(uu, uq, QY)); vv, ff, _ = Y.serit(Yc, Pz, .0062 * S, .0024, yuk=.0006, yum=1.6, adim=.0035); tek("biye", vv, ff, BYZ, kopya(vv, kv, kW)); HED["biye"] = 5000


# ================================================================ 4) KREM KEMER + beyaz toka
def kem(p, k): return alan(p) - k * o
v, f = K.sdf_ag(lambda p: kem(p, .0040), [-.24, bel - .05, -.22], [.24, bel + .05, .22], h=.0048, yum=1.6, duz=7); v, f = K.kes(v, f, v[:, 1] - bel + .0180 * S); v, f = K.kes(v, f, bel + .0180 * S - v[:, 1]); v, f = K.kes(v, f, .172 * S - np.abs(v[:, 0])); v, f = K.en_buyuk(v, f); v = K.kenar_duz(v, f)
cW = kopya(v, kv0, kW0); Hk = np.zeros_like(cW); Hk[:, bi("Hips")] = .55; Hk[:, bi("Spine")] = .45; cW = cW * .4 + Hk * .6; V2, F2, src, ast = K.kenarla(v, f, .0036, .007, adim=3); tek("kemer", V2, F2, np.where((ast > .02)[:, None], KRM * .45, boya(v, f, KRM, .5, .03, yum=5)[src]), cW[src]); HED["kemer"] = 2200; Yk = K.Yuzey(v, f)
q, nq = At.at(Yk, np.array([[0, bel, .35]]), ON, .5); Zt = nrm(nq[:1])[0]; Yt_ = nrm((UP - Zt * (UP @ Zt))[None])[0]; Xt = np.cross(Yt_, Zt); Wt = kopya(q[:1], v, cW); R_ = lambda vv: np.repeat(Wt, len(vv), 0); q0 = q[0]
vv, ff = Y.kutu(q0 + Zt * .0020, Xt, Yt_, Zt, .0290 * S, .0205 * S, .0040, .0030); tek("toka", vv, ff, np.array([.13, .12, .18]), R_(vv))
for sx in (-1, 1): vv, ff = Y.kutu(q0 + Zt * .0048 + Xt * sx * .0130 * S, Xt, Yt_, Zt, .0120 * S, .0180 * S, .0032, .0024); tek("toka", vv, ff, BYZ * np.array([.94, .94, 1]), R_(vv))
vv, ff = Y.kutu(q0 + Zt * .0074, Xt, Yt_, Zt, .0048 * S, .0095 * S, .0018, .0012); tek("toka", vv, ff, BYZ * .62, R_(vv)); HED["toka"] = 1200


# ================================================================ 5) LİLA UZUN ÇİZME: ayak bileğinden dizin altına; iç yanda mor şerit, ağızda kıvrık bant
v, f = K.sdf_ag(lambda p: T.Y.isaretli(p, 8)[0] - (.0068 + .0030 * ss(YB(.44), YB(.52), p[:, 1])) * o, [-.30, .06, -.22], [.30, YB(.55), .22], h=.0056, yum=1.3, duz=6); cu = YB(.512); v, f = K.kes(v, f, v[:, 1] - ay - .012); v, f = K.kes(v, f, cu - v[:, 1]); v, f = K.en_buyuk(v, f, en_az=.4); v = K.kenar_duz(v, f)
bW = K.agirlik(v, f, T.Y, T.W, 12); V2, F2, src, ast = K.kenarla(v, f, .0036, .012, adim=4); tek("cizme", V2, F2, np.where((ast > .6)[:, None], MOR * .6, boya(v, f, LIL, .8, .03, yum=8)[src]), bW[src]); HED["cizme"] = 4200
ba = np.sign(v[:, 0]); lx = v[:, 0] - ba * np.interp(v[:, 1], [ay, diz], [abs(j["LeftFoot"][0]), abs(j["LeftLowerLeg"][0])]); lz = v[:, 2] - np.interp(v[:, 1], [ay, diz], [j["LeftFoot"][2], j["LeftLowerLeg"][2]]); an = np.arctan2(-lx * ba, lz)              # + iç yan
bant_kes(v, f, bW, np.minimum(.010 * S - np.abs(an - 1.05) * .045, cu - .030 * S - v[:, 1]), MOR, "cizmes", .0010); bant_kes(v, f, bW, .0011 * S - np.abs(an + 1.45) * .045, MOR, "cizmes", .0008)
bant_kes(v, f, bW, v[:, 1] - (cu - .020 * S), LIL * 1.12, "cizmes", .0022); bant_kes(v, f, bW, .0010 - np.abs(v[:, 1] - (cu - .021 * S)), MOR * .8, "cizmes", .0024); HED["cizmes"] = 3000


# ================================================================ 13) TEN: açık omuzlar + boyun + bilekler
tv, tf, tW_ = [], [], []; t, _ = T.kol_t(T.v, "Left"); tR, _ = T.kol_t(T.v, "Right"); kt_ = np.where(T.v[:, 0] > 0, t, tR); kolv = T.kolW > .3
for s_ in (np.where((T.v[:, 0] > .05) & kolv, np.minimum(t - 1.74, 1.99 - t), -1), np.where((T.v[:, 0] < -.05) & kolv, np.minimum(tR - 1.74, 1.99 - tR), -1), np.where(T.W[:, bi("Head")] < .5, np.minimum(np.minimum(T.v[:, 1] - yaka_y(T.v) + .034 * S, (ny + .090 * o) - T.v[:, 1]), np.where(np.abs(T.v[:, 0]) > .10, (.55 - kt_) * .2, .05)), -1)):
    q, fq, Wq, nq = K.kes(T.v, T.f, s_, T.W, T.n); q, fq, Wq, nq = K.en_buyuk(q, fq, Wq, nq); tv.append(q + nrm(nq) * .0006); tf.append(fq + sum(len(x_) for x_ in tv[:-1])); tW_.append(Wq)
tv, tf, tW_ = np.concatenate(tv), np.concatenate(tf), np.concatenate(tW_); tek("ten", tv, tf, np.tile(TEN, (len(tv), 1)), tW_)


def say_yaz(ad):
    ag = {}
    for p in T.parca:
        if not np.isfinite(p["v"]).all(): print("SONLU DEĞİL", p["ad"], int((~np.isfinite(p["v"])).any(1).sum()))
        ag[p["ad"]] = ag.get(p["ad"], 0) + len(p["f"])
    print(ad, "üçgen", sum(ag.values()), sorted(ag.items(), key=lambda q: -q[1])[:24]); T.sade(HED)
    os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); T.yaz(ad + "_" + g, "ozgun"); print("YAZILDI", ad, g)
say_yaz("ss_su_elbise")
print("BITTI ss_su_elbise", g)
