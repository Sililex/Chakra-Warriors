"""o5_yalin.py <set> <m|f> : oyundaki takımın KENDİ ağı; yalnız sırt kamburu, çokgen yumuşatma ve kemik bağlaması düzelir. Kesme / yeniden kurma yok."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, kit as K
from iyi import Is
from kit import ss
from scipy.ndimage import gaussian_filter1d
from scipy.spatial import cKDTree
from atolye import At
AYAR = {"set_chunin": dict(govde=0, sirt=([0], (1, 9, 10, 11), (41, 42), (2, 3, 4, 12)), alt=(23, 24), bagli=(5, 33, 34, 43, 13, 20), ic=(2, 23, 24), yaka=1, kapak=(10, 11), kese=(41, 42), etek=5, bacak=(3, 4, 12), on=(33, 34, 43), grup=((27, 28, 29, 37, 67, 68, 69, 70), (30, 31, 32, 38, 71, 72, 73, 74)))}
sid, g = sys.argv[1:3]; C = AYAR[sid]; S = Is(sid, g, 1); h = S.h; S.sirt(*C["sirt"]); A = At(S); G = C["govde"]; hy = S.b("Hips")[1]
for i in C["bacak"]: A.indir(i, lambda v: .010, lambda v: ss(hy - .10, hy - .02, v[:, 1]))          # pantolon beli deriye yaklaşır, öne eğilince yelekten taşmaz
sim = lambda i: A.sim(h[i]["v"], h[i]["W"])
# ---- bel bandı tabak gibi açılmasın: bant + yeleğin alt ucu + fermuar birlikte gövdeye yaklaşır (bacağa değmeden)
E = C["etek"]; X = {i: sim(i) for i in (G, E) + C["bacak"] + C["on"]}; aci = lambda v: np.arctan2(v[:, 0], v[:, 2]); yar = lambda v: np.hypot(v[:, 0], v[:, 2]); nb = 48; kut = np.linspace(-np.pi, np.pi, nb + 1); or_ = (kut[1:] + kut[:-1]) / 2; b0, b1 = X[E][:, 1].min(), X[E][:, 1].max()
def cevre(v, f_): k = np.clip(np.digitize(aci(v), kut) - 1, 0, nb - 1); r = np.array([f_(yar(v)[k == j]) if (k == j).any() else np.nan for j in range(nb)]); m = np.isnan(r); r[m] = np.interp(np.flatnonzero(m), np.flatnonzero(~m), r[~m]); return r
bac = np.concatenate([X[i][(X[i][:, 1] > b0 - .02) & (X[i][:, 1] < b1 + .02)] for i in C["bacak"]]); ust = X[G][(X[G][:, 1] > b1 + .05) & (X[G][:, 1] < b1 + .09)]; dis = cevre(X[E], np.max); hed = np.maximum(cevre(ust, np.max) + .016, cevre(bac, np.max) + .030); yic = cevre(X[G][(X[G][:, 1] > b0 - .01) & (X[G][:, 1] < b1 + .05)], np.min); kay = np.clip(np.minimum(dis - hed, yic - cevre(bac, np.max) - .012), 0, .014); kay = np.minimum(gaussian_filter1d(kay, 2.5, mode="wrap"), gaussian_filter1d(np.minimum(np.minimum(kay, np.roll(kay, 1)), np.roll(kay, -1)), 1.5, mode="wrap")); print("BANT içeri mm", (kay * 1000).round(0)[::6])
for i in (G, E) + C["on"]:
    v = X[i]; r = yar(v); dr = np.interp(aci(v), or_, kay, period=2 * np.pi) * ss(b1 + .075, b1 + .005, v[:, 1]); v[:, [0, 2]] *= (1 - dr / np.maximum(r, .02))[:, None]; h[i]["v"] = A.dur(v, h[i]["W"])
F = C["on"][1]; v = sim(F); ty = np.linspace(v[:, 1].min(), v[:, 1].max(), 80); mx, mz = (np.array([f_(v[np.abs(v[:, 1] - a) < .010, k]) for a in ty]) for f_, k in ((np.median, 0), (np.max, 2))); hz = gaussian_filter1d(mz, 9, mode="nearest"); hz = hz + gaussian_filter1d(np.maximum(mz - hz, 0), 6, mode="nearest")          # fermuar yandan da tek akıcı çizgi
for i in (G,) + C["on"]:
    v = sim(i); m = ss(.045, .012, np.abs(v[:, 0])) * (v[:, 2] > .03) * ss(ty[0] - .02, ty[0], v[:, 1]) * ss(ty[-1] + .03, ty[-1], v[:, 1]) if i == G else 1.0
    v[:, 2] += np.interp(v[:, 1], ty, hz - mz) * m
    if i != G: v[:, 0] -= np.interp(v[:, 1], ty, gaussian_filter1d(mx, 2, mode="nearest"))
    h[i]["v"] = A.dur(v, h[i]["W"])
for i in C["ic"]: S.icine(i, K.Yuzey(h[G]["v"], h[G]["f"]), .010, lambda v: v[:, 1] > S.b("UpperChest")[1] - .02)          # yalnız göğüs üstü: belde yeleğin iç yüzü katı dışarı iterdi
kx = max(float(np.abs(sim(i)[:, 0]).max()) for i in C["kapak"]) - .022; v = sim(C["yaka"]); ax = np.abs(v[:, 0]); yx = np.where(ax > kx, kx + (ax - kx) * .12, ax); print("YAKA ucu %.3f -> %.3f" % (ax.max(), yx.max())); v[:, 0] = np.sign(v[:, 0]) * yx; h[C["yaka"]]["v"] = A.dur(v, h[C["yaka"]]["W"])
ky = float(np.percentile(np.concatenate([sim(i) for i in C["alt"]])[:, 1], 3)); x0 = sim(G); W0 = A.govde_agirligi(x0, h[G]["f"], h[G]["W"], ky); W0 = W0 / W0.sum(1, keepdims=True)
# ---- astar dış kumaşla aynı ağırlığı alır: iki kat ayrı bükülürse koşuda astar öne çıkıp siyah leke yapar
n0 = K.normaller(x0, h[G]["f"]); rd = x0 * [1, 0, 1]; rd = rd / (np.linalg.norm(rd, axis=1, keepdims=True) + 1e-9); ast = (n0 * rd).sum(1) < -.2; dt, k_ = cKDTree(x0[~ast]).query(x0[ast], k=6); a_ = 1 / (dt + .002); a_ /= a_.sum(1, keepdims=True); m_ = ss(ky + .02, ky - .04, x0[ast][:, 1])[:, None]; W0[ast] = W0[ast] * (1 - m_) + np.einsum("nk,nkj->nj", a_, W0[~ast][k_]) * m_; W0 = W0 / W0.sum(1, keepdims=True); print("ASTAR köşe", int(ast.sum()), "/", len(ast), "kalınlık mm %.1f" % (np.median(dt[:, 0]) * 1000))
Y0 = K.Yuzey(x0, h[G]["f"])
al0 = lambda q: (lambda r: Y0.al(W0, r[1], r[2]))(Y0.yakin(q)); yeni = {i: al0(sim(i)) for i in C["bagli"]}
for L_ in C["grup"]:
    q = {i: al0(sim(i)) for i in L_}; ort = np.concatenate([q[i] for i in L_]).mean(0); yeni.update({i: .3 * q[i] + .7 * ort for i in L_})
yeni[G] = W0
for i in C["bacak"]: v = sim(i); m = (.85 * ss(b0 - .035, b0 + .010, v[:, 1]))[:, None]; yeni[i] = h[i]["W"] * (1 - m) + al0(v) * m          # yeleğin altında kalan bel yelekle bükülür
for i in C["ic"]: uz = Y0.yakin(sim(i))[3]; m = (ss(.120, .070, uz) * ss(b0 - .03, b0 + .02, sim(i)[:, 1]))[:, None]; yeni[i] = h[i]["W"] * (1 - m) + al0(sim(i)) * m      # iç kat yelekle bükülür, koşuda dışarı çıkmaz
for i in (G, 10, 11, 23, 24): v = sim(i); k = np.argsort(-np.abs(v[:, 0]))[:3]; pass
for i, p in enumerate(h):                                                                       # omuz çevresinde dışa fırlayan sivri uç: hangi parça?
    v = sim(i); u = (np.abs(v[:, 0]) > .12) & (v[:, 1] > ky) & (v[:, 1] < ky + .12) & (p["c"][:, 1] > p["c"][:, 2] + .03)
    if u.sum(): print("UÇ", i, int(u.sum()), "x en çok %.3f" % np.abs(v[u, 0]).max())
for i, W in yeni.items(): h[i]["W"] = W / W.sum(1, keepdims=True)
for i in C["kese"]: h[i]["c"] = h[i]["c"] * 0 + np.array([.335, .335, .345]) * (h[i]["c"].mean(1, keepdims=True) / h[i]["c"].mean())          # oyunda görünen gri
for i, p in enumerate(h):
    hf = int(len(p["f"]) * .80) if len(p["v"]) >= 400 else None
    if hf: S.ince(i, 1, 1)                                                        # iri parçada köşeli çokgenler yumuşar, küçük süs olduğu gibi kalır
    S.duz("p%02d" % i, i, hf, leke=0, cukur=.4, koru=1)
S.ayak(); S.bitir()
