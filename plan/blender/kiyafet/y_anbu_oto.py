"""set_anbu_oto (+ _2 Teisatsu, _3 Taichō): Oto ANBU takımı, EN BAŞTAN (2026-12-27). Animede Oto ANBU'su gösterilmedi: kaynak oyundaki eski elle model
(set_el_az.gd _oto / _var_oto, eski görüntü _tmp/kiyafet_bl/gor/oto_eski.jpg) + Oto kaynağı (refs/kiyafet/oto, kb_dosu: Dosu / Zaku / Kin, Oto'nun iri yuvarlak lekeli
mor-gri kamuflajı, Ses Dörtlüsü'nün kalın mor ip kuşağı ve arkadaki ip fiyonku, Kin'in çanları, Zaku'nun sargılı önkolları).
Tasarım: koyu boğazlı uzun kollu üst (dirsek kırışığı kumaş benzetiminden) ve bol pantolon, önkolda kalın krem sargı, baldırda koyu sargı; açık gri-lila zemin üstünde iri koyu mor
lekeli KAMUFLAJ TUNİK (omuzları örter, önde kare yaka, arkada yüksek; bele iner, altında önde ve arkada uyluğa inen etek parçası, yanlar açık); belde iki tur kalın mor ip,
arkada iki ilmekli iri ip fiyonk ve püsküllü iki sarkan uç; önde turuncu çanlar; sol omuzda yuvarlak levha, üstünde üç mor ses dalgası yayı. Eldiven eski dosyadan.
Çeşit 1: iki çan. Çeşit 2 (Teisatsu): boynu saran uzun mor atkı (iki ucu göğse iner, uçları saçaklı) + sağ uylukta iki bej bant ve çanta + tek çan.
Çeşit 3 (Taichō): diz boyu koyu açık palto (kumaş zinciri "palto") + palto yakası + üç çan.
python y_anbu_oto.py <m|f>  → ozgun/set_anbu_oto_<g>.bin, _2, _3   sonra oz_bitir.py + ayak_bak.py"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, kit as K, yeni as Y, takim as TK
from kit import ss, nrm
from atolye import At
from scipy.ndimage import gaussian_filter1d as g1, gaussian_filter as gf2
from scipy.interpolate import RegularGridInterpolator as RGI
from scipy.spatial import cKDTree
g = sys.argv[1] if len(sys.argv) > 1 else "m"; T = Y.Terzi("anbu_oto", g); o = T.o; j = T.j; er = g == "m"; AD = T.P.ad; bi = AD.index
UP, ON = np.array([0, 1.0, 0]), np.array([0, 0, 1.0])
DK = np.array([.170, .160, .200]); PANT = DK * 1.03; TU = np.array([.620, .600, .660]); KAM = np.array([.300, .270, .380]); PU = np.array([.380, .220, .500]); PU2 = np.array([.360, .200, .480])
WR = np.array([.750, .720, .660]); SW = DK * 1.55; ZIL = np.array([.860, .560, .160]); BEJ = np.array([.840, .800, .700]); KOYU = np.array([.150, .150, .170]); MT = np.array([.56, .57, .60]); CO = np.array([.200, .190, .240])
boya = lambda v, f, c, cu=.9, le=.03, ol=.16, yum=8, e0=.0016: TK.boya(v, f, c, cukur=cu, leke=le, olcek=ol, yum=yum, e0=e0)[:, :3]
kalca = j["Hips"][1]; uc = j["UpperChest"][1]; ny = j["Neck"][1]; zn = j["Neck"][2]; diz = j["LeftLowerLeg"][1]; ay = j["LeftFoot"][1]; gy = j["Chest"][1]
HED = {}
XS, WS = (.094 if er else .088) * o, .050 * o

def tek(ad, v, f, c, W=None, n=None): return T.ekle(ad, v, f, c, W, n)
def disa(n, ref): n = np.atleast_2d(n); return np.where(((n * ref).sum(1) < 0)[:, None], -n, n)
def kopya(vv, kv, kW): return Y.agirlik_kop(T, vv, kv, kW)
def smax(a, b, k=.006): return -Y.smin(-a, -b, k)
def tek_kemik(n, ad): W = np.zeros((n, T.W.shape[1])); W[:, bi(ad)] = 1; return W
def kol_oyuk(p, q0, r):
    """üst kol ekseni çevresinde, omuz ekleminden q0 ötede başlayan silindir: içi < 0"""
    k = np.full(len(p), 1.0)
    for sd, y_ in Y.YON.items():
        a, b = j[sd + "UpperArm"], j[sd + "LowerArm"]; e = nrm((b - a)[None])[0]; qq = (p - a) @ e; dik = np.linalg.norm(p - a - np.outer(qq, e), axis=1)
        k = np.minimum(k, np.where(p[:, 0] * y_ > .03, np.maximum(q0 - qq, dik - r), 1.0))
    return k
def omuz_agirligi(W, v, genis):
    """askının altındaki kumaş kolla değil köprücükle (Shoulder) döner"""
    W = W.copy()
    for sd, y_ in Y.YON.items():
        u, sh = bi(sd + "UpperArm"), bi(sd + "Shoulder"); m = (v[:, 0] * y_ > 0) * (1 - ss(genis - .010, genis + .030, np.abs(v[:, 0]))); tr = W[:, u] * m; W[:, u] -= tr; W[:, sh] += tr
    return W
def torna(c, ax, s, r, na=24):
    """eksen boyunca yarıçapı değişen kapalı dönel cisim: c taban, ax eksen, s eksende uzaklıklar, r yarıçaplar; uçlar kapalı"""
    ax = nrm(np.asarray(ax, float)[None])[0]; X = nrm(np.cross(ax, ON if abs(ax @ ON) < .9 else UP)[None])[0]; Yv = np.cross(ax, X); A = np.linspace(0, 2 * np.pi, na, endpoint=False); P = c + np.outer(s, ax); n = len(P)
    V = (P[:, None] + r[:, None, None] * (np.cos(A)[None, :, None] * X + np.sin(A)[None, :, None] * Yv)).reshape(-1, 3); V = np.r_[V, P[:1], P[-1:]]; F = []; i = np.arange(na); i2 = (i + 1) % na
    for k in range(n - 1): F += list(np.stack([k * na + i, k * na + i2, (k + 1) * na + i2], 1)) + list(np.stack([k * na + i, (k + 1) * na + i2, (k + 1) * na + i], 1))
    F += list(np.stack([np.full(na, n * na), i2, i], 1)) + list(np.stack([np.full(na, n * na + 1), (n - 1) * na + i, (n - 1) * na + i2], 1)); F = np.array(F)
    q = V - V.mean(0); return V, F if np.einsum("ij,ij->i", q[F[:, 0]], np.cross(q[F[:, 1]], q[F[:, 2]])).sum() > 0 else F[:, ::-1]
def kenar_biye(v, f, Yz, W, renk, kal=.0060, en=.0100, ad="biye", sec_=None):
    """parçanın kenar döngülerine koyu biye (sec_: döngü seçici)"""
    for l in K.donguler(f):
        if sec_ is not None and not sec_(v[l]): continue
        P = Y.yumusat(Y.yeniden(v[l], max(60, int(len(l) * 1.1)), True), 1.2, True); q, fi, w, _ = Yz.yakin(P); N = nrm(Yz.al(Yz.n, fi, w)); Tg = nrm(np.roll(P, -1, 0) - np.roll(P, 1, 0)); Bn = nrm(np.cross(N, Tg))
        ic_ = Yz.yakin(P + Bn * .006)[0]; ic_y = np.linalg.norm(ic_ - (P + Bn * .006), axis=1) < .003; Bn = np.where(ic_y[:, None], Bn, -Bn)
        vv, ff, _ = Y.supur(P, N, Bn, Y.yuvar(kal, en * o, kal * .42) - [kal * .48, .0012], True); tek(ad, vv, ff, renk, kopya(vv, v, W))



def yuzey(*L):
    V, F, n0 = [], [], 0
    for v_, f_ in L: V.append(v_); F.append(f_ + n0); n0 += len(v_)
    return K.Yuzey(np.concatenate(V), np.concatenate(F))

# ================================================================ 1) koyu mor-gri boğazlı uzun kollu üst (kol kırışığı Blender kumaş benzetiminden; kol ağzı önkol sargısının altında)
ic_alt = kalca - .020 * o; bilek = 1.30
Bi = T.govde_boru(ic_alt - .03, uc, lambda y, A: .0050 * o, sark=.25)
HB = ny + np.arange(-.004, .0801, .008) * o; WHd = T.W[:, bi("Head")]
def boyun_olc(yy):
    m = (np.abs(T.v[:, 1] - yy) < .006) & (T.kolW < .1) & (np.abs(T.v[:, 0]) < .12) & (np.abs(T.v[:, 2] - zn) < .14); q = T.v[m & (WHd < .45)]; r = T.v[m & (np.abs(T.v[:, 0]) < .03) & (T.v[:, 2] < zn - .02)]
    return (np.abs(q[:, 0]).max() if len(q) > 3 else np.nan), (q[:, 2].max() if len(q) > 3 else np.nan), (r[:, 2].min() if len(r) else np.nan)
NO = np.array([boyun_olc(yy) for yy in HB])
for c in range(3): ok = np.isfinite(NO[:, c]); NO[:, c] = np.interp(HB, HB[ok], NO[ok, c])
NO[:, 0] = np.maximum(NO[:, 0], np.r_[NO[1:, 0], NO[-1, 0]]); NO[:, 1] = np.maximum.accumulate(NO[:, 1]); NO[:, 2] = np.minimum(NO[:, 2], np.r_[NO[1:, 2], NO[-1, 2]])
def boyun_tup(p, ek=.0060 * o):
    bx, zf, zb = (np.interp(p[:, 1], HB, NO[:, c]) for c in range(3)); ex = bx + ek; ef, eb = zf + ek, zb - ek; bc, ez = (ef + eb) / 2, (ef - eb) / 2
    return np.maximum((np.sqrt((p[:, 0] / ex) ** 2 + ((p[:, 2] - bc) / ez) ** 2) - 1) * np.minimum(ex, ez), (ny - .03 * o) - p[:, 1])
def alan_ic(p):
    d, fi, w = T.Y.isaretli(p, 8); kw = T.Y.al(T.kolW, fi, w); tl, _ = T.kol_t(p, "Left"); tr, _ = T.kol_t(p, "Right"); t = np.where(p[:, 0] > 0, tl, tr)
    a_ = Y.smin(d - (.0048 + kw * (.0030 + .0055 * ss(.25, 1.0, t))) * o, T.boru_uzak(p, Bi), .010) + .25 * ss(ny + .010 * o, ny + .034 * o, p[:, 1])
    return Y.smin(a_, boyun_tup(p), .006)
v, f = K.sdf_ag(alan_ic, [-.62, ic_alt - .04, -.22], [.62, ny + .11 * o, .22], h=.0090, yum=1.3, duz=5)
bz = ny + (.064 if er else .066) * o; bogaz = lambda p: bz - p[:, 1] - .38 * np.maximum(p[:, 2] - zn, 0)
v, f = K.kes(v, f, bogaz(v)); v, f = K.kes(v, f, v[:, 1] - ic_alt)
for sd in Y.YON: t, d = T.kol_t(v, sd); v, f = K.kes(v, f, np.where((v[:, 0] * Y.YON[sd] > .1) & (d < .12), (bilek - t) * .2, .05))
v, f = K.en_buyuk(v, f); v = K.kenar_duz(v, f, sig=.008)
rest = v.copy()
for sd, y_ in Y.YON.items():                                                                     # dirsekte kumaş fazlası → kırışık
    a, b, c = j[sd + "UpperArm"], j[sd + "LowerArm"], j[sd + "Hand"]; t, d = T.kol_t(v, sd); m = (v[:, 0] * y_ > .06) & (d < .12); L1, L2 = np.linalg.norm(b - a), np.linalg.norm(c - b); u = np.where(t < 1, t * L1, L1 + (t - 1) * L2)
    s_ = np.linspace(-.05, L1 + L2 + .03, 200); yg = .03 + .18 * np.exp(-((s_ - L1) / .050) ** 2); yg[s_ < .03] = 0; ek = np.interp(u, s_, np.r_[0, np.cumsum(yg[1:] * np.diff(s_))])
    D = np.where((t < 1)[:, None], nrm((b - a)[None]), nrm((c - b)[None])); rest += np.where(m[:, None], D * ek[:, None], 0)
pin = np.zeros(len(v)); pin = np.maximum(pin, ss(ny - .02 * o, ny + .010 * o, v[:, 1])); pin = np.maximum(pin, ss(ic_alt + .05, ic_alt + .01, v[:, 1]))
pin = np.maximum(pin, ss(.45, .20, T.Y.al(T.kolW, *T.Y.isaretli(v, 8)[1:])))
for sd, y_ in Y.YON.items(): t, d = T.kol_t(v, sd); pin = np.maximum(pin, np.where((v[:, 0] * y_ > .1) & (d < .12), ss(1.10, 1.18, t), 0))          # önkolun sargılı yarısı sabit
w = T.sim("ic", v, f, rest, pin, [], kare=34, egil=.7, ger=22, mes=.003); dd, _, _ = T.Y.isaretli(w, 8); print("üst benzetim: en derin mm", (dd.min() * 1000).round(1), "5 mm'den derin köşe", int((dd < -.005).sum())); v = K.duzle(w, f, 6)
Wi = omuz_agirligi(K.agirlik(v, f, T.Y, T.W, 10), v, XS + WS / 2); iv, iW, Yi_f = v.copy(), Wi, f.copy(); Yi = K.Yuzey(v, f)
V2, F2, src, ast = K.kenarla(v, f, .0030, .010, adim=3); tek("ic", V2, F2, np.where((ast > .6)[:, None], DK * .6, boya(v, f, DK, .8, .02, yum=10)[src]), Wi[src]); HED["ic"] = 4200
L = [l for l in K.donguler(f) if v[l][:, 1].mean() > ny]
if L:
    P = Y.yumusat(Y.yeniden(v[max(L, key=len)], 56, True), 2, True); N = nrm((P - P.mean(0)) * [1, .15, 1])
    vv, ff, _ = Y.supur(P, N, np.tile(-UP, (56, 1)), Y.yuvar(.0055, .016 * o, .0024) - [.0022, .002], True); tek("ic_bogaz", vv, ff, DK * 1.10, kopya(vv, iv, iW)); HED["ic_bogaz"] = 400

# ================================================================ 2) önkolda dirsekten bileğe kalın krem sargı (Zaku) (eldivenin ağzına girer)
Ykol = K.Yuzey(T.v, T.f[(T.kolW[T.f] > .6).all(1)])
for sd, y_ in Y.YON.items():
    b, c = j[sd + "LowerArm"], j[sd + "Hand"]; ef = nrm((c - b)[None])[0]; n_ = 13
    for i in range(n_):
        s_ = 2.02 - (i + .5) * (2.02 - 1.08) / n_; e1 = (.14, -.11)[i % 2]
        sb_ = abs(s_ - bilek) < .045; vv, ff, _, _, _ = Y.halka(T, Ykol if s_ > bilek + .01 else Yi, b + (c - b) * (s_ - 1), ef, .0190 * o, .0024, yuk=.0016 + .00045 * i + .0030 * sb_ + .0040 * (s_ > bilek + .01), na=26, egim=(e1, .04), ic=.003)
        tek("kol_sargi", vv, ff, WR * (1.0 - .07 * (i % 2)), kopya(vv, np.r_[iv, T.v], np.r_[iW, T.W]))

# ================================================================ 3) bol koyu pantolon + baldırda koyu gri sargı
bel = kalca + .052 * o; sb = ay + .40 * (diz - ay)
kb = T.govde_boru(j["LeftUpperLeg"][1] - .01, bel + .02, lambda y, A: .0100 * o, sark=.06)
def pay_p(y):
    bol = .0115 + .0050 * ss(bel - .06, bel - .22, y) + .0065 * ss(diz + .10, diz - .06, y) + .0110 * np.exp(-((y - sb - .040 * o) / (.032 * o)) ** 2)
    k = ss(sb + .020 * o, sb - .004, y); return (bol * (1 - k) + .0040 * k) * o
def alan_p(p): d, fi, w = T.Y.isaretli(p, 8); return Y.smin(d - pay_p(p[:, 1]), T.boru_uzak(p, kb), .008)
v, f = K.sdf_ag(alan_p, [-.30, ay - .02, -.22], [.30, bel + .03, .22], h=.0092, yum=1.3, duz=5); v, f = K.kes(v, f, bel - v[:, 1]); v, f = K.kes(v, f, v[:, 1] - (sb - .004)); v, f = K.en_buyuk(v, f); v = K.kenar_duz(v, f)
n = K.normaller(v, f); x, y, z = v.T; ba = np.where(x > 0, 1, -1); lx = x - ba * np.interp(y, [ay, diz, j["LeftUpperLeg"][1]], [abs(j["LeftFoot"][0]), abs(j["LeftLowerLeg"][0]), abs(j["LeftUpperLeg"][0])]); an = np.arctan2(lx * ba, z)
h = .0030 * np.exp(-((y - sb - .035 * o) / .030) ** 2) * np.sin(y * 120 + 1.1 * np.sin(an * 2 + ba) + .7 * np.sin(an * 3 + .5))
h += .0022 * np.exp(-((y - diz - .01) / .040) ** 2) * ss(.2, -.6, np.cos(an)) * np.sin((y - diz) * 80 + an * 1.4)
h += .0016 * ss(diz + .04, diz + .20, y) * ss(kalca - .10, kalca - .22, y) * np.sin(an * 5 + y * 30) * .6
v = K.duzle(v + n * (h * o)[:, None], f, 1); Wp = K.agirlik(v, f, T.Y, T.W, 16); Wh = np.zeros_like(Wp); Wh[:, bi("Hips")] = 1; kb_ = ss(kalca - .035 * o, kalca + .025 * o, v[:, 1])[:, None]; Wp = Wp * (1 - kb_) + Wh * kb_
pv, pW, pf = v.copy(), Wp, f.copy(); Yp = K.Yuzey(v, f); V2, F2, src, ast = K.kenarla(v, f, .0030, .010, adim=3); tek("pant", V2, F2, boya(v, f, PANT, .8, .025, yum=12)[src], Wp[src]); HED["pant"] = 3000
for sd in Y.YON:
    a, b = j[sd + "LowerLeg"], j[sd + "Foot"]; ek = nrm((b - a)[None])[0]; y0_, y1_ = ay + .040 * o, sb + .012 * o; n_ = max(5, int(round((y1_ - y0_) / (.0175 * o))))
    for i in range(n_):
        yy = y0_ + (i + .5) * (y1_ - y0_) / n_; t_ = (a[1] - yy) / (a[1] - b[1]); mer = a + (b - a) * t_; e = (.13, -.10)[i % 2]
        vv, ff, _, _, _ = Y.halka(T, T.Y, mer, -ek, .0200 * o, .0024, yuk=.0058 * o + .0005 * i, na=28, egim=(e, .04), ic=.002); tek("sargi", vv, ff, SW * (1.0 - .08 * (i % 2)))

def kamuflaj(v, f, acik, koyu, oran=.32, tohum=0.0):
    """Oto kamuflajı: açık gri-lila zemin üstünde iri, yuvarlak koyu mor lekeler (Dosu / Zaku giysisi)"""
    q = v + tohum; n = .74 * K.gur(q, .090 * o) + .26 * K.gur(q + 7.3, .046 * o); th = np.quantile(n, 1 - oran)
    m = ss(th - .0075, th + .0075, n)[:, None]; return boya(v, f, acik, .7, .02, yum=6) * (1 - m) + boya(v, f, koyu, .7, .02, yum=6) * m

# ================================================================ 4) KAMUFLAJ TUNİK: omuzları örten kısa kollu üst (önde kare yaka, arkada yüksek), bele iner; altında önde ve arkada etek parçası
hw = T.W[:, bi("Head")] < .25; fb = T.f[hw[T.f].all(1)]; gv, gf, gk, gW = K.ayikla(T.v, fb, T.kolW[:, None], T.W.astype(float)); sec = [k for k, x in enumerate(AD) if x.startswith("J_Sec")]
gW = gW.copy(); gW[:, bi("UpperChest")] += gW[:, sec].sum(1); gW[:, sec] = 0; Yg = K.Yuzey(gv, gf); gk = gk[:, 0]
y_l = kalca + .008 * o; cap = ny + .020 * o
pay = lambda y, A: (.0150 + .0060 * ss(uc, kalca, y) - .0060 * np.sin(A) ** 2 * ss(uc - .16, uc - .06, y)) * o
B = T.govde_boru(y_l - .05, uc + .02, pay, sark=.10)
def alan_y(p):
    d, fi, w = Yg.isaretli(p, 8); return np.maximum(Y.smin(d - .0130 * o, T.boru_uzak(p, B), .012), p[:, 1] - cap)
v0, f0 = K.sdf_ag(alan_y, [-.36, y_l - .05, -.27], [.36, cap + .03, .31], h=.0088, yum=1.6, duz=6); v0, f0 = K.en_buyuk(v0, f0); Y0 = K.Yuzey(v0, f0)
bcn = (NO[1, 1] + NO[1, 2]) / 2; ezn = (NO[1, 1] - NO[1, 2]) / 2; exn = NO[1, 0]
def yaka(p):
    dz = p[:, 2] - bcn; ez = np.where(dz > 0, ezn + .068 * o, ezn + .022 * o); el = np.sqrt((p[:, 0] / (exn + .042 * o)) ** 2 + (dz / ez) ** 2) - 1
    return np.maximum(el, np.where(dz > 0, uc - .028 * o, uc + .040 * o) - p[:, 1])          # arkada yalnız ense: sırtta delik açmasın (dişide kürek arası delinmişti)
v, f = K.kes(v0, f0, yaka(v0)); v, f = K.kes(v, f, v[:, 1] - y_l); v, f = K.kes(v, f, kol_oyuk(v, .022 * o, .074 * o)); v, f = K.en_buyuk(v, f)
kol_l = [l for l in K.donguler(f) if np.abs(v[l][:, 0]).mean() > .09 and v[l][:, 1].mean() > y_l + .04]; kolt = float(min(v[l][:, 1].min() for l in kol_l)) if kol_l else uc - .06
v = K.kenar_duz(v, f, sig=.010)
print("TUNIK köşe", len(v), "koltuk y %.3f" % kolt, "döngü", sorted([len(l) for l in K.donguler(f)])[::-1])
def govde_agirligi(v, f, W, kolt, tur=560):
    W = W.copy(); on = [k for k, x in enumerate(AD) if any(q in x for q in ("LowerArm", "Hand", "Thumb", "Index", "Middle", "Ring", "Little"))]; us = [k for k, x in enumerate(AD) if "UpperArm" in x]
    W[:, on] = 0; W[:, us] *= ss(kolt - .03, kolt + .05, v[:, 1])[:, None]; W[W.sum(1) < .05, bi("Spine")] = 1; W /= W.sum(1, keepdims=True); Lm = K.komsu(f, len(v)); kt = kolt + .12 * ss(.13, .06, np.abs(v[:, 0])); m = (.6 * ss(kt + .02, kt - .07, v[:, 1]))[:, None]
    for _ in range(12): W = .5 * W + .5 * (Lm @ W)
    for _ in range(tur): W = W * (1 - m) + m * (Lm @ W)
    W = W / W.sum(1, keepdims=True); dort = [bi(x) for x in ("Hips", "Spine", "Chest", "UpperChest")]; dis = [k for k in range(len(AD)) if k not in dort]; m = ss(kolt - .01, kolt + .08, v[:, 1])[:, None]; W[:, dort[3]] += (W[:, dis] * (1 - m)).sum(1); W[:, dis] *= m; return W / W.sum(1, keepdims=True)
def halka_agirligi(v, W, kolt):
    dort = [bi(x) for x in ("Hips", "Spine", "Chest", "UpperChest")]; tm = (T.kolW < .1) & (T.kafaW < .1) & (T.bacW < .3)
    Wt = T.W[:, dort].copy(); Wt[:, 3] += T.W[:, sec].sum(1); Wt = Wt / np.maximum(Wt.sum(1, keepdims=True), 1e-6); ys = np.linspace(min(v[:, 1].min(), kalca - .12) - .01, kolt + .08, 48); H = np.full((len(ys), 4), np.nan)
    for i, y in enumerate(ys):
        k = tm & (np.abs(T.v[:, 1] - y) < .018)
        if k.sum() > 5: H[i] = Wt[k].mean(0)
    ok = ~np.isnan(H[:, 0]); H = np.stack([np.interp(ys, ys[ok], H[ok, c]) for c in range(4)], 1); H = g1(H, 1.5, axis=0, mode="nearest")
    R = np.zeros_like(W); R[:, dort] = np.stack([np.interp(v[:, 1], ys, H[:, c]) for c in range(4)], 1); m = ss(kolt + .02, kolt - .06, v[:, 1])[:, None]; W = W * (1 - m) + R * m; return W / W.sum(1, keepdims=True)
W0 = omuz_agirligi(halka_agirligi(v0, govde_agirligi(v0, f0, K.agirlik(v0, f0, Yg, gW, 34), kolt), kolt), v0, .110 * o); al0 = lambda q: (lambda r: Y0.al(W0, r[1], r[2]))(Y0.yakin(q))
n = K.normaller(v, f); A_ = np.arctan2(v[:, 0], v[:, 2] - zn)                                                                     # kumaş: belde hafif dikey kırışık
v = K.duzle(v + n * ((.0016 * np.sin(A_ * 9 + 1.3 * np.sin(v[:, 1] * 40)) + .0008 * np.sin(A_ * 17 + .5)) * ss(gy, kalca + .04, v[:, 1]) * o)[:, None], f, 1)
Wv = al0(v); Yv = K.Yuzey(v, f); zv, zf, zW = v.copy(), f.copy(), Wv
V2, F2, src, ast = K.kenarla(v, f, .0050, .016, adim=3); tek("tunik", V2, F2, np.where((ast > .6)[:, None], TU * .50, kamuflaj(v, f, TU, KAM)[src]), Wv[src]); HED["tunik"] = 9000                                   # leke kenarı keskin kalsın (sadeleştirme rengi iri üçgene yayıyordu)
kenar_biye(zv, zf, Yv, zW, TU * .55, .0055, .0085, "tunik_kenar"); HED["tunik_kenar"] = 500
for zy in (1, -1):                                                                                     # önde ve arkada kemerin altından uyluğa etek parçası (kumaş zinciri "pelerin")
    xs = np.linspace(-.118, .118, 22) * o; ys = np.linspace(kalca + .028 * o, kalca - .128 * o, 20); X_, Y_ = np.meshgrid(xs, ys, indexing="ij"); O = np.c_[X_.ravel(), Y_.ravel(), np.full(X_.size, zy * .6)]
    t_ = Yp.isin(O, np.tile([0, 0, -zy * 1.0], (len(O), 1)), 1.2)[0]; t_ = np.where(np.isfinite(t_), t_, np.nanmedian(np.where(np.isfinite(t_), t_, np.nan))); Q = O + np.array([0, 0, -zy * 1.0]) * t_[:, None]
    Q = Q.reshape(len(xs), len(ys), 3); Zf = Q[..., 2].copy()
    for jj in range(1, len(ys)): Zf[:, jj] = np.maximum(Zf[:, jj], Zf[:, jj - 1]) if zy > 0 else np.minimum(Zf[:, jj], Zf[:, jj - 1])
    Zf = g1(Zf, 1.2, axis=0, mode="nearest"); xx = np.linspace(-1, 1, len(xs))[:, None]
    Q[..., 2] = Zf + zy * (.0100 * o + .0050 * o * np.linspace(0, 1, len(ys))[None] + .0020 * o * np.sin(xx * 7 + .5) * np.linspace(.3, 1, len(ys))[None])
    Q[..., 0] = Q[..., 0] * (1 + .08 * np.linspace(0, 1, len(ys))[None] ** 1.5)
    if (np.cross(np.gradient(Q, axis=0), np.gradient(Q, axis=1))[..., 2] * zy).mean() < 0: Q = Q[:, ::-1]
    vg, fg = Y.levha(Q, .0032, .5); Wo = np.zeros((len(vg), T.W.shape[1])); Wo[:, bi("Hips")] = 1; tek("pelerin", vg, fg, kamuflaj(vg, fg, TU, KAM), Wo)
    for P_, B_ in ((Q[:, -1], UP), (Q[0], np.array([1.0, 0, 0])), (Q[-1], np.array([-1.0, 0, 0]))):
        vv, ff, _ = Y.supur(P_, np.tile([0, 0, zy * 1.0], (len(P_), 1)), np.tile(B_, (len(P_), 1)), Y.yuvar(.0042, .0085 * o, .0018) - [.0017, .0042 * o]); tek("pelerin_kenar", vv, ff, TU * .55, np.repeat(Wo[:1], len(vv), 0))
HED["pelerin"] = 2800

# ================================================================ 5) KALIN MOR İP KUŞAK (iki tur) + arkada iri iki ilmekli ip fiyonk ve sarkan iki uç (Ses Dörtlüsü'nün ip kuşağı)
def halat(P, N, r, renk, W, ad, kapali=False, adim=None):
    vv, ff = At.fitil(P, N, r, k=12, kapali=kapali)[:2]; sL = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; i = cKDTree(P).query(vv)[1]
    Tg = nrm(np.roll(P, -1, 0) - np.roll(P, 1, 0)) if kapali else nrm(np.gradient(P, axis=0)); Nn = nrm(N - Tg * (N * Tg).sum(1)[:, None]); Bn = np.cross(Tg, Nn)
    d = vv - P[i]; ang = np.arctan2((d * Bn[i]).sum(1), (d * Nn[i]).sum(1)); ph = 2 * ang + 2 * np.pi * sL[i] / ((adim or 3.0 * r)); vv = vv + nrm(d) * (r * .16 * np.cos(ph))[:, None]
    tek(ad, vv, ff, renk[None] * (.86 + .14 * np.cos(ph))[:, None], W(vv)); return vv, ff
Wbel = lambda vv: kopya(vv, zv, zW)
yk_ = kalca + .022 * o; zk = float(np.median(zv[np.abs(zv[:, 1] - yk_) < .015][:, 2])); RI = .0125 * o; IPV, IPF = [], []
for r_ in range(2):
    _, _, _, Pk, dk = Y.halka(T, Yv, np.array([0, yk_ + r_ * .025 * o, zk]), UP, .010, .002, na=110, ic=.002); a_, b_ = halat(Pk + dk * (RI + .0012), dk, RI, PU * (1 - .08 * r_), Wbel, "ip", True); IPV.append(a_); IPF.append(b_)
HED["ip"] = 2200
q, nq = At.at(Yv, np.array([[0, yk_ + .0125 * o, -.5]]), -ON, .5); Nb = disa(nq[0], -ON)[0]; Xb = nrm(np.cross(UP, Nb)[None])[0]; bk = q[0] + Nb * (2 * RI + .006 * o); Wd = Wbel(q[:1]); Wsabit = lambda vv: np.repeat(Wd, len(vv), 0)
vv, ff = torna(bk - Nb * .012 * o, Nb, np.linspace(0, .026 * o, 10), np.array([.0005, .012, .017, .019, .020, .019, .017, .013, .007, .0005]) * o, 16); tek("ip", vv, ff, boya(vv, ff, PU * .92, .7, .05, yum=2), Wsabit(vv)); IPV.append(vv); IPF.append(ff)
for sg in (1, -1):
    a2 = np.linspace(0, 2 * np.pi, 34); lp = bk + np.outer(sg * (.056 - .056 * np.cos(a2)) * o, Xb) + np.outer(.040 * o * np.sin(a2), UP) + np.outer((.006 + .012 * np.sin(a2 / 2)) * o, Nb)
    a_, b_ = halat(lp, np.tile(Nb, (len(lp), 1)), RI * .92, PU, Wsabit, "ip", False); IPV.append(a_); IPF.append(b_)
    tt = np.linspace(0, 1, 14); tl = bk + np.outer(sg * (.006 + .026 * tt ** 1.3) * o, Xb) - np.outer(.125 * o * tt, UP) + np.outer((.010 + .008 * tt) * o, Nb)
    halat(tl, np.tile(Nb, (len(tl), 1)), RI * .85, PU * .90, Wsabit, "ipuc")
    vv, ff = torna(tl[-1] + UP * .010 * o, -UP, np.linspace(0, .026 * o, 7), np.array([.0005, .55, .75, .95, 1.10, 1.05, .0005]) * RI * 1.2, 12); tek("ipuc", vv, ff, boya(vv, ff, PU * .80, .7, .05, yum=2), Wsabit(vv))   # püsküllü uç
HED["ipuc"] = 500
IPV_, IPF_ = (lambda L, F: (np.concatenate(L), np.concatenate([F_ + sum(len(x) for x in L[:k]) for k, F_ in enumerate(F)])))(IPV, IPF)
def ziller(xs):
    """ip kuşağın önünde sarkan turuncu çanlar (Kin'in çanları): kısa ip + çan gövdesi + ağız yarığı"""
    for x_ in xs:
        q, nq = At.at(Yv, np.array([[x_ * o, yk_ - .002 * o, .5]]), ON, .5); Zt = disa(nq[0], ON)[0]; p0 = q[0] + Zt * (2 * RI + .002); Wz = Wbel(q[:1]); c_ = p0 - UP * .030 * o + Zt * .004 * o
        vv, ff = At.fitil(np.stack([p0, p0 - UP * .012 * o + Zt * .002, c_ + UP * .010 * o]), np.tile(Zt, (3, 1)), .0018 * o)[:2]; tek("zil", vv, ff, PU * .7, np.repeat(Wz, len(vv), 0))
        sz = np.linspace(0, 1, 16); rz = .0115 * o * np.sqrt(np.clip(1 - (2 * sz - 1) ** 2, 0, 1)) ** .9; rz[0] = rz[-1] = .0004
        vv, ff = torna(c_ - UP * .0115 * o, UP, sz * .023 * o, rz, 18); hz = ((vv - (c_ - UP * .0115 * o)) @ UP) / (.023 * o)
        tek("zil", vv, ff, np.where((np.abs(hz - .42) < .045)[:, None], ZIL * .35, boya(vv, ff, ZIL, .4, .02, yum=2)), np.repeat(Wz, len(vv), 0))
        vv, ff = torna(c_ + UP * .0105 * o, UP, np.linspace(0, .004 * o, 4), np.array([.0004, .0030, .0030, .0004]) * o, 10); tek("zil", vv, ff, ZIL * .7, np.repeat(Wz, len(vv), 0))
    HED["zil"] = 400

# ================================================================ 6) sol omuzda yuvarlak levha, üstünde mor ses dalgası yayları
fb2 = T.f[(T.kafaW[T.f] < .3).all(1)]; Yust = yuzey((T.v, fb2), (zv, zf), (iv, Yi_f))
def omuzluk(sd):
    y_ = Y.YON[sd]; S = j[sd + "UpperArm"]; sx = abs(S[0]); NU, NV = 24, 18
    x0 = NO[1, 0] + .055 * o; x1 = sx + .070 * o
    u = np.linspace(0, 1, NU); xs = x0 + (x1 - x0) * u; qv = np.linspace(-1, 1, NV); hw_ = (.074 + .016 * u) * o
    uc_ = ss(.72, 1.0, u); hw_ = hw_ * np.sqrt(np.clip(1 - uc_ ** 2 * .85, 0, 1))
    zc = S[2] + .004 * o; X = y_ * np.repeat(xs[:, None], NV, 1); Z = zc + qv[None] * hw_[:, None]; O = np.stack([X, np.full_like(X, ny + .30), Z], 2).reshape(-1, 3)
    t = Yust.isin(O, np.tile(-UP, (len(O), 1)), .9)[0]; H = np.where(np.isfinite(t), ny + .30 - t, -9.0).reshape(NU, NV)
    clr = .0070 * o; ish = int(np.argmin(np.abs(xs - sx))); hin, hsh = H[0, NV // 2], H[ish, NV // 2]; sl = (hsh - hin) / max(sx - x0, .01)
    SL = hin + sl * (xs - x0) - 1.10 * np.maximum(xs - sx + .010 * o, 0) ** 1.15
    cq = .024 * o; bump = .013 * o * np.sin(np.pi * u) ** 1.5
    hc = np.maximum(SL + clr, (H + clr + cq * qv[None] ** 2).max(1)); hc = np.maximum(g1(hc, 1.2, mode="nearest"), hc)
    Bt = hc[:, None] + bump[:, None] * (1 - qv[None] ** 2) - cq * qv[None] ** 2
    Bg = np.stack([X, Bt, Z], 2); nB = np.cross(np.gradient(Bg, axis=0), np.gradient(Bg, axis=1)); nB = nB / np.linalg.norm(nB, axis=2, keepdims=True); nB = np.where(((nB * np.array([y_ * .6, 1.0, 0])).sum(2, keepdims=True) < 0), -nB, nB)
    KAL = .0110 * o; G = Bg + nB * KAL
    if (np.cross(np.gradient(G, axis=0), np.gradient(G, axis=1))[..., 1]).mean() < 0: G, Bg, nB = G[:, ::-1], Bg[:, ::-1], nB[:, ::-1]
    vg, fg = Y.levha(G, KAL, .5)
    wu = ss(.40, 1.0, np.repeat(u[:, None], NV, 1))[..., None]; Wy = kopya(Bg.reshape(-1, 3), zv, zW); Wy[:, bi("UpperChest")] += Wy[:, bi("Neck")] + Wy[:, bi("Head")]; Wy[:, [bi("Neck"), bi("Head")]] = 0
    Wy = g1(g1(Wy.reshape(NU, NV, -1), 2.0, axis=0, mode="nearest"), 1.5, axis=1, mode="nearest"); Wy = Wy / Wy.sum(2, keepdims=True)
    We_ = np.zeros_like(Wy); We_[..., bi(sd + "Shoulder")] = .76; We_[..., bi(sd + "UpperArm")] = .24; gW_ = Wy * (1 - wu) + We_ * wu
    Wl = kopya(vg, np.r_[Bg.reshape(-1, 3), G.reshape(-1, 3)], np.r_[gW_.reshape(-1, gW_.shape[2]), gW_.reshape(-1, gW_.shape[2])])
    _, ii = cKDTree(np.r_[Bg.reshape(-1, 3), G.reshape(-1, 3)]).query(vg); ii = ii % (NU * NV); iu, iv_ = ii // NV, ii % NV; ken = (iv_ <= 1) | (iv_ >= NV - 2) | (iu >= NU - 1) | (iu == 0)
    col = boya(vg, fg, TU * .86, .5, .02, yum=4); col = np.where(ken[:, None], TU * .50, col)
    tek("omuzluk", vg, fg, col, Wl); HED["omuzluk"] = 1500
    gG = RGI((u, qv), G, bounds_error=False, fill_value=None); gN = RGI((u, qv), nB, bounds_error=False, fill_value=None)
    for r0 in (.46, .63, .80):                                                                           # üç kabarık mor ses dalgası yayı (içteki uçtan yayılır)
        th_ = np.linspace(-1, 1, 40) * min(np.arcsin(min(.86 * .55 / r0, 1.0)), 1.45); uu = r0 * np.cos(th_); qq = r0 * np.sin(th_) / .55; ok = (uu < .93) & (np.abs(qq) < .86)
        P_ = gG(np.c_[uu[ok], qq[ok]]); N_ = nrm(gN(np.c_[uu[ok], qq[ok]])); vv, ff = At.fitil(P_ + N_ * .0010, N_, .0030 * o, k=8, sivri=.08); tek("omuzluk", vv, ff, PU * 1.05, kopya(vv, vg, Wl))
    e0 = (np.r_[G[:, 0], G[-1, 1:-1], G[::-1, -1]] + np.r_[Bg[:, 0], Bg[-1, 1:-1], Bg[::-1, -1]]) / 2; eN0 = np.r_[nB[:, 0], nB[-1, 1:-1], nB[::-1, -1]]
    eP = Y.yumusat(Y.yeniden(e0, 100), 1.0); eN = eN0[cKDTree(e0).query(eP)[1]]; Tg = nrm(np.gradient(eP, axis=0)); eN = nrm(eN - Tg * (eN * Tg).sum(1)[:, None]); eO = nrm(np.cross(Tg, eN))
    eO = np.where(((eO * (eP - G[NU // 3, NV // 2])).sum(1) < 0)[:, None], -eO, eO)
    vv, ff, _ = Y.supur(eP, eN, eO, Y.yuvar(KAL * 1.25, .010 * o, KAL * .55, 4) - [KAL * .62, .0040 * o])
    tek("omuzluk_kenar", vv, ff, TU * .48, kopya(vv, vg, Wl)); HED["omuzluk_kenar"] = 600
    return vg, fg
OMv, OMf = omuzluk("Left")
TEMEL0 = list(T.parca)

def say_yaz(ad):
    ag = {}
    for p in T.parca:
        if not np.isfinite(p["v"]).all(): print("SONLU DEĞİL", p["ad"], int((~np.isfinite(p["v"])).any(1).sum()))
        ag[p["ad"]] = ag.get(p["ad"], 0) + len(p["f"])
    print(ad, "üçgen", sum(ag.values()), sorted(ag.items(), key=lambda q: -q[1])[:20]); T.sade(HED)
    os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); T.yaz(ad + "_" + g, "ozgun"); print("YAZILDI", ad, g)

# ================================================================ PALTO (kaptan) için pelerin kalıbı + yaka
hwp = (T.kolW < .2) & (T.kafaW < .3); fbp = T.f[hwp[T.f].all(1)]
zc0 = j["Chest"][2]; zyb = NO[1, 2] - .016 * o
def govde_halka(vv):
    dort = [bi(x) for x in ("Hips", "Spine", "Chest", "UpperChest")]; tm = (T.kolW < .1) & (T.kafaW < .1) & (T.bacW < .3)
    Wt = T.W[:, dort].copy(); Wt[:, 3] += T.W[:, sec].sum(1); Wt = Wt / np.maximum(Wt.sum(1, keepdims=True), 1e-6); ys = np.linspace(kalca - .12, uc + .06, 48); H = np.full((len(ys), 4), np.nan)
    for i, y in enumerate(ys):
        k = tm & (np.abs(T.v[:, 1] - y) < .018)
        if k.sum() > 5: H[i] = Wt[k].mean(0)
    ok = ~np.isnan(H[:, 0]); H = np.stack([np.interp(ys, ys[ok], H[ok, c]) for c in range(4)], 1); H = g1(H, 1.5, axis=0, mode="nearest")
    R = np.zeros((len(vv), T.W.shape[1])); R[:, dort] = np.stack([np.interp(vv[:, 1], ys, H[:, c]) for c in range(4)], 1); return R / R.sum(1, keepdims=True)
def pel_agirlik(vv):
    m = ss(uc - .070 * o, uc + .010 * o, vv[:, 1])[:, None]; W = govde_halka(vv) * (1 - m) + kopya(vv, zv, zW) * m; return W / W.sum(1, keepdims=True)
def gergin(d, R, r0):
    P = sorted([(0.0, r0)] + [(a_, b_) for a_, b_ in zip(d, R) if a_ > 0]); H = []
    for p in P:
        while len(H) >= 2 and (H[-1][0] - H[-2][0]) * (p[1] - H[-2][1]) - (H[-1][1] - H[-2][1]) * (p[0] - H[-2][0]) >= 0: H.pop()
        H.append(p)
    hx, hy = np.array(H).T; return np.maximum.accumulate(np.interp(d, hx, hy))
def pelerin(Amax_d, rside, hem, NY, kal, renk, ad_, Ys, acil=.0, ara=.0100, kat=1.0, y_ust=None):
    Amax = np.radians(Amax_d); NA = 41; A = np.linspace(-Amax, Amax, NA); dA = np.stack([np.sin(A), 0 * A, -np.cos(A)], 1)
    rtop = (zc0 - zyb - .004) + (rside - (zc0 - zyb - .004)) * ss(0, 1, np.abs(A) / Amax) ** .8
    Pt = np.c_[dA[:, 0] * rtop, np.full(NA, ny), zc0 + dA[:, 2] * rtop]; qt, _ = At.at(Ys, Pt, UP, .30)
    y0k = ny + .004 * o if y_ust is None else y_ust; qt[:, 1] = np.maximum(qt[:, 1], y0k - .080 * o * ss(.40, 1.0, np.abs(A) / Amax)) + .004
    hm = hem(A / Amax); u = np.linspace(0, 1, NY); RR = np.zeros((NY, NA)); YY = qt[:, 1][None] + (hm - qt[:, 1])[None] * u[:, None]
    for i in range(NY):
        mer = np.c_[np.zeros(NA), YY[i], np.full(NA, zc0)]; qo, _ = At.at(Ys, mer, dA, .50); RR[i] = ((qo - mer) * dA).sum(1)
    r0 = ((qt - np.c_[np.zeros(NA), qt[:, 1], np.full(NA, zc0)]) * dA).sum(1); dd_ = (YY[0][None] - YY)
    RH_ = np.stack([gergin(dd_[:, k], np.maximum(RR[:, k], 0), r0[k]) for k in range(NA)], 1); RS = g1(RH_, 1.4, axis=1, mode="nearest")
    RR = np.maximum(RS, RH_ - .004 * o) + ara * o + acil * o * u[:, None] ** 1.6
    kv = ss(.10, 1.0, u)[:, None] ** 1.3 * (.0070 * np.sin(A * 6.5 + .5 + .6 * u[:, None]) + .0035 * np.sin(A * 11 + 1.7 - .8 * u[:, None]) + .0015 * np.sin(A * 17 + .2)) * o * min(1, (YY[0, 0] - hm.mean()) / (.5 * o)) * kat
    RR = g1(g1(RR + kv, 1.0, axis=0, mode="nearest"), .8, axis=1, mode="nearest"); G = np.stack([dA[None, :, 0] * RR, YY, zc0 + dA[None, :, 2] * RR], 2); G[0] = qt + np.c_[dA[:, 0], np.zeros(NA), dA[:, 2]] * .003 + UP * .004
    G[1] = (G[0] * .35 + G[2] * .65); vg, fg = Y.levha(G, kal, .5); Wg = pel_agirlik(vg)
    tek(ad_, vg, fg, boya(vg, fg, renk, .75, .03, yum=6), Wg)
    tg = lambda k: np.tile(nrm(np.array([[np.cos(A[k]), 0, np.sin(A[k])]])), (NY, 1))
    for P, N, B_ in ((G[-1], dA, np.tile(UP, (NA, 1))), (G[:, 0], np.tile(dA[0], (NY, 1)), tg(0)), (G[:, -1], np.tile(dA[-1], (NY, 1)), tg(-1))):
        vv, ff, _ = Y.supur(P, N, B_, Y.yuvar(.0050, .0120 * o, .0022) - [.0018, .0060 * o]); tek(ad_ + "_kenar", vv, ff, renk * .70, pel_agirlik(vv))
    return G, A, dA, RR, YY, vg, fg
def halka_yaka(Ys, renk, ad, rr0=.016, rr1=.010, yuk=.000, kapali=False):
    """boynu saran yuvarlak kumaş halka: atkı (kapalı) ya da palto yakası (önde açık)"""
    if kapali: Bc = np.linspace(-np.pi, np.pi, 80, endpoint=False); ab = np.abs(Bc) / np.pi
    else: Bc = np.radians(np.linspace(-150, 150, 72)); ab = np.abs(Bc) / np.radians(150)
    rr = (rr1 + rr0 * (1 - ab) ** 1.2) * o; ex_ = exn + .016 * o + rr; ez_ = ezn + .018 * o + rr * (1.0 + .4 * (1 - ab))
    P = np.c_[np.sin(Bc) * ex_, np.full(len(Bc), ny + .060 * o), bcn - np.cos(Bc) * ez_]; q, _ = At.at(Ys, P, UP, .30)
    y0_ = ny - .014 * o + yuk * o + rr * .50 - .030 * o * ab ** 2.2; P[:, 1] = np.clip(q[:, 1] + rr * .55, y0_, y0_ + .020 * o)        # ensede kafanın arkasına çarpıp saça dek kalkmasın
    P = g1(P, 1.5, axis=0, mode="wrap" if kapali else "nearest"); Nn = nrm(np.c_[P[:, 0], np.zeros(len(P)), P[:, 2] - bcn]); Tg = nrm(np.roll(P, -1, 0) - np.roll(P, 1, 0)) if kapali else nrm(np.gradient(P, axis=0)); Bn = nrm(np.cross(Tg, Nn)); Bn = np.where((Bn[:, 1:2] < 0), -Bn, Bn)
    th = np.linspace(0, 2 * np.pi, 20, endpoint=False); kab = 1 + .09 * np.sin(Bc[:, None] * 9 + th[None] * 2)
    prof = np.stack([np.cos(th)[None] * rr[:, None] * 1.10 * kab, np.sin(th)[None] * rr[:, None] * .85 * kab], 2)
    vv, ff, _ = Y.supur(P, Nn, Bn, prof[:, ::-1], kapali); Wk = pel_agirlik(vv); m_ = ss(ny - .03 * o, ny + .04 * o, vv[:, 1])[:, None]; Wn = np.zeros_like(Wk); Wn[:, bi("Neck")] = .35; Wn[:, bi("UpperChest")] = .65; Wk = Wk * (1 - .5 * m_) + Wn * .5 * m_
    tek(ad, vv, ff, boya(vv, ff, renk, .85, .03, yum=5), Wk / Wk.sum(1, keepdims=True)); HED[ad] = 2200
    return P, rr

# ---- Çeşit 1: kamuflaj tunik + iki tur mor ip kuşak + arkada ip fiyonk + önde iki çan + sol omuzda ses dalgalı levha
T.parca = list(TEMEL0)
ziller([-.064, -.090])
say_yaz("set_anbu_oto")

# ---- Çeşit 2 (Teisatsu): boynu saran uzun mor atkı (iki ucu göğse iner) + sağ uylukta iki bant ve çanta + tek çan
T.parca = list(TEMEL0)
ziller([.080])
Yat = yuzey((T.v, fb2), (zv, zf), (iv, Yi_f), (OMv, OMf))
Pa, rra = halka_yaka(Yat, PU2, "atki", .002, .015, yuk=-.012, kapali=True)
for sg in (1, -1):
    k0 = int(np.argmin(np.abs(np.arctan2(Pa[:, 0], Pa[:, 2] - bcn) - sg * .30))); p0 = Pa[k0]; tt = np.linspace(0, 1, 40)
    XY = np.c_[p0[0] + sg * (.010 + .022 * tt ** 1.2) * o, p0[1] - .010 * o - (p0[1] - (gy - .095 * o)) * tt]; O = np.c_[XY, np.full(40, .6)]
    t_ = Yat.isin(O, np.tile(-ON, (40, 1)), .9)[0]; ok = np.isfinite(t_); Pq = O[ok] - ON * t_[ok][:, None]
    vv, ff, _ = Y.serit(Yat, Pq, .050 * o, .0034, yuk=.0040 + .0010 * (sg > 0)); tek("atki", vv, ff, boya(vv, ff, PU2 * (1 - .05 * (sg > 0)), .7, .03, yum=4), kopya(vv, np.r_[zv, iv], np.r_[zW, iW]))
    pe = Pq[-1]
    for kk in range(5):                                                                                  # atkı ucunda saçak
        xo = (kk - 2) * .010 * o; Pf = np.stack([pe + np.array([xo, 0, 0]) + ON * (.006 * o) - UP * (.022 * o) * t for t in np.linspace(0, 1, 6)])
        vv, ff = At.fitil(Pf, np.tile(ON, (6, 1)), .0016 * o, k=6)[:2]; tek("atki_uc", vv, ff, PU2 * .80, kopya(vv, np.r_[zv, iv], np.r_[zW, iW]))
HED["atki"] = 2600; HED["atki_uc"] = 300
a, b = j["RightUpperLeg"], j["RightLowerLeg"]; e = nrm((b - a)[None])[0]
for s_ in (.42, .53):
    vv, ff, _, _, _ = Y.halka(T, Yp, a + (b - a) * s_, e, .020 * o, .0036, yuk=.0040, na=48, yum=2.0, ic=.002); tek("bant", vv, ff, boya(vv, ff, BEJ * .92, .5, .02, yum=2), kopya(vv, pv, pW))
mer = a + (b - a) * .48; q, nq = At.at(Yp, (mer + np.array([-.3, 0, -.01 * o]))[None], np.array([-1.0, 0, 0]), .02); Zt = nrm((nq[0] * [1, 0, 1])[None])[0]; Yt_ = nrm((-e - Zt * (-e @ Zt))[None])[0]; Xt = np.cross(Yt_, Zt)
Wes = kopya(q[:1], pv, pW); vv, ff = Y.kutu(q[0] + Zt * .016 * o, Xt, Yt_, Zt, .032 * o, .046 * o, .014 * o, .006); tek("esya", vv, ff, boya(vv, ff, KOYU * 1.2, .6, .02, yum=3), np.repeat(Wes, len(vv), 0))
vv, ff = Y.kutu(q[0] + Zt * .0305 * o + Yt_ * .024 * o, Xt, Yt_, Zt, .033 * o, .020 * o, .0030, .0020); tek("esya", vv, ff, boya(vv, ff, KOYU, .6, .02, yum=3), np.repeat(Wes, len(vv), 0))
vv, ff = Y.kutu(q[0] + Zt * .0338 * o + Yt_ * .009 * o, Xt, Yt_, Zt, .0055 * o, .0040 * o, .0016, .0012); tek("esya", vv, ff, MT, np.repeat(Wes, len(vv), 0)); HED["esya"] = 500
say_yaz("set_anbu_oto_2")

# ---- Çeşit 3 (Taichō): diz boyu koyu açık palto (ip fiyonkun ve omuz levhasının üstünden) + palto yakası + önde üç çan
T.parca = list(TEMEL0)
ziller([-.058, -.082, -.106])
Ysrt = yuzey((T.v, fbp), (zv, zf), (pv, pf), (IPV_, IPF_), (OMv, OMf))
Gp, Ap, dAp, RRp, YYp, pv1, pf1 = pelerin(72, .155 * o, lambda a: diz + .030 * o + .050 * o * a ** 2, 54, .0040, CO, "palto", Ysrt, acil=.068, ara=.0070, y_ust=ny - .016 * o); HED["palto"] = 3800
halka_yaka(yuzey((T.v, fbp), (zv, zf), (OMv, OMf), (pv1, pf1)), CO * 1.10, "yaka", .014, .012, yuk=.004)
say_yaz("set_anbu_oto_3")
print("BITTI set_anbu_oto", g)
