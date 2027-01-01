"""ss_metal_canavar: Hagane Midori (erkek) — referanstan baştan (2026-12-28). Kaynak: refs/outfits_ss/all/metal_outfit/Metal_1.png + catalog.json (Metal Lee).
  - tek parça koyu YEŞİL TULUM: dar, kolu dirsekte biter; dizin altında lacivert ucu tozluğa girer
  - KABURGALI TURUNCU BOYUNLUK (iki katlı, dik oluklar) + aynı kumaştan bol, altı yığılmış TOZLUK
  - geniş antrasit KEMER, önünde yaprak armalı METAL PLAKA; dirsekten parmak dibine BEYAZ SARGI; sağ uylukta sargı + kayış + uzun kılıf; burnu açık bot (mc_bitir.py)
python y_ss_metal_canavar2.py m   sonra _tmp/kiyafet_bl/mc.sh"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, cv2, kit as K, yeni as Y, takim as TK
from kit import ss, nrm
from atolye import At
from scipy.ndimage import gaussian_filter1d as g1, gaussian_filter, grey_dilation, distance_transform_edt, map_coordinates
from scipy.spatial import cKDTree
g = sys.argv[1] if len(sys.argv) > 1 else "m"; T = Y.Terzi("ss_metal_canavar", g); o = T.o; j = T.j; AD = T.P.ad; bi = AD.index
UP, ON = np.array([0, 1.0, 0]), np.array([0, 0, 1.0])
YES = np.array([.120, .275, .310]); TUR = np.array([.640, .385, .205]); LAC = np.array([.060, .060, .120]); KMR = np.array([.150, .152, .235]); SAR = np.array([.66, .70, .86]); KLF = np.array([.105, .095, .200])
MT = np.array([.660, .730, .920]); TEN = np.array([.9, .72, .58])
boya = lambda v, f, c, cu=.9, le=.03, ol=.16, yum=8, e0=.0016: TK.boya(v, f, c, cukur=cu, leke=le, olcek=ol, yum=yum, e0=e0)[:, :3]
kalca = j["Hips"][1]; uc = j["UpperChest"][1]; ny = j["Neck"][1]; zn = j["Neck"][2]; diz = j["LeftLowerLeg"][1]; ay = j["LeftFoot"][1]; gy = j["Chest"][1]
cz = (j["Hips"][2] + zn) / 2; agz = ay + .046 * o                                                     # agz: ninja sandaletinin ağzı (ayak_bak takar)
S = o / 1.1109; YM = lambda m_: kalca + (m_ - .995) * S; YB = lambda m_: m_ * S                     # referanstan ölçülen yükseklik -> bu beden
KOL = 1.02; pa = YB(.415)                                                                               # kolun ucu (dirsek), tulumun ucu (tozluğun içinde)
HED = {}


def tek(ad, v, f, c, W=None, n=None): return T.ekle(ad, v, f, c, W, n)
def kopya(vv, kv, kW): return Y.agirlik_kop(T, vv, kv, kW)
def kol_tmax(p): return np.maximum(T.kol_t(p, "Left")[0] * (p[:, 0] > 0), T.kol_t(p, "Right")[0] * (p[:, 0] < 0))
def kolW_al(p): _, fi, w = T.Y.isaretli(p, 8); return T.Y.al(T.kolW, fi, w)
def firca(Yz, P, w, kal=.0004):
    """yüzeydeki eğri boyunca uçları incelen dikiş çizgisi"""
    q, fi, w_, _ = Yz.yakin(P); N = nrm(Yz.al(Yz.n, fi, w_)); Tg = nrm(np.gradient(q, axis=0)); Bn = nrm(np.cross(N, Tg))
    prof = np.stack([np.stack([np.full_like(w, -.0004), -w], 1), np.stack([np.full_like(w, kal), -w], 1), np.stack([np.full_like(w, kal), w], 1), np.stack([np.full_like(w, -.0004), w], 1)], 1)
    return Y.supur(q + N * .0003, N, Bn, prof)[:2]
def uc_ince(P, w0): return w0 * np.minimum(1, np.minimum(np.arange(len(P)), np.arange(len(P))[::-1]) / 6 + .2)
def disk(c, n, r, h, na=24):
    """düğme: alt yüzü kumaşa gömülü, kenarı yuvarlak, ortası hafif çukur yassı disk"""
    n = nrm(np.atleast_2d(n))[0]; X = nrm(np.cross(UP if abs(n[1]) < .9 else ON, n)[None])[0]; Yv = np.cross(n, X); A = np.linspace(0, 2 * np.pi, na, endpoint=False)
    hal = [(r * .90, -.0008), (r, h * .45), (r * .86, h), (r * .45, h * .86)]; V = [c - n * .0010]
    for rr, hh in hal: V += list(c + n * hh + np.outer(np.cos(A) * rr, X) + np.outer(np.sin(A) * rr, Yv))
    V.append(c + n * h * .80); V = np.array(V); F = []; i = np.arange(na); i2 = (i + 1) % na
    F += list(np.stack([np.zeros(na, int), 1 + i2, 1 + i], 1))
    for k in range(len(hal) - 1): a0, a1 = 1 + k * na, 1 + (k + 1) * na; F += list(np.stack([a0 + i, a0 + i2, a1 + i2], 1)) + list(np.stack([a0 + i, a1 + i2, a1 + i], 1))
    s = 1 + (len(hal) - 1) * na; F += list(np.stack([s + i, s + i2, np.full(na, len(V) - 1)], 1)); F = np.array(F)
    if np.einsum("ij,ij->i", K.normaller(V, F), V - c).mean() < 0: F = F[:, ::-1]
    return V, F
def bant_kes(vc, fc, Wc, s, renk, ad, pay=.0009):
    """giysinin kendi yüzeyinden temiz kenarlı renk bandı (s > 0 kalır): kenarı ağa değil çizgiye göre kesilir"""
    m = (s > -.05)[fc].any(1); u, F = np.unique(fc[m], return_inverse=True); vq = vc[u] + K.normaller(vc, fc)[u] * pay; vv, ff, ww = K.kes(vq, F.reshape(-1, 3), s[u], Wc[u])
    k, F = np.unique(ff, return_inverse=True); vv, ww, ff = vv[k], ww[k], F.reshape(-1, 3); vv = K.kenar_duz(vv, ff, sig=.004); tek(ad, vv, ff, boya(vv, ff, renk, .4, .010, yum=6), ww); return vv, ff



# ================================================================ 1) TULUM: bütün gövde tek kumaş
kb = T.govde_boru(j["LeftUpperLeg"][1] - .01, ny - .10 * o, lambda y, A: .0060 * o, sark=.03)
def alan(p): d, fi, w = T.Y.isaretli(p, 8); kw = T.Y.al(T.kolW, fi, w); return Y.smin(d - (.0066 + .0016 * ss(.3, .8, kw)) * o, T.boru_uzak(p, kb), .010)
v, f = K.sdf_ag(alan, [-.52, pa - .04, -.24], [.52, ny + .05 * o, .24], h=.0068, yum=1.3, duz=6)
v, f = K.kes(v, f, (ny + .010 * o - v[:, 1]) - .35 * (v[:, 2] - zn)); v, f = K.kes(v, f, v[:, 1] - pa)
for sd, y_ in Y.YON.items(): t, d = T.kol_t(v, sd); v, f = K.kes(v, f, np.where((v[:, 0] * y_ > .16 * S) & (d < .15 * o) & (v[:, 1] > kalca - .15), (KOL - t) * .2, .05))
v, f = K.en_buyuk(v, f, en_az=.4); v = K.kenar_duz(v, f, sig=.005)
n = K.normaller(v, f); x, y, z = v.T; kolda = ss(.30, .70, kolW_al(v)); kt_ = kol_tmax(v); ka = np.arctan2(z, np.abs(x) - .3); ba = np.sign(x); lx = np.abs(x) - abs(j["LeftUpperLeg"][0]); an = np.arctan2(lx, z)
h = .0022 * np.exp(-((kt_ - .93) / .10) ** 2) * np.sin(kt_ * 62 + 1.7 * np.sin(ka)) * kolda                                          # dirsek üstünde toplanma
h += .0016 * np.exp(-((y - diz - .015) / .040) ** 2) * ss(.2, -.6, np.cos(an)) * np.sin((y - diz) * 95 + an) * (1 - kolda)          # diz arkası
h += .0013 * ss(kalca - .20 * o, kalca - .12 * o, y) * ss(kalca - .02 * o, kalca - .08 * o, y) * np.sin((y - .8 * lx) / o * 80) * ss(.10, .03, np.abs(lx)) * (1 - kolda)   # kasıkta çapraz çekme
h += .0014 * np.exp(-((y - YM(1.135)) / .030) ** 2) * np.sin((y / o) * 120 + 2.2 * np.sin(np.arctan2(x, z - cz) * 2)) * (1 - kolda)   # kemerin üstünde ince kırışık
v = K.duzle(v + n * (h * o)[:, None], f, 3); kb_ = (ss(kalca - .20 * o, kalca - .15 * o, y) * ss(kalca - .005 * o, kalca - .05 * o, y) * ss(.105 * S, .06 * S, np.abs(x)))[:, None]; v = v * (1 - kb_) + K.duzle(v, f, 45, m=0.0) * kb_; W0 = K.agirlik(v, f, T.Y, T.W, 18); y = v[:, 1]
MK = [kalca, (j["Spine"][1] + gy) / 2, (gy + uc) / 2, (uc + ny) / 2]; Hg = np.zeros_like(W0)
for i_, q_ in enumerate(("Hips", "Spine", "Chest", "UpperChest")): Hg[:, bi(q_)] = np.interp(y, MK, np.eye(4)[i_])
km = (.80 * ss(uc + .05, uc - .03, y) * ss(kalca - .01 * o, kalca + .07 * o, y) * ss(.150 * o, .105 * o, np.abs(v[:, 0])) * (1 - kolda))[:, None]; W0 = W0 * (1 - km) + Hg * km
kv, kW, kf = v.copy(), W0, f; Yt = K.Yuzey(v, f); c = boya(v, f, YES, .8, .035, yum=12); uz_ = ss(.0006, -.0006, YB(.452) - y)[:, None]
V2, F2, src, ast = K.kenarla(v, f, .0030, .010, adim=3); tek("ic", V2, F2, np.where((ast > .6)[:, None], YES * .6, c[src]), W0[src]); HED["ic"] = 11000
bant_kes(kv, kf, kW, YB(.450) - kv[:, 1] - .004 * np.sin(np.arctan2(np.abs(kv[:, 0]) - .1, kv[:, 2]) * 2), LAC, "kemer")                # tulumun lacivert ucu
print("tulum", len(kv), kv.min(0).round(3), kv.max(0).round(3))


def kaburga_aci(N, a0=0.0):
    """her olukta 3 sık köşe: çizgi keskin çıkar. Döner açı, oluk ağırlığı"""
    u = np.array([-.045, 0, .045, .16, .33, .50, .67, .84]); a = (np.arange(N)[:, None] + u[None]).ravel() * 2 * np.pi / N + a0; g_ = np.tile([.0, 1, .0, 0, 0, 0, 0, 0], N); fr = np.tile(u, N); return a, g_, fr
def tup(P, ad, renk, W, koyu):
    """P[na, m, 3] kapalı kesit halkaları (dış yüz alttan üste, sonra iç yüz)"""
    na, m = P.shape[:2]; i, k = (q_.ravel() for q_ in np.meshgrid(np.arange(na), np.arange(m), indexing="ij")); a = i * m + k; b = i * m + (k + 1) % m; c_ = ((i + 1) % na) * m + (k + 1) % m; d = ((i + 1) % na) * m + k
    F = np.r_[np.stack([a, b, c_], 1), np.stack([a, c_, d], 1)]; V = P.reshape(-1, 3); vol = np.einsum("ij,ij->i", V[F[:, 0]], np.cross(V[F[:, 1]], V[F[:, 2]])).sum(); F = F if vol > 0 else F[:, ::-1]
    c0 = boya(V, F, renk, .7, .03, yum=3); kk = np.clip(koyu.reshape(-1), 0, 1)[:, None]; tek(ad, V, F, c0 * (1 - kk) + renk * .16 * kk, W(V)); HED[ad] = 10 ** 7; return V, F


# ================================================================ 2) BOYUNLUK: omuza oturan geniş alt kat + boyna doğru daralan üst kat
NK = 18; A, olk, fr = kaburga_aci(NK, np.pi / NK); na = len(A); oncos = np.cos(A); C0 = np.array([0, YM(1.500), zn])
P0 = np.zeros((na, 3)); P0[:, 1] = np.nan; rx, rz = .118 * S, np.where(oncos > 0, .106, .092) * S                      # yukarıdan aşağı izdüşüm: omuzun ve göğsün üstüne oturur
for ol in np.linspace(1, .7, 16):
    O = np.stack([np.sin(A) * rx * ol, np.full(na, YM(1.62)), zn + .004 + oncos * rz * ol], 1); t_ = Yt.isin(O, np.tile(-UP, (na, 1)), .5)[0]; yy_ = O[:, 1] - t_; m_ = np.isnan(P0[:, 1]) & np.isfinite(t_) & (yy_ > YM(1.372)); P0[m_] = np.c_[O[:, 0], yy_, O[:, 2]][m_]
ok = np.isfinite(P0[:, 1]); P0 = np.stack([g1(np.interp(np.arange(na), np.flatnonzero(ok), P0[ok, q_], period=na), 7, mode="wrap") for q_ in range(3)], 1) + UP * .002 * S; print("boyunluk altı: ön y %.3f yan x %.3f arka y %.3f" % (P0[np.argmax(oncos), 1], P0[:, 0].max(), P0[np.argmin(oncos), 1]))
bas = T.v[(T.v[:, 1] > ny - .02) & (T.v[:, 1] < YM(1.53)) & (np.abs(T.v[:, 0]) < .12) & (T.kolW < .1)]; bzn = zn + .004
P1y = YM(1.484) + S * (.016 * ss(.6, -.6, oncos) - .012 * ss(.5, 1, oncos)); ba_ = np.arctan2(bas[:, 0], bas[:, 2] - bzn); br_ = np.hypot(bas[:, 0], bas[:, 2] - bzn); r1 = np.zeros(na)
for i in range(na): m_ = (np.abs((ba_ - A[i] + np.pi) % (2 * np.pi) - np.pi) < .2) & (np.abs(bas[:, 1] - P1y[i]) < .015); r1[i] = br_[m_].max() if m_.any() else .06
r1 = np.clip(g1(r1, 5, mode="wrap") + .010 * o, .070 * S, .100 * S); P1 = np.stack([np.sin(A) * r1, P1y, bzn + np.cos(A) * r1], 1); print("boyunluk üst yarıçap", r1.min().round(3), r1.max().round(3))
u = np.r_[np.linspace(0, .10, 4)[:-1], np.linspace(.10, .46, 8), np.linspace(.485, .56, 4), np.linspace(.60, .93, 8), .98, 1.0]; ex = P1 - P0; dis = nrm(np.stack([np.sin(A), .55 + .55 * np.sin(A) ** 2, np.cos(A)], 1)); dal = np.sin(A * 3 + .8) * .02 + np.sin(A * 2) * .015
def kab(u_): q = u_ + dal; l1 = np.maximum(0, 1 - np.abs((q - .23) / .29) ** 2.4); l2 = np.maximum(0, 1 - np.abs((q - .76) / .27) ** 2.4); return .0255 * l1 ** .6 + .0190 * l2 ** .6
sis = .0030 * np.maximum(np.cos((fr - .5) * np.pi * 1.0), 0) ** .7                                                                      # oluklar arası şişkinlik
Do, ko = [], []
for u_ in u:
    b_ = kab(u_) * S + sis * S * np.sin(np.pi * np.clip(u_ * .96 + .03, 0, 1)) ** .4; Do.append(P0 + ex * u_ + dis * b_[:, None]); q = u_ + dal; ko.append(np.maximum(olk * .95 * ss(1.0, .97, u_), .72 * np.exp(-((q - .515) / .017) ** 2) * (.35 + .65 * (np.sin(A * 5 + 1) > -.3))))
ic_r = nrm(np.stack([np.sin(A), np.zeros(na), np.cos(A)], 1))
for u_, w_ in ((.96, .012), (.80, .013), (.55, .010)): Do.append(P0 + ex * u_ - ic_r * 0 + dis * (kab(u_) * S * .0)[:, None] - ic_r * (w_ * .35 * S)); ko.append(np.full(na, .55))
Do.append(P0 + ex * .02 - UP * .002); ko.append(np.full(na, .6)); P = np.stack(Do, 1); koy = np.stack(ko, 1)
Wn = np.zeros(len(AD)); Wn[bi("Neck")] = .55; Wn[bi("UpperChest")] = .45; uu_ = np.tile(np.r_[u, .96, .80, .55, .02], na)
def W_b(V): Wa = kopya(np.repeat(P0, P.shape[1], 0), kv, kW); k = (.80 * ss(.05, .9, uu_))[:, None]; return Wa * (1 - k) + Wn[None] * k
tup(P, "boyunluk", TUR, W_b, koy)


# ================================================================ 3) TOZLUK: aynı kaburgalı kumaş, bol; bilekte yığılır
for sd, y_ in Y.YON.items():
    NK = 12; A, olk, fr = kaburga_aci(NK, .13 * y_); na = len(A); a_, b_ = j[sd + "LowerLeg"], j[sd + "Foot"]; ys = np.r_[np.linspace(.078, .200, 22), np.linspace(.212, .412, 13), .420, .426, .428] * S; R = np.zeros((na, len(ys))); Cx = np.zeros((len(ys), 3))
    for k, y in enumerate(ys):
        w = (a_[1] - max(y, b_[1] - .01)) / (a_[1] - b_[1]); Cx[k] = a_ + (b_ - a_) * w; Cx[k, 1] = y; dd = np.stack([np.sin(A), np.zeros(na), np.cos(A)], 1); t_ = T.Y.isin(np.tile(Cx[k], (na, 1)), dd, .16)[0]; t_ = np.where(np.isfinite(t_) & (t_ < .10), t_, .05); prof_ = np.interp(y / S, [.078, .10, .15, .20, .30, .40, .43], [.066, .074, .077, .071, .070, .072, .071]) * S
        R[:, k] = np.maximum(g1(t_, 4, mode="wrap") + .0125 * o, prof_) if y > .13 * S else prof_ + .006 * S * np.maximum(np.cos(A), 0)
    yy = ys[None] / S; Aa = A[:, None]; win = ss(.215, .170, yy) * ss(.078, .098, yy)
    R = g1(R, 1.0, axis=1, mode="nearest"); R += S * (.0052 * win * np.sin((yy - .08) * 165 + 1.3 * np.sin(Aa * 2 + y_) + .8 * np.sin(Aa * 3)) + .0016 * np.sin(yy * 40 + Aa * 2) * ss(.18, .25, yy)); R += (.0030 * np.maximum(np.cos((fr - .5) * np.pi), 0) ** .7)[:, None] * S; R[:, -1] -= .0040 * S; R[:, -2] -= .0012 * S
    kyA = A[:, None] + .05 * np.sin(yy * 26 + y_) * ss(.43, .10, yy); P = np.stack([Cx[None, :, 0] + np.sin(kyA) * R, np.tile(ys, (na, 1)) + .0028 * S * np.sin(Aa * 3 + 1) * win, Cx[None, :, 2] + np.cos(kyA) * R], 2)
    ko = olk[:, None] * .95 * np.ones((1, len(ys))); ko[:, -1] = .55
    Pi = [(-1, .0060)] + [(k_, .0080) for k_ in range(len(ys) - 4, 1, -3)] + [(0, .0060)]; ek = [];
    for k, w_ in Pi: q = P[:, k].copy(); cc = Cx[k].copy(); d = q - cc; d[:, 1] = 0; ek.append(q - nrm(d) * w_ * S)
    P = np.concatenate([P, np.stack(ek, 1)], 1); ko = np.concatenate([ko, np.full((na, len(Pi)), .6)], 1)
    def W_t(V, sd=sd): Wl = np.zeros((len(V), len(AD))); k = .55 * ss(.150 * S, .085 * S, V[:, 1]); u_ = .35 * ss(.36 * S, .44 * S, V[:, 1]) * 0; Wl[:, bi(sd + "Foot")] = k; Wl[:, bi(sd + "LowerLeg")] = 1 - k; return Wl
    tup(P, "tozluk", TUR, W_t, ko)


# ================================================================ 4) GENİŞ KEMER + METAL PLAKA + yaprak arması
y0k, y1k = YM(1.004), YM(1.090)
def alan_k(p): return alan(p) - .0042 * o
v, f = K.sdf_ag(alan_k, [-.24, y0k - .03, -.22], [.24, y1k + .03, .22], h=.0050, yum=1.8, duz=8); v, f = K.kes(v, f, v[:, 1] - y0k); v, f = K.kes(v, f, y1k - v[:, 1]); v, f = K.kes(v, f, .175 * S - np.abs(v[:, 0])); v, f = K.en_buyuk(v, f)
v = K.kenar_duz(v, f); cW = kopya(v, kv, kW); Hk = np.zeros_like(cW); Hk[:, bi("Hips")] = .55; Hk[:, bi("Spine")] = .45; cW = cW * .35 + Hk * .65; V2, F2, src, ast = K.kenarla(v, f, .0044, .008, adim=4); tek("kemer", V2, F2, np.where((ast > .6)[:, None], KMR * .5, boya(v, f, KMR, .6, .03, yum=5)[src]), cW[src]); HED["kemer"] = 2600; Yk = K.Yuzey(v, f)
PX, PY, KS = .074 * S, .0290 * S, .011 * S; yp = (y0k + y1k) / 2; xs = np.linspace(-PX, PX, 120); O = np.c_[xs, np.full(120, yp), np.full(120, .5)]; t_ = Yk.isin(O, np.tile(-ON, (120, 1)), .6)[0]; zs = g1(.5 - t_, 8, mode="nearest"); O[:, 1] = yp + .02; t2 = Yk.isin(O, np.tile(-ON, (120, 1)), .6)[0]; O[:, 1] = yp - .02; t3 = Yk.isin(O, np.tile(-ON, (120, 1)), .6)[0]; egm = np.nanmedian((t3 - t2) / .04)
def rr(px, py): qx, qy = np.abs(px) - PX + KS, np.abs(py) - PY + KS; return KS - np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) - np.minimum(np.maximum(qx, qy), 0)
def plk(px, py, h): return np.c_[px, yp + py, np.interp(px, xs, zs) + egm * py + h]
gx, gy_ = np.meshgrid(np.linspace(-PX - .002, PX + .002, 130), np.linspace(-PY - .002, PY + .002, 54), indexing="ij"); gx, gy_ = gx.ravel(), gy_.ravel(); i, k = (q_.ravel() for q_ in np.meshgrid(np.arange(129), np.arange(53), indexing="ij")); a = i * 54 + k; Fg = np.r_[np.stack([a, a + 54, a + 55], 1), np.stack([a, a + 55, a + 1], 1)]
G2, Fg = K.kes(np.c_[gx, gy_, 0 * gx], Fg, rr(gx, gy_)); G2 = K.kenar_duz(G2, Fg, sig=.002); r_ = rr(G2[:, 0], G2[:, 1]); hh = .0030 + .0022 * ss(0, .0040 * S, r_); Vp = plk(G2[:, 0], G2[:, 1], hh); Wpl = np.repeat(np.median(cW[np.argsort(np.linalg.norm(v - Vp[len(Vp) // 2], axis=1))[:80]], 0)[None], len(Vp), 0); Wpl /= Wpl.sum(1, keepdims=True)
isik = 1 + .10 * np.sin(G2[:, 0] / S * 60 + G2[:, 1] / S * 45) * ss(0, .006, r_); V2, F2, src, ast = K.kenarla(Vp, Fg, .0040, .004, adim=2); tek("plaka", V2, F2, np.where((ast > .6)[:, None], MT * .4, (MT * .80 * (isik * np.where(r_ < .0035 * S, .70, 1))[:, None])[src]), Wpl[src]); HED["plaka"] = 2600
def yaprak(N=700):
    """yaprak arması: ortada sarmal, dış çizgi üstten sağa sivrilir, sol altta sap üçgeni"""
    from PIL import Image as I_, ImageDraw as D_
    im = I_.new("L", (N, N), 0); dr = D_.Draw(im); c = N / 2; w = int(N * .062); X_ = lambda q_: [(c + a_ * N / 2, c - b_ * N / 2) for a_, b_ in q_]
    th = np.linspace(0, 2 * np.pi * 1.55, 500); r = .06 + .40 * th / th[-1]; a = np.pi * .15 - th; dr.line(X_(zip(r * np.cos(a) - .05, r * np.sin(a) - .02)), fill=255, width=w, joint="curve")
    t = np.linspace(0, 1, 60)[:, None]; bz = lambda p0, p1, p2, p3: (1 - t) ** 3 * p0 + 3 * (1 - t) ** 2 * t * p1 + 3 * (1 - t) * t ** 2 * p2 + t ** 3 * p3; q = [np.array(z_) for z_ in ((-.62, -.40), (-1.02, .30), (-.35, .92), (.90, .80), (.42, .52), (.86, -.10), (.55, -.72), (.0, -.74), (-.30, -.74), (-.52, -.58))]
    dr.line(X_(np.r_[bz(q[0], q[1], q[2], q[3])]), fill=255, width=w, joint="curve"); dr.line(X_(np.r_[bz(q[3], q[4], q[5], q[6])[:50]]), fill=255, width=w, joint="curve"); dr.line(X_(np.r_[bz(q[3], np.array([.66, .30]), np.array([.80, -.72]), q[7])]), fill=255, width=w, joint="curve") if False else None
    dr.polygon(X_([(-.95, -.80), (-.52, -.26), (-.30, -.62)]), outline=255); dr.line(X_([(-.95, -.80), (-.52, -.26), (-.30, -.62), (-.95, -.80), (-.52, -.26)]), fill=255, width=w, joint="curve")
    A_ = (np.array(im) > 127).astype(np.uint8); im.save(os.path.join(K.TMP, "yaprak.png")); return (cv2.distanceTransform(1 - A_, cv2.DIST_L2, 5) - cv2.distanceTransform(A_, cv2.DIST_L2, 5)) / (N / 2)
SD = yaprak(); BY = .0262 * S; nx = 150; gx, gy_ = np.meshgrid(np.linspace(-BY, BY, nx), np.linspace(-BY, BY, nx), indexing="ij"); gx, gy_ = gx.ravel(), gy_.ravel(); i, k = (q_.ravel() for q_ in np.meshgrid(np.arange(nx - 1), np.arange(nx - 1), indexing="ij")); a = i * nx + k; Fg = np.r_[np.stack([a, a + nx, a + nx + 1], 1), np.stack([a, a + nx + 1, a + 1], 1)]
s_ = map_coordinates(SD, [350 - gy_ / BY * 349, 350 + gx / BY * 349], order=1, mode="nearest"); G2, Fg = K.kes(np.c_[gx, gy_, 0 * gx], Fg, -s_ * BY); k_, F = np.unique(Fg, return_inverse=True); G2 = G2[k_]; Va = plk(G2[:, 0], G2[:, 1], .0056); tek("arma", Va, F.reshape(-1, 3), np.tile(np.array([.10, .10, .13]), (len(Va), 1)), np.repeat(Wpl[:1], len(Va), 0), np.tile(nrm(np.array([[0, .1, 1.0]])), (len(Va), 1))); HED["arma"] = 3200
for sx in (-1, 1):
    for sy in (-1, 1): vv, ff = disk(plk(np.array([sx * (PX - .010 * S)]), np.array([sy * (PY - .010 * S)]), .0050)[0], ON, .0030 * S, .0016 * S, na=14); tek("plaka", vv, ff, MT * .62, np.repeat(Wpl[:1], len(vv), 0))


# ================================================================ 5) ÖN KOL + EL SARGISI: kolun ve elin kendi yüzeyinden, üst üste binen turlar; parmaklar açık
for sd, y_ in Y.YON.items():
    HB = [bi(a_) for a_ in AD if a_.startswith(sd) and (a_.endswith("Hand") or any(q_ in a_ for q_ in ("Thumb", "Index", "Middle", "Ring", "Little")))]; tr, _ = T.kol_t(T.v, sd); wh = T.W[:, HB].sum(1); hm = (T.v[:, 0] * y_ > .15) & ((wh > .2) | ((tr > .85) & (tr < 2.4) & (np.abs(T.v[:, 0]) > .22 * S)))
    wr, el, mp = j[sd + "Hand"], j[sd + "LowerArm"], j[sd + "MiddleProximal"]; ax = nrm((mp - wr)[None])[0]; e = nrm((wr - el)[None])[0]; LF = np.linalg.norm(wr - el); LH = np.linalg.norm(mp - wr); lat = nrm(np.cross(ax, ON)[None])[0]
    fm = T.f[hm[T.f].all(1)]; ix = np.unique(fm); re_ = -np.ones(len(T.v), int); re_[ix] = np.arange(len(ix)); v, f, Wsh = T.v[ix].copy(), re_[fm], T.W[ix].copy()
    for _ in range(2): v, f, Wsh = K.bol(v, f, Wsh)
    VK = v.copy()
    v = K.duzle(v, f, 5); tq, _ = T.kol_t(v, sd); tp, td = j[sd + "ThumbProximal"], j[sd + "ThumbDistal"]; ta = nrm((td - tp)[None])[0]
    bpar = Wsh[:, [bi(a_) for a_ in AD if a_.startswith(sd + "Thumb")]].sum(1) > .45; s_ = np.where(bpar, .012 * S - (v - tp) @ ta, LH - .004 * S - (v - wr) @ ax); s_ = np.minimum(s_, (tq - 1.90) * .2); v, f, Wsh = K.kes(v, f, s_, Wsh); v, f, Wsh = K.en_buyuk(v, f, Wsh, en_az=.2)
    BD = .0150 * o; na = 56; A = np.arange(na) * 2 * np.pi / na; a0 = nrm(np.cross(e, ON)[None])[0]; b0 = np.cross(e, a0); dd = np.cos(A)[:, None] * a0 + np.sin(A)[:, None] * b0; qs = np.arange((KOL - 1.012) * LF, LF + .014 * S, .0026); R = np.full((len(qs), na), np.nan)     # ön kol tüpü: bedende kol ile el ayrı parça, bileği köprüler
    dq_ = VK - el; qv = dq_ @ e; rv = np.hypot(dq_ @ a0, dq_ @ b0); av = np.arctan2(dq_ @ b0, dq_ @ a0); m_ = rv < .062 * S; qv, rv, av = qv[m_], rv[m_], av[m_]                                    # yüzey noktalarından en dış yarıçap
    for i, q_ in enumerate(qs):
        m_ = np.abs(qv - q_) < .007
        for k in range(na):
            r_ = rv[m_][np.abs((av[m_] - A[k] + np.pi) % (2 * np.pi) - np.pi) < .16]
            if len(r_): R[i, k] = r_.max()
    dolu = np.isfinite(R).sum(1) > na * .6
    for i in np.flatnonzero(dolu): ok = np.isfinite(R[i]); R[i] = np.interp(np.arange(na), np.flatnonzero(ok), R[i, ok], period=na)
    for k in range(na): R[:, k] = np.interp(np.arange(len(qs)), np.flatnonzero(dolu), R[dolu, k])
    print(sd, "bilek yarıçapı", [round(float(q_), 3) for q_ in R.mean(1)[::12]])
    R = g1(g1(R, 3, axis=1, mode="wrap"), 5, axis=0, mode="nearest") + (.0012 * ss(LF - .03, LF - .012, qs) - .0085 * ss(LF - .010 * S, LF + .013 * S, qs) - .0018 * ss(.012, .0, qs))[:, None]; vt = (el + e * qs[:, None])[:, None] + dd[None] * R[:, :, None]; i, k = (q_.ravel() for q_ in np.meshgrid(np.arange(len(qs) - 1), np.arange(na), indexing="ij")); a, b = i * na + k, i * na + (k + 1) % na; ft = np.r_[np.stack([a, b, b + na], 1), np.stack([a, b + na, a + na], 1)]; vt = vt.reshape(-1, 3)
    if (K.normaller(vt, ft) * np.tile(dd, (len(qs), 1))).sum() < 0: ft = ft[:, ::-1]
    Wt = np.zeros((len(vt), len(AD))); wq = .95 * ss(LF - .035 * S, LF + .008 * S, np.repeat(qs, na)); Wt[:, bi(sd + "Hand")] = wq; Wt[:, bi(sd + "LowerArm")] = 1 - wq; ku = ss(.05 * S, .0, np.repeat(qs, na))[:, None]; Wt = Wt * (1 - ku) + kopya(vt, kv, kW) * ku
    for v, f, Wsh in ((v, f, Wsh), (vt, ft, Wt)):
        qk = np.where((v - wr) @ e < 0, (v - el) @ e, LF + (v - wr) @ ax); tur = qk / BD; fi_ = np.arctan2((v - wr) @ lat, v[:, 2] - wr[2]); u = tur + .16 * np.sin(fi_ + 1.1 * np.sin(tur * .55)) + .07 * np.sin(tur * .8 + fi_ * 2) + (.40 * ((v - wr) @ lat) / BD * ss(0, .03, (v - wr) @ ax))
        fr_ = u - np.floor(u); elde = ss(LF - .03, LF + .01, qk); v = K.duzle(v + K.normaller(v, f) * ((.0036 - .0020 * ss(KOL + .06, KOL, T.kol_t(v, sd)[0]) - .0022 * elde + (.0013 - .0006 * elde) * fr_) * o)[:, None], f, 1); tek("ksargi", v, f, SAR * np.clip(boya(v, f, np.ones(3), .5, .01, yum=6), .82, 1), Wsh); HED["ksargi"] = 5200; nq_ = K.normaller(v, f)
        for k in np.unique(np.floor(u)).astype(int):
            uf = u[f]; m = (np.ptp(uf, axis=1) < .5) & (uf.min(1) < k + .07) & (uf.max(1) > k - .07)
            if m.sum() < 3: continue
            q, F = np.unique(f[m], return_inverse=True); gen = .036 + .016 * np.sin(fi_[q] * 2 + k * 1.9); vv, ff, ww = K.kes(v[q] + nq_[q] * .0007, F.reshape(-1, 3), u[q] - k + gen, np.c_[Wsh[q], k + gen - u[q]])
            if len(ff) < 2: continue
            vv, ff, ww = K.kes(vv, ff, ww[:, -1], ww)
            if len(ff) < 2: continue
            k_, F = np.unique(ff, return_inverse=True); tek("ksargi", vv[k_], F.reshape(-1, 3), np.tile(SAR * .30, (len(k_), 1)), ww[k_, :-1])


# ================================================================ 6) SAĞ UYLUKTA SARGI + kayış + uzun kılıf (dış yanda)
a, b = j["RightUpperLeg"], j["RightLowerLeg"]; e = nrm((b - a)[None])[0]; ys1 = YM(.756); NS = 5; mrk = lambda yy_: a + (b - a) * ((a[1] - yy_) / (a[1] - b[1]))
for i in range(NS): vv, ff, _, _, _ = Y.halka(T, Yt, mrk(ys1 - (i + .5) * .0205 * S), e, .0245 * S, .0024, yuk=.0014 + .0005 * (i % 2), na=80, egim=((.07, -.05)[i % 2], .03), ic=.002); tek("bant", vv, ff, boya(vv, ff, SAR * (1 - .05 * (i % 3)), .5, .02, yum=2), kopya(vv, kv, kW))
mer = mrk(ys1 - .052 * S); vv, ff, _, _, _ = Y.halka(T, Yt, mer, e, .0200 * S, .0030, yuk=.0044, na=80, ic=.002); tek("bant", vv, ff, boya(vv, ff, KLF, .5, .02, yum=2), kopya(vv, kv, kW)); HED["bant"] = 1300
dq = nrm(np.array([[-.96, 0, .28]]))[0]; q, nq = At.at(Yt, (mer + dq * .02)[None], dq, .25); Zt = nrm((nq[0] * [1, 0, 1])[None])[0]; Yt_ = nrm((-e - Zt * (-e @ Zt))[None])[0]; Xt = np.cross(Yt_, Zt); Wes = kopya(q[:1], kv, kW); q0 = q[0] + Zt * .0085; R_ = lambda vv: np.repeat(Wes, len(vv), 0)
vv, ff = Y.kutu(q0 + Zt * .0130 * S - Yt_ * .040 * S, Xt, Yt_, Zt, .0290 * S, .068 * S, .0125 * S, .0060); tek("esya", vv, ff, boya(vv, ff, KLF * 1.15, .6, .02, yum=3), R_(vv))
vv, ff = Y.kutu(q0 + Zt * .0270 * S - Yt_ * .001 * S, Xt, Yt_, Zt, .0305 * S, .031 * S, .0030, .0024); tek("esya", vv, ff, boya(vv, ff, KLF * .9, .6, .02, yum=3), R_(vv))
vv, ff = disk(q0 + Zt * (.0298 * S) - Yt_ * .021 * S, Zt, .0048 * S, .0022 * S); tek("esya", vv, ff, MT * .80, R_(vv)); HED["esya"] = 1200


# ================================================================ 13) TEN: boyun
q, fq, Wq, nq = K.kes(T.v, T.f, np.where((T.kolW < .1) & (T.W[:, bi("Head")] < .5) & (np.abs(T.v[:, 0]) < .115 * o), np.minimum(T.v[:, 1] - (ny - .055 * o), (ny + .090 * o) - T.v[:, 1]), -1), T.W, T.n); q, fq, Wq, nq = K.en_buyuk(q, fq, Wq, nq); tek("ten", q + nrm(nq) * .0006, fq, np.tile(TEN, (len(q), 1)), Wq)


def say_yaz(ad):
    ag = {}
    for p in T.parca:
        if not np.isfinite(p["v"]).all(): print("SONLU DEĞİL", p["ad"], int((~np.isfinite(p["v"])).any(1).sum()))
        ag[p["ad"]] = ag.get(p["ad"], 0) + len(p["f"])
    print(ad, "üçgen", sum(ag.values()), sorted(ag.items(), key=lambda q: -q[1])[:24]); T.sade(HED)
    os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); T.yaz(ad + "_" + g, "ozgun"); print("YAZILDI", ad, g)
say_yaz("ss_metal_canavar")
print("BITTI ss_metal_canavar", g)
