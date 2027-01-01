"""ss_kurucu_palto: Sōshi Gaitō (m + f) — referanstan baştan (2026-12-28). Kaynak: refs/outfits_ss/all/nagato_outfit_akatsuki_founder_ver/Nagato_Outfit.jpg + catalog.json.
  - PALTO: siyah, çeneye çıkan dik yaka, inciğe inen çan etek, bilekte açılan geniş kol (içi mor); sağ önde yakadan eteğe inen ince KIZIL ŞERİT
  - BEL: gri kuşak (önde yamuk levha) + kahverengi kemer + altında gri hilal; beyaz ipler, sağ kalçada sarkan KATANA KINI, arkada kahverengi ÇANTA
  - siyah pantolon, beyaz bacak sargısı, burnu açık siyah bot (kp_bitir.py)
python y_ss_kurucu_palto2.py <m|f>   sonra _tmp/kiyafet_bl/kp.sh"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, cv2, kit as K, yeni as Y, takim as TK
from kit import ss, nrm
from atolye import At
from scipy.ndimage import gaussian_filter1d as g1, map_coordinates
from scipy.spatial import cKDTree
g = sys.argv[1] if len(sys.argv) > 1 else "m"; T = Y.Terzi("ss_kurucu_palto", g); o = T.o; j = T.j; AD = T.P.ad; bi = AD.index
UP, ON = np.array([0, 1.0, 0]), np.array([0, 0, 1.0])
TUR = np.array([.070, .080, .150]); TURK = TUR * .6; PANT = np.array([.062, .070, .130]); MOR = np.array([.330, .230, .520]); KIZ = np.array([.720, .150, .190]); GRI = np.array([.265, .325, .510]); KAH = np.array([.290, .165, .120]); IPR = np.array([.880, .870, .830])
MT = np.array([.760, .770, .800]); TEN = np.array([.9, .72, .58])
boya = lambda v, f, c, cu=.9, le=.03, ol=.16, yum=8, e0=.0016: TK.boya(v, f, c, cukur=cu, leke=le, olcek=ol, yum=yum, e0=e0)[:, :3]
kalca = j["Hips"][1]; uc = j["UpperChest"][1]; ny = j["Neck"][1]; zn = j["Neck"][2]; diz = j["LeftLowerLeg"][1]; ay = j["LeftFoot"][1]; gy = j["Chest"][1]
cz = (j["Hips"][2] + zn) / 2; agz = ay + .046 * o                                                     # agz: ninja sandaletinin ağzı (ayak_bak takar)
S = o / 1.1109; et = ay + .56 * (diz - ay); KY0, KY1 = kalca + .024 * S, kalca + .060 * S                  # etek ucu; kahverengi kemerin alt / üst kenarı
OB = (KY0 + KY1) / 2; OH = .050 * S
bel = kalca + .048 * o; pa = ay + .42 * (diz - ay); BIL = 1.80                                          # pantolon ucu; kol ağzı (bilek)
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
def pay_p(y): return (.0092 + .0030 * ss(bel - .08, bel - .22, y) + .0110 * ss(diz + .16, pa, y)) * o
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
B = T.govde_boru(et - .04, ny - .02 * o, lambda y, A: (.013 + .004 * ss(ny - .10 * o, uc, y) + .005 * ss(gy, OB + .06 * o, y) - .006 * ss(OB + .065 * o, OB + .020 * o, y) + .050 * ss(OB - .02 * o, et, y) + .018 * ss(OB - .02 * o, OB - .16 * o, y)) * o, sark=.05)
def kol_eks(p, sd):
    a, b, c = j[sd + "UpperArm"], j[sd + "LowerArm"], j[sd + "Hand"]; O = []
    for u, w in ((a, b), (b, c)): d = w - u; t = ((p - u) @ d) / (d @ d); O.append((t, p - u - np.clip(t, 0, 1)[:, None] * d))
    m = np.linalg.norm(O[0][1], axis=1) <= np.linalg.norm(O[1][1], axis=1)
    return np.where(m, np.minimum(O[0][0], 1), 1 + np.maximum(O[1][0], 0)), np.where(m[:, None], O[0][1], O[1][1])
def kol_r(t, r):
    da = np.linalg.norm(r, axis=1); alt = np.clip(-r[:, 1] / np.maximum(da, 1e-6), 0, 1)
    return (.045 + .014 * ss(.20, 1.10, t) + .012 * ss(1.0, 1.8, t) + .070 * ss(.70, 1.80, t) * alt ** 1.6) * o
def terimler(p):
    d, fi, w = T.Y.isaretli(p, 8); kw = T.Y.al(T.kolW, fi, w); kab = d - (.013 - .002 * ss(.6, .9, kw)) * o
    kab = np.where((kw > .5) & (kol_tmax(p) > BIL + .12), np.maximum(kab, .02), kab)                 # elin ötesi boş
    govde = Y.smin(kab, T.boru_uzak(p, B), .014); kol = np.full(len(p), 9.0)
    for sd, y_ in Y.YON.items():
        t, r = kol_eks(p, sd); da = np.linalg.norm(r, axis=1); k_ = np.where((p[:, 0] * y_ > .04) & (t > .05), da - kol_r(t, r), 9.0); k_ = np.where(t > BIL + .14, np.maximum(k_, .02), k_); kol = np.minimum(kol, k_)
    return govde, kol
def alan(p): gv, kl = terimler(p); return Y.smin(gv, kl, .034)
v, f = K.sdf_ag(alan, [-.80, et - .06, -.40], [.80, ny + .06 * o, .40], h=.0075, yum=1.5, duz=6)
yk = ny - .004 * o; v, f = K.kes(v, f, (yk - v[:, 1]) - .50 * (v[:, 2] - zn))                         # boyun ağzı (Çin yakası buradan çıkar)
v, f = K.kes(v, f, v[:, 1] - et + .006 * o * np.maximum(-np.cos(np.arctan2(v[:, 0], v[:, 2] - cz)), 0) ** 1.5)   # etek: düz, arkada az uzun
for sd, y_ in Y.YON.items():
    t, d = T.kol_t(v, sd); v, f = K.kes(v, f, np.where((v[:, 0] * y_ > .1) & (d < .190 * o), (BIL - t) * .2, .05))
v, f = K.en_buyuk(v, f); v = K.kenar_duz(v, f, sig=.005)
n = K.normaller(v, f); x, y, z = v.T; an = np.arctan2(x, z - cz); kolda = ss(.30, .70, kolW_al(v))
kt_ = kol_tmax(v); ka = np.arctan2(z, np.abs(x) - .3)
govde_k = .0065 * o * ss(OB - OH, et, y) * np.sin(an * 9 + 1.3 * np.sin(an * 3 + .5))                     # etekte aşağı doğru açılan dik katlar
govde_k += .0024 * o * np.exp(-((y - KY1 - .125 * S) / (.030 * o)) ** 2) * np.sin(an * 13 + 1.7 * np.sin(an * 2 + .6))   # kuşağın üstünde büzgü
govde_k += .0022 * o * np.exp(-((y - KY0 - .0) / (.050 * o)) ** 2) * np.sin(an * 15 + 1.1)
kol_k = .0034 * o * ss(.45, 1.35, kt_) * np.sin(ka * 5 + kt_ * 3)
kol_k += .0013 * o * np.exp(-((kt_ - 1.0) / .14) ** 2) * np.sin(ka * 7 + 1.1) 
v = K.duzle(v + n * (govde_k * (1 - kolda) + kol_k * kolda)[:, None], f, 7)
W0 = K.agirlik(v, f, T.Y, T.W, 30); y = v[:, 1]
tt = np.clip((kalca - y) / (kalca - diz), 0, 1); wl = ss(0, 1, tt) * .95; sg = ss(-.10, .10, v[:, 0]); arka = ss(.03, -.10, v[:, 2] - cz); wd = ss(diz + .13, et + .04, y) * (.10 + .74 * arka); Hh = np.zeros_like(W0); Hh[:, bi("Hips")] = 1 - wl
for q_, s_ in (("Left", sg), ("Right", 1 - sg)): Hh[:, bi(q_ + "UpperLeg")] = wl * s_ * (1 - wd); Hh[:, bi(q_ + "LowerLeg")] = wl * s_ * wd
km = (ss(kalca - .02 * o, kalca - .09 * o, y) * (1 - kolda))[:, None]; W0 = W0 * (1 - km) + Hh * km
for sd, y_ in Y.YON.items():
    t, d = T.kol_t(v, sd); b_ = kolda * ss(.12, .36, t) * (v[:, 0] * y_ > .04); m = b_ > 1e-3                  # kol bandının bölgesi (t .38-.62) tamamen kola bağlı
    if not m.any(): continue
    Hk = np.zeros((m.sum(), W0.shape[1])); wq = ss(.62, 1.38, t[m]); Hk[:, bi(sd + "UpperArm")] = 1 - wq; Hk[:, bi(sd + "LowerArm")] = wq; W0[m] = W0[m] * (1 - b_[m, None]) + Hk * b_[m, None]
kv, kW, kf = v.copy(), W0, f; Yc = K.Yuzey(v, f)
V2, F2, src, ast = K.kenarla(v, f, .0046, .064); c = boya(v, f, TUR, .85, .020, yum=12); ko_ = (kolW_al(v) > .5) & (np.abs(v[:, 0]) > .2)
c = np.where((ast > .6)[:, None], np.where(ko_[src][:, None], MOR, TURK), c[src]); tek("palto", V2, F2, c, W0[src]); HED["palto"] = 11000
print("ceket köşe", len(v), "kenar döngüleri", [(len(l), v[l].mean(0).round(2).tolist()) for l in K.donguler(f)])

def ortulu_sil():
    """ceketin HER ZAMAN örttüğü pantolonun arka yarısı silinir (koşuda içinden taşmasın)"""
    sil = 0
    for p in T.parca:
        if p["ad"] != "pant": continue
        vp = p["v"]; m0 = (vp[:, 1] > et + .055 * o) & (vp[:, 1] < bel + .07 * o) & (vp[:, 2] < cz); ort = np.zeros(len(vp), bool); I = np.flatnonzero(m0)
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
    yy = np.linspace(et + .030 * o, kolt, 150); O = np.c_[np.zeros(len(yy)), yy, np.full(len(yy), cz)]; dr = np.tile([s_ * 1.0, 0, 0], (len(yy), 1)); t_ = Yc.isin(O, dr, .6)[0]; ok = np.isfinite(t_) & (t_ < (.24 + .10 * ss(kalca, et, yy)) * o)
    if ok.sum() > 20: P = Y.yumusat(O[ok] + dr[ok] * t_[ok][:, None], 2.5); vv, ff = firca(Yc, P, uc_ince(P, .0010 * o), .0005); tek("dikis", vv, ff, TUR * .58, kopya(vv, kv, kW))


# ================================================================ 4) ZEYTİN YAKA BANDI + OBİ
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


# ---- DİK YAKA: ağzı sağ önde (kızıl şeridin üstünde) kapanır; önde çeneye, yanda / arkada ağız hizasına çıkar; kafadan pay bırakır
Ln = [l for l in K.donguler(kf) if kv[l][:, 1].mean() > uc]; P0 = kv[max(Ln, key=lambda l: kv[l][:, 1].mean())]; bcn = P0[:, 2].mean(); ang = np.arctan2(P0[:, 0], P0[:, 2] - bcn); o_ = np.argsort(ang); P0, ang = P0[o_], ang[o_]
af = np.linspace(-np.pi, np.pi, 240, endpoint=False); BF = g1(np.stack([np.interp(af, ang, P0[:, k], period=2 * np.pi) for k in range(3)], 1), 2.0, axis=0, mode="wrap")
A0, G0, NA_Y, NT = -.44, .012, 220, 18; s_ = .5 - .5 * np.cos(np.pi * np.linspace(0, 1, NA_Y)); th = G0 + s_ * (2 * np.pi - 2 * G0); aa = (A0 + th + np.pi) % (2 * np.pi) - np.pi; ab = np.abs(aa)
B0 = np.stack([np.interp(aa, af, BF[:, k], period=2 * np.pi) for k in range(3)], 1) - UP * .007 * o; rad = nrm(np.c_[B0[:, 0], np.zeros(NA_Y), B0[:, 2] - bcn]); tq = np.linspace(0, 1, NT)
KF = T.v[T.W[:, bi("Head")] > .5]; cene = KF[(KF[:, 2] > KF[:, 2].max() - .045) & (np.abs(KF[:, 0]) < .012)][:, 1].min(); print("çene", round(cene, 3), "yaka dibi önde", round(B0[ab.argmin(), 1], 3))
UST_Y = cene + (.007 + .030 * ss(.55, 1.25, ab)) * o; HY = UST_Y - B0[:, 1]; hgt = HY[:, None] * tq[None]
bas = T.v[(T.v[:, 1] > ny - .03) & (T.v[:, 1] < UST_Y.max() + .02) & (np.abs(T.v[:, 0]) < .13) & (T.kolW < .1)]; ba_, br_ = np.arctan2(bas[:, 0], bas[:, 2] - bcn), np.hypot(bas[:, 0], bas[:, 2] - bcn); r0 = np.hypot(B0[:, 0], B0[:, 2] - bcn); need = np.zeros((NA_Y, NT))
for i_ in range(NA_Y):
    m_a = np.abs((ba_ - aa[i_] + np.pi) % (2 * np.pi) - np.pi) < .22
    for k_ in range(NT): m_ = m_a & (np.abs(bas[:, 1] - B0[i_, 1] - hgt[i_, k_]) < .012); need[i_, k_] = br_[m_].max() + .010 * o - r0[i_] if m_.any() else -1
ofs = np.maximum((.006 + .014 * tq[None] ** 1.3) * o, need); ofs = np.maximum.accumulate(ofs, 1); ofs[:, 0] = 0; ofs = g1(g1(ofs, 9, axis=0, mode="nearest"), 1.2, axis=1, mode="nearest") + .0030 * o * ss(.80, 1.0, tq)[None]; KY = .0052 * o
kn = np.r_[np.full(NA_Y - 40, 0.0), np.linspace(0, 1, 40) ** 2 * 0]; prof = np.concatenate([np.stack([ofs + KY / 2, hgt], 2), np.stack([ofs - KY / 2, hgt], 2)[:, ::-1]], 1)
yav, yaf, _ = Y.supur(B0, rad, np.tile(UP, (NA_Y, 1)), prof, False); m_ = prof.shape[1]; pi_ = np.arange(len(yav)) % m_; ic_y = pi_ >= NT; thh = np.r_[tq, tq[::-1]][pi_]; sira = np.arange(len(yav)) // m_
Wb = kopya(np.repeat(B0, m_, 0), kv, kW); Wn = np.zeros_like(Wb); Wn[:, bi("Neck")] = .60; Wn[:, bi("UpperChest")] = .40; Wy = Wb * (1 - .75 * thh[:, None]) + Wn * .75 * thh[:, None]; Wy = Wy / Wy.sum(1, keepdims=True)
yol = np.r_[0, np.cumsum(np.linalg.norm(np.diff(B0, axis=0), axis=1))]; serit = (yol[sira] < .0112 * o) & ~ic_y
tek("yaka", yav, yaf, np.where(serit[:, None], KIZ, np.where(ic_y[:, None], TUR * .75, boya(yav, yaf, TUR, .7, .015, yum=4))), Wy); HED["yaka"] = 10 ** 7

# ---- KIZIL ŞERİT: yakanın kenarından kuşağa, kuşağın altından etek ucuna (sağa kayar)
XS = B0[:3, 0].mean() + .005 * o; ym = np.linspace(KY1 + .05 * S, B0[0, 1] + .010 * o, 60); um = (ym - ym[0]) / (ym[-1] - ym[0])
bant(on_at(-.050 * S + (XS + .050 * S) * um ** 1.6, ym), .0112 * o, .0030, KIZ, "eri", 1, na=5, dik=False)
ym = np.linspace(et + .003 * o, KY0, 90); um = (KY0 - ym) / (KY0 - et); bant(on_at(-.066 * S - .078 * S * um, ym), .0112 * o, .0030, KIZ, "eri", 1, na=5, dik=False); HED["eri"] = 3000


# ================================================================ 5) BEL: gri kuşak + kahverengi kemer + gri hilal
def kusak(ad, alt, ust, pay, renk, kal, kes_=None, leke=.02):
    """alt / ust: x, z'ye bağlı kenar yükseklikleri; kumaşın kendi yüzeyinden kesilir"""
    m0 = (kolW_al(kv) < .5) & (np.abs(kv[:, 0]) < .24); vq = kv + K.normaller(kv, kf) * pay; F0 = kf[(m0 & (np.abs(kv[:, 1] - OB) < .20))[kf].all(1)]; u_, F0 = np.unique(F0, return_inverse=True); vq, F0, w_ = vq[u_], F0.reshape(-1, 3), kW[u_]
    vq = K.duzle(vq, F0, 8); vq, F0, w_ = K.bol(vq, F0, w_)[:3]
    for s_ in (lambda q: q[:, 1] - alt(q), lambda q: ust(q) - q[:, 1]) + ((kes_,) if kes_ else ()): vq, F0, w_ = K.kes(vq, F0, s_(vq), w_)
    vq, F0, w_ = K.en_buyuk(vq, F0, w_); vq = K.kenar_duz(vq, F0, sig=.0022); V2, F2, src, ast = K.kenarla(vq, F0, kal, .006, adim=4); tek(ad, V2, F2, np.where((ast > .6)[:, None], renk * .6, boya(vq, F0, renk, .5, leke, yum=4)[src]), w_[src]); return vq, F0, w_
