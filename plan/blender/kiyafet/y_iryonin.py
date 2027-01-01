"""set_iryonin: Iryōnin Shōzoku, EN BAŞTAN (2026-12-27). Kaynak: oyundaki eski model (_tmp/kiyafet_bl/gor/iryonin_eski.jpg) + animedeki sağlık ninjaları
(refs/kiyafet/k_med/Medical_nin.png: kırık beyaz, boyuna fermuarlı yüksek yakalı giysi, göğüste kırmızı daire içinde 医).
Tasarım: krem / kırık beyaz, uyluğun ortasına inen önü fermuarlı ceket (kemerin altında önü yırtmaçlı), dik yüksek yaka (fermuar yakanın tepesine çıkar),
dirseği geçen bol kollar, önkolda dirsekten bileğe halka halka krem sargı; göğsün solunda ve sırtın ortasında kırmızı daire içinde 医 (kumaştan kesilir);
belde toka kemer, arkada kırmızı artılı sağlık çantası; koyu lacivert pantolon (baldırda büzülür, altı krem sargı), sağ uylukta dizin üstünde kayış + kılıf.
Ceket parça adı "palto" → kalçadan aşağı kumaş zinciri; üstündeki fermuar / dikiş / arma UZER adlarıyla kumaşı izler.
python y_iryonin.py <m|f>  → _tmp/kiyafet_bl/ozgun/set_iryonin_<g>.bin   sonra oz_bitir.py + ayak_bak.py"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, cv2, kit as K, yeni as Y, takim as TK
from kit import ss, nrm
from atolye import At
from scipy.ndimage import gaussian_filter1d as g1, map_coordinates, median_filter
from scipy.spatial import cKDTree
g = sys.argv[1] if len(sys.argv) > 1 else "m"; T = Y.Terzi("iryonin", g); o = T.o; j = T.j; er = g == "m"; AD = T.P.ad; bi = AD.index
UP, ON = np.array([0, 1.0, 0]), np.array([0, 0, 1.0])
KREM = np.array([.900, .880, .820]); PANT = np.array([.110, .115, .170]); SAR = np.array([.880, .860, .800]); KEM = np.array([.560, .500, .400]); KR = np.array([.780, .120, .110])
FER = np.array([.560, .560, .580]); CAN = np.array([.250, .250, .280]); KLF = np.array([.180, .170, .200]); MT = np.array([.62, .63, .66]); TEN = np.array([.9, .72, .58])
boya = lambda v, f, c, cu=.9, le=.03, ol=.16, yum=8, e0=.0016: TK.boya(v, f, c, cukur=cu, leke=le, olcek=ol, yum=yum, e0=e0)[:, :3]
kalca = j["Hips"][1]; uc = j["UpperChest"][1]; ny = j["Neck"][1]; zn = j["Neck"][2]; diz = j["LeftLowerLeg"][1]; ay = j["LeftFoot"][1]; gy = j["Chest"][1]
cz = (j["Hips"][2] + zn) / 2                                                                           # gövdenin ön / arka ayrımı
HED = {}
et = diz + .42 * (kalca - diz)                                                                         # ceket eteği: uyluğun ortası (eski görüntü)
sb = ay + .40 * (diz - ay)                                                                             # pantolonun ağzı: baldırın altı, altı sargı
BIL = 1.12                                                                                             # ceket kolunun ağzı: dirseği geçer, altında sargı
yb = kalca + .036 * o                                                                                  # kemer
yr = kalca - .012 * o                                                                                  # ön yırtmacın tepesi (kemerin altı)
_GLYPH = {}
def yazi_sdf(ch, font="C:/Windows/Fonts/YuGothB.ttc", kalin=0):
    """bir harfin işaretli uzaklığı: harf yüksekliği 2 birim (-1..1), içi < 0"""
    if (ch, font, kalin) not in _GLYPH:
        from PIL import Image as I_, ImageDraw as D_, ImageFont as F_
        N = 320; im = I_.new("L", (N, N), 0); D_.Draw(im).text((N / 2, N / 2), ch, fill=255, font=F_.truetype(font, int(N * .78)), anchor="mm"); a = (np.array(im) > 127).astype(np.uint8)
        if kalin: a = cv2.dilate(a, np.ones((kalin, kalin), np.uint8))
        ys, xs = np.nonzero(a); h = max(ys.max() - ys.min(), xs.max() - xs.min()) / 2; cy, cx = (ys.max() + ys.min()) / 2, (xs.max() + xs.min()) / 2
        d = cv2.distanceTransform(1 - a, cv2.DIST_L2, 5) - cv2.distanceTransform(a, cv2.DIST_L2, 5); _GLYPH[(ch, font, kalin)] = (d / h, cy, cx, h)
    d, cy, cx, h = _GLYPH[(ch, font, kalin)]
    return lambda u, w: map_coordinates(d, [cy - w * h, cx + u * h], order=1, mode="nearest")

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


# ================================================================ 1) koyu lacivert pantolon (baldırın altında büzülür) + krem sargı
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
pv, pW = v.copy(), Wp; Yp = K.Yuzey(v, f); V2, F2, src, ast = K.kenarla(v, f, .0030, .010, adim=3); tek("pant", V2, F2, boya(v, f, PANT, .8, .025, yum=12)[src], Wp[src]); HED["pant"] = 2600
for sd in Y.YON:                                                                                       # sargı: ayak bileğinden paçaya, çapraz yatan turlar (üst tur paçayı örter)
    a, b = j[sd + "LowerLeg"], j[sd + "Foot"]; ek = nrm((b - a)[None])[0]; y0_, y1_ = ay + .040 * o, sb + .012 * o; n_ = max(6, int(round((y1_ - y0_) / (.0160 * o))))
    for i in range(n_):
        yy = y0_ + (i + .5) * (y1_ - y0_) / n_; t_ = (a[1] - yy) / (a[1] - b[1]); mer = a + (b - a) * t_; e = (.13, -.10)[i % 2]
        vv, ff, _, _, _ = Y.halka(T, T.Y, mer, -ek, .0205 * o, .0024, yuk=.0054 * o + .0005 * i, na=28, egim=(e, .04), ic=.002); tek("sargi", vv, ff, SAR * (1 - .07 * (i % 3)))

# ================================================================ 2) önkolda dirsekten bileğe halka halka krem sargı (üst ucu ceket kolunun içinde)
Ykd = K.Yuzey(T.v, T.f[(T.kolW > .45)[T.f].all(1)])
NA_K = 40; T0, T1, NHK = 1.00, 1.93, 10                                                               # NHK: halka (sargı turu) sayısı
for sd, y_ in Y.YON.items():
    a, b, c = j[sd + "UpperArm"], j[sd + "LowerArm"], j[sd + "Hand"]
    TS = np.linspace(T0, T1, 72); ME = []
    for t in TS:
        mer, e = (a + (b - a) * t, nrm((b - a)[None])[0]) if t < 1 else (b + (c - b) * (t - 1), nrm((c - b)[None])[0])
        q = T.v - mer; ax_ = q @ e; r_ = np.linalg.norm(q - np.outer(ax_, e), axis=1); m = (np.abs(ax_) < .007) & (r_ < .09) & (T.v[:, 0] * y_ > .08) & (T.kolW > .45)
        ME.append(T.v[m].mean(0) if m.sum() > 8 else mer)
    ME = g1(median_filter(np.array(ME), size=(5, 1), mode="nearest"), 1.5, axis=0, mode="nearest"); EE = nrm(np.gradient(ME, axis=0))
    A = np.arange(NA_K) * 2 * np.pi / NA_K; R = np.zeros((len(TS), NA_K)); D = np.zeros((len(TS), NA_K, 3))
    for i, (mer, e) in enumerate(zip(ME, EE)):
        a0 = nrm(np.cross(e, [0, 0, 1.0])[None])[0]; b0 = np.cross(e, a0); d = np.cos(A)[:, None] * a0 + np.sin(A)[:, None] * b0; D[i] = d
        t_ = Ykd.isin(np.tile(mer, (NA_K, 1)), d, .09)[0]; ok = np.isfinite(t_)
        r = np.interp(np.arange(NA_K), np.flatnonzero(ok), t_[ok], period=NA_K) if ok.sum() > 6 else np.full(NA_K, .04); md = np.median(r); R[i] = np.clip(r, .70 * md, 1.08 * md)
    R = g1(g1(R, 1.5, axis=1, mode="wrap"), 1.2, axis=0, mode="nearest"); tw = TS[:, None]
    u = (tw - T0) / (T1 - T0) * NHK + .08 * np.sin(A[None] + .5); fr = u - np.floor(u); rib = np.sin(np.pi * fr) ** .55   # her tur ortası kabarık, aralarda ince oluk; turlar hafif yatık
    R = R + (.0030 + .0012 * ss(1.15, 1.00, tw)) * o + .0024 * o * rib
    V = (ME[:, None, :] + D * R[..., None]).reshape(-1, 3); n_, m_ = len(TS), NA_K; I_, J_ = np.meshgrid(np.arange(n_ - 1), np.arange(m_), indexing="ij")
    a_ = (I_ * m_ + J_).ravel(); b_ = (I_ * m_ + (J_ + 1) % m_).ravel(); c_ = ((I_ + 1) * m_ + (J_ + 1) % m_).ravel(); d_ = ((I_ + 1) * m_ + J_).ravel()
    F = np.concatenate([np.stack([a_, c_, b_], 1), np.stack([a_, d_, c_], 1)])
    if np.einsum("ij,ij->i", K.normaller(V, F)[: m_ * 4], (V - np.repeat(ME, m_, 0))[: m_ * 4]).mean() < 0: F = F[:, ::-1]
    W = K.agirlik(V, F, T.Y, T.W, 10); cc = (SAR * (.74 + .26 * rib.ravel())[:, None]) * boya(V, F, np.ones(3), .5, .02, yum=4)
    tek("ksargi", V, F, cc, W)
    P = V.reshape(n_, m_, 3)[-1]; N = nrm(P - ME[-1]); vv, ff, _ = Y.supur(P, N, np.tile(EE[-1], (m_, 1)), Y.yuvar(.0030, .0070 * o, .0013) - [.0016, .0070 * o - .0010], True)
    tek("ksargi", vv, ff, SAR * .86, kopya(vv, V, W))                                                  # bilekte sargının son turu
tv, tf, tW = [], [], []                                                                               # bilek teni: sargının ucundan ele (oyun takımın altında gövdeyi gizler, yoksa uçta boşluk görünür)
for sd, y_ in Y.YON.items():
    t, _ = T.kol_t(T.v, sd)
    for t0_, t1_ in ((1.84, 1.99), (.72, 1.08)):                                                       # bilek + dirsek (kol ağzının içi koşuda görünür)
        s_ = np.where((T.v[:, 0] * y_ > .05) & (T.kolW > .3), np.minimum(t - t0_, t1_ - t), -1)
        q, fq, Wq, nq = K.kes(T.v, T.f, s_, T.W, T.n); q, fq, Wq, nq = K.en_buyuk(q, fq, Wq, nq); tv.append(q + nrm(nq) * .0006); tf.append(fq + sum(len(x) for x in tv[:-1])); tW.append(Wq)
s_ = np.where((T.kolW < .1) & (T.W[:, bi("Head")] < .5) & (np.abs(T.v[:, 0]) < .09 * o), np.minimum(T.v[:, 1] - (ny - .030 * o), (ny + .090 * o) - T.v[:, 1]), -1)   # boyun (dik yakanın içi)
q, fq, Wq, nq = K.kes(T.v, T.f, s_, T.W, T.n); q, fq, Wq, nq = K.en_buyuk(q, fq, Wq, nq); tv.append(q + nrm(nq) * .0006); tf.append(fq + sum(len(x) for x in tv[:-1])); tW.append(Wq)
tv, tf, tW = np.concatenate(tv), np.concatenate(tf), np.concatenate(tW); tek("ten", tv, tf, np.tile(TEN, (len(tv), 1)), tW)
HED["ksargi"] = 13000                                                                                 # sadeleştirme yok: keskin halkalarda yüz ters döner

# ================================================================ 3) CEKET: uyluğun ortasına inen, önü fermuarlı (kemerin altında yırtmaçlı), aşağı hafif açılan; dirseği geçen bol kollar
B = T.govde_boru(et - .04, ny - .02 * o, lambda y, A: (.016 + .004 * ss(ny - .10 * o, uc, y) + .052 * ss(gy, et, y) ** 1.3 * (.80 + .20 * np.cos(A) ** 2)) * o, sark=.05)
def kol_eks(p, sd):
    """kol ekseninde yer (0 omuz, 1 dirsek, 2 bilek) + eksenden noktaya dik vektör"""
    a, b, c = j[sd + "UpperArm"], j[sd + "LowerArm"], j[sd + "Hand"]; O = []
    for u, w in ((a, b), (b, c)): d = w - u; t = ((p - u) @ d) / (d @ d); O.append((t, p - u - np.clip(t, 0, 1)[:, None] * d))
    m = np.linalg.norm(O[0][1], axis=1) <= np.linalg.norm(O[1][1], axis=1)
    return np.where(m, np.minimum(O[0][0], 1), 1 + np.maximum(O[1][0], 0)), np.where(m[:, None], O[0][1], O[1][1])
def kol_r(t, r):
    da = np.linalg.norm(r, axis=1); alt = np.clip(-r[:, 1] / np.maximum(da, 1e-6), 0, 1); s = ss(.20, 1.70, t)
    return (.046 + .014 * ss(.20, 1.10, t) + .008 * ss(.60, 1.10, t) * alt ** 2) * o                    # dirseğe doğru hafif açılır, altı biraz sarkar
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
yk = ny - .004 * o; v, f = K.kes(v, f, (yk - v[:, 1]) - .35 * (v[:, 2] - zn))                         # boyun ağzı (dik yaka buradan çıkar)
x_, y_r, z_ = v.T; v, f = K.kes(v, f, np.maximum.reduce([np.abs(x_) - (.003 + .020 * ss(yr, et, y_r) ** .8) * o, y_r - yr, (cz - z_) * .3]))   # önde kemerin altından eteğe ters V yırtmaç
v, f = K.kes(v, f, v[:, 1] - et + .010 * o * np.maximum(-np.cos(np.arctan2(v[:, 0], v[:, 2] - cz)), 0) ** 1.5)   # etek ucu: arkada biraz uzun, iki yan eşit
for sd, y_ in Y.YON.items():                                                                       # kol ağzı: yalnız kol kumaşı kesilir (elin yanındaki etek delinmesin)
    t, d = T.kol_t(v, sd); gv, kl = terimler(v); v, f = K.kes(v, f, np.where((v[:, 0] * y_ > .1) & (d < .30) & (kl < gv + .004), (BIL - t) * .2, .05))
v, f = K.en_buyuk(v, f); v = K.kenar_duz(v, f, sig=.008)
# kumaş kıvrımı: etekte geniş dikey katlar, arkada belden aşağı orta pli, kolda dirsek içi ve ağza doğru katlar
n = K.normaller(v, f); x, y, z = v.T; an = np.arctan2(x, z - cz); gv, kl = terimler(v); kolda = ss(-.004, .006, gv - kl)
etek_k = .0034 * o * ss(kalca + .06 * o, et, y) ** 1.2 * (np.sin(an * 8 + 1.3 * np.sin(an * 3)) * .7 + np.sin(an * 13 + .7) * .3) * (1 - kolda)
pli = 0 * o * np.exp(-(x / (.011 * o)) ** 2) * (z < cz) * ss(kalca + .10 * o, kalca - .06 * o, y) * (1 - kolda)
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
V2, F2, src, ast = K.kenarla(v, f, .0048, .050); c = boya(v, f, KREM, .30, .012, yum=14)[src]; c = np.where((ast > .6)[:, None], KREM * .78, c); T.ekle("palto", V2, F2, c, W0[src]); HED["palto"] = 9000
print("ceket köşe", len(v), "kenar döngüleri", sorted([len(l) for l in K.donguler(f)])[::-1][:6])

def ortulu_sil():
    """paltonun HER ZAMAN örttüğü alt kat silinir (koşuda içinden taşıyordu): gövde ekseninden köşeye giden ışın paltoya çarpıyorsa örtülü.
    pantolonda yalnız arka yarı (önde bacak kalkınca palto açılır), içlikte yalnız gövde (kol içi yaka ağzından / kol ağzından görünür)"""
    sil = 0
    for p in T.parca:
        if p["ad"] != "pant": continue
        vp = p["v"]
        m0 = (vp[:, 1] > et + .05 * o) & (vp[:, 1] < bel + .07 * o) & (vp[:, 2] < cz)
        ort = np.zeros(len(vp), bool); I = np.flatnonzero(m0)
        if len(I):
            d = vp[I] - np.c_[np.zeros(len(I)), vp[I, 1], np.full(len(I), cz)]; d[:, 1] = 0; r = np.linalg.norm(d, axis=1); d = d / np.maximum(r, 1e-6)[:, None]
            ort[I] = np.isfinite(Yc.isin(vp[I] + d * .002, d, .14)[0])
            if (~ort).any() and ort.any(): dd = cKDTree(vp[~ort]).query(vp[ort])[0]; io = np.flatnonzero(ort); ort[io[dd < .025 * o]] = False
        m = ~ort[p["f"]].all(1); sil += int((~m).sum()); k = np.unique(p["f"][m]); yy = np.full(len(vp), -1); yy[k] = np.arange(len(k))
        for q in ("v", "n", "c", "W"):
            if p.get(q) is not None and len(p[q]) == len(vp): p[q] = p[q][k]
        p["f"] = yy[p["f"][m]]
    T.parca[:] = [p for p in T.parca if len(p["f"])]; print("ceketin örttüğü pantolon (arka) silindi", sil)
ortulu_sil()

# ---- yanlarda yan dikiş (koltuk altından eteğe)
kolt = j["LeftUpperArm"][1] - .140 * o
for s_ in (1, -1):
    yy = np.linspace(et + .045 * o, kolt, 150); O = np.c_[np.zeros(len(yy)), yy, np.full(len(yy), cz)]; dr = np.tile([s_ * 1.0, 0, 0], (len(yy), 1)); t_ = Yc.isin(O, dr, .6)[0]; ok = np.isfinite(t_)
    if ok.sum() < 20: print("YAN DİKİŞ YOK", s_); continue
    P = Y.yumusat(O[ok] + dr[ok] * t_[ok][:, None], 2.5); w = .0010 * o * np.minimum(1, np.minimum(np.arange(len(P)), np.arange(len(P))[::-1]) / 6 + .2)
    vv, ff = firca(Yc, P, w, .0005); tek("dikis", vv, ff, KREM * .68, kopya(vv, kv, kW))
HED["dikis"] = 1200

# ================================================================ 4) FERMUAR: yırtmacın tepesinden boyun ağzına; altında krem pat, iki yanında ince dikiş
yy = np.linspace(yr + .004 * o, ny - .010 * o, 170); O = np.c_[np.zeros(len(yy)), yy, np.full(len(yy), .6)]; t_ = Yc.isin(O, np.tile(-ON, (len(yy), 1)), .9)[0]; ok = np.isfinite(t_)
Pz = Y.yumusat(O[ok] - ON * t_[ok][:, None], 2.0)
vv, ff, _ = Y.serit(Yc, Pz, .015 * o, .0018, yuk=.0006, yum=2.0, adim=.005); tek("biye", vv, ff, boya(vv, ff, KREM * .95, .5, .010, yum=3), kopya(vv, kv, kW)); HED["biye"] = 700
vv, ff, _ = Y.serit(Yc, Pz, .0042 * o, .0022, yuk=.0016, yum=2.0, adim=.004); tek("cizgi", vv, ff, FER, kopya(vv, kv, kW)); HED["cizgi"] = 500
for s_ in (1, -1): vv, ff = At.dikis(kv, kf, Pz + np.array([s_ * .0100 * o, 0, 0]), False, .0055, .0040, .0009, .0005); tek("dikis", vv, ff, KREM * .66, kopya(vv, kv, kW))

# ================================================================ 5) DİK YAKA: ceketin boyun ağzından çıkar, boyna yakın dik durur (arkada biraz yüksek, önde çeneden uzak), üstü yuvarlak; fermuar önde tepeye çıkar
Ln = [l for l in K.donguler(kf) if kv[l][:, 1].mean() > uc]; ln = max(Ln, key=lambda l: kv[l][:, 1].mean()); P0 = kv[ln]
bcn = P0[:, 2].mean(); ang = np.arctan2(P0[:, 0], P0[:, 2] - bcn); o_ = np.argsort(ang); P0, ang = P0[o_], ang[o_]; NA_Y = 120; aa = np.linspace(-np.pi, np.pi, NA_Y, endpoint=False)
B0 = np.stack([np.interp(aa, ang, P0[:, k], period=2 * np.pi) for k in range(3)], 1); B0 = g1(B0, 2.0, axis=0, mode="wrap") - UP * .008 * o
rad = nrm(np.c_[B0[:, 0], np.zeros(NA_Y), B0[:, 2] - bcn]); ab = np.abs(aa)
HY = (.052 + .016 * ss(.4, 2.6, ab)) * o; FL = (.010 - .005 * ss(.6, 2.4, ab)) * o; KY = .0040 * o; NT = 14; tt = np.linspace(0, 1, NT)
ofs = FL[:, None] * tt[None] ** 1.5 + .0030 * o * ss(.80, 1.0, tt)[None] ** 2
hgt = HY[:, None] * tt[None] - .004 * o * ss(.85, 1.0, tt)[None] ** 2
prof = np.concatenate([np.stack([ofs + KY / 2, hgt], 2), np.stack([ofs - KY / 2, hgt], 2)[:, ::-1]], 1)
yv, yf, _ = Y.supur(B0, rad, np.tile(UP, (NA_Y, 1)), prof, True); m_ = prof.shape[1]; pi_ = np.arange(len(yv)) % m_; ic_y = pi_ >= NT; th = np.r_[tt, tt[::-1]][pi_]
Wb = kopya(np.repeat(B0, m_, 0), kv, kW); Wn = np.zeros_like(Wb); Wn[:, bi("Neck")] = .45; Wn[:, bi("UpperChest")] = .55; Wy = Wb * (1 - .65 * th[:, None]) + Wn * .65 * th[:, None]; Wy = Wy / Wy.sum(1, keepdims=True)
cy_ = np.where(ic_y[:, None], KREM * (.90 + .06 * th[:, None]), boya(yv, yf, KREM, .7, .015, yum=4))
tek("yaka", yv, yf, cy_, Wy); HED["yaka"] = 2400
i0 = int(np.argmin(ab)); Pc = yv[i0 * m_ + np.arange(1, NT - 1)]; Yk = K.Yuzey(yv, yf)                   # fermuar yakada sürer, tepede çekecek
vv, ff, _ = Y.serit(Yk, Pc, .0042 * o, .0022, yuk=.0016, yum=1.0, adim=.003); tek("cizgi", vv, ff, FER, kopya(vv, yv, Wy))
Zc = rad[i0]; Wc_ = kopya(Pc[-1:], yv, Wy)
vv, ff = Y.kutu(Pc[-2] + Zc * .0034, np.array([1.0, 0, 0]), UP, Zc, .0036 * o, .0060 * o, .0016, .0008); tek("toka", vv, ff, FER * .80, np.repeat(Wc_, len(vv), 0))
vv, ff = Y.kutu(Pc[-2] + Zc * .0046 - UP * .0100 * o, np.array([1.0, 0, 0]), UP, Zc, .0026 * o, .0070 * o, .0010, .0006); tek("toka", vv, ff, FER * .70, np.repeat(Wc_, len(vv), 0))

# ================================================================ 6) KEMER + önde toka + arkada kırmızı artılı sağlık çantası
zk = j["Hips"][2]
bv, bf, _, Pk, Nk = Y.halka(T, Yc, np.array([0, yb, zk]), UP, .030 * o, .0050, yuk=.0012, na=128, ic=.002); tek("kemer", bv, bf, boya(bv, bf, KEM, .6, .02, yum=4), kopya(bv, kv, kW)); HED["kemer"] = 1200
i_f = int(np.argmax(Pk[:, 2] - 5 * np.abs(Pk[:, 0]))); Zf = nrm((Nk[i_f] * [1, 0, 1])[None])[0]; Xf = nrm(np.cross(UP, Zf)[None])[0]; Wf_ = kopya(Pk[i_f:i_f + 1], kv, kW)
vv, ff = Y.kutu(Pk[i_f] + Zf * .0060, Xf, UP, Zf, .022 * o, .019 * o, .0030, .0014); tek("toka", vv, ff, boya(vv, ff, KEM * .62, .5, .01, yum=2), np.repeat(Wf_, len(vv), 0))
vv, ff = Y.kutu(Pk[i_f] + Zf * .0092, Xf, UP, Zf, .013 * o, .010 * o, .0012, .0008); tek("toka", vv, ff, MT * .85, np.repeat(Wf_, len(vv), 0)); HED["toka"] = 300
i_b = int(np.argmin(Pk[:, 2] + 5 * np.abs(Pk[:, 0]))); Zb = nrm((Nk[i_b] * [1, 0, 1])[None])[0]; Xb = nrm(np.cross(UP, Zb)[None])[0]; Wb_ = kopya(Pk[i_b:i_b + 1], kv, kW)
q0 = Pk[i_b] + Zb * .0040
vv, ff = Y.kutu(q0 + Zb * .017 * o - UP * .008 * o, Xb, UP, Zb, .055 * o, .036 * o, .016 * o, .006); tek("kese", vv, ff, boya(vv, ff, CAN, .6, .02, yum=3), np.repeat(Wb_, len(vv), 0))
vv, ff = Y.kutu(q0 + Zb * .0345 * o + UP * .012 * o, Xb, UP, Zb, .056 * o, .019 * o, .0030, .0020); tek("kese", vv, ff, boya(vv, ff, CAN * .82, .6, .02, yum=3), np.repeat(Wb_, len(vv), 0))
for a_, b_ in ((.012, .0036), (.0036, .012)):
    vv, ff = Y.kutu(q0 + Zb * (.033 * o + .0012) - UP * .018 * o, Xb, UP, Zb, a_ * o, b_ * o, .0008, .0004); tek("kese", vv, ff, KR, np.repeat(Wb_, len(vv), 0))
HED["kese"] = 400

# ================================================================ 7) göğsün solunda ve sırtın ortasında kırmızı daire içinde 医 (ceketin kendi yüzeyinden kesilir)
ISAN = yazi_sdf("医")
IRY = lambda u, w: np.minimum(np.abs(np.hypot(u / 1.08, w) - .84) - .075, ISAN(u / .52, w / .52) * .52)
def arma_bas(vc, fc, Wc, sdf, p, boy, renk, ad, pay=.0036, nbol=2):
    Yq = K.Yuzey(vc, fc); dr = -ON if p[2] > cz else ON; t1, fi, w = Yq.isin(np.atleast_2d(p), dr[None], .9); c0 = p + dr * t1[0]; nv = K.normaller(vc, fc); n = nrm(Yq.al(nv, fi, w))[0]   # yer: önden / arkadan ışınla (en yakın nokta göğüs ortasına kayıyordu)
    X_ = nrm(np.cross(UP, n)[None])[0]; Y_ = np.cross(n, X_); sz = boy * o; vq = vc + nv * pay; d = vq - c0; u, ww, h = d @ X_ / sz, d @ Y_ / sz, d @ n
    ok = (np.abs(h) < .07 * o) & ((nv * n).sum(1) > .25) & (np.maximum(np.abs(u), np.abs(ww)) < 1.4); fq = fc[ok[fc].all(1)]
    uq0, F0 = np.unique(fq, return_inverse=True); vq, f1 = vq[uq0], F0.reshape(-1, 3)
    for _ in range(nbol): vq, f1 = K.bol(vq, f1)[:2]
    d = vq - c0; u, ww = d @ X_ / sz, d @ Y_ / sz; vv, ff = K.kes(vq, f1, -sdf(u, ww) * sz)
    uq, F2 = np.unique(ff, return_inverse=True); vv, ff = vv[uq], F2.reshape(-1, 3); vv = K.kenar_duz(vv, ff, sig=.0010)
    W = kopya(vv, vc, Wc); V2, F3, src, ast = K.kenarla(vv, ff, .0014, .003); tek(ad, V2, F3, np.where((ast > .6)[:, None], renk * .72, boya(vv, ff, renk, .4, .008)[src]), W[src]); HED[ad] = 2400
arma_bas(kv, kf, kW, IRY, np.array([.082 * o, uc - .070 * o, zn + .4]), .050, KR, "kanji", nbol=3)
arma_bas(kv, kf, kW, IRY, np.array([0, uc - .045 * o, zn - .4]), .080, KR, "kanji", nbol=2)

# ================================================================ 8) sağ uylukta dizin üstünde kayış + kılıf
a, b = j["RightUpperLeg"], j["RightLowerLeg"]; e = nrm((b - a)[None])[0]
vv, ff, _, _, _ = Y.halka(T, Yp, a + (b - a) * .74, e, .024 * o, .0040, yuk=.0040, na=48, yum=2.0, egim=(.08, .04), ic=.002); tek("bant", vv, ff, boya(vv, ff, KLF, .5, .02, yum=2), kopya(vv, pv, pW)); HED["bant"] = 600
mer = a + (b - a) * .70; q, nq = At.at(Yp, (mer + np.array([-.3, 0, -.01 * o]))[None], np.array([-1.0, 0, 0]), .02); Zt = nrm((nq[0] * [1, 0, 1])[None])[0]; Yt_ = nrm((-e - Zt * (-e @ Zt))[None])[0]; Xt = np.cross(Yt_, Zt)
Wes = kopya(q[:1], pv, pW); vv, ff = Y.kutu(q[0] + Zt * .020 * o, Xt, Yt_, Zt, .026 * o, .040 * o, .012 * o, .006); tek("esya", vv, ff, boya(vv, ff, KLF * 1.3, .6, .02, yum=3), np.repeat(Wes, len(vv), 0))
vv, ff = Y.kutu(q[0] + Zt * .0325 * o + Yt_ * .022 * o, Xt, Yt_, Zt, .027 * o, .018 * o, .0030, .0020); tek("esya", vv, ff, boya(vv, ff, KLF, .6, .02, yum=3), np.repeat(Wes, len(vv), 0)); HED["esya"] = 400

def say_yaz(ad):
    ag = {}
    for p in T.parca:
        if not np.isfinite(p["v"]).all(): print("SONLU DEĞİL", p["ad"], int((~np.isfinite(p["v"])).any(1).sum()))
        ag[p["ad"]] = ag.get(p["ad"], 0) + len(p["f"])
    print(ad, "üçgen", sum(ag.values()), sorted(ag.items(), key=lambda q: -q[1])[:20]); T.sade(HED)
    os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); T.yaz(ad + "_" + g, "ozgun"); print("YAZILDI", ad, g)
say_yaz("set_iryonin")
print("BITTI set_iryonin", g)
