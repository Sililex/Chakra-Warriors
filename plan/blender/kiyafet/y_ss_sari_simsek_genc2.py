"""ss_sari_simsek_genc: Kōsen Wakate (m + f) — referanstan baştan (2026-12-28). Kaynak: refs/outfits_ss/all/minato_outfit_genin_ver/Minato_Genin.png + catalog.json.
  - ÖNÜ AÇIK CEKET: açık lila-gri, düz bol kesim, uyluğun üstüne iner; eteğinde lacivert bant, omuzdan kol ağzına çift lacivert şerit, eğik cepler, iki kenarda fermuar
  - DİK YAKA: lacivert, dışa açılır. İçte gri tişört üstünde siyah FİLE, mavi boyun biyesi
  - MAVİ PANTOLON: kemerli, baldırda toplanıp büzülür; uzun açık burunlu lacivert bot; sol arkada küçük kahverengi kese
python y_ss_sari_simsek_genc2.py <m|f>   sonra _tmp/kiyafet_bl/ssg.sh"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, cv2, kit as K, yeni as Y, takim as TK
from kit import ss, nrm
from atolye import At
from scipy.ndimage import gaussian_filter1d as g1, map_coordinates
from scipy.spatial import cKDTree
g = sys.argv[1] if len(sys.argv) > 1 else "m"; T = Y.Terzi("ss_sari_simsek_genc", g); o = T.o; j = T.j; AD = T.P.ad; bi = AD.index
UP, ON = np.array([0, 1.0, 0]), np.array([0, 0, 1.0])
TUR = np.array([.640, .695, .880]); LAC = np.array([.180, .185, .350]); TURK = LAC * .85; PANT = np.array([.085, .285, .560]); FIL = np.array([.045, .038, .060]); IC = np.array([.375, .385, .510]); KESE = np.array([.40, .235, .14])
MT = np.array([.760, .770, .800]); TEN = np.array([.9, .72, .58])
boya = lambda v, f, c, cu=.9, le=.03, ol=.16, yum=8, e0=.0016: TK.boya(v, f, c, cukur=cu, leke=le, olcek=ol, yum=yum, e0=e0)[:, :3]
kalca = j["Hips"][1]; uc = j["UpperChest"][1]; ny = j["Neck"][1]; zn = j["Neck"][2]; diz = j["LeftLowerLeg"][1]; ay = j["LeftFoot"][1]; gy = j["Chest"][1]
cz = (j["Hips"][2] + zn) / 2; agz = ay + .046 * o                                                     # agz: ninja sandaletinin ağzı (ayak_bak takar)
S = o / 1.1109; YM = lambda m_: kalca + (m_ - .995) * S                                                  # referanstan ölçülen yükseklik (metre) → bu beden
et = YM(.835); BH = .040 * S; OB = kalca + .10 * S; OH = .05 * S                                       # etek ucu, etek bandının boyu
bel = YM(1.050); pa = ay + .60 * (diz - ay); BIL = 1.86                                                 # pantolon ucu; kol ağzı
hw = lambda y: S * np.interp(y, [YM(.835), YM(1.03), YM(1.25), YM(1.40)], np.array([.078, .066, .062, .060]) * (1 if g == "m" else np.array([.95, .92, .88, .80])))      # ceketin açıklığının yarısı
boyun_s = lambda p: ny + .012 * S - .50 * (p[:, 2] - zn) - p[:, 1]                                       # tişörtün boyun düzleminin altı > 0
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
def pay_p(y): return (.0095 + .0050 * ss(bel - .08, bel - .24, y) + .0100 * ss(diz + .14, pa + .05, y) - .0170 * ss(pa + .022 * o, pa, y)) * o
def alan_p(p): d, fi, w = T.Y.isaretli(p, 8); return Y.smin(d - pay_p(p[:, 1]), T.boru_uzak(p, kb), .008)
v, f = K.sdf_ag(alan_p, [-.30, pa - .04, -.22], [.30, bel + .03, .22], h=.0070, yum=1.3, duz=5); v, f = K.kes(v, f, bel - v[:, 1]); v, f = K.kes(v, f, v[:, 1] - pa); v, f = K.en_buyuk(v, f); v = K.kenar_duz(v, f)
n = K.normaller(v, f); x, y, z = v.T; ba = np.where(x > 0, 1, -1); YJ = [ay, diz, j["LeftUpperLeg"][1]]
lx = x - ba * np.interp(y, YJ, [abs(j["LeftFoot"][0]), abs(j["LeftLowerLeg"][0]), abs(j["LeftUpperLeg"][0])]); lz = z - np.interp(y, YJ, [j["LeftFoot"][2], j["LeftLowerLeg"][2], j["LeftUpperLeg"][2]]); an = np.arctan2(lx * ba, lz)   # 0 ön, + dış yan
h = .0055 * np.exp(-((y - pa - .072 * o) / (.040 * o)) ** 2) * np.sin((y - pa) / o * 95 + 1.3 * np.sin(an * 2 + ba) + .6 * np.sin(an * 3 + .4))   # duble paçanın üstünde yığılma
h += .0022 * np.exp(-((y - diz - .01) / .040) ** 2) * ss(.2, -.6, np.cos(an)) * np.sin((y - diz) * 80 + an * 1.4)                                 # diz arkası
h += .0012 * np.exp(-((y - diz - .02) / .05) ** 2) * ss(.3, .9, np.cos(an)) * np.sin((y - diz) * 60 + an * 2.1)                                   # diz önü
h += .0014 * ss(diz + .20 * o, kalca - .10 * o, y) * np.exp(-((an + .6) / .8) ** 2) * np.sin((y - .8 * lx * ba) / o * 85)                         # iç uylukta kasığa çapraz çekme
v = K.duzle(v + n * (h * o)[:, None], f, 1); Wp = K.agirlik(v, f, T.Y, T.W, 16); Wh = np.zeros_like(Wp); Wh[:, bi("Hips")] = 1; kb_ = ss(kalca - .035 * o, kalca + .025 * o, v[:, 1])[:, None]; Wp = Wp * (1 - kb_) + Wh * kb_
pv, pW, pf = v.copy(), Wp, f; Yp = K.Yuzey(v, f); V2, F2, src, ast = K.kenarla(v, f, .0030, .010, adim=3); tek("pant", V2, F2, np.where((ast > .6)[:, None], PANT * .70, boya(v, f, PANT, .8, .025, yum=12)[src]), Wp[src]); HED["pant"] = 5200
for sd, y_ in Y.YON.items():                                                                           # dış yan dikişi: paçadan kalçaya
    yy = np.linspace(pa + .110 * o, kalca - .02 * o, 120); a_, b_, c_ = j[sd + "Foot"], j[sd + "LowerLeg"], j[sd + "UpperLeg"]
    O = np.stack([np.interp(yy, [a_[1], b_[1], c_[1]], [a_[0], b_[0], c_[0]]), yy, np.interp(yy, [a_[1], b_[1], c_[1]], [a_[2], b_[2], c_[2]])], 1); dr = np.tile([y_ * 1.0, 0, 0], (len(yy), 1)); t_ = Yp.isin(O, dr, .3)[0]; ok = np.isfinite(t_)
    if ok.sum() < 20: print("PANT DİKİŞ YOK", sd); continue
    P = Y.yumusat(O[ok] + dr[ok] * t_[ok][:, None], 2.5); vv, ff = firca(Yp, P, uc_ince(P, .0010 * o), .0005); tek("dikis", vv, ff, PANT * .62, kopya(vv, pv, pW))

v, f = K.sdf_ag(lambda p: alan_p(p) - .0022 * o, [-.30, YM(1.0), -.22], [.30, bel + .02, .22], h=.0045, yum=1.2, duz=5); v, f = K.kes(v, f, v[:, 1] - YM(1.018)); v, f = K.kes(v, f, bel + .002 * S - v[:, 1]); v, f = K.en_buyuk(v, f)      # kemer
V2, F2, src, ast = K.kenarla(v, f, .0026, .005, adim=4); cW = kopya(v, pv, pW); tek("pant", V2, F2, np.where((ast > .6)[:, None], PANT * .6, boya(v, f, PANT * .92, .6, .02, yum=4)[src]), cW[src])
HED["dikis"] = 7000


# ================================================================ 3) CEKET: düz kesim, kalçanın ortasına iner; kollar bileğe kadar, hafif bol
B = T.govde_boru(et - .04, ny - .02 * o, lambda y, A: (.014 + .004 * ss(ny - .10 * o, uc, y) + .024 * ss(gy + .05, YM(.96), y) + (.014 * ss(uc, gy, y) if g == "f" else 0)) * o, sark=.05)
def kol_eks(p, sd):
    a, b, c = j[sd + "UpperArm"], j[sd + "LowerArm"], j[sd + "Hand"]; O = []
    for u, w in ((a, b), (b, c)): d = w - u; t = ((p - u) @ d) / (d @ d); O.append((t, p - u - np.clip(t, 0, 1)[:, None] * d))
    m = np.linalg.norm(O[0][1], axis=1) <= np.linalg.norm(O[1][1], axis=1)
    return np.where(m, np.minimum(O[0][0], 1), 1 + np.maximum(O[1][0], 0)), np.where(m[:, None], O[0][1], O[1][1])
def kol_r(t, r):
    da = np.linalg.norm(r, axis=1); alt = np.clip(-r[:, 1] / np.maximum(da, 1e-6), 0, 1)
    return (.045 + .007 * ss(.20, 1.10, t) + .003 * ss(1.1, 1.8, t) + .005 * ss(.8, 1.8, t) * alt ** 2) * o
def terimler(p):
    d, fi, w = T.Y.isaretli(p, 8); kw = T.Y.al(T.kolW, fi, w); kab = d - (.013 - .002 * ss(.6, .9, kw)) * o
    kab = np.where((kw > .5) & (kol_tmax(p) > BIL + .10), np.maximum(kab, .02), kab)                 # elin ötesi boş
    govde = Y.smin(kab, T.boru_uzak(p, B), .014); kol = np.full(len(p), 9.0)
    for sd, y_ in Y.YON.items():
        t, r = kol_eks(p, sd); da = np.linalg.norm(r, axis=1); k_ = np.where((p[:, 0] * y_ > .04) & (t > .05), da - kol_r(t, r), 9.0); k_ = np.where(t > BIL + .12, np.maximum(k_, .02), k_); kol = np.minimum(kol, k_)
    uz_ = d > .11 * o; return np.where(uz_, np.maximum(govde, .02), govde), np.where(uz_, np.maximum(kol, .02), kol)      # bedenden uzakta havada parça kalmasın
def alan(p): gv, kl = terimler(p); return Y.smin(gv, kl, .034)
v, f = K.sdf_ag(alan, [-.80, et - .06, -.40], [.80, ny + .06 * o, .40], h=.0075, yum=1.5, duz=6); v, f = K.kes(v, f, .28 - v[:, 2]); v, f = K.en_buyuk(v, f)                  # havada kalan parça atılır
yk = ny + .004 * o; v, f = K.kes(v, f, (yk - v[:, 1]) - .35 * (v[:, 2] - zn))                         # boyun ağzı (Çin yakası buradan çıkar)
v, f = K.kes(v, f, v[:, 1] - et + .006 * o * np.maximum(-np.cos(np.arctan2(v[:, 0], v[:, 2] - cz)), 0) ** 1.5)   # etek: düz, arkada az uzun
for sd, y_ in Y.YON.items():
    t, d = T.kol_t(v, sd); v, f = K.kes(v, f, np.where((v[:, 0] * y_ > .1) & (d < .150 * o), (BIL - t) * .2, .05))
v, f = K.en_buyuk(v, f); v = K.kenar_duz(v, f, sig=.005)
n = K.normaller(v, f); x, y, z = v.T; an = np.arctan2(x, z - cz); kolda = ss(.30, .70, kolW_al(v))
kt_ = kol_tmax(v); ka = np.arctan2(z, np.abs(x) - .3)
govde_k = .0024 * o * ss(kalca + .06, YM(.90), y) * np.sin(an * 7 + 1.2 * np.sin(an * 3)) * ss(et, et + .05, y)
govde_k += .0016 * o * np.exp(-((y - kalca - .09 * o) / (.05 * o)) ** 2) * ss(.9, 1.4, np.abs(an)) * np.sin(y / o * 110 + 2 * an)
kol_k = .0036 * o * ss(.45, .80, kt_) * np.sin(kt_ * 19 + 1.8 * np.sin(ka * 2 + .5)) * (.5 + .5 * np.sin(ka + kt_ * 4)) * ss(1.80, 1.55, kt_)
kol_k += .0013 * o * np.exp(-((kt_ - 1.0) / .14) ** 2) * np.sin(ka * 7 + 1.1) 
v = K.duzle(v + n * (govde_k * (1 - kolda) + kol_k * kolda)[:, None], f, 7)
W0 = K.agirlik(v, f, T.Y, T.W, 30); y = v[:, 1]
MK = [kalca, (j["Spine"][1] + gy) / 2, (gy + uc) / 2, (uc + ny) / 2]; Hg = np.zeros_like(W0)                 # gövde: ağırlık boyca yumuşak geçer, eğilince kumaş göğüs altında katlanmaz
for i_, q_ in enumerate(("Hips", "Spine", "Chest", "UpperChest")): Hg[:, bi(q_)] = np.interp(y, MK, np.eye(4)[i_])
km = (.85 * ss(uc + .06, uc - .03, y) * ss(kalca - .02 * o, kalca + .07 * o, y) * ss(.150 * o, .105 * o, np.abs(v[:, 0])) * (1 - kolda))[:, None]; W0 = W0 * (1 - km) + Hg * km
tt = np.clip((kalca - y) / max(.05, kalca - et), 0, 1); wl = np.minimum(tt * 1.6, 1) * (.62 + .35 * ss(.045, .115, np.abs(v[:, 0]))); sg = ss(-.075, .075, v[:, 0]); Hh = np.zeros_like(W0); Hh[:, bi("Hips")] = 1 - wl; Hh[:, bi("LeftUpperLeg")] = wl * sg; Hh[:, bi("RightUpperLeg")] = wl * (1 - sg)
km = (ss(kalca - .04 * o, kalca - .10 * o, y) * (1 - kolda))[:, None]; W0 = W0 * (1 - km) + Hh * km
for sd, y_ in Y.YON.items():
    t, d = T.kol_t(v, sd); b_ = kolda * ss(.12, .36, t) * (v[:, 0] * y_ > .04); m = b_ > 1e-3                  # kol bandının bölgesi (t .38-.62) tamamen kola bağlı
    if not m.any(): continue
    Hk = np.zeros((m.sum(), W0.shape[1])); wq = ss(.62, 1.38, t[m]); Hk[:, bi(sd + "UpperArm")] = 1 - wq; Hk[:, bi(sd + "LowerArm")] = wq; W0[m] = W0[m] * (1 - b_[m, None]) + Hk * b_[m, None]
Ln = [l for l in K.donguler(f) if v[l][:, 1].mean() > uc]; P0 = v[max(Ln, key=lambda l: v[l][:, 1].mean())].copy()                                # boyun ağzı (önü açılmadan önce)
v, f, W0 = K.kes(v, f, np.where(v[:, 2] > cz, np.abs(v[:, 0]) - hw(v[:, 1]), .05), W0); v, f, W0 = K.en_buyuk(v, f, W0); v = K.kenar_duz(v, f, sig=.004)
kv, kW, kf = v.copy(), W0, f; Yc = K.Yuzey(v, f)
V2, F2, src, ast = K.kenarla(v, f, .0046, .046); c = boya(v, f, TUR, .85, .020, yum=12); tek("ceket", V2, F2, np.where((ast > .6)[:, None], TURK, c[src]), W0[src])
T.sade({"ceket": 10000}); SC = [q_ for q_ in T.parca if q_["ad"] == "ceket"][-1]                        # bant ve şeritler sadeleşmiş ağın kendisinden bölünür
print("ceket köşe", len(v), "sade", len(SC["f"]), "kenar döngüleri", [(len(l), v[l].mean(0).round(2).tolist()) for l in K.donguler(f)])

def ortulu_sil():
    """ceketin HER ZAMAN örttüğü pantolonun arka yarısı silinir (koşuda içinden taşmasın)"""
    sil = 0
    for p in T.parca:
        if p["ad"] != "pant": continue
        vp = p["v"]; m0 = (vp[:, 1] > et + .07 * o) & (vp[:, 1] < bel + .07 * o) & (vp[:, 2] < cz); ort = np.zeros(len(vp), bool); I = np.flatnonzero(m0)
        if len(I):
            d = vp[I] - np.c_[np.zeros(len(I)), vp[I, 1], np.full(len(I), cz)]; d[:, 1] = 0; r = np.linalg.norm(d, axis=1); d = d / np.maximum(r, 1e-6)[:, None]; ort[I] = np.isfinite(Yc.isin(vp[I] + d * .002, d, .14)[0])
            if (~ort).any() and ort.any(): dd = cKDTree(vp[~ort]).query(vp[ort])[0]; io = np.flatnonzero(ort); ort[io[dd < .025 * o]] = False
        m = ~ort[p["f"]].all(1); sil += int((~m).sum()); k = np.unique(p["f"][m]); yy = np.full(len(vp), -1); yy[k] = np.arange(len(k))
        for q in ("v", "n", "c", "W"):
            if p.get(q) is not None and len(p[q]) == len(vp): p[q] = p[q][k]
        p["f"] = yy[p["f"][m]]
    T.parca[:] = [p for p in T.parca if len(p["f"])]; print("ceketin örttüğü pantolon (arka) silindi", sil)
ortulu_sil()

# ---- dikişler: yanlar (koltuk altından eteğe), omuz (boyundan omuz başına), etekte üst dikiş
kolt = j["LeftUpperArm"][1] - .140 * o
for s_ in (1, -1):
    yy = np.linspace(et + .030 * o, kolt, 150); O = np.c_[np.zeros(len(yy)), yy, np.full(len(yy), cz)]; dr = np.tile([s_ * 1.0, 0, 0], (len(yy), 1)); t_ = Yc.isin(O, dr, .6)[0]; ok = np.isfinite(t_) & (t_ < .24 * o)
    if ok.sum() > 20: P = Y.yumusat(O[ok] + dr[ok] * t_[ok][:, None], 2.5); vv, ff = firca(Yc, P, uc_ince(P, .0010 * o), .0005); tek("dikis", vv, ff, TUR * .58, kopya(vv, kv, kW))


# ================================================================ 4) ETEK BANDI + KOL ŞERİTLERİ: kumaşın kendisi renk çizgisinden bölünür
sv, sf = SC["v"], SC["f"]; nn_ = SC["n"] if SC.get("n") is not None else K.normaller(sv, sf); TUM = np.c_[nn_, SC["c"][:, :3], SC["W"]]; kd = kolW_al(sv); ax_ = np.abs(sv[:, 0])
def dilim(ft, H, esik):
    """yüzleri H'nin eşiklerinden böler; çift sıradakiler (1., 3. ...) kumaş, tekler lacivert"""
    v0, f0, H0 = sv, sf[ft], np.c_[TUM, H]; ek = []
    for k, e in enumerate(esik): va, fa, Ha = K.kes(v0, f0, e - H0[:, -1], H0); ek.append((va, fa, Ha[:, :-1], k % 2 == 1)); v0, f0, H0 = K.kes(v0, f0, H0[:, -1] - e, H0)
    return ek + [(v0, f0, H0[:, :-1], len(esik) % 2 == 1)]
