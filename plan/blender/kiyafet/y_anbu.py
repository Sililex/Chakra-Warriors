"""set_anbu: Konoha ANBU takımı ANİMEDEN, EN BAŞTAN (2026-12-27; kalıp tarifle yapılan eski takım "çöp" diye reddedildi).
Kaynak: refs/kiyafet/anbu/Yamato_Anbu_Uniform.png (anime tam boy ön, en net), refs/anbu_s/Kakashi_ANBU_uniform.png (Kakashi tam boy),
refs/anbu_s/ANBU_Yamato_OL.png, refs/kiyafet/anbu/Konoha_Anbu.png (dört ANBU yakın: askı, kol ısıtıcı bantları, omuz dövmesi), refs/anbu_s/Itachi_ANBU_Online.png.
Ortak tasarım: kolsuz, çeneye dek boğazlı siyah üst; açık gri göğüs zırhı (önde ve arkada levha, omuzdan geçen geniş askı, askının ucunda dikdörtgen toka,
altta kalın dolgulu rulo, önde iki küçük cep kapağı, yanda iki kayışla bağlanan yarık); omuz ve pazı çıplak, sol omuzda kırmızı ANBU dövmesi;
dirseğin üstüne çıkan siyah kol ısıtıcı (üst ağzında iki beyaz bant) + dış önkolda gri metal kolluk (iki kayış); koyu bol pantolon, sağ uylukta beyaz sargı,
baldırda koyu sargı; sandaleti ayak_bak takar. Eski ağdan köşe alınmaz.
python y_anbu.py <m|f>  → _tmp/kiyafet_bl/ozgun/set_anbu_<g>.bin   sonra oz_bitir.py + ayak_bak.py"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, kit as K, yeni as Y, takim as TK
from kit import ss, nrm
from atolye import At
from scipy.ndimage import gaussian_filter1d as g1
g = sys.argv[1] if len(sys.argv) > 1 else "m"; T = Y.Terzi("anbu", g); o = T.o; j = T.j; er = g == "m"; AD = T.P.ad; bi = AD.index
UP, ON = np.array([0, 1.0, 0]), np.array([0, 0, 1.0])
ICR = np.array([.085, .085, .097]); PANT = np.array([.120, .120, .133]); GRI = np.array([.545, .548, .610]); GRIK = GRI * .68; SIYAH = np.array([.062, .062, .070])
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


# ================================================================ 1) kolsuz, çeneye dek boğazlı siyah üst
ic_alt = kalca - .020 * o; Q0, RK = -.004 * o, .080 * o                                                 # kol oyuğu: omuz başı çıplak (Kakashi, Yamato)
Bi = T.govde_boru(ic_alt - .03, uc, lambda y, A: .0048 * o, sark=.25)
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
    """boyun dibinde beden kabuğu ile tüpün birleşimi (ten hiçbir yerde dışarı çıkmaz); yukarıda yalnız tüp (çene kabuğa girmez)"""
    d, fi, w = T.Y.isaretli(p, 8); a_ = Y.smin(d - .0046 * o, T.boru_uzak(p, Bi), .010) + .25 * ss(ny + .010 * o, ny + .034 * o, p[:, 1]); return Y.smin(a_, boyun_tup(p), .006)
v, f = K.sdf_ag(alan_ic, [-.40, ic_alt - .04, -.22], [.40, ny + .11 * o, .22], h=.0085, yum=1.3, duz=5)
bz = ny + (.066 if er else .068) * o; bogaz = lambda p: bz - p[:, 1] - .38 * np.maximum(p[:, 2] - zn, 0)
v, f = K.kes(v, f, bogaz(v)); v, f = K.kes(v, f, v[:, 1] - ic_alt); v, f = K.kes(v, f, kol_oyuk(v, Q0, RK)); v, f = K.en_buyuk(v, f); v = K.kenar_duz(v, f, sig=.008)
n = K.normaller(v, f); y = v[:, 1]; bh = ss(ny + .010 * o, ny + .024 * o, y) * ss(.07, .045, np.abs(v[:, 0]))   # boğazda yumuşak yatay katlar: yalnız boyunda (omuza taşınca askıyı deliyordu)
v = K.duzle(v + n * (.0013 * o * np.sin((y - ny) / (.019 * o) * 2 * np.pi + .4 * np.sin(np.arctan2(v[:, 0], v[:, 2] - zn) * 3)) * bh)[:, None], f, 2)
Wi = omuz_agirligi(K.agirlik(v, f, T.Y, T.W, 10), v, XS + WS / 2); iv, iW = v.copy(), Wi; Yi = K.Yuzey(v, f)
V2, F2, src, ast = K.kenarla(v, f, .0030, .010, adim=3); tek("ic", V2, F2, np.where((ast > .6)[:, None], ICR * .6, boya(v, f, ICR, .8, .02, yum=10)[src]), Wi[src]); HED["ic"] = 2600
L = [l for l in K.donguler(f) if v[l][:, 1].mean() > ny]
if L:
    P = Y.yumusat(Y.yeniden(v[max(L, key=len)], 56, True), 2, True); N = nrm((P - P.mean(0)) * [1, .15, 1])
    vv, ff, _ = Y.supur(P, N, np.tile(-UP, (56, 1)), Y.yuvar(.0055, .016 * o, .0024) - [.0022, .002], True); tek("ic_bogaz", vv, ff, ICR * 1.10, kopya(vv, iv, iW)); HED["ic_bogaz"] = 400

# ================================================================ 2) çıplak omuz + pazı (oyun takımın altında gövdeyi gizler: ten bedenin kendi derisinden, giyenin tenine çevrilir)
T_UST = .80                                                                                            # kol ısıtıcının üst ağzı: dirseğin ~6 cm üstü
tv, tf, tW, tn = [], [], [], []
for sd, y_ in Y.YON.items():
    a, b = j[sd + "UpperArm"], j[sd + "LowerArm"]; e = nrm((b - a)[None])[0]; qq = (T.v - a) @ e; dik = np.linalg.norm(T.v - a - np.outer(qq, e), axis=1); t, _ = T.kol_t(T.v, sd)
    s_ = np.where(T.v[:, 0] * y_ > .03, np.minimum(np.minimum(qq - (Q0 - .016), (RK + .016) - dik), (T_UST + .07 - t) * .28), -1)
    q, fq, Wq, nq = K.kes(T.v, T.f, s_, T.W, T.n); q, fq, Wq, nq = K.en_buyuk(q, fq, Wq, nq); tv.append(q + nrm(nq) * .0006); tf.append(fq + sum(len(x) for x in tv[:-1])); tW.append(Wq)
tv, tf, tW = np.concatenate(tv), np.concatenate(tf), np.concatenate(tW); tek("ten", tv, tf, np.tile(TEN, (len(tv), 1)), tW); Yt = K.Yuzey(tv, tf)

# ---- sol omuzda ANBU dövmesi (Konoha_Anbu.png, Kakashi): ortada bir tur sarmal, üstten sola-yukarı ve alttan sağa-aşağı sivrilen iki alev kuyruğu (180° simetrik)
def firca(Yz, P, w, kal=.0004):
    """yüzeydeki eğri boyunca uçları incelen fırça izi"""
    q, fi, w_, _ = Yz.yakin(P); N = nrm(Yz.al(Yz.n, fi, w_)); Tg = nrm(np.gradient(q, axis=0)); Bn = nrm(np.cross(N, Tg)); prof = np.stack([np.stack([np.full_like(w, -.0004), -w], 1), np.stack([np.full_like(w, kal), -w], 1), np.stack([np.full_like(w, kal), w], 1), np.stack([np.full_like(w, -.0004), w], 1)], 1)
    return Y.supur(q + N * .0003, N, Bn, prof)[:2]
a, b = j["LeftUpperArm"], j["LeftLowerArm"]; e = nrm((b - a)[None])[0]; n2 = nrm((dis_yon("Left", 1, e) + .55 * ON)[None])[0]; c0 = a + (b - a) * .27
q_, nq_ = At.at(Yt, (c0 + n2 * .12)[None], n2, .2); n2 = disa(nq_[0], n2)[0]; X2 = nrm(np.cross(-e, n2)[None])[0]; Y2 = np.cross(n2, X2); R = .0185 * o
th = np.linspace(0, 2 * np.pi * 1.05, 90); a0 = -np.pi / 2 - th[-1]; rr = R * (.10 + .82 * th / th[-1]); sp = np.stack([rr * np.cos(th + a0), rr * np.sin(th + a0)], 1)
kuy = np.array([[0, -.92], [.50, -1.05], [.72, -1.55], [.55, -2.25]]) * R; u = np.linspace(0, 1, 40); kq = np.stack([np.interp(u * 3, np.arange(4), kuy[:, i]) for i in (0, 1)], 1); kq = g1(kq, 3, axis=0, mode="nearest")
izler = [(sp, np.full(len(sp), .155 * R) * np.minimum(1, th / 1.2 + .4)), (kq, .21 * R * (1 - u) ** .7 + .01 * R), (-kq, .21 * R * (1 - u) ** .7 + .01 * R)]
for P2, w in izler:
    S = q_[0] + np.outer(P2[:, 0], X2) + np.outer(P2[:, 1], Y2); Sq, _ = At.at(Yt, S + n2 * .03, n2, .06); vv, ff = firca(Yt, Sq, w); tek("dovme", vv, ff, KIR, kopya(vv, tv, tW))
    if os.environ.get("DBG_DOVME"): dq = Sq - q_[0]; print("DÖVME e", np.round(e, 2), "n2", np.round(n2, 2), "X2", np.round(X2, 2), "kol boyu %.3f..%.3f  enine %.3f..%.3f" % ((dq @ -e).min(), (dq @ -e).max(), (dq @ X2).min(), (dq @ X2).max()))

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

# ---- sağ uylukta beyaz sargı: dizin üstünde üç tur (Kakashi, Yamato)
a, b = j["RightUpperLeg"], j["RightLowerLeg"]; ek = nrm((b - a)[None])[0]
for i, (t_, e1, e2) in enumerate(((.60, .06, .04), (.645, -.07, -.03), (.69, .05, .05))):
    vv, ff, _, _, _ = Y.halka(T, Yk, a + (b - a) * t_, ek, .022 * o, .0028 + .0006 * (i % 2), na=44, egim=(e1, e2), ic=.003); tek("uyluk_sargi", vv, ff, BEYAZ * (1 - .05 * (i % 2)), kopya(vv, pv, pW))

# ---- baldırda koyu sargı: ayak bileğinden pantolonun ağzına, çapraz yatan turlar (üst tur paçayı örter)
for sd in Y.YON:
    a, b = j[sd + "LowerLeg"], j[sd + "Foot"]; ek = nrm((b - a)[None])[0]; y0_, y1_ = ay + .040 * o, sb + .010 * o; n_ = max(5, int(round((y1_ - y0_) / (.0175 * o))))
    for i in range(n_):
        yy = y0_ + (i + .5) * (y1_ - y0_) / n_; t_ = (a[1] - yy) / (a[1] - b[1]); mer = a + (b - a) * t_; e = (.13, -.10)[i % 2]
        vv, ff, _, _, _ = Y.halka(T, T.Y, mer, -ek, .0200 * o, .0024, yuk=.0058 * o + .0005 * i, na=28, egim=(e, .04), ic=.002); tek("sargi", vv, ff, SARGI * (1 + .10 * (i % 2)))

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
Wv = al0(v); Yv = K.Yuzey(v, f)
V2, F2, src, ast = K.kenarla(v, f, .0070, .026, adim=3); pz_ = tek("zirh", V2, F2, np.where((ast > .6)[:, None], GRIK * .75, boya(v, f, GRI, .9, .035)[src]), Wv[src]); HED["zirh"] = 6500
for q in [q[0] for q in Y.kesit(v, f, v[:, 1] - yc_) if np.ptp(q[0][:, 0]) > .10]:                    # göğüs altı dikiş hattı (yarık önü ve arkayı ayırır)
    vv, ff = At.dikis(v, f, Y.yumusat(Y.yeniden(q, 120), 1.5), False, .0065, .0045, .0012, .0006); tek("dikis", vv, ff, GRIK, al0(vv))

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

# ---- önde iki küçük cep kapağı (karnın altında, rulonun üstünde) + çıtçıt
for sg in (1, -1):
    q, nq = At.at(Yv, np.array([[sg * .068 * o, yv0 + .058 * o, .3]]), ON, .5); Zt = disa(nq[0], ON)[0]; Xt = nrm(np.cross(UP, Zt)[None])[0]; Yt_ = np.cross(Zt, Xt)
    vv, ff = Y.kutu(q[0] + Zt * .0030, Xt, Yt_, Zt, .0270 * o, .0210 * o, .0040, .0040); tek("cep", vv, ff, boya(vv, ff, GRI * .97, .6, .02, yum=3), al0(vv))
    vv, ff = Y.kutu(q[0] + Zt * .0062 + Yt_ * .0080 * o, Xt, Yt_, Zt, .0285 * o, .0120 * o, .0022, .0020); tek("cep_kapak", vv, ff, GRI * .90, al0(vv))
    vv, ff = At.cit(q[0] + Zt * .0090 + Yt_ * .0040 * o, Zt, .0040, .0026); tek("cit", vv, ff, METAL, al0(vv))

# ---- yan yarığı bağlayan iki siyah kayış + metal toka
for sg in (1, -1):
    for yy in (ys0 + .030 * o, ys0 + .088 * o):
        q, nq = At.at(Yv, np.array([[sg * .4, yy, zs]]), np.array([sg * 1.0, 0, 0]), .5); Zt = disa(nq[0], np.array([sg * 1.0, 0, 0]))[0]; Xt = nrm(np.cross(UP, Zt)[None])[0]; Yt_ = np.cross(Zt, Xt)
        vv, ff = Y.kutu(q[0] + Zt * .0028, Xt, Yt_, Zt, GW / 2 + .016 * o, .0075 * o, .0020, .0015); tek("yan_kayis", vv, ff, SIYAH, al0(vv))
        vv, ff = Y.kutu(q[0] + Zt * .0050, Xt, Yt_, Zt, .0070 * o, .0090 * o, .0015, .0010); tek("yan_toka", vv, ff, METAL * .9, al0(vv))

# ================================================================ 5) kol ısıtıcı (dirsek üstünden bileğe) + dış önkolda metal kolluk
T_ALT = 1.95
def alan_k(p):
    d, fi, w = T.Y.isaretli(p, 8); t = np.where(p[:, 0] > 0, T.kol_t(p, "Left")[0], T.kol_t(p, "Right")[0]); return d - (.0042 + .0016 * ss(1.0, 1.6, t) + .0010 * ss(T_ALT - .25, T_ALT, t)) * o
KV, KF, KW = [], [], []
for sd, y_ in Y.YON.items():
    a, b, c = j[sd + "UpperArm"], j[sd + "LowerArm"], j[sd + "Hand"]; P_ = np.stack([a + (b - a) * T_UST, b, c]); lo = P_.min(0) - .09; hi = P_.max(0) + .09
    v, f = K.sdf_ag(alan_k, lo, hi, h=.0062, yum=1.1, duz=4); t, d = T.kol_t(v, sd); v, f = K.kes(v, f, np.where((v[:, 0] * y_ > .05) & (d < .10), np.minimum(t - T_UST, T_ALT - t) * .28, -1)); v, f = K.en_buyuk(v, f); v = K.kenar_duz(v, f, sig=.006)
    n = K.normaller(v, f); t, _ = T.kol_t(v, sd); ka = np.arctan2(v[:, 2] - b[2], (v[:, 0] - b[0]) * y_)
    h = .0011 * o * (np.sin(t * 38 + 1.2 * np.sin(ka * 2)) * ss(T_ALT - .30, T_ALT - .08, t) + .8 * np.sin(t * 30 + ka) * np.exp(-((t - 1.0) / .10) ** 2))   # bilekte ve dirsekte kırışık
    v = K.duzle(v + n * h[:, None], f, 1); W = K.agirlik(v, f, T.Y, T.W, 8); KV.append(v); KF.append(f); KW.append(W)
    V2, F2, src, ast = K.kenarla(v, f, .0026, .008, adim=3); tek("kolluk", V2, F2, np.where((ast > .6)[:, None], SIYAH * .7, boya(v, f, SIYAH, .7, .015, yum=8)[src]), W[src]); HED["kolluk"] = 2400
    Yq = K.Yuzey(v, f); ek_ = nrm((b - a)[None])[0]
    for k_, tt in enumerate((T_UST + .045, T_UST + .095)):                                             # üst ağızda iki beyaz bant (Konoha ANBU)
        vv, ff, _, _, _ = Y.halka(T, Yq, a + (b - a) * tt, ek_, .0085 * o, .0016, na=40, ic=.002); tek("kol_bant", vv, ff, BEYAZ * (1 - .03 * k_), kopya(vv, v, W))
    # ---- metal kolluk: önkolun dış yüzünü 210° saran, dirsekte genişleyen kavisli levha
    ef = nrm((c - b)[None])[0]; dd = dis_yon(sd, y_, ef); d2 = np.cross(ef, dd); s_ = np.linspace(1.06, 1.90, 30); ph = np.radians(np.linspace(-105, 105, 26)); G = np.zeros((len(s_), len(ph), 3))
    for i, ss_ in enumerate(s_):
        mer = b + (c - b) * (ss_ - 1); dirs = np.cos(ph)[:, None] * dd + np.sin(ph)[:, None] * d2; tq, _, _ = Yq.isin(np.tile(mer, (len(ph), 1)), dirs, .2); rr = np.where(np.isfinite(tq), tq, np.nan)
        rr = np.where(np.isnan(rr), np.nanmedian(rr), rr); rr = g1(rr, 1.5, mode="nearest") + .0028 + .0050 * o * ss(1.45, 1.06, ss_) * np.cos(ph) ** 2; G[i] = mer + dirs * rr[:, None]
    G = g1(G, 1.0, axis=0, mode="nearest"); vg, fg = Y.levha(G, .0032, .6); Wg = np.zeros((len(vg), T.W.shape[1])); Wg[:, bi(sd + "LowerArm")] = 1
    tek("kolkoruma", vg, fg, boya(vg, fg, METAL, .5, .02, yum=4), Wg); Yu = K.Yuzey(np.r_[v, vg], np.r_[f, fg + len(v)])
    for ss_ in (1.20, 1.76):                                                                            # iki siyah kayış: kolluğun ve ısıtıcının üstünden
        mer = b + (c - b) * (ss_ - 1); A = np.linspace(0, 2 * np.pi, 48, endpoint=False); dirs = np.cos(A)[:, None] * dd + np.sin(A)[:, None] * d2; q, _ = At.at(Yu, mer + dirs * .0, dirs, .10)
        q = g1(q, 1.0, axis=0, mode="wrap"); vv, ff, _ = Y.supur(q + dirs * .0004, dirs, np.tile(ef, (48, 1)), Y.yuvar(.0022, .0100 * o, .0010) - [.0008, .0050 * o], True); Wk = np.zeros((len(vv), T.W.shape[1])); Wk[:, bi(sd + "LowerArm")] = 1; tek("kol_kayis", vv, ff, SIYAH * 1.3, Wk)

ag = {}
for p in T.parca: ag[p["ad"]] = ag.get(p["ad"], 0) + len(p["f"])
print("üçgen", sum(ag.values()), sorted(ag.items(), key=lambda q: -q[1])[:18]); T.sade(HED)
def birles(ad):
    L = [p for p in T.parca if p["ad"] == ad]; V = np.concatenate([p["v"] for p in L]); F = np.concatenate([p["f"] + sum(len(q["v"]) for q in L[:i]) for i, p in enumerate(L)]); return V, F
Vz, Fz = birles("zirh"); Vi, Fi = birles("ic"); Cz = np.concatenate([p["c"][:, :3] for p in T.parca if p["ad"] == "zirh"]); Fz = Fz[(Cz[Fz].mean(2) > .40).all(1)]; Yz_ = K.Yuzey(Vz, Fz); ni = K.normaller(Vi, Fi); tz = Yz_.isin(Vi + ni * .03, -ni, .06)[0]          # yalnız dış yüz (astar koyu)
delen = np.isfinite(tz) & (tz > .0302) & (tz < .045); print("DELEN (zırhın altından çıkan üst köşesi)", int(delen.sum()), np.round(Vi[delen][:6], 3).tolist())
if os.environ.get("DBG_RENK"):                                                                      # ölçüm: parça renkleri
    for p_ in T.parca:
        if p_["ad"] in ("ic", "ic_bogaz"): p_["c"] = np.tile([.1, .9, .1], (len(p_["v"]), 1))
        if p_["ad"] == "ten": p_["c"] = np.tile([.1, .3, .9], (len(p_["v"]), 1))
os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); T.yaz("set_anbu_" + g, "ozgun"); print("BITTI set_anbu", g)