on_ = lambda q: q[:, 2] > cz
lv_ust = lambda q: KY1 + S * np.where(on_(q), np.interp(np.abs(q[:, 0]) / S, [0, .096, .150, .30], [.097, .097, .038, .038]), .046)
kusak("kusak", lambda q: np.full(len(q), KY1 - .004 * S), lv_ust, .0050 * o, GRI, .0036, leke=.05)
kusak("kusak", lambda q: np.full(len(q), KY0 - .004 * S), lambda q: np.full(len(q), KY1 + .001 * S), .0030 * o, KAH, .0026)
kusak("kusak", lambda q: KY0 - .042 * S + .012 * S * (np.abs(q[:, 0]) / (.160 * S)) ** 2, lambda q: KY0 + .001 * S - .036 * S * (np.abs(q[:, 0]) / (.165 * S)) ** 2.2, .0050 * o, GRI, .0034, kes_=lambda q: np.where(q[:, 2] > cz, .160 * S - np.abs(q[:, 0]), -1), leke=.05)
for x0 in (-.118, .105): kusak("kusak", lambda q: np.full(len(q), KY0 - .010 * S), lambda q: np.full(len(q), KY1 + .003 * S), .0062 * o, GRI * 1.05, .0028, kes_=lambda q: np.where(q[:, 2] > cz, .0075 * S - np.abs(q[:, 0] - x0 * S), -1))
HED["kusak"] = 9000

