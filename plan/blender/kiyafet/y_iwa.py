"""set_iwa_chunin / set_iwa_jonin: Iwa üniforması ANİMEDEN (2026-12-27).
Kaynak: refs/kiyafet/k_iwa2 (Kurotsuchi Part II + Online, Akatsuchi, Tsuchikage muhafızları), refs/kiyafet/eski/Old_Iwa_Flak_Jacket.png.
Ortak tasarım: kızıl boğazlı uzun kollu iç + kızıl pantolon (baldırda biter), baldırdan bileğe FİLE; kahve dolgulu yelek: alçak dik yaka,
omuz yastığı (çıtçıtlı), ön fermuar, belde kalın dolgulu karın ruloları; kahve sandalet. Cep, simge yok.
Jōnin (oyundaki tanım + eski Iwa yeleği): gri-kahve koyu yelek, koyu iç ve pantolon, üç rulo, rulolarda perçin.
python y_iwa.py <m|f> [jonin]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, kit as K, yeni as Y, takim as TK
from kit import ss, nrm
from atolye import At
from scipy.spatial import ConvexHull, cKDTree
from scipy.ndimage import gaussian_filter1d as g1, maximum_filter1d
g = sys.argv[1] if len(sys.argv) > 1 else "m"; JON = len(sys.argv) > 2 and sys.argv[2] == "jonin"; SET = "set_iwa_jonin" if JON else "set_iwa_chunin"; T = Y.Terzi("chunin", g); o = T.o; j = T.j; er = g == "m"; AD = T.P.ad
UP, ON, SOL = np.array([0, 1.0, 0]), np.array([0, 0, 1.0]), np.array([1.0, 0, 0])
YES = np.array([.330, .255, .175]) if JON else np.array([.470, .385, .265]); YESK = YES * .70; LAC = np.array([.520, .150, .150]) if JON else np.array([.600, .205, .165]); LACK = LAC * .72; KIR = np.array([.80, .13, .11]); KIRK = np.array([.40, .045, .05])
SARGI = np.array([.89, .87, .80]); SANDAL = np.array([.30, .245, .18]); FILE = np.array([.15, .14, .14]); TABAN = np.array([.095, .095, .12]); CANTA = np.array([.60, .50, .36]); METAL = np.array([.70, .71, .74])
boya = lambda v, f, c, cu=.9, le=.03, ol=.16, yum=8, e0=.0016, **k: TK.boya(v, f, c, cukur=cu, leke=le, olcek=ol, yum=yum, e0=e0, **k)[:, :3]
bi = lambda k: AD.index(k)


def tek(ad, v, f, c, W=None, n=None): return T.ekle(ad, v, f, c, W, n)


def disa(n, ref):
    """normal ref yönüne baksın"""
    n = np.atleast_2d(n); return np.where(((n * ref).sum(1) < 0)[:, None], -n, n)


def kopya(vv, kv, kW): return Y.agirlik_kop(T, vv, kv, kW)


def ham_sade(v, f, W, hedef, sig=.008):
    """çıplak yüzeyi ÖNCE seyreltir, kenarını yeniden düzeltir: kıvrık kenar ve üstüne oturan ayrıntılar bundan sonra kurulur
    (kıvrık kenarlı parçayı sonradan seyreltmek kenarda kıymık, girdabın altında kabarma yapıyordu)"""
    p = T.ekle("_gecici", v, f, YES, W); T.sade({"_gecici": hedef}); T.parca.remove(p); v2 = K.kenar_duz(p["v"], p["f"], sig=sig); return v2, p["f"], p["W"]


def seyrelt(p, hedef):
    """parçayı şimdi seyreltir: üstüne oturacak ayrıntılar kumaşın SON yüzeyine yapışsın (sonradan seyreltilen kumaş altlarından kayıyordu)"""
    T.sade({p["ad"]: hedef}); return K.Yuzey(p["v"], p["f"]), p["v"], p["W"]


def yon_duzelt(v, f, dis):
    """yüzlerin normali dis yönüne baksın (dis: köşe başına ya da tek vektör)"""
    n = K.normaller(v, f); d = np.broadcast_to(dis, v.shape); return f if (n * d).sum() >= 0 else f[:, ::-1]


# ---------------------------------------------------------------- Konoha girdabı (kendi geometrisi: daire + sarmal + halka)
def girdap(Yz, mer, n2, R, yuk=.0014, ust=None):
    """kırmızı daire (kenarı kumaşa gömülü) + koyu kırmızı sarmal çizgi (merkezden 2 tur, dış halkaya kavuşur) + dış halka. Döner [(ad, v, f, renk)]"""
    n2 = nrm(np.asarray(n2, float)[None])[0]; u0 = UP if ust is None else nrm(np.asarray(ust, float)[None])[0]; y2 = nrm((u0 - n2 * (u0 @ n2))[None])[0]; x2 = np.cross(y2, n2)
    nr, na = 9, 56; rr = np.linspace(0, R, nr)[1:]; A = np.linspace(0, 2 * np.pi, na, endpoint=False) + np.pi / na          # yarım adım: hiçbir örnek sırt orta çizgisine düşmesin
    uv = np.concatenate([[[0, 0]], (rr[:, None, None] * np.stack([np.cos(A), np.sin(A)], -1)[None]).reshape(-1, 2)])
    q, n = At.at(Yz, mer + uv[:, :1] * x2 + uv[:, 1:] * y2, n2, .05); n = disa(n, n2); q = np.r_[q, q[-na:]]; n = np.r_[n, n[-na:]]; h = np.full(len(q), yuk); h[-na:] = -.0020; vd = q + n * h[:, None]
    F = [[0, 1 + k, 1 + (k + 1) % na] for k in range(na)]
    for i in range(nr - 1):
        for k in range(na): a = 1 + i * na + k; b = 1 + i * na + (k + 1) % na; F += [[a, b + na, b], [a, a + na, b + na]]
    F = yon_duzelt(vd, np.array(F), n2); Yd = K.Yuzey(vd, F[:-2 * na] if len(F) > 2 * na else F)
    O = [("girdap", vd, F, KIR)]
    if os.environ.get("DBG_GIRDAP"): dd = Yz.isaretli(vd[:-na], 8)[0]; i = int(dd.argmin()); u_ = vd[i] - mer; print("GIRDAP R %.3f en yakın %.1f mm, açı %.0f°, merkezden %.3f m, 1 mm altı köşe %d / %d" % (R, dd.min() * 1000, np.degrees(np.arctan2(u_ @ y2, u_ @ x2)), np.linalg.norm(u_), (dd < .001).sum(), len(dd)))
    if os.environ.get("DBG_GIRDAP"): rr_ = np.linalg.norm(vd[-2 * na:-na] - mer, axis=1); k_ = int(rr_.argmin()); print("GIRDAP dış halka yarıçap en az %.4f en çok %.4f (R %.4f) en kısa açı %.1f°" % (rr_.min(), rr_.max(), R, np.degrees(A[k_])))
    th = np.linspace(0, 2 * np.pi * 2.05, 260); r = R * .80 * (th / th[-1]) ** .92; ac = th + np.pi * .5
    S = mer + (r * np.cos(ac))[:, None] * x2 + (r * np.sin(ac))[:, None] * y2; Ss, _ = At.at(Yd, S[3:], n2, .03)
    vv, ff, _ = Y.serit(Yd, Ss, R * .085, .0007, adim=R * .12, yum=1.2); O.append(("girdap_cizgi", vv, ff, KIRK))
    C = mer + (R * .82 * np.cos(A))[:, None] * x2 + (R * .82 * np.sin(A))[:, None] * y2; Cs, _ = At.at(Yd, C, n2, .03); vv, ff, _ = Y.serit(Yd, Cs, R * .075, .0007, True, adim=R * .12, yum=1.0); O.append(("girdap_cizgi", vv, ff, KIRK))
    return O


# ================================================================ 1) lacivert üst: boğazlı, uzun kollu (kol kırışığı Blender kumaş benzetiminden)
ic_alt = j["Hips"][1] - .015 * o; bilek = 1.95; zn = j["Neck"][2]
Bi = T.govde_boru(ic_alt - .03, j["UpperChest"][1], lambda y, A: .0055 * o, sark=.25)
def alan_ic(p):
    d, fi, w = T.Y.isaretli(p, 8); kw = T.Y.al(T.kolW, fi, w); tl, _ = T.kol_t(p, "Left"); tr, _ = T.kol_t(p, "Right"); t = np.where(p[:, 0] > 0, tl, tr)
    return Y.smin(d - (.0050 + kw * (.0035 + .0065 * ss(.25, 1.0, t) + .0030 * ss(1.3, 1.9, t))) * o, T.boru_uzak(p, Bi), .010)
v, f = K.sdf_ag(alan_ic, [-.62, ic_alt - .04, -.22], [.62, j["Neck"][1] + .10 * o, .22], h=.0090, yum=1.3, duz=5)
bz = j["Neck"][1] + (.052 if er else .056) * o; bogaz = lambda p: bz - p[:, 1] - .60 * np.maximum(p[:, 2] - zn, 0) - .20 * np.minimum(p[:, 2] - zn, 0)
v, f = K.kes(v, f, bogaz(v)); v, f = K.kes(v, f, v[:, 1] - ic_alt)
for sd in Y.YON: t, d = T.kol_t(v, sd); v, f = K.kes(v, f, np.where((v[:, 0] * Y.YON[sd] > .1) & (d < .12), (bilek - t) * .2, .05))          # jōnin: tek kızıl kol (sol), sağ kol çıplak, omuzda kısa ağız
v, f = K.en_buyuk(v, f); v = K.kenar_duz(v, f, sig=.008)
rest = v.copy()
for sd, y_ in Y.YON.items():                                                                     # dirsekte ve bilek üstünde kumaş fazlası → kırışık
    a, b, c = j[sd + "UpperArm"], j[sd + "LowerArm"], j[sd + "Hand"]; t, d = T.kol_t(v, sd); m = (v[:, 0] * y_ > .06) & (d < .12); L1, L2 = np.linalg.norm(b - a), np.linalg.norm(c - b); u = np.where(t < 1, t * L1, L1 + (t - 1) * L2)
    s_ = np.linspace(-.05, L1 + L2 + .03, 200); yg = .03 + .20 * np.exp(-((s_ - L1) / .050) ** 2) + .24 * np.exp(-((s_ - L1 - L2 + .045) / .045) ** 2); yg[s_ < .03] = 0; ek = np.interp(u, s_, np.r_[0, np.cumsum(yg[1:] * np.diff(s_))])
    D = np.where((t < 1)[:, None], nrm((b - a)[None]), nrm((c - b)[None])); rest += np.where(m[:, None], D * ek[:, None], 0)
pin = np.zeros(len(v)); pin[np.abs(bogaz(v)) < .012] = 1; pin = np.maximum(pin, ss(ic_alt + .05, ic_alt + .01, v[:, 1])); pin = np.maximum(pin, .75 * ((T.Y.al(T.kolW, *T.Y.isaretli(v, 8)[1:]) < .2) & (v[:, 1] < j["UpperChest"][1] - .02)))
for sd, y_ in Y.YON.items(): t, d = T.kol_t(v, sd); pin = np.maximum(pin, np.where((v[:, 0] * y_ > .1) & (d < .12), ss(bilek - .07, bilek - .01, t), 0))
w = T.sim("ic", v, f, rest, pin, [], kare=34, egil=.7, ger=22, mes=.003); dd, _, _ = T.Y.isaretli(w, 8); print("üst benzetim: en derin mm", (dd.min() * 1000).round(1), "yer", w[dd.argmin()].round(3), "5 mm'den derin köşe", int((dd < -.005).sum())); v = K.duzle(w, f, 6)
if JON:                                                                                           # tek kızıl kol: sağ kol benzetimden SONRA omuzda kesilir (önce kesilince kısa ağız benzetimde patlıyordu)
    t_, d_ = T.kol_t(v, "Right"); v, f = K.kes(v, f, np.where((v[:, 0] < -.1) & (d_ < .12), (.15 - t_) * .2, .05)); v, f = K.en_buyuk(v, f); v = K.kenar_duz(v, f, sig=.006)
Wi = K.agirlik(v, f, T.Y, T.W, 10); v, f, Wi = ham_sade(v, f, Wi, 3000, .006); Yi = K.Yuzey(v, f); iv, iW = v.copy(), Wi
IC = (v.copy(), f.copy(), Wi.copy())          # gövdesi yelek kurulunca kesilir (görünmeyen alt kat), sonra kenarlanır
L = [l for l in K.donguler(f) if v[l][:, 1].mean() > j["Neck"][1]]
if L: P = Y.yumusat(Y.yeniden(v[max(L, key=len)], 48, True), 2, True); N = nrm((P - P.mean(0)) * [1, .15, 1]); vv, ff, _ = Y.supur(P, N, np.tile(-UP, (48, 1)), Y.yuvar(.0060, .026 * o, .0026) - [.0022, .002], True); tek("ic_bogaz", vv, ff, LAC * 1.08, kopya(vv, iv, iW))
for sd in (["Left"] if JON else Y.YON):                                                                                  # bilek manşeti
    mb = j[sd + "Hand"]; ek = nrm((mb - j[sd + "LowerArm"])[None])[0]; mer = j[sd + "LowerArm"] + (mb - j[sd + "LowerArm"]) * (bilek - 1 - .045); vv, ff, _, _, _ = Y.halka(T, Yi, mer, ek, .022 * o, .0028, na=40, ic=.003); tek("ic_manset", vv, ff, LACK * 1.15, kopya(vv, iv, iW))

# ================================================================ 2) bol lacivert pantolon (tek parça; paça sargının üstüne kabarır)
diz = j["LeftLowerLeg"][1]; ay = j["LeftFoot"][1]; bel = j["Hips"][1] + .055 * o; sb = ay + .40 * (diz - ay)          # sb: bilek sargısının üstü
kb = T.govde_boru(j["LeftUpperLeg"][1] - .01, bel + .02, lambda y, A: .0105 * o, sark=.06)
def pay_p(y):
    bol = .0105 + .0055 * ss(bel - .06, bel - .20, y) + .0050 * ss(diz + .10, diz - .04, y) + .0060 * np.exp(-((y - sb - .042 * o) / (.030 * o)) ** 2)
    return (bol * (1 - ss(sb + .022 * o, sb - .004, y)) + .0042 * ss(sb + .022 * o, sb - .004, y)) * o
def alan_p(p):
    d, fi, w = T.Y.isaretli(p, 8); return Y.smin(d - pay_p(p[:, 1]), T.boru_uzak(p, kb), .008)
v, f = K.sdf_ag(alan_p, [-.30, ay - .02, -.22], [.30, bel + .03, .22], h=.0092, yum=1.3, duz=5); v, f = K.kes(v, f, bel - v[:, 1]); v, f = K.kes(v, f, v[:, 1] - (sb + .004)); v, f = K.en_buyuk(v, f); v = K.kenar_duz(v, f)          # Iwa: pantolon baldırda biter, altı file
# kıvrım: kabaran paçada yatay yığılma, diz arkasında çapraz kat, kasıktan yayılan çizgiler (benzetim iki bacak arasında patlıyor)
n = K.normaller(v, f); x, y, z = v.T; ba = np.where(x > 0, 1, -1); lx = x - ba * np.interp(y, [ay, diz, j["LeftUpperLeg"][1]], [abs(j["LeftFoot"][0]), abs(j["LeftLowerLeg"][0]), abs(j["LeftUpperLeg"][0])]); an = np.arctan2(lx * ba, z); sirt = lambda q: np.abs(np.sin(q)) ** .7 * 2 - 1
h = .0034 * np.exp(-((y - sb - .040 * o) / .034) ** 2) * sirt(y * 105 + .9 * np.sin(an * 2 + ba) + .6 * np.sin(an * 3 + 1)) * (.6 + .4 * np.cos(an + 2.8))
h += .0024 * np.exp(-((y - diz) / .045) ** 2) * ss(.2, -.5, np.cos(an)) * sirt((y - diz) * 70 + an * 1.6)
kc = np.array([0, j["LeftUpperLeg"][1] - .055 * o]); r_ = np.hypot(x, y - kc[1]); th = np.arctan2(y - kc[1], np.abs(x)); h += .0013 * ss(.02, .05, r_) * ss(.16, .07, r_) * np.where(z > 0, 1, .7) * np.cos((th - .1) * 9.0) * ss(-.9, -.4, th) * ss(1.2, .8, th)
v = v + n * (h * o)[:, None]; v = K.duzle(v, f, 1); Wp = K.agirlik(v, f, T.Y, T.W, 16); Wh = np.zeros_like(Wp); Wh[:, bi("Hips")] = 1; kb_ = ss(j["Hips"][1] - .035 * o, j["Hips"][1] + .025 * o, v[:, 1])[:, None]; Wp = Wp * (1 - kb_) + Wh * kb_; v, f, Wp = ham_sade(v, f, Wp, 2700, .006); Yk = K.Yuzey(v, f); pv, pW = v.copy(), Wp
V2, F2, src, ast = K.kenarla(v, f, .0030, .010, adim=3); tek("pant", V2, F2, boya(v, f, LAC, .8, .025, yum=12)[src], Wp[src])
for sg in (1, -1):                                                                              # yan dikiş
    Q = Y.kesit(v, f, np.where(v[:, 0] * sg > .05, v[:, 2] - .006 + .012 * ss(bel - .2, bel, v[:, 1]), -1)); Q = [q[0] for q in Q if np.ptp(q[0][:, 1]) > .2]
    if Q: q = max(Q, key=lambda q: q[:, 0].mean() * sg); q = q[q[:, 1] > sb + .07]; q = q[q[:, 1] < bel - .03]; vv, ff, _ = Y.serit(Yk, q, .0030, .0010, yum=2, adim=.030); tek("pant_dikis", vv, ff, LACK, kopya(vv, pv, pW))

# ================================================================ 3) baldır FİLESİ: pantolon paçasının altından bileğe çapraz ince ağ (Kurotsuchi, Akatsuchi)
for sd in Y.YON:
    a, b = j[sd + "LowerLeg"], j[sd + "Foot"]; ek = nrm((b - a)[None])[0]; u0 = nrm(np.cross(ek, [0, 0, 1.0])[None])[0]; w0 = np.cross(ek, u0)
    y_ust, y_alt = sb + .020 * o, ay + .030 * o; t0, t1 = (a[1] - y_ust) / (a[1] - b[1]), (a[1] - y_alt) / (a[1] - b[1]); tt = np.linspace(t0, t1, 30)
    for yon in (1, -1):
        for k in range(14):
            A = 2 * np.pi * k / 14 + yon * (tt - t0) / (t1 - t0) * 2 * np.pi * 1.05; d3 = np.cos(A)[:, None] * u0 + np.sin(A)[:, None] * w0; M3 = a + np.outer(tt, b - a)
            q3, n3 = At.at(T.Y, M3 + d3 * .15, -d3, .3); ok = np.isfinite(q3).all(1)
            if ok.sum() < 10: continue
            q3 = Y.yumusat(q3[ok] + d3[ok] * .0012, 1.0); vv, ff, _ = Y.serit(T.Y, q3, .0011 * o, .0007, yum=.5, adim=.011); Wf = np.zeros((len(vv), T.W.shape[1])); Wf[:, bi(sd + "LowerLeg")] = 1; tek("file", vv, ff, FILE, Wf)
    vv, ff, _, _, _ = Y.halka(T, T.Y, a + (b - a) * t1, -ek, .0060 * o, .0018, na=28, ic=.0015); Wf = np.zeros((len(vv), T.W.shape[1])); Wf[:, bi(sd + "LowerLeg")] = 1; tek("file", vv, ff, FILE * 1.3, Wf)          # bilekte ağ kenarı

# ================================================================ 4) sandalet: açık burunlu lacivert üst + kalın koyu taban
pz = T.P.parmak_z; zf = j["LeftFoot"][2]
def alan_s(p):
    d, fi, w = T.Y.isaretli(p, 8); return d - (.0058 + .0030 * ss(ay + .01, ay - .03, p[:, 1]) + .0048 * ss(ay + .012 * o, ay + .045 * o, p[:, 1])) * o
v, f = K.sdf_ag(alan_s, [-.27, -.005, -.16], [.27, ay + .095 * o, pz + .09], h=.0058, yum=1.0, duz=4)
v, f = K.kes(v, f, ay + .048 * o + .014 * ss(0, -.07, v[:, 2] - zf) - v[:, 1]); v, f = K.kes(v, f, pz - .004 - v[:, 2]); v, f = K.kes(v, f, v[:, 1] - .006)
v = K.kenar_duz(v, f, sig=.006); Ws = K.agirlik(v, f, T.Y, T.W, 4); V2, F2, src, ast = K.kenarla(v, f, .0042, .012); tek("sandal", V2, F2, np.where((ast > .6)[:, None], SANDAL * .55, boya(v, f, SANDAL, .7, .02, yum=6)[src]), Ws[src]); sv, sW = v.copy(), Ws
for sd, y_ in Y.YON.items():
    fw = T.W[:, [bi(sd + "Foot"), bi(sd + "Toes")]].sum(1); m = (fw > .5) & (T.v[:, 1] < .06); q = T.v[m][:, [0, 2]]; H = q[ConvexHull(q).vertices]
    E = np.roll(H, -1, 0) - H; Nn = nrm(np.c_[E[:, 1], -E[:, 0]]); Nn = np.where(((Nn * (H - H.mean(0))).sum(1) < 0)[:, None], -Nn, Nn); pad, rr, yc, th = .0058 * o, .004, .0030, .0160
    def taban(p, H=H, Nn=Nn):
        s2 = ((p[:, None, [0, 2]] - H[None]) * Nn[None]).sum(-1).max(1); dx = s2 - (pad - rr); dy = np.abs(p[:, 1] - yc) - (th / 2 - rr); return np.hypot(np.maximum(dx, 0), np.maximum(dy, 0)) + np.minimum(np.maximum(dx, dy), 0) - rr
    lo = np.r_[H[:, 0].min() - .02, -.02, H[:, 1].min() - .02]; hi = np.r_[H[:, 0].max() + .02, .03, H[:, 1].max() + .02]; vt, ft = K.sdf_ag(taban, lo, hi, h=.0032, yum=.8, duz=2)
    W1 = np.zeros((len(vt), T.W.shape[1])); kz = ss(j[sd + "Toes"][2] - .01, j[sd + "Toes"][2] + .03, vt[:, 2]); W1[:, bi(sd + "Foot")] = 1 - kz; W1[:, bi(sd + "Toes")] = kz; tek("taban", vt, ft, boya(vt, ft, TABAN, .6, .02, yum=4), W1)
    # taban üst kenarı boyunca ip dikiş
    t_ = np.linspace(0, 1, len(H), endpoint=False); C = np.c_[H[:, 0], np.full(len(H), yc + th / 2 - .0015), H[:, 1]] + np.c_[Nn[:, 0], np.zeros(len(H)), Nn[:, 1]] * (pad - .0045)
    vv, ff = At.dikis(vt, ft, Y.yumusat(Y.yeniden(C, 90, True), 1.5, True), True, .0050, .0040, .0011, .0005); W2 = np.zeros((len(vv), T.W.shape[1])); kz = ss(j[sd + "Toes"][2] - .01, j[sd + "Toes"][2] + .03, vv[:, 2]); W2[:, bi(sd + "Foot")] = 1 - kz; W2[:, bi(sd + "Toes")] = kz; tek("taban_dikis", vv, ff, SANDAL * .9, W2)

# ================================================================ 5) sağ uyluk: beyaz bant + kunai kılıfı (kaynak: Iruka, Asuma)
a, b = j["RightUpperLeg"], j["RightLowerLeg"]; ek = nrm((b - a)[None])[0]; at_ = lambda t: a + (b - a) * t
for i, (t_, e1, e2) in enumerate(((.335, .05, .05), (.375, -.06, -.02), (.415, .04, .04))): vv, ff, _, _, _ = Y.halka(T, Yk, at_(t_), ek, .021 * o, .0026 + .0006 * (i % 2), na=40, egim=(e1, e2), ic=.003); tek("uyluk_bant", vv, ff, SARGI * (1 - .04 * (i % 2)), kopya(vv, pv, pW))
vv, ff, _, P, N = Y.halka(T, Yk, at_(.585), ek, .020 * o, .0050, na=64, ic=.004); tek("kilif_kayis", vv, ff, YESK * .9, kopya(vv, pv, pW))
k = int(np.argmin(P[:, 0] - .55 * P[:, 2])); Zk = nrm((N[k] * [1, 0, 1])[None])[0]; Yv = -ek; Xk = nrm(np.cross(Yv, Zk)[None])[0]; m0 = P[k] + Zk * .016 - Yv * .020 * o; W1 = np.zeros((1, T.W.shape[1])); W1[0, bi("RightUpperLeg")] = 1
def kilif(ad, vv, ff, cc): tek(ad, vv, ff, cc, np.repeat(W1, len(vv), 0))
kilif("kilif", *Y.kutu(m0, Xk, Yv, Zk, .0235 * o, .0640 * o, .0120 * o, .0050), YESK * 1.05); kilif("kilif_kapak", *Y.kutu(m0 + Yv * .040 * o + Zk * .0040, Xk, Yv, Zk, .0255 * o, .0270 * o, .0108 * o, .0045), YESK * .90)
kilif("kilif_kapak", *Y.kutu(m0 + Yv * .016 * o + Zk * .0160 * o, Xk, Yv, Zk, .0080 * o, .0130 * o, .0018, .0010), LAC * .70); vv, ff = At.cit(m0 + Yv * .016 * o + Zk * (.0160 * o + .0020), Zk, .0042, .0028); kilif("cit", vv, ff, METAL)

# ================================================================ 6) sağ arka bel: bez çanta (kaynak: Kakashi sırt çizimleri)
aci = np.radians(-142); dr = np.array([np.sin(aci), 0, np.cos(aci)]); yy = j["Hips"][1] - .012 * o; q, n = At.at(Yk, (np.array([0, yy, 0]) + dr * .12)[None], dr, .25); Zc = nrm((n[0] * [1, 0, 1])[None])[0]; Xc = nrm(np.cross(UP, Zc)[None])[0]; mc = q[0] + Zc * .017 * o
W1 = np.zeros((1, T.W.shape[1])); W1[0, bi("Hips")] = 1; ct = lambda ad, vv, ff, cc: tek(ad, vv, ff, cc, np.repeat(W1, len(vv), 0))
ct("canta", *Y.kutu(mc, Xc, UP, Zc, .034 * o, .031 * o, .0150 * o, .0085), CANTA); ct("canta_kapak", *Y.kutu(mc + UP * .017 * o + Zc * .0030, Xc, UP, Zc, .0360 * o, .0175 * o, .0158 * o, .0070), CANTA * .86)
ct("canta_kayis", *Y.kutu(q[0] + Zc * .0045 + UP * .045 * o, Xc, UP, Zc, .0120 * o, .024 * o, .0030, .0015), CANTA * .62); vv, ff = At.cit(mc + UP * .007 * o + Zc * (.0158 * o + .0012), Zc, .0048, .0030); ct("cit", vv, ff, METAL * .9)

# ================================================================ 7) YELEK
hw = T.W[:, bi("Head")] < .25; fb = T.f[hw[T.f].all(1)]; gv, gf, gk, gW = K.ayikla(T.v, fb, T.kolW[:, None], T.W.astype(float)); sec = [k for k, x in enumerate(AD) if x.startswith("J_Sec")]
gW = gW.copy(); gW[:, bi("UpperChest")] += gW[:, sec].sum(1); gW[:, sec] = 0; Yg = K.Yuzey(gv, gf); gk = gk[:, 0]
y0 = j["Hips"][1] + .012 * o; bant = .050 * o; yv0 = y0 + bant * .55; uc = j["UpperChest"][1]; ny = j["Neck"][1]
on_ = lambda A: ss(-.5, .5, np.cos(A))
pay = lambda y, A: (.0205 + (.004 + .009 * on_(A)) * ss(uc, y0 + .10, y) - .0085 * np.sin(A) ** 2 * ss(uc - .16, uc - .06, y)) * o          # kolun altına gelen yan ince: kol yeleğe girmez
B = T.govde_boru(y0 - .03, uc + .02, pay, sark=.05)
# yelek zarfı boyun dibinde boyna tırmanmasın: tavan düz (sırtta kambur yapıyordu, kullanıcı: "köşeden basmışsın, kıvrım kıvrım")
# boyun ölçüsü boynun ortasından (dipte trapez de giriyordu)
mb_ = (np.abs(T.v[:, 1] - (ny + .020 * o)) < .006) & (T.kolW < .1) & (np.abs(T.v[:, 0]) < .14) & (np.abs(T.v[:, 2] - zn) < .14); bx_ = np.abs(T.v[mb_, 0]).max(); bz0_, bz1_ = T.v[mb_, 2].min(), T.v[mb_, 2].max()
ex_, ez_, ezc = bx_ + .030 * o, (bz1_ - bz0_) / 2 + .030 * o, (bz0_ + bz1_) / 2; print("boyun yarı genişlik %.3f derinlik %.3f → yaka elipsi %.3f x %.3f" % (bx_, (bz1_ - bz0_) / 2, ex_, ez_))
eb_ = np.sqrt((T.v[:, 0] / ex_) ** 2 + ((T.v[:, 2] - ezc) / ez_) ** 2) - 1; mh_ = (eb_ > 0) & (eb_ < .5) & (T.kafaW < .25) & (T.kolW < .1) & (T.v[:, 2] < zn + .03)
hcap = T.v[mh_, 1].max() + .012 * o; print("yelek tavanı %.3f (boyun çevresinde gövdenin en yükseği + 1,2 cm)" % hcap)
def alan_y(p):
    d, fi, w = Yg.isaretli(p, 8); a = Yg.al(gk, fi, w); return np.maximum(Y.smin(d - (.0200 * (1 - a) + .0190 * a) * o, T.boru_uzak(p, B), .012), p[:, 1] - hcap)
v0, f0 = K.sdf_ag(alan_y, [-.34, y0 - .03, -.27], [.34, ny + .10, .31], h=.0090, yum=1.6, duz=6); v0, f0 = K.en_buyuk(v0, f0); Y0 = K.Yuzey(v0, f0)
# kol oyuğu: omuz ekleminden sonra kol eksenine yakın / kola ait kısım gider (bol oyuk: animedeki yelek)
def oyuk(p, q0=-.004 * o, r=.078 * o):
    k = np.full(len(p), 1.0); _, fi, w = Yg.isaretli(p, 8); kw = Yg.al(gk, fi, w)
    for sd, y_ in Y.YON.items(): a_, b_ = j[sd + "UpperArm"], j[sd + "LowerArm"]; e = nrm((b_ - a_)[None])[0]; qq = (p - a_) @ e; dik = np.linalg.norm(p - a_ - np.outer(qq, e), axis=1); k = np.minimum(k, np.where(p[:, 0] * y_ > .03, np.maximum(q0 - qq, np.minimum(dik - r, (.26 - kw) * .06)), .05))
    return k
yk = ny - .012 * o
def boyun(p):
    """arkada boyun dibi, önde fermuarın başına inen V (yaka bu çizgiden kalkar); yanda ve arkada açıklık boynu saran elipsten geniş olmaz
    (yelek omuz başına dek açılıyordu, yaka 16 cm genişliyordu; kullanıcı: "boyunluklar biraz wide")"""
    b = (yk - p[:, 1]) - .30 * (p[:, 2] - zn) - .050 * o * ss(.060 * o, 0, np.abs(p[:, 0])) * ss(.02, .07, p[:, 2])
    el = np.sqrt((p[:, 0] / ex_) ** 2 + ((p[:, 2] - ezc) / ez_) ** 2) - 1
    s_ = ss(zn, zn + .04, p[:, 2]); return np.maximum(el * .06, hcap - .010 * o - p[:, 1]) * (1 - s_) + b * s_          # arkada ve yanda yalnız elips, önde V / plaka kenarı
v, f = K.kes(v0, f0, boyun(v0)); v, f = K.kes(v, f, v[:, 1] - yv0); v, f = K.kes(v, f, oyuk(v)); v, f = K.en_buyuk(v, f); v = K.kenar_duz(v, f, sig=.013)
Ln = max([l for l in K.donguler(f) if np.abs(v[l][:, 0]).mean() < .10], key=lambda l: v[l][:, 1].mean()); vn = v[Ln]; yV = float(vn[(np.abs(vn[:, 0]) < .02) & (vn[:, 2] > zn)][:, 1].min()); print("V dibi y %.3f" % yV)
Lp = K.donguler(f); kol_l = [l for l in Lp if np.abs(v[l][:, 0]).mean() > .09 and v[l][:, 1].mean() > y0 + .15]; kolt = float(min(v[l][:, 1].min() for l in kol_l)) if kol_l else uc - .06
print("YELEK köşe", len(v), "koltuk y %.3f" % kolt, "döngü", [len(l) for l in Lp])
def govde_agirligi(v, f, W, kolt, tur=560):
    """koltuk altından aşağıda kol etkisi yok; gövde yalnız bel-göğüs dörtlüsüne bağlanır (oyun köşe başına 4 kemik: fermuar kırılmaz, girdap gömülmez)"""
    W = W.copy(); on = [k for k, x in enumerate(AD) if any(q in x for q in ("LowerArm", "Hand", "Thumb", "Index", "Middle", "Ring", "Little"))]; us = [k for k, x in enumerate(AD) if "UpperArm" in x]
    W[:, on] = 0; W[:, us] *= ss(kolt - .03, kolt + .05, v[:, 1])[:, None]; W[W.sum(1) < .05, bi("Spine")] = 1; W /= W.sum(1, keepdims=True); Lm = K.komsu(f, len(v)); kt = kolt + .12 * ss(.13, .06, np.abs(v[:, 0])); m = (.6 * ss(kt + .02, kt - .07, v[:, 1]))[:, None]
    for _ in range(12): W = .5 * W + .5 * (Lm @ W)
    for _ in range(tur): W = W * (1 - m) + m * (Lm @ W)
    W = W / W.sum(1, keepdims=True); dort = [bi(x) for x in ("Hips", "Spine", "Chest", "UpperChest")]; dis = [k for k in range(len(AD)) if k not in dort]; m = ss(kolt - .01, kolt + .08, v[:, 1])[:, None]; W[:, dort[3]] += (W[:, dis] * (1 - m)).sum(1); W[:, dis] *= m; return W / W.sum(1, keepdims=True)
def halka_agirligi(v, W, kolt):
    """koltuk altından aşağıda her yükseklik, gövdenin o yükseklikteki çevre ortalamasını alır (bel-göğüs dörtlüsü): yelek omurgayla birlikte bükülür,
    koşuda öne eğilen gövdede alt yarısı karna savrulmaz (kadında üst yelekten çıkıyordu); çevre boyunca aynı ağırlık: fermuar düz kalır"""
    dort = [bi(x) for x in ("Hips", "Spine", "Chest", "UpperChest")]; sec = [k for k, x in enumerate(AD) if x.startswith("J_Sec")]; tm = (T.kolW < .1) & (T.kafaW < .1) & (T.bacW < .3)
    Wt = T.W[:, dort].copy(); Wt[:, 3] += T.W[:, sec].sum(1); Wt = Wt / np.maximum(Wt.sum(1, keepdims=True), 1e-6); ys = np.linspace(v[:, 1].min() - .01, kolt + .08, 48); H = np.full((len(ys), 4), np.nan)
    for i, y in enumerate(ys):
        k = tm & (np.abs(T.v[:, 1] - y) < .018)
        if k.sum() > 5: H[i] = Wt[k].mean(0)
    ok = ~np.isnan(H[:, 0]); H = np.stack([np.interp(ys, ys[ok], H[ok, c]) for c in range(4)], 1); H = g1(H, 1.5, axis=0, mode="nearest")
    R = np.zeros_like(W); R[:, dort] = np.stack([np.interp(v[:, 1], ys, H[:, c]) for c in range(4)], 1); m = ss(kolt + .02, kolt - .06, v[:, 1])[:, None]; W = W * (1 - m) + R * m; return W / W.sum(1, keepdims=True)
W0 = K.agirlik(v0, f0, Yg, gW, 34); W0 = halka_agirligi(v0, govde_agirligi(v0, f0, W0, kolt), kolt); al0 = lambda q: (lambda r: Y0.al(W0, r[1], r[2]))(Y0.yakin(q))
Wv = al0(v); vv0, fv0, Wvv = v.copy(), f.copy(), Wv; v, f, Wv = ham_sade(v, f, Wv, 2600, .010); Yv = K.Yuzey(v, f)
if os.environ.get("DBG_DONGU"): print("YELEK DÖNGÜ önce", [len(l) for l in K.donguler(fv0)], "sonra", [(len(l), np.round(v[l].mean(0), 3).tolist()) for l in K.donguler(f)])
# ---- üstün yeleğin altında hiç görünmeyen gövdesi kesilir: yelek kenarlarına 5,5 cm'den yakın yer ve kol kalır (koşuda yelek hiçbir yerde açılmıyor, ölçüldü)
vi_, fi_, Wi_ = IC; Bv = np.concatenate([v[l] for l in K.donguler(f)]); TB = cKDTree(Bv); dB = TB.query(vi_)[0]; kwi = T.Y.al(T.kolW, *T.Y.isaretli(vi_, 8)[1:])
ni_ = K.Yuzey(vi_, fi_).n; Ti_ = Yv.isin(vi_ + ni_ * .002, ni_, .12)[0]; ort = np.minimum(Ti_ - .06, .05)          # örtülmeyen yer (ışın yeleğe çarpmıyor) > 0 → kalır
print("gömlek örtülü köşe", int((Ti_ < .06).sum()), "/", len(vi_))
vi_, fi_, Wi_ = K.kes(vi_, fi_, np.maximum(np.maximum(.055 - dB, kwi - .35), ort), Wi_); vi_, fi_, Wi_ = K.en_buyuk(vi_, fi_, Wi_)
V2, F2, src, ast = K.kenarla(vi_, fi_, .0030, .014, adim=3, haric=lambda P: TB.query(P)[0].mean() > .035); tek("ic", V2, F2, np.where((ast > .6)[:, None], LAC * .6, boya(vi_, fi_, LAC, .9, .02, yum=10)[src]), Wi_[src])
V2, F2, src, ast = K.kenarla(v, f, .0070, .030, adim=3); py_ = tek("yelek", V2, F2, np.where((ast > .6)[:, None], YESK * .70, boya(v, f, YES, .9, .035)[src]), Wv[src]); 

# ---- etek bandı: gövdeye oturan dolgulu kalın rulo (tabak gibi açılmaz)
zc = float(np.median(v0[np.abs(v0[:, 1] - y0 - bant / 2) < .01][:, 2])) if (np.abs(v0[:, 1] - y0 - bant / 2) < .01).any() else .0
_, _, _, Pe, Ne = Y.halka(T, Y0, np.array([0, y0 + bant / 2, zc]), UP, bant, .010, na=84, yum=2.5); Ne = nrm(Ne * [1, 0, 1])
pr = Y.yuvar(.0165 * o, bant, .0080, 3) - [.0050, bant / 2]; ve, fe, _ = Y.supur(Pe, Ne, np.tile(UP, (len(Pe), 1)), pr, True); We = al0(Pe)[np.repeat(np.arange(len(Pe)), len(pr))]
tek("etek", ve, fe, boya(ve, fe, YES * .97, .7, .03, yum=6), We); Ye = K.Yuzey(ve, fe)
vv, ff = At.dikis(ve, fe, Pe + Ne * (.0165 * o - .0050 - .0008) + UP * (bant * .5 - .006), True, .0060, .0045, .0011, .0005); tek("dikis", vv, ff, YESK, al0(vv))
vv, ff = At.dikis(ve, fe, Pe + Ne * (.0165 * o - .0050 - .0008) - UP * (bant * .5 - .006), True, .0060, .0045, .0011, .0005); tek("dikis", vv, ff, YESK, al0(vv))

# ---- omuz yastığı + sırt boyunduruğu: yelek yüzeyinden kalkan ikinci dolgulu kat
yef, yeb = uc + .052 * o, uc + .040 * o; ken = lambda p: p[:, 1] - (yeb + (yef - yeb) * ss(-.03, .03, p[:, 2] - zn))
vo, fo, Wo = K.kes(vv0, fv0, ken(vv0), Wvv); no_ = K.normaller(vo, fo); vo = vo + no_ * .0042; vo, fo, Wo = ham_sade(vo, fo, Wo, 800, .016); Yo = K.Yuzey(vo, fo)
V2, F2, src, ast = K.kenarla(vo, fo, .0060, .012, adim=3); po_ = tek("omuz", V2, F2, np.where((ast > .6)[:, None], YESK * .75, boya(vo, fo, YES * 1.03, .9, .03)[src]), Wo[src]); 
for l in K.donguler(fo):                                                                          # alt kenar boyunca ip dikiş
    P = vo[l]; m = np.abs(ken(P)) < .006
    if m.sum() < 6: continue
    for seg in ([np.arange(len(l))] if m.all() else Y.bol_dongu(np.arange(len(l)), m)[0]):
        if len(seg) < 6: continue
        Q = P[seg] + UP * .010; q2, _, _, _ = Yo.yakin(Q); vv, ff = At.dikis(vo, fo, Y.yumusat(q2, 1.5), False, .0060, .0045, .0011, .0006); tek("dikis", vv, ff, YESK, al0(vv))
for sg in (1, -1):                                                                                # çıtçıtlar: önde yastık köşesi, arkada boyunduruğun iki ucu
    for zy, yy_, xx in ((1, yef + .014 * o, .105 * o), (-1, yeb + .015 * o, .110 * o)):
        q, n = At.at(Yo, np.array([[sg * xx, yy_, zy * .1]]), np.array([0, 0, zy * 1.0]), .3); vv, ff = At.cit(q[0], disa(n[0], np.array([0, .3, zy]))[0], .0062 * (1 if er else .9), .0034); tek("cit", vv, ff, METAL, al0(vv))

# ---- yaka: yüksek, dik, iki katlı panel; önü açık (boyun görünür), ön kenarlar dikey
Pn = Y.yumusat(Y.yeniden(vv0[Ln], 200, True), 3, True); k0 = int(np.argmax(Pn[:, 2] - 4 * np.abs(Pn[:, 0]))); Pn = np.roll(Pn, -k0, 0)
Pn = Pn[~((Pn[:, 2] > zn) & (np.abs(Pn[:, 0]) < .009 * o))]; kk = int(np.argmax(np.linalg.norm(np.diff(Pn, axis=0), axis=1))); Pn = np.roll(Pn, -(kk + 1), 0)          # açık yay: bir ön uçtan arkadan dolaşıp öteki ön uca
Pn = Pn if Pn[0, 0] > 0 else Pn[::-1]; aci = np.degrees(np.arctan2(np.abs(Pn[:, 0]), Pn[:, 2] - zn)); m_ = aci > 52; i0 = int(np.nonzero(m_ & ~np.roll(m_, 1))[0][0]); Pn = np.roll(Pn, -i0, 0); m_ = np.roll(m_, -i0); Pn = Pn[:int(np.argmin(m_))]; Pn = Pn if Pn[0, 0] > 0 else Pn[::-1]          # önü açık: yaka boynun ön-yan köşesinde biter (Shikamaru, Kakashi)
nk = 96; Pn = Y.yeniden(Pn, nk); Pn[:, 1] -= .004; print("YAKA uç", np.round(Pn[[0, -1]], 3).tolist(), "yükseklik aralığı", round(float(Pn[:, 1].min()), 3), round(float(Pn[:, 1].max()), 3))
u = np.abs(np.linspace(-1, 1, nk)); mer = np.array([0, 0, zn - .004]); dis = nrm((Pn - mer) * [1, 0, 1]); ytop = Pn[:, 1].max() + .034 * o; hy = ytop - .004 * o * ss(.5, 1.0, u) - Pn[:, 1]          # üst kenar düz (arka ve yanlar aynı boy)
ya = np.radians(np.full(nk, 5.0)); q = np.linspace(0, 1, 13); G = np.zeros((nk, 13, 3)); G[:, 0] = Pn
for i in range(1, 13): a_ = ya; G[:, i] = G[:, i - 1] + (UP * np.cos(a_)[:, None] + dis * np.sin(a_)[:, None]) * (hy / 12)[:, None]
vy, fy = Y.levha(G, -.0105 * o, .30); Wy = al0(vy); hq = ss(ny - .03, ny + .06, vy[:, 1])[:, None]; Wy = Wy * (1 - .65 * hq); Wy[:, bi("Neck")] += .65 * hq[:, 0]          # dik yaka boyunla döner (koşuda baş eğilince saç yakayı delmesin)
Yy, _, Wy = seyrelt(tek("yaka", vy, fy, boya(vy, fy, YES, .7, .03, yum=6), Wy), 100000); WyF = lambda q: (lambda r: Yy.al(Wy, r[1], r[2]))(Yy.yakin(q))
# yakanın dış katı: üst kenardan %38 aşağıda ve ön kenar boyunca içten dikiş + kabarık şerit (animedeki çift çizgi)
dG = np.r_[[dis[2]] * 9, dis[2:-2], [dis[-3]] * 9]; iz = np.r_[[G[2, i] for i in range(1, 10)], G[2:-2, 9], [G[-3, i] for i in range(9, 0, -1)]] + dG * .03
vv, ff, _ = Y.serit(Yy, Y.yumusat(Y.yeniden(iz, 240), 1.5), .0032, .0011, adim=.010, yum=1.0); tek("yaka_serit", vv, ff, YESK * 1.05, WyF(vv))
vv, ff, _ = Y.serit(Yv, Pn + 0, .0040, .0015, yum=1.0, adim=.008); tek("yaka_dikis", vv, ff, YESK * .9, al0(vv))

# ---- fermuar: V'nin dibinden etek bandının altına
yz = np.linspace(y0 + .004, yV - .002, 60); Pz0 = np.c_[np.zeros(len(yz)), yz, np.full(len(yz), .25)]; qz, nz = At.at(K.Yuzey(np.r_[py_["v"], ve], np.r_[py_["f"], fe + len(py_["v"])]), Pz0, ON, .15)
qz = g1(qz, 2, axis=0, mode="nearest"); nz = disa(nrm(g1(nz, 3, axis=0, mode="nearest")), ON); Tz = nrm(np.gradient(qz, axis=0)); Bz = nrm(np.cross(nz, Tz))
vv, ff, _ = Y.supur(qz + nz * .0012, nz, Bz, Y.yuvar(.0022, .0110 * o, .0010) - [.0011, .0055 * o]); tek("fer_bant", vv, ff, YESK * .85, al0(vv))
vv, ff, _ = Y.supur(qz + nz * .0030, nz, Bz, Y.yuvar(.0020, .0034, .0009, 2) - [.0010, .0017]); tek("fer_dis", vv, ff, METAL * .95, al0(vv))
i = -6; vv, ff = Y.kutu(qz[i] + nz[i] * .0050, Bz[i], Tz[i], nz[i], .0040, .0068, .0020, .0012); tek("surgu", vv, ff, METAL, al0(vv)); vv, ff = Y.kutu(qz[i] + nz[i] * .0062 - Tz[i] * .0130, Bz[i], Tz[i], nz[i], .0026, .0085, .0010, .0008); tek("surgu", vv, ff, METAL * .88, al0(vv))

# ---- yan dikişler + sırt girdabı
for sg in (1, -1):
    Q = Y.kesit(v, f, np.where(v[:, 0] * sg > .05, v[:, 2] - zc + .004, -1)); Q = [q[0] for q in Q if np.ptp(q[0][:, 1]) > .10]
    if Q: q = max(Q, key=lambda q: np.ptp(q[:, 1])); vv, ff, _ = Y.serit(Yv, q, .0032, .0012, yum=2, adim=.010); tek("yelek_dikis", vv, ff, YESK, al0(vv))
# ---- karın ruloları: etek bandının üstüne binen kalın dolgulu rulolar (Akatsuchi, Kurotsuchi; jōnin üç rulo + perçin)
for r_ in range(1, 3 if JON else 2):
    yr = y0 + bant * (.5 + .92 * r_); zr = float(np.median(v0[np.abs(v0[:, 1] - yr) < .01][:, 2])) if (np.abs(v0[:, 1] - yr) < .01).any() else zc
    _, _, _, Pr, Nr = Y.halka(T, Y0, np.array([0, yr, zr]), UP, bant, .010, na=84, yum=2.5); Nr = nrm(Nr * [1, 0, 1])
    pr = Y.yuvar((.0215 - .002 * r_) * o, bant * 1.02, .0105, 4) - [.0055, bant * .51]; vr, fr, _ = Y.supur(Pr, Nr, np.tile(UP, (len(Pr), 1)), pr, True); Wr = al0(Pr)[np.repeat(np.arange(len(Pr)), len(pr))]
    tek("rulo", vr, fr, boya(vr, fr, YES * (.93 - .03 * r_), .7, .03, yum=6), Wr)
    if JON:
        for k in range(0, 84, 7):
            pc = Pr[k] + Nr[k] * ((.0215 - .002 * r_) * o - .0050); vv, ff = At.cit(pc, Nr[k], .0034, .0022, 8); tek("percin", vv, ff, METAL * .85, al0(vv))
if JON:
    for k in range(0, 84, 7): pc = Pe[k] + Ne[k] * (.0165 * o - .0050); vv, ff = At.cit(pc, Ne[k], .0034, .0022, 8); tek("percin", vv, ff, METAL * .85, al0(vv))

if JON:
    # ---- çıplak sağ kol: oyun kıyafet altında gövdeyi gizler; kol bedenin kendi kolundan ten rengiyle (giyenin tenine çevrilir)
    t_, d_ = T.kol_t(T.v, "Right"); s_ = np.where((T.v[:, 0] < -.1) & (T.kolW > .5), np.minimum(t_ - .10, 1.86 - t_), -1)
    vt_, ft_, Wt_ = K.kes(T.v, T.f, s_, T.W); vt_, ft_, Wt_ = K.en_buyuk(vt_, ft_, Wt_); vt_ = vt_ + K.normaller(vt_, ft_) * .0004
    tek("ten", vt_, ft_, np.tile(np.array([0.9, 0.72, 0.58]), (len(vt_), 1)), Wt_)
    # ---- omuz plakaları: omzun üstünde dışa-aşağı eğik sert deri levha, üstünde üç perçin
    for sd, y_ in Y.YON.items():
        p_top = np.array([y_ * (abs(j[sd + "UpperArm"][0]) - .004 * o), j[sd + "UpperArm"][1] + .20, zn - .004]); q_, n_ = At.at(Yo, p_top[None], -UP, .3)
        if not np.isfinite(q_).all(): q_, n_ = At.at(Yv, p_top[None], -UP, .3)
        nZ = disa(n_[0], UP)[0]; X_ = nrm(np.cross(ON, nZ)[None])[0] * y_; Yy_ = np.cross(nZ, X_)
        c_ = q_[0] + nZ * .0060 * o; vv, ff = Y.kutu(c_, X_, Yy_, nZ, .036 * o, .050 * o, .0055 * o, .0030); tek("omuz_plaka", vv, ff, boya(vv, ff, YES * 1.10, .6, .02, yum=3), al0(vv))
        for z_ in (-.032, 0, .032):
            pc = c_ + X_ * .006 * o + Yy_ * z_ * o * y_ + nZ * .0055 * o; vv, ff = At.cit(pc, nZ, .0048, .0026, 10); tek("percin", vv, ff, METAL * .85, al0(vv))
    # ---- göğüs cepleri + kemer tokası
    for sg in (1, -1):
        qg_, ng_ = At.at(Yv, np.array([[sg * .062 * o, j["Chest"][1] + .030 * o, .3]]), ON, .4); ng_ = disa(ng_, ON)[0]; tg = nrm((UP - ng_ * (UP @ ng_))[None])[0]
        vv, ff = Y.kutu(qg_[0] + ng_ * .0040, np.cross(tg, ng_), tg, ng_, .038 * o, .030 * o, .0040, .0018); tek("cep", vv, ff, boya(vv, ff, YES * 1.06, .6, .02, yum=3), al0(vv))
        vv, ff = At.cit(qg_[0] + ng_ * .0085 + tg * .018 * o, ng_, .0040, .0024, 10); tek("percin", vv, ff, METAL * .85, al0(vv))
    yb_ = y0 + bant * (.5 + .92 * 2); qb_, nb_ = At.at(K.Yuzey(vr, fr), np.array([[0, yb_, .4]]), ON, .5); nb_ = disa(nb_, ON)[0]; tb = nrm((UP - nb_ * (UP @ nb_))[None])[0]
    vv, ff = Y.kutu(qb_[0] + nb_ * .0030, np.cross(tb, nb_), tb, nb_, .052 * o, .026 * o, .0050, .0020); tek("toka", vv, ff, boya(vv, ff, YES * 1.18, .6, .02, yum=3), al0(vv))
    vv, ff = At.cit(qb_[0] + nb_ * .0085, nb_, .0062, .0032, 12); tek("percin", vv, ff, METAL * .9, al0(vv))
    # ---- dizlik: dizin önünde sert kahve deri
    for sd, y_ in Y.YON.items():
        kn_ = j[sd + "LowerLeg"]; qd, nd = At.at(Yk, (kn_ + ON * .2 + UP * .005)[None], -ON, .4); nd = disa(nd, ON)[0]; td = nrm((UP - nd * (UP @ nd))[None])[0]
        vv, ff = Y.kutu(qd[0] + nd * .0050, np.cross(td, nd), td, nd, .040 * o, .046 * o, .0050 * o, .0030); tek("dizlik", vv, ff, boya(vv, ff, YES * 1.08, .6, .02, yum=3), kopya(vv, pv, pW))
    # ---- arka peşkir: belden uyluğa iner, önü açık (eski jōnin, kaynakta Kurotsuchi'nin kızıl eteği)
    na_, ns_ = 40, 16; A_ = np.linspace(1.02, 2 * np.pi - 1.02, na_); S_ = np.linspace(0, 1, ns_); hc = np.array([0, y0 + .02, zc]); ytp = y0 + .012
    yalt = (y0 - .40 * o) + (.17 * o) * ss(.75, 2.1, np.pi - np.abs(A_ - np.pi)) * 0          # arka dize yakın, yanlarda kısa
    yalt = np.interp(np.abs(A_ - np.pi), [0, 1.2, 2.12], [y0 - .40 * o, y0 - .34 * o, y0 - .22 * o])
    d2 = np.c_[np.sin(A_), np.zeros(na_), np.cos(A_)]; R0_ = np.zeros(na_)
    for k in range(na_):
        P_ = np.array([hc + [0, -yy, 0] for yy in np.linspace(0, .22 * o, 12)]); best = 0
        for pp in P_:
            r = Yk.isin((pp + d2[k] * .5)[None], -d2[k][None], .6)[0][0]
            if np.isfinite(r): best = max(best, .5 - r)
        R0_[k] = best
    R0_ = maximum_filter1d(R0_, 5, mode="nearest"); R0_ = g1(R0_, 1.5, mode="nearest") + .018 * o
    G = np.zeros((na_, ns_, 3))
    for k in range(na_):
        yy = ytp + (yalt[k] - ytp) * S_; G[k] = hc * [1, 0, 1] + d2[k] * (R0_[k] + .045 * o * S_ ** 1.4)[:, None]; G[k, :, 1] = yy
    G[..., 2] += 0; du = np.gradient(G, axis=0); dv = np.gradient(G, axis=1); sgn = 1.0 if (np.einsum("ijk,ijk->", np.cross(du, dv), G - hc)) > 0 else -1.0
    va, fa = Y.levha(G, sgn * .0040 * o, .5); Sa = np.clip((ytp - va[:, 1]) / (ytp - va[:, 1].min()), 0, 1); k_ = .55 * ss(.10, .80, Sa)
    Wa = np.zeros((len(va), T.W.shape[1])); Wa[:, bi("Hips")] = 1 - k_; sx = ss(-.05, .05, va[:, 0]); Wa[:, bi("LeftUpperLeg")] += k_ * sx; Wa[:, bi("RightUpperLeg")] += k_ * (1 - sx)
    tek("peskir", va, fa, boya(va, fa, LAC * .92, .8, .03, yum=6), Wa)
    # ---- parmaksız eldiven: bedenin kendi elinden kesilir (eldiven yolu), bilekte kayış
    pw_ = T.W[:, [i for i, a in enumerate(AD) if "Intermediate" in a or "Distal" in a]].sum(1); bas_ = T.W[:, [i for i, a in enumerate(AD) if "Thumb" in a]].sum(1)
    for sd, y_ in Y.YON.items():
        t, d = T.kol_t(T.v, sd); s_ = np.where((T.v[:, 0] * y_ > .1) & (T.kolW > .5), (t - 1.84) * .2, -1); s_ = np.minimum(s_, (.45 - np.where(bas_ > .5, pw_ * .9, pw_)) * .03)
        ve_, fe_, We_ = K.kes(T.v, T.f, s_, T.W); ve_, fe_, We_ = K.en_buyuk(ve_, fe_, We_); ve_ = ve_ + K.normaller(ve_, fe_) * .0030
        V2, F2, src, ast = K.kenarla(ve_, fe_, .0022, .005); tek("eldiven", V2, F2, np.tile(np.array([.13, .12, .12]), (len(V2), 1)) * (1 - .28 * ss(.2, .8, ast))[:, None], We_[src])
    # ---- yelekte yatay dolgu dikişleri
    for yq in np.arange(j["Chest"][1] - .02, uc + .02, .050 * o):
        for q in [q[0] for q in Y.kesit(v, f, v[:, 1] - yq) if len(q[0]) > 20]:
            vv, ff, _ = Y.serit(Yv, q, .0030, .0010, True, adim=.010, yum=2); tek("dolgu_dikis", vv, ff, YESK * .8, al0(vv))

ag = {}
for p in T.parca: ag[p["ad"]] = ag.get(p["ad"], 0) + len(p["f"])
print("üçgen", sum(ag.values()), sorted(ag.items(), key=lambda q: -q[1])[:18])
T.sade(dict(sandal=1200, taban=420, eldiven=3200))
ag = {}
for p in T.parca: ag[p["ad"]] = ag.get(p["ad"], 0) + len(p["f"])
print("hafif", sum(ag.values()), sorted(ag.items(), key=lambda q: -q[1])[:22])
if os.environ.get("DBG_RENK"):                                                                  # ölçüm: her parça ayrı renk
    import zlib
    for p_ in T.parca: h_ = zlib.crc32(p_["ad"].encode()); p_["c"] = np.tile(np.array([(h_ & 255) / 255, ((h_ >> 8) & 255) / 255, ((h_ >> 16) & 255) / 255]), (len(p_["v"]), 1)); print("RENK", p_["ad"], np.round(p_["c"][0], 2))
T.yaz(SET + "_" + g, "sifirdan_dbg" if os.environ.get("DBG_RENK") else "sifirdan")
