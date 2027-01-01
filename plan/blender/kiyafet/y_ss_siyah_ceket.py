"""ss_siyah_ceket: Kuro Uwagi — EN BAŞTAN (2026-12-28). Kaynak: Naruto The Last kıyafeti (_tmp/ref/yaka/naruto_last_*, nl_*: ön, arka, yan, yakın yaka).
  - CEKET: koyu lacivert-siyah, düz kesim, kalçanın ortasına iner. Kısa dik Çin yakası (önde açık, köşeleri yuvarlak, iki yanında düğme);
    önde yakanın sağ ucundan eteğe TURUNCU biyeli kapama + fermuar çekeceği; açık gri dönük kol ağzı + düğme; sol kolda KIRMIZI bant + koyu girdap;
    sırtın üstünde kırmızı girdap; belin arkasında düğmeli kemer parçası; yan / omuz dikişleri, etekte üst dikiş
  - PANTOLON: turuncu, düz paça (bol değil), baldırın ortasında katlı duble paça; sağ uylukta sargı + kayış + kılıf; sol arka kalçada kahverengi kese + uzun kılıf
  - BOT: siyah uzun ninja botu: ayak_bak / ayak_tur "uzun_shinobi" (açık burunlu ninja sandaleti, konç baldıra çıkar, ağzı paçanın içinde)
  - SAĞ EL: parmaklarla birlikte bileğe kadar sargılı (elin kendi ölçüsünden)
python y_ss_siyah_ceket.py <m|f>  → _tmp/kiyafet_bl/ozgun/ss_siyah_ceket_<g>.bin, sonra bitir.sh ss_siyah_ceket mf"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, cv2, kit as K, yeni as Y, takim as TK
from kit import ss, nrm
from atolye import At
from scipy.ndimage import gaussian_filter1d as g1, map_coordinates
from scipy.spatial import cKDTree
g = sys.argv[1] if len(sys.argv) > 1 else "m"; T = Y.Terzi("ss_siyah_ceket", g); o = T.o; j = T.j; AD = T.P.ad; bi = AD.index
UP, ON = np.array([0, 1.0, 0]), np.array([0, 0, 1.0])
KURO = np.array([.118, .122, .150]); GRI = np.array([.600, .640, .730]); TUR = np.array([.960, .500, .130]); PANT = np.array([.900, .450, .150])
KIR = np.array([.800, .190, .130]); KIRK = np.array([.400, .060, .050]); SAR = np.array([.910, .900, .860]); KLF = np.array([.150, .150, .180])
KESE = np.array([.450, .350, .220]); BOT = np.array([.110, .110, .125]); MT = np.array([.620, .630, .660]); DUG = np.array([.300, .310, .360]); TEN = np.array([.9, .72, .58])
boya = lambda v, f, c, cu=.9, le=.03, ol=.16, yum=8, e0=.0016: TK.boya(v, f, c, cukur=cu, leke=le, olcek=ol, yum=yum, e0=e0)[:, :3]
kalca = j["Hips"][1]; uc = j["UpperChest"][1]; ny = j["Neck"][1]; zn = j["Neck"][2]; diz = j["LeftLowerLeg"][1]; ay = j["LeftFoot"][1]; gy = j["Chest"][1]
cz = (j["Hips"][2] + zn) / 2; agz = ay + .046 * o                                                     # agz: ninja sandaletinin ağzı (ayak_bak takar)
et = kalca - .100 * o                                                                                  # ceket eteği: kalçanın ortası, uyluk sargısının hemen üstü
bel = kalca + .048 * o
pa = ay + .56 * (diz - ay); PH = .044 * o                                                              # duble paça: baldırın ortası, 4.4 cm katlı
BIL, KF0 = 1.90, 1.72                                                                                  # kol ağzı (kol ekseni: 1 dirsek, 2 bilek) ve gri dönük kol ağzının üstü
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
def dugme(Yz, kv, kW, c, r=.0042, h=.0026, renk=DUG, ad="toka"):
    """dört delikli düğme, yüzeyin üstüne"""
    q, fi, w, _ = Yz.yakin(np.atleast_2d(c)); n = nrm(Yz.al(Yz.n, fi, w))[0]; Wq = kopya(q, kv, kW); vv, ff = disk(q[0] + n * .0004, n, r * o, h * o); tek(ad, vv, ff, boya(vv, ff, renk, .5, .01, yum=2), np.repeat(Wq, len(vv), 0))
    X = nrm(np.cross(UP if abs(n[1]) < .9 else ON, n)[None])[0]; Yv = np.cross(n, X)
    for k in range(4):
        a = k * np.pi / 2 + .78; p = q[0] + n * (h * o * .86) + (np.cos(a) * X + np.sin(a) * Yv) * r * o * .34; vv, ff = disk(p, n, r * o * .13, .0004, 8); tek(ad, vv, ff, renk * .45, np.repeat(Wq, len(vv), 0))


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


# ================================================================ 1) TURUNCU PANTOLON: düz paça, bedenden 8-11 mm (bol değil), baldırın ortasında biter
kb = T.govde_boru(j["LeftUpperLeg"][1] - .01, bel + .02, lambda y, A: .0085 * o, sark=.06)
def pay_p(y): return (.0078 + .0014 * ss(bel - .06, bel - .20, y) + .0010 * ss(diz + .10, diz - .02, y) + .0012 * ss(diz - .02, pa + .06 * o, y)) * o
def alan_p(p): d, fi, w = T.Y.isaretli(p, 8); return Y.smin(d - pay_p(p[:, 1]), T.boru_uzak(p, kb), .008)
v, f = K.sdf_ag(alan_p, [-.30, pa - .03, -.22], [.30, bel + .03, .22], h=.0070, yum=1.3, duz=5); v, f = K.kes(v, f, bel - v[:, 1]); v, f = K.kes(v, f, v[:, 1] - (pa + .010 * o)); v, f = K.en_buyuk(v, f); v = K.kenar_duz(v, f)
n = K.normaller(v, f); x, y, z = v.T; ba = np.where(x > 0, 1, -1); YJ = [ay, diz, j["LeftUpperLeg"][1]]
lx = x - ba * np.interp(y, YJ, [abs(j["LeftFoot"][0]), abs(j["LeftLowerLeg"][0]), abs(j["LeftUpperLeg"][0])]); lz = z - np.interp(y, YJ, [j["LeftFoot"][2], j["LeftLowerLeg"][2], j["LeftUpperLeg"][2]]); an = np.arctan2(lx * ba, lz)   # 0 ön, + dış yan
h = .0020 * np.exp(-((y - pa - .062 * o) / (.040 * o)) ** 2) * np.sin((y - pa) / o * 140 + 1.3 * np.sin(an * 2 + ba) + .6 * np.sin(an * 3 + .4))   # duble paçanın üstünde yığılma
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

# ---- duble paça: pantolonun 4.5 mm dışında katlı bant, iki kenarı yuvarlak kıvrım, içi astar
def alan_c(p): return alan_p(p) - .0052 * o
v, f = K.sdf_ag(alan_c, [-.30, pa - .015, -.22], [.30, pa + PH + .015, .22], h=.0040, yum=1.4, duz=5); v, f = K.kes(v, f, v[:, 1] - pa); v, f = K.kes(v, f, pa + PH - v[:, 1])
n = K.normaller(v, f); u = (v[:, 1] - pa) / PH; an = np.arctan2(v[:, 0] - np.sign(v[:, 0]) * abs(j["LeftLowerLeg"][0]), v[:, 2])
v = v + n * ((.0010 * np.sin(np.pi * u) + .0006 * np.sin(an * 5 + np.sign(v[:, 0]) * 1.3) * np.sin(np.pi * u)) * o)[:, None]
cW = kopya(v, pv, pW); V2, F2, src, ast = K.kenarla(v, f, .0030, .006, adim=6); tek("pant", V2, F2, np.where((ast > .6)[:, None], PANT * .72, boya(v, f, PANT * .97, .7, .02, yum=4)[src]), cW[src])
Ypc = K.Yuzey(v, f)
for sd, y_ in Y.YON.items():                                                                           # katın üstünde ince dikiş
    m_ = v[:, 0] * y_ > 0; c0 = v[m_].mean(0); A = np.linspace(0, 2 * np.pi, 90, endpoint=False); O = np.c_[np.full(90, c0[0]), np.full(90, pa + PH - .008 * o), np.full(90, c0[2])]; dr = np.c_[np.sin(A), np.zeros(90), np.cos(A)]
    t_ = Ypc.isin(O, dr, .2)[0]; ok = np.isfinite(t_)
    if ok.sum() > 60: vv, ff = At.dikis(v, f, O[ok] + dr[ok] * t_[ok][:, None], True, .0050, .0036, .0008, .0004); tek("dikis", vv, ff, PANT * .60, kopya(vv, pv, pW))
HED["dikis"] = 6000


# ================================================================ 3) CEKET: düz kesim, kalçanın ortasına iner; kollar bileğe kadar, hafif bol
B = T.govde_boru(et - .04, ny - .02 * o, lambda y, A: (.014 + .004 * ss(ny - .10 * o, uc, y) + .020 * ss(gy, et, y) * (.80 + .20 * np.cos(A) ** 2)) * o, sark=.05)
def kol_eks(p, sd):
    a, b, c = j[sd + "UpperArm"], j[sd + "LowerArm"], j[sd + "Hand"]; O = []
    for u, w in ((a, b), (b, c)): d = w - u; t = ((p - u) @ d) / (d @ d); O.append((t, p - u - np.clip(t, 0, 1)[:, None] * d))
    m = np.linalg.norm(O[0][1], axis=1) <= np.linalg.norm(O[1][1], axis=1)
    return np.where(m, np.minimum(O[0][0], 1), 1 + np.maximum(O[1][0], 0)), np.where(m[:, None], O[0][1], O[1][1])
def kol_r(t, r):
    da = np.linalg.norm(r, axis=1); alt = np.clip(-r[:, 1] / np.maximum(da, 1e-6), 0, 1)
    return (.040 + .003 * ss(.20, 1.10, t) + .002 * ss(1.20, 1.70, t) * alt ** 2) * o
def terimler(p):
    d, fi, w = T.Y.isaretli(p, 8); kw = T.Y.al(T.kolW, fi, w); kab = d - (.013 - .002 * ss(.6, .9, kw)) * o
    kab = np.where((kw > .5) & (kol_tmax(p) > BIL + .03), np.maximum(kab, .02), kab)                 # elin ötesi boş
    govde = Y.smin(kab, T.boru_uzak(p, B), .014); kol = np.full(len(p), 9.0)
    for sd, y_ in Y.YON.items():
        t, r = kol_eks(p, sd); da = np.linalg.norm(r, axis=1); k_ = np.where((p[:, 0] * y_ > .04) & (t > .05), da - kol_r(t, r), 9.0); k_ = np.where(t > BIL + .05, np.maximum(k_, .02), k_); kol = np.minimum(kol, k_)
    return govde, kol
def alan(p): gv, kl = terimler(p); return Y.smin(gv, kl, .022)
v, f = K.sdf_ag(alan, [-.80, et - .06, -.40], [.80, ny + .06 * o, .40], h=.0075, yum=1.5, duz=6)
yk = ny - .004 * o; v, f = K.kes(v, f, (yk - v[:, 1]) - .35 * (v[:, 2] - zn))                         # boyun ağzı (Çin yakası buradan çıkar)
v, f = K.kes(v, f, v[:, 1] - et + .006 * o * np.maximum(-np.cos(np.arctan2(v[:, 0], v[:, 2] - cz)), 0) ** 1.5)   # etek: düz, arkada az uzun
for sd, y_ in Y.YON.items():
    t, d = T.kol_t(v, sd); v, f = K.kes(v, f, np.where((v[:, 0] * y_ > .1) & (d < .30), (BIL - t) * .2, .05))
v, f = K.en_buyuk(v, f); v = K.kenar_duz(v, f, sig=.008)
n = K.normaller(v, f); x, y, z = v.T; an = np.arctan2(x, z - cz); kolda = ss(.30, .70, kolW_al(v))
kt_ = kol_tmax(v); ka = np.arctan2(z, np.abs(x) - .3)
govde_k = .0018 * o * ss(kalca + .06 * o, et, y) * np.sin(an * 9 + 1.2 * np.sin(an * 3)) * ss(1.2, 2.2, np.abs(an))                                 # arka eteğe doğru dikey yumuşak kat
govde_k += .0012 * o * np.exp(-((y - kalca - .090 * o) / (.040 * o)) ** 2) * ss(.9, 1.4, np.abs(an)) * (1 - ss(2.2, 2.7, np.abs(an))) * np.sin(y / o * 140 + an)   # bel yanında yatay kırışık
kol_k = .0026 * o * ss(1.35, 1.62, kt_) * (1 - ss(1.66, 1.72, kt_)) * np.sin(kt_ * 38 + 1.6 * np.sin(ka * 2 + .5))                                  # kol ağzının üstünde yığılma
kol_k += .0020 * o * np.exp(-((kt_ - 1.0) / .12) ** 2) * np.sin(ka * 7 + 1.1) + .0012 * o * np.exp(-((kt_ - .25) / .12) ** 2) * np.sin(ka * 4 + kt_ * 9)
v = K.duzle(v + n * (govde_k * (1 - kolda) + kol_k * kolda)[:, None], f, 2)
W0 = K.agirlik(v, f, T.Y, T.W, 30); y = v[:, 1]
tt = np.clip((kalca - y) / max(.05, kalca - et), 0, 1); wl = np.minimum(tt * 1.6, 1) * (.62 + .35 * ss(.045, .115, np.abs(v[:, 0]))); sg = ss(-.075, .075, v[:, 0]); Hh = np.zeros_like(W0); Hh[:, bi("Hips")] = 1 - wl; Hh[:, bi("LeftUpperLeg")] = wl * sg; Hh[:, bi("RightUpperLeg")] = wl * (1 - sg)
km = (ss(kalca - .04 * o, kalca - .10 * o, y) * (1 - kolda))[:, None]; W0 = W0 * (1 - km) + Hh * km
for sd, y_ in Y.YON.items():
    t, d = T.kol_t(v, sd); b_ = kolda * ss(.12, .36, t) * (v[:, 0] * y_ > .04); m = b_ > 1e-3                  # kol bandının bölgesi (t .38-.62) tamamen kola bağlı
    if not m.any(): continue
    Hk = np.zeros((m.sum(), W0.shape[1])); wq = ss(.80, 1.20, t[m]); Hk[:, bi(sd + "UpperArm")] = 1 - wq; Hk[:, bi(sd + "LowerArm")] = wq; W0[m] = W0[m] * (1 - b_[m, None]) + Hk * b_[m, None]
kv, kW, kf = v.copy(), W0, f; Yc = K.Yuzey(v, f)
V2, F2, src, ast = K.kenarla(v, f, .0046, .045); c = boya(v, f, KURO, .30, .012, yum=14)[src]; c = np.where((ast > .6)[:, None], KURO * .80, c); tek("ceket", V2, F2, c, W0[src]); HED["ceket"] = 9000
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
    yy = np.linspace(et + .030 * o, kolt, 150); O = np.c_[np.zeros(len(yy)), yy, np.full(len(yy), cz)]; dr = np.tile([s_ * 1.0, 0, 0], (len(yy), 1)); t_ = Yc.isin(O, dr, .6)[0]; ok = np.isfinite(t_)
    if ok.sum() > 20: P = Y.yumusat(O[ok] + dr[ok] * t_[ok][:, None], 2.5); vv, ff = firca(Yc, P, uc_ince(P, .0010 * o), .0005); tek("dikis", vv, ff, KURO * .55, kopya(vv, kv, kW))
    xx = s_ * np.linspace(.070 * o, abs(j["LeftUpperArm"][0]) + .030 * o, 60); O = np.c_[xx, np.full(60, ny + .3), np.full(60, j["UpperChest"][2] - .012 * o)]; t_ = Yc.isin(O, np.tile(-UP, (60, 1)), .6)[0]; ok = np.isfinite(t_)
    if ok.sum() > 20: P = Y.yumusat(O[ok] - UP * t_[ok][:, None], 2.0); vv, ff = firca(Yc, P, uc_ince(P, .0010 * o), .0005); tek("dikis", vv, ff, KURO * .55, kopya(vv, kv, kW))
L_et = min(K.donguler(kf), key=lambda l: kv[l][:, 1].mean()); P = kv[L_et] + UP * .016 * o; q, fi, w, _ = Yc.yakin(P)
vv, ff = At.dikis(kv, kf, q, True, .0060, .0040, .0009, .0005); tek("dikis", vv, ff, KURO * 1.9, kopya(vv, kv, kW))


# ================================================================ 4) GRİ DÖNÜK KOL AĞZI (kolun 3 mm dışı, iki kenarı kıvrık) + dış yanda düğme
for sd, y_ in Y.YON.items():
    t, _ = T.kol_t(kv, sd); m = (kv[:, 0] * y_ > .15) & (t > KF0 - .08); lo, hi = kv[m].min(0) - .03, kv[m].max(0) + .03
    v, f = K.sdf_ag(lambda p: alan(p) - .0048 * o, lo, hi, h=.0040, yum=1.4, duz=5); t, _ = T.kol_t(v, sd); v, f = K.kes(v, f, np.where(v[:, 0] * y_ > .15, np.minimum(t - KF0, BIL + .012 - t), -1.0)); v, f = K.en_buyuk(v, f)
    cw = kopya(v, kv, kW); V2, F2, src, ast = K.kenarla(v, f, .0026, .006, adim=6); tek("kolevi", V2, F2, np.where((ast > .6)[:, None], GRI * .78, boya(v, f, GRI, .6, .02, yum=4)[src]), cw[src])
    Yq = K.Yuzey(v, f); b_, c_ = j[sd + "LowerArm"], j[sd + "Hand"]; e = nrm((c_ - b_)[None])[0]
    for tq in (KF0 + .030, BIL - .018):                                                                # kenarlara yakın ince dikiş
        mer = b_ + (c_ - b_) * (tq - 1); a0 = nrm(np.cross(e, ON)[None])[0]; b0 = np.cross(e, a0); A = np.linspace(0, 2 * np.pi, 80, endpoint=False); dr = np.cos(A)[:, None] * a0 + np.sin(A)[:, None] * b0
        t_ = Yq.isin(np.tile(mer, (80, 1)), dr, .15)[0]; ok = np.isfinite(t_)
        if ok.sum() > 50: vv, ff = At.dikis(v, f, mer + dr[ok] * t_[ok][:, None], True, .0046, .0034, .0008, .0004); tek("dikis", vv, ff, GRI * .58, kopya(vv, kv, kW))
    mer = b_ + (c_ - b_) * (KF0 + .085 - 1); dq0 = np.array([y_ * 1.0, .15, -.35]); dq = nrm((dq0 - e * (dq0 @ e))[None]); t_ = Yq.isin(mer[None], dq, .15)[0]
    if np.isfinite(t_[0]): dugme(Yq, v, cw, mer + dq[0] * t_[0], .0040, .0024)
HED["kolevi"] = 2400; HED["toka"] = 4000


# ================================================================ 5) SOL KOLDA KIRMIZI BANT + koyu girdap (kolun 2.8 mm dışı)
GIR = girdap_sdf()
t, _ = T.kol_t(kv, "Left"); m = (kv[:, 0] > .10) & (t > .25) & (t < .80); lo, hi = kv[m].min(0) - .03, kv[m].max(0) + .03; TB0, TB1 = .38, .62
v, f = K.sdf_ag(lambda p: alan(p) - .0046 * o, lo, hi, h=.0038, yum=1.4, duz=5); t, d = T.kol_t(v, "Left"); v, f = K.kes(v, f, np.where((v[:, 0] > .10) & (kolW_al(v) > .5), np.minimum(t - TB0, TB1 - t), -1.0)); v, f = K.en_buyuk(v, f)
bw = np.zeros((len(v), kW.shape[1])); bw[:, bi("LeftUpperArm")] = 1                                          # sıkı bant: yalnız üst kol kemiğiyle döner (göğüs payı koltuk altında yırtıyordu)
V2, F2, src, ast = K.kenarla(v, f, .0024, .004, adim=5); tek("bant", V2, F2, np.where((ast > .6)[:, None], KIR * .70, boya(v, f, KIR, .6, .02, yum=4)[src]), bw[src]); HED["bant"] = 3000
a_, b_ = j["LeftUpperArm"], j["LeftLowerArm"]; e = nrm((b_ - a_)[None])[0]; mer = a_ + (b_ - a_) * ((TB0 + TB1) / 2); dq0 = np.array([.85, .10, .52]); dq = nrm((dq0 - e * (dq0 @ e))[None])
Yq = K.Yuzey(v, f); t_, fi, w = Yq.isin(mer[None], dq, .15); c0 = mer + dq[0] * t_[0]; nq = nrm(Yq.al(K.normaller(v, f), fi, w))[0]
arma_bas(v, f, bw, GIR, c0, nq, -e, .028, KIRK, "kanji", pay=.0009, nbol=3)


# ================================================================ 6) SIRTTA KIRMIZI GİRDAP (ceketin kendi yüzeyinden kesilir)
p = np.array([0, uc - .040 * o, -.6]); t_, fi, w = Yc.isin(p[None], ON[None], 1.2); c0 = p + ON * t_[0]; nq = nrm(Yc.al(K.normaller(kv, kf), fi, w))[0]
arma_bas(kv, kf, kW, GIR, c0, nq, UP, .060, KIR, "kanji", pay=.0010, nbol=3)


# ================================================================ 7) ÇİN YAKASI: boyun ağzından dik, önde açık + yuvarlak köşe, arkada biraz yüksek; iki yanda düğme
Ln = [l for l in K.donguler(kf) if kv[l][:, 1].mean() > uc]; ln = max(Ln, key=lambda l: kv[l][:, 1].mean()); P0 = kv[ln]
bcn = P0[:, 2].mean(); ang = np.arctan2(P0[:, 0], P0[:, 2] - bcn); o_ = np.argsort(ang); P0, ang = P0[o_], ang[o_]
af = np.linspace(-np.pi, np.pi, 240, endpoint=False); BF = g1(np.stack([np.interp(af, ang, P0[:, k], period=2 * np.pi) for k in range(3)], 1), 2.0, axis=0, mode="wrap")
G0, GR = .105, .21; NA_Y = 200; s_ = .5 - .5 * np.cos(np.pi * np.linspace(0, 1, NA_Y)); th = G0 + s_ * (2 * np.pi - 2 * G0); aa = np.where(th > np.pi, th - 2 * np.pi, th)   # +G0 (sol ön) → arka → −G0 (sağ ön)
B0 = np.stack([np.interp(aa, af, BF[:, k], period=2 * np.pi) for k in range(3)], 1) - UP * .007 * o
rad = nrm(np.c_[B0[:, 0], np.zeros(NA_Y), B0[:, 2] - bcn]); ab = np.abs(aa); kose = np.clip((ab - G0) / GR, 0, 1); kh = np.sqrt(np.clip(1 - (1 - kose) ** 2, 0, 1))
HY = (.031 + .007 * ss(.4, 2.6, ab)) * o * np.maximum(kh, .10); FL = .0015 * o; KY = .0042 * o; NT = 16; tq = np.linspace(0, 1, NT)
ofs = FL * tq[None] ** 1.5 + .0022 * o * ss(.80, 1.0, tq)[None] ** 2 + np.zeros((NA_Y, 1)); hgt = HY[:, None] * tq[None] - .0030 * o * ss(.85, 1.0, tq)[None] ** 2 * kh[:, None]
prof = np.concatenate([np.stack([ofs + KY / 2, hgt], 2), np.stack([ofs - KY / 2, hgt], 2)[:, ::-1]], 1)
yv, yf, _ = Y.supur(B0, rad, np.tile(UP, (NA_Y, 1)), prof, False); m_ = prof.shape[1]; pi_ = np.arange(len(yv)) % m_; ic_y = pi_ >= NT; thh = np.r_[tq, tq[::-1]][pi_]
Wb = kopya(np.repeat(B0, m_, 0), kv, kW); Wn = np.zeros_like(Wb); Wn[:, bi("Neck")] = .45; Wn[:, bi("UpperChest")] = .55; Wy = Wb * (1 - .65 * thh[:, None]) + Wn * .65 * thh[:, None]; Wy = Wy / Wy.sum(1, keepdims=True)
tek("yaka", yv, yf, np.where(ic_y[:, None], KURO * (.78 + .06 * thh[:, None]), boya(yv, yf, KURO, .7, .015, yum=4)), Wy); HED["yaka"] = 3200
Yk = K.Yuzey(yv, yf); G_ = yv.reshape(NA_Y, m_, 3)
i_s = [i for i in range(NA_Y) if kose[i] < 1 and aa[i] < 0]                                             # sağ uç köşesi (dış yüz, üst sıra)
Pk = np.concatenate([G_[NA_Y - 1, :NT - 1], G_[sorted(i_s, reverse=True), NT - 1]]) if len(i_s) else G_[NA_Y - 1, :NT]
vv, ff, _ = Y.serit(Yk, Pk, .0034 * o, .0024, yuk=.0010, yum=1.0, adim=.002); tek("biye", vv, ff, boya(vv, ff, TUR, .4, .01, yum=2), kopya(vv, yv, Wy)); HED["biye"] = 3000
for sg_ in (1, -1):                                                                                     # yakanın iki ön yanında düğme
    i0 = int(np.argmin(np.abs(aa - sg_ * (G0 + GR + .16)))); dugme(Yk, yv, Wy, G_[i0, NT // 2], .0036, .0022)


# ================================================================ 8) ÖN KAPAMA: yakanın sağ ucunun hizasında eteğe turuncu biye + yanında üst dikiş + fermuar çekeceği
xc = float(B0[-1, 0]); yy = np.linspace(et + .002 * o, ny + .01 * o, 220); O = np.c_[np.full(len(yy), xc), yy, np.full(len(yy), .6)]; t_, fi, w = Yc.isin(O, np.tile(-ON, (len(yy), 1)), .9); ok = np.isfinite(t_)
q = O - ON * np.where(ok, t_, 0)[:, None]; ok &= q[:, 2] > cz; Pz = Y.yumusat(q[ok], 2.0)
vv, ff, _ = Y.serit(Yc, Pz, .0036 * o, .0026, yuk=.0010, yum=2.0, adim=.003); tek("biye", vv, ff, boya(vv, ff, TUR, .4, .01, yum=2), kopya(vv, kv, kW))
vv, ff = At.dikis(kv, kf, Pz + np.array([-.0095 * o, 0, 0]), False, .0056, .0040, .0009, .0005); tek("dikis", vv, ff, KURO * 1.9, kopya(vv, kv, kW))
qz, fz, wz, _ = Yc.yakin(Pz[-12:-11]); nz = nrm(Yc.al(Yc.n, fz, wz))[0]; Xz = nrm(np.cross(UP, nz)[None])[0]; Wz = kopya(qz, kv, kW)
vv, ff = Y.kutu(qz[0] + nz * .0032 - UP * .006 * o + Xz * .0045 * o, Xz, UP, nz, .0030 * o, .0080 * o, .0012, .0008); tek("toka", vv, ff, MT * .85, np.repeat(Wz, len(vv), 0))
vv, ff = Y.kutu(qz[0] + nz * .0022 + Xz * .0045 * o, Xz, UP, nz, .0040 * o, .0030 * o, .0018, .0008); tek("toka", vv, ff, MT * .70, np.repeat(Wz, len(vv), 0))


# ================================================================ 9) BELİN ARKASINDA DÜĞMELİ KEMER PARÇASI
yt = kalca + .034 * o; xx = np.linspace(-.075 * o, .075 * o, 80); O = np.c_[xx, np.full(80, yt), np.full(80, -.6)]; t_ = Yc.isin(O, np.tile(ON, (80, 1)), 1.2)[0]; ok = np.isfinite(t_)
Pt = Y.yumusat(O[ok] + ON * t_[ok][:, None], 2.0); tv_, tf_, _ = Y.serit(Yc, Pt, .026 * o, .0030, yuk=.0006, yum=2.0, adim=.003); tek("kemer", tv_, tf_, boya(tv_, tf_, KURO * 1.05, .6, .015, yum=3), kopya(tv_, kv, kW)); HED["kemer"] = 1600
for dy in (.0095, -.0095): vv, ff = At.dikis(kv, kf, Pt + UP * dy * o, False, .0050, .0036, .0008, .0004); tek("dikis", vv, ff, KURO * 1.9, kopya(vv, kv, kW))
dugme(K.Yuzey(tv_, tf_), kv, kW, Pt[len(Pt) // 2] - ON * .004, .0050, .0026)


# ================================================================ 10) SAĞ UYLUKTA SARGI + kayış + kılıf (ceketin hemen altında)
a, b = j["RightUpperLeg"], j["RightLowerLeg"]; e = nrm((b - a)[None])[0]; ys1 = et - .018 * o; NS = 4
for i in range(NS):
    yy_ = ys1 - (i + .5) * .0175 * o; mer = a + (b - a) * ((a[1] - yy_) / (a[1] - b[1]))
    vv, ff, _, _, _ = Y.halka(T, Yp, mer, e, .0215 * o, .0024, yuk=.0018 + .0004 * i, na=72, egim=((.10, -.08)[i % 2], .04), ic=.002); tek("bant", vv, ff, boya(vv, ff, SAR * (1 - .05 * (i % 3)), .5, .02, yum=2), kopya(vv, pv, pW))
yk_ = ys1 - .040 * o; mer = a + (b - a) * ((a[1] - yk_) / (a[1] - b[1]))
vv, ff, _, _, _ = Y.halka(T, Yp, mer, e, .0120 * o, .0030, yuk=.0050, na=72, ic=.002); tek("bant", vv, ff, boya(vv, ff, KLF, .5, .02, yum=2), kopya(vv, pv, pW))
dq = nrm(np.array([[-.62, 0, .78]]))[0]; q, nq = At.at(Yp, (mer + dq * .02)[None], dq, .25); Zt = nrm((nq[0] * [1, 0, 1])[None])[0]; Yt_ = nrm((-e - Zt * (-e @ Zt))[None])[0]; Xt = np.cross(Yt_, Zt)
Wes = kopya(q[:1], pv, pW); q0 = q[0] + Zt * .0090
vv, ff = Y.kutu(q0 + Zt * .011 * o - Yt_ * .010 * o, Xt, Yt_, Zt, .022 * o, .036 * o, .010 * o, .005); tek("esya", vv, ff, boya(vv, ff, KLF * 1.25, .6, .02, yum=3), np.repeat(Wes, len(vv), 0))
vv, ff = Y.kutu(q0 + Zt * .0215 * o + Yt_ * .016 * o, Xt, Yt_, Zt, .0235 * o, .016 * o, .0030, .0020); tek("esya", vv, ff, boya(vv, ff, KLF, .6, .02, yum=3), np.repeat(Wes, len(vv), 0))
vv, ff = disk(q0 + Zt * (.0245 * o) + Yt_ * .010 * o, Zt, .0042 * o, .0020 * o); tek("esya", vv, ff, MT * .80, np.repeat(Wes, len(vv), 0)); HED["esya"] = 1200


# ================================================================ 11) SOL ARKA KALÇADA KAHVERENGİ KESE (yuvarlak kapaklı) + uzun kılıf, ceketin eteğinin altında
for xk, bx, by, bz, yuv in ((.058, .027, .022, .012, .009), (.128, .015, .036, .010, .005)):
    p = np.array([xk * o, et - .024 * o - by * o, -.30]); q, nq = At.at(Yp, p[None], -ON, .12); Zt = nrm((nq[0] * [1, 0, 1])[None])[0]; Xt = nrm(np.cross(UP, Zt)[None])[0]; Wk = kopya(q[:1], pv, pW)
    q0 = q[0] + Zt * .0020; R_ = lambda vv: np.repeat(Wk, len(vv), 0)
    vv, ff = Y.kutu(q0 + Zt * bz * o, Xt, UP, Zt, bx * o, by * o, bz * o, yuv * o); tek("kese", vv, ff, boya(vv, ff, KESE, .6, .03, yum=3), R_(vv))                        # gövde
    vv, ff = Y.kutu(q0 + Zt * (bz * o + .0012) + UP * by * .42 * o, Xt, UP, Zt, bx * o + .0016, by * .62 * o, bz * o + .0016, yuv * o * .9); tek("kese", vv, ff, boya(vv, ff, KESE * .82, .6, .03, yum=3), R_(vv))   # üstü saran kapak
    vv, ff = disk(q0 + Zt * (2 * bz * o + .0028) + UP * by * .02 * o, Zt, .0040 * o, .0020 * o); tek("kese", vv, ff, MT * .75, R_(vv))                                       # çıtçıt
    vv, ff = At.dikis(*Y.kutu(q0 + Zt * (bz * o + .0012) + UP * by * .42 * o, Xt, UP, Zt, bx * o + .0016, by * .62 * o, bz * o + .0016, yuv * o * .9)[:2], q0 + Zt * (2 * bz * o + .0030) + UP * by * (-.15) * o + np.outer(np.linspace(-.85, .85, 24), Xt) * bx * o, False, .0040, .0028, .0007, .0004); tek("kese", vv, ff, KESE * 1.35, R_(vv))   # kapak ucunda dikiş
HED["kese"] = 1600


# ================================================================ 12) SAĞ EL SARGISI: elin kendi yüzeyinden 1-2 mm dışarı, her parmakta kendi ekseninde üst üste binen turlar; bileğin üstü kol ağzının içinde
HB = [bi(a_) for a_ in AD if a_.startswith("Right") and (a_.endswith("Hand") or any(q_ in a_ for q_ in ("Thumb", "Index", "Middle", "Ring", "Little")))]
tr, _ = T.kol_t(T.v, "Right"); wh = T.W[:, HB].sum(1); hm = (T.v[:, 0] < -.15) & ((wh > .2) | ((tr > 1.76) & (T.kolW > .5))); lo, hi = T.v[hm].min(0) - .008, T.v[hm].max(0) + .008
print("el sargısı kutusu", lo.round(3), hi.round(3))
wr = j["RightHand"]; ax = nrm((j["RightMiddleProximal"] - wr)[None])[0]; lat = nrm(np.cross(ax, ON)[None])[0]; BD = .0092 * o
ZN = [(wr - ax * .070 * o, j["RightMiddleProximal"], True, 0.0)]                                            # (baş, son, el sırtı mı): bilek + el, sonra her parmak kendi zinciri
for pm in ("Thumb", "Index", "Middle", "Ring", "Little"):
    ad3 = ["RightThumbMetacarpal", "RightThumbProximal", "RightThumbDistal"] if pm == "Thumb" else ["Right%s%s" % (pm, q_) for q_ in ("Proximal", "Intermediate", "Distal")]
    P3 = [j[q_] for q_ in ad3]; P3.append(P3[-1] + (P3[-1] - P3[-2]) * .95)
    for k in range(3): ZN.append((P3[k], P3[k + 1], False, sum(np.linalg.norm(P3[q_ + 1] - P3[q_]) for q_ in range(k))))
def sargi_u(p):
    """bandaj turunun sırası: en yakın kemik parçası boyunca uzunluk / tur eni (el sırtında çapraz)"""
    best = np.full(len(p), 9.0); u = np.zeros(len(p))
    for i, (a0, a1, el, s0) in enumerate(ZN):
        d = a1 - a0; L = np.linalg.norm(d); t = np.clip(((p - a0) @ d) / (L * L), 0, 1); r = np.linalg.norm(p - a0 - t[:, None] * d, axis=1)
        uu = (s0 + t * L) / BD + (.45 * ((p - wr) @ lat) / BD if el else 0) + .37 * (i // 3); m = r < best; best[m] = r[m]; u[m] = uu[m]
    return u
def kat(u): s = u - np.floor(u); return s * ss(1.0, .90, s)                                           # turun içinde kalınlaşır, ucunda yuvarlak basamakla biter
# sargı elin KENDİ yüzeyinden: alan yöntemi parmak aralarını dolduruyordu (eldiven gibi topak); burada her parmak ayrı kalır
fm = T.f[hm[T.f].all(1)]; ix = np.unique(fm); re_ = -np.ones(len(T.v), int); re_[ix] = np.arange(len(ix)); v, f, Wsh = T.v[ix].copy(), re_[fm], T.W[ix].copy()
for _ in range(2): v, f, Wsh = K.bol(v, f, Wsh)
v = K.duzle(v, f, 6); tq, _ = T.kol_t(v, "Right"); v, f, Wsh = K.kes(v, f, tq - 1.80, Wsh); v, f, Wsh = K.en_buyuk(v, f, Wsh)
v = v + K.normaller(v, f) * (.0009 * o); v = K.duzle(v, f, 1)                                                        # alt kat: elin üstünde düz sargı
cb = SAR * .90 * boya(v, f, np.ones(3), .5, .02, yum=3); print("el sargısı alt kat renk", cb.min().round(3), cb.max().round(3)); cb = np.clip(cb, SAR * .80, 1)
tek("ksargi", v, f, cb, Wsh); Yq = K.Yuzey(v, f); sv, sW = v.copy(), Wsh
# üst kat: her parmak boğumunda ve avuçta üst üste binen gerçek şerit turları (uyluk sargısı gibi kenarı çizgi verir)
nh = 0
def tur(mer, e, en, i, na):
    global nh
    k_ = (np.abs((sv - mer) @ e) < .0016) & (np.linalg.norm(sv - mer, axis=1) < .045)
    if k_.sum() < 12: return
    q_ = sv[k_]; dd = np.linalg.norm(q_ - mer, axis=1); q_ = q_[dd < np.percentile(dd, 60) * 1.8]; mer = q_.mean(0)          # kesitin ortası (eklem yüzeye yakın)
    t0 = Yq.isin(np.tile(mer, (12, 1)), nrm(np.cross(e, np.c_[np.cos(np.arange(12) * .5236), np.sin(np.arange(12) * .5236), np.zeros(12)])), .05)[0]
    if np.isfinite(t0).sum() < 8: return                                                                   # merkez yüzeyin dışında: tur yok
    vv, ff, _, _, _ = Y.halka(T, Yq, mer, e, en, .0007, yuk=.0002 + .00012 * (i % 4), na=na, egim=((.16, -.12)[i % 2], .05 * ((i % 3) - 1)), yum=1.2, ic=.0012)
    tek("ksargi", vv, ff, boya(vv, ff, SAR * (1 - .035 * (i % 3)), .5, .02, yum=2), kopya(vv, sv, sW)); nh += 1
a0 = wr - ax * .050 * o; L0 = np.linalg.norm(j["RightMiddleProximal"] - a0); EN = .0085 * o
for i, t_ in enumerate(np.arange(.06, .92, .62 * EN / L0)): tur(a0 + (j["RightMiddleProximal"] - a0) * t_, ax, EN, i, 72)             # bilek + avuç
for zi in range(1, len(ZN)):
    p0, p1 = ZN[zi][0], ZN[zi][1]; d_ = p1 - p0; L_ = np.linalg.norm(d_); en = .0062 * o                                  # zi % 3 == 0: parmak ucu (son yarısı alt katta kalır)
    for i, t_ in enumerate(np.arange(.12, .72 if zi % 3 == 0 else .96, .66 * en / L_)): tur(p0 + d_ * t_, d_ / L_, en, i + zi, 40)
print("el sargısı tur", nh); HED["ksargi"] = 14000
print("el sargısı y %.3f..%.3f" % (v[:, 1].min(), v[:, 1].max()))


# ================================================================ 13) TEN: boyun (yakanın içi) + sol bilek (kol ağzından ele): oyun takımın altında gövdeyi gizler
tv, tf, tW = [], [], []
t, _ = T.kol_t(T.v, "Left")
for s_ in (np.where((T.v[:, 0] > .05) & (T.kolW > .3), np.minimum(t - 1.80, 1.99 - t), -1), np.where((T.kolW < .1) & (T.W[:, bi("Head")] < .5) & (np.abs(T.v[:, 0]) < .09 * o), np.minimum(T.v[:, 1] - (ny - .030 * o), (ny + .090 * o) - T.v[:, 1]), -1)):
    q, fq, Wq, nq = K.kes(T.v, T.f, s_, T.W, T.n); q, fq, Wq, nq = K.en_buyuk(q, fq, Wq, nq); tv.append(q + nrm(nq) * .0006); tf.append(fq + sum(len(x_) for x_ in tv[:-1])); tW.append(Wq)
tv, tf, tW = np.concatenate(tv), np.concatenate(tf), np.concatenate(tW); tek("ten", tv, tf, np.tile(TEN, (len(tv), 1)), tW)


def say_yaz(ad):
    ag = {}
    for p in T.parca:
        if not np.isfinite(p["v"]).all(): print("SONLU DEĞİL", p["ad"], int((~np.isfinite(p["v"])).any(1).sum()))
        ag[p["ad"]] = ag.get(p["ad"], 0) + len(p["f"])
    print(ad, "üçgen", sum(ag.values()), sorted(ag.items(), key=lambda q: -q[1])[:24]); T.sade(HED)
    os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); T.yaz(ad + "_" + g, "ozgun"); print("YAZILDI", ad, g)
say_yaz("ss_siyah_ceket")
print("BITTI ss_siyah_ceket", g)
