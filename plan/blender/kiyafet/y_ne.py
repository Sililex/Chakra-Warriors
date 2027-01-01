"""set_ne: Ne Shōzoku (Kök Birliği), EN BAŞTAN (2026-12-27). Kaynak: oyundaki eski elle model (set_el_m.gd _ne, eski görüntü _tmp/kiyafet_bl/gor/ne_eski_m.jpg) + gear.gd tarifi.
Tasarım: siyah uzun kollu gömlek (çeneye dek boğazlı, ağzı gri biyeli), siyah dar pantolon; bele dek inen koyu gri kısa yelek (önde ortada açık, 4 metal toka, önde ve arkada panel
dikişleri, kenarları koyu biyeli, sırtta 根 yazısı); göğüsten bele çapraz koyu kayış (önde sağ omuzdan sol bele, arkada sol omuzdan sağ bele); belde geniş siyah kuşak + önde metal
toka; bel arkasında yatay tomar (kapaklı uçlar + iki bağ); önkolda dirsekten bileğe kalın beyaz sargı, üst kolda üç tur; sağ uylukta iki kayış + çanta; ayak bileğinde koyu sargı.
Ayakkabıyı (shinobi) ayak_bak takar. Eski ağdan köşe alınmaz.
python y_ne.py <m|f>  → _tmp/kiyafet_bl/ozgun/set_ne_<g>.bin   sonra oz_bitir.py + ayak_bak.py"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, kit as K, yeni as Y, takim as TK
from kit import ss, nrm
from atolye import At
from scipy.ndimage import gaussian_filter1d as g1
from scipy.spatial import cKDTree
g = sys.argv[1] if len(sys.argv) > 1 else "m"; T = Y.Terzi("ne", g); o = T.o; j = T.j; er = g == "m"; AD = T.P.ad; bi = AD.index
UP, ON = np.array([0, 1.0, 0]), np.array([0, 0, 1.0])
SIYAH = np.array([.100, .100, .120]); PANT = np.array([.090, .090, .110]); VE = np.array([.230, .230, .250]); KOYU = np.array([.090, .090, .100]); BEYAZ = np.array([.850, .850, .820])
MT = np.array([.500, .500, .530]); TOM = np.array([.780, .730, .600]); KAYIS = np.array([.130, .130, .140])
boya = lambda v, f, c, cu=.9, le=.03, ol=.16, yum=8, e0=.0016: TK.boya(v, f, c, cukur=cu, leke=le, olcek=ol, yum=yum, e0=e0)[:, :3]
kalca = j["Hips"][1]; uc = j["UpperChest"][1]; ny = j["Neck"][1]; zn = j["Neck"][2]; diz = j["LeftLowerLeg"][1]; ay = j["LeftFoot"][1]
cz = (j["Hips"][2] + zn) / 2
HED = {}
y_et = kalca + .075 * o                                                                                # yeleğin eteği: kuşağın üstü
y_ku = kalca + .030 * o; ku_en = .050 * o                                                              # kuşak: merkez + yükseklik


def tek(ad, v, f, c, W=None, n=None): return T.ekle(ad, v, f, c, W, n)
def kopya(vv, kv, kW): return Y.agirlik_kop(T, vv, kv, kW)
def tek_kemik(n, ad): W = np.zeros((n, T.W.shape[1])); W[:, bi(ad)] = 1; return W
def kol_tt(p): return np.where(p[:, 0] > 0, T.kol_t(p, "Left")[0], T.kol_t(p, "Right")[0])
def kol_tmax(p): return np.maximum(T.kol_t(p, "Left")[0] * (p[:, 0] > 0), T.kol_t(p, "Right")[0] * (p[:, 0] < 0))
def kolW_al(p): _, fi, w = T.Y.isaretli(p, 8); return T.Y.al(T.kolW, fi, w)
def kol_oyuk(p, q0, r):
    """üst kol ekseni çevresinde, omuz ekleminden q0 ötede başlayan silindir: içi < 0"""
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
def ortulen_sil(adlar, Yo, pay_=.025 * o, menzil=.07):
    """Yo'nun HER ZAMAN örttüğü alt kat silinir (koşuda içinden taşıyordu): beden normali boyunca dışarı ışın Yo'ya çarpıyorsa örtülü; kenara pay_'dan yakın köşe kalır"""
    for p_ in T.parca:
        if p_["ad"] not in adlar: continue
        vq = p_["v"]; q, fi, w, _ = T.Y.yakin(vq); nb = nrm(T.Y.al(T.Y.n, fi, w)); t = Yo.isin(vq + nb * .0015, nb, menzil)[0]; cov = np.isfinite(t)
        if cov.all() or not cov.any(): continue
        d_ = cKDTree(vq[~cov]).query(vq[cov])[0]; ic_ = np.flatnonzero(cov); cov[ic_[d_ < pay_]] = False
        m = ~cov[p_["f"]].all(1); k = np.unique(p_["f"][m]); yy = np.full(len(vq), -1); yy[k] = np.arange(len(k)); n0 = len(vq)
        for c_ in ("v", "n", "c", "W"):
            if p_.get(c_) is not None and len(p_[c_]) == n0: p_[c_] = p_[c_][k]
        p_["f"] = yy[p_["f"][m]]; print("örtülen silindi", p_["ad"], int((~m).sum()))
