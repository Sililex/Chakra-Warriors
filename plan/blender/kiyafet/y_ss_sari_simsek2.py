"""ss_sari_simsek: Kōsen Haori (m + f) — referanstan baştan (2026-12-28). Kaynak: refs/outfits_ss/all/minato_outfit/Minato_Costume.jpg + catalog.json.
  - PELERİN: beyaz, baldıra iner, önü açık, dirseğe kısa kol; dışa açılan yüksek yaka (içi lacivert); etekte çengelli KIRMIZI ALEVLER (koyu çizgili, üstünde kıvılcımlar), sırtta dikey kırmızı yazı
  - YEŞİL YELEK (beyaz fermuar, dikiş panelleri, yastıklı yaka), lacivert boğazlı içlik (ön kolda iki beyaz ip), bol lacivert pantolon, beyaz bacak sargısı, burnu açık bot (sss_bitir.py)
python y_ss_sari_simsek2.py <m|f>   sonra _tmp/kiyafet_bl/sss.sh"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, cv2, kit as K, yeni as Y, takim as TK
from kit import ss, nrm
from atolye import At
from scipy.ndimage import gaussian_filter1d as g1, gaussian_filter, map_coordinates
from scipy.spatial import cKDTree
g = sys.argv[1] if len(sys.argv) > 1 else "m"; T = Y.Terzi("ss_sari_simsek", g); o = T.o; j = T.j; AD = T.P.ad; bi = AD.index
UP, ON = np.array([0, 1.0, 0]), np.array([0, 0, 1.0])
TUR = np.array([.720, .765, .930]); LAC = np.array([.105, .115, .270]); TURK = TUR * .62; PANT = np.array([.070, .095, .330]); KIZ = np.array([.690, .060, .095]); CIZ = np.array([.110, .070, .110]); YES = np.array([.230, .390, .330]); SAR = np.array([.720, .770, .930])
MT = np.array([.760, .770, .800]); TEN = np.array([.9, .72, .58])
boya = lambda v, f, c, cu=.9, le=.03, ol=.16, yum=8, e0=.0016: TK.boya(v, f, c, cukur=cu, leke=le, olcek=ol, yum=yum, e0=e0)[:, :3]
kalca = j["Hips"][1]; uc = j["UpperChest"][1]; ny = j["Neck"][1]; zn = j["Neck"][2]; diz = j["LeftLowerLeg"][1]; ay = j["LeftFoot"][1]; gy = j["Chest"][1]
cz = (j["Hips"][2] + zn) / 2; agz = ay + .046 * o                                                     # agz: ninja sandaletinin ağzı (ayak_bak takar)
S = o / 1.1109; YM = lambda m_: kalca + (m_ - .995) * S                                                  # referanstan ölçülen yükseklik (metre) → bu beden
YB = lambda m_: ay + (m_ - .110) / (.564 - .110) * (diz - ay)                                           # diz altı ölçüsü
et = YB(.385); pa = YB(.335); bel = YM(1.045); BIL = .98; SU = YB(.205); OB = kalca + .04 * S; OH = .05 * S         # etek ucu, paça, kol ağzı, sargının altı
hw = lambda y: S * np.interp(y, [et, YM(.79), YM(.977), YM(1.33), YM(1.41)], np.array([.118, .080, .066, .054, .062]) * (1 if g == "m" else .90))      # açıklığın yarısı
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


# ================================================================ girdap (Uzumaki) arması: çizilir, işaretli uzaklığa çevrilir (−1..1, içi < 0)
def girdap_sdf(N=640, lw=.050):
    from PIL import Image as I_, ImageDraw as D_
    im = I_.new("L", (N, N), 0); dr = D_.Draw(im); c = N / 2; R = N * .47; w = max(2, int(N * lw))
    dr.ellipse([c - R + w / 2, c - R + w / 2, c + R - w / 2, c + R - w / 2], outline=255, width=w)
    th = np.linspace(0, 2.30 * 2 * np.pi, 900); r = (R - w * .9) * (th / th[-1]) ** .92; a = -th - .55 * np.pi             # merkezden dışa, dış halkaya kavuşur
    dr.line(list(zip(c + r * np.cos(a), c + r * np.sin(a))), fill=255, width=w, joint="curve"); dr.ellipse([c - w * .6, c - w * .6, c + w * .6, c + w * .6], fill=255)
    A = (np.array(im) > 127).astype(np.uint8); d = cv2.distanceTransform(1 - A, cv2.DIST_L2, 5) - cv2.distanceTransform(A, cv2.DIST_L2, 5); h = N / 2
    return lambda u, ww: map_coordinates(d / h, [c - ww * h, c + u * h], order=1, mode="nearest")
def arma_bas(vc, fc, Wc, sdf, c0, n, yukari, boy, renk, ad, pay=.0010, nbol=3):
    """armayı yüzeyin kendisinden keser: c0 merkez, n yüzey normali, yukari armanın üst yönü, boy yarı boy (o biriminde)"""
    nv = K.normaller(vc, fc); n = nrm(np.atleast_2d(n))[0]; X_ = nrm(np.cross(yukari, n)[None])[0]; Y_ = np.cross(n, X_); sz = boy * o
    d = vc - c0; u, ww, h = d @ X_ / sz, d @ Y_ / sz, d @ n
    ok = (np.abs(h) < .05 * o) & ((nv * n).sum(1) > .25) & (np.maximum(np.abs(u), np.abs(ww)) < 1.3); fq = fc[ok[fc].all(1)]
    uq0, F0 = np.unique(fq, return_inverse=True); vq, f1 = vc[uq0] + nv[uq0] * pay, F0.reshape(-1, 3)
    for _ in range(nbol): vq, f1 = K.bol(vq, f1)[:2]
    d = vq - c0; u, ww = d @ X_ / sz, d @ Y_ / sz; vv, ff = K.kes(vq, f1, -sdf(u, ww) * sz)[:2]
    uq, F2 = np.unique(ff, return_inverse=True); vv, ff = vv[uq], F2.reshape(-1, 3); vv = K.kenar_duz(vv, ff, sig=.0008)
    tek(ad, vv, ff, boya(vv, ff, renk, .4, .008, yum=3), kopya(vv, vc, Wc)); HED[ad] = 4000                    # düz parça: içe / yana bakan yüz yok (yaka ağzından bakınca görünmez)


# ================================================================ 1) KÖMÜR SİYAHI PANTOLON: düz paça, bedenden 8-11 mm (bol değil), baldırın ortasında biter
kb = T.govde_boru(j["LeftUpperLeg"][1] - .01, bel + .02, lambda y, A: .0085 * o, sark=.06)
def pay_p(y): return (.0092 + .0040 * ss(bel - .08, bel - .22, y) + .0130 * ss(diz + .16, pa + .04, y) - .0170 * ss(pa + .020 * o, pa, y)) * o
def alan_p(p): d, fi, w = T.Y.isaretli(p, 8); return Y.smin(d - pay_p(p[:, 1]), T.boru_uzak(p, kb), .008)
v, f = K.sdf_ag(alan_p, [-.30, pa - .04, -.22], [.30, bel + .03, .22], h=.0070, yum=1.3, duz=5); v, f = K.kes(v, f, bel - v[:, 1]); v, f = K.kes(v, f, v[:, 1] - pa); v, f = K.en_buyuk(v, f); v = K.kenar_duz(v, f)
n = K.normaller(v, f); x, y, z = v.T; ba = np.where(x > 0, 1, -1); YJ = [ay, diz, j["LeftUpperLeg"][1]]
lx = x - ba * np.interp(y, YJ, [abs(j["LeftFoot"][0]), abs(j["LeftLowerLeg"][0]), abs(j["LeftUpperLeg"][0])]); lz = z - np.interp(y, YJ, [j["LeftFoot"][2], j["LeftLowerLeg"][2], j["LeftUpperLeg"][2]]); an = np.arctan2(lx * ba, lz)   # 0 ön, + dış yan
h = .0040 * np.exp(-((y - pa - .060 * o) / (.040 * o)) ** 2) * np.sin((y - pa) / o * 100 + 1.3 * np.sin(an * 2 + ba) + .6 * np.sin(an * 3 + .4))   # duble paçanın üstünde yığılma
h += .0022 * np.exp(-((y - diz - .01) / .040) ** 2) * ss(.2, -.6, np.cos(an)) * np.sin((y - diz) * 80 + an * 1.4)                                 # diz arkası
h += .0012 * np.exp(-((y - diz - .02) / .05) ** 2) * ss(.3, .9, np.cos(an)) * np.sin((y - diz) * 60 + an * 2.1)                                   # diz önü
h += .0014 * ss(diz + .20 * o, kalca - .10 * o, y) * np.exp(-((an + .6) / .8) ** 2) * np.sin((y - .8 * lx * ba) / o * 85)                         # iç uylukta kasığa çapraz çekme
v = K.duzle(v + n * (h * o)[:, None], f, 1); Wp = K.agirlik(v, f, T.Y, T.W, 16); Wh = np.zeros_like(Wp); Wh[:, bi("Hips")] = 1; kb_ = ss(kalca - .035 * o, kalca + .025 * o, v[:, 1])[:, None]; Wp = Wp * (1 - kb_) + Wh * kb_
pv, pW, pf = v.copy(), Wp, f; Yp = K.Yuzey(v, f); V2, F2, src, ast = K.kenarla(v, f, .0030, .010, adim=3); tek("pant", V2, F2, np.where((ast > .6)[:, None], PANT * .70, boya(v, f, PANT, .8, .025, yum=12)[src]), Wp[src]); HED["pant"] = 5200
for sd, y_ in Y.YON.items():                                                                           # dış yan dikişi: paçadan kalçaya
    yy = np.linspace(pa + .100 * o, kalca - .02 * o, 120); a_, b_, c_ = j[sd + "Foot"], j[sd + "LowerLeg"], j[sd + "UpperLeg"]
    O = np.stack([np.interp(yy, [a_[1], b_[1], c_[1]], [a_[0], b_[0], c_[0]]), yy, np.interp(yy, [a_[1], b_[1], c_[1]], [a_[2], b_[2], c_[2]])], 1); dr = np.tile([y_ * 1.0, 0, 0], (len(yy), 1)); t_ = Yp.isin(O, dr, .3)[0]; ok = np.isfinite(t_)
    if ok.sum() < 20: print("PANT DİKİŞ YOK", sd); continue
    P = Y.yumusat(O[ok] + dr[ok] * t_[ok][:, None], 2.5); vv, ff = firca(Yp, P, uc_ince(P, .0010 * o), .0005); tek("dikis", vv, ff, PANT * .62, kopya(vv, pv, pW))

HED["dikis"] = 7000


# ================================================================ 3) CEKET: düz kesim, kalçanın ortasına iner; kollar bileğe kadar, hafif bol
B = T.govde_boru(et - .04, ny - .02 * o, lambda y, A: (.026 + .004 * ss(ny - .10 * o, uc, y) + .010 * ss(uc, kalca, y) + .012 * ss(kalca, YM(.80), y) + .034 * ss(YM(.90), et, y)) * o, sark=.05)
def kol_eks(p, sd):
    a, b, c = j[sd + "UpperArm"], j[sd + "LowerArm"], j[sd + "Hand"]; O = []
    for u, w in ((a, b), (b, c)): d = w - u; t = ((p - u) @ d) / (d @ d); O.append((t, p - u - np.clip(t, 0, 1)[:, None] * d))
    m = np.linalg.norm(O[0][1], axis=1) <= np.linalg.norm(O[1][1], axis=1)
    return np.where(m, np.minimum(O[0][0], 1), 1 + np.maximum(O[1][0], 0)), np.where(m[:, None], O[0][1], O[1][1])
def kol_r(t, r):
    da = np.linalg.norm(r, axis=1); alt = np.clip(-r[:, 1] / np.maximum(da, 1e-6), 0, 1)
    return (.054 + .008 * ss(.20, 1.0, t) + .006 * ss(.3, .95, t) * alt ** 1.6) * o
def terimler(p):
    d, fi, w = T.Y.isaretli(p, 8); kw = T.Y.al(T.kolW, fi, w); kab = d - .024 * o
    kab = np.where((kw > .5) & (kol_tmax(p) > BIL + .12), np.maximum(kab, .02), kab)                 # elin ötesi boş
    govde = Y.smin(kab, T.boru_uzak(p, B), .014); kol = np.full(len(p), 9.0)
    for sd, y_ in Y.YON.items():
        t, r = kol_eks(p, sd); da = np.linalg.norm(r, axis=1); k_ = np.where((p[:, 0] * y_ > .04) & (t > .05), da - kol_r(t, r), 9.0); k_ = np.where(t > BIL + .14, np.maximum(k_, .02), k_); kol = np.minimum(kol, k_)
    uz_ = d > .16 * o; return np.where(uz_ & (p[:, 1] > kalca), np.maximum(govde, .02), govde), np.where(uz_, np.maximum(kol, .02), kol)
def alan(p): gv, kl = terimler(p); return Y.smin(gv, kl, .034)
v, f = K.sdf_ag(alan, [-.80, et - .06, -.40], [.80, ny + .06 * o, .40], h=.0075, yum=1.5, duz=6); v, f = K.en_buyuk(v, f)
yk = ny + .008 * o; v, f = K.kes(v, f, (yk - v[:, 1]) - .50 * (v[:, 2] - zn))                         # boyun ağzı (Çin yakası buradan çıkar)
v, f = K.kes(v, f, v[:, 1] - et + .006 * o * np.maximum(-np.cos(np.arctan2(v[:, 0], v[:, 2] - cz)), 0) ** 1.5)   # etek: düz, arkada az uzun
for sd, y_ in Y.YON.items():
    t, d = T.kol_t(v, sd); v, f = K.kes(v, f, np.where((v[:, 0] * y_ > .200 * S) & (d < .150 * o), (BIL - t) * .2, .05))
v, f = K.en_buyuk(v, f); v = K.kenar_duz(v, f, sig=.005)
n = K.normaller(v, f); x, y, z = v.T; an = np.arctan2(x, z - cz); kolda = ss(.30, .70, kolW_al(v))
kt_ = kol_tmax(v); ka = np.arctan2(z, np.abs(x) - .3)
govde_k = .0060 * o * ss(kalca + .05, et, y) * np.sin(an * 7 + 1.3 * np.sin(an * 3 + .5))
govde_k += .0018 * o * np.exp(-((y - YM(1.09)) / (.05 * o)) ** 2) * ss(.9, 1.4, np.abs(an)) * np.sin(y / o * 100 + 2 * an)
kol_k = .0018 * o * ss(.35, .60, kt_) * np.sin(kt_ * 17 + 1.8 * np.sin(ka * 2 + .5)) * ss(.96, .80, kt_)
kol_k += .0013 * o * np.exp(-((kt_ - 1.0) / .14) ** 2) * np.sin(ka * 7 + 1.1) 
v = K.duzle(v + n * (govde_k * (1 - kolda) + kol_k * kolda)[:, None], f, 7)
W0 = K.agirlik(v, f, T.Y, T.W, 30); y = v[:, 1]
MK = [kalca, (j["Spine"][1] + gy) / 2, (gy + uc) / 2, (uc + ny) / 2]; Hg = np.zeros_like(W0)                 # gövde: ağırlık boyca yumuşak geçer, eğilince kumaş göğüs altında katlanmaz
for i_, q_ in enumerate(("Hips", "Spine", "Chest", "UpperChest")): Hg[:, bi(q_)] = np.interp(y, MK, np.eye(4)[i_])
km = (.85 * ss(uc + .06, uc - .03, y) * ss(kalca - .02 * o, kalca + .07 * o, y) * ss(.150 * o, .105 * o, np.abs(v[:, 0])) * (1 - kolda))[:, None]; W0 = W0 * (1 - km) + Hg * km
tt = np.clip((kalca - y) / (kalca - diz), 0, 1); onp = ss(-.01, .06, v[:, 2] - cz); wl = (ss(0, 1, tt) * (1 - onp) + ss(0, .42, tt) * onp) * .97; sg = ss(-.10, .10, v[:, 0]) * (1 - onp) + ss(-.045, .045, v[:, 0]) * onp; arka = ss(.03, -.10, v[:, 2] - cz); wd = ss(diz + .13, et + .04, y) * (.10 + .85 * arka); Hh = np.zeros_like(W0); Hh[:, bi("Hips")] = 1 - wl
for q_, s_ in (("Left", sg), ("Right", 1 - sg)): Hh[:, bi(q_ + "UpperLeg")] = wl * s_ * (1 - wd); Hh[:, bi(q_ + "LowerLeg")] = wl * s_ * wd
km = (ss(kalca - .02 * o, kalca - .09 * o, y) * (1 - kolda))[:, None]; W0 = W0 * (1 - km) + Hh * km
for sd, y_ in Y.YON.items():
    t, d = T.kol_t(v, sd); b_ = kolda * ss(.12, .36, t) * (v[:, 0] * y_ > .04); m = b_ > 1e-3                  # kol bandının bölgesi (t .38-.62) tamamen kola bağlı
    if not m.any(): continue
    Hk = np.zeros((m.sum(), W0.shape[1])); wq = ss(.62, 1.38, t[m]); Hk[:, bi(sd + "UpperArm")] = 1 - wq; Hk[:, bi(sd + "LowerArm")] = wq; W0[m] = W0[m] * (1 - b_[m, None]) + Hk * b_[m, None]
Ln = [l for l in K.donguler(f) if v[l][:, 1].mean() > uc]; P0 = v[max(Ln, key=lambda l: v[l][:, 1].mean())].copy()                                # boyun ağzı (önü açılmadan önce)
v, f, W0 = K.kes(v, f, np.where(v[:, 2] > cz, np.abs(v[:, 0]) - hw(v[:, 1]), .05), W0); v, f, W0 = K.en_buyuk(v, f, W0); v = K.kenar_duz(v, f, sig=.004)
kv, kW, kf = v.copy(), W0, f; Yc = K.Yuzey(v, f)
V2, F2, src, ast = K.kenarla(v, f, .0046, .046); c = boya(v, f, TUR, .85, .020, yum=12); tek("ceket", V2, F2, np.where(((ast > .02) & (v[src][:, 1] > ny - .06 * o) & (np.abs(v[src][:, 0]) < .13 * o))[:, None], LAC * .8, np.where((ast > .6)[:, None], TURK, c[src])), W0[src])
T.sade({"ceket": 11000}); SC = [q_ for q_ in T.parca if q_["ad"] == "ceket"][-1]                        # bant ve şeritler sadeleşmiş ağın kendisinden bölünür
print("ceket köşe", len(v), "sade", len(SC["f"]), "kenar döngüleri", [(len(l), v[l].mean(0).round(2).tolist()) for l in K.donguler(f)])

def ortulu_sil():
    """ceketin HER ZAMAN örttüğü pantolonun arka yarısı silinir (koşuda içinden taşmasın)"""
    sil = 0
    for p in T.parca:
        if p["ad"] != "pant": continue
        vp = p["v"]; m0 = (vp[:, 1] > et + .20 * o) & (vp[:, 1] < bel + .07 * o) & ((vp[:, 2] < cz) | (np.abs(vp[:, 0]) > hw(vp[:, 1]) + .050 * S)); ort = np.zeros(len(vp), bool); I = np.flatnonzero(m0)
        if len(I):
            d = vp[I] - np.c_[np.zeros(len(I)), vp[I, 1], np.full(len(I), cz)]; d[:, 1] = 0; r = np.linalg.norm(d, axis=1); d = d / np.maximum(r, 1e-6)[:, None]; ort[I] = np.isfinite(Yc.isin(vp[I] + d * .002, d, .14)[0])
            if (~ort).any() and ort.any(): dd = cKDTree(vp[~ort]).query(vp[ort])[0]; io = np.flatnonzero(ort); ort[io[dd < .025 * o]] = False
        m = ~ort[p["f"]].all(1); sil += int((~m).sum()); k = np.unique(p["f"][m]); yy = np.full(len(vp), -1); yy[k] = np.arange(len(k))
        for q in ("v", "n", "c", "W"):
            if p.get(q) is not None and len(p[q]) == len(vp): p[q] = p[q][k]
        p["f"] = yy[p["f"][m]]
    T.parca[:] = [p for p in T.parca if len(p["f"])]; print("ceketin örttüğü pantolon (arka) silindi", sil)
ortulu_sil()

kolt = j["LeftUpperArm"][1] - .160 * o
for s_ in (1, -1):
    yy = np.linspace(et + .43 * S, kolt, 180); O = np.c_[np.zeros(len(yy)), yy, np.full(len(yy), cz)]; dr = np.tile([s_ * 1.0, 0, 0], (len(yy), 1)); t_ = Yc.isin(O, dr, .6)[0]; ok = np.isfinite(t_) & (t_ < (.26 + .12 * ss(kalca, et, yy)) * o)
    if ok.sum() > 20: P = Y.yumusat(O[ok] + dr[ok] * t_[ok][:, None], 2.5); vv, ff = firca(Yc, P, uc_ince(P, .0010 * o), .0005); tek("dikis", vv, ff, TUR * .58, kopya(vv, kv, kW))


# ================================================================ 4) ALEVLER: açılmış kumaş üstünde çizilir, kumaşın kendisi alev çizgisinden bölünür (üste binen kat yok)
from PIL import Image, ImageDraw, ImageFont
def egri(P, n=14):
    """köşeleri keskin kalan parça içinde yumuşak eğri (Catmull-Rom)"""
    P = np.asarray(P, float); Q = np.r_[2 * P[:1] - P[1:2], P, 2 * P[-1:] - P[-2:-1]]; t = np.linspace(0, 1, n, endpoint=False)[:, None]; L = [.5 * (2 * Q[i] + (Q[i + 1] - Q[i - 1]) * t + (2 * Q[i - 1] - 5 * Q[i] + 4 * Q[i + 1] - Q[i + 2]) * t ** 2 + (3 * Q[i] - Q[i - 1] - 3 * Q[i + 1] + Q[i + 2]) * t ** 3) for i in range(1, len(P))]; return np.r_[np.concatenate(L), P[-1:]]
UCL = [[(0, .150), (.028, .178), (.036, .205), (.024, .238), (.026, .270), (.050, .305)],                      # her dizi iki sivri uç arası (metre; y etek ucundan)
       [(.050, .305), (.050, .272), (.070, .245), (.084, .212), (.080, .170), (.086, .142), (.104, .132), (.120, .144), (.116, .162), (.098, .166)],
       [(.098, .166), (.116, .180), (.138, .176)],
       [(.138, .176), (.142, .208), (.130, .240), (.150, .270), (.146, .302)],
       [(.146, .302), (.172, .272), (.180, .235), (.190, .205), (.188, .172), (.170, .170)],
       [(.170, .170), (.166, .150), (.180, .134), (.204, .140), (.216, .172), (.212, .215), (.226, .258), (.218, .322)],
       [(.218, .322), (.246, .280), (.250, .235), (.262, .195), (.284, .165)],
       [(.284, .165), (.298, .195), (.296, .225), (.322, .262)],
       [(.322, .262), (.318, .215), (.326, .175), (.340, .150)]]
DAM = [[(.090, .392), (.074, .372), (.082, .350), (.104, .330)], [(.104, .330), (.116, .350), (.098, .368), (.090, .392)], [(.268, .378), (.284, .358), (.276, .338), (.256, .322)], [(.256, .322), (.246, .344), (.264, .356), (.268, .378)]]
PXM = 2200; WR_, HR_ = .68, .46; im = Image.new("L", (int(WR_ * PXM), int(HR_ * PXM)), 0); dr_ = ImageDraw.Draw(im); px = lambda P: [(float(x_) * PXM, (HR_ - .03 - float(y__)) * PXM) for x_, y__ in P]
L1 = np.concatenate([egri(q_) for q_ in UCL]); L2 = np.c_[.68 - L1[::-1, 0], L1[::-1, 1] * np.interp(L1[::-1, 0], [0, .1, .34], [1, .93, 1])]; dr_.polygon(px(np.r_[[(0, -.03)], L1, L2, [(.68, -.03)]]), fill=255)
for k_ in (0, 2):
    D_ = np.concatenate([egri(DAM[k_]), egri(DAM[k_ + 1])]); dr_.polygon(px(D_), fill=255); dr_.polygon(px(np.c_[.70 - D_[:, 0], D_[:, 1] - .012]), fill=255)
A_ = (np.array(im) > 127).astype(np.uint8); ALV = gaussian_filter((cv2.distanceTransform(1 - A_, cv2.DIST_L2, 5) - cv2.distanceTransform(A_, cv2.DIST_L2, 5)) / PXM, 1.0)
def alev(p):
    yh = (p[:, 1] - et + .006 * o * np.maximum(-np.cos(np.arctan2(p[:, 0], p[:, 2] - cz)), 0) ** 1.5) / S; u = np.clip((np.abs(np.arctan2(p[:, 0], p[:, 2] - cz)) - .50) / (np.pi - .50), 0, 1) * .68
    q_ = map_coordinates(ALV, [(HR_ - .03 - yh) * PXM, u * PXM], order=1, mode="nearest"); return np.where(yh > HR_ - .04, .05, q_) * S
def orta_bol(v0, f0, H0, sec):
    """seçili üçgenleri kenar ortasından dörde böler, köşeleri oynatmaz"""
    fs = f0[sec]; e = np.sort(np.concatenate([fs[:, [0, 1]], fs[:, [1, 2]], fs[:, [2, 0]]]), 1); u, inv = np.unique(e, axis=0, return_inverse=True); inv = inv.ravel(); m = len(fs); a, b, c_ = len(v0) + inv[:m], len(v0) + inv[m:2 * m], len(v0) + inv[2 * m:]
    F = np.concatenate([np.stack([fs[:, 0], a, c_], 1), np.stack([a, fs[:, 1], b], 1), np.stack([c_, b, fs[:, 2]], 1), np.stack([a, b, c_], 1)]); return np.r_[v0, (v0[u[:, 0]] + v0[u[:, 1]]) / 2], np.r_[f0[~sec], F], np.r_[H0, (H0[u[:, 0]] + H0[u[:, 1]]) / 2]
sv, sf = SC["v"], SC["f"]; nn_ = SC["n"] if SC.get("n") is not None else K.normaller(sv, sf); TUM = np.c_[nn_, SC["c"][:, :3], SC["W"]]; gvd = kolW_al(sv) < .5
et_m = (gvd & (sv[:, 1] < et + .50 * S))[sf].all(1); UZ = (sv, sf[~et_m], TUM); v0, f0, H0 = sv, sf[et_m], TUM
for esk in (.009, .004): sd_ = alev(v0); v0, f0, H0 = orta_bol(v0, f0, H0, (np.abs(sd_[f0]).min(1) < esk) | (np.ptp(np.sign(sd_[f0]), axis=1) > 0))
CW_ = .0011 * S; H0 = np.c_[H0, alev(v0)]; vk, fk, Hk_ = K.kes(v0, f0, -CW_ - H0[:, -1], H0); v1, f1_, H1 = K.kes(v0, f0, H0[:, -1] + CW_, H0); vc_, fc_, Hc = K.kes(v1, f1_, CW_ - H1[:, -1], H1); vb_, fb_, Hb = K.kes(v1, f1_, H1[:, -1] - CW_, H1)
T.parca[:] = [q_ for q_ in T.parca if q_ is not SC]
for ad_, PR, rk in (("palto", [(vb_, fb_, Hb[:, :-1]), UZ], None), ("alev", [(vk, fk, Hk_[:, :-1])], KIZ), ("cizgi", [(vc_, fc_, Hc[:, :-1])], CIZ)):
    vv, ff, hh, n0 = [], [], [], 0
    for va, fa, Ha in PR: k, F = np.unique(fa, return_inverse=True); vv.append(va[k]); hh.append(Ha[k]); ff.append(F.reshape(-1, 3) + n0); n0 += len(k)
    vv, ff, hh = np.concatenate(vv), np.concatenate(ff), np.concatenate(hh); c_ = hh[:, 3:6] if rk is None else np.clip(rk * (hh[:, 3:6] / TUR).mean(1, keepdims=True), 0, 1) if ad_ == "alev" else np.tile(rk, (len(vv), 1)); tek(ad_, vv, ff, c_, hh[:, 6:], nrm(hh[:, :3])); HED[ad_] = 10 ** 7

# ---- sırtta dikey kırmızı yazı
FN = ImageFont.truetype("C:/Windows/Fonts/simsun.ttc", 310); YZ = "四代目火影"; im = Image.new("L", (400, 320 * len(YZ) + 40), 0); dr_ = ImageDraw.Draw(im)
for i_, h_ in enumerate(YZ): dr_.text((200, 180 + 320 * i_), h_, font=FN, fill=255, anchor="mm", stroke_width=9, stroke_fill=255)
A_ = (np.array(im) > 127).astype(np.uint8); YS = cv2.distanceTransform(1 - A_, cv2.DIST_L2, 5) - cv2.distanceTransform(A_, cv2.DIST_L2, 5); PB = .088 * S / 320; yu, sp = YM(1.335), im.size
m0 = ((kv[:, 2] < cz) & (np.abs(kv[:, 0]) < .075 * S) & (kv[:, 1] < yu + .02) & (kv[:, 1] > yu - sp[1] * PB - .02))[kf].all(1); uq, F0 = np.unique(kf[m0], return_inverse=True); vq, f1 = kv[uq] + K.normaller(kv, kf)[uq] * .0011, F0.reshape(-1, 3)
for _ in range(3): vq, f1 = K.bol(vq, f1)[:2]
vv, ff = K.kes(vq, f1, -map_coordinates(YS, [(yu - vq[:, 1]) / PB, 200 - vq[:, 0] / PB], order=1, mode="constant", cval=50.0) * PB)[:2]; k_, F2 = np.unique(ff, return_inverse=True); vv, ff = vv[k_], F2.reshape(-1, 3); tek("kanji", vv, ff, np.tile(KIZ, (len(vv), 1)), kopya(vv, kv, kW)); HED["kanji"] = 7000; print("yazı", len(ff))


# ================================================================ 5) YAKALAR: pelerinin dışa açılan yüksek yakası + yeleğin yastıklı yakası
bcn = P0[:, 2].mean(); ang = np.arctan2(P0[:, 0], P0[:, 2] - bcn); o_ = np.argsort(ang); P0, ang = P0[o_], ang[o_]
af = np.linspace(-np.pi, np.pi, 240, endpoint=False); BF = g1(np.stack([np.interp(af, ang, P0[:, k], period=2 * np.pi) for k in range(3)], 1), 2.0, axis=0, mode="wrap")
on_h = (af > 0) & (af < 1.5); G0_ = min(float(np.interp(hw(ny) - .002, np.maximum.accumulate(BF[on_h, 0]), af[on_h])), 1.05); print("yaka açısı", round(G0_, 2))
bas = T.v[(T.v[:, 1] > ny - .03) & (T.v[:, 1] < YM(1.58)) & (np.abs(T.v[:, 0]) < .13) & (T.kolW < .1)]; ba_, br_ = np.arctan2(bas[:, 0], bas[:, 2] - bcn), np.hypot(bas[:, 0], bas[:, 2] - bcn)
def yaka(ad, G0, ice, dip, ust_y, ac, on_ac, KY, dis_r, ic_r, dalga=0.0, pay=.012, arka=None):
    NA_Y, NT = 124, 13; s_ = .5 - .5 * np.cos(np.pi * np.linspace(0, 1, NA_Y)); th = G0 + s_ * (2 * np.pi - 2 * G0); aa = (th + np.pi) % (2 * np.pi) - np.pi; ab = np.abs(aa); tq = np.linspace(0, 1, NT); on = ss(G0 + 1.0, G0, ab)
    B0 = np.stack([np.interp(aa, af, BF[:, k], period=2 * np.pi) for k in range(3)], 1); r_ = nrm(np.c_[B0[:, 0], np.zeros(NA_Y), B0[:, 2] - bcn]); B0 = B0 - r_ * ice * o - UP * dip * o; rad = nrm(r_ + np.c_[np.sign(B0[:, 0]) * on * .6, np.zeros(NA_Y), np.zeros(NA_Y)])
    UY = ust_y(ab, on); hgt = (UY - B0[:, 1])[:, None] * tq[None]; r0 = np.hypot(B0[:, 0], B0[:, 2] - bcn); need = np.zeros((NA_Y, NT))
    for i_ in range(NA_Y):
        m_a = np.abs((ba_ - aa[i_] + np.pi) % (2 * np.pi) - np.pi) < .22
        for k_ in range(NT): m_ = m_a & (np.abs(bas[:, 1] - B0[i_, 1] - hgt[i_, k_]) < .012); need[i_, k_] = br_[m_].max() + pay * o - r0[i_] if m_.any() else -1
    ofs = np.maximum((ac + on_ac * on)[:, None] * tq[None] ** 1.4 * o, np.minimum(need, .050 * o)); ofs = np.maximum.accumulate(ofs, 1); ofs[:, 0] = np.minimum(ofs[:, 0], .002); ofs = g1(g1(ofs, 7, axis=0, mode="nearest"), 1.2, axis=1, mode="nearest"); db = dalga * o * np.abs(np.sin(np.pi * 3 * tq))[None]
    prof = np.concatenate([np.stack([ofs + KY * o / 2 + db, hgt], 2), np.stack([ofs - KY * o / 2 - db, hgt], 2)[:, ::-1]], 1)
    yav, yaf, _ = Y.supur(B0, rad, np.tile(UP, (NA_Y, 1)), prof, False); m_ = prof.shape[1]; pi_ = np.arange(len(yav)) % m_; ic_y = pi_ >= NT; thh = np.r_[tq, tq[::-1]][pi_]
    Wb = kopya(np.repeat(B0, m_, 0), kv, kW); Wn = np.zeros_like(Wb); Wn[:, bi("Neck")] = .40; Wn[:, bi("UpperChest")] = .60; Wy = Wb * (1 - .75 * thh[:, None]) + Wn * .75 * thh[:, None]; Wy = Wy / Wy.sum(1, keepdims=True); cy = np.where(ic_y[:, None], ic_r, boya(yav, yaf, dis_r, .7, .015, yum=4))
    if arka is not None: yav, yaf, h_ = K.kes(yav, yaf, yav[:, 2] - arka, np.c_[cy, Wy]); cy, Wy = h_[:, :3], h_[:, 3:]
    tek(ad, yav, yaf, cy, Wy); HED[ad] = 10 ** 7
yaka("yaka", G0_, 0, .010, lambda ab, on: YM(1.538) + .004 * S * ss(1.2, 2.6, ab), .026, .046, .0050, TUR, LAC, pay=.022)
yaka("yelekyaka", .80, .017, .030, lambda ab, on: YM(1.492) + .006 * S * ss(1.0, 2.4, ab) - .010 * S * on, .006, .006, .0085, YES, YES * .8, .0022, .006, arka=bcn + .004)


# ================================================================ 6) YEŞİL YELEK (yalnız önü: arkası pelerinin altında) + beyaz fermuar + dikiş panelleri
BY = T.govde_boru(YM(.95), ny - .03 * o, lambda y, A: (.0125 + .004 * ss(gy, kalca, y)) * o, sark=.04)
v, f = K.sdf_ag(lambda p: Y.smin(T.Y.isaretli(p, 8)[0] - .0130 * o, T.boru_uzak(p, BY), .012), [-.17, YM(.93), cz - .02], [.17, ny + .05 * o, .26], h=.0060, yum=1.5, duz=6)
XM_ = lambda y: S * np.interp(y, [YM(1.06), YM(1.20), YM(1.36), YM(1.43)], [.150, .125, .108, .095])
for s_ in (lambda q: q[:, 1] - YM(.977), lambda q: YM(1.425) - .10 * np.abs(q[:, 0]) * -1 - q[:, 1], lambda q: XM_(q[:, 1]) - np.abs(q[:, 0]), lambda q: q[:, 2] - cz - .012): v, f = K.kes(v, f, s_(v))
v, f = K.en_buyuk(v, f); v = K.kenar_duz(v, f, sig=.005); yv_, yf_ = v, f; Yv_ = K.Yuzey(v, f); yW = K.agirlik(v, f, T.Y, T.W, 20); V2, F2, src, ast = K.kenarla(v, f, .0046, .010, adim=4); tek("yelek", V2, F2, np.where((ast > .6)[:, None], YES * .55, boya(v, f, YES, .9, .05, ol=.05, yum=5)[src]), yW[src]); HED["yelek"] = 4200
def yel_at(x, y):
    x, y = np.broadcast_arrays(np.asarray(x, float), np.asarray(y, float)); O = np.c_[x, y, np.full(len(x), .6)]; t_ = Yv_.isin(O, np.tile(-ON, (len(x), 1)), .9)[0]; k = np.isfinite(t_); return O[k] - ON * t_[k][:, None]
yy = np.linspace(YM(.980), YM(1.422), 160); vv, ff, _ = Y.serit(Yv_, Y.yumusat(yel_at(np.zeros(160), yy), 2.0), .0120 * S, .0026, yuk=.0008, yum=2.0, adim=.004); tek("fermuar", vv, ff, boya(vv, ff, TUR * 1.05, .3, .01, yum=2), kopya(vv, yv_, yW))
vv, ff = At.dikis(yv_, yf_, yel_at(np.zeros(160), yy), False, .0050, .0034, .0009, .0032); tek("dikis", vv, ff, TUR * .55, kopya(vv, yv_, yW)); HED["fermuar"] = 1800
xx = np.linspace(-.125, .125, 70) * S; dikisler = [(xx, np.full(70, YM(1.064))), (xx * .8, np.full(70, YM(1.330)))]
for s_ in (1, -1): dikisler += [(s_ * S * np.interp(np.linspace(0, 1, 70), [0, .55, .70, 1], [.046, .044, .058, .060]), np.linspace(YM(1.326), YM(1.068), 70)), (np.full(70, s_ * .0092 * S), np.linspace(YM(.982), YM(1.42), 70))]
for x_, y__ in dikisler: P = Y.yumusat(yel_at(x_, y__), 2.0); vv, ff = firca(Yv_, P, uc_ince(P, .0012 * S), .0006); tek("dikis", vv, ff, YES * .40, kopya(vv, yv_, yW))
for s_ in (1, -1):
    q, nq = At.at(Yv_, yel_at(np.array([s_ * .052 * S]), np.array([YM(1.334)])) + ON * .02, -ON, .06); vv, ff = Y.kutu(q[0] + ON * .0015, np.array([1.0, 0, 0]), UP, ON, .0060 * S, .0085 * S, .0022, .0014); tek("toka", vv, ff, np.tile(KIZ, (len(vv), 1)), np.repeat(kopya(q[:1], yv_, yW), len(vv), 0))


# ================================================================ 7) LACİVERT İÇLİK: kollar (ön kolda iki beyaz ip) + boğaz
def alan_k(p): d, fi, w = T.Y.isaretli(p, 8); return np.where((np.abs(p[:, 0]) > .10 * o) & (T.Y.al(T.kolW, fi, w) > .3), d - (.0065 + .0030 * ss(1.55, 1.90, kol_tmax(p))) * o, .02)
v, f = K.sdf_ag(alan_k, [-.80, j["LeftHand"][1] - .06, -.25], [.80, uc + .16, .25], h=.0062, yum=1.2, duz=5)
for sd, y_ in Y.YON.items(): t, d = T.kol_t(v, sd); v, f = K.kes(v, f, np.where(v[:, 0] * y_ > 0, np.minimum(1.93 - t, t - .55), .05))
v, f = K.en_buyuk(v, f); v = K.kenar_duz(v, f, sig=.004); kt_ = kol_tmax(v); ka = np.arctan2(v[:, 2], np.abs(v[:, 0]) - .3); v = K.duzle(v + K.normaller(v, f) * (.0024 * o * np.sin(kt_ * 40 + 2.0 * np.sin(ka * 2 + .4)) * (.5 + .5 * np.sin(ka + kt_ * 5)) * ss(1.90, 1.80, kt_))[:, None], f, 2)
kWk = K.agirlik(v, f, T.Y, T.W, 12); V2, F2, src, ast = K.kenarla(v, f, .0030, .010, adim=4); tek("ic", V2, F2, np.where((ast > .6)[:, None], LAC * .6, boya(v, f, LAC, .8, .02, yum=6)[src]), kWk[src])
KL = np.linalg.norm(j["LeftHand"] - j["LeftLowerArm"]); vq = v + K.normaller(v, f) * .0014
for t0 in (1.33, 1.85):
    tt_ = (kol_tmax(vq) - t0) * KL; vv, ff, hh = K.kes(vq, f, tt_ + .0032 * S, np.c_[kWk, tt_]); vv, ff, hh = K.kes(vv, ff, .0032 * S - hh[:, -1], hh); k_, F = np.unique(ff, return_inverse=True); vv, hh, ff = vv[k_], hh[k_, :-1], F.reshape(-1, 3); vv = K.kenar_duz(vv, ff, sig=.004); V2, F2, src, ast = K.kenarla(vv, ff, .0020, .003, adim=2); tek("ip", V2, F2, np.tile(SAR, (len(V2), 1)), hh[src])
HED["ip"] = 2600
mi = ((T.kolW < .4) & (np.abs(T.v[:, 0]) < .14 * o) & (T.v[:, 1] > ny - .12 * o) & (T.v[:, 1] < ny + .12 * o))[T.f].all(1); ui, fi_ = np.unique(T.f[mi], return_inverse=True); vi, fi_, Wi, ni = K.bol(T.v[ui], fi_.reshape(-1, 3), T.W[ui], T.n[ui])
vi, fi_, Wi, ni = K.kes(vi, fi_, np.minimum(ny + .050 * S - .38 * (vi[:, 2] - zn) - vi[:, 1], vi[:, 1] - (ny - .085 * o)), Wi, ni); vi, fi_, Wi, ni = K.en_buyuk(vi, fi_, Wi, ni); vi = K.duzle(vi + nrm(ni) * .0036 * o, fi_, 4); vi = K.kenar_duz(vi, fi_, sig=.005)
V2, F2, src, ast = K.kenarla(vi, fi_, .0026, .006, adim=3); tek("ic", V2, F2, np.where((ast > .6)[:, None], LAC * .6, boya(vi, fi_, LAC * 1.15, .5, .01, yum=4)[src]), Wi[src]); HED["ic"] = 3600


# ================================================================ 8) BEYAZ BACAK SARGISI: paçanın içinden bota
v, f = K.sdf_ag(lambda p: T.Y.isaretli(p, 8)[0] - .0060 * o, [-.30, SU - .02, -.22], [.30, pa + .05, .22], h=.0055, yum=1.0, duz=4); v, f = K.kes(v, f, v[:, 1] - SU); v, f = K.kes(v, f, pa + .035 * o - v[:, 1]); v, f = K.en_buyuk(v, f, en_az=.4); sW = K.agirlik(v, f, T.Y, T.W, 10); Ysr = K.Yuzey(v, f)
V2, F2, src, ast = K.kenarla(v, f, .0026, .005, adim=4); tek("sargi", V2, F2, boya(v, f, SAR, .7, .03, yum=4)[src], sW[src]); HED["sargi"] = 2400
for sd, y_ in Y.YON.items():
    a_, b_ = j[sd + "Foot"], j[sd + "LowerLeg"]
    for eg, tur, yb, f0_ in ((1, 3.2, 0, .3), (-1, 2.1, .012, 1.7)):
        th = np.linspace(0, 2 * np.pi * tur, 150); yy = SU + .006 + yb + (pa + .020 * o - SU - .008 - yb) * th / th[-1]; k = (yy - a_[1]) / (b_[1] - a_[1]); O = a_ + k[:, None] * (b_ - a_); dr = np.c_[np.cos(eg * th + f0_), np.zeros(150), np.sin(eg * th + f0_)]; t_ = Ysr.isin(O, dr, .12)[0]; ok = np.isfinite(t_)
        if ok.sum() < 20: print("SARGI YOK", sd); continue
        P = Y.yumusat(O[ok] + dr[ok] * t_[ok][:, None], 1.5); vv, ff = firca(Ysr, P, uc_ince(P, .0011 * S), .0006); tek("dikis", vv, ff, SAR * .40, kopya(vv, v, sW))
HED["dikis"] = 9000


# ================================================================ 13) TEN: boyun + bilekler
tv, tf, tW = [], [], []
t, _ = T.kol_t(T.v, "Left"); tR, _ = T.kol_t(T.v, "Right")
for s_ in (np.where((T.v[:, 0] > .05) & (T.kolW > .3), np.minimum(t - 1.78, 1.99 - t), -1), np.where((T.v[:, 0] < -.05) & (T.kolW > .3), np.minimum(tR - 1.78, 1.99 - tR), -1), np.where((T.kolW < .1) & (T.W[:, bi("Head")] < .5) & (np.abs(T.v[:, 0]) < .115 * o), np.minimum(T.v[:, 1] - ny, (ny + .090 * o) - T.v[:, 1]), -1)):
    q, fq, Wq, nq = K.kes(T.v, T.f, s_, T.W, T.n); q, fq, Wq, nq = K.en_buyuk(q, fq, Wq, nq); tv.append(q + nrm(nq) * .0006); tf.append(fq + sum(len(x_) for x_ in tv[:-1])); tW.append(Wq)
tv, tf, tW = np.concatenate(tv), np.concatenate(tf), np.concatenate(tW); tek("ten", tv, tf, np.tile(TEN, (len(tv), 1)), tW)


def say_yaz(ad):
    ag = {}
    for p in T.parca:
        if not np.isfinite(p["v"]).all(): print("SONLU DEĞİL", p["ad"], int((~np.isfinite(p["v"])).any(1).sum()))
        ag[p["ad"]] = ag.get(p["ad"], 0) + len(p["f"])
    print(ad, "üçgen", sum(ag.values()), sorted(ag.items(), key=lambda q: -q[1])[:24]); T.sade(HED)
    os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); T.yaz(ad + "_" + g, "ozgun"); print("YAZILDI", ad, g)
say_yaz("ss_sari_simsek")
print("BITTI ss_sari_simsek", g)
