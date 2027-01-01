"""ss_kurucu_genc: Sōshi Wakate (erkek) — referanstan baştan (2026-12-28). Kaynak: refs/outfits_ss/all/nagato_outfit_young_ver/Nagato_Young.jpg + catalog.json.
  - KİMONO: siyah, dirsekte biten geniş kol (içi zeytin), uyluğun üstüne iner; ZEYTİN SARISI geniş çapraz yaka bandı, sol ön üstte, obinin altından eteğe devam eder
  - OBİ: iki gri-mavi şerit, arası siyah. FİLE: göğüs (üst kenarı siyah bant) + dirsekten bileğe kollar
  - Diz altında biten siyah düz pantolon; uzun açık burunlu siyah ninja botu (kg_bitir.py)
python y_ss_kurucu_genc2.py m   sonra _tmp/kiyafet_bl/kg.sh"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, cv2, kit as K, yeni as Y, takim as TK
from kit import ss, nrm
from atolye import At
from scipy.ndimage import gaussian_filter1d as g1, map_coordinates
from scipy.spatial import cKDTree
g = sys.argv[1] if len(sys.argv) > 1 else "m"; T = Y.Terzi("ss_kurucu_genc", g); o = T.o; j = T.j; AD = T.P.ad; bi = AD.index
UP, ON = np.array([0, 1.0, 0]), np.array([0, 0, 1.0])
TUR = np.array([.105, .100, .128]); TURK = TUR * .6; PANT = np.array([.100, .100, .122]); ZEY = np.array([.510, .490, .130]); MAVI = np.array([.500, .640, .840]); FIL = np.array([.075, .070, .095])
MT = np.array([.760, .770, .800]); TEN = np.array([.9, .72, .58])
boya = lambda v, f, c, cu=.9, le=.03, ol=.16, yum=8, e0=.0016: TK.boya(v, f, c, cukur=cu, leke=le, olcek=ol, yum=yum, e0=e0)[:, :3]
kalca = j["Hips"][1]; uc = j["UpperChest"][1]; ny = j["Neck"][1]; zn = j["Neck"][2]; diz = j["LeftLowerLeg"][1]; ay = j["LeftFoot"][1]; gy = j["Chest"][1]
cz = (j["Hips"][2] + zn) / 2; agz = ay + .046 * o                                                     # agz: ninja sandaletinin ağzı (ayak_bak takar)
et = kalca - .150 * o; yz = uc - .034 * o; EGY = .29                                                    # etek ucu, V yakanın dibi, V'nin eğimi
OB = kalca + .078 * o; OH = .034 * o; EW = .037 * o                                                    # obinin ortası ve yarı eni; yaka bandının eni
bel = kalca + .048 * o; pa = ay + .605 * (diz - ay); BIL = 1.10                                         # pantolon ucu; kol ağzı (dirseğin az altı)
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
def pay_p(y): return (.0092 + .0030 * ss(bel - .08, bel - .22, y) + .0070 * ss(diz + .16, pa, y)) * o
def alan_p(p): d, fi, w = T.Y.isaretli(p, 8); return Y.smin(d - pay_p(p[:, 1]), T.boru_uzak(p, kb), .008)
v, f = K.sdf_ag(alan_p, [-.30, pa - .04, -.22], [.30, bel + .03, .22], h=.0070, yum=1.3, duz=5); v, f = K.kes(v, f, bel - v[:, 1]); v, f = K.kes(v, f, v[:, 1] - pa); v, f = K.en_buyuk(v, f); v = K.kenar_duz(v, f)
n = K.normaller(v, f); x, y, z = v.T; ba = np.where(x > 0, 1, -1); YJ = [ay, diz, j["LeftUpperLeg"][1]]
lx = x - ba * np.interp(y, YJ, [abs(j["LeftFoot"][0]), abs(j["LeftLowerLeg"][0]), abs(j["LeftUpperLeg"][0])]); lz = z - np.interp(y, YJ, [j["LeftFoot"][2], j["LeftLowerLeg"][2], j["LeftUpperLeg"][2]]); an = np.arctan2(lx * ba, lz)   # 0 ön, + dış yan
h = .0012 * np.exp(-((y - pa - .060 * o) / (.040 * o)) ** 2) * np.sin((y - pa) / o * 140 + 1.3 * np.sin(an * 2 + ba) + .6 * np.sin(an * 3 + .4))   # duble paçanın üstünde yığılma
h += .0022 * np.exp(-((y - diz - .01) / .040) ** 2) * ss(.2, -.6, np.cos(an)) * np.sin((y - diz) * 80 + an * 1.4)                                 # diz arkası
h += .0012 * np.exp(-((y - diz - .02) / .05) ** 2) * ss(.3, .9, np.cos(an)) * np.sin((y - diz) * 60 + an * 2.1)                                   # diz önü
h += .0014 * ss(diz + .20 * o, kalca - .10 * o, y) * np.exp(-((an + .6) / .8) ** 2) * np.sin((y - .8 * lx * ba) / o * 85)                         # iç uylukta kasığa çapraz çekme
v = K.duzle(v + n * (h * o)[:, None], f, 1); Wp = K.agirlik(v, f, T.Y, T.W, 16); Wh = np.zeros_like(Wp); Wh[:, bi("Hips")] = 1; kb_ = ss(kalca - .035 * o, kalca + .025 * o, v[:, 1])[:, None]; Wp = Wp * (1 - kb_) + Wh * kb_
pv, pW, pf = v.copy(), Wp, f; Yp = K.Yuzey(v, f); V2, F2, src, ast = K.kenarla(v, f, .0030, .010, adim=3); tek("pant", V2, F2, np.where((ast > .6)[:, None], PANT * .70, boya(v, f, PANT, .8, .025, yum=12)[src]), Wp[src]); HED["pant"] = 5200
for sd, y_ in Y.YON.items():                                                                           # dış yan dikişi: paçadan kalçaya
    yy = np.linspace(pa + .004 * o, kalca - .02 * o, 120); a_, b_, c_ = j[sd + "Foot"], j[sd + "LowerLeg"], j[sd + "UpperLeg"]
    O = np.stack([np.interp(yy, [a_[1], b_[1], c_[1]], [a_[0], b_[0], c_[0]]), yy, np.interp(yy, [a_[1], b_[1], c_[1]], [a_[2], b_[2], c_[2]])], 1); dr = np.tile([y_ * 1.0, 0, 0], (len(yy), 1)); t_ = Yp.isin(O, dr, .3)[0]; ok = np.isfinite(t_)
    if ok.sum() < 20: print("PANT DİKİŞ YOK", sd); continue
    P = Y.yumusat(O[ok] + dr[ok] * t_[ok][:, None], 2.5); vv, ff = firca(Yp, P, uc_ince(P, .0010 * o), .0005); tek("dikis", vv, ff, PANT * .62, kopya(vv, pv, pW))

HED["dikis"] = 7000


# ================================================================ 3) CEKET: düz kesim, kalçanın ortasına iner; kollar bileğe kadar, hafif bol
B = T.govde_boru(et - .04, ny - .02 * o, lambda y, A: (.013 + .004 * ss(ny - .10 * o, uc, y) + .005 * ss(gy, OB + .06 * o, y) - .006 * ss(OB + .065 * o, OB + .020 * o, y) + .024 * ss(OB - .02 * o, et, y) * (.75 + .25 * np.cos(A) ** 2)) * o, sark=.05)
def kol_eks(p, sd):
    a, b, c = j[sd + "UpperArm"], j[sd + "LowerArm"], j[sd + "Hand"]; O = []
    for u, w in ((a, b), (b, c)): d = w - u; t = ((p - u) @ d) / (d @ d); O.append((t, p - u - np.clip(t, 0, 1)[:, None] * d))
    m = np.linalg.norm(O[0][1], axis=1) <= np.linalg.norm(O[1][1], axis=1)
    return np.where(m, np.minimum(O[0][0], 1), 1 + np.maximum(O[1][0], 0)), np.where(m[:, None], O[0][1], O[1][1])
def kol_r(t, r):
    da = np.linalg.norm(r, axis=1); alt = np.clip(-r[:, 1] / np.maximum(da, 1e-6), 0, 1)
    return (.044 + .014 * ss(.20, 1.10, t) + .050 * ss(.25, 1.10, t) * alt ** 1.6) * o
def terimler(p):
    d, fi, w = T.Y.isaretli(p, 8); kw = T.Y.al(T.kolW, fi, w); kab = d - (.013 - .002 * ss(.6, .9, kw)) * o
    kab = np.where((kw > .5) & (kol_tmax(p) > BIL + .03), np.maximum(kab, .02), kab)                 # elin ötesi boş
    govde = Y.smin(kab, T.boru_uzak(p, B), .014); kol = np.full(len(p), 9.0)
    for sd, y_ in Y.YON.items():
        t, r = kol_eks(p, sd); da = np.linalg.norm(r, axis=1); k_ = np.where((p[:, 0] * y_ > .04) & (t > .05), da - kol_r(t, r), 9.0); k_ = np.where(t > BIL + .05, np.maximum(k_, .02), k_); kol = np.minimum(kol, k_)
    return govde, kol
def alan(p): gv, kl = terimler(p); return Y.smin(gv, kl, .034)
v, f = K.sdf_ag(alan, [-.80, et - .06, -.40], [.80, ny + .06 * o, .40], h=.0075, yum=1.5, duz=6)
yk = ny + .020 * o; v, f = K.kes(v, f, (yk - v[:, 1]) - .35 * (v[:, 2] - zn))                         # boyun ağzı (Çin yakası buradan çıkar)
v, f = K.kes(v, f, v[:, 1] - et + .006 * o * np.maximum(-np.cos(np.arctan2(v[:, 0], v[:, 2] - cz)), 0) ** 1.5)   # etek: düz, arkada az uzun
for sd, y_ in Y.YON.items():
    t, d = T.kol_t(v, sd); v, f = K.kes(v, f, np.where((v[:, 0] * y_ > .1) & (d < .140 * o), (BIL - t) * .2, .05))
v, f = K.kes(v, f, np.where((v[:, 2] > cz - .02) & (v[:, 1] > yz - .02), np.maximum(np.abs(v[:, 0]) - EGY * (v[:, 1] - yz), (yz - v[:, 1])), .05))   # V yaka
v, f = K.en_buyuk(v, f); v = K.kenar_duz(v, f, sig=.005)
n = K.normaller(v, f); x, y, z = v.T; an = np.arctan2(x, z - cz); kolda = ss(.30, .70, kolW_al(v))
kt_ = kol_tmax(v); ka = np.arctan2(z, np.abs(x) - .3)
govde_k = .0030 * o * ss(OB - OH, et, y) * np.sin(an * 8 + 1.2 * np.sin(an * 3))                         # etekte dikey yumuşak katlar
govde_k += .0022 * o * np.exp(-((y - OB - OH - .030 * o) / (.026 * o)) ** 2) * np.sin(an * 13 + 1.7 * np.sin(an * 2 + .6))   # obinin üstünde büzgü
kol_k = .0026 * o * ss(.45, 1.05, kt_) * np.sin(ka * 5 + kt_ * 3)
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
V2, F2, src, ast = K.kenarla(v, f, .0046, .064); c = boya(v, f, TUR, .85, .020, yum=12); ko_ = (kolW_al(v) > .5) & (np.abs(v[:, 0]) > .2)
c = np.where((ast > .6)[:, None], np.where(ko_[src][:, None], ZEY * .62, TURK), c[src]); tek("ceket", V2, F2, c, W0[src]); HED["ceket"] = 9500
print("ceket köşe", len(v), "kenar döngüleri", [(len(l), v[l].mean(0).round(2).tolist()) for l in K.donguler(f)])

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


# ================================================================ 4) ZEYTİN YAKA BANDI + OBİ
def bant(P, en, pay, renk, ad, yon, na=9, yum_=1.5):
    """kumaşa oturan geniş bant: P orta çizgi, yon(q, n) enine yön; her sırası kumaşa ayrı izdüşer (omuzda da yapışık)"""
    P = Y.yumusat(Y.yeniden(P, max(12, int(np.linalg.norm(np.diff(P, axis=0), axis=1).sum() / .0055))), yum_); q, fi, w, _ = Yc.yakin(P); N = nrm(Yc.al(Yc.n, fi, w)); T_ = nrm(np.gradient(P, axis=0)); Bn = nrm(np.cross(N, T_)); Bn = Bn * yon
    s_ = np.linspace(-.5, .5, na); R_ = []
    for x_ in s_:
        r = P + Bn * (x_ * en); q2, f2, w2, _ = Yc.yakin(r); n2 = nrm(Yc.al(Yc.n, f2, w2)); R_.append(np.where((np.linalg.norm(q2 - r, axis=1) < .012)[:, None], q2, r) + n2 * (pay if np.ndim(pay) == 0 else np.interp(np.linspace(0, 1, len(P)), np.linspace(0, 1, len(pay)), pay)[:, None]))
    G2 = np.stack(R_, 1)
    for a_ in range(na): G2[:, a_] = g1(G2[:, a_], 1.6, axis=0, mode="nearest")
    n_ = len(P); vv = G2.reshape(-1, 3); a = np.arange(n_ - 1)[:, None] * na + np.arange(na - 1)[None]; a = a.ravel(); ff = np.r_[np.stack([a, a + 1, a + na + 1], 1), np.stack([a, a + na + 1, a + na], 1)]
    if (K.normaller(vv, ff) * np.repeat(N, na, 0)).sum() < 0: ff = ff[:, ::-1]
    w_ = kopya(vv, kv, kW); V2, F2, src, ast = K.kenarla(vv, ff, .0024, .004, adim=3); tek(ad, V2, F2, np.where((ast > .6)[:, None], renk * .6, boya(vv, ff, renk, .6, .02, yum=4)[src]), w_[src])
    for k_ in (1, na - 2):                                                                             # kenar dikişi
        u_, f_ = At.dikis(vv, ff, vv.reshape(n_, na, 3)[3:-3, k_], False, .0058, .0040, .0008, .0005); tek("dikis", u_, f_, renk * .55, kopya(u_, kv, kW))
    return vv.reshape(n_, na, 3)
def on_at(x, y):
    """önden bakınca (x, y) noktasının kumaştaki yeri"""
    O = np.c_[x, y, np.full(len(x), .6)]; t_ = Yc.isin(O, np.tile(-ON, (len(x), 1)), .9)[0]; ok = np.isfinite(t_); return (O - ON * np.where(ok, t_, 0)[:, None])[ok & (O[:, 2] - np.where(ok, t_, 9) > cz - .05)]
E_ = kv[max([l for l in K.donguler(kf) if kv[l][:, 1].max() > uc + .04 and np.abs(kv[l][:, 0]).max() < .2], key=len)]; i0 = E_[:, 1].argmin(); E_ = np.roll(E_, -i0, 0); E_ = E_ if E_[len(E_) // 6, 0] > 0 else np.r_[E_[:1], E_[:0:-1]]     # V dibinden: önce sol (+x) kenar, ense, sağ kenar
E_ = Y.yumusat(Y.yeniden(E_, 260), 2.0); q, fi, w, _ = Yc.yakin(E_); N = nrm(Yc.al(Yc.n, fi, w)); T_ = nrm(np.gradient(E_, axis=0)); dis = nrm(np.cross(T_, N)); me = E_.mean(0); dis = dis * np.sign(((E_ - me) * dis).sum(1).mean()); ORT = E_ + dis * EW * .47
yo = np.linspace(OB - .005 * o, yz + .004 * o, 40); uo = np.clip((yz - yo) / (yz - OB), 0, 2); SOL_ALT = on_at(EW * .50 - .012 * o - (.074 * o) * uo ** 1.12 - .010 * o * uo, yo)                                                          # V dibinden obiye, sağa kayar
SAG = ORT[len(ORT) // 2 - 2:]; SAG = SAG[SAG[:, 1] > yz + .008 * o]; ek_ = on_at(np.linspace(SAG[-1, 0], -.002 * o, 8)[1:], np.linspace(SAG[-1, 1], yz - .020 * o, 8)[1:]); SAG = np.r_[SAG, ek_]
bant(SAG, EW, .0012, ZEY, "eri", 1)                                                                     # sağ ön: altta, ucu sol bandın altına girer
SOL = ORT[:len(ORT) // 2 + 1]; SOL = SOL[(np.arange(len(SOL)) > 40) | (SOL[:, 1] > yz + .012 * o)]; bant(np.r_[SOL_ALT, SOL], EW, np.array([.0040, .0040, .0040, .0036, .0026, .0014, .0012]), ZEY, "eri", 1, yum_=5)
ye = np.linspace(et + .003 * o, OB - .5 * OH, 50); ue = (OB - ye) / (OB - et); ETK = on_at(-.080 * o - .050 * o * ue, ye); bant(ETK, EW, .0014, ZEY, "eri", 1); HED["eri"] = 5200
def kusak(y0_, y1_, pay, renk, kal):
    vq = kv + K.normaller(kv, kf) * pay; vv, ff, ww = K.kes(vq, kf, np.where((kolW_al(kv) < .5) & (np.abs(kv[:, 0]) < .22), vq[:, 1] - y0_, -1), kW); vv, ff, ww = K.kes(vv, ff, y1_ - vv[:, 1], ww); vv, ff, ww = K.en_buyuk(vv, ff, ww); vv = K.kenar_duz(K.duzle(vv, ff, 6), ff, sig=.004)
    V2, F2, src, ast = K.kenarla(vv, ff, kal, .006, adim=4); tek("kusak", V2, F2, np.where((ast > .6)[:, None], renk * .6, boya(vv, ff, renk, .5, .015, yum=4)[src]), ww[src]); return vv, ff
kusak(OB - OH * .95, OB + OH * .95, .0045 * o, TUR * .75, .0020)
for a_, b_ in ((-1.0, -.26), (.26, 1.0)): kusak(OB + a_ * OH, OB + b_ * OH, .0068 * o, MAVI, .0030)
HED["kusak"] = 5200


# ================================================================ 6) FİLE: göğüs ve ön kol; bedenin üstünde gerçek ip
def ip(P, w=.00095, kal=.0013):
    q, fi, w_, _ = T.Y.yakin(P); N = nrm(T.Y.al(T.Y.n, fi, w_)); T_ = nrm(np.gradient(q, axis=0)); Bn = nrm(np.cross(N, T_)); q = q + N * .0008
    vv, ff = Y.supur(q, N, Bn, [(-.0008, -w), (kal, -w * .5), (kal, w * .5), (-.0008, w)])[:2]; m_ = np.repeat(N, 4, 0); ff = ff if (K.normaller(vv, ff)[:len(m_)] * m_).sum() > 0 else ff[:, ::-1]; W_ = T.Y.al(T.W, *T.Y.yakin(vv)[1:3]); tek("file", vv, ff, FIL, W_)
def onden(x, y):
    O = np.c_[x, y, np.full(len(x), .6)]; t_ = T.Y.isin(O, np.tile(-ON, (len(x), 1)), .9)[0]; return O - ON * np.where(np.isfinite(t_), t_, .6)[:, None]
YU, YA, XM, AD_ = ny - .034 * o, yz - .020 * o, .082 * o, .0165 * o                                      # göğüs filesi: üst kenar, alt, yarı en, göz
for e_ in (1, -1):
    for c_ in np.arange(-24, 25) * AD_:
        y = np.linspace(YA, YU, 60); x = e_ * (y - YA) + c_ - e_ * (YU - YA) / 2; k = (np.abs(x) < XM) & (np.abs(x) < EGY * (y - yz) + .034 * o)
        if k.sum() > 5: ip(onden(x[k], y[k]))
x = np.linspace(-XM * 1.05, XM * 1.05, 50); ip(onden(x, np.full(50, YU)), .0034, .0016)                  # üst kenar bandı
for sd in ("Left", "Right"):
    a_, b_ = j[sd + "LowerArm"], j[sd + "Hand"]; ek_ = nrm((b_ - a_)[None])[0]; X_ = nrm(np.cross(ek_, ON)[None])[0]; Z_ = np.cross(ek_, X_); L_ = np.linspace(-.02, .93, 60)
    va = T.v[(T.kolW > .5) & (T.v[:, 0] * (1 if sd == "Left" else -1) > .1)]; lv = (va - a_) @ (b_ - a_) / ((b_ - a_) @ (b_ - a_)); lg = np.linspace(-.1, 1, 23); MR = []
    for l0 in lg: w = va[np.abs(lv - l0) < .06]; r_ = np.c_[(w - a_) @ X_, (w - a_) @ Z_]; r_ = r_[np.linalg.norm(r_, axis=1) < .09]; MR.append((r_.max(0) + r_.min(0)) / 2)      # kolun gerçek orta çizgisi (kemik derinin dibinde)
    MR = g1(np.array(MR), 1.5, axis=0, mode="nearest")
    def kolda_(th, l_): O = a_ + np.outer(l_, b_ - a_) + np.outer(np.interp(l_, lg, MR[:, 0]), X_) + np.outer(np.interp(l_, lg, MR[:, 1]), Z_); dr = np.outer(np.cos(th), X_) + np.outer(np.sin(th), Z_); t_ = T.Y.isin(O, dr, .12)[0]; k = np.isfinite(t_); return O[k] + dr[k] * t_[k][:, None]
    for e_ in (1, -1):
        for k_ in range(9): ip(kolda_(2 * np.pi * k_ / 9 + e_ * L_ * 2 * np.pi * .95, L_))
    th = np.linspace(0, 2 * np.pi, 41); ip(kolda_(th, np.full(41, .93)), .0030, .0016)                    # bilek bandı
HED["file"] = 10 ** 7


# ================================================================ 13) TEN: boyun (yakanın içi) + sol bilek (kol ağzından ele): oyun takımın altında gövdeyi gizler
tv, tf, tW = [], [], []
t, _ = T.kol_t(T.v, "Left")
KON = ay + .47 * (diz - ay)                                                                       # bot konçunun üstü (kg_bitir ile aynı)
tR, _ = T.kol_t(T.v, "Right"); bw = {sd: sum(T.W[:, bi(sd + q_)] for q_ in ("UpperLeg", "LowerLeg", "Foot")) > .5 for sd in Y.YON}; bald = np.minimum(T.v[:, 1] - (KON - .030 * o), pa + .035 * o - T.v[:, 1])
for s_ in (np.where((T.v[:, 0] > .05) & (T.kolW > .3), np.minimum(t - .88, 1.99 - t), -1), np.where((T.v[:, 0] < -.05) & (T.kolW > .3), np.minimum(tR - .88, 1.99 - tR), -1), np.where(bw["Left"], bald, -1), np.where(bw["Right"], bald, -1), np.where((T.kolW < .1) & (T.W[:, bi("Head")] < .5) & (np.abs(T.v[:, 0]) < .115 * o), np.minimum(T.v[:, 1] - (yz - .035 * o), (ny + .090 * o) - T.v[:, 1]), -1)):
    q, fq, Wq, nq = K.kes(T.v, T.f, s_, T.W, T.n); q, fq, Wq, nq = K.en_buyuk(q, fq, Wq, nq); tv.append(q + nrm(nq) * (.0032 if q[:, 1].max() < diz else .0006)); tf.append(fq + sum(len(x_) for x_ in tv[:-1])); tW.append(Wq)
tv, tf, tW = np.concatenate(tv), np.concatenate(tf), np.concatenate(tW); tek("ten", tv, tf, np.tile(TEN, (len(tv), 1)), tW)


def say_yaz(ad):
    ag = {}
    for p in T.parca:
        if not np.isfinite(p["v"]).all(): print("SONLU DEĞİL", p["ad"], int((~np.isfinite(p["v"])).any(1).sum()))
        ag[p["ad"]] = ag.get(p["ad"], 0) + len(p["f"])
    print(ad, "üçgen", sum(ag.values()), sorted(ag.items(), key=lambda q: -q[1])[:24]); T.sade(HED)
    os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); T.yaz(ad + "_" + g, "ozgun"); print("YAZILDI", ad, g)
say_yaz("ss_kurucu_genc")
print("BITTI ss_kurucu_genc", g)
