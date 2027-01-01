"""set_joki: Jōki Yoroi Takımı, EN BAŞTAN (2026-12-27). Kaynak: Han (Beş Kuyruk jinchūriki'si; refs/kiyafet/han/Han's_Appearance.png, Han.png)
+ oyundaki eski model (_tmp/kiyafet_bl/gor/joki_eski.jpg). Renkler referanstan ölçüldü.
Tasarım: içte kızıl, yatay dilimli zırh kat (yüksek dilimli yaka, dibinde altın perçinli halka), omuzdan eldivene şişkin dilimli kızıl kollar;
üstte haki, kolsuz, önü V açık yelek (omuz ağzı yıpranmış dişli, yaka kenarı koyu biye, kuşağın altında önü yırtmaçlı, uyluğa iner);
belde geniş koyu kuşak; kuşağın altından (yeleğin altından) dize inen altı parça kızıl dilimli etek plakası (kusazuri);
haki bol pantolon (bileğin üstünde büzülür, ince sargı), baldırda ip bağ. Eldiveni oz_bitir eski dosyadan alır; kasa, yüz bezi ve Jōki ocağı ayrı eşya.
python y_joki.py <m|f>  → _tmp/kiyafet_bl/ozgun/set_joki_<g>.bin   sonra oz_bitir.py + ayak_bak.py"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, kit as K, yeni as Y, takim as TK
from kit import ss, nrm
from atolye import At
from scipy.ndimage import gaussian_filter1d as g1, median_filter
from scipy.spatial import cKDTree
g = sys.argv[1] if len(sys.argv) > 1 else "m"; T = Y.Terzi("joki", g); o = T.o; j = T.j; er = g == "m"; AD = T.P.ad; bi = AD.index
UP, ON = np.array([0, 1.0, 0]), np.array([0, 0, 1.0])
RED = np.array([.610, .175, .190]); RD2 = RED * .70; OL = np.array([.410, .400, .310]); OL2 = OL * .66; PANT = np.array([.370, .360, .280]); KUS = np.array([.110, .105, .080])
ALT = np.array([.680, .540, .260]); IP = np.array([.700, .600, .410]); GLV = np.array([.240, .230, .180])
boya = lambda v, f, c, cu=.9, le=.03, ol=.16, yum=8, e0=.0016: TK.boya(v, f, c, cukur=cu, leke=le, olcek=ol, yum=yum, e0=e0)[:, :3]
kalca = j["Hips"][1]; uc = j["UpperChest"][1]; ny = j["Neck"][1]; zn = j["Neck"][2]; diz = j["LeftLowerLeg"][1]; ay = j["LeftFoot"][1]; gy = j["Chest"][1]
cz = (j["Hips"][2] + zn) / 2; zk = j["Hips"][2]
HED = {}
et = kalca - .100 * o                                                                                  # yelek eteği: uyluğun üstü
sb = ay + .22 * (diz - ay)                                                                             # pantolonun ağzı: bileğin üstü
BIL = .30                                                                                              # yelek kolsuz: beden kabuğu üst kolda biter, omuz ağzı ayrıca kesilir
yb = kalca + .040 * o                                                                                  # kuşak
RIB = .033 * o                                                                                         # zırh dilimi aralığı
def tek(ad, v, f, c, W=None, n=None): return T.ekle(ad, v, f, c, W, n)
def kopya(vv, kv, kW): return Y.agirlik_kop(T, vv, kv, kW)
def kol_tt(p): return np.where(p[:, 0] > 0, T.kol_t(p, "Left")[0], T.kol_t(p, "Right")[0])
def kol_tmax(p): return np.maximum(T.kol_t(p, "Left")[0] * (p[:, 0] > 0), T.kol_t(p, "Right")[0] * (p[:, 0] < 0))
def kolW_al(p): _, fi, w = T.Y.isaretli(p, 8); return T.Y.al(T.kolW, fi, w)
def firca(Yz, P, w, kal=.0004):
    """yüzeydeki eğri boyunca uçları incelen fırça izi (dikiş çizgisi)"""
    q, fi, w_, _ = Yz.yakin(P); N = nrm(Yz.al(Yz.n, fi, w_)); Tg = nrm(np.gradient(q, axis=0)); Bn = nrm(np.cross(N, Tg)); prof = np.stack([np.stack([np.full_like(w, -.0004), -w], 1), np.stack([np.full_like(w, kal), -w], 1), np.stack([np.full_like(w, kal), w], 1), np.stack([np.full_like(w, -.0004), w], 1)], 1)
    return Y.supur(q + N * .0003, N, Bn, prof)[:2]
def disk(c, n, r, h, na=22):
    """düğme: alt yüzü kumaşa gömülü, kenarı yuvarlak, ortası hafif çukur yassı disk"""
    n = nrm(np.atleast_2d(n))[0]; X = nrm(np.cross(UP, n)[None])[0]; Yv = np.cross(n, X); A = np.linspace(0, 2 * np.pi, na, endpoint=False)
    hal = [(r * .90, -.0008), (r, h * .45), (r * .86, h), (r * .45, h * .86)]; V = [c - n * .0010]
    for rr, hh in hal: V += list(c + n * hh + np.outer(np.cos(A) * rr, X) + np.outer(np.sin(A) * rr, Yv))
    V.append(c + n * h * .80); V = np.array(V); F = []; i = np.arange(na); i2 = (i + 1) % na
    F += list(np.stack([np.zeros(na, int), 1 + i2, 1 + i], 1))
    for k in range(len(hal) - 1): a0, a1 = 1 + k * na, 1 + (k + 1) * na; F += list(np.stack([a0 + i, a0 + i2, a1 + i2], 1)) + list(np.stack([a0 + i, a1 + i2, a1 + i], 1))
    s = 1 + (len(hal) - 1) * na; F += list(np.stack([s + i, s + i2, np.full(na, len(V) - 1)], 1)); return V, np.array(F)
def kenar_biye(v, f, Yz, W, renk, kal=.0060, en=.0100, ad="biye", sec_=None):
    """parçanın kenar döngülerine koyu biye (sec_: döngü seçici)"""
    for l in K.donguler(f):
        if sec_ is not None and not sec_(v[l]): continue
        P = Y.yumusat(Y.yeniden(v[l], max(60, int(len(l) * 1.1)), True), 1.2, True); q, fi, w, _ = Yz.yakin(P); N = nrm(Yz.al(Yz.n, fi, w)); Tg = nrm(np.roll(P, -1, 0) - np.roll(P, 1, 0)); Bn = nrm(np.cross(N, Tg))
        ic_ = Yz.yakin(P + Bn * .006)[0]; ic_y = np.linalg.norm(ic_ - (P + Bn * .006), axis=1) < .003; Bn = np.where(ic_y[:, None], Bn, -Bn)
        vv, ff, _ = Y.supur(P, N, Bn, Y.yuvar(kal, en * o, kal * .42) - [kal * .48, .0012], True); tek(ad, vv, ff, renk, kopya(vv, v, W))



# ================================================================ 1) KIZIL DİLİMLİ ZIRH KAT: gövde + yüksek dilimli yaka (yeleğin V'sinden ve boyunda görünür); kolu omuzda biter, dilimli kol ayrı
ic_alt = kalca - .030 * o
HB = ny + np.arange(-.004, .0881, .008) * o; WHd = T.W[:, bi("Head")]
def boyun_olc(yy):
    m = (np.abs(T.v[:, 1] - yy) < .006) & (T.kolW < .1) & (np.abs(T.v[:, 0]) < .12) & (np.abs(T.v[:, 2] - zn) < .14); q = T.v[m & (WHd < .45)]; r = T.v[m & (np.abs(T.v[:, 0]) < .03) & (T.v[:, 2] < zn - .02)]
    return (np.abs(q[:, 0]).max() if len(q) > 3 else np.nan), (q[:, 2].max() if len(q) > 3 else np.nan), (r[:, 2].min() if len(r) else np.nan)
NO = np.array([boyun_olc(yy) for yy in HB])
for c in range(3): ok = np.isfinite(NO[:, c]); NO[:, c] = np.interp(HB, HB[ok], NO[ok, c])
NO[:, 0] = np.maximum(NO[:, 0], np.r_[NO[1:, 0], NO[-1, 0]]); NO[:, 1] = np.maximum.accumulate(NO[:, 1]); NO[:, 2] = np.minimum(NO[:, 2], np.r_[NO[1:, 2], NO[-1, 2]])
def boyun_tup(p):
    """boyun ölçüsünden elips tüp (çene dışarıda kalır)"""
    bx, zf, zb = (np.interp(p[:, 1], HB, NO[:, c]) for c in range(3)); ex = bx + .0055 * o; ef, eb = zf + .0055 * o, zb - .0055 * o; bc, ez = (ef + eb) / 2, (ef - eb) / 2
    return np.maximum((np.sqrt((p[:, 0] / ex) ** 2 + ((p[:, 2] - bc) / ez) ** 2) - 1) * np.minimum(ex, ez), (ny - .03 * o) - p[:, 1])
def alan_ic(p):
    d, fi, w = T.Y.isaretli(p, 8); return Y.smin(d - (.0040 + .0012 * ss(1.2, 1.9, kol_tt(p))) * o + .25 * ss(ny + .010 * o, ny + .034 * o, p[:, 1]), boyun_tup(p), .007)
ylo_ic = min(ic_alt, j["LeftHand"][1], j["RightHand"][1]) - .06
v, f = K.sdf_ag(alan_ic, [-.80, ylo_ic, -.24], [.80, ny + .10 * o, .24], h=.0085, yum=1.3, duz=5)
bz_ic = ny + .064 * o; v, f = K.kes(v, f, bz_ic - v[:, 1] - .38 * np.maximum(v[:, 2] - zn, 0)); v, f = K.kes(v, f, v[:, 1] - ic_alt)
kw = kolW_al(v); v, f = K.kes(v, f, np.where(kw > .35, (.34 - kol_tmax(v)) * .2, .05)); v, f = K.en_buyuk(v, f); v = K.kenar_duz(v, f, sig=.008)
v, f = K.bol(v, f)[:2]; n = K.normaller(v, f); rb_ = .5 + .5 * np.cos((v[:, 1] - ny) / RIB * 2 * np.pi); v = K.duzle(v + n * (.0026 * o * rb_ ** .6)[:, None], f, 1)   # yatay zırh dilimleri
Wi = K.agirlik(v, f, T.Y, T.W, 10); iv, iW, i_f = v.copy(), Wi, f.copy()
rb_ = .5 + .5 * np.cos((v[:, 1] - ny) / RIB * 2 * np.pi); ci = boya(v, f, RED, .7, .02, yum=10) * (.58 + .42 * rb_ ** .5)[:, None]
V2, F2, src, ast = K.kenarla(v, f, .0028, .010, adim=3); tek("ic", V2, F2, np.where((ast > .6)[:, None], RD2 * .8, ci[src]), Wi[src]); HED["ic"] = 10000
for l in K.donguler(f):
    if len(l) < 16: continue
    P = v[l]
    if P[:, 1].mean() > ny:                                                                            # boğaz ağzı: ince kıvrık kenar
        P = Y.yumusat(Y.yeniden(P, 72, True), 1.5, True); N = nrm((P - P.mean(0)) * [1, .15, 1])
        vv, ff, _ = Y.supur(P, N, np.tile(-UP, (72, 1)), Y.yuvar(.0050, .010 * o, .0022) - [.0020, .0015], True); tek("ic_bogaz", vv, ff, RD2, kopya(vv, iv, iW)); HED["ic_bogaz"] = 400
Yi = K.Yuzey(iv, i_f)
hv, hf, _, Ph, Nh = Y.halka(T, Yi, np.array([0, ny - .004 * o, zn - .010 * o]), UP, .017 * o, .0042, yuk=.0012, na=112, ic=.002); tek("kemer", hv, hf, boya(hv, hf, RD2 * .85, .5, .02, yum=3), kopya(hv, iv, iW))
for k_ in range(14):                                                                                   # yaka dibindeki halkada altın perçinler
    i_ = int(k_ * len(Ph) / 14); vv, ff = disk(Ph[i_] + Nh[i_] * (.0042 + .0010), Nh[i_], .0050 * o, .0030); tek("toka", vv, ff, boya(vv, ff, ALT, .4, .01, yum=2), kopya(vv, iv, iW))
HED["toka"] = 600

# ================================================================ 2) DİLİMLİ KIZIL KOLLAR: omuzdan eldivenin ağzına şişkin halka halka dilimler (dilim içinde ince dikey dikiş izleri)
Ykd = K.Yuzey(T.v, T.f[(T.kolW > .45)[T.f].all(1)])
NA_K = 34; T0, T1, NSEG = .10, 1.42, 8
for sd, y_ in Y.YON.items():
    a, b, c = j[sd + "UpperArm"], j[sd + "LowerArm"], j[sd + "Hand"]
    TS = np.linspace(T0, T1, 88); ME = []
    for t in TS:
        mer, e = (a + (b - a) * t, nrm((b - a)[None])[0]) if t < 1 else (b + (c - b) * (t - 1), nrm((c - b)[None])[0])
        q = T.v - mer; ax_ = q @ e; r_ = np.linalg.norm(q - np.outer(ax_, e), axis=1); m = (np.abs(ax_) < .008) & (r_ < .10) & (T.v[:, 0] * y_ > .06) & (T.kolW > .45)
        ME.append(T.v[m].mean(0) if m.sum() > 8 else mer)
    ME = g1(median_filter(np.array(ME), size=(7, 1), mode="nearest"), 2.0, axis=0, mode="nearest"); EE = nrm(np.gradient(ME, axis=0))
    A = np.arange(NA_K) * 2 * np.pi / NA_K; R = np.zeros((len(TS), NA_K)); D = np.zeros((len(TS), NA_K, 3))
    for i, (mer, e) in enumerate(zip(ME, EE)):
        a0 = nrm(np.cross(e, [0, 0, 1.0])[None])[0]; b0 = np.cross(e, a0); d = np.cos(A)[:, None] * a0 + np.sin(A)[:, None] * b0; D[i] = d
        t_ = Ykd.isin(np.tile(mer, (NA_K, 1)), d, .10)[0]; ok = np.isfinite(t_)
        r = np.interp(np.arange(NA_K), np.flatnonzero(ok), t_[ok], period=NA_K) if ok.sum() > 6 else np.full(NA_K, .045); md = np.median(r); R[i] = np.clip(r, .80 * md, 1.10 * md)
    R = g1(g1(R, 2.0, axis=1, mode="wrap"), 1.5, axis=0, mode="nearest"); R = np.maximum(R, g1(R, 4, axis=1, mode="wrap")); tw = TS[:, None]
    u = (tw - T0) / (T1 - T0) * NSEG; fr = u - np.floor(u); rib = np.sin(np.pi * fr) ** .6
    amp = .017 * o * ss(T0, .22, tw) * ss(T1, 1.26, tw); R = R + (.0080 + .0030 * ss(1.40, 1.20, tw)) * o + amp * rib + .0010 * o * np.cos(A[None] * 18) * rib
    V = (ME[:, None, :] + D * R[..., None]).reshape(-1, 3); n_, m_ = len(TS), NA_K; I_, J_ = np.meshgrid(np.arange(n_ - 1), np.arange(m_), indexing="ij")
    a_ = (I_ * m_ + J_).ravel(); b_ = (I_ * m_ + (J_ + 1) % m_).ravel(); c_ = ((I_ + 1) * m_ + (J_ + 1) % m_).ravel(); d_ = ((I_ + 1) * m_ + J_).ravel()
    F = np.concatenate([np.stack([a_, c_, b_], 1), np.stack([a_, d_, c_], 1)])
    if np.einsum("ij,ij->i", K.normaller(V, F)[: m_ * 4], (V - np.repeat(ME, m_, 0))[: m_ * 4]).mean() < 0: F = F[:, ::-1]
    W = K.agirlik(V, F, T.Y, T.W, 10)
    cc = boya(V, F, RED, .5, .02, yum=4) * ((.55 + .45 * rib ** .5) * (1 - .12 * (np.cos(A[None] * 18) < -.55)))[..., None].reshape(-1, 1)
    tek("kol", V, F, cc, W)
HED["kol"] = 12000                                                                                    # sadeleştirme yok: keskin dilimlerde yüz ters döner
# ---- uzun koyu eldiven ağzı: kızıl kolun altından bileğe (eli eski dosyanın eldiveni örter); üstü geniş kalın manşet
for sd, y_ in Y.YON.items():
    a, b, c = j[sd + "UpperArm"], j[sd + "LowerArm"], j[sd + "Hand"]
    TS = np.linspace(1.34, 1.98, 40); ME = []
    for t in TS:
        mer, e = b + (c - b) * (t - 1), nrm((c - b)[None])[0]
        q = T.v - mer; ax_ = q @ e; r_ = np.linalg.norm(q - np.outer(ax_, e), axis=1); m = (np.abs(ax_) < .008) & (r_ < .09) & (T.v[:, 0] * y_ > .06) & (T.kolW > .45)
        ME.append(T.v[m].mean(0) if m.sum() > 8 else mer)
    ME = g1(median_filter(np.array(ME), size=(5, 1), mode="nearest"), 1.5, axis=0, mode="nearest"); EE = nrm(np.gradient(ME, axis=0))
    A = np.arange(NA_K) * 2 * np.pi / NA_K; R = np.zeros((len(TS), NA_K)); D = np.zeros((len(TS), NA_K, 3))
    for i, (mer, e) in enumerate(zip(ME, EE)):
        a0 = nrm(np.cross(e, [0, 0, 1.0])[None])[0]; b0 = np.cross(e, a0); d = np.cos(A)[:, None] * a0 + np.sin(A)[:, None] * b0; D[i] = d
        t_ = Ykd.isin(np.tile(mer, (NA_K, 1)), d, .09)[0]; ok = np.isfinite(t_)
        r = np.interp(np.arange(NA_K), np.flatnonzero(ok), t_[ok], period=NA_K) if ok.sum() > 6 else np.full(NA_K, .035); md = np.median(r); R[i] = np.clip(r, .80 * md, 1.10 * md)
    R = g1(g1(R, 1.5, axis=1, mode="wrap"), 1.2, axis=0, mode="nearest"); R = np.maximum(R, g1(R, 3, axis=1, mode="wrap")); tw = TS[:, None]
    R = R + (.0040 + .0110 * ss(1.56, 1.36, tw) ** 1.5 + .0008 * np.sin(A[None] * 3 + tw * 11) * ss(1.45, 1.60, tw)) * o
    V = (ME[:, None, :] + D * R[..., None]).reshape(-1, 3); n_, m_ = len(TS), NA_K; I_, J_ = np.meshgrid(np.arange(n_ - 1), np.arange(m_), indexing="ij")
    a_ = (I_ * m_ + J_).ravel(); b_ = (I_ * m_ + (J_ + 1) % m_).ravel(); c_ = ((I_ + 1) * m_ + (J_ + 1) % m_).ravel(); d_ = ((I_ + 1) * m_ + J_).ravel()
    F = np.concatenate([np.stack([a_, c_, b_], 1), np.stack([a_, d_, c_], 1)])
    if np.einsum("ij,ij->i", K.normaller(V, F)[: m_ * 4], (V - np.repeat(ME, m_, 0))[: m_ * 4]).mean() < 0: F = F[:, ::-1]
    W = K.agirlik(V, F, T.Y, T.W, 10); V2, F2, src, ast = K.kenarla(V, F, .0024, .008, adim=3); tek("kolluk", V2, F2, np.where((ast > .6)[:, None], GLV * .60, boya(V, F, GLV, .6, .02, yum=4)[src]), W[src])
    P = V.reshape(n_, m_, 3)[0]; N = nrm(P - ME[0]); vv, ff, _ = Y.supur(P, N, np.tile(EE[0], (m_, 1)), Y.yuvar(.0060, .016 * o, .0026) - [.0024, .0020], True)
    tek("kolluk", vv, ff, GLV * 1.12, kopya(vv, V, W))
HED["kolluk"] = 2400

# ================================================================ 3) haki bol pantolon (bileğin üstünde büzülür) + ince sargı + baldırda ip bağ
bel = kalca + .048 * o
kb = T.govde_boru(j["LeftUpperLeg"][1] - .01, bel + .02, lambda y, A: .0090 * o, sark=.06)
def pay_p(y):
    bol = .0100 + .0040 * ss(bel - .06, bel - .22, y) + .0050 * ss(diz + .10, diz - .04, y) + .0085 * np.exp(-((y - sb - .036 * o) / (.032 * o)) ** 2)
    k = ss(sb + .020 * o, sb - .004, y); return (bol * (1 - k) + .0040 * k) * o
def alan_p(p): d, fi, w = T.Y.isaretli(p, 8); return Y.smin(d - pay_p(p[:, 1]), T.boru_uzak(p, kb), .008)
v, f = K.sdf_ag(alan_p, [-.30, ay - .02, -.22], [.30, bel + .03, .22], h=.0092, yum=1.3, duz=5); v, f = K.kes(v, f, bel - v[:, 1]); v, f = K.kes(v, f, v[:, 1] - (sb - .004)); v, f = K.en_buyuk(v, f); v = K.kenar_duz(v, f)
n = K.normaller(v, f); x, y, z = v.T; ba = np.where(x > 0, 1, -1); lx = x - ba * np.interp(y, [ay, diz, j["LeftUpperLeg"][1]], [abs(j["LeftFoot"][0]), abs(j["LeftLowerLeg"][0]), abs(j["LeftUpperLeg"][0])]); an = np.arctan2(lx * ba, z)
h = .0030 * np.exp(-((y - sb - .032 * o) / .028) ** 2) * np.sin(y * 120 + 1.1 * np.sin(an * 2 + ba) + .7 * np.sin(an * 3 + .5))                 # sargı üstünde kabaran paça
h += .0022 * np.exp(-((y - diz - .01) / .040) ** 2) * ss(.2, -.6, np.cos(an)) * np.sin((y - diz) * 80 + an * 1.4)                                 # diz arkası
v = K.duzle(v + n * (h * o)[:, None], f, 1); Wp = K.agirlik(v, f, T.Y, T.W, 16); Wh = np.zeros_like(Wp); Wh[:, bi("Hips")] = 1; kb_ = ss(kalca - .035 * o, kalca + .025 * o, v[:, 1])[:, None]; Wp = Wp * (1 - kb_) + Wh * kb_
pv, pW = v.copy(), Wp; Yp = K.Yuzey(v, f); V2, F2, src, ast = K.kenarla(v, f, .0030, .010, adim=3); tek("pant", V2, F2, boya(v, f, PANT, .8, .025, yum=12)[src], Wp[src]); HED["pant"] = 2600
for sd in Y.YON:                                                                                       # sargı: ayak bileğinden paçaya, çapraz yatan turlar (üst tur paçayı örter)
    a, b = j[sd + "LowerLeg"], j[sd + "Foot"]; ek = nrm((b - a)[None])[0]; y0_, y1_ = ay + .040 * o, sb + .012 * o; n_ = max(6, int(round((y1_ - y0_) / (.0160 * o))))
    for i in range(n_):
        yy = y0_ + (i + .5) * (y1_ - y0_) / n_; t_ = (a[1] - yy) / (a[1] - b[1]); mer = a + (b - a) * t_; e = (.13, -.10)[i % 2]
        vv, ff, _, _, _ = Y.halka(T, T.Y, mer, -ek, .0205 * o, .0024, yuk=.0054 * o + .0005 * i, na=28, egim=(e, .04), ic=.002); tek("sargi", vv, ff, IP * (1 - .07 * (i % 3)))
    yy = sb + .30 * (diz - sb); t_ = (a[1] - yy) / (a[1] - b[1]); mer = a + (b - a) * t_                                       # baldırda ip bağ (iki tur)
    for k_ in range(2):
        vv, ff, _, _, _ = Y.halka(T, Yp, mer - ek * k_ * .013 * o, -ek, .0085 * o, .0036, yuk=.0030 * o, na=40, egim=((.10, -.06)[k_], .03), ic=.002); tek("ip", vv, ff, IP * (1 - .08 * k_))
HED["ip"] = 600

# ================================================================ 4) YELEK: kolsuz, önü V açık (kuşağın altında yırtmaç), uyluğun üstüne iner, aşağı hafif açılır; omuz ağzı yıpranmış dişli
B = T.govde_boru(et - .04, ny - .02 * o, lambda y, A: (.016 + .004 * ss(ny - .10 * o, uc, y) + .062 * ss(gy, et, y) ** 1.3 * (.80 + .20 * np.cos(A) ** 2)) * o, sark=.05)
def kol_eks(p, sd):
    """kol ekseninde yer (0 omuz, 1 dirsek, 2 bilek) + eksenden noktaya dik vektör"""
    a, b, c = j[sd + "UpperArm"], j[sd + "LowerArm"], j[sd + "Hand"]; O = []
    for u, w in ((a, b), (b, c)): d = w - u; t = ((p - u) @ d) / (d @ d); O.append((t, p - u - np.clip(t, 0, 1)[:, None] * d))
    m = np.linalg.norm(O[0][1], axis=1) <= np.linalg.norm(O[1][1], axis=1)
    return np.where(m, np.minimum(O[0][0], 1), 1 + np.maximum(O[1][0], 0)), np.where(m[:, None], O[0][1], O[1][1])
def kol_r(t, r):
    da = np.linalg.norm(r, axis=1); alt = np.clip(-r[:, 1] / np.maximum(da, 1e-6), 0, 1); s = ss(.20, 1.70, t)
    return (.044 + .036 * s + .018 * ss(.70, 1.70, t) * alt ** 2) * o                                 # bileğe doğru düz açılır, önkolda alt yanı biraz sarkar
def terimler(p):
    d, fi, w = T.Y.isaretli(p, 8); kw = T.Y.al(T.kolW, fi, w); kab = d - .022 * o
    kab = np.where((kw > .5) & (kol_tmax(p) > BIL + .03), np.maximum(kab, .02), kab)                # elin ötesi boş (yalnız beden kabuğunda: gövde borusu elin yanında delinmez)
    govde = Y.smin(kab, T.boru_uzak(p, B), .014)
    kol = np.full(len(p), 9.0)                                                                        # kolsuz
    return govde, kol
def alan(p): gv, kl = terimler(p); return Y.smin(gv, kl, .026)
v, f = K.sdf_ag(alan, [-.80, et - .06, -.40], [.80, ny + .06 * o, .40], h=.0090, yum=1.5, duz=6)
yk = ny - .012 * o; v, f = K.kes(v, f, (yk - v[:, 1]) - .45 * (v[:, 2] - zn))                         # boyun ağzı (zırh yakanın dibi)
x_, y_r, z_ = v.T; wv = np.where(y_r > yb, (.012 + .070 * ss(yb, uc + .02 * o, y_r)) * o, (.004 + .018 * ss(yb - .02 * o, et, y_r)) * o)
v, f = K.kes(v, f, np.maximum(np.abs(x_) - wv, (cz - z_) * .3))                                     # önde V: kuşağa iner, kuşağın altında ters V yırtmaç
def kol_delik(p):
    """omuz ağzı: üst kol ekseni çevresinde, omuz ekleminden biraz ötede başlayan silindir; ağzı yıpranmış dişli"""
    k = np.full(len(p), 1.0)
    for sd, y_ in Y.YON.items():
        a, b = j[sd + "UpperArm"], j[sd + "LowerArm"]; e = nrm((b - a)[None])[0]; qq = (p - a) @ e; rr = p - a - np.outer(qq, e); dik = np.linalg.norm(rr, axis=1)
        X0 = nrm(np.cross(e, UP)[None])[0]; Y0 = np.cross(e, X0); ph = np.arctan2(rr @ Y0, rr @ X0)
        rag = (.012 * np.abs(np.sin(ph * 7 + .6)) ** .5 + .006 * np.sin(ph * 13 + 1.7) + .003 * np.sin(ph * 29 + .3)) * o
        k = np.minimum(k, np.where(p[:, 0] * y_ > .03, np.maximum((.026 * o + rag) - qq, dik - .12 * o), 1.0))
    return k
v, f = K.kes(v, f, kol_delik(v))
v, f = K.kes(v, f, v[:, 1] - et + .010 * o * np.maximum(-np.cos(np.arctan2(v[:, 0], v[:, 2] - cz)), 0) ** 1.5)   # etek ucu: arkada biraz uzun, iki yan eşit
v, f = K.en_buyuk(v, f); v = K.kenar_duz(v, f, sig=.008)
# kumaş kıvrımı: etekte geniş dikey katlar, arkada belden aşağı orta pli, kolda dirsek içi ve ağza doğru katlar
n = K.normaller(v, f); x, y, z = v.T; an = np.arctan2(x, z - cz); gv, kl = terimler(v); kolda = ss(-.004, .006, gv - kl)
etek_k = .0030 * o * ss(kalca + .06 * o, et, y) ** 1.2 * (np.sin(an * 8 + 1.3 * np.sin(an * 3)) * .7 + np.sin(an * 13 + .7) * .3) * (1 - kolda)
pli = 0 * o * np.exp(-(x / (.011 * o)) ** 2) * (z < cz) * ss(kalca + .10 * o, kalca - .06 * o, y) * (1 - kolda)
kt = np.where(x > 0, T.kol_t(v, "Left")[0], T.kol_t(v, "Right")[0]); ka = np.arctan2(z, np.abs(x) - .3)
kol_k = (.0028 * o * ss(.9, 1.7, kt) * np.sin(ka * 5 + kt * 3) + .0020 * o * np.exp(-((kt - 1.0) / .12) ** 2) * np.sin(ka * 7 + 1.1)) * kolda
v = K.duzle(v + n * (etek_k + pli + kol_k)[:, None], f, 2)
# ağırlık: gövde bedenden; etek kalçadan aşağı iki uyluğa yumuşak; kol kumaşı YALNIZ kol kemiklerine
W0 = K.agirlik(v, f, T.Y, T.W, 30); y = v[:, 1]
tt = np.clip((kalca - y) / max(.05, kalca - et), 0, 1); wl = np.minimum(tt * 1.6, 1) * (.62 + .35 * ss(.045, .115, np.abs(v[:, 0]))); sg = ss(-.075, .075, v[:, 0]); H = np.zeros_like(W0); H[:, bi("Hips")] = 1 - wl; H[:, bi("LeftUpperLeg")] = wl * sg; H[:, bi("RightUpperLeg")] = wl * (1 - sg)
km = (ss(kalca - .01 * o, et, y) * (1 - kolda))[:, None]; W0 = W0 * (1 - km) + H * km
for sd, y_ in Y.YON.items():
    t, d = T.kol_t(v, sd); b_ = kolda * ss(.25, .55, t) * (v[:, 0] * y_ > .04); m = b_ > 1e-3
    if not m.any(): continue
    Hk = np.zeros((m.sum(), W0.shape[1])); wq = ss(.80, 1.20, t[m]); Hk[:, bi(sd + "UpperArm")] = 1 - wq; Hk[:, bi(sd + "LowerArm")] = wq; W0[m] = W0[m] * (1 - b_[m, None]) + Hk * b_[m, None]
kv, kW, kf = v.copy(), W0, f; Yc = K.Yuzey(v, f); nv0 = K.normaller(v, f)
V2, F2, src, ast = K.kenarla(v, f, .0048, .050); c = boya(v, f, OL, .55, .025, yum=12)[src]; c = np.where((ast > .6)[:, None], OL2, c); T.ekle("yelek", V2, F2, c, W0[src]); HED["yelek"] = 8000
kenar_biye(kv, kf, Yc, kW, OL2, .0050, .0150, "eri", lambda P: len(P) > 300); HED["eri"] = 1200
print("yelek köşe", len(v), "kenar döngüleri", sorted([len(l) for l in K.donguler(f)])[::-1][:6])

def ortulu_sil():
    """paltonun HER ZAMAN örttüğü alt kat silinir (koşuda içinden taşıyordu): gövde ekseninden köşeye giden ışın paltoya çarpıyorsa örtülü.
    pantolonda yalnız arka yarı (önde bacak kalkınca palto açılır), içlikte yalnız gövde (kol içi yaka ağzından / kol ağzından görünür)"""
    sil = 0
    for p in T.parca:
        if p["ad"] != "pant": continue
        vp = p["v"]
        m0 = (vp[:, 1] > et + .05 * o) & (vp[:, 1] < bel + .07 * o) & (vp[:, 2] < cz)
        ort = np.zeros(len(vp), bool); I = np.flatnonzero(m0)
        if len(I):
            d = vp[I] - np.c_[np.zeros(len(I)), vp[I, 1], np.full(len(I), cz)]; d[:, 1] = 0; r = np.linalg.norm(d, axis=1); d = d / np.maximum(r, 1e-6)[:, None]
            ort[I] = np.isfinite(Yc.isin(vp[I] + d * .002, d, .14)[0])
            if (~ort).any() and ort.any(): dd = cKDTree(vp[~ort]).query(vp[ort])[0]; io = np.flatnonzero(ort); ort[io[dd < .025 * o]] = False
        m = ~ort[p["f"]].all(1); sil += int((~m).sum()); k = np.unique(p["f"][m]); yy = np.full(len(vp), -1); yy[k] = np.arange(len(k))
        for q in ("v", "n", "c", "W"):
            if p.get(q) is not None and len(p[q]) == len(vp): p[q] = p[q][k]
        p["f"] = yy[p["f"][m]]
    T.parca[:] = [p for p in T.parca if len(p["f"])]; print("yeleğin örttüğü pantolon (arka) silindi", sil)
ortulu_sil()

# ================================================================ 5) KUŞAK: yeleğin üstünde geniş koyu kuşak
kv_, kf_, _, Pk, Nk = Y.halka(T, Yc, np.array([0, yb, zk]), UP, .058 * o, .0060, yuk=.0016, na=128, ic=.002); tek("kemer", kv_, kf_, boya(kv_, kf_, KUS, .6, .03, yum=4), kopya(kv_, kv, kW)); HED["kemer"] = 1400

# ================================================================ 6) KUSAZURI: kuşağın altından (yeleğin altından) dize inen altı parça kızıl dilimli etek plakası
y_top, y_bot, NLAM = yb - .012 * o, diz + .070 * o, 7
PAN = [(-2.56, .80), (-1.52, .88), (-.52, .80), (.52, .80), (1.52, .88), (2.56, .80)]                # (orta açı: 0 ön, açı genişliği)
def yelek_r(yy, aa):
    O = np.c_[np.zeros(len(aa)), yy, np.full(len(aa), zk)]; d = np.stack([np.sin(aa), 0 * aa, np.cos(aa)], 1); return Yc.isin(O, d, .6)[0]
NW_, NY_ = 22, 6 * NLAM + 1; yy_ = np.linspace(y_top, y_bot, NY_); sl = (y_top - yy_) / (y_top - y_bot) * NLAM; fr = sl - np.floor(np.minimum(sl, NLAM - 1e-6))
yh = et + .012 * o; PV, PF, PC, n0 = [], [], [], 0
for ca, wa in PAN:
    aa = np.linspace(ca - wa / 2, ca + wa / 2, NW_); Rg = np.full((NY_, NW_), np.nan)
    for i, y in enumerate(yy_):
        if y >= yh: Rg[i] = yelek_r(np.full(NW_, y), aa)
    rh = yelek_r(np.full(NW_, yh), aa)
    for r_ in (rh,):
        ok = np.isfinite(r_); r_[~ok] = np.interp(np.flatnonzero(~ok), np.flatnonzero(ok), r_[ok]) if ok.any() else .17
    for i, y in enumerate(yy_):
        if y < yh or not np.isfinite(Rg[i]).all(): Rg[i] = np.where(np.isfinite(Rg[i]) & (y >= yh), Rg[i], rh + np.maximum(yh - y, 0) * .30)
    Rg = g1(g1(Rg, 1.2, axis=1, mode="nearest"), 1.0, axis=0, mode="nearest")
    Rg = Rg - .0075 * o + (.0040 * o * fr[:, None]) * ss(y_top, y_top - .02 * o, yy_)[:, None]                   # yeleğin altında; her dilimin altı dışarı taşar, sonraki dilim içeri girer
    V = np.stack([np.sin(aa)[None] * Rg, np.repeat(yy_[:, None], NW_, 1), zk + np.cos(aa)[None] * Rg], 2).reshape(-1, 3)
    I_, J_ = np.meshgrid(np.arange(NY_ - 1), np.arange(NW_ - 1), indexing="ij"); a_ = (I_ * NW_ + J_).ravel(); b_ = a_ + 1; c_ = a_ + NW_ + 1; d_ = a_ + NW_
    F = np.concatenate([np.stack([a_, b_, c_], 1), np.stack([a_, c_, d_], 1)])
    if np.einsum("ij,ij->i", K.normaller(V, F), np.c_[V[:, 0], 0 * V[:, 1], V[:, 2] - zk]).mean() < 0: F = F[:, ::-1]
    uw = np.repeat(np.linspace(0, 1, NW_)[None], NY_, 0); ff_ = np.repeat(fr[:, None], NW_, 1)
    C = RED[None, None] * (.80 + .20 * ss(0, .45, ff_))[..., None] * (1 - .38 * (ff_ > .93))[..., None]   # yalnız yatay dilim çizgileri (referans)
    PV.append(V); PF.append(F + n0); PC.append(C.reshape(-1, 3)); n0 += len(V)
pv_, pf_, pc_ = np.concatenate(PV), np.concatenate(PF), np.concatenate(PC)
y = pv_[:, 1]; tt = np.clip((kalca - y) / max(.05, kalca - y_bot), 0, 1); wl = np.minimum(tt * 1.4, 1) * (.55 + .35 * ss(.045, .115, np.abs(pv_[:, 0]))); sg = ss(-.075, .075, pv_[:, 0])
Hp = np.zeros((len(pv_), T.W.shape[1])); Hp[:, bi("Hips")] = 1 - wl; Hp[:, bi("LeftUpperLeg")] = wl * sg; Hp[:, bi("RightUpperLeg")] = wl * (1 - sg)
kq = ss(yb - .02 * o, kalca - .04 * o, y)[:, None]; Wpl = kopya(pv_, kv, kW) * (1 - kq) + Hp * kq                              # üstte yeleğe, aşağıda uyluklara bağlı (bacak kalkınca plaka da kalkar)
V2, F2, src, ast = K.kenarla(pv_, pf_, .0026, .006, adim=2); tek("kalca", V2, F2, np.where((ast > .6)[:, None], RD2 * .70, (pc_ * boya(pv_, pf_, np.ones(3), .4, .02, yum=4))[src]), Wpl[src]); HED["kalca"] = 17000

def say_yaz(ad):
    ag = {}
    for p in T.parca:
        if not np.isfinite(p["v"]).all(): print("SONLU DEĞİL", p["ad"], int((~np.isfinite(p["v"])).any(1).sum()))
        ag[p["ad"]] = ag.get(p["ad"], 0) + len(p["f"])
    print(ad, "üçgen", sum(ag.values()), sorted(ag.items(), key=lambda q: -q[1])[:20]); T.sade(HED)
    os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); T.yaz(ad + "_" + g, "ozgun"); print("YAZILDI", ad, g)
say_yaz("set_joki")
print("BITTI set_joki", g)
