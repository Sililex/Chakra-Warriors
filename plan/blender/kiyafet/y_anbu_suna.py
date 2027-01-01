"""set_anbu_suna (+ _2 Teisatsu, _3 Taichō): Suna ANBU takımı, EN BAŞTAN (2026-12-27). Kaynak: oyundaki eski elle model (set_el_az.gd _suna / _var_suna,
eski görüntüler _tmp/kiyafet_bl/gor/suna*_eski_m.jpg) + gear.gd tarifi.
Tasarım: kolsuz boğazlı koyu üst; çıplak üst kol; zeytin-kahve kalın yelek (kalçanın altına iner, önde dik yaka, derin kol oyuğu, önde ortadan inen kapanma şeridi,
altta iki kapaklı cep + gri çıtçıt, yanda ön ve arkayı bağlayan iki koyu kayış, kenarları koyu biyeli, belin arkasında yatay tomar); omuz başından dışa ve aşağı
eğilen iri köşeli omuz levhaları (kolun üstünden taşar, kalın, dış kenarı rulolu), levhayı yeleğe bağlayan ön / arka kayış + göğüste gri toka;
dirsek altından bileğe siyah kolluk (üst ağzı kıvrık, üç kayış + metal toka), eldiven eski dosyadan; bol siyah pantolon baldırda bej sargının içine girer,
sağ uylukta iki bej bant + koyu çanta.
Çeşit 2 (Teisatsu): omuzları ve sırtı örten kısa kum pelerini + ensede indirilmiş kapüşon, üst kollar baştan sona bej sargılı, sağ arka kalçada su kabağı.
Çeşit 3 (Taichō): omuz levhalarına düğmeyle tutturulan, dize inen bej çöl pelerini (kumaş zinciri: "pelerin"), sol önde küçük su kabağı.
Ayakkabıyı ayak_bak takar. Eski ağdan köşe alınmaz (eldiveni oz_bitir eski dosyadan alır).
python y_anbu_suna.py <m|f>  → ozgun/set_anbu_suna_<g>.bin, set_anbu_suna_2_<g>.bin, set_anbu_suna_3_<g>.bin   sonra oz_bitir.py + ayak_bak.py"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, kit as K, yeni as Y, takim as TK
from kit import ss, nrm
from atolye import At
from scipy.ndimage import gaussian_filter1d as g1
from scipy.spatial import cKDTree
g = sys.argv[1] if len(sys.argv) > 1 else "m"; T = Y.Terzi("anbu_suna", g); o = T.o; j = T.j; er = g == "m"; AD = T.P.ad; bi = AD.index
UP, ON = np.array([0, 1.0, 0]), np.array([0, 0, 1.0])
ICR = np.array([.085, .085, .095]); PANT = np.array([.100, .100, .112]); VE = np.array([.400, .355, .225]); VEK = VE * .60; ST = np.array([.240, .210, .150])
GR = np.array([.660, .670, .680]); WR = np.array([.860, .840, .780]); TEN = np.array([.9, .72, .58]); KOYU = np.array([.150, .150, .160])
TAN = np.array([.780, .700, .520]); TAN3 = TAN * .92; TOM = np.array([.860, .800, .640]); TOMK = np.array([.420, .280, .160]); KABAK = np.array([.800, .520, .240]); KIRMIZI = np.array([.600, .100, .080])
boya = lambda v, f, c, cu=.9, le=.03, ol=.16, yum=8, e0=.0016: TK.boya(v, f, c, cukur=cu, leke=le, olcek=ol, yum=yum, e0=e0)[:, :3]
kalca = j["Hips"][1]; uc = j["UpperChest"][1]; ny = j["Neck"][1]; zn = j["Neck"][2]; diz = j["LeftLowerLeg"][1]; ay = j["LeftFoot"][1]; gy = j["Chest"][1]
HED = {}


def tek(ad, v, f, c, W=None, n=None): return T.ekle(ad, v, f, c, W, n)
def disa(n, ref): n = np.atleast_2d(n); return np.where(((n * ref).sum(1) < 0)[:, None], -n, n)
def kopya(vv, kv, kW): return Y.agirlik_kop(T, vv, kv, kW)
def tek_kemik(n, ad): W = np.zeros((n, T.W.shape[1])); W[:, bi(ad)] = 1; return W
def kol_oyuk(p, q0, r):
    """üst kol ekseni çevresinde, omuz ekleminden q0 ötede başlayan silindir: içi < 0"""
    k = np.full(len(p), 1.0)
    for sd, y_ in Y.YON.items():
        a, b = j[sd + "UpperArm"], j[sd + "LowerArm"]; e = nrm((b - a)[None])[0]; qq = (p - a) @ e; dik = np.linalg.norm(p - a - np.outer(qq, e), axis=1)
        k = np.minimum(k, np.where(p[:, 0] * y_ > .03, np.maximum(q0 - qq, dik - r), 1.0))
    return k
def omuz_agirligi(W, v, genis):
    """omuzdaki kumaş kolla değil köprücükle (Shoulder) döner"""
    W = W.copy()
    for sd, y_ in Y.YON.items():
        u, sh = bi(sd + "UpperArm"), bi(sd + "Shoulder"); m = (v[:, 0] * y_ > 0) * (1 - ss(genis - .010, genis + .030, np.abs(v[:, 0]))); tr = W[:, u] * m; W[:, u] -= tr; W[:, sh] += tr
    return W
def dis_yon(sd, y_, e):
    """A duruşunda kolun dış-üst yüzü (önkolda elin sırtı tarafı)"""
    return nrm((np.cross(e, ON) * -y_)[None])[0]
def ortulen_sil(adlar, Yo, pay_=.025 * o, menzil=.07):
    """Yo'nun HER ZAMAN örttüğü alt kat silinir; örtülmeyen kenara pay_'dan yakın köşe kalır"""
    for p_ in T.parca:
        if p_["ad"] not in adlar: continue
        vq = p_["v"]; q, fi, w, _ = T.Y.yakin(vq); nb = nrm(T.Y.al(T.Y.n, fi, w)); t = Yo.isin(vq + nb * .0015, nb, menzil)[0]; cov = np.isfinite(t)
        if cov.all() or not cov.any(): continue
        d_ = cKDTree(vq[~cov]).query(vq[cov])[0]; ic_ = np.flatnonzero(cov); cov[ic_[d_ < pay_]] = False
        m = ~cov[p_["f"]].all(1); k = np.unique(p_["f"][m]); yy = np.full(len(vq), -1); yy[k] = np.arange(len(k)); n0 = len(vq)
        for c_ in ("v", "n", "c", "W"):
            if p_.get(c_) is not None and len(p_[c_]) == n0: p_[c_] = p_[c_][k]
        p_["f"] = yy[p_["f"][m]]; print("örtülen silindi", p_["ad"], int((~m).sum()))
def torna(c, ax, s, r, na=24):
    """eksen boyunca yarıçapı değişen kapalı dönel cisim (su kabağı): c taban, ax eksen, s eksende uzaklıklar, r yarıçaplar; uçlar kapalı"""
    ax = nrm(np.asarray(ax, float)[None])[0]; X = nrm(np.cross(ax, ON if abs(ax @ ON) < .9 else UP)[None])[0]; Yv = np.cross(ax, X); A = np.linspace(0, 2 * np.pi, na, endpoint=False); P = c + np.outer(s, ax); n = len(P)
    V = (P[:, None] + r[:, None, None] * (np.cos(A)[None, :, None] * X + np.sin(A)[None, :, None] * Yv)).reshape(-1, 3); V = np.r_[V, P[:1], P[-1:]]; F = []; i = np.arange(na); i2 = (i + 1) % na
    for k in range(n - 1): F += list(np.stack([k * na + i, k * na + i2, (k + 1) * na + i2], 1)) + list(np.stack([k * na + i, (k + 1) * na + i2, (k + 1) * na + i], 1))
    F += list(np.stack([np.full(na, n * na), i2, i], 1)) + list(np.stack([np.full(na, n * na + 1), (n - 1) * na + i, (n - 1) * na + i2], 1)); F = np.array(F)
    q = V - V.mean(0); return V, F if np.einsum("ij,ij->i", q[F[:, 0]], np.cross(q[F[:, 1]], q[F[:, 2]])).sum() > 0 else F[:, ::-1]
def yama(Yz, xs, ys, zyon, off, kal, sis=None):
    """yüzeye önden (zyon=1) ya da arkadan (-1) ışınla oturan kalın dikdörtgen levha (cep, kapak): xs × ys ızgarası, off yüzeyden yükseklik, sis(u, v) ek kabarıklık"""
    X, Yy = np.meshgrid(xs, ys, indexing="ij"); O = np.c_[X.ravel(), Yy.ravel(), np.full(X.size, .6 * zyon)]; d = np.tile([0, 0, -zyon * 1.0], (X.size, 1)); t = Yz.isin(O, d, 1.3)[0]
    ok = np.isfinite(t); t = np.where(ok, t, np.median(t[ok])); q = O + d * t[:, None]; _, fi, w, _ = Yz.yakin(q); N = disa(nrm(Yz.al(Yz.n, fi, w)), np.array([0, 0, zyon * 1.0]))
    u_, v_ = np.meshgrid(np.linspace(0, 1, len(xs)), np.linspace(0, 1, len(ys)), indexing="ij"); h = np.full(X.size, float(off)) + (sis(u_, v_).ravel() if sis else 0); G = (q + N * h[:, None]).reshape(len(xs), len(ys), 3)
    n = np.cross(np.gradient(G, axis=0), np.gradient(G, axis=1)).reshape(-1, 3)
    if (n * N).sum() < 0: G = G[:, ::-1]
    return Y.levha(G, kal, .5)



# ================================================================ 1) kolsuz boğazlı koyu üst (yeleğin dik yakasının üstünden görünür)
ic_alt = kalca - .020 * o; Q0, RK = -.004 * o, .080 * o
Bi = T.govde_boru(ic_alt - .03, uc, lambda y, A: .0048 * o, sark=.25)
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
    d, fi, w = T.Y.isaretli(p, 8); a_ = Y.smin(d - .0046 * o, T.boru_uzak(p, Bi), .010) + .25 * ss(ny + .010 * o, ny + .034 * o, p[:, 1]); return Y.smin(a_, boyun_tup(p), .006)
v, f = K.sdf_ag(alan_ic, [-.40, ic_alt - .04, -.22], [.40, ny + .11 * o, .22], h=.0085, yum=1.3, duz=5)
bz = ny + .062 * o; bogaz = lambda p: bz - p[:, 1] - .38 * np.maximum(p[:, 2] - zn, 0)
v, f = K.kes(v, f, bogaz(v)); v, f = K.kes(v, f, v[:, 1] - ic_alt); v, f = K.kes(v, f, kol_oyuk(v, Q0, RK)); v, f = K.en_buyuk(v, f); v = K.kenar_duz(v, f, sig=.008)
Wi = omuz_agirligi(K.agirlik(v, f, T.Y, T.W, 10), v, 9.0); iv, iW, i_f = v.copy(), Wi, f.copy()
V2, F2, src, ast = K.kenarla(v, f, .0030, .010, adim=3); tek("ic", V2, F2, np.where((ast > .6)[:, None], ICR * .6, boya(v, f, ICR, .8, .02, yum=10)[src]), Wi[src]); HED["ic"] = 2400
L = [l for l in K.donguler(f) if v[l][:, 1].mean() > ny]
if L:
    P = Y.yumusat(Y.yeniden(v[max(L, key=len)], 56, True), 2, True); N = nrm((P - P.mean(0)) * [1, .15, 1])
    vv, ff, _ = Y.supur(P, N, np.tile(-UP, (56, 1)), Y.yuvar(.0055, .016 * o, .0024) - [.0022, .002], True); tek("ic_bogaz", vv, ff, ICR * 1.10, kopya(vv, iv, iW)); HED["ic_bogaz"] = 400

# ================================================================ 2) çıplak üst kol (kol oyuğundan dirseğin altındaki kolluğa): ten bedenin kendi derisinden
T_UST, T_ALT = 1.14, 2.05   # alt ucu eldivenin ağzının altına girer (1.95'te bilekte çıplak aralık kalıyordu)                                                                              # kolluk: dirseğin hemen altından bileğe (eski tasarım)
tv, tf, tW = [], [], []
for sd, y_ in Y.YON.items():
    a, b = j[sd + "UpperArm"], j[sd + "LowerArm"]; e = nrm((b - a)[None])[0]; qq = (T.v - a) @ e; dik = np.linalg.norm(T.v - a - np.outer(qq, e), axis=1); t, _ = T.kol_t(T.v, sd)
    s_ = np.where(T.v[:, 0] * y_ > .03, np.minimum(np.minimum(qq - (Q0 - .016), (RK + .016) - dik), (T_UST + .07 - t) * .28), -1)
    q, fq, Wq, nq = K.kes(T.v, T.f, s_, T.W, T.n); q, fq, Wq, nq = K.en_buyuk(q, fq, Wq, nq); tv.append(q + nrm(nq) * .0006); tf.append(fq + sum(len(x) for x in tv[:-1])); tW.append(Wq)
tv, tf, tW = np.concatenate(tv), np.concatenate(tf), np.concatenate(tW); tek("ten", tv, tf, np.tile(TEN, (len(tv), 1)), tW)

# ================================================================ 3) bol siyah pantolon (baldırda sargının içine girer, üstünde kabarır) + bej sargı + sağ uylukta bant ve çanta
bel = kalca + .052 * o; sb = ay + .45 * (diz - ay)
kb = T.govde_boru(j["LeftUpperLeg"][1] - .01, bel + .02, lambda y, A: .0100 * o, sark=.06)
def pay_p(y):
    bol = .0120 + .0050 * ss(bel - .06, bel - .22, y) + .0070 * ss(diz + .10, diz - .06, y) + .0120 * np.exp(-((y - sb - .040 * o) / (.032 * o)) ** 2)
    k = ss(sb + .020 * o, sb - .004, y); return (bol * (1 - k) + .0040 * k) * o
def alan_p(p): d, fi, w = T.Y.isaretli(p, 8); return Y.smin(d - pay_p(p[:, 1]), T.boru_uzak(p, kb), .008)
v, f = K.sdf_ag(alan_p, [-.30, ay - .02, -.22], [.30, bel + .03, .22], h=.0092, yum=1.3, duz=5); v, f = K.kes(v, f, bel - v[:, 1]); v, f = K.kes(v, f, v[:, 1] - (sb - .004)); v, f = K.en_buyuk(v, f); v = K.kenar_duz(v, f)
n = K.normaller(v, f); x, y, z = v.T; ba = np.where(x > 0, 1, -1); lx = x - ba * np.interp(y, [ay, diz, j["LeftUpperLeg"][1]], [abs(j["LeftFoot"][0]), abs(j["LeftLowerLeg"][0]), abs(j["LeftUpperLeg"][0])]); an = np.arctan2(lx * ba, z)
h = .0032 * np.exp(-((y - sb - .035 * o) / .030) ** 2) * np.sin(y * 120 + 1.1 * np.sin(an * 2 + ba) + .7 * np.sin(an * 3 + .5))                 # sargı üstünde kabaran paça
h += .0022 * np.exp(-((y - diz - .01) / .040) ** 2) * ss(.2, -.6, np.cos(an)) * np.sin((y - diz) * 80 + an * 1.4)                                 # diz arkası
h += .0018 * ss(diz + .04, diz + .20, y) * ss(kalca - .10, kalca - .22, y) * np.sin(an * 5 + y * 30) * .6                                         # uylukta uzun katlar
v = K.duzle(v + n * (h * o)[:, None], f, 1); Wp = K.agirlik(v, f, T.Y, T.W, 16); Wh = np.zeros_like(Wp); Wh[:, bi("Hips")] = 1; kb_ = ss(kalca - .035 * o, kalca + .025 * o, v[:, 1])[:, None]; Wp = Wp * (1 - kb_) + Wh * kb_
pv, pW, pf = v.copy(), Wp, f.copy(); Yp = K.Yuzey(v, f); V2, F2, src, ast = K.kenarla(v, f, .0030, .010, adim=3); tek("pant", V2, F2, boya(v, f, PANT, .8, .025, yum=12)[src], Wp[src]); HED["pant"] = 3000
for sd in Y.YON:                                                                                       # baldırda bej sargı: ayak bileğinden pantolonun ağzına
    a, b = j[sd + "LowerLeg"], j[sd + "Foot"]; ek = nrm((b - a)[None])[0]; y0_, y1_ = ay + .040 * o, sb + .012 * o; n_ = max(5, int(round((y1_ - y0_) / (.0175 * o))))
    for i in range(n_):
        yy = y0_ + (i + .5) * (y1_ - y0_) / n_; t_ = (a[1] - yy) / (a[1] - b[1]); mer = a + (b - a) * t_; e = (.13, -.10)[i % 2]
        vv, ff, _, _, _ = Y.halka(T, T.Y, mer, -ek, .0200 * o, .0024, yuk=.0058 * o + .0005 * i, na=28, egim=(e, .04), ic=.002); tek("sargi", vv, ff, WR * (.95 - .06 * (i % 2)))
a, b = j["RightUpperLeg"], j["RightLowerLeg"]; e = nrm((b - a)[None])[0]                               # sağ uylukta iki bej bant + koyu çanta (eski tasarım)
for s_ in (.42, .53):                                                                                   # yeleğin eteğinden uzakta (koşuda uyluk kalkınca çanta eteği deliyordu)
    vv, ff, _, _, _ = Y.halka(T, Yp, a + (b - a) * s_, e, .020 * o, .0036, yuk=.0040, na=48, yum=2.0, ic=.002); tek("bant", vv, ff, boya(vv, ff, WR * .92, .5, .02, yum=2), kopya(vv, pv, pW))   # ağırlık pantolondan (tek kemikle kalça dönünce pantolona gömülüyordu)
mer = a + (b - a) * .48; q, nq = At.at(Yp, (mer + np.array([-.3, 0, .01 * o]))[None], np.array([-1.0, 0, 0]), .02); Zt = nrm((nq[0] * [1, 0, 1])[None])[0]; Yt_ = nrm((-e - Zt * (-e @ Zt))[None])[0]; Xt = np.cross(Yt_, Zt)
vv, ff = Y.kutu(q[0] + Zt * .016 * o, Xt, Yt_, Zt, .032 * o, .046 * o, .014 * o, .006); Wes = kopya(q[:1], pv, pW); tek("esya", vv, ff, boya(vv, ff, KOYU * 1.2, .6, .02, yum=3), np.repeat(Wes, len(vv), 0))
vv, ff = Y.kutu(q[0] + Zt * .0305 * o + Yt_ * .024 * o, Xt, Yt_, Zt, .033 * o, .020 * o, .0030, .0020); tek("esya", vv, ff, boya(vv, ff, KOYU, .6, .02, yum=3), np.repeat(Wes, len(vv), 0))
vv, ff = Y.kutu(q[0] + Zt * .0338 * o + Yt_ * .009 * o, Xt, Yt_, Zt, .0055 * o, .0040 * o, .0016, .0012); tek("esya", vv, ff, GR, np.repeat(Wes, len(vv), 0)); HED["esya"] = 500

# ================================================================ 4) KALIN YELEK: kalçanın altına iner, önde dik yaka, derin kol oyuğu
y_et = kalca - .048 * o; cz = float(np.median(T.v[(np.abs(T.v[:, 1] - gy) < .01) & (T.kolW < .1)][:, 2]))
hw = T.W[:, bi("Head")] < .25; fb = T.f[hw[T.f].all(1)]; gv, gf, gk, gW = K.ayikla(T.v, fb, T.kolW[:, None], T.W.astype(float)); sec = [k for k, x in enumerate(AD) if x.startswith("J_Sec")]
gW = gW.copy(); gW[:, bi("UpperChest")] += gW[:, sec].sum(1); gW[:, sec] = 0; Yg = K.Yuzey(gv, gf)
B = T.govde_boru(y_et - .04, uc + .02, lambda y, A: (.0150 + .0035 * ss(uc, y_et + .10, y)) * o, sark=.05)
EKY = .0140 * o                                                                                        # dik yakanın boyundan uzaklığı (boğazlığın 8 mm dışı)
def alan_v(p):
    d, fi, w = Yg.isaretli(p, 8); a_ = Y.smin(d - .0145 * o, T.boru_uzak(p, B), .012); return np.maximum(Y.smin(a_, boyun_tup(p, EKY), .010), p[:, 1] - (ny + .07 * o))
v0, f0 = K.sdf_ag(alan_v, [-.36, y_et - .05, -.28], [.36, ny + .10 * o, .32], h=.0085, yum=1.5, duz=6); v0, f0 = K.en_buyuk(v0, f0)
yaka = lambda p: (ny + .038 * o - p[:, 1]) - .30 * np.maximum(p[:, 2] - zn, 0)                       # dik yaka: arkada yüksek, önde biraz alçak
v, f = K.kes(v0, f0, yaka(v0)); an_ = np.arctan2(v[:, 0], v[:, 2] - cz); v, f = K.kes(v, f, v[:, 1] - (y_et - .010 * o * np.cos(2 * an_)))   # önde ve arkada etek biraz uzun
v, f = K.kes(v, f, kol_oyuk(v, -.016 * o, .097 * o)); v, f = K.en_buyuk(v, f); v = K.kenar_duz(v, f, sig=.009)
kol_l = [l for l in K.donguler(f) if np.abs(v[l][:, 0]).mean() > .09]; kolt = float(min(v[l][:, 1].min() for l in kol_l)) if kol_l else uc - .06
n = K.normaller(v, f); an = np.arctan2(v[:, 0], v[:, 2] - cz); aa = np.abs(an); y = v[:, 1]
oy = (.0010 * np.sin(an * 7 + y * 16) - .0022 * np.exp(-((aa - np.pi / 2) / .05) ** 2) * ss(kolt, kolt - .04, y)) * o                   # kumaş dalgası + yan dikiş oluğu
oy += .0016 * o * ss(y_et + .06 * o, y_et, y) * np.sin(an * 9 + 1.3)                                    # etekte hafif kıvrım
v = K.duzle(v + n * oy[:, None], f, 1)
print("YELEK köşe", len(v), "koltuk y %.3f" % kolt, "döngü", sorted([len(l) for l in K.donguler(f)])[::-1])
Wv = omuz_agirligi(K.agirlik(v, f, Yg, gW, 20), v, 9.0); be_ = (.75 * ss(kalca + .030 * o, y_et + .004 * o, v[:, 1]))[:, None]; Wv = Wv * (1 - be_) + kopya(v, pv, pW) * be_   # etek pantolonla oynar (koşuda kalkan uyluk eteği önden deliyordu)
yv, yW, yf = v.copy(), Wv, f.copy(); Yv = K.Yuzey(yv, yf)
V2, F2, src, ast = K.kenarla(v, f, .0060, .020, adim=3); tek("yelek", V2, F2, np.where((ast > .6)[:, None], VE * .55, boya(v, f, VE, .9, .035, yum=10)[src]), Wv[src]); HED["yelek"] = 5200
ortulen_sil(("ic",), Yv)
for l in K.donguler(f):                                                                                # bütün kenarlar: koyu biye
    P = Y.yumusat(Y.yeniden(v[l], max(60, int(len(l) * 1.1)), True), 1.2, True); q, fi, w, _ = Yv.yakin(P); N = nrm(Yv.al(Yv.n, fi, w)); Tg = nrm(np.roll(P, -1, 0) - np.roll(P, 1, 0)); Bn = nrm(np.cross(N, Tg))
    ic_ = Yv.yakin(P + Bn * .006)[0]; ic_y = np.linalg.norm(ic_ - (P + Bn * .006), axis=1) < .003; Bn = np.where(ic_y[:, None], Bn, -Bn)
    vv, ff, _ = Y.supur(P, N, Bn, Y.yuvar(.0064, .0105 * o, .0026) - [.0030, .0012], True); tek("biye", vv, ff, VE * .70, kopya(vv, yv, yW)); HED["biye"] = 900
# önde ortadan inen kapanma şeridi
yy = np.linspace(y_et - .006 * o, ny + .030 * o, 90); O = np.c_[np.zeros(90), yy, np.full(90, .6)]; t_ = Yv.isin(O, np.tile(-ON, (90, 1)), .9)[0]; ok = np.isfinite(t_)
vv, ff, _ = Y.serit(Yv, O[ok] - ON * t_[ok][:, None], .012 * o, .0026, yuk=.0004); tek("serit", vv, ff, VE * .80, kopya(vv, yv, yW))
# altta iki kapaklı cep + gri çıtçıt
for sg in (1, -1):
    xs = sg * np.linspace(.030, .098, 12) * o; xs = xs[::sg]
    vv, ff = yama(Yv, xs, np.linspace(kalca + .004 * o, kalca + .074 * o, 10), 1, .0026, .0030, lambda u, w: .0030 * o * np.sin(np.pi * u) * np.sin(np.pi * w)); tek("cep", vv, ff, boya(vv, ff, VE * 1.03, .6, .02, yum=3), kopya(vv, yv, yW))
    xs2 = sg * np.linspace(.026, .102, 12) * o; xs2 = xs2[::sg]
    vv, ff = yama(Yv, xs2, np.linspace(kalca + .052 * o, kalca + .090 * o, 6), 1, .0072, .0034); tek("cep", vv, ff, boya(vv, ff, VE * 1.08, .6, .02, yum=3), kopya(vv, yv, yW))
    q, nq = At.at(Yv, np.array([[sg * .064 * o, kalca + .060 * o, .5]]), ON, .5); vv, ff = At.cit(q[0] + nq[0] * .0108, nq[0], .0055 * o, .0030); tek("citcit", vv, ff, GR, kopya(vv, yv, yW))
HED["cep"] = 900
# yanda ön ve arka yeleği bağlayan iki koyu kayış
for sg in (1, -1):
    for yb in (gy - .080 * o, kalca + .060 * o):
        A_ = np.linspace(1.22, 1.92, 24); dirs = np.stack([sg * np.sin(A_), 0 * A_, np.cos(A_)], 1); q, _ = At.at(Yv, np.tile([0, yb, cz], (24, 1)), dirs, .5)
        vv, ff, _ = Y.serit(Yv, q, .016 * o, .0030, yuk=.0006); tek("kayis", vv, ff, boya(vv, ff, ST, .5, .02, yum=2), kopya(vv, yv, yW))
        q, nq = At.at(Yv, np.array([[0, yb, cz]]), np.array([[sg * np.sin(1.42), 0, np.cos(1.42)]]), .5); Zt = disa(nq[0], np.array([sg, 0, 0.3]))[0]; Xt = nrm(np.cross(UP, Zt)[None])[0]; Yt_ = np.cross(Zt, Xt)
        vv, ff = Y.kutu(q[0] + Zt * .0050, Xt, Yt_, Zt, .0080 * o, .0095 * o, .0016, .0010); tek("toka", vv, ff, GR * .9, kopya(vv, yv, yW))
# belin arkasında yatay tomar (eski tasarım)
q, nq = At.at(Yv, np.array([[0, kalca + .034 * o, cz - .3]]), -ON, .5); nb = nrm((nq[0] * [1, 0, 1])[None])[0]; RT = .023 * o; c0 = q[0] + nb * (RT + .0060)
ax = np.linspace(-.150, .150, 60) * o; s = (ax - ax[0]) / (ax[-1] - ax[0]); uc_ = np.minimum(s, 1 - s)
R = (RT * (.86 + .14 * ss(0, .03, uc_)) + .005 * o * ss(.09, .08, uc_)) * np.sqrt(ss(0, .025, uc_)) + .0015
tP = c0 + np.outer(ax, [1.0, 0, 0]); vv, ff = torna(tP[0], [1.0, 0, 0], ax - ax[0], R, 28)
A_ = np.r_[np.tile(np.linspace(0, 2 * np.pi, 28, endpoint=False), 60), 0, 0]; kap = np.r_[np.repeat(uc_ < .09, 28), True, True]
Wtom = kopya(c0[None], yv, yW); tek("tomar", vv, ff, np.where(kap[:, None], TOMK, TOM * (1 - .12 * np.abs(np.sin(A_ * 2)))[:, None]), np.repeat(Wtom, len(vv), 0)); HED["tomar"] = 1400
Yto = K.Yuzey(vv, ff); tom_v, tom_f = vv.copy(), ff.copy()
for sx in (-.085, .085):
    m = tP[np.argmin(np.abs(ax - sx * o))]; vv, ff, _, _, _ = Y.halka(T, Yto, m, np.array([1.0, 0, 0]), .011 * o, .0028, yuk=.0005, na=40, yum=1.0, ic=.001); tek("tomar_bag", vv, ff, ST * 1.2, np.repeat(Wtom, len(vv), 0))
    ust = q[0] + np.array([sx * o, .030 * o, 0]) + nb * .004; alt_ = m + nb * (RT * .85); P2 = np.stack([ust + (alt_ - ust) * k for k in np.linspace(0, 1, 8)])
    vv, ff, _ = Y.supur(P2, np.tile(nb, (8, 1)), np.tile([1.0, 0, 0], (8, 1)), Y.yuvar(.0028, .014 * o, .0011) - [0, .007 * o]); tek("tomar_bag", vv, ff, ST * 1.2, np.repeat(Wtom, len(vv), 0))

# ================================================================ 5) İRİ KÖŞELİ OMUZ LEVHALARI: yakanın yanından başlar, omuzdan dışa / aşağı eğilir, kolun üstünden taşar
fb2 = T.f[(T.kafaW[T.f] < .3).all(1)]; Yust = K.Yuzey(np.r_[T.v, yv], np.r_[fb2, yf + len(T.v)])
NU, NV = 26, 18; PLv, PLf, PLW = [], [], []; KAL_L = .0130 * o
for sd, y_ in Y.YON.items():
    S = j[sd + "UpperArm"]; sx = abs(S[0]); x0 = NO[1, 0] + EKY + .010 * o; x1 = sx + .088 * o
    u = np.linspace(0, 1, NU); xs = x0 + (x1 - x0) * u; qv = np.linspace(-1, 1, NV); hw_ = (.074 + .024 * u) * o; zc = S[2] + .004 * o
    X = y_ * np.repeat(xs[:, None], NV, 1); Z = zc + qv[None] * hw_[:, None]; O = np.stack([X, np.full_like(X, ny + .30), Z], 2).reshape(-1, 3)
    t = Yust.isin(O, np.tile(-UP, (len(O), 1)), .9)[0]; H = np.where(np.isfinite(t), ny + .30 - t, -9.0).reshape(NU, NV)
    clr = .0110 * o; ish = int(np.argmin(np.abs(xs - sx))); hin, hsh = H[0, NV // 2], H[ish, NV // 2]; sl = (hsh - hin) / max(sx - x0, .01)
    SL = hin + sl * (xs - x0) - .30 * np.maximum(xs - sx, 0)                                            # omuz ekleminden ötede biraz daha dik iner (kolun üstünden taşar)
    # sert levha: her dilimde aynı parabol kesit (y = hc - c q²), hc o dilimde bedene değmeyecek en alçak yer; beden çukurlarını izlemez (izleyince öndeki kenar göğse sarkıp boynuz gibi kıvrılıyordu)
    cq = .016 * o; hc = np.maximum(SL + clr, (H + clr + cq * qv[None] ** 2).max(1)); hc = np.maximum(g1(np.maximum.accumulate(hc[::-1])[::-1] * 0 + hc, 1.2, mode="nearest"), hc)
    Bt = hc[:, None] - cq * qv[None] ** 2
    Bg = np.stack([X, Bt, Z], 2); nB = np.cross(np.gradient(Bg, axis=0), np.gradient(Bg, axis=1)); nB = nB / np.linalg.norm(nB, axis=2, keepdims=True); nB = np.where((nB[..., 1:2] < 0), -nB, nB)
    G = Bg + nB * KAL_L
    if (np.cross(np.gradient(G, axis=0), np.gradient(G, axis=1))[..., 1]).mean() < 0: G, Bg, nB = G[:, ::-1], Bg[:, ::-1], nB[:, ::-1]
    vg, fg = Y.levha(G, KAL_L, .5)
    # ağırlık elle: içte göğüs + köprücük, omuz ekleminden ötede yarısı kolla iner (en yakın köşeden alınca yakanın boyun ağırlığı geliyordu: başı eğince levha kanat gibi kalkıyordu)
    # içte yeleğin ağırlığı (yelekle birlikte döner; boyun / baş payı göğse), omuz ekleminden ötede köprücük + yarısı kol (en yakın beden köşesinden alınca yakanın boyun ağırlığı
    # geliyordu, elle sabit köprücük verince de duruş pozunda omzu kalkan tarafta levha yelekten fazla dönüp kanat gibi kalkıyordu)
    wu = ss(.45, 1.0, np.repeat(u[:, None], NV, 1))[..., None]; Wy = kopya(Bg.reshape(-1, 3), yv, yW); Wy[:, bi("UpperChest")] += Wy[:, bi("Neck")] + Wy[:, bi("Head")]; Wy[:, [bi("Neck"), bi("Head")]] = 0
    Wy = g1(g1(Wy.reshape(NU, NV, -1), 2.0, axis=0, mode="nearest"), 1.5, axis=1, mode="nearest"); Wy = Wy / Wy.sum(2, keepdims=True)
    We_ = np.zeros_like(Wy); We_[..., bi(sd + "Shoulder")] = .85; We_[..., bi(sd + "UpperArm")] = .15; gW_ = Wy * (1 - wu) + We_ * wu   # kol payı az: koşuda kol sallanınca levha dikiliyordu
    Wl = kopya(vg, np.r_[Bg.reshape(-1, 3), G.reshape(-1, 3)], np.r_[gW_.reshape(-1, gW_.shape[2]), gW_.reshape(-1, gW_.shape[2])])
    _, ii = cKDTree(np.r_[Bg.reshape(-1, 3), G.reshape(-1, 3)]).query(vg); ii = ii % (NU * NV); iu, iv_ = ii // NV, ii % NV; ken = (iu >= NU - 2) | (iv_ <= 1) | (iv_ >= NV - 2)
    tek("plaka", vg, fg, np.where(ken[:, None], VE * .80, boya(vg, fg, VE * 1.10, .6, .03, yum=4)), Wl); HED["plaka"] = 1700; PLv.append(vg); PLf.append(fg + sum(len(x) for x in PLv[:-1])); PLW.append(Wl)
    eP = Y.yumusat((G[-1] + Bg[-1]) / 2 + nrm(G[-1] - G[-2]) * .0010, 1.0)
    # dış kenar boyunca kalın rulo
    tg = nrm(np.gradient(eP, axis=0)); nn_ = nrm(np.cross(tg, UP) * (1 if (np.cross(tg, UP)[:, 0] * y_).mean() > 0 else -1)); prof = Y.yuvar(.0150 * o, .0150 * o, .0068 * o, 4) - [.0080 * o, .0075 * o]
    vv, ff, _ = Y.supur(eP, nn_, nrm(np.cross(nn_, tg)), prof); tek("plaka_rulo", vv, ff, VE * .74, kopya(vv, vg, Wl)); HED["plaka_rulo"] = 500
    # levhayı yeleğe bağlayan ön / arka kayış + göğüste gri toka (önde)
    for zy in (1, -1):
        iv0 = NV - 1 if (Bg[0, -1, 2] - Bg[0, 0, 2]) * zy > 0 else 0; iu0 = int(NU * .16); pa = Bg[iu0, iv0] + nB[iu0, iv0] * .002
        pb, _ = At.at(Yv, np.array([[pa[0], gy + .010 * o, zy * .5]]), np.array([0, 0, zy * 1.0]), .5); pb = pb[0]                      # dik iner (çapraz inince kol oyuğunun önünden geçiyordu)
        tt = np.linspace(0, 1, 16)[:, None]; Pk = pa * (1 - tt) + pb * tt; dz = np.array([0, 0, zy * 1.0]); q_, nq_ = At.at(Yv, Pk, dz, .3)
        Pk = np.where(((Pk - q_) * dz).sum(1)[:, None] < .0035, q_ + nq_ * .0035, Pk); Pk = Y.yumusat(Pk, 1.0); Nk = disa(At.at(Yv, Pk, dz, .3)[1], dz)
        Tk = nrm(np.gradient(Pk, axis=0)); Bk = nrm(np.cross(Nk, Tk)); vv, ff, _ = Y.supur(Pk, Nk, Bk, Y.yuvar(.0030, .0140 * o, .0012) - [.0008, .0070 * o]); tek("kayis", vv, ff, boya(vv, ff, ST, .5, .02, yum=2), kopya(vv, yv, yW))
        if zy > 0:
            k_ = int(np.argmin(np.abs(Pk[:, 1] - (ny - .095 * o)))); vv, ff = Y.kutu(Pk[k_] + Nk[k_] * .0040, Bk[k_], Tk[k_], Nk[k_], .0105 * o, .0140 * o, .0024, .0014); tek("toka", vv, ff, boya(vv, ff, GR, .4, .01, yum=2), kopya(vv, yv, yW))
            vv, ff = Y.kutu(Pk[k_] + Nk[k_] * .0058, Bk[k_], Tk[k_], Nk[k_], .0060 * o, .0090 * o, .0012, .0008); tek("toka", vv, ff, GR * .55, kopya(vv, yv, yW))
HED["kayis"] = 1200; HED["toka"] = 600
PLv, PLf, PLW = np.concatenate(PLv), np.concatenate(PLf), np.concatenate(PLW)

# ================================================================ 6) dirsek altından bileğe siyah kolluk (üst ağzı kıvrık) + üç kayış ve metal toka
def alan_k(p):
    d, fi, w = T.Y.isaretli(p, 8); t = np.where(p[:, 0] > 0, T.kol_t(p, "Left")[0], T.kol_t(p, "Right")[0]); return d - (.0040 + .0012 * ss(1.1, 1.5, t) + .0006 * ss(T_ALT - .25, T_ALT, t)) * o
for sd, y_ in Y.YON.items():
    a, b, c = j[sd + "UpperArm"], j[sd + "LowerArm"], j[sd + "Hand"]; P_ = np.stack([a + (b - a) * .9, b, c]); lo = P_.min(0) - .09; hi = P_.max(0) + .09
    v, f = K.sdf_ag(alan_k, lo, hi, h=.0060, yum=1.1, duz=4); t, d = T.kol_t(v, sd); v, f = K.kes(v, f, np.where((v[:, 0] * y_ > .05) & (d < .10), np.minimum(t - T_UST, T_ALT - t) * .28, -1)); v, f = K.en_buyuk(v, f); v = K.kenar_duz(v, f, sig=.006)
    n = K.normaller(v, f); t, _ = T.kol_t(v, sd); ka = np.arctan2(v[:, 2] - b[2], (v[:, 0] - b[0]) * y_)
    v = K.duzle(v + n * (.0008 * o * np.sin(t * 36 + 1.2 * np.sin(ka * 2)) * ss(T_UST, T_UST + .15, t))[:, None], f, 1); W = K.agirlik(v, f, T.Y, T.W, 8)
    V2, F2, src, ast = K.kenarla(v, f, .0026, .008, adim=3); tek("kolluk", V2, F2, np.where((ast > .6)[:, None], ICR * .6, boya(v, f, ICR * 1.05, .7, .015, yum=8)[src]), W[src]); HED["kolluk"] = 2000
    e = nrm((b - a)[None])[0]; ef = nrm((c - b)[None])[0]
    for l in K.donguler(f):                                                                            # yalnız üst ağız kalın kıvrık (alt ağız eldivenin altında)
        P = v[l]; tl, _ = T.kol_t(P, sd)
        if tl.mean() > 1.5: continue
        P = Y.yumusat(Y.yeniden(P, 56, True), 1.5, True); N = nrm(P - b - np.outer((P - b) @ ef, ef)); vv, ff, _ = Y.supur(P, N, np.tile(ef, (56, 1)), Y.yuvar(.0088, .019 * o, .0036) - [.0046, .007 * o], True)   # içe 4.6 mm: kolluğun kesik ağzını tam örter (ince rulo altından ten görünüyordu)
        tek("kolluk_agiz", vv, ff, ICR * 1.35, kopya(vv, v, W)); HED["kolluk_agiz"] = 600
    Yq = K.Yuzey(v, f); dd = dis_yon(sd, y_, ef)
    for ss_ in (1.32, 1.56, 1.80):
        vv, ff, _, Pq, Nq = Y.halka(T, Yq, b + (c - b) * (ss_ - 1), ef, .0105 * o, .0026, yuk=.0004, na=44, egim=(.03, .0), ic=.0015); tek("kol_kayis", vv, ff, boya(vv, ff, KOYU * 1.5, .5, .02, yum=2), kopya(vv, v, W))
        k_ = int(np.argmax(Nq @ dd)); Zt = Nq[k_]; Yt_ = ef - Zt * (ef @ Zt); Yt_ = nrm(Yt_[None])[0]; Xt = np.cross(Yt_, Zt)
        vv, ff = Y.kutu(Pq[k_] + Zt * .0040, Xt, Yt_, Zt, .0070 * o, .0085 * o, .0015, .0009); tek("kol_toka", vv, ff, GR * .95, kopya(vv, v, W))

def say_yaz(ad):
    ag = {}
    for p in T.parca:
        if not np.isfinite(p["v"]).all(): print("SONLU DEĞİL", p["ad"], int((~np.isfinite(p["v"])).any(1).sum()))
        ag[p["ad"]] = ag.get(p["ad"], 0) + len(p["f"])
    print(ad, "üçgen", sum(ag.values()), sorted(ag.items(), key=lambda q: -q[1])[:20]); T.sade(HED)
    os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); T.yaz(ad + "_" + g, "ozgun"); print("YAZILDI", ad, g)
say_yaz("set_anbu_suna"); TEMEL = list(T.parca)


# ================================================================ ÇEŞİTLER: pelerin (omuz tepesinden aşağı düşen zarf: bedene yapışmaz, levhaların sırt yarısının üstünden iner)
hwp = (T.kolW < .2) & (T.kafaW < .3); fbp = T.f[hwp[T.f].all(1)]
Ysrt = K.Yuzey(np.r_[T.v, yv, PLv, tom_v, pv], np.r_[fbp, yf + len(T.v), PLf + len(T.v) + len(yv), tom_f + len(T.v) + len(yv) + len(PLv), pf + len(T.v) + len(yv) + len(PLv) + len(tom_v)])   # pantolon da: uzun pelerin bol paçayı delmesin
zc0 = j["Chest"][2]; zyb = NO[1, 2] - EKY - .010 * o                                                    # dik yakanın arkası
def govde_halka(vv):
    dort = [bi(x) for x in ("Hips", "Spine", "Chest", "UpperChest")]; tm = (T.kolW < .1) & (T.kafaW < .1) & (T.bacW < .3)
    Wt = T.W[:, dort].copy(); Wt[:, 3] += T.W[:, sec].sum(1); Wt = Wt / np.maximum(Wt.sum(1, keepdims=True), 1e-6); ys = np.linspace(kalca - .12, uc + .06, 48); H = np.full((len(ys), 4), np.nan)
    for i, y in enumerate(ys):
        k = tm & (np.abs(T.v[:, 1] - y) < .018)
        if k.sum() > 5: H[i] = Wt[k].mean(0)
    ok = ~np.isnan(H[:, 0]); H = np.stack([np.interp(ys, ys[ok], H[ok, c]) for c in range(4)], 1); H = g1(H, 1.5, axis=0, mode="nearest")
    R = np.zeros((len(vv), T.W.shape[1])); R[:, dort] = np.stack([np.interp(vv[:, 1], ys, H[:, c]) for c in range(4)], 1); return R / R.sum(1, keepdims=True)
PEL_LEV = True
def pel_agirlik(vv):
    m = ss(uc - .070 * o, uc + .010 * o, vv[:, 1])[:, None]; kv_, kW_ = (np.r_[yv, PLv], np.r_[yW, PLW]) if PEL_LEV else (yv, yW); W = govde_halka(vv) * (1 - m) + kopya(vv, kv_, kW_) * m; return W / W.sum(1, keepdims=True)
def gergin(d, R, r0):
    """askı noktasından aşağı gergin kumaş: (0, r0) + engel noktalarının üst dışbükey örtüsü, en geniş yerden sonra dik iner (sırttaki tomar / kürek kemiği basamak bırakmaz)"""
    P = sorted([(0.0, r0)] + [(a_, b_) for a_, b_ in zip(d, R) if a_ > 0]); H = []
    for p in P:
        while len(H) >= 2 and (H[-1][0] - H[-2][0]) * (p[1] - H[-2][1]) - (H[-1][1] - H[-2][1]) * (p[0] - H[-2][0]) >= 0: H.pop()
        H.append(p)
    hx, hy = np.array(H).T; return np.maximum.accumulate(np.interp(d, hx, hy))
def pelerin(Amax_d, rside, hem, NY, kal, renk, ad_, acil=.0, Ys=None, dugme=True, ara=.0100):
    Ysrt_ = Ysrt if Ys is None else Ys
    Amax = np.radians(Amax_d); NA = 41; A = np.linspace(-Amax, Amax, NA); dA = np.stack([np.sin(A), 0 * A, -np.cos(A)], 1)
    rtop = (zc0 - zyb - .004) + (rside - (zc0 - zyb - .004)) * ss(0, 1, np.abs(A) / Amax) ** .8
    Pt = np.c_[dA[:, 0] * rtop, np.full(NA, ny), zc0 + dA[:, 2] * rtop]; qt, _ = At.at(Ysrt_, Pt, UP, .30)
    y0k = ny + .004 * o; qt[:, 1] = np.maximum(qt[:, 1], y0k - .080 * o * ss(.40, 1.0, np.abs(A) / Amax)) + .004
    hm = hem(A / Amax); u = np.linspace(0, 1, NY); RR = np.zeros((NY, NA)); YY = qt[:, 1][None] + (hm - qt[:, 1])[None] * u[:, None]
    for i in range(NY):
        mer = np.c_[np.zeros(NA), YY[i], np.full(NA, zc0)]; qo, _ = At.at(Ysrt_, mer, dA, .50); RR[i] = ((qo - mer) * dA).sum(1)
    r0 = ((qt - np.c_[np.zeros(NA), qt[:, 1], np.full(NA, zc0)]) * dA).sum(1); dd_ = (YY[0][None] - YY)
    RH = np.stack([gergin(dd_[:, k], np.maximum(RR[:, k], 0), r0[k]) for k in range(NA)], 1); RS = g1(RH, 1.4, axis=1, mode="nearest")
    RR = np.maximum(RS, RH - .004 * o) + ara * o + acil * o * u[:, None] ** 1.6                    # A açılımı: etek aşağı doğru genişler
    kv = ss(.10, 1.0, u)[:, None] ** 1.3 * (.0070 * np.sin(A * 6.5 + .5 + .6 * u[:, None]) + .0035 * np.sin(A * 11 + 1.7 - .8 * u[:, None]) + .0015 * np.sin(A * 17 + .2)) * o * min(1, (YY[0, 0] - hm.mean()) / (.5 * o))
    RR = g1(g1(RR + kv, 1.0, axis=0, mode="nearest"), .8, axis=1, mode="nearest"); G = np.stack([dA[None, :, 0] * RR, YY, zc0 + dA[None, :, 2] * RR], 2); G[0] = qt + np.c_[dA[:, 0], np.zeros(NA), dA[:, 2]] * .003 + UP * .004
    G[1] = (G[0] * .35 + G[2] * .65); vg, fg = Y.levha(G, kal, .5); Wg = pel_agirlik(vg)
    tek(ad_, vg, fg, boya(vg, fg, renk, .75, .03, yum=6), Wg)
    tg = lambda k: np.tile(nrm(np.array([[np.cos(A[k]), 0, np.sin(A[k])]])), (NY, 1))
    for P, N, B_ in ((G[-1], dA, np.tile(UP, (NA, 1))), (G[:, 0], np.tile(dA[0], (NY, 1)), tg(0)), (G[:, -1], np.tile(dA[-1], (NY, 1)), tg(-1))):
        vv, ff, _ = Y.supur(P, N, B_, Y.yuvar(.0050, .0120 * o, .0022) - [.0018, .0060 * o]); tek(ad_ + "_kenar" if ad_ != "pelerin" else "pelerin_kenar", vv, ff, renk * .70, pel_agirlik(vv))
    for k in ((0, NA - 1) if dugme else ()):                                                          # üst köşe levhaya düğmeyle tutturulur
        nq = nrm((G[1, k] - G[0, k]) * 0 + np.cross(G[0, min(k + 1, NA - 1)] - G[0, max(k - 1, 0)], G[1, k] - G[0, k])[None])[0]; nq = disa(nq, np.r_[dA[k, 0], .6, dA[k, 2]])[0]
        vv, ff = At.cit(G[0, k] + (G[2, k] - G[0, k]) * .5 + nq * .0016, nq, .0070 * o, .0034); tek("dugme", vv, ff, TOMK, pel_agirlik(vv))
    return G, A, dA, RR, YY

# ---- Çeşit 2 (Teisatsu): kısa kum pelerini + ensede indirilmiş kapüşon, üst kollar baştan sona sargılı, sağ arka kalçada su kabağı
T.parca = list(TEMEL); PEL_LEV = False                                                                # kısa pelerin levhaların ALTINDAN geçer (levha üstüne binince omuzda kutu gibi köşe yapıyordu); levhalar onu omuzda tutar
Ys2 = K.Yuzey(np.r_[T.v, yv], np.r_[fbp, yf + len(T.v)])
Gc, Ac, dAc, RRc, YYc = pelerin(58, .150 * o, lambda a: gy - .055 * o + .018 * o * a ** 2, 22, .0034, TAN, "kisa_pelerin", acil=.008, Ys=Ys2, dugme=False, ara=.0045)   # levhanın altına sığar (levha yelekten 11 mm yukarıda); HED["kisa_pelerin"] = 2200
# indirilmiş kapüşon: ensede pelerinin üstüne yığılan kumaş torbası, sivri ucu sırta iner; ağzı kalın kıvrık
NAh, NUh = 30, 22; uh = np.linspace(0, 1, NUh); Gh = np.zeros((NUh, NAh, 3))
for i, u_ in enumerate(uh):
    aw = np.radians(44) * (1 - .82 * u_ ** 1.6); ah = np.linspace(-aw, aw, NAh); row = u_ * .62 * (len(YYc) - 1)
    r0, r1 = int(row), min(int(row) + 1, len(YYc) - 1); fr = row - r0
    Rr = np.interp(ah, Ac, RRc[r0]) * (1 - fr) + np.interp(ah, Ac, RRc[r1]) * fr; Yr = np.interp(ah, Ac, YYc[r0]) * (1 - fr) + np.interp(ah, Ac, YYc[r1]) * fr
    bul = (.0040 + .026 * np.sin(np.pi * min(1, u_ * 1.15)) ** .8 * (1 - (ah / max(aw, 1e-3)) ** 2) ** .6) * o
    Gh[i] = np.stack([np.sin(ah) * (Rr + .0034 + bul), Yr + .006 * o * (1 - u_), zc0 - np.cos(ah) * (Rr + .0034 + bul)], 1)
Gh = g1(Gh, .8, axis=0, mode="nearest"); vh, fh = Y.levha(Gh, .0032, .6); tek("kapuson", vh, fh, boya(vh, fh, TAN * .97, .8, .03, yum=4), pel_agirlik(vh)); HED["kapuson"] = 1200
vv, ff = At.fitil(Y.yumusat(Gh[0], 1.0), np.tile(UP, (NAh, 1)), .0075 * o)[:2]; tek("kapuson", vv, ff, TAN * .85, pel_agirlik(vv))
Ykol = K.Yuzey(T.v, T.f[(T.kolW[T.f] > .6).all(1)])
for sd, y_ in Y.YON.items():                                                                           # üst kol: kol oyuğundan kolluğa bej sargı
    a, b = j[sd + "UpperArm"], j[sd + "LowerArm"]; e = nrm((b - a)[None])[0]; n_ = 13
    for i in range(n_):
        s_ = .16 + (i + .5) * (T_UST + .03 - .16) / n_; e1 = (.14, -.11)[i % 2]
        vv, ff, _, _, _ = Y.halka(T, Ykol, a + (b - a) * s_, e, .0190 * o, .0022, yuk=.0016 + .0003 * i, na=30, egim=(e1, .04), ic=.003); tek("kol_sargi", vv, ff, WR * (.97 - .05 * (i % 2)), kopya(vv, T.v, T.W))
# sağ arka kalçada su kabağı (kırmızı iple pantolonun kemer hizasına bağlı)
qk, nk_ = At.at(Yp, np.array([[-.105 * o, kalca - .060 * o, -.5]]), -ON, .5); nkb = disa(nk_[0], -ON)[0]; HK = .115 * o; R1 = .036 * o
sk = np.linspace(0, 1, 44); rk = np.maximum(R1 * np.sqrt(np.clip(1 - ((sk - .30) / .30) ** 2, 0, 1)), .66 * R1 * np.sqrt(np.clip(1 - ((sk - .74) / .17) ** 2, 0, 1)))
rk = np.where((sk > .86) & (sk < .99), np.maximum(rk, .22 * R1), rk); rk = g1(rk, 1.0); rk[0] = rk[-1] = .0005
axk = nrm(np.array([[.10, 1.0, -.08]]))[0]; ck = qk[0] + nkb * (R1 + .010 * o) - axk * HK * .80
vv, ff = torna(ck, axk, sk * HK, rk, 26); Wkb = kopya(qk[:1], pv, pW); tek("kabak", vv, ff, boya(vv, ff, KABAK, .5, .03, yum=3), np.repeat(Wkb, len(vv), 0)); HED["kabak"] = 700
vv, ff = torna(ck + axk * HK * .96, axk, np.linspace(0, .022 * o, 6), np.full(6, .26 * R1), 14); tek("kabak", vv, ff, TOMK, np.repeat(Wkb, len(vv), 0))
Ykb = K.Yuzey(*torna(ck, axk, sk * HK, rk, 26)); _, _, _, Pr, Nr = Y.halka(T, Ykb, ck + axk * HK * .60, axk, .006 * o, .002, na=32)
vv, ff = At.fitil(Pr + Nr * .0015, Nr, .0030 * o, kapali=True)[:2]; tek("ip", vv, ff, KIRMIZI, np.repeat(Wkb, len(vv), 0))
p_ust = At.at(Yp, np.array([[-.090 * o, kalca + .010 * o, -.5]]), -ON, .5)[0][0] + nkb * .003; p_alt = ck + axk * HK * .60 + nkb * .004; tt = np.linspace(0, 1, 14)[:, None]
Pi = p_ust * (1 - tt) + p_alt * tt + nkb * (.006 * o * np.sin(np.pi * tt)); vv, ff = At.fitil(Pi, np.tile(nkb, (14, 1)), .0028 * o)[:2]; tek("ip", vv, ff, KIRMIZI, np.repeat(Wkb, len(vv), 0))
say_yaz("set_anbu_suna_2")

# ---- Çeşit 3 (Taichō): dize inen bej çöl pelerini (levhalara düğmeli) + sol önde küçük su kabağı
T.parca = list(TEMEL); PEL_LEV = True
pelerin(62, .160 * o, lambda a: diz + .030 * o + .040 * o * a ** 2, 56, .0036, TAN3, "pelerin", acil=.030); HED["pelerin"] = 3800
qk, nk_ = At.at(Yp, np.array([[.098 * o, kalca - .066 * o, .5]]), ON, .5); nkf = disa(nk_[0], ON)[0]; HK = .078 * o; R1 = .025 * o
axk = nrm(np.array([[-.06, 1.0, .10]]))[0]; ck = qk[0] + nkf * (R1 + .006 * o) - axk * HK * .80
vv, ff = torna(ck, axk, sk * HK, np.maximum(R1 * np.sqrt(np.clip(1 - ((sk - .30) / .30) ** 2, 0, 1)), .66 * R1 * np.sqrt(np.clip(1 - ((sk - .74) / .17) ** 2, 0, 1))).clip(.22 * R1 * ((sk > .86) & (sk < .99)), None), 24)
Wkb = kopya(qk[:1], pv, pW); tek("kabak", vv, ff, boya(vv, ff, KABAK * .94, .5, .03, yum=3), np.repeat(Wkb, len(vv), 0)); HED["kabak"] = 600
vv, ff = torna(ck + axk * HK * .96, axk, np.linspace(0, .016 * o, 6), np.full(6, .26 * R1), 12); tek("kabak", vv, ff, TOMK, np.repeat(Wkb, len(vv), 0))
p_ust = At.at(Yv, np.array([[.090 * o, y_et + .012 * o, .5]]), ON, .5)[0][0] + nkf * .004; p_alt = ck + axk * HK * .62 + nkf * .003; tt = np.linspace(0, 1, 12)[:, None]
Pi = p_ust * (1 - tt) + p_alt * tt + nkf * (.005 * o * np.sin(np.pi * tt)); vv, ff = At.fitil(Pi, np.tile(nkf, (12, 1)), .0026 * o)[:2]; tek("ip", vv, ff, KIRMIZI, np.repeat(Wkb, len(vv), 0))
say_yaz("set_anbu_suna_3")
print("BITTI set_anbu_suna", g)
