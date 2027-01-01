"""set_genin (oyunun ağı) → iyileştirilmiş hâli. Kadın ağında parça sırası farklı: iki ayrı numara tablosu."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, kit as K, parca as PR, ortak as O
from kit import ss, nrm
from iyi import Is
g = sys.argv[1]; S = Is("set_genin", g, 2); h = S.h; o = 1.0 if g == "m" else .9
N = dict(ceket=0, yaka=1, robe=2, ic=3, paca=(4, 5), kol=(6, 7), etek=8, biye=9, bel=10, man=(11, 14), pman=(12, 13), omuz=(15, 16), spi=(17, 22), sar=(18, 19, 20, 21), alts=(23, 25), alto=(24, 26), fa=27, fb=28, fu=31, kese=(29, 30), kup=(32, 33), cep=(34, 35), dug=36, agiz=None) if g == "m" else dict(ceket=0, yaka=3, robe=1, ic=2, paca=(4, 5), kol=(6, 7), etek=8, biye=9, bel=10, man=(12, 15), pman=(13, 14), omuz=(16, 17), spi=(18, 23), sar=(19, 20, 21, 22), alts=(24, 26), alto=(25, 27), fa=28, fb=29, fu=32, kese=(30, 31), kup=(33, 34), cep=(35, 36), dug=37, agiz=11)
def omuz_indir(i, sd):
    """kolun omuz başı deriden 4-5 cm fırlıyordu (balon omuz, kambur): gövde kumaşının hizasına iner, dirseğe doğru oyundaki bolluğuna döner"""
    p = h[i]; v = p["v"]; L_ = K.komsu(p["f"], len(v))
    for _ in range(3):
        q = S.kol_s(v, sd)[0]; d_, fi, w = S.Yb.isaretli(v, 8); n = nrm(S.Yb.al(S.bn, fi, w)); lim = .010 + .026 * ss(.05, .26, q); t = np.where(d_ > lim, (d_ - lim) * .85, 0) * ss(.34, .20, q)
        for _ in range(4): t = .5 * t + .5 * (L_ @ t); n = nrm(n + L_ @ n)
        v = v - n * t[:, None]
    p["v"] = K.duzle(v, p["f"], 3)
for i, sd in zip(N["kol"], ("Right", "Left")):
    p = S.ince(i, 1, 2); omuz_indir(i, sd); q, _, _, L, T = S.kol_s(p["v"], sd); pr = O.birikim([(0, .0), (.10, .06), (L - .04, .17), (L + .03, .17), (T - .10, .13), (T - .03, .22), (T, .05)]); S.sim_kol(i, sd, pr, .03, T - .035)
for i in N["paca"]:
    p = S.ince(i, 1, 2); y = p["v"][:, 1]; pr = O.birikim([(-1.05 * o, 0), (-.85 * o, .03), (-.62 * o, .10), (-.52 * o, .15), (-.44 * o, .12), (-.32 * o, .16), (-.25 * o, .20), (0, 0)]); r = p["v"].copy(); r[:, 1] -= pr(-y); S.sim_ek(i, np.maximum(ss(.90 * o, .94 * o, y), ss(.27 * o, .245 * o, y)), r)
S.sim("eski" not in sys.argv)
def indir(i, lim, ag, tur=4, oran=.9, yat=None):
    """kumaşı deriye lim(v) uzaklığına kadar indirir (yalnız fazlası), ag(v): nerede"""
    p = h[i]; v = p["v"]; L_ = K.komsu(p["f"], len(v))
    for _ in range(tur):
        d_, fi, w = S.Yb.isaretli(v, 8); n = nrm(S.Yb.al(S.bn, fi, w)); t = np.maximum(d_ - lim(v), 0) * oran * ag(v)
        for _ in range(6): t = .5 * t + .5 * (L_ @ t)
        for _ in range(6 if yat is None else 40): n = nrm(n + L_ @ n)
        if yat is not None: n = nrm(n * np.c_[1 - (1 - yat) * ss(.25, .95, np.abs(n[:, 2])), np.zeros(len(n)), np.ones(len(n))])
        v = v - n * t[:, None]
    p["v"] = K.duzle(v, p["f"], 4)
oy = S.b("LeftUpperArm")[1]; ey = h[N["ceket"]]["v"][:, 1].min()
# sırt kamburu: kumaş omuzda 12 mm iken kürekte 60 mm'ye fırlıyordu → omuzdan bele düz inen hat
indir(N["ceket"], lambda v: .017 + .017 * ss(oy - .02, ey + .12, v[:, 1]), lambda v: 1.0, yat=.15)
for i, sd in zip(N["kol"], ("Right", "Left")): omuz_indir(i, sd)
dz, an_ = S.b("LeftLowerLeg")[1], S.b("LeftFoot")[1]
for i in N["paca"]: indir(i, lambda v: .010 + .030 * ss(an_ + .62 * (dz - an_), dz, v[:, 1]), lambda v: ss(dz, dz - .06, v[:, 1]))          # baldır: sargı altına toplanır
for i in (*N["kol"], *N["paca"]): p = h[i]; p["v"] = K.duzle(p["v"], p["f"], 2); S.ince(i, 1, 2)
p = h[N["ic"]]; b0 = h[N["biye"]]["v0"]; d0 = np.linalg.lstsq(np.c_[b0[:, [0, 2]], np.ones(len(b0))], b0[:, 1], rcond=None)[0]; p["v"], p["f"], p["c"], p["W"] = K.kes(p["v"], p["f"], p["v"][:, 1] - np.c_[p["v"][:, [0, 2]], np.ones(len(p["v"]))] @ d0 - .030, p["c"], p["W"]); p["v"], p["f"], p["c"], p["W"] = K.ayikla(p["v"], p["f"], p["c"], p["W"])
for i in (N["ic"], N["bel"]): S.ince(i, 1, 3, .006)
S.ince(N["ceket"], 1, 8, .010); p = h[N["ceket"]]; La = K.komsu(p["f"], len(p["v"])); y0_ = max(p["v"][L][:, 1].max() for L in K.donguler(p["f"]) if p["v"][L][:, 1].mean() < S.b("Chest")[1]) + .012
def ters_():
    v, f = p["v"], p["f"]; o_ = v[f].mean(1); r = o_ - np.array([S.b("Chest")[0], 0, S.b("Chest")[2]]); r[:, 1] = 0; n = nrm(np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]])); return ((n * nrm(r)).sum(1) < -.05) & (o_[:, 1] > y0_) & (o_[:, 1] < S.b("UpperChest")[1] - .03)
t0 = int(ters_().sum())
for tur in range(60):
    k = ters_()
    if not k.any(): break
    m = np.zeros(len(p["v"])); m[np.unique(p["f"][k])] = 1
    for _ in range(5): m = np.maximum(m, .82 * np.asarray((La @ m)).ravel())
    m = (np.clip(m * 1.6, 0, 1) * ss(y0_ - .012, y0_ + .01, p["v"][:, 1]))[:, None]
    for _ in range(6): p["v"] = p["v"] * (1 - m) + (.3 * p["v"] + .7 * (La @ p["v"])) * m
print("KIVRIM ters yüz %d -> %d, tur %d" % (t0, ters_().sum(), tur)); d_, fi, w = S.Yb.isaretli(p["v"], 8); m = p["v"][:, 1] > y0_; p["v"] = p["v"] + nrm(S.Yb.al(S.bn, fi, w)) * (np.clip(.012 - d_, 0, .02) * m)[:, None]
Lc = K.komsu(p["f"], len(p["v"]))
for _ in range(70): p["W"] = .5 * p["W"] + .5 * (Lc @ p["W"])          # koşarken göğüste kırılmasın
H = S.host(N["ceket"]); S.icine(N["ic"], K.Yuzey(h[N["ceket"]]["v"], h[N["ceket"]]["f"]), .006, lambda v: v[:, 1] > S.b("UpperChest")[1] + .02)
S.giy(N["robe"], H, .003, None, .0010, 1, 2); h[N["robe"]]["v"] = K.kenar_duz(h[N["robe"]]["v"], h[N["robe"]]["f"], .008)
Hr = S.host(N["robe"])
for i in (N["yaka"], N["agiz"], *N["kup"]):
    if i is not None: S.tasi(i, Hr); S.ince(i, 1, 3, .008)
bd_ = np.unique(K.sinir(h[N["yaka"]]["f"])); y_ = np.percentile(h[N["yaka"]]["v"][bd_, 1], 20) + .02; S.gom(N["yaka"], Hr[2], .002, sec=lambda v: v[:, 1] < y_)
S.tasi(N["biye"], Hr); S.ince(N["biye"], 1, 4)
for i in (*N["alts"], *N["alto"]): S.tasi(i, H); S.ince(i, 1, 3, .008)
Hk = S.host(*N["kol"])
for i, k, sd in zip(N["omuz"], N["kol"], ("Right", "Left")): S.dilim(i, k, sd); S.kenar_yum(i, 9); S.gom(i, Hr[2], .002)
bv_ = h[N["biye"]]["v"]; du = np.linalg.lstsq(np.c_[bv_[:, [0, 2]], np.ones(len(bv_))], bv_[:, 1], rcond=None)[0]; bW = S.P.bod["W"].astype(float); kW_ = bW[:, [k_ for k_, x_ in enumerate(S.P.ad) if "UpperArm" in x_ or "LowerArm" in x_]].sum(1)
son = {sd: float(np.percentile(S.kol_s(h[i]["v"], sd)[0], 97)) for i, sd in zip(N["omuz"], ("Right", "Left"))}
def kolu(p_): sol = p_[:, 0] > S.b("UpperChest")[0]; return np.where(sol, S.kol_s(p_, "Left")[0], S.kol_s(p_, "Right")[0]), np.where(sol, son["Left"], son["Right"])
kf_ = bW[:, S.P.i("Head")] < .25; bf_ = S.P.bod["f"]; gv_, gf_, gk_ = K.ayikla(S.bv, bf_[kf_[bf_].all(1)], kW_[:, None]); Yg = K.Yuzey(gv_, gf_)
def alan_o(p_): d_, fi, w = Yg.isaretli(p_, 8); a_ = Yg.al(gk_, fi, w)[:, 0]; q_, _ = kolu(p_); return d_ - (.0225 + .0130 * a_ * ss(.05, .22, q_))
rb = h[N["robe"]]; ov = np.concatenate([rb["v"]] + [h[i]["v"] for i in N["omuz"]]); v, f = K.sdf_ag(alan_o, ov.min(0) - .05, ov.max(0) + .05, h=.0088, yum=1.7, duz=6); d_, fi, w = S.Yb.isaretli(v, 8); a_ = ss(.25, .75, S.Yb.al(kW_, fi, w)); q_, sn = kolu(v)
kolt = np.full(len(v), 1.0)
for sd, yn in (("Left", 1), ("Right", -1)):
    hv = min((h[i]["v"] for i in N["alts"]), key=lambda x: np.linalg.norm(x.mean(0) - S.b(sd + "UpperArm"))); A_ = hv[np.argsort(hv[:, 1])[:max(8, len(hv) // 12)]].mean(0); a1 = S.kol_s(S.bv[:1], sd)[1]; t_ = np.clip((v - A_) @ a1, -.01, .11); kolt = np.minimum(kolt, np.linalg.norm(v - A_ - t_[:, None] * a1, axis=1) - .050); print("KOLTUK", sd, A_.round(3))
v, f = K.kes(v, f, np.minimum((1 - a_) * (v[:, 1] - np.c_[v[:, [0, 2]], np.ones(len(v))] @ du - (.004 if g == "m" else -.005)) + a_ * (sn - q_), kolt)); v, f = K.kes(v, f, S.b("Neck")[1] + .022 - v[:, 1]); v, f = K.en_buyuk(v, f, en_az=.5); v = K.kenar_duz(v, f, sig=.014 if g == "m" else .024); print("TEK OMUZ köşe", len(v), "son", son)
rb.update(v=v, f=f, c=np.tile(np.median(rb["c"], 0), (len(v), 1)), W=K.agirlik(v, f, S.Yb, bW, 34), v0=v.copy(), f0=f)
for a, b in zip(N["alto"], N["alts"]): S.icine(a, K.Yuzey(h[b]["v"], h[b]["f"]), .004)
S.tasi(N["etek"], H); S.ince(N["etek"], 1, 4)
for i in (N["fa"], N["fb"]):
    S.giy(i, H); p = h[i]; v = p["v"]; yy = v[:, 1]; t = np.linspace(yy.min(), yy.max(), 60); orta = np.array([np.median(v[np.abs(yy - a) < .02, 0]) for a in t]); v[:, 0] += np.polyval(np.polyfit(t, orta, 1), yy) - np.interp(yy, t, orta); q_, fi, w, _ = H[2].yakin(v); nn = nrm(H[2].al(H[2].n, fi, w)); hh = ((v - q_) * nn).sum(1); bd = np.unique(K.sinir(p["f"])); yk = np.full(len(v), .0062 if i == N["fb"] else .0038); yk[bd] = -.001; p["v"] = v - nn * hh[:, None] + nn * yk[:, None]
S.tasi(N["fu"], H); S.ince(N["fu"], 1, 1)
z_ = h[N["fb"]]["v"]; zt = z_[z_[:, 1] > z_[:, 1].max() - .01].mean(0); zu = float(zt[0] * du[0] + zt[2] * du[1] + du[2]) - .010 - z_[:, 1].max(); print("FERMUAR biyeye uzaklık %.0f mm" % (zu * 1000))
if zu > .006:
    lo_, hi_ = z_[:, 1].min(), z_[:, 1].max()
    for i in (N["fa"], N["fb"], N["fu"]): v = h[i]["v"]; q_, fi, w, _ = H[2].yakin(v); y_ = ((v - q_) * nrm(H[2].al(H[2].n, fi, w))).sum(1); v = v.copy(); v[:, 1] += zu * (1 if i == N["fu"] else np.clip((v[:, 1] - lo_) / (hi_ - lo_), 0, 1)); q_, fi, w, _ = H[2].yakin(v); n = nrm(H[2].al(H[2].n, fi, w)); h[i]["v"] = v + n * (y_ - ((v - q_) * n).sum(1))[:, None]
for i in (N["fa"], N["fb"], N["fu"]): q_, fi, w, _ = H[2].yakin(h[i]["v"]); h[i]["W"] = H[2].al(h[N["ceket"]]["W"], fi, w)          # fermuar ceketle birebir bükülür
for i in (*N["spi"], *N["cep"]): S.giy(i, H, .0014, None, .0008)
def cerceve(L):
    v = np.concatenate([p_["v0"] for p_ in L]); c_ = (v.min(0) + v.max(0)) / 2; n_ = np.linalg.svd(v - v.mean(0), full_matrices=False)[2][2]; n_ = n_ * (np.sign(-n_[2]) or 1); yu = nrm((np.array([0, 1.0, 0]) - n_ * n_[1])[None])[0]; return c_, n_, np.cross(yu, n_), yu
kay_ = S if g == "m" else Is("set_genin", "m", 2); kL = [kay_.h[i] for i in (17, 22)]; hL = [h[i] for i in N["spi"]]; c1, n1, x1, y1 = cerceve(kL); c2, n2, x2, y2 = cerceve(hL); D2 = [np.c_[(p_["v0"] - c1) @ x1, (p_["v0"] - c1) @ y1] for p_ in kL]; hep = np.concatenate(D2); og = hep.mean(0); ez, eV = np.linalg.eigh(np.cov((hep - og).T)); duzelt = eV @ np.diag(ez ** -.5) @ eV.T
eski_ = np.concatenate([np.c_[(p_["v0"] - c2) @ x2, (p_["v0"] - c2) @ y2] for p_ in hL]); boy_ = float(np.sqrt(np.linalg.det(np.cov(eski_.T)))) ** .5
for j, i in enumerate(N["spi"]):
    uv_ = (D2[j] - og) @ duzelt.T * boy_; P_ = c2 + uv_[:, :1] * x2 + uv_[:, 1:] * y2; P_ = P_ + n2 * .03
    for _ in range(10): q_, fi, w, _ = H[2].yakin(P_); P_ = P_ + n2 * ((q_ - P_) @ n2)[:, None]
    n = nrm(H[2].al(H[2].n, fi, w)); h[i].update(v=P_ + n * (.0022 + .0006 * j), f=kL[j]["f0"].copy(), c=kL[j]["c"][:len(P_)].copy(), W=H[2].al(h[N["ceket"]]["W"], fi, w)); print("AMBLEM", i, "köşe", len(P_), "en %.0f boy %.0f mm" % (np.ptp(uv_[:, 0]) * 1000, np.ptp(uv_[:, 1]) * 1000), "yüzeyden en çok %.1f mm" % (np.linalg.norm(q_ - P_, axis=1).max() * 1000))
for i in N["man"]: S.ince(i, 1, 3)
Hp = S.host(*N["paca"])
for i in N["pman"]: S.sar(i, Hp, .0020)
for i in N["sar"]: S.sar(i, Hp, .0020)
for i in (*N["kese"], N["dug"]): S.tasi(i, Hp); S.ince(i, 1, 2)
# ---- baldır sargısı: paçanın üstünde kat kat dolanan bandaj
SARGI = np.array([.86, .82, .73])
for i, sd in zip(N["paca"], ("Right", "Left")):
    if np.abs(h[i]["v"][:, 0].mean() - S.b(sd + "LowerLeg")[0]) > .08: sd = "Left" if sd == "Right" else "Right"
    a, b_ = S.b(sd + "LowerLeg"), S.b(sd + "Foot"); ek = nrm((b_ - a)[None])[0]; bo = np.linalg.norm(b_ - a); p = h[i]; v, f, W = p["v"], p["f"], p["W"]; t = (v - a) @ ek / bo
    v, f, W = K.kes(v, f, np.minimum(t - .36, .93 - t), W); v, f, W, _ = K.bol(v, f, W, W); t = (v - a) @ ek / bo; r = v - a - np.outer((v - a) @ ek, ek); e1 = nrm(np.cross(ek, [0, 0, 1.0])[None])[0]; an = np.arctan2(r @ e1, r @ np.cross(ek, e1)); fz = (t * 7.5 + an / (2 * np.pi)) % 1.0; n = K.normaller(v, f)
    v = v + n * (.0050 + .0040 * fz + .0050 * ss(.74, .90, t))[:, None]; v = K.duzle(v, f, 1); c = SARGI * (1 - .22 * np.exp(-(np.minimum(fz, 1 - fz) / .09) ** 2))[:, None]; W = W / W.sum(1, keepdims=True)
    t = (p["v"] - a) @ ek / bo; p["v"], p["f"], p["c"], p["W"] = K.kes(p["v"], p["f"], .46 - t, p["c"], p["W"])
    S.sira.append(lambda sd=sd, v=v, f=f, c=c, W=W: S.ver("bsargi_" + sd, v, f, np.c_[c, np.zeros(len(c))], W, 900))
# ---- etek lastiği cekete oturur; ceket, lastik, pantolon belde aynı kemiklerle bükülür
p = h[N["etek"]]; ul = max(K.donguler(p["f"]), key=lambda L: p["v"][L][:, 1].mean()); uv_ = p["v"][ul]; ud = np.linalg.lstsq(np.c_[uv_[:, [0, 2]], np.ones(len(uv_))], uv_[:, 1], rcond=None)[0]; ust_ = lambda v: v[:, 1] - np.c_[v[:, [0, 2]], np.ones(len(v))] @ ud
C = h[N["ceket"]]; kk_ = [k_ for k_, x_ in enumerate(S.P.ad) if any(y_ in x_ for y_ in ("LowerArm", "Hand", "Thumb", "Index", "Middle", "Ring", "Little"))]; uk_ = [k_ for k_, x_ in enumerate(S.P.ad) if "UpperArm" in x_]; print("CEKET ön kol bağı en çok %.2f, köşe %d; üst kol bağı koltuğun altında en çok %.2f" % (C["W"][:, kk_].sum(1).max(), (C["W"][:, kk_].sum(1) > .02).sum(), C["W"][C["v"][:, 1] < S.b("Chest")[1]][:, uk_].sum(1).max()))
C["W"][:, kk_] = 0; C["W"][:, uk_] *= ss(S.b("Chest")[1] - .02, S.b("UpperChest")[1] + .02, C["v"][:, 1])[:, None]; C["W"][C["W"].sum(1) < .05, S.P.i("Spine")] = 1; C["W"] /= C["W"].sum(1, keepdims=True); Lc_ = K.komsu(C["f"], len(C["v"]))
for _ in range(10): C["W"] = .5 * C["W"] + .5 * (Lc_ @ C["W"])
ka_ = float(np.mean([np.percentile(h[i]["v"][:, 1], 4) for i in N["alto"]])); mg = ss(ka_ + .02, ka_ - .07, C["v"][:, 1])[:, None]          # göğüsten bele dönüş bütün boya yayılır: fermuar tek eğri kalır
for _ in range(420): C["W"] = C["W"] * (1 - .6 * mg) + .6 * mg * (Lc_ @ C["W"])
C["W"] /= C["W"].sum(1, keepdims=True)
for i in N["kol"]:
    Lk = K.komsu(h[i]["f"], len(h[i]["v"]))
    for _ in range(10): h[i]["W"] = .5 * h[i]["W"] + .5 * (Lk @ h[i]["W"])
et = h[N["etek"]]; mz = et["v"].mean(0); AG = np.linspace(-np.pi, np.pi, 73)[:-1]; aci = lambda v: np.arctan2(v[:, 0] - mz[0], v[:, 2] - mz[2]); yar = lambda v: np.hypot(v[:, 0] - mz[0], v[:, 2] - mz[2]); fark = lambda a, t: np.abs((a - t + np.pi) % (2 * np.pi) - np.pi)
def cevrim(x, n): return cevrim((np.roll(x, 1, 0) + 2 * x + np.roll(x, -1, 0)) / 4, n - 1) if n else x
def profil(v, yz): a, r = aci(v), yar(v); o = np.array([np.percentile(r[k], yz) if (k := fark(a, t) < .09).any() else np.nan for t in AG]); i = np.isfinite(o); return np.interp(AG, AG[i], o[i], period=2 * np.pi)
al_ = lambda x, v: np.interp(aci(v), AG, x, period=2 * np.pi) if x.ndim == 1 else np.stack([np.interp(aci(v), AG, x[:, k], period=2 * np.pi) for k in range(x.shape[1])], 1)
pv = np.concatenate([h[i]["v"] for i in N["paca"]]); pW = np.concatenate([h[i]["W"] for i in N["paca"]]); u = ust_(C["v"]); uc = ust_(et["v"]); up = ust_(pv)
J = profil(C["v"][(u > -.012) & (u < .030)], 88); Pc = profil(pv[(up > -.085) & (up < .0)], 98); Ri = profil(et["v"][uc > -.030], 12); De = cevrim(np.maximum(J + .003, Pc + .005) - Ri, 3); r = et["v"] - mz; r[:, 1] = 0; et["v"] = et["v"] + nrm(r) * al_(De, et["v"])[:, None]; print("LASTIK kayma %.0f..%.0f mm" % (De.min() * 1000, De.max() * 1000))
hl = (up > -.13) & (up < -.02); a = aci(pv[hl]); Wh = np.array([pW[hl][np.argsort(fark(a, t))[:40]].mean(0) for t in AG]); Wh = cevrim(Wh, 22); We = np.tile(et["W"].mean(0), (len(AG), 1)); es = {i: h[i]["W"].copy() for i in (N["etek"], N["ceket"], N["bel"], *N["paca"])}
def bukum(k):
    ka = (k * (.22 + .78 * ss(-.45, .55, np.cos(AG))))[:, None]; Wr = We * (1 - ka) + Wh * ka; Wr = Wr / Wr.sum(1, keepdims=True)
    for i, (y0, y1) in {N["etek"]: (-9, -8), N["ceket"]: (.11, .0), N["bel"]: (-.10, -.02), N["paca"][0]: (-.10, -.02), N["paca"][1]: (-.10, -.02)}.items(): q = h[i]; m = ss(y0, y1, ust_(q["v"]))[:, None]; q["W"] = es[i] * (1 - m) + al_(Wr, q["v"]) * m; q["W"] /= q["W"].sum(1, keepdims=True)
def delme(pz):
    po = lambda q: K.lbs(K.lbs(q["v"], q["W"], S.M, None, True), q["W"], S.P.M(pz)); Yq = K.Yuzey(po(et), et["f"]); sb = np.zeros(len(et["v"]), bool); sb[np.unique(K.sinir(et["f"]))] = 1; n_, en = 0, 0
    for i in N["paca"]: x = po(h[i])[ust_(h[i]["v"]) < -.004]; q_, fi, w, _ = Yq.yakin(x); t = ((x - q_) * nrm(Yq.al(Yq.n, fi, w))).sum(1); m = (np.linalg.norm(x - q_, axis=1) < .09) & ~sb[et["f"][fi]].any(1) & (t > .001); n_ += int(m.sum()); en = max(en, t[m].max() if m.any() else 0)
    return n_, en
def dalga(pz):
    """lastiğin üst çizgisi düz bir düzlemden ne kadar sapıyor (yürürken arkada sarkma)"""
    x = K.lbs(K.lbs(et["v"], et["W"], S.M, None, True), et["W"], S.P.M(pz))[uc > -.012]; a = x - x.mean(0); return float(np.abs(a @ np.linalg.svd(a, full_matrices=False)[2][2]).max())
sk = {}
for k in (0, .4, .5, .6, .7, .8, .9): bukum(k); sk[k] = delme("kosu"); print("BEL BUKUM %.1f  dururken %s  koşarken %d nokta %.0f mm  dalga %.0f mm" % (k, delme("durus")[0], sk[k][0], sk[k][1] * 1000, dalga("kosu") * 1000))
k = min(sk, key=lambda k: (round(max(0, sk[k][1] - .003), 3), k)); bukum(k); print("BEL secilen", k)
for i in (N["fa"], N["fb"], N["fu"], *N["spi"]): q_, fi, w, _ = H[2].yakin(h[i]["v"]); h[i]["W"] = H[2].al(C["W"], fi, w)
for i in (*N["paca"], N["bel"]): p = h[i]; p["v"], p["f"], p["c"], p["W"] = K.kes(p["v"], p["f"], -.004 - ust_(p["v"]), p["c"], p["W"])
# ---- ceket detayları: yivli etek + manşet lastiği, cep biyesi
import yeni as YN
from scipy.ndimage import gaussian_filter
UP = np.array([0, 1.0, 0]); LAS = np.array([.150, .150, .165])
SERT = [None]          # cep tek parça bükülür: koşarken ucu yana çekilmez
def ek_ver(ad, v, f, c, Y, W):
    _, fi, w, _ = Y.yakin(v); c = np.tile(np.asarray(c, float), (len(v), 1)) if np.ndim(c) == 1 else c; Wx = Y.al(W, fi, w); Wx = Wx if SERT[0] is None else .3 * Wx + .7 * SERT[0]; S.sira.append(lambda: S.ver(ad, v, f, np.c_[c, np.zeros(len(v))], Wx / Wx.sum(1, keepdims=True)))
p = h[N["etek"]]; Ye = K.Yuzey(p["v"], p["f"]); lo, hi = np.percentile(p["v"][:, 1], [6, 94]); v, f, no, _, _ = YN.halka(None, Ye, np.array([p["v"][:, 0].mean(), (lo + hi) / 2, p["v"][:, 2].mean()]), UP, (hi - lo) * .96, .0042, na=120, yum=1.2, ic=.003); ek_ver("yiv_etek", v, f, LAS * (1.12 - .42 * (np.asarray(no) % 2))[:, None], Ye, p["W"])
for i in N["man"]:
    p = h[i]; m0 = p["v"].mean(0); sd = min(("Left", "Right"), key=lambda q: np.linalg.norm(S.b(q + "Hand") - m0)); ek = nrm((S.b(sd + "Hand") - S.b(sd + "LowerArm"))[None])[0]; Ym = K.Yuzey(p["v"], p["f"]); q = (p["v"] - m0) @ ek; lo, hi = np.percentile(q, [6, 94]); v, f, no, _, _ = YN.halka(None, Ym, m0 + ek * (lo + hi) / 2, ek, (hi - lo) * .96, .0036, na=64, yum=1.0, ic=.003); ek_ver("yiv_man%d" % i, v, f, LAS * (1.12 - .42 * (np.asarray(no) % 2))[:, None], Ym, p["W"])
METAL_ = np.array([.66, .67, .71]); IPLIK = np.array([.60, .25, .045]); CW = h[N["ceket"]]["W"]
def yama(Yz, mer, A, B, ba, bb, kal0, kab, na=17, nb=13):
    """yüzeye oturan yuvarlak köşeli kabarık parça; dış sıra kumaşa gömülür. Döner v, f, çevre(oran) eğrisi"""
    u_ = lambda n: np.r_[-1, -.97, np.linspace(-.88, .88, n - 4), .97, 1]; sa, sb = np.meshgrid(u_(na), u_(nb), indexing="ij"); x = sa * np.sqrt(1 - .22 * sb ** 2); y = sb * np.sqrt(1 - .22 * sa ** 2); P_ = mer + (x * ba)[..., None] * A + (y * bb)[..., None] * B; q, fi, w, _ = Yz.yakin(P_.reshape(-1, 3)); n = Yz.al(Yz.n, fi, w); q, n = (gaussian_filter(x_.reshape(na, nb, 3), (1.2, 1.2, 0), mode="nearest").reshape(-1, 3) for x_ in (q - P_.reshape(-1, 3), n)); q = q + P_.reshape(-1, 3); n = nrm(n); ken = np.maximum(np.abs(sa), np.abs(sb)).ravel()
    hh = np.where(ken > .99, -.0025, kal0 + kab * np.sqrt(np.clip((1 - sa.ravel() ** 4) * (1 - sb.ravel() ** 4), 0, 1))); v = q + n * hh[:, None]; id_ = np.arange(na * nb).reshape(na, nb); a, b, c, e = (id_[k].ravel() for k in (np.s_[:-1, :-1], np.s_[1:, :-1], np.s_[1:, 1:], np.s_[:-1, 1:])); f = np.r_[np.c_[a, b, c], np.c_[a, c, e]]; f = f if (K.normaller(v, f) * n).sum() > 0 else f[:, ::-1]
    def cevre(o_): t = np.linspace(0, 2 * np.pi, 80, endpoint=False); X, Y_ = np.clip(np.cos(t) * 1.4, -1, 1) * o_, np.clip(np.sin(t) * 1.4, -1, 1) * o_; return mer + np.outer(X * np.sqrt(1 - .22 * Y_ ** 2) * ba, A) + np.outer(Y_ * np.sqrt(1 - .22 * X ** 2) * bb, B) + n[len(n) // 2] * (kal0 + kab * .5)
    return v, f, cevre
for i in N["cep"]:
    cv = h[i]["v"]; c0 = cv.mean(0); a_ = np.linalg.svd(cv - c0, full_matrices=False)[2][0]; a_ = a_ * (np.sign(a_[1]) or 1); q_, fi, w, _ = H[2].yakin(c0[None]); n_ = nrm(H[2].al(H[2].n, fi, w))[0]; a_ = nrm((a_ - n_ * (a_ @ n_))[None])[0]; b_ = np.cross(n_, a_); fz_ = h[N["fa"]]["v"]; fx = fz_[np.abs(fz_[:, 1] - c0[1]) < .03].mean(0); b_ = b_ * (np.sign((fx - c0) @ b_) or 1); L_ = np.abs((cv - c0) @ a_).max(); ar = abs((fx - c0) @ b_); en_ = float(np.clip((ar - .020) / 2, .016, .031)); bo_ = L_ + .009
    ak = min(float(ust_((c0 + b_ * x + a_ * y)[None])[0]) for x in (-.010, 2 * en_ - .003) for y in (-bo_ - .004, bo_ + .004)); c0 = c0 + a_ * float(np.clip(.016 - ak, 0, .045)) / a_[1]; q_, fi, w, _ = H[2].yakin(c0[None]); c0 = q_[0]; n_ = nrm(H[2].al(H[2].n, fi, w))[0]; a_ = nrm((a_ - n_ * (a_ @ n_))[None])[0]; b_ = nrm((b_ - n_ * (b_ @ n_) - a_ * (b_ @ a_))[None])[0]; print("CEP alt köşe %.0f -> 16 mm" % (ak * 1000))
    yk_ = np.argsort(np.linalg.norm(C["v"] - (c0 + b_ * en_ * .6), axis=1))[:60]; SERT[0] = CW[yk_].mean(0)
    v, f, cv_ = yama(H[2], c0 + b_ * (en_ - .003), a_, b_, bo_, en_, .0040, .0075); ek_ver("ceptorba%d" % i, v, f, np.array([.87, .435, .10]), H[2], CW); Yt_ = K.Yuzey(v, f)
    for k_, o_ in enumerate((.90, .80)): v, f = PR.dikis(Yt_, PR.egri(cv_(o_), ad=.006, kapali=True), .0052, .0036, .0013, .0012, kapali=True); ek_ver("cepdik%d_%d" % (i, k_), v, f, IPLIK, H[2], CW)
    v, f, cv_ = yama(H[2], c0 + b_ * .0075, a_, b_, bo_ + .004, .0145, .0125, .0040, 17, 9); ek_ver("cepkapak%d" % i, v, f, LAS * 1.05, H[2], CW); Yk_ = K.Yuzey(v, f); v, f = PR.dikis(Yk_, PR.egri(cv_(.80), ad=.006, kapali=True), .0052, .0036, .0013, .0012, kapali=True); ek_ver("cepkdik%d" % i, v, f, LAS * 2.1, H[2], CW)
    for u_ in (-.55, .55): m_, fi, w, _ = Yk_.yakin((c0 + b_ * .0085 + a_ * bo_ * u_ + n_ * .017)[None]); nk = nrm(Yk_.al(Yk_.n, fi, w))[0]; v, f = YN.kutu(m_[0] + nk * .0010, b_, a_, nk, .0046, .0046, .0020, .0018); ek_ver("cepcit%d_%d" % (i, int(u_ * 100)), v, f, METAL_, H[2], CW)
    print("CEP", i, "boy %.0f en %.0f mm, fermuara %.0f mm" % (bo_ * 2000, en_ * 2000, ar * 1000))
SERT[0] = None
# ---- ayakkabı: bilek bağı + ayak üstü kayışı + toka (oyunun çorabı ve kayışı 14 mm: hepsi onun dışında)
for sd in ("Left", "Right"):
    a, q = S.b(sd + "Foot"), S.b(sd + "Toes"); yon = nrm((q - a)[None])[0]; wa = S.P.bod["W"][:, [k_ for k_, x_ in enumerate(S.P.ad) if x_.startswith(sd) and ("Foot" in x_ or "Toe" in x_ or "LowerLeg" in x_)]].sum(1); wf = S.P.bod["W"][:, [k_ for k_, x_ in enumerate(S.P.ad) if x_.startswith(sd) and ("Foot" in x_ or "Toe" in x_)]].sum(1); Ya = {q_: K.Yuzey(*K.ayikla(S.bv, S.P.bod["f"][(w_ > .5)[S.P.bod["f"]].all(1)])[:2]) for q_, w_ in (("bilekbag", wa), ("ustkayis", wf))}; bac = nrm((S.b(sd + "LowerLeg") - a)[None])[0]; m = np.linalg.norm(S.bv - (a + q) / 2, axis=1) < .16; alt = S.bv[m][:, 1].min()
    for ad, mer, ek, en in (("bilekbag", a + bac * .030, bac, .020),):
        v, f, no, P_, N_ = YN.halka(None, Ya[ad], mer, ek, en, .0050, yuk=.0135, na=60, ic=.004)
        print("KAYIS", sd, ad, "en geniş %.0f mm" % (np.linalg.norm(P_ - mer, axis=1).max() * 1000))
        if ad == "ustkayis": v, f = K.kes(v, f, v[:, 1] - alt - .010)
        ek_ver(ad + sd, v, f, np.array([.120, .115, .130]), S.Yb, S.P.bod["W"].astype(float)); k = int(np.argmax(N_ @ nrm((yon * .3 + bac + np.array([1.0 if sd == "Left" else -1.0, 0, 0]) * .8)[None])[0])); X_ = nrm(np.cross(ek, N_[k])[None])[0]; v, f = YN.kutu(P_[k] + N_[k] * .0056, X_, ek, N_[k], .0085, en * .42, .0020, .0012); ek_ver("ayaktoka_" + ad + sd, v, f, np.array([.66, .67, .71]), S.Yb, S.P.bod["W"].astype(float))
# ---- ceketin alt ucu: lastiğin üst çizgisinin 14 mm altında kesilir, içeri kıvrılır
p = h[N["ceket"]]; p["v"], p["f"], p["c"], p["W"] = K.kes(p["v"], p["f"], ust_(p["v"]) + .014, p["c"], p["W"]); p["v"], p["f"], p["c"], p["W"] = K.en_buyuk(p["v"], p["f"], p["c"], p["W"], en_az=.5); n = K.normaller(p["v"], p["f"]); p["v"] = p["v"] - nrm(n * [1, 0, 1]) * (.002 * ss(.012, -.004, ust_(p["v"])))[:, None]; print("ETEK kesildi, ceket köşe", len(p["v"]))
for i in (N["fa"], N["fb"]): p = h[i]; p["v"], p["f"], p["c"], p["W"] = K.kes(p["v"], p["f"], ust_(p["v"]) + .008, p["c"], p["W"])
from scipy.spatial import cKDTree
rb = h[N["robe"]]; Lr = sorted(K.donguler(rb["f"]), key=lambda L: rb["v"][L][:, 1].mean())[:-1]; kt = cKDTree(np.concatenate([PR.egri(rb["v"][L], ad=.004, kapali=True) for L in Lr if len(L) > 8])); Yr = K.Yuzey(rb["v"], rb["f"]); alt_ = [N["ceket"], *N["kol"]]
for i in alt_: S.icine(i, Yr, .0035)
for i in alt_:
    p = h[i]; q_, fi, w, _ = Yr.yakin(p["v"]); uz = np.linalg.norm(q_ - p["v"], axis=1); ici = ((p["v"] - q_) * nrm(Yr.al(Yr.n, fi, w))).sum(1) < .002; kd = kt.query(q_)[0]; k_ = ici & (uz < .035); gb = ss(.080, .015, uz)[:, None]; p["W"] = p["W"] * (1 - gb) + Yr.al(rb["W"], fi, w) * gb; p["W"] /= p["W"].sum(1, keepdims=True); n0 = len(p["v"]); p["v"], p["f"], p["c"], p["W"] = K.kes(p["v"], p["f"], np.where(k_, .020 - kd, .05), p["c"], p["W"]); p["v"], p["f"], p["c"], p["W"] = K.en_buyuk(p["v"], p["f"], p["c"], p["W"], en_az=.2); print("OMUZ ALTI kesildi", i, n0, "->", len(p["v"]))
p = h[N["ic"]]; p["v"], p["f"], p["c"], p["W"] = K.kes(p["v"], p["f"], p["v"][:, 1] - S.b("Neck")[1] + .045, p["c"], p["W"]); S.icine(N["ic"], Yr, .006)
p = h[N["yaka"]]; ny = S.b("Neck")[1]; Ly = K.komsu(p["f"], len(p["v"]))
for _ in range(2):
    q_, fi, w, _ = Yr.yakin(p["v"]); n = nrm(Yr.al(Yr.n, fi, w)); y_ = np.maximum(0, ((p["v"] - q_) * n).sum(1) + .003) * ss(ny + .035, ny - .012, p["v"][:, 1])
    for _ in range(4): y_ = .5 * y_ + .5 * np.asarray(Ly @ y_).ravel()
    p["v"] = p["v"] - n * y_[:, None]
n0 = len(p["v"]); p["v"], p["f"], p["c"], p["W"] = K.kes(p["v"], p["f"], p["v"][:, 1] - ny + .022, p["c"], p["W"]); p["v"], p["f"], p["c"], p["W"] = K.en_buyuk(p["v"], p["f"], p["c"], p["W"], en_az=.25); print("YAKA kesildi", n0, "->", len(p["v"]))
for i in (N["yaka"], N["ic"], *N["kup"], *([N["agiz"]] if N["agiz"] is not None else [])): p = h[i]; q_, fi, w, _ = Yr.yakin(p["v"]); gb = ss(.055, .010, np.linalg.norm(q_ - p["v"], axis=1))[:, None]; p["W"] = p["W"] * (1 - gb) + Yr.al(rb["W"], fi, w) * gb; p["W"] /= p["W"].sum(1, keepdims=True)
for i in N["kup"]:
    p = h[i]; q_, fi, w, _ = Yr.yakin(p["v"]); n = nrm(Yr.al(Yr.n, fi, w)); y_ = ((p["v"] - q_) * n).sum(1); Lk = K.komsu(p["f"], len(y_))
    for _ in range(14): y_ = .4 * y_ + .6 * np.asarray(Lk @ y_).ravel()
    p["v"] = p["v"] + n * np.maximum(0, .0045 - y_)[:, None]
_, fi, w, _ = Yr.yakin(h[N["biye"]]["v"]); h[N["biye"]]["W"] = Yr.al(rb["W"], fi, w)
ky_ = float(np.mean([np.percentile(h[i]["v"][:, 1], 4) for i in N["alto"]])); print("KOLTUK hizası %.3f" % ky_)
es_ = {i: (h[i]["v"].copy(), h[i]["W"].copy()) for i in alt_}
for i in alt_:
    dv = np.concatenate([es_[j][0] for j in alt_ if j != i and (i == N["ceket"] or j == N["ceket"])]); dW = np.concatenate([es_[j][1] for j in alt_ if j != i and (i == N["ceket"] or j == N["ceket"])]); u_, yi = cKDTree(dv).query(h[i]["v"], 4); m = (.5 * ss(.045, .008, u_[:, 0]) * ss(ky_ - .030, ky_ + .010, h[i]["v"][:, 1]))[:, None]; h[i]["W"] = h[i]["W"] * (1 - m) + dW[yi].mean(1) * m
for i in alt_:
    p = h[i]; q_, fi, w, _ = Yr.yakin(p["v"]); sb = ss(.022, .008, np.linalg.norm(q_ - p["v"], axis=1))[:, None]; Wy = Yr.al(rb["W"], fi, w); La = K.komsu(p["f"], len(p["v"])); us = (ss(ky_ - .16, ky_ - .04, p["v"][:, 1]) if i == N["ceket"] else ss(ky_ - .10, ky_ + .0, p["v"][:, 1]))[:, None]
    for _ in range(45): W_ = .4 * p["W"] + .6 * (La @ p["W"]); p["W"] = p["W"] * (1 - us) + (W_ * (1 - sb) + Wy * sb) * us
    p["W"] /= p["W"].sum(1, keepdims=True)
for i in (N["fa"], N["fb"], N["fu"], *N["spi"]): _, fi, w, _ = (Yc_ := K.Yuzey(h[N["ceket"]]["v"], h[N["ceket"]]["f"])).yakin(h[i]["v"]); h[i]["W"] = Yc_.al(h[N["ceket"]]["W"], fi, w)
Yk2 = K.Yuzey(*PR.birlestir(*[(h[i]["v"], h[i]["f"]) for i in alt_])); Wk2 = np.concatenate([h[i]["W"] for i in alt_])
for i in N["alto"]:
    p = h[i]; q_, fi, w, _ = Yr.yakin(p["v"]); k_ = (((p["v"] - q_) * nrm(Yr.al(Yr.n, fi, w))).sum(1) < .004) & (np.linalg.norm(q_ - p["v"], axis=1) < .04); p["v"], p["f"], p["c"], p["W"] = K.kes(p["v"], p["f"], np.where(k_, .018 - kt.query(q_)[0], .05), p["c"], p["W"]); p["v"], p["f"], p["c"], p["W"] = K.en_buyuk(p["v"], p["f"], p["c"], p["W"], en_az=.25)
    S.icine(i, Yk2, .0025); S.icine(i, Yr, .005); _, fi, w, _ = Yk2.yakin(p["v"]); W_ = Yk2.al(Wk2, fi, w); La = K.komsu(p["f"], len(W_))
    for _ in range(12): W_ = .5 * W_ + .5 * (La @ W_)
    p["W"] = W_ / W_.sum(1, keepdims=True); S.duz("alt%d" % i, i, 260, leke=.03)
for i in N["kup"]: p = h[i]; p["v"], p["f"], p["c"], p["W"] = K.kes(p["v"], p["f"], p["v"][:, 1] - np.c_[p["v"][:, [0, 2]], np.ones(len(p["v"]))] @ du - .001, p["c"], p["W"])
BIYE = np.median(h[N["biye"]]["c"], 0)[:3]; Yrs = K.Yuzey(rb["v"], rb["f"]); kd_ = .004 if g == "m" else -.005
def fitil(P_, r_, k_=8):
    """eğri boyunca yuvarlak fitil, uçları sivrilip kumaşa girer"""
    T_ = nrm(np.gradient(P_, axis=0)); _, fi, w, _ = Yrs.yakin(P_); N_ = nrm(Yrs.al(Yrs.n, fi, w)); N_ = nrm(N_ - T_ * (N_ * T_).sum(1)[:, None]); B_ = np.cross(T_, N_); m_ = len(P_); t_ = np.linspace(0, 1, m_); rr = r_ * np.sqrt(np.clip(np.minimum(t_, 1 - t_) / .035, .02, 1)); a_ = np.linspace(0, 2 * np.pi, k_, endpoint=False)
    v = (P_[:, None] + rr[:, None, None] * (np.cos(a_)[None, :, None] * N_[:, None] + np.sin(a_)[None, :, None] * B_[:, None])).reshape(-1, 3); i_ = np.arange(m_ * k_).reshape(m_, k_); a, b_ = i_[:-1], i_[1:]; f = np.concatenate([np.stack([a, np.roll(a, -1, 1), np.roll(b_, -1, 1)], -1).reshape(-1, 3), np.stack([a, np.roll(b_, -1, 1), b_], -1).reshape(-1, 3)])
    return v, (f if ((K.normaller(v, f) * (v - np.repeat(P_, k_, 0))).sum() > 0) else f[:, ::-1])
nb_ = 0
for Lb in K.donguler(rb["f"]):
    x = rb["v"][Lb]; pl = np.abs(x[:, 1] - np.c_[x[:, [0, 2]], np.ones(len(x))] @ du - kd_) < .007
    if pl.sum() < 12: continue
    k0 = int(np.argmin(pl)); x, pl = np.roll(x, -k0, 0), np.roll(pl, -k0); bas_ = np.flatnonzero(np.diff(np.r_[0, pl.astype(int), 0])); 
    for b0_, b1_ in zip(bas_[::2], bas_[1::2]):
        P_ = x[b0_:b1_]
        if np.linalg.norm(np.diff(P_, axis=0), axis=1).sum() < .10: continue
        P_ = PR.egri(P_, ad=.007); 
        for _ in range(6): P_[1:-1] = .5 * P_[1:-1] + .25 * (P_[:-2] + P_[2:])
        _, fi, w, _ = Yrs.yakin(P_); P_ = P_ + nrm(Yrs.al(Yrs.n, fi, w)) * .0012; v, f = fitil(P_, .0046); ek_ver("biye%d" % nb_, v, f, BIYE, Yrs, rb["W"]); nb_ += 1; print("BIYE parça boyu %.0f mm" % (np.linalg.norm(np.diff(P_, axis=0), axis=1).sum() * 1000))
# ---- çıkış
kb = dict(e0=.0012, yum=8, leke=.035, olcek=.18); si = dict(e0=.0012, yum=6, leke=.03, olcek=.14, cukur=.9)
for i, a in zip(N["kol"], ("kol_r", "kol_l")): S.duz(a, i, 1400, cukur=1.0, **kb)
for i, a in zip(N["paca"], ("paca_r", "paca_l")): S.duz(a, i, 1500, cukur=1.2, **kb)
S.duz("ic", N["ic"], 600, **kb); S.duz("bel", N["bel"], 500, **kb)
S.kumas("ceket", N["ceket"], .005, .02, 3100, cukur=.8, leke=.035, olcek=.16, yum=8, e0=.0016)
S.kumas("robe", N["robe"], .004, .012, 1500, **si); S.dikis("robed", N["robe"], ara=.0075, renk=[.27, .26, .29], sec=lambda v: v[:, 1].mean() < S.b("Neck")[1]); S.cift("yaka", N["yaka"], .003, .8, 950, **si)
if N["agiz"] is not None: S.duz("agiz", N["agiz"], 420, **si)
for i in N["kup"]: S.duz("kup%d" % i, i, 160, **si)
S.duz("etek", N["etek"], 400, **si);
S.duz("ferm_a", N["fa"], 300, leke=0, cukur=.4); S.duz("ferm_b", N["fb"], 300, leke=0, cukur=.4); S.duz("ferm_u", N["fu"], 100, leke=0, cukur=.4)
for i, t in zip(N["spi"], (420, 360)): S.duz("arma%d" % i, i, t, leke=.03, cukur=.5)
for i in N["man"]: S.duz("man%d" % i, i, 560, **si)
for i in N["sar"]: S.duz("uyluk%d" % i, i, 330, leke=.05, olcek=.04, cukur=1.1, e0=.0009)
for i in N["kese"]: S.duz("kese%d" % i, i, 190, leke=.03, olcek=.05, koru=1)
S.duz("dugme", N["dug"], 60, cukur=.4, leke=0)
S.ayak(); S.bitir()