def firca(Yz, P, w, kal=.0004):
    """yüzeydeki eğri boyunca uçları incelen fırça izi"""
    q, fi, w_, _ = Yz.yakin(P); N = nrm(Yz.al(Yz.n, fi, w_)); Tg = nrm(np.gradient(q, axis=0)); Bn = nrm(np.cross(N, Tg)); prof = np.stack([np.stack([np.full_like(w, -.0004), -w], 1), np.stack([np.full_like(w, kal), -w], 1), np.stack([np.full_like(w, kal), w], 1), np.stack([np.full_like(w, -.0004), w], 1)], 1)
    return Y.supur(q + N * .0003, N, Bn, prof)[:2]
def tup(P, R, na=24):
    """düz eksen boyunca yarıçapı değişen kapalı tüp (tomar): P (n,3) eksen noktaları, R (n,) yarıçaplar; uçlar kapalı"""
    e = nrm(np.gradient(P, axis=0)); X = nrm(np.cross(e, UP)); Yv = np.cross(X, e); A = np.linspace(0, 2 * np.pi, na, endpoint=False); n = len(P)
    V = (P[:, None] + R[:, None, None] * (np.cos(A)[None, :, None] * X[:, None] + np.sin(A)[None, :, None] * Yv[:, None])).reshape(-1, 3); V = np.r_[V, P[:1], P[-1:]]; F = []
    i = np.arange(na); i2 = (i + 1) % na
    for k in range(n - 1): F += list(np.stack([k * na + i, k * na + i2, (k + 1) * na + i2], 1)) + list(np.stack([k * na + i, (k + 1) * na + i2, (k + 1) * na + i], 1))
    F += list(np.stack([np.full(na, n * na), i2, i], 1)) + list(np.stack([np.full(na, n * na + 1), (n - 1) * na + i, (n - 1) * na + i2], 1)); F = np.array(F)
    q = V - V.mean(0); return V, F if np.einsum("ij,ij->i", q[F[:, 0]], np.cross(q[F[:, 1]], q[F[:, 2]])).sum() > 0 else F[:, ::-1]


# ================================================================ 1) siyah uzun kollu gömlek: çeneye dek boğazlı, ağzı gri biyeli
ic_alt = kalca - .025 * o
HB = ny + np.arange(-.004, .0961, .008) * o; WHd = T.W[:, bi("Head")]
def boyun_olc(yy):
    m = (np.abs(T.v[:, 1] - yy) < .006) & (T.kolW < .1) & (np.abs(T.v[:, 0]) < .12) & (np.abs(T.v[:, 2] - zn) < .14); q = T.v[m & (WHd < .45)]; r = T.v[m & (np.abs(T.v[:, 0]) < .03) & (T.v[:, 2] < zn - .02)]
    return (np.abs(q[:, 0]).max() if len(q) > 3 else np.nan), (q[:, 2].max() if len(q) > 3 else np.nan), (r[:, 2].min() if len(r) else np.nan)
NO = np.array([boyun_olc(yy) for yy in HB])
for c in range(3): ok = np.isfinite(NO[:, c]); NO[:, c] = np.interp(HB, HB[ok], NO[ok, c])
NO[:, 0] = np.maximum(NO[:, 0], np.r_[NO[1:, 0], NO[-1, 0]]); NO[:, 1] = np.maximum.accumulate(NO[:, 1]); NO[:, 2] = np.minimum(NO[:, 2], np.r_[NO[1:, 2], NO[-1, 2]])
def boyun_tup(p):
    bx, zf, zb = (np.interp(p[:, 1], HB, NO[:, c]) for c in range(3)); ex = bx + .0085 * o; ef, eb = zf + .0080 * o, zb - .0085 * o; bc, ez = (ef + eb) / 2, (ef - eb) / 2
    return np.maximum((np.sqrt((p[:, 0] / ex) ** 2 + ((p[:, 2] - bc) / ez) ** 2) - 1) * np.minimum(ex, ez), (ny - .03 * o) - p[:, 1])
def alan_ic(p):
    d, fi, w = T.Y.isaretli(p, 8); t = kol_tt(p)
    return Y.smin(d - (.0048 + .0020 * ss(.3, .9, t) * ss(1.05, .95, t)) * o + .25 * ss(ny + .010 * o, ny + .034 * o, p[:, 1]), boyun_tup(p), .007)
