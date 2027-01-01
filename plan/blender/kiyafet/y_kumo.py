"""set_kumo_chunin / set_kumo_jonin: Kumo üniforması ANİMEDEN (2026-12-26).
Kaynak: refs/kiyafet/k_kumo2 (Darui tam boy, Kumo_Sensei, Kumo_Barrier_Team, Omoi), refs/kiyafet/k_kumo (Hachibi_subduing_team).
Ortak tasarım: lacivert boğazlı uzun kollu takım + bol pantolon; BEYAZ TEK OMUZLU sert göğüslük (sol omuzdan sağ koltuk altına verev kesik,
sağ omuz açık), sol göğüste dört kısa çizgi; kalçaya sarılı koyu bez (jōnin: Darui gibi dize inen uzun gri bez);
beyaz kolluk ve dizden bileğe beyaz kaval koruyucu, üstünde koyu kayışlar; koyu sandalet.
python y_kumo.py <m|f> [jonin]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, kit as K, yeni as Y, takim as TK
from kit import ss, nrm
from atolye import At
from scipy.spatial import ConvexHull, cKDTree
from scipy.ndimage import gaussian_filter1d as g1, maximum_filter1d
g = sys.argv[1] if len(sys.argv) > 1 else "m"; JON = len(sys.argv) > 2 and sys.argv[2] == "jonin"; SET = "set_kumo_jonin" if JON else "set_kumo_chunin"; T = Y.Terzi("chunin", g); o = T.o; j = T.j; er = g == "m"; AD = T.P.ad
UP, ON, SOL = np.array([0, 1.0, 0]), np.array([0, 0, 1.0]), np.array([1.0, 0, 0])
# renkler oyunun sıcak ışığında: beyaz plaka hafif soğuk, lacivert takım (oyundaki Kumo tanımı nv 0.12/0.14/0.24, wh 0.86/0.86/0.83)
YES = np.array([.80, .81, .84]); YESK = np.array([.30, .31, .36]); LAC = np.array([.120, .140, .240]) * (.92 if JON else 1); MAVI = np.array([.82, .83, .85]); LACK = LAC * .72; KIR = np.array([.80, .13, .11]); KIRK = np.array([.40, .045, .05])
BEZ = np.array([.30, .30, .33]) if JON else np.array([.10, .11, .19])
SARGI = np.array([.89, .87, .80]); SANDAL = np.array([.20, .18, .14]); GRI = np.array([.74, .75, .76]); TABAN = np.array([.095, .095, .12]); CANTA = np.array([.60, .50, .36]); METAL = np.array([.70, .71, .74])
boya = lambda v, f, c, cu=.9, le=.03, ol=.16, yum=8, e0=.0016, **k: TK.boya(v, f, c, cukur=cu, leke=le, olcek=ol, yum=yum, e0=e0, **k)[:, :3]
bi = lambda k: AD.index(k)


def tek(ad, v, f, c, W=None, n=None): return T.ekle(ad, v, f, c, W, n)


def disa(n, ref):
    """normal ref yönüne baksın"""
    n = np.atleast_2d(n); return np.where(((n * ref).sum(1) < 0)[:, None], -n, n)


def kilif(Yzs, a, b, f0, f1, kal, gen=0.0, ns=14, na=40, acik=0.0):
    """a→b uzvunu f0..f1 arasında saran TEK PARÇA sert kılıf (ayrı halkalar değil): kesit kesit yüzeye ışın, boy boyu yumuşatılır.
    gen: üst ucun (f0) bolluğu. Döner v, f, (bölüm merkezleri, eksen, yarıçap) — çizgiler aynı yarıçaptan"""
    ek = nrm((b - a)[None])[0]; a0 = nrm(np.cross(ek, [0, 0, 1.0])[None])[0]; b0 = np.cross(ek, a0); A = np.arange(na) * 2 * np.pi / na; d = np.cos(A)[:, None] * a0 + np.sin(A)[:, None] * b0
    t = np.linspace(f0, f1, ns); M = a + (b - a) * t[:, None]; R_ = np.zeros((ns, na))
    for k in range(ns):
        r = np.max([np.where(np.isfinite(q_), q_, 0) for q_ in (Yz.isin(np.tile(M[k], (na, 1)), d, .35)[0] for Yz in Yzs)], 0); ok = r > 0          # en dıştaki giysiye oturur (pantolonun içinde kalmaz)
        R_[k] = np.interp(np.arange(na), np.flatnonzero(ok), r[ok], period=na)
    Rh = maximum_filter1d(maximum_filter1d(R_, 5, axis=1, mode="wrap"), 3, axis=0, mode="nearest")          # pantolon kırışığının tepesi kılıfın içinde kalsın (yumuşatma tepeyi kesiyordu: arkada 5 mm taşıyordu)
    R_ = np.maximum(R_, g1(R_, 3, axis=1, mode="wrap")); R_ = g1(g1(R_, 2, axis=1, mode="wrap"), 1.5, axis=0, mode="nearest"); R_ = np.maximum(R_, g1(Rh, 1.5, axis=1, mode="wrap")); R0 = R_ + .002
    R_ = R0 + acik + gen * ss(.55, 0, (t - f0) / (f1 - f0))[:, None]; R_ = g1(R_, 4, axis=1, mode="wrap")          # açık + yuvarlak: kolun üstünde duran sert bilezik (kola yapışmaz)
    Ro = R_ + kal; O = M[:, None] + d[None] * Ro[..., None]; I = M[:, None] + d[None] * R0[..., None];          # iç yüz kolda: uçlar kalın kenar
    v = np.concatenate([O.reshape(-1, 3), I.reshape(-1, 3)]); m = ns * na; F = []
    for k in range(ns - 1):
        for q in range(na):
            q2 = (q + 1) % na; p00, p01, p10, p11 = k * na + q, k * na + q2, (k + 1) * na + q, (k + 1) * na + q2
            F += [[p00, p10, p11], [p00, p11, p01], [m + p00, m + p11, m + p10], [m + p00, m + p01, m + p11]]
    for k, sg in ((0, 1), (ns - 1, -1)):
        for q in range(na):
            q2 = (q + 1) % na; o0, o1 = k * na + q, k * na + q2; F += [[o0, m + o1, m + o0], [o0, o1, m + o1]] if sg > 0 else [[o0, m + o0, m + o1], [o0, m + o1, o1]]
    F = np.array(F); c = v[F].mean(1); nq = np.cross(v[F[:, 1]] - v[F[:, 0]], v[F[:, 2]] - v[F[:, 0]]); ax = a + np.outer((c - a) @ ek, ek)
    if (np.einsum("ij,ij->i", nq[:2 * (ns - 1) * na:2], (c - ax)[:2 * (ns - 1) * na:2])).mean() < 0: F = F[:, ::-1]
    return v, F, (M, d, Ro)


def boyuna(M, d, Ro, n_, en, kal):
    """kılıf boyunca uzanan n_ ince kabarık çizgi (kullanıcı örneği + kaynak: kolluk ve bacaklıkta çizgiler BOYUNA)"""
    na = len(d); ek = nrm((M[-1] - M[0])[None])[0]; V, F, o_ = [], [], 0
    for q in np.linspace(0, na, n_, endpoint=False).astype(int):
        P = M[1:-1] + d[q] * (Ro[1:-1, q] + .0002)[:, None]; N = np.tile(d[q], (len(P), 1)); B = np.tile(nrm(np.cross(ek, d[q])[None])[0], (len(P), 1))
        v, f, _ = Y.supur(P, N, B, [(-.0012, -en / 2), (kal, -en / 2), (kal, en / 2), (-.0012, en / 2)]); V.append(v); F.append(f + o_); o_ += len(v)
    return np.concatenate(V), np.concatenate(F)


def cizgi(M, d, Ro, k, en, kal, na=40):
    """kılıfın k. kesitinde ince koyu oyuk çizgi (kılıf yüzeyinden hafif kabarık şerit)"""
    P = M[k] + d * (Ro[k] + .0002)[:, None]; ek = nrm((M[-1] - M[0])[None])[0]
    return Y.supur(P, d, np.tile(ek, (len(P), 1)), [(-.0015, -en / 2), (kal, -en / 2), (kal, en / 2), (-.0015, en / 2)], True)[:2]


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


# ================================================================ 1) lacivert üst: boğazlı, uzun kollu (kol kırışığı Blender kumaş benzetiminden)
ic_alt = j["Hips"][1] - .015 * o; bilek = 1.95; zn = j["Neck"][2]
Bi = T.govde_boru(ic_alt - .03, j["UpperChest"][1], lambda y, A: .0055 * o, sark=.25)
def alan_ic(p):
    d, fi, w = T.Y.isaretli(p, 8); kw = T.Y.al(T.kolW, fi, w); tl, _ = T.kol_t(p, "Left"); tr, _ = T.kol_t(p, "Right"); t = np.where(p[:, 0] > 0, tl, tr)
    return Y.smin(d - (.0050 + kw * (.0035 + .0065 * ss(.25, 1.0, t) + .0030 * ss(1.3, 1.9, t))) * o, T.boru_uzak(p, Bi), .010)
v, f = K.sdf_ag(alan_ic, [-.62, ic_alt - .04, -.22], [.62, j["Neck"][1] + .10 * o, .22], h=.0090, yum=1.3, duz=5)
bz = j["Neck"][1] + (.052 if er else .056) * o; bogaz = lambda p: bz - p[:, 1] - .60 * np.maximum(p[:, 2] - zn, 0) - .20 * np.minimum(p[:, 2] - zn, 0)
v, f = K.kes(v, f, bogaz(v)); v, f = K.kes(v, f, v[:, 1] - ic_alt)
for sd in Y.YON: t, d = T.kol_t(v, sd); v, f = K.kes(v, f, np.where((v[:, 0] * Y.YON[sd] > .1) & (d < .12), (bilek - t) * .2, .05))
v, f = K.en_buyuk(v, f); v = K.kenar_duz(v, f, sig=.008)
rest = v.copy()
for sd, y_ in Y.YON.items():                                                                     # dirsekte ve bilek üstünde kumaş fazlası → kırışık
    a, b, c = j[sd + "UpperArm"], j[sd + "LowerArm"], j[sd + "Hand"]; t, d = T.kol_t(v, sd); m = (v[:, 0] * y_ > .06) & (d < .12); L1, L2 = np.linalg.norm(b - a), np.linalg.norm(c - b); u = np.where(t < 1, t * L1, L1 + (t - 1) * L2)
    s_ = np.linspace(-.05, L1 + L2 + .03, 200); yg = .03 + .20 * np.exp(-((s_ - L1) / .050) ** 2) + .24 * np.exp(-((s_ - L1 - L2 + .045) / .045) ** 2); yg[s_ < .03] = 0; ek = np.interp(u, s_, np.r_[0, np.cumsum(yg[1:] * np.diff(s_))])
    D = np.where((t < 1)[:, None], nrm((b - a)[None]), nrm((c - b)[None])); rest += np.where(m[:, None], D * ek[:, None], 0)
pin = np.zeros(len(v)); pin[np.abs(bogaz(v)) < .012] = 1; pin = np.maximum(pin, ss(ic_alt + .05, ic_alt + .01, v[:, 1])); pin = np.maximum(pin, .75 * ((T.Y.al(T.kolW, *T.Y.isaretli(v, 8)[1:]) < .2) & (v[:, 1] < j["UpperChest"][1] - .02)))
for sd, y_ in Y.YON.items(): t, d = T.kol_t(v, sd); pin = np.maximum(pin, np.where((v[:, 0] * y_ > .1) & (d < .12), ss(bilek - .07, bilek - .01, t), 0))
w = T.sim("ic", v, f, rest, pin, [], kare=34, egil=.7, ger=22, mes=.003); dd, _, _ = T.Y.isaretli(w, 8); print("üst benzetim: en derin mm", (dd.min() * 1000).round(1), "yer", w[dd.argmin()].round(3), "5 mm'den derin köşe", int((dd < -.005).sum())); v = K.duzle(w, f, 6)
Wi = K.agirlik(v, f, T.Y, T.W, 10); v, f, Wi = ham_sade(v, f, Wi, 3000, .006); Yi = K.Yuzey(v, f); iv, iW = v.copy(), Wi
IC = (v.copy(), f.copy(), Wi.copy())          # gövdesi yelek kurulunca kesilir (görünmeyen alt kat), sonra kenarlanır
L = [l for l in K.donguler(f) if v[l][:, 1].mean() > j["Neck"][1]]
if L: P = Y.yumusat(Y.yeniden(v[max(L, key=len)], 48, True), 2, True); N = nrm((P - P.mean(0)) * [1, .15, 1]); vv, ff, _ = Y.supur(P, N, np.tile(-UP, (48, 1)), Y.yuvar(.0060, .026 * o, .0026) - [.0022, .002], True); tek("ic_bogaz", vv, ff, LAC * 1.08, kopya(vv, iv, iW))
for sd in ():                                                                                     # Kiri: bilek manşeti yok, kolluk bileğe dek örter (manşet kolluğun içinden çıkıyordu)
    mb = j[sd + "Hand"]; ek = nrm((mb - j[sd + "LowerArm"])[None])[0]; mer = j[sd + "LowerArm"] + (mb - j[sd + "LowerArm"]) * (bilek - 1 - .045); vv, ff, _, _, _ = Y.halka(T, Yi, mer, ek, .022 * o, .0028, na=40, ic=.003); tek("ic_manset", vv, ff, LACK * 1.15, kopya(vv, iv, iW))

# ================================================================ 2) bol lacivert pantolon (tek parça; paça sargının üstüne kabarır)
diz = j["LeftLowerLeg"][1]; ay = j["LeftFoot"][1]; bel = j["Hips"][1] + .055 * o; sb = ay + .40 * (diz - ay)          # sb: bilek sargısının üstü
kb = T.govde_boru(j["LeftUpperLeg"][1] - .01, bel + .02, lambda y, A: .0105 * o, sark=.06)
def pay_p(y):
    bol = .0105 + .0055 * ss(bel - .06, bel - .20, y) + .0050 * ss(diz + .10, diz - .04, y) + .0120 * np.exp(-((y - sb - .042 * o) / (.030 * o)) ** 2)
    return (bol * (1 - ss(sb + .022 * o, sb - .004, y)) + .0042 * ss(sb + .022 * o, sb - .004, y)) * o
def alan_p(p):
    d, fi, w = T.Y.isaretli(p, 8); return Y.smin(d - pay_p(p[:, 1]), T.boru_uzak(p, kb), .008)
v, f = K.sdf_ag(alan_p, [-.30, ay - .02, -.22], [.30, bel + .03, .22], h=.0092, yum=1.3, duz=5); v, f = K.kes(v, f, bel - v[:, 1]); v, f = K.kes(v, f, v[:, 1] - (ay + .030 * o)); v, f = K.en_buyuk(v, f); v = K.kenar_duz(v, f)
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

# ================================================================ 3) bilek sargısı (iki bacak; aşağıdan yukarı sarılır, üst tur alttakinin üstüne biner)
for sd in ():                                                                                     # Kiri: bilekte sargı yerine kaval koruyucu (aşağıda)
    a, b = j[sd + "LowerLeg"], j[sd + "Foot"]; ek = nrm((b - a)[None])[0]; n_ = max(5, int(round((sb + .006 - ay - .040 * o) / (.0175 * o))))
    for i in range(n_):
        yy = ay + .040 * o + (i + .5) * (sb + .006 - ay - .040 * o) / n_; t_ = (a[1] - yy) / (a[1] - b[1]); mer = a + (b - a) * t_; e = (.10, -.07)[i % 2]
        vv, ff, _, _, _ = Y.halka(T, T.Y, mer, -ek, .0205 * o, .0026, yuk=.0060 * o + .0006 * i, na=24, egim=(e, .03), ic=.002); tek("sargi", vv, ff, SARGI * (1 - .045 * (i % 2)) - .02 * (i == n_ - 1))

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
    b = (yk - .006 * o - p[:, 1]) - .30 * (p[:, 2] - zn)          # Kiri: V yok, plaka boyun dibine dek
    el = np.sqrt((p[:, 0] / ex_) ** 2 + ((p[:, 2] - ezc) / ez_) ** 2) - 1
    s_ = ss(zn, zn + .04, p[:, 2]); return np.maximum(el * .06, hcap - .010 * o - p[:, 1]) * (1 - s_) + b * s_          # arkada ve yanda yalnız elips, önde V / plaka kenarı
kolt0 = uc - .070 * o
def verev(p):
    """> 0 kalır: sağ koltuk altından sol boyun dibine yükselen verev kenar; sol omuz kayış gibi kalır (Darui, Kumo_Sensei)"""
    return kolt0 + (hcap + .03 - kolt0) * ss(-.13 * o, .055 * o, p[:, 0]) - p[:, 1]
v, f = K.kes(v0, f0, boyun(v0)); v, f = K.kes(v, f, v[:, 1] - yv0); v, f = K.kes(v, f, oyuk(v)); v, f = K.kes(v, f, verev(v)); v, f = K.en_buyuk(v, f); v = K.kenar_duz(v, f, sig=.013)
Ln = max(K.donguler(f), key=lambda l: v[l][:, 1].mean())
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
# kolluğun örttüğü ön kol: gömlek kolu kesilir (kolluğun içinden dışarı taşıyordu; kolluk iç yüzü kolda, uçları kalın kenar)
def kolluk_ici(p):
    z = np.full(len(p), -1.0)
    for sd in Y.YON:
        l0, hh = j[sd + "LowerArm"], j[sd + "Hand"]; L_ = np.linalg.norm(hh - l0); e_ = (hh - l0) / L_; t_ = (p - l0) @ e_ / L_; r_ = np.linalg.norm((p - l0) - np.outer(t_ * L_, e_), axis=1)
        z = np.maximum(z, np.minimum.reduce([t_ - .18, (bilek - 1 - .010) - t_, .09 - r_]))
    return z
vi_, fi_, Wi_ = K.kes(vi_, fi_, np.minimum(np.maximum(np.maximum(.055 - dB, kwi - .35), ort), -kolluk_ici(vi_)), Wi_); vi_, fi_, Wi_ = K.en_buyuk(vi_, fi_, Wi_)
V2, F2, src, ast = K.kenarla(vi_, fi_, .0030, .014, adim=3, haric=lambda P: TB.query(P)[0].mean() > .035); tek("ic", V2, F2, np.where((ast > .6)[:, None], LAC * .6, boya(vi_, fi_, LAC, .9, .02, yum=10)[src]), Wi_[src])
V2, F2, src, ast = K.kenarla(v, f, .0060, .016, adim=3); py_ = tek("yelek", V2, F2, np.where((ast > .6)[:, None], YESK * .70, boya(v, f, YES, .9, .035)[src]), Wv[src]); 

# ---- verev kenar boyunca kabarık çift şerit + sol göğüste dört kısa çizgi (Kumo zırhının işareti)
for l in K.donguler(f):
    P = v[l]
    if np.ptp(P[:, 1]) < .06: continue
    P = Y.yumusat(Y.yeniden(P, 160, True), 3, True); c_ = P.mean(0); Pi = P + nrm((c_ - P) * [1, 1, 0]) * .012 * o; Pi, _, _, _ = Yv.yakin(Pi)
    vv, ff, _ = Y.serit(Yv, Y.yumusat(Y.yeniden(Pi, 160, True), 2, True), .0030, .0011, True, adim=.010, yum=1.0); tek("plaka_serit", vv, ff, YESK, al0(vv))
yc_ = j["Chest"][1] + .045 * o
for k in range(4):
    qg_, ng_ = At.at(Yv, np.array([[.050 * o + k * .0105 * o, yc_, .3]]), ON, .4); ng_ = disa(ng_, ON)[0]; tg = nrm((UP - ng_ * (UP @ ng_))[None])[0]
    vv, ff = Y.kutu(qg_[0] + ng_ * .0020, np.cross(tg, ng_), tg, ng_, .0030 * o, .0240 * o, .0012, .0006); tek("cizgi", vv, ff, YESK, al0(vv))
# ---- önlük: bel bandının altında önde ve arkada İKİŞER sert plaka (plakalı etek); her plaka bütün olarak kendi bacağıyla döner
#      (tek levhada orta kalçaya, kenar bacağa bağlıydı: koşuda levha çekiştirilip köşesi yırtık gibi buruşuyordu)
for zy in (1, -1):
    for sg in (1, -1):
        nx_, ns_ = 12, 12; xg_ = np.linspace(.035, 1, nx_) * sg; sg_ = np.linspace(0, 1, ns_); X_, S_ = np.meshgrid(xg_, sg_, indexing="ij")
        wt = .125 * o; L_ = ((.30 if JON else .15) if zy > 0 else (.27 if JON else .13)) * o; ytp = y0 + .004          # kalça bezi: jōnin dize iner (Darui)
        PX = X_ * wt * (1 - .08 * S_); PY = ytp - S_ * L_ * (1 - .12 * np.abs(X_) ** 4); Pq = np.stack([PX, PY, np.full(PX.shape, zy * .45)], -1).reshape(-1, 3)
        tH = Yk.isin(Pq, np.tile(-zy * ON, (len(Pq), 1)), .8)[0]; zz = (.45 - tH) * zy; zz = np.where(np.isfinite(zz), zz, np.nan).reshape(nx_, ns_)
        zz = np.where(np.isnan(zz), np.nanmax(zz * zy) * zy, zz); zz = np.tile((zz * zy)[:, :4].max(1)[:, None], (1, ns_)) * zy          # dikey sert plaka: üst kısmın en önüne göre, kasığı izlemez
        zz = g1(zz, 1.2, axis=0, mode="nearest") + zy * (.0090 + .0380 * S_ ** 1.3) * o          # bez aşağı doğru bacaktan açılır: koşuda uyluk altına sığar
        G = np.stack([PX, PY, zz], -1); du = np.gradient(G, axis=0); dv = np.gradient(G, axis=1); sgn = 1.0 if (np.cross(du, dv)[..., 2] * zy).sum() > 0 else -1.0
        va, fa = Y.levha(G, sgn * .0030 * o, .5); Sa = np.clip((ytp - va[:, 1]) / L_, 0, 1)
        k_ = .60 * ss(.05, .75, Sa); Wa = np.zeros((len(va), T.W.shape[1])); Wa[:, bi("Hips")] = 1 - k_; Wa[:, bi(("Left" if sg > 0 else "Right") + "UpperLeg")] += k_          # plaka genişliğince aynı ağırlık: bükülmez
        tek("bez", va, fa, boya(va, fa, BEZ, .8, .03, yum=4), Wa)

# ---- ön kol ve kaval koruyucuları: TEK PARÇA açık mavi-gri sert kılıf, üstünde ince koyu yatay çizgiler (kaynak: kolda düz kılıf + çizgi)
# kolluk: kola oturan ince kılıf, bilekten dirseğin altına; boyuna çizgili (kullanıcı örneği kolluk.png + kaynak kare)
for sd in Y.YON:
    l0, hh = j[sd + "LowerArm"], j[sd + "Hand"]; vv, ff, (M_, d_, R_) = kilif([Yi], l0, hh, .14, bilek - 1 - .006, .0030, gen=0.0, acik=.0015 * o, ns=16, na=48); tek("kol_koruyucu", vv, ff, MAVI, kopya(vv, iv, iW))
    for k_ in (3, 12): vv, ff = cizgi(M_, d_, R_, k_, .0070 * o, .0012, 48); tek("kol_kayis", vv, ff, LACK, kopya(vv, iv, iW))
# bacaklık: bilekten dizin altına, pantolonun üstünde; boyuna çizgili
for sd in Y.YON:
    a, b = j[sd + "LowerLeg"], j[sd + "Foot"]; f1 = (a[1] - (ay + .045 * o)) / (a[1] - b[1]); f0 = (a[1] - (ay + .70 * (diz - ay))) / (a[1] - b[1])
    vv, ff, (M_, d_, R_) = kilif([T.Y, Yk], a, b, f0, f1, .0035, gen=0.0, ns=18, na=56, acik=.002 * o); Wk = kopya(vv, pv, pW); tek("kaval", vv, ff, MAVI, Wk)          # pantolonla aynı bükülür: koşuda pantolon arkadan taşmaz
    for k_ in (3, 9, 15): vv, ff = cizgi(M_, d_, R_, k_, .0080 * o, .0014, 56); tek("kaval_kayis", vv, ff, LACK, kopya(vv, pv, pW))

ag = {}
for p in T.parca: ag[p["ad"]] = ag.get(p["ad"], 0) + len(p["f"])
print("üçgen", sum(ag.values()), sorted(ag.items(), key=lambda q: -q[1])[:18])
T.sade(dict(sandal=1200, taban=420))
ag = {}
for p in T.parca: ag[p["ad"]] = ag.get(p["ad"], 0) + len(p["f"])
print("hafif", sum(ag.values()), sorted(ag.items(), key=lambda q: -q[1])[:22])
if os.environ.get("DBG_YALNIZ"): T.parca = [p_ for p_ in T.parca if p_["ad"] in os.environ["DBG_YALNIZ"].split(",")]          # ölçüm: yalnız istenen parçalar
if os.environ.get("DBG_RENK"):                                                                  # ölçüm: her parça ayrı renk
    import zlib
    for p_ in T.parca: h_ = zlib.crc32(p_["ad"].encode()); p_["c"] = np.tile(np.array([(h_ & 255) / 255, ((h_ >> 8) & 255) / 255, ((h_ >> 16) & 255) / 255]), (len(p_["v"]), 1)); print("RENK", p_["ad"], np.round(p_["c"][0], 2))
if os.environ.get("DBG_KAV"):
    a, b = j["LeftLowerLeg"], j["LeftFoot"]; e_ = nrm((b - a)[None])[0]; u_ = nrm(np.cross(e_, [0, 0, 1.0])[None])[0]; w_ = np.cross(e_, u_)
    def sil(P): q = P - a; h = q @ e_; return h, np.arctan2(q @ w_, q @ u_), np.linalg.norm(q - np.outer(h, e_), axis=1)
    kv_ = np.concatenate([p_["v"] for p_ in T.parca if p_["ad"] == "kaval" and p_["v"][:, 0].mean() > 0]); hk, ak, rk = sil(kv_)
    tr = cKDTree(np.c_[hk, np.cos(ak) * .05, np.sin(ak) * .05]); h0, h1 = hk.min() + .01, hk.max() - .01
    for nm in ("pant", "pant_dikis", "ic"):
        for p_ in [p_ for p_ in T.parca if p_["ad"] == nm]:
            hp, ap, rp = sil(p_["v"]); m_ = (hp > h0) & (hp < h1) & (rp < .12)
            if not m_.any(): continue
            idx = tr.query(np.c_[hp[m_], np.cos(ap[m_]) * .05, np.sin(ap[m_]) * .05], k=8)[1]; ro = rk[idx].max(1); fark = rp[m_] - ro
            print("KAV", nm, m_.sum(), "dışarıda", int((fark > 0).sum()), "en çok %.4f" % fark.max(), "açı", np.round(np.degrees(ap[m_][fark > 0]), 0)[:12], "yük", np.round(hp[m_][fark > 0], 3)[:12])
    sys.exit()
T.yaz(SET + "_" + g, "sifirdan_dbg" if os.environ.get("DBG_RENK") else "sifirdan")