A3 = np.array([[0, ny - .075 * o, zn]] + [(j["Left" + q_] + j["Right" + q_] * [-1, 1, 1]) / 2 for q_ in ("UpperArm", "LowerArm", "Hand")]); w_ = sv[:, 2] - np.interp(ax_, A3[:, 0], A3[:, 2]) - .004 * S
ustte = sv[:, 1] > np.interp(ax_, A3[:, 0], A3[:, 1]) - .004; km_ = (ustte & (np.abs(w_) < .06))[sf].all(1)                                              # omuz + kolun dış sırtı
yh = sv[:, 1] - et + .006 * o * np.maximum(-np.cos(np.arctan2(sv[:, 0], sv[:, 2] - cz)), 0) ** 1.5; gm = ((kd < .5) & (yh < .12))[sf].all(1) & ~km_
PR = [(a_, b_, c_, not l_) for a_, b_, c_, l_ in dilim(gm, yh, [BH])] + dilim(km_, w_, [q_ * S for q_ in (-.0140, -.0055, .0055, .0140)]) + [(sv, sf[~gm & ~km_], TUM, False)]
T.parca[:] = [q_ for q_ in T.parca if q_ is not SC]
for lac in (False, True):
    vv, ff, hh, n0 = [], [], [], 0
    for va, fa, Ha, l_ in PR:
        if bool(l_) == lac and len(fa): k, F = np.unique(fa, return_inverse=True); vv.append(va[k]); hh.append(Ha[k]); ff.append(F.reshape(-1, 3) + n0); n0 += len(k)
    vv, ff, hh = np.concatenate(vv), np.concatenate(ff), np.concatenate(hh); tek("cizgi" if lac else "ceket", vv, ff, boya(vv, ff, LAC, .3, .010, yum=4) if lac else hh[:, 3:6], hh[:, 6:], nrm(hh[:, :3]))
