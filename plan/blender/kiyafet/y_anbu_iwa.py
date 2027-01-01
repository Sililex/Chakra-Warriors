"""set_anbu_iwa (+ _2 Teisatsu, _3 Taichō): Iwa ANBU (Ganpeki Butai) takımı, EN BAŞTAN (2026-12-27). Animede Iwa ANBU'su gösterilmedi: kaynak oyundaki eski
elle model (set_el_az.gd _iwa / _var_iwa, eski görüntü _tmp/kiyafet_bl/gor/iwa_eski.jpg) + Iwa kıyafeti (refs/kiyafet/k_iwa2: kızıl giysi, kahve yelek, Iwa'nın tek kol geleneği).
Tasarım: koyu kahve boğazlı uzun kollu üst (dirsek kırışığı kumaş benzetiminden) ve bol pantolon; kaya katmanı gibi dört kalın lamlı kızıl-kahve zırh (üstteki omuz askılı,
her lamın altı kabarık ve yontuk dalgalı, altında koyu kordon; alttaki lam bir öncekinin altından çıkar); iki omuzda kaba kalın taş-kahve blok (pürüzlü üst, yontuk kenar);
iki turlu burgulu ip kuşak (önde düğüm + sarkan iki uç), önde iki ağır kalça levhası, solda kese, sağ arkada su kabağı; SAĞ kol omuz altından bileğe, SOL önkol
dirsekten bileğe bej sargılı; baldırda bej sargı. Eldiven eski dosyadan.
Çeşit 2 (Teisatsu): sol omuzda iki kat iri kaya levhası (kola taşar), sağ uylukta bej bant + çanta.
Çeşit 3 (Taichō): omuz bloklarının altından diz altına inen toprak-kahve yolculuk pelerini (kumaş zinciri "pelerin"), sırtta indirilmiş kapüşon torbası.
python y_anbu_iwa.py <m|f>  → ozgun/set_anbu_iwa_<g>.bin, _2, _3   sonra oz_bitir.py + ayak_bak.py"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, kit as K, yeni as Y, takim as TK
from kit import ss, nrm
from atolye import At
from scipy.ndimage import gaussian_filter1d as g1, gaussian_filter as gf2
from scipy.interpolate import RegularGridInterpolator as RGI
from scipy.spatial import cKDTree
g = sys.argv[1] if len(sys.argv) > 1 else "m"; T = Y.Terzi("anbu_iwa", g); o = T.o; j = T.j; er = g == "m"; AD = T.P.ad; bi = AD.index
UP, ON = np.array([0, 1.0, 0]), np.array([0, 0, 1.0])
DK = np.array([.200, .150, .120]); PANT = DK * 1.05; RD = np.array([.360, .170, .130]); RK = np.array([.460, .420, .370]); ROPE = np.array([.780, .700, .520]); WR = np.array([.720, .660, .540])
ST = np.array([.160, .120, .100]); BEJ = np.array([.860, .840, .780]); PEL = np.array([.340, .260, .200]); MT = np.array([.56, .57, .60])
boya = lambda v, f, c, cu=.9, le=.03, ol=.16, yum=8, e0=.0016: TK.boya(v, f, c, cukur=cu, leke=le, olcek=ol, yum=yum, e0=e0)[:, :3]
kalca = j["Hips"][1]; uc = j["UpperChest"][1]; ny = j["Neck"][1]; zn = j["Neck"][2]; diz = j["LeftLowerLeg"][1]; ay = j["LeftFoot"][1]; gy = j["Chest"][1]
HED = {}
XS, WS = (.094 if er else .088) * o, .054 * o                                                         # zırh askısı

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


# ================================================================ 1) koyu kahve boğazlı uzun kollu üst (kol kırışığı kumaş benzetiminden; kol ağzı önkol sargısının altında)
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
t, d = T.kol_t(v, "Right"); pin = np.maximum(pin, np.where((v[:, 0] < -.1) & (d < .12), ss(.18, .28, t), 0))          # sağ kol baştan sona sargılı: yen kırışmaz (kırışık sargının arasından taşıyordu)
w = T.sim("ic", v, f, rest, pin, [], kare=34, egil=.7, ger=22, mes=.003); dd, _, _ = T.Y.isaretli(w, 8); print("üst benzetim: en derin mm", (dd.min() * 1000).round(1), "5 mm'den derin köşe", int((dd < -.005).sum())); v = K.duzle(w, f, 6)
Wi = omuz_agirligi(K.agirlik(v, f, T.Y, T.W, 10), v, XS + WS / 2); iv, iW, Yi_f = v.copy(), Wi, f.copy(); Yi = K.Yuzey(v, f)
V2, F2, src, ast = K.kenarla(v, f, .0030, .010, adim=3); tek("ic", V2, F2, np.where((ast > .6)[:, None], DK * .6, boya(v, f, DK, .8, .02, yum=10)[src]), Wi[src]); HED["ic"] = 4200
L = [l for l in K.donguler(f) if v[l][:, 1].mean() > ny]
if L:
    P = Y.yumusat(Y.yeniden(v[max(L, key=len)], 56, True), 2, True); N = nrm((P - P.mean(0)) * [1, .15, 1])
    vv, ff, _ = Y.supur(P, N, np.tile(-UP, (56, 1)), Y.yuvar(.0055, .016 * o, .0024) - [.0022, .002], True); tek("ic_bogaz", vv, ff, DK * 1.10, kopya(vv, iv, iW)); HED["ic_bogaz"] = 400


# ================================================================ 2) beyaz-bej sargılar: SAĞ kol omuz altından bileğe (Iwa'nın tek kol geleneği), SOL önkol dirsekten bileğe
Ykol = K.Yuzey(T.v, T.f[(T.kolW[T.f] > .6).all(1)])
kwi = T.Y.al(T.kolW, *T.Y.isaretli(iv, 8)[1:]); Yik = K.Yuzey(iv, Yi_f[(kwi[Yi_f] > .55).all(1)])            # yalnız kol yeni: omuz dibindeki sargı ışını gövdeye kaçmasın
for sd, y_ in Y.YON.items():
    a, b, c = j[sd + "UpperArm"], j[sd + "LowerArm"], j[sd + "Hand"]; t0 = .30 if sd == "Right" else 1.08; n_ = int(round((2.02 - t0) / .072))
    for i in range(n_):
        s_ = 2.02 - (i + .5) * (2.02 - t0) / n_; e1 = (.14, -.11)[i % 2]; ust = s_ < 1
        mer = a + (b - a) * s_ if ust else b + (c - b) * (s_ - 1); ef = nrm(((b - a) if ust else (c - b))[None])[0]; rr = (.0240 if ust else .0190) * o
        sb_ = abs(s_ - bilek) < .045; vv, ff, _, _, _ = Y.halka(T, Ykol if s_ > bilek + .01 else (Yik if s_ < .60 else Yi), mer, ef, rr, .0024, yuk=.0016 + .00030 * i + .0030 * sb_ + .0040 * (s_ > bilek + .01), na=26, egim=(e1, .04), ic=.003)
        tek("kol_sargi", vv, ff, boya(vv, ff, WR * (1.0 - .06 * (i % 3)), .5, .03, yum=2), kopya(vv, np.r_[iv, T.v], np.r_[iW, T.W]))
HED["kol_sargi"] = 260

# ================================================================ 3) bol koyu kahve pantolon + baldırda bej sargı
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

# ================================================================ 4) KIZIL-KAHVE ZIRH: kaya katmanı gibi dört kalın lam (üstteki omuz askılı), alt kenarları yontuk dalgalı, her lamın altında koyu kordon
hw = T.W[:, bi("Head")] < .25; fb = T.f[hw[T.f].all(1)]; gv, gf, gk, gW = K.ayikla(T.v, fb, T.kolW[:, None], T.W.astype(float)); sec = [k for k, x in enumerate(AD) if x.startswith("J_Sec")]
gW = gW.copy(); gW[:, bi("UpperChest")] += gW[:, sec].sum(1); gW[:, sec] = 0; Yg = K.Yuzey(gv, gf); gk = gk[:, 0]
y_bot = kalca - .015 * o; lh = .072 * o; y_l = y_bot + 3 * lh
yontuk = lambda p, i: (.0045 * np.sin(np.arctan2(p[:, 0], p[:, 2] - zn) * 9 + 2.0 * i) + .0015 * np.sin(np.arctan2(p[:, 0], p[:, 2] - zn) * 15 + 1.3 * i)) * o
on_ = lambda A: ss(-.5, .5, np.cos(A))
pay = lambda y, A: (.0165 + (.003 + .006 * on_(A)) * ss(uc, y_l + .06, y) - .0060 * np.sin(A) ** 2 * ss(uc - .16, uc - .06, y)) * o
B = T.govde_boru(y_l - .05, uc + .02, pay, sark=.05)
m_ = (np.abs(np.abs(T.v[:, 0]) - XS) < WS / 2 + .012) & (T.kolW < .3) & (T.kafaW < .3); cap = T.v[m_, 1].max() + .030 * o
def alan_y(p):
    d, fi, w = Yg.isaretli(p, 8); a_ = Yg.al(gk, fi, w); ofs = (.0165 - .0035 * ss(uc - .01, uc + .05 * o, p[:, 1])) * o
    return np.maximum(Y.smin(d - ofs * (1 - .05 * a_), T.boru_uzak(p, B), .012), p[:, 1] - cap)
v0, f0 = K.sdf_ag(alan_y, [-.34, y_l - .05, -.27], [.34, cap + .03, .31], h=.0090, yum=1.6, duz=6); v0, f0 = K.en_buyuk(v0, f0); Y0 = K.Yuzey(v0, f0)
yt_on, yt_ar = uc + .026 * o, uc + .046 * o
def ust_kenar(p):
    ax = np.abs(p[:, 0]); yt = yt_ar + (yt_on - yt_ar) * ss(-.03, .03, p[:, 2] - zn) - .020 * o * np.exp(-(ax / (.040 * o)) ** 2) * ss(-.03, .03, p[:, 2] - zn); yt = yt - 1.4 * np.maximum(ax - (XS + WS / 2 - .004 * o), 0)
    return smax(yt - p[:, 1], WS / 2 - np.abs(ax - XS), .011)
v, f = K.kes(v0, f0, ust_kenar(v0)); v, f = K.kes(v, f, v[:, 1] - (y_l + yontuk(v, 0))); v, f = K.kes(v, f, kol_oyuk(v, -.010 * o, .088 * o)); v, f = K.en_buyuk(v, f)
kol_l = [l for l in K.donguler(f) if np.abs(v[l][:, 0]).mean() > .09 and v[l][:, 1].mean() > y_l + .05]; kolt = float(min(v[l][:, 1].min() for l in kol_l)) if kol_l else uc - .06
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
def duzlet(v, f, Ykay, y0_, y1_):
    """sert levha: önde ve arkada yüzeyi dikey yönde düzleştir (vücudun kas çizgisini izlemesin)"""
    for zy in (1, -1):
        gx = np.linspace(-.20, .20, 81); gyy = np.linspace(y0_, y1_, 90); GX, GY = np.meshgrid(gx, gyy, indexing="ij"); O = np.c_[GX.ravel(), GY.ravel(), np.full(GX.size, zy * .6)]
        t_ = Ykay.isin(O, np.tile([0, 0, -zy * 1.0], (len(O), 1)), 1.2)[0].reshape(GX.shape); ok = np.isfinite(t_); Zg = np.where(ok, zy * .6 - zy * t_, 0.0)
        wgt = gf2(ok.astype(float), (1.0, 4.0)); Zs = gf2(np.where(ok, Zg, 0), (1.0, 4.0)) / np.maximum(wgt, 1e-6); D = np.where(ok & (wgt > .5), Zs - Zg, 0.0)
        nz = K.normaller(v, f)[:, 2] * zy; k = nz > .35; dz = RGI((gx, gyy), D, bounds_error=False, fill_value=0)(v[k][:, :2]); v[k, 2] += np.clip(dz * zy, 0, .012) * zy * ss(.35, .65, nz[k])
    return K.duzle(v, f, 1)
v = duzlet(v, f, Y0, y_l - .02, cap + .01)
n = K.normaller(v, f); hh = np.clip((v[:, 1] - y_l) / (kolt - y_l), 0, 1); v = K.duzle(v + n * ((.0040 * (1 - hh) ** 2 * ss(kolt + .02, kolt - .02, v[:, 1])) * o)[:, None], f, 1)   # lamın altı kabarık (kaya katmanı)
LMv, LMf, LMW = [v.copy()], [f.copy()], [al0(v)]; Wv = LMW[0]; zv, zf, zW = v.copy(), f.copy(), Wv; Yv = K.Yuzey(v, f)
def lam_boya(v, f, i): return boya(v, f, RD * (1 - .04 * i), .9, .06, ol=.10, yum=5) * (1 - .05 * np.sin(np.arctan2(v[:, 0], v[:, 2] - zn) * 7 + i))[:, None]
V2, F2, src, ast = K.kenarla(v, f, .0090, .026, adim=3); tek("zirh", V2, F2, np.where((ast > .6)[:, None], RD * .55, lam_boya(v, f, 0)[src]), Wv[src]); HED["zirh"] = 5200
kenar_biye(zv, zf, Yv, zW, RD * .40, .0070, .0100, "kordon", lambda P: P[:, 1].mean() < kolt - .03); kenar_biye(zv, zf, Yv, zW, RD * .55, .0060, .0080, "zirh_kenar", lambda P: P[:, 1].mean() >= kolt - .03)
for i in range(1, 4):                                                                                       # alttaki üç lam: her biri biraz daha dışta, üst kenarı üsttekinin altına girer
    ytop = y_l - lh * (i - 1) + .014 * o; ybot = y_l - lh * i; ofs_i = (.0170 + .0042 * i) * o
    Bl = T.govde_boru(ybot - .04, ytop + .03, lambda y, A, q_=ofs_i: q_ + .002 * o, sark=.02)
    Bo = T.govde_boru(ybot - .04, ytop + .03, lambda y, A, q_=ofs_i: q_ + .012 * o, sark=.02)                     # dış tüp: lam kol hizasında kolu sarmasın
    def alan_l(p, q_=ofs_i, B_=Bl, Bo_=Bo): d, fi, w = Yg.isaretli(p, 8); return np.maximum(Y.smin(d - q_, T.boru_uzak(p, B_), .010), T.boru_uzak(p, Bo_))
    v, f = K.sdf_ag(alan_l, [-.34, ybot - .04, -.27], [.34, ytop + .03, .31], h=.0080, yum=1.4, duz=5); v, f = K.en_buyuk(v, f); Ytam = K.Yuzey(v, f); v, f = K.kes(v, f, ytop - v[:, 1]); v, f = K.kes(v, f, v[:, 1] - (ybot + yontuk(v, i))); v, f = K.en_buyuk(v, f); v = K.kenar_duz(v, f, sig=.008)
    v = duzlet(v, f, Ytam, ybot - .02, ytop + .01)                                                    # kesilmemiş yüzeyden (açık kenardan geçen ışın arka iç yüzeyi buluyordu)
    n = K.normaller(v, f); hh = np.clip((v[:, 1] - ybot) / (ytop - ybot), 0, 1); v = K.duzle(v + n * ((.0040 * (1 - hh) ** 2) * o)[:, None], f, 1)
    W = halka_agirligi(v, K.agirlik(v, f, Yg, gW, 12), kolt); Yl = K.Yuzey(v, f)
    V2, F2, src, ast = K.kenarla(v, f, .0060, .018, adim=3); tek("lam", V2, F2, np.where((ast > .6)[:, None], RD * .55, lam_boya(v, f, i)[src]), W[src]); HED["lam"] = 1900
    kenar_biye(v, f, Yl, W, RD * .40, .0068, .0095, "kordon", lambda P, yt=ytop, yb=ybot: P[:, 1].mean() < (yt + yb) / 2)
    LMv.append(v); LMf.append(f); LMW.append(W)
HED["kordon"] = 700; HED["zirh_kenar"] = 500
ofs_ = np.cumsum([0] + [len(x) for x in LMv[:-1]]); LMf = np.concatenate([f_ + o_ for f_, o_ in zip(LMf, ofs_)]); LMv, LMW = np.concatenate(LMv), np.concatenate(LMW); Ylm = K.Yuzey(LMv, LMf)

# ================================================================ 5) iki omuzda kaba kalın taş-kahve blok (kenarı yontuk, üst yüz pürüzlü)
fb2 = T.f[(T.kafaW[T.f] < .3).all(1)]; Yust = yuzey((T.v, fb2), (zv, zf))
def blok(sd, iri=0, ek=None):
    """iri=0: normal blok; iri=1/2: Teisatsu'nun sol omzundaki iki kat kaya levhası (alt / üst kat)"""
    y_ = Y.YON[sd]; S = j[sd + "UpperArm"]; sx = abs(S[0]); NU, NV = 20, 16; Ysu = Yust if ek is None else yuzey((T.v, fb2), (zv, zf), ek)
    x0 = NO[1, 0] + (.040 if iri < 2 else .060) * o; x1 = sx + (.070, .100, .086)[iri] * o
    u = np.linspace(0, 1, NU); xs = x0 + (x1 - x0) * u; qv = np.linspace(-1, 1, NV); hw_ = ((.100 + .020 * u), (.112 + .030 * u), (.098 + .022 * u))[iri] * o
    rr_ = np.random.default_rng(7 + iri + 3 * (y_ > 0)); kz = g1(rr_.normal(0, 1, NU), 1.2) * .006 * o; hw_ = hw_ + kz                                                   # yontuk kenar
    zc = S[2] + .004 * o; X = y_ * np.repeat(xs[:, None], NV, 1); Z = zc + qv[None] * hw_[:, None]; O = np.stack([X, np.full_like(X, ny + .30), Z], 2).reshape(-1, 3)
    t = Ysu.isin(O, np.tile(-UP, (len(O), 1)), .9)[0]; H = np.where(np.isfinite(t), ny + .30 - t, -9.0).reshape(NU, NV)
    clr = (.0110 if iri < 2 else .0040) * o; ish = int(np.argmin(np.abs(xs - sx))); hin, hsh = H[0, NV // 2], H[ish, NV // 2]; sl = (hsh - hin) / max(sx - x0, .01)
    SL = hin + sl * (xs - x0) - (.45, .70, .55)[iri] * np.maximum(xs - sx, 0)
    cq = (.012, .020, .016)[iri] * o; hc = np.maximum(SL + clr, (H + clr + cq * qv[None] ** 2).max(1)); hc = np.maximum(g1(hc, 1.2, mode="nearest"), hc)
    pur = (.0030 * np.sin(u[:, None] * 7 + qv[None] * 3) + .0020 * np.sin(u[:, None] * 17 - qv[None] * 5 + 1)) * o                                                         # pürüzlü üst yüz
    Bt = hc[:, None] - cq * qv[None] ** 2; Bg = np.stack([X, Bt, Z], 2); nB = np.cross(np.gradient(Bg, axis=0), np.gradient(Bg, axis=1)); nB = nB / np.linalg.norm(nB, axis=2, keepdims=True); nB = np.where(((nB * np.array([y_ * .6, 1.0, 0])).sum(2, keepdims=True) < 0), -nB, nB)
    KAL = (.026, .028, .022)[iri] * o; G = Bg + nB * (KAL + pur[..., None])
    if (np.cross(np.gradient(G, axis=0), np.gradient(G, axis=1))[..., 1]).mean() < 0: G, Bg, nB = G[:, ::-1], Bg[:, ::-1], nB[:, ::-1]
    vg, fg = Y.levha(G, KAL, .35)
    wu = ss(.45, 1.0, np.repeat(u[:, None], NV, 1))[..., None]; Wy = kopya(Bg.reshape(-1, 3), zv, zW); Wy[:, bi("UpperChest")] += Wy[:, bi("Neck")] + Wy[:, bi("Head")]; Wy[:, [bi("Neck"), bi("Head")]] = 0
    Wy = g1(g1(Wy.reshape(NU, NV, -1), 2.0, axis=0, mode="nearest"), 1.5, axis=1, mode="nearest"); Wy = Wy / Wy.sum(2, keepdims=True)
    We_ = np.zeros_like(Wy); We_[..., bi(sd + "Shoulder")] = .80; We_[..., bi(sd + "UpperArm")] = .20; gW_ = Wy * (1 - wu) + We_ * wu
    Wl = kopya(vg, np.r_[Bg.reshape(-1, 3), G.reshape(-1, 3)], np.r_[gW_.reshape(-1, gW_.shape[2]), gW_.reshape(-1, gW_.shape[2])])
    _, ii = cKDTree(np.r_[Bg.reshape(-1, 3), G.reshape(-1, 3)]).query(vg); ii = ii % (NU * NV); iu, iv_ = ii // NV, ii % NV; ken = (iu >= NU - 2) | (iv_ <= 1) | (iv_ >= NV - 2) | (iu == 0)
    col = boya(vg, fg, RK * (.90 if iri else 1.0), .9, .08, ol=.08, yum=3) * (1 - .06 * np.sin(vg[:, 0] * 90 + vg[:, 2] * 70))[:, None]; col = np.where(ken[:, None], col * .72, col)
    tek("blok", vg, fg, col, Wl); HED["blok"] = 1400
    return vg, fg, Wl
BLv, BLf, BLW = [], [], []
for sd in Y.YON: a_, b_, c_ = blok(sd); BLv.append(a_); BLf.append(b_ + sum(len(x) for x in BLv[:-1])); BLW.append(c_)
BLv0, BLf0, BLW0 = list(BLv), list(BLf), list(BLW)

# ================================================================ 6) iki turlu ip kuşak (önde düğüm + sarkan iki uç), önde iki ağır kalça levhası, solda kese, sağ arkada su kabağı
def halat(P, N, r, renk, W, ad, kapali=False, adim=None):
    """burgulu ip: fitil + iki kollu burgu kabartması ve gölgesi"""
    vv, ff = At.fitil(P, N, r, k=10, kapali=kapali)[:2]; sL = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; i = cKDTree(P).query(vv)[1]
    Tg = nrm(np.roll(P, -1, 0) - np.roll(P, 1, 0)) if kapali else nrm(np.gradient(P, axis=0)); Nn = nrm(N - Tg * (N * Tg).sum(1)[:, None]); Bn = np.cross(Tg, Nn)
    d = vv - P[i]; ang = np.arctan2((d * Bn[i]).sum(1), (d * Nn[i]).sum(1)); ph = 2 * ang + 2 * np.pi * sL[i] / ((adim or 3.0 * r)); vv = vv + nrm(d) * (r * .16 * np.cos(ph))[:, None]
    tek(ad, vv, ff, renk[None] * (.88 + .12 * np.cos(ph))[:, None], W(vv))
Wbel = lambda vv: kopya(vv, np.r_[LMv, pv], np.r_[LMW, pW])
yk_ = y_bot + .032 * o; zk = float(np.median(LMv[np.abs(LMv[:, 1] - yk_) < .015][:, 2])); RI = .0105 * o
for r_ in range(2):
    _, _, _, Pk, dk = Y.halka(T, Ylm, np.array([0, yk_ + r_ * .021 * o, zk]), UP, .010, .002, na=96, ic=.002); halat(Pk + dk * (RI + .0015), dk, RI, ROPE * (1 - .05 * r_), Wbel, "ip", True)
HED["ip"] = 1500
q, nq = At.at(Ylm, np.array([[0, yk_ + .010 * o, .5]]), ON, .5); Zt = disa(nq[0], ON)[0]; Xt = nrm(np.cross(UP, Zt)[None])[0]; Yt_ = np.cross(Zt, Xt); kn0 = q[0] + Zt * (2 * RI + .004 * o)
Wd = Wbel(q[:1]); vv, ff = torna(kn0 - Zt * .010 * o, Zt, np.linspace(0, .024 * o, 10), np.array([.0005, .010, .015, .017, .018, .017, .015, .011, .006, .0005]) * o, 14); tek("ip", vv, ff, boya(vv, ff, ROPE * .92, .7, .05, yum=2), np.repeat(Wd, len(vv), 0))
for sg in (1, -1):
    Pq = np.array([kn0 + Xt * sg * (.004 + .012 * t_ ** 1.2) * o - UP * (.008 + .130 * t_) * o + Zt * (.004 + .010 * t_) * o for t_ in np.linspace(0, 1, 12)])
    halat(Pq, np.tile(Zt, (12, 1)), .0090 * o, ROPE, lambda vv: np.repeat(Wd, len(vv), 0), "ipuc")
HED["ipuc"] = 300
for sg in (1, -1):                                                                                          # ağır kalça levhaları: kuşağın altından sarkar, üstü kalçayla, altı uylukla döner
    xs = sg * np.linspace(.018, .112, 12) * o; ys = np.linspace(yk_ - .006 * o, yk_ - .165 * o, 16); X_, Y_ = np.meshgrid(xs, ys, indexing="ij"); O = np.c_[X_.ravel(), Y_.ravel(), np.full(X_.size, .6)]
    t_ = Yp.isin(O, np.tile([0, 0, -1.0], (len(O), 1)), 1.2)[0]; t_ = np.where(np.isfinite(t_), t_, np.nanmedian(np.where(np.isfinite(t_), t_, np.nan))); Q = (O + np.array([0, 0, -1.0]) * t_[:, None]).reshape(len(xs), len(ys), 3)
    Zf = Q[..., 2].copy()
    for jj in range(1, len(ys)): Zf[:, jj] = np.maximum(Zf[:, jj], Zf[:, jj - 1])
    Zf = np.maximum(Zf, g1(Zf, 2.0, axis=0, mode="nearest")); Q[..., 2] = Zf + .0120 * o + .0050 * o * np.linspace(0, 1, len(ys))[None]
    if (np.cross(np.gradient(Q, axis=0), np.gradient(Q, axis=1))[..., 2]).mean() < 0: Q = Q[:, ::-1]
    vg, fg = Y.levha(Q, .0090, .45); bb = (.55 * ss(yk_ - .02 * o, yk_ - .165 * o, vg[:, 1]))[:, None]; Wh0 = np.zeros((len(vg), T.W.shape[1])); Wh0[:, bi("Hips")] = 1; Wk = Wh0 * (1 - bb) + kopya(vg, pv, pW) * bb
    tek("kalca_levha", vg, fg, boya(vg, fg, RD * .82, .9, .06, ol=.10, yum=4), Wk / Wk.sum(1, keepdims=True))
    vv, ff, _ = Y.supur(Q[:, -1], np.tile(ON, (len(xs), 1)), np.tile(UP, (len(xs), 1)), Y.yuvar(.0110, .0090 * o, .0040) - [.0045, .0045 * o]); bb = (.55 * np.ones(len(vv)))[:, None]; Wc = np.zeros((len(vv), T.W.shape[1])); Wc[:, bi("Hips")] = 1
    tek("kordon", vv, ff, RD * .40, (Wc * (1 - bb) + kopya(vv, pv, pW) * bb) / (1.0))
HED["kalca_levha"] = 600
q, nq = At.at(Ylm, np.array([[.150 * o, yk_ + .006 * o, .3]]), nrm(np.array([[.6, 0, 1.0]]))[0], .5); Zt = disa(nq[0], nrm(np.array([[.6, 0, 1.0]]))[0])[0]; Xt = nrm(np.cross(UP, Zt)[None])[0]; Yt_ = np.cross(Zt, Xt)
Wes = Wbel(q[:1]); vv, ff = Y.kutu(q[0] + Zt * (.016 * o + RI), Xt, Yt_, Zt, .030 * o, .026 * o, .013 * o, .006); tek("esya", vv, ff, boya(vv, ff, RD * .70, .6, .03, yum=3), np.repeat(Wes, len(vv), 0))
vv, ff = Y.kutu(q[0] + Zt * (.0295 * o + RI) + Yt_ * .014 * o, Xt, Yt_, Zt, .031 * o, .013 * o, .0030, .0020); tek("esya", vv, ff, boya(vv, ff, RD * .60, .6, .02, yum=3), np.repeat(Wes, len(vv), 0)); HED["esya"] = 400
qk, nk_ = At.at(Ylm, np.array([[-.110 * o, yk_, -.5]]), nrm(np.array([[-.5, 0, -1.0]]))[0], .5); nkf = disa(nk_[0], nrm(np.array([[-.5, 0, -1.0]]))[0])[0]; HK = .085 * o; R1 = .026 * o; sk = np.linspace(0, 1, 40)
rk = np.maximum(R1 * np.sqrt(np.clip(1 - ((sk - .30) / .30) ** 2, 0, 1)), .66 * R1 * np.sqrt(np.clip(1 - ((sk - .74) / .17) ** 2, 0, 1))); rk = np.where((sk > .86) & (sk < .99), np.maximum(rk, .24 * R1), rk); rk[0] = rk[-1] = .0004
axk = nrm(np.array([[.05, 1.0, -.10]]))[0]; ck = qk[0] + nkf * (R1 + .010 * o) - axk * HK * .95; Wkb = kopya(qk[:1], pv, pW)
vv, ff = torna(ck, axk, sk * HK, rk, 22); tek("kabak", vv, ff, boya(vv, ff, np.array([.62, .36, .16]), .6, .04, yum=3), np.repeat(Wkb, len(vv), 0)); HED["kabak"] = 500
vv, ff = At.fitil(np.stack([qk[0] + nkf * (RI * 1.6) + UP * .004 * o, ck + axk * HK * .92 + nkf * .002]), np.tile(nkf, (2, 1)), .0026 * o)[:2]; tek("kabak", vv, ff, ROPE * .8, np.repeat(Wkb, len(vv), 0))

def say_yaz(ad):
    ag = {}
    for p in T.parca:
        if not np.isfinite(p["v"]).all(): print("SONLU DEĞİL", p["ad"], int((~np.isfinite(p["v"])).any(1).sum()))
        ag[p["ad"]] = ag.get(p["ad"], 0) + len(p["f"])
    print(ad, "üçgen", sum(ag.values()), sorted(ag.items(), key=lambda q: -q[1])[:20]); T.sade(HED)
    os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); T.yaz(ad + "_" + g, "ozgun"); print("YAZILDI", ad, g)