ylo_ic = min(ic_alt, j["LeftHand"][1], j["RightHand"][1]) - .06
v, f = K.sdf_ag(alan_ic, [-.80, ylo_ic, -.24], [.80, ny + .12 * o, .24], h=.0085, yum=1.3, duz=5)
bz = ny + (.080 if er else .078) * o; v, f = K.kes(v, f, bz - v[:, 1] - .30 * np.maximum(v[:, 2] - zn, 0)); v, f = K.kes(v, f, v[:, 1] - ic_alt)
kw = kolW_al(v); v, f = K.kes(v, f, np.where(kw > .35, (1.98 - kol_tmax(v)) * .2, .05)); v, f = K.en_buyuk(v, f); v = K.kenar_duz(v, f, sig=.008)
n = K.normaller(v, f); t = kol_tt(v); ka = np.arctan2(v[:, 2], v[:, 1]); an = np.arctan2(v[:, 0], v[:, 2] - zn)
h = .0016 * o * np.exp(-((t - 1.0) / .14) ** 2) * np.sin(ka * 3 + t * 30)                             # dirsek içi katlar
h += .0012 * o * ss(ny + .01 * o, ny + .03 * o, v[:, 1]) * np.sin((v[:, 1] - ny) / (.016 * o) * 2 * np.pi + np.sin(an * 3))   # boğazda hafif yatay kat
v = K.duzle(v + n * h[:, None], f, 1); Wi = omuz_agirligi(K.agirlik(v, f, T.Y, T.W, 10), v, .0); iv, iW, i_f = v.copy(), Wi, f.copy()
V2, F2, src, ast = K.kenarla(v, f, .0028, .010, adim=3); tek("ic", V2, F2, np.where((ast > .6)[:, None], SIYAH * .6, boya(v, f, SIYAH, .7, .02, yum=10)[src]), Wi[src]); HED["ic"] = 5000
for l in K.donguler(f):
    if len(l) < 16: continue
    P = v[l]
    if P[:, 1].mean() > ny:                                                                            # boğaz ağzı: gri biye
        P = Y.yumusat(Y.yeniden(P, 80, True), 1.5, True); N = nrm((P - P.mean(0)) * [1, .15, 1])
        vv, ff, _ = Y.supur(P, N, np.tile(-UP, (80, 1)), Y.yuvar(.0040, .0075 * o, .0018) - [.0016, .0010], True); tek("ic_bogaz", vv, ff, VE, kopya(vv, iv, iW)); HED["ic_bogaz"] = 400
Yi = K.Yuzey(iv, i_f)

# ================================================================ 2) siyah dar pantolon (ayak bileğinde sargının içine girer)
bel = kalca + .050 * o; sb = ay + .085 * o
kb = T.govde_boru(j["LeftUpperLeg"][1] - .01, bel + .02, lambda y, A: .0075 * o, sark=.06)
def pay_p(y):
    bol = .0078 + .0030 * ss(bel - .06, bel - .20, y) + .0030 * ss(diz + .12, diz - .02, y) * ss(ay + .02, ay + .14, y)
    k = ss(sb + .040 * o, sb, y); return (bol * (1 - k) + .0034 * k) * o
def alan_p(p): d, fi, w = T.Y.isaretli(p, 8); return Y.smin(d - pay_p(p[:, 1]), T.boru_uzak(p, kb), .008)
v, f = K.sdf_ag(alan_p, [-.30, ay - .02, -.22], [.30, bel + .03, .22], h=.0090, yum=1.3, duz=5); v, f = K.kes(v, f, bel - v[:, 1]); v, f = K.kes(v, f, v[:, 1] - (sb - .004)); v, f = K.en_buyuk(v, f); v = K.kenar_duz(v, f)
n = K.normaller(v, f); x, y, z = v.T; ba = np.where(x > 0, 1, -1); lx = x - ba * np.interp(y, [ay, diz, j["LeftUpperLeg"][1]], [abs(j["LeftFoot"][0]), abs(j["LeftLowerLeg"][0]), abs(j["LeftUpperLeg"][0])]); an = np.arctan2(lx * ba, z)
h = .0020 * np.exp(-((y - diz - .01) / .040) ** 2) * ss(.2, -.6, np.cos(an)) * np.sin((y - diz) * 80 + an * 1.4)                                 # diz arkası
h += .0016 * np.exp(-((y - sb - .030 * o) / .026) ** 2) * np.sin(y * 130 + 1.1 * np.sin(an * 2 + ba))                                          # sargıya girerken toplanan paça
h += .0012 * ss(diz + .04, diz + .20, y) * ss(kalca - .10, kalca - .22, y) * np.sin(an * 5 + y * 30)
v = K.duzle(v + n * (h * o)[:, None], f, 1); Wp = K.agirlik(v, f, T.Y, T.W, 16); Wh = np.zeros_like(Wp); Wh[:, bi("Hips")] = 1; kb_ = ss(kalca - .035 * o, kalca + .025 * o, v[:, 1])[:, None]; Wp = Wp * (1 - kb_) + Wh * kb_
pv, pW, pf = v.copy(), Wp, f.copy(); Yp = K.Yuzey(pv, pf)
V2, F2, src, ast = K.kenarla(v, f, .0030, .010, adim=3); tek("pant", V2, F2, boya(v, f, PANT, .8, .025, yum=12)[src], Wp[src]); HED["pant"] = 2800