HED["ceket"] = HED["cizgi"] = 10 ** 7

def bant(P, en, pay, renk, ad, yon, na=9, yum_=1.5, dik=True):
    """kumaşa oturan geniş bant: P orta çizgi, yon(q, n) enine yön; her sırası kumaşa ayrı izdüşer (omuzda da yapışık)"""
    P = Y.yumusat(Y.yeniden(P, max(12, int(np.linalg.norm(np.diff(P, axis=0), axis=1).sum() / .0055))), yum_); q, fi, w, _ = Yc.yakin(P); N = nrm(Yc.al(Yc.n, fi, w)); T_ = nrm(np.gradient(P, axis=0)); Bn = nrm(np.cross(N, T_)); Bn = Bn * yon
    s_ = np.linspace(-.5, .5, na); R_ = []
    for x_ in s_:
        r = P + Bn * (x_ * en); q2, f2, w2, _ = Yc.yakin(r); n2 = nrm(Yc.al(Yc.n, f2, w2)); R_.append(np.where((np.linalg.norm(q2 - r, axis=1) < .012)[:, None], q2, r) + n2 * (pay if np.ndim(pay) == 0 else np.interp(np.linspace(0, 1, len(P)), np.linspace(0, 1, len(pay)), pay)[:, None]))
    G2 = np.stack(R_, 1)
    for a_ in range(na): G2[:, a_] = g1(G2[:, a_], 3.5, axis=0, mode="nearest")
    n_ = len(P); vv = G2.reshape(-1, 3); a = np.arange(n_ - 1)[:, None] * na + np.arange(na - 1)[None]; a = a.ravel(); ff = np.r_[np.stack([a, a + 1, a + na + 1], 1), np.stack([a, a + na + 1, a + na], 1)]
    if (K.normaller(vv, ff) * np.repeat(N, na, 0)).sum() < 0: ff = ff[:, ::-1]
    w_ = kopya(vv, kv, kW); V2, F2, src, ast = K.kenarla(vv, ff, .0024, .004, adim=3); tek(ad, V2, F2, np.where((ast > .6)[:, None], renk * .6, boya(vv, ff, renk, .6, .02, yum=4)[src]), w_[src])
    for k_ in (1, na - 2) if dik else ():                                                                             # kenar dikişi
        u_, f_ = At.dikis(vv, ff, vv.reshape(n_, na, 3)[3:-3, k_], False, .0058, .0040, .0008, .0005); tek("dikis", u_, f_, renk * .55, kopya(u_, kv, kW))
    return vv.reshape(n_, na, 3)
