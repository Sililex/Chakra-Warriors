"""set_rengo: Shinobi Rengō Shōzoku — SIFIRDAN (2026-12-28; başka setin hiçbir parçası kullanılmaz). Kaynak: Dördüncü Büyük Ninja Savaşı'nın ortak yeleği
(refs/kiyafet/rengo/Shino_Aburame_-_Allied_Shinobi_Forces.png: koyu zeytin, dik kalın yaka, önde fermuar, göğüste iki yanda ikişer tomar cebi, etekte bant)
+ oyundaki tanım: koyu yelek, sağ omuzdan sol kalçaya çapraz kayış, sırtta 忍.
  - lacivert uzun kollu boğazlı iç üst, lacivert pantolon; baldırda sarmal krem sargı; sağ uylukta iki kayışlı kılıf; arka belde çanta
python y_rengo.py <m|f>  → _tmp/kiyafet_bl/ozgun/set_rengo_<g>.bin, sonra oz_bitir.py + ayak_bak.py"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, kit as K, yeni as Y, takim as TK
from kit import ss, nrm
from atolye import At
from scipy.spatial import ConvexHull
from scipy.ndimage import gaussian_filter as gf, gaussian_filter1d as g1
from kanon_k import yazi_sdf

g = sys.argv[1] if len(sys.argv) > 1 else "m"; T = Y.Terzi("rengo", g); o = T.o; j = T.j; AD = T.P.ad; bi = AD.index
UP, ON, SAG = np.array([0, 1.0, 0]), np.array([0, 0, 1.0]), np.array([1.0, 0, 0])
YELEK = np.array([.265, .285, .205]); IC = np.array([.120, .130, .200]); PANT = np.array([.150, .165, .250]); SARGI = np.array([.860, .835, .760])
KAYIS = np.array([.225, .185, .140]); YAZI = np.array([.880, .860, .780]); GRI = np.array([.500, .510, .520]); METAL = np.array([.640, .650, .670]); CANTA = np.array([.330, .300, .230])
boya = lambda v, f, c, cu=.8, le=.025, yum=8: TK.boya(v, f, c, cukur=cu, leke=le, olcek=.16, yum=yum, e0=.0016)[:, :3]
kalca = j["Hips"][1]; gog = j["Chest"][1]; ustg = j["UpperChest"][1]; ny = j["Neck"][1]; zn = j["Neck"][2]; zh = j["Hips"][2]
diz = j["LeftLowerLeg"][1]; ay = j["LeftFoot"][1]; cat = j["LeftUpperLeg"][1] - .050 * o; bel = kalca + .035 * o; HED = {}


def ekle(ad, v, f, c, W=None): T.ekle(ad, v, f, c, W)
def w_al(q, kv, kW): return Y.agirlik_kop(T, q, kv, kW)
def izgara(nr, nc, kapali):                                                                                    # satır × sütun dörtgenleri → üçgen
    r, c = np.meshgrid(np.arange(nr - 1), np.arange(nc if kapali else nc - 1), indexing="ij"); a = (r * nc + c).ravel(); b = (r * nc + (c + 1) % nc).ravel()
    return np.r_[np.c_[a, b, b + nc], np.c_[a, b + nc, a + nc]]
def dogru_yon(V, F, M):
    return F if np.einsum("ij,ij->i", K.normaller(V, F), V - M).mean() > 0 else F[:, ::-1]


# ================================================================ 1) PANTOLON: her bacak kemik boyunca yarıçapı ölçülmüş kapsül zinciri + kalçada bedenden kabuk (işaretli uzaklık birleşimi)
paca = ay + .125 * o; KAP = []
for sd, y_ in Y.YON.items():
    a, b, c = j[sd + "UpperLeg"], j[sd + "LowerLeg"], j[sd + "Foot"]; a = a + (b - a) * ((cat - a[1]) / (b[1] - a[1])); l = np.linspace(0, 1, 12)        # kapsül kasıktan başlar
    S = np.r_[a + (b - a) * l[:, None], b + (c - b) * l[1:, None]]; E = nrm(np.gradient(S, axis=0)); Qs = T.v[(T.kolW < .05) & (T.v[:, 0] * y_ > .004) & (T.v[:, 1] < cat + .06 * o)]
    r = np.zeros(len(S))
    for i in range(len(S)):
        if S[i, 1] > cat: r[i] = np.nan; continue                                                          # kasık üstü kalça kabuğunun işi: bacak yarıçapı kasıktan yukarı taşınır
        d = Qs - S[i]; t = d @ E[i]; m = np.abs(t) < .010
        r[i] = np.percentile(np.linalg.norm(d[m] - t[m, None] * E[i], axis=1), 66) if m.sum() > 10 else np.nan
    ok = np.isfinite(r); r = np.interp(np.arange(len(S)), np.flatnonzero(ok), r[ok]); r = g1(r, 1.0, mode="nearest")
    r = r + np.interp(S[:, 1], [paca, ay + .16 * o, diz - .05 * o, diz + .10 * o, cat], [.009, .017, .024, .028, .026]) * o; KAP.append((S, r))
def alan_p(p):
    out = np.full(len(p), 9.0)
    for S, r in KAP:
        for i in range(len(S) - 1):
            e = S[i + 1] - S[i]; L2 = e @ e; t = np.clip(((p - S[i]) @ e) / L2, 0, 1); out = np.minimum(out, np.linalg.norm(p - S[i] - t[:, None] * e, axis=1) - (r[i] + t * (r[i + 1] - r[i])))
    d, _, _ = T.Y.isaretli(p, 8); kab = d - np.where(p[:, 1] > cat - .03 * o, .011, .0075) * o                   # beden kabuğu: kapsülün dışında kalan yer (kalça, uyluk arkası) asla dışarı taşmaz
    return np.maximum(np.maximum(Y.smin(out, kab, .010), p[:, 1] - bel), paca - p[:, 1])
v, f = K.sdf_ag(alan_p, [-.32, paca - .02, -.22], [.32, bel + .03, .22], h=.0085, yum=1.2, duz=4); v, f = K.en_buyuk(v, f)
n = K.normaller(v, f); x, y, z = v.T; an = np.arctan2(np.abs(x) - .09 * o, z - zh)
h = .0020 * ss(paca, diz, y) * np.sin(an * 3 + y * 40 / o) + .0018 * np.exp(-((y - diz + .01 * o) / (.03 * o)) ** 2) * np.sin(an * 5) + .0016 * ss(paca + .05 * o, paca, y) * np.sin(an * 7)
v = K.duzle(v + n * (h * o)[:, None], f, 1); Wp = K.agirlik(v, f, T.Y, T.W, 14); pv, pW = v.copy(), Wp; Yp = K.Yuzey(v, f)
V2, F2, src, ast = K.kenarla(v, f, .0030, .010, adim=3); ekle("pant", V2, F2, np.where((ast > .6)[:, None], PANT * .75, boya(v, f, PANT, .8, .02, yum=10)[src]), Wp[src]); HED["pant"] = 4200

# ================================================================ 2) BALDIR SARGISI: tek parça sarmal; her tur bir öncekinin üstüne biner (yükseklikte testere dişi), turlar sırayla açık-koyu
for sd, y_ in Y.YON.items():
    a, b = j[sd + "LowerLeg"], j[sd + "Foot"]; e = nrm((a - b)[None])[0]; u0 = nrm(np.cross(e, SAG)[None])[0]; w0 = np.cross(e, u0)
    yy = np.linspace(ay + .034 * o, ay + .150 * o, 62); A = np.linspace(0, 2 * np.pi, 64, endpoint=False); adim_ = .0175 * o
    M = b + (a - b) * ((yy - b[1]) / (a[1] - b[1]))[:, None]; D = np.cos(A)[:, None] * u0 + np.sin(A)[:, None] * w0
    O = (M[:, None] + D[None] * .18).reshape(-1, 3); Dd = np.tile(-D, (len(yy), 1))
    tp, _, _ = Yp.isin(O, Dd, .18); tb, _, _ = T.Y.isin(O, Dd, .18)
    r = np.fmax(.18 - tp + .0012 * o, .18 - tb + .0020 * o).reshape(len(yy), len(A))
    for k in range(len(yy)):
        ok = np.isfinite(r[k]); r[k] = np.interp(A, A[ok], r[k][ok], period=2 * np.pi) if ok.sum() > 4 else np.nan
    ok = np.isfinite(r[:, 0]); r = np.array([np.interp(yy, yy[ok], r[ok, q]) for q in range(len(A))]).T; r = gf(r, (1.0, 1.5), mode=("nearest", "wrap"))
    u = (yy[:, None] - yy[0]) / adim_ + A[None] / (2 * np.pi); fr = u % 1; R = r + .0016 * o + .0024 * o * fr ** .7
    V = (M[:, None] + D[None] * R[..., None]).reshape(-1, 3); F = dogru_yon(V, izgara(len(yy), len(A), True), np.repeat(M, len(A), 0))
    c = SARGI * (.92 + .08 * (np.floor(u) % 2)).ravel()[:, None] * (.90 + .10 * fr.ravel() ** .3)[:, None]
    ekle("ksargi", V, F, c, K.agirlik(V, F, T.Y, T.W, 6))
HED["ksargi"] = 2600

# ================================================================ 3) İÇ ÜST: lacivert uzun kollu, boğazlı (yakanın altında kalır)
def alan_i(p):
    d, fi, w = T.Y.isaretli(p, 8); kw = T.Y.al(T.kolW, fi, w); t = np.where(p[:, 0] > 0, T.kol_t(p, "Left")[0], T.kol_t(p, "Right")[0])
    pay = np.where(kw > .4, .0060 + .0045 * ss(1.0, 1.9, t), .0052) * o; f_ = d - pay
    boyun = np.where(p[:, 1] > ny - .012 * o, np.hypot(p[:, 0], p[:, 2] - zn - .003) - .056 * o, -9.0)
    return np.maximum(np.maximum(f_, boyun), np.maximum(p[:, 1] - (ny + .034 * o), (kalca - .030 * o) - p[:, 1]))
v, f = K.sdf_ag(alan_i, [-.62, kalca - .05, -.22], [.62, ny + .05 * o, .22], h=.0080, yum=1.2, duz=4)
for sd, y_ in Y.YON.items():
    t, dk = T.kol_t(v, sd); v, f = K.kes(v, f, np.where((v[:, 0] * y_ > .10) & (dk < .12), (1.93 - t) * .2, .05))
v, f = K.en_buyuk(v, f); v = K.kenar_duz(v, f, sig=.006)
n = K.normaller(v, f); tL, _ = T.kol_t(v, "Left"); tR, _ = T.kol_t(v, "Right"); t = np.where(v[:, 0] > 0, tL, tR); kol_ = (np.abs(v[:, 0]) > .12) & (t > .3)
h = np.where(kol_, .0016 * np.exp(-((t - 1.02) / .10) ** 2) * np.sin(np.arctan2(v[:, 1] - ustg, v[:, 2]) * 5) + .0014 * ss(1.6, 1.9, t) * np.sin(t * 60), 0)
v = K.duzle(v + n * (h * o)[:, None], f, 1); Wi = K.agirlik(v, f, T.Y, T.W, 18)
V2, F2, src, ast = K.kenarla(v, f, .0026, .008, adim=3); ekle("ust", V2, F2, np.where((ast > .6)[:, None], IC * .8, boya(v, f, IC, .7, .02, yum=8)[src]), Wi[src]); HED["ust"] = 4800

# ================================================================ 4) YELEK: gövdenin yatay kesitlerinin dışbükey örtüsü, dolgu kalınlığı kadar dışa itilip üst üste örülür; göğüsten aşağı sert düşer
hem = kalca - .030 * o; NA = 96
yy = np.r_[np.linspace(hem, ustg, 30), np.linspace(ustg, ny + .004 * o, 30)[1:]]; TH = np.linspace(-np.pi, np.pi, NA, endpoint=False); DIR = np.c_[np.sin(TH), np.cos(TH)]
def kol_bolge(p):                                                                                                # kol ekseni çevresindeki silindir (omuz ekleminin biraz içinden başlar)
    m = np.zeros(len(p), bool)
    for sd in ("Left", "Right"):
        a = j[sd + "UpperArm"]; e = nrm((j[sd + "LowerArm"] - a)[None])[0]; t = (p - a) @ e; m |= (t > -.008 * o) & (np.linalg.norm(p - a - t[:, None] * e, axis=1) < .064 * o)
    return m
_tri = T.v[T.f]; _ar = .5 * np.linalg.norm(np.cross(_tri[:, 1] - _tri[:, 0], _tri[:, 2] - _tri[:, 0]), axis=1); _rng = np.random.default_rng(7)       # beden yüzeyinden sık örnek (seyrek köşeler kesitte delik bırakmasın)
_fi = _rng.choice(len(T.f), 260000, p=_ar / _ar.sum()); _ab = _rng.random((260000, 2)); _ab = np.where(_ab.sum(1, keepdims=True) > 1, 1 - _ab, _ab)
ORN = _tri[_fi, 0] + (_tri[_fi, 1] - _tri[_fi, 0]) * _ab[:, :1] + (_tri[_fi, 2] - _tri[_fi, 0]) * _ab[:, 1:]; ORN_kw = T.kolW[T.f[_fi]].mean(1)
GOVDE = ~kol_bolge(ORN) & (ORN_kw < .9) & (ORN[:, 1] < ny + .02 * o)
def kesit(y0, kal):
    s_ = (np.abs(ORN[:, 1] - y0) < .004) & GOVDE; p = ORN[s_][:, [0, 2]]
    P = p[ConvexHull(p).vertices]; c = P.mean(0); Ed = np.roll(P, -1, 0) - P; w = P[None] - c
    den = DIR[:, None, 0] * Ed[None, :, 1] - DIR[:, None, 1] * Ed[None, :, 0]; den = np.where(np.abs(den) < 1e-12, 1e-12, den)
    s = (w[..., 0] * Ed[None, :, 1] - w[..., 1] * Ed[None, :, 0]) / den; u = (w[..., 0] * DIR[:, None, 1] - w[..., 1] * DIR[:, None, 0]) / den
    s = np.where((u >= -1e-6) & (u <= 1 + 1e-6) & (s > 0), s, np.inf); k = s.argmin(1); r = s[np.arange(NA), k]
    En = nrm(np.c_[Ed[:, 1], -Ed[:, 0]]); cs = np.abs((DIR * En[k]).sum(1)); return c, r + kal / np.clip(cs, .55, 1)
kal_y = lambda y: (.019 - .006 * ss(ustg, ny, y)) * o
CR = [kesit(y0, kal_y(y0)) for y0 in yy]; C = np.array([c for c, _ in CR]); R = np.array([r for _, r in CR])
kc = int(np.argmin(np.abs(yy - gog)))
for k in range(kc - 1, -1, -1): R[k] = np.maximum(R[k], R[k + 1] - .0016)                                       # sert dolgu: göğüsten bele çok az daralır
R = gf(R, (1.2, 2.0), mode=("nearest", "wrap")); C = g1(C, 1.5, axis=0, mode="nearest")
V = np.stack([C[:, None, 0] + DIR[None, :, 0] * R, np.repeat(yy[:, None], NA, 1), C[:, None, 1] + DIR[None, :, 1] * R], -1).reshape(-1, 3)
F = dogru_yon(V, izgara(len(yy), NA, False if False else True), np.c_[np.repeat(C[:, 0], NA), V[:, 1], np.repeat(C[:, 1], NA)])
v, f = V, F
for sd, y_ in Y.YON.items():                                                                                    # kol ağzı: omuz ekleminin biraz içinden kol ekseni çevresinde silindir
    a = j[sd + "UpperArm"]; e = nrm((j[sd + "LowerArm"] - a)[None])[0]; t = (v - a) @ e; dk = np.linalg.norm(v - a - t[:, None] * e, axis=1)
    v, f = K.kes(v, f, np.maximum(dk - .064 * o, (-.008 * o) - t))
v, f = K.en_buyuk(v, f); v = K.kenar_duz(v, f, sig=.006)
n = K.normaller(v, f); x, y, z = v.T
h = -.0016 * sum(np.exp(-((y - (hem + q * .055 * o)) / (.0045 * o)) ** 2) for q in range(1, 6)) * ss(ustg, gog, y)       # dolgu dikiş kanalları
h += -.0012 * np.exp(-(x / (.004 * o)) ** 2) * (z > zh)                                                         # fermuar oluğu
v = K.duzle(v + n * (h * o)[:, None], f, 1)
Wv = K.agirlik(v, f, T.Y, T.W, 24); km = ss(kalca + .04 * o, hem, v[:, 1])[:, None]; Hh = np.zeros_like(Wv); Hh[:, bi("Hips")] = 1; Wv = Wv * (1 - km * .6) + Hh * km * .6
yv_, yW, yf = v.copy(), Wv, f.copy(); Yv = K.Yuzey(v, f)
V2, F2, src, ast = K.kenarla(v, f, .0050, .012, adim=3); ekle("yelek", V2, F2, np.where((ast > .6)[:, None], YELEK * .7, boya(v, f, YELEK, .85, .03, yum=12)[src]), Wv[src]); HED["yelek"] = 6000

# ================================================================ 5) DİK KALIN YAKA: yeleğin boyun ağzı boyunca süpürülen kalın, hafif dışa açık kesit
L = max([l for l in K.donguler(yf) if yv_[l][:, 1].mean() > ny - .05 * o], key=len); Lb = Y.yumusat(Y.yeniden(yv_[L], 110, True), 2.0, True)
M0 = np.array([Lb[:, 0].mean(), 0, Lb[:, 2].mean()]); Dr = Lb - M0; Dr[:, 1] = 0; Dr = nrm(Dr); Tg = nrm(np.roll(Lb, -1, 0) - np.roll(Lb, 1, 0)); Bn = np.cross(Dr, Tg)
if (Bn @ UP).mean() < 0: Bn = -Bn
prof = np.array([(-.003, -.004), (.012, -.004), (.016, .010), (.017, .030), (.014, .046), (.006, .050), (-.001, .044), (-.004, .024)]) * o
vv, ff, _ = Y.supur(Lb - Dr * .002 * o, Dr, Bn, prof, kapali=True); Wy = w_al(vv, yv_, yW); kq = ss(Lb[:, 1].mean(), Lb[:, 1].mean() + .03 * o, vv[:, 1])[:, None]
Wn = np.zeros_like(Wy); Wn[:, bi("Neck")] = .5; Wn[:, bi("UpperChest")] = .5; Wy = Wy * (1 - kq) + Wn * kq
ekle("yaka", vv, ff, boya(vv, ff, YELEK * .96, .6, .02, yum=3), Wy); HED["yaka"] = 1600

# ================================================================ 6) FERMUAR + TOMAR CEPLERİ: önde gri şerit; göğsün iki yanında ikişer kapaklı cep; etekte koyu bant
yz = np.linspace(hem + .004 * o, Lb[:, 1].min() - .002 * o, 120); q, _ = At.at(Yv, np.c_[np.zeros(120), yz, np.full(120, zh)], ON, .5)
vv, ff, _ = Y.serit(Yv, Y.yumusat(q, 1.2), .0055 * o, .0011, yuk=.0008, yum=1.2, adim=.005); ekle("cizgi", vv, ff, GRI * np.ones((len(vv), 1)), w_al(vv, yv_, yW))
for xc in (-.088, -.048, .048, .088):
    q, nq = At.at(Yv, np.array([[xc * o, gog + .022 * o, zh]]), ON, .5); n0 = nrm(nq)[0]; n0 = n0 if n0[2] > 0 else -n0; X0 = nrm(np.cross(UP, n0)[None])[0]; Y0 = np.cross(n0, X0)
    W0 = np.repeat(w_al(q, yv_, yW), 1, 0)
    vv, ff = Y.kutu(q[0] + n0 * .0085 * o - Y0 * .004 * o, X0, Y0, n0, .0165 * o, .033 * o, .0085 * o, .004); ekle("cep", vv, ff, boya(vv, ff, YELEK * 1.06, .7, .02, yum=2), np.repeat(W0, len(vv), 0))
    vv, ff = Y.kutu(q[0] + n0 * .0175 * o + Y0 * .026 * o, X0, Y0, n0, .0180 * o, .0095 * o, .0020 * o, .0012); ekle("cep", vv, ff, boya(vv, ff, YELEK * .92, .7, .02, yum=2), np.repeat(W0, len(vv), 0))
vv, ff, _, _, _ = Y.halka(T, Yv, np.array([0, hem + .014 * o, zh]), UP, .026 * o, .0040, yuk=.0016, na=140, ic=.002)
ekle("kemer", vv, ff, boya(vv, ff, YELEK * .70, .8, .02, yum=2), w_al(vv, yv_, yW)); HED["cizgi"] = 900; HED["cep"] = 260

# ================================================================ 7) ÇAPRAZ KAYIŞ: sağ omzun üstünden sol kalçaya, önden ve arkadan yeleğin yüzeyine oturan tek döngü; göğüste halka
S_ = np.array([-.072 * o, ny, zn]); H_ = np.array([.140 * o, kalca + .012 * o, zh]); C_ = (S_ + H_) / 2; uP = nrm((H_ - S_)[None])[0]; nP = nrm(np.cross(uP, ON)[None])[0]
sd_ = (yv_ - S_) @ nP; E_ = np.r_[yf[:, [0, 1]], yf[:, [1, 2]], yf[:, [2, 0]]]; E_ = E_[np.sign(sd_[E_[:, 0]]) != np.sign(sd_[E_[:, 1]])]
q = yv_[E_[:, 0]] + (yv_[E_[:, 1]] - yv_[E_[:, 0]]) * (sd_[E_[:, 0]] / (sd_[E_[:, 0]] - sd_[E_[:, 1]]))[:, None]           # düzlemin yelek yüzeyiyle kesişim noktaları
fi = np.arctan2((q - C_) @ ON, (q - C_) @ uP); q = q[np.argsort(fi)]; q = Y.yumusat(Y.yeniden(np.r_[q, q[:1]], 240, True), 3.0, True); fi = np.arctan2((q - C_) @ ON, (q - C_) @ uP)
on_ = np.flatnonzero(fi > 0); ar_ = np.flatnonzero(fi <= 0)
for yar in (np.r_[ar_[-6:], on_, ar_[:6]], np.r_[on_[-6:], ar_, on_[:6]]):
    yar = yar[np.argsort(np.unwrap(fi[yar] + (np.pi if (fi[yar] <= 0).mean() > .5 else 0)))]
    vv, ff, _ = Y.serit(Yv, q[yar], .027 * o, .0026, yuk=.0022, yum=1.6, adim=.006); ekle("kemer", vv, ff, boya(vv, ff, KAYIS, .6, .03, yum=2), w_al(vv, yv_, yW))
k_ = int(np.argmin(np.abs(q[:, 1] - (gog - .045 * o)) + 9 * (q[:, 2] < zh))); qq, nq = At.at(Yv, q[k_][None], ON, .5); n0 = nrm(nq)[0]; n0 = n0 if n0[2] > 0 else -n0
X0 = nrm((q[(k_ + 3) % len(q)] - q[k_ - 3])[None])[0]; Y0 = np.cross(n0, X0)
vv, ff = Y.kutu(qq[0] + n0 * .0070 * o, X0, Y0, n0, .016 * o, .021 * o, .0018 * o, .002); ekle("toka", vv, ff, METAL, np.repeat(w_al(qq, yv_, yW), len(vv), 0))
vv, ff = Y.kutu(qq[0] + n0 * .0088 * o, X0, Y0, n0, .010 * o, .014 * o, .0012 * o, .002); ekle("toka", vv, ff, KAYIS * .7, np.repeat(w_al(qq, yv_, yW), len(vv), 0)); HED["kemer"] = 1500

# ================================================================ 8) SIRTTA 忍: yeleğin arkasına arkadan ışınla oturtulan ince ızgara, harfin dışı kesilir
SIN = yazi_sdf("忍"); R_ = .060 * o; NG = 96; uu = np.linspace(-1.05, 1.05, NG); U_, W_ = np.meshgrid(uu, uu)
P0 = np.c_[-U_.ravel() * R_, gog + .035 * o + W_.ravel() * R_, np.full(NG * NG, zh)]; q, nq = At.at(Yv, P0, -ON, .5); nq = nrm(nq); nq = np.where((nq[:, 2] > 0)[:, None], -nq, nq)
V = q + nq * .0011 * o; F = dogru_yon(V, izgara(NG, NG, False), V + ON * 1.0 * 0 - np.array([0, 0, 1.0]) * 0 + 0 * V)
if (K.normaller(V, F)[:, 2]).mean() > 0: F = F[:, ::-1]
V, F = K.kes(V, F, -SIN(U_.ravel(), W_.ravel())); V, F = K.kes(V, F, np.isfinite(V).all(1) * 2.0 - 1); kq_, inv = np.unique(F, return_inverse=True); V = V[kq_]; F = inv.reshape(-1, 3)
ekle("arma", V, F, YAZI * np.ones((len(V), 1)), w_al(V, yv_, yW)); HED["arma"] = 1800

# ================================================================ 9) SAĞ UYLUK KILIFI (iki kayış + kutu) ve ARKA BEL ÇANTASI
a, b = j["RightUpperLeg"], j["RightLowerLeg"]; e = nrm((b - a)[None])[0]
for yk in (cat - .080 * o, cat - .155 * o):
    mer = a + (b - a) * ((yk - a[1]) / (b[1] - a[1])); vv, ff, _, _, _ = Y.halka(T, Yp, mer, -e, .016 * o, .0030, yuk=.0012, na=110, ic=.002)
    ekle("kemer", vv, ff, boya(vv, ff, KAYIS * .9, .6, .03, yum=2), w_al(vv, pv, pW))
mer = a + (b - a) * ((cat - .118 * o - a[1]) / (b[1] - a[1])); q, nq = At.at(Yp, mer[None], nrm(np.array([[-1.0, 0, .35]])), .3); n0 = nrm(nq)[0]; n0 = n0 if n0[0] < 0 else -n0
X0 = nrm(np.cross(-e, n0)[None])[0]; Wq = np.repeat(w_al(q, pv, pW), 1, 0)
vv, ff = Y.kutu(q[0] + n0 * .014 * o, X0, -e, n0, .026 * o, .052 * o, .012 * o, .006); ekle("kese", vv, ff, boya(vv, ff, CANTA, .7, .03, yum=2), np.repeat(Wq, len(vv), 0))
vv, ff = Y.kutu(q[0] + n0 * .027 * o - e * .040 * o, X0, -e, n0, .027 * o, .014 * o, .0022 * o, .002); ekle("kese", vv, ff, CANTA * .82, np.repeat(Wq, len(vv), 0))
q, nq = At.at(Yv, np.array([[0, hem + .040 * o, zh]]), -ON, .5); n0 = nrm(nq)[0]; n0 = n0 if n0[2] < 0 else -n0; X0 = nrm(np.cross(UP, n0)[None])[0]; Wq = w_al(q, yv_, yW)
vv, ff = Y.kutu(q[0] + n0 * .020 * o, X0, UP, n0, .060 * o, .036 * o, .018 * o, .007); ekle("esya", vv, ff, boya(vv, ff, CANTA, .7, .03, yum=3), np.repeat(Wq, len(vv), 0))
vv, ff = Y.kutu(q[0] + n0 * .038 * o + UP * .022 * o, X0, UP, n0, .061 * o, .018 * o, .0025 * o, .002); ekle("esya", vv, ff, CANTA * .85, np.repeat(Wq, len(vv), 0))
HED["kese"] = 260; HED["esya"] = 300; HED["toka"] = 200

ag = {}
for p in T.parca:
    if not np.isfinite(p["v"]).all(): print("SONLU DEĞİL", p["ad"])
    ag[p["ad"]] = ag.get(p["ad"], 0) + len(p["f"])
print("set_rengo üçgen", sum(ag.values()), sorted(ag.items(), key=lambda q: -q[1])); T.sade(HED)
os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); T.yaz("set_rengo_" + g, "ozgun"); print("BITTI set_rengo", g)
