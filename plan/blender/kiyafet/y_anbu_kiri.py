"""set_anbu_kiri (+ _2 Oinin Teisatsu, _3 Taichō): Kiri ANBU takımı, EN BAŞTAN (2026-12-27). Kaynak: oyundaki eski elle model (set_el_az.gd _kiri / _var_kiri,
eski görüntü _tmp/kiyafet_bl/gor/kiri_eski.jpg) + anime (refs/kiyafet/anbu/Kirigakure_Anbu.png, Shippuden 90: boynu saran kalın indirilmiş kapüşon, koyu pelerin,
gri göğüs zırhı, köşeli gri omuz levhaları).
Tasarım: koyu boğazlı uzun kollu üst (kol kırışığı kumaş benzetiminden); önkolda dirsekten bileğe kalın koyu gri sargı, eldiven eski dosyadan; gri göğüs zırhı
(geniş ön ve arka levha, omuzdan askı, kol altında derin, yanda yarık + iki kayış) ve altında iki karın lamı (alttaki üsttekinin kenarına biner); omuz başında düz
köşeli gri levhalar (dış kenarı rulolu); belde koyu kemer + gri su matarası; bol koyu pantolon, baldırda koyu gri sargı, sağ uylukta iki bej bant + çanta.
Çeşit 1: omuzdan dize inen koyu pelerin (levhaların altından geçer, kumaş zinciri "pelerin") + boynu saran kalın indirilmiş kapüşon, sırtta kapüşon torbası.
Çeşit 2 (Oinin Teisatsu): pelerin ve kapüşon yok; zırhın üstünden önde ve arkada çapraz iki kayış, kemerin önünde ve arkasında kısa koyu önlük ("pelerin" zinciri).
Çeşit 3 (Taichō): çeşit 1 + omuzları ve levhaları örten ikinci kısa pelerin.
Ayakkabıyı ayak_bak takar. Eski ağdan köşe alınmaz (eldiveni oz_bitir eski dosyadan alır).
python y_anbu_kiri.py <m|f>  → ozgun/set_anbu_kiri_<g>.bin, set_anbu_kiri_2_<g>.bin, set_anbu_kiri_3_<g>.bin   sonra oz_bitir.py + ayak_bak.py"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, kit as K, yeni as Y, takim as TK
from kit import ss, nrm
from atolye import At
from scipy.ndimage import gaussian_filter1d as g1
from scipy.spatial import cKDTree
g = sys.argv[1] if len(sys.argv) > 1 else "m"; T = Y.Terzi("anbu_kiri", g); o = T.o; j = T.j; er = g == "m"; AD = T.P.ad; bi = AD.index
UP, ON = np.array([0, 1.0, 0]), np.array([0, 0, 1.0])
DK = np.array([.150, .150, .160]); PANT = np.array([.135, .135, .145]); RB = np.array([.200, .200, .220]); AR = np.array([.500, .500, .520]); ARK = AR * .62
WR = np.array([.260, .260, .280]); ST = np.array([.100, .100, .110]); BEJ = np.array([.860, .840, .780]); MT = np.array([.56, .57, .60]); KOYU = np.array([.150, .150, .160])
MANTO = np.array([.260, .260, .280])
boya = lambda v, f, c, cu=.9, le=.03, ol=.16, yum=8, e0=.0016: TK.boya(v, f, c, cukur=cu, leke=le, olcek=ol, yum=yum, e0=e0)[:, :3]
kalca = j["Hips"][1]; uc = j["UpperChest"][1]; ny = j["Neck"][1]; zn = j["Neck"][2]; diz = j["LeftLowerLeg"][1]; ay = j["LeftFoot"][1]; gy = j["Chest"][1]
HED = {}
XS, WS = (.094 if er else .088) * o, .054 * o                                                         # zırh askısı: omzun ortasından geçer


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



# ================================================================ 1) koyu boğazlı uzun kollu üst (kol kırışığı Blender kumaş benzetiminden; kol ağzı önkol sargısının altında)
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

# ================================================================ 2) önkolda dirsekten bileğe kalın koyu gri sargı (eldivenin ağzına girer)
Ykol = K.Yuzey(T.v, T.f[(T.kolW[T.f] > .6).all(1)])
for sd, y_ in Y.YON.items():
    b, c = j[sd + "LowerArm"], j[sd + "Hand"]; ef = nrm((c - b)[None])[0]; n_ = 13
    for i in range(n_):
        s_ = 2.02 - (i + .5) * (2.02 - 1.08) / n_; e1 = (.14, -.11)[i % 2]
        sb_ = abs(s_ - bilek) < .045; vv, ff, _, _, _ = Y.halka(T, Ykol if s_ > bilek + .01 else Yi, b + (c - b) * (s_ - 1), ef, .0190 * o, .0024, yuk=.0016 + .00045 * i + .0030 * sb_ + .0040 * (s_ > bilek + .01), na=26, egim=(e1, .04), ic=.003)
        tek("kol_sargi", vv, ff, WR * (1.0 - .07 * (i % 2)), kopya(vv, np.r_[iv, T.v], np.r_[iW, T.W]))

# ================================================================ 3) bol koyu pantolon + baldırda koyu gri sargı + sağ uylukta iki bej bant ve çanta + belde koyu kemer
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
a, b = j["RightUpperLeg"], j["RightLowerLeg"]; e = nrm((b - a)[None])[0]
for s_ in (.42, .53):
    vv, ff, _, _, _ = Y.halka(T, Yp, a + (b - a) * s_, e, .020 * o, .0036, yuk=.0040, na=48, yum=2.0, ic=.002); tek("bant", vv, ff, boya(vv, ff, BEJ * .92, .5, .02, yum=2), kopya(vv, pv, pW))
mer = a + (b - a) * .48; q, nq = At.at(Yp, (mer + np.array([-.3, 0, -.01 * o]))[None], np.array([-1.0, 0, 0]), .02); Zt = nrm((nq[0] * [1, 0, 1])[None])[0]; Yt_ = nrm((-e - Zt * (-e @ Zt))[None])[0]; Xt = np.cross(Yt_, Zt)
Wes = kopya(q[:1], pv, pW); vv, ff = Y.kutu(q[0] + Zt * .016 * o, Xt, Yt_, Zt, .032 * o, .046 * o, .014 * o, .006); tek("esya", vv, ff, boya(vv, ff, KOYU * 1.2, .6, .02, yum=3), np.repeat(Wes, len(vv), 0))
vv, ff = Y.kutu(q[0] + Zt * .0305 * o + Yt_ * .024 * o, Xt, Yt_, Zt, .033 * o, .020 * o, .0030, .0020); tek("esya", vv, ff, boya(vv, ff, KOYU, .6, .02, yum=3), np.repeat(Wes, len(vv), 0))
vv, ff = Y.kutu(q[0] + Zt * .0338 * o + Yt_ * .009 * o, Xt, Yt_, Zt, .0055 * o, .0040 * o, .0016, .0012); tek("esya", vv, ff, MT, np.repeat(Wes, len(vv), 0)); HED["esya"] = 500
yk_ = kalca - .020 * o; zk = float(np.median(pv[np.abs(pv[:, 1] - yk_) < .012][:, 2]))
kv_, kf_, _, Pk, Nk = Y.halka(T, Yp, np.array([0, yk_, zk]), UP, .026 * o, .0046, yuk=.0010, na=112, ic=.002); tek("kemer", kv_, kf_, boya(kv_, kf_, ST * 1.4, .6, .02, yum=4), kopya(kv_, pv, pW)); HED["kemer"] = 1200
Ykm = K.Yuzey(kv_, kf_); q, nq = At.at(Ykm, np.array([[0, yk_, .5]]), ON, .5); Zt = disa(nq[0], ON)[0]; Xt = nrm(np.cross(UP, Zt)[None])[0]; Yt_ = np.cross(Zt, Xt)
vv, ff = Y.kutu(q[0] + Zt * .0046, Xt, Yt_, Zt, .0220 * o, .0170 * o, .0032, .0024); tek("toka", vv, ff, boya(vv, ff, MT, .4, .01, yum=2), kopya(vv, pv, pW))
vv, ff = Y.kutu(q[0] + Zt * .0070, Xt, Yt_, Zt, .0130 * o, .0085 * o, .0014, .0010); tek("toka", vv, ff, MT * .55, kopya(vv, pv, pW))
# kemerin solunda gri su matarası (eski tasarım)
qk, nk_ = At.at(Ykm, np.array([[.092 * o, yk_, .5]]), ON, .5); nkf = disa(nk_[0], ON)[0]; HK = .070 * o; R1 = .022 * o; sk = np.linspace(0, 1, 40)
rk = np.maximum(R1 * np.sqrt(np.clip(1 - ((sk - .30) / .30) ** 2, 0, 1)), .66 * R1 * np.sqrt(np.clip(1 - ((sk - .74) / .17) ** 2, 0, 1))); rk = np.where((sk > .86) & (sk < .99), np.maximum(rk, .24 * R1), rk); rk[0] = rk[-1] = .0004
axk = nrm(np.array([[-.05, 1.0, .10]]))[0]; ck = qk[0] + nkf * (R1 + .006 * o) - axk * HK * .95; Wkb = kopya(qk[:1], pv, pW)
vv, ff = torna(ck, axk, sk * HK, rk, 22); tek("matara", vv, ff, boya(vv, ff, AR * .80, .5, .03, yum=3), np.repeat(Wkb, len(vv), 0)); HED["matara"] = 500
vv, ff = At.fitil(np.stack([qk[0] + nkf * .004 + UP * .004 * o * k_ for k_ in np.linspace(0, 1, 2)] + [ck + axk * HK * .92 + nkf * .002]), np.tile(nkf, (3, 1)), .0024 * o)[:2]; tek("matara", vv, ff, ST, np.repeat(Wkb, len(vv), 0))

# ================================================================ 4) GRİ GÖĞÜS ZIRHI: geniş ön ve arka levha + omuz askısı + yan yarık; altında iki karın lamı
hw = T.W[:, bi("Head")] < .25; fb = T.f[hw[T.f].all(1)]; gv, gf, gk, gW = K.ayikla(T.v, fb, T.kolW[:, None], T.W.astype(float)); sec = [k for k, x in enumerate(AD) if x.startswith("J_Sec")]
gW = gW.copy(); gW[:, bi("UpperChest")] += gW[:, sec].sum(1); gW[:, sec] = 0; Yg = K.Yuzey(gv, gf); gk = gk[:, 0]
y_l = gy - .120 * o; y_bot = kalca + .004 * o; lh = (y_l - y_bot) / 2
on_ = lambda A: ss(-.5, .5, np.cos(A))
pay = lambda y, A: (.0165 + (.003 + .006 * on_(A)) * ss(uc, y_l + .06, y) - .0060 * np.sin(A) ** 2 * ss(uc - .16, uc - .06, y)) * o
B = T.govde_boru(y_l - .03, uc + .02, pay, sark=.05)
m_ = (np.abs(np.abs(T.v[:, 0]) - XS) < WS / 2 + .012) & (T.kolW < .3) & (T.kafaW < .3); cap = T.v[m_, 1].max() + .030 * o
def alan_y(p):
    d, fi, w = Yg.isaretli(p, 8); a_ = Yg.al(gk, fi, w); ofs = (.0165 - .0035 * ss(uc - .01, uc + .05 * o, p[:, 1])) * o
    return np.maximum(Y.smin(d - ofs * (1 - .05 * a_), T.boru_uzak(p, B), .012), p[:, 1] - cap)
v0, f0 = K.sdf_ag(alan_y, [-.34, y_l - .03, -.27], [.34, cap + .03, .31], h=.0090, yum=1.6, duz=6); v0, f0 = K.en_buyuk(v0, f0); Y0 = K.Yuzey(v0, f0)
yt_on, yt_ar = uc + .030 * o, uc + .048 * o
def ust_kenar(p):
    """askıların arasında levhanın düz üst kenarı (önde göğsün üstünü örter); askının dışında kenar kol oyuğuna iner"""
    ax = np.abs(p[:, 0]); yt = yt_ar + (yt_on - yt_ar) * ss(-.03, .03, p[:, 2] - zn); yt = yt - 1.4 * np.maximum(ax - (XS + WS / 2 - .004 * o), 0)
    return smax(yt - p[:, 1], WS / 2 - np.abs(ax - XS), .011)
v, f = K.kes(v0, f0, ust_kenar(v0)); v, f = K.kes(v, f, v[:, 1] - y_l); v, f = K.kes(v, f, kol_oyuk(v, -.010 * o, .088 * o)); v, f = K.en_buyuk(v, f)
kol_l = [l for l in K.donguler(f) if np.abs(v[l][:, 0]).mean() > .09 and v[l][:, 1].mean() > y_l + .08]; kolt = float(min(v[l][:, 1].min() for l in kol_l)) if kol_l else uc - .06
zs = float(np.median(v0[np.abs(v0[:, 1] - (kolt - .05)) < .01][:, 2])); ys0 = y_l + .022 * o; GW = .020 * o
yarik = lambda p: np.maximum(np.maximum(np.maximum(np.abs(p[:, 2] - zs) - GW / 2, ys0 - p[:, 1]), p[:, 1] - (kolt + .010)), .07 - np.abs(p[:, 0]))
v, f = K.kes(v, f, yarik(v)); v, f = K.en_buyuk(v, f); v = K.kenar_duz(v, f, sig=.011)
print("ZIRH köşe", len(v), "koltuk y %.3f" % kolt, "yarık z %.3f" % zs, "döngü", sorted([len(l) for l in K.donguler(f)])[::-1])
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
n = K.normaller(v, f); yc_ = gy - .010 * o; aa = np.abs(np.arctan2(v[:, 0], v[:, 2] - zs))
v = K.duzle(v + n * ((-.0016 * np.exp(-((v[:, 1] - yc_) / (.009 * o)) ** 2) * ss(1.2, .9, aa)) * o)[:, None], f, 1)   # göğüs altında tek yatay oluk (önde dikey oluk + leke boyası karın kası gibi görünüyordu)
from scipy.ndimage import gaussian_filter as gf2
for zy in (1, -1):                                                                                      # sert levha: önde ve arkada yüzeyi dikey yönde düzleştir (vücudun kas çizgisini izlemesin)
    gx = np.linspace(-.20, .20, 81); gyy = np.linspace(y_l - .01, cap + .01, 90); GX, GY = np.meshgrid(gx, gyy, indexing="ij"); O = np.c_[GX.ravel(), GY.ravel(), np.full(GX.size, zy * .6)]
    t_ = Y0.isin(O, np.tile([0, 0, -zy * 1.0], (len(O), 1)), 1.2)[0].reshape(GX.shape); ok = np.isfinite(t_); Zg = np.where(ok, zy * .6 - zy * t_, 0.0)
    wgt = gf2(ok.astype(float), (1.0, 4.0)); Zs = gf2(np.where(ok, Zg, 0), (1.0, 4.0)) / np.maximum(wgt, 1e-6); D = np.where(ok & (wgt > .5), Zs - Zg, 0.0)
    from scipy.interpolate import RegularGridInterpolator as RGI
    nz = K.normaller(v, f)[:, 2] * zy; k = nz > .35; dz = RGI((gx, gyy), D, bounds_error=False, fill_value=0)(v[k][:, :2]); v[k, 2] += np.maximum(dz * zy, 0) * zy * ss(.35, .65, nz[k])
v = K.duzle(v, f, 1)
Wv = al0(v); Yv = K.Yuzey(v, f); zv, zf, zW = v.copy(), f.copy(), Wv
V2, F2, src, ast = K.kenarla(v, f, .0070, .026, adim=3); tek("zirh", V2, F2, np.where((ast > .6)[:, None], ARK * .75, boya(v, f, AR, .5, .012)[src]), Wv[src]); HED["zirh"] = 6000
kenar_biye(zv, zf, Yv, zW, ARK, .0062, .0090, "zirh_kenar"); HED["zirh_kenar"] = 600
# askı tokaları + yan yarığı bağlayan iki kayış
for sg in (1, -1):
    for zy, yt in ((1, yt_on), (-1, yt_ar)):
        q, nq = At.at(Yv, np.array([[sg * XS, yt - .014 * o, zy * .3]]), np.array([0, 0, zy * 1.0]), .5); Zt = disa(nq[0], np.array([0, 0, zy * 1.0]))[0]; Xt = nrm(np.cross(UP, Zt)[None])[0]; Yt_ = np.cross(Zt, Xt)
        m0 = q[0] + Zt * .0050; vv, ff = Y.kutu(m0, Xt, Yt_, Zt, .0200 * o, .0160 * o, .0030, .0022); tek("toka", vv, ff, boya(vv, ff, AR * 1.06, .5, .01, yum=2), al0(vv))
        vv, ff = Y.kutu(m0 + Zt * .0018, Xt, Yt_, Zt, .0130 * o, .0060 * o, .0022, .0012); tek("toka", vv, ff, ARK * .55, al0(vv))
    for yy in (ys0 + .026 * o, ys0 + .080 * o):
        q, nq = At.at(Yv, np.array([[sg * .4, yy, zs]]), np.array([sg * 1.0, 0, 0]), .5); Zt = disa(nq[0], np.array([sg * 1.0, 0, 0]))[0]; Xt = nrm(np.cross(UP, Zt)[None])[0]; Yt_ = np.cross(Zt, Xt)
        vv, ff = Y.kutu(q[0] + Zt * .0028, Xt, Yt_, Zt, GW / 2 + .016 * o, .0075 * o, .0020, .0015); tek("yan_kayis", vv, ff, ST, al0(vv))
        vv, ff = Y.kutu(q[0] + Zt * .0050, Xt, Yt_, Zt, .0070 * o, .0090 * o, .0015, .0010); tek("yan_toka", vv, ff, MT * .9, al0(vv))
HED["toka"] = 600
# iki karın lamı: alttaki biraz daha dışta, üst kenarı üsttekinin alt kenarına biner
LMv, LMf, LMW = [], [], []
for i in range(2):
    ytop = y_l + .012 * o - lh * i; ybot = y_l - lh * (i + 1); ofs_i = (.0185 + .0030 * i) * o
    Bl = T.govde_boru(ybot - .03, ytop + .03, lambda y, A, q_=ofs_i: q_ + .002 * o, sark=.02)
    def alan_l(p, q_=ofs_i, B_=Bl): d, fi, w = Yg.isaretli(p, 8); return Y.smin(d - q_, T.boru_uzak(p, B_), .010)
    v, f = K.sdf_ag(alan_l, [-.34, ybot - .03, -.27], [.34, ytop + .03, .31], h=.0080, yum=1.4, duz=5); v, f = K.kes(v, f, ytop - v[:, 1]); v, f = K.kes(v, f, v[:, 1] - ybot); v, f = K.en_buyuk(v, f); v = K.kenar_duz(v, f, sig=.008)
    n = K.normaller(v, f); hh = (v[:, 1] - ybot) / (ytop - ybot); v = K.duzle(v + n * ((.0016 * (1 - hh)) * o)[:, None], f, 1)   # altı biraz kabarık
    W = halka_agirligi(v, K.agirlik(v, f, Yg, gW, 12), kolt); Yl = K.Yuzey(v, f)
    V2, F2, src, ast = K.kenarla(v, f, .0060, .020, adim=3); tek("lam", V2, F2, np.where((ast > .6)[:, None], ARK * .75, boya(v, f, AR * (.95 - .04 * i), .5, .012)[src]), W[src]); HED["lam"] = 2200
    kenar_biye(v, f, Yl, W, ARK * .85, .0058, .0080, "zirh_kenar", lambda P: P[:, 1].mean() < (ytop + ybot) / 2)
    LMv.append(v); LMf.append(f + sum(len(x) for x in LMv[:-1])); LMW.append(W)
LMv, LMf, LMW = np.concatenate(LMv), np.concatenate(LMf), np.concatenate(LMW)

# ================================================================ 5) omuz başında düz köşeli gri levhalar (dış kenarı rulolu)
fb2 = T.f[(T.kafaW[T.f] < .3).all(1)]; Yust = K.Yuzey(np.r_[T.v, zv], np.r_[fb2, zf + len(T.v)])
NU, NV = 22, 16; PLv, PLf, PLW = [], [], []; KAL_L = .0150 * o
for sd, y_ in Y.YON.items():
    S = j[sd + "UpperArm"]; sx = abs(S[0]); x0 = NO[1, 0] + .066 * o; x1 = sx + .072 * o
    u = np.linspace(0, 1, NU); xs = x0 + (x1 - x0) * u; qv = np.linspace(-1, 1, NV); hw_ = (.076 + .010 * u) * o; zc = S[2] + .004 * o
    X = y_ * np.repeat(xs[:, None], NV, 1); Z = zc + qv[None] * hw_[:, None]; O = np.stack([X, np.full_like(X, ny + .30), Z], 2).reshape(-1, 3)
    t = Yust.isin(O, np.tile(-UP, (len(O), 1)), .9)[0]; H = np.where(np.isfinite(t), ny + .30 - t, -9.0).reshape(NU, NV)
    clr = .0080 * o; ish = int(np.argmin(np.abs(xs - sx))); hin, hsh = H[0, NV // 2], H[ish, NV // 2]; sl = (hsh - hin) / max(sx - x0, .01)
    SL = hin + sl * (xs - x0) - .20 * np.maximum(xs - sx, 0)
    cq = .011 * o; hc = np.maximum(SL + clr, (H + clr + cq * qv[None] ** 2).max(1)); hc = np.maximum(g1(hc, 1.2, mode="nearest"), hc)
    Bt = hc[:, None] - cq * qv[None] ** 2
    Bg = np.stack([X, Bt, Z], 2); nB = np.cross(np.gradient(Bg, axis=0), np.gradient(Bg, axis=1)); nB = nB / np.linalg.norm(nB, axis=2, keepdims=True); nB = np.where((nB[..., 1:2] < 0), -nB, nB)
    G = Bg + nB * KAL_L
    if (np.cross(np.gradient(G, axis=0), np.gradient(G, axis=1))[..., 1]).mean() < 0: G, Bg, nB = G[:, ::-1], Bg[:, ::-1], nB[:, ::-1]
    vg, fg = Y.levha(G, KAL_L, .5)
    wu = ss(.45, 1.0, np.repeat(u[:, None], NV, 1))[..., None]; Wy = kopya(Bg.reshape(-1, 3), zv, zW); Wy[:, bi("UpperChest")] += Wy[:, bi("Neck")] + Wy[:, bi("Head")]; Wy[:, [bi("Neck"), bi("Head")]] = 0
    Wy = g1(g1(Wy.reshape(NU, NV, -1), 2.0, axis=0, mode="nearest"), 1.5, axis=1, mode="nearest"); Wy = Wy / Wy.sum(2, keepdims=True)
    We_ = np.zeros_like(Wy); We_[..., bi(sd + "Shoulder")] = .85; We_[..., bi(sd + "UpperArm")] = .15; gW_ = Wy * (1 - wu) + We_ * wu
    Wl = kopya(vg, np.r_[Bg.reshape(-1, 3), G.reshape(-1, 3)], np.r_[gW_.reshape(-1, gW_.shape[2]), gW_.reshape(-1, gW_.shape[2])])
    _, ii = cKDTree(np.r_[Bg.reshape(-1, 3), G.reshape(-1, 3)]).query(vg); ii = ii % (NU * NV); iu, iv_ = ii // NV, ii % NV; ken = (iu >= NU - 2) | (iv_ <= 1) | (iv_ >= NV - 2)
    tek("plaka", vg, fg, np.where(ken[:, None], ARK, boya(vg, fg, AR * 1.08, .6, .03, yum=4)), Wl); HED["plaka"] = 1500; PLv.append(vg); PLf.append(fg + sum(len(x) for x in PLv[:-1])); PLW.append(Wl)
    eP = Y.yumusat((G[-1] + Bg[-1]) / 2 + nrm(G[-1] - G[-2]) * .0010, 1.0); tg = nrm(np.gradient(eP, axis=0)); nn_ = nrm(np.cross(tg, UP) * (1 if (np.cross(tg, UP)[:, 0] * y_).mean() > 0 else -1))
    vv, ff, _ = Y.supur(eP, nn_, nrm(np.cross(nn_, tg)), Y.yuvar(.0170 * o, .0170 * o, .0078 * o, 4) - [.0090 * o, .0085 * o]); tek("plaka_rulo", vv, ff, ARK * .9, kopya(vv, vg, Wl)); HED["plaka_rulo"] = 500
PLv, PLf, PLW = np.concatenate(PLv), np.concatenate(PLf), np.concatenate(PLW)

def say_yaz(ad):
    ag = {}
    for p in T.parca:
        if not np.isfinite(p["v"]).all(): print("SONLU DEĞİL", p["ad"], int((~np.isfinite(p["v"])).any(1).sum()))
        ag[p["ad"]] = ag.get(p["ad"], 0) + len(p["f"])
    print(ad, "üçgen", sum(ag.values()), sorted(ag.items(), key=lambda q: -q[1])[:20]); T.sade(HED)
    os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); T.yaz(ad + "_" + g, "ozgun"); print("YAZILDI", ad, g)
TEMEL0 = list(T.parca)


# ================================================================ PELERİN (omuz tepesinden aşağı gergin kumaş) + KAPÜŞON
hwp = (T.kolW < .2) & (T.kafaW < .3); fbp = T.f[hwp[T.f].all(1)]
def yuzey(*L):
    V, F, n0 = [], [], 0
    for v_, f_ in L: V.append(v_); F.append(f_ + n0); n0 += len(v_)
    return K.Yuzey(np.concatenate(V), np.concatenate(F))
Ysrt = yuzey((T.v, fbp), (zv, zf), (LMv, LMf), (pv, pf), (kv_, kf_))
zc0 = j["Chest"][2]; zyb = NO[1, 2] - .016 * o
def govde_halka(vv):
    dort = [bi(x) for x in ("Hips", "Spine", "Chest", "UpperChest")]; tm = (T.kolW < .1) & (T.kafaW < .1) & (T.bacW < .3)
    Wt = T.W[:, dort].copy(); Wt[:, 3] += T.W[:, sec].sum(1); Wt = Wt / np.maximum(Wt.sum(1, keepdims=True), 1e-6); ys = np.linspace(kalca - .12, uc + .06, 48); H = np.full((len(ys), 4), np.nan)
    for i, y in enumerate(ys):
        k = tm & (np.abs(T.v[:, 1] - y) < .018)
        if k.sum() > 5: H[i] = Wt[k].mean(0)
    ok = ~np.isnan(H[:, 0]); H = np.stack([np.interp(ys, ys[ok], H[ok, c]) for c in range(4)], 1); H = g1(H, 1.5, axis=0, mode="nearest")
    R = np.zeros((len(vv), T.W.shape[1])); R[:, dort] = np.stack([np.interp(vv[:, 1], ys, H[:, c]) for c in range(4)], 1); return R / R.sum(1, keepdims=True)
PEL_LEV = False
def pel_agirlik(vv):
    m = ss(uc - .070 * o, uc + .010 * o, vv[:, 1])[:, None]; kv0, kW0 = (np.r_[zv, PLv], np.r_[zW, PLW]) if PEL_LEV else (zv, zW); W = govde_halka(vv) * (1 - m) + kopya(vv, kv0, kW0) * m; return W / W.sum(1, keepdims=True)
def gergin(d, R, r0):
    """askı noktasından aşağı gergin kumaş: (0, r0) + engel noktalarının üst dışbükey örtüsü, en geniş yerden sonra dik iner"""
    P = sorted([(0.0, r0)] + [(a_, b_) for a_, b_ in zip(d, R) if a_ > 0]); H = []
    for p in P:
        while len(H) >= 2 and (H[-1][0] - H[-2][0]) * (p[1] - H[-2][1]) - (H[-1][1] - H[-2][1]) * (p[0] - H[-2][0]) >= 0: H.pop()
        H.append(p)
    hx, hy = np.array(H).T; return np.maximum.accumulate(np.interp(d, hx, hy))
def pelerin(Amax_d, rside, hem, NY, kal, renk, ad_, acil=.0, Ys=None, ara=.0100, kat=1.0, y_ust=None):
    Ysrt_ = Ysrt if Ys is None else Ys
    Amax = np.radians(Amax_d); NA = 41; A = np.linspace(-Amax, Amax, NA); dA = np.stack([np.sin(A), 0 * A, -np.cos(A)], 1)
    rtop = (zc0 - zyb - .004) + (rside - (zc0 - zyb - .004)) * ss(0, 1, np.abs(A) / Amax) ** .8
    Pt = np.c_[dA[:, 0] * rtop, np.full(NA, ny), zc0 + dA[:, 2] * rtop]; qt, _ = At.at(Ysrt_, Pt, UP, .30)
    y0k = ny + .004 * o if y_ust is None else y_ust; qt[:, 1] = np.maximum(qt[:, 1], y0k - .080 * o * ss(.40, 1.0, np.abs(A) / Amax)) + .004
    hm = hem(A / Amax); u = np.linspace(0, 1, NY); RR = np.zeros((NY, NA)); YY = qt[:, 1][None] + (hm - qt[:, 1])[None] * u[:, None]
    for i in range(NY):
        mer = np.c_[np.zeros(NA), YY[i], np.full(NA, zc0)]; qo, _ = At.at(Ysrt_, mer, dA, .50); RR[i] = ((qo - mer) * dA).sum(1)
    r0 = ((qt - np.c_[np.zeros(NA), qt[:, 1], np.full(NA, zc0)]) * dA).sum(1); dd_ = (YY[0][None] - YY)
    RH = np.stack([gergin(dd_[:, k], np.maximum(RR[:, k], 0), r0[k]) for k in range(NA)], 1); RS = g1(RH, 1.4, axis=1, mode="nearest")
    RR = np.maximum(RS, RH - .004 * o) + ara * o + acil * o * u[:, None] ** 1.6
    kv = ss(.10, 1.0, u)[:, None] ** 1.3 * (.0070 * np.sin(A * 6.5 + .5 + .6 * u[:, None]) + .0035 * np.sin(A * 11 + 1.7 - .8 * u[:, None]) + .0015 * np.sin(A * 17 + .2)) * o * min(1, (YY[0, 0] - hm.mean()) / (.5 * o)) * kat
    RR = g1(g1(RR + kv, 1.0, axis=0, mode="nearest"), .8, axis=1, mode="nearest"); G = np.stack([dA[None, :, 0] * RR, YY, zc0 + dA[None, :, 2] * RR], 2); G[0] = qt + np.c_[dA[:, 0], np.zeros(NA), dA[:, 2]] * .003 + UP * .004
    G[1] = (G[0] * .35 + G[2] * .65); vg, fg = Y.levha(G, kal, .5); Wg = pel_agirlik(vg)
    tek(ad_, vg, fg, boya(vg, fg, renk, .75, .03, yum=6), Wg)
    tg = lambda k: np.tile(nrm(np.array([[np.cos(A[k]), 0, np.sin(A[k])]])), (NY, 1))
    for P, N, B_ in ((G[-1], dA, np.tile(UP, (NA, 1))), (G[:, 0], np.tile(dA[0], (NY, 1)), tg(0)), (G[:, -1], np.tile(dA[-1], (NY, 1)), tg(-1))):
        vv, ff, _ = Y.supur(P, N, B_, Y.yuvar(.0050, .0120 * o, .0022) - [.0018, .0060 * o]); tek("pelerin_kenar" if ad_ == "pelerin" else ad_ + "_kenar", vv, ff, renk * .70, pel_agirlik(vv))
    return G, A, dA, RR, YY, vg, fg
def kapuson(Ys):
    """boynu saran kalın indirilmiş kapüşon: boynun çevresinde omuzlara oturan, arkada kalınlaşan yuvarlak kumaş halkası (önde aralık), sırtta kapüşon torbası"""
    Bc = np.radians(np.linspace(-152, 152, 72)); bcn = (NO[1, 1] + NO[1, 2]) / 2; ezn = (NO[1, 1] - NO[1, 2]) / 2; exn = NO[1, 0]
    ab = np.abs(Bc) / np.radians(152); rr = (.019 + .012 * (1 - ab) ** 1.2) * o; ex_ = exn + .014 * o + rr; ez_ = ezn + .016 * o + rr * (1.0 + .5 * (1 - ab))
    P = np.c_[np.sin(Bc) * ex_, np.full(len(Bc), ny + .060 * o), bcn - np.cos(Bc) * ez_]; q, _ = At.at(Ys, P, UP, .30)
    P[:, 1] = np.maximum(ny - .012 * o + rr * .50 - .036 * o * ab ** 2.2, q[:, 1] + rr * .45)          # boynun dibine oturur (çarpan yüzeyin üstüne binince ensede saça dek kalkıyordu), önde göğse iner
    P = g1(P, 1.5, axis=0, mode="nearest"); Nn = nrm(np.c_[P[:, 0], np.zeros(len(P)), P[:, 2] - bcn]); Tg = nrm(np.gradient(P, axis=0)); Bn = nrm(np.cross(Tg, Nn)); Bn = np.where((Bn[:, 1:2] < 0), -Bn, Bn)
    th = np.linspace(0, 2 * np.pi, 22, endpoint=False); kab = 1 + .10 * np.sin(Bc[:, None] * 9 + th[None] * 2)                                                 # kıvrımlı kumaş
    prof = np.stack([np.cos(th)[None] * rr[:, None] * 1.10 * kab, np.sin(th)[None] * rr[:, None] * .85 * kab], 2)
    vv, ff, _ = Y.supur(P, Nn, Bn, prof[:, ::-1], False); Wk = pel_agirlik(vv); m_ = ss(ny - .03 * o, ny + .04 * o, vv[:, 1])[:, None]; Wn = np.zeros_like(Wk); Wn[:, bi("Neck")] = .35; Wn[:, bi("UpperChest")] = .65; Wk = Wk * (1 - .5 * m_) + Wn * .5 * m_
    tek("kapuson", vv, ff, boya(vv, ff, RB * 1.08, .85, .03, yum=5), Wk / Wk.sum(1, keepdims=True)); HED["kapuson"] = 2600
    return P, rr



# ---- Çeşit 1: koyu pelerin (levhaların altından) + kalın kapüşon + sırtta torba
T.parca = list(TEMEL0); PEL_LEV = False
Gp, Ap, dAp, RRp, YYp, pv1, pf1 = pelerin(68, .150 * o, lambda a: diz + .040 * o + .050 * o * a ** 2, 54, .0036, RB, "pelerin", acil=.034, ara=.0050, y_ust=ny - .016 * o); HED["pelerin"] = 3800
def torba(Gp, Ap, RRp, YYp, Ys_alt):
    NAh, NUh = 28, 20; uh = np.linspace(0, 1, NUh); Gh = np.zeros((NUh, NAh, 3)); boy = .30 * (len(YYp) - 1) * (.5 * o) / max(YYp[0, 0] - YYp[-1, 0], .1)
    for i, u_ in enumerate(uh):
        aw = np.radians(38) * (1 - .80 * u_ ** 1.6); ah = np.linspace(-aw, aw, NAh); row = .04 * (len(YYp) - 1) + u_ * boy; r0_, r1_ = int(row), min(int(row) + 1, len(YYp) - 1); fr = row - r0_
        Rr = np.interp(ah, Ap, RRp[r0_]) * (1 - fr) + np.interp(ah, Ap, RRp[r1_]) * fr; Yr = np.interp(ah, Ap, YYp[r0_]) * (1 - fr) + np.interp(ah, Ap, YYp[r1_]) * fr
        bul = (.0045 + .024 * np.sin(np.pi * min(1, u_ * 1.1)) ** .8 * (1 - (ah / max(aw, 1e-3)) ** 2) ** .6) * o
        Gh[i] = np.stack([np.sin(ah) * (Rr + .0036 + bul), Yr, zc0 - np.cos(ah) * (Rr + .0036 + bul)], 1)
    Gh = g1(Gh, .8, axis=0, mode="nearest"); vh, fh = Y.levha(Gh, .0032, .6); tek("kapuson", vh, fh, boya(vh, fh, RB * 1.05, .8, .03, yum=4), pel_agirlik(vh))
kapuson(yuzey((T.v, fbp), (zv, zf), (PLv, PLf), (pv1, pf1)))
say_yaz("set_anbu_kiri")

# ---- Çeşit 2 (Oinin Teisatsu): pelerinsiz; zırhın üstünden önde ve arkada çapraz iki kayış; kemerin önünde ve arkasında kısa koyu önlük
T.parca = list(TEMEL0)
Yzl = yuzey((zv, zf), (LMv, LMf))
for zy in (1, -1):
    for sg in (1, -1):
        p0 = np.array([sg * (XS + .004 * o), (yt_on if zy > 0 else yt_ar) - .010 * o]); p1 = np.array([-sg * .110 * o, y_bot + .010 * o]); tt = np.linspace(0, 1, 70)
        XY = p0[None] + (p1 - p0)[None] * tt[:, None]; O = np.c_[XY[:, 0], XY[:, 1], np.full(70, zy * .6)]; t_ = Yzl.isin(O, np.tile([0, 0, -zy * 1.0], (70, 1)), .9)[0]; ok = np.isfinite(t_)
        Pq = O[ok] + np.array([0, 0, -zy * 1.0]) * t_[ok][:, None]; vv, ff, _ = Y.serit(Yzl, Pq, .016 * o, .0030, yuk=.0010 + .0012 * (sg > 0)); tek("kayis", vv, ff, boya(vv, ff, ST * 1.2, .5, .02, yum=2), kopya(vv, np.r_[zv, LMv], np.r_[zW, LMW]))
HED["kayis"] = 900
for zy in (1, -1):                                                                                     # kısa önlük: kemerin altından uyluk ortasına (kumaş zinciri)
    xs = np.linspace(-.068, .068, 14) * o; ys = np.linspace(yk_ - .010 * o, yk_ - .200 * o, 22); X_, Y_ = np.meshgrid(xs, ys, indexing="ij"); O = np.c_[X_.ravel(), Y_.ravel(), np.full(X_.size, zy * .6)]
    t_ = Yp.isin(O, np.tile([0, 0, -zy * 1.0], (len(O), 1)), 1.2)[0]; t_ = np.where(np.isfinite(t_), t_, np.nanmedian(np.where(np.isfinite(t_), t_, np.nan))); Q = O + np.array([0, 0, -zy * 1.0]) * t_[:, None]
    Q = Q.reshape(len(xs), len(ys), 3); Zf = Q[..., 2].copy()
    for jj in range(1, len(ys)): Zf[:, jj] = np.maximum(Zf[:, jj], Zf[:, jj - 1]) if zy > 0 else np.minimum(Zf[:, jj], Zf[:, jj - 1])   # pantolondan aşağı düz iner (uyluğun çukuruna girmez)
    Q[..., 2] = Zf + zy * (.0090 * o + .0040 * o * np.linspace(0, 1, len(ys))[None] + .0018 * o * np.sin(np.linspace(0, 1, len(xs))[:, None] * 9))
    if (np.cross(np.gradient(Q, axis=0), np.gradient(Q, axis=1))[..., 2] * zy).mean() < 0: Q = Q[:, ::-1]
    vg, fg = Y.levha(Q, .0030, .5); Wo = np.zeros((len(vg), T.W.shape[1])); Wo[:, bi("Hips")] = 1; tek("pelerin", vg, fg, boya(vg, fg, KOYU * 1.05, .7, .02, yum=4), Wo)
    vv, ff, _ = Y.supur(Q[:, -1], np.tile([0, 0, zy * 1.0], (len(xs), 1)), np.tile(UP, (len(xs), 1)), Y.yuvar(.0040, .0090 * o, .0018) - [.0016, .0045 * o]); tek("pelerin_kenar", vv, ff, KOYU * .75, np.repeat(Wo[:1], len(vv), 0))
HED["pelerin"] = 900
say_yaz("set_anbu_kiri_2")

# ---- Çeşit 3 (Taichō): çeşit 1 + omuzları ve levhaları örten ikinci kısa pelerin (kapüşonun altında)
T.parca = list(TEMEL0); PEL_LEV = False
Gp, Ap, dAp, RRp, YYp, pv1, pf1 = pelerin(68, .150 * o, lambda a: diz + .040 * o + .050 * o * a ** 2, 54, .0036, RB, "pelerin", acil=.034, ara=.0050, y_ust=ny - .016 * o)
PEL_LEV = True
Gm, Am, dAm, RRm, YYm, mv_, mf_ = pelerin(74, .200 * o, lambda a: gy - .030 * o + .030 * o * a ** 2, 22, .0034, MANTO, "manto", acil=.010, Ys=yuzey((T.v, fbp), (zv, zf), (PLv, PLf), (pv1, pf1)), ara=.0060, kat=.6); HED["manto"] = 2200
torba(Gm, Am, RRm, YYm, None)
kapuson(yuzey((T.v, fbp), (zv, zf), (PLv, PLf), (pv1, pf1), (mv_, mf_)))
say_yaz("set_anbu_kiri_3")
print("BITTI set_anbu_kiri", g)