def on_at(x, y):
    """önden bakınca (x, y) noktasının kumaştaki yeri"""
    O = np.c_[x, y, np.full(len(x), .6)]; t_ = Yc.isin(O, np.tile(-ON, (len(x), 1)), .9)[0]; ok = np.isfinite(t_); return (O - ON * np.where(ok, t_, 0)[:, None])[ok & (O[:, 2] - np.where(ok, t_, 9) > cz - .05)]



# ---- cepler + fermuar kenarları
for s_ in (1, -1):
    u = np.linspace(0, 1, 24); bant(on_at(s_ * S * (.100 + .048 * u), YM(1.095) - .080 * S * u), .0125 * S, .0024, LAC, "cizgi", 1, na=5, dik=False)
    yy = np.linspace(et + .002, ny + .02 * S, 300); Pz = on_at(s_ * (hw(yy) + .0042 * S), yy); sic = np.flatnonzero(np.linalg.norm(np.diff(Pz, axis=0), axis=1) > .012); Pz = Pz[:sic[0] + 1] if len(sic) else Pz; print("fermuar üstü", round(Pz[-1, 1], 3), "ny", round(ny, 3)); Pz = Y.yumusat(Pz, 3.0)
    vv, ff, no = Y.serit(Yc, Pz, .0052 * S, .0024, yuk=.0008, yum=2.0, adim=.0022); tek("fermuar", vv, ff, np.array([.60, .68, .86]) * np.where(np.asarray(no) % 4 < 2, .92, .60)[:, None], kopya(vv, kv, kW))