# ================================================================ 6) EŞYA: beyaz ipler, katana kını, arkada çanta
Hk1 = lambda n_: np.eye(len(AD))[bi("Hips")][None].repeat(n_, 0)
def ipcik(P, r, ad="ip", renk=IPR, W=None, yum=1.2):
    P = Y.yumusat(Y.yeniden(np.asarray(P, float), max(14, int(np.linalg.norm(np.diff(P, axis=0), axis=1).sum() / .004))), yum); T_ = nrm(np.gradient(P, axis=0)); N = nrm(np.cross(T_, np.where(np.abs(T_[:, 1:2]) < .9, UP, ON))); L_ = At.fitil(P, N, r); vv, ff = L_[0], L_[1]; tek(ad, vv, ff, np.tile(renk, (len(vv), 1)), Hk1(len(vv)) if W is None else kopya(vv, kv, kW))
def onde(L_, pay=.012):
    L_ = np.array(L_, float) * S; P = on_at(L_[:, 0], L_[:, 1] + OB); return P + ON * pay * o
ipcik(onde([(-.096, .020), (-.095, 0), (-.097, -.030), (-.112, -.060)]), .0024 * o); ipcik(onde([(-.096, -.020), (-.078, -.045), (-.070, -.066), (-.084, -.062), (-.097, -.036)]), .0024 * o)                    # kemere dolanan ip + ilmek
ipcik(onde([(-.100, -.045), (-.128, -.090), (-.132, -.115), (-.112, -.142)], .008), .0023 * o, W=1); ipcik(onde([(.152, .000), (.150, -.030), (.158, -.066)], .010), .0024 * o)
def yanda(y, z, s_):
    t_ = Yc.isin(np.array([[0, y, z]]), np.array([[s_ * 1.0, 0, 0]]), .4)[0][0]; return s_ * (t_ if np.isfinite(t_) else .17)
