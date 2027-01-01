"""ss_yeni_nesil: Shinsedai Jōnin (yalnız erkek) - referanstan sıfırdan (2026-12-28). Kaynak: refs/outfits_ss/all/konohamaru_outfit/Konohamaru_1.jpg
  - lacivert bol gömlek, önkolda katlı kol; sol kolda koyu kırmızı bant
  - yakasız açık yeşil yelek: ortada fermuar, kalçaya inen yuvarlak etek, etek üstünde geniş açık kemer, omza yatık iki yuvarlak kapak
  - boyunda kalın mavi sargı, sağ yanda iki sivri uçlu düğüm
  - bol lacivert pantolon, baldırda toplanır; siyah yüksek burnu açık bot (yn1_bitir.py)
python y_ss_yeni_nesil_j2.py m"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, kit as K, yeni as Y, takim as TK
from kit import ss, nrm
from scipy.ndimage import gaussian_filter1d as g1
g = sys.argv[1] if len(sys.argv) > 1 else "m"; T = Y.Terzi("ss_yeni_nesil", g); o = T.o; j = T.j; bi = T.P.ad.index
UP, ON = np.array([0, 1.0, 0]), np.array([0, 0, 1.0])
LAC = np.array([.095, .115, .220]); YES = np.array([.355, .490, .330]); KEM = np.array([.470, .600, .430]); KEN = np.array([.225, .330, .215])
KIR = np.array([.400, .070, .085]); MAVI = np.array([.110, .420, .760]); TEN = np.array([.82, .70, .54]); MT = np.array([.55, .58, .62])
boya = lambda v, f, c, cu=.8, le=.025, yum=8: TK.boya(v, f, c, cukur=cu, leke=le, olcek=.16, yum=yum, e0=.0016)[:, :3]
kalca, gy, uc, ny = j["Hips"][1], j["Chest"][1], j["UpperChest"][1], j["Neck"][1]; zn = j["Neck"][2]; diz = j["LeftLowerLeg"][1]; ay = j["LeftFoot"][1]
cz = (j["Hips"][2] + zn) / 2; ax = abs(j["LeftUpperArm"][0]); S = o / 1.1109
bel = kalca + .060 * o; pa = ay + .26 * (diz - ay); etek = kalca - .035 * o
HED = {}
def tek(ad, v, f, c, W): return T.ekle(ad, v, f, c, W, None)
def kopya(vv, kv, kW): return Y.agirlik_kop(T, vv, kv, kW)
def kol_tmax(p): return np.maximum(T.kol_t(p, "Left")[0] * (p[:, 0] > 0), T.kol_t(p, "Right")[0] * (p[:, 0] < 0))
def govde(p, pay):
    d, fi, w = T.Y.isaretli(p, 8); return d - pay, d, T.Y.al(T.kolW, fi, w)
def firca(Yz, P, w, kal=.0006):
    q, fi, w_, _ = Yz.yakin(P); N = nrm(Yz.al(Yz.n, fi, w_)); Bn = nrm(np.cross(N, nrm(np.gradient(q, axis=0))))
    prof = np.stack([np.stack([np.full_like(w, -.0006), -w], 1), np.stack([np.full_like(w, kal), -w], 1), np.stack([np.full_like(w, kal), w], 1), np.stack([np.full_like(w, -.0006), w], 1)], 1)
    return Y.supur(q + N * .0004, N, Bn, prof)[:2]
def kenar_cizgi(ad, v, f, W, renk, r=.0028):
    """parçanın açık kenarları boyunca biye"""
    Yz = K.Yuzey(v, f)
    for L in K.donguler(f):
        if len(L) < 20: continue
        P = Y.yumusat(v[L], 1.5, True); P = np.r_[P, P[:2]]; vv, ff = firca(Yz, P, np.full(len(P), r * S), .0016); tek(ad, vv, ff, np.tile(renk, (len(vv), 1)), kopya(vv, v, W))
def kes_bant(ad, vc, fc, Wc, s, renk, pay, kalin=.0022):
    """yeleğin kendi yüzeyinden kesilmiş kabarık parça (s > 0 kalır)"""
    n = K.normaller(vc, fc); m = (s > -.05)[fc].any(1); u, F = np.unique(fc[m], return_inverse=True)
    vv, ff, ww = K.kes(vc[u] + n[u] * pay, F.reshape(-1, 3), s[u], Wc[u]); k, F = np.unique(ff, return_inverse=True); vv, ww, ff = vv[k], ww[k], F.reshape(-1, 3); vv = K.kenar_duz(vv, ff, sig=.004)
    V2, F2, src, ast = K.kenarla(vv, ff, kalin, .006, adim=3); tek(ad, V2, F2, boya(vv, ff, renk, .4, .012, 5)[src], ww[src]); return vv, ff, ww


# ---- pantolon: bol, baldırda toplanır
kb = T.govde_boru(j["LeftUpperLeg"][1] - .01, bel + .02, lambda y, A: .0095 * o, sark=.06)
def alan_p(p):
    d, fi, w = T.Y.isaretli(p, 8); y = p[:, 1]
    pay = .011 + .022 * ss(kalca - .10 * o, diz, y) - .022 * ss(pa + .075 * o, pa, y)
    return Y.smin(d - pay * o, T.boru_uzak(p, kb), .010)
v, f = K.sdf_ag(alan_p, [-.32, pa - .04, -.25], [.32, bel + .03, .25], h=.0072, yum=1.3, duz=5); v, f = K.kes(v, f, bel - v[:, 1]); v, f = K.kes(v, f, v[:, 1] - pa); v, f = K.en_buyuk(v, f); v = K.kenar_duz(v, f)
n = K.normaller(v, f); x, y, z = v.T; an = np.arctan2(np.abs(x) - abs(j["LeftLowerLeg"][0]), z - j["LeftLowerLeg"][2])
h = .0055 * np.exp(-((y - pa - .085 * o) / (.045 * o)) ** 2) * np.sin((y - pa) / o * 120 + 1.5 * np.sin(an * 3))
h += .0030 * np.exp(-((y - diz) / .06) ** 2) * np.sin((y - diz) * 75 + an * 1.7)
v = K.duzle(v + n * (h * o)[:, None], f, 1); Wp = K.agirlik(v, f, T.Y, T.W, 16); pv, pf, pW = v.copy(), f, Wp
V2, F2, src, ast = K.kenarla(v, f, .0030, .010, adim=3); tek("pant", V2, F2, boya(v, f, LAC)[src], Wp[src]); HED["pant"] = 6000
Yp = K.Yuzey(pv, pf)
for sd in ("Left", "Right"):                                                                       # paça bağı
    a, b = j[sd + "Foot"], j[sd + "LowerLeg"]; e = nrm((b - a)[None])[0]; c0 = a + (b - a) * (pa + .020 * o - a[1]) / (b[1] - a[1])
    vv, ff, _, _, _ = Y.halka(T, Yp, c0, e, .026 * S, .0035, yuk=.0016, na=64, ic=.002); tek("bag", vv, ff, boya(vv, ff, LAC * .65, .4, .01, 3), kopya(vv, pv, pW))

# ---- gömlek: bol kollu, önkolda katlanır
B = T.govde_boru(kalca - .02 * o, ny - .02 * o, lambda y, A: .009 * o, sark=.05)
def kol_eks(p, sd):
    a, b, c = j[sd + "UpperArm"], j[sd + "LowerArm"], j[sd + "Hand"]; O = []
    for u, w in ((a, b), (b, c)): d = w - u; t = ((p - u) @ d) / (d @ d); O.append((t, p - u - np.clip(t, 0, 1)[:, None] * d))
    m = np.linalg.norm(O[0][1], axis=1) <= np.linalg.norm(O[1][1], axis=1)
    return np.where(m, np.minimum(O[0][0], 1), 1 + np.maximum(O[1][0], 0)), np.where(m[:, None], O[0][1], O[1][1])
def alan_g(p):
    kab, d, kw = govde(p, .0075 * o); kab = np.where((kw > .5) & (kol_tmax(p) > 1.5), .03, kab); gv = Y.smin(kab, T.boru_uzak(p, B), .012)
    kol = np.full(len(p), 9.0)
    for sd, y_ in Y.YON.items():
        t, r = kol_eks(p, sd); rr = np.interp(t, [0, .4, 1, 1.45], [.043, .043, .040, .036]) * o
        kol = np.minimum(kol, np.where((p[:, 0] * y_ > .04) & (t > .05) & (t < 1.6), np.linalg.norm(r, axis=1) - rr, 9.0))
    return Y.smin(np.where(d > .09 * o, np.maximum(gv, .02), gv), kol, .030)
v, f = K.sdf_ag(alan_g, [-.75, kalca - .06, -.32], [.75, ny + .05 * o, .32], h=.0072, yum=1.4, duz=5)
v, f = K.kes(v, f, v[:, 1] - kalca); v, f = K.kes(v, f, np.where(v[:, 1] > uc, np.hypot(v[:, 0] / (.070 * o), (v[:, 2] - zn) / (.064 * o)) - 1, 1.0) * .08)
for sd, y_ in Y.YON.items():
    t, d = T.kol_t(v, sd); v, f = K.kes(v, f, np.where((v[:, 0] * y_ > .20 * S) & (d < .18 * o), (1.45 - t) * .2, .05))
v, f = K.en_buyuk(v, f); v = K.kenar_duz(v, f, sig=.005); n = K.normaller(v, f); kt = kol_tmax(v); ka = np.arctan2(v[:, 2], np.abs(v[:, 0]) - .3)
h = .0028 * o * ss(.35, .7, kt) * np.sin(kt * 22 + 1.7 * np.sin(ka * 2 + .5))
v = K.duzle(v + n * h[:, None], f, 2); W = K.agirlik(v, f, T.Y, T.W, 26); gv_, gf_, gW = v.copy(), f, W
V2, F2, src, ast = K.kenarla(v, f, .0032, .010); tek("gomlek", V2, F2, boya(v, f, LAC * 1.08)[src], W[src]); HED["gomlek"] = 9000
def kol_halka(ad, sd, t, en, kal, renk, yuk):
    a, b, c = j[sd + "UpperArm"], j[sd + "LowerArm"], j[sd + "Hand"]
    u, w, q = (a, b, t) if t <= 1 else (b, c, t - 1); c0 = u + (w - u) * q; e = nrm((w - u)[None])[0]
    Yg = K.Yuzey(gv_, gf_); X = nrm(np.cross(e, ON)[None])[0]; Z = np.cross(X, e); A = np.linspace(0, 2 * np.pi, 56, endpoint=False); dr = np.outer(np.cos(A), X) + np.outer(np.sin(A), Z)
    t_ = Yg.isin(np.tile(c0, (56, 1)), dr, .09 * o)[0]; ok = np.isfinite(t_); R = g1(np.interp(np.arange(56), np.flatnonzero(ok), t_[ok], period=56), 2.0, mode="wrap")
    P = c0 + dr * (R + yuk * o)[:, None]; vv, ff, _ = Y.supur(P, dr, np.tile(e, (56, 1)), Y.yuvar(kal * o, en * o, kal * .45 * o) - [kal * o * .5, en * o * .5], True)
    tek(ad, vv, ff, boya(vv, ff, renk, .5, .02, 3), kopya(vv, gv_, gW))
for sd in ("Left", "Right"): kol_halka("katli", sd, 1.42, .048, .0090, LAC * 1.30, .002)           # katlanmış kol
kol_halka("kolbant", "Left", .52, .052, .0050, KIR, .003)                                           # sol kolda kırmızı bant

# ---- yelek: kolsuz, yakasız, kalçaya inen yuvarlak etek
BY = T.govde_boru(etek - .04, ny - .02 * o, lambda y, A: (.027 + .004 * ss(gy, etek, y)) * o, sark=.04)
def alan_y(p):
    kab, d, kw = govde(p, .022 * o); kab = np.where(kw > .55, .04, kab); gv = Y.smin(kab, T.boru_uzak(p, BY), .014)
    return np.where(d > .11 * o, np.maximum(gv, .02), gv)
v, f = K.sdf_ag(alan_y, [-.34, etek - .06, -.30], [.34, ny + .05 * o, .30], h=.0068, yum=1.8, duz=8)
v, f = K.kes(v, f, np.where(v[:, 1] > uc - .03 * o, np.hypot(v[:, 0] / (.082 * o), (v[:, 2] - zn) / (.075 * o)) - 1, 1.0) * .08)           # boyun
X0 = np.interp(v[:, 1], [uc - .12 * o, uc - .02 * o, ny], [ax + .060 * o, ax - .004 * o, ax + .006 * o]); v, f = K.kes(v, f, X0 - np.abs(v[:, 0]))   # kol oyuntusu
v, f = K.kes(v, f, v[:, 1] - etek - .050 * o * np.clip(np.abs(v[:, 0]) / (.15 * o), 0, 1) ** 4)              # yuvarlak etek
v, f = K.en_buyuk(v, f); v = K.kenar_duz(v, f, sig=.006)
W = K.agirlik(v, f, T.Y, T.W, 30); y = v[:, 1]; Hg = np.zeros_like(W); MK = [kalca, (j["Spine"][1] + gy) / 2, (gy + uc) / 2, (uc + ny) / 2]
for i_, q_ in enumerate(("Hips", "Spine", "Chest", "UpperChest")): Hg[:, bi(q_)] = np.interp(y, MK, np.eye(4)[i_])
km = (.96 * ss(.175 * o, .11 * o, np.abs(v[:, 0])))[:, None]; W = W * (1 - km) + Hg * km
yv, yf, yW = v.copy(), f, W
V2, F2, src, ast = K.kenarla(v, f, .0045, .012); tek("yelek", V2, F2, np.where((ast > .6)[:, None], KEN, boya(v, f, YES, .9, .045, 10)[src]), W[src]); HED["yelek"] = 9000
kenar_cizgi("biye", yv, yf, yW, KEN)
x, y, z = yv.T
kes_bant("kemer", yv, yf, yW, np.minimum(y - (kalca + .040 * o), (kalca + .098 * o) - y), KEM, .0050)          # geniş kemer
for yy in (kalca + .048 * o, kalca + .090 * o):
    A = np.linspace(-np.pi, np.pi, 150); O = np.tile([0, yy, cz], (150, 1)); dr = np.stack([np.sin(A), 0 * A, np.cos(A)], 1); Yk = K.Yuzey(yv + K.normaller(yv, yf) * .0075, yf)
    t_ = Yk.isin(O, dr, .5)[0]; ok = np.isfinite(t_); P = O[ok] + dr[ok] * t_[ok][:, None]; vv, ff = firca(Yk, P, np.full(len(P), .0012 * S)); tek("biye", vv, ff, np.tile(KEN * 1.1, (len(vv), 1)), kopya(vv, yv, yW))
Yc = K.Yuzey(yv, yf)
for dx, en, renk in ((0.0, .0045, KEN), (-.0085, .0012, KEN), (.0085, .0012, KEN)):                  # fermuar ve iki dikişi
    yy = np.linspace(etek + .006, ny, 130); O = np.c_[np.full(130, dx * S), yy, np.full(130, .6)]; t_ = Yc.isin(O, np.tile(-ON, (130, 1)), .8)[0]; ok = np.isfinite(t_) & (.6 - np.nan_to_num(t_, posinf=9) > cz)
    P = O[ok] - ON * t_[ok][:, None]
    for bol_ in (P[P[:, 1] < kalca + .040 * o], P[P[:, 1] > kalca + .098 * o]):
        if len(bol_) > 8: vv, ff = firca(Yc, Y.yumusat(bol_, 1.5), np.full(len(bol_), en * S), .0012); tek("biye", vv, ff, np.tile(renk, (len(vv), 1)), kopya(vv, yv, yW))
for s_ in (1, -1):                                                                                  # omuz kapakları
    ux = (x * s_ - (ax - .040 * o)) / (.046 * o); uy = (y - (uc + .086 * o)) / (.040 * o)
    sk = np.where((x * s_ > 0) & (y > uc - .03 * o), 1 - (np.abs(ux) ** 3 + np.abs(uy) ** 3), -1.0)
    vv, ff, ww = kes_bant("omuz", yv, yf, yW, sk * .03, YES * 1.10, .0085, .0035); kenar_cizgi("biye", vv, ff, ww, KEN, .0022)

# ---- boyunda kalın sargı + sağ yanda iki uçlu düğüm
NA = 120; th = np.linspace(-np.pi, np.pi, NA, endpoint=False); rd = np.stack([np.sin(th), 0 * th, np.cos(th)], 1); on_ = (1 + np.cos(th)) / 2
t_ = T.Y.isin(np.tile([0, ny + .030 * o, zn], (NA, 1)), rd, .14)[0]; ok = np.isfinite(t_); rb = np.minimum(g1(np.interp(np.arange(NA), np.flatnonzero(ok), t_[ok], period=NA), 4, mode="wrap"), .075 * S)
def atki_W(P):
    w = np.zeros((len(P), yW.shape[1])); w[:, bi("Neck")] = .40; w[:, bi("UpperChest")] = .60; return w
def tur(y0, dis, a_, b_, faz):
    fi = np.linspace(0, 2 * np.pi, 20, endpoint=False)
    M = rd * (rb + dis * S)[:, None] + [0, 0, zn] + UP * (y0 - .022 * o * on_ + .004 * o * np.sin(th * 2 + faz))[:, None]
    olk = 1 - .22 * np.exp(-((((fi[None] - .2 - .6 * np.sin(th[:, None] + faz)) + np.pi) % (2 * np.pi) - np.pi) / .22) ** 2)
    G = M[:, None] + rd[:, None] * (np.cos(fi)[None] * a_ * S * olk)[..., None] + UP * (np.sin(fi)[None] * b_ * S * olk)[..., None]
    m = 20; i, k = (q.ravel() for q in np.meshgrid(np.arange(NA), np.arange(m), indexing="ij")); Q = lambda a, b: (a % NA) * m + b % m
    F = np.r_[np.c_[Q(i, k), Q(i + 1, k), Q(i + 1, k + 1)], np.c_[Q(i, k), Q(i + 1, k + 1), Q(i, k + 1)]]; V = G.reshape(-1, 3)
    if np.einsum("ij,ij->i", K.normaller(V, F), V - np.repeat(M, m, 0)).mean() < 0: F = F[:, ::-1]
    tek("atki", V, F, boya(V, F, MAVI, 1.3, .03, 4), atki_W(V))
tur(ny + .004 * o, .036, .038, .040, 0.6); tur(ny + .050 * o, .018, .028, .033, 2.4)
ks = int(np.argmin(np.abs(th + 1.25))); kok = rd[ks] * (rb[ks] + .050 * S) + [0, ny + .020 * o, zn]
def levha_uc(yon_, boy_, gen):
    d = nrm(np.array([yon_], float))[0]; u = np.linspace(0, 1, 14)[:, None]; en = nrm(np.cross(d, ON)[None])[0]
    M = kok + d * u * boy_ * o + UP * (.010 * o * np.sin(np.pi * u)); w = gen * o * np.sin(np.pi * np.clip(u * .80 + .16, 0, 1)) * (1 - u ** 5 * .94)
    G = np.stack([M + en * w * q + ON * .004 * o * (1 - q * q) for q in (-1, -.4, .4, 1)], 1); vv, ff = Y.levha(G, .0050); tek("atki", vv, ff, boya(vv, ff, MAVI, .8, .03, 3), atki_W(vv))
levha_uc((-1.0, .38, .10), .125, .024); levha_uc((-.92, -.30, .22), .100, .020)
fi = np.linspace(0, 2 * np.pi, 18)
vv, ff, _ = Y.supur(kok + np.outer(np.cos(fi) * .016 * o, UP) + np.outer(np.sin(fi) * .016 * o, ON), np.outer(np.cos(fi), UP) + np.outer(np.sin(fi), ON), np.tile([1.0, 0, 0], (18, 1)), Y.yuvar(.012 * o, .022 * o, .005 * o) - [.006 * o, .011 * o], True)
tek("atki", vv, ff, boya(vv, ff, MAVI * .9, .8, .02, 3), atki_W(vv))

# ---- ten: boyun, önkol, baldır
tL, tR = T.kol_t(T.v, "Left")[0], T.kol_t(T.v, "Right")[0]; kol_, bas_ = T.kolW > .3, T.W[:, bi("Head")] < .5
for s_, az in ((np.where((T.v[:, 0] > .05) & kol_, np.minimum(tL - 1.30, 2.07 - tL), -1), .01), (np.where((T.v[:, 0] < -.05) & kol_, np.minimum(tR - 1.30, 2.07 - tR), -1), .01), (np.where((T.kolW < .1) & bas_ & (np.abs(T.v[:, 0]) < .115 * o), np.minimum(T.v[:, 1] - (ny - .04 * o), (ny + .090 * o) - T.v[:, 1]), -1), 1), (np.where(T.kolW < .1, np.minimum(T.v[:, 1] - (ay + .05 * o), pa + .04 * o - T.v[:, 1]), -1), .3)):
    q, fq, Wq, nq = K.kes(T.v, T.f, s_, T.W, T.n); q, fq, Wq, nq = K.en_buyuk(q, fq, Wq, nq, en_az=az); tek("ten", q + nrm(nq) * .0006, fq, np.tile(TEN, (len(q), 1)), Wq)

T.sade(HED); os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); T.yaz("ss_yeni_nesil_" + g, "ozgun"); print("BITTI ss_yeni_nesil", g)