HED["fermuar"] = 9000


# ================================================================ 5) DİK YAKA: önü açık, uçları dışa devrilir; kafadan pay bırakır
bcn = P0[:, 2].mean(); ang = np.arctan2(P0[:, 0], P0[:, 2] - bcn); o_ = np.argsort(ang); P0, ang = P0[o_], ang[o_]
af = np.linspace(-np.pi, np.pi, 240, endpoint=False); BF = g1(np.stack([np.interp(af, ang, P0[:, k], period=2 * np.pi) for k in range(3)], 1), 2.0, axis=0, mode="wrap")
on_h = (af > 0) & (af < 1.5); G0 = float(np.interp(hw(ny) - .002, np.maximum.accumulate(BF[on_h, 0]), af[on_h])); G0 = min(G0, 1.08); print("yaka açısı", round(G0, 2))
NA_Y, NT = 200, 18; s_ = .5 - .5 * np.cos(np.pi * np.linspace(0, 1, NA_Y)); th = G0 + s_ * (2 * np.pi - 2 * G0); aa = (th + np.pi) % (2 * np.pi) - np.pi; ab = np.abs(aa); tq = np.linspace(0, 1, NT); on = ss(G0 + 1.0, G0, ab)
B0 = np.stack([np.interp(aa, af, BF[:, k], period=2 * np.pi) for k in range(3)], 1) - UP * .008 * o; rad = nrm(np.c_[B0[:, 0], np.zeros(NA_Y), B0[:, 2] - bcn]); rad = nrm(rad + np.c_[np.sign(B0[:, 0]) * on * .5, np.zeros(NA_Y), np.zeros(NA_Y)])
UST_Y = YM(1.522) + .004 * S * ss(1.2, 2.6, ab) - .004 * S * on; HY = UST_Y - B0[:, 1]; hgt = HY[:, None] * tq[None]
bas = T.v[(T.v[:, 1] > ny - .03) & (T.v[:, 1] < UST_Y.max() + .02) & (np.abs(T.v[:, 0]) < .13) & (T.kolW < .1)]; ba_, br_ = np.arctan2(bas[:, 0], bas[:, 2] - bcn), np.hypot(bas[:, 0], bas[:, 2] - bcn); r0 = np.hypot(B0[:, 0], B0[:, 2] - bcn); need = np.zeros((NA_Y, NT))
for i_ in range(NA_Y):
    m_a = np.abs((ba_ - aa[i_] + np.pi) % (2 * np.pi) - np.pi) < .22
    for k_ in range(NT): m_ = m_a & (np.abs(bas[:, 1] - B0[i_, 1] - hgt[i_, k_]) < .012); need[i_, k_] = br_[m_].max() + .010 * o - r0[i_] if m_.any() else -1