# ================================================================ 3) KISA YELEK: koyu gri, önde ortada açık, panel dikişleri, koyu biye, 4 metal toka, sırtta 根
hw = T.W[:, bi("Head")] < .25; fb = T.f[hw[T.f].all(1)]; gv, gf, gk, gW = K.ayikla(T.v, fb, T.kolW[:, None], T.W.astype(float)); sec = [k for k, x in enumerate(AD) if x.startswith("J_Sec")]
gW = gW.copy(); gW[:, bi("UpperChest")] += gW[:, sec].sum(1); gW[:, sec] = 0; Yg = K.Yuzey(gv, gf); gk = gk[:, 0]
B = T.govde_boru(y_et - .04, uc + .02, lambda y, A: (.0120 + .0030 * ss(uc, y_et + .10, y)) * o, sark=.05)
def alan_v(p):
    d, fi, w = Yg.isaretli(p, 8); return np.maximum(Y.smin(d - .0115 * o, T.boru_uzak(p, B), .012), p[:, 1] - (ny + .05 * o))
v0, f0 = K.sdf_ag(alan_v, [-.34, y_et - .05, -.27], [.34, ny + .08 * o, .31], h=.0085, yum=1.5, duz=6); v0, f0 = K.en_buyuk(v0, f0)
yaka_v = lambda p: (ny + .006 * o - p[:, 1]) - .40 * np.maximum(p[:, 2] - zn, 0) * ss(.02, .06, np.abs(p[:, 0]) + .03)   # yuvarlak yaka, önde biraz aşağı
v, f = K.kes(v0, f0, yaka_v(v0)); v, f = K.kes(v, f, v[:, 1] - y_et + .012 * o * np.exp(-(np.arctan2(v[:, 0], v[:, 2] - cz) / .4) ** 2))   # önde eteği biraz uzun
v, f = K.kes(v, f, kol_oyuk(v, -.010 * o, .086 * o)); vk_, fk_ = K.en_buyuk(v, f); v, f = K.kes(v, f, np.where(v[:, 2] > cz, np.abs(v[:, 0]) - .0062 * o, 1.0)); v, f = K.en_buyuk(v, f)
kol_l = [l for l in K.donguler(f) if np.abs(v[l][:, 0]).mean() > .09]; kolt = float(min(v[l][:, 1].min() for l in kol_l)) if kol_l else uc - .06
v = K.kenar_duz(v, f, sig=.009)
n = K.normaller(v, f); an = np.arctan2(v[:, 0], v[:, 2] - cz); aa = np.abs(an); y = v[:, 1]
oy = (-.0024 * (np.exp(-((aa - .72) / .07) ** 2) + np.exp(-((aa - 2.30) / .07) ** 2)) - .0018 * np.exp(-((y - (uc - .085 * o)) / (.008 * o)) ** 2) * ss(1.0, .75, aa)) * o
oy += .0010 * o * np.sin(an * 7 + y * 16)                                                              # hafif kumaş dalgası
v = K.duzle(v + n * oy[:, None], f, 1)
vk_ = K.kenar_duz(vk_, fk_, sig=.009); nk_ = K.normaller(vk_, fk_); ak_ = np.arctan2(vk_[:, 0], vk_[:, 2] - cz); aak_ = np.abs(ak_); yk_ = vk_[:, 1]
oyk = (-.0024 * (np.exp(-((aak_ - .72) / .07) ** 2) + np.exp(-((aak_ - 2.30) / .07) ** 2)) - .0018 * np.exp(-((yk_ - (uc - .085 * o)) / (.008 * o)) ** 2) * ss(1.0, .75, aak_)) * o + .0010 * o * np.sin(ak_ * 7 + yk_ * 16)
Yvk = K.Yuzey(K.duzle(vk_ + nk_ * oyk[:, None], fk_, 1), fk_)                                         # kayış için ortası KAPALI yelek: yarıkta ışın içeri kaçıp kayışı ikiye bölüyordu
print("YELEK köşe", len(v), "koltuk y %.3f" % kolt, "döngü", sorted([len(l) for l in K.donguler(f)])[::-1])
Wv = omuz_agirligi(K.agirlik(v, f, Yg, gW, 20), v, 9.0); yv, yW, yf = v.copy(), Wv, f.copy(); Yv = K.Yuzey(yv, yf)
V2, F2, src, ast = K.kenarla(v, f, .0050, .016, adim=3); tek("yelek", V2, F2, np.where((ast > .6)[:, None], VE * .55, boya(v, f, VE, .9, .03, yum=10)[src]), Wv[src]); HED["yelek"] = 5200
ortulen_sil(("ic",), Yv)
L = K.donguler(f); kolL = [l for l in L if np.abs(v[l][:, 0]).mean() > .09 and v[l][:, 1].mean() > y_et + .10 * o]
for l in [l for l in L if not any(l is q for q in kolL)]:                                             # yaka + ön kenarlar + etek: koyu biye
    P = Y.yumusat(Y.yeniden(v[l], max(60, int(len(l) * 1.1)), True), 1.2, True); q, fi, w, _ = Yv.yakin(P); N = nrm(Yv.al(Yv.n, fi, w)); Tg = nrm(np.roll(P, -1, 0) - np.roll(P, 1, 0)); Bn = nrm(np.cross(N, Tg))
    ic_ = Yv.yakin(P + Bn * .006)[0]; ic_y = np.linalg.norm(ic_ - (P + Bn * .006), axis=1) < .003; Bn = np.where(ic_y[:, None], Bn, -Bn)
    vv, ff, _ = Y.supur(P, N, Bn, Y.yuvar(.0050, .0100 * o, .0022) - [.0026, .0012], True); tek("biye", vv, ff, KOYU * 1.3, kopya(vv, yv, yW)); HED["biye"] = 1400
