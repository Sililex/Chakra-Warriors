"""set_anbu_byakue: ANBU Shōzoku: Byakue, EN BAŞTAN (2026-12-27). Kaynak: oyundaki eski elle model (set_el_p.gd _byakue, eski görüntü _tmp/kiyafet_bl/gor/byakue_eski_m.jpg)
+ gear.gd tarifi; animede ANBU komutanının kırık beyaz pelerini (refs/anbu_s/Anbu_Commander.png: boynu saran kalın bol yaka).
Tasarım: kırık beyaz, dize inen, önü kapalı, belden aşağı A açılan palto; önde düğmeli pat (iki yanı dikişli), arkada orta dikiş + belden aşağı pli, yanlarda yan dikiş;
geniş, altı sarkık, önkolun ortasında biten kollar; boynu saran, omuzlara dökülen, kıvrım kıvrım bol yaka (önde çukur, arkada kapüşon gibi yüksek), ağzı kalın kıvrık;
altında boğazlı uzun kollu siyah içlik (bilekte görünür), baldır ortasında biten koyu lacivert pantolon, baldırda koyu mor sargı; ayakkabıyı (shinobi) ayak_bak takar.
Palto parça adı "palto" → kalçadan aşağı kumaş zinciri (salla.py); üstündeki pat / düğme / dikiş UZER adlarıyla kumaşı izler. Eski ağdan köşe alınmaz.
python y_anbu_byakue.py <m|f>  → _tmp/kiyafet_bl/ozgun/set_anbu_byakue_<g>.bin   sonra oz_bitir.py + ayak_bak.py"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, kit as K, yeni as Y, takim as TK
from kit import ss, nrm
from atolye import At
from scipy.ndimage import gaussian_filter1d as g1
from scipy.spatial import cKDTree
g = sys.argv[1] if len(sys.argv) > 1 else "m"; T = Y.Terzi("anbu_byakue", g); o = T.o; j = T.j; er = g == "m"; AD = T.P.ad; bi = AD.index
UP, ON = np.array([0, 1.0, 0]), np.array([0, 0, 1.0])
BEYAZ = np.array([.900, .880, .840]); SIYAH = np.array([.080, .080, .100]); PANT = np.array([.120, .120, .180]); SAR = np.array([.170, .160, .250])
boya = lambda v, f, c, cu=.9, le=.03, ol=.16, yum=8, e0=.0016: TK.boya(v, f, c, cukur=cu, leke=le, olcek=ol, yum=yum, e0=e0)[:, :3]
kalca = j["Hips"][1]; uc = j["UpperChest"][1]; ny = j["Neck"][1]; zn = j["Neck"][2]; diz = j["LeftLowerLeg"][1]; ay = j["LeftFoot"][1]
cz = (j["Hips"][2] + zn) / 2                                                                           # gövdenin ön / arka ayrımı
HED = {}
et = diz - .015 * o                                                                                    # palto eteği: diz hizası (eski görüntü)
sb = ay + .50 * (diz - ay)                                                                             # pantolonun ağzı: baldır ortası, altı sargı
BIL = 1.76                                                                                             # palto kolunun ağzı: önkolun ortasını geçer, siyah içlik bilekte görünür


def tek(ad, v, f, c, W=None, n=None): return T.ekle(ad, v, f, c, W, n)
def kopya(vv, kv, kW): return Y.agirlik_kop(T, vv, kv, kW)
def kol_tt(p): return np.where(p[:, 0] > 0, T.kol_t(p, "Left")[0], T.kol_t(p, "Right")[0])
def kol_tmax(p): return np.maximum(T.kol_t(p, "Left")[0] * (p[:, 0] > 0), T.kol_t(p, "Right")[0] * (p[:, 0] < 0))
def kolW_al(p): _, fi, w = T.Y.isaretli(p, 8); return T.Y.al(T.kolW, fi, w)
def firca(Yz, P, w, kal=.0004):
    """yüzeydeki eğri boyunca uçları incelen fırça izi (dikiş çizgisi)"""
    q, fi, w_, _ = Yz.yakin(P); N = nrm(Yz.al(Yz.n, fi, w_)); Tg = nrm(np.gradient(q, axis=0)); Bn = nrm(np.cross(N, Tg)); prof = np.stack([np.stack([np.full_like(w, -.0004), -w], 1), np.stack([np.full_like(w, kal), -w], 1), np.stack([np.full_like(w, kal), w], 1), np.stack([np.full_like(w, -.0004), w], 1)], 1)
    return Y.supur(q + N * .0003, N, Bn, prof)[:2]
def disk(c, n, r, h, na=22):
    """düğme: alt yüzü kumaşa gömülü, kenarı yuvarlak, ortası hafif çukur yassı disk"""
    n = nrm(np.atleast_2d(n))[0]; X = nrm(np.cross(UP, n)[None])[0]; Yv = np.cross(n, X); A = np.linspace(0, 2 * np.pi, na, endpoint=False)
    hal = [(r * .90, -.0008), (r, h * .45), (r * .86, h), (r * .45, h * .86)]; V = [c - n * .0010]
    for rr, hh in hal: V += list(c + n * hh + np.outer(np.cos(A) * rr, X) + np.outer(np.sin(A) * rr, Yv))
    V.append(c + n * h * .80); V = np.array(V); F = []; i = np.arange(na); i2 = (i + 1) % na
    F += list(np.stack([np.zeros(na, int), 1 + i2, 1 + i], 1))
    for k in range(len(hal) - 1): a0, a1 = 1 + k * na, 1 + (k + 1) * na; F += list(np.stack([a0 + i, a0 + i2, a1 + i2], 1)) + list(np.stack([a0 + i, a1 + i2, a1 + i], 1))
    s = 1 + (len(hal) - 1) * na; F += list(np.stack([s + i, s + i2, np.full(na, len(V) - 1)], 1)); return V, np.array(F)


# ================================================================ 1) siyah boğazlı uzun kollu içlik (bilekte ve yaka içinde görünür)
ic_alt = kalca - .030 * o
HB = ny + np.arange(-.004, .0881, .008) * o; WHd = T.W[:, bi("Head")]
def boyun_olc(yy):
    m = (np.abs(T.v[:, 1] - yy) < .006) & (T.kolW < .1) & (np.abs(T.v[:, 0]) < .12) & (np.abs(T.v[:, 2] - zn) < .14); q = T.v[m & (WHd < .45)]; r = T.v[m & (np.abs(T.v[:, 0]) < .03) & (T.v[:, 2] < zn - .02)]
    return (np.abs(q[:, 0]).max() if len(q) > 3 else np.nan), (q[:, 2].max() if len(q) > 3 else np.nan), (r[:, 2].min() if len(r) else np.nan)
NO = np.array([boyun_olc(yy) for yy in HB])
for c in range(3): ok = np.isfinite(NO[:, c]); NO[:, c] = np.interp(HB, HB[ok], NO[ok, c])
NO[:, 0] = np.maximum(NO[:, 0], np.r_[NO[1:, 0], NO[-1, 0]]); NO[:, 1] = np.maximum.accumulate(NO[:, 1]); NO[:, 2] = np.minimum(NO[:, 2], np.r_[NO[1:, 2], NO[-1, 2]])
def boyun_tup(p):
    """boyun ölçüsünden elips tüp (çene dışarıda kalır)"""
    bx, zf, zb = (np.interp(p[:, 1], HB, NO[:, c]) for c in range(3)); ex = bx + .0055 * o; ef, eb = zf + .0055 * o, zb - .0055 * o; bc, ez = (ef + eb) / 2, (ef - eb) / 2
    return np.maximum((np.sqrt((p[:, 0] / ex) ** 2 + ((p[:, 2] - bc) / ez) ** 2) - 1) * np.minimum(ex, ez), (ny - .03 * o) - p[:, 1])
def alan_ic(p):
    d, fi, w = T.Y.isaretli(p, 8); return Y.smin(d - (.0040 + .0012 * ss(1.2, 1.9, kol_tt(p))) * o + .25 * ss(ny + .010 * o, ny + .034 * o, p[:, 1]), boyun_tup(p), .007)
ylo_ic = min(ic_alt, j["LeftHand"][1], j["RightHand"][1]) - .06
v, f = K.sdf_ag(alan_ic, [-.80, ylo_ic, -.24], [.80, ny + .10 * o, .24], h=.0085, yum=1.3, duz=5)
bz_ic = ny + .056 * o; v, f = K.kes(v, f, bz_ic - v[:, 1] - .38 * np.maximum(v[:, 2] - zn, 0)); v, f = K.kes(v, f, v[:, 1] - ic_alt)
kw = kolW_al(v); v, f = K.kes(v, f, np.where(kw > .35, (2.00 - kol_tmax(v)) * .2, .05)); v, f = K.en_buyuk(v, f); v = K.kenar_duz(v, f, sig=.008)
n = K.normaller(v, f); t = kol_tt(v); ka = np.arctan2(v[:, 2], v[:, 1]); v = K.duzle(v + n * (.0010 * o * np.sin(t * 26 + ka * 2) * ss(1.70, 1.90, t))[:, None], f, 1)   # bilekte toplanan kumaş
Wi = K.agirlik(v, f, T.Y, T.W, 10); iv, iW, i_f = v.copy(), Wi, f.copy()
V2, F2, src, ast = K.kenarla(v, f, .0028, .010, adim=3); tek("ic", V2, F2, np.where((ast > .6)[:, None], SIYAH * .7, boya(v, f, SIYAH, .7, .02, yum=10)[src]), Wi[src]); HED["ic"] = 3000
for l in K.donguler(f):
    if len(l) < 16: continue
    P = v[l]
    if P[:, 1].mean() > ny:                                                                            # boğaz ağzı: ince kıvrık kenar
        P = Y.yumusat(Y.yeniden(P, 72, True), 1.5, True); N = nrm((P - P.mean(0)) * [1, .15, 1])
        vv, ff, _ = Y.supur(P, N, np.tile(-UP, (72, 1)), Y.yuvar(.0050, .010 * o, .0022) - [.0020, .0015], True); tek("ic_bogaz", vv, ff, SIYAH * 1.25, kopya(vv, iv, iW)); HED["ic_bogaz"] = 400
    elif np.abs(P[:, 0]).mean() > .15:                                                                 # bilek ağzı: dar manşet
        sd = "Left" if P[:, 0].mean() > 0 else "Right"; b, c_ = j[sd + "LowerArm"], j[sd + "Hand"]; e = nrm((c_ - b)[None])[0]
        P = Y.yumusat(Y.yeniden(P, 48, True), 1.5, True); N = nrm(P - b - np.outer((P - b) @ e, e))
        vv, ff, _ = Y.supur(P, N, np.tile(-e, (48, 1)), Y.yuvar(.0045, .016 * o, .0020) - [.0018, .0015], True); tek("ic_bilek", vv, ff, SIYAH * 1.3, kopya(vv, iv, iW)); HED["ic_bilek"] = 400

# ================================================================ 2) koyu lacivert pantolon (baldır ortasında biter) + koyu mor sargı
bel = kalca + .048 * o
kb = T.govde_boru(j["LeftUpperLeg"][1] - .01, bel + .02, lambda y, A: .0090 * o, sark=.06)
def pay_p(y):
    bol = .0100 + .0040 * ss(bel - .06, bel - .22, y) + .0050 * ss(diz + .10, diz - .04, y) + .0085 * np.exp(-((y - sb - .036 * o) / (.032 * o)) ** 2)
    k = ss(sb + .020 * o, sb - .004, y); return (bol * (1 - k) + .0040 * k) * o
def alan_p(p): d, fi, w = T.Y.isaretli(p, 8); return Y.smin(d - pay_p(p[:, 1]), T.boru_uzak(p, kb), .008)
v, f = K.sdf_ag(alan_p, [-.30, ay - .02, -.22], [.30, bel + .03, .22], h=.0092, yum=1.3, duz=5); v, f = K.kes(v, f, bel - v[:, 1]); v, f = K.kes(v, f, v[:, 1] - (sb - .004)); v, f = K.en_buyuk(v, f); v = K.kenar_duz(v, f)
n = K.normaller(v, f); x, y, z = v.T; ba = np.where(x > 0, 1, -1); lx = x - ba * np.interp(y, [ay, diz, j["LeftUpperLeg"][1]], [abs(j["LeftFoot"][0]), abs(j["LeftLowerLeg"][0]), abs(j["LeftUpperLeg"][0])]); an = np.arctan2(lx * ba, z)
h = .0030 * np.exp(-((y - sb - .032 * o) / .028) ** 2) * np.sin(y * 120 + 1.1 * np.sin(an * 2 + ba) + .7 * np.sin(an * 3 + .5))                 # sargı üstünde kabaran paça
h += .0022 * np.exp(-((y - diz - .01) / .040) ** 2) * ss(.2, -.6, np.cos(an)) * np.sin((y - diz) * 80 + an * 1.4)                                 # diz arkası
v = K.duzle(v + n * (h * o)[:, None], f, 1); Wp = K.agirlik(v, f, T.Y, T.W, 16); Wh = np.zeros_like(Wp); Wh[:, bi("Hips")] = 1; kb_ = ss(kalca - .035 * o, kalca + .025 * o, v[:, 1])[:, None]; Wp = Wp * (1 - kb_) + Wh * kb_
V2, F2, src, ast = K.kenarla(v, f, .0030, .010, adim=3); tek("pant", V2, F2, boya(v, f, PANT, .8, .025, yum=12)[src], Wp[src]); HED["pant"] = 2600
for sd in Y.YON:                                                                                       # sargı: ayak bileğinden paçaya, çapraz yatan turlar (üst tur paçayı örter)
    a, b = j[sd + "LowerLeg"], j[sd + "Foot"]; ek = nrm((b - a)[None])[0]; y0_, y1_ = ay + .040 * o, sb + .012 * o; n_ = max(6, int(round((y1_ - y0_) / (.0160 * o))))
    for i in range(n_):
        yy = y0_ + (i + .5) * (y1_ - y0_) / n_; t_ = (a[1] - yy) / (a[1] - b[1]); mer = a + (b - a) * t_; e = (.13, -.10)[i % 2]
        vv, ff, _, _, _ = Y.halka(T, T.Y, mer, -ek, .0205 * o, .0024, yuk=.0054 * o + .0005 * i, na=28, egim=(e, .04), ic=.002); tek("sargi", vv, ff, SAR * (1 - .07 * (i % 3)))

# ================================================================ 3) PALTO: dize inen, önü kapalı, belden aşağı A açılan; geniş, altı sarkık kollar
B = T.govde_boru(et - .04, ny - .02 * o, lambda y, A: (.016 + .004 * ss(ny - .10 * o, uc, y) + .094 * ss(uc - .02 * o, et, y) ** 1.3 * (.80 + .20 * np.cos(A) ** 2)) * o, sark=.05)
def kol_eks(p, sd):
    """kol ekseninde yer (0 omuz, 1 dirsek, 2 bilek) + eksenden noktaya dik vektör"""
    a, b, c = j[sd + "UpperArm"], j[sd + "LowerArm"], j[sd + "Hand"]; O = []
    for u, w in ((a, b), (b, c)): d = w - u; t = ((p - u) @ d) / (d @ d); O.append((t, p - u - np.clip(t, 0, 1)[:, None] * d))
    m = np.linalg.norm(O[0][1], axis=1) <= np.linalg.norm(O[1][1], axis=1)
    return np.where(m, np.minimum(O[0][0], 1), 1 + np.maximum(O[1][0], 0)), np.where(m[:, None], O[0][1], O[1][1])
def kol_r(t, r):
    da = np.linalg.norm(r, axis=1); alt = np.clip(-r[:, 1] / np.maximum(da, 1e-6), 0, 1); s = ss(.20, 1.70, t)
    return (.044 + .036 * s + .018 * ss(.70, 1.70, t) * alt ** 2) * o                                 # bileğe doğru düz açılır, önkolda alt yanı biraz sarkar
def terimler(p):
    d, fi, w = T.Y.isaretli(p, 8); kw = T.Y.al(T.kolW, fi, w); kab = d - .014 * o
    kab = np.where((kw > .5) & (kol_tmax(p) > BIL + .03), np.maximum(kab, .02), kab)                # elin ötesi boş (yalnız beden kabuğunda: gövde borusu elin yanında delinmez)
    govde = Y.smin(kab, T.boru_uzak(p, B), .014)
    kol = np.full(len(p), 9.0)
    for sd, y_ in Y.YON.items():
        t, r = kol_eks(p, sd); da = np.linalg.norm(r, axis=1); k_ = np.where((p[:, 0] * y_ > .04) & (t > .05), da - kol_r(t, r), 9.0); k_ = np.where(t > BIL + .05, np.maximum(k_, .02), k_); kol = np.minimum(kol, k_)
    return govde, kol
def alan(p): gv, kl = terimler(p); return Y.smin(gv, kl, .026)
v, f = K.sdf_ag(alan, [-.80, et - .06, -.40], [.80, ny + .06 * o, .40], h=.0090, yum=1.5, duz=6)
yk = ny - .008 * o; v, f = K.kes(v, f, (yk - v[:, 1]) - .45 * (v[:, 2] - zn))                         # boyun ağzı (bol yaka örter)
v, f = K.kes(v, f, v[:, 1] - et + .010 * o * np.maximum(-np.cos(np.arctan2(v[:, 0], v[:, 2] - cz)), 0) ** 1.5)   # etek ucu: arkada biraz uzun, iki yan eşit
for sd, y_ in Y.YON.items():                                                                       # kol ağzı: yalnız kol kumaşı kesilir (elin yanındaki etek delinmesin)
    t, d = T.kol_t(v, sd); gv, kl = terimler(v); v, f = K.kes(v, f, np.where((v[:, 0] * y_ > .1) & (d < .30) & (kl < gv + .004), (BIL - t) * .2, .05))
v, f = K.en_buyuk(v, f); v = K.kenar_duz(v, f, sig=.008)
# kumaş kıvrımı: etekte geniş dikey katlar, arkada belden aşağı orta pli, kolda dirsek içi ve ağza doğru katlar
n = K.normaller(v, f); x, y, z = v.T; an = np.arctan2(x, z - cz); gv, kl = terimler(v); kolda = ss(-.004, .006, gv - kl)
etek_k = .0052 * o * ss(kalca + .06 * o, et, y) ** 1.2 * (np.sin(an * 8 + 1.3 * np.sin(an * 3)) * .7 + np.sin(an * 13 + .7) * .3) * (1 - kolda)
pli = -.0050 * o * np.exp(-(x / (.011 * o)) ** 2) * (z < cz) * ss(kalca + .10 * o, kalca - .06 * o, y) * (1 - kolda)
kt = np.where(x > 0, T.kol_t(v, "Left")[0], T.kol_t(v, "Right")[0]); ka = np.arctan2(z, np.abs(x) - .3)
kol_k = (.0028 * o * ss(.9, 1.7, kt) * np.sin(ka * 5 + kt * 3) + .0020 * o * np.exp(-((kt - 1.0) / .12) ** 2) * np.sin(ka * 7 + 1.1)) * kolda
v = K.duzle(v + n * (etek_k + pli + kol_k)[:, None], f, 2)
# ağırlık: gövde bedenden; etek kalçadan aşağı iki uyluğa yumuşak; kol kumaşı YALNIZ kol kemiklerine
W0 = K.agirlik(v, f, T.Y, T.W, 30); y = v[:, 1]
tt = np.clip((kalca - y) / max(.05, kalca - et), 0, 1); wl = np.minimum(tt * 1.6, 1) * (.62 + .35 * ss(.045, .115, np.abs(v[:, 0]))); sg = ss(-.075, .075, v[:, 0]); H = np.zeros_like(W0); H[:, bi("Hips")] = 1 - wl; H[:, bi("LeftUpperLeg")] = wl * sg; H[:, bi("RightUpperLeg")] = wl * (1 - sg)
km = (ss(kalca - .08 * o, kalca - .26 * o, y) * (1 - kolda))[:, None]; W0 = W0 * (1 - km) + H * km
for sd, y_ in Y.YON.items():
    t, d = T.kol_t(v, sd); b_ = kolda * ss(.25, .55, t) * (v[:, 0] * y_ > .04); m = b_ > 1e-3
    if not m.any(): continue
    Hk = np.zeros((m.sum(), W0.shape[1])); wq = ss(.80, 1.20, t[m]); Hk[:, bi(sd + "UpperArm")] = 1 - wq; Hk[:, bi(sd + "LowerArm")] = wq; W0[m] = W0[m] * (1 - b_[m, None]) + Hk * b_[m, None]
kv, kW, kf = v.copy(), W0, f; Yc = K.Yuzey(v, f); nv0 = K.normaller(v, f)
V2, F2, src, ast = K.kenarla(v, f, .0048, .050); c = boya(v, f, BEYAZ, .30, .012, yum=14)[src]; c = np.where((ast > .6)[:, None], BEYAZ * .78, c); T.ekle("palto", V2, F2, c, W0[src]); HED["palto"] = 9000
print("palto köşe", len(v), "kenar döngüleri", sorted([len(l) for l in K.donguler(f)])[::-1][:6])

def ortulu_sil():
    """paltonun HER ZAMAN örttüğü alt kat silinir (koşuda içinden taşıyordu): gövde ekseninden köşeye giden ışın paltoya çarpıyorsa örtülü.
    pantolonda yalnız arka yarı (önde bacak kalkınca palto açılır), içlikte yalnız gövde (kol içi yaka ağzından / kol ağzından görünür)"""
    sil = 0
    for p in T.parca:
        if p["ad"] not in ("pant", "ic"): continue
        vp = p["v"]
        if p["ad"] == "pant": m0 = (vp[:, 1] > et + .05 * o) & (vp[:, 1] < bel + .07 * o) & (vp[:, 2] < cz)
        else: m0 = (vp[:, 1] < ny - .07 * o) & (kolW_al(vp) < .30)
        ort = np.zeros(len(vp), bool); I = np.flatnonzero(m0)
        if len(I):
            d = vp[I] - np.c_[np.zeros(len(I)), vp[I, 1], np.full(len(I), cz)]; d[:, 1] = 0; r = np.linalg.norm(d, axis=1); d = d / np.maximum(r, 1e-6)[:, None]
            ort[I] = np.isfinite(Yc.isin(vp[I] + d * .002, d, .14)[0])
            if (~ort).any() and ort.any(): dd = cKDTree(vp[~ort]).query(vp[ort])[0]; io = np.flatnonzero(ort); ort[io[dd < .025 * o]] = False
        m = ~ort[p["f"]].all(1); sil += int((~m).sum()); k = np.unique(p["f"][m]); yy = np.full(len(vp), -1); yy[k] = np.arange(len(k))
        for q in ("v", "n", "c", "W"):
            if p.get(q) is not None and len(p[q]) == len(vp): p[q] = p[q][k]
        p["f"] = yy[p["f"][m]]
    T.parca[:] = [p for p in T.parca if len(p["f"])]; print("paltonun örttüğü pantolon (arka) + içlik silindi", sil)
ortulu_sil()

# ---- önde düğmeli pat: etek ucundan yakanın altına; iki yanında dikiş, 6 düğme
yy = np.linspace(et + .016 * o, ny - .095 * o, 170); O = np.c_[np.zeros(len(yy)), yy, np.full(len(yy), .6)]; t_ = Yc.isin(O, np.tile(-ON, (len(yy), 1)), .9)[0]; ok = np.isfinite(t_)
Pp = O[ok] - ON * t_[ok][:, None]; Pp = Y.yumusat(Pp, 2.0)
vv, ff, _ = Y.serit(Yc, Pp, .026 * o, .0026, yuk=.0008, yum=2.0, adim=.006); tek("biye", vv, ff, boya(vv, ff, BEYAZ * .97, .5, .010, yum=3), kopya(vv, kv, kW)); HED["biye"] = 900
for s_ in (1, -1): vv, ff = At.dikis(kv, kf, Pp + np.array([s_ * .0108 * o, 0, 0]), False, .0060, .0042, .0010, .0005); tek("dikis", vv, ff, BEYAZ * .66, kopya(vv, kv, kW))
for yb_ in np.linspace(ny - .150 * o, kalca - .105 * o, 6):
    O1 = np.array([[0, yb_, .6]]); t1, fi1, w1 = Yc.isin(O1, -ON[None], .9)
    if not np.isfinite(t1[0]): continue
    q1 = O1[0] - ON * t1[0]; n1 = nrm(Yc.al(nv0, fi1, w1))[0]; vv, ff = disk(q1 + n1 * (.0026 + .0008), n1, .0064 * o, .0030); tek("dugme", vv, ff, boya(vv, ff, BEYAZ * .80, .4, .01, yum=2), kopya(vv, kv, kW))
HED["dugme"] = 600
# ---- arkada orta dikiş (yakanın altından eteğe) + yanlarda yan dikiş (koltuk altından eteğe)
yy = np.linspace(et + .012 * o, ny - .080 * o, 170); O = np.c_[np.zeros(len(yy)), yy, np.full(len(yy), -.6)]; t_ = Yc.isin(O, np.tile(ON, (len(yy), 1)), .9)[0]; ok = np.isfinite(t_)
P = Y.yumusat(O[ok] + ON * t_[ok][:, None], 2.0); w = .0011 * o * np.minimum(1, np.minimum(np.arange(len(P)), np.arange(len(P))[::-1]) / 6 + .2)
vv, ff = firca(Yc, P, w, .0005); tek("dikis", vv, ff, BEYAZ * .62, kopya(vv, kv, kW))
kolt = j["LeftUpperArm"][1] - .140 * o
for s_ in (1, -1):
    yy = np.linspace(et + .012 * o, kolt, 150); O = np.c_[np.zeros(len(yy)), yy, np.full(len(yy), cz)]; dr = np.tile([s_ * 1.0, 0, 0], (len(yy), 1)); t_ = Yc.isin(O, dr, .6)[0]; ok = np.isfinite(t_)
    if ok.sum() < 20: print("YAN DİKİŞ YOK", s_); continue
    P = Y.yumusat(O[ok] + dr[ok] * t_[ok][:, None], 2.5); w = .0010 * o * np.minimum(1, np.minimum(np.arange(len(P)), np.arange(len(P))[::-1]) / 6 + .2)
    vv, ff = firca(Yc, P, w, .0005); tek("dikis", vv, ff, BEYAZ * .64, kopya(vv, kv, kW))
HED["dikis"] = 1200

# ================================================================ 4) BOL YAKA: boynu saran, omuzlara dökülen, kıvrım kıvrım kalın kat (önde çukur, arkada kapüşon gibi yüksek)
cen = np.array([0, 0, zn - .004 * o]); NA_, NH_ = 144, 30; A_ = np.linspace(0, 2 * np.pi, NA_, endpoint=False); cA = np.cos(A_); dA = np.stack([np.sin(A_), 0 * A_, cA], 1)
ylo = ny + o * (-.058 - .070 * np.maximum(cA, 0) ** 1.6 - .032 * np.maximum(-cA, 0) ** 1.6)          # alt kenar: önde göğüste U, yanda omuzda, arkada kürekte
yhi = ny + o * (.050 + .026 * np.maximum(-cA, 0) ** 1.2 - .030 * np.maximum(cA, 0) ** 2)             # üst ağız: önde çenenin altında, arkada yüksek
def isin_r(Yz, yy, uzak=.5):
    O = np.c_[np.full(NA_, cen[0]), yy, np.full(NA_, cen[2])]; t = Yz.isin(O, dA, uzak)[0]; return np.where(np.isfinite(t), t, np.nan)
def dolu(r): ok = np.isfinite(r); return np.interp(np.arange(NA_), np.flatnonzero(ok), r[ok], period=NA_) if ok.any() else r
r0 = g1(dolu(isin_r(Yc, ylo)), 1.5, mode="wrap") + .0030 * o
Rb = np.stack([np.where(yy <= yhi + .010 * o, isin_r(T.Y, np.full(NA_, yy)), np.nan) for yy in np.linspace(ny + .005 * o, yhi.max() + .01 * o, 12)])   # yalnız boyun / çene (omuz değil)
rn = g1(dolu(np.nanmax(Rb, 0)), 3, mode="wrap"); rt = rn + .042 * o
G = []
for t in np.linspace(0, 1, NH_):
    s_ = ss(0, .55, t); up = ss(.18, 1, t)
    kat = up * (.022 * np.sin(A_ * 5 + .4) + .011 * np.sin(A_ * 9 + 1.5) + .005 * np.sin(A_ * 14 + 2.2)) * o
    r = r0 * (1 - s_) + rt * s_ + .012 * o * np.sin(np.pi * t) * ss(0, .3, t) + kat
    yy = ylo + (yhi - ylo) * t - .008 * o * up * (.5 + .5 * np.sin(A_ * 5 + .4))
    rc = dolu(isin_r(Yc, yy)); rb = dolu(isin_r(T.Y, yy)); r = np.maximum(r, np.fmax(rc + .0035 * o, rb + .012 * o))   # paltonun ve bedenin dışında kal
    G.append(np.c_[cen[0] + dA[:, 0] * r, yy, cen[2] + dA[:, 2] * r])
gv_ = np.concatenate(G); I_, J_ = np.meshgrid(np.arange(NH_ - 1), np.arange(NA_), indexing="ij"); a_ = (I_ * NA_ + J_).ravel(); b_ = (I_ * NA_ + (J_ + 1) % NA_).ravel(); c_ = ((I_ + 1) * NA_ + (J_ + 1) % NA_).ravel(); d_ = ((I_ + 1) * NA_ + J_).ravel()
gf_ = np.concatenate([np.stack([a_, b_, c_], 1), np.stack([a_, c_, d_], 1)]); gv_ = K.duzle(gv_, gf_, 1)
tq = np.repeat(np.linspace(0, 1, NH_), NA_); Wf = np.zeros((1, T.W.shape[1])); Wf[0, bi("UpperChest")] = .55; Wf[0, bi("Neck")] = .30; Wf[0, bi("Chest")] = .15
tv_ = ss(.05, .55, tq)[:, None]; Wy = kopya(gv_, kv, kW) * (1 - tv_) + Wf * tv_
V2, F2, src, ast = K.kenarla(gv_, gf_, .0045, .012, adim=3); tek("yaka", V2, F2, np.where((ast > .6)[:, None], BEYAZ * .76, boya(gv_, gf_, BEYAZ, .9, .012, yum=6)[src]), Wy[src]); HED["yaka"] = 3200
P = Y.yumusat(G[-1], 1.2, True); N = nrm((P - cen) * [1, 0, 1])                                       # üst ağız: kalın kıvrık kenar
vv, ff, _ = Y.supur(P, N, np.tile(-UP, (NA_, 1)), Y.yuvar(.0120, .022 * o, .0052) - [.0048, .0035], True); tek("yakab", vv, ff, boya(vv, ff, BEYAZ * .97, .6, .01, yum=3), kopya(vv, gv_, Wy))
P = Y.yumusat(G[0], 1.2, True); N = nrm((P - cen) * [1, 0, 1])                                        # alt kenar: paltoya oturan ince kıvrık
vv, ff, _ = Y.supur(P, N, np.tile(UP, (NA_, 1)), Y.yuvar(.0042, .0065 * o, .0018) - [.0012, .0010], True); tek("yakab", vv, ff, BEYAZ * .86, kopya(vv, gv_, Wy)); HED["yakab"] = 900
print("yaka alt y", np.round([ylo.min() - ny, ylo.max() - ny], 3), "üst", np.round([yhi.min() - ny, yhi.max() - ny], 3), "r0", np.round([r0.min(), r0.max()], 3), "rt", np.round([rt.min(), rt.max()], 3))

ag = {}
for p in T.parca: ag[p["ad"]] = ag.get(p["ad"], 0) + len(p["f"])
print("üçgen", sorted(ag.items(), key=lambda q: -q[1])[:16]); T.sade(HED)
os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); T.yaz("set_anbu_byakue_" + g, "ozgun"); print("BITTI set_anbu_byakue", g)