ofs = np.maximum((.004 + (.020 + .030 * on)[:, None] * tq[None] ** 1.5) * o, np.minimum(need, .045 * o)); ofs = np.maximum.accumulate(ofs, 1); ofs[:, 0] = 0; ofs = g1(g1(ofs, 7, axis=0, mode="nearest"), 1.2, axis=1, mode="nearest"); KY = .0050 * o
prof = np.concatenate([np.stack([ofs + KY / 2, hgt], 2), np.stack([ofs - KY / 2, hgt], 2)[:, ::-1]], 1)
yav, yaf, _ = Y.supur(B0, rad, np.tile(UP, (NA_Y, 1)), prof, False); m_ = prof.shape[1]; pi_ = np.arange(len(yav)) % m_; ic_y = pi_ >= NT; thh = np.r_[tq, tq[::-1]][pi_]; sira = np.arange(len(yav)) // m_
Wb = kopya(np.repeat(B0, m_, 0), kv, kW); Wn = np.zeros_like(Wb); Wn[:, bi("Neck")] = .45; Wn[:, bi("UpperChest")] = .55; Wy = Wb * (1 - .75 * thh[:, None]) + Wn * .75 * thh[:, None]; Wy = Wy / Wy.sum(1, keepdims=True)
yol = np.r_[0, np.cumsum(np.linalg.norm(np.diff(B0, axis=0), axis=1))]; uc_ = np.minimum(yol, yol[-1] - yol)[sira] < .0014 * o
tek("yaka", yav, yaf, np.where(ic_y[:, None], LAC * .70, boya(yav, yaf, LAC, .7, .015, yum=4)), Wy); HED["yaka"] = 10 ** 7