for l in kolL:                                                                                         # kol oyuğu: ince biye
    P = Y.yumusat(Y.yeniden(v[l], 140, True), 1.2, True); q, fi, w, _ = Yv.yakin(P); N = nrm(Yv.al(Yv.n, fi, w)); Tg = nrm(np.roll(P, -1, 0) - np.roll(P, 1, 0)); Bn = nrm(np.cross(N, Tg))
    ic_ = Yv.yakin(P + Bn * .006)[0]; ic_y = np.linalg.norm(ic_ - (P + Bn * .006), axis=1) < .003; Bn = np.where(ic_y[:, None], Bn, -Bn)
    vv, ff, _ = Y.supur(P, N, Bn, Y.yuvar(.0040, .0070 * o, .0018) - [.0020, .0010], True); tek("biye", vv, ff, KOYU * 1.2, kopya(vv, yv, yW))
# panel dikişleri: önde ve arkada iki dikey (oyuğun dibinde koyu çizgi + iki yanında dikiş), önde göğüs altında yatay
def dikey(a0, ust):
    yy = np.linspace(y_et + .010 * o, ust, 80); O = np.c_[np.zeros(80), yy, np.full(80, cz)]; d = np.stack([np.sin(a0) + 0 * yy, 0 * yy, np.cos(a0) + 0 * yy], 1); t_ = Yv.isin(O, d, .5)[0]; ok = np.isfinite(t_)
    return Y.yumusat(O[ok] + d[ok] * t_[ok][:, None], 2.0) if ok.sum() > 20 else None
for a0 in (.72, -.72, 2.30, -2.30):
    P = dikey(a0, kolt - .012 * o)
    if P is None: print("DİKİŞ YOK", a0); continue
    vv, ff = firca(Yv, P, .0011 * o * np.minimum(1, np.minimum(np.arange(len(P)), np.arange(len(P))[::-1]) / 5 + .2), .0004); tek("dikis", vv, ff, VE * .45, kopya(vv, yv, yW))
    yan = nrm(np.cross(np.gradient(P, axis=0), nrm(P - np.c_[np.zeros(len(P)), P[:, 1], np.full(len(P), cz)])))
    for s_ in (1, -1): vv, ff = At.dikis(yv, yf, P + yan * s_ * .0050 * o, False, .0055, .0040, .0009, .0005); tek("dikis", vv, ff, VE * .62, kopya(vv, yv, yW))
for P, kap in Y.kesit(yv, yf, yv[:, 1] - (uc - .085 * o))[:3]:
    P = P[(P[:, 2] > cz) & (np.abs(np.arctan2(P[:, 0], P[:, 2] - cz)) < .70) & (np.abs(P[:, 0]) > .010 * o)]
    if len(P) < 8: continue
    for s_ in (1, -1):
        Q = P[P[:, 0] * s_ > 0]
        if len(Q) < 6: continue
        Q = Q[np.argsort(Q[:, 0])]; vv, ff = firca(Yv, Q, .0010 * o * np.minimum(1, np.minimum(np.arange(len(Q)), np.arange(len(Q))[::-1]) / 4 + .25), .0004); tek("dikis", vv, ff, VE * .45, kopya(vv, yv, yW))
HED["dikis"] = 1600
# önde açıklığın üstünde 4 metal toka
for yb_ in np.linspace(ny - .100 * o, y_et + .035 * o, 4):
    q, nq = At.at(Yv, np.array([[.020 * o, yb_, zn + .2]]), ON, .5); q2, _ = At.at(Yv, np.array([[-.020 * o, yb_, zn + .2]]), ON, .5); m0 = np.array([0, yb_, max(q[0, 2], q2[0, 2])])
    Zt = nrm((nq[0] * [0, 1, 1])[None])[0]; Xt = np.array([1.0, 0, 0]); Yt_ = np.cross(Zt, Xt); vv, ff = Y.kutu(m0 + Zt * .0040, Xt, Yt_, Zt, .0160 * o, .0055 * o, .0035, .0018)
    tek("toka", vv, ff, boya(vv, ff, MT, .4, .01, yum=2), kopya(vv, yv, yW))
HED["toka"] = 500
# sırtta 根 (eski oyundaki çizgiler, kürek kemiklerinin arasında)
NE = [[-0.95, 0.5, -0.1, 0.5], [-0.52, 0.95, -0.52, -0.95], [-0.52, 0.45, -0.95, -0.25], [-0.5, 0.35, -0.15, 0.0], [0.15, 0.85, 0.15, -0.72], [0.15, 0.85, 0.82, 0.85], [0.82, 0.85, 0.82, 0.08],
      [0.15, 0.45, 0.82, 0.45], [0.15, 0.08, 0.82, 0.08], [0.15, -0.72, 0.5, -0.5], [0.4, 0.08, 0.92, -0.9], [0.86, -0.1, 0.5, -0.32]]
