"""set_oinin: Oinin Shōzoku (Kirigakure av ninjası), EN BAŞTAN (2026-12-27). Kaynak: oyundaki eski elle model (set_el_d.gd _oinin, eski görüntü
_tmp/kiyafet_bl/gor/oinin_eski_m.jpg) + animede Haku'nun av ninjası kıyafeti (refs/anime/haku.jpg): kısa kollu kimono üst, geniş krem yaka önde eteğe dek,
geniş krem kol ağzı, iki kalın tur kuşak + yanda düğüm ve sarkan uçlar, kol boyunca çizgili (örgü) kolluk, baldırı açıkta bırakan geniş pileli hakama.
Renkler oyunun verisinden (koyu zeytin kimono 4d4f45, krem yaka, kahve kuşak / kolluk, haki hakama); ayakkabıyı (zori) ayak_bak takar.
Kimono parça adı "palto" → kalçadan aşağı kumaş zinciri; yaka "eri" kumaşı izler; kuşak uçları "uc" → her biri kendi zinciri. Eski ağdan köşe alınmaz.
python y_oinin.py <m|f>  → _tmp/kiyafet_bl/ozgun/set_oinin_<g>.bin   sonra oz_bitir.py + ayak_bak.py"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, kit as K, yeni as Y, takim as TK
from kit import ss, nrm
from atolye import At
from scipy.ndimage import gaussian_filter1d as g1, median_filter
from scipy.spatial import cKDTree
g = sys.argv[1] if len(sys.argv) > 1 else "m"; T = Y.Terzi("oinin", g); o = T.o; j = T.j; er = g == "m"; AD = T.P.ad; bi = AD.index
UP, ON = np.array([0, 1.0, 0]), np.array([0, 0, 1.0])
ZEY = np.array([.315, .325, .280]); KREM = np.array([.830, .770, .580]); KAH = np.array([.330, .280, .200]); HAKI = np.array([.420, .370, .260]); KOYU = np.array([.170, .170, .160])
boya = lambda v, f, c, cu=.9, le=.03, ol=.16, yum=8, e0=.0016: TK.boya(v, f, c, cukur=cu, leke=le, olcek=ol, yum=yum, e0=e0)[:, :3]
kalca = j["Hips"][1]; uc = j["UpperChest"][1]; ny = j["Neck"][1]; zn = j["Neck"][2]; diz = j["LeftLowerLeg"][1]; ay = j["LeftFoot"][1]
cz = (j["Hips"][2] + zn) / 2
HED = {}
et_k = kalca - .150 * o                                                                                # kimono eteği: uyluğun üst üçte biri
et_h = diz - .150 * o                                                                                  # hakama paçası: dizin altı, baldır açıkta
BIL = .80                                                                                              # kimono kolu: dirseğin üstünde biter
y_cr = uc - .070 * o                                                                                   # yaka V'sinin kesiştiği yer (göğüs altı)
y_ob = kalca + .045 * o                                                                                # kuşağın ortası


def tek(ad, v, f, c, W=None, n=None): return T.ekle(ad, v, f, c, W, n)
def kopya(vv, kv, kW): return Y.agirlik_kop(T, vv, kv, kW)
def tek_kemik(n, ad): W = np.zeros((n, T.W.shape[1])); W[:, bi(ad)] = 1; return W
def kol_tt(p): return np.where(p[:, 0] > 0, T.kol_t(p, "Left")[0], T.kol_t(p, "Right")[0])
def kol_tmax(p): return np.maximum(T.kol_t(p, "Left")[0] * (p[:, 0] > 0), T.kol_t(p, "Right")[0] * (p[:, 0] < 0))
def kolW_al(p): _, fi, w = T.Y.isaretli(p, 8); return T.Y.al(T.kolW, fi, w)
def firca(Yz, P, w, kal=.0004):
    q, fi, w_, _ = Yz.yakin(P); N = nrm(Yz.al(Yz.n, fi, w_)); Tg = nrm(np.gradient(q, axis=0)); Bn = nrm(np.cross(N, Tg)); prof = np.stack([np.stack([np.full_like(w, -.0004), -w], 1), np.stack([np.full_like(w, kal), -w], 1), np.stack([np.full_like(w, kal), w], 1), np.stack([np.full_like(w, -.0004), w], 1)], 1)
    return Y.supur(q + N * .0003, N, Bn, prof)[:2]
def kenar_yolu(Yz, P, en, kapali=False):
    """kenar eğrisini yüzey üstünde kumaşın olduğu yana en/2 kaydırır (bant ortası)"""
    q, fi, w, _ = Yz.yakin(P); N = nrm(Yz.al(Yz.n, fi, w)); Tg = nrm(np.roll(q, -1, 0) - np.roll(q, 1, 0)) if kapali else nrm(np.gradient(q, axis=0)); Bn = nrm(np.cross(N, Tg))
    d1 = np.linalg.norm(Yz.yakin(q + Bn * .006)[0] - (q + Bn * .006), axis=1); d2 = np.linalg.norm(Yz.yakin(q - Bn * .006)[0] - (q - Bn * .006), axis=1)
    s = np.sign(g1(np.where(d1 < d2, 1.0, -1.0), 4, mode="wrap" if kapali else "nearest")); s[s == 0] = 1
    return Yz.yakin(q + Bn * (s * en / 2)[:, None])[0]


# ================================================================ 1) krem içlik (yalnız yakanın V'sinde görünür)
def alan_ic(p): d, fi, w = T.Y.isaretli(p, 8); return d - .0035 * o
v, f = K.sdf_ag(alan_ic, [-.45, kalca - .06, -.24], [.45, ny + .06 * o, .24], h=.0085, yum=1.3, duz=5)
v, f = K.kes(v, f, (ny + .004 * o - v[:, 1]) - .35 * np.maximum(v[:, 2] - zn, 0)); v, f = K.kes(v, f, v[:, 1] - (kalca - .020 * o))
kw = kolW_al(v); v, f = K.kes(v, f, np.where(kw > .35, (.45 - kol_tmax(v)) * .2, .05)); v, f = K.en_buyuk(v, f); v = K.kenar_duz(v, f, sig=.008)
Wi = K.agirlik(v, f, T.Y, T.W, 10); iv, iW = v.copy(), Wi
V2, F2, src, ast = K.kenarla(v, f, .0026, .010, adim=3); tek("ic", V2, F2, np.where((ast > .6)[:, None], KREM * .62, boya(v, f, np.array([.700, .660, .540]), .7, .02, yum=10)[src]), Wi[src]); HED["ic"] = 1400

# ================================================================ 2) koyu dar iç pantolon (hakamanın altında; koşuda paça arasından görünür)
kb = T.govde_boru(j["LeftUpperLeg"][1] - .01, kalca + .06 * o, lambda y, A: .0080 * o, sark=.06)
def alan_p(p): d, fi, w = T.Y.isaretli(p, 8); return Y.smin(d - .0034 * o, T.boru_uzak(p, kb), .008)
v, f = K.sdf_ag(alan_p, [-.30, diz - .08, -.22], [.30, kalca + .09 * o, .22], h=.0090, yum=1.3, duz=5); v, f = K.kes(v, f, kalca + .050 * o - v[:, 1]); v, f = K.kes(v, f, v[:, 1] - (diz - .040 * o)); v, f = K.en_buyuk(v, f); v = K.kenar_duz(v, f)
Wp = K.agirlik(v, f, T.Y, T.W, 16); Wh = np.zeros_like(Wp); Wh[:, bi("Hips")] = 1; kb_ = ss(kalca - .035 * o, kalca + .025 * o, v[:, 1])[:, None]; Wp = Wp * (1 - kb_) + Wh * kb_
V2, F2, src, ast = K.kenarla(v, f, .0026, .008, adim=3); tek("pant", V2, F2, boya(v, f, KOYU, .8, .025, yum=12)[src], Wp[src]); HED["pant"] = 1600

# ================================================================ 3) HAKAMA: iki geniş paça (her bacak kendi tüpü, iç yüzü düz), kalçada dar, paçaya doğru açılır, 12 bıçak pli
Yb = K.Yuzey(T.v, T.f[(T.kolW < .30)[T.f].all(1)])                                                     # kol / el hakamaya karışmasın
y_ust = kalca + .065 * o; yh0 = kalca + .02 * o
def hak_eks(y, sd):
    hx, kx = j[sd + "UpperLeg"][0], j[sd + "LowerLeg"][0]; hz, kz = j[sd + "UpperLeg"][2], j[sd + "LowerLeg"][2]; s = ss(kalca, diz, y); return hx + (kx - hx) * s, hz + (kz - hz) * s
def hak_t(y): return np.clip((yh0 - y) / (yh0 - et_h), 0, 1)
zh = lambda y: np.interp(y, [et_h, diz, kalca], [j["LeftLowerLeg"][2], j["LeftLowerLeg"][2], j["Hips"][2]])
def etek(p):
    """hakamanın bütün hacmi (iki yarı birlikte): kalçada bedene oturan, aşağı açılan tek geniş elips"""
    d, fi, w = Yb.isaretli(p, 8); y = p[:, 1]; t = hak_t(y)
    gov = d - (.0070 + .0100 * ss(kalca, kalca - .10 * o, y)) * o
    u = ss(yh0, kalca - .10 * o, y); rx = (.118 + .034 * u + .072 * t ** 1.1) * o; rz = (.094 + .026 * u + .052 * t ** 1.1) * o   # etek gibi tek geniş elipsin yarısı
    el = (np.sqrt((p[:, 0] / rx) ** 2 + ((p[:, 2] - zh(y)) / rz) ** 2) - 1) * np.minimum(rx, rz); return Y.smin(gov, el, .022)
HV, HF, HW = [], [], []
for sd, y_ in Y.YON.items():
    def alan_h(p): return np.maximum(etek(p), .0025 * o - p[:, 0] * y_)                          # her paça etek hacminin kendi yarısı (iç yüzü ortada)
    lo, hi = ([-.02, et_h - .03, -.26], [.34, y_ust + .03, .30]) if y_ > 0 else ([-.34, et_h - .03, -.26], [.02, y_ust + .03, .30])
    v, f = K.sdf_ag(alan_h, lo, hi, h=.0062, yum=1.3, duz=4); v, f = K.kes(v, f, y_ust - v[:, 1]); v, f = K.kes(v, f, v[:, 1] - et_h); v, f = K.en_buyuk(v, f); v = K.kenar_duz(v, f, sig=.007)
    n = K.normaller(v, f); y = v[:, 1]; t = hak_t(y); ex, ez = hak_eks(y, sd); rx, rz = v[:, 0], v[:, 2] - zh(y); A = np.arctan2(rx * y_, rz)
    saw = np.mod(A * 24 / (2 * np.pi) + .5, 1.0); tri = np.abs(saw - .5) * 4 - 1                     # bıçak pli: zikzak kesit
    dis = ss(.006 * o, .018 * o, v[:, 0] * y_); amp = (.0018 + .0120 * t ** 1.1) * o * dis
    rad = nrm(np.c_[rx, 0 * rx, rz]); v = v + rad * (amp * tri)[:, None]
    v = v + n * (.0012 * o * np.sin(y * 55 + A * 3) * t * dis)[:, None]                               # hafif dalga
    ic_y = 1 - ss(.003 * o, .010 * o, v[:, 0] * y_); tz = np.abs(np.mod(v[:, 2] / (.046 * o) + .25, 1.0) - .5) * 2   # iç yüz (öbür paçaya bakan): kendi yanına doğru kıvrım, öbürüne girmez
    u_ = ss(yh0, kalca - .10 * o, y); rz_ = (.094 + .026 * u_ + .052 * t ** 1.1) * o; kenar_ = 1 - ss(.55, .85, np.abs(v[:, 2] - zh(y)) / rz_)   # ön / arka kenarda yarılar birbirine değer
    ic_y = ic_y * kenar_; v[:, 0] += y_ * ic_y * (.0090 * o * (.3 + .7 * t)) * tz
    W = np.zeros((len(v), T.W.shape[1])); wl = ss(kalca + .02 * o, kalca - .12 * o, y); wk = (.25 + .20 * (v[:, 2] < ez)) * ss(diz + .03 * o, et_h, y)
    W[:, bi("Hips")] = 1 - wl; W[:, bi(sd + "UpperLeg")] = wl * (1 - wk); W[:, bi(sd + "LowerLeg")] = wl * wk
    # kimononun altında kalan kısım kimonoyla AYNI ağırlıkla oynar (orta dikişte tek bacağa bağlı yarı pozda kimonoyu deliyordu)
    tt = np.clip((kalca - y) / max(.05, kalca - et_k), 0, 1); wlk = np.minimum(tt * 1.6, 1) * (.62 + .35 * ss(.045, .115, np.abs(v[:, 0]))); sgk = ss(-.075, .075, v[:, 0])
    Wk_ = np.zeros_like(W); Wk_[:, bi("Hips")] = 1 - wlk; Wk_[:, bi("LeftUpperLeg")] = wlk * sgk; Wk_[:, bi("RightUpperLeg")] = wlk * (1 - sgk)
    bk = ss(et_k - .09 * o, et_k + .01 * o, y)[:, None]; W = W * (1 - bk) + Wk_ * bk
    cc = boya(v, f, HAKI, .8, .025, yum=10) * ((1 + .075 * np.sign(saw - .5) * dis) * (1 - .24 * ic_y * (1 - .5 * tz)))[:, None]
    V2, F2, src, ast = K.kenarla(v, f, .0030, .010, adim=3); tek("hakama", V2, F2, np.where((ast > .6)[:, None], HAKI * .55, cc[src]), W[src]); HV.append(v); HF.append(f); HW.append(W)
    print("hakama", sd, "köşe", len(v), "döngü", sorted([len(l) for l in K.donguler(f)])[::-1][:4])
HED["hakama"] = 5000
hv = np.concatenate(HV); hf = np.concatenate([HF[0], HF[1] + len(HV[0])]); hW = np.concatenate(HW); Yh = K.Yuzey(hv, hf)

# ================================================================ 4) KOLLUK: omuzdan bileğe kahve örgü, çizgiler kol boyunca (Haku ref); bilekte kıvrık ağız
Ykd = K.Yuzey(T.v, T.f[(T.kolW > .45)[T.f].all(1)])
NRB = 18; NA_K = 72
for sd, y_ in Y.YON.items():
    a, b, c = j[sd + "UpperArm"], j[sd + "LowerArm"], j[sd + "Hand"]
    TS = np.linspace(.36, 1.94, 64); ME = []
    for t in TS:
        mer, e = (a + (b - a) * t, nrm((b - a)[None])[0]) if t <= 1 else (b + (c - b) * (t - 1), nrm((c - b)[None])[0])
        q = T.v - mer; ax_ = q @ e; r_ = np.linalg.norm(q - np.outer(ax_, e), axis=1); m = (np.abs(ax_) < .007) & (r_ < .09) & (T.v[:, 0] * y_ > .08) & (T.kolW > .45)
        ME.append(T.v[m].mean(0) if m.sum() > 8 else mer)
    ME = g1(median_filter(np.array(ME), size=(5, 1), mode="nearest"), 1.5, axis=0, mode="nearest"); EE = nrm(np.gradient(ME, axis=0))
    A = np.arange(NA_K) * 2 * np.pi / NA_K; R = np.zeros((len(TS), NA_K)); D = np.zeros((len(TS), NA_K, 3))
    for i, (mer, e) in enumerate(zip(ME, EE)):
        a0 = nrm(np.cross(e, [0, 0, 1.0])[None])[0]; b0 = np.cross(e, a0); d = np.cos(A)[:, None] * a0 + np.sin(A)[:, None] * b0; D[i] = d
        t_ = Ykd.isin(np.tile(mer, (NA_K, 1)), d, .09)[0]; ok = np.isfinite(t_)
        r = np.interp(np.arange(NA_K), np.flatnonzero(ok), t_[ok], period=NA_K) if ok.sum() > 6 else np.full(NA_K, .04); md = np.median(r); R[i] = np.clip(r, .80 * md, 1.15 * md)
    R = g1(g1(R, 1.5, axis=1, mode="wrap"), 1.2, axis=0, mode="nearest"); R = np.maximum(R, g1(R, 3, axis=1, mode="wrap"))
    rib = np.cos(A * NRB / 2) ** 2; tw = TS[:, None]
    R = R + (.0042 + .0010 * ss(1.78, 1.94, tw)) * o + .0011 * o * rib[None, :] + .0010 * o * ss(1.70, 1.92, tw) * np.sin(tw * 70 + A[None, :] * 2) * .5
    V = (ME[:, None, :] + D * R[..., None]).reshape(-1, 3); n_, m_ = len(TS), NA_K; I_, J_ = np.meshgrid(np.arange(n_ - 1), np.arange(m_), indexing="ij")
    a_ = (I_ * m_ + J_).ravel(); b_ = (I_ * m_ + (J_ + 1) % m_).ravel(); c_ = ((I_ + 1) * m_ + (J_ + 1) % m_).ravel(); d_ = ((I_ + 1) * m_ + J_).ravel()
    F = np.concatenate([np.stack([a_, c_, b_], 1), np.stack([a_, d_, c_], 1)])
    if np.einsum("ij,ij->i", K.normaller(V, F)[: m_ * 4], (V - np.repeat(ME, m_, 0))[: m_ * 4]).mean() < 0: F = F[:, ::-1]
    W = K.agirlik(V, F, T.Y, T.W, 10); cc = (KAH * (.86 + .16 * np.tile(rib, n_))[:, None]) * boya(V, F, np.ones(3), .6, .02, yum=6)
    V2, F2, src, ast = K.kenarla(V, F, .0022, .008, adim=3); tek("kolluk", V2, F2, np.where((ast > .6)[:, None], KAH * .55, cc[src]), W[src])
    P = V.reshape(n_, m_, 3)[-1]; N = nrm(P - ME[-1]); vv, ff, _ = Y.supur(P, N, np.tile(-EE[-1], (m_, 1)), Y.yuvar(.0046, .011 * o, .0020) - [.0016, .0016], True)
    tek("kolluk_agiz", vv, ff, KAH * 1.08, kopya(vv, V, W))
HED["kolluk"] = 4000; HED["kolluk_agiz"] = 500

# ================================================================ 5) KİMONO ÜST: uyluğa inen, belden aşağı hafif açılan (hakamanın dışında), kısa geniş kollar; sol kanat sağın üstüne
B = T.govde_boru(et_k - .04, ny - .02 * o, lambda y, A: (.014 + .003 * ss(ny - .10 * o, uc, y) + .034 * ss(kalca + .04 * o, et_k, y) ** 1.2 * (.85 + .15 * np.cos(A) ** 2)) * o, sark=.05)
def kol_eks(p, sd):
    a, b, c = j[sd + "UpperArm"], j[sd + "LowerArm"], j[sd + "Hand"]; O = []
    for u, w in ((a, b), (b, c)): d = w - u; t = ((p - u) @ d) / (d @ d); O.append((t, p - u - np.clip(t, 0, 1)[:, None] * d))
    m = np.linalg.norm(O[0][1], axis=1) <= np.linalg.norm(O[1][1], axis=1)
    return np.where(m, np.minimum(O[0][0], 1), 1 + np.maximum(O[1][0], 0)), np.where(m[:, None], O[0][1], O[1][1])
def kol_r(t, r):
    da = np.linalg.norm(r, axis=1); alt = np.clip(-r[:, 1] / np.maximum(da, 1e-6), 0, 1)
    return (.046 + .026 * ss(.10, BIL, t) + .010 * ss(.30, BIL, t) * alt ** 2) * o                  # ağza doğru açılan geniş kol, alt yanı biraz sarkık
def terimler(p):
    d, fi, w = T.Y.isaretli(p, 8); kw = T.Y.al(T.kolW, fi, w); kab = d - .013 * o
    kab = np.where((kw > .5) & (kol_tmax(p) > BIL + .03), np.maximum(kab, .02), kab)
    govde = Y.smin(kab, T.boru_uzak(p, B), .014); kol = np.full(len(p), 9.0)
    for sd, y_ in Y.YON.items():
        t, r = kol_eks(p, sd); da = np.linalg.norm(r, axis=1); k_ = np.where((p[:, 0] * y_ > .04) & (t > .05), da - kol_r(t, r), 9.0); k_ = np.where(t > BIL + .05, np.maximum(k_, .02), k_); kol = np.minimum(kol, k_)
    return govde, kol
def alan(p):
    gv, kl = terimler(p); a = Y.smin(gv, kl, .024)
    return np.minimum(a, np.where(p[:, 1] < kalca + .03 * o, etek(p) - .017 * o, 9.0))                  # hakamanın (şekil formülü) dışında kal: ağdan işaret orta dikişte şaşıyordu
v, f = K.sdf_ag(alan, [-.70, et_k - .06, -.36], [.70, ny + .06 * o, .38], h=.0088, yum=1.5, duz=6)
yk = ny - .004 * o; v, f = K.kes(v, f, (yk - v[:, 1]) - .40 * (v[:, 2] - zn))                         # boyun ağzı (arkada yüksek)
v, f = K.kes(v, f, v[:, 1] - et_k + .008 * o * np.maximum(-np.cos(np.arctan2(v[:, 0], v[:, 2] - cz)), 0) ** 1.5)
for sd, y_ in Y.YON.items():
    t, d = T.kol_t(v, sd); gv, kl = terimler(v); v, f = K.kes(v, f, np.where((v[:, 0] * y_ > .1) & (d < .30) & (kl < gv + .004), (BIL - t) * .2, .05))
v, f = K.en_buyuk(v, f); vk_, fk_ = v.copy(), f.copy()                                                  # V kesilmeden önce: yaka bandı bu kapalı yüzeye oturur
xn = .042 * o
def x_e(y):
    """üst (sol) kanadın kenarı: sol boyundan V kesişiminden geçip kuşakta sağa, oradan dik eteğe"""
    yy = np.maximum(y, y_ob + .02 * o); return xn * (yy - y_cr) / (yk - y_cr) - .006 * o * ss(y_ob + .02 * o, et_k, y)
xV = lambda y: xn * np.maximum(y - y_cr, 0) / (yk - y_cr)
v, f = K.kes(v, f, np.where(v[:, 2] > zn - .03, np.maximum(np.abs(v[:, 0]) - xV(v[:, 1]), y_cr - v[:, 1]), 1.0)); v, f = K.en_buyuk(v, f)
def kat(v, f):
    """kimono kumaş kıvrımları (kesik ve kapalı yüzeye aynı)"""
    n = K.normaller(v, f); x, y, z = v.T; an = np.arctan2(x, z - cz); gv, kl = terimler(v); kolda = ss(-.004, .006, gv - kl)
    alt_k = -.0030 * o * (z > cz) * (y < y_cr + .01 * o) * ss(0, .004 * o, x_e(y) - x) * ss(.032 * o, .010 * o, x_e(y) - x)   # sağ (alt) kanat üst kanadın kenarında biraz içeride
    etek_k = .0040 * o * ss(kalca + .03 * o, et_k, y) * (np.sin(an * 7 + 1.2 * np.sin(an * 3)) * .7 + np.sin(an * 12 + .7) * .3) * (1 - kolda)
    kt = np.where(x > 0, T.kol_t(v, "Left")[0], T.kol_t(v, "Right")[0]); ka = np.arctan2(z, np.abs(x) - .3)
    kol_k = (.0026 * o * ss(.3, .8, kt) * np.sin(ka * 5 + kt * 4) + .0014 * o * np.sin(ka * 3 + 1.1)) * kolda
    bel_k = .0016 * o * np.exp(-((y - y_ob) / (.05 * o)) ** 2) * np.sin(an * 16 + y * 40) * (1 - kolda)   # kuşağın altında toplanan kumaş
    return K.duzle(v + n * (alt_k + etek_k + kol_k + bel_k)[:, None], f, 2), kolda
v = K.kenar_duz(v, f, sig=.008); v, kolda = kat(v, f)
W0 = K.agirlik(v, f, T.Y, T.W, 30); y = v[:, 1]
tt = np.clip((kalca - y) / max(.05, kalca - et_k), 0, 1); wl = np.minimum(tt * 1.6, 1) * (.62 + .35 * ss(.045, .115, np.abs(v[:, 0]))); sg = ss(-.075, .075, v[:, 0]); H = np.zeros_like(W0); H[:, bi("Hips")] = 1 - wl; H[:, bi("LeftUpperLeg")] = wl * sg; H[:, bi("RightUpperLeg")] = wl * (1 - sg)
km = (ss(kalca + .02 * o, kalca - .10 * o, y) * (1 - kolda))[:, None]; W0 = W0 * (1 - km) + H * km
for sd, y_ in Y.YON.items():
    t, d = T.kol_t(v, sd); b_ = kolda * ss(.25, .55, t) * (v[:, 0] * y_ > .04); m = b_ > 1e-3
    if not m.any(): continue
    Hk = np.zeros((m.sum(), W0.shape[1])); Hk[:, bi(sd + "UpperArm")] = 1; W0[m] = W0[m] * (1 - b_[m, None]) + Hk * b_[m, None]
kv, kW, kf = v.copy(), W0, f; Yc = K.Yuzey(v, f)
V2, F2, src, ast = K.kenarla(v, f, .0046, .030); c = boya(v, f, ZEY, .8, .03, yum=12)[src]; c = np.where((ast > .6)[:, None], ZEY * .62, c); tek("palto", V2, F2, c, W0[src]); HED["palto"] = 7500
print("kimono köşe", len(v), "kenar döngüleri", sorted([len(l) for l in K.donguler(f)])[::-1][:6])
vk_ = K.kenar_duz(vk_, fk_, sig=.008); vk_, _ = kat(vk_, fk_); Yck = K.Yuzey(vk_, fk_)

def ortulu_sil():
    """kimononun her zaman örttüğü içlik silinir (V'de görünen kalır)"""
    sil = 0
    for p in T.parca:
        if p["ad"] != "ic": continue
        vp = p["v"]; m0 = (vp[:, 1] < ny - .02 * o) & (kolW_al(vp) < .30); ort = np.zeros(len(vp), bool); I = np.flatnonzero(m0)
        if len(I):
            d = vp[I] - np.c_[np.zeros(len(I)), vp[I, 1], np.full(len(I), cz)]; d[:, 1] = 0; r = np.linalg.norm(d, axis=1); d = d / np.maximum(r, 1e-6)[:, None]
            ort[I] = np.isfinite(Yc.isin(vp[I] + d * .002, d, .14)[0])
            if (~ort).any() and ort.any(): dd = cKDTree(vp[~ort]).query(vp[ort])[0]; io = np.flatnonzero(ort); ort[io[dd < .060 * o]] = False
        m = ~ort[p["f"]].all(1); sil += int((~m).sum()); k = np.unique(p["f"][m]); yy = np.full(len(vp), -1); yy[k] = np.arange(len(k))
        for q in ("v", "n", "c", "W"):
            if p.get(q) is not None and len(p[q]) == len(vp): p[q] = p[q][k]
        p["f"] = yy[p["f"][m]]
    T.parca[:] = [p for p in T.parca if len(p["f"])]; print("kimononun örttüğü içlik silindi", sil)
ortulu_sil()

# ---- geniş krem yaka (eri): üst kanadın kenarı eteğten V'ye, sol boyundan ense çevresinden sağ boyuna; sağ kanadın kenarı V'de altta kalır
EN = .034 * o
L = K.donguler(f); Ln = max(L, key=lambda l: v[l][:, 1].mean()); P = v[Ln]
on_ = P[:, 2] > zn - .03; uc_i = int(np.flatnonzero(on_)[np.argmin(P[on_, 1])]); P = np.roll(P, -uc_i, 0)
if P[3, 0] < 0: P = np.r_[P[:1], P[1:][::-1]]
Pr = Y.yeniden(P, 240, True); Pq = kenar_yolu(Yc, Y.yumusat(Pr, 1.0, True), EN - .006 * o, True)   # bant V kesiğinin 3 mm içine taşar: pürüzlü kesik kenarı görünmez               # V ucundan başlayan ilmek: önce sol kenar, ense, sağ kenar
arka = np.flatnonzero(Pr[:, 2] < zn - .02); k_bas = int(arka.max()) + 1 if len(arka) else len(Pr) // 2
parca_sol = Pq[8:k_bas + 6]                                                                          # V ucundan sol kenar boyunca, enseden sağ boyuna (üstte)
slb = xn / (yk - y_cr); h_alt = EN * np.sqrt(1 + slb ** 2) / (2 * slb) * .80; yb_ = np.linspace(yk + .004 * o, y_cr - h_alt, 80)   # üst bandın tam altına girdiği derinlik                       # sağ kanadın kenarı: tasarım çizgisinden, V'yi geçip üst bandın altına girer
EB = EN / 2 - .003 * o; Ob = np.c_[-slb * (yb_ - y_cr) - EB / np.sqrt(1 + slb ** 2), yb_ - EB * slb / np.sqrt(1 + slb ** 2), np.full(len(yb_), .6)]
t_ = Yck.isin(Ob, np.tile(-ON, (len(yb_), 1)), .9)[0]; ok = np.isfinite(t_); parca_sag = np.r_[Pq[k_bas - 4:k_bas + 2], Ob[ok] - ON * t_[ok][:, None]]
yy = np.linspace(et_k + .010 * o, y_cr + .018 * o, 70); sl = xn / (yk - y_cr)
EA = EN / 2 - .003 * o; px = x_e(yy) + EA * np.where(yy > y_ob + .02 * o, 1 / np.sqrt(1 + sl ** 2), 1.0); py = yy - EA * np.where(yy > y_ob + .02 * o, sl / np.sqrt(1 + sl ** 2), 0)
O = np.c_[px, py, np.full(len(yy), .6)]; t_ = Yck.isin(O, np.tile(-ON, (len(yy), 1)), .9)[0]; ok = np.isfinite(t_); Pe = O[ok] - ON * t_[ok][:, None]
YA = np.r_[Pe, parca_sol]; vv, ff, _ = Y.serit(Yck, YA, EN, .0036, yuk=.0024, yum=2.5, adim=.006); tek("eri", vv, ff, boya(vv, ff, KREM, .6, .015, yum=4), kopya(vv, kv, kW))
vv, ff, _ = Y.serit(Yck, parca_sag, EN, .0024, yuk=.0002, yum=2.5, adim=.006); tek("eri", vv, ff, boya(vv, ff, KREM * .96, .6, .015, yum=4), kopya(vv, kv, kW)); HED["eri"] = 2400
# ---- kol ağzı: geniş krem bant (dışta); etek ucu: ince koyu biye
for l in L:
    Q = v[l]
    if np.abs(Q[:, 0]).mean() > .12 and Q[:, 1].mean() > kalca + .05:
        Q = Y.yumusat(Y.yeniden(Q, 96, True), 1.2, True); C = kenar_yolu(Yc, Q, .030 * o, True); vv, ff, _ = Y.serit(Yc, C, .030 * o, .0032, kapali=True, yuk=.0010, yum=1.5, adim=.005)
        tek("kolevi", vv, ff, boya(vv, ff, KREM, .6, .015, yum=4), kopya(vv, kv, kW))
    elif Q[:, 1].mean() < kalca - .05 * o:
        Q = Y.yumusat(Y.yeniden(Q, 160, True), 1.2, True); C = kenar_yolu(Yc, Q, .010 * o, True); vv, ff, _ = Y.serit(Yc, C, .010 * o, .0022, kapali=True, yuk=.0008, yum=1.5, adim=.006)
        tek("biye", vv, ff, ZEY * .55, kopya(vv, kv, kW))
HED["kolevi"] = 1200; HED["biye"] = 700
# ---- arkada orta dikiş (enseden eteğe)
yy = np.linspace(et_k + .012 * o, ny - .070 * o, 140); O = np.c_[np.zeros(len(yy)), yy, np.full(len(yy), -.6)]; t_ = Yc.isin(O, np.tile(ON, (len(yy), 1)), .9)[0]; ok = np.isfinite(t_)
P = Y.yumusat(O[ok] + ON * t_[ok][:, None], 2.0); w = .0010 * o * np.minimum(1, np.minimum(np.arange(len(P)), np.arange(len(P))[::-1]) / 6 + .2)
vv, ff = firca(Yc, P, w, .0005); tek("dikis", vv, ff, ZEY * .58, kopya(vv, kv, kW)); HED["dikis"] = 500

# ================================================================ 6) KUŞAK: iki kalın tur (alttaki geniş, üstteki biraz kaymış), sağ yanda düğüm, iki sarkan uç
zc = float(np.median(T.v[(np.abs(T.v[:, 1] - y_ob) < .01) & (T.kolW < .1)][:, 2])); KV, KF = [], []
for y0, en, kal, yuk, c0 in ((y_ob - .018 * o, .046 * o, .0085, .0016, KAH), (y_ob + .022 * o, .040 * o, .0095, .0062, KAH * 1.07)):
    vv, ff, _, _, _ = Y.halka(T, Yc, np.array([0, y0, zc]), UP, en, kal, yuk=yuk, na=128, yum=2.0, ic=.003)
    nk_ = K.normaller(vv, ff); hk = vv[:, 1] - y0; ak = np.arctan2(vv[:, 0], vv[:, 2] - zc)
    vv = vv + nk_ * (.0014 * o * np.sin(hk / (.014 * o) * 2 * np.pi + 1.6 * np.sin(ak * 2 + y0 * 50)) * ss(en * .5, en * .25, np.abs(hk)) + .0016 * o * np.sin(ak * 5 + y0 * 90) * ss(en * .5, 0, np.abs(hk)))[:, None]
    Wk = np.zeros((len(vv), T.W.shape[1])); Wk[:, bi("Hips")] = .75; Wk[:, bi("Spine")] = .25; tek("kemer", vv, ff, boya(vv, ff, c0, .9, .03, yum=5), Wk); KV.append(vv); KF.append(ff)
Yk = K.Yuzey(np.concatenate(KV), np.concatenate([KF[0], KF[1] + len(KV[0])]))
A_d = np.radians(-40); dk = np.array([np.sin(A_d), 0, np.cos(A_d)])                                   # düğüm: sağ yanın önü
q, nq = At.at(Yk, np.array([[0, y_ob, zc]]), dk, .6); Zt = nrm((nq[0] * [1, 0, 1])[None])[0]; Xt = nrm(np.cross(UP, Zt)[None])[0]; Yt_ = np.cross(Zt, Xt)
dg = q[0] + Zt * .012 * o
vv, ff = Y.kutu(dg, Xt, Yt_, Zt, .020 * o, .017 * o, .010 * o, .006 * o); tek("kemer", vv, ff, boya(vv, ff, KAH * 1.10, .8, .02, yum=3), tek_kemik(len(vv), "Hips"))
for s_, an_ in ((1, .45), (-1, -.40)):                                                                  # düğümün iki kanadı
    m = dg + Xt * s_ * .020 * o + Yt_ * .004 * o; vv, ff = Y.kutu(m, nrm(Xt * np.cos(an_) + Yt_ * np.sin(an_)), nrm(-Xt * np.sin(an_) + Yt_ * np.cos(an_)), Zt, .018 * o, .013 * o, .0075 * o, .005 * o)
    tek("kemer", vv, ff, boya(vv, ff, KAH * 1.02, .8, .02, yum=3), tek_kemik(len(vv), "Hips"))
HED["kemer"] = 3400
Ydis = K.Yuzey(np.r_[kv, hv], np.r_[kf, hf + len(kv)])
for k_, (dx, boy, en, c0, ya) in enumerate(((-.012, diz + .030 * o, .050 * o, KAH, -1), (.014, et_k - .060 * o, .042 * o, KAH * .90, 1))):
    yy = np.linspace(y_ob - .012 * o, boy, 64); s = (yy - yy[0]) / (yy[-1] - yy[0]); S0 = dg + Xt * dx * o
    O = S0 + Xt * (ya * .014 * o * s)[:, None] + Zt * .30; O[:, 1] = yy
    t_ = Ydis.isin(O, np.tile(-Zt, (64, 1)), .6)[0]; ok = np.isfinite(t_); P = O[ok] - Zt * t_[ok][:, None]; s = s[ok]
    P = P + Zt * (.0060 + .0035 * k_ + .012 * o * s ** 1.5)[:, None]; P[:3] = P[:3] * .5 + (S0 + Zt * .004)[None] * .5; P = Y.yumusat(P, 2.5)   # düğümden çıkar, dışa açılır; ikinci uç üstte
    nP = len(P); Tg = nrm(np.gradient(P, axis=0)); Nn = nrm(np.tile(Zt, (nP, 1)) - Tg * (Tg @ Zt)[:, None]); Bn = nrm(np.cross(Nn, Tg))
    tw = .22 * np.sin(s * 5 + k_ * 2) * ss(0, .25, s); Bn2 = nrm(Bn * np.cos(tw)[:, None] + Nn * np.sin(tw)[:, None]); Nn = nrm(np.cross(Tg, Bn2)); Bn = Bn2
    w2 = en / 2 * (1 + .14 * s); kz = .0023
    prof = np.stack([np.stack([np.full(nP, -kz), -w2], 1), np.stack([np.full(nP, kz), -w2], 1), np.stack([np.full(nP, kz), w2], 1), np.stack([np.full(nP, -kz), w2], 1)], 1)
    vv, ff, _ = Y.supur(P, Nn, Bn, prof); cc = boya(vv, ff, c0, .8, .03, yum=4); uc_k = vv[:, 1] < P[-1, 1] + .022 * o; cc[uc_k] = cc[uc_k] * .80
    tek("uc", vv, ff, cc, tek_kemik(len(vv), "Hips"))
HED["uc"] = 900

ag = {}
for p in T.parca: ag[p["ad"]] = ag.get(p["ad"], 0) + len(p["f"])
print("üçgen", sorted(ag.items(), key=lambda q: -q[1])[:18]); T.sade(HED)
os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); T.yaz("set_oinin_" + g, "ozgun"); print("BITTI set_oinin", g)