# ================================================================ 6) GRİ TİŞÖRT + MAVİ BOYUN BİYESİ + ÜSTÜNDE SİYAH FİLE
mi = ((T.kolW < .4) & (np.abs(T.v[:, 0]) < .17 * o) & (T.v[:, 1] > bel - .06 * o) & (T.v[:, 1] < ny + .06 * o))[T.f].all(1); ui, fi_ = np.unique(T.f[mi], return_inverse=True); vi, fi_, Wi, ni = K.bol(T.v[ui], fi_.reshape(-1, 3), T.W[ui], T.n[ui])
vi, fi_, Wi, ni = K.kes(vi, fi_, np.minimum(boyun_s(vi), vi[:, 1] - (bel - .025 * o)), Wi, ni); vi, fi_, Wi, ni = K.en_buyuk(vi, fi_, Wi, ni); vi = K.duzle(vi + nrm(ni) * .0034 * o, fi_, 5); vi = K.kenar_duz(vi, fi_, sig=.003)
V2, F2, src, ast = K.kenarla(vi, fi_, .0022, .005, adim=3); tek("ic", V2, F2, np.where((ast > .6)[:, None], IC * .6, boya(vi, fi_, IC, .6, .02, yum=6)[src]), Wi[src]); HED["ic"] = 3200
vb = vi + K.normaller(vi, fi_) * .0016 * o; vb, fb, Wb_ = K.kes(vb, fi_, .0135 * S - boyun_s(vb), Wi); vb = K.kenar_duz(vb, fb, sig=.008); V2, F2, src, ast = K.kenarla(vb, fb, .0024, .004, adim=3); tek("biye", V2, F2, np.where((ast > .6)[:, None], PANT * .6, boya(vb, fb, PANT, .5, .01, yum=4)[src]), Wb_[src]); HED["biye"] = 1400
Yi = K.Yuzey(vi, fi_); Yi.n = K.duzle(Yi.n, fi_, 6)
def ip(P, w=.00125, kal=.0014):
    q, fi, w_, _ = Yi.yakin(P); N = nrm(Yi.al(Yi.n, fi, w_)); T_ = nrm(np.gradient(q, axis=0)); Bn = nrm(np.cross(N, T_)); q = q + N * .0006
    vv, ff = Y.supur(q, N, Bn, [(-.0008, -w), (kal, -w * .5), (kal, w * .5), (-.0008, w)])[:2]; m_ = np.repeat(N, 4, 0); ff = ff if (K.normaller(vv, ff)[:len(m_)] * m_).sum() > 0 else ff[:, ::-1]; tek("file", vv, ff, FIL, kopya(vv, vi, Wi))
