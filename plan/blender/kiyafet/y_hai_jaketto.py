"""ss_hai_jaketto (kaynak: refs/kiyafet2/kira_hatake_12_years_later...): sıfırdan. Koyu gri açık ceket, siyah boğazlı üst, mor kemer, lavanta kot, uylukta sargılı kılıf, parmaksız eldiven, diz çizmesi"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, kit as K, yeni as Y, takim as TK
from kit import ss, nrm
from scipy.ndimage import gaussian_filter1d as g1
g = sys.argv[1] if len(sys.argv) > 1 else "f"; T = Y.Terzi("hai", g); o = T.o; j = T.j; UP = np.array([0, 1.0, 0])
GRI, GRK, SIYAH = np.array([.245, .245, .262]), np.array([.165, .165, .180]), np.array([.105, .105, .118]); KOT, KOTK = np.array([.655, .67, .84]), np.array([.47, .48, .66]); MOR, BEYAZ, LAC = np.array([.32, .25, .36]), np.array([.90, .90, .88]), np.array([.15, .19, .32]); METAL = np.array([.68, .69, .73])
boya = lambda v, f, c, cu=.9, le=.03, ol=.16, yum=8, e0=.0016: TK.boya(v, f, c, cukur=cu, leke=le, olcek=ol, yum=yum, e0=e0)[:, :3]

def giy(ad, vv, ff, cc, n=None): return T.ekle(ad, vv, ff, cc, Y.agirlik_kop(T, vv, kv, kW), n)

# ================================================================ siyah boğazlı üst
v, f = K.sdf_ag(lambda p: T.Y.isaretli(p, 8)[0] - .0050 * o, [-.24, j["Hips"][1] - .04, -.18], [.24, 1.44 * o, .2], h=.0105, yum=1.1, duz=4); d, fi, w = T.Y.isaretli(v, 8)
bz = j["Neck"][1] + (.050 if g == "f" else .040) * o; v, f = K.kes(v, f, bz - v[:, 1] - (.30 if g == "f" else .52) * (v[:, 2] - j["Neck"][2])); v, f = K.kes(v, f, .125 * o - np.abs(v[:, 0])); v, f = K.kes(v, f, v[:, 1] - j["Hips"][1] - .012 * o); v, f = K.en_buyuk(v, f); v = K.kenar_duz(v, f)
Wi = K.agirlik(v, f, T.Y, T.W, 12); carp = [(v, f)]; T.ekle("ic", v, f, boya(v, f, SIYAH, .5), Wi); L = [l for l in K.donguler(f) if v[l][:, 1].mean() > j["Neck"][1]]
if L: kv2 = v; P = Y.yumusat(Y.yeniden(v[max(L, key=len)], 64, True), 2, True); N = nrm((P - P.mean(0)) * [1, .15, 1]); vv, ff, _ = Y.supur(P, N, np.tile(-UP, (64, 1)), Y.yuvar(.0058, .030 * o, .0026) - [.0020, .002], True); T.ekle("bogaz", vv, ff, SIYAH * 1.12, Y.agirlik_kop(T, vv, v, Wi))

# ================================================================ lavanta kot (tek parça)
diz = j["LeftLowerLeg"][1]; bel = j["Hips"][1] + .052 * o
kb = T.govde_boru(j["LeftUpperLeg"][1] - .01, bel + .02, lambda y, A: .0075 * o, sark=.06)
def alan2(p):
    d, fi, w = T.Y.isaretli(p, 8); y = p[:, 1]; return Y.smin(d - (.0075 + .006 * ss(.80 * o, .62 * o, y) - .008 * ss(diz + .045, diz - .015, y)) * o, T.boru_uzak(p, kb), .008)
v, f = K.sdf_ag(alan2, [-.27, diz - .13, -.2], [.27, bel + .03, .2], h=.0098, yum=1.3, duz=5); v, f = K.kes(v, f, bel - v[:, 1]); v, f = K.kes(v, f, v[:, 1] - diz + .075 * o); v, f = K.en_buyuk(v, f); v = K.kenar_duz(v, f)
# kıvrım: diz üstünde çizmeye yığılan yatay katlar, kasıktan yayılan çizgiler (benzetim iki bacak arasında patlıyor)
n = K.normaller(v, f); x, y, z = v.T; ba = np.where(x > 0, 1, -1); lx = x - ba * np.interp(y, [diz, j["LeftUpperLeg"][1]], [abs(j["LeftLowerLeg"][0]), abs(j["LeftUpperLeg"][0])]); an = np.arctan2(lx * ba, z); sirt = lambda q: np.abs(np.sin(q)) ** .7 * 2 - 1
h = .0030 * np.exp(-((y - diz - .035 * o) / .030) ** 2) * sirt(y * 95 + .8 * np.sin(an * 2 + ba) + .5 * np.sin(an * 3)) * (.55 + .45 * np.cos(an * 1.0 + 2.6))
kc = np.array([0, j["LeftUpperLeg"][1] - .055 * o]); r_ = np.hypot(x, y - kc[1]); th = np.arctan2(y - kc[1], np.abs(x)); h += .0013 * ss(.02, .05, r_) * ss(.15, .07, r_) * np.where(z > 0, 1, .7) * np.cos((th - .1) * 9.0) * ss(-.9, -.4, th) * ss(1.2, .8, th)
v = v + n * (h * o)[:, None]; v = K.duzle(v, f, 1); d, _, _ = T.Y.isaretli(v, 8); print("kot: en derin mm", (d.min() * 1000).round(1)); Wk = K.agirlik(v, f, T.Y, T.W, 16); carp.append((v, f)); kk = ss(.17 * o, .07 * o, np.hypot(v[:, 0], v[:, 1] - kc[1]))[:, None]; T.ekle("kot", v, f, boya(v, f, KOT, .45) * (1 - kk) + boya(v, f, KOT, .10, .006, yum=14) * kk, Wk); Yk = K.Yuzey(v, f); kv, kW = v, Wk
# yan dikiş, ön fermuar kapağı, cepler
for sg in (1, -1):
    Q = Y.kesit(v, f, np.where(v[:, 0] * sg > .05, v[:, 2] + .004 - .02 * ss(.6, .9, v[:, 1]), -1)); Q = [q[0] for q in Q if np.ptp(q[0][:, 1]) > .2]
    if Q: q = max(Q, key=lambda q: q[:, 0].mean() * sg); vv, ff, _ = Y.serit(Yk, q, .0030, .0010, yum=2, adim=.013); giy("yan", vv, ff, KOTK)
    at = lambda a, yy: (lambda d: np.array([0, yy, 0]) + d * (.5 - Yk.isin(np.array([[0, yy, 0]]) + d * .5, -d[None], .5)[0][0]))(np.array([np.sin(np.radians(a)), 0, np.cos(np.radians(a))]))
    Q = np.array([at(sg * a, bel - y_ * o) for a, y_ in ((30, .022), (36, .040), (46, .058), (60, .066), (76, .068))]); vv, ff, _ = Y.serit(Yk, Q, .0036, .0013, yum=1.5); giy("oncep", vv, ff, KOTK)
    Q = np.array([at(sg * a, bel - y_ * o) for a, y_ in ((128, .058), (158, .066), (157, .125), (146, .142), (133, .118), (128, .058))]); vv, ff, _ = Y.serit(Yk, Q, .0036, .0013, yum=1.0); giy("arkacep", vv, ff, KOTK); Q = np.array([at(sg * a, bel - y_ * o) for a, y_ in ((127, .076), (143, .092), (158, .084))]); vv, ff, _ = Y.serit(Yk, Q, .0030, .0012, yum=1.0); giy("kapak", vv, ff, KOTK)
Q = np.array([at(a, bel - y_ * o) for a, y_ in ((0, .012), (0, .06), (0, .095))]); vv, ff, _ = Y.serit(Yk, Q, .0036, .0013); giy("fly", vv, ff, KOTK); Q = np.array([at(a, bel - y_ * o) for a, y_ in ((16, .012), (15, .06), (9, .088), (1, .097))]); vv, ff, _ = Y.serit(Yk, Q, .0026, .0011); giy("fly2", vv, ff, KOTK)
# ---- kemer + toka + köprüler
by = bel - .012 * o; vv, ff, no, P, N = Y.halka(T, Yk, np.array([0, by, 0]), UP, .026 * o, .0050, na=96, ic=.003); giy("kemer", vv, ff, MOR); carp.append((vv, ff))
i = int(np.argmax(P[:, 2])); X_ = np.array([1.0, 0, 0]); Zz = nrm(N[i][None])[0]
for (dx, dy, bx, by_) in ((0, .0150, .0230, .0022), (0, -.0150, .0230, .0022), (.0208, 0, .0022, .0150), (-.0208, 0, .0022, .0150), (0, 0, .0016, .0140)): vv, ff = Y.kutu(P[i] + X_ * dx * o + UP * dy * o + Zz * .0066, X_, UP, Zz, bx * o, by_ * o, .0018, .0010); giy("toka", vv, ff, METAL)
for a in (32, -32, 92, -92, 180): k = int(np.argmin(np.linalg.norm(P[:, [0, 2]] / np.linalg.norm(P[:, [0, 2]], axis=1)[:, None] - [np.sin(np.radians(a)), np.cos(np.radians(a))], axis=1))); Zk = nrm(N[k][None])[0]; vv, ff = Y.kutu(P[k] + Zk * .0052, nrm(np.cross(UP, Zk)[None])[0], UP, Zk, .0058 * o, .0205 * o, .0018, .0012); giy("kopru", vv, ff, KOT * .92)

# ================================================================ uyluk kılıfı (sağ)
a, b = j["RightUpperLeg"], j["RightLowerLeg"]; ek = nrm((b - a)[None])[0]; at_ = lambda t: a + (b - a) * t
for i, (t_, e1, e2, en) in enumerate(((.290, .05, .06, .021), (.335, -.07, -.03, .022), (.375, .04, .05, .020), (.505, -.05, .05, .021), (.550, .06, -.04, .022), (.592, -.03, .06, .020))): vv, ff, _, _, _ = Y.halka(T, Yk, at_(t_), ek, en * o, .0026 + .0007 * (i % 3), na=60, egim=(e1, e2), ic=.003); giy("sargi", vv, ff, BEYAZ * (1 - .035 * (i % 2)))
vv, ff, _, P, N = Y.halka(T, Yk, at_(.440), ek, .024 * o, .0058, na=60, ic=.004); giy("kayis", vv, ff, LAC)
k = int(np.argmin(P[:, 0] + .25 * np.abs(P[:, 2]))); Zk = nrm((N[k] * [1, 0, 1])[None])[0]; Yv = -ek; Xk = nrm(np.cross(Yv, Zk)[None])[0]; m0 = P[k] + Zk * .017 - Yv * .012 * o; W1 = np.zeros((1, T.W.shape[1])); W1[0, T.P.i("RightUpperLeg")] = 1
def kilif(vv, ff, cc): T.ekle("kilif", vv, ff, cc, np.repeat(W1, len(vv), 0))
kilif(*Y.kutu(m0, Xk, Yv, Zk, .0230 * o, .0620 * o, .0125 * o, .0045), LAC * 1.10); kilif(*Y.kutu(m0 + Yv * .036 * o + Zk * .0045, Xk, Yv, Zk, .0250 * o, .0290 * o, .0112 * o, .0040), LAC * .88); kilif(*Y.kutu(m0 + Yv * .014 * o + Zk * .0165 * o, Xk, Yv, Zk, .0070 * o, .0120 * o, .0018, .0010), LAC * .66); kilif(*Y.kutu(m0 + Yv * .012 * o + Zk * .0185 * o, Xk, Yv, Zk, .0032, .0032, .0016, .0009), METAL)

# ================================================================ diz çizmesi
ay = j["LeftFoot"][1]
def alan3(p):
    d, fi, w = T.Y.isaretli(p, 8); y = p[:, 1]; return d - (.0125 - .0045 * ss(diz - .05, ay + .10, y) + .0090 * ss(ay + .150, ay + .095, y)) * o
v, f = K.sdf_ag(alan3, [-.24, .0, -.2], [.24, diz + .06, .2], h=.0098, yum=1.2, duz=5); v, f = K.kes(v, f, diz - .012 * o - v[:, 1] - .10 * v[:, 2]); v[:, 1] = np.maximum(v[:, 1], -.0045); v, f = K.kes(v, f, T.P.parmak_z - .012 - v[:, 2] + .45 * np.maximum(v[:, 1] - .05, 0)); k_ = K.parcalar(f, len(v)); v = K.kenar_duz(v, f)
W3 = K.agirlik(v, f, T.Y, T.W, 2); c = boya(v, f, SIYAH * 1.1, .8); T.ekle("cizme", v, f, c, W3); kv, kW = v, W3; Yz = K.Yuzey(v, f)
for l in K.donguler(f):
    P = v[l]
    if len(l) < 20: continue
    ust = P[:, 1].mean() > diz - .08
    if not ust: P = Y.yumusat(Y.yeniden(P, 44, True), 1.6, True); q_, fi, w_, _ = Yz.yakin(P); N = nrm(Yz.al(Yz.n, fi, w_)); T_ = nrm(np.roll(P, -1, 0) - np.roll(P, 1, 0)); vv, ff, _ = Y.supur(P, N, nrm(np.cross(N, T_)), Y.yuvar(.0036, .0075, .0014, 2) - [.0018, .0037], True); giy("cizme_burun", vv, ff, SIYAH * 1.45)
    if ust: P = Y.yumusat(Y.yeniden(P, 60, True), 1.5, True); N = nrm((P - P.mean(0)) * [1, 0, 1]); vv, ff, _ = Y.supur(P, N, np.tile(-UP, (60, 1)), Y.yuvar(.0085, .024 * o, .003) - [.0045, .004], True); giy("cizme_agiz", vv, ff, SIYAH * 1.45)

# ================================================================ parmaksız eldiven (gövdenin elinden)
ad = T.P.ad; pw = T.W[:, [i for i, a in enumerate(ad) if ("Intermediate" in a or "Distal" in a)]].sum(1)
for sd, y_ in Y.YON.items():
    t, d = T.kol_t(T.v, sd); v, f, W_, n = K.kes(T.v, T.f, np.where((T.v[:, 0] * y_ > .1) & (T.kolW > .5), np.minimum((t - 1.90) * .2, (.45 - pw) * .03), -1), T.W, T.n); n = nrm(n); v2 = v + n * .0046; V2, F2, src, ast = K.kenarla(v2, f, .0026, .006); T.ekle("eldiven", V2, F2, np.where((ast > .2)[:, None], SIYAH * .8, SIYAH * 1.2), W_[src])
# ================================================================ ceket
etek = j["Hips"][1] + .010 * o; bilek = 1.95; BY = .036 * o                                    # BY: etek lastiği boyu (gövde etek+BY'de biter)
B = T.govde_boru(etek - .03, 1.19 * o, lambda y, A: (.019 + .008 * ss(.2, -.6, np.cos(A)) * ss(1.24 * o, 1.05 * o, y) + .006 * ss(1.05 * o, .93 * o, y)) * o, sark=.13)
def alan(p):
    d, fi, w = T.Y.isaretli(p, 8); kw = T.Y.al(T.kolW, fi, w); tl, _ = T.kol_t(p, "Left"); tr, _ = T.kol_t(p, "Right"); t = np.where(p[:, 0] > 0, tl, tr)
    return Y.smin(d - (.012 + kw * (.006 + .005 * ss(.2, .9, t) - .002 * ss(1.0, 1.5, t) + .003 * ss(1.5, 2.0, t))) * o, T.boru_uzak(p, B), .012)
v, f = K.sdf_ag(alan, [-.62, etek - .05, -.25], [.62, 1.42 * o, .27], h=.0092, yum=1.5, duz=6)
yk = j["Neck"][1] - .008 * o; yaka = lambda p: (yk - p[:, 1]) - .60 * (p[:, 2] - j["Neck"][2])      # yaka dikişi: arkada yüksek, önde alçak düzlem
ac = lambda y: (.022 + .020 * ss(1.0 * o, 1.22 * o, y)) * o                                     # ön açıklığın yarısı
v, f = K.kes(v, f, yaka(v)); v, f = K.kes(v, f, v[:, 1] - etek - BY)
for sd in Y.YON: t, d = T.kol_t(v, sd); v, f = K.kes(v, f, np.where((v[:, 0] * Y.YON[sd] > .1) & (d < .12), (bilek - t) * .2, .05))
v, f = K.kes(v, f, np.where(v[:, 2] > 0, np.abs(v[:, 0]) - ac(v[:, 1]), .05)); v, f = K.en_buyuk(v, f); v = K.kenar_duz(v, f, sig=.008)
# kumaş fazlası: kolda dirsek + bilek üstü yığılır, gövdede belin üstü lastiğe doğru
rest = v.copy()
for sd, y_ in Y.YON.items():
    a, b, c = j[sd + "UpperArm"], j[sd + "LowerArm"], j[sd + "Hand"]; t, d = T.kol_t(v, sd); m = (v[:, 0] * y_ > .06) & (d < .12); L1, L2 = np.linalg.norm(b - a), np.linalg.norm(c - b); u = np.where(t < 1, t * L1, L1 + (t - 1) * L2); s_ = np.linspace(-.05, L1 + L2 + .03, 200); yg = .04 + .24 * np.exp(-((s_ - L1) / .055) ** 2) + .26 * np.exp(-((s_ - L1 - L2 + .05) / .05) ** 2); yg[s_ < .03] = 0; ek = np.interp(u, s_, np.r_[0, np.cumsum(yg[1:] * np.diff(s_))]); D = np.where((t < 1)[:, None], nrm((b - a)[None]), nrm((c - b)[None])); rest += np.where(m[:, None], D * ek[:, None], 0)
yg = ss(1.12 * o, 1.0 * o, v[:, 1]) * (np.abs(v[:, 0]) < .3); kt = np.minimum(*[np.where(v[:, 0] * y_ > .1, T.kol_t(v, sd)[1], 9) for sd, y_ in Y.YON.items()]); gv = 1 - ss(.03, .09, .13 - kt); rest[:, 1] -= .035 * np.maximum(1.10 * o - v[:, 1], 0) * gv
pin = np.zeros(len(v)); pin[np.abs(yaka(v)) < .012] = 1; pin = np.maximum(pin, ss(etek + BY + .016, etek + BY + .003, v[:, 1]))
pin = np.maximum(pin, .85 * ((v[:, 2] > 0) & (np.abs(v[:, 0]) - ac(v[:, 1]) < .012)))          # ön kenar düz iner, içeri kıvrılmaz
for sd, y_ in Y.YON.items(): t, d = T.kol_t(v, sd); pin = np.maximum(pin, np.where((v[:, 0] * y_ > .1) & (d < .12), ss(bilek - .09, bilek - .02, t), 0))
w = T.sim("ceket", v, f, rest, pin, carp, kare=34, egil=.9, ger=22, mes=.004); d, _, _ = T.Y.isaretli(w, 8); print("ceket benzetim: en derin mm", (d.min() * 1000).round(1))
ks = v.copy(); v = K.duzle(w, f, 10)          # ks: kesim çizgilerinin (yaka, ön, etek) tanındığı benzetim öncesi yer
# etek lastiğin üstüne taşar: alt 5 cm dışa kabarır, en altta içeri döner
n = K.normaller(v, f); yt = nrm(n * [1, 0, 1]); a_ = v[:, 1] - etek - BY; m = np.where(np.minimum(*[np.where(v[:, 0] * y_ > .1, T.kol_t(v, sd)[1], 9) for sd, y_ in Y.YON.items()]) > .075, 1, 0); v = v + yt * (m * (.007 * np.exp(-((a_ - .022) / .016) ** 2) - .003 * ss(.010, 0, a_)))[:, None]
Yc = K.Yuzey(v, f); L = K.donguler(f)[0] if len(K.donguler(f)[0]) > 200 else max(K.donguler(f), key=len); Pk = v[L]
W0 = K.agirlik(v, f, T.Y, T.W, 24); kv, kW = v.copy(), W0
# kenar döngüsü: yaka / sol ön / etek / sağ ön
yak = Y.bol_dongu(L, np.abs(yaka(ks[L])) < .004)[0]; yak = max(yak, key=len); etl = max(Y.bol_dongu(L, np.abs(ks[L][:, 1] - etek - BY) < .004)[0], key=len)
V2, F2, src, ast = K.kenarla(v, f, .0045, .035); c = boya(v, f, GRI, .30, .010, yum=12)[src]; c = np.where((ast > .6)[:, None], GRI * .62, c); T.ekle("ceket", V2, F2, c, W0[src])
# ---- etek lastiği: yivli bant
P = Y.yumusat(Y.yeniden(v[etl], 200), 6); T_ = nrm(np.gradient(P, axis=0)); N = nrm(np.cross(T_, UP)); N *= np.sign((N * (P - P.mean(0))).sum(1)).mean() or 1; N = nrm(N); P = P + UP * .006; ri = .5 + .5 * np.cos(np.arange(200) * np.pi); pr = np.stack([Y.yuvar(.0075, BY + .006, .003, 2) + 0 for _ in range(200)]); pr[:, :, 0] = np.where(pr[:, :, 0] > .003, pr[:, :, 0] - .0014 * ri[:, None], pr[:, :, 0]) - .003
vb, fb, no = Y.supur(P, N, np.tile(-UP, (200, 1)), pr); giy("lastik", vb, fb, GRK * (1.10 - .22 * ri[no])[:, None])
# ---- manşet
for sd in Y.YON:
    mb = j[sd + "Hand"]; ek = nrm((mb - j[sd + "LowerArm"])[None])[0]; mer = j[sd + "LowerArm"] + (mb - j[sd + "LowerArm"]) * (bilek - 1 - .055); vv, ff, no, _, _ = Y.halka(T, Yc, mer, ek, .026 * o, .0030, na=56, ic=.004); giy("manset", vv, ff, GRK)
# ---- yaka: dik başlar, dışa ve öne doğru açılır; uçları sivri
P = Y.yumusat(Y.yeniden(v[yak], 72), 2.0); P = P if P[0, 0] > 0 else P[::-1]; u = np.abs(np.linspace(-1, 1, 72)); T_ = nrm(np.gradient(P, axis=0)); mer = np.array([0, 0, j["Neck"][2] - .005]); dis = nrm((P - mer) * [1, 0, 1]); ha = (.046 + .020 * ss(.45, 1.0, u)) * o; ya = np.radians(14 + 34 * ss(.35, 1.0, u)); q = np.linspace(0, 1, 11); G = np.zeros((72, 11, 3))
for i, q_ in enumerate(q): a = ya * (.55 + .9 * q_ ** 1.3); G[:, i] = (G[:, i - 1] if i else P - UP * .004) + ((UP * np.cos(a)[:, None] + dis * np.sin(a)[:, None]) * (ha / 10)[:, None] if i else 0)
uc = ss(.82, 1.0, u); G += (np.array([0, 0, 1.0]) * (uc * .012)[:, None])[:, None] * (q ** 1.2)[None, :, None] + np.array([1.0, 0, 0]) * (np.sign(P[:, :1]) * (uc * .016)[:, None])[:, None] * (q ** 1.5)[None, :, None]
vv, ff = Y.levha(G, -.0055); c = boya(vv, ff, GRI, .6, .02); giy("yaka", vv, ff, c); Yy = K.Yuzey(vv, ff)
for k_, en in ((-1, .0),):                                                                   # yaka kenar biyesi
    Pk_ = np.concatenate([G[0, 1:], G[1:-1, -1], G[-1, :0:-1]]); vv, ff, _ = Y.supur(Y.yumusat(Y.yeniden(Pk_, 150), 1.0), nrm(np.tile(UP, (150, 1)) * .5 + np.r_[[dis[int(i)] for i in np.linspace(0, 71, 150)]]), nrm(np.cross(nrm(np.gradient(Y.yeniden(Pk_, 150), axis=0)), UP)), Y.yuvar(.0042, .0042, .0015) - .0021); giy("yaka_biye", vv, ff, GRK)
vv, ff, _ = Y.serit(Yc, P, .0045, .0016, yum=1.0); giy("yaka_dikis", vv, ff, GRK)
# ---- fermuar: iki ön kenar boyunca bant + dişler
on = Y.bol_dongu(L, (ks[L][:, 2] > 0) & (np.abs(np.abs(ks[L][:, 0]) - ac(ks[L][:, 1])) < .004))[0]; on = sorted(on, key=len)[-2:]
for L_ in on:
    P = Y.yumusat(Y.yeniden(v[L_], 84), 5); P = P if P[0, 1] > P[-1, 1] else P[::-1]; sg = np.sign(P[:, 0].mean()); alt = P[-1] - UP * (BY - .002) + (P[-1] - P[-2]) * 0; P = np.r_[P, alt[None]]; P = Y.yumusat(Y.yeniden(P, 92), 1.0); q_, fi, w_, _ = Yc.yakin(P); N = g1(nrm(Yc.al(Yc.n, fi, w_)), 4, axis=0, mode="nearest"); N = nrm(N); T_ = nrm(np.gradient(P, axis=0)); Bn = nrm(np.cross(N, T_)); Bn = Bn * -np.sign(Bn[:, 0] * sg)[:, None]
    vv, ff, _ = Y.supur(P + N * .0022, N, Bn, Y.yuvar(.0030, .0090, .0012) - [0.0015, .001]); giy("fer_bant", vv, ff, SIYAH * 1.15)
    P2, N2, B2 = (Y.yeniden(q, 40) for q in (P + Bn * .0092 + N * .0022, N, Bn)); vv, ff, _ = Y.supur(P2, nrm(N2), nrm(B2), Y.yuvar(.0032, .0034, .0011, 2) - [.0016, 0]); giy("fer_dis", vv, ff, METAL)          # ince düz metal çizgi (diş diş kesit uzaktan dalgalı görünüyordu)
    # sürgü
    if sg > 0: i = -9; vv, ff = Y.kutu(P[i] + Bn[i] * .010 + N[i] * .005, Bn[i], T_[i], N[i], .0052, .0085, .0024, .0014); giy("surgu", vv, ff, METAL); vv, ff = Y.kutu(P[i] + Bn[i] * .010 + N[i] * .0066 + T_[i] * .019, Bn[i], T_[i], N[i], .0030, .0105, .0011, .0008); giy("surgu2", vv, ff, METAL * .85)
# ---- eğik cepler
for sg in (1, -1):
    Q = []
    for t_ in np.linspace(0, 1, 9):
        a = np.radians(36 + 24 * t_) * sg; yy = etek + BY + (.150 - .115 * t_) * o; d = np.array([np.sin(a), 0, np.cos(a)]); t, fi, _ = Yc.isin(np.array([[0, yy, .01]]), d[None], .5); Q.append(np.array([0, yy, .01]) + d * t[0])
    Q = np.array(Q); vv, ff, _ = Y.serit(Yc, Q, .0150 * o, .0036, yum=1.0, yuk=.0004); giy("cep", vv, ff, GRK); vv, ff, _ = Y.serit(Yc, Q, .0030, .0046, yum=1.0, yuk=.0004); giy("cep_agiz", vv, ff, GRK * .45)
# ---- dikişler: kol evi + kol altı dikişi yerine kol evi ve omuz
for sd, y_ in Y.YON.items():
    t, d = T.kol_t(v, sd); a, b = j[sd + "UpperArm"], j[sd + "LowerArm"]; ax = nrm((nrm((b - a)[None])[0] * .75 + np.array([y_, 0, 0]) * .65)[None])[0]; s_ = np.where(v[:, 0] * y_ > .04, (v - a) @ ax - .004 * o, -1); K_ = [q for q in Y.kesit(v, f, s_) if q[1]]
    if K_: vv, ff, _ = Y.serit(Yc, K_[0][0], .0030, .0011, True, yum=2.5); giy("kolevi", vv, ff, GRK * .8)
Q = Y.kesit(v, f, np.where(v[:, 2] < .02, v[:, 1] - 1.215 * o - .02 * np.cos(v[:, 0] * 18), 1))


ag = {}
for p in T.parca: ag[p['ad']] = ag.get(p['ad'], 0) + len(p['f'])
print('üçgen', sorted(ag.items(), key=lambda q: -q[1])[:16]); T.sade(dict(ceket=6000, kot=2600, cizme=1700, ic=700, eldiven=1700, yaka=700, fer_bant=260, yaka_biye=300, cizme_agiz=240, cizme_burun=150, sargi=150, kayis=160, lastik=900, bogaz=260, kemer=300, manset=180, yan=260, kolevi=160, yaka_dikis=140)); ag = {}
for p in T.parca: ag[p['ad']] = ag.get(p['ad'], 0) + len(p['f'])
print('hafif', sorted(ag.items(), key=lambda q: -q[1])[:22]); T.yaz("ss_hai_jaketto_" + g)