kc = uc - .050 * o; ks = .052 * o
for x0, y0, x1, y1 in NE:
    s = np.linspace(0, 1, 24); X = -(x0 + (x1 - x0) * s) * ks; Yy = kc + (y0 + (y1 - y0) * s) * ks
    q, _ = At.at(Yv, np.c_[X, Yy, np.full(24, cz - .15)], -ON, .35); w = .0032 * o * np.minimum(1, np.minimum(s, 1 - s) / .12 + .45)
    vv, ff = firca(Yv, q, w, .0005); tek("kanji", vv, ff, KOYU * .55, kopya(vv, yv, yW))
HED["kanji"] = 900

# ================================================================ 4) çapraz kayış: önde sağ omuzdan sol bele, arkada sol omuzdan sağ bele (yeleğin üstünde)
cx = abs(j["LeftUpperArm"][0]) * .78
for on_, (xa, ya, xb, yb) in ((True, (-cx, uc + .045 * o, cx * 1.02, y_et + .040 * o)), (False, (cx, uc + .045 * o, -cx * 1.02, y_et + .040 * o))):
    s = np.linspace(0, 1, 90); O = np.c_[xa + (xb - xa) * s, ya + (yb - ya) * s, np.full(90, cz + (.4 if on_ else -.4))]; d = np.tile(-ON if on_ else ON, (90, 1))
    t_ = Yvk.isin(O, d, .9)[0]; ok = np.isfinite(t_); P = Y.yumusat(O[ok] + d[ok] * t_[ok][:, None], 2.0)
    vv, ff, _ = Y.serit(Yvk, P, .027 * o, .0040, yuk=.0026, yum=2.0, adim=.006); tek("kayis", vv, ff, boya(vv, ff, KAYIS, .5, .02, yum=3), kopya(vv, yv, yW))
    for s_ in (1, -1):
        Tg = nrm(np.gradient(P, axis=0)); q, fi, w, _ = Yvk.yakin(P); N = nrm(Yvk.al(Yvk.n, fi, w)); Bn = nrm(np.cross(N, Tg))
        Q = P + N * .0061 + Bn * s_ * .0105 * o; ac = np.abs(Q[:, 0]) < .016 * o                     # önün açıklığında dikiş yok (yüzey yok, iz kırılıyordu)
        for parca in np.split(np.arange(len(Q)), np.flatnonzero(np.diff(ac.astype(int))) + 1):
            if ac[parca[0]] or len(parca) < 6: continue
            vv, ff = At.dikis(yv, yf, Q[parca], False, .0055, .0040, .0009, .0005); tek("dikis", vv, ff, KAYIS * 1.8, kopya(vv, yv, yW))
HED["kayis"] = 900

# ================================================================ 5) geniş siyah kuşak + önde metal toka, bel arkasında yatay tomar
Yalt = K.Yuzey(np.r_[pv, yv], np.r_[pf, yf + len(pv)])                                               # kuşak ışını kola (içlik kolu) takılmasın: yalnız pantolon + yelek
zc = float(np.median(T.v[(np.abs(T.v[:, 1] - y_ku) < .01) & (T.kolW < .1)][:, 2]))
vv, ff, _, Pk, Nk = Y.halka(T, Yalt, np.array([0, y_ku, zc]), UP, ku_en, .0060, yuk=.0018, na=120, yum=2.0, ic=.003)
nk_ = K.normaller(vv, ff); hk = vv[:, 1] - y_ku; ak = np.arctan2(vv[:, 0], vv[:, 2] - zc)
vv = vv + nk_ * (.0012 * o * np.sin(hk / (.012 * o) * 2 * np.pi + 1.4 * np.sin(ak * 2 + .6)) * ss(ku_en * .5, ku_en * .3, np.abs(hk)))[:, None]   # kuşağın kıvrımları
Wk = np.zeros((len(vv), T.W.shape[1])); Wk[:, bi("Hips")] = .75; Wk[:, bi("Spine")] = .25; tek("kemer", vv, ff, boya(vv, ff, KOYU * 1.15, .8, .02, yum=4), Wk); HED["kemer"] = 1400
Yk = K.Yuzey(vv, ff)
q, nq = At.at(Yk, np.array([[0, y_ku, zc + .3]]), ON, .5); Zt = nrm((nq[0] * [1, 0, 1])[None])[0]; Xt = nrm(np.cross(UP, Zt)[None])[0]; Yt_ = np.cross(Zt, Xt)
vv, ff = Y.kutu(q[0] + Zt * .0046, Xt, Yt_, Zt, .0240 * o, .0190 * o, .0034, .0026); tek("toka", vv, ff, boya(vv, ff, MT, .4, .01, yum=2), tek_kemik(len(vv), "Hips"))
vv, ff = Y.kutu(q[0] + Zt * .0072, Xt, Yt_, Zt, .0150 * o, .0100 * o, .0014, .0010); tek("toka", vv, ff, MT * .62, tek_kemik(len(vv), "Hips"))
q, nq = At.at(Yk, np.array([[0, y_ku + .004 * o, zc - .3]]), -ON, .5); nb = nrm((nq[0] * [1, 0, 1])[None])[0]; c0 = q[0] + nb * .036 * o
ax = np.linspace(-.170, .170, 60) * o; s = (ax - ax[0]) / (ax[-1] - ax[0]); uc_ = np.minimum(s, 1 - s)
R = (.030 * (.86 + .14 * ss(0, .03, uc_)) + .006 * ss(.09, .08, uc_)) * o * np.sqrt(ss(0, .025, uc_)) + .0015
P = c0 + np.outer(ax, [1.0, 0, 0]); vv, ff = tup(P, R, 28)
kap = np.r_[np.repeat(uc_ < .09, 28), True, True]; A_ = np.r_[np.tile(np.linspace(0, 2 * np.pi, 28, endpoint=False), 60), 0, 0]
cc = np.where(kap[:, None], VE * .80, TOM * (1 - .12 * np.abs(np.sin(A_ * 2)))[:, None]); tek("tomar", vv, ff, cc, tek_kemik(len(vv), "Hips")); HED["tomar"] = 1600
for sx in (-.09, .09):
    m = P[np.argmin(np.abs(ax - sx * o))]; vv, ff, _, _, _ = Y.halka(T, K.Yuzey(*tup(P, R, 28)), m, np.array([1.0, 0, 0]), .012 * o, .0030, yuk=.0005, na=40, yum=1.0, ic=.001); tek("tomar_bag", vv, ff, KOYU * 1.5, tek_kemik(len(vv), "Hips"))
