"""set_anbu_ame (+ _2 Kirisame Teisatsu, _3 Taichō): Ame ANBU (Kirisame Butai) takımı, EN BAŞTAN (2026-12-27). Animede Ame ANBU'su gösterilmedi: kaynak oyundaki eski
elle model (set_el_az.gd _ame / _var_ame, eski görüntü _tmp/kiyafet_bl/gor/ame_eski.jpg) + Ame kaynağı (refs/kiyafet/m_ame: Hanzō'nun solunum takımı ve hortumu, borulu yağmur şehri).
Tasarım: koyu boğazlı uzun kollu üst (dirsek kırışığı kumaş benzetiminden, bileğe iner) ve bol pantolon, baldırda gri sargı, sağ uylukta iki bej bant ve çanta, koyu kemer,
belin sağ önünde büzgülü mor kese; mor-gri göğüs levhası (omuz askılı, önde düz üst kenar, kalçaya iner) önünde dört çift dikey boru şeridi; sol göğüsteki vanadan çapraz yukarı,
sağ omuz üstünden sırttaki metal tüpe giden körüklü SOLUNUM HORTUMU. Eldiven eski dosyadan.
Çeşit 1: dize inen gri yağmur pançosu (önü açık; kumaş zinciri "pelerin") + boynu saran indirilmiş kapüşon ve sırtta kapüşon torbası.
Çeşit 2 (Kirisame Teisatsu): pançosuz; kürek kemiğine inen kısa omuz pelerini ("manto"), sırttaki tüp açıkta, belin sağ arkasında parşömen.
Çeşit 3 (Taichō): çeşit 1 + pançonun üstünde iki omuzda metal levha.
python y_anbu_ame.py <m|f>  → ozgun/set_anbu_ame_<g>.bin, _2, _3   sonra oz_bitir.py + ayak_bak.py"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, kit as K, yeni as Y, takim as TK
from kit import ss, nrm
from atolye import At
from scipy.ndimage import gaussian_filter1d as g1, gaussian_filter as gf2
from scipy.interpolate import RegularGridInterpolator as RGI
from scipy.spatial import cKDTree
g = sys.argv[1] if len(sys.argv) > 1 else "m"; T = Y.Terzi("anbu_ame", g); o = T.o; j = T.j; er = g == "m"; AD = T.P.ad; bi = AD.index
UP, ON = np.array([0, 1.0, 0]), np.array([0, 0, 1.0])
DK = np.array([.160, .160, .190]); PANT = DK * 1.03; PL = np.array([.400, .370, .500]); CL = np.array([.300, .310, .360]); KAP = CL * 1.06; WR = CL * .90
HOSE = np.array([.120, .120, .130]); MT = np.array([.56, .57, .60]); TUP = np.array([.440, .460, .500]); KLK = np.array([.460, .470, .500]); BEJ = np.array([.840, .800, .700])
KOYU = np.array([.150, .150, .170]); ST = np.array([.100, .100, .110]); KESE = np.array([.300, .240, .340]); KAG = np.array([.860, .800, .660])
boya = lambda v, f, c, cu=.9, le=.03, ol=.16, yum=8, e0=.0016: TK.boya(v, f, c, cukur=cu, leke=le, olcek=ol, yum=yum, e0=e0)[:, :3]
kalca = j["Hips"][1]; uc = j["UpperChest"][1]; ny = j["Neck"][1]; zn = j["Neck"][2]; diz = j["LeftLowerLeg"][1]; ay = j["LeftFoot"][1]; gy = j["Chest"][1]
HED = {}
XS, WS = (.094 if er else .088) * o, .050 * o                                                         # levha askısı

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


# ================================================================ 1) koyu boğazlı uzun kollu üst (kol kırışığı Blender kumaş benzetiminden; kol bileğe iner, ağzı eldivene oturur)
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

# ================================================================ 3) bol koyu pantolon + baldırda gri sargı + sağ uylukta iki bej bant ve çanta + belde koyu kemer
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

# belin sağ önünde koyu mor kese (eski tasarım): ağzı büzgülü, iple kemerden sarkar
qk, nk_ = At.at(Ykm, np.array([[-.088 * o, yk_, .5]]), nrm(np.array([[-.35, 0, 1.0]]))[0], .5); nkf = disa(nk_[0], ON)[0]; HK = .062 * o; R1 = .021 * o; sk = np.linspace(0, 1, 36)
rk = R1 * np.interp(sk, [0, .03, .14, .34, .55, .70, .79, .85, .93, .985, 1.0], [.02, .55, .90, 1.0, .96, .74, .40, .36, .54, .46, .02])
axk = nrm(np.array([[.06, 1.0, .12]]))[0]; ck = qk[0] + nkf * (R1 + .010 * o) - UP * (.016 * o) - axk * HK; Wkb = kopya(qk[:1], pv, pW)
vv, ff = torna(ck, axk, sk * HK, rk, 20); tek("kese", vv, ff, boya(vv, ff, KESE, .8, .04, yum=3), np.repeat(Wkb, len(vv), 0)); HED["kese"] = 500
vv, ff = torna(ck + axk * HK * .80, axk, np.linspace(0, .010 * o, 5), np.array([.0004, .42, .44, .42, .0004]) * R1 * np.array([1, 1.0, 1.04, 1.0, 1]) + .0018, 16); tek("kese", vv, ff, ST * 1.5, np.repeat(Wkb, len(vv), 0))
vv, ff = At.fitil(np.stack([qk[0] + nkf * .004, qk[0] + nkf * .008 - UP * .010 * o, ck + axk * HK * .84 + nkf * (R1 * .40)]), np.tile(nkf, (3, 1)), .0022 * o)[:2]; tek("kese", vv, ff, ST * 1.5, np.repeat(Wkb, len(vv), 0))

# ================================================================ 4) MOR-GRİ GÖĞÜS LEVHASI (omuz askılı, önde düz üst kenar, kalçaya iner) + önde dikey boru şeritleri
hw = T.W[:, bi("Head")] < .25; fb = T.f[hw[T.f].all(1)]; gv, gf, gk, gW = K.ayikla(T.v, fb, T.kolW[:, None], T.W.astype(float)); sec = [k for k, x in enumerate(AD) if x.startswith("J_Sec")]
gW = gW.copy(); gW[:, bi("UpperChest")] += gW[:, sec].sum(1); gW[:, sec] = 0; Yg = K.Yuzey(gv, gf); gk = gk[:, 0]
y_l = kalca + .040 * o
on_ = lambda A: ss(-.5, .5, np.cos(A))
pay = lambda y, A: (.0150 + (.002 + .004 * on_(A)) * ss(uc, y_l + .04, y) - .0060 * np.sin(A) ** 2 * ss(uc - .16, uc - .06, y)) * o
B = T.govde_boru(y_l - .05, uc + .02, pay, sark=.05)
m_ = (np.abs(np.abs(T.v[:, 0]) - XS) < WS / 2 + .012) & (T.kolW < .3) & (T.kafaW < .3); cap = T.v[m_, 1].max() + .026 * o
def alan_y(p):
    d, fi, w = Yg.isaretli(p, 8); a_ = Yg.al(gk, fi, w); ofs = (.0150 - .0030 * ss(uc - .01, uc + .05 * o, p[:, 1])) * o
    return np.maximum(Y.smin(d - ofs * (1 - .05 * a_), T.boru_uzak(p, B), .012), p[:, 1] - cap)
v0, f0 = K.sdf_ag(alan_y, [-.34, y_l - .05, -.27], [.34, cap + .03, .31], h=.0088, yum=1.6, duz=6); v0, f0 = K.en_buyuk(v0, f0); Y0 = K.Yuzey(v0, f0)
yt_on, yt_ar = uc + .004 * o, uc + .040 * o
def ust_kenar(p):
    ax = np.abs(p[:, 0]); on = ss(-.03, .03, p[:, 2] - zn); yt = yt_ar + (yt_on - yt_ar) * on; yt = yt - 1.4 * np.maximum(ax - (XS + WS / 2 - .004 * o), 0)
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
for zy in (1, -1):                                                                                      # sert levha: dikey yönde düzleştir (ışın kesilmemiş yüzeye)
    gx = np.linspace(-.20, .20, 81); gyy = np.linspace(y_l - .03, cap + .01, 90); GX, GY = np.meshgrid(gx, gyy, indexing="ij"); O = np.c_[GX.ravel(), GY.ravel(), np.full(GX.size, zy * .6)]
    t_ = Y0.isin(O, np.tile([0, 0, -zy * 1.0], (len(O), 1)), 1.2)[0].reshape(GX.shape); ok = np.isfinite(t_); Zg = np.where(ok, zy * .6 - zy * t_, 0.0)
    wgt = gf2(ok.astype(float), (1.0, 4.0)); Zs = gf2(np.where(ok, Zg, 0), (1.0, 4.0)) / np.maximum(wgt, 1e-6); D = np.where(ok & (wgt > .5), Zs - Zg, 0.0)
    nz = K.normaller(v, f)[:, 2] * zy; k = nz > .35; dz = RGI((gx, gyy), D, bounds_error=False, fill_value=0)(v[k][:, :2]); v[k, 2] += np.clip(dz * zy, 0, .012) * zy * ss(.35, .65, nz[k])
v = K.duzle(v, f, 1)
Wv = al0(v); Yv = K.Yuzey(v, f); zv, zf, zW = v.copy(), f.copy(), Wv
V2, F2, src, ast = K.kenarla(v, f, .0070, .024, adim=3); tek("zirh", V2, F2, np.where((ast > .6)[:, None], PL * .55, boya(v, f, PL, .6, .02)[src]), Wv[src]); HED["zirh"] = 4200
kenar_biye(zv, zf, Yv, zW, PL * .60, .0062, .0090, "zirh_kenar"); HED["zirh_kenar"] = 500
for sg in (1, -1):
    for zy, yt in ((1, yt_on), (-1, yt_ar)):
        q, nq = At.at(Yv, np.array([[sg * XS, yt - .014 * o, zy * .3]]), np.array([0, 0, zy * 1.0]), .5); Zt = disa(nq[0], np.array([0, 0, zy * 1.0]))[0]; Xt = nrm(np.cross(UP, Zt)[None])[0]; Yt_ = np.cross(Zt, Xt)
        vv, ff = Y.kutu(q[0] + Zt * .0042, Xt, Yt_, Zt, .0170 * o, .0130 * o, .0026, .0018); tek("toka", vv, ff, boya(vv, ff, MT * .80, .5, .01, yum=2), al0(vv))
HED["toka"] = 400
for sg in (1, -1):                                                                                      # önde dört çift dikey boru şeridi (Ame'nin boru şehri)
    for i in range(4):
        ys_ = np.linspace(yt_on - (.036 + .014 * i) * o, y_l + .024 * o, 44); O = np.c_[np.full(44, sg * (.024 + .028 * i) * o), ys_, np.full(44, .3)]
        q, nq = At.at(Yv, O, ON, .5); nq = disa(nq, ON); RO = .0034 * o; vv, ff = At.fitil(q + nq * RO * .30, nq, RO, k=8, sivri=.06); tek("oluk", vv, ff, PL * (.70 - .04 * (i % 2)), kopya(vv, zv, zW))
        for qq, nn in ((q[0], nq[0]), (q[-1], nq[-1])):
            vv, ff = At.cit(qq + nn * RO * .1, nn, RO * 1.7, .0022); tek("oluk", vv, ff, MT * .7, kopya(vv, zv, zW))
HED["oluk"] = 1400

# ================================================================ 5) SOLUNUM HORTUMU: sol göğüsteki vanadan çapraz yukarı, sağ omuz üstünden sırta, sırttaki tüpe (Hanzō'nun solunum takımı)
Ykh = yuzey((zv, zf), (iv, Yi_f)); RH = .0074 * o; CLR = .0030
zcs = j["UpperChest"][2]; yc = uc + .012 * o
cx = -.046 * o; cy_top = gy - .045 * o; LC = .112 * o; RC = .028 * o
qa, na_ = At.at(Ykh, np.array([[cx, cy_top - .012 * o, -.6], [cx, cy_top - LC + .012 * o, -.6]]), -ON, .5)
nc = disa(nrm(na_.mean(0)[None]), -ON)[0]; axc = nrm((qa[0] - qa[1])[None])[0]; axc = nrm((axc - nc * (axc @ nc))[None])[0]
c0 = (qa[0] + qa[1]) / 2 - axc * LC / 2 + nc * (RC + .0040 * o)
N1, N2, N3 = 30, 15, 22
t1 = np.linspace(0, 1, N1); P1 = np.c_[.064 * o + (-XS - .064 * o) * t1, gy + .022 * o + (yc - gy - .022 * o) * t1 ** 1.15, np.zeros(N1)]
ph = np.linspace(0, np.pi, N2 + 2)[1:-1]; P2 = np.c_[np.full(N2, -XS), np.full(N2, yc), np.full(N2, zcs)]; D2 = np.c_[np.zeros(N2), np.sin(ph), np.cos(ph)]
t3 = np.linspace(0, 1, N3); yb = cy_top + .040 * o; P3 = np.c_[-XS + (cx + XS) * t3, yc + (yb - yc) * t3, np.zeros(N3)]
Pp = np.r_[P1, P2, P3]; Dd = np.r_[np.tile(ON, (N1, 1)), D2, np.tile(-ON, (N3, 1))]; gr_ = np.r_[np.full(N1, .5), np.full(N2, .3), np.full(N3, .5)]
def indir(P):
    Q = np.zeros_like(P); Nn = np.zeros_like(P)
    for gg in np.unique(gr_):
        k = gr_ == gg; q, n = At.at(Ykh, P[k], Dd[k], gg); Q[k] = q; Nn[k] = disa(n, Dd[k])
    return Q, Nn
q, nh = indir(Pp); Hh = q + nh * (RH + CLR)
for _ in range(3): Hh = g1(Hh, 1.6, axis=0, mode="nearest"); q, nh = indir(Hh - Dd * (RH + CLR)); Hh = np.where(((Hh - q) * nh).sum(1, keepdims=True) < RH + CLR, q + nh * (RH + CLR), Hh)
Tt = c0 + axc * (LC + .010 * o); t_e = nrm((Hh[-1] - Hh[-3])[None])[0]; bz_ = np.linspace(0, 1, 12)[1:]
Bz = (((1 - bz_) ** 3)[:, None] * Hh[-1] + (3 * bz_ * (1 - bz_) ** 2)[:, None] * (Hh[-1] + t_e * .030 * o) + (3 * bz_ ** 2 * (1 - bz_))[:, None] * (Tt + axc * .030 * o) + (bz_ ** 3)[:, None] * Tt)
Ph = np.r_[Hh, Bz]; Nh = np.r_[nh, np.tile(nc, (len(Bz), 1))]; sL = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Ph, axis=0), axis=1))]; su = np.linspace(0, sL[-1], int(sL[-1] / (.0040 * o)))
Ph = np.stack([np.interp(su, sL, Ph[:, c]) for c in range(3)], 1); Nh = nrm(np.stack([np.interp(su, sL, Nh[:, c]) for c in range(3)], 1)); Ph[:-1] = g1(Ph[:-1], 1.0, axis=0, mode="nearest")
vv, ff = At.fitil(Ph, Nh, RH, k=12, sivri=.004); i_ = cKDTree(Ph).query(vv)[1]; d_ = vv - Ph[i_]; phs = 2 * np.pi * su[i_] / (.0078 * o); vv = vv + nrm(d_) * (RH * .075 * np.cos(phs))[:, None]   # körüklü hortum
hv_, hf_ = vv, ff; Wh_ = kopya(vv, np.r_[zv, iv], np.r_[zW, iW]); tek("hortum", vv, ff, HOSE[None] * (.88 + .14 * np.cos(phs))[:, None], Wh_); HED["hortum"] = 2400
t0 = nrm((Ph[0] - Ph[2])[None])[0]                                                                    # göğüsteki vana: levhaya oturan flanş + gövde
qv_, nv_ = At.at(Yv, (Ph[0] + t0 * .004 * o)[None], nh[0], .3); nv_ = disa(nv_, nh[0])[0]; Wvn = kopya(qv_, zv, zW)
vv, ff = torna(qv_[0] - nv_ * .002, nv_, np.linspace(0, .0080 * o, 6), np.array([.0004, .0175, .0180, .0175, .0150, .0004]) * o, 20); tek("vana", vv, ff, boya(vv, ff, MT * .85, .4, .01, yum=2), np.repeat(Wvn, len(vv), 0))
vv, ff = torna(Ph[0] - t0 * .002 * o, t0, np.linspace(0, .020 * o, 8), np.array([.0004, 1.30, 1.34, 1.18, 1.18, 1.34, 1.30, .0004]) * RH, 16); tek("vana", vv, ff, boya(vv, ff, MT * .80, .4, .01, yum=2), np.repeat(Wvn, len(vv), 0))
for k_, a_ in enumerate((0, np.pi)):                                                                   # flanşta iki perçin
    Xv = nrm(np.cross(UP, nv_)[None])[0]; Yv_ = np.cross(nv_, Xv); vv, ff = At.cit(qv_[0] + nv_ * .0060 * o + (np.cos(a_) * Xv + np.sin(a_) * Yv_) * .0125 * o, nv_, .0028 * o, .0015); tek("vana", vv, ff, MT * .55, np.repeat(Wvn, len(vv), 0))
HED["vana"] = 500
Wtp = kopya(((qa[0] + qa[1]) / 2)[None], np.r_[zv, iv], np.r_[zW, iW]); sk = np.linspace(0, 1, 40)                    # sırttaki tüp: yuvarlak uçlu metal silindir, iki kelepçe, üstte boyun
rk = RC * np.sqrt(np.clip(1 - np.abs(2 * sk - 1) ** 7, 0, 1)); rk[0] = rk[-1] = .0004; vv, ff = torna(c0, axc, sk * LC, rk, 26); tv_, tf_ = vv, ff
tek("tup", vv, ff, boya(vv, ff, TUP, .5, .03, yum=3) * (1 - .12 * (((vv - c0) @ axc) > LC * .5))[:, None], np.repeat(Wtp, len(vv), 0))
for s_ in (.20, .78):
    vv, ff = torna(c0 + axc * (s_ * LC - .007 * o), axc, np.linspace(0, .014 * o, 6), np.array([.0004, 1.06, 1.07, 1.07, 1.06, .0004]) * RC + .0016, 26); tek("tup", vv, ff, ST * 1.6, np.repeat(Wtp, len(vv), 0))
vv, ff = torna(c0 + axc * (LC - .004 * o), axc, np.linspace(0, .016 * o, 6), np.array([.0004, 1.30, 1.30, 1.42, 1.42, .0004]) * RH, 18); tek("tup", vv, ff, MT * .8, np.repeat(Wtp, len(vv), 0))
for sg in (1, -1):                                                                                     # tüpü sırta bağlayan iki kısa kayış
    for s_ in (.20, .78):
        cc_ = c0 + axc * s_ * LC; Xc = nrm(np.cross(axc, nc)[None])[0]; e0 = cc_ + Xc * sg * (RC + .002); qe, ne_ = At.at(Ykh, (e0 + Xc * sg * .022 * o - nc * .02)[None], nc, .3)
        vv, ff, _ = Y.serit(Ykh, np.stack([e0 + (qe[0] + ne_[0] * .002 - e0) * t for t in np.linspace(0, 1, 6)]), .012 * o, .0022, yuk=.0008); tek("tup", vv, ff, ST * 1.6, kopya(vv, np.r_[zv, iv], np.r_[zW, iW]))
HED["tup"] = 1200
TEMEL0 = list(T.parca)

def say_yaz(ad):
    ag = {}
    for p in T.parca:
        if not np.isfinite(p["v"]).all(): print("SONLU DEĞİL", p["ad"], int((~np.isfinite(p["v"])).any(1).sum()))
        ag[p["ad"]] = ag.get(p["ad"], 0) + len(p["f"])
    print(ad, "üçgen", sum(ag.values()), sorted(ag.items(), key=lambda q: -q[1])[:20]); T.sade(HED)
    os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); T.yaz(ad + "_" + g, "ozgun"); print("YAZILDI", ad, g)

# ================================================================ YAĞMUR PANÇOSU (omuz tepesinden aşağı gergin kumaş; hortumun ve tüpün üstünden) + KAPÜŞON
hwp = (T.kolW < .2) & (T.kafaW < .3); fbp = T.f[hwp[T.f].all(1)]
Ysrt = yuzey((T.v, fbp), (zv, zf), (pv, pf), (kv_, kf_), (hv_, hf_), (tv_, tf_))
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
    RH_ = np.stack([gergin(dd_[:, k], np.maximum(RR[:, k], 0), r0[k]) for k in range(NA)], 1); RS = g1(RH_, 1.4, axis=1, mode="nearest")
    RR = np.maximum(RS, RH_ - .004 * o) + ara * o + acil * o * u[:, None] ** 1.6
    kv = ss(.10, 1.0, u)[:, None] ** 1.3 * (.0070 * np.sin(A * 6.5 + .5 + .6 * u[:, None]) + .0035 * np.sin(A * 11 + 1.7 - .8 * u[:, None]) + .0015 * np.sin(A * 17 + .2)) * o * min(1, (YY[0, 0] - hm.mean()) / (.5 * o)) * kat
    RR = g1(g1(RR + kv, 1.0, axis=0, mode="nearest"), .8, axis=1, mode="nearest"); G = np.stack([dA[None, :, 0] * RR, YY, zc0 + dA[None, :, 2] * RR], 2); G[0] = qt + np.c_[dA[:, 0], np.zeros(NA), dA[:, 2]] * .003 + UP * .004
    G[1] = (G[0] * .35 + G[2] * .65); vg, fg = Y.levha(G, kal, .5); Wg = pel_agirlik(vg)
    tek(ad_, vg, fg, boya(vg, fg, renk, .75, .03, yum=6), Wg)
    tg = lambda k: np.tile(nrm(np.array([[np.cos(A[k]), 0, np.sin(A[k])]])), (NY, 1))
    for P, N, B_ in ((G[-1], dA, np.tile(UP, (NA, 1))), (G[:, 0], np.tile(dA[0], (NY, 1)), tg(0)), (G[:, -1], np.tile(dA[-1], (NY, 1)), tg(-1))):
        vv, ff, _ = Y.supur(P, N, B_, Y.yuvar(.0050, .0120 * o, .0022) - [.0018, .0060 * o]); tek("pelerin_kenar" if ad_ == "pelerin" else ad_ + "_kenar", vv, ff, renk * .70, pel_agirlik(vv))
    return G, A, dA, RR, YY, vg, fg
def kapuson(Ys):
    Bc = np.radians(np.linspace(-152, 152, 72)); bcn = (NO[1, 1] + NO[1, 2]) / 2; ezn = (NO[1, 1] - NO[1, 2]) / 2; exn = NO[1, 0]
    ab = np.abs(Bc) / np.radians(152); rr = (.019 + .012 * (1 - ab) ** 1.2) * o; ex_ = exn + .014 * o + rr; ez_ = ezn + .016 * o + rr * (1.0 + .5 * (1 - ab))
    P = np.c_[np.sin(Bc) * ex_, np.full(len(Bc), ny + .060 * o), bcn - np.cos(Bc) * ez_]; q, _ = At.at(Ys, P, UP, .30)
    P[:, 1] = np.maximum(ny - .012 * o + rr * .50 - .036 * o * ab ** 2.2, q[:, 1] + rr * .45)
    P = g1(P, 1.5, axis=0, mode="nearest"); Nn = nrm(np.c_[P[:, 0], np.zeros(len(P)), P[:, 2] - bcn]); Tg = nrm(np.gradient(P, axis=0)); Bn = nrm(np.cross(Tg, Nn)); Bn = np.where((Bn[:, 1:2] < 0), -Bn, Bn)
    th = np.linspace(0, 2 * np.pi, 22, endpoint=False); kab = 1 + .10 * np.sin(Bc[:, None] * 9 + th[None] * 2)
    prof = np.stack([np.cos(th)[None] * rr[:, None] * 1.10 * kab, np.sin(th)[None] * rr[:, None] * .85 * kab], 2)
    vv, ff, _ = Y.supur(P, Nn, Bn, prof[:, ::-1], False); Wk = pel_agirlik(vv); m_ = ss(ny - .03 * o, ny + .04 * o, vv[:, 1])[:, None]; Wn = np.zeros_like(Wk); Wn[:, bi("Neck")] = .35; Wn[:, bi("UpperChest")] = .65; Wk = Wk * (1 - .5 * m_) + Wn * .5 * m_
    tek("kapuson", vv, ff, boya(vv, ff, KAP, .85, .03, yum=5), Wk / Wk.sum(1, keepdims=True)); HED["kapuson"] = 2600
def torba(Gp, Ap, RRp, YYp):
    NAh, NUh = 28, 20; uh = np.linspace(0, 1, NUh); Gh = np.zeros((NUh, NAh, 3)); boy = .30 * (len(YYp) - 1) * (.5 * o) / max(YYp[0, 0] - YYp[-1, 0], .1)
    for i, u_ in enumerate(uh):
        aw = np.radians(38) * (1 - .80 * u_ ** 1.6); ah = np.linspace(-aw, aw, NAh); row = .04 * (len(YYp) - 1) + u_ * boy; r0_, r1_ = int(row), min(int(row) + 1, len(YYp) - 1); fr = row - r0_
        Rr = np.interp(ah, Ap, RRp[r0_]) * (1 - fr) + np.interp(ah, Ap, RRp[r1_]) * fr; Yr = np.interp(ah, Ap, YYp[r0_]) * (1 - fr) + np.interp(ah, Ap, YYp[r1_]) * fr
        bul = (.0045 + .024 * np.sin(np.pi * min(1, u_ * 1.1)) ** .8 * (1 - (ah / max(aw, 1e-3)) ** 2) ** .6) * o
        Gh[i] = np.stack([np.sin(ah) * (Rr + .0036 + bul), Yr, zc0 - np.cos(ah) * (Rr + .0036 + bul)], 1)
    Gh = g1(Gh, .8, axis=0, mode="nearest"); vh, fh = Y.levha(Gh, .0032, .6); tek("kapuson", vh, fh, boya(vh, fh, KAP * .97, .8, .03, yum=4), pel_agirlik(vh)); return vh, fh
def kalkan(sd, Ys, egim=None):
    """pançonun üstünde metal omuz levhası: sert kubbe (kesiti tek kemer), ucu yuvarlak, rulolu koyu kenar, uçta perçin"""
    y_ = Y.YON[sd]; S = j[sd + "UpperArm"]; sx = abs(S[0]); NU, NV = 24, 18
    x0 = NO[1, 0] + .050 * o; x1 = sx + .088 * o
    u = np.linspace(0, 1, NU); xs = x0 + (x1 - x0) * u; qv = np.linspace(-1, 1, NV); hw_ = (.080 + .022 * u) * o
    uc_ = ss(.80, 1.0, u); hw_ = hw_ * np.sqrt(np.clip(1 - uc_ ** 2 * .78, 0, 1))
    zc = S[2] + .004 * o; X = y_ * np.repeat(xs[:, None], NV, 1); Z = zc + qv[None] * hw_[:, None]; O = np.stack([X, np.full_like(X, ny + .30), Z], 2).reshape(-1, 3)
    t = Ys.isin(O, np.tile(-UP, (len(O), 1)), .9)[0]; H = np.where(np.isfinite(t), ny + .30 - t, -9.0).reshape(NU, NV)
    clr = .0070 * o; ish = int(np.argmin(np.abs(xs - sx))); hin, hsh = H[0, NV // 2], H[ish, NV // 2]; sl = (hsh - hin) / max(sx - x0, .01)
    if egim is not None: hin, sl = egim                                                               # sağda hortum omzu kabartır: eğimi soldan al (iki levha simetrik)
    SL = hin + sl * (xs - x0) - 1.20 * np.maximum(xs - sx + .010 * o, 0) ** 1.15
    cq = .030 * o; bump = .014 * o * np.sin(np.pi * u) ** 1.5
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
    col = boya(vg, fg, KLK, .5, .03, yum=4); col = np.where(ken[:, None], KLK * .62, col)
    tek("kalkan", vg, fg, col, Wl); HED["kalkan"] = 1800
    e0 = (np.r_[G[:, 0], G[-1, 1:-1], G[::-1, -1]] + np.r_[Bg[:, 0], Bg[-1, 1:-1], Bg[::-1, -1]]) / 2; eN0 = np.r_[nB[:, 0], nB[-1, 1:-1], nB[::-1, -1]]
    eP = Y.yumusat(Y.yeniden(e0, 100), 1.0); eN = eN0[cKDTree(e0).query(eP)[1]]; Tg = nrm(np.gradient(eP, axis=0)); eN = nrm(eN - Tg * (eN * Tg).sum(1)[:, None]); eO = nrm(np.cross(Tg, eN))
    eO = np.where(((eO * (eP - G[NU // 3, NV // 2])).sum(1) < 0)[:, None], -eO, eO)
    vv, ff, _ = Y.supur(eP, eN, eO, Y.yuvar(KAL * 1.25, .010 * o, KAL * .55, 4) - [KAL * .62, .0040 * o])
    tek("kalkan_kenar", vv, ff, KLK * .55, kopya(vv, vg, Wl)); HED["kalkan_kenar"] = 600
    for fr in (.30, .70):
        k0 = int(NU * .75); P_ = G[k0, int(NV * fr)]; nq = nB[k0, int(NV * fr)]; vv, ff = At.cit(P_ + nq * .0006, nq, .0055 * o, .0026); tek("kalkan", vv, ff, MT * .6, kopya(vv, vg, Wl))
    return vg, fg, (hin, sl)

# ---- Çeşit 1: dize inen yağmur pançosu + indirilmiş kapüşon (ensede halka, sırtta torba)
T.parca = list(TEMEL0)
Gp, Ap, dAp, RRp, YYp, pv1, pf1 = pelerin(70, .150 * o, lambda a: diz + .040 * o + .050 * o * a ** 2, 54, .0038, CL, "pelerin", acil=.036, ara=.0050, y_ust=ny - .016 * o); HED["pelerin"] = 3800
torba(Gp, Ap, RRp, YYp)
kapuson(yuzey((T.v, fbp), (zv, zf), (hv_, hf_), (pv1, pf1)))
say_yaz("set_anbu_ame")

# ---- Çeşit 2 (Kirisame Teisatsu): pançosuz; kürek kemiğine inen kısa omuz pelerini, sırtta tüp açıkta, belin sağ arkasında parşömen
T.parca = list(TEMEL0)
pelerin(84, .195 * o, lambda a: gy - .020 * o + .070 * o * a ** 2, 18, .0034, CL, "manto", acil=.030, ara=.0060, kat=1.0); HED["manto"] = 1800
qm, nm_ = At.at(Ykm, np.array([[-.092 * o, yk_, -.5]]), nrm(np.array([[-.45, 0, -1.0]]))[0], .5); nmf = disa(nm_[0], -ON)[0]; RS_ = .019 * o; LS_ = .165 * o
axm = nrm(np.cross(UP, nmf)[None])[0]; cm = qm[0] + nmf * (RS_ + .006 * o) + UP * .004 * o; Wmk = kopya(qm[:1], pv, pW); sm = np.linspace(0, 1, 44)
rm_ = np.interp(sm, [0, .005, .03, .05, .07, .93, .95, .97, .995, 1], [.0004 / RS_, .55, .58, .58, 1.0, 1.0, .58, .58, .55, .0004 / RS_]) * RS_
vv, ff = torna(cm - axm * LS_ / 2, axm, sm * LS_, rm_, 22); su_ = ((vv - cm) @ axm) / LS_ + .5
tek("makimono", vv, ff, np.where(((su_ < .065) | (su_ > .935))[:, None], np.array([.32, .20, .14]), np.where((np.abs(su_ - .5) < .14)[:, None], PL * .80, KAG)), np.repeat(Wmk, len(vv), 0))
for s_ in (.30, .70):
    vv, ff = torna(cm - axm * LS_ / 2 + axm * (s_ * LS_ - .006 * o), axm, np.linspace(0, .012 * o, 5), np.array([.0004, 1.08, 1.09, 1.08, .0004]) * RS_ + .0012, 22); tek("makimono", vv, ff, ST * 1.6, np.repeat(Wmk, len(vv), 0))
HED["makimono"] = 600
say_yaz("set_anbu_ame_2")

# ---- Çeşit 3 (Taichō): çeşit 1 + pançonun üstünde iki omuzda metal levha
T.parca = list(TEMEL0)
Gp, Ap, dAp, RRp, YYp, pv1, pf1 = pelerin(70, .150 * o, lambda a: diz + .040 * o + .050 * o * a ** 2, 54, .0038, CL, "pelerin", acil=.036, ara=.0050, y_ust=ny - .016 * o)
tv1, tf1 = torba(Gp, Ap, RRp, YYp)
Ysk = yuzey((T.v, T.f[(T.kafaW[T.f] < .3).all(1)]), (zv, zf), (hv_, hf_), (pv1, pf1)); kl1 = kalkan("Left", Ysk); kl2 = kalkan("Right", Ysk, kl1[2]); KL_ = [kl1[:2], kl2[:2]]
kapuson(yuzey((T.v, fbp), (zv, zf), (hv_, hf_), (pv1, pf1), *KL_))
say_yaz("set_anbu_ame_3")
print("BITTI set_anbu_ame", g)
