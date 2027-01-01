"""set_akatsuki v3: Akatsuki cübbesi ANİMEDEN, EN BAŞTAN (2026-12-27; v1 "çöp", v2 "arkadan garip" diye reddedildi).
Kaynak (ortak tasarım): refs/akatsuki/arka/Konan_full.png (tam boy ön, en net), refs/akatsuki/arka/Kurenai_and_Asuma_stop_Akatsuki.png (Itachi + Kisame ARKADAN),
refs/akatsuki/Akatsuki__Jūzō_And_Itachi.png, Akatsuki__Hidan_and_Kakuzu.png, Akatsuki__Akatsuki_revived.png (kapalı yaka + ön çizgi), Akatsuki__Akatsuki_original.png (bulut).
Tasarım: omuzdan aşağı DÜZ, kutu gibi inen, hafif A açılan siyah cübbe (belde daralma yok); baldır ortasında biter, önde uyluk ortasından aşağı yarık açılır,
etek ucu yarığa doğru kıvrılır, içi kırmızı astar; kollar omuzdan bileğe çan gibi genişler, ağızları büyük ve içi kırmızı; yaka cübbenin devamı, kapalı,
çeneye kadar huni; önde yaka tepesinden yarığa tek kırmızı çizgi; bulutlar: göğüste büyük, etekte iki yanda, sırtın üstünde büyük, sırtta etek ucunda, kol ağzı yakınında.
Yapım: gövde = düşen boru (yalnız gövde kesitinden) + kollar = kol ekseni çevresinde açılan koni (gövdeden ayrı tanım, birleşim yumuşak); benzetim YOK
(A duruşunda sarkan kol oyun duruşunda perde gibi yığılıyordu), kumaş kıvrımı elle; kol kumaşı yalnız kol kemiklerine.
python y_akatsuki_s.py <m|f>  → _tmp/kiyafet_bl/ozgun/set_akatsuki_<g>.bin   sonra oz_bitir.py + ayak_bak.py"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, kit as K, yeni as Y, takim as TK
from kit import ss, nrm
from scipy.ndimage import gaussian_filter1d as g1
g = sys.argv[1] if len(sys.argv) > 1 else "m"; T = Y.Terzi("akatsuki", g); o = T.o; j = T.j; AD = T.P.ad; bi = AD.index
UP = np.array([0, 1.0, 0])
SIYAH = np.array([.075, .073, .086]); KIRMIZI = np.array([.56, .075, .085]); KIRK = np.array([.34, .04, .05]); BEYAZ = np.array([.90, .88, .84])
ICLIK = np.array([.30, .30, .33]); PANT = np.array([.13, .14, .19]); TOZ = np.array([.80, .80, .79])
boya = lambda v, f, c, cu=.9, le=.03, ol=.16, yum=8, e0=.0016: TK.boya(v, f, c, cukur=cu, leke=le, olcek=ol, yum=yum, e0=e0)[:, :3]
HED = {}; carp = []
kalca = j["Hips"][1]; ay = j["LeftFoot"][1]; diz = j["LeftLowerLeg"][1]; nk = j["Neck"]; boyun = nk[1]; gogus = j["UpperChest"][1]
et = ay + .200 * o                                                                                 # etek ucu: baldır ortası (Konan)
yarik = diz + .140 * o                                                                             # önde yarığın başladığı yer: uyluk ortası


def giy(ad, vv, ff, cc, kv, kW, n=None): return T.ekle(ad, vv, ff, cc, Y.agirlik_kop(T, vv, kv, kW), n)


# ================================================================ boğazlı içlik (görünmez, cübbeye taban)
v, f = K.sdf_ag(lambda p: T.Y.isaretli(p, 8)[0] - .0042 * o, [-.26, kalca - .06, -.2], [.26, boyun + .07 * o, .2], h=.0105, yum=1.1, duz=4)
v, f = K.kes(v, f, boyun + .030 * o - v[:, 1]); _, fi, w = T.Y.isaretli(v, 8); kw = T.Y.al(T.kolW, fi, w)
v, f = K.kes(v, f, np.where(kw > .35, (1.55 - np.maximum(T.kol_t(v, "Left")[0] * (v[:, 0] > 0), T.kol_t(v, "Right")[0] * (v[:, 0] < 0))) * .2, .05))
v, f = K.kes(v, f, v[:, 1] - kalca + .030 * o); v, f = K.en_buyuk(v, f); v = K.kenar_duz(v, f)
T.ekle("ic", v, f, boya(v, f, ICLIK, .4), K.agirlik(v, f, T.Y, T.W, 12)); carp.append((v, f)); HED["ic"] = 1800

# ================================================================ koyu pantolon (yarıktan görünür)
bel = kalca + .045 * o
kb = T.govde_boru(j["LeftUpperLeg"][1] - .01, bel + .02, lambda y, A: .0080 * o, sark=.06)
def alan_p(p):
    d, fi, w = T.Y.isaretli(p, 8); y = p[:, 1]; return Y.smin(d - (.0078 + .004 * ss(kalca, diz, y)) * o, T.boru_uzak(p, kb), .008)
v, f = K.sdf_ag(alan_p, [-.27, ay - .02, -.2], [.27, bel + .03, .2], h=.0100, yum=1.3, duz=5); v, f = K.kes(v, f, bel - v[:, 1]); v, f = K.kes(v, f, v[:, 1] - ay - .060 * o); v, f = K.en_buyuk(v, f); v = K.kenar_duz(v, f)
T.ekle("pant", v, f, boya(v, f, PANT, .45), K.agirlik(v, f, T.Y, T.W, 16)); carp.append((v, f)); HED["pant"] = 2400

# ================================================================ açık gri tozluk (diz altı → bilek; Itachi / Kisame)
def alan_t(p): d, fi, w = T.Y.isaretli(p, 8); y = p[:, 1]; return d - (.0130 + .0030 * ss(ay + .10, ay + .02, y)) * o
v, f = K.sdf_ag(alan_t, [-.24, ay - .03, -.2], [.24, diz + .02, .2], h=.0090, yum=1.2, duz=5)
v, f = K.kes(v, f, diz - .055 * o - v[:, 1]); v, f = K.kes(v, f, v[:, 1] - ay - .018 * o); v = K.kenar_duz(v, f)
Wt = K.agirlik(v, f, T.Y, T.W, 4); T.ekle("tozluk", v, f, boya(v, f, TOZ, .5), Wt); HED["tozluk"] = 1600
for l in K.donguler(f):
    if len(l) < 16: continue
    P = v[l]; ust = P[:, 1].mean() > diz - .12 * o; P = Y.yumusat(Y.yeniden(P, 56, True), 1.5, True); N = nrm((P - P.mean(0)) * [1, 0, 1])
    vv, ff, _ = Y.supur(P + (UP * .004 if ust else -UP * .001), N, np.tile(-UP, (56, 1)), Y.yuvar(.0060, (.018 if ust else .010) * o, .0026) - [.0030, .002], True); giy("tozluk_agiz", vv, ff, TOZ * (.92 if ust else .88), v, Wt); HED["tozluk_agiz"] = 300

# ================================================================ CÜBBE
# gövde: yalnız gövde kesitinden düşen boru; göğüsten aşağı düz (sark küçük), etekte hafif A
B = T.govde_boru(et - .04, boyun - .02 * o, lambda y, A: (.020 + .006 * ss(boyun - .10 * o, gogus, y) + .085 * ss(gogus, et, y) * (.85 + .15 * np.cos(A) ** 2)) * o, sark=.04)
BIL = 2.04                                                                                         # kol ağzı bileği biraz geçer
def kol_r(t): return (.046 + .052 * ss(.30, 2.05, t) ** 1.6) * o                                   # omuzda dar, bileğe doğru çan gibi açılır
def kol_tmax(p): return np.maximum(T.kol_t(p, "Left")[0] * (p[:, 0] > 0), T.kol_t(p, "Right")[0] * (p[:, 0] < 0))
def terimler(p):
    d, fi, w = T.Y.isaretli(p, 8); kw = T.Y.al(T.kolW, fi, w); govde = Y.smin(d - .013 * o, T.boru_uzak(p, B), .014)
    govde = np.where((kw > .5) & (kol_tmax(p) > BIL + .03), np.maximum(govde, .02), govde)          # elin ötesi boş
    kol = np.full(len(p), 9.0)
    for sd, y_ in Y.YON.items():
        t, da = T.kol_t(p, sd); k_ = np.where((p[:, 0] * y_ > .04) & (t > .05), da - kol_r(t), 9.0); k_ = np.where(t > BIL + .05, np.maximum(k_, .02), k_); kol = np.minimum(kol, k_)
    return govde, kol
def alan(p): gv, kl = terimler(p); return Y.smin(gv, kl, .020)
v, f = K.sdf_ag(alan, [-.75, et - .06, -.40], [.75, 1.42 * o, .40], h=.0090, yum=1.5, duz=6)
yk = boyun - .012 * o; yaka = lambda p: (yk - p[:, 1]) - .45 * (p[:, 2] - nk[2])                 # yaka ağzı: arkada yüksek, önde alçak
def yar(p):
    """önde uyluk ortasından aşağı yarık: tepesi yuvarlak, aşağı açılır"""
    y = p[:, 1]; w = (.013 * np.sqrt(np.clip((yarik - y) / (.025 * o), 0, 1)) + .050 * ss(yarik, et, y) ** .8) * o
    return np.where((p[:, 2] > 0) & (y < yarik), np.abs(p[:, 0]) - w, .05)
etk = lambda p: p[:, 1] - et - .055 * o * np.exp(-(p[:, 0] / (.075 * o)) ** 2) * ss(0, .06, p[:, 2])   # etek ucu yarığa doğru kıvrılır (Konan)
v, f = K.kes(v, f, yaka(v)); v, f = K.kes(v, f, etk(v)); v, f = K.kes(v, f, yar(v))
for sd, y_ in Y.YON.items(): t, d = T.kol_t(v, sd); v, f = K.kes(v, f, np.where((v[:, 0] * y_ > .1) & (d < .30), (BIL - t) * .2, .05))
v, f = K.en_buyuk(v, f); v = K.kenar_duz(v, f, sig=.008)
# kumaş kıvrımı: etekte geniş dikey katlar, kolda dirsek altı yumuşak katlar (benzetim yerine)
n = K.normaller(v, f); x, y, z = v.T; an = np.arctan2(x, z); gv, kl = terimler(v); kolda = ss(-.004, .006, gv - kl)
etek_k = .0055 * o * ss(gogus - .05 * o, et, y) ** 1.3 * (np.sin(an * 9 + 1.3 * np.sin(an * 3)) * .7 + np.sin(an * 14 + .7) * .3) * (1 - kolda)
kt = np.where(x > 0, T.kol_t(v, "Left")[0], T.kol_t(v, "Right")[0]); ka = np.arctan2(z, np.abs(x) - .3)
kol_k = .0030 * o * ss(1.0, 1.9, kt) * np.sin(ka * 5 + kt * 3) * kolda
v = K.duzle(v + n * (etek_k + kol_k)[:, None], f, 2)
# ağırlık: gövde bedenden; etek kalçadan aşağı iki uyluğa yumuşak; kol kumaşı YALNIZ kol kemiklerine (kolda = kol terimi baskın)
W0 = K.agirlik(v, f, T.Y, T.W, 30); y = v[:, 1]
tt = np.clip((kalca - y) / max(.05, kalca - et), 0, 1); wl = np.minimum(tt * 1.6, 1) * (.62 + .35 * ss(.045, .115, np.abs(v[:, 0]))); sg = ss(-.075, .075, v[:, 0]); H = np.zeros_like(W0); H[:, bi("Hips")] = 1 - wl; H[:, bi("LeftUpperLeg")] = wl * sg; H[:, bi("RightUpperLeg")] = wl * (1 - sg)
km = (ss(kalca - .08 * o, kalca - .26 * o, y) * (1 - kolda))[:, None]; W0 = W0 * (1 - km) + H * km
for sd, y_ in Y.YON.items():
    t, d = T.kol_t(v, sd); b_ = kolda * ss(.25, .55, t) * (v[:, 0] * y_ > .04); m = b_ > 1e-3
    if not m.any(): continue
    Hk = np.zeros((m.sum(), W0.shape[1])); wq = ss(.80, 1.20, t[m]); Hk[:, bi(sd + "UpperArm")] = 1 - wq; Hk[:, bi(sd + "LowerArm")] = wq; W0[m] = W0[m] * (1 - b_[m, None]) + Hk * b_[m, None]
kv, kW, kf = v.copy(), W0, f; Yc = K.Yuzey(v, f); nv0 = K.normaller(v, f)
V2, F2, src, ast = K.kenarla(v, f, .0050, .055); c = boya(v, f, SIYAH, .30, .010, yum=14)[src]; c = np.where((ast > .6)[:, None], boya(v, f, KIRMIZI, .3)[src] * .85, c); T.ekle("palto", V2, F2, c, W0[src]); HED["palto"] = 9000
# ---- cübbenin ARKADAN örttüğü pantolon silinir: oyun duruşunda kalçada cübbenin içinden taşıyordu (2026-12-27 oyun içi görüntü).
# gövde ekseninden köşeye giden ışın cübbeye çarpıyorsa köşe örtülü; pantolonda yalnız arka yarı (önde yarık koşuda açılır, orası kalır), içlik her yönde (belde taşıyordu)
def arka_pant_sil():
    Yq = K.Yuzey(kv, kf); cz = j["Neck"][2] * .5; sil = 0
    for p in T.parca:
        if p["ad"] not in ("pant", "ic"): continue
        vp = p["v"]; m0 = (vp[:, 1] > et + .03 * o) & ((vp[:, 1] < bel + .07 * o) & (vp[:, 2] < cz) if p["ad"] == "pant" else True); ort = np.zeros(len(vp), bool); I = np.flatnonzero(m0)
        if len(I):
            d = vp[I] - np.c_[np.zeros(len(I)), vp[I, 1], np.full(len(I), cz)]; d[:, 1] = 0; r = np.linalg.norm(d, axis=1); d = d / np.maximum(r, 1e-6)[:, None]
            ort[I] = np.isfinite(Yq.isin(vp[I] + d * .002, d, .12)[0])
        m = ~ort[p["f"]].all(1); sil += int((~m).sum()); k = np.unique(p["f"][m]); yy = np.full(len(vp), -1); yy[k] = np.arange(len(k))
        for q in ("v", "n", "c", "W"):
            if p.get(q) is not None and len(p[q]) == len(vp): p[q] = p[q][k]
        p["f"] = yy[p["f"][m]]
    T.parca[:] = [p for p in T.parca if len(p["f"])]; print("cübbenin örttüğü pantolon (arka) + içlik silindi", sil)
arka_pant_sil()
print("cübbe köşe", len(v), "kenar döngüleri", sorted([len(l) for l in K.donguler(f)])[::-1][:8])

# ---- önde kırmızı çizgi: yaka ağzından yarığın başına (iki yarım şerit ortada birleşir)
for sg_ in (1, -1):
    yy = np.linspace(yarik + .010 * o, yk - .004 * o, 150); O = np.c_[np.full(len(yy), sg_ * .0026 * o), yy, np.full(len(yy), .6)]; t_ = Yc.isin(O, np.tile([0, 0, -1.0], (len(yy), 1)), .9)[0]; ok = np.isfinite(t_) & (.6 - np.nan_to_num(t_, nan=9) > .02)
    if ok.sum() < 20: print("ÖN ÇİZGİ YOK", sg_); continue
    P = O[ok] - np.array([0, 0, 1.0]) * t_[ok][:, None]; vv, ff, _ = Y.serit(Yc, P, .0056 * o, .0024, yuk=.0050, yum=2.0, adim=.008); giy("biye", vv, ff, KIRMIZI, kv, kW); HED["biye"] = 700

# ================================================================ yaka: cübbenin yaka ağzından çıkan kapalı huni, çeneye kadar, uçta hafif dışa; içi kırmızı
na, nh = 96, 12; cen = np.array([nk[0], 0, nk[2] - .006]); y1 = boyun + .078 * o; gap0, gap1 = .040, .19
def isin_r(Yz, A, yy):
    d = np.stack([np.sin(A), 0 * A, np.cos(A)], 1); O = np.c_[cen[0] + 0 * A, np.full(len(A), yy), cen[2] + 0 * A]; t = Yz.isin(O, d, .4)[0]; return np.where(np.isfinite(t), t, np.nan)
nl = max(K.donguler(f), key=lambda l: kv[l][:, 1].mean()); Pn = kv[nl]; an_ = np.arctan2(Pn[:, 0] - cen[0], Pn[:, 2] - cen[2]) % (2 * np.pi); rr = np.hypot(Pn[:, 0] - cen[0], Pn[:, 2] - cen[2]); q_ = np.argsort(an_); an_, rr, yn = an_[q_], rr[q_], Pn[q_, 1]
A0 = np.linspace(gap0, 2 * np.pi - gap0, na); r0 = g1(np.interp(A0, an_, rr, period=2 * np.pi), 2, mode="nearest"); yb = g1(np.interp(A0, an_, yn, period=2 * np.pi), 2, mode="nearest")
rn = np.nanmax(np.stack([isin_r(T.Y, A0, yy) for yy in np.linspace(boyun, y1 - .01 * o, 8)]), 0); rn = np.where(np.isfinite(rn), rn, np.nanmedian(rn)); rn = g1(rn, 3, mode="nearest") + .026 * o
G = []
for k, t in enumerate(np.linspace(0, 1, nh)):
    gp = gap0 + (gap1 - gap0) * t ** 2.2; A = np.linspace(gp, 2 * np.pi - gp, na); s_ = ss(0, .6, t); r = r0 * (1 - s_) + np.maximum(rn, r0 * .82) * s_ + .024 * o * t ** 2.5
    yy = yb - .006 + (y1 - yb + .006) * t; G.append(np.stack([cen[0] + np.sin(A) * r, yy, cen[2] + np.cos(A) * r], 1))
G = np.stack(G, 1); du = np.gradient(G, axis=0); dv = np.gradient(G, axis=1); nn = np.cross(du, dv); dis = (G - cen) * [1, 0, 1]
if (nn * dis).sum() < 0: G = G[::-1]
Wf = np.zeros((1, T.W.shape[1])); Wf[0, bi("UpperChest")] = .50; Wf[0, bi("Neck")] = .35; Wf[0, bi("Chest")] = .15
def yaka_W(q): tv = ss(yb.min() + .004, yb.min() + .045 * o, q[:, 1])[:, None]; return Y.agirlik_kop(T, q, kv, kW) * (1 - tv) + Wf * tv
vv, ff = Y.levha(G, .0055); m = na * nh; c = np.zeros((len(vv), 3)); c[:m] = boya(vv, ff, SIYAH, .3)[:m]; c[m:2 * m] = KIRMIZI * .90; c[2 * m:] = KIRK
T.ekle("yaka", vv, ff, c, yaka_W(vv)); HED["yaka"] = 1800
top = np.concatenate([G[0, :-1], G[:, -1], G[-1, ::-1][1:]]); top = Y.yumusat(Y.yeniden(top, 220), 1.2); Tg = nrm(np.gradient(top, axis=0)); Nn = nrm((top - cen) * [1, 0, 1]); Bb = nrm(np.cross(Tg, Nn))
vv, ff, _ = Y.supur(top, Nn, Bb, Y.yuvar(.0036, .0036, .0014) - .0018); T.ekle("yakab", vv, ff, KIRMIZI * .85, yaka_W(vv)); HED["yakab"] = 500

# ================================================================ bulutlar: kanon amblem (solda sivri kuyruk, beş tümsek, içte dört beyaz kıvrım)
TUMSEK = [(-.18, .35, .27), (.38, .40, .30), (.70, -.02, .28), (.43, -.42, .30), (.0, -.48, .25), (-.43, -.25, .34), (.10, .0, .42)]
KUYRUK = [(-.40 + (-1.02 + .40) * q, -.05 + (.58 + .05) * q, .30 * (1 - q) ** 1.15) for q in np.linspace(0, 1, 28)]
GIRDAP = [(-.17, .28, .17, .80), (.37, .33, .18, .80), (.55, -.22, .17, .80), (-.10, -.40, .14, .75)]
def bulut_sdf(u, w):
    d = np.stack([np.hypot(u - x, w - y) - r for x, y, r in TUMSEK + KUYRUK]); k = .018; m = d.min(0); return m - k * np.log(np.exp(-(d - m) / k).sum(0))
def bulut(p, boy, aci=0.0, ayna=False, pay=.0030):
    c0, fi, w_, _ = Yc.yakin(np.atleast_2d(p)); c0 = c0[0]; n = nrm(Yc.al(nv0, fi, w_))[0]; X_ = nrm(np.cross(UP, n)[None])[0]; Y_ = np.cross(n, X_)
    ca, sa = np.cos(np.radians(aci)), np.sin(np.radians(aci)); X2, Y2 = X_ * ca + Y_ * sa, -X_ * sa + Y_ * ca
    if ayna: X2 = -X2
    sz = boy * o; vq = kv + nv0 * pay; d = vq - c0; u, ww, h = d @ X2 / sz, d @ Y2 / sz, d @ n
    ok = (np.abs(h) < .16 * o) & ((nv0 * n).sum(1) > -.05) & (np.hypot(u, ww) < 2.2) & (np.linalg.norm(d, axis=1) < 2.4 * sz); fq = kf[ok[kf].all(1)]
    if len(fq) < 10: print("BULUT YOK", np.round(p, 3)); return
    uq0, F0 = np.unique(fq, return_inverse=True); vb, fb = vq[uq0], F0.reshape(-1, 3)
    for _ in range(2): vb, fb = K.bol(vb, fb)
    d = vb - c0; u, ww = d @ X2 / sz, d @ Y2 / sz; vb, fb = K.kes(vb, fb, -bulut_sdf(u, ww) * sz)
    if len(fb) < 20: print("BULUT YOK", np.round(p, 3)); return
    vb, fb = K.en_buyuk(vb, fb); vb = K.kenar_duz(vb, fb, sig=.0015); W = Y.agirlik_kop(T, vb, kv, kW)
    V2, F3, src, ast = K.kenarla(vb, fb, .0018, .004); T.ekle("bulut", V2, F3, np.where((ast > .6)[:, None], KIRK, boya(vb, fb, KIRMIZI, .45, .010)[src]), W[src]); Yq = K.Yuzey(vb, fb)
    for l in sorted(K.donguler(fb), key=len)[-1:]:
        if len(l) > 14: q, g_, _ = Y.serit(Yq, vb[l], .0070 * o, .0030, True, yum=1.5); giy("bulutk", q, g_, BEYAZ, kv, kW)
    nq = K.normaller(vb, fb)
    for gx, gy, gr, tur in GIRDAP:
        t = np.linspace(0, 1, 40); a = t * tur * 2 * np.pi; r = gr * (1 - .78 * t); U = gx + np.cos(a + 1.2) * r; Wv = gy + np.sin(a + 1.2) * r
        P = c0 + np.outer(U * sz, X2) + np.outer(Wv * sz, Y2) + n * .03; q, fi2, w2, _ = Yq.yakin(P); keep = np.linalg.norm(q - P + n * .03, axis=1) < .02
        if keep.sum() > 10: P = q[keep] + nrm(Yq.al(nq, fi2[keep], w2[keep])) * .0016; q2, g2, _ = Y.serit(Yq, P, .0058 * o, .0016, yum=1.0); giy("bulutk", q2, g2, BEYAZ * .97, kv, kW)
    HED["bulut"] = 1000; HED["bulutk"] = 800
nz = nk[2]; yon = lambda a, yy: np.array([np.sin(np.radians(a)) * .5, yy, nz + np.cos(np.radians(a)) * .5])
bulut(yon(-24, boyun - .215 * o), .102, -3, True)                                                   # göğüste büyük (Konan, Hidan)
bulut(yon(62, et + .17 * o), .082, 4); bulut(yon(-64, et + .15 * o), .080, -4, True)              # önde etek iki yanı
bulut(yon(180, boyun - .190 * o), .108)                                                            # sırtın üstü, büyük (Itachi / Kisame arkadan)
bulut(yon(148, et + .18 * o), .078, 6); bulut(yon(-146, et + .14 * o), .076, -6, True)            # sırtta etek ucu
for sd, y_ in Y.YON.items():                                                                         # kol ağzına yakın dış yüz
    b, c_ = j[sd + "LowerArm"], j[sd + "Hand"]; bulut(b * .55 + c_ * .45 + np.array([y_ * .14, -.03, 0]), .064, 0, y_ < 0)

ag = {}
for p in T.parca: ag[p["ad"]] = ag.get(p["ad"], 0) + len(p["f"])
print("üçgen", sorted(ag.items(), key=lambda q: -q[1])[:16]); T.sade(HED)
os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); T.yaz("set_akatsuki_" + g, "ozgun"); print("BITTI set_akatsuki", g)
