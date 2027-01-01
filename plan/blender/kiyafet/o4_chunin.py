"""set_chunin (oyunun ağı) → iyileştirilmiş hâli. Parça numaraları ayir.py tablosundan."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, kit as K, parca as PR, ortak as O
from scipy.ndimage import gaussian_filter1d
from kit import ss, nrm
from iyi import Is
from atolye import At
g = sys.argv[1]; S = Is("set_chunin", g, 1); h = S.h; S.sirt([0], (1, 9, 10, 11), (41, 42), (2, 3, 4, 12)); o = 1.0 if g == "m" else .9
# ---- kumaş: kollar + paçalar (oyunun kendi ağı, yönlü fazlalıkla kırışır)
for i, sd in ((7, "Right"), (8, "Left")):
    p = S.ince(i, 1, 2); q, _, _, L, T = S.kol_s(p["v"], sd); pr = O.birikim([(0, .0), (.10, .05), (L - .04, .16), (L + .03, .16), (T - .10, .12), (T - .03, .22), (T, .05)]); S.sim_kol(i, sd, pr, .03, T - .035)
y = h[3]["v"][:, 1]
for i in (3, 4):
    p = S.ince(i, 1, 2); y = p["v"][:, 1]; pr = O.birikim([(-1.05 * o, 0), (-.85 * o, .03), (-.62 * o, .10), (-.52 * o, .16), (-.44 * o, .20), (-.40 * o, .0), (0, 0)]); r = p["v"].copy(); r[:, 1] -= pr(-y); S.sim_ek(i, np.maximum(ss(.90 * o, .94 * o, y), ss(.445 * o, .425 * o, y)), r)
S.sim("eski" not in sys.argv)
for i in (7, 8, 3, 4): p = h[i]; p["v"] = K.duzle(p["v"], p["f"], 2); S.ince(i, 1, 2)
# ---- iç giysi, bel
for i in (2, 12, 6): S.ince(i, 1, 3, .006)
# ---- yelek gövdesi: çokgenler gider, kol oyuğu kolun üstünde temiz çizgi
S.ince(0, 1, 9, .010); Yk = K.Yuzey(*PR.birlestir((h[7]["v"], h[7]["f"]), (h[8]["v"], h[8]["f"]))); p = h[0]; L = K.komsu(p["f"], len(p["v"])); n = K.normaller(p["v"], p["f"]); d, _, _ = Yk.isaretli(p["v"]); m = np.zeros(len(d)); m[np.unique(K.sinir(p["f"]))] = 1
print("kol oyuğu: kolun içinde kalan sınır köşesi", ((d < 0) & (m > 0)).sum(), "en derin %.4f" % d[m > 0].min())
S.duz_ic = None
H = S.host(0)
for i, sd in ((7, "Right"), (8, "Left")): S.oyuk(0, i, sd)
S.kenar_yum(0, 9, lambda q: abs(q[:, 0].mean()) > .05)
for i in (2, 6): S.icine(i, K.Yuzey(h[0]["v"], h[0]["f"]), .011, lambda v: v[:, 1] > S.b("UpperChest")[1] + .02)
# yakalar, omuz kapakları, kat biyesi, etek halkası
for i in (1, 9, 35, 36, 10, 11, 23, 24): S.tasi(i, H); S.ince(i, 1, 3, .008)
p = h[1]; Yr = K.Yuzey(h[9]["v"], h[9]["f"]); bd = np.unique(K.sinir(p["f"])); q, fi, w, dd = Yr.yakin(p["v"][bd]); m = np.linalg.norm(q - p["v"][bd], axis=1) < .022; sy = np.zeros((len(p["v"]), 3)); sy[bd[m]] = (q - nrm(Yr.al(Yr.n, fi, w)) * .004 - p["v"][bd])[m]; L = K.komsu(p["f"], len(sy)); sb = np.zeros(len(sy), bool); sb[bd[m]] = True      # yaka ağzı kıvrımın içine girer: arada karanlık boşluk kalmaz
for _ in range(6): sy = np.where(sb[:, None], sy, .15 * sy + .85 * (L @ sy))
p["v"] = p["v"] + sy
Ho = K.Yuzey(*PR.birlestir((h[0]["v"], h[0]["f"]), (h[7]["v"], h[7]["f"]), (h[8]["v"], h[8]["f"])))
S.ince(5, 1, 6)
# cep altlığı → tüpler → kuşaklar → düğmeler
for i in (37, 38): S.tasi(i, H); S.ince(i, 1, 2, .006); S.otur(i, H[2], .0030, -.0015)
Yc = K.Yuzey(*PR.birlestir(*[(h[i]["v"], h[i]["f"]) for i in (0, 37, 38)]))
for i in range(27, 33): S.tasi(i, H); S.ince(i, 1, 2)
for i in (67, 68, 71, 72, 69, 70, 73, 74, 64, 65): S.giy(i, H, kat=.0012)
# fermuar: iki şerit tek düz çizgide (zikzak gider)
for i in (33, 34):
    S.giy(i, H); p = h[i]; v = p["v"]; yy = v[:, 1]; k = np.argsort(yy); x = v[k, 0]; t = np.linspace(yy.min(), yy.max(), 60); orta = np.array([np.median(v[np.abs(yy - a) < .02, 0]) for a in t]); q = np.polyfit(t, orta, 1); xo = np.interp(yy, t, orta); v[:, 0] += np.polyval(q, yy) - xo; q_, fi, w, _ = H[2].yakin(v); nn = nrm(H[2].al(H[2].n, fi, w)); hh = ((v - q_) * nn).sum(1); bd = np.unique(K.sinir(p["f"])); yk = np.full(len(v), .0062 if i == 34 else .0038); yk[bd] = -.001; p["v"] = v - nn * hh[:, None] + nn * yk[:, None]
S.tasi(43, H); S.ince(43, 1, 1)
for i in (13, 20): S.giy(i, H, .0012, None, .0006)
Hk = S.host(7, 8)
for i in (21, 22, 25, 26): S.tasi(i, Hk); S.ince(i, 1, 1); S.otur(i, Hk[2], .0020, .0008)            # girdap kendi şekliyle taşınır, kumaş kıvrımında parçalanmaz
for i in (18, 19): S.ince(i, 1, 2, .006)
Hp = S.host(3, 4)
for i in (14, 15, 16, 17): S.sar(i, Hp, .0020)
for i in (39, 40, 66): S.tasi(i, Hp); S.ince(i, 1, 2)
for i in list(range(44, 64)) + [41, 42]: S.ince(i, 1, 2)
# ---- düzeltme (simetrik duruşta): alt katlar yeleğin altına, etek bandı gövdeye, fermuar tek düz çizgiye
for i in (23, 24): S.icine(i, K.Yuzey(h[0]["v"], h[0]["f"]), .006)
A = At(S); X = {i: A.sim(h[i]["v"], h[i]["W"]) for i in (0, 5, 33, 34, 43, 3, 4, 12)}
aci = lambda v: np.arctan2(v[:, 0], v[:, 2]); yar = lambda v: np.hypot(v[:, 0], v[:, 2]); nb = 48; kut = np.linspace(-np.pi, np.pi, nb + 1); b0 = X[5][:, 1].min(); b1 = X[5][:, 1].max()
def cevre(v, f_): k = np.clip(np.digitize(aci(v), kut) - 1, 0, nb - 1); r = np.array([f_(yar(v)[k == j]) if (k == j).any() else np.nan for j in range(nb)]); m = np.isnan(r); r[m] = np.interp(np.flatnonzero(m), np.flatnonzero(~m), r[~m]); return r
yel = X[0][(X[0][:, 1] > b1) & (X[0][:, 1] < b1 + .03)]; alt_ = np.concatenate([X[i][(X[i][:, 1] > b0 - .01) & (X[i][:, 1] < b1 + .01)] for i in (3, 4, 12)]); ic_, dis_ = cevre(X[5], np.min), cevre(X[5], np.max); hed = np.maximum(cevre(yel, np.max) + .013, cevre(alt_, np.max) + .010 + (dis_ - ic_)); kay_ = gaussian_filter1d(np.clip(dis_ - hed, 0, .05), 2, mode="wrap"); print("ETEK bandı içeri mm", (kay_ * 1000).round(0)[::6])
or_ = (kut[1:] + kut[:-1]) / 2; dr = np.interp(aci(X[5]), or_, kay_, period=2 * np.pi); X[5] = X[5] - np.c_[X[5][:, 0], np.zeros(len(dr)), X[5][:, 2]] / yar(X[5])[:, None] * dr[:, None]; dr = np.interp(aci(X[43]), or_, kay_, period=2 * np.pi); X[43][:, 2] -= dr
F = X[34]; ty = np.linspace(F[:, 1].min(), F[:, 1].max(), 70); mx = np.array([np.median(F[np.abs(F[:, 1] - a) < .012, 0]) for a in ty]); mz = np.array([np.max(F[np.abs(F[:, 1] - a) < .012, 2]) for a in ty]); hz = gaussian_filter1d(mz, 7, mode="nearest"); hz = hz + max(0, float((mz - hz).max()) * .5)
for i in (33, 34, 0):
    v = X[i]; dus = (ss(.050, .018, np.abs(v[:, 0])) * (v[:, 2] > .04) * ss(ty[0] - .02, ty[0], v[:, 1]) * ss(ty[-1] + .03, ty[-1], v[:, 1])) if i == 0 else np.ones(len(v)); v[:, 2] += np.interp(v[:, 1], ty, hz - mz) * dus
    if i: v[:, 0] -= np.interp(v[:, 1], ty, mx)
for i in (0, 5, 33, 34, 43): h[i]["v"] = A.dur(X[i], h[i]["W"])
# ---- bağlama: gövde yalnız bel-göğüs dörtlüsüyle bükülür (köşe başına 4 kemik sınırı fermuarı kırmasın), üstündeki parçalar ağırlığını ondan alır
x0 = A.sim(h[0]["v"], h[0]["W"]); ky = float(np.percentile(np.concatenate([A.sim(h[i]["v"], h[i]["W"]) for i in (23, 24)])[:, 1], 3)); W0 = A.govde_agirligi(x0, h[0]["f"], h[0]["W"], ky); Y0 = K.Yuzey(x0, h[0]["f"]); W0 = W0 / W0.sum(1, keepdims=True)
al0 = lambda q: (lambda r: Y0.al(W0, r[1], r[2]))(Y0.yakin(q))
for L_ in ((27, 28, 29, 37, 67, 68, 69, 70), (30, 31, 32, 38, 71, 72, 73, 74)):                    # cep takımı büyük ölçüde tek parça bükülür
    q = {i: al0(A.sim(h[i]["v"], h[i]["W"])) for i in L_}; ort = np.concatenate([q[i] for i in L_]).mean(0)
    for i in L_: h[i]["W"] = .3 * q[i] + .7 * ort
for i in (33, 34, 43, 13, 20): h[i]["W"] = al0(A.sim(h[i]["v"], h[i]["W"]))
h[0]["W"] = W0; print("BAĞLAMA koltuk altı y %.3f" % ky)
# ---- çıkış
kb = dict(e0=.0012, yum=8, leke=.035, olcek=.18)
for i, a in ((7, "kol_r"), (8, "kol_l")): S.duz(a, i, 2000, cukur=1.25, **kb)
for i, a in ((3, "paca_r"), (4, "paca_l")): S.duz(a, i, 2200, cukur=1.25, **kb)
S.duz("ic", 2, 700, **kb); S.duz("bel", 12, 500, **kb); S.duz("ic_yaka", 6, 700, **kb)
S.kumas("yelek", 0, .006, .02, 4000, cukur=.9, leke=.035, olcek=.16, yum=8, e0=.0016); S.dikis("yelek_dik", 0, ara=.0075)
S.cift("yaka", 1, .004, .8, 1700, leke=.03, olcek=.12, koru=1, cukur=.7); S.duz("yaka_kat", 9, 560, leke=.03, koru=1)
S.duz("etek", 5, 900, leke=.035, olcek=.1, koru=1)
for i in (10, 11): S.kumas("omuz%d" % i, i, .006, .015, 500, leke=.03, olcek=.1); S.dikis("omuzd%d" % i, i)
for i in (35, 36): S.kumas("klapa%d" % i, i, .006, .012, 330, leke=.05, olcek=.1)
for i in (23, 24): S.duz("alt%d" % i, i, 200)
for i in (37, 38): S.duz("cepalt%d" % i, i, 260, leke=.04)
for i in range(27, 33): S.duz("tup%d" % i, i, 210, leke=.05, olcek=.05, cukur=1.2)
for i in (67, 68, 71, 72): S.duz("kusak%d" % i, i, 110, leke=.03)
for i in (69, 70, 73, 74, 64, 65, 66): S.duz("dugme%d" % i, i, 60, cukur=.4, leke=0)
S.duz("ferm_a", 33, 300, leke=0, cukur=.4); S.duz("ferm_b", 34, 300, leke=0, cukur=.4); S.duz("ferm_u", 43, 90, leke=0, cukur=.4)
for i, t in ((13, 420), (20, 360), (21, 330), (22, 330), (25, 240), (26, 240)): S.duz("arma%d" % i, i, t, leke=.03, cukur=.5)
for i in (18, 19): S.kumas("manset%d" % i, i, .004, .012, 420, **kb)
for i in range(14, 18): S.duz("uyluk%d" % i, i, 330, leke=.05, olcek=.04, cukur=1.1, e0=.0009)
for i in range(44, 64): S.duz("sargi%d" % i, i, 135, leke=.05, olcek=.04, cukur=1.1, e0=.0009)
for i in (41, 42): h[i]["c"] = h[i]["c"] * 0 + np.array([.335, .335, .345]) * (h[i]["c"].mean(1, keepdims=True) / h[i]["c"].mean())            # oyunda ters yüz yüzünden hep gölge tonunda (gri) görünen kese: görünen renk
for i in (39, 40, 41, 42): S.duz("kese%d" % i, i, 170, leke=.03, olcek=.05, koru=1)
S.kat = dict(ic=0, bel=2, paca=1, kol=2, ic_yaka=3, alt=4, yelek=5, yaka=7, yaka_kat=8, omuz=8, klapa=9, etek=8, cepalt=6, tup=7, kusak=8, dugme=9, ferm_a=6, ferm_b=7, ferm_u=9, arma=6, yelek_dik=6, omuzd=9, manset=6, uyluk=6, sargi=6, kese=8, sandalet=1, taban=0)
S.sus = ("ferm", "arma", "dugme", "yelek_dik", "omuzd", "kusak", "tup", "cepalt"); S.haric = [("kol", "etek"), ("kol", "alt"), ("omuz", "kol"), ("yaka", "kol"), ("taban", "sandalet"), ("yaka", "omuz"), ("yaka", "klapa"), ("omuz", "klapa"), ("ic", "omuz"), ("ic", "klapa"), ("ic_yaka", "omuz")]
S.ayak(); S.bitir()