TEMEL0 = list(T.parca)
if os.environ.get("DBG"):
    for p_ in T.parca:
        r_ = np.linalg.norm((p_["v"] - [0, 0, zn])[:, [0, 2]], axis=1); print("DBG", p_["ad"], len(p_["v"]), "y %.3f-%.3f" % (p_["v"][:, 1].min(), p_["v"][:, 1].max()), "r max %.3f" % r_.max())
    sys.exit()
say_yaz("set_anbu_iwa")

# ---- Çeşit 2 (Teisatsu): sol omuzda iki kat iri kaya levhası (kola taşar), sağ uylukta bej bant + çanta
sol_blok = [p_ for p_ in TEMEL0 if p_["ad"] == "blok" and p_["v"][:, 0].mean() > 0]
T.parca = [p_ for p_ in TEMEL0 if not any(p_ is q_ for q_ in sol_blok)]
av, af, aW = blok("Left", 1); blok("Left", 2, (av, af))
a, b = j["RightUpperLeg"], j["RightLowerLeg"]; e = nrm((b - a)[None])[0]
for s_ in (.42, .53):
    vv, ff, _, _, _ = Y.halka(T, Yp, a + (b - a) * s_, e, .020 * o, .0036, yuk=.0040, na=48, yum=2.0, ic=.002); tek("bant", vv, ff, boya(vv, ff, BEJ * .92, .5, .02, yum=2), kopya(vv, pv, pW))