for sg in (1, -1):                                                                                     # tomarı kuşağa tutan iki kısa kayış
    m = c0 + np.array([sg * .055 * o, 0, 0]); ust = q[0] + np.array([sg * .055 * o, .010 * o, 0]); P2 = np.stack([ust + (m + UP * .028 * o - ust) * k for k in np.linspace(0, 1, 8)])
    vv, ff, _ = Y.supur(P2, np.tile(-nb, (8, 1)), np.tile([1.0, 0, 0], (8, 1)), Y.yuvar(.0030, .016 * o, .0012) - [0, .008 * o]); tek("tomar_bag", vv, ff, KOYU * 1.4, tek_kemik(len(vv), "Hips"))

# ================================================================ 6) kol sargıları: önkolda dirsekten bileğe kalın beyaz turlar, üst kolda üç tur
def halka_kol(mer, e, en, kal, yuk, egim, na=30, yum=1.5, ic=.002):
    """içlik kolunun üstüne oturan tur (Y.halka gibi ama ışın kısa menzilli ve yarıçap medyana kırpılır: kaçan ışın halkayı dışarı fırlatmasın)"""
    a0 = nrm(np.cross(e, [0, 0, 1.0])[None])[0]; b0 = np.cross(e, a0); A = np.arange(na) * 2 * np.pi / na; d = np.cos(A)[:, None] * a0 + np.sin(A)[:, None] * b0
    d = nrm(d + e * (np.cos(A) * egim[0] + np.sin(A) * egim[1])[:, None]); t_ = Ykol.isin(np.tile(mer, (na, 1)), d, .08)[0]; ok = np.isfinite(t_)
    if ok.sum() < na // 3: t_ = T.Y.isin(np.tile(mer, (na, 1)), d, .08)[0] + .0050 * o + .0006; ok = np.isfinite(t_)
    r = np.interp(np.arange(na), np.flatnonzero(ok), t_[ok], period=na); md = np.median(r); r = np.clip(r, .85 * md, 1.12 * md); r = np.maximum(r, g1(r, 3, mode="wrap")); r = g1(r, yum, mode="wrap")
    P = mer + d * (r + yuk)[:, None]; k = min(kal, en) * .35
    return Y.supur(P, d, np.tile(e, (na, 1)), [(-ic, -en / 2), (kal - k, -en / 2), (kal, -en / 2 + k), (kal, en / 2 - k), (kal - k, en / 2), (-ic, en / 2)], True)[:2]