KP = np.array([[yanda(OB, cz + .055 * S, -1) - .020 * S, OB + .030 * S, cz + .070 * S], [0, OB - .100 * S, cz + .020 * S], [0, OB - .230 * S, cz - .045 * S], [0, OB - .345 * S, cz - .125 * S]])
for i_ in (1, 2, 3): KP[i_, 0] = min(yanda(KP[i_, 1], KP[i_, 2], -1) - .024 * S, KP[i_ - 1, 0] - .012 * S)
P = Y.yumusat(Y.yeniden(KP, 60), 6); T_ = nrm(np.gradient(P, axis=0)); N = nrm(np.cross(T_, np.tile([0, .3, 1.0], (60, 1)))); Bn = np.cross(T_, N); a_ = np.linspace(0, 2 * np.pi, 16, endpoint=False); ol = np.ones(60); ol[:2], ol[-3:] = (.86, .97), (.96, .84, .55)
vv, ff, _ = Y.supur(P, N, Bn, np.stack([np.stack([np.cos(a_) * .0100 * S * q, np.sin(a_) * .0185 * S * q], 1) for q in ol])); sr = np.arange(len(vv)) // 16; tek("sark1", vv, ff, np.where((sr < 4)[:, None] | (sr > 55)[:, None], np.array([.30, .29, .33]), np.array([.105, .085, .100])), Hk1(len(vv)))
for i0, n_ in ((8, 4), (20, 3)):                                                                        # kının ip sargısı
    for q in range(n_):
        k_ = i0 + q * 1.15; c_ = np.array([np.interp(k_, np.arange(60), P[:, z_]) for z_ in range(3)]); i_ = int(k_); b_ = np.linspace(0, 2 * np.pi, 26); R_ = c_ + np.outer(np.cos(b_) * .0122 * S, N[i_]) + np.outer(np.sin(b_) * .0207 * S, Bn[i_]); ipcik(R_, .0027 * o, "sark1", yum=.4)