def onden(x, y):
    O = np.c_[x, y, np.full(len(x), .6)]; t_ = Yi.isin(O, np.tile(-ON, (len(x), 1)), .9)[0]; return O - ON * np.where(np.isfinite(t_), t_, .9)[:, None]
AD_, YA, YU = .0265 * S, bel + .001, ny + .02 * o
for e_ in (1, -1):
    for c_ in np.arange(-24, 25) * AD_:
        y = np.linspace(YA, YU, 170); x = e_ * (y - (YA + YU) / 2) + c_; P = onden(x, y); k = (np.abs(x) < np.minimum(hw(y) + .040 * S, .115 * S)) & (boyun_s(P) > .0125 * S) & (P[:, 2] > cz)
        if k.sum() > 5: ip(Y.yumusat(P[k], 1.5))
HED["file"] = 10 ** 7


# ================================================================ 11) SOL ARKADA KÜÇÜK KAHVERENGİ KESE: ceketin eteğinin altından sarkar
bx, by, bz, yuv = .027, .024, .012, .009; p = np.array([.070 * o, et - .010 * o - by * o, -.30]); q, nq = At.at(Yp, p[None], -ON, .12); Zt = nrm((nq[0] * [1, 0, 1])[None])[0]; Xt = nrm(np.cross(UP, Zt)[None])[0]; Wk = kopya(q[:1], pv, pW); q0 = q[0] + Zt * .0020; R_ = lambda vv: np.repeat(Wk, len(vv), 0)
vv, ff = Y.kutu(q0 + Zt * bz * o, Xt, UP, Zt, bx * o, by * o, bz * o, yuv * o); tek("kese", vv, ff, boya(vv, ff, KESE, .6, .03, yum=3), R_(vv))
vv, ff = Y.kutu(q0 + Zt * (bz * o + .0012) + UP * by * .42 * o, Xt, UP, Zt, bx * o + .0016, by * .62 * o, bz * o + .0016, yuv * o * .9); tek("kese", vv, ff, boya(vv, ff, KESE * .80, .6, .03, yum=3), R_(vv))
vv, ff = disk(q0 + Zt * (2 * bz * o + .0028) + UP * by * .02 * o, Zt, .0040 * o, .0020 * o); tek("kese", vv, ff, MT * .75, R_(vv)); HED["kese"] = 1600


# ================================================================ 13) TEN: boyun (yakanın içi) + sol bilek (kol ağzından ele): oyun takımın altında gövdeyi gizler
tv, tf, tW = [], [], []
t, _ = T.kol_t(T.v, "Left")
tR, _ = T.kol_t(T.v, "Right")
for s_ in (np.where((T.v[:, 0] > .05) & (T.kolW > .3), np.minimum(t - 1.60, 1.99 - t), -1), np.where((T.v[:, 0] < -.05) & (T.kolW > .3), np.minimum(tR - 1.60, 1.99 - tR), -1), np.where((T.kolW < .1) & (T.W[:, bi("Head")] < .5) & (np.abs(T.v[:, 0]) < .115 * o), np.minimum(T.v[:, 1] - (ny - .055 * o), (ny + .090 * o) - T.v[:, 1]), -1)):
    q, fq, Wq, nq = K.kes(T.v, T.f, s_, T.W, T.n); q, fq, Wq, nq = K.en_buyuk(q, fq, Wq, nq); tv.append(q + nrm(nq) * .0006); tf.append(fq + sum(len(x_) for x_ in tv[:-1])); tW.append(Wq)
tv, tf, tW = np.concatenate(tv), np.concatenate(tf), np.concatenate(tW); tek("ten", tv, tf, np.tile(TEN, (len(tv), 1)), tW)


def say_yaz(ad):
    ag = {}
    for p in T.parca:
        if not np.isfinite(p["v"]).all(): print("SONLU DEĞİL", p["ad"], int((~np.isfinite(p["v"])).any(1).sum()))
        ag[p["ad"]] = ag.get(p["ad"], 0) + len(p["f"])
    print(ad, "üçgen", sum(ag.values()), sorted(ag.items(), key=lambda q: -q[1])[:24]); T.sade(HED)
    os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); T.yaz(ad + "_" + g, "ozgun"); print("YAZILDI", ad, g)
say_yaz("ss_sari_simsek_genc")
print("BITTI ss_sari_simsek_genc", g)
