"""set_anbu_kaptan (ANBU Shōzoku: Kaptan) EN BAŞTAN (2026-12-27). Oyundaki tanım: "uzun kollu koyu gömlek, metal göğüs plakası, kol sargısı, sırtta pelerin";
eski oyun tasarımı korunur (uzun kollu koyu üst, dolgulu açık gri yelek, sol kolda kırmızı kaptan bandı, önkolda beyaz sargı, omuzdan kalçaya koyu pelerin + ensede dik yaka,
baldırda beyaz sargı). Kaynak: ANBU üniforması (refs/kiyafet/anbu/Yamato_Anbu_Uniform.png, refs/anbu_s/Itachi_ANBU_Online.png), yakalı pelerin refs/anbu_s/Anbu_Commander.png.
Ayıran: kollu gömlek (kumaş benzetimiyle kırışık), karında üç dikişli dolgu dilimi, pelerin (omuz tepesinden aşağı düşen zarf: bedene yapışmaz, kıvrımları etekte açılır),
önde yakayı bağlayan kordon + halka. python y_anbu_kaptan.py <m|f>  → ozgun/set_anbu_kaptan_<g>.bin   sonra oz_bitir.py + ayak_bak.py"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, kit as K, yeni as Y, takim as TK
from kit import ss, nrm
from atolye import At
from scipy.ndimage import gaussian_filter1d as g1
g = sys.argv[1] if len(sys.argv) > 1 else "m"; T = Y.Terzi("anbu_kaptan", g); o = T.o; j = T.j; er = g == "m"; AD = T.P.ad; bi = AD.index
UP, ON = np.array([0, 1.0, 0]), np.array([0, 0, 1.0])
ICR = np.array([.080, .081, .094]); PEL = np.array([.120, .124, .148]); PELK = PEL * .55; PANT = np.array([.120, .120, .133]); GRI = np.array([.545, .548, .610]); GRIK = GRI * .68; SIYAH = np.array([.062, .062, .070])
BEYAZ = np.array([.90, .89, .85]); SARGI = np.array([.165, .165, .175]); METAL = np.array([.56, .57, .60]); KIR = np.array([.60, .075, .085]); TEN = np.array([.9, .72, .58])
boya = lambda v, f, c, cu=.9, le=.03, ol=.16, yum=8, e0=.0016: TK.boya(v, f, c, cukur=cu, leke=le, olcek=ol, yum=yum, e0=e0)[:, :3]
kalca = j["Hips"][1]; uc = j["UpperChest"][1]; ny = j["Neck"][1]; zn = j["Neck"][2]; diz = j["LeftLowerLeg"][1]; ay = j["LeftFoot"][1]
HED = {}
XS, WS = (.094 if er else .088) * o, .054 * o                                                         # zırh askısı: omzun ortasından geçer


def tek(ad, v, f, c, W=None, n=None): return T.ekle(ad, v, f, c, W, n)
def disa(n, ref): n = np.atleast_2d(n); return np.where(((n * ref).sum(1) < 0)[:, None], -n, n)
def kopya(vv, kv, kW): return Y.agirlik_kop(T, vv, kv, kW)
def smax(a, b, k=.006): return -Y.smin(-a, -b, k)
def kol_oyuk(p, q0, r):
    """üst kol ekseni çevresinde, omuz ekleminden q0 ötede başlayan silindir: içi < 0"""
    k = np.full(len(p), 1.0)
    for sd, y_ in Y.YON.items():
        a, b = j[sd + "UpperArm"], j[sd + "LowerArm"]; e = nrm((b - a)[None])[0]; qq = (p - a) @ e; dik = np.linalg.norm(p - a - np.outer(qq, e), axis=1)
        k = np.minimum(k, np.where(p[:, 0] * y_ > .03, np.maximum(q0 - qq, dik - r), 1.0))
    return k
def omuz_agirligi(W, v, genis):
    """askının altındaki kumaş kolla değil köprücükle (Shoulder) döner: genis'ten içeride UpperArm payı Shoulder'a geçer
    (askının dış yarısı kola bağlıydı; kol inince askı omuzda katlanıp kopuk görünüyordu)"""
    W = W.copy()
    for sd, y_ in Y.YON.items():
        u, sh = bi(sd + "UpperArm"), bi(sd + "Shoulder"); m = (v[:, 0] * y_ > 0) * (1 - ss(genis - .010, genis + .030, np.abs(v[:, 0]))); tr = W[:, u] * m; W[:, u] -= tr; W[:, sh] += tr
    return W
def dis_yon(sd, y_, e):
    """A duruşunda kolun dış-üst yüzü (önkolda elin sırtı tarafı)"""
    return nrm((np.cross(e, ON) * -y_)[None])[0]



# ================================================================ 1) uzun kollu, boğazlı koyu gömlek (kol kırışığı Blender kumaş benzetiminden)
ic_alt = kalca - .020 * o; bilek = 1.91                                                             # kol ağzı sargının altında kalır (bilekte kıvrık ağız sargıyı deliyordu)
Bi = T.govde_boru(ic_alt - .03, uc, lambda y, A: .0050 * o, sark=.25)
# boğaz: bedenin yüzeyinden DEĞİL boynun ölçüsünden tüp (beden yüzeyi çenenin altını da sarıyor, boğazlık çenenin altından öne dudak gibi taşıyordu)
HB = ny + np.arange(-.004, .0801, .008) * o; WHd = T.W[:, bi("Head")]
def boyun_olc(yy):
    """bu yükseklikte boynun yarı eni ve önü (çene dışarıda: kafa ağırlıklı köşe alınmaz), arkası (ortadaki köşeler, kafa tabanı dahil); seyrek dilim → nan"""
    m = (np.abs(T.v[:, 1] - yy) < .006) & (T.kolW < .1) & (np.abs(T.v[:, 0]) < .12) & (np.abs(T.v[:, 2] - zn) < .14); q = T.v[m & (WHd < .45)]; r = T.v[m & (np.abs(T.v[:, 0]) < .03) & (T.v[:, 2] < zn - .02)]
    return (np.abs(q[:, 0]).max() if len(q) > 3 else np.nan), (q[:, 2].max() if len(q) > 3 else np.nan), (r[:, 2].min() if len(r) else np.nan)
NO = np.array([boyun_olc(yy) for yy in HB])
for c in range(3): ok = np.isfinite(NO[:, c]); NO[:, c] = np.interp(HB, HB[ok], NO[ok, c])
NO[:, 0] = np.maximum(NO[:, 0], np.r_[NO[1:, 0], NO[-1, 0]]); NO[:, 1] = np.maximum.accumulate(NO[:, 1]); NO[:, 2] = np.minimum(NO[:, 2], np.r_[NO[1:, 2], NO[-1, 2]])
print("boyun (yükseklik, yarı en, ön z, arka z)", np.round(np.c_[(HB - ny) / o, NO], 3).tolist())
def boyun_tup(p):
    bx, zf, zb = (np.interp(p[:, 1], HB, NO[:, c]) for c in range(3)); ex = bx + .0060 * o; ef, eb = zf + .0060 * o, zb - .0060 * o; bc, ez = (ef + eb) / 2, (ef - eb) / 2
    return np.maximum((np.sqrt((p[:, 0] / ex) ** 2 + ((p[:, 2] - bc) / ez) ** 2) - 1) * np.minimum(ex, ez), (ny - .03 * o) - p[:, 1])
def alan_ic(p):
    d, fi, w = T.Y.isaretli(p, 8); kw = T.Y.al(T.kolW, fi, w); tl, _ = T.kol_t(p, "Left"); tr, _ = T.kol_t(p, "Right"); t = np.where(p[:, 0] > 0, tl, tr)
    a_ = Y.smin(d - (.0048 + kw * (.0030 + .0055 * ss(.25, 1.0, t) + .0025 * ss(1.3, 1.9, t))) * o, T.boru_uzak(p, Bi), .010) + .25 * ss(ny + .010 * o, ny + .034 * o, p[:, 1])
    return Y.smin(a_, boyun_tup(p), .006)
v, f = K.sdf_ag(alan_ic, [-.62, ic_alt - .04, -.22], [.62, ny + .11 * o, .22], h=.0090, yum=1.3, duz=5)
bz = ny + (.066 if er else .068) * o; bogaz = lambda p: bz - p[:, 1] - .38 * np.maximum(p[:, 2] - zn, 0)
v, f = K.kes(v, f, bogaz(v)); v, f = K.kes(v, f, v[:, 1] - ic_alt)
for sd in Y.YON: t, d = T.kol_t(v, sd); v, f = K.kes(v, f, np.where((v[:, 0] * Y.YON[sd] > .1) & (d < .12), (bilek - t) * .2, .05))
v, f = K.en_buyuk(v, f); v = K.kenar_duz(v, f, sig=.008)
rest = v.copy()
for sd, y_ in Y.YON.items():                                                                     # dirsekte ve bilek üstünde kumaş fazlası → kırışık
    a, b, c = j[sd + "UpperArm"], j[sd + "LowerArm"], j[sd + "Hand"]; t, d = T.kol_t(v, sd); m = (v[:, 0] * y_ > .06) & (d < .12); L1, L2 = np.linalg.norm(b - a), np.linalg.norm(c - b); u = np.where(t < 1, t * L1, L1 + (t - 1) * L2)
    s_ = np.linspace(-.05, L1 + L2 + .03, 200); yg = .03 + .18 * np.exp(-((s_ - L1) / .050) ** 2); yg[s_ < .03] = 0; ek = np.interp(u, s_, np.r_[0, np.cumsum(yg[1:] * np.diff(s_))])
    D = np.where((t < 1)[:, None], nrm((b - a)[None]), nrm((c - b)[None])); rest += np.where(m[:, None], D * ek[:, None], 0)
pin = np.zeros(len(v)); pin = np.maximum(pin, ss(ny - .02 * o, ny + .010 * o, v[:, 1])); pin = np.maximum(pin, ss(ic_alt + .05, ic_alt + .01, v[:, 1]))
pin = np.maximum(pin, ss(.45, .20, T.Y.al(T.kolW, *T.Y.isaretli(v, 8)[1:])))                     # gövde tamamen sabit (yeleğin altında kımıldarsa yeleği deliyordu); yalnız kol serbest
for sd, y_ in Y.YON.items(): t, d = T.kol_t(v, sd); pin = np.maximum(pin, np.where((v[:, 0] * y_ > .1) & (d < .12), ss(1.34, 1.42, t), 0))          # önkolun sargılı yarısı sabit (kırışık sargıyı deliyordu)
w = T.sim("ic", v, f, rest, pin, [], kare=34, egil=.7, ger=22, mes=.003); dd, _, _ = T.Y.isaretli(w, 8); print("üst benzetim: en derin mm", (dd.min() * 1000).round(1), "5 mm'den derin köşe", int((dd < -.005).sum())); v = K.duzle(w, f, 6)
Wi = omuz_agirligi(K.agirlik(v, f, T.Y, T.W, 10), v, XS + WS / 2); iv, iW, Yi_f = v.copy(), Wi, f.copy(); Yi = K.Yuzey(v, f)
V2, F2, src, ast = K.kenarla(v, f, .0030, .010, adim=3); tek("ic", V2, F2, np.where((ast > .6)[:, None], ICR * .6, boya(v, f, ICR, .8, .02, yum=10)[src]), Wi[src]); HED["ic"] = 4200
L = [l for l in K.donguler(f) if v[l][:, 1].mean() > ny]
if L:
    P = Y.yumusat(Y.yeniden(v[max(L, key=len)], 56, True), 2, True); N = nrm((P - P.mean(0)) * [1, .15, 1])
    vv, ff, _ = Y.supur(P, N, np.tile(-UP, (56, 1)), Y.yuvar(.0055, .016 * o, .0024) - [.0022, .002], True); tek("ic_bogaz", vv, ff, ICR * 1.10, kopya(vv, iv, iW)); HED["ic_bogaz"] = 400

# ================================================================ 2) sol pazıda kırmızı kaptan bandı + önkolda beyaz sargı (bilekten önkolun ortasına, üst tur alttakinin üstüne biner)
a, b = j["LeftUpperArm"], j["LeftLowerArm"]; e = nrm((b - a)[None])[0]
vv, ff, _, _, _ = Y.halka(T, Yi, a + (b - a) * .52, e, .034 * o, .0032, na=56, ic=.003); tek("kaptan_bandi", vv, ff, KIR * .92, kopya(vv, iv, iW))
for k_, tt in enumerate((.52 - .0150, .52 + .0150)):
    vv, ff, _, _, _ = Y.halka(T, Yi, a + (b - a) * tt, e, .0045 * o, .0012, yuk=.0032, na=56, ic=.003); tek("kaptan_bandi_kenar", vv, ff, KIR * .55, kopya(vv, iv, iW))
Ykol = K.Yuzey(T.v, T.f[(T.kolW[T.f] > .6).all(1)])                                                  # kol ağzının altındaki turlar çıplak kolun üstüne (halka içten dışa ışın atar: gömlek+beden birlikte verilince turlar gömleğin altına giriyordu)                                       # gömlek + bilekte çıplak beden (kol ağzının altına inen turlar)
for sd, y_ in Y.YON.items():
    b, c = j[sd + "LowerArm"], j[sd + "Hand"]; ef = nrm((c - b)[None])[0]; n_ = 10
    for i in range(n_):
        s_ = 1.97 - (i + .5) * (1.97 - 1.42) / n_; e1 = (.14, -.11)[i % 2]
        sb_ = abs(s_ - bilek) < .045; vv, ff, _, _, _ = Y.halka(T, Ykol if s_ > bilek + .01 else Yi, b + (c - b) * (s_ - 1), ef, .0175 * o, .0020, yuk=.0014 + .00050 * i + .0030 * sb_ + .0040 * (s_ > bilek + .01), na=40, egim=(e1, .04), ic=.003); tek("kol_sargi", vv, ff, BEYAZ * (.97 - .05 * (i % 2)), kopya(vv, np.r_[iv, T.v], np.r_[iW, T.W]))

# ================================================================ 3) koyu pantolon (baldırda sargının içine girer, üstünde kabarır)
bel = kalca + .052 * o; sb = ay + .44 * (diz - ay)
kb = T.govde_boru(j["LeftUpperLeg"][1] - .01, bel + .02, lambda y, A: .0100 * o, sark=.06)
def pay_p(y):
    bol = .0100 + .0045 * ss(bel - .06, bel - .22, y) + .0060 * ss(diz + .10, diz - .06, y) + .0110 * np.exp(-((y - sb - .040 * o) / (.032 * o)) ** 2)
    k = ss(sb + .020 * o, sb - .004, y); return (bol * (1 - k) + .0040 * k) * o
def alan_p(p): d, fi, w = T.Y.isaretli(p, 8); return Y.smin(d - pay_p(p[:, 1]), T.boru_uzak(p, kb), .008)
v, f = K.sdf_ag(alan_p, [-.30, ay - .02, -.22], [.30, bel + .03, .22], h=.0092, yum=1.3, duz=5); v, f = K.kes(v, f, bel - v[:, 1]); v, f = K.kes(v, f, v[:, 1] - (sb - .004)); v, f = K.en_buyuk(v, f); v = K.kenar_duz(v, f)
n = K.normaller(v, f); x, y, z = v.T; ba = np.where(x > 0, 1, -1); lx = x - ba * np.interp(y, [ay, diz, j["LeftUpperLeg"][1]], [abs(j["LeftFoot"][0]), abs(j["LeftLowerLeg"][0]), abs(j["LeftUpperLeg"][0])]); an = np.arctan2(lx * ba, z)
h = .0030 * np.exp(-((y - sb - .035 * o) / .030) ** 2) * np.sin(y * 120 + 1.1 * np.sin(an * 2 + ba) + .7 * np.sin(an * 3 + .5))                 # sargı üstünde kabaran paça
h += .0022 * np.exp(-((y - diz - .01) / .040) ** 2) * ss(.2, -.6, np.cos(an)) * np.sin((y - diz) * 80 + an * 1.4)                                 # diz arkası
h += .0016 * ss(diz + .04, diz + .20, y) * ss(kalca - .10, kalca - .22, y) * np.sin(an * 5 + y * 30) * .6                                         # uylukta uzun katlar
v = K.duzle(v + n * (h * o)[:, None], f, 1); Wp = K.agirlik(v, f, T.Y, T.W, 16); Wh = np.zeros_like(Wp); Wh[:, bi("Hips")] = 1; kb_ = ss(kalca - .035 * o, kalca + .025 * o, v[:, 1])[:, None]; Wp = Wp * (1 - kb_) + Wh * kb_
pv, pW = v.copy(), Wp; Yk = K.Yuzey(v, f); V2, F2, src, ast = K.kenarla(v, f, .0030, .010, adim=3); tek("pant", V2, F2, boya(v, f, PANT, .8, .025, yum=12)[src], Wp[src]); HED["pant"] = 3000

# ---- baldırda beyaz sargı: ayak bileğinden pantolonun ağzına (eski oyun tasarımı)
for sd in Y.YON:
    a, b = j[sd + "LowerLeg"], j[sd + "Foot"]; ek = nrm((b - a)[None])[0]; y0_, y1_ = ay + .040 * o, sb + .010 * o; n_ = max(5, int(round((y1_ - y0_) / (.0175 * o))))
    for i in range(n_):
        yy = y0_ + (i + .5) * (y1_ - y0_) / n_; t_ = (a[1] - yy) / (a[1] - b[1]); mer = a + (b - a) * t_; e = (.13, -.10)[i % 2]
        vv, ff, _, _, _ = Y.halka(T, T.Y, mer, -ek, .0200 * o, .0024, yuk=.0058 * o + .0005 * i, na=28, egim=(e, .04), ic=.002); tek("sargi", vv, ff, BEYAZ * (.95 - .06 * (i % 2)))

# ================================================================ 4) GÖĞÜS ZIRHI
hw = T.W[:, bi("Head")] < .25; fb = T.f[hw[T.f].all(1)]; gv, gf, gk, gW = K.ayikla(T.v, fb, T.kolW[:, None], T.W.astype(float)); sec = [k for k, x in enumerate(AD) if x.startswith("J_Sec")]
gW = gW.copy(); gW[:, bi("UpperChest")] += gW[:, sec].sum(1); gW[:, sec] = 0; Yg = K.Yuzey(gv, gf); gk = gk[:, 0]
y0 = kalca + .008 * o; bant = .046 * o; yv0 = y0 + bant * .55
on_ = lambda A: ss(-.5, .5, np.cos(A))
pay = lambda y, A: (.0165 + (.003 + .006 * on_(A)) * ss(uc, y0 + .10, y) - .0060 * np.sin(A) ** 2 * ss(uc - .16, uc - .06, y)) * o
B = T.govde_boru(y0 - .03, uc + .02, pay, sark=.05)
m_ = (np.abs(np.abs(T.v[:, 0]) - XS) < WS / 2 + .012) & (T.kolW < .3) & (T.kafaW < .3); cap = T.v[m_, 1].max() + .030 * o          # askının TAM eninden (iç yanı boyna yakın, daha yüksekten geçer; ortadan ölçülünce askı omuzda kesiliyordu)
def alan_y(p):
    d, fi, w = Yg.isaretli(p, 8); a_ = Yg.al(gk, fi, w); ofs = (.0165 - .0035 * ss(uc - .01, uc + .05 * o, p[:, 1])) * o
    return np.maximum(Y.smin(d - ofs * (1 - .05 * a_), T.boru_uzak(p, B), .012), p[:, 1] - cap)
v0, f0 = K.sdf_ag(alan_y, [-.34, y0 - .03, -.27], [.34, cap + .03, .31], h=.0090, yum=1.6, duz=6); v0, f0 = K.en_buyuk(v0, f0); Y0 = K.Yuzey(v0, f0)
yt_on, yt_ar = uc + .040 * o, uc + .048 * o
def ust_kenar(p):
    """askıların arasında levhanın düz üst kenarı; askının DIŞINDA kenar askının dış yanından kol oyuğuna iner (Yamato): askı omuzdan tek bant geçer
    (dışta düz kenar askı boyuna çıkıyor, yandan bakınca askıyla arasında siyah çentik kalıyordu; kullanıcı: "bu kısmı birleşmemiş")"""
    ax = np.abs(p[:, 0]); yt = yt_ar + (yt_on - yt_ar) * ss(-.03, .03, p[:, 2] - zn); yt = yt - 1.4 * np.maximum(ax - (XS + WS / 2 - .004 * o), 0)
    return smax(yt - p[:, 1], WS / 2 - np.abs(ax - XS), .011)
v, f = K.kes(v0, f0, ust_kenar(v0)); v, f = K.kes(v, f, v[:, 1] - yv0); v, f = K.kes(v, f, kol_oyuk(v, -.010 * o, .086 * o)); v, f = K.en_buyuk(v, f)
kol_l = [l for l in K.donguler(f) if np.abs(v[l][:, 0]).mean() > .09 and v[l][:, 1].mean() > y0 + .12]; kolt = float(min(v[l][:, 1].min() for l in kol_l)) if kol_l else uc - .06
zs = float(np.median(v0[np.abs(v0[:, 1] - (kolt - .05)) < .01][:, 2])); ys0 = yv0 + .060 * o; GW = .020 * o                    # yan yarık: koltuktan rulonun biraz üstüne
yarik = lambda p: np.maximum(np.maximum(np.maximum(np.abs(p[:, 2] - zs) - GW / 2, ys0 - p[:, 1]), p[:, 1] - (kolt + .010)), .07 - np.abs(p[:, 0]))          # koltukta biter (üst sınırsızken omuzdan askıyı da kesiyordu)
v, f = K.kes(v, f, yarik(v)); v, f = K.en_buyuk(v, f); v = K.kenar_duz(v, f, sig=.011)
print("ZIRH köşe", len(v), "koltuk y %.3f" % kolt, "yarık z %.3f" % zs, "döngü", sorted([len(l) for l in K.donguler(f)])[::-1])
def govde_agirligi(v, f, W, kolt, tur=560):
    """koltuk altından aşağıda kol etkisi yok; gövde yalnız bel-göğüs dörtlüsüne bağlanır"""
    W = W.copy(); on = [k for k, x in enumerate(AD) if any(q in x for q in ("LowerArm", "Hand", "Thumb", "Index", "Middle", "Ring", "Little"))]; us = [k for k, x in enumerate(AD) if "UpperArm" in x]
    W[:, on] = 0; W[:, us] *= ss(kolt - .03, kolt + .05, v[:, 1])[:, None]; W[W.sum(1) < .05, bi("Spine")] = 1; W /= W.sum(1, keepdims=True); Lm = K.komsu(f, len(v)); kt = kolt + .12 * ss(.13, .06, np.abs(v[:, 0])); m = (.6 * ss(kt + .02, kt - .07, v[:, 1]))[:, None]
    for _ in range(12): W = .5 * W + .5 * (Lm @ W)
    for _ in range(tur): W = W * (1 - m) + m * (Lm @ W)
    W = W / W.sum(1, keepdims=True); dort = [bi(x) for x in ("Hips", "Spine", "Chest", "UpperChest")]; dis = [k for k in range(len(AD)) if k not in dort]; m = ss(kolt - .01, kolt + .08, v[:, 1])[:, None]; W[:, dort[3]] += (W[:, dis] * (1 - m)).sum(1); W[:, dis] *= m; return W / W.sum(1, keepdims=True)
def halka_agirligi(v, W, kolt):
    """koltuk altından aşağıda her yükseklik gövdenin o yükseklikteki çevre ortalamasını alır: zırh omurgayla bükülür, kırılmaz"""
    dort = [bi(x) for x in ("Hips", "Spine", "Chest", "UpperChest")]; tm = (T.kolW < .1) & (T.kafaW < .1) & (T.bacW < .3)
    Wt = T.W[:, dort].copy(); Wt[:, 3] += T.W[:, sec].sum(1); Wt = Wt / np.maximum(Wt.sum(1, keepdims=True), 1e-6); ys = np.linspace(v[:, 1].min() - .01, kolt + .08, 48); H = np.full((len(ys), 4), np.nan)
    for i, y in enumerate(ys):
        k = tm & (np.abs(T.v[:, 1] - y) < .018)
        if k.sum() > 5: H[i] = Wt[k].mean(0)
    ok = ~np.isnan(H[:, 0]); H = np.stack([np.interp(ys, ys[ok], H[ok, c]) for c in range(4)], 1); H = g1(H, 1.5, axis=0, mode="nearest")
    R = np.zeros_like(W); R[:, dort] = np.stack([np.interp(v[:, 1], ys, H[:, c]) for c in range(4)], 1); m = ss(kolt + .02, kolt - .06, v[:, 1])[:, None]; W = W * (1 - m) + R * m; return W / W.sum(1, keepdims=True)
W0 = omuz_agirligi(halka_agirligi(v0, govde_agirligi(v0, f0, K.agirlik(v0, f0, Yg, gW, 34), kolt), kolt), v0, 9.0); al0 = lambda q: (lambda r: Y0.al(W0, r[1], r[2]))(Y0.yakin(q))
# levhada hafif sertlik: göğüs altında yatay dikiş hattı boyunca içe basık, karında hafif kabarık (Yamato)
n = K.normaller(v, f); yc_ = j["Chest"][1] - .010 * o; v = K.duzle(v + n * (-.0018 * o * np.exp(-((v[:, 1] - yc_) / (.010 * o)) ** 2) + .0012 * o * ss(yc_, yc_ - .06, v[:, 1]) * ss(yv0, yv0 + .04, v[:, 1]))[:, None], f, 1)
hq = np.linspace(yv0 + .042 * o, yc_ - .034 * o, 3)                                                    # karında üç yatay dikişli dolgu dilimi (eski oyun tasarımı; Kaptan'ı düz ANBU yeleğinden ayırır)
n = K.normaller(v, f); dq = np.min(np.abs(v[:, 1][:, None] - hq[None]), 1); v = K.duzle(v + n * ((-.0026 * np.exp(-(dq / (.0055 * o)) ** 2) + .0010 * ss(yv0, yv0 + .03, v[:, 1]) * ss(yc_, yc_ - .03, v[:, 1])) * o)[:, None], f, 1)
Wv = al0(v); Yv = K.Yuzey(v, f); zv, zf = v.copy(), f.copy()
V2, F2, src, ast = K.kenarla(v, f, .0070, .026, adim=3); pz_ = tek("zirh", V2, F2, np.where((ast > .6)[:, None], GRIK * .75, boya(v, f, GRI, .9, .035)[src]), Wv[src]); HED["zirh"] = 6500
for q in [q[0] for q in Y.kesit(v, f, v[:, 1] - yc_) if np.ptp(q[0][:, 0]) > .10]:                    # göğüs altı dikiş hattı (yarık önü ve arkayı ayırır)
    q = q[q[:, 2] > zs]                                                                                 # yalnız önde (arkası pelerinin altında)
    if len(q) > 10: vv, ff = At.dikis(v, f, Y.yumusat(Y.yeniden(q, 120), 1.5), False, .0065, .0045, .0012, .0006); tek("dikis", vv, ff, GRIK, al0(vv))

for hh in hq:                                                                                           # dolgu dilimlerinin dikişi
    for q in [q[0] for q in Y.kesit(v, f, v[:, 1] - hh) if np.ptp(q[0][:, 0]) > .10]:
        q = q[q[:, 2] > zs]                                                                             # yalnız önde (arkası pelerinin altında, pelerini deliyordu)
        if len(q) > 10: vv, ff = At.dikis(v, f, Y.yumusat(Y.yeniden(q, 120), 1.5), False, .0060, .0042, .0011, .0006); tek("dikis", vv, ff, GRIK * .9, al0(vv))
# ---- etek rulosu: zırhın altında gövdeyi saran kalın dolgulu rulo
zc = float(np.median(v0[np.abs(v0[:, 1] - y0 - bant / 2) < .01][:, 2]))
_, _, _, Pe, Ne = Y.halka(T, Y0, np.array([0, y0 + bant / 2, zc]), UP, bant, .010, na=96, yum=2.5); Ne = nrm(Ne * [1, 0, 1])
pr = Y.yuvar(.0205 * o, bant, .0100, 4) - [.0060, bant / 2]; ve, fe, _ = Y.supur(Pe, Ne, np.tile(UP, (len(Pe), 1)), pr, True); We = al0(Pe)[np.repeat(np.arange(len(Pe)), len(pr))]
tek("rulo", ve, fe, boya(ve, fe, GRI * .96, .7, .03, yum=6), We); HED["rulo"] = 1800
for s_ in (1, -1):
    vv, ff = At.dikis(ve, fe, Pe + Ne * (.0205 * o - .0060 - .0008) + s_ * UP * (bant * .5 - .007), True, .0065, .0045, .0012, .0006); tek("dikis", vv, ff, GRIK, al0(vv))

# ---- askı tokaları: askının levhaya indiği yerde dikdörtgen çerçeve (önde ve arkada)
for sg in (1, -1):
    for zy, yt in ((1, yt_on), (-1, yt_ar)):
        q, nq = At.at(Yv, np.array([[sg * XS, yt - .012 * o, zy * .3]]), np.array([0, 0, zy * 1.0]), .5); Zt = disa(nq[0], np.array([0, 0, zy * 1.0]))[0]; Xt = nrm(np.cross(UP, Zt)[None])[0]; Yt_ = np.cross(Zt, Xt)
        m0 = q[0] + Zt * .0050; vv, ff = Y.kutu(m0, Xt, Yt_, Zt, .0200 * o, .0160 * o, .0030, .0022); tek("toka", vv, ff, boya(vv, ff, GRI * 1.06, .5, .01, yum=2), al0(vv))
        vv, ff = Y.kutu(m0 + Zt * .0018, Xt, Yt_, Zt, .0130 * o, .0060 * o, .0022, .0012); tek("toka_ic", vv, ff, GRIK * .55, al0(vv))

# ---- yan yarığı bağlayan iki siyah kayış + metal toka
for sg in (1, -1):
    for yy in (ys0 + .030 * o, ys0 + .088 * o):
        q, nq = At.at(Yv, np.array([[sg * .4, yy, zs]]), np.array([sg * 1.0, 0, 0]), .5); Zt = disa(nq[0], np.array([sg * 1.0, 0, 0]))[0]; Xt = nrm(np.cross(UP, Zt)[None])[0]; Yt_ = np.cross(Zt, Xt)
        vv, ff = Y.kutu(q[0] + Zt * .0028, Xt, Yt_, Zt, GW / 2 + .016 * o, .0075 * o, .0020, .0015); tek("yan_kayis", vv, ff, SIYAH, al0(vv))
        vv, ff = Y.kutu(q[0] + Zt * .0050, Xt, Yt_, Zt, .0070 * o, .0090 * o, .0015, .0010); tek("yan_toka", vv, ff, METAL * .9, al0(vv))


# ================================================================ 5) sırtta pelerin + ensede dik yaka + önde kordon
# pelerin omuz tepesinden aşağı düşen zarf: her sütunda yatay ışınla gövde+yelek yüzeyi bulunur, yukarıdan aşağı en büyük yarıçap alınır (kumaş bedene yapışmaz, sırttan düz iner)
hw = (T.kolW < .2) & (T.kafaW < .3); fb = T.f[hw[T.f].all(1)]
Ysrt = K.Yuzey(np.r_[T.v, zv, ve], np.r_[fb, zf + len(T.v), fe + len(T.v) + len(zv)])
bcn = (NO[1, 1] + NO[1, 2]) / 2; ezn = (NO[1, 1] - NO[1, 2]) / 2 + .006 * o; exn = NO[1, 0] + .006 * o            # boğazlık tüpünün ny'deki elipsi
zc0 = j["Chest"][2]; zyb = bcn - ezn - .014 * o                                                       # yakanın ense dibi
Amax = np.radians(70); NA, NY = 45, 56; A = np.linspace(-Amax, Amax, NA); dA = np.stack([np.sin(A), 0 * A, -np.cos(A)], 1)
rtop = (zc0 - zyb - .004) + ((.135 if er else .125) * o - (zc0 - zyb - .004)) * ss(0, 1, np.abs(A) / Amax) ** .8
Pt = np.c_[dA[:, 0] * rtop, np.full(NA, ny), zc0 + dA[:, 2] * rtop]; qt, _ = At.at(Ysrt, Pt, UP, .30)
for k in range(NA):                                                                                    # omuzda üst kenar omzun SIRTINA (en yüksek yer) çıkar: askı pelerinin üstünden görünmez
    zz = Pt[k, 2] + np.linspace(-.02, .06, 13); qq, _ = At.at(Ysrt, np.c_[np.full(13, Pt[k, 0]), np.full(13, ny), zz], UP, .30); i_ = int(np.argmax(qq[:, 1])); m_ = ss(.35, .70, abs(A[k]) / Amax)
    qt[k] = qt[k] * (1 - m_) + (qq[i_] + UP * .004) * m_
y0k = ny - .014 * o; qt[:, 1] = np.maximum(qt[:, 1], y0k - .085 * o * ss(.40, 1.0, np.abs(A) / Amax))          # ortada yaka dibine asılır (ense ile sırt arası boşlukta aşağı ışın sırtın ortasına iniyordu: pelerin V gibi açılıyordu)
hem = kalca - .035 * o + .050 * o * (A / Amax) ** 2; u = np.linspace(0, 1, NY); RR = np.zeros((NY, NA)); YY = qt[:, 1][None] + (hem - qt[:, 1])[None] * u[:, None]
for i in range(NY):
    mer = np.c_[np.zeros(NA), YY[i], np.full(NA, zc0)]; qo, _ = At.at(Ysrt, mer, dA, .45); RR[i] = ((qo - mer) * dA).sum(1)
RR = np.maximum(np.maximum.accumulate(np.maximum(RR, rtop[None]), axis=0), 0) + .0105 * o          # arka askı tokası 8 mm kalkar
kv = ss(.10, 1.0, u)[:, None] ** 1.3 * (.0070 * np.sin(A * 6.5 + .5 + .6 * u[:, None]) + .0035 * np.sin(A * 11 + 1.7 - .8 * u[:, None]) + .0015 * np.sin(A * 17 + .2)) * o   # etekte açılan dikey kıvrımlar
RR = g1(g1(RR + kv, 1.0, axis=0, mode="nearest"), .8, axis=1, mode="nearest"); G = np.stack([dA[None, :, 0] * RR, YY, zc0 + dA[None, :, 2] * RR], 2); G[0] = qt + np.c_[dA[:, 0], np.zeros(NA), dA[:, 2]] * .003 + UP * .004
G[1] = (G[0] * .35 + G[2] * .65); vg, fg = Y.levha(G, .0034, .5)
if os.environ.get("DBG_PEL"):
    Gq = G.reshape(-1, 3); Dq = np.repeat(dA[None], NY, 0).reshape(-1, 3); tq = K.Yuzey(zv, zf).isin(Gq, Dq, .2)[0]; dis = np.isfinite(tq).reshape(NY, NA)
    print("PELERIN dışında yelek kalan nokta", int(dis.sum()), "/", dis.size, "satır", np.nonzero(dis.any(1))[0].tolist()[:20], "zc0 %.3f rtop0 %.3f qt0 y %.3f ny %.3f uc %.3f" % (zc0, rtop[NA // 2], qt[NA // 2, 1], ny, uc))
    i = NA // 2; print("orta sütun R", np.round(RR[:12, i], 3).tolist(), "y", np.round(YY[:12, i], 3).tolist())
    yy_ = np.linspace(uc - .1, uc + .08, 10); mer = np.c_[np.zeros(10), yy_, np.full(10, zc0)]; qo, _ = At.at(K.Yuzey(zv, zf), mer, np.tile(-ON, (10, 1)), .45); print("yelek arka z", np.round(qo[:, 2], 3).tolist(), "y", np.round(yy_, 3).tolist())

def govde_halka(vv):
    dort = [bi(x) for x in ("Hips", "Spine", "Chest", "UpperChest")]; tm = (T.kolW < .1) & (T.kafaW < .1) & (T.bacW < .3)
    Wt = T.W[:, dort].copy(); Wt[:, 3] += T.W[:, sec].sum(1); Wt = Wt / np.maximum(Wt.sum(1, keepdims=True), 1e-6); ys = np.linspace(kalca - .12, uc + .06, 48); H = np.full((len(ys), 4), np.nan)
    for i, y in enumerate(ys):
        k = tm & (np.abs(T.v[:, 1] - y) < .018)
        if k.sum() > 5: H[i] = Wt[k].mean(0)
    ok = ~np.isnan(H[:, 0]); H = np.stack([np.interp(ys, ys[ok], H[ok, c]) for c in range(4)], 1); H = g1(H, 1.5, axis=0, mode="nearest")
    R = np.zeros((len(vv), T.W.shape[1])); R[:, dort] = np.stack([np.interp(vv[:, 1], ys, H[:, c]) for c in range(4)], 1); return R / R.sum(1, keepdims=True)
def pel_agirlik(vv): m = ss(y0 - .02 * o, y0 + .04 * o, vv[:, 1])[:, None]; W = govde_halka(vv) * (1 - m) + al0(vv) * m; return W / W.sum(1, keepdims=True)          # yeleğin boyunca yeleğin ağırlığı: duruşta yelek pelerini delmez
tek("pelerin", vg, fg, boya(vg, fg, PEL, .75, .03, yum=6), pel_agirlik(vg)); HED["pelerin"] = 3600
tg = lambda k: np.tile(nrm(np.array([[np.cos(A[k]), 0, np.sin(A[k])]])), (NY, 1))
for P, N, B in ((G[-1], dA, np.tile(UP, (NA, 1))), (G[:, 0], np.tile(dA[0], (NY, 1)), tg(0)), (G[:, -1], np.tile(dA[-1], (NY, 1)), tg(-1))):
    vv, ff, _ = Y.supur(P, N, B, Y.yuvar(.0050, .0120 * o, .0022) - [.0018, .0060 * o]); tek("pelerin_kenar", vv, ff, PELK, pel_agirlik(vv))
# ---- dik yaka: ensede yüksek, öne doğru alçalır; önü açık
Bc = np.radians(np.linspace(-128, 128, 44)); hk = np.linspace(0, 1, 10); y1k = ny + (.050 - .020 * (np.abs(Bc) / np.radians(128)) ** 2) * o
G2 = np.zeros((len(hk), len(Bc), 3))
for i, h_ in enumerate(hk):
    ex_ = exn + (.014 + .008 * h_) * o; ez_ = ezn + (.014 + .008 * h_) * o; G2[i] = np.c_[np.sin(Bc) * ex_, y0k + (y1k - y0k) * h_, bcn - np.cos(Bc) * ez_]
vk, fk = Y.levha(G2, .0036, .6); tek("yaka", vk, fk, boya(vk, fk, PEL * 1.06, .6, .02, yum=4), kopya(vk, iv, iW)); HED["yaka"] = 700
vv, ff, _ = Y.supur(G2[-1], nrm(G2[-1] - np.c_[np.zeros(len(Bc)), G2[-1][:, 1], np.full(len(Bc), bcn)]), np.tile(UP, (len(Bc), 1)), Y.yuvar(.0045, .0080 * o, .0020) - [.0016, .0040 * o]); tek("yaka_kenar", vv, ff, PELK, kopya(vv, iv, iW))
# ---- önde kordon: yakanın iki ucunu boğazlığın önünden sarkarak bağlar, ortada metal halka
p0, p1 = G2[2, 0], G2[2, -1]; cm = np.array([0, ny - .050 * o, .20]); tt = np.linspace(0, 1, 40)[:, None]
Pk = (1 - tt) ** 2 * p0 + 2 * (1 - tt) * tt * cm + tt ** 2 * p1; Nk = nrm(Pk - np.c_[np.zeros(40), Pk[:, 1], np.full(40, bcn)])
q_, nq_ = At.at(Yi, Pk, Nk, .12); Pk = np.where(((Pk - q_) * Nk).sum(1)[:, None] < .003, q_ + Nk * .003, Pk); Pk = g1(Pk, 1.5, axis=0, mode="nearest"); Pk[0], Pk[-1] = p0, p1          # boğazlığın üstüne oturur
vv, ff = At.fitil(Pk, Nk, .0024 * o)[:2]; tek("kordon", vv, ff, np.array([.25, .25, .28]), kopya(vv, iv, iW))
mid = Pk[20]; vv, ff = At.cit(mid + Nk[20] * .002, Nk[20], .0055 * o, .0030); tek("kordon_halka", vv, ff, METAL, kopya(vv, iv, iW))

ag = {}
for p in T.parca: ag[p["ad"]] = ag.get(p["ad"], 0) + len(p["f"])
print("üçgen", sum(ag.values()), sorted(ag.items(), key=lambda q: -q[1])[:18]); T.sade(HED)
os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); T.yaz("set_anbu_kaptan_" + g, "ozgun"); print("BITTI set_anbu_kaptan", g)