mer = a + (b - a) * .48; q, nq = At.at(Yp, (mer + np.array([-.3, 0, -.01 * o]))[None], np.array([-1.0, 0, 0]), .02); Zt = nrm((nq[0] * [1, 0, 1])[None])[0]; Yt_ = nrm((-e - Zt * (-e @ Zt))[None])[0]; Xt = np.cross(Yt_, Zt)
Wes = kopya(q[:1], pv, pW); vv, ff = Y.kutu(q[0] + Zt * .016 * o, Xt, Yt_, Zt, .032 * o, .046 * o, .014 * o, .006); tek("esya", vv, ff, boya(vv, ff, DK * 1.3, .6, .02, yum=3), np.repeat(Wes, len(vv), 0))
vv, ff = Y.kutu(q[0] + Zt * .0305 * o + Yt_ * .024 * o, Xt, Yt_, Zt, .033 * o, .020 * o, .0030, .0020); tek("esya", vv, ff, boya(vv, ff, DK * 1.1, .6, .02, yum=3), np.repeat(Wes, len(vv), 0))
say_yaz("set_anbu_iwa_2")

# ---- Çeşit 3 (Taichō): omuz bloklarının altından diz altına inen toprak-kahve yolculuk pelerini, sırtta indirilmiş kapüşon torbası (su kabağı pelerinin altında kalır: çıkar)
T.parca = [p_ for p_ in TEMEL0 if p_["ad"] != "kabak"]
hwp = (T.kolW < .2) & (T.kafaW < .3); fbp = T.f[hwp[T.f].all(1)]
iv_, if_, _, _, _ = Y.halka(T, Ylm, np.array([0, yk_ + .010 * o, zk]), UP, .050 * o, 2 * RI + .002, na=96, ic=.002)                     # ip kuşağın kabı (yalnız engel)
Ysrt = yuzey((T.v, fbp), (LMv, LMf), (pv, pf), (iv_, if_))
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
def pelerin(Amax_d, rside, hem, NY, kal, renk, ad_, acil=.0, ara=.0100, y_ust=None):
    from scipy.ndimage import maximum_filter1d as mx1
    Amax = np.radians(Amax_d); NA = 41; A = np.linspace(-Amax, Amax, NA); dA = np.stack([np.sin(A), 0 * A, -np.cos(A)], 1)
    rtop = (zc0 - zyb - .004) + (rside - (zc0 - zyb - .004)) * ss(0, 1, np.abs(A) / Amax) ** .8
    Pt = np.c_[dA[:, 0] * rtop, np.full(NA, ny), zc0 + dA[:, 2] * rtop]; qt, _ = At.at(Ysrt, Pt, UP, .30)
    y0k = ny + .004 * o if y_ust is None else y_ust; qt[:, 1] = np.maximum(qt[:, 1], y0k - .080 * o * ss(.40, 1.0, np.abs(A) / Amax)) + .004
    qt[:, 1] = g1(mx1(qt[:, 1], 5, mode="nearest"), 1.5, mode="nearest")
    hm = hem(A / Amax); u = np.linspace(0, 1, NY); RR = np.zeros((NY, NA)); YY = qt[:, 1][None] + (hm - qt[:, 1])[None] * u[:, None]
    for i in range(NY):
        mer = np.c_[np.zeros(NA), YY[i], np.full(NA, zc0)]; qo, _ = At.at(Ysrt, mer, dA, .50); RR[i] = ((qo - mer) * dA).sum(1)
    r0 = ((qt - np.c_[np.zeros(NA), qt[:, 1], np.full(NA, zc0)]) * dA).sum(1); dd_ = (YY[0][None] - YY)
    RH = np.stack([gergin(dd_[:, k], np.maximum(RR[:, k], 0), r0[k]) for k in range(NA)], 1); RS = g1(RH, 1.4, axis=1, mode="nearest")
    RR = np.maximum(RS, RH - .004 * o) + ara * o + acil * o * u[:, None] ** 1.6
    kv = ss(.10, 1.0, u)[:, None] ** 1.3 * (.0080 * np.sin(A * 6.5 + .5 + .6 * u[:, None]) + .0040 * np.sin(A * 11 + 1.7 - .8 * u[:, None]) + .0015 * np.sin(A * 17 + .2)) * o * min(1, (YY[0, 0] - hm.mean()) / (.5 * o))
    RR = g1(g1(RR + kv, 1.0, axis=0, mode="nearest"), .8, axis=1, mode="nearest"); G = np.stack([dA[None, :, 0] * RR, YY, zc0 + dA[None, :, 2] * RR], 2); G[0] = qt + np.c_[dA[:, 0], np.zeros(NA), dA[:, 2]] * .003 + UP * .004
    G[1] = (G[0] * .35 + G[2] * .65); vg, fg = Y.levha(G, kal, .5); Wg = pel_agirlik(vg)
    tek(ad_, vg, fg, boya(vg, fg, renk, .75, .04, yum=6), Wg)
    tg = lambda k: np.tile(nrm(np.array([[np.cos(A[k]), 0, np.sin(A[k])]])), (NY, 1))
    for P, N, B_ in ((G[-1], dA, np.tile(UP, (NA, 1))), (G[:, 0], np.tile(dA[0], (NY, 1)), tg(0)), (G[:, -1], np.tile(dA[-1], (NY, 1)), tg(-1))):
        vv, ff, _ = Y.supur(P, N, B_, Y.yuvar(.0050, .0120 * o, .0022) - [.0018, .0060 * o]); tek("pelerin_kenar", vv, ff, renk * .72, pel_agirlik(vv))
    P0 = Y.yumusat(G[0] + (G[1] - G[0]) * .15, 1.5); T0 = nrm(np.gradient(P0, axis=0)); N0 = nrm(np.cross(np.gradient(G, axis=0)[0], np.gradient(G, axis=1)[0])); N0 = np.where(((N0 * dA).sum(1) < 0)[:, None], -N0, N0)
    vv, ff, _ = Y.supur(P0, N0, nrm(np.cross(N0, T0)), Y.yuvar(.0090, .0150 * o, .0040) - [.0030, .0075 * o]); tek("pelerin_kenar", vv, ff, renk * .90, pel_agirlik(vv))
    return G, A, dA, RR, YY, vg, fg
