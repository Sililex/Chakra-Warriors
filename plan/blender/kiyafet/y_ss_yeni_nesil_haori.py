"""ss_yeni_nesil2: Shinsedai Haori (m + f) - referanstan SIFIRDAN (2026-12-28 ikinci). Kaynak: refs/outfits_ss/all/konohamaru_outfit_2/Konohamaru_Outfit_2.png
  - CEKET: açık gri-yeşil, düz kutu kesim, kasıkta biter, yatay kapitone dikişli; ortada boğazdan eteğe DİK lacivert kapama şeridi; bileğe inen kol + lacivert manşet
  - ATKI: mavi, boyunda kalın sarılı tur; arkadan bileğe yakın inen tek düz uç
  - kahve-mor diz altı pantolon, sağ uylukta iki beyaz sargı + lacivert kılıf, lacivert bilek botu (yn_bitir.py)
python y_ss_yeni_nesil_haori.py <m|f>   sonra _tmp/kiyafet_bl/yn.sh
"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, cv2, kit as K, yeni as Y, takim as TK
from kit import ss, nrm
from atolye import At
from scipy.ndimage import gaussian_filter1d as g1, gaussian_filter, map_coordinates
from scipy.spatial import cKDTree
g = sys.argv[1] if len(sys.argv) > 1 else "m"; T = Y.Terzi("ss_yeni_nesil2", g); o = T.o; j = T.j; AD = T.P.ad; bi = AD.index
UP, ON = np.array([0, 1.0, 0]), np.array([0, 0, 1.0])
MOR = np.array([.500, .560, .560]); AST = MOR * .72; LAC = np.array([.115, .135, .300]); PANT = np.array([.355, .320, .360]); ATK = np.array([.110, .400, .580]); SAR = np.array([.900, .890, .860]); KLF = np.array([.130, .150, .310]); MT = np.array([.560, .600, .760]); TEN = np.array([.82, .70, .54])
boya = lambda v, f, c, cu=.9, le=.03, ol=.16, yum=8, e0=.0016: TK.boya(v, f, c, cukur=cu, leke=le, olcek=ol, yum=yum, e0=e0)[:, :3]
kalca = j["Hips"][1]; uc = j["UpperChest"][1]; ny = j["Neck"][1]; zn = j["Neck"][2]; diz = j["LeftLowerLeg"][1]; ay = j["LeftFoot"][1]; gy = j["Chest"][1]
cz = (j["Hips"][2] + zn) / 2; agz = ay + .046 * o                                                     # agz: ninja sandaletinin ağzı (ayak_bak takar)
S = o / 1.1109; YM = lambda m_: kalca + (m_ - .995) * S                                                  # referanstan ölçülen yükseklik (metre) → bu beden
YB = lambda m_: ay + (m_ - .110) / (.564 - .110) * (diz - ay)                                           # diz altı ölçüsü
et = YM(.924); pa = YB(.238); bel = YM(1.045); BIL = 1.92; SU = YB(.150); O0, O1 = YM(.945), YM(1.055)          # etek ucu, paça, kol ağzı, sargının altı, obinin altı / üstü
hw = lambda y: S * np.interp(y, [et, YB(.51), YM(.73), O0], [.040, .034, .018, .002])                             # yırtmacın yarısı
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
def pay_p(y): return (.0095 + .0080 * ss(bel - .08, bel - .24, y) + .0120 * ss(diz + .16, pa + .06, y)) * o
def alan_p(p): d, fi, w = T.Y.isaretli(p, 8); return Y.smin(d - pay_p(p[:, 1]), T.boru_uzak(p, kb), .008)
v, f = K.sdf_ag(alan_p, [-.30, pa - .04, -.22], [.30, bel + .03, .22], h=.0070, yum=1.3, duz=5); v, f = K.kes(v, f, bel - v[:, 1]); v, f = K.kes(v, f, v[:, 1] - pa); v, f = K.en_buyuk(v, f); v = K.kenar_duz(v, f)
n = K.normaller(v, f); x, y, z = v.T; ba = np.where(x > 0, 1, -1); YJ = [ay, diz, j["LeftUpperLeg"][1]]
lx = x - ba * np.interp(y, YJ, [abs(j["LeftFoot"][0]), abs(j["LeftLowerLeg"][0]), abs(j["LeftUpperLeg"][0])]); lz = z - np.interp(y, YJ, [j["LeftFoot"][2], j["LeftLowerLeg"][2], j["LeftUpperLeg"][2]]); an = np.arctan2(lx * ba, lz)   # 0 ön, + dış yan
h = .0034 * np.exp(-((y - pa - .060 * o) / (.040 * o)) ** 2) * np.sin((y - pa) / o * 100 + 1.3 * np.sin(an * 2 + ba) + .6 * np.sin(an * 3 + .4))   # duble paçanın üstünde yığılma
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
B = T.govde_boru(et - .04, ny - .02 * o, lambda y, A: (.014 + .004 * ss(ny - .10 * o, uc, y) + .010 * ss(gy + .05, YM(.96), y) + (.012 * ss(uc, gy, y) if g == "f" else 0)) * o, sark=.05)
def kol_eks(p, sd):
    a, b, c = j[sd + "UpperArm"], j[sd + "LowerArm"], j[sd + "Hand"]; O = []
    for u, w in ((a, b), (b, c)): d = w - u; t = ((p - u) @ d) / (d @ d); O.append((t, p - u - np.clip(t, 0, 1)[:, None] * d))
    m = np.linalg.norm(O[0][1], axis=1) <= np.linalg.norm(O[1][1], axis=1)
    return np.where(m, np.minimum(O[0][0], 1), 1 + np.maximum(O[1][0], 0)), np.where(m[:, None], O[0][1], O[1][1])
def kol_r(t, r):
    da = np.linalg.norm(r, axis=1); alt = np.clip(-r[:, 1] / np.maximum(da, 1e-6), 0, 1)
    return (np.interp(t, [0, .5, 1, 1.5, 1.95], [.047, .046, .043, .035, .030]) + .001 * ss(.9, 1.9, t) * alt ** 1.6) * o
def terimler(p):
    d, fi, w = T.Y.isaretli(p, 8); kw = T.Y.al(T.kolW, fi, w); kab = d - .0130 * o
    kab = np.where((kw > .5) & (kol_tmax(p) > BIL + .12), np.maximum(kab, .02), kab)                 # elin ötesi boş
    govde = Y.smin(kab, T.boru_uzak(p, B), .014); kol = np.full(len(p), 9.0)
    for sd, y_ in Y.YON.items():
        t, r = kol_eks(p, sd); da = np.linalg.norm(r, axis=1); k_ = np.where((p[:, 0] * y_ > .04) & (t > .05), da - kol_r(t, r), 9.0); k_ = np.where(t > BIL + .14, np.maximum(k_, .02), k_); kol = np.minimum(kol, k_)
    uz_ = d > .115 * o; return np.where(uz_, np.maximum(govde, .02), govde), np.where(uz_, np.maximum(kol, .02), kol)
def alan(p): gv, kl = terimler(p); return Y.smin(gv, kl, .046)
v, f = K.sdf_ag(alan, [-.80, et - .06, -.40], [.80, ny + .06 * o, .40], h=.0075, yum=1.5, duz=6); v, f = K.kes(v, f, .28 - v[:, 2]); v, f = K.kes(v, f, YM(1.452) - v[:, 1]); v, f = K.en_buyuk(v, f)
ZY = zn - .004 * o; RX, RZ = .076 * o * (1 if g == "m" else .90), .066 * o * (1 if g == "m" else .92); v, f = K.kes(v, f, np.where(v[:, 1] > uc, np.hypot(v[:, 0] / RX, (v[:, 2] - ZY) / RZ) - 1, 1.0) * .08)                         # boyun ağzı (Çin yakası buradan çıkar)
v, f = K.kes(v, f, v[:, 1] - et + .006 * o * np.maximum(-np.cos(np.arctan2(v[:, 0], v[:, 2] - cz)), 0) ** 1.5)   # etek: düz, arkada az uzun
for sd, y_ in Y.YON.items():
    t, d = T.kol_t(v, sd); v, f = K.kes(v, f, np.where((v[:, 0] * y_ > .200 * S) & (d < .180 * o), (BIL - t) * .2, .05))
v, f = K.en_buyuk(v, f); v = K.kenar_duz(v, f, sig=.005)
n = K.normaller(v, f); x, y, z = v.T; an = np.arctan2(x, z - cz); kolda = ss(.30, .70, kolW_al(v))
kt_ = kol_tmax(v); ka = np.arctan2(z, np.abs(x) - .3)
govde_k = 0 * y
govde_k += .0010 * o * np.sin(an * 5 + 1.1 * np.sin(y / o * 30)) * ss(et, et + .05, y)
kol_k = .0024 * o * ss(.35, .60, kt_) * np.sin(kt_ * 21 + 1.6 * np.sin(ka * 2 + .5)) * ss(1.35, 1.10, kt_)
kol_k += .0012 * o * np.exp(-((kt_ - 1.0) / .14) ** 2) * np.sin(ka * 7 + 1.1)
v = K.duzle(v + n * (govde_k * (1 - kolda) + kol_k * kolda)[:, None], f, 7)
W0 = K.agirlik(v, f, T.Y, T.W, 30); y = v[:, 1]
MK = [kalca, (j["Spine"][1] + gy) / 2, (gy + uc) / 2, (uc + ny) / 2]; Hg = np.zeros_like(W0)                 # gövde: ağırlık boyca yumuşak geçer, eğilince kumaş göğüs altında katlanmaz
for i_, q_ in enumerate(("Hips", "Spine", "Chest", "UpperChest")): Hg[:, bi(q_)] = np.interp(y, MK, np.eye(4)[i_])
km = (.96 * ss(ny - .005 * o, uc - .01 * o, y) * ss(kalca - .02 * o, kalca + .07 * o, y) * ss(.175 * o, .110 * o, np.abs(v[:, 0])) * (1 - kolda))[:, None]; W0 = W0 * (1 - km) + Hg * km
tt = np.clip((kalca - y) / max(.05, kalca - et), 0, 1); wl = np.minimum(tt * 1.6, 1) * (.62 + .35 * ss(.045, .115, np.abs(v[:, 0]))); sg = ss(-.075, .075, v[:, 0]); Hh = np.zeros_like(W0); Hh[:, bi("Hips")] = 1 - wl; Hh[:, bi("LeftUpperLeg")] = wl * sg; Hh[:, bi("RightUpperLeg")] = wl * (1 - sg)
km = (ss(kalca - .04 * o, kalca - .10 * o, y) * (1 - kolda))[:, None]; W0 = W0 * (1 - km) + Hh * km
for sd, y_ in Y.YON.items():
    t, d = T.kol_t(v, sd); b_ = kolda * ss(.12, .36, t) * (v[:, 0] * y_ > .04); m = b_ > 1e-3                  # kol bandının bölgesi (t .38-.62) tamamen kola bağlı
    if not m.any(): continue
    Hk = np.zeros((m.sum(), W0.shape[1])); wq = ss(.62, 1.38, t[m]); Hk[:, bi(sd + "UpperArm")] = 1 - wq; Hk[:, bi(sd + "LowerArm")] = wq; W0[m] = W0[m] * (1 - b_[m, None]) + Hk * b_[m, None]
Ln = [l for l in K.donguler(f) if v[l][:, 1].mean() > uc and np.abs(v[l][:, 0]).max() < .16 * o]; P0 = v[max(Ln, key=len)].copy(); print("boyun ağzı", len(Ln), P0.min(0).round(3), P0.max(0).round(3))
Yk0 = K.Yuzey(v.copy(), f); kv0, kf0, kW0 = v.copy(), f, W0.copy()                                                                                  # yırtmaç açılmadan önceki kumaş (obi buna oturur)
kv, kW, kf = v.copy(), W0, f; Yc = K.Yuzey(v, f); V2, F2, src, ast = K.kenarla(v, f, .0040, .012); tek("ceket", V2, F2, np.where((ast > .1)[:, None], AST, boya(v, f, MOR, .85, .030, yum=12)[src]), W0[src])
T.sade({"ceket": 13000}); SC = [q_ for q_ in T.parca if q_["ad"] == "ceket"][-1]; HED["ceket"] = 10 ** 7
sv, sf = SC["v"], SC["f"]; ns = K.normaller(sv, sf); kd = kolW_al(sv); m_ = ((sv[:, 1] < O0) & (kd < .5))[sf].all(1) | ((kd > .5) & (kol_tmax(sv) > 1.1))[sf].all(1); m_ &= ~(np.abs(SC["c"][:, :3] - LAC).sum(1) < .15)[sf].any(1); u_, F = np.unique(sf[m_], return_inverse=True)            # lila-mavi astar: eteğin ve kol ağzının içi
tek("ceket", sv[u_] - ns[u_] * .0034, F.reshape(-1, 3)[:, ::-1], boya(sv[u_], F.reshape(-1, 3), AST, .4, .01, yum=4), SC["W"][u_]); print("ceket", len(kv), "sade", len(sf), "astar", int(m_.sum()))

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

kolt = j["LeftUpperArm"][1] - .160 * o
for s_ in (1, -1):                                                                                      # yan dikiş
    yy = np.linspace(et + .02 * S, YM(1.20), 160); O = np.c_[np.zeros(len(yy)), yy, np.full(len(yy), cz)]; dr = np.tile([s_ * 1.0, 0, 0], (len(yy), 1)); t_ = Yc.isin(O, dr, .6)[0]; ok = np.isfinite(t_)
    if ok.sum() > 20: P = Y.yumusat(O[ok] + dr[ok] * t_[ok][:, None], 2.5); vv, ff = firca(Yc, P, uc_ince(P, .0010 * o), .0005); tek("dikis", vv, ff, MOR * .58, kopya(vv, kv, kW))


for a_ in np.r_[np.linspace(.30, 2.84, 13), -np.linspace(.30, 2.84, 13)]:                                  # referanstaki dikey fitiller
    yy = np.linspace(et + .014 * S, YM(1.22) if 1.0 < abs(a_) < 2.1 else YM(1.36), 110); O = np.c_[np.zeros(110), yy, np.full(110, cz)]; dr = np.tile([np.sin(a_), 0, np.cos(a_)], (110, 1)); t_ = Yc.isin(O, dr, .6)[0]; ok = np.isfinite(t_) & (t_ < .24 * o)
    if ok.sum() > 30: P = Y.yumusat(O[ok] + dr[ok] * t_[ok][:, None], 2.5); vv, ff = firca(Yc, P, uc_ince(P, .0011 * o), .0004); tek("dikis", vv, ff, MOR * .84, kopya(vv, kv, kW))
HED["dikis"] = 16000


# ================================================================ 4) LACİVERT ORTA BİYE + KATLI MANŞET
capraz = lambda y: 0 * y
bant_kes(kv, kf, kW, np.where(kv[:, 2] > cz, .0125 * S - np.abs(kv[:, 0] - capraz(kv[:, 1])), -.05), LAC, "cizgi", .0024); HED["cizgi"] = 1600
for s_ in (1, -1):                                                                                      # biyenin iki yanındaki dikiş
    yy = np.linspace(et + .004, YM(1.40), 160); O = np.c_[s_ * .0150 * S + capraz(yy), yy, np.full(160, .6)]; t_ = Yc.isin(O, np.tile(-ON, (160, 1)), .8)[0]; ok = np.isfinite(t_); P = Y.yumusat(O[ok] - ON * t_[ok][:, None], 2.0); vv, ff = firca(Yc, P, np.full(len(P), .0011 * S), .0006); tek("dikis", vv, ff, MOR * .42, kopya(vv, kv, kW))
v, f = K.sdf_ag(lambda p: np.where(kol_tmax(p) > 1.6, alan(p), .05) - .0026 * o, [-.62, j["LeftHand"][1] - .14, -.20], [.62, j["LeftLowerArm"][1] + .06, .20], h=.0050, yum=1.4, duz=6)
for sd, y_ in Y.YON.items(): t, uz = T.kol_t(v, sd); v, f = K.kes(v, f, np.where(v[:, 0] * y_ > 0, np.minimum(np.minimum(1.940 - t, t - 1.795) * .25, np.where(uz < .125 * o, .05, -.05)), .05))
v, f = K.en_buyuk(v, f, en_az=.3); v = K.kenar_duz(v, f, sig=.005); w = kopya(v, kv, kW); V2, F2, src, ast = K.kenarla(v, f, .0032, .008, adim=4); tek("manset", V2, F2, np.where((ast > .6)[:, None], LAC * .6, boya(v, f, LAC, .6, .02, yum=5)[src]), w[src]); HED["manset"] = 3000


# ================================================================ 5) ATKI: sıkı üst tur + omuzlara yayılan alt tur + arkada bileğe inen geniş uç
NA, C0 = 144, np.array([0, YM(1.400), zn]); th = np.linspace(-np.pi, np.pi, NA, endpoint=False); rd = np.stack([np.sin(th), 0 * th, np.cos(th)], 1); on_ = (1 + np.cos(th)) / 2; yan = np.sin(th) ** 2          # th: 0 ön, + karakterin solu
def boyun_r(y): t_ = T.Y.isin(np.tile([0, y, zn], (NA, 1)), rd, .14)[0]; ok = np.isfinite(t_); return g1(np.interp(np.arange(NA), np.flatnonzero(ok), t_[ok], period=NA), 4, mode="wrap")
rb = np.maximum(boyun_r(YM(1.445)), boyun_r(YM(1.470))); rb = np.minimum(rb, .080 * S)
def halka_ag(G, renk, ad, W):
    """G (na, m, 3): iki yönde kapalı ağ (atkı turu)"""
    na, m = G.shape[:2]; i, j_ = (x.ravel() for x in np.meshgrid(np.arange(na), np.arange(m), indexing="ij")); q = lambda a, b: (a % na) * m + b % m; F = np.r_[np.c_[q(i, j_), q(i + 1, j_), q(i + 1, j_ + 1)], np.c_[q(i, j_), q(i + 1, j_ + 1), q(i, j_ + 1)]]; V = G.reshape(-1, 3)
    if np.einsum("ij,ij->i", V[F[:, 0]], np.cross(V[F[:, 1]], V[F[:, 2]])).sum() < 0: F = F[:, ::-1]
    V = K.duzle(V, F, 1); tek(ad, V, F, boya(V, F, renk, 1.3, .03, ol=.10, yum=4), W)
def it(P, pay):
    """ceketin içinde kalan noktayı dışarı iter"""
    for _ in range(4): d_ = alan(P); e = .002; gr = np.stack([alan(P + e * np.eye(3)[k]) - d_ for k in range(3)], 1); P = P + nrm(gr) * np.maximum(pay - d_, 0)[:, None]
    return P
el = np.radians(-4 * on_ ** 2 + 19 * yan ** 1.2 - 2 * (1 - on_) ** 2); dq = rd * np.cos(el)[:, None] + UP * np.sin(el)[:, None]; t_ = Yc.isin(np.tile(C0, (NA, 1)), dq, .5)[0]; ok = np.isfinite(t_); R0 = g1(np.interp(np.arange(NA), np.flatnonzero(ok), t_[ok], period=NA), 3, mode="wrap"); R0 = np.minimum(R0, .150 * S) + .010 * S * np.exp(-((th - 1.35) / .30) ** 2)
Q = C0 + dq * R0[:, None]; A0 = rd * (rb + .016 * S)[:, None] + [0, 0, zn] + UP * (YM(1.462) - .006 * S * on_)[:, None]; NU = 26; u = np.linspace(0, 1, NU)[None, :, None]; duz_ = A0[:, None] * (1 - u) + Q[:, None] * u; Nq = nrm(np.cross(Q - A0, np.roll(A0, -1, 0) - np.roll(A0, 1, 0))); Nq = Nq * np.sign((Nq * (rd + UP * .6)).sum(1))[:, None]; uu = u[0, :, 0]; TH = th[:, None]
kv_ = lambda f_, x0, s0, d0: -d0 * np.exp(-((uu[None] - f_ - x0) / s0) ** 2)                                                                       # kıvrım oluğu: tur boyunca kayar
sis = .026 * S * np.sin(np.pi * uu[None] ** .85) ** .55 + S * (kv_(.10 * np.sin(TH + .5), .42, .045, .0105) * (.35 + .65 * ss(-.9, .5, np.sin(TH * 1 + .3))) + kv_(.13 * np.sin(TH * 1.0 - 1.2) + .04 * np.sin(3 * TH), .70, .040, .0085) * ss(-.6, .5, np.cos(TH + .9)) + kv_(-.10 * np.sin(TH + 1.0), .24, .040, .0065) * ss(-.3, .6, -np.cos(TH + .4)))
dis_ = duz_ + Nq[:, None] * np.maximum(sis, .002 * S)[..., None]; ic_ = duz_[:, ::-1] - Nq[:, None] * .004 * S; dis_ = it(dis_.reshape(-1, 3), .0085 * S).reshape(dis_.shape); ic_ = it(ic_.reshape(-1, 3), .0008).reshape(ic_.shape); GA = np.concatenate([dis_, ic_[:, 1:-1:3]], 1)
def atki_W(P, ust): w = kopya(P, kv, kW); Wn = np.zeros_like(w); Wn[:, bi("Neck")] = .40; Wn[:, bi("UpperChest")] = .60; return w * (1 - ust[:, None]) + Wn * ust[:, None]
GAv = GA.reshape(-1, 3); halka_ag(GA, ATK, "atki", atki_W(GAv, np.clip(1 - .9 * np.r_[uu, uu[::-1][1:-1:3]][None].repeat(NA, 0).ravel(), .25, 1)))
fi = np.linspace(0, 2 * np.pi, 22, endpoint=False); a_, b_ = .0270 * S, .0360 * S; olk = 1 - .30 * np.exp(-((((fi[None] - .15 - .55 * np.sin(TH + 2.0)) + np.pi) % (2 * np.pi) - np.pi) / .20) ** 2)                                      # üst tur: boğaza sarılı, ortasında yatık oluk
M0 = rd * (rb + .018 * S)[:, None] + [0, 0, zn] + UP * (YM(1.466) - .010 * S * on_ + .004 * S * np.sin(th * 2 + .8))[:, None]; GU = M0[:, None] + rd[:, None] * (np.cos(fi)[None] * a_ * olk)[..., None] + UP * (np.sin(fi)[None] * b_ * olk + np.cos(fi)[None] * -.006 * S)[..., None]
halka_ag(GU, ATK, "atki", atki_W(GU.reshape(-1, 3), np.ones(NA * 22)))
yy = np.r_[np.linspace(YM(1.425), et, 44)[:-1], np.linspace(et, YB(.150), 60)]; NX = 15; ux = np.linspace(-1, 1, NX); en_ = S * np.interp(yy, [YB(.085), YM(1.30), YM(1.425)], [.090, .086, .062]); X = en_[:, None] * .72 * ux[None]; O = np.c_[X.ravel(), np.repeat(yy, NX), np.full(len(yy) * NX, cz)]; z = np.full(len(O), np.nan)
for Y_ in (Yc, Yp): t_ = Y_.isin(O, np.tile(-ON, (len(O), 1)), .5)[0]; q = cz - np.where(np.isfinite(t_), t_, np.nan); z = np.fmin(z, q)
z = z.reshape(X.shape); zm = np.nanmin(np.where(np.isfinite(z), z, 9), 1); zm[zm > 1] = np.nan; zm = np.interp(np.arange(len(yy)), np.flatnonzero(np.isfinite(zm)), zm[np.isfinite(zm)]); asagi = ss(YM(1.20), et, yy); zk = np.minimum.accumulate(zm); zz = (zm * (1 - asagi) + zk * asagi); zz = g1(zz, 2.5, mode="nearest") - .009 * S - .030 * S * ss(et, YB(.150), yy)
kat_ = .0045 * S * ss(YM(1.42), YM(1.20), yy)[:, None] * np.sin(ux[None] * 5.2 + 1.1 * np.sin(yy[:, None] / S * 5)) + .012 * S * (ux[None] ** 2) * ss(YM(1.25), YM(1.42), yy)[:, None]; Zs = np.where(np.isfinite(z), np.minimum(zz[:, None] + kat_, z - .004 * S), zz[:, None] + kat_)
PV = np.stack([X + .006 * S * np.sin(yy[:, None] / S * 4.2) * ss(et + .1, YB(.2), yy)[:, None], np.repeat(yy[:, None], NX, 1) + .012 * S * (1 - np.abs(ux))[None] * ss(et - .08, YB(.150), yy)[:, None], gaussian_filter(Zs, (1.2, .8), mode="nearest")], 2).reshape(-1, 3); q = np.arange(len(yy) * NX).reshape(len(yy), NX); a, b, c_, e = (x.ravel() for x in (q[:-1, :-1], q[1:, :-1], q[1:, 1:], q[:-1, 1:])); F = np.r_[np.c_[a, b, c_], np.c_[a, c_, e]]
if K.normaller(PV, F)[:, 2].mean() > 0: F = F[:, ::-1]
UK = np.zeros((len(PV), kW.shape[1])); MK2 = [kalca, (j["Spine"][1] + gy) / 2, (gy + uc) / 2, (uc + ny) / 2]
for i_, q_ in enumerate(("Hips", "Spine", "Chest", "UpperChest")): UK[:, bi(q_)] = np.interp(PV[:, 1], MK2, np.eye(4)[i_])
cA = boya(PV, F, ATK, .8, .04, ol=.12, yum=6)
for yon_ in (1, -1):                                                                                     # iki yüzlü kumaş: ön yüz (bacak arasından görünen) biraz koyu
    n_ = K.normaller(PV, F)
    if yon_ == 1: V2, F2, src, ast = K.kenarla(PV, F, .0034, .006, adim=4); tek("atki", V2, F2, cA[src], UK[src])
    else: tek("atki", PV - n_ * .0036, F[:, ::-1], cA * .80, UK)
HED["atki"] = 15000


# ================================================================ 6) SAĞ UYLUKTA iki beyaz sargı + lacivert kayış + uzun kılıf
a, b = j["RightUpperLeg"], j["RightLowerLeg"]; e = nrm((b - a)[None])[0]; mrk = lambda yy_: a + (b - a) * ((a[1] - yy_) / (a[1] - b[1]))
for i, y0 in enumerate((.735, .690)): vv, ff, _, _, _ = Y.halka(T, Yp, mrk(YM(y0)), e, .0240 * S, .0024, yuk=.0014 + .0006 * (i % 2), na=80, egim=((.05, -.04)[i % 2], .03), ic=.002); tek("bant", vv, ff, boya(vv, ff, SAR, .5, .02, yum=2), kopya(vv, pv, pW))
mer = mrk(YM(.712)); HED["bant"] = 1300
dq = nrm(np.array([[-.96, 0, .28]]))[0]; q, nq = At.at(Yp, (mer + dq * .02)[None], dq, .25); Zt = nrm((nq[0] * [1, 0, 1])[None])[0]; Yt_ = nrm((-e - Zt * (-e @ Zt))[None])[0]; Xt = np.cross(Yt_, Zt); Wes = kopya(q[:1], pv, pW); q0 = q[0] + Zt * .0060; R_ = lambda vv: np.repeat(Wes, len(vv), 0)
vv, ff = Y.kutu(q0 + Zt * .0130 * S - Yt_ * .012 * S, Xt, Yt_, Zt, .0290 * S, .086 * S, .0125 * S, .0060); tek("esya", vv, ff, boya(vv, ff, KLF * 1.15, .6, .02, yum=3), R_(vv))
vv, ff = Y.kutu(q0 + Zt * .0270 * S + Yt_ * .046 * S, Xt, Yt_, Zt, .0305 * S, .031 * S, .0030, .0024); tek("esya", vv, ff, boya(vv, ff, KLF * .9, .6, .02, yum=3), R_(vv))
vv, ff = disk(q0 + Zt * (.0298 * S) + Yt_ * .026 * S, Zt, .0048 * S, .0022 * S); tek("esya", vv, ff, MT * .80, R_(vv)); HED["esya"] = 1200


# ================================================================ 7) TEN: boyun, iki bilek (kol ağzından ele), baldır (paçadan ayakkabıya)
tL, tR = T.kol_t(T.v, "Left")[0], T.kol_t(T.v, "Right")[0]; kol_, bas_ = T.kolW > .3, T.W[:, bi("Head")] < .5
for s_, az in ((np.where((T.v[:, 0] > .05) & kol_, np.minimum(tL - 1.60, 2.07 - tL), -1), .01), (np.where((T.v[:, 0] < -.05) & kol_, np.minimum(tR - 1.60, 2.07 - tR), -1), .01), (np.where((T.kolW < .1) & bas_ & (np.abs(T.v[:, 0]) < .115 * o), np.minimum(T.v[:, 1] - (ny - .055 * o), (ny + .090 * o) - T.v[:, 1]), -1), 1), (np.where(T.kolW < .1, np.minimum(T.v[:, 1] - YB(.130), pa + .060 * o - T.v[:, 1]), -1), .3)):
    q, fq, Wq, nq = K.kes(T.v, T.f, s_, T.W, T.n); q, fq, Wq, nq = K.en_buyuk(q, fq, Wq, nq, en_az=az); tek("ten", q + nrm(nq) * .0006, fq, np.tile(TEN, (len(q), 1)), Wq)


def say_yaz(ad):
    ag = {}
    for p in T.parca:
        if not np.isfinite(p["v"]).all(): print("SONLU DEĞİL", p["ad"], int((~np.isfinite(p["v"])).any(1).sum()))
        ag[p["ad"]] = ag.get(p["ad"], 0) + len(p["f"])
    print(ad, "üçgen", sum(ag.values()), sorted(ag.items(), key=lambda q: -q[1])[:24]); T.sade(HED)
    os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); T.yaz(ad + "_" + g, "ozgun"); print("YAZILDI", ad, g)
say_yaz("ss_yeni_nesil2")
print("BITTI ss_yeni_nesil2", g)