mk = np.zeros(len(iv), bool)
for sd, y_ in Y.YON.items(): t_, d_ = T.kol_t(iv, sd); mk |= (iv[:, 0] * y_ > .12) & (d_ < .075) & (t_ > .30)   # kolun içlik kısmı GEOMETRİYLE (kolW önkolda düşük)
Ykol = K.Yuzey(iv, i_f[mk[i_f].all(1)]); KAL = lambda t: .0024                     # içliğin yalnız kol kısmı (son turun eğik ışını kol ağzından kaçıp gövdeye çarpıyordu)
for sd, y_ in Y.YON.items():
    a, b, c = j[sd + "UpperArm"], j[sd + "LowerArm"], j[sd + "Hand"]
    def eks(t):
        """halka merkezi: kolun DERİ kesitinin ortası (kadında önkol kemik ekseni derinin yüzeyinden geçiyor, halka kayıp içliğe gömülüyordu)"""
        mer, e = (a + (b - a) * t, nrm((b - a)[None])[0]) if t <= 1 else (b + (c - b) * (t - 1), nrm((c - b)[None])[0])
        q = T.v - mer; ax_ = q @ e; r_ = np.linalg.norm(q - np.outer(ax_, e), axis=1); m = (np.abs(ax_) < .007) & (r_ < .09) & (T.v[:, 0] * y_ > .08) & (T.kafaW < .1)
        return (T.v[m].mean(0) if m.sum() > 8 else mer), e
    TS = np.linspace(1.10, 1.92, 15); ME = np.array([eks(t)[0] for t in TS]); EE = [eks(t)[1] for t in TS]
    from scipy.ndimage import median_filter
    ME = g1(median_filter(ME, size=(3, 1), mode="nearest"), 1.0, axis=0, mode="nearest")                 # sapan kesit merkezi (bilekte başparmak kesite girer) komşulardan
    for k, t in enumerate(TS):
        mer, e = ME[k], EE[k]; vv, ff = halka_kol(mer, e, .0150 * o, .0062, KAL(t) + .0004 * (k % 2), ((.10, -.08)[k % 2], .03))
        tek("ksargi", vv, ff, BEYAZ * (1 - .06 * (k % 3)), kopya(vv, iv, iW))
    for k, t in enumerate(np.linspace(.50, .64, 3)):
        mer, e = eks(t); vv, ff = halka_kol(mer, e, .0130 * o, .0060, KAL(t), ((.08, -.06)[k % 2], .02))
        tek("ksargi", vv, ff, BEYAZ * (.93 - .05 * (k % 2)), kopya(vv, iv, iW))

# ================================================================ 7) sağ uylukta iki kayış + çanta
a, b = j["RightUpperLeg"], j["RightLowerLeg"]; e = nrm((b - a)[None])[0]
for s_ in (.36, .52):
    mer = a + (b - a) * s_; vv, ff, _, _, _ = Y.halka(T, Yp, mer, e, .022 * o, .0042, yuk=.0010, na=48, yum=2.0, ic=.002); tek("kemer", vv, ff, boya(vv, ff, KAYIS * 1.1, .5, .02, yum=2), tek_kemik(len(vv), "RightUpperLeg"))
mer = a + (b - a) * .44; q, nq = At.at(Yp, (mer + np.array([-.3, 0, .02 * o]))[None], np.array([-1.0, 0, 0]), .02); Zt = nrm((nq[0] * [1, 0, 1])[None])[0]; Yt_ = nrm((-e - Zt * (-e @ Zt))[None])[0]; Xt = np.cross(Yt_, Zt)
vv, ff = Y.kutu(q[0] + Zt * .018 * o, Xt, Yt_, Zt, .036 * o, .050 * o, .016 * o, .006); tek("esya", vv, ff, boya(vv, ff, KOYU * 1.4, .6, .02, yum=3), tek_kemik(len(vv), "RightUpperLeg"))
vv, ff = Y.kutu(q[0] + Zt * .0345 * o + Yt_ * .026 * o, Xt, Yt_, Zt, .037 * o, .022 * o, .0030, .0020); tek("esya", vv, ff, boya(vv, ff, KOYU * 1.2, .6, .02, yum=3), tek_kemik(len(vv), "RightUpperLeg"))   # kapak
vv, ff = Y.kutu(q[0] + Zt * .0378 * o + Yt_ * .010 * o, Xt, Yt_, Zt, .0060 * o, .0040 * o, .0016, .0012); tek("esya", vv, ff, MT, tek_kemik(len(vv), "RightUpperLeg"))
HED["esya"] = 500

# ================================================================ 8) ayak bileğinde koyu sargı (pantolon ağzını örter) — en sonda (oz_bitir paça dizini)
for sd in Y.YON:
    a, b = j[sd + "LowerLeg"], j[sd + "Foot"]; ek = nrm((b - a)[None])[0]; y0_, y1_ = ay + .030 * o, sb + .014 * o; n_ = 7
    for i in range(n_):
        yy = y0_ + (i + .5) * (y1_ - y0_) / n_; t_ = (a[1] - yy) / (a[1] - b[1]); mer = a + (b - a) * t_; ee = (.13, -.10)[i % 2]
        vv, ff, _, _, _ = Y.halka(T, T.Y, mer, -ek, .0150 * o, .0024, yuk=.0050 * o + .0005 * i, na=28, egim=(ee, .04), ic=.002); tek("sargi", vv, ff, KOYU * (1.5 - .12 * (i % 3)))

ag = {}
for p in T.parca: ag[p["ad"]] = ag.get(p["ad"], 0) + len(p["f"])
print("üçgen", sorted(ag.items(), key=lambda q: -q[1])[:16]); T.sade(HED)
os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); T.yaz("set_ne_" + g, "ozgun"); print("BITTI set_ne", g)