def torba(Ap, RRp, YYp):
    NAh, NUh = 28, 20; uh = np.linspace(0, 1, NUh); Gh = np.zeros((NUh, NAh, 3)); boy = .30 * (len(YYp) - 1) * (.5 * o) / max(YYp[0, 0] - YYp[-1, 0], .1)
    for i, u_ in enumerate(uh):
        aw = np.radians(40) * (1 - .78 * u_ ** 1.6); ah = np.linspace(-aw, aw, NAh); row = .03 * (len(YYp) - 1) + u_ * boy; r0_, r1_ = int(row), min(int(row) + 1, len(YYp) - 1); fr = row - r0_
        Rr = np.interp(ah, Ap, RRp[r0_]) * (1 - fr) + np.interp(ah, Ap, RRp[r1_]) * fr; Yr = np.interp(ah, Ap, YYp[r0_]) * (1 - fr) + np.interp(ah, Ap, YYp[r1_]) * fr
        bul = (.0045 + .022 * np.sin(np.pi * min(1, u_ * 1.1)) ** .8 * (1 - (ah / max(aw, 1e-3)) ** 2) ** .6) * o
        Gh[i] = np.stack([np.sin(ah) * (Rr + .0036 + bul), Yr, zc0 - np.cos(ah) * (Rr + .0036 + bul)], 1)
    Gh = g1(Gh, .8, axis=0, mode="nearest"); vh, fh = Y.levha(Gh, .0032, .6); tek("kapuson", vh, fh, boya(vh, fh, PEL * 1.05, .8, .04, yum=4), pel_agirlik(vh)); HED["kapuson"] = 900
Gp, Ap, dAp, RRp, YYp, _, _ = pelerin(72, .155 * o, lambda a: diz - .040 * o + .040 * o * a ** 2, 56, .0038, PEL, "pelerin", acil=.036, ara=.0050, y_ust=ny - .012 * o); HED["pelerin"] = 3800
torba(Ap, RRp, YYp)
say_yaz("set_anbu_iwa_3")
print("BITTI set_anbu_iwa", g)