u_ = np.linspace(0, 1, 30)[:, None]; ipcik(P[21] * (1 - u_) + (P[21] + [-.004, -.150 * S, .030 * S]) * u_ - N[21] * 0 + np.c_[-.014 * S * np.ones(30) - .012 * S * np.sin(u_[:, 0] * 3), np.zeros(30), .012 * S * np.sin(u_[:, 0] * 5)], .0029 * o, "sark1")          # sarkan ip ucu
ipcik(np.array([P[8] + [0, 0, 0], [P[8][0] * .97, OB - .030 * S, P[8][2] + .012], [yanda(OB, cz + .05 * S, -1), OB + .006 * S, cz + .05 * S]]) - [.010 * S, 0, 0], .0030 * o)                                       # kını kemere bağlayan ip
HED["sark1"] = 10 ** 7; HED["ip"] = 10 ** 7

t_ = Yc.isin(np.array([[0, OB - .012 * S, cz]]), np.array([[0, 0, -1.0]]), .4)[0][0]; cz_ = cz - t_ - .024 * S; CC = np.array([0, OB - .026 * S, cz_]); KA = np.array([.42, .255, .165])
def kutu(c_, yari, r, ad, renk, egr=0.0, h=.0042):
    """yuvarlak köşeli deri kutu; egr: bele göre içbükey sarılma"""
    yari = np.array(yari) * S; r = r * S
    def al_(p): q = p - c_; q = np.c_[q[:, 0], q[:, 1], q[:, 2] - egr * q[:, 0] ** 2 / S]; e = np.abs(q) - (yari - r); return np.linalg.norm(np.maximum(e, 0), axis=1) + np.minimum(e.max(1), 0) - r
    pd = yari + [.012, .012, .012 + abs(egr) * yari[0] ** 2 / S]; vv, ff = K.sdf_ag(al_, list(c_ - pd), list(c_ + pd), h=h, yum=.8, duz=3); tek(ad, vv, ff, boya(vv, ff, renk, .7, .06, ol=.05, yum=4), Hk1(len(vv))); return vv, ff
