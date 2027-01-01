"""set_anbu_kumo (+ _2 Teisatsu, _3 Taichō): Kumo ANBU (Raiun Butai) takımı, EN BAŞTAN (2026-12-27). Animede Kumo ANBU'su gösterilmedi: kaynak oyundaki eski elle
model (set_el_az.gd _kumo / _var_kumo, eski görüntü _tmp/kiyafet_bl/gor/kumo_eski.jpg) + Kumo jōnin kıyafeti (refs/kiyafet/k_kumo2/Darui.png: koyu giysi,
tek omuzda uzun beyaz omuzluk, gri kenar, çıtçıt).
Tasarım: koyu lacivert-siyah dar boğazlı uzun kollu üst (dirsek kırışığı kumaş benzetiminden) ve dar pantolon; beyaz göğüs zırhı (omuz askılı, kol altında
derin, önde ortada dikey sırt, sol göğüsten sağ karına iki paralel kalın sarı şimşek); YALNIZ SOL omuzda uzun kubbeli beyaz omuzluk (gri kenar, ucunda sarı
şerit, çıtçıt), onu tutan koyu kayış önde ve arkada sağ koltuğa çapraz iner; önkolun dış yüzünde beyaz kolluk (bilek ucunda sarı şerit), incikte beyaz
tozluk (diz ucunda sarı şerit); belde kalın sarı kuşak (solda düğüm, iki sarkan uç) + kuşağın altında önde ve arkada kısa koyu önlük. Eldiven eski dosyadan.
Çeşit 2 (Teisatsu): sağ omuza da daha küçük omuzluk, iki üst kolda üçer sarı şerit, sağ uylukta bej bant + çanta.
Çeşit 3 (Taichō): omuzlardan diz üstüne inen sarı kenarlı beyaz uzun pelerin (omuzluğun altından geçer; kumaş zinciri "pelerin").
python y_anbu_kumo.py <m|f>  → ozgun/set_anbu_kumo_<g>.bin, _2, _3   sonra oz_bitir.py + ayak_bak.py"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, kit as K, yeni as Y, takim as TK
from kit import ss, nrm
from atolye import At
from scipy.ndimage import gaussian_filter1d as g1, gaussian_filter as gf2
from scipy.interpolate import RegularGridInterpolator as RGI
from scipy.spatial import cKDTree
g = sys.argv[1] if len(sys.argv) > 1 else "m"; T = Y.Terzi("anbu_kumo", g); o = T.o; j = T.j; er = g == "m"; AD = T.P.ad; bi = AD.index
UP, ON = np.array([0, 1.0, 0]), np.array([0, 0, 1.0])
DK = np.array([.100, .110, .150]); WH = np.array([.860, .860, .830]); WHK = WH * .70; YL = np.array([.920, .740, .160]); ST = np.array([.170, .170, .200]); BEJ = np.array([.860, .840, .780]); MT = np.array([.56, .57, .60])
boya = lambda v, f, c, cu=.9, le=.03, ol=.16, yum=8, e0=.0016: TK.boya(v, f, c, cukur=cu, leke=le, olcek=ol, yum=yum, e0=e0)[:, :3]
kalca = j["Hips"][1]; uc = j["UpperChest"][1]; ny = j["Neck"][1]; zn = j["Neck"][2]; diz = j["LeftLowerLeg"][1]; ay = j["LeftFoot"][1]; gy = j["Chest"][1]
HED = {}
XS, WS = (.094 if er else .088) * o, .050 * o                                                         # zırh askısı


def tek(ad, v, f, c, W=None, n=None): return T.ekle(ad, v, f, c, W, n)
def disa(n, ref): n = np.atleast_2d(n); return np.where(((n * ref).sum(1) < 0)[:, None], -n, n)
def kopya(vv, kv, kW): return Y.agirlik_kop(T, vv, kv, kW)
def smax(a, b, k=.006): return -Y.smin(-a, -b, k)
def kol_oyuk(p, q0, r):
    k = np.full(len(p), 1.0)
    for sd, y_ in Y.YON.items():
        a, b = j[sd + "UpperArm"], j[sd + "LowerArm"]; e = nrm((b - a)[None])[0]; qq = (p - a) @ e; dik = np.linalg.norm(p - a - np.outer(qq, e), axis=1)
        k = np.minimum(k, np.where(p[:, 0] * y_ > .03, np.maximum(q0 - qq, dik - r), 1.0))
    return k
def omuz_agirligi(W, v, genis):
    W = W.copy()
    for sd, y_ in Y.YON.items():
        u, sh = bi(sd + "UpperArm"), bi(sd + "Shoulder"); m = (v[:, 0] * y_ > 0) * (1 - ss(genis - .010, genis + .030, np.abs(v[:, 0]))); tr = W[:, u] * m; W[:, u] -= tr; W[:, sh] += tr
    return W
def kenar_biye(v, f, Yz, W, renk, kal=.0060, en=.0100, ad="biye", sec_=None):
    for l in K.donguler(f):
        if sec_ is not None and not sec_(v[l]): continue
        P = Y.yumusat(Y.yeniden(v[l], max(60, int(len(l) * 1.1)), True), 1.2, True); q, fi, w, _ = Yz.yakin(P); N = nrm(Yz.al(Yz.n, fi, w)); Tg = nrm(np.roll(P, -1, 0) - np.roll(P, 1, 0)); Bn = nrm(np.cross(N, Tg))
        ic_ = Yz.yakin(P + Bn * .006)[0]; ic_y = np.linalg.norm(ic_ - (P + Bn * .006), axis=1) < .003; Bn = np.where(ic_y[:, None], Bn, -Bn)
        vv, ff, _ = Y.supur(P, N, Bn, Y.yuvar(kal, en * o, kal * .42) - [kal * .48, .0012], True); tek(ad, vv, ff, renk, kopya(vv, v, W))
def yuzey(*L):
    V, F, n0 = [], [], 0
    for v_, f_ in L: V.append(v_); F.append(f_ + n0); n0 += len(v_)
    return K.Yuzey(np.concatenate(V), np.concatenate(F))
def uzuv_kabuk(Yz, a, b, t0, t1, yon0, aw, off, kal, NS=20, NA=16):
    """uzvun bir yüzünü örten sert kabuk (kolluk / tozluk): a→b ekseni, t0..t1 eksende, yon0 yönünün ±aw açısı; yüzeyden off dışarıda, yarıçap eksen boyunca yumuşatılır"""
    e = nrm((b - a)[None])[0]; X = nrm((yon0 - e * (yon0 @ e))[None])[0]; Yv = np.cross(e, X); s = np.linspace(t0, t1, NS); A = np.linspace(-aw, aw, NA)
    M = a[None] + np.outer(s, b - a); D = np.cos(A)[None, :, None] * X + np.sin(A)[None, :, None] * Yv; R = np.zeros((NS, NA))
    for i in range(NS):
        t, _, _ = Yz.isin(np.tile(M[i], (NA, 1)), D[0], .30); R[i] = np.where(np.isfinite(t), t, np.nan)
    ok = np.isfinite(R); R = np.where(ok, R, np.nanmax(R)); R = np.maximum(g1(g1(R, 1.6, axis=0, mode="nearest"), 1.0, axis=1, mode="nearest"), R) + off
    G = M[:, None, :] + D * R[..., None]
    if (np.cross(np.gradient(G, axis=0), np.gradient(G, axis=1)) * D).sum() < 0: G = G[:, ::-1]
    vg, fg = Y.levha(G + D * kal, kal, .55); return vg, fg, G, s



# ================================================================ 1) koyu dar boğazlı uzun kollu üst (bileğe dek; dirsekte az kumaş fazlası → kırışık)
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
for sd, y_ in Y.YON.items(): t, d = T.kol_t(v, sd); pin = np.maximum(pin, np.where((v[:, 0] * y_ > .1) & (d < .12), ss(1.80, 1.95, t), 0))          # bilek ağzı eldivene oturur
w = T.sim("ic", v, f, rest, pin, [], kare=34, egil=.7, ger=22, mes=.003); dd, _, _ = T.Y.isaretli(w, 8); print("üst benzetim: en derin mm", (dd.min() * 1000).round(1), "5 mm'den derin köşe", int((dd < -.005).sum())); v = K.duzle(w, f, 6)
Wi = omuz_agirligi(K.agirlik(v, f, T.Y, T.W, 10), v, XS + WS / 2); iv, iW, Yi_f = v.copy(), Wi, f.copy(); Yi = K.Yuzey(v, f)
V2, F2, src, ast = K.kenarla(v, f, .0030, .010, adim=3); tek("ic", V2, F2, np.where((ast > .6)[:, None], DK * .6, boya(v, f, DK, .8, .02, yum=10)[src]), Wi[src]); HED["ic"] = 4600
L = [l for l in K.donguler(f) if v[l][:, 1].mean() > ny]
if L:
    P = Y.yumusat(Y.yeniden(v[max(L, key=len)], 56, True), 2, True); N = nrm((P - P.mean(0)) * [1, .15, 1])
    vv, ff, _ = Y.supur(P, N, np.tile(-UP, (56, 1)), Y.yuvar(.0055, .016 * o, .0024) - [.0022, .002], True); tek("ic_bogaz", vv, ff, DK * 1.15, kopya(vv, iv, iW)); HED["ic_bogaz"] = 400

# ================================================================ 2) önkolun dış yüzünde beyaz kolluk (bilek ucunda sarı şerit)
for sd, y_ in Y.YON.items():
    b, c = j[sd + "LowerArm"], j[sd + "Hand"]; yon0 = nrm(np.array([[y_ * 1.0, 0, -.25]]))[0]
    vg, fg, G, s = uzuv_kabuk(Yi, b, c, .14, .90, yon0, .95, .0040 * o, .0060, 20, 14); Wk = kopya(vg, iv, iW)
    _, ii = cKDTree(G.reshape(-1, 3)).query(vg); iu, ia = ii // 14, ii % 14
    col = np.where(((iu >= 17))[:, None], YL, boya(vg, fg, WH, .5, .015, yum=3)); col = np.where(((ia <= 0) | (ia >= 13) | (iu <= 0) | (iu >= 19))[:, None], col * .78, col)
    tek("kolluk", vg, fg, col, Wk); HED["kolluk"] = 900

# ================================================================ 3) dar koyu pantolon + incikte beyaz tozluk (diz ucunda sarı şerit)
bel = kalca + .052 * o
kb = T.govde_boru(j["LeftUpperLeg"][1] - .01, bel + .02, lambda y, A: .0080 * o, sark=.06)
def pay_p(y): return (.0060 + .0030 * ss(bel - .06, bel - .20, y) * ss(diz - .04, diz + .10, y) + .0020 * np.exp(-((y - diz) / (.05 * o)) ** 2)) * o
def alan_p(p): d, fi, w = T.Y.isaretli(p, 8); return Y.smin(d - pay_p(p[:, 1]), T.boru_uzak(p, kb), .008)
yp_alt = ay + .030 * o
v, f = K.sdf_ag(alan_p, [-.30, ay - .02, -.22], [.30, bel + .03, .22], h=.0090, yum=1.3, duz=5); v, f = K.kes(v, f, bel - v[:, 1]); v, f = K.kes(v, f, v[:, 1] - yp_alt); v, f = K.en_buyuk(v, f); v = K.kenar_duz(v, f)
n = K.normaller(v, f); x, y, z = v.T; ba = np.where(x > 0, 1, -1); lx = x - ba * np.interp(y, [ay, diz, j["LeftUpperLeg"][1]], [abs(j["LeftFoot"][0]), abs(j["LeftLowerLeg"][0]), abs(j["LeftUpperLeg"][0])]); an = np.arctan2(lx * ba, z)
h = .0016 * np.exp(-((y - diz - .01) / .040) ** 2) * ss(.2, -.6, np.cos(an)) * np.sin((y - diz) * 80 + an * 1.4) + .0010 * ss(diz + .04, diz + .20, y) * ss(kalca - .10, kalca - .22, y) * np.sin(an * 5 + y * 30)
v = K.duzle(v + n * (h * o)[:, None], f, 1); Wp = K.agirlik(v, f, T.Y, T.W, 16); Wh = np.zeros_like(Wp); Wh[:, bi("Hips")] = 1; kb_ = ss(kalca - .035 * o, kalca + .025 * o, v[:, 1])[:, None]; Wp = Wp * (1 - kb_) + Wh * kb_
pv, pW, pf = v.copy(), Wp, f.copy(); Yp = K.Yuzey(v, f); V2, F2, src, ast = K.kenarla(v, f, .0030, .010, adim=3); tek("pant", V2, F2, boya(v, f, DK * 1.05, .8, .025, yum=12)[src], Wp[src]); HED["pant"] = 3000
for sd, y_ in Y.YON.items():
    a, b = j[sd + "LowerLeg"], j[sd + "Foot"]; yon0 = nrm(np.array([[y_ * .12, 0, 1.0]]))[0]
    vg, fg, G, s = uzuv_kabuk(Yp, a, b, .07, .93, yon0, 1.25, .0035 * o, .0070, 24, 16); Wt = kopya(vg, pv, pW)
    _, ii = cKDTree(G.reshape(-1, 3)).query(vg); iu, ia = ii // 16, ii % 16
    col = np.where((iu <= 2)[:, None], YL, boya(vg, fg, WH, .5, .015, yum=3)); col = np.where(((ia <= 0) | (ia >= 15) | (iu <= 0) | (iu >= 23))[:, None], col * .78, col)
    tek("tozluk", vg, fg, col, Wt); HED["tozluk"] = 1000

# ================================================================ 4) BEYAZ GÖĞÜS ZIRHI: omuz askılı, kol altında derin, önde ortada dikey sırt; iki paralel sarı şimşek
hw = T.W[:, bi("Head")] < .25; fb = T.f[hw[T.f].all(1)]; gv, gf, gk, gW = K.ayikla(T.v, fb, T.kolW[:, None], T.W.astype(float)); sec = [k for k, x in enumerate(AD) if x.startswith("J_Sec")]
gW = gW.copy(); gW[:, bi("UpperChest")] += gW[:, sec].sum(1); gW[:, sec] = 0; Yg = K.Yuzey(gv, gf); gk = gk[:, 0]
y_bot = kalca + .012 * o
on_ = lambda A: ss(-.5, .5, np.cos(A))
pay = lambda y, A: (.0150 + (.003 + .005 * on_(A)) * ss(uc, y_bot + .10, y) - .0060 * np.sin(A) ** 2 * ss(uc - .16, uc - .06, y)) * o
B = T.govde_boru(y_bot - .05, uc + .02, pay, sark=.05)
m_ = (np.abs(np.abs(T.v[:, 0]) - XS) < WS / 2 + .012) & (T.kolW < .3) & (T.kafaW < .3); cap = T.v[m_, 1].max() + .028 * o
def alan_y(p):
    d, fi, w = Yg.isaretli(p, 8); a_ = Yg.al(gk, fi, w); ofs = (.0150 - .0030 * ss(uc - .01, uc + .05 * o, p[:, 1])) * o
    return np.maximum(Y.smin(d - ofs * (1 - .05 * a_), T.boru_uzak(p, B), .012), p[:, 1] - cap)
v0, f0 = K.sdf_ag(alan_y, [-.34, y_bot - .05, -.27], [.34, cap + .03, .31], h=.0090, yum=1.6, duz=6); v0, f0 = K.en_buyuk(v0, f0); Y0 = K.Yuzey(v0, f0)
def ust_kenar(p):
    """yuvarlak yaka: önde boğaza yakın (ortada küçük V), arkada daha yüksek; askının dışında kenar kol oyuğuna iner"""
    ax = np.abs(p[:, 0]); on = ss(-.03, .03, p[:, 2] - zn)
    yt = (uc + .064 * o + 3.0 * ax ** 2 - .022 * o * np.exp(-(ax / (.030 * o)) ** 2)) * on + (uc + .084 * o + 2.0 * ax ** 2) * (1 - on)
    yt = yt - 1.5 * np.maximum(ax - (XS + WS / 2 - .004 * o), 0)
    return smax(yt - p[:, 1], WS / 2 - np.abs(ax - XS), .011)
alt_kenar = lambda p: p[:, 1] - (y_bot - .014 * o * ss(-.2, .8, np.cos(np.arctan2(p[:, 0], p[:, 2] - zn))))
v, f = K.kes(v0, f0, ust_kenar(v0)); v, f = K.kes(v, f, alt_kenar(v)); v, f = K.kes(v, f, kol_oyuk(v, -.010 * o, .086 * o)); v, f = K.en_buyuk(v, f)
kol_l = [l for l in K.donguler(f) if np.abs(v[l][:, 0]).mean() > .09 and v[l][:, 1].mean() > y_bot + .08]; kolt = float(min(v[l][:, 1].min() for l in kol_l)) if kol_l else uc - .06
v = K.kenar_duz(v, f, sig=.011)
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
for zy in (1, -1):                                                                                      # sert levha: önde ve arkada dikey yönde düzleştir (kas çizgisi izlenmez)
    gx = np.linspace(-.20, .20, 81); gyy = np.linspace(y_bot - .03, cap + .01, 96); GX, GY = np.meshgrid(gx, gyy, indexing="ij"); O = np.c_[GX.ravel(), GY.ravel(), np.full(GX.size, zy * .6)]
    t_ = Y0.isin(O, np.tile([0, 0, -zy * 1.0], (len(O), 1)), 1.2)[0].reshape(GX.shape); ok = np.isfinite(t_); Zg = np.where(ok, zy * .6 - zy * t_, 0.0)
    wgt = gf2(ok.astype(float), (1.0, 4.0)); Zs = gf2(np.where(ok, Zg, 0), (1.0, 4.0)) / np.maximum(wgt, 1e-6); D = np.where(ok & (wgt > .5), Zs - Zg, 0.0)
    nz = K.normaller(v, f)[:, 2] * zy; k = nz > .35; dz = RGI((gx, gyy), D, bounds_error=False, fill_value=0)(v[k][:, :2]); v[k, 2] += np.maximum(dz * zy, 0) * zy * ss(.35, .65, nz[k])
n = K.normaller(v, f); zs = float(np.median(v0[np.abs(v0[:, 1] - gy) < .01][:, 2])); aa = np.arctan2(v[:, 0], v[:, 2] - zs)
v = K.duzle(v + n * ((.0022 * np.exp(-(aa / .045) ** 2) * ss(uc + .02, gy - .02, v[:, 1]) * (np.abs(aa) < .5)) * o)[:, None], f, 1)   # önde ortada dikey sırt
Wv = al0(v); Yv = K.Yuzey(v, f); zv, zf, zW = v.copy(), f.copy(), Wv
V2, F2, src, ast = K.kenarla(v, f, .0070, .026, adim=3); tek("zirh", V2, F2, np.where((ast > .6)[:, None], WHK * .85, boya(v, f, WH, .5, .012)[src]), Wv[src]); HED["zirh"] = 6000
kenar_biye(zv, zf, Yv, zW, WHK, .0062, .0090, "zirh_kenar"); HED["zirh_kenar"] = 600
# iki paralel kalın sarı şimşek: sol göğüsten sağ karına (üç kırılma)
SIM = np.array([[.080, uc - .022 * o], [.000, gy], [.046, gy - .012 * o], [-.050, y_bot + .075 * o]]); SIM[:, 0] *= o
for sh in (0.0, .040 * o):
    Pq = []
    for k_ in range(3):
        for t in np.linspace(0, 1, 16)[: (16 if k_ == 2 else 15)]: Pq.append(SIM[k_] * (1 - t) + SIM[k_ + 1] * t - [0, sh])
    Pq = np.array(Pq); O = np.c_[Pq[:, 0], Pq[:, 1], np.full(len(Pq), .6)]; t_ = Yv.isin(O, np.tile([0, 0, -1.0], (len(O), 1)), 1.2)[0]; ok = np.isfinite(t_); Q = O[ok] - np.array([[0, 0, 1.0]]) * t_[ok][:, None]
    vv, ff, _ = Y.serit(Yv, Q, .0160 * o, .0022, yuk=.0004, yum=.4, adim=.004); tek("simsek", vv, ff, YL, kopya(vv, zv, zW))
HED["simsek"] = 700
# askı tokaları
for sg in (1, -1):
    for zy in (1, -1):
        yt = (uc + .064 * o + 3 * XS ** 2) if zy > 0 else (uc + .084 * o + 2 * XS ** 2)
        q, nq = At.at(Yv, np.array([[sg * XS, yt - .014 * o, zy * .3]]), np.array([0, 0, zy * 1.0]), .5); Zt = disa(nq[0], np.array([0, 0, zy * 1.0]))[0]; Xt = nrm(np.cross(UP, Zt)[None])[0]; Yt_ = np.cross(Zt, Xt)
        vv, ff = Y.kutu(q[0] + Zt * .0045, Xt, Yt_, Zt, .0180 * o, .0140 * o, .0028, .0020); tek("toka", vv, ff, boya(vv, ff, WHK, .5, .01, yum=2), al0(vv))
HED["toka"] = 500

# ================================================================ 5) belde kalın sarı kuşak (solda düğüm + iki sarkan uç) + altında kısa koyu önlük
Ykm0 = yuzey((zv, zf), (pv, pf)); yk_ = kalca + .006 * o; zk = float(np.median(zv[np.abs(zv[:, 1] - (y_bot + .02)) < .015][:, 2]))
kv_, kf_, _, Pk, Nk = Y.halka(T, Yv, np.array([0, yk_ + .010 * o, zk]), UP, .046 * o, .0060, yuk=.0032, na=120, ic=.003); Wkm = kopya(kv_, np.r_[zv, pv], np.r_[zW, pW])
tek("kusak", kv_, kf_, boya(kv_, kf_, YL * .97, .8, .03, yum=4), Wkm); HED["kusak"] = 1400
kv2, kf2, _, _, _ = Y.halka(T, K.Yuzey(kv_, kf_), np.array([0, yk_ - .006 * o, zk]), UP, .016 * o, .0030, yuk=.0004, na=120, ic=.003); tek("kusak", kv2, kf2, boya(kv2, kf2, YL * .84, .6, .02, yum=3), kopya(kv2, kv_, Wkm))
Ykm = K.Yuzey(kv_, kf_); q, nq = At.at(Ykm, np.array([[.075 * o, yk_, .5]]), ON, .5); Zt = disa(nq[0], ON)[0]; Xt = nrm(np.cross(UP, Zt)[None])[0]; Yt_ = np.cross(Zt, Xt)
Wd = kopya(q[:1], kv_, Wkm); kn0 = q[0] + Zt * .010 * o
vv, ff = Y.kutu(kn0, Xt, Yt_, Zt, .022 * o, .020 * o, .011 * o, .009); tek("kusak", vv, ff, boya(vv, ff, YL * .93, .7, .03, yum=3), np.repeat(Wd, len(vv), 0))
for k_, (dx, ln) in enumerate(((-.006, .150), (.012, .120))):
    P0 = kn0 + Xt * dx * o - Yt_ * .012 * o; Pq = np.array([P0 + (-UP * t * ln * o + Xt * .010 * o * np.sin(t * 2.2) * (1 if k_ else -1)) for t in np.linspace(0, 1, 14)])
    Pq = np.array([p_ + Zt * max(0.0, .004 - (p_ - kn0) @ Zt) for p_ in Pq]); qq, nn_ = At.at(Yp, Pq + Zt * .05, Zt, .10); Pq[:, 2] = np.maximum(Pq[:, 2], qq[:, 2] + .006)
    vv, ff, _ = Y.supur(Pq, np.tile(Zt, (14, 1)), np.tile(Xt, (14, 1)), Y.yuvar(.0040, .030 * o, .0016) - [.0020, .015 * o]); tek("atki_uc", vv, ff, boya(vv, ff, YL * .90, .6, .02, yum=2), np.repeat(Wd, len(vv), 0))
HED["atki_uc"] = 400
for zy in (1, -1):                                                                                     # kısa önlük: kuşağın altından uyluk ortasına
    xs = np.linspace(-.072, .072, 14) * o; ys = np.linspace(yk_ - .018 * o, yk_ - .170 * o, 20); X_, Y_ = np.meshgrid(xs, ys, indexing="ij"); O = np.c_[X_.ravel(), Y_.ravel(), np.full(X_.size, zy * .6)]
    t_ = Yp.isin(O, np.tile([0, 0, -zy * 1.0], (len(O), 1)), 1.2)[0]; t_ = np.where(np.isfinite(t_), t_, np.nanmedian(np.where(np.isfinite(t_), t_, np.nan))); Q = O + np.array([0, 0, -zy * 1.0]) * t_[:, None]
    Q = Q.reshape(len(xs), len(ys), 3); Zf = Q[..., 2].copy()
    for jj in range(1, len(ys)): Zf[:, jj] = np.maximum(Zf[:, jj], Zf[:, jj - 1]) if zy > 0 else np.minimum(Zf[:, jj], Zf[:, jj - 1])
    Q[..., 2] = Zf + zy * (.0090 * o + .0040 * o * np.linspace(0, 1, len(ys))[None] + .0016 * o * np.sin(np.linspace(0, 1, len(xs))[:, None] * 9))
    if (np.cross(np.gradient(Q, axis=0), np.gradient(Q, axis=1))[..., 2] * zy).mean() < 0: Q = Q[:, ::-1]
    vg, fg = Y.levha(Q, .0030, .5); Wo = np.zeros((len(vg), T.W.shape[1])); Wo[:, bi("Hips")] = 1; tek("pelerin", vg, fg, boya(vg, fg, DK * 1.25, .7, .02, yum=4), Wo)
    vv, ff, _ = Y.supur(Q[:, -1], np.tile([0, 0, zy * 1.0], (len(xs), 1)), np.tile(UP, (len(xs), 1)), Y.yuvar(.0040, .0090 * o, .0018) - [.0016, .0045 * o]); tek("pelerin_kenar", vv, ff, DK * .9, np.repeat(Wo[:1], len(vv), 0))
HED["pelerin"] = 900

# ================================================================ 6) omuzluk: uzun kubbeli beyaz levha (gri kenar, ucunda sarı şerit, çıtçıt); onu tutan çapraz koyu kayış
fb2 = T.f[(T.kafaW[T.f] < .3).all(1)]; Yust = yuzey((T.v, fb2), (zv, zf))
def omuzluk(sd, kucuk=False):
    y_ = Y.YON[sd]; S = j[sd + "UpperArm"]; sx = abs(S[0]); NU, NV = 24, 18
    x0 = NO[1, 0] + (.060 if kucuk else .045) * o; x1 = sx + (.066 if kucuk else .090) * o
    u = np.linspace(0, 1, NU); xs = x0 + (x1 - x0) * u; qv = np.linspace(-1, 1, NV); hw_ = ((.070 + .014 * u) if kucuk else (.084 + .024 * u)) * o
    uc_ = ss(.80, 1.0, u); hw_ = hw_ * np.sqrt(np.clip(1 - uc_ ** 2 * .78, 0, 1))                                                       # uç yuvarlak
    zc = S[2] + .004 * o; X = y_ * np.repeat(xs[:, None], NV, 1); Z = zc + qv[None] * hw_[:, None]; O = np.stack([X, np.full_like(X, ny + .30), Z], 2).reshape(-1, 3)
    t = Yust.isin(O, np.tile(-UP, (len(O), 1)), .9)[0]; H = np.where(np.isfinite(t), ny + .30 - t, -9.0).reshape(NU, NV)
    clr = .0090 * o; ish = int(np.argmin(np.abs(xs - sx))); hin, hsh = H[0, NV // 2], H[ish, NV // 2]; sl = (hsh - hin) / max(sx - x0, .01)
    SL = hin + sl * (xs - x0) - (1.05 if kucuk else 1.20) * np.maximum(xs - sx + .010 * o, 0) ** 1.15
    cq = (.020 if kucuk else .028) * o; bump = (.010 if kucuk else .016) * o * np.sin(np.pi * u) ** 1.5
    hc = np.maximum(SL + clr, (H + clr + cq * qv[None] ** 2).max(1)); hc = np.maximum(g1(hc, 1.2, mode="nearest"), hc)
    Bt = hc[:, None] + bump[:, None] * (1 - qv[None] ** 2) - cq * qv[None] ** 2
    Bg = np.stack([X, Bt, Z], 2); nB = np.cross(np.gradient(Bg, axis=0), np.gradient(Bg, axis=1)); nB = nB / np.linalg.norm(nB, axis=2, keepdims=True); nB = np.where(((nB * np.array([y_ * .6, 1.0, 0])).sum(2, keepdims=True) < 0), -nB, nB)
    KAL = (.0120 if kucuk else .0150) * o; G = Bg + nB * KAL
    if (np.cross(np.gradient(G, axis=0), np.gradient(G, axis=1))[..., 1]).mean() < 0: G, Bg, nB = G[:, ::-1], Bg[:, ::-1], nB[:, ::-1]
    vg, fg = Y.levha(G, KAL, .5)
    wu = ss(.40, 1.0, np.repeat(u[:, None], NV, 1))[..., None]; Wy = kopya(Bg.reshape(-1, 3), zv, zW); Wy[:, bi("UpperChest")] += Wy[:, bi("Neck")] + Wy[:, bi("Head")]; Wy[:, [bi("Neck"), bi("Head")]] = 0
    Wy = g1(g1(Wy.reshape(NU, NV, -1), 2.0, axis=0, mode="nearest"), 1.5, axis=1, mode="nearest"); Wy = Wy / Wy.sum(2, keepdims=True)
    We_ = np.zeros_like(Wy); We_[..., bi(sd + "Shoulder")] = .76; We_[..., bi(sd + "UpperArm")] = .24; gW_ = Wy * (1 - wu) + We_ * wu
    Wl = kopya(vg, np.r_[Bg.reshape(-1, 3), G.reshape(-1, 3)], np.r_[gW_.reshape(-1, gW_.shape[2]), gW_.reshape(-1, gW_.shape[2])])
    _, ii = cKDTree(np.r_[Bg.reshape(-1, 3), G.reshape(-1, 3)]).query(vg); ii = ii % (NU * NV); iu, iv_ = ii // NV, ii % NV; ken = (iv_ <= 1) | (iv_ >= NV - 2) | (iu >= NU - 1) | (iu == 0)
    col = np.where(((iu >= NU - 5) & ~ken)[:, None], YL, boya(vg, fg, WH * 1.02, .5, .015, yum=4)); col = np.where(ken[:, None], WHK, col)
    tek("omuzluk", vg, fg, col, Wl); HED["omuzluk"] = 1800
    e0 = (np.r_[G[:, 0], G[-1, 1:-1], G[::-1, -1]] + np.r_[Bg[:, 0], Bg[-1, 1:-1], Bg[::-1, -1]]) / 2; eN0 = np.r_[nB[:, 0], nB[-1, 1:-1], nB[::-1, -1]]
    eP = Y.yumusat(Y.yeniden(e0, 100), 1.0); eN = eN0[cKDTree(e0).query(eP)[1]]; Tg = nrm(np.gradient(eP, axis=0)); eN = nrm(eN - Tg * (eN * Tg).sum(1)[:, None]); eO = nrm(np.cross(Tg, eN))
    eO = np.where(((eO * (eP - G[NU // 3, NV // 2])).sum(1) < 0)[:, None], -eO, eO)
    vv, ff, _ = Y.supur(eP, eN, eO, Y.yuvar(KAL * 1.25, .011 * o, KAL * .55, 4) - [KAL * .62, .0045 * o])
    tek("omuzluk_kenar", vv, ff, WHK * .95, kopya(vv, vg, Wl)); HED["omuzluk_kenar"] = 600
    k0 = int(NU * .72); P_ = G[k0, int(NV * .80)]; nq = nB[k0, int(NV * .80)]; vv, ff = At.cit(P_ + nq * .0006, nq, .0075 * o, .0030); tek("omuzluk", vv, ff, MT, kopya(vv, vg, Wl))
    return vg, fg, Wl, G
OMv, OMf, OMW, OMG = omuzluk("Left")
# kayış: sol askının önünden sağ koltuğa, arkada da aynı
Ykay = yuzey((zv, zf), (OMv, OMf))
for zy in (1, -1):
    yt = (uc + .064 * o + 3 * XS ** 2) if zy > 0 else (uc + .084 * o + 2 * XS ** 2)
    p0 = np.array([XS + .006 * o, yt - .006 * o]); pm = np.array([-.020 * o, gy - .010 * o]); p1 = np.array([-.140 * o, kolt - .040 * o]); tt = np.linspace(0, 1, 60)
    XY = ((1 - tt) ** 2)[:, None] * p0 + (2 * tt * (1 - tt))[:, None] * pm + (tt ** 2)[:, None] * p1; O = np.c_[XY[:, 0], XY[:, 1], np.full(60, zy * .6)]
    t_ = Ykay.isin(O, np.tile([0, 0, -zy * 1.0], (60, 1)), .9)[0]; ok = np.isfinite(t_); Pq = O[ok] + np.array([0, 0, -zy * 1.0]) * t_[ok][:, None]
    vv, ff, _ = Y.serit(Ykay, Pq, .020 * o, .0032, yuk=.0010 + .0024 * 0); tek("kayis", vv, ff, boya(vv, ff, ST, .5, .02, yum=2), kopya(vv, zv, zW))
HED["kayis"] = 700

def say_yaz(ad):
    ag = {}
    for p in T.parca:
        if not np.isfinite(p["v"]).all(): print("SONLU DEĞİL", p["ad"], int((~np.isfinite(p["v"])).any(1).sum()))
        ag[p["ad"]] = ag.get(p["ad"], 0) + len(p["f"])
    print(ad, "üçgen", sum(ag.values()), sorted(ag.items(), key=lambda q: -q[1])[:20]); T.sade(HED)
    os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); T.yaz(ad + "_" + g, "ozgun"); print("YAZILDI", ad, g)
TEMEL0 = list(T.parca)
say_yaz("set_anbu_kumo")

# ---- Çeşit 2 (Teisatsu): sağ omuza küçük omuzluk, üst kollarda üçer sarı şerit, sağ uylukta bej bant + çanta
T.parca = list(TEMEL0)
omuzluk("Right", kucuk=True)
Ykol = K.Yuzey(iv, Yi_f)
for sd in Y.YON:
    a, b = j[sd + "UpperArm"], j[sd + "LowerArm"]; e = nrm((b - a)[None])[0]
    for s_ in (.52, .62, .72):
        vv, ff, _, _, _ = Y.halka(T, Ykol, a + (b - a) * s_, e, .0140 * o, .0022, yuk=.0006, na=36, ic=.002); tek("kol_serit", vv, ff, YL, kopya(vv, iv, iW))
HED["kol_serit"] = 500
a, b = j["RightUpperLeg"], j["RightLowerLeg"]; e = nrm((b - a)[None])[0]
vv, ff, _, _, _ = Y.halka(T, Yp, a + (b - a) * .45, e, .030 * o, .0036, yuk=.0020, na=48, yum=2.0, ic=.002); tek("bant", vv, ff, boya(vv, ff, BEJ * .92, .5, .02, yum=2), kopya(vv, pv, pW))
mer = a + (b - a) * .45; q, nq = At.at(Yp, (mer + np.array([-.3, 0, -.01 * o]))[None], np.array([-1.0, 0, 0]), .02); Zt = nrm((nq[0] * [1, 0, 1])[None])[0]; Yt_ = nrm((-e - Zt * (-e @ Zt))[None])[0]; Xt = np.cross(Yt_, Zt)
Wes = kopya(q[:1], pv, pW); vv, ff = Y.kutu(q[0] + Zt * .018 * o, Xt, Yt_, Zt, .032 * o, .046 * o, .014 * o, .006); tek("esya", vv, ff, boya(vv, ff, DK * 1.6, .6, .02, yum=3), np.repeat(Wes, len(vv), 0))
vv, ff = Y.kutu(q[0] + Zt * .0325 * o + Yt_ * .024 * o, Xt, Yt_, Zt, .033 * o, .020 * o, .0030, .0020); tek("esya", vv, ff, boya(vv, ff, DK * 1.3, .6, .02, yum=3), np.repeat(Wes, len(vv), 0))
vv, ff = Y.kutu(q[0] + Zt * .0358 * o + Yt_ * .009 * o, Xt, Yt_, Zt, .0055 * o, .0040 * o, .0016, .0012); tek("esya", vv, ff, MT, np.repeat(Wes, len(vv), 0)); HED["esya"] = 500
say_yaz("set_anbu_kumo_2")

# ---- Çeşit 3 (Taichō): omuzlardan diz üstüne inen sarı kenarlı beyaz uzun pelerin (omuzluğun altından)
T.parca = [p_ for p_ in TEMEL0 if not (p_["ad"] == "toka" and p_["v"][:, 2].mean() < zn - .03)]            # arkadaki askı tokaları pelerinin altında kalır (kumaştan taşıyordu)
hwp = (T.kolW < .2) & (T.kafaW < .3); fbp = T.f[hwp[T.f].all(1)]
Ysrt = yuzey((T.v, fbp), (zv, zf), (pv, pf), (kv_, kf_))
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
def pelerin(Amax_d, rside, hem, NY, kal, renk, ad_, acil=.0, ara=.0100, y_ust=None, serit=None):
    Amax = np.radians(Amax_d); NA = 41; A = np.linspace(-Amax, Amax, NA); dA = np.stack([np.sin(A), 0 * A, -np.cos(A)], 1)
    rtop = (zc0 - zyb - .004) + (rside - (zc0 - zyb - .004)) * ss(0, 1, np.abs(A) / Amax) ** .8
    Pt = np.c_[dA[:, 0] * rtop, np.full(NA, ny), zc0 + dA[:, 2] * rtop]; qt, _ = At.at(Ysrt, Pt, UP, .30)
    y0k = ny + .004 * o if y_ust is None else y_ust; qt[:, 1] = np.maximum(qt[:, 1], y0k - .080 * o * ss(.40, 1.0, np.abs(A) / Amax)) + .004
    from scipy.ndimage import maximum_filter1d as mx1; qt[:, 1] = g1(mx1(qt[:, 1], 5, mode="nearest"), 1.5, mode="nearest")             # askıların üstünde sivri uç olmasın: üst kenar yumuşak örtü
    hm = hem(A / Amax); u = np.linspace(0, 1, NY); RR = np.zeros((NY, NA)); YY = qt[:, 1][None] + (hm - qt[:, 1])[None] * u[:, None]
    for i in range(NY):
        mer = np.c_[np.zeros(NA), YY[i], np.full(NA, zc0)]; qo, _ = At.at(Ysrt, mer, dA, .50); RR[i] = ((qo - mer) * dA).sum(1)
    r0 = ((qt - np.c_[np.zeros(NA), qt[:, 1], np.full(NA, zc0)]) * dA).sum(1); dd_ = (YY[0][None] - YY)
    RH = np.stack([gergin(dd_[:, k], np.maximum(RR[:, k], 0), r0[k]) for k in range(NA)], 1); RS = g1(RH, 1.4, axis=1, mode="nearest")
    RR = np.maximum(RS, RH - .004 * o) + ara * o + acil * o * u[:, None] ** 1.6
    kv = ss(.10, 1.0, u)[:, None] ** 1.3 * (.0070 * np.sin(A * 6.5 + .5 + .6 * u[:, None]) + .0035 * np.sin(A * 11 + 1.7 - .8 * u[:, None]) + .0015 * np.sin(A * 17 + .2)) * o * min(1, (YY[0, 0] - hm.mean()) / (.5 * o))
    RR = g1(g1(RR + kv, 1.0, axis=0, mode="nearest"), .8, axis=1, mode="nearest"); G = np.stack([dA[None, :, 0] * RR, YY, zc0 + dA[None, :, 2] * RR], 2); G[0] = qt + np.c_[dA[:, 0], np.zeros(NA), dA[:, 2]] * .003 + UP * .004
    G[1] = (G[0] * .35 + G[2] * .65); vg, fg = Y.levha(G, kal, .5); Wg = pel_agirlik(vg); col = boya(vg, fg, renk, .75, .03, yum=6)
    if serit is not None:
        _, ii = cKDTree(G.reshape(-1, 3)).query(vg); iu = ii // NA; dy = np.take_along_axis(YY, np.minimum(iu, NY - 1)[None], 0)[0] if False else (vg[:, 1] - np.interp(np.arctan2(vg[:, 0], -(vg[:, 2] - zc0)), A, hm))
        col = np.where((dy < serit[1])[:, None], serit[0], col)
    tek(ad_, vg, fg, col, Wg)
    tg = lambda k: np.tile(nrm(np.array([[np.cos(A[k]), 0, np.sin(A[k])]])), (NY, 1))
    for P, N, B_ in ((G[-1], dA, np.tile(UP, (NA, 1))), (G[:, 0], np.tile(dA[0], (NY, 1)), tg(0)), (G[:, -1], np.tile(dA[-1], (NY, 1)), tg(-1))):
        vv, ff, _ = Y.supur(P, N, B_, Y.yuvar(.0050, .0120 * o, .0022) - [.0018, .0060 * o]); tek("pelerin_kenar", vv, ff, (serit[0] if serit is not None else renk) * .85, pel_agirlik(vv))
    P0 = Y.yumusat(G[0] + (G[1] - G[0]) * .15, 1.5); T0 = nrm(np.gradient(P0, axis=0)); N0 = nrm(np.cross(np.gradient(G, axis=0)[0], np.gradient(G, axis=1)[0])); N0 = np.where(((N0 * dA).sum(1) < 0)[:, None], -N0, N0)
    vv, ff, _ = Y.supur(P0, N0, nrm(np.cross(N0, T0)), Y.yuvar(.0090, .0150 * o, .0040) - [.0030, .0075 * o]); tek("pelerin_kenar", vv, ff, renk * .92, pel_agirlik(vv))       # üstte kıvrık kenar
    return G, A, dA, RR, YY, vg, fg
pelerin(70, .150 * o, lambda a: diz + .075 * o + .040 * o * a ** 2, 52, .0036, WH * .97, "pelerin", acil=.030, ara=.0045, y_ust=ny - .010 * o, serit=(YL, .045 * o)); HED["pelerin"] = 3800
say_yaz("set_anbu_kumo_3")
print("BITTI set_anbu_kumo", g)
