"""set_keimu: Keimu Butai Shōzoku (Konoha Askeri Polisi) — SIFIRDAN (2026-12-28; başka setin hiçbir parçası kullanılmaz). Kaynak: Uchiha Fugaku
(refs/kiyafet/keimu/Fugaku-KMPFU.png); renkler resimden.
  - gri-yeşil dolgulu yelek: çok yüksek, dışa açık dik yaka (önde fermuar yarığı), omuzda çıtçıtlar, göğsün altında iki yanda dikey tomar cepleri,
    yan belde kayış + toka, kalın yuvarlak etek bandı; sırtta Uchiha yelpazesi
  - koyu mor-lacivert uzun kollu boğazlı üst, SOL üst kolda koyu deniz mavisi dört kollu shuriken + ortasında yelpaze
  - belden baldır ortasına inen koyu mor sarma etek (kumaş "palto"), ön solda aşağı doğru açılan yırtmaç, etek ucunda bir sıra açık renk baklava
  - koyu pantolon, bilekte koyu örgü sargı
python y_keimu.py <m|f>  → _tmp/kiyafet_bl/ozgun/set_keimu_<g>.bin, sonra oz_bitir.py + ayak_bak.py"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, kit as K, yeni as Y, takim as TK
from kit import ss, nrm
from atolye import At
from scipy.ndimage import distance_transform_edt as edt, map_coordinates, gaussian_filter as gf
from kanon_k import UCHIHA_K, UCHIHA_B

g = sys.argv[1] if len(sys.argv) > 1 else "m"; T = Y.Terzi("keimu", g); o = T.o; j = T.j; AD = T.P.ad; bi = AD.index
UP, ON, SAG = np.array([0, 1.0, 0]), np.array([0, 0, 1.0]), np.array([1.0, 0, 0])
YELEK = np.array([.430, .440, .360]); UST = np.array([.215, .200, .285]); ETEK = np.array([.265, .210, .270]); PANT = np.array([.170, .170, .210])
SARGI = np.array([.300, .300, .330]); ELMAS = np.array([.700, .660, .560]); YILDIZ = np.array([.100, .270, .310]); KIRMIZI = np.array([.780, .120, .110])
BEYAZ = np.array([.930, .920, .890]); METAL = np.array([.560, .570, .580]); KAYIS = np.array([.200, .200, .190])
boya = lambda v, f, c, cu=.8, le=.025, yum=8: TK.boya(v, f, c, cukur=cu, leke=le, olcek=.16, yum=yum, e0=.0016)[:, :3]
kalca = j["Hips"][1]; gog = j["Chest"][1]; ustg = j["UpperChest"][1]; ny = j["Neck"][1]; zn = j["Neck"][2]; zh = j["Hips"][2]
diz = j["LeftLowerLeg"][1]; ay = j["LeftFoot"][1]; cat = j["LeftUpperLeg"][1] - .050 * o; HED = {}


def ekle(ad, v, f, c, W=None): T.ekle(ad, v, f, c, W)
def w_al(q, kv, kW): return Y.agirlik_kop(T, q, kv, kW)
def dortgen(nr, nc, halka):
    I = np.arange(nr * nc).reshape(nr, nc); A_ = I[:-1]; B_ = np.roll(I, -1, 1)[:-1] if halka else I[:-1, 1:]; A_ = A_ if halka else A_[:, :-1]; C_ = B_ + nc; D_ = A_ + nc
    return np.r_[np.c_[A_.ravel(), B_.ravel(), C_.ravel()], np.c_[A_.ravel(), C_.ravel(), D_.ravel()]]
def disa(V, F, M): return F[:, ::-1] if (K.normaller(V, F) * (V - M)).sum(1).mean() < 0 else F
govde_f = T.f[T.kolW[T.f].max(1) < .35]; Ygv = K.Yuzey(T.v, govde_f)                                           # kolsuz beden yüzeyi (gövde + bacaklar)


# ================================================================ 1) PANTOLON: alt bedenin hacmi ızgarada şişirilip geri aşındırılır (kapanma: kasık / diz arkası çukurları dolar), sonra boya göre bolluk
bel = kalca + .030 * o; paca = ay + .100 * o; hv = .0065; rc = .014 * o
xs = np.arange(-.30, .30, hv); ys = np.arange(paca - .02, bel + .03, hv); zs = np.arange(-.22, .22, hv)
G = np.stack(np.meshgrid(xs, ys, zs, indexing="ij"), -1).reshape(-1, 3); dG = T.Y.isaretli(G, 8)[0].reshape(len(xs), len(ys), len(zs))
Ad = dG < rc; sG = np.where(Ad, -edt(Ad), edt(~Ad)) * hv + rc                                                   # şişir (rc) → işaretli uzaklık → rc kadar geri aşındır
def alan_p(p):
    i = np.c_[(p[:, 0] - xs[0]) / hv, (p[:, 1] - ys[0]) / hv, (p[:, 2] - zs[0]) / hv].T; s = map_coordinates(sG, i, order=1, mode="nearest")
    pay = np.interp(p[:, 1], [paca, ay + .17 * o, diz, cat, kalca, bel], [.010, .015, .019, .021, .012, .008]) * o
    return np.maximum(np.maximum(s - pay, p[:, 1] - bel), paca - p[:, 1])
v, f = K.sdf_ag(alan_p, [-.30, paca - .02, -.22], [.30, bel + .03, .22], h=.0085, yum=1.2, duz=4); v, f = K.en_buyuk(v, f)
n = K.normaller(v, f); x, y, z = v.T; an = np.arctan2(np.abs(x) - .085 * o, z - zh)
v = K.duzle(v + n * ((.0018 * ss(paca, cat, y) * np.sin(an * 4 + y * 30 / o) + .0020 * ss(paca + .04 * o, paca, y) * np.sin(an * 8)) * o)[:, None], f, 1)
Wp = K.agirlik(v, f, T.Y, T.W, 14); pv, pW = v.copy(), Wp; Yp = K.Yuzey(v, f)
V2, F2, src, ast = K.kenarla(v, f, .0030, .010, adim=3); ekle("pant", V2, F2, np.where((ast > .6)[:, None], PANT * .75, boya(v, f, PANT, .8, .02, yum=10)[src]), Wp[src]); HED["pant"] = 3600

# ================================================================ 2) BİLEK SARGISI: pantolonun ucunu saran tüp; yarıçap ışın yerine alan üstünde ikiye bölmeyle bulunur, yüzeyde çapraz örgü olukları
for sd, y_ in Y.YON.items():
    a, b = j[sd + "LowerLeg"], j[sd + "Foot"]; e = nrm((a - b)[None])[0]; u0 = nrm(np.cross(e, SAG)[None])[0]; w0 = np.cross(e, u0)
    yy = np.linspace(ay + .030 * o, paca + .045 * o, 56); A = np.linspace(-np.pi, np.pi, 72, endpoint=False)
    M = b + (a - b) * ((yy - b[1]) / (a[1] - b[1]))[:, None]; D = np.cos(A)[:, None] * u0 + np.sin(A)[:, None] * w0
    Mq = np.repeat(M, len(A), 0); Dq = np.tile(D, (len(yy), 1)); lo = np.zeros(len(Mq)); hi = np.full(len(Mq), .13)
    def dis_mi(r):
        p = Mq + Dq * r[:, None]; return np.minimum(alan_p(p) + .0012 * o, T.Y.isaretli(p, 6)[0] - .0018 * o) > 0
    for _ in range(14): md = (lo + hi) / 2; ok = dis_mi(md); hi = np.where(ok, md, hi); lo = np.where(ok, lo, md)
    r = gf(hi.reshape(len(yy), len(A)), (1.0, 1.2), mode=("nearest", "wrap")); s1 = (yy[:, None] - yy[0]) / (.021 * o) + A[None] / (2 * np.pi) * 2; s2 = (yy[:, None] - yy[0]) / (.021 * o) - A[None] / (2 * np.pi) * 2
    k1 = np.minimum(s1 % 1, 1 - s1 % 1); k2 = np.minimum(s2 % 1, 1 - s2 % 1); oluk = np.exp(-(k1 / .07) ** 2) + np.exp(-(k2 / .07) ** 2)
    R = r + .0024 * o - .0010 * o * np.minimum(oluk, 1)
    V = (M[:, None] + D[None] * R[..., None]).reshape(-1, 3); F = disa(V, dortgen(len(yy), len(A), True), Mq)
    c = (SARGI[None] * (.86 + .14 * (np.floor(s1) % 2))[..., None] * (1 - .25 * np.minimum(oluk, 1))[..., None]).reshape(-1, 3)
    ekle("ksargi", V, F, c, K.agirlik(V, F, T.Y, T.W, 6))
HED["ksargi"] = 2000

# ================================================================ 3) İÇ ÜST: koyu mor-lacivert, uzun kollu, boğazı yakanın içine kadar yüksek; bilekte büzgü
EL = {sd: (j[sd + "Hand"], nrm((j[sd + "Hand"] - j[sd + "LowerArm"])[None])[0]) for sd in ("Left", "Right")}
def alan_u(p):
    d, fi, w = T.Y.isaretli(p, 8); kw = T.Y.al(T.kolW, fi, w); bil = np.full(len(p), -9.0)
    for sd, (hp, he) in EL.items(): bil = np.maximum(bil, np.where(p[:, 0] * (1 if sd == "Left" else -1) > .1, (p - hp) @ he + .014 * o, -9.0))
    yk = (.0055 + .0050 * kw * ss(-.08 * o, 0, bil - .014 * o)) * o / o
    boyun = np.where(p[:, 1] > ny - .010 * o, np.hypot(p[:, 0], p[:, 2] - zn - .002) - .058 * o, -9.0)
    return np.maximum.reduce([d - yk * o, boyun, bil, p[:, 1] - (ny + .050 * o), (kalca - .030 * o) - p[:, 1]])
v, f = K.sdf_ag(alan_u, [-.62, kalca - .05, -.22], [.62, ny + .06 * o, .22], h=.0080, yum=1.2, duz=4); v, f = K.en_buyuk(v, f); v = K.kenar_duz(v, f, sig=.006)
Wu = K.agirlik(v, f, T.Y, T.W, 18); n = K.normaller(v, f); dd_ = T.Y.isaretli(v, 8); kwv = T.Y.al(T.kolW, dd_[1], dd_[2])
v = K.duzle(v + n * ((.0012 * kwv * np.sin(v[:, 0] * 90 / o + v[:, 1] * 40 / o)) * o)[:, None], f, 1); uv_, uW = v.copy(), Wu; Yu = K.Yuzey(v, f)
V2, F2, src, ast = K.kenarla(v, f, .0026, .008, adim=3); ekle("ust", V2, F2, np.where((ast > .6)[:, None], UST * .8, boya(v, f, UST, .7, .02, yum=8)[src]), Wu[src]); HED["ust"] = 4600

# ================================================================ 4) YELEK: gövdeyi dıştan saran silindir ışınla içeri sıkılır (kolsuz beden), dolgu payı kadar geri itilir, yumuşatılıp yeniden itilir (germe)
hem = kalca - .015 * o; NA = 128; A = np.linspace(-np.pi, np.pi, NA, endpoint=False); Dh = np.c_[np.sin(A), np.zeros(NA), np.cos(A)]
yy = np.r_[np.linspace(hem, ustg, 28), np.linspace(ustg, ny, 22)[1:]]
zc = np.array([T.v[(np.abs(T.v[:, 1] - y0) < .01) & (T.kolW < .3)][:, 2].mean() for y0 in yy]); zc = np.convolve(np.r_[zc[:2], zc, zc[-2:]], np.ones(5) / 5, "valid")
Cc = np.c_[np.zeros(len(yy)), yy, zc]; O = (Cc[:, None] + Dh[None] * .45).reshape(-1, 3); t_, _, _ = Ygv.isin(O, -np.tile(Dh, (len(yy), 1)), .45)
rh = (.45 - t_).reshape(len(yy), NA)
for k in range(len(yy)):
    ok = np.isfinite(rh[k]); rh[k] = np.interp(A, A[ok], rh[k][ok], period=2 * np.pi)
pay = (.017 - .006 * ss(ustg, ny, yy))[:, None] * o; r = rh + pay
for _ in range(5): r = np.maximum(gf(r, (1.6, 3.0), mode=("nearest", "wrap")), rh + pay * .65)
kg = int(np.argmin(np.abs(yy - gog))); r[:kg] = np.maximum(r[:kg], .955 * r[kg][None])                           # göğüsten aşağı sert düşer
r = gf(r, (.8, 1.2), mode=("nearest", "wrap"))
V = (Cc[:, None] + Dh[None] * r[..., None]).reshape(-1, 3); F = disa(V, dortgen(len(yy), NA, True), np.repeat(Cc, NA, 0)); v, f = V, F
q_, fi_, w_, _ = T.Y.yakin(v, 8); kwv = T.Y.al(T.kolW, fi_, w_); v, f = K.kes(v, f, .42 - kwv)                     # kol ağzı: en yakın beden noktası kola aitse çıkar
v, f = K.en_buyuk(v, f); v = K.kenar_duz(v, f, sig=.007)
n = K.normaller(v, f); x, y, z = v.T
h = -.0012 * np.exp(-(x / (.0045 * o)) ** 2) * (z > zh) - .0010 * np.exp(-((np.abs(x) - .085 * o) / (.004 * o)) ** 2) * ss(hem, gog, y) * (z > zh)       # fermuar oluğu + dikey dikiş
v = K.duzle(v + n * (h * o)[:, None], f, 1)
Wv = K.agirlik(v, f, T.Y, T.W, 24); km = ss(kalca + .05 * o, hem, v[:, 1])[:, None] * .55; Hh = np.zeros_like(Wv); Hh[:, bi("Hips")] = 1; Wv = Wv * (1 - km) + Hh * km
yv_, yW, yf = v.copy(), Wv, f.copy(); Yv = K.Yuzey(v, f)
V2, F2, src, ast = K.kenarla(v, f, .0060, .016, adim=3); ekle("yelek", V2, F2, np.where((ast > .6)[:, None], YELEK * .72, boya(v, f, YELEK, .85, .03, yum=12)[src]), Wv[src]); HED["yelek"] = 5600

# ================================================================ 5) YÜKSEK DİK YAKA: boyun ekseni çevresinde iki koni arası kabuk (işaretli uzaklık); yukarı açılır, önde fermuar yarığı, arkada daha yüksek
nq = T.v[(np.abs(T.v[:, 1] - ny - .01 * o) < .010) & (T.kolW < .3)]; zk = nq[:, 2].mean(); rn = np.percentile(np.hypot(nq[:, 0], nq[:, 2] - zk), 70); yb = ny - .014 * o
def alan_y(p):
    rho = np.hypot(p[:, 0], p[:, 2] - zk); th = np.arctan2(p[:, 0], p[:, 2] - zk); rm = rn + .011 * o + .17 * np.maximum(p[:, 1] - yb, 0)
    yt = ny + (.042 + .040 * ss(.4, 2.4, np.abs(th))) * o
    return np.maximum.reduce([np.abs(rho - rm) - .0075 * o, yb - p[:, 1], p[:, 1] - yt, .0055 * o - np.abs(p[:, 0]) + 9 * (p[:, 2] < zk)])
vy, fy = K.sdf_ag(alan_y, [-.16, yb - .01, zk - .16], [.16, ny + .11 * o, zk + .16], h=.0045, yum=1.0, duz=3); vy, fy = K.en_buyuk(vy, fy)
Wy = w_al(vy, yv_, yW); kq = ss(yb, yb + .04 * o, vy[:, 1])[:, None]; Wn = np.zeros_like(Wy); Wn[:, bi("Neck")] = .6; Wn[:, bi("UpperChest")] = .4; Wy = Wy * (1 - kq) + Wn * kq
ekle("yaka", vy, fy, boya(vy, fy, YELEK * .97, .7, .02, yum=4), Wy); Yy = K.Yuzey(vy, fy); HED["yaka"] = 1800

# ================================================================ 6) FERMUAR, ÇITÇITLAR, TOMAR CEPLERİ, YAN KAYIŞ
yz = np.linspace(hem + .030 * o, ny - .010 * o, 110); q, _ = At.at(Yv, np.c_[np.zeros(110), yz, np.full(110, zh)], ON, .5)
vv, ff, _ = Y.serit(Yv, Y.yumusat(q, 1.0), .0048 * o, .0010, yuk=.0008, yum=1.2, adim=.005); ekle("cizgi", vv, ff, METAL * .8 * np.ones((len(vv), 1)), w_al(vv, yv_, yW))
def yuzey_cerceve(Yz, P, yon):
    q, nq = At.at(Yz, P, yon, .5); n0 = nrm(nq); n0 = np.where(((n0 * yon).sum(1) < 0)[:, None], -n0, n0); X0 = nrm(np.cross(UP, n0)); return q, n0, X0, np.cross(n0, X0)
for sg in (1, -1):
    q, n0, X0, Y0 = yuzey_cerceve(Yv, np.array([[sg * .070 * o, ustg + .030 * o, zh]]), np.array([[sg * .25, .55, 1.0]]) / 1.17)
    vv, ff = Y.kutu(q[0] + n0[0] * .0045 * o, X0[0], Y0[0], n0[0], .0085 * o, .0085 * o, .0030 * o, .0080 * o); ekle("toka", vv, ff, YELEK * .80, np.repeat(w_al(q, yv_, yW), len(vv), 0))
    for k in range(4):
        q, n0, X0, Y0 = yuzey_cerceve(Yv, np.array([[sg * (.030 + .0185 * k) * o, gog - .020 * o, zh]]), ON[None]); Wq = np.repeat(w_al(q, yv_, yW), 1, 0)
        vv, ff = Y.kutu(q[0] + n0[0] * .0062 * o, X0[0], Y0[0], n0[0], .0085 * o, .027 * o, .0062 * o, .0058 * o); ekle("cep", vv, ff, boya(vv, ff, YELEK * (.98 + .04 * (k % 2)), .7, .02, yum=2), np.repeat(Wq, len(vv), 0))
    q, n0, X0, Y0 = yuzey_cerceve(Yv, np.array([[sg * .058 * o, gog + .012 * o, zh]]), ON[None])
    vv, ff = Y.kutu(q[0] + n0[0] * .0150 * o, X0[0], Y0[0], n0[0], .040 * o, .0085 * o, .0026 * o, .004); ekle("cep", vv, ff, boya(vv, ff, YELEK * .90, .7, .02, yum=2), np.repeat(w_al(q, yv_, yW), len(vv), 0))
    yk_ = kalca + .070 * o; aa = np.linspace(sg * 1.25, sg * 1.95, 30); q, _ = At.at(Yv, np.c_[np.sin(aa) * .02, np.full(30, yk_), zh + np.cos(aa) * .02], np.c_[np.sin(aa), np.zeros(30), np.cos(aa)], .5)
    vv, ff, _ = Y.serit(Yv, Y.yumusat(q, 1.0), .016 * o, .0026, yuk=.0018, yum=1.2, adim=.005); ekle("kemer", vv, ff, boya(vv, ff, YELEK * .78, .6, .02, yum=2), w_al(vv, yv_, yW))
    q, n0, X0, Y0 = yuzey_cerceve(Yv, np.array([[sg * .02, yk_, zh]]), np.array([[sg * np.sin(1.5), 0, np.cos(1.5)]]))
    vv, ff = Y.kutu(q[0] + n0[0] * .0050 * o, X0[0], Y0[0], n0[0], .012 * o, .011 * o, .0016 * o, .0015); ekle("toka", vv, ff, METAL, np.repeat(w_al(q, yv_, yW), len(vv), 0))
HED["cizgi"] = 800; HED["cep"] = 200; HED["kemer"] = 1400; HED["toka"] = 160

# ================================================================ 7) ARMALAR: sırtta yelpaze (en yakın nokta izdüşümü), sol üst kolda dört kollu shuriken + küçük yelpaze
def cikartma(Yz, c0, n0, X0, R, sdfler, renkler, kv, kW, N=88, kal=.0011):
    Y0 = np.cross(n0, X0)
    if Y0 @ UP < 0: X0, Y0 = -X0, -Y0                                                                          # harfin üstü yukarı
    u = np.linspace(-1.08, 1.08, N); U_, W_ = np.meshgrid(u, u); P = c0 + (U_.ravel()[:, None] * X0 + W_.ravel()[:, None] * Y0) * R
    q, fi, w, _ = Yz.yakin(P, 8); nn = nrm(Yz.al(Yz.n if hasattr(Yz, "n") else K.normaller(Yz.v, Yz.f), fi, w)) if False else None
    nn = nrm(np.cross(np.gradient(q.reshape(N, N, 3), axis=1).reshape(-1, 3), np.gradient(q.reshape(N, N, 3), axis=0).reshape(-1, 3))); nn = np.where(((nn * n0).sum(1) < 0)[:, None], -nn, nn)
    F0 = dortgen(N, N, False)
    for k, (sf, cc) in enumerate(zip(sdfler, renkler)):
        V = q + nn * (kal + .0004 * k) * o; F = F0 if (K.normaller(V, F0) @ n0).mean() > 0 else F0[:, ::-1]
        Vk, Fk = K.kes(V, F, -sf(U_.ravel(), W_.ravel())); kq_, inv = np.unique(Fk, return_inverse=True); Vk = Vk[kq_]; Fk = inv.reshape(-1, 3)
        if len(Fk): ekle("arma", Vk, Fk, cc * np.ones((len(Vk), 1)), w_al(Vk, kv, kW))
q, n0, X0, Y0 = yuzey_cerceve(Yv, np.array([[0, gog + .030 * o, zh]]), -ON[None]); cikartma(Yv, q[0], n0[0], -X0[0], .062 * o, [UCHIHA_K, UCHIHA_B], [KIRMIZI, BEYAZ], yv_, yW)
a, b = j["LeftUpperArm"], j["LeftLowerArm"]; ea = nrm((b - a)[None])[0]; pc = a + (b - a) * .36; dout = nrm(np.cross(ea, ON)[None])[0]; dout = dout if dout[0] > 0 else -dout
q, n0, X0, Y0 = yuzey_cerceve(Yu, pc[None], dout[None]); X1 = nrm(np.cross(ea, n0[0])[None])[0]
yildiz = lambda u, w: np.hypot(u, w) - .98 * (.36 + .64 * np.abs(np.cos(2 * (np.arctan2(w, u) - .35))) ** 5)
kucuk = lambda f_, s: (lambda u, w: f_(u / s, w / s) * s)
cikartma(Yu, q[0], n0[0], X1, .040 * o, [yildiz, kucuk(UCHIHA_K, .33), kucuk(UCHIHA_B, .33)], [YILDIZ, KIRMIZI, BEYAZ], uv_, uW, N=72)
HED["arma"] = 1600

# ================================================================ 8) SARMA ETEK: bel halkası ile etek ucu elipsi arasında örülen yüzey, bedenden (kalça / bacak) taşırılır; ön solda yırtmaç, etek ucunda baklavalar
yw = kalca + .028 * o; yh = diz - .180 * o; NE = 168; NR = 64; Ae = np.linspace(-np.pi, np.pi, NE, endpoint=False); De = np.c_[np.sin(Ae), np.zeros(NE), np.cos(Ae)]
ze = T.v[(np.abs(T.v[:, 1] - yw) < .01) & (T.kolW < .3)][:, 2].mean(); tw, _, _ = Ygv.isin(np.c_[np.zeros(NE), np.full(NE, yw), np.full(NE, ze)] + De * .4, -De, .4); rw = .4 - tw
ok = np.isfinite(rw); rw = np.interp(Ae, Ae[ok], rw[ok], period=2 * np.pi) + .010 * o
lx = abs(j["LeftFoot"][0] + (j["LeftLowerLeg"][0] - j["LeftFoot"][0]) * (yh - ay) / (diz - ay)); ax_, bz_ = lx + .088 * o, .100 * o
Sx = np.linspace(0, 1, NR); top = np.c_[np.sin(Ae) * rw, np.full(NE, yw), ze + np.cos(Ae) * rw]; alt_ = np.c_[np.sin(Ae) * ax_, np.full(NE, yh), ze + np.cos(Ae) * bz_]
P = top[None] * (1 - Sx[:, None, None] ** .80) + alt_[None] * (Sx[:, None, None] ** .80); P[..., 1] = yw + (yh - yw) * Sx[:, None]
Cr = np.c_[np.zeros(NR), P[:, 0, 1], np.full(NR, ze)]; Dq = np.tile(De, (NR, 1)); tb_, _, _ = Ygv.isin(np.repeat(Cr, NE, 0) + Dq * .4, -Dq, .4); tp_, _, _ = Yp.isin(np.repeat(Cr, NE, 0) + Dq * .4, -Dq, .4); rb = np.fmax(.4 - tb_, .4 - tp_).reshape(NR, NE)
rr = np.linalg.norm((P - Cr[:, None]) * [1, 0, 1], axis=2); rr = np.where(np.isfinite(rb), np.maximum(rr, rb + .014 * o), rr)                          # kalça / bacak içeri girmez
rr = gf(rr, (1.5, 2.0), mode=("nearest", "wrap")) + (.0060 * Sx[:, None] ** 1.3 * np.sin(Ae[None] * 9 + 1.3 * np.sin(Ae[None] * 2))) * o
rr = np.where(np.isfinite(rb), np.maximum(rr, rb + .012 * o), rr)                                                 # yumuşatma / kıvrım sonrası yeniden: pantolon dışarı çıkmaz
V = (Cr[:, None] + De[None] * rr[..., None]).reshape(-1, 3); F = disa(V, dortgen(NR, NE, True), np.repeat(Cr, NE, 0))
s_v = np.repeat(Sx, NE); a_v = np.tile(Ae, NR); th0 = .42; gen = (.030 + .150 * ss(.22, 1.0, s_v)) * (s_v > .18)
V, F = K.kes(V, F, np.abs(np.angle(np.exp(1j * (a_v - th0)))) - gen); kq_, inv = np.unique(F, return_inverse=True); V = V[kq_]; F = inv.reshape(-1, 3); s_v = s_v[kq_]
We = np.zeros((len(V), T.W.shape[1])); al = .58 * s_v ** .9; sx = ss(-.05, .05, V[:, 0]); We[:, bi("Hips")] = 1 - al; We[:, bi("LeftUpperLeg")] = al * sx; We[:, bi("RightUpperLeg")] = al * (1 - sx)
ev_, eW = V.copy(), We; Ye = K.Yuzey(V, F)
V2, F2, src, ast = K.cift_yuz(V, F, .0045, 1.2, 3); ekle("palto", V2, F2, np.where((ast > .6)[:, None], ETEK * .86, boya(V, F, ETEK, .8, .025, yum=12)[src]), We[src]); HED["palto"] = 5200
yd = yh + .058 * o; hd_, wd_ = .034 * o, .026 * o; per = np.sum(np.linalg.norm(np.diff(np.r_[V[np.abs(V[:, 1] - yd) < .006]], axis=0), axis=1)) if False else None
ring_r = np.interp(yd, Cr[:, 1][::-1], rr.mean(1)[::-1]); nd = int(2 * np.pi * ring_r / (2 * wd_)); dA = 2 * np.pi / nd
for k in range(nd):
    ac = -np.pi + (k + .5) * dA
    if abs(np.angle(np.exp(1j * (ac - th0)))) < .30: continue
    ga, gb = np.meshgrid(np.linspace(-1, 1, 9), np.linspace(-1, 1, 9)); uu, ww = (ga + gb) / 2, (ga - gb) / 2              # kare ızgara 45° döner → baklava
    aa = ac + uu.ravel() * dA * .46; yv2 = yd + ww.ravel() * hd_; dd2 = np.c_[np.sin(aa), np.zeros(81), np.cos(aa)]
    q, _ = At.at(Ye, np.c_[np.zeros(81), yv2, np.full(81, ze)] + dd2 * .01, dd2, .5); nqq = dd2
    Vd = q + nqq * .0024; Fd = disa(Vd, dortgen(9, 9, False), np.c_[np.zeros(81), yv2, np.full(81, ze)])
    if len(Fd) and np.isfinite(Vd).all(): ekle("arma", Vd, Fd, ELMAS * np.ones((len(Vd), 1)), w_al(Vd, ev_, eW))

ag = {}
for p in T.parca:
    if not np.isfinite(p["v"]).all(): print("SONLU DEĞİL", p["ad"])
    ag[p["ad"]] = ag.get(p["ad"], 0) + len(p["f"])
print("set_keimu üçgen", sum(ag.values()), sorted(ag.items(), key=lambda q: -q[1])); T.sade(HED)
os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); T.yaz("set_keimu_" + g, "ozgun"); print("BITTI set_keimu", g)