kutu(CC, (.082, .046, .026), .014, "esya", KA, 2.4); kutu(CC + [0, .018 * S, -.006 * S], (.086, .032, .026), .012, "esya", KA * .84, 2.4)               # gövde + kapak
for s_ in (-1, 1):
    x0 = s_ * .046 * S; kutu(CC + [x0, .004 * S, -.010 * S + 2.4 * x0 ** 2 / S], (.0085, .046, .0265), .005, "esya", KA * .55, 0, .0032)
    vv, ff = disk(CC + [x0, -.024 * S, -.0360 * S + 2.4 * x0 ** 2 / S], [0, 0, -1.0], .0062 * S, .0030); tek("esya", vv, ff, np.tile(MT, (len(vv), 1)), Hk1(len(vv)))
HED["esya"] = 5200


# ================================================================ 13) TEN: boyun (yakanın içi) + sol bilek (kol ağzından ele): oyun takımın altında gövdeyi gizler
tv, tf, tW = [], [], []
t, _ = T.kol_t(T.v, "Left")
tR, _ = T.kol_t(T.v, "Right")
for s_ in (np.where((T.v[:, 0] > .05) & (T.kolW > .3), np.minimum(t - 1.60, 1.99 - t), -1), np.where((T.v[:, 0] < -.05) & (T.kolW > .3), np.minimum(tR - 1.60, 1.99 - tR), -1), np.where((T.kolW < .1) & (T.W[:, bi("Head")] < .5) & (np.abs(T.v[:, 0]) < .115 * o), np.minimum(T.v[:, 1] - (ny - .105 * o), (ny + .090 * o) - T.v[:, 1]), -1)):
    q, fq, Wq, nq = K.kes(T.v, T.f, s_, T.W, T.n); q, fq, Wq, nq = K.en_buyuk(q, fq, Wq, nq); tv.append(q + nrm(nq) * .0006); tf.append(fq + sum(len(x_) for x_ in tv[:-1])); tW.append(Wq)
tv, tf, tW = np.concatenate(tv), np.concatenate(tf), np.concatenate(tW); tek("ten", tv, tf, np.tile(TEN, (len(tv), 1)), tW)


def say_yaz(ad):
    ag = {}
    for p in T.parca:
        if not np.isfinite(p["v"]).all(): print("SONLU DEĞİL", p["ad"], int((~np.isfinite(p["v"])).any(1).sum()))
        ag[p["ad"]] = ag.get(p["ad"], 0) + len(p["f"])
    print(ad, "üçgen", sum(ag.values()), sorted(ag.items(), key=lambda q: -q[1])[:24]); T.sade(HED)
    os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); T.yaz(ad + "_" + g, "ozgun"); print("YAZILDI", ad, g)
say_yaz("ss_kurucu_palto")
print("BITTI ss_kurucu_palto", g)
