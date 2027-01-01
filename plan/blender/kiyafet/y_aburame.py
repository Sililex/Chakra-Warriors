"""set_aburame: Aburame Gaitō — SIFIRDAN (2026-12-27; başka setin hiçbir parçası kullanılmaz, her parça bu kıyafetin kaynağından yeni yazıldı).
Kaynak: Shino'nun ikinci bölüm giysisi (refs/kiyafet/aburame/Shino_timeskip.png, refs/kiyafet/rengo/Shino_Aburame_-_Allied_Shinobi_Forces.png), Shibi (refs/kiyafet/yy_shino).
  - açık yeşil uzun palto: dizin biraz üstüne iner, önü baştan aşağı açık (ön kenarda açık renk biye), bileğe inen geniş kollar, bileğin üstünde kayış + küçük toka,
    iki yanda eğik kapaklı cep; kapüşon indirilmiş, sırtta kendi hacmiyle durur
  - koyu zeytin iç kat: çeneye dek dik yaka, uzun kol (paltonun örttüğü yeri kesilir)
  - paltonun altından dize inen koyu ön ve arka etek parçası (yanları açık, çift yüzlü)
  - koyu zeytin bol pantolon, baldır ortasında büzülür; altında bilekten yukarı tek parça sarmal beyaz bez
Ayakkabı ayak_bak'tan. python y_aburame.py <m|f>  → _tmp/kiyafet_bl/ozgun/set_aburame_<g>.bin, sonra oz_bitir.py + ayak_bak.py"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, kit as K, yeni as Y, takim as TK
from kit import ss, nrm
from atolye import At
from scipy.ndimage import gaussian_filter1d as g1
from scipy.spatial import cKDTree

g = sys.argv[1] if len(sys.argv) > 1 else "m"; T = Y.Terzi("aburame", g); o = T.o; j = T.j; AD = T.P.ad; bi = AD.index
UP, ON = np.array([0, 1.0, 0]), np.array([0, 0, 1.0])
YESIL = np.array([.540, .610, .440]); ZEY = np.array([.235, .255, .185]); PNT = np.array([.265, .285, .205]); ETK = np.array([.300, .305, .235])
BIYE = np.array([.760, .775, .700]); BEYAZ = np.array([.885, .875, .825]); METAL = np.array([.620, .630, .660])
boya = lambda v, f, c, cu=.8, le=.025, yum=8: TK.boya(v, f, c, cukur=cu, leke=le, olcek=.16, yum=yum, e0=.0016)[:, :3]
kalca = j["Hips"][1]; gogus = j["Chest"][1]; ustg = j["UpperChest"][1]; ny = j["Neck"][1]; zn = j["Neck"][2]; diz = j["LeftLowerLeg"][1]; ay = j["LeftFoot"][1]
zg = (j["Hips"][2] + zn) / 2; HED = {}


def parca(ad, v, f, c, W=None): return T.ekle(ad, v, f, c, W)
def agir_kopya(q, kv, kW): return Y.agirlik_kop(T, q, kv, kW)
def disari(n, ref): n = np.atleast_2d(n); return np.where(((n * ref).sum(1) < 0)[:, None], -n, n)


# ---- boyun kesiti: her yükseklikte boynu saran elips (gövde ağından ölçülür)
NY_ = ny + np.linspace(-.012, .100, 15) * o
def kesit(yy):
    m = (np.abs(T.v[:, 1] - yy) < .0055) & (np.abs(T.v[:, 0]) < .10) & (np.abs(T.v[:, 2] - zn) < .12) & (T.kolW < .1)
    if m.sum() < 6: return np.nan, np.nan, np.nan
    q = T.v[m]; return np.percentile(np.abs(q[:, 0]), 96), np.percentile(q[:, 2], 96), np.percentile(q[:, 2], 4)
BK = np.array([kesit(y) for y in NY_])
for c in range(3): ok = np.isfinite(BK[:, c]); BK[:, c] = np.interp(NY_, NY_[ok], BK[ok, c])
BK = g1(BK, 1.0, axis=0, mode="nearest"); print("boyun yarı genişlik %.3f..%.3f, derinlik %.3f" % (BK[:, 0].min(), BK[:, 0].max(), (BK[:, 1] - BK[:, 2]).mean()))
def boyun_d(p, ek):
    bx, zf, zb = (np.interp(p[:, 1], NY_, BK[:, c]) for c in range(3)); ex = bx + ek; zc = (zf + zb) / 2; ez = (zf - zb) / 2 + ek
    return (np.sqrt((p[:, 0] / ex) ** 2 + ((p[:, 2] - zc) / ez) ** 2) - 1) * np.minimum(ex, ez)
def boyun_on(p):
    zc = (np.interp(p[:, 1], NY_, BK[:, 1]) + np.interp(p[:, 1], NY_, BK[:, 2])) / 2; return np.cos(np.arctan2(p[:, 0], p[:, 2] - zc))


# ---- kol ekseni: omuzdan bileğe (0 omuz, 1 dirsek, 2 bilek), noktaya dik vektör
def kol_eks(p, sd):
    a, b, c = j[sd + "UpperArm"], j[sd + "LowerArm"], j[sd + "Hand"]; d1, d2 = b - a, c - b
    t1 = np.clip(((p - a) @ d1) / (d1 @ d1), 0, 1); r1 = p - a - t1[:, None] * d1
    t2 = np.clip(((p - b) @ d2) / (d2 @ d2), 0, 1.30); r2 = p - b - t2[:, None] * d2
    m = np.linalg.norm(r1, axis=1) <= np.linalg.norm(r2, axis=1); return np.where(m, t1, 1 + t2), np.where(m[:, None], r1, r2)


# ================================================================ 1) PANTOLON: bol, dizaltında kabarıp baldır ortasında büzülür
bel_p = kalca + .045 * o; paca = ay + .40 * (diz - ay)
kopru = T.govde_boru(j["LeftUpperLeg"][1] - .01, bel_p + .02, lambda y, A: .0095 * o, sark=.06)
def bol_p(y):
    b = .0105 + .0060 * ss(bel_p - .05 * o, bel_p - .20 * o, y) + .0070 * ss(diz + .14 * o, diz - .06 * o, y) + .0150 * np.exp(-((y - paca - .050 * o) / (.032 * o)) ** 2)
    k = ss(paca + .026 * o, paca + .002 * o, y); return (b * (1 - k) + .0040 * k) * o
def alan_p(p): d, _, _ = T.Y.isaretli(p, 8); return Y.smin(d - bol_p(p[:, 1]), T.boru_uzak(p, kopru), .008)
v, f = K.sdf_ag(alan_p, [-.32, paca - .02, -.24], [.32, bel_p + .03, .24], h=.0088, yum=1.3, duz=5)
v, f = K.kes(v, f, bel_p - v[:, 1]); v, f = K.kes(v, f, v[:, 1] - paca); v, f = K.en_buyuk(v, f); v = K.kenar_duz(v, f)
n = K.normaller(v, f); x, y, z = v.T; sg = np.where(x > 0, 1, -1)
lx = x - sg * np.interp(y, [ay, diz, j["LeftUpperLeg"][1]], [abs(j["LeftFoot"][0]), abs(j["LeftLowerLeg"][0]), abs(j["LeftUpperLeg"][0])]); an = np.arctan2(lx * sg, z)
h = .0032 * np.exp(-((y - paca - .048 * o) / (.030 * o)) ** 2) * np.sin(y * 150 / o + 1.4 * np.sin(an * 3 + sg))            # kabaran paçada yatay yığılma
h += .0020 * np.exp(-((y - diz) / (.050 * o)) ** 2) * np.sin(an * 4 + (y - diz) * 70) * ss(.3, -.6, np.cos(an))             # diz arkasında çapraz kat
h += .0012 * ss(kalca - .04 * o, kalca - .20 * o, y) * ss(diz + .25 * o, diz + .10 * o, y) * np.sin(an * 3 + y * 25)              # uylukta uzun dalga
v = K.duzle(v + n * (h * o)[:, None], f, 1)
Wp = K.agirlik(v, f, T.Y, T.W, 16); Wh = np.zeros_like(Wp); Wh[:, bi("Hips")] = 1; k_ = ss(kalca - .03 * o, kalca + .03 * o, v[:, 1])[:, None]; Wp = Wp * (1 - k_) + Wh * k_
pv, pW = v.copy(), Wp; Yp = K.Yuzey(v, f)
V2, F2, src, ast = K.kenarla(v, f, .0030, .010, adim=3); parca("pant", V2, F2, np.where((ast > .6)[:, None], PNT * .78, boya(v, f, PNT, .8, .025, yum=12)[src]), Wp[src]); HED["pant"] = 3600

# ================================================================ 2) BİLEK SARGISI: bilekten pantolonun içine tek parça sarmal bez; her tur alttakinin üst kenarına biner
for sd, y_ in Y.YON.items():
    a, b = j[sd + "LowerLeg"], j[sd + "Foot"]; e = nrm((a - b)[None])[0]                                   # yukarı doğru eksen
    y0, y1 = ay + .034 * o, paca + .018 * o; adim = .0165 * o; tur = (y1 - y0) / adim; NP = int(tur * 40) + 2
    s_ = np.linspace(0, 1, NP); yy = y0 + (y1 - y0) * s_; tt = (yy - b[1]) / (a[1] - b[1]); mer = b + (a - b) * tt[:, None]
    th = 2 * np.pi * tur * s_ * y_; a0 = nrm(np.cross(e, [0, 0, 1.0])[None])[0]; b0 = np.cross(e, a0)
    d = np.cos(th)[:, None] * a0 + np.sin(th)[:, None] * b0; r_, _, _ = T.Y.isin(mer, d, .2); ok = np.isfinite(r_)
    r_ = np.interp(np.arange(NP), np.flatnonzero(ok), r_[ok]); r_ = g1(r_, 3)
    P = mer + d * (r_ + .0022 * o)[:, None]; Tg = nrm(np.gradient(P, axis=0)); Bn = nrm(np.cross(d, Tg)); Bn = np.where((Bn @ e < 0)[:, None], -Bn, Bn)
    en = .0205 * o; kal = .0022; prof = []
    for k in range(10):                                                                                   # kesit: alt kenar dışta (bir önceki turun üstüne biner), üst kenar içte
        q = k / 9; bb = -en / 2 + en * q; prof.append((kal + .0014 * (1 - q), bb))
    for k in range(10): q = 1 - k / 9; bb = -en / 2 + en * q; prof.append((.0014 * (1 - q), bb))
    vv, ff, kn = Y.supur(P, d, Bn, np.array(prof))
    turno = np.floor(tur * s_[kn]); c = BEYAZ[None] * (1 - .045 * (turno % 2))[:, None] * (1 - .10 * ss(.92, 1.0, s_[kn]))[:, None]
    parca("sargi", vv, ff, c)
HED["sargi"] = 6000

# ================================================================ 3) İÇ KAT: koyu zeytin, çeneye dek dik yaka, uzun kol
ic_alt = kalca - .030 * o
def alan_ic(p):
    d, fi, w = T.Y.isaretli(p, 8); kw = T.Y.al(T.kolW, fi, w)
    govde = np.maximum(d - (.0046 + .0024 * kw) * o, p[:, 1] - (ny + .006 * o))
    ek = (.0060 + .0080 * ss(ny, ny + .070 * o, p[:, 1])) * o; tup = np.maximum(boyun_d(p, ek), (ny - .030 * o) - p[:, 1])
    return Y.smin(govde, tup, .010)
v, f = K.sdf_ag(alan_ic, [-.62, ic_alt - .04, -.24], [.62, ny + .11 * o, .24], h=.0088, yum=1.3, duz=5)
yaka_ust = lambda p: ny + (.030 + .040 * ss(.25, -.70, boyun_on(p))) * o                                  # önde çenenin altı, arkada yüksek
v, f = K.kes(v, f, yaka_ust(v) - v[:, 1]); v, f = K.kes(v, f, v[:, 1] - ic_alt)
for sd, y_ in Y.YON.items(): t, r = kol_eks(v, sd); v, f = K.kes(v, f, np.where((v[:, 0] * y_ > .10) & (np.linalg.norm(r, axis=1) < .10), (1.95 - t) * .2, .05))
v, f = K.en_buyuk(v, f); v = K.kenar_duz(v, f, sig=.008)
n = K.normaller(v, f); h = np.zeros(len(v))
for sd, y_ in Y.YON.items():
    t, r = kol_eks(v, sd); m = (v[:, 0] * y_ > .10); ka = np.arctan2(r[:, 1], r[:, 2])
    h += m * (.0018 * np.exp(-((t - 1.0) / .10) ** 2) * np.sin(ka * 6) + .0012 * ss(1.55, 1.85, t) * np.sin(t * 40 + ka * 2))  # dirsek içi + bilekte yığılma
h += .0010 * ss(ny + .010 * o, ny + .050 * o, v[:, 1]) * np.sin(np.arctan2(v[:, 0], v[:, 2] - zn) * 9)                         # yakada yumuşak dikey kırışık
v = K.duzle(v + n * (h * o)[:, None], f, 1)
Wi = K.agirlik(v, f, T.Y, T.W, 10); th_ = ss(ny - .010 * o, ny + .050 * o, v[:, 1])[:, None]; Wn = np.zeros_like(Wi); Wn[:, bi("Neck")] = .65; Wn[:, bi("UpperChest")] = .35; Wi = Wi * (1 - th_) + Wn * th_
iv, iW = v.copy(), Wi
V2, F2, src, ast = K.kenarla(v, f, .0030, .009, adim=3); parca("ic", V2, F2, np.where((ast > .6)[:, None], ZEY * .62, boya(v, f, ZEY, .8, .02, yum=10)[src]), Wi[src]); HED["ic"] = 3400

# ================================================================ 4) PALTO: göğüsten aşağı gövdeyi sarmaz, düz düşüp A biçiminde açılır (kaynakta kutu gibi geniş); çan kollu; önü açık
et = diz + .17 * (kalca - diz); zh = j["Hips"][2]
HY = np.linspace(et - .06 * o, ustg + .03 * o, 48); HK = []
for yy in HY:                                                                                             # her yükseklikte gövde (bacaklar dahil, kollar hariç) dış sınırı
    m = (np.abs(T.v[:, 1] - yy) < .008 * o) & (T.kolW < .08) & (np.abs(T.v[:, 0]) < .34)
    q = T.v[m]; HK.append((np.percentile(np.abs(q[:, 0]), 99), np.percentile(q[:, 2], 99), np.percentile(q[:, 2], 1)) if m.sum() > 8 else (np.nan,) * 3)
HK = np.array(HK)
for c in range(3): ok = np.isfinite(HK[:, c]); HK[:, c] = np.interp(HY, HY[ok], HK[ok, c])
HK = HK[::-1]; HK[:, 0] = np.maximum.accumulate(HK[:, 0]); HK[:, 1] = np.maximum.accumulate(HK[:, 1]); HK[:, 2] = np.minimum.accumulate(HK[:, 2]); HK = HK[::-1]   # göğüsten aşağı hiç daralmaz
fl = np.maximum(kalca + .06 * o - HY, 0)
HK[:, 0] += .024 * o + .19 * fl; HK[:, 1] += .022 * o + .085 * fl; HK[:, 2] -= .026 * o + .125 * fl                                         # bol + A açılımı (arkası biraz fazla)
HK = g1(HK, 2.0, axis=0, mode="nearest"); print("palto kabı: göğüs yarı en %.3f, etek yarı en %.3f" % (HK[-3, 0], HK[0, 0]))
def kap_d(p):
    X, ZF, ZB = (np.interp(p[:, 1], HY, HK[:, c]) for c in range(3)); zc = (ZF + ZB) / 2; Zr = (ZF - ZB) / 2; q = 2.6
    k = (np.abs(p[:, 0] / X) ** q + np.abs((p[:, 2] - zc) / Zr) ** q) ** (1 / q); return np.maximum((k - 1) * np.minimum(X, Zr), p[:, 1] - HY[-1])
def kol_r(t, r):
    da = np.linalg.norm(r, axis=1); alt = np.clip(-r[:, 1] / np.maximum(da, 1e-6), 0, 1)
    return (.054 + .012 * ss(.15, 1.0, t) + .034 * ss(1.0, 1.90, t) ** 1.3 + .016 * alt ** 2 * ss(.6, 1.8, t)) * o                     # omuzdan bileğe genişleyen çan, altı sarkık
def palto_terim(p):
    d, fi, w = T.Y.isaretli(p, 8); kw = T.Y.al(T.kolW, fi, w)
    govde = d - (.0200 - .0115 * ss(ustg + .05 * o, ny - .01 * o, p[:, 1])) * o + .5 * ss(.45, .75, kw)          # boyna doğru iç kata yaklaşır                                                         # omuz ve yaka: gövdeye 2 cm pay (kolda kol borusu alır)
    gv = Y.smin(govde, kap_d(p), .035); kol = np.full(len(p), 9.0)
    for sd, y_ in Y.YON.items():
        t, r = kol_eks(p, sd); k_ = np.linalg.norm(r, axis=1) - kol_r(t, r); k_ = np.maximum(k_, (t - 1.93) * .3); kol = np.minimum(kol, np.where(p[:, 0] * y_ > .03, k_, 9.0))
    return gv, kol
def alan_pa(p): gv, kl = palto_terim(p); return Y.smin(gv, kl, .022)
v, f = K.sdf_ag(alan_pa, [-.70, et - .05, -.40], [.70, ny + .05 * o, .36], h=.0090, yum=1.3, duz=6)
yk = lambda p: ny - .004 * o + .34 * np.maximum(zn - .02 - p[:, 2], 0)
v, f = K.kes(v, f, np.maximum(boyun_d(v, .019 * o), (ny - .045 * o) - v[:, 1])); v, f = K.kes(v, f, yk(v) - v[:, 1])                     # geniş boyun ağzı: iç katın dik yakası görünür
ac = lambda y: (.008 + .010 * ss(ustg, kalca, y) + .030 * ss(kalca, et, y) ** 1.3) * o                                                     # önü açık: göğüste bitişik, aşağı doğru aralanır
v, f = K.kes(v, f, np.maximum(np.abs(v[:, 0]) - ac(v[:, 1]), (zg - v[:, 2]) * .3))
v, f = K.kes(v, f, v[:, 1] - et + .014 * o * np.maximum(-np.cos(np.arctan2(v[:, 0], v[:, 2] - zh)), 0) ** 1.5)                           # etek ucu (arkası biraz uzun)
for sd, y_ in Y.YON.items():
    gv, kl = palto_terim(v); kolda = ss(-.004, .006, gv - kl); t, r = kol_eks(v, sd)
    v, f = K.kes(v, f, np.where((v[:, 0] * y_ > .10) & (kolda > .5) & (np.linalg.norm(r, axis=1) < .16), (1.90 - t) * .2, .05))
v, f = K.en_buyuk(v, f); v = K.kenar_duz(v, f, sig=.008)
n = K.normaller(v, f); gv, kl = palto_terim(v); kolda = ss(-.004, .006, gv - kl); x, y, z = v.T; an = np.arctan2(x, z - zh)
h = .0045 * ss(kalca + .04 * o, et, y) ** 1.1 * (np.sin(an * 6 + 1.1 * np.sin(an * 2)) * .7 + np.sin(an * 11 + .4) * .3) * (1 - kolda)             # etekte dikey katlar
h += .0016 * ss(gogus + .02 * o, kalca, y) * ss(et, kalca, y) * np.sin(an * 4 + .8) * (1 - kolda)                                                  # göğüsten düşen uzun yumuşak kat
for sd, y_ in Y.YON.items():
    t, r = kol_eks(v, sd); ka = np.arctan2(r[:, 1], r[:, 2]); m = kolda * (x * y_ > .05)
    h += m * (.0030 * ss(1.2, 1.8, t) * np.sin(ka * 4 + t * 3 + 1.0) + .0022 * np.exp(-((t - 1.0) / .14) ** 2) * np.sin(ka * 5 + 1.0) + .0016 * ss(.2, .6, t) * ss(1.0, .6, t) * np.sin(ka * 3))
v = K.duzle(v + n * (h * o)[:, None], f, 2)
W0 = K.agirlik(v, f, T.Y, T.W, 30); y = v[:, 1]
tt = np.clip((kalca - y) / max(.05, kalca - et), 0, 1); wl = np.minimum(tt * 1.4, 1) * (.50 + .30 * ss(.05, .14, np.abs(v[:, 0]))); sgx = ss(-.09, .09, v[:, 0])
H = np.zeros_like(W0); H[:, bi("Hips")] = 1 - wl; H[:, bi("LeftUpperLeg")] = wl * sgx; H[:, bi("RightUpperLeg")] = wl * (1 - sgx)
km = (ss(kalca + .02 * o, kalca - .16 * o, y) * (1 - kolda))[:, None]; W0 = W0 * (1 - km) + H * km
for sd, y_ in Y.YON.items():
    t, r = kol_eks(v, sd); b_ = kolda * ss(.20, .50, t) * (v[:, 0] * y_ > .04); m = b_ > 1e-3
    if not m.any(): continue
    Hk = np.zeros((m.sum(), W0.shape[1])); tq = t[m]; Hk[:, bi(sd + "UpperArm")] = 1 - ss(.75, 1.25, tq); Hk[:, bi(sd + "LowerArm")] = ss(.75, 1.25, tq) * (1 - .25 * ss(1.70, 1.92, tq)); Hk[:, bi(sd + "Hand")] = .25 * ss(1.70, 1.92, tq)
    W0[m] = W0[m] * (1 - b_[m, None]) + Hk * b_[m, None]
kv, kW, kf = v.copy(), W0, f.copy(); Yc = K.Yuzey(v, f)
V2, F2, src, ast = K.kenarla(v, f, .0046, .036, adim=3); parca("palto", V2, F2, np.where((ast > .6)[:, None], YESIL * .80, boya(v, f, YESIL, .45, .016, yum=14)[src]), W0[src]); HED["palto"] = 9000
print("palto köşe", len(v), "kenar döngüleri", sorted([len(l) for l in K.donguler(f)])[::-1][:6])

# ================================================================ 5) ön kenarlarda fermuar bandı: kenarın üstüne oturan açık renk şerit (kaynakta tek açık çizgi)
Lk = max(K.donguler(kf), key=len); PL = kv[Lk]; m_ = (PL[:, 2] > zg) & (np.abs(PL[:, 0]) < .09 * o) & (PL[:, 1] > et + .012 * o) & (PL[:, 1] < ny - .050 * o)
for sgn in (1, -1):
    Q = PL[m_ & (PL[:, 0] * sgn > 0)]
    if len(Q) < 10: print("FERMUAR YOK", sgn); continue
    Q = Q[np.argsort(Q[:, 1])]; Q = Y.yumusat(Y.yeniden(Q, 200), 2.0); Qi = Q + np.array([sgn * .0030 * o, 0, 0]); q_, _ = At.at(Yc, Qi, ON, .15)
    vv, ff, _ = Y.serit(Yc, Y.yumusat(q_, 1.5), .0056 * o, .0010, yuk=.0007, yum=1.5, adim=.005); parca("cizgi", vv, ff, boya(vv, ff, BIYE, .4, .01, yum=2), agir_kopya(vv, kv, kW))
HED["cizgi"] = 1000

# ================================================================ 6) yan cepler: eğik dikdörtgen kapak (paltonun yüzeyine oturan ızgara, kıvrık kenarlı) + altında koyu cep ağzı
def yuzey_yama(Yz, c0, n0, X, Yy, bx, by, sdf, yuk, N=36):
    u = np.linspace(-1.12, 1.12, N); U, Wq = np.meshgrid(u, u); uv = np.c_[U.ravel(), Wq.ravel()]
    q, nn = At.at(Yz, c0 + uv[:, :1] * X * bx + uv[:, 1:] * Yy * by, n0, .05); nn = disari(nn, n0); vd = q + nn * yuk
    I_, J_ = np.meshgrid(np.arange(N - 1), np.arange(N - 1), indexing="ij"); a_ = (I_ * N + J_).ravel(); F = np.concatenate([np.stack([a_, a_ + 1, a_ + N + 1], 1), np.stack([a_, a_ + N + 1, a_ + N], 1)])
    if (K.normaller(vd, F) * n0).sum() < 0: F = F[:, ::-1]
    vv, ff = K.kes(vd, F, -sdf(uv[:, 0], uv[:, 1])); uq, F2 = np.unique(ff, return_inverse=True); return vv[uq], F2.reshape(-1, 3)
dik = lambda r_: (lambda u, w: np.maximum(np.abs(u) - 1, np.abs(w) - 1) + r_ * 0)
for sgn in (1, -1):
    q, nq = At.at(Yc, np.array([[sgn * .128 * o, kalca - .055 * o, zh]]), ON, .5); c0 = q[0]; n0 = disari(nq, ON)[0]                  # cebin yeri önden dik ışınla
    X0 = nrm(np.cross(UP, n0)[None])[0]; X0 = X0 * np.sign(X0[0] * sgn + 1e-9); aci = np.radians(-13 * 1); Xf = X0 * np.cos(aci) + UP * np.sin(aci); Yf = nrm(np.cross(n0, Xf)[None])[0]
    Wc0 = agir_kopya(c0[None], kv, kW)
    vv, ff = yuzey_yama(Yc, c0 - Yf * .019 * o, n0, Xf, Yf, .044 * o, .0030 * o, dik(0), .0010); parca("cep", vv, ff, ZEY * .85, np.repeat(Wc0, len(vv), 0))
    vv, ff = yuzey_yama(Yc, c0, n0, Xf, Yf, .046 * o, .016 * o, dik(0), .0022); V2, F2, src, ast = K.kenarla(vv, ff, .0024, .004, adim=3)
    parca("cep", V2, F2, np.where((ast > .6)[:, None], YESIL * .70, boya(vv, ff, YESIL * .97, .4, .015, yum=2)[src]), np.repeat(Wc0, len(V2), 0))
HED["cep"] = 900

# ================================================================ 7) kol ucunun dış yüzünde tokalı kısa sekme (kaynakta kolu saran halka değil, tek kayış parçası)
for sd, y_ in Y.YON.items():
    b_, c_ = j[sd + "LowerArm"], j[sd + "Hand"]; e_ = nrm((c_ - b_)[None])[0]; mer = b_ + (c_ - b_) * .80
    dis = nrm(np.array([y_ * .55, .80, .10])); dis = nrm((dis - e_ * (dis @ e_))[None])[0]; q, nq = At.at(Yc, (mer + dis * .25)[None], dis, .3); c0 = q[0]; n0 = disari(nq, dis)[0]
    Xs = nrm(np.cross(e_, n0)[None])[0]; Ys = nrm(np.cross(n0, Xs)[None])[0]; Wt = agir_kopya(c0[None], kv, kW)
    vv, ff = yuzey_yama(Yc, c0, n0, Xs, Ys, .034 * o, .0062 * o, dik(0), .0016, N=40); V2, F2, src, ast = K.kenarla(vv, ff, .0016, .002, adim=2)
    parca("kemer", V2, F2, np.where((ast > .6)[:, None], YESIL * .55, boya(vv, ff, YESIL * .80, .5, .02, yum=2)[src]), np.repeat(Wt, len(V2), 0))
    pk = c0 + Xs * .026 * o
    vv, ff = Y.kutu(pk + n0 * .0040, Xs, Ys, n0, .0062 * o, .0085 * o, .0012, .0007); parca("toka", vv, ff, METAL * .80, np.repeat(Wt, len(vv), 0))
    vv, ff = Y.kutu(pk + n0 * .0054, Xs, Ys, n0, .0034 * o, .0058 * o, .0009, .0005); parca("toka", vv, ff, YESIL * .62, np.repeat(Wt, len(vv), 0))
HED["kemer"] = 700; HED["toka"] = 200

# ================================================================ 8) İNDİRİLMİŞ KAPÜŞON: boyun ağzının arkasından sırta düşen yassı kese, ortası dikişli
qh, _ = At.at(Yc, np.array([[0, ny - .100 * o, zh - .30]]), -ON, .5); zbk = qh[0, 2]
isaret = np.sign(Yc.isaretli(qh + np.array([0, 0, -.05]), 8)[0][0]) or 1.0                                 # paltonun dışı artı olsun
ch = np.array([0, ny - .100 * o, zbk - .004 * o]); rh = np.array([.118, .108, .040]) * o
def elps(p, r): k = np.linalg.norm((p - ch) / r, axis=1); return (k - 1) * r.min()
def alan_h(p):
    dc = isaret * Yc.isaretli(p, 8)[0]; ust = (yk(p) - .004 * o) - p[:, 1]
    olk = .012 * o * np.exp(-((p[:, 1] - (ch[1] + rh[1] * .55)) / (.016 * o)) ** 2) * ss(.8, .2, np.abs(p[:, 0]) / rh[0])   # katlanmış ağzın oluğu
    return np.maximum.reduce([elps(p, rh) + olk, .0030 - dc, -ust])
v, f = K.sdf_ag(alan_h, [-.18, ch[1] - .14, zbk - .10], [.18, ny + .06 * o, zbk + .05], h=.0036, yum=.7, duz=4)
print("kapüşon köşe", len(v))
v, f = K.en_buyuk(v, f); v = K.kenar_duz(v, f, sig=.004)
n = K.normaller(v, f); v = K.duzle(v + n * (.0018 * o * np.sin(v[:, 0] * 70 / o + np.sin(v[:, 1] * 50) * 1.5) * ss(ny - .03 * o, ch[1] - .06 * o, v[:, 1]))[:, None], f, 1)
Wh_ = agir_kopya(v, kv, kW); parca("kapus", v, f, boya(v, f, YESIL * .98, .9, .03, yum=6), Wh_); Yh = K.Yuzey(v, f)
yy_ = np.linspace(ch[1] - rh[1] * .85, min(yk(np.array([[0, 0, zbk]]))[0] - .006 * o, ch[1] + rh[1] * .70), 60); qd, _ = At.at(Yh, np.c_[np.zeros(60), yy_, np.full(60, zbk - .30)], -ON, .4)
vv, ff, _ = Y.serit(Yh, Y.yumusat(qd, 1.5), .0028 * o, .0008, yuk=.0006, yum=1.0, adim=.006); parca("dikis", vv, ff, YESIL * .64, agir_kopya(vv, v, Wh_)); HED["kapus"] = 2600; HED["dikis"] = 300

# ================================================================ 9) ETEK PARÇASI: belden dize inen ön parça (kaynakta paltonun önünden görünür); pantolona değdiği yerden dışarı itilir
y_top, hem = kalca + .015 * o, diz - .020 * o; NYe, NAe = 44, 52
def dis_r(yy, aa, zc):
    d = np.stack([np.sin(aa), 0 * aa, np.cos(aa)], 1); O = np.c_[np.zeros(len(aa)), np.full(len(aa), yy), np.full(len(aa), zc)] + d * .45; t = Yp.isin(O, -d, .45)[0]; return .45 - t
isp = np.sign(Yp.isaretli(np.array([[0, kalca, zh + .30]]), 8)[0][0]) or 1.0
for ca in (0.0,):                                                                       # kaynakta yalnız önde (arkayı palto örter)
    aa = ca + np.linspace(-.86, .86, NAe)
    rt = dis_r(y_top, aa, zh); rt = np.interp(aa, aa[np.isfinite(rt)], rt[np.isfinite(rt)]) + .0060 * o
    rb = dis_r(hem + .05 * o, aa, zh); okb = np.isfinite(rb); rb = np.interp(aa, aa[okb], rb[okb]) if okb.sum() > 4 else rt * 1.1
    rb = np.maximum(rb + .012 * o, rt * 1.06); rb = np.maximum(rb, g1(rb, 6, mode="nearest")); rb = g1(rb, 3, mode="nearest")
    s_ = np.linspace(0, 1, NYe)[:, None]; R = rt[None] + (rb - rt)[None] * s_ ** .85 + .0024 * o * s_ * np.cos(aa * 9 + .6)[None]
    V = np.stack([np.sin(aa)[None] * R, np.repeat((y_top + (hem - y_top) * s_), NAe, 1), zh + np.cos(aa)[None] * R], 2).reshape(-1, 3)
    for _ in range(3):                                                                                     # pantolondan en az 7 mm dışarı
        dp = isp * Yp.isaretli(V, 8)[0]; rad = nrm(np.c_[V[:, 0], 0 * V[:, 0], V[:, 2] - zh]); V = V + rad * np.maximum(.0070 * o - dp, 0)[:, None]
        Vg = V.reshape(NYe, NAe, 3); Vg = g1(Vg, .8, axis=1, mode="nearest"); V = Vg.reshape(-1, 3)
    I_, J_ = np.meshgrid(np.arange(NYe - 1), np.arange(NAe - 1), indexing="ij"); a_ = (I_ * NAe + J_).ravel(); F = np.concatenate([np.stack([a_, a_ + 1, a_ + NAe + 1], 1), np.stack([a_, a_ + NAe + 1, a_ + NAe], 1)])
    if np.einsum("ij,ij->i", K.normaller(V, F), np.c_[V[:, 0], 0 * V[:, 1], V[:, 2] - zh]).mean() < 0: F = F[:, ::-1]
    We = agir_kopya(V, kv, kW); kq = ss(y_top, y_top - .05 * o, V[:, 1])[:, None]; Hh = np.zeros_like(We); Hh[:, bi("Hips")] = 1; We = We * kq + Hh * (1 - kq)   # paltoyla birlikte yürür
    V2, F2, src, ast = K.cift_yuz(V, F, .0026, 1.3, 4); parca("hakama", V2, F2, np.where((ast > .6)[:, None], ETK * .62, boya(V, F, ETK, .7, .025, yum=5)[src]), We[src])
HED["hakama"] = 3400

# ================================================================ 10) iç katın paltonun örttüğü yeri kesilir: kalan yalnız ön açıklık şeridi, dik yaka ve bileğe yakın kol
for p_ in [p_ for p_ in T.parca if p_["ad"] == "ic"]:
    qv = p_["v"]; kol_m = np.zeros(len(qv), bool); kol_t = np.zeros(len(qv))
    for sd, y_ in Y.YON.items(): t, r = kol_eks(qv, sd); mm = (qv[:, 0] * y_ > .11) & (np.linalg.norm(r, axis=1) < .10) & (t > .45); kol_m |= mm            # omuz başı gövde gibi; kol_t = np.where(mm, t, kol_t)
    kal = np.where(kol_m, kol_t > 1.40, ((np.abs(qv[:, 0]) < ac(qv[:, 1]) + .050 * o) & (qv[:, 2] > zg)) | ((qv[:, 1] > gogus + .045 * o) & (qv[:, 2] > zn - .02)) | (qv[:, 1] > ny - .030 * o))   # önde üst göğüs + her yanda yaka kalır (sırtı palto ve kapüşon örter)
    fk = p_["f"][kal[p_["f"]].any(1)]; u_, inv_ = np.unique(fk, return_inverse=True)
    p_["v"], p_["f"], p_["c"], p_["W"] = qv[u_], inv_.reshape(-1, 3), p_["c"][u_], p_["W"][u_]
    if p_.get("n") is not None: p_["n"] = p_["n"][u_]
    print("iç kat örtülen yeri kesildi: kalan köşe", len(u_), "/", len(qv))

# ================================================================ 11) sırtta sol yanda kapaklı koyu kahve torba (kaynakta paltonun üstünde, arkada): yuvarlak köşeli gövde + üstten inen kapak
KH = np.array([.330, .255, .175]); dk = nrm(np.array([-.75, 0, -1.0])); q, nq = At.at(Yc, np.array([[-.150 * o, kalca - .010 * o, zh]]), dk, .5); c0 = q[0]; n0 = disari(nq, dk)[0]
Xb = nrm(np.cross(UP, n0)[None])[0]; Yb = nrm(np.cross(n0, Xb)[None])[0]; ab, bb, cb_ = .056 * o, .066 * o, .030 * o; cb = c0 + n0 * (cb_ * .80)
def alan_k(p):
    l = p - cb; u, w, z_ = l @ Xb, l @ Yb, l @ n0; zz = z_ / cb_ * (1 + .25 * (w / bb))                   # altı dolgun
    k = (np.abs(u / ab) ** 4 + np.abs(w / bb) ** 4) ** .25; return np.maximum(np.sqrt(np.maximum(k, 0) ** 2 + np.minimum(zz, 0) ** 2 * 0 + np.maximum(zz, 0) ** 2) - 1, -zz - .9) * cb_
v, f = K.sdf_ag(alan_k, cb - .10 * o, cb + .10 * o, h=.0030, yum=1.0, duz=3); v, f = K.en_buyuk(v, f)
Wb_ = np.repeat(agir_kopya(c0[None], kv, kW), len(v), 0); parca("kese", v, f, boya(v, f, KH, .8, .03, yum=4), Wb_); Yk2 = K.Yuzey(v, f)
vv, ff = yuzey_yama(Yk2, cb + Yb * .030 * o + n0 * cb_, n0, Xb, Yb, .060 * o, .040 * o, lambda u, w: np.maximum(np.abs(u) - 1, np.abs(w) - 1 + .40 * (1 - np.abs(u)) ** 2 * (w < 0)), .0018, N=44)
V2, F2, src, ast = K.kenarla(vv, ff, .0018, .003, adim=2); parca("kese", V2, F2, np.where((ast > .6)[:, None], KH * .55, boya(vv, ff, KH * .84, .5, .02, yum=2)[src]), np.repeat(Wb_[:1], len(V2), 0))
qk = cb + n0 * (cb_ * 1.05) - Yb * .006 * o; vv, ff = Y.kutu(qk, Xb, Yb, n0, .0060 * o, .0070 * o, .0016, .0010); parca("toka", vv, ff, METAL * .7, np.repeat(Wb_[:1], len(vv), 0))
HED["kese"] = 1100

ag = {}
for p in T.parca:
    if not np.isfinite(p["v"]).all(): print("SONLU DEĞİL", p["ad"])
    ag[p["ad"]] = ag.get(p["ad"], 0) + len(p["f"])
print("set_aburame üçgen", sum(ag.values()), sorted(ag.items(), key=lambda q: -q[1])); T.sade(HED)
os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); T.yaz("set_aburame_" + g, "ozgun"); print("BITTI set_aburame", g)
