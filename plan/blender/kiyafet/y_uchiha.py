"""set_uchiha: Uchiha Shōzoku — SIFIRDAN (2026-12-28; başka setin hiçbir parçası kullanılmaz). Kaynak: genç Sasuke (refs/kiyafet/i_sasuke/Sasuke_Part_I.png, Sasuke_Part_1.png)
+ Uchiha klanı (refs/kiyafet/i_uchiha). Kullanıcı istekleri korunur: kolluk BEYAZ, dirsekte düzgün halka, arkadan boşluk yok; uyluk sargısı SİYAH.
  - koyu mavi bol tişört: kalçaya iner, göğüsten aşağı düz düşer; kısa bol kol üst kolun yarısında biter
  - yukarı açılan yüksek huni yaka (önde çene hizası, arkada kulak altı), içi koyu
  - sırtta Uchiha yelpazesi: üstü kırmızı, altı beyaz yuvarlak + beyaz sap (kumaşa oturan yama)
  - dirseğin üstünden bileğe beyaz kolluk (kolun kendi biçimine oturur), üst ağzında halka, bilekte siyah kayış + toka
  - beyaz geniş şort dizin biraz üstünde; sağ uylukta iki tur siyah sargı + koyu kılıf
  - baldırda çapraz sarılmış beyaz bez, üstünde lacivert bant; üst kol ve diz çıplak (ten parçası)
python y_uchiha.py <m|f>  → _tmp/kiyafet_bl/ozgun/set_uchiha_<g>.bin, sonra oz_bitir.py + ayak_bak.py"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, kit as K, yeni as Y, takim as TK
from kit import ss, nrm
from atolye import At
from scipy.ndimage import gaussian_filter1d as g1, gaussian_filter as gf, maximum_filter1d as mx1
from scipy.interpolate import RegularGridInterpolator as RGI

g = sys.argv[1] if len(sys.argv) > 1 else "m"; T = Y.Terzi("uchiha", g); o = T.o; j = T.j; AD = T.P.ad; bi = AD.index
UP, ON = np.array([0, 1.0, 0]), np.array([0, 0, 1.0])
MAVI = np.array([.110, .200, .405]); SORT = np.array([.875, .875, .855]); KOLLUK = np.array([.930, .930, .920]); BEZ = np.array([.905, .895, .865])
SIYAH = np.array([.095, .095, .105]); LAC = np.array([.095, .120, .230]); KILIF = np.array([.075, .085, .130]); KIRMIZI = np.array([.790, .120, .100])
BEYAZ = np.array([.935, .925, .895]); TEN = np.array([.900, .720, .580]); METAL = np.array([.600, .610, .640])
boya = lambda v, f, c, cu=.8, le=.025, yum=8: TK.boya(v, f, c, cukur=cu, leke=le, olcek=.16, yum=yum, e0=.0016)[:, :3]
kalca = j["Hips"][1]; gog = j["Chest"][1]; ustg = j["UpperChest"][1]; ny = j["Neck"][1]; zn = j["Neck"][2]; zh = j["Hips"][2]
diz = j["LeftLowerLeg"][1]; ay = j["LeftFoot"][1]; HED = {}


def ekle(ad, v, f, c, W=None): T.ekle(ad, v, f, c, W)
def w_al(q, kv, kW): return Y.agirlik_kop(T, q, kv, kW)
def dis(n, ref): n = np.atleast_2d(n); return np.where(((n * ref).sum(1) < 0)[:, None], -n, n)
def izgara(nr, nc, kapali=True):
    I, J = np.meshgrid(np.arange(nr - 1), np.arange(nc if kapali else nc - 1), indexing="ij"); a = I * nc + J; b = I * nc + (J + 1) % nc
    return np.concatenate([np.stack([a, b, b + nc], -1).reshape(-1, 3), np.stack([a, b + nc, a + nc], -1).reshape(-1, 3)])
def disa(V, F, ic):
    return F[:, ::-1] if np.einsum("ij,ij->i", K.normaller(V, F), V - ic).mean() < 0 else F
def kol_t(p):
    tL, dL = T.kol_t(p, "Left"); tR, dR = T.kol_t(p, "Right"); m = p[:, 0] > 0; return np.where(m, tL, tR), np.where(m, dL, dR)


# ---- uzva oturan boru: eksen eğrisi boyunca her halkada ışınla deri yarıçapı ölçülür (açı başına), üstüne pay eklenir
def uzuv_boru(M, pay, na=64, sig=(1.2, 2.0), uzak=.25, maske=None):
    if maske is not None:                                                                             # eksen eklem çizgisinde değil, uzvun kesit ortasında olsun
        Tg = nrm(np.gradient(M, axis=0)); Q = T.v[maske]; M = M.copy()
        for i in range(len(M)):
            d = Q - M[i]; s_ = np.abs(d @ Tg[i]) < .007; s_ &= np.linalg.norm(d, axis=1) < .11
            if s_.sum() > 6: c = Q[s_].mean(0); M[i] = c - Tg[i] * ((c - M[i]) @ Tg[i])
        M = Y.yumusat(M, 2.5)
    Tg = nrm(np.gradient(M, axis=0)); ref = np.array([0, 0, 1.0]); u = nrm(ref - (Tg @ ref)[:, None] * Tg); w = np.cross(Tg, u); A = np.linspace(0, 2 * np.pi, na, endpoint=False)
    D = np.cos(A)[None, :, None] * u[:, None] + np.sin(A)[None, :, None] * w[:, None]; nr = len(M)
    r, _, _ = T.Y.isin(np.repeat(M, na, 0), D.reshape(-1, 3), uzak); r = r.reshape(nr, na)
    md = np.nanmedian(r, axis=1, keepdims=True); r = np.where(r > md * 1.6, np.nan, r)                  # uzaktaki gövdeye çarpan ışın atılır
    for i in range(nr):
        ok = np.isfinite(r[i]); r[i] = np.interp(A, A[ok], r[i][ok], period=2 * np.pi) if ok.sum() > 3 else np.nan
    ok = np.isfinite(r[:, 0]); r = np.array([np.interp(np.arange(nr), np.flatnonzero(ok), r[ok, k]) for k in range(na)]).T
    r = mx1(r, 5, axis=1, mode="wrap"); r = gf(r, sig, mode=("nearest", "wrap")); R = r + (pay[:, None] if np.ndim(pay) == 1 else pay)
    V = (M[:, None] + D * R[..., None]).reshape(-1, 3); F = disa(V, izgara(nr, na), np.repeat(M, na, 0)); return V, F, A, R, D


# ================================================================ 1) ŞORT: beyaz, geniş paçalı, dizin biraz üstünde
bel = kalca + .040 * o; etek_s = diz + .085 * o; cat = j["LeftUpperLeg"][1] - .050 * o
BAC = {}
for sd, y_ in Y.YON.items():                                                                          # her bacağın uyluk yarıçapı (eksenden ışınla)
    a, b = j[sd + "UpperLeg"], j[sd + "LowerLeg"]; tt = np.linspace(.10, .50, 18); M = a + (b - a) * tt[:, None]                 # yalnız uyluk (yukarısı leğene çarpar)
    _, _, A_, R_, _ = uzuv_boru(M, np.zeros(18), na=36, uzak=.13); Rm = np.percentile(R_, 82, axis=1); BAC[sd] = (a, b, np.r_[-.10, tt], np.r_[Rm[0], Rm])
def bacak_d(p, sd):
    a, b, tt, Rm = BAC[sd]; d = b - a; t = ((p - a) @ d) / (d @ d); tc = np.clip(t, tt[0], tt[-1]); r = np.linalg.norm(p - a - tc[:, None] * d, axis=1)
    y = a[1] + (b[1] - a[1]) * tc; bol = (.008 + .013 * ss(cat, etek_s, y)) * o; return np.maximum(r - (np.interp(tc, tt, Rm) + bol), p[:, 1] - (cat + .025 * o))   # paça borusu yalnız apışın altında
def alan_s(p):
    d, _, _ = T.Y.isaretli(p, 8); kal_ = np.maximum(d - (.009 + .005 * ss(bel - .02 * o, kalca - .06 * o, p[:, 1])) * o, (cat - .010 * o) - p[:, 1])
    return Y.smin(kal_, np.minimum(bacak_d(p, "Left"), bacak_d(p, "Right")), .018)          # iki paça birbirine kaynamaz
v, f = K.sdf_ag(alan_s, [-.34, etek_s - .03, -.26], [.34, bel + .03, .26], h=.0085, yum=1.3, duz=5)
v, f = K.kes(v, f, bel - v[:, 1]); v, f = K.kes(v, f, v[:, 1] - etek_s); v, f = K.en_buyuk(v, f); v = K.kenar_duz(v, f)
n = K.normaller(v, f); x, y, z = v.T; sg = np.sign(x + 1e-9); an = np.arctan2(x - sg * .09 * o, z - zh)
h = .0030 * ss(cat, etek_s, y) * np.sin(an * 5 + 1.3 * np.sin(y * 40 / o)) * (1 - .5 * ss(.2, .9, np.cos(an)))                # paçada uzun dikey düşüş
h += .0022 * np.exp(-((y - cat) / (.035 * o)) ** 2) * np.sin(an * 3 + (y - cat) * 120 / o) * ss(.05, -.4, np.cos(an))           # apışta çapraz çekme
h += .0012 * ss(cat + .02 * o, bel, y) * np.sin(np.arctan2(x, z - zh) * 14)                                                     # belde büzgü
v = K.duzle(v + n * (h * o)[:, None], f, 1)
Ws = K.agirlik(v, f, T.Y, T.W, 16); Hh = np.zeros_like(Ws); Hh[:, bi("Hips")] = 1; k_ = ss(cat, cat + .05 * o, v[:, 1])[:, None]; Ws = Ws * (1 - k_) + Hh * k_
sv, sW = v.copy(), Ws; Ys_ = K.Yuzey(v, f)
V2, F2, src, ast = K.kenarla(v, f, .0032, .014, adim=3); ekle("pant", V2, F2, np.where((ast > .6)[:, None], SORT * .80, boya(v, f, SORT, .9, .02, yum=12)[src]), Ws[src]); HED["pant"] = 3600

# ================================================================ 2) TİŞÖRT: göğüsten aşağı düz düşen bol gövde (her yükseklikte açı başına gövde kesiti ölçülür) + kısa bol kol
etek_t = kalca - .045 * o; NA_D = 72; HY = np.linspace(etek_t - .05 * o, ustg + .02 * o, 40); AA = np.linspace(-np.pi, np.pi, NA_D, endpoint=False)
R = np.full((len(HY), NA_D), np.nan); ZC = np.zeros(len(HY))
for i, yy in enumerate(HY):
    m = (np.abs(T.v[:, 1] - yy) < .007 * o) & (T.kolW < .08) & (np.abs(T.v[:, 0]) < .32); q = T.v[m]
    ZC[i] = (np.percentile(q[:, 2], 98) + np.percentile(q[:, 2], 2)) / 2; an_ = np.arctan2(q[:, 0], q[:, 2] - ZC[i]); rr = np.hypot(q[:, 0], q[:, 2] - ZC[i])
    bk = ((an_ + np.pi) / (2 * np.pi) * NA_D).astype(int) % NA_D
    for k in range(NA_D):
        s_ = bk == k
        if s_.any(): R[i, k] = rr[s_].max()
    ok = np.isfinite(R[i]); R[i] = np.interp(AA, AA[ok], R[i][ok], period=2 * np.pi)
ZC = g1(ZC, 3, mode="nearest"); R = mx1(R, 7, axis=1, mode="wrap"); R = np.maximum.accumulate(R[::-1], axis=0)[::-1]                # gövde kesiti dışbükey + göğüsten aşağı daralmaz
R = gf(R, (2.0, 2.5), mode=("nearest", "wrap")) + .019 * o + .10 * np.maximum(kalca + .03 * o - HY, 0)[:, None]
RI = RGI((HY, np.r_[AA, np.pi]), np.c_[R, R[:, :1]], bounds_error=False, fill_value=None)
def dokum(p):
    yy = np.clip(p[:, 1], HY[0], HY[-1]); zc = np.interp(yy, HY, ZC); an_ = np.arctan2(p[:, 0], p[:, 2] - zc); r_ = np.hypot(p[:, 0], p[:, 2] - zc)
    return np.maximum(r_ - RI(np.c_[yy, an_]), p[:, 1] - HY[-1])
def alan_t(p):
    d, fi, w = T.Y.isaretli(p, 8); kw = T.Y.al(T.kolW, fi, w); t, _ = kol_t(p)
    ust = np.maximum(d - (.013 + kw * (.007 + .013 * ss(.10, .46, t))) * o, (ustg - .07 * o) - p[:, 1])                       # omuz + kısa bol kol
    return Y.smin(dokum(p), ust, .026)
v, f = K.sdf_ag(alan_t, [-.42, etek_t - .04, -.26], [.42, ny + .04 * o, .24], h=.0085, yum=1.3, duz=5)
t_, dk_ = kol_t(v); v, f = K.kes(v, f, np.where((np.abs(v[:, 0]) > .12) & (dk_ < .12) & (t_ > .2), (.46 - t_) * .2, .05))   # kol ucu üst kolun yarısı
v, f = K.kes(v, f, np.maximum(np.hypot(v[:, 0], (v[:, 2] - zn) * 1.10) - .068 * o, (ny - .050 * o) - v[:, 1])); v, f = K.kes(v, f, (ny + .004 * o) - v[:, 1])
v, f = K.kes(v, f, v[:, 1] - etek_t); v, f = K.en_buyuk(v, f); v = K.kenar_duz(v, f, sig=.008)
n = K.normaller(v, f); x, y, z = v.T; t_, dk_ = kol_t(v); kolda = ((np.abs(x) > .12) & (t_ > .15)).astype(float); an = np.arctan2(x, z - zh)
h = .0022 * ss(gog, etek_t, y) * (np.sin(an * 5 + .8) * .6 + np.sin(an * 9 + 2.1) * .4) * (1 - kolda)                               # göğüsten düşen dikey katlar
h += .0016 * np.exp(-((y - etek_t - .05 * o) / (.030 * o)) ** 2) * np.sin(y * 160 / o + an * 2) * (1 - kolda)                       # etek üstünde yığılma
h += kolda * .0024 * ss(.15, .40, t_) * np.sin(np.arctan2(v[:, 1] - ustg, z) * 6 + t_ * 9)                                           # kolda bol kıvrım
h += .0012 * (1 - kolda) * ss(ustg - .02 * o, ny - .03 * o, y) * np.sin(an * 7)                                                       # omuz-yaka arası
v = K.duzle(v + n * (h * o)[:, None], f, 2)
Wt = K.agirlik(v, f, T.Y, T.W, 24); km = ss(kalca + .02 * o, etek_t, v[:, 1])[:, None]; Hk = np.zeros_like(Wt); Hk[:, bi("Hips")] = 1; Wt = Wt * (1 - km) + Hk * km
tv_, tW_, tf_ = v.copy(), Wt, f.copy(); Yt = K.Yuzey(v, f)
V2, F2, src, ast = K.kenarla(v, f, .0034, .016, adim=3); ekle("tunik", V2, F2, np.where((ast > .6)[:, None], MAVI * .66, boya(v, f, MAVI, .7, .02, yum=12)[src]), Wt[src]); HED["tunik"] = 6000

# ================================================================ 3) HUNİ YAKA: tişörtün boyun ağzından yükselip dışa açılan yüksek yaka (önde çene, arkada kulak altı), içi koyu
L = [l for l in K.donguler(tf_) if tv_[l][:, 1].mean() > ny - .07 * o]; Lb = tv_[max(L, key=len)]
NA_Y, NS = 96, 22; aL = np.arctan2(Lb[:, 0], Lb[:, 2] - zn); rL = np.hypot(Lb[:, 0], Lb[:, 2] - zn); o_ = np.argsort(aL)
Ay = np.linspace(-np.pi, np.pi, NA_Y, endpoint=False); Rb = g1(np.interp(Ay, aL[o_], rL[o_], period=2 * np.pi), 2, mode="wrap"); Yb_ = g1(np.interp(Ay, aL[o_], Lb[o_, 1], period=2 * np.pi), 2, mode="wrap")
s_ = np.linspace(0, 1, NS)[:, None]; arka = (1 - np.cos(Ay))[None] / 2
Hy = (.074 + .036 * arka) * o; Ry = Rb[None] - .004 * o + .036 * o * s_ ** 1.7 * (1 - .25 * arka)
Vy = np.stack([np.sin(Ay)[None] * Ry, Yb_[None] - .014 * o + Hy * s_, zn - .004 * o * s_ + np.cos(Ay)[None] * Ry], -1).reshape(-1, 3)
Fy = disa(Vy, izgara(NS, NA_Y), np.c_[np.zeros(len(Vy)), Vy[:, 1], np.full(len(Vy), zn)])
Wb = w_al(Vy, tv_, tW_); Wn = np.zeros_like(Wb); Wn[:, bi("Neck")] = .60; Wn[:, bi("UpperChest")] = .40; kq = np.repeat(ss(.10, .65, s_[:, 0]), NA_Y)[:, None]; Wy = Wb * (1 - kq) + Wn * kq
V2, F2, src, ast = K.cift_yuz(Vy, Fy, .0034, 1.2, 3); ekle("yaka", V2, F2, np.where((ast > .6)[:, None], MAVI * .58, boya(Vy, Fy, MAVI * .98, .5, .02, yum=4)[src]), Wy[src]); HED["yaka"] = 2000

# ================================================================ 4) UCHIHA YELPAZESİ: sırtın üstünde kumaşa oturan yama; yuvarlağın üstü kırmızı, altı beyaz, altında beyaz sap
q, nq = At.at(Yt, np.array([[0, ustg - .004 * o, zh]]), -ON, .5); c0 = q[0]; n0 = dis(nq, -ON)[0]; Xf = nrm(np.cross(UP, n0)[None])[0]; Yf = nrm(np.cross(n0, Xf)[None])[0]
Rf = .050 * o; wc = .012 * o; bol_ = wc + .14 * Rf
def yelpaze_yama(sdf, N=64, yuk=.0011):
    u = np.linspace(-1, 1, N); U, Wg = np.meshgrid(u * .070 * o, u * .110 * o - .028 * o); P = c0 + U.ravel()[:, None] * Xf + Wg.ravel()[:, None] * Yf
    qq, nn = At.at(Yt, P, n0, .06); nn = dis(nn, n0); V = qq + nn * yuk; F = izgara(N, N, False)
    if (K.normaller(V, F) * n0).sum() < 0: F = F[:, ::-1]
    V, F = K.kes(V, F, -sdf(U.ravel(), Wg.ravel())); uq, inv = np.unique(F, return_inverse=True); return V[uq], inv.reshape(-1, 3)
daire = lambda u, w: np.hypot(u, w - wc) - Rf
sap = lambda u, w: np.maximum(np.abs(u) - .011 * o, np.abs(w - (wc - Rf - .022 * o)) - .030 * o)
vv, ff = yelpaze_yama(lambda u, w: np.maximum(daire(u, w), bol_ - w)); ekle("uchiha", vv, ff, KIRMIZI[None] * (1 - .05 * np.random.default_rng(1).random((len(vv), 1))), w_al(vv, tv_, tW_))
vv, ff = yelpaze_yama(lambda u, w: np.minimum(np.maximum(daire(u, w), w - bol_ + .0012 * o), sap(u, w)), yuk=.0010); ekle("uchihab", vv, ff, boya(vv, ff, BEYAZ, .3, .01, yum=2), w_al(vv, tv_, tW_))
HED["uchiha"] = 700; HED["uchihab"] = 700

# ================================================================ 5) KOLLUK: dirseğin üstünden bileğe beyaz, kolun kendi biçimine oturur (arkada boşluk yok); üst ağızda halka, bilekte siyah kayış + toka
for sd, y_ in Y.YON.items():
    a, b, c = j[sd + "UpperArm"], j[sd + "LowerArm"], j[sd + "Hand"]
    tt = np.linspace(.80, 1.94, 76); M = np.where((tt <= 1)[:, None], a + (b - a) * np.minimum(tt, 1)[:, None], b + (c - b) * np.maximum(tt - 1, 0)[:, None]); M = Y.yumusat(M, 2.0)
    pay = (.0030 + .0020 * np.exp(-((tt - 1.0) / .10) ** 2) + .0016 * ss(1.25, 1.75, tt) * ss(1.94, 1.82, tt)) * o
    V, F, A_, R_, D_ = uzuv_boru(M, pay, uzak=.09, maske=(T.kolW > .6) & (T.v[:, 0] * y_ > .05)); C_ = V.reshape(len(tt), -1, 3).mean(1)   # kolluğun gerçek ekseni
    hh = (.0011 * ss(1.15, 1.70, tt)[:, None] * np.sin(tt[:, None] * 62 + 1.6 * np.sin(A_[None] * 2)) + .0014 * np.exp(-((tt[:, None] - 1.0) / .07) ** 2) * np.sin(A_[None] * 4)) * o
    V = V + (D_ * hh[..., None]).reshape(-1, 3); Wk = K.agirlik(V, F, T.Y, T.W, 8)
    V2, F2, src, ast = K.kenarla(V, F, .0030, .008, adim=3); ekle("kolluk", V2, F2, np.where((ast > .6)[:, None], KOLLUK * .82, boya(V, F, KOLLUK, .7, .015, yum=6)[src]), Wk[src]); Yk_ = K.Yuzey(V, F)
    eks = lambda t: (C_[np.argmin(np.abs(tt - t))], nrm((C_[min(75, np.argmin(np.abs(tt - t)) + 2)] - C_[max(0, np.argmin(np.abs(tt - t)) - 2)])[None])[0])
    (m1, e1), (m2, e2) = eks(.84), eks(1.86)
    vv, ff, _, P_, N_ = Y.halka(T, Yk_, m1, e1, .011 * o, .0034, yuk=.0010, na=60, ic=.002); ekle("kolluk", vv, ff, boya(vv, ff, KOLLUK * .95, .5, .015, yum=2), w_al(vv, V, Wk))
    vv, ff, _, P_, N_ = Y.halka(T, Yk_, m2, e2, .010 * o, .0030, yuk=.0009, na=60, ic=.002); ekle("kemer", vv, ff, SIYAH * 1.2, w_al(vv, V, Wk))
    k_ = int(np.argmax(P_ @ nrm(np.array([y_ * .3, 1.0, .2])))); nk = N_[k_]; Xk = nrm(np.cross(nk, e2)[None])[0]
    vv, ff = Y.kutu(P_[k_] + nk * .0040, Xk, e2, nk, .0070 * o, .0058 * o, .0012, .0008); ekle("toka", vv, ff, METAL * .8, np.repeat(w_al(P_[k_][None], V, Wk), len(vv), 0))
HED["kolluk"] = 2800; HED["kemer"] = 600; HED["toka"] = 200

# ================================================================ 6) BALDIR: çapraz sarılmış beyaz bez (iki yönlü sarmal şeritler birbirinin üstünden geçer) + üstünde lacivert bant
for sd, y_ in Y.YON.items():
    a, b = j[sd + "LowerLeg"], j[sd + "Foot"]; y0, y1 = ay + .042 * o, diz - .055 * o; tt = np.linspace((y1 - a[1]) / (b[1] - a[1]), (y0 - a[1]) / (b[1] - a[1]), 120)
    M = a + (b - a) * tt[:, None]; V, F, A_, R_, D_ = uzuv_boru(M, np.full(120, .0040 * o), na=72, uzak=.12)
    yy = M[:, 1][:, None]; adim = .052 * o; q1 = (yy / adim + A_[None] / (2 * np.pi) * y_) % 1; q2 = (yy / adim - A_[None] / (2 * np.pi) * y_ + .5) % 1
    kenar = lambda q: np.exp(-(np.minimum(q, 1 - q) / .07) ** 2)                                      # her turun üstteki kenarı: ince kabarık çizgi
    e1, e2 = kenar(q1), kenar(q2); ust = np.maximum(e1, e2); hh = .0011 * o * ust + .0004 * o * np.sin(q1 * np.pi) ** 2
    V = V + (D_ * hh[..., None]).reshape(-1, 3); gol = (1 - .17 * np.exp(-(np.minimum(q1, 1 - q1) / .035) ** 2) - .15 * np.exp(-(np.minimum(q2, 1 - q2) / .035) ** 2)).reshape(-1, 1)
    ekle("sargi", V, F, BEZ[None] * gol, K.agirlik(V, F, T.Y, T.W, 8)); Yb2 = K.Yuzey(V, F)
    vv, ff, _, _, _ = Y.halka(T, Yb2, a + (b - a) * tt[3], nrm((a - b)[None])[0], .020 * o, .0034, yuk=.0010, na=72, ic=.002); ekle("kaval", vv, ff, boya(vv, ff, LAC, .6, .02, yum=2))
HED["sargi"] = 4400; HED["kaval"] = 600

# ================================================================ 7) SAĞ UYLUK: şortun üstünden iki tur siyah sargı + dış yanda koyu kılıf
a, b = j["RightUpperLeg"], j["RightLowerLeg"]; e = nrm((b - a)[None])[0]
for k, yh in enumerate((etek_s + .090 * o, etek_s + .050 * o)):
    tk = (yh - a[1]) / (b[1] - a[1]); vv, ff, _, P_, N_ = Y.halka(T, Ys_, a + (b - a) * tk, e, .021 * o, .0030, yuk=.0010, na=72, ic=.002)
    ekle("ksargi", vv, ff, boya(vv, ff, SIYAH * (1.15 - .1 * k), .6, .02, yum=2), w_al(vv, sv, sW))
yk_ = etek_s + .072 * o; tk = (yk_ - a[1]) / (b[1] - a[1]); mer = a + (b - a) * tk; dout = nrm(np.array([-1.0, 0, .35]))
q, nq = At.at(Ys_, mer[None], dout, .3); c0 = q[0]; n0 = dis(nq, dout)[0]; Xh = nrm(np.cross(UP, n0)[None])[0]; Yh = nrm(np.cross(n0, Xh)[None])[0]; Wh = np.repeat(w_al(c0[None], sv, sW), 1, 0)
vv, ff = Y.kutu(c0 + n0 * .015 * o, Xh, Yh, n0, .026 * o, .046 * o, .012 * o, .004); ekle("kese", vv, ff, boya(vv, ff, KILIF, .6, .02, yum=2), np.repeat(Wh, len(vv), 0))
vv, ff = Y.kutu(c0 + n0 * .027 * o + Yh * .030 * o, Xh, Yh, n0, .027 * o, .017 * o, .0030, .0015); ekle("kese", vv, ff, KILIF * .75, np.repeat(Wh, len(vv), 0))
HED["ksargi"] = 900; HED["kese"] = 400

# ================================================================ 8) ÇIPLAK ÜST KOL + DİZ: bedenin kendi derisinden kesilir (oyun takımın altında gövdeyi gizler; giyenin tenine çevrilir)
tk_, dk_ = kol_t(T.v); x, y, z = T.v.T
s_kol = np.where((np.abs(x) > .10) & (T.kolW > .5), np.minimum(tk_ - .40, .90 - tk_), -1)
s_diz = np.where((np.abs(x) > .015) & (y < cat), np.minimum(y - (diz - .062 * o), (etek_s + .030 * o) - y), -1)
q, fq, Wq, nq = K.kes(T.v, T.f, np.maximum(s_kol, s_diz), T.W, T.n); ekle("ten", q + nrm(nq) * .0006, fq, np.tile(TEN, (len(q), 1)), Wq); HED["ten"] = 2600

ag = {}
for p in T.parca:
    if not np.isfinite(p["v"]).all(): print("SONLU DEĞİL", p["ad"])
    ag[p["ad"]] = ag.get(p["ad"], 0) + len(p["f"])
print("set_uchiha üçgen", sum(ag.values()), sorted(ag.items(), key=lambda q: -q[1])); T.sade(HED)
os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); T.yaz("set_uchiha_" + g, "ozgun"); print("BITTI set_uchiha", g)
