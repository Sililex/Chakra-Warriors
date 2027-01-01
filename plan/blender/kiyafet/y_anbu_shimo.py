"""set_anbu_shimo (+ _2 Teisatsu, _3 Taichō): Shimo ANBU takımı, EN BAŞTAN (2026-12-27). Animede Shimo ANBU'su gösterilmedi: kaynak oyundaki eski elle model
(set_el_az.gd _shimo / _var_shimo, eski görüntü _tmp/kiyafet_bl/gor/shimo_eski.jpg) + Shimo kaynağı (refs/kiyafet/shimo: Fuki'nin atkısı, Shimo ninjasının kalın kışlık
dolgulu giysisi, kar ülkesi). Tasarım eski modeldeki gibi: koyu gri-mavi boğazlı uzun kollu üst (bileğe iner) ve bol pantolon, baldırda gri-mavi sargı; kısa açık gri göğüs
levhası; belde iki katlı siyah kuşak; KÜRK: boynu ve omuzları saran iki halkalı kalın beyaz kürk yaka + bilekte kürk manşetler, kürk tek tek sivri tutamlardan (geometri,
kart yok). Eldiven eski dosyadan.
Çeşit 1: dize inen gri-mavi dolgulu kaban (yatay dikişler gerçek kabartma; kumaş zinciri "pelerin") + sağ önde kese. Çeşit 2 (Teisatsu, buz izcisi): kabansız; iki omuzda
kürk saçaklı üç katlı levha + belin arkasında parşömen. Çeşit 3 (Taichō): baldıra inen uzun dolgulu kaban + omuzlarda kürk levhalar (kabanın üstünde) + sol önde kese.
python y_anbu_shimo.py <m|f>  → ozgun/set_anbu_shimo_<g>.bin, _2, _3   sonra oz_bitir.py + ayak_bak.py"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, kit as K, yeni as Y, takim as TK
from kit import ss, nrm
from atolye import At
from scipy.ndimage import gaussian_filter1d as g1, gaussian_filter as gf2
from scipy.interpolate import RegularGridInterpolator as RGI
from scipy.spatial import cKDTree
g = sys.argv[1] if len(sys.argv) > 1 else "m"; T = Y.Terzi("anbu_shimo", g); o = T.o; j = T.j; er = g == "m"; AD = T.P.ad; bi = AD.index
UP, ON = np.array([0, 1.0, 0]), np.array([0, 0, 1.0])
DK = np.array([.180, .210, .260]); PANT = DK * 1.03; CB = np.array([.420, .500, .580]); PL = np.array([.550, .600, .660]); FUR = np.array([.900, .900, .880]); PFUR = np.array([.820, .840, .860])
KUS = np.array([.100, .110, .130]); KES = np.array([.620, .560, .460]); SW = CB * .78; WR = SW; MT = np.array([.56, .57, .60]); KAG = np.array([.860, .800, .660])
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

# ================================================================ 1) koyu gri-mavi boğazlı uzun kollu üst (kol kırışığı Blender kumaş benzetiminden; kol bileğe iner, ağzı eldivene oturur)
ic_alt = kalca - .020 * o; bilek = 2.02
Bi = T.govde_boru(ic_alt - .03, uc, lambda y, A: .0040 * o, sark=.25)
HB = ny + np.arange(-.004, .0801, .008) * o; WHd = T.W[:, bi("Head")]
def boyun_olc(yy):
    m = (np.abs(T.v[:, 1] - yy) < .006) & (T.kolW < .1) & (np.abs(T.v[:, 0]) < .12) & (np.abs(T.v[:, 2] - zn) < .14); q = T.v[m & (WHd < .45)]; r = T.v[m & (np.abs(T.v[:, 0]) < .03) & (T.v[:, 2] < zn - .02)]
    return (np.abs(q[:, 0]).max() if len(q) > 3 else np.nan), (q[:, 2].max() if len(q) > 3 else np.nan), (r[:, 2].min() if len(r) else np.nan)
NO = np.array([boyun_olc(yy) for yy in HB])
for c in range(3): ok = np.isfinite(NO[:, c]); NO[:, c] = np.interp(HB, HB[ok], NO[ok, c])
NO[:, 0] = np.maximum(NO[:, 0], np.r_[NO[1:, 0], NO[-1, 0]]); NO[:, 1] = np.maximum.accumulate(NO[:, 1]); NO[:, 2] = np.minimum(NO[:, 2], np.r_[NO[1:, 2], NO[-1, 2]])
def boyun_tup(p, ek=.0055 * o):
    bx, zf, zb = (np.interp(p[:, 1], HB, NO[:, c]) for c in range(3)); ex = bx + ek; ef, eb = zf + ek, zb - ek; bc, ez = (ef + eb) / 2, (ef - eb) / 2
    return np.maximum((np.sqrt((p[:, 0] / ex) ** 2 + ((p[:, 2] - bc) / ez) ** 2) - 1) * np.minimum(ex, ez), (ny - .03 * o) - p[:, 1])
def alan_ic(p):
    d, fi, w = T.Y.isaretli(p, 8); kw = T.Y.al(T.kolW, fi, w); tl, _ = T.kol_t(p, "Left"); tr, _ = T.kol_t(p, "Right"); t = np.where(p[:, 0] > 0, tl, tr)
    a_ = Y.smin(d - (.0042 + kw * (.0018 + .0018 * ss(.25, 1.0, t))) * o, T.boru_uzak(p, Bi), .010) + .25 * ss(ny + .010 * o, ny + .034 * o, p[:, 1])
    return Y.smin(a_, boyun_tup(p), .006)
v, f = K.sdf_ag(alan_ic, [-.62, ic_alt - .04, -.22], [.62, ny + .11 * o, .22], h=.0088, yum=1.3, duz=5)
bz = ny + (.066 if er else .068) * o; bogaz = lambda p: bz - p[:, 1] - .38 * np.maximum(p[:, 2] - zn, 0)
v, f = K.kes(v, f, bogaz(v)); v, f = K.kes(v, f, v[:, 1] - ic_alt)
for sd in Y.YON: t, d = T.kol_t(v, sd); v, f = K.kes(v, f, np.where((v[:, 0] * Y.YON[sd] > .1) & (d < .12), (bilek - t) * .2, .05))
v, f = K.en_buyuk(v, f); v = K.kenar_duz(v, f, sig=.008)
rest = v.copy()
for sd, y_ in Y.YON.items():
    a, b, c = j[sd + "UpperArm"], j[sd + "LowerArm"], j[sd + "Hand"]; t, d = T.kol_t(v, sd); m = (v[:, 0] * y_ > .06) & (d < .12); L1, L2 = np.linalg.norm(b - a), np.linalg.norm(c - b); u = np.where(t < 1, t * L1, L1 + (t - 1) * L2)
    s_ = np.linspace(-.05, L1 + L2 + .03, 200); yg = .02 + .10 * np.exp(-((s_ - L1) / .045) ** 2); yg[s_ < .03] = 0; ek = np.interp(u, s_, np.r_[0, np.cumsum(yg[1:] * np.diff(s_))])
    D = np.where((t < 1)[:, None], nrm((b - a)[None]), nrm((c - b)[None])); rest += np.where(m[:, None], D * ek[:, None], 0)
pin = np.zeros(len(v)); pin = np.maximum(pin, ss(ny - .02 * o, ny + .010 * o, v[:, 1])); pin = np.maximum(pin, ss(ic_alt + .05, ic_alt + .01, v[:, 1]))
pin = np.maximum(pin, ss(.45, .20, T.Y.al(T.kolW, *T.Y.isaretli(v, 8)[1:])))
for sd, y_ in Y.YON.items(): t, d = T.kol_t(v, sd); pin = np.maximum(pin, np.where((v[:, 0] * y_ > .1) & (d < .12), ss(1.80, 1.95, t), 0))          # bilek ağzı eldivene oturur (Kumo'nun dar kolu: dişide bol kol benzetimi patlıyordu)
w = T.sim("ic", v, f, rest, pin, [], kare=34, egil=.7, ger=22, mes=.003); dd, _, _ = T.Y.isaretli(w, 8); print("üst benzetim: en derin mm", (dd.min() * 1000).round(1), "5 mm'den derin köşe", int((dd < -.005).sum())); v = K.duzle(w, f, 6)
Wi = omuz_agirligi(K.agirlik(v, f, T.Y, T.W, 10), v, XS + WS / 2); iv, iW, Yi_f = v.copy(), Wi, f.copy(); Yi = K.Yuzey(v, f)
V2, F2, src, ast = K.kenarla(v, f, .0030, .010, adim=3); tek("ic", V2, F2, np.where((ast > .6)[:, None], DK * .6, boya(v, f, DK, .8, .02, yum=10)[src]), Wi[src]); HED["ic"] = 4200
L = [l for l in K.donguler(f) if v[l][:, 1].mean() > ny]
if L:
    P = Y.yumusat(Y.yeniden(v[max(L, key=len)], 56, True), 2, True); N = nrm((P - P.mean(0)) * [1, .15, 1])
    vv, ff, _ = Y.supur(P, N, np.tile(-UP, (56, 1)), Y.yuvar(.0055, .016 * o, .0024) - [.0022, .002], True); tek("ic_bogaz", vv, ff, DK * 1.10, kopya(vv, iv, iW)); HED["ic_bogaz"] = 400

# ================================================================ 3) bol koyu gri-mavi pantolon + baldırda gri-mavi sargı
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

# ================================================================ 4) açık gri göğüs levhası (omuz askılı, kısa: belin üstünde biter)
hw = T.W[:, bi("Head")] < .25; fb = T.f[hw[T.f].all(1)]; gv, gf, gk, gW = K.ayikla(T.v, fb, T.kolW[:, None], T.W.astype(float)); sec = [k for k, x in enumerate(AD) if x.startswith("J_Sec")]
gW = gW.copy(); gW[:, bi("UpperChest")] += gW[:, sec].sum(1); gW[:, sec] = 0; Yg = K.Yuzey(gv, gf); gk = gk[:, 0]
y_l = kalca + .100 * o
on_ = lambda A: ss(-.5, .5, np.cos(A))
pay = lambda y, A: (.0150 + (.002 + .004 * on_(A)) * ss(uc, y_l + .04, y) - .0060 * np.sin(A) ** 2 * ss(uc - .16, uc - .06, y)) * o
B = T.govde_boru(y_l - .05, uc + .02, pay, sark=.05)
m_ = (np.abs(np.abs(T.v[:, 0]) - XS) < WS / 2 + .012) & (T.kolW < .3) & (T.kafaW < .3); cap = T.v[m_, 1].max() + .026 * o
def alan_y(p):
    d, fi, w = Yg.isaretli(p, 8); a_ = Yg.al(gk, fi, w); ofs = (.0195 - .0050 * ss(uc - .01, uc + .05 * o, p[:, 1])) * o        # koşuda iç giysi taşmasın: 2 cm pay
    return np.maximum(Y.smin(d - ofs * (1 - .05 * a_), T.boru_uzak(p, B), .012), p[:, 1] - cap)
v0, f0 = K.sdf_ag(alan_y, [-.34, y_l - .05, -.27], [.34, cap + .03, .31], h=.0088, yum=1.6, duz=6); v0, f0 = K.en_buyuk(v0, f0); Y0 = K.Yuzey(v0, f0)
yt_on, yt_ar = uc + .036 * o, uc + .056 * o
def ust_kenar(p):
    ax = np.abs(p[:, 0]); on = ss(-.03, .03, p[:, 2] - zn); yt = yt_ar + (yt_on - yt_ar) * on - .026 * o * np.exp(-(ax / (.046 * o)) ** 2) * on; yt = yt - 1.4 * np.maximum(ax - (XS + WS / 2 - .004 * o), 0)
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
V2, F2, src, ast = K.kenarla(v, f, .0070, .024, adim=3); tek("zirh", V2, F2, np.where((ast > .6)[:, None], PL * .60, boya(v, f, PL, .6, .02)[src]), Wv[src]); HED["zirh"] = 4200
kenar_biye(zv, zf, Yv, zW, PL * .58, .0062, .0090, "zirh_kenar"); HED["zirh_kenar"] = 500

# ================================================================ 5) belde iki katlı siyah kuşak (iç giysi + pantolon belinin üstünde) + kese
def obi_halka(Ylist, yc, en, kal, yuk, na=128, ic=.003):
    """geniş kuşak: yarıçap kuşak boyunca beş yükseklikte ve altındaki her katmanda ölçülür, en genişi alınır"""
    rs = []
    for Yz in Ylist:
        for dy in (-.5, -.25, 0, .25, .5):
            m_ = np.array([0, yc + dy * en, zk])
            try: _, _, _, P_, d_ = Y.halka(T, Yz, m_, UP, .004, .001, na=na, ic=ic); rs.append(((P_ - m_) * d_).sum(1))
            except Exception: pass
    r = np.max(rs, 0); r = g1(np.maximum(r, g1(r, 3, mode="wrap")), 2.0, mode="wrap"); P = np.array([0, yc, zk]) + d_ * (r + yuk)[:, None]; k = min(kal, en) * .35
    v_, f_, _ = Y.supur(P, d_, np.tile(UP, (na, 1)), [(-ic, -en / 2), (kal - k, -en / 2), (kal, -en / 2 + k), (kal, en / 2 - k), (kal - k, en / 2), (-ic, en / 2)], True); return v_, f_
yk_ = kalca + .068 * o; zk = float(np.median(pv[np.abs(pv[:, 1] - (kalca + .040 * o)) < .015][:, 2])); Wob = lambda vv: kopya(vv, np.r_[iv, pv], np.r_[iW, pW])
Yic = K.Yuzey(iv, Yi_f)
kv_, kf_ = obi_halka([Yic, Yp], yk_, .044 * o, .0060, .0030); tek("kusak", kv_, kf_, boya(kv_, kf_, KUS, .6, .02, yum=4), Wob(kv_))
kv2, kf2 = obi_halka([K.Yuzey(kv_, kf_)], yk_ + .030 * o, .020 * o, .0050, .0010); tek("kusak", kv2, kf2, boya(kv2, kf2, KUS * 1.35, .6, .02, yum=3), Wob(kv2))
HED["kusak"] = 2600
Ykm = yuzey((kv_, kf_), (kv2, kf2))
def kese(sg):
    qk, nk_ = At.at(Ykm, np.array([[sg * .070 * o, yk_ - .010 * o, zk]]), nrm(np.array([[sg * .55, 0, 1.0]]))[0], .5); nkf = disa(nk_[0], ON)[0]; HK = .062 * o; R1 = .024 * o; sk = np.linspace(0, 1, 30)
    rk = R1 * np.interp(sk, [0, .06, .20, .45, .70, .80, .88, .96, 1], [.02, .60, .92, 1.0, .80, .38, .42, .36, .02]); axk = nrm(np.array([[0, 1.0, .08]]))[0]; ck = qk[0] + nkf * (R1 * .85 + .004 * o) - axk * HK * .92
    Wks = np.repeat(Wob(qk[:1]), 1, 0); vv, ff = torna(ck, axk, sk * HK, rk, 20); a_ = np.arctan2(*(vv - ck)[:, [0, 2]].T); vv = vv + nrm(vv - ck - np.outer((vv - ck) @ axk, axk)) * (.0016 * o * np.sin(a_ * 7))[:, None] * ss(.25, .55, ((vv - ck) @ axk) / HK)[:, None] * ss(.95, .80, ((vv - ck) @ axk) / HK)[:, None]
    tek("kese", vv, ff, boya(vv, ff, KES, .7, .03, yum=3), np.repeat(Wks, len(vv), 0))
    vv, ff = torna(ck + axk * HK * .78, axk, np.linspace(0, .010 * o, 5), np.array([.0004, .0115, .0120, .0115, .0004]) * o, 16); tek("kese", vv, ff, KES * .55, np.repeat(Wks, len(vv), 0)); HED["kese"] = 700
Yhv = None

# ================================================================ 6) KÜRK: tek tek sivri tutamlar (iki halkalı kürk yaka, bilekte kürk manşet, omuz levhalarında kürk)
RNG = np.random.default_rng(7 if er else 11)
def tutam(C, D, L, R, renk0, renk1, N=None):
    """her tutam yassı bir kürk kilidi: taban → orta (bükülür) → sivri uç; N verilirse yüzeye yatık (yan yönde geniş, normal yönde ince)"""
    n = len(C); m = 6; a = np.linspace(0, 2 * np.pi, m, endpoint=False); D = nrm(D)
    ref = np.where((np.abs(D[:, 1]) > .9)[:, None], np.array([1.0, 0, 0]), UP) if N is None else N; t1 = nrm(np.cross(D, ref)); t2 = np.cross(D, t1)
    bk = ((-UP * .30 - (t2 if N is not None else 0) * .35) + RNG.normal(0, .22, (n, 3))) * L[:, None] * .50
    ring = lambda off, rad: C[:, None] + (D * (off * L)[:, None])[:, None] + (bk * off ** 2)[:, None] + (np.cos(a)[None, :, None] * t1[:, None] + .42 * np.sin(a)[None, :, None] * t2[:, None]) * rad[:, None, None]
    r0 = ring(0.0, R); r1 = ring(.55, R * .70); tip = C + D * L[:, None] + bk
    V = np.concatenate([r0.reshape(-1, 3), r1.reshape(-1, 3), tip]); F = []
    i0 = np.arange(n)[:, None] * m; i1 = n * m + i0; it = 2 * n * m + np.arange(n)
    for j in range(m):
        a0, b0, a1, b1 = i0[:, 0] + j, i0[:, 0] + (j + 1) % m, i1[:, 0] + j, i1[:, 0] + (j + 1) % m
        F += [np.stack([a0, b0, b1], 1), np.stack([a0, b1, a1], 1), np.stack([a1, b1, it], 1)]
    F = np.concatenate(F); w = np.r_[np.zeros(n * m), np.full(n * m, .55), np.ones(n)]
    col = renk0[None] * (1 - w[:, None]) + renk1[None] * w[:, None]; col = col * (1 + .05 * RNG.normal(0, 1, (len(V), 1)))
    return V, F, np.clip(col, 0, 1)
def kurk_ser(vv, ff, merk, oran, L0, L1, R0, tara, yukari_esik=-.2, W_src=None, ad="kurk"):
    """yüzeyin dışa / yukarı bakan köşelerinden rastgele seçilenlerine tutam diker; tutam yüzeye 'tara' yönünde yatar (taranmış kürk)"""
    nq = K.normaller(vv, ff); nq = nq * np.sign(((nq * (vv - merk)).sum(1)).mean()); nq = np.where(((nq * (vv - merk)).sum(1) < 0)[:, None], nrm(vv - merk), nq); ok = (nq[:, 1] > yukari_esik)
    idx = np.flatnonzero(ok); idx = idx[RNG.random(len(idx)) < oran]; n_ = nq[idx]; tr = tara(vv[idx], n_); tr = nrm(tr - n_ * (tr * n_).sum(1, keepdims=True))
    C = vv[idx] - n_ * .0012; D = n_ * .38 + tr * .92 + RNG.normal(0, .20, (len(idx), 3))
    L = RNG.uniform(L0, L1, len(idx)) * o; R = np.full(len(idx), R0 * o) * RNG.uniform(.8, 1.25, len(idx))
    V, F, col = tutam(C, D, L, R, FUR * .78, FUR * 1.02, n_); Wk = kopya(V, *W_src)
    tek(ad, V, F, col, Wk); return len(idx)
hwp = (T.kolW < .2) & (T.kafaW < .3); fbp = T.f[hwp[T.f].all(1)]; fb2 = T.f[(T.kafaW[T.f] < .3).all(1)]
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
    return vv, ff, P, rr, Wk / Wk.sum(1, keepdims=True)
def kurk_yaka(Ys, cift=True):
    """iki halkalı kalın kürk yaka: içte boynu saran, dışta omuzlara yayılan; üstleri tutamla kaplı"""
    a1v, a1f, P1, r1, W1 = halka_yaka(Ys, FUR * .86, "kurk_yaka", .006, .022, kapali=True, gen=.020)
    if not cift:                                                                                                            # levhalı çeşitlerde dış halka levhaları örter: tek halka
        dis_asagi = lambda q, n_: -UP * .85 + nrm(np.c_[q[:, 0], np.zeros(len(q)), q[:, 2] - bcn]) * .55
        n1 = kurk_ser(a1v, a1f, P1[cKDTree(P1).query(a1v)[1]], .62, .016, .026, .0068, dis_asagi, W_src=(a1v, W1), ad="kurk"); HED["kurk_yaka"] = 3200; print("KÜRK yaka tutam", n1); return
    a2v, a2f, P2, r2, W2 = halka_yaka(yuzey(*([(T.v, fb2)] + YS_EK + [(a1v, a1f)])), FUR * .82, "kurk_yaka", .004, .020, yuk=-.018, kapali=True, gen=.058)
    dis_asagi = lambda q, n_: -UP * .85 + nrm(np.c_[q[:, 0], np.zeros(len(q)), q[:, 2] - bcn]) * .55                         # boyundan dışa ve aşağı taranır
    n1 = kurk_ser(a1v, a1f, P1[cKDTree(P1).query(a1v)[1]], .62, .016, .026, .0068, dis_asagi, W_src=(a1v, W1), ad="kurk")
    n2 = kurk_ser(a2v, a2f, P2[cKDTree(P2).query(a2v)[1]], .62, .018, .028, .0070, dis_asagi, W_src=(a2v, W2), ad="kurk")
    HED["kurk_yaka"] = 3200; print("KÜRK yaka tutam", n1, n2)
def kurk_mansetler():
    for sd in Y.YON:
        b, c = j[sd + "LowerArm"], j[sd + "Hand"]; ef = nrm((c - b)[None])[0]; mer = b + (c - b) * .80
        vv, ff, _, Pm, dm = Y.halka(T, Yic, mer, ef, .046 * o, .0100, yuk=.0010, na=40, ic=.003); Wm = kopya(vv, iv, iW); tek("kurk_manset", vv, ff, boya(vv, ff, FUR * .84, .6, .03, yum=3), Wm)
        merk = mer + np.outer(((vv - mer) @ ef), ef); nq = nrm(vv - merk); idx = np.flatnonzero((nq @ ef < .6) & (RNG.random(len(vv)) < .85))
        V, F, col = tutam(vv[idx] - nq[idx] * .001, nq[idx] * .40 + ef * .92 + RNG.normal(0, .20, (len(idx), 3)), RNG.uniform(.012, .019, len(idx)) * o, np.full(len(idx), .0060 * o), FUR * .78, FUR * 1.02, nq[idx])
        tek("kurk", V, F, col, kopya(V, vv, Wm))
    HED["kurk_manset"] = 900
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
    tip = min(1.0, max(0.0, (x1e + .02) / .12)); We_ = np.zeros_like(Wy); We_[..., bi(sd + "Shoulder")] = .55 - .10 * tip; We_[..., bi(sd + "UpperArm")] = .45 + .10 * tip; gW_ = Wy * (1 - wu) + We_ * wu
    Wl = kopya(vg, np.r_[Bg.reshape(-1, 3), G.reshape(-1, 3)], np.r_[gW_.reshape(-1, gW_.shape[2]), gW_.reshape(-1, gW_.shape[2])])
    _, ii = cKDTree(np.r_[Bg.reshape(-1, 3), G.reshape(-1, 3)]).query(vg); ii = ii % (NU * NV); iu, iv_ = ii // NV, ii % NV; ken = (iv_ <= 0) | (iv_ >= NV - 1) | (iu >= NU - 2)
    col = boya(vg, fg, renk, .5, .02, yum=4); col = np.where(ken[:, None], renk * .78, col)
    tek("pul", vg, fg, col, Wl); HED["pul"] = 2400
    Gk = np.r_[G[-1], G[:, 0], G[:, -1]]; Wk_ = kopya(Gk, vg, Wl); cen = G.reshape(-1, 3).mean(0)                                   # dış kenar boyunca kürk saçak
    out = nrm((Gk - cen) * np.array([1.0, 0, 1.0])) - UP * .70; sel = RNG.random(len(Gk)) < .95
    V, F, col = tutam(Gk[sel], nrm(out[sel]) + RNG.normal(0, .2, (sel.sum(), 3)), RNG.uniform(.014, .022, sel.sum()) * o, np.full(sel.sum(), .0062 * o), FUR * .78, FUR * 1.02, np.tile(UP, (sel.sum(), 1))); tek("kurk", V, F, col, kopya(V, Gk, Wk_))
    kurk_ser(vg, fg, cen - UP * .06, .22, .012, .019, .0058, lambda q, n_: nrm((q - cen) * np.array([1.0, 0, 1.0])) - UP * .5, yukari_esik=.15, W_src=(vg, Wl), ad="kurk")   # levhanın üstü kürk kaplı
    return vg, fg, (hin, sl)
def kurk_pullar(ek=()):
    """iki omuzda üst üste binen üç kürk kenarlı levha"""
    L = list(ek); OUT = []
    for sd in ("Left", "Right"):
        Ys = yuzey((T.v, fb2), (zv, zf), (iv, Yi_f), *L); EG = EGS.get(sd)
        for i, (x1e, hw0, kal, rk) in enumerate(((.072, .074, .0080, .86), (.046, .070, .0080, .93), (.020, .066, .0085, 1.0))):
            vg, fg, eg = pul_levha(sd, Ys, x1e, hw0, kal * o, PFUR * rk, None if sd == "Left" else EGS["Left"][i])
            if sd == "Left": EGS.setdefault("Left", []).append(eg)
            L.append((vg, fg)); OUT.append((vg, fg)); Ys = yuzey((T.v, fb2), (zv, zf), (iv, Yi_f), *L)
    return OUT
EGS = {}
def gergin(d, R, r0):
    P = sorted([(0.0, r0)] + [(a_, b_) for a_, b_ in zip(d, R) if a_ > 0]); H = []
    for p in P:
        while len(H) >= 2 and (H[-1][0] - H[-2][0]) * (p[1] - H[-2][1]) - (H[-1][1] - H[-2][1]) * (p[0] - H[-2][0]) >= 0: H.pop()
        H.append(p)
    hx, hy = np.array(H).T; return np.maximum.accumulate(np.interp(d, hx, hy))
def pelerin(Amax_d, rside, hem, NY, kal, renk, ad_, Ys, acil=.0, ara=.0100, kat=1.0, y_ust=None, dolgu=None):
    """dolgu=(aralık, kabarıklık): yatay dikişli dolgulu kaban, dikişler arası kabarık"""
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
    RR = g1(g1(RR + kv, 1.0, axis=0, mode="nearest"), .8, axis=1, mode="nearest")
    dk_ = None
    if dolgu is not None:
        ph = np.repeat((u * dolgu[0])[:, None], NA, 1); dk_ = np.abs(ph - np.round(ph)); RR = RR + dolgu[1] * np.sin(np.pi * (ph % 1.0)) ** .7 * ss(.02, .08, u)[:, None]   # dikiş tam ızgara satırında: düz çizgi
    G = np.stack([dA[None, :, 0] * RR, YY, zc0 + dA[None, :, 2] * RR], 2); G[0] = qt + np.c_[dA[:, 0], np.zeros(NA), dA[:, 2]] * .003 + UP * .004
    G[1] = (G[0] * .35 + G[2] * .65); vg, fg = Y.levha(G, kal, .5); Wg = pel_agirlik(vg)
    col = boya(vg, fg, renk, .75 if dk_ is None else .25, .03, yum=6)
    if dk_ is not None:                                                                                                       # dikiş ızgara satırında, kaban sadeleşmez: düz koyu çizgi
        _, ii = cKDTree(G.reshape(-1, 3)).query(vg); col = col * (1 - .16 * ss(.14, .0, dk_.reshape(-1)[ii]))[:, None]
    tek(ad_, vg, fg, col, Wg)
    tg = lambda k: np.tile(nrm(np.array([[np.cos(A[k]), 0, np.sin(A[k])]])), (NY, 1))
    for P, N, B_ in ((G[-1], dA, np.tile(UP, (NA, 1))), (G[:, 0], np.tile(dA[0], (NY, 1)), tg(0)), (G[:, -1], np.tile(dA[-1], (NY, 1)), tg(-1))):
        vv, ff, _ = Y.supur(P, N, B_, Y.yuvar(.0050, .0120 * o, .0022) - [.0018, .0060 * o]); tek(ad_ + "_kenar", vv, ff, renk * .78, pel_agirlik(vv))
    return G, A, dA, RR, YY, vg, fg
TEMEL_A = list(T.parca)
Ysrt0 = yuzey((T.v, fbp), (zv, zf), (pv, pf), (kv_, kf_))
YS_EK = []

def say_yaz(ad):
    ag = {}
    for p in T.parca:
        if not np.isfinite(p["v"]).all(): print("SONLU DEĞİL", p["ad"], int((~np.isfinite(p["v"])).any(1).sum()))
        ag[p["ad"]] = ag.get(p["ad"], 0) + len(p["f"])
    print(ad, "üçgen", sum(ag.values()), sorted(ag.items(), key=lambda q: -q[1])[:20]); T.sade(HED)
    os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); T.yaz(ad + "_" + g, "ozgun"); print("YAZILDI", ad, g)

# ---- Çeşit 1: dize inen dolgulu kaban (yatay dikişli) + iki halkalı kürk yaka + kürk manşetler + sağ önde kese
T.parca = list(TEMEL_A)
kese(-1); kurk_mansetler()
Gp, Ap, dAp, RRp, YYp, pv1, pf1 = pelerin(74, .158 * o, lambda a: diz + .020 * o + .050 * o * a ** 2, 65, .0044, CB, "pelerin", Ysrt0, acil=.068, ara=.0080, y_ust=ny - .016 * o, dolgu=(8, .0060 * o)); HED["pelerin"] = 30000
YS_EK = [(zv, zf), (iv, Yi_f), (pv1, pf1)]; kurk_yaka(yuzey((T.v, fb2), *YS_EK))
HED["kurk"] = 60000                                                                        # tutamlar sadeleşmez (küçük koniler çöker)
say_yaz("set_anbu_shimo")

# ---- Çeşit 2 (Teisatsu, buz izcisi): kabansız; iki omuzda kürk kenarlı üç katlı levha + belin arkasında parşömen
T.parca = list(TEMEL_A); EGS.clear()
kurk_mansetler(); PL2 = kurk_pullar()
qm, nm_ = At.at(Ykm, np.array([[-.070 * o, yk_, zk]]), nrm(np.array([[-.45, 0, -1.0]]))[0], .5); nmf = disa(nm_[0], -ON)[0]; RS_ = .019 * o; LS_ = .165 * o
axm = nrm(np.cross(UP, nmf)[None])[0]; cm = qm[0] + nmf * (RS_ + .006 * o) + UP * .004 * o; Wmk = Wob(qm[:1]); sm = np.linspace(0, 1, 44)
rm_ = np.interp(sm, [0, .005, .03, .05, .07, .93, .95, .97, .995, 1], [.0004 / RS_, .55, .58, .58, 1.0, 1.0, .58, .58, .55, .0004 / RS_]) * RS_
vv, ff = torna(cm - axm * LS_ / 2, axm, sm * LS_, rm_, 22); su_ = ((vv - cm) @ axm) / LS_ + .5
tek("makimono", vv, ff, np.where(((su_ < .065) | (su_ > .935))[:, None], np.array([.30, .32, .36]), np.where((np.abs(su_ - .5) < .14)[:, None], CB * .85, KAG)), np.repeat(Wmk, len(vv), 0))
for s_ in (.30, .70):
    vv, ff = torna(cm - axm * LS_ / 2 + axm * (s_ * LS_ - .006 * o), axm, np.linspace(0, .012 * o, 5), np.array([.0004, 1.08, 1.09, 1.08, .0004]) * RS_ + .0012, 22); tek("makimono", vv, ff, DK * 1.4, np.repeat(Wmk, len(vv), 0))
HED["makimono"] = 600
YS_EK = [(zv, zf), (iv, Yi_f)] + PL2; kurk_yaka(yuzey((T.v, fb2), *YS_EK), cift=False)
HED["kurk"] = 60000                                                                        # tutamlar sadeleşmez (küçük koniler çöker)
say_yaz("set_anbu_shimo_2")

# ---- Çeşit 3 (Taichō): baldıra inen uzun dolgulu kaban + omuzlarda kürk levhalar (kabanın ÜSTÜNDE) + kürk yaka + sol önde kese
T.parca = list(TEMEL_A); EGS.clear()
kese(1); kurk_mansetler()
Gp, Ap, dAp, RRp, YYp, pv1, pf1 = pelerin(74, .160 * o, lambda a: diz - .080 * o + .060 * o * a ** 2, 73, .0044, CB * .92, "pelerin", Ysrt0, acil=.130, ara=.0100, y_ust=ny - .016 * o, dolgu=(9, .0060 * o)); HED["pelerin"] = 30000
PL3 = kurk_pullar([(pv1, pf1)])
YS_EK = [(zv, zf), (iv, Yi_f), (pv1, pf1)] + PL3; kurk_yaka(yuzey((T.v, fb2), *YS_EK), cift=False)
HED["kurk"] = 60000                                                                        # tutamlar sadeleşmez (küçük koniler çöker)
say_yaz("set_anbu_shimo_3")
print("BITTI set_anbu_shimo", g)
