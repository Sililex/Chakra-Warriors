"""set_anbu_taki (+ _2 Teisatsu, _3 Taichō): Taki ANBU takımı, EN BAŞTAN (2026-12-27). Animede Taki ANBU'su gösterilmedi: kaynak oyundaki eski elle model
(set_el_az.gd _taki / _var_taki, eski görüntü _tmp/kiyafet_bl/gor/taki_eski.jpg) + Taki kaynağı (refs/kiyafet/taki: Shibuki ve Taki ninjaları: mavi-turkuaz giysi, boynu saran
atkı, omuz levhası, şelale köyü; Kahraman Suyu kabakta taşınır).
Tasarım: koyu deniz mavisi boğazlı uzun kollu üst (dirsek kırışığı kumaş benzetiminden) ve bol pantolon, önkol ve baldırda gri-mavi sargı; turkuaz göğüs levhası (omuz askılı,
önde V yaka, kalçaya iner) önünde yukarıdan dalgalanarak inen üç açık mavi ŞELALE şeridi; belde geniş açık mavi kuşak (iki kat), solda düğüm ve sarkan iki uç (zincir "atki_uc");
boynu iki tur saran kalın turkuaz ATKI, iki ucu sırttan bele dalgalanarak iner (alt yarısı "atki_uc"); sağ omuzda üst üste binen üç pul levha. Eldiven eski dosyadan.
Çeşit 1: + sol kalçada Kahraman Suyu kabağı. Çeşit 2 (Teisatsu): iki omuzda pullar + belin sağ arkasında parşömen.
Çeşit 3 (Taichō): dize inen turkuaz uzun cübbe, alt kenarı açık mavi şeritli (kumaş zinciri "pelerin"); atkının uçları cübbenin altında kaldığı için yalnız halka; su kabağı.
python y_anbu_taki.py <m|f>  → ozgun/set_anbu_taki_<g>.bin, _2, _3   sonra oz_bitir.py + ayak_bak.py"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, kit as K, yeni as Y, takim as TK
from kit import ss, nrm
from atolye import At
from scipy.ndimage import gaussian_filter1d as g1, gaussian_filter as gf2
from scipy.interpolate import RegularGridInterpolator as RGI
from scipy.spatial import cKDTree
g = sys.argv[1] if len(sys.argv) > 1 else "m"; T = Y.Terzi("anbu_taki", g); o = T.o; j = T.j; er = g == "m"; AD = T.P.ad; bi = AD.index
UP, ON = np.array([0, 1.0, 0]), np.array([0, 0, 1.0])
DK = np.array([.100, .150, .200]); PANT = DK * 1.03; TQ = np.array([.200, .500, .520]); LB = np.array([.600, .780, .840]); SW = np.array([.240, .290, .330]); WR = SW
MT = np.array([.56, .57, .60]); GRD = np.array([.300, .440, .360]); IPK = np.array([.600, .140, .120]); KAG = np.array([.860, .800, .660]); CB = np.array([.140, .340, .380])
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

# ================================================================ 1) koyu deniz mavisi boğazlı uzun kollu üst (kol kırışığı Blender kumaş benzetiminden; kol ağzı önkol sargısının altında)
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

# ================================================================ 2) önkolda dirsekten bileğe gri-mavi sargı (eldivenin ağzına girer)
Ykol = K.Yuzey(T.v, T.f[(T.kolW[T.f] > .6).all(1)])
for sd, y_ in Y.YON.items():
    b, c = j[sd + "LowerArm"], j[sd + "Hand"]; ef = nrm((c - b)[None])[0]; n_ = 13
    for i in range(n_):
        s_ = 2.02 - (i + .5) * (2.02 - 1.08) / n_; e1 = (.14, -.11)[i % 2]
        sb_ = abs(s_ - bilek) < .045; vv, ff, _, _, _ = Y.halka(T, Ykol if s_ > bilek + .01 else Yi, b + (c - b) * (s_ - 1), ef, .0190 * o, .0024, yuk=.0016 + .00045 * i + .0030 * sb_ + .0040 * (s_ > bilek + .01), na=26, egim=(e1, .04), ic=.003)
        tek("kol_sargi", vv, ff, WR * (1.0 - .07 * (i % 2)), kopya(vv, np.r_[iv, T.v], np.r_[iW, T.W]))

# ================================================================ 3) bol koyu pantolon + baldırda gri-mavi sargı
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
        vv, ff, _, _, _ = Y.halka(T, T.Y, mer, -ek, .0200 * o, .0024, yuk=.0058 * o + .0005 * i, na=28, egim=(e, .04), ic=.002); tek("sargi", vv, ff, WR * (1.0 - .08 * (i % 2)))

# ================================================================ 4) TURKUAZ GÖĞÜS LEVHASI (omuz askılı, önde V yaka, bele iner) + önde üç dalgalı açık mavi şelale şeridi
hw = T.W[:, bi("Head")] < .25; fb = T.f[hw[T.f].all(1)]; gv, gf, gk, gW = K.ayikla(T.v, fb, T.kolW[:, None], T.W.astype(float)); sec = [k for k, x in enumerate(AD) if x.startswith("J_Sec")]
gW = gW.copy(); gW[:, bi("UpperChest")] += gW[:, sec].sum(1); gW[:, sec] = 0; Yg = K.Yuzey(gv, gf); gk = gk[:, 0]
y_l = kalca + .000 * o                                                                          # levha kuşağın altına iner (kuşak tamamen levhanın üstünde)
on_ = lambda A: ss(-.5, .5, np.cos(A))
pay = lambda y, A: (.0150 + (.002 + .004 * on_(A)) * ss(uc, y_l + .04, y) - .0060 * np.sin(A) ** 2 * ss(uc - .16, uc - .06, y)) * o
B = T.govde_boru(y_l - .05, uc + .02, pay, sark=.05)
m_ = (np.abs(np.abs(T.v[:, 0]) - XS) < WS / 2 + .012) & (T.kolW < .3) & (T.kafaW < .3); cap = T.v[m_, 1].max() + .026 * o
def alan_y(p):
    d, fi, w = Yg.isaretli(p, 8); a_ = Yg.al(gk, fi, w); ofs = (.0150 - .0030 * ss(uc - .01, uc + .05 * o, p[:, 1])) * o
    return np.maximum(Y.smin(d - ofs * (1 - .05 * a_), T.boru_uzak(p, B), .012), p[:, 1] - cap)
v0, f0 = K.sdf_ag(alan_y, [-.34, y_l - .05, -.27], [.34, cap + .03, .31], h=.0088, yum=1.6, duz=6); v0, f0 = K.en_buyuk(v0, f0); Y0 = K.Yuzey(v0, f0)
yt_on, yt_ar = uc + .040 * o, uc + .056 * o
def ust_kenar(p):
    ax = np.abs(p[:, 0]); on = ss(-.03, .03, p[:, 2] - zn); yt = yt_ar + (yt_on - yt_ar) * on - .030 * o * np.exp(-(ax / (.042 * o)) ** 2) * on; yt = yt - 1.4 * np.maximum(ax - (XS + WS / 2 - .004 * o), 0)
    return smax(yt - p[:, 1], WS / 2 - np.abs(ax - XS), .011)
v, f = K.kes(v0, f0, ust_kenar(v0)); v, f = K.kes(v, f, v[:, 1] - (y_l - .008 * o * np.cos(np.arctan2(v[:, 0], v[:, 2] - zn)) ** 2)); v, f = K.kes(v, f, kol_oyuk(v, -.010 * o, .086 * o)); v, f = K.en_buyuk(v, f)
kol_l = [l for l in K.donguler(f) if np.abs(v[l][:, 0]).mean() > .09 and v[l][:, 1].mean() > y_l + .04]; kolt = float(min(v[l][:, 1].min() for l in kol_l)) if kol_l else uc - .06
v = K.kenar_duz(v, f, sig=.010)
print("ZIRH köşe", len(v), "koltuk y %.3f" % kolt, "döngü", sorted([len(l) for l in K.donguler(f)])[::-1])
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
W0 = omuz_agirligi(halka_agirligi(v0, govde_agirligi(v0, f0, K.agirlik(v0, f0, Yg, gW, 34), kolt), kolt), v0, 9.0); al0 = lambda q: (lambda r: Y0.al(W0, r[1], r[2]))(Y0.yakin(q))
for zy in (1, -1):
    gx = np.linspace(-.20, .20, 81); gyy = np.linspace(y_l - .03, cap + .01, 90); GX, GY = np.meshgrid(gx, gyy, indexing="ij"); O = np.c_[GX.ravel(), GY.ravel(), np.full(GX.size, zy * .6)]
    t_ = Y0.isin(O, np.tile([0, 0, -zy * 1.0], (len(O), 1)), 1.2)[0].reshape(GX.shape); ok = np.isfinite(t_); Zg = np.where(ok, zy * .6 - zy * t_, 0.0)
    wgt = gf2(ok.astype(float), (1.0, 4.0)); Zs = gf2(np.where(ok, Zg, 0), (1.0, 4.0)) / np.maximum(wgt, 1e-6); D = np.where(ok & (wgt > .5), Zs - Zg, 0.0)
    nz = K.normaller(v, f)[:, 2] * zy; k = nz > .35; dz = RGI((gx, gyy), D, bounds_error=False, fill_value=0)(v[k][:, :2]); v[k, 2] += np.clip(dz * zy, 0, .012) * zy * ss(.35, .65, nz[k])
v = K.duzle(v, f, 1)
Wv = al0(v); Yv = K.Yuzey(v, f); zv, zf, zW = v.copy(), f.copy(), Wv
V2, F2, src, ast = K.kenarla(v, f, .0070, .024, adim=3); tek("zirh", V2, F2, np.where((ast > .6)[:, None], TQ * .55, boya(v, f, TQ, .6, .02)[src]), Wv[src]); HED["zirh"] = 4200
kenar_biye(zv, zf, Yv, zW, TQ * .58, .0062, .0090, "zirh_kenar"); HED["zirh_kenar"] = 500
for sg in (1, -1):
    for zy, yt in ((1, yt_on), (-1, yt_ar)):
        q, nq = At.at(Yv, np.array([[sg * XS, yt - .014 * o, zy * .3]]), np.array([0, 0, zy * 1.0]), .5); Zt = disa(nq[0], np.array([0, 0, zy * 1.0]))[0]; Xt = nrm(np.cross(UP, Zt)[None])[0]; Yt_ = np.cross(Zt, Xt)
        vv, ff = Y.kutu(q[0] + Zt * .0042, Xt, Yt_, Zt, .0170 * o, .0130 * o, .0026, .0018); tek("toka", vv, ff, boya(vv, ff, MT * .80, .5, .01, yum=2), al0(vv))
HED["toka"] = 400
for k_, xi in enumerate((-.042, .0, .042)):                                                            # şelale: yukarıdan aşağı dalgalanarak inen üç açık mavi şerit
    y0_ = yt_on - (.078 if xi == 0 else .042) * o; ys_ = np.linspace(y0_, y_l + .022 * o, 60); xs_ = (xi + .010 * np.sin(2 * np.pi * (y0_ - ys_) / (.105 * o) + (0, np.pi, .5)[k_]) * ss(y0_, y0_ - .06 * o, ys_)) * o
    q, nq = At.at(Yv, np.c_[xs_, ys_, np.full(60, .3)], ON, .5); vv, ff, _ = Y.serit(Yv, q, (.0095 - .0025 * ss(y0_ - .10 * o, y0_, ys_)).mean() * o, .0016, yuk=.0026)          # göğüs çukurunda levhaya gömülmesin
    tek("selale", vv, ff, boya(vv, ff, LB, .4, .01, yum=2), kopya(vv, zv, zW))
HED["selale"] = 2400                                                                    # sadeleşince ortadaki şeridin ince başı kopuyordu

# ================================================================ 5) belde geniş açık mavi kuşak (iki kat) + solda düğüm ve sarkan iki uç; sol kalçada Kahraman Suyu kabağı
Ybel = yuzey((zv, zf), (pv, pf)); yk_ = kalca + .026 * o; zk = float(np.median(pv[np.abs(pv[:, 1] - yk_) < .015][:, 2]))
kv_, kf_, _, Pk, Nk = Y.halka(T, Yv, np.array([0, yk_, zk]), UP, .046 * o, .0044, yuk=.0026, na=112, ic=.002); Wks = kopya(kv_, np.r_[zv, pv], np.r_[zW, pW]); tek("kusak", kv_, kf_, boya(kv_, kf_, LB * .92, .7, .03, yum=4), Wks); HED["kusak"] = 1400
Ykm = K.Yuzey(kv_, kf_)
kv2, kf2, _, _, _ = Y.halka(T, Ykm, np.array([0, yk_ + .016 * o, zk]), UP, .014 * o, .0030, yuk=.0008, na=112, ic=.002); tek("kusak", kv2, kf2, boya(kv2, kf2, LB * .80, .6, .02, yum=3), kopya(kv2, np.r_[zv, pv], np.r_[zW, pW]))
q, nq = At.at(Ykm, np.array([[.070 * o, yk_, zk]]), nrm(np.array([[.45, 0, 1.0]]))[0], .5); Zt = disa(nq[0], ON)[0]; Xt = nrm(np.cross(UP, Zt)[None])[0]; Yt_ = np.cross(Zt, Xt); Wdg = kopya(q[:1], np.r_[zv, pv], np.r_[zW, pW])
sd_ = np.linspace(0, 1, 26); rd_ = .021 * o * np.sqrt(np.clip(1 - (2 * sd_ - 1) ** 2, 0, 1)) ** .7; rd_[0] = rd_[-1] = .0004
cdg = q[0] + Zt * .010 * o; vv, ff = torna(cdg - Xt * .026 * o, Xt, sd_ * .052 * o, rd_, 22); d_ = vv - cdg; vv = cdg + np.outer(d_ @ Xt, Xt) + 1.25 * np.outer(d_ @ Yt_, Yt_) + .62 * np.outer(d_ @ Zt, Zt)      # yassı yuvarlak düğüm
tek("kusak", vv, ff, boya(vv, ff, LB * .86, .7, .03, yum=3), np.repeat(Wdg, len(vv), 0))
Ydg = K.Yuzey(vv, ff); vv, ff, _, _, _ = Y.halka(T, Ydg, cdg, Xt, .014 * o, .0030, yuk=.0006, na=40, ic=.002); tek("kusak", vv, ff, boya(vv, ff, LB * .74, .6, .02, yum=2), np.repeat(Wdg, len(vv), 0))
for sg, (aci, boy) in zip((1, -1), ((.22, .135), (-.12, .115))):                                         # düğümden sarkan iki uç (zincir "atki_uc")
    dn = nrm((-UP * np.cos(aci) + Xt * np.sin(aci))[None])[0]; tt = np.linspace(0, 1, 16); en_ = (.024 + .006 * tt) * o
    C_ = q[0] + Zt * (.012 * o + .006 * o * tt[:, None] ** 1.5) + Xt * sg * .006 * o - UP * .012 * o + np.outer(tt * boy * o, dn) + np.outer(.004 * o * np.sin(tt * 5 + sg), Xt)
    Gl = np.stack([C_ - np.outer(en_ / 2, Xt), C_ + np.outer(en_ / 2, Xt)], 1); vg, fg = Y.levha(Gl, .0026, .5); tek("atki_uc", vg, fg, boya(vg, fg, LB * .88, .6, .02, yum=3), np.repeat(Wdg, len(vg), 0))
HED["atki_uc"] = 400
def kabak():
    qk, nk_ = At.at(Ykm, np.array([[.112 * o, yk_, zk]]), nrm(np.array([[.8, 0, .6]]))[0], .5); nkf = disa(nk_[0], ON)[0]; HK = .072 * o; R1 = .023 * o; sk = np.linspace(0, 1, 40)
    rk = np.maximum(R1 * np.sqrt(np.clip(1 - ((sk - .30) / .30) ** 2, 0, 1)), .66 * R1 * np.sqrt(np.clip(1 - ((sk - .74) / .17) ** 2, 0, 1))); rk = np.where((sk > .86) & (sk < .99), np.maximum(rk, .24 * R1), rk); rk[0] = rk[-1] = .0004
    axk = nrm(np.array([[-.05, 1.0, .10]]))[0]; ck = qk[0] + nkf * (R1 + .006 * o) - axk * HK * .95 - UP * .010 * o; Wkb = kopya(qk[:1], np.r_[zv, pv], np.r_[zW, pW])
    vv, ff = torna(ck, axk, sk * HK, rk, 22); tek("matara", vv, ff, boya(vv, ff, GRD, .5, .03, yum=3), np.repeat(Wkb, len(vv), 0)); HED["matara"] = 500
    vv, ff = At.fitil(np.stack([qk[0] + nkf * .004, qk[0] + nkf * .006 - UP * .008 * o, ck + axk * HK * .92 + nkf * .002]), np.tile(nkf, (3, 1)), .0022 * o)[:2]; tek("matara", vv, ff, IPK, np.repeat(Wkb, len(vv), 0))
    vv, ff = torna(ck + axk * HK * .93, axk, np.linspace(0, .012 * o, 5), np.array([.0004, .0060, .0062, .0055, .0004]) * o, 10); tek("matara", vv, ff, np.array([.52, .38, .24]), np.repeat(Wkb, len(vv), 0))

# ================================================================ 6) omuzda katmanlı pullar: alttaki en uzun, üsttekiler kısalarak üst üste biner (çatı kiremidi gibi)
fb2 = T.f[(T.kafaW[T.f] < .3).all(1)]
def pul_levha(sd, Ys, x1e, hw0, KAL, renk, egim=None):
    y_ = Y.YON[sd]; S = j[sd + "UpperArm"]; sx = abs(S[0]); NU, NV = 22, 16
    x0 = NO[1, 0] + .052 * o; x1 = sx + x1e * o
    u = np.linspace(0, 1, NU); xs = x0 + (x1 - x0) * u; qv = np.linspace(-1, 1, NV); hw_ = (hw0 + .016 * u) * o
    uc_ = ss(.70, 1.0, u); hw_ = hw_ * np.sqrt(np.clip(1 - uc_ ** 2 * .55, 0, 1))
    zc = S[2] + .004 * o; X = y_ * np.repeat(xs[:, None], NV, 1); Z = zc + qv[None] * hw_[:, None]; O = np.stack([X, np.full_like(X, ny + .30), Z], 2).reshape(-1, 3)
    t = Ys.isin(O, np.tile(-UP, (len(O), 1)), .9)[0]; H = np.where(np.isfinite(t), ny + .30 - t, -9.0).reshape(NU, NV)
    clr = .0050 * o; ish = int(np.argmin(np.abs(xs - sx))); hin, hsh = H[0, NV // 2], H[ish, NV // 2]; sl = (hsh - hin) / max(sx - x0, .01)
    if egim is not None: hin, sl = egim
    SL = hin + sl * (xs - x0) - 1.15 * np.maximum(xs - sx + .010 * o, 0) ** 1.15
    cq = .026 * o; bump = .008 * o * np.sin(np.pi * u) ** 1.5
    hc = np.maximum(SL + clr, (H + clr + cq * qv[None] ** 2).max(1)); hc = np.maximum(g1(hc, 1.2, mode="nearest"), hc)
    Bt = hc[:, None] + bump[:, None] * (1 - qv[None] ** 2) - cq * qv[None] ** 2
    Bg = np.stack([X, Bt, Z], 2); nB = np.cross(np.gradient(Bg, axis=0), np.gradient(Bg, axis=1)); nB = nB / np.linalg.norm(nB, axis=2, keepdims=True); nB = np.where(((nB * np.array([y_ * .6, 1.0, 0])).sum(2, keepdims=True) < 0), -nB, nB)
    G = Bg + nB * KAL
    if (np.cross(np.gradient(G, axis=0), np.gradient(G, axis=1))[..., 1]).mean() < 0: G, Bg, nB = G[:, ::-1], Bg[:, ::-1], nB[:, ::-1]
    vg, fg = Y.levha(G, KAL, .5)
    wu = ss(.40, 1.0, np.repeat(u[:, None], NV, 1))[..., None]; Wy = kopya(Bg.reshape(-1, 3), zv, zW); Wy[:, bi("UpperChest")] += Wy[:, bi("Neck")] + Wy[:, bi("Head")]; Wy[:, [bi("Neck"), bi("Head")]] = 0
    Wy = g1(g1(Wy.reshape(NU, NV, -1), 2.0, axis=0, mode="nearest"), 1.5, axis=1, mode="nearest"); Wy = Wy / Wy.sum(2, keepdims=True)
    tip = min(1.0, max(0.0, (x1e + .02) / .12)); We_ = np.zeros_like(Wy); We_[..., bi(sd + "Shoulder")] = .80 - .14 * tip; We_[..., bi(sd + "UpperArm")] = .20 + .14 * tip; gW_ = Wy * (1 - wu) + We_ * wu
    Wl = kopya(vg, np.r_[Bg.reshape(-1, 3), G.reshape(-1, 3)], np.r_[gW_.reshape(-1, gW_.shape[2]), gW_.reshape(-1, gW_.shape[2])])
    _, ii = cKDTree(np.r_[Bg.reshape(-1, 3), G.reshape(-1, 3)]).query(vg); ii = ii % (NU * NV); iu, iv_ = ii // NV, ii % NV; ken = (iv_ <= 0) | (iv_ >= NV - 1) | (iu >= NU - 2)
    col = boya(vg, fg, renk, .5, .02, yum=4); col = np.where(ken[:, None], renk * .62, col)
    tek("pul", vg, fg, col, Wl); HED["pul"] = 2400
    return vg, fg, (hin, sl)
def pullar(sd, egimler=None, ek=()):
    L = list(ek); Ys = yuzey((T.v, fb2), (zv, zf), (iv, Yi_f), *L); E = []
    for i, (x1e, hw0, kal, rk) in enumerate(((.100, .078, .0080, .84), (.066, .074, .0080, .92), (.030, .070, .0085, 1.0))):
        vg, fg, eg = pul_levha(sd, Ys, x1e, hw0, kal * o, TQ * rk, None if egimler is None else egimler[i]); E.append(eg); L.append((vg, fg)); Ys = yuzey((T.v, fb2), (zv, zf), (iv, Yi_f), *L)
    return L[len(ek):], E
TEMEL_A = list(T.parca)                                                                                 # pulsuz temel (Taichō: cübbe önce, pullar üstüne)
PL_R, EG_R = pullar("Right")
TEMEL0 = list(T.parca)

def say_yaz(ad):
    ag = {}
    for p in T.parca:
        if not np.isfinite(p["v"]).all(): print("SONLU DEĞİL", p["ad"], int((~np.isfinite(p["v"])).any(1).sum()))
        ag[p["ad"]] = ag.get(p["ad"], 0) + len(p["f"])
    print(ad, "üçgen", sum(ag.values()), sorted(ag.items(), key=lambda q: -q[1])[:20]); T.sade(HED)
    os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); T.yaz(ad + "_" + g, "ozgun"); print("YAZILDI", ad, g)

# ================================================================ atkı ve cübbe kalıpları
hwp = (T.kolW < .2) & (T.kafaW < .3); fbp = T.f[hwp[T.f].all(1)]
zc0 = j["Chest"][2]; zyb = NO[1, 2] - .016 * o; bcn = (NO[1, 1] + NO[1, 2]) / 2; ezn = (NO[1, 1] - NO[1, 2]) / 2; exn = NO[1, 0]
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
def pelerin(Amax_d, rside, hem, NY, kal, renk, ad_, Ys, acil=.0, ara=.0100, kat=1.0, y_ust=None, serit=None):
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
    col = boya(vg, fg, renk, .75, .03, yum=6)
    if serit is not None:                                                                                # alt kenar boyunca açık şerit
        _, ii = cKDTree(G.reshape(-1, 3)).query(vg); iu = ii // NA; us_ = 1 - serit[1] / float(np.mean(YY[0] - hm)); col = np.where((u[iu] > us_)[:, None], boya(vg, fg, serit[0], .6, .02, yum=4), col)   # sınır ızgara satırı boyunca: düz
    tek(ad_, vg, fg, col, Wg)
    tg = lambda k: np.tile(nrm(np.array([[np.cos(A[k]), 0, np.sin(A[k])]])), (NY, 1))
    for P, N, B_ in ((G[-1], dA, np.tile(UP, (NA, 1))), (G[:, 0], np.tile(dA[0], (NY, 1)), tg(0)), (G[:, -1], np.tile(dA[-1], (NY, 1)), tg(-1))):
        vv, ff, _ = Y.supur(P, N, B_, Y.yuvar(.0050, .0120 * o, .0022) - [.0018, .0060 * o]); tek(ad_ + "_kenar", vv, ff, (serit[0] if serit is not None else renk) * .80, pel_agirlik(vv))
    return G, A, dA, RR, YY, vg, fg
def halka_yaka(Ys, renk, ad, rr0=.016, rr1=.010, yuk=.000, kapali=False, gen=.016):
    if kapali: Bc = np.linspace(-np.pi, np.pi, 80, endpoint=False); ab = np.abs(Bc) / np.pi
    else: Bc = np.radians(np.linspace(-150, 150, 72)); ab = np.abs(Bc) / np.radians(150)
    rr = (rr1 + rr0 * (1 - ab) ** 1.2) * o; ex_ = exn + gen * o + rr; ez_ = ezn + (gen + .002) * o + rr * (1.0 + .4 * (1 - ab))
    P = np.c_[np.sin(Bc) * ex_, np.full(len(Bc), ny + .060 * o), bcn - np.cos(Bc) * ez_]; q, _ = At.at(Ys, P, UP, .30)
    y0_ = ny - .014 * o + yuk * o + rr * .50 - .030 * o * ab ** 2.2; P[:, 1] = np.clip(q[:, 1] + rr * .55, y0_, y0_ + .020 * o)
    P = g1(P, 1.5, axis=0, mode="wrap" if kapali else "nearest"); Nn = nrm(np.c_[P[:, 0], np.zeros(len(P)), P[:, 2] - bcn]); Tg = nrm(np.roll(P, -1, 0) - np.roll(P, 1, 0)) if kapali else nrm(np.gradient(P, axis=0)); Bn = nrm(np.cross(Tg, Nn)); Bn = np.where((Bn[:, 1:2] < 0), -Bn, Bn)
    th = np.linspace(0, 2 * np.pi, 20, endpoint=False); kab = 1 + .09 * np.sin(Bc[:, None] * 9 + th[None] * 2)
    prof = np.stack([np.cos(th)[None] * rr[:, None] * 1.10 * kab, np.sin(th)[None] * rr[:, None] * .85 * kab], 2)
    vv, ff, _ = Y.supur(P, Nn, Bn, prof[:, ::-1], kapali); Wk = pel_agirlik(vv); m_ = ss(ny - .03 * o, ny + .04 * o, vv[:, 1])[:, None]; Wn = np.zeros_like(Wk); Wn[:, bi("Neck")] = .35; Wn[:, bi("UpperChest")] = .65; Wk = Wk * (1 - .5 * m_) + Wn * .5 * m_
    tek(ad, vv, ff, boya(vv, ff, renk, .85, .03, yum=5), Wk / Wk.sum(1, keepdims=True)); HED[ad] = 2600
    return vv, ff, P, rr
def atki(Ysrt, uclar=True):
    """boynu iki tur saran kalın turkuaz atkı; iki ucu sırttan bele dalgalanarak iner (alt yarısı zincir "atki_uc")"""
    a1v, a1f, P1, r1 = halka_yaka(Ysrt, TQ * .94, "atki", .004, .019, kapali=True)
    a2v, a2f, P2, r2 = halka_yaka(yuzey((T.v, fb2), (zv, zf), (iv, Yi_f), (a1v, a1f)), TQ * .86, "atki", .004, .017, yuk=-.010, kapali=True, gen=.030)
    if not uclar: return
    Ysr = yuzey((zv, zf), (iv, Yi_f), (a1v, a1f), (a2v, a2f))
    for sg in (1, -1):
        k0 = int(np.argmin(np.abs(np.arctan2(P2[:, 0], -(P2[:, 2] - bcn)) - sg * .26))); p0 = P2[k0]; tt = np.linspace(0, 1, 60); y1 = kalca + .085 * o
        XY = np.c_[p0[0] + sg * (.008 * tt + .012 * np.sin(tt * 7.5 + (sg > 0) * 1.4) * ss(0, .25, tt)) * o, p0[1] - .006 * o - (p0[1] - y1) * tt]; O = np.c_[XY, np.full(60, -.6)]
        t_ = Ysr.isin(O, np.tile(ON, (60, 1)), .9)[0]; ok = np.isfinite(t_); Pq = O[ok] + ON * t_[ok][:, None]; m = len(Pq); kk = int(m * .52)
        for ad_, sl_ in (("atki", slice(0, kk + 2)), ("atki_uc", slice(kk, m))):
            vv, ff, _ = Y.serit(Ysr, Pq[sl_], .046 * o, .0034, yuk=.0040 + .0012 * (sg > 0)); tek(ad_, vv, ff, boya(vv, ff, TQ * (.90 - .04 * (sg > 0)), .7, .03, yum=4), kopya(vv, np.r_[zv, iv], np.r_[zW, iW]))
        pe = Pq[-1]; Xe = nrm(np.cross(UP, -ON)[None])[0]
        for kk in range(6):                                                                              # atkı ucunda saçak
            xo = (kk - 2.5) * .0080 * o; Pf = np.stack([pe + Xe * xo - ON * (.006 * o) - UP * (.024 * o) * t for t in np.linspace(0, 1, 6)])
            vv, ff = At.fitil(Pf, np.tile(-ON, (6, 1)), .0016 * o, k=6)[:2]; tek("atki_uc", vv, ff, TQ * .74, kopya(vv, np.r_[zv, iv], np.r_[zW, iW]))
    HED["atki_uc"] = 1200

# ---- Çeşit 1: turkuaz levha + şelale şeritleri + iki turlu atkı (uçları sırtta) + sağ omuzda üç pul + sol kalçada su kabağı
T.parca = list(TEMEL0)
kabak(); atki(yuzey((T.v, fb2), (zv, zf), (iv, Yi_f), *PL_R))
say_yaz("set_anbu_taki")

# ---- Çeşit 2 (Teisatsu, akıntı koşucusu): iki omuzda katmanlı pullar + belin sağ arkasında parşömen
T.parca = list(TEMEL0)
PL_L, _ = pullar("Left", EG_R)
atki(yuzey((T.v, fb2), (zv, zf), (iv, Yi_f), *PL_R, *PL_L))
qm, nm_ = At.at(Ykm, np.array([[-.080 * o, yk_, zk]]), nrm(np.array([[-.45, 0, -1.0]]))[0], .5); nmf = disa(nm_[0], -ON)[0]; RS_ = .019 * o; LS_ = .165 * o
axm = nrm(np.cross(UP, nmf)[None])[0]; cm = qm[0] + nmf * (RS_ + .006 * o) + UP * .004 * o; Wmk = kopya(qm[:1], np.r_[zv, pv], np.r_[zW, pW]); sm = np.linspace(0, 1, 44)
rm_ = np.interp(sm, [0, .005, .03, .05, .07, .93, .95, .97, .995, 1], [.0004 / RS_, .55, .58, .58, 1.0, 1.0, .58, .58, .55, .0004 / RS_]) * RS_
vv, ff = torna(cm - axm * LS_ / 2, axm, sm * LS_, rm_, 22); su_ = ((vv - cm) @ axm) / LS_ + .5
tek("makimono", vv, ff, np.where(((su_ < .065) | (su_ > .935))[:, None], np.array([.32, .20, .14]), np.where((np.abs(su_ - .5) < .14)[:, None], TQ * .85, KAG)), np.repeat(Wmk, len(vv), 0))
for s_ in (.30, .70):
    vv, ff = torna(cm - axm * LS_ / 2 + axm * (s_ * LS_ - .006 * o), axm, np.linspace(0, .012 * o, 5), np.array([.0004, 1.08, 1.09, 1.08, .0004]) * RS_ + .0012, 22); tek("makimono", vv, ff, DK * 1.4, np.repeat(Wmk, len(vv), 0))
HED["makimono"] = 600
say_yaz("set_anbu_taki_2")

# ---- Çeşit 3 (Taichō): dize inen turkuaz uzun cübbe (alt kenarı açık mavi şeritli) + atkı (uçları cübbenin altında kalmaz: yalnız halka) + su kabağı
T.parca = list(TEMEL_A)                                                                                 # pullar cübbeden SONRA: önce kurulunca cübbeyi sağda kolun dışına taşırıyor, kol cübbeyi deliyordu
kabak()
Ysrt = yuzey((T.v, fbp), (zv, zf), (pv, pf), (kv_, kf_))
Gp, Ap, dAp, RRp, YYp, pv1, pf1 = pelerin(72, .155 * o, lambda a: diz + .030 * o + .050 * o * a ** 2, 54, .0040, CB, "pelerin", Ysrt, acil=.068, ara=.0070, y_ust=ny - .016 * o, serit=(LB, .055 * o)); HED["pelerin"] = 5000     # şerit sınırı bulanmasın (sadeleştirme rengi yayar)
PL_R3, _ = pullar("Right", EG_R, ek=[(pv1, pf1)])
atki(yuzey((T.v, fb2), (zv, zf), (iv, Yi_f), *PL_R3, (pv1, pf1)), uclar=False)
say_yaz("set_anbu_taki_3")
print("BITTI set_anbu_taki", g)
