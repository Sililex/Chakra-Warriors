"""set_chunin (oyunun ağı) → iyileştirilmiş hâli. Parça numaraları ayir.py tablosundan."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, kit as K, parca as PR, ortak as O
from kit import ss, nrm
from iyi import Is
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
S.kenar_yum(0, 4, lambda q: abs(q[:, 0].mean()) > .05)
for i in (2, 6): S.icine(i, K.Yuzey(h[0]["v"], h[0]["f"]), .006, lambda v: v[:, 1] > S.b("UpperChest")[1] + .02)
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
for i in (21, 22, 25, 26): S.giy(i, Hk, .0015, None, .0010)
for i in (18, 19): S.ince(i, 1, 2, .006)
Hp = S.host(3, 4)
for i in (14, 15, 16, 17): S.sar(i, Hp, .0020)
for i in (39, 40, 66): S.tasi(i, Hp); S.ince(i, 1, 2)
for i in list(range(44, 64)) + [41, 42]: S.ince(i, 1, 2)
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
