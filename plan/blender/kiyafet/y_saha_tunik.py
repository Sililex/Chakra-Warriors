"""Saha tuniği (KENDİ TASARIMIMIZ, kaynak çizim yok): önü çapraz kapanan kısa tunik (solgun çivit, ince kül biye), bordo kuşak + yandan düğüm, bol kömür pantolon, uyluk kılıfı, spiral baldır sargısı, siyah kol sargısı.
python y_saha_tunik.py <m|f> [ad]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, kit as K, yeni as Y, takim as TK
from kit import ss, nrm
from scipy.ndimage import gaussian_filter1d as g1
g = sys.argv[1] if len(sys.argv) > 1 else "f"; AD = sys.argv[2] if len(sys.argv) > 2 else "ss_aizome"
T = Y.Terzi("saha", g); o = T.o; j = T.j; UP = np.array([0, 1.0, 0]); X1 = np.array([1.0, 0, 0])
CAM, CAMK = np.array([.205, .245, .345]), np.array([.140, .165, .240]); KUL = np.array([.600, .610, .640]); BORDO = np.array([.400, .120, .140]); TEN = np.array([.9, .72, .58]); KOMUR = np.array([.120, .120, .135]); ARDUVAZ = np.array([.190, .195, .215]); SARGI = np.array([.830, .790, .700]); DERI = np.array([.150, .145, .155]); METAL = np.array([.68, .69, .73])
def boya(v, f, c, cu=.35, le=.012, ol=.16, yum=12, e0=.0016): return TK.boya(v, f, c, cukur=cu, leke=le, olcek=ol, yum=yum, e0=e0)[:, :3]
kv = kW = None
def giy(ad, vv, ff, cc, n=None): return T.ekle(ad, vv, ff, cc, Y.agirlik_kop(T, vv, kv, kW), n)

# ================================================================ boğazlı iç üst
v, f = K.sdf_ag(lambda p: T.Y.isaretli(p, 8)[0] - .0050 * o, [-.24, j["Hips"][1] - .04, -.18], [.24, 1.44 * o, .2], h=.0105, yum=1.1, duz=4)
bz = j["Neck"][1] + .036 * o; v, f = K.kes(v, f, bz - v[:, 1] - .40 * (v[:, 2] - j["Neck"][2])); v, f = K.kes(v, f, .125 * o - np.abs(v[:, 0])); v, f = K.kes(v, f, v[:, 1] - j["Hips"][1] - .012 * o); v, f = K.en_buyuk(v, f); v = K.kenar_duz(v, f)
Wi = K.agirlik(v, f, T.Y, T.W, 12); carp = [(v, f)]; T.ekle("ic", v, f, boya(v, f, KOMUR), Wi)

# ================================================================ bol pantolon: baldır sargısının üstüne yığılır
diz = j["LeftLowerLeg"][1]; ay = j["LeftFoot"][1]; bel = j["Hips"][1] + .050 * o; pc = diz - .085 * o          # pc: paça (dizin altı)
kb = T.govde_boru(j["LeftUpperLeg"][1] - .01, bel + .02, lambda y, A: .010 * o, sark=.08)
def alan_p(p):
    d, fi, w = T.Y.isaretli(p, 8); y = p[:, 1]; bol = .012 + .020 * ss(.80 * o, .56 * o, y) - .024 * ss(pc + .045 * o, pc + .002 * o, y); return Y.smin(d - bol * o, T.boru_uzak(p, kb), .010)
v, f = K.sdf_ag(alan_p, [-.30, pc - .05, -.24], [.30, bel + .03, .24], h=.0098, yum=1.5, duz=6); v, f = K.kes(v, f, bel - v[:, 1]); v, f = K.kes(v, f, v[:, 1] - pc); v, f = K.en_buyuk(v, f); v = K.kenar_duz(v, f)
n = K.normaller(v, f); x, y, z = v.T; ba = np.where(x > 0, 1, -1); bm = np.interp(y, [ay, diz, j["LeftUpperLeg"][1]], [abs(j["LeftFoot"][0]), abs(j["LeftLowerLeg"][0]), abs(j["LeftUpperLeg"][0])]); an = np.arctan2((x - ba * bm) * ba, z)
h = .0042 * np.exp(-((y - pc - .050 * o) / .034) ** 2) * np.cos((y - pc) / o * 150 + 1.1 * np.sin(an * 2 + ba) + .6 * np.sin(an * 3 + 1)) + .0022 * ss(.95 * o, .70 * o, y) * ss(pc + .06, pc + .14, y) * np.cos(an * 3 + 5 * (y - diz) / o)
v = v + n * (h * o)[:, None]; v = K.duzle(v, f, 2); Wp = K.agirlik(v, f, T.Y, T.W, 18); carp.append((v, f)); T.ekle("pant", v, f, boya(v, f, ARDUVAZ), Wp); Yp = K.Yuzey(v, f); kv, kW = v, Wp; vp, fp = v, f
for sg in (1, -1):                                                                                  # yan dikiş + diz yaması dikişi
    Q = [q[0] for q in Y.kesit(v, f, np.where(v[:, 0] * sg > .05, v[:, 2] + .004, -1)) if np.ptp(q[0][:, 1]) > .2]
    if Q: q = max(Q, key=lambda q: q[:, 0].mean() * sg); vv, ff, _ = Y.serit(Yp, q, .0032, .0011, yum=2.5, adim=.013); giy("yan", vv, ff, ARDUVAZ * .62)
    kn = j[("Left" if sg > 0 else "Right") + "LowerLeg"]; Q = []
    for a_, dy in ((-52, .060), (0, .070), (52, .060), (60, .0), (52, -.050), (0, -.058), (-52, -.050), (-60, .0)): d_ = np.array([np.sin(np.radians(a_)), 0, np.cos(np.radians(a_))]); m_ = kn + UP * (dy + .012) * o; t, _, _ = Yp.isin(m_[None], d_[None], .3); Q.append(m_ + d_ * t[0])
    if np.isfinite(Q).all(): vv, ff, _ = Y.serit(Yp, np.array(Q), .0038, .0014, True, yum=1.2); giy("yama", vv, ff, ARDUVAZ * .62)

# ================================================================ uyluk kılıfı (sağ): iki kat sargı + kayış + kese
a, b = j["RightUpperLeg"], j["RightLowerLeg"]; ek = nrm((b - a)[None])[0]
for i, (t_, e1, e2) in enumerate(((.50, .05, .04), (.57, -.05, .02), (.64, .03, -.05))): vv, ff, _, P, N = Y.halka(T, Yp, a + (b - a) * t_, ek, .030 * o, .0032 + .0006 * i, na=60, egim=(e1, e2), ic=.003); giy("bant", vv, ff, SARGI * (1 - .05 * (i % 2)))
vv, ff, _, P, N = Y.halka(T, Yp, a + (b - a) * .57, ek, .013 * o, .0062, na=60, ic=.003); giy("bant", vv, ff, KOMUR)
k = int(np.argmin(P[:, 0] + .25 * np.abs(P[:, 2]))); Zk = nrm((N[k] * [1, 0, 1])[None])[0]; Yv = -ek; Xk = nrm(np.cross(Yv, Zk)[None])[0]; m0 = P[k] + Zk * .017; W1 = np.zeros((1, T.W.shape[1])); W1[0, T.P.i("RightUpperLeg")] = 1
for q, cc in ((Y.kutu(m0, Xk, Yv, Zk, .0225 * o, .0480 * o, .0115 * o, .0045), KOMUR * 1.25), (Y.kutu(m0 + Yv * .028 * o + Zk * .0040, Xk, Yv, Zk, .0240 * o, .0215 * o, .0108 * o, .0040), KOMUR * .95), (Y.kutu(m0 + Yv * .012 * o + Zk * .0170 * o, Xk, Yv, Zk, .0045, .0045, .0018, .0012), METAL)): T.ekle("kilif", q[0], q[1], cc, np.repeat(W1, len(q[0]), 0))

# ================================================================ spiral baldır sargısı (oyundaki çorap + bilek kayışını örter)
def alan_s(p):
    d, fi, w = T.Y.isaretli(p, 8); y = p[:, 1]; b_ = np.where(p[:, 0] > 0, 1, -1); bm = np.interp(y, [ay, diz], [abs(j["LeftFoot"][0]), abs(j["LeftLowerLeg"][0])]); an = np.arctan2((p[:, 0] - b_ * bm) * b_, p[:, 2]); fz = ((y / o + .0060 * an) / .046) % 1.0
    return d - (.0088 + .0072 * ss(ay + .150, ay + .095, y) + .0040 * fz) * o
v, f = K.sdf_ag(alan_s, [-.24, ay - .01, -.2], [.24, pc + .05, .2], h=.0056, yum=.6, duz=1); v, f = K.kes(v, f, pc + .016 * o - v[:, 1]); v, f = K.kes(v, f, v[:, 1] - ay - .012 * o); v, f = K.en_buyuk(v, f, en_az=.4); v = K.kenar_duz(v, f)
b_ = np.where(v[:, 0] > 0, 1, -1); an = np.arctan2((v[:, 0] - b_ * np.interp(v[:, 1], [ay, diz], [abs(j["LeftFoot"][0]), abs(j["LeftLowerLeg"][0])])) * b_, v[:, 2]); fz = ((v[:, 1] / o + .0060 * an) / .046) % 1.0
Ws = K.agirlik(v, f, T.Y, T.W, 6); T.ekle("sargi", v, f, SARGI * (1 - .16 * np.exp(-(np.minimum(fz, 1 - fz) / .085) ** 2))[:, None], Ws)

# ================================================================ çapraz tunik
etek = j["LeftUpperLeg"][1] - .012 * o; kb_ = 1.12                                                      # kb_: kol boyu (dirseğin az altı)
belY = j["Hips"][1] + .085 * o
B = T.govde_boru(etek - .03, 1.19 * o, lambda y, A: (.013 + .020 * ss(belY, etek, y)) * o, sark=.10)
def alan_t(p):
    d, fi, w = T.Y.isaretli(p, 8); kw = T.Y.al(T.kolW, fi, w); tl, _ = T.kol_t(p, "Left"); tr, _ = T.kol_t(p, "Right"); t = np.where(p[:, 0] > 0, tl, tr)
    return Y.smin(d - (.0105 + kw * (.006 + .012 * ss(.25, 1.1, t))) * o, T.boru_uzak(p, B), .012)
v, f = K.sdf_ag(alan_t, [-.52, etek - .05, -.27], [.52, 1.42 * o, .29], h=.0092, yum=1.5, duz=6)
yk = j["Neck"][1] - .006 * o; vy = 1.150 * o                                                                          # V yaka: ucu göğüste, sola kaymış
capr = lambda p: p[:, 0] - (-.030 * o + .62 * (p[:, 1] - vy))                                            # çapraz çizgi: sol omuzdan sağ kalçaya; > 0 sol yan
def yaka(p):
    q = (yk - p[:, 1]) - .35 * (p[:, 2] - j["Neck"][2]); on = np.where(p[:, 2] > j["Neck"][2] - .02, np.maximum(np.abs(p[:, 0] + .030 * o * ss(1.30 * o, vy, p[:, 1])) - .62 * (p[:, 1] - vy), vy - p[:, 1]), .05); return np.minimum(q, on)
v, f = K.kes(v, f, yaka(v)); v, f = K.kes(v, f, v[:, 1] - etek - .018 * o * np.cos(np.arctan2(v[:, 0], v[:, 2]) * 2))
for sd in Y.YON: t, d = T.kol_t(v, sd); v, f = K.kes(v, f, np.where((v[:, 0] * Y.YON[sd] > .1) & (d < .14), (kb_ - t) * .2, .05))
yr = lambda p: np.where((np.abs(p[:, 0]) > .06) & (p[:, 1] < etek + .075 * o), np.abs(p[:, 2] - .004) - .006 * o - .10 * np.maximum(etek + .07 * o - p[:, 1], 0), .05)      # yan yırtmaç
v, f = K.kes(v, f, yr(v)); v, f = K.en_buyuk(v, f); v = K.kenar_duz(v, f, sig=.008)
rest = v.copy()
for sd, y_ in Y.YON.items(): a, b, c = j[sd + "UpperArm"], j[sd + "LowerArm"], j[sd + "Hand"]; t, d = T.kol_t(v, sd); m = (v[:, 0] * y_ > .06) & (d < .14); L1 = np.linalg.norm(b - a); rest += np.where(m[:, None], nrm((b - a)[None]) * (.10 * L1 * ss(.45, 1.1, t))[:, None], 0)
gv = np.where(np.minimum(*[np.where(v[:, 0] * y_ > .1, T.kol_t(v, sd)[1], 9) for sd, y_ in Y.YON.items()]) > .09, 1, 0); rest[:, 1] -= .05 * np.maximum(1.10 * o - v[:, 1], 0) * ss(etek, belY, v[:, 1]) * gv
pin = np.zeros(len(v)); pin[np.abs(yaka(v)) < .012] = 1; pin = np.maximum(pin, np.exp(-((v[:, 1] - belY) / (.020 * o)) ** 2) * gv)
for sd, y_ in Y.YON.items(): t, d = T.kol_t(v, sd); pin = np.maximum(pin, np.where((v[:, 0] * y_ > .1) & (d < .14), .8 * ss(kb_ - .10, kb_ - .02, t), 0))
w = T.sim("tunik", v, f, rest, pin, carp, kare=34, egil=.9, ger=22, mes=.004); d, _, _ = T.Y.isaretli(w, 8); print("tunik benzetim: en derin mm", (d.min() * 1000).round(1))
ks = v.copy(); v = K.duzle(w, f, 10); Yt = K.Yuzey(v, f); Wt = K.agirlik(v, f, T.Y, T.W, 24); kv, kW = v.copy(), Wt
V2, F2, src, ast = K.kenarla(v, f, .0042, .030); c = boya(v, f, CAM)[src]; c = np.where((ast > .6)[:, None], CAMK * .8, c); T.ekle("tunik", V2, F2, c, Wt[src])
# ---- üstte kalan ön yan: çapraz çizginin solu, gövdeden 5 mm dışarıda ikinci kat
n = K.normaller(v, f); s_ = np.where((v[:, 2] > .0) & (np.abs(v[:, 0]) < .125 * o), np.minimum(capr(ks), .12 * o - np.abs(ks[:, 0])), -1); po, fo, no_, wo = K.kes(v, f, s_, n, Wt); po, fo, no_, wo = K.en_buyuk(po, fo, no_, wo)
fd = ss(.0, .045, .12 * o - np.abs(po[:, 0])) * ss(.0, .03, po[:, 2]); po = K.kenar_duz(po + nrm(no_) * (-.0050 + .0096 * fd)[:, None], fo); V2, F2, src, ast = K.kenarla(po, fo, .0030, .008); T.ekle("on_kat", V2, F2, np.where((ast > .6)[:, None], CAMK, boya(po, fo, CAM)[src]), wo[src]); Yo = K.Yuzey(po, fo)
# ---- hardal kenar şeridi: yaka + çapraz ön + etek + kol ağzı
for l in K.donguler(f):
    P = v[l]
    if len(l) < 24: continue
    vv, ff, _ = Y.serit(Yt, P, .0120 * o if np.abs(yaka(ks[l])).mean() < .006 else .0065 * o, .0098 if np.abs(yaka(ks[l])).mean() < .006 else .0046, True, yum=2.0); giy("biye", vv, ff, KUL)
Q = [q[0] for q in Y.kesit(v, f, np.where((v[:, 2] > 0) & (ks[:, 1] < vy + .006), capr(ks), 1)) if np.ptp(q[0][:, 1]) > .1]
if Q: q = max(Q, key=len); vv, ff, _ = Y.serit(Yt, q, .0120 * o, .0106, yum=3.0); giy("capraz", vv, ff, KUL)
for sd, y_ in Y.YON.items():                                                                              # kol evi dikişi
    a, b = j[sd + "UpperArm"], j[sd + "LowerArm"]; ax = nrm((nrm((b - a)[None])[0] * .75 + X1 * y_ * .65)[None])[0]; K_ = [q for q in Y.kesit(v, f, np.where(v[:, 0] * y_ > .04, (v - a) @ ax - .006 * o, -1)) if q[1]]
    if K_: vv, ff, _ = Y.serit(Yt, K_[0][0], .0032, .0012, True, yum=2.5); giy("kolevi", vv, ff, CAMK * .8)

# ================================================================ kuşak: üç kat, hardal kordon, solda düğüm + iki uç
for i, (dy, en, kal, eg) in enumerate(((.020, .030, .0112, (.012, .008)), (-.004, .031, .0128, (-.010, .012)), (-.026, .028, .0108, (.010, -.012)))): vv, ff, no, P, N = Y.halka(T, Yt, np.array([0, belY + dy * o, 0]), UP, en * o, kal, na=88, egim=eg, ic=.004); giy("kusak", vv, ff, BORDO * (1.0 - .12 * (i == 1)))
vv, ff, no, P, N = Y.halka(T, Yt, np.array([0, belY - .002 * o, 0]), UP, .0095 * o, .0172, na=88, ic=.003); giy("kordon", vv, ff, KOMUR)
k = int(np.argmin(np.linalg.norm(nrm(P * [1, 0, 1]) - np.array([np.sin(np.radians(48)), 0, np.cos(np.radians(48))]), axis=1))); Z_ = nrm((N[k] * [1, 0, 1])[None])[0]; X_ = np.cross(UP, Z_); D = P[k] + Z_ * .014
vv, ff = Y.kutu(D, X_, UP, Z_, .0125 * o, .0135 * o, .0085, .0055); giy("dugum", vv, ff, BORDO * 1.05)
for sx, L_, eg in ((-1, .120, .16), (1, .150, .05)):
    u = np.linspace(0, 1, 14); M = D + np.outer(u, -UP * L_ * o) + X_ * (sx * .007 + sx * eg * .10 * u)[:, None] * o + Z_ * (.004 + .010 * np.sin(u * np.pi * .8))[:, None]; G = np.stack([M + X_ * q * .0095 * o for q in (-1, -.35, .35, 1)], 1); vv, ff = Y.levha(G, .0030); giy("uc", vv, ff, BORDO)
# ---- arka kese (sağ arka)
k = int(np.argmin(np.linalg.norm(nrm(P * [1, 0, 1]) - np.array([np.sin(np.radians(205)), 0, np.cos(np.radians(205))]), axis=1))); Z_ = nrm((N[k] * [1, 0, 1])[None])[0]; X_ = np.cross(UP, Z_); D = P[k] + Z_ * .030 - UP * .030 * o
for q in (Y.kutu(D, X_, UP, Z_, .040 * o, .030 * o, .017, .008) + (DERI,), Y.kutu(D + UP * .014 * o + Z_ * .004, X_, UP, Z_, .0415 * o, .0185 * o, .0165, .007) + (DERI * .82,), Y.kutu(D - UP * .004 * o + Z_ * .0205, X_, UP, Z_, .0050, .0050, .0022, .0014) + (METAL,)): giy("kese", *q)

# ================================================================ deri kolluk + iki kayış
for sd, y_ in Y.YON.items():
    a, b = j[sd + "LowerArm"], j[sd + "Hand"]
    def alan_k(p, sd=sd): d, fi, w = T.Y.isaretli(p, 8); t, u = T.kol_t(p, sd); return d - (.0070 + .0030 * ((t * 7.5) % 1.0)) * o
    lo, hi = np.minimum(a, b) - .07, np.maximum(a, b) + .07; vk, fk = K.sdf_ag(alan_k, lo, hi, h=.0070, yum=1.2, duz=5); t, d = T.kol_t(vk, sd); vk, fk = K.kes(vk, fk, np.where(d < .09, np.minimum(t - 1.26, 1.95 - t) * .2, -1)); vk, fk = K.en_buyuk(vk, fk); vk = K.kenar_duz(vk, fk)
    Wk = K.agirlik(vk, fk, T.Y, T.W, 8); V2, F2, src, ast = K.kenarla(vk, fk, .0030, .010); T.ekle("kolluk", V2, F2, np.where((ast > .5)[:, None], DERI * .7, boya(vk, fk, DERI)[src]), Wk[src]); Yk_ = K.Yuzey(vk, fk); e0, e1 = kv, kW; kv, kW = vk, Wk; ek = nrm((b - a)[None])[0]
    for t_ in (.90,): vv, ff, _, P_, N_ = Y.halka(T, Yk_, a + (b - a) * t_, ek, .0105 * o, .0036, na=44, ic=.002); giy("kayis", vv, ff, KOMUR); i = int(np.argmax((N_ * [y_, 0, .4]).sum(1))); vv, ff = Y.kutu(P_[i] + N_[i] * .0045, nrm(np.cross(ek, N_[i])[None])[0], ek, N_[i], .0062, .0075, .0016, .001); giy("toka", vv, ff, METAL)
    kv, kW = e0, e1
    t, d = T.kol_t(T.v, sd); vt, ft, Wt_, nt = K.kes(T.v, T.f, np.where((T.v[:, 0] * y_ > .1) & (T.kolW > .5), np.minimum(t - .62, 1.36 - t) * .2, -1), T.W, T.n); T.ekle("ten", vt + nrm(nt) * .0006, ft, TEN, Wt_, nrm(nt))          # kumaşın altında gizlenen ten: açıkta kalan dirsek

T.sade(dict(tunik=6200, pant=3400, sargi=4300, ic=700, on_kat=900, kolluk=900, biye=520, capraz=160, kusak=360, kordon=260, yan=200, yama=140, kolevi=160, kayis=130)); ag = {}
for p in T.parca: ag[p["ad"]] = ag.get(p["ad"], 0) + len(p["f"])
print("hafif", sorted(ag.items(), key=lambda q: -q[1])[:20]); T.yaz("%s_%s" % (AD, g))
