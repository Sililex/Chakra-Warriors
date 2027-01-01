"""set_anbu_wakate: ANBU Shōzoku: Wakate (genç ANBU), EN BAŞTAN (2026-12-27). Kaynak: oyundaki eski elle model (set_el_p.gd _wakate) + gear.gd tarifi.
Tasarım: kısa kollu koyu mor üst (kol pazının ortasında biter, ağzı bantlı), boyunda kıvrım kıvrım toplanan bol boğazlık; gri tek parça ANBU zırhı
(düz kesik üst kenar, kol altında derin iner, önde ve arkada ortada dikey oluk, belde yatay oluk, altta tek kalın rulo, sol altta mor girdap işareti),
ince askı + ucunda çerçeveli toka (önde ve arkada); dirsek altından bileğe siyah sargılı kısa kolluk + dış yanda kısa gri plaka + iki koyu bağ, bilekte
kıvrık ağız; bol koyu mor pantolon, baldırda beyaz sargı; sandaleti ayak_bak takar. Eski ağdan köşe alınmaz.
python y_anbu_wakate.py <m|f>  → _tmp/kiyafet_bl/ozgun/set_anbu_wakate_<g>.bin   sonra oz_bitir.py + ayak_bak.py"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, kit as K, yeni as Y, takim as TK
from kit import ss, nrm
from atolye import At
from scipy.ndimage import gaussian_filter1d as g1
from scipy.spatial import cKDTree
g = sys.argv[1] if len(sys.argv) > 1 else "m"; T = Y.Terzi("anbu_wakate", g); o = T.o; j = T.j; er = g == "m"; AD = T.P.ad; bi = AD.index
UP, ON = np.array([0, 1.0, 0]), np.array([0, 0, 1.0])
MOR = np.array([.180, .150, .240]); PANT = np.array([.200, .170, .270]); PL = np.array([.720, .700, .760]); PLK = PL * .62; SIYAH = np.array([.100, .100, .120])
BEYAZ = np.array([.90, .89, .86]); MK = np.array([.40, .30, .50]); TEN = np.array([.9, .72, .58])
boya = lambda v, f, c, cu=.9, le=.03, ol=.16, yum=8, e0=.0016: TK.boya(v, f, c, cukur=cu, leke=le, olcek=ol, yum=yum, e0=e0)[:, :3]
kalca = j["Hips"][1]; uc = j["UpperChest"][1]; ny = j["Neck"][1]; zn = j["Neck"][2]; diz = j["LeftLowerLeg"][1]; ay = j["LeftFoot"][1]
HED = {}
XS, WS = (.098 if er else .092) * o, .026 * o                                                         # ince askı (eski tasarım: göğsün dış yarısından)
T_KOL = .62                                                                                            # kısa kolun ağzı: pazının ortası


def tek(ad, v, f, c, W=None, n=None): return T.ekle(ad, v, f, c, W, n)
def disa(n, ref): n = np.atleast_2d(n); return np.where(((n * ref).sum(1) < 0)[:, None], -n, n)
def kopya(vv, kv, kW): return Y.agirlik_kop(T, vv, kv, kW)
def smax(a, b, k=.006): return -Y.smin(-a, -b, k)
def tek_kemik(n, ad): W = np.zeros((n, T.W.shape[1])); W[:, bi(ad)] = 1; return W
def kol_tt(p): return np.where(p[:, 0] > 0, T.kol_t(p, "Left")[0], T.kol_t(p, "Right")[0])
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
def dis_yon(sd, y_, e):
    """A duruşunda kolun dış-üst yüzü (önkolda elin sırtı tarafı)"""
    return nrm((np.cross(e, ON) * -y_)[None])[0]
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


# ================================================================ 1) kısa kollu koyu mor üst + boyunda bol, kıvrım kıvrım toplanan boğazlık
ic_alt = kalca - .020 * o
Bi = T.govde_boru(ic_alt - .03, uc, lambda y, A: .0050 * o, sark=.25)
HB = ny + np.arange(-.004, .0881, .008) * o; WHd = T.W[:, bi("Head")]
def boyun_olc(yy):
    m = (np.abs(T.v[:, 1] - yy) < .006) & (T.kolW < .1) & (np.abs(T.v[:, 0]) < .12) & (np.abs(T.v[:, 2] - zn) < .14); q = T.v[m & (WHd < .45)]; r = T.v[m & (np.abs(T.v[:, 0]) < .03) & (T.v[:, 2] < zn - .02)]
    return (np.abs(q[:, 0]).max() if len(q) > 3 else np.nan), (q[:, 2].max() if len(q) > 3 else np.nan), (r[:, 2].min() if len(r) else np.nan)
NO = np.array([boyun_olc(yy) for yy in HB])
for c in range(3): ok = np.isfinite(NO[:, c]); NO[:, c] = np.interp(HB, HB[ok], NO[ok, c])
NO[:, 0] = np.maximum(NO[:, 0], np.r_[NO[1:, 0], NO[-1, 0]]); NO[:, 1] = np.maximum.accumulate(NO[:, 1]); NO[:, 2] = np.minimum(NO[:, 2], np.r_[NO[1:, 2], NO[-1, 2]])
def boyun_tup(p):
    """boyun ölçüsünden elips tüp (çene dışarıda kalır); üstteki bol boğazlık ayrı parça"""
    bx, zf, zb = (np.interp(p[:, 1], HB, NO[:, c]) for c in range(3)); ex = bx + .0060 * o; ef, eb = zf + .0060 * o, zb - .0060 * o; bc, ez = (ef + eb) / 2, (ef - eb) / 2
    return np.maximum((np.sqrt((p[:, 0] / ex) ** 2 + ((p[:, 2] - bc) / ez) ** 2) - 1) * np.minimum(ex, ez), (ny - .03 * o) - p[:, 1])
def alan_ic(p):
    d, fi, w = T.Y.isaretli(p, 8); t = kol_tt(p)                                                     # kolda bol (kısa kol dökülür)
    a_ = Y.smin(d - (.0046 + .0062 * ss(.10, .40, t)) * o, T.boru_uzak(p, Bi), .010) + .25 * ss(ny + .010 * o, ny + .034 * o, p[:, 1]); return Y.smin(a_, boyun_tup(p), .007)
v, f = K.sdf_ag(alan_ic, [-.52, ic_alt - .04, -.22], [.52, ny + .11 * o, .22], h=.0085, yum=1.3, duz=5)
bz = ny + (.074 if er else .076) * o; bz_ic = ny + .014 * o; bogaz = lambda p: bz_ic - p[:, 1] - .38 * np.maximum(p[:, 2] - zn, 0)
v, f = K.kes(v, f, bogaz(v)); v, f = K.kes(v, f, v[:, 1] - ic_alt)
for sd, y_ in Y.YON.items():
    t, d = T.kol_t(v, sd); v, f = K.kes(v, f, np.where((v[:, 0] * y_ > .05) & (d < .12), (T_KOL - t) * .28, 1.0))
v, f = K.en_buyuk(v, f); v = K.kenar_duz(v, f, sig=.008)
n = K.normaller(v, f); t = kol_tt(v); ka = np.arctan2(v[:, 2], v[:, 1]); v = K.duzle(v + n * (.0012 * o * np.sin(t * 22 + ka * 2) * ss(.25, .50, t))[:, None], f, 1)          # kol ağzına doğru kat
Wi = omuz_agirligi(K.agirlik(v, f, T.Y, T.W, 10), v, XS + WS / 2); iv, iW, i_f = v.copy(), Wi, f.copy()
V2, F2, src, ast = K.kenarla(v, f, .0030, .010, adim=3); tek("ic", V2, F2, np.where((ast > .6)[:, None], MOR * .6, boya(v, f, MOR, .85, .02, yum=10)[src]), Wi[src]); HED["ic"] = 3200
for l in K.donguler(f):
    P = v[l]
    if P[:, 1].mean() < ny - .02 * o and np.abs(P[:, 0]).mean() > .12:                                                                  # kol ağzı: koyu bant
        sd = "Left" if P[:, 0].mean() > 0 else "Right"; a, b = j[sd + "UpperArm"], j[sd + "LowerArm"]; e = nrm((b - a)[None])[0]
        P = Y.yumusat(Y.yeniden(P, 56, True), 1.5, True); N = nrm(P - a - np.outer((P - a) @ e, e))
        vv, ff, _ = Y.supur(P, N, np.tile(e, (56, 1)), Y.yuvar(.0052, .020 * o, .0024) - [.0022, .018 * o], True); tek("kol_agiz", vv, ff, boya(vv, ff, MOR * .88, .6, .02, yum=3), kopya(vv, iv, iW)); HED["kol_agiz"] = 500

# ---- bol boğazlık: kendi sık ızgarası (kalın yatay kıvrımlar), üstün boyun ağzını örter, ağzı kıvrık
NY_, NA_ = 46, 120; Hs = np.linspace(ny - .006 * o, bz, NY_); A_ = np.linspace(0, 2 * np.pi, NA_, endpoint=False); G = []
for yy in Hs:
    bx, zf, zb = (np.interp(yy, HB, NO[:, c]) for c in range(3)); u_ = (yy - Hs[0]) / (bz - Hs[0])
    kv = (.0098 + .0045 * ss(.18, 0, u_) + .0052 * ss(0, .22, u_) * (.5 + .5 * np.sin((yy - ny) / (.0170 * o) * 2 * np.pi + 1.3 * np.sin(A_ * 3 + .4) + .6 * np.sin(A_ * 5 + 1.1)))) * o
    ex = bx + kv; ef, eb = zf + kv, zb - kv; bc, ez = (ef + eb) / 2, (ef - eb) / 2; G.append(np.stack([ex * np.sin(A_), np.full(NA_, yy) - .010 * o * ss(.6, 1, u_) * np.maximum(np.cos(A_), 0) ** 2, bc + ez * np.cos(A_)], 1))
gv_ = np.concatenate(G); I_, J_ = np.meshgrid(np.arange(NY_ - 1), np.arange(NA_), indexing="ij"); a_ = (I_ * NA_ + J_).ravel(); b_ = (I_ * NA_ + (J_ + 1) % NA_).ravel(); c_ = ((I_ + 1) * NA_ + (J_ + 1) % NA_).ravel(); d_ = ((I_ + 1) * NA_ + J_).ravel()
gf_ = np.concatenate([np.stack([a_, b_, c_], 1), np.stack([a_, c_, d_], 1)]); gv_ = K.duzle(gv_, gf_, 1)
Wb = np.zeros((len(gv_), T.W.shape[1])); wn = .70 * ss(ny - .01 * o, ny + .05 * o, gv_[:, 1]); Wb[:, bi("Neck")] = wn; Wb[:, bi("UpperChest")] = 1 - wn
V2, F2, src, ast = K.kenarla(gv_, gf_, .0030, .010, adim=3); tek("bogazlik", V2, F2, np.where((ast > .6)[:, None], MOR * .6, boya(gv_, gf_, MOR, 1.0, .02, yum=6)[src]), Wb[src]); HED["bogazlik"] = 2200
P = Y.yumusat(G[-1], 1.5, True); N = nrm((P - P.mean(0)) * [1, .15, 1])
vv, ff, _ = Y.supur(P, N, np.tile(-UP, (NA_, 1)), Y.yuvar(.0068, .015 * o, .0030) - [.0026, .002], True); tek("ic_bogaz", vv, ff, MOR * 1.12, kopya(vv, gv_, Wb)); HED["ic_bogaz"] = 500

# ================================================================ 2) kolun açıkta kalan yeri (kısa kolun altından kolluğun içine): ten bedenin kendi derisinden
TK_UST = 1.20                                                                                          # kolluğun üst ağzı: dirseğin hemen altı
tv, tf, tW = [], [], []
for sd, y_ in Y.YON.items():
    t, d = T.kol_t(T.v, sd); s_ = np.where((T.v[:, 0] * y_ > .05) & (d < .12), np.minimum(t - (T_KOL - .08), (TK_UST + .07) - t) * .28, -1)
    q, fq, Wq, nq = K.kes(T.v, T.f, s_, T.W, T.n); q, fq, Wq, nq = K.en_buyuk(q, fq, Wq, nq); tv.append(q + nrm(nq) * .0006); tf.append(fq + sum(len(x) for x in tv[:-1])); tW.append(Wq)
tv, tf, tW = np.concatenate(tv), np.concatenate(tf), np.concatenate(tW); tek("ten", tv, tf, np.tile(TEN, (len(tv), 1)), tW)

# ================================================================ 3) bol koyu mor pantolon + baldırda beyaz sargı
bel = kalca + .052 * o; sb = ay + .46 * (diz - ay)
kb = T.govde_boru(j["LeftUpperLeg"][1] - .01, bel + .02, lambda y, A: .0110 * o, sark=.06)
def pay_p(y):
    bol = .0120 + .0050 * ss(bel - .06, bel - .22, y) + .0070 * ss(diz + .10, diz - .06, y) + .0120 * np.exp(-((y - sb - .040 * o) / (.034 * o)) ** 2)
    k = ss(sb + .020 * o, sb - .004, y); return (bol * (1 - k) + .0040 * k) * o
def alan_p(p): d, fi, w = T.Y.isaretli(p, 8); return Y.smin(d - pay_p(p[:, 1]), T.boru_uzak(p, kb), .008)
v, f = K.sdf_ag(alan_p, [-.30, ay - .02, -.22], [.30, bel + .03, .22], h=.0092, yum=1.3, duz=5); v, f = K.kes(v, f, bel - v[:, 1]); v, f = K.kes(v, f, v[:, 1] - (sb - .004)); v, f = K.en_buyuk(v, f); v = K.kenar_duz(v, f)
n = K.normaller(v, f); x, y, z = v.T; ba = np.where(x > 0, 1, -1); lx = x - ba * np.interp(y, [ay, diz, j["LeftUpperLeg"][1]], [abs(j["LeftFoot"][0]), abs(j["LeftLowerLeg"][0]), abs(j["LeftUpperLeg"][0])]); an = np.arctan2(lx * ba, z)
h = .0034 * np.exp(-((y - sb - .035 * o) / .030) ** 2) * np.sin(y * 120 + 1.1 * np.sin(an * 2 + ba) + .7 * np.sin(an * 3 + .5))                 # sargı üstünde kabaran paça
h += .0024 * np.exp(-((y - diz - .01) / .040) ** 2) * ss(.2, -.6, np.cos(an)) * np.sin((y - diz) * 80 + an * 1.4)                                 # diz arkası
h += .0018 * ss(diz + .04, diz + .20, y) * ss(kalca - .10, kalca - .22, y) * np.sin(an * 5 + y * 30) * .6                                         # uylukta uzun katlar
v = K.duzle(v + n * (h * o)[:, None], f, 1); Wp = K.agirlik(v, f, T.Y, T.W, 16); Wh = np.zeros_like(Wp); Wh[:, bi("Hips")] = 1; kb_ = ss(kalca - .035 * o, kalca + .025 * o, v[:, 1])[:, None]; Wp = Wp * (1 - kb_) + Wh * kb_
pv, pW = v.copy(), Wp; V2, F2, src, ast = K.kenarla(v, f, .0030, .010, adim=3); tek("pant", V2, F2, boya(v, f, PANT, .8, .025, yum=12)[src], Wp[src]); HED["pant"] = 3000
for sd in Y.YON:                                                                                       # beyaz sargı: ayak bileğinden pantolonun ağzına, çapraz yatan turlar (üst tur paçayı örter)
    a, b = j[sd + "LowerLeg"], j[sd + "Foot"]; ek = nrm((b - a)[None])[0]; y0_, y1_ = ay + .040 * o, sb + .012 * o; n_ = max(6, int(round((y1_ - y0_) / (.0165 * o))))
    for i in range(n_):
        yy = y0_ + (i + .5) * (y1_ - y0_) / n_; t_ = (a[1] - yy) / (a[1] - b[1]); mer = a + (b - a) * t_; e = (.13, -.10)[i % 2]
        vv, ff, _, _, _ = Y.halka(T, T.Y, mer, -ek, .0195 * o, .0024, yuk=.0058 * o + .0005 * i, na=28, egim=(e, .04), ic=.002); tek("sargi", vv, ff, BEYAZ * (1 - .05 * (i % 2)))

# ================================================================ 4) GRİ TEK PARÇA ZIRH (düz kesik üst kenar, kol altında derin, orta ve bel olukları, tek kalın rulo, mor girdap)
hw = T.W[:, bi("Head")] < .25; fb = T.f[hw[T.f].all(1)]; gv, gf, gk, gW = K.ayikla(T.v, fb, T.kolW[:, None], T.W.astype(float)); sec = [k for k, x in enumerate(AD) if x.startswith("J_Sec")]
gW = gW.copy(); gW[:, bi("UpperChest")] += gW[:, sec].sum(1); gW[:, sec] = 0; Yg = K.Yuzey(gv, gf); gk = gk[:, 0]
y0 = kalca + .030 * o; bant = .032 * o; yv0 = y0 + bant * .55; yw = y0 + .058 * o
on_ = lambda A: ss(-.5, .5, np.cos(A))
pay = lambda y, A: (.0160 + (.003 + .006 * on_(A)) * ss(uc, y0 + .10, y) - .0060 * np.sin(A) ** 2 * ss(uc - .16, uc - .06, y)) * o
B = T.govde_boru(y0 - .04, uc + .02, pay, sark=.05)
m_ = (np.abs(np.abs(T.v[:, 0]) - XS) < WS / 2 + .012) & (T.kolW < .3) & (T.kafaW < .3); cap = T.v[m_, 1].max() + .030 * o
def alan_y(p):
    d, fi, w = Yg.isaretli(p, 8); a_ = Yg.al(gk, fi, w); ofs = (.0160 - .0035 * ss(uc - .01, uc + .05 * o, p[:, 1])) * o
    return np.maximum(Y.smin(d - ofs * (1 - .05 * a_), T.boru_uzak(p, B), .012), p[:, 1] - cap)
v0, f0 = K.sdf_ag(alan_y, [-.34, y0 - .05, -.27], [.34, cap + .03, .31], h=.0090, yum=1.6, duz=6); v0, f0 = K.en_buyuk(v0, f0); Y0 = K.Yuzey(v0, f0)
yt_on, yt_ar = uc + .040 * o, uc + .046 * o
def ust_kenar(p):
    """düz kesik üst kenar; askının dışında kenar dik iner (kol altı derin oyuk, eski tasarım). İnce askı ayrı parça (zırh kesiminden bant olarak çıkınca ağda kopuyordu)"""
    ax = np.abs(p[:, 0]); yt = yt_ar + (yt_on - yt_ar) * ss(-.03, .03, p[:, 2] - zn); yt = yt - 3.2 * np.maximum(ax - (XS + WS / 2 - .003 * o), 0)
    return yt - p[:, 1]
v, f = K.kes(v0, f0, ust_kenar(v0)); v, f = K.kes(v, f, v[:, 1] - yv0); v, f = K.kes(v, f, kol_oyuk(v, -.012 * o, .090 * o)); v, f = K.en_buyuk(v, f)
kol_l = [l for l in K.donguler(f) if np.abs(v[l][:, 0]).mean() > .09 and v[l][:, 1].mean() > y0 + .12]; kolt = float(min(v[l][:, 1].min() for l in kol_l)) if kol_l else uc - .06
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
    Wt = T.W[:, dort].copy(); Wt[:, 3] += T.W[:, sec].sum(1); Wt = Wt / np.maximum(Wt.sum(1, keepdims=True), 1e-6); ys = np.linspace(v[:, 1].min() - .01, kolt + .08, 48); H = np.full((len(ys), 4), np.nan)
    for i, y in enumerate(ys):
        k = tm & (np.abs(T.v[:, 1] - y) < .018)
        if k.sum() > 5: H[i] = Wt[k].mean(0)
    ok = ~np.isnan(H[:, 0]); H = np.stack([np.interp(ys, ys[ok], H[ok, c]) for c in range(4)], 1); H = g1(H, 1.5, axis=0, mode="nearest")
    R = np.zeros_like(W); R[:, dort] = np.stack([np.interp(v[:, 1], ys, H[:, c]) for c in range(4)], 1); m = ss(kolt + .02, kolt - .06, v[:, 1])[:, None]; W = W * (1 - m) + R * m; return W / W.sum(1, keepdims=True)
W0 = omuz_agirligi(halka_agirligi(v0, govde_agirligi(v0, f0, K.agirlik(v0, f0, Yg, gW, 34), kolt), kolt), v0, 9.0); al0 = lambda q: (lambda r: Y0.al(W0, r[1], r[2]))(Y0.yakin(q))
Wv = al0(v); Yv = K.Yuzey(v, f); zv, zf = v.copy(), f.copy()
V2, F2, src, ast = K.kenarla(v, f, .0070, .026, adim=3); tek("zirh", V2, F2, np.where((ast > .6)[:, None], PLK * .75, boya(v, f, PL, .9, .035)[src]), Wv[src]); HED["zirh"] = 6500
def oluk(P, yan, kapali=False):
    """dikiş oluğu: koyu ince şerit + iki yanında dikiş"""
    P = Y.yumusat(Y.yeniden(P, 160 if kapali else 90, kapali), 1.5, kapali); vv, ff, _ = Y.serit(Yv, P, .0046 * o, .0008, kapali=kapali, yuk=-.0004); tek("oluk", vv, ff, PLK * .62, al0(vv))
    for s_ in (1, -1):
        sy = yan if yan is not None else UP; vv, ff = At.dikis(zv, zf, P + sy * s_ * .0062 * o, kapali, .0060, .0042, .0011, .0006); tek("dikis", vv, ff, PLK * .85, al0(vv))
yy_ = np.linspace(yw + .006 * o, yt_on - .006 * o, 40); q, _ = At.at(Yv, np.stack([0 * yy_, yy_, np.full(40, zn)], 1), ON, .40); oluk(q, np.array([1.0, 0, 0]))          # önde ortada: bel oluğundan yukarı
yy_ = np.linspace(yv0 + .006 * o, yt_ar - .006 * o, 44); q, _ = At.at(Yv, np.stack([0 * yy_, yy_, np.full(44, zn)], 1), -ON, .40); oluk(q, np.array([1.0, 0, 0]))       # arkada ortada: rulodan yukarı
for P, kap in Y.kesit(zv, zf, zv[:, 1] - yw)[:1]: oluk(P, None, kap)                                    # belde yatay oluk
# ---- tek kalın rulo
zc = float(np.median(v0[np.abs(v0[:, 1] - y0 - bant / 2) < .01][:, 2]))
_, _, _, Pe, Ne = Y.halka(T, Y0, np.array([0, y0 + bant / 2, zc]), UP, bant, .010, na=96, yum=2.5); Ne = nrm(Ne * [1, 0, 1])
pr = Y.yuvar(.0215 * o, bant, .0110, 4) - [.0060, bant / 2]; ve, fe, _ = Y.supur(Pe, Ne, np.tile(UP, (len(Pe), 1)), pr, True); We = al0(Pe)[np.repeat(np.arange(len(Pe)), len(pr))]
tek("rulo", ve, fe, boya(ve, fe, PL * .95, .7, .03, yum=6), We); HED["rulo"] = 1800
for s_ in (1, -1):
    vv, ff = At.dikis(ve, fe, Pe + Ne * (.0215 * o - .0060 - .0008) + s_ * UP * (bant * .5 - .007), True, .0065, .0045, .0012, .0006); tek("dikis", vv, ff, PLK, al0(vv))
# ---- sol altta mor girdap işareti (bel oluğunun üstünde): bir buçuk tur sarmal, uçları incelen fırça izi
c0 = np.array([.058 * o, yw + .062 * o, zn]); q_, nq_ = At.at(Yv, c0[None], ON, .4); n2 = disa(nq_[0], ON)[0]; X2 = nrm(np.cross(UP, n2)[None])[0]; Y2 = np.cross(n2, X2); R = .026 * o
th = np.linspace(0, 2 * np.pi * 1.55, 120); rr = R * (.08 + .92 * th / th[-1]); sp = np.stack([rr * np.cos(th + 1.2), rr * np.sin(th + 1.2)], 1)
S = q_[0] + np.outer(sp[:, 0], X2) + np.outer(sp[:, 1], Y2); Sq, _ = At.at(Yv, S + n2 * .03, n2, .06); vv, ff = firca(Yv, Sq, .0024 * o * np.minimum(1, th / 1.5 + .35) * np.minimum(1, (th[-1] - th) / .6 + .3), .0005)
tek("isaret", vv, ff, MK, al0(vv))
# ---- ince askı: zırhın ön üst kenarından omzun üstünden arkadakine, üst + zırh yüzeyine DIŞTAN ışınla oturur
Yust = K.Yuzey(np.r_[iv, zv], np.r_[i_f, zf + len(iv)]); uv = np.r_[iv, zv]; uW = np.r_[iW, Wv]; zs = float(np.median(v0[np.abs(v0[:, 1] - (kolt - .05)) < .01][:, 2]))
for sg in (1, -1):
    mer = np.array([sg * XS, uc - .02 * o, zs]); th = np.radians(np.linspace(-62, 242, 160)); dirs = np.stack([0 * th, np.sin(th), np.cos(th)], 1)
    Pq, _ = At.at(Yust, np.tile(mer, (len(th), 1)), dirs, .30); Pq = Pq[Pq[:, 1] > np.where(Pq[:, 2] > zs, yt_on, yt_ar) - .011 * o]
    vv, ff, _ = Y.serit(Yust, Pq, WS, .0052, yuk=.0012, yum=3.0, adim=.005); tek("aski", vv, ff, boya(vv, ff, PL * .86, .6, .02, yum=3), kopya(vv, uv, uW)); HED["aski"] = 700
# ---- ince askının iki ucunda çerçeveli toka (önde ve arkada)
for sg in (1, -1):
    for zy, yt in ((1, yt_on), (-1, yt_ar)):
        q, nq = At.at(Yv, np.array([[sg * XS, yt - .009 * o, zy * .3]]), np.array([0, 0, zy * 1.0]), .5); Zt = disa(nq[0], np.array([0, 0, zy * 1.0]))[0]; Xt = nrm(np.cross(UP, Zt)[None])[0]; Yt_ = np.cross(Zt, Xt)
        m0 = q[0] + Zt * .0050; vv, ff = Y.kutu(m0, Xt, Yt_, Zt, .0170 * o, .0120 * o, .0036, .0026); tek("toka", vv, ff, boya(vv, ff, PL * 1.08, .5, .01, yum=2), al0(vv))
        vv, ff = Y.kutu(m0 + Zt * .0032, Xt, Yt_, Zt, .0085 * o, .0045 * o, .0024, .0012); tek("toka_ic", vv, ff, PL * .42, al0(vv))
# ---- zırhın ve rulonun HER ZAMAN örttüğü üst ve pantolon silinir
Yo = K.Yuzey(np.r_[zv, ve], np.r_[zf, fe + len(zv)]); ortulen_sil(("ic", "pant"), Yo)

# ================================================================ 5) dirsek altından bileğe siyah sargılı kısa kolluk + dış yanda kısa gri plaka + iki koyu bağ
T_ALT = 1.95
def alan_k(p):
    d, fi, w = T.Y.isaretli(p, 8); t = kol_tt(p); return d - (.0050 + .0010 * ss(1.3, 1.6, t) + .0008 * ss(T_ALT - .25, T_ALT, t)) * o
for sd, y_ in Y.YON.items():
    a, b, c = j[sd + "UpperArm"], j[sd + "LowerArm"], j[sd + "Hand"]; P_ = np.stack([a + (b - a) * .9, b, c]); lo = P_.min(0) - .09; hi = P_.max(0) + .09
    v, f = K.sdf_ag(alan_k, lo, hi, h=.0058, yum=1.1, duz=4); t, d = T.kol_t(v, sd); v, f = K.kes(v, f, np.where((v[:, 0] * y_ > .05) & (d < .10), np.minimum(t - TK_UST, T_ALT - t) * .28, -1)); v, f = K.en_buyuk(v, f); v = K.kenar_duz(v, f, sig=.006)
    n = K.normaller(v, f); t, _ = T.kol_t(v, sd); ka = np.arctan2(v[:, 2] - b[2], (v[:, 0] - b[0]) * y_); sr = np.sin(t * 52 + ka * .6)                 # sargı turları: hafif çapraz yatan kabartı
    v = K.duzle(v + n * (.0011 * o * sr)[:, None], f, 1); W = K.agirlik(v, f, T.Y, T.W, 8); W[:, bi(sd + "UpperArm")] *= ss(TK_UST + .10, TK_UST, t); W /= W.sum(1, keepdims=True)
    V2, F2, src, ast = K.kenarla(v, f, .0026, .008, adim=3); c_ = boya(v, f, SIYAH, .7, .015, yum=8) * (.86 + .14 * (sr > .3))[:, None]
    tek("kolluk", V2, F2, np.where((ast > .6)[:, None], SIYAH * .7, c_[src]), W[src]); HED["kolluk"] = 2200
    e = nrm((b - a)[None])[0]; ef = nrm((c - b)[None])[0]
    for l in K.donguler(f):                                                                            # iki ağız: üstte ince fitil, bilekte kıvrık ağız
        P = v[l]; tl, _ = T.kol_t(P, sd); ust = tl.mean() < 1.5
        P = Y.yumusat(Y.yeniden(P, 56, True), 1.5, True); N = nrm(P - b - np.outer((P - b) @ ef, ef)); pr = Y.yuvar(.0036, .008 * o, .0016) - [.0014, .004 * o] if ust else Y.yuvar(.0052, .013 * o, .0024) - [.0020, .009 * o]
        vv, ff, _ = Y.supur(P, N, np.tile(ef, (56, 1)), pr, True); tek("kolluk_agiz", vv, ff, SIYAH * 1.45, kopya(vv, v, W)); HED["kolluk_agiz"] = 600
    Yq = K.Yuzey(v, f); dd = dis_yon(sd, y_, ef); d2 = np.cross(ef, dd); Wg = tek_kemik(1, sd + "LowerArm")
    s0, s1 = 1.38, 1.82; s_ = np.linspace(s0, s1, 16); ph = np.radians(np.linspace(-50, 50, 17)); RR = np.zeros((len(s_), len(ph)))
    for i, ss_ in enumerate(s_):
        mer = b + (c - b) * (ss_ - 1); dirs = np.cos(ph)[:, None] * dd + np.sin(ph)[:, None] * d2; tq = Yq.isin(np.tile(mer, (len(ph), 1)), dirs, .2)[0]; RR[i] = np.where(np.isfinite(tq), tq, np.nan)
    print("KOL PLAKA", sd, "ışın tutmayan", int(np.isnan(RR).sum()), "/", RR.size)
    for k in range(RR.shape[1]):
        ok = np.isfinite(RR[:, k])
        if ok.sum() >= 2: RR[:, k] = np.interp(np.arange(len(s_)), np.flatnonzero(ok), RR[ok, k])
    RR = np.where(np.isfinite(RR), RR, np.nanmedian(RR)); RR = g1(g1(RR, 2.0, axis=0, mode="nearest"), 1.2, axis=1, mode="nearest") + .0030
    G = np.stack([b + (c - b) * (ss_ - 1) + (np.cos(ph)[:, None] * dd + np.sin(ph)[:, None] * d2) * RR[i][:, None] for i, ss_ in enumerate(s_)])
    vg, fg = Y.levha(G, .0044, .6); tek("kol_plaka", vg, fg, boya(vg, fg, PL * .95, .5, .02, yum=3), np.repeat(Wg, len(vg), 0)); Yu = K.Yuzey(np.r_[v, vg], np.r_[f, fg + len(v)])
    for ss_ in (1.47, 1.74):                                                                            # iki koyu bağ: plakanın ve sargının üstünden
        mer = b + (c - b) * (ss_ - 1); A = np.linspace(0, 2 * np.pi, 48, endpoint=False); dirs = np.cos(A)[:, None] * dd + np.sin(A)[:, None] * d2; q, _ = At.at(Yu, mer + dirs * 0, dirs, .10)
        q = g1(q, 1.0, axis=0, mode="wrap"); vv, ff, _ = Y.supur(q + dirs * .0004, dirs, np.tile(ef, (48, 1)), Y.yuvar(.0024, .0080 * o, .0010) - [.0008, .0040 * o], True); tek("kol_bag", vv, ff, MOR * .55, np.repeat(Wg, len(vv), 0))

ag = {}
for p in T.parca:
    if not np.isfinite(p["v"]).all() or (p["n"] is not None and not np.isfinite(p["n"]).all()): print("SONLU DEĞİL", p["ad"], int((~np.isfinite(p["v"])).any(1).sum()))
for p in T.parca: ag[p["ad"]] = ag.get(p["ad"], 0) + len(p["f"])
print("üçgen", sum(ag.values()), sorted(ag.items(), key=lambda q: -q[1])[:20]); T.sade(HED)
KL = "ozgun"
if os.environ.get("DBG_RENK"):                                                                      # ölçüm: şüpheli parçalar ayrı renk, ayrı klasöre
    RENK = {"ic": [.1, .9, .1], "ic_bogaz": [.1, .9, .1], "bogazlik": [.9, .2, .9], "pant": [.1, .3, .9], "ten": [.1, .8, .9], "kol_agiz": [.95, .85, .1]}
    for p_ in T.parca:
        if p_["ad"] in RENK: p_["c"] = np.tile(RENK[p_["ad"]], (len(p_["v"]), 1))
    KL = "wakate_dbg"
os.makedirs(os.path.join(K.TMP, KL), exist_ok=True); T.yaz("set_anbu_wakate_" + g, KL); print("BITTI set_anbu_wakate", g)
