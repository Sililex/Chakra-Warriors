"""ss_kizil_takim: Akagumi Ressha (erkek) — referanstan baştan (2026-12-28). Kaynak: refs/outfits_ss/naruto_outfit_tracksuit.png + catalog.json tarifi.
  - CEKET: kızıl eşofman üstü, geniş bel bandı + kol bandı, fermuar göğse kadar, üstü V açık; dik yaka dışa yatar, içi beyaz. SIRT: beyaz çerçeveli 紅組
  - İÇ: beyaz bisiklet yaka. ALT: kızıl eşofman, diz altında geniş beyaz kıvrım, çıplak baldır; kızıl-beyaz bağcıklı spor ayakkabı (spor_ayakkabi.py)
python y_ss_kizil_takim2.py m   sonra _tmp/kiyafet_bl/kt.sh"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, cv2, kit as K, yeni as Y, takim as TK
from kit import ss, nrm
from atolye import At
from scipy.ndimage import gaussian_filter1d as g1, map_coordinates
from scipy.spatial import cKDTree
g = sys.argv[1] if len(sys.argv) > 1 else "m"; T = Y.Terzi("ss_kizil_takim", g); o = T.o; j = T.j; AD = T.P.ad; bi = AD.index
UP, ON = np.array([0, 1.0, 0]), np.array([0, 0, 1.0])
TUR = np.array([.405, .050, .092]); TURK = TUR * .55; KURO = TUR; PANT = TUR * .97; BYZ = np.array([.905, .900, .900]); KOYU = np.array([.150, .140, .165])
MT = np.array([.760, .770, .800]); TEN = np.array([.9, .72, .58])
boya = lambda v, f, c, cu=.9, le=.03, ol=.16, yum=8, e0=.0016: TK.boya(v, f, c, cukur=cu, leke=le, olcek=ol, yum=yum, e0=e0)[:, :3]
kalca = j["Hips"][1]; uc = j["UpperChest"][1]; ny = j["Neck"][1]; zn = j["Neck"][2]; diz = j["LeftLowerLeg"][1]; ay = j["LeftFoot"][1]; gy = j["Chest"][1]
cz = (j["Hips"][2] + zn) / 2; agz = ay + .046 * o                                                     # agz: ninja sandaletinin ağzı (ayak_bak takar)
et = kalca - .050 * o; BH = .056 * o; yz = uc - .012 * o                                              # etek ucu, bel bandının eni, fermuarın bittiği yer (üstü V açık)
bel = kalca + .048 * o; pa = ay + .47 * (diz - ay); PH = .076 * o                                       # beyaz kıvrık paça: alt ucu ve eni
BIL = 1.90; KLEN = np.linalg.norm(j["LeftHand"] - j["LeftLowerArm"]); BK = .046 * o / KLEN             # kol ağzı; kol bandının eni (kol ekseni birimi)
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
def pay_p(y): return (.0092 + .0030 * ss(bel - .08, bel - .22, y) + .0030 * ss(diz + .12, diz - .02, y)) * o
def alan_p(p): d, fi, w = T.Y.isaretli(p, 8); return Y.smin(d - pay_p(p[:, 1]), T.boru_uzak(p, kb), .008)
v, f = K.sdf_ag(alan_p, [-.30, pa - .04, -.22], [.30, bel + .03, .22], h=.0070, yum=1.3, duz=5); v, f = K.kes(v, f, bel - v[:, 1]); v, f = K.kes(v, f, v[:, 1] - (pa + .012 * o)); v, f = K.en_buyuk(v, f); v = K.kenar_duz(v, f)
n = K.normaller(v, f); x, y, z = v.T; ba = np.where(x > 0, 1, -1); YJ = [ay, diz, j["LeftUpperLeg"][1]]
lx = x - ba * np.interp(y, YJ, [abs(j["LeftFoot"][0]), abs(j["LeftLowerLeg"][0]), abs(j["LeftUpperLeg"][0])]); lz = z - np.interp(y, YJ, [j["LeftFoot"][2], j["LeftLowerLeg"][2], j["LeftUpperLeg"][2]]); an = np.arctan2(lx * ba, lz)   # 0 ön, + dış yan
h = .0030 * np.exp(-((y - pa - PH - .030 * o) / (.034 * o)) ** 2) * np.sin((y - pa) / o * 140 + 1.3 * np.sin(an * 2 + ba) + .6 * np.sin(an * 3 + .4))   # duble paçanın üstünde yığılma
h += .0022 * np.exp(-((y - diz - .01) / .040) ** 2) * ss(.2, -.6, np.cos(an)) * np.sin((y - diz) * 80 + an * 1.4)                                 # diz arkası
h += .0012 * np.exp(-((y - diz - .02) / .05) ** 2) * ss(.3, .9, np.cos(an)) * np.sin((y - diz) * 60 + an * 2.1)                                   # diz önü
h += .0014 * ss(diz + .20 * o, kalca - .10 * o, y) * np.exp(-((an + .6) / .8) ** 2) * np.sin((y - .8 * lx * ba) / o * 85)                         # iç uylukta kasığa çapraz çekme
v = K.duzle(v + n * (h * o)[:, None], f, 1); Wp = K.agirlik(v, f, T.Y, T.W, 16); Wh = np.zeros_like(Wp); Wh[:, bi("Hips")] = 1; kb_ = ss(kalca - .035 * o, kalca + .025 * o, v[:, 1])[:, None]; Wp = Wp * (1 - kb_) + Wh * kb_
pv, pW, pf = v.copy(), Wp, f; Yp = K.Yuzey(v, f); V2, F2, src, ast = K.kenarla(v, f, .0030, .010, adim=3); tek("pant", V2, F2, np.where((ast > .6)[:, None], PANT * .70, boya(v, f, PANT, .8, .025, yum=12)[src]), Wp[src]); HED["pant"] = 5200
for sd, y_ in Y.YON.items():                                                                           # dış yan dikişi: paçadan kalçaya
    yy = np.linspace(pa + PH + .006 * o, kalca - .02 * o, 120); a_, b_, c_ = j[sd + "Foot"], j[sd + "LowerLeg"], j[sd + "UpperLeg"]
    O = np.stack([np.interp(yy, [a_[1], b_[1], c_[1]], [a_[0], b_[0], c_[0]]), yy, np.interp(yy, [a_[1], b_[1], c_[1]], [a_[2], b_[2], c_[2]])], 1); dr = np.tile([y_ * 1.0, 0, 0], (len(yy), 1)); t_ = Yp.isin(O, dr, .3)[0]; ok = np.isfinite(t_)
    if ok.sum() < 20: print("PANT DİKİŞ YOK", sd); continue
    P = Y.yumusat(O[ok] + dr[ok] * t_[ok][:, None], 2.5); vv, ff = firca(Yp, P, uc_ince(P, .0010 * o), .0005); tek("dikis", vv, ff, PANT * .62, kopya(vv, pv, pW))

# ---- geniş beyaz kıvrım (astar dışa dönük): üstte hafif açık
v, f = K.sdf_ag(lambda p: alan_p(p) - (.0085 + .0045 * ss(pa, pa + PH, p[:, 1])) * o, [-.30, pa - .02, -.22], [.30, pa + PH + .02, .22], h=.0045, yum=1.4, duz=5)
xa = np.arctan2(v[:, 0] - np.sign(v[:, 0]) * abs(j["LeftLowerLeg"][0]), v[:, 2]); dl = .0035 * o * np.sin(xa * 2 + np.sign(v[:, 0])); v, f = K.kes(v, f, v[:, 1] - pa - dl); xa = np.arctan2(v[:, 0] - np.sign(v[:, 0]) * abs(j["LeftLowerLeg"][0]), v[:, 2]); v, f = K.kes(v, f, pa + PH + .0035 * o * np.sin(xa * 2 + 1.4) - v[:, 1])
n = K.normaller(v, f); u = (v[:, 1] - pa) / PH; an = np.arctan2(v[:, 0] - np.sign(v[:, 0]) * abs(j["LeftLowerLeg"][0]), v[:, 2])
v = K.duzle(v + n * ((.0022 * np.sin(np.pi * np.clip(u, 0, 1)) * (1 + .8 * np.sin(an * 4 + np.sign(v[:, 0]) * 1.3 + u * 3))) * o)[:, None], f, 1)
cW = kopya(v, pv, pW); V2, F2, src, ast = K.kenarla(v, f, .0036, .014, adim=6); tek("paca", V2, F2, np.where((ast > .6)[:, None], BYZ * .62, boya(v, f, BYZ, .7, .012, yum=4)[src]), cW[src]); HED["paca"] = 2600
HED["dikis"] = 7000


# ================================================================ 3) CEKET: düz kesim, kalçanın ortasına iner; kollar bileğe kadar, hafif bol
B = T.govde_boru(et - .04, ny - .02 * o, lambda y, A: (.013 + .004 * ss(ny - .10 * o, uc, y) + .013 * ss(gy, et + BH + .03 * o, y) - .008 * ss(et + BH + .010 * o, et + BH - .004 * o, y)) * o, sark=.05)
def kol_eks(p, sd):
    a, b, c = j[sd + "UpperArm"], j[sd + "LowerArm"], j[sd + "Hand"]; O = []
    for u, w in ((a, b), (b, c)): d = w - u; t = ((p - u) @ d) / (d @ d); O.append((t, p - u - np.clip(t, 0, 1)[:, None] * d))
    m = np.linalg.norm(O[0][1], axis=1) <= np.linalg.norm(O[1][1], axis=1)
    return np.where(m, np.minimum(O[0][0], 1), 1 + np.maximum(O[1][0], 0)), np.where(m[:, None], O[0][1], O[1][1])
def kol_r(t, r):
    da = np.linalg.norm(r, axis=1); alt = np.clip(-r[:, 1] / np.maximum(da, 1e-6), 0, 1)
    return (.042 + .003 * ss(.20, 1.10, t) + .004 * ss(1.20, 1.70, t) * alt ** 2 - .0085 * ss(BIL - BK - .035, BIL - BK + .015, t)) * o
def terimler(p):
    d, fi, w = T.Y.isaretli(p, 8); kw = T.Y.al(T.kolW, fi, w); kab = d - (.013 - .002 * ss(.6, .9, kw)) * o
    kab = np.where((kw > .5) & (kol_tmax(p) > BIL + .03), np.maximum(kab, .02), kab)                 # elin ötesi boş
    govde = Y.smin(kab, T.boru_uzak(p, B), .014); kol = np.full(len(p), 9.0)
    for sd, y_ in Y.YON.items():
        t, r = kol_eks(p, sd); da = np.linalg.norm(r, axis=1); k_ = np.where((p[:, 0] * y_ > .04) & (t > .05), da - kol_r(t, r), 9.0); k_ = np.where(t > BIL + .05, np.maximum(k_, .02), k_); kol = np.minimum(kol, k_)
    return govde, kol
def alan(p): gv, kl = terimler(p); return Y.smin(gv, kl, .034)
v, f = K.sdf_ag(alan, [-.80, et - .06, -.40], [.80, ny + .06 * o, .40], h=.0075, yum=1.5, duz=6)
yk = ny + .004 * o; v, f = K.kes(v, f, (yk - v[:, 1]) - .35 * (v[:, 2] - zn))                         # boyun ağzı (Çin yakası buradan çıkar)
v, f = K.kes(v, f, v[:, 1] - et + .006 * o * np.maximum(-np.cos(np.arctan2(v[:, 0], v[:, 2] - cz)), 0) ** 1.5)   # etek: düz, arkada az uzun
for sd, y_ in Y.YON.items():
    t, d = T.kol_t(v, sd); v, f = K.kes(v, f, np.where((v[:, 0] * y_ > .1) & (d < .30), (BIL - t) * .2, .05))
v, f = K.kes(v, f, np.where((v[:, 2] > cz) & (v[:, 1] > yz - .02), np.maximum(np.abs(v[:, 0]) - .30 * (v[:, 1] - yz), (yz - v[:, 1])), .05))   # V açıklık: fermuarın üstünden yakaya
v, f = K.en_buyuk(v, f); v = K.kenar_duz(v, f, sig=.005)
n = K.normaller(v, f); x, y, z = v.T; an = np.arctan2(x, z - cz); kolda = ss(.30, .70, kolW_al(v))
kt_ = kol_tmax(v); ka = np.arctan2(z, np.abs(x) - .3)
govde_k = .0018 * o * ss(kalca + .16 * o, et + BH + .02 * o, y) * ss(et + BH, et + BH + .014 * o, y) * np.sin(an * 9 + 1.2 * np.sin(an * 3)) * ss(1.2, 2.2, np.abs(an))                                 # arka eteğe doğru dikey yumuşak kat
govde_k += .0012 * o * np.exp(-((y - kalca - .090 * o) / (.040 * o)) ** 2) * ss(.9, 1.4, np.abs(an)) * (1 - ss(2.2, 2.7, np.abs(an))) * np.sin(y / o * 140 + an)   # bel yanında yatay kırışık
kol_k = .0026 * o * ss(1.35, 1.62, kt_) * (1 - ss(BIL - BK - .05, BIL - BK, kt_)) * np.sin(kt_ * 38 + 1.6 * np.sin(ka * 2 + .5))                                  # kol ağzının üstünde yığılma
kol_k += .0013 * o * np.exp(-((kt_ - 1.0) / .14) ** 2) * np.sin(ka * 7 + 1.1) 
v = K.duzle(v + n * (govde_k * (1 - kolda) + kol_k * kolda)[:, None], f, 7)
W0 = K.agirlik(v, f, T.Y, T.W, 30); y = v[:, 1]
tt = np.clip((kalca - y) / max(.05, kalca - et), 0, 1); wl = np.minimum(tt * 1.6, 1) * (.62 + .35 * ss(.045, .115, np.abs(v[:, 0]))); sg = ss(-.075, .075, v[:, 0]); Hh = np.zeros_like(W0); Hh[:, bi("Hips")] = 1 - wl; Hh[:, bi("LeftUpperLeg")] = wl * sg; Hh[:, bi("RightUpperLeg")] = wl * (1 - sg)
km = (ss(kalca - .04 * o, kalca - .10 * o, y) * (1 - kolda))[:, None]; W0 = W0 * (1 - km) + Hh * km
for sd, y_ in Y.YON.items():
    t, d = T.kol_t(v, sd); b_ = kolda * ss(.12, .36, t) * (v[:, 0] * y_ > .04); m = b_ > 1e-3                  # kol bandının bölgesi (t .38-.62) tamamen kola bağlı
    if not m.any(): continue
    Hk = np.zeros((m.sum(), W0.shape[1])); wq = ss(.62, 1.38, t[m]); Hk[:, bi(sd + "UpperArm")] = 1 - wq; Hk[:, bi(sd + "LowerArm")] = wq; W0[m] = W0[m] * (1 - b_[m, None]) + Hk * b_[m, None]
kv, kW, kf = v.copy(), W0, f; Yc = K.Yuzey(v, f)
V2, F2, src, ast = K.kenarla(v, f, .0046, .042); c = boya(v, f, TUR, .85, .020, yum=12)
c = np.where((ast > .6)[:, None], TURK, c[src]); tek("ceket", V2, F2, c, W0[src]); HED["ceket"] = 9500
print("ceket köşe", len(v), "kenar döngüleri", sorted([len(l) for l in K.donguler(f)])[::-1][:6])

def ortulu_sil():
    """ceketin HER ZAMAN örttüğü pantolonun arka yarısı silinir (koşuda içinden taşmasın)"""
    sil = 0
    for p in T.parca:
        if p["ad"] != "pant": continue
        vp = p["v"]; m0 = (vp[:, 1] > et + .05 * o) & (vp[:, 1] < bel + .07 * o) & (vp[:, 2] < cz); ort = np.zeros(len(vp), bool); I = np.flatnonzero(m0)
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
def cizgi_kes(sv_, renk, kal=.0011):
    """yüzeyde sv_=0 çizgisi: ince koyu dikiş (kumaşın kendisinden kesilir)"""
    m = (np.abs(sv_) < .03)[kf].all(1); q_, F = np.unique(kf[m], return_inverse=True); vv, ff, ww = K.kes(kv[q_] + K.normaller(kv, kf)[q_] * .0006, F.reshape(-1, 3), sv_[q_] + kal * o, np.c_[kW[q_], sv_[q_]]); vv, ff, ww = K.kes(vv, ff, kal * o - ww[:, -1], ww); k, F = np.unique(ff, return_inverse=True); tek("dikis", vv[k], F.reshape(-1, 3), renk, ww[k, :-1])
kd = kolW_al(kv); ktt = kol_tmax(kv); cizgi_kes(np.where(kd < .5, kv[:, 1] - et - BH, 1.0), TUR * .34); cizgi_kes(np.where((kd > .5) & (np.abs(kv[:, 0]) > .26 * o), (BIL - BK - ktt) * KLEN, 1.0), TUR * .34)   # bel ve kol bandının dikişi


# ================================================================ 5) SIRT: beyaz çerçeve, kızıl zemin, beyaz 紅組
def pano_sdf(tur, N=900, en=.96, boy=.60):
    from PIL import Image as I_, ImageDraw as D_, ImageFont as F_
    im = I_.new("L", (N, N), 0); dr = D_.Draw(im); c = N / 2
    if tur == "yazi":
        F = F_.truetype("C:/Windows/Fonts/YuGothB.ttc", int(N * .44)); b = dr.textbbox((0, 0), "紅組", font=F); dr.text((c - (b[0] + b[2]) / 2, c - (b[1] + b[3]) / 2), "紅組", font=F, fill=255, stroke_width=int(N * .006), stroke_fill=255)
    else: k = .0 if tur == "dis" else .060; dr.rounded_rectangle([c - c * (en - k), c - c * (boy - k), c + c * (en - k), c + c * (boy - k)], N * (.05 - k * .3), fill=255)
    A = (np.array(im) > 127).astype(np.uint8); d = cv2.distanceTransform(1 - A, cv2.DIST_L2, 5) - cv2.distanceTransform(A, cv2.DIST_L2, 5); h = N / 2
    return lambda u, ww: map_coordinates(d / h, [c - ww * h, c + u * h], order=1, mode="nearest")
p = np.array([0, uc - .045 * o, -.6]); t_, fi, w = Yc.isin(p[None], ON[None], 1.2); c0 = p + ON * t_[0]; nq = nrm(Yc.al(K.normaller(kv, kf), fi, w))[0]
for tur_, r_, py_, nb_ in (("dis", BYZ, .0009, 3), ("ic", TUR * 1.12, .0017, 3), ("yazi", BYZ, .0025, 4)): arma_bas(kv, kf, kW, pano_sdf(tur_), c0, nq, UP, .094, r_, "kanji" if tur_ == "yazi" else "pano", pay=py_, nbol=nb_)
HED["kanji"] = 8000; HED["pano"] = 4000


# ================================================================ 6) BEYAZ İÇLİK: V açıklığında görünen bisiklet yaka
fm = T.f[((T.kolW < .3) & (T.v[:, 1] > gy - .02) & (T.v[:, 1] < ny + .05 * o) & (T.v[:, 2] > cz - .05))[T.f].all(1)]; iu, F = np.unique(fm, return_inverse=True); v, f, Wt = T.v[iu], F.reshape(-1, 3), T.W[iu]
for _ in range(2): v, f, Wt = K.bol(v, f, Wt)
v = K.duzle(v, f, 8); v = v + K.normaller(v, f) * .0042 * o; YAK = lambda q: ny - .024 * o - .40 * (q[:, 2] - zn) - q[:, 1]
tv0, tf0, tW0 = v, f, Wt; v, f, Wt = K.kes(v, f, YAK(v), Wt); tek("iclik", v, f, boya(v, f, BYZ, .6, .01, yum=6), Wt); HED["iclik"] = 1500
v, f, Wt = K.kes(tv0 + K.normaller(tv0, tf0) * .0018 * o, tf0, YAK(tv0) + .001 * o, tW0); v, f, Wt = K.kes(v, f, .012 * o - YAK(v), Wt); k, F = np.unique(f, return_inverse=True); v, f, Wt = v[k], F.reshape(-1, 3), Wt[k]; V2, F2, src, _ = K.kenarla(v, f, .0016, .003, adim=3); tek("biye", V2, F2, BYZ * .90, Wt[src])


# ================================================================ 7) DİK YAKA: önde çentikli, arkada yüksek, içi koyu turuncu
Ln = [l for l in K.donguler(kf) if kv[l][:, 1].mean() > uc]; ln = max(Ln, key=lambda l: kv[l][:, 1].mean()); P0 = kv[ln]
P0 = P0[~((P0[:, 2] > cz) & (np.abs(np.abs(P0[:, 0]) - .30 * (P0[:, 1] - yz)) < .003) & (P0[:, 1] < P0[:, 1].max()))]; bcn = P0[:, 2].mean(); ang = np.arctan2(P0[:, 0], P0[:, 2] - bcn); o_ = np.argsort(ang); P0, ang = P0[o_], ang[o_]
af = np.linspace(-np.pi, np.pi, 240, endpoint=False); BF = g1(np.stack([np.interp(af, ang, P0[:, k], period=2 * np.pi) for k in range(3)], 1), 2.0, axis=0, mode="wrap")
G0, GR = float(np.abs(ang).min()) + .015, .60; print("yaka baslangici", round(G0, 3)); NA_Y = 200; s_ = .5 - .5 * np.cos(np.pi * np.linspace(0, 1, NA_Y)); th = G0 + s_ * (2 * np.pi - 2 * G0); aa = np.where(th > np.pi, th - 2 * np.pi, th)   # +G0 (sol ön) → arka → −G0 (sağ ön)
B0 = np.stack([np.interp(aa, af, BF[:, k], period=2 * np.pi) for k in range(3)], 1) - UP * .007 * o
rad = nrm(np.c_[B0[:, 0], np.zeros(NA_Y), B0[:, 2] - bcn]); ab = np.abs(aa); kose = np.clip((ab - G0) / GR, 0, 1); kh = .90 + .10 * ss(0, 1, kose)
HY = (.070 - .020 * ss(.7, 2.0, ab)) * o * np.maximum(kh, .10); FL = (.007 + .034 * ss(1.7, .60, ab))[:, None] * o; KY = .0042 * o; NT = 16; tq = np.linspace(0, 1, NT)
ofs = FL * tq[None] ** 1.5 + .0022 * o * ss(.80, 1.0, tq)[None] ** 2 + np.zeros((NA_Y, 1)); hgt = HY[:, None] * tq[None] - .0030 * o * ss(.85, 1.0, tq)[None] ** 2 * kh[:, None]
prof = np.concatenate([np.stack([ofs + KY / 2, hgt], 2), np.stack([ofs - KY / 2, hgt], 2)[:, ::-1]], 1)
yav, yaf, _ = Y.supur(B0, rad, np.tile(UP, (NA_Y, 1)), prof, False); m_ = prof.shape[1]; pi_ = np.arange(len(yav)) % m_; ic_y = pi_ >= NT; thh = np.r_[tq, tq[::-1]][pi_]
Wb = kopya(np.repeat(B0, m_, 0), kv, kW); Wn = np.zeros_like(Wb); Wn[:, bi("Neck")] = .45; Wn[:, bi("UpperChest")] = .55; Wy = Wb * (1 - .65 * thh[:, None]) + Wn * .65 * thh[:, None]; Wy = Wy / Wy.sum(1, keepdims=True)
tek("yaka", yav, yaf, np.where(ic_y[:, None], BYZ * .97, boya(yav, yaf, TUR, .7, .015, yum=4)), Wy); HED["yaka"] = 3200
Yk = K.Yuzey(yav, yaf); G_ = yav.reshape(NA_Y, m_, 3)
vv, ff = At.dikis(yav, yaf, G_[4:-4, 3], False, .0052, .0036, .0008, .0004); tek("dikis", vv, ff, TUR * .58, kopya(vv, yav, Wy))          # yaka dibinde dikiş


# ================================================================ 8) FERMUAR: yaka dibinden yırtmacın tepesine; koyu kumaş payı + dişli metal + çekecek
yy = np.linspace(et + .003 * o, yz - .001 * o, 260); O = np.c_[np.zeros(len(yy)), yy, np.full(len(yy), .6)]; t_, fi, w = Yc.isin(O, np.tile(-ON, (len(yy), 1)), .9); ok = np.isfinite(t_)
q = O - ON * np.where(ok, t_, 0)[:, None]; ok &= q[:, 2] > cz; Pz = Y.yumusat(q[ok], 3.0)
vv, ff, _ = Y.serit(Yc, Pz, .0105 * o, .0016, yuk=.0006, yum=2.0, adim=.003); tek("biye", vv, ff, boya(vv, ff, TURK, .4, .01, yum=2), kopya(vv, kv, kW))
vv, ff, no = Y.serit(Yc, Pz, .0050 * o, .0026, yuk=.0010, yum=2.0, adim=.0017); tek("fermuar", vv, ff, MT * np.where(np.asarray(no) % 4 < 2, 1.0, .62)[:, None], kopya(vv, kv, kW)); HED["fermuar"] = 9000; HED["biye"] = 2000
for x_ in (.0115, -.0115): vv, ff = At.dikis(kv, kf, Pz + np.array([x_ * o, 0, 0]), False, .0056, .0040, .0008, .0004); tek("dikis", vv, ff, TUR * .58, kopya(vv, kv, kW))
qz, fz, wz, _ = Yc.yakin(Pz[-3:-2]); nz = nrm(Yc.al(Yc.n, fz, wz))[0]; Xz = nrm(np.cross(UP, nz)[None])[0]; Uz = np.cross(nz, Xz); Wz = kopya(qz, kv, kW)
for dy, bx, by, bz, rk, hz in ((0, .0052, .0050, .0022, .80, .0040), (-.0190, .0036, .0130, .0012, 1.0, .0056)):
    vv, ff = Y.kutu(qz[0] + nz * hz + Uz * dy * o, Xz, Uz, nz, bx * o, by * o, bz, .0009); tek("toka", vv, ff, np.minimum(MT * rk, 1), np.repeat(Wz, len(vv), 0))
Ln = max([l for l in K.donguler(kf) if kv[l][:, 1].mean() > uc - .05], key=len); E_ = kv[Ln]
for s_ in (1, -1):                                                                                      # V kenarında açık fermuar dişleri
    P = E_[(E_[:, 0] * s_ > .001) & (E_[:, 2] > cz) & (np.abs(np.abs(E_[:, 0]) - .30 * (E_[:, 1] - yz)) < .004)]; P = P[np.argsort(P[:, 1])]
    if len(P) < 5: print("V KENARI YOK", s_); continue
    vv, ff, no = Y.serit(Yc, Y.yumusat(P + np.array([s_ * .0022 * o, 0, 0]), 2), .0040 * o, .0024, yuk=.0008, yum=2.0, adim=.0018); tek("fermuar", vv, ff, MT * np.where(np.asarray(no) % 4 < 2, 1.0, .62)[:, None], kopya(vv, kv, kW))
HED["toka"] = 1200


# ================================================================ 13) TEN: boyun (yakanın içi) + sol bilek (kol ağzından ele): oyun takımın altında gövdeyi gizler
tv, tf, tW = [], [], []
t, _ = T.kol_t(T.v, "Left")
tR, _ = T.kol_t(T.v, "Right"); bw = {sd: sum(T.W[:, bi(sd + q_)] for q_ in ("UpperLeg", "LowerLeg", "Foot")) > .5 for sd in Y.YON}; bald = np.minimum(T.v[:, 1] - (agz - .022 * o), pa + .045 * o - T.v[:, 1])
for s_ in (np.where((T.v[:, 0] > .05) & (T.kolW > .3), np.minimum(t - 1.80, 1.99 - t), -1), np.where((T.v[:, 0] < -.05) & (T.kolW > .3), np.minimum(tR - 1.80, 1.99 - tR), -1), np.where(bw["Left"], bald, -1), np.where(bw["Right"], bald, -1), np.where((T.kolW < .1) & (T.W[:, bi("Head")] < .5) & (np.abs(T.v[:, 0]) < .115 * o), np.minimum(T.v[:, 1] - (ny - .090 * o), (ny + .090 * o) - T.v[:, 1]), -1)):
    q, fq, Wq, nq = K.kes(T.v, T.f, s_, T.W, T.n); q, fq, Wq, nq = K.en_buyuk(q, fq, Wq, nq); tv.append(q + nrm(nq) * (.0032 * ss(pa + .02 * o, pa - .04 * o, q[:, 1]) if q[:, 1].max() < diz else .0006)[..., None] if q[:, 1].max() < diz else q + nrm(nq) * .0006); tf.append(fq + sum(len(x_) for x_ in tv[:-1])); tW.append(Wq)
tv, tf, tW = np.concatenate(tv), np.concatenate(tf), np.concatenate(tW); tek("ten", tv, tf, np.tile(TEN, (len(tv), 1)), tW)


def say_yaz(ad):
    ag = {}
    for p in T.parca:
        if not np.isfinite(p["v"]).all(): print("SONLU DEĞİL", p["ad"], int((~np.isfinite(p["v"])).any(1).sum()))
        ag[p["ad"]] = ag.get(p["ad"], 0) + len(p["f"])
    print(ad, "üçgen", sum(ag.values()), sorted(ag.items(), key=lambda q: -q[1])[:24]); T.sade(HED)
    os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); T.yaz(ad + "_" + g, "ozgun"); print("YAZILDI", ad, g)
say_yaz("ss_kizil_takim")
print("BITTI ss_kizil_takim", g)
