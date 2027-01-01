"""set_anbu_konoha (ANBU Shōzoku: Gece) ANİMEDEN, EN BAŞTAN (2026-12-27). Oyundaki tanım: "kolsuz siyah üst, gri metal göğüs plakası, kol koruyucular, siyah tabi".
Ortak ANBU temeli kaynaktan (refs/kiyafet/anbu/Yamato_Anbu_Uniform.png, refs/anbu_s/Kakashi_ANBU_uniform.png, Konoha_Anbu.png): kolsuz boğazlı siyah üst, çıplak omuz, sol omuzda dövme.
Geceyi ayıran: dolgulu yelek yerine ÖNDE VE ARKADA AYRI İKİ SERT METAL PLAKA (önde orta sırt, kenarı kıvrık koyu pervaz, üst kenarda perçin, omuzdan ince siyah deri kayış
ve metal toka, yanlarda boşluğu bağlayan ikişer kayış); siyah kol ısıtıcı üstünde ÜÇ PARÇALI metal önkolluk; dar siyah pantolon, DİZE DEK siyah sargı ve önünde metal
kaval plakası; sağ uylukta siyah kunai kılıfı; belde siyah kemer + arkada çanta; tabiyi ayak_bak takar. Beyaz hiçbir şey yok (gece).
python y_anbu_gece.py <m|f>  → _tmp/kiyafet_bl/ozgun/set_anbu_konoha_<g>.bin   sonra oz_bitir.py + ayak_bak.py"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, kit as K, yeni as Y, takim as TK
from kit import ss, nrm
from atolye import At
from scipy.ndimage import gaussian_filter1d as g1
g = sys.argv[1] if len(sys.argv) > 1 else "m"; T = Y.Terzi("anbu_gece", g); o = T.o; j = T.j; er = g == "m"; AD = T.P.ad; bi = AD.index
UP, ON = np.array([0, 1.0, 0]), np.array([0, 0, 1.0])
ICR = np.array([.070, .070, .080]); MET = np.array([.640, .655, .700]); METK = MET * .62; DERI = np.array([.055, .052, .058]); KAYIS = np.array([.200, .198, .215]); PANT = np.array([.120, .120, .133]); GRI = np.array([.545, .548, .610]); GRIK = GRI * .68; SIYAH = np.array([.062, .062, .070])
BEYAZ = np.array([.90, .89, .85]); SARGI = np.array([.165, .165, .175]); METAL = np.array([.56, .57, .60]); KIR = np.array([.60, .075, .085]); TEN = np.array([.9, .72, .58])
boya = lambda v, f, c, cu=.9, le=.03, ol=.16, yum=8, e0=.0016: TK.boya(v, f, c, cukur=cu, leke=le, olcek=ol, yum=yum, e0=e0)[:, :3]
kalca = j["Hips"][1]; uc = j["UpperChest"][1]; ny = j["Neck"][1]; zn = j["Neck"][2]; diz = j["LeftLowerLeg"][1]; ay = j["LeftFoot"][1]
HED = {}
XS, WS = .080 * o, .040 * o                                                                          # omuz kayışının geçtiği yer (omuz_agirligi için)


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
Wi = omuz_agirligi(K.agirlik(v, f, T.Y, T.W, 10), v, XS + WS / 2); iv, iW, Yi_f = v.copy(), Wi, f.copy(); Yi = K.Yuzey(v, f)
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

# ================================================================ 3) dar siyah pantolon (dizin altında sargıya girer)
bel = kalca + .052 * o; sb = diz - .050 * o
kb = T.govde_boru(j["LeftUpperLeg"][1] - .01, bel + .02, lambda y, A: .0085 * o, sark=.06)
def pay_p(y):
    bol = .0085 + .0030 * ss(bel - .06, bel - .22, y) + .0050 * np.exp(-((y - sb - .030 * o) / (.026 * o)) ** 2); k = ss(sb + .016 * o, sb - .004, y); return (bol * (1 - k) + .0040 * k) * o
def alan_p(p): d, fi, w = T.Y.isaretli(p, 8); return Y.smin(d - pay_p(p[:, 1]), T.boru_uzak(p, kb), .008)
v, f = K.sdf_ag(alan_p, [-.30, sb - .03, -.22], [.30, bel + .03, .22], h=.0090, yum=1.3, duz=5); v, f = K.kes(v, f, bel - v[:, 1]); v, f = K.kes(v, f, v[:, 1] - (sb - .004)); v, f = K.en_buyuk(v, f); v = K.kenar_duz(v, f)
n = K.normaller(v, f); x, y, z = v.T; ba = np.where(x > 0, 1, -1); lx = x - ba * np.interp(y, [ay, diz, j["LeftUpperLeg"][1]], [abs(j["LeftFoot"][0]), abs(j["LeftLowerLeg"][0]), abs(j["LeftUpperLeg"][0])]); an = np.arctan2(lx * ba, z)
h = .0024 * np.exp(-((y - sb - .028 * o) / .024) ** 2) * np.sin(y * 140 + 1.1 * np.sin(an * 2 + ba))                                              # sargı üstünde hafif kabarma
h += .0012 * ss(diz + .04, diz + .20, y) * ss(kalca - .10, kalca - .22, y) * np.sin(an * 5 + y * 30)                                               # uylukta ince uzun katlar
v = K.duzle(v + n * (h * o)[:, None], f, 1); Wp = K.agirlik(v, f, T.Y, T.W, 16); Wh = np.zeros_like(Wp); Wh[:, bi("Hips")] = 1; kb_ = ss(kalca - .035 * o, kalca + .025 * o, v[:, 1])[:, None]; Wp = Wp * (1 - kb_) + Wh * kb_
pv, pW = v.copy(), Wp; Yk = K.Yuzey(v, f); V2, F2, src, ast = K.kenarla(v, f, .0030, .010, adim=3); tek("pant", V2, F2, boya(v, f, PANT * .80, .8, .02, yum=12)[src], Wp[src]); HED["pant"] = 2800

# ---- dize dek siyah sargı + önünde metal kaval plakası (iki kayışla)
for sd, y_ in Y.YON.items():
    a, b = j[sd + "LowerLeg"], j[sd + "Foot"]; ek = nrm((b - a)[None])[0]; y0_, y1_ = ay + .040 * o, sb + .014 * o; n_ = max(8, int(round((y1_ - y0_) / (.0170 * o)))); SV, SF = [], []
    for i in range(n_):
        yy = y0_ + (i + .5) * (y1_ - y0_) / n_; t_ = (a[1] - yy) / (a[1] - b[1]); mer = a + (b - a) * t_; e = (.12, -.09)[i % 2]
        vv, ff, _, _, _ = Y.halka(T, T.Y, mer, -ek, .0195 * o, .0022, yuk=.0052 * o + .0004 * i, na=28, egim=(e, .03), ic=.002); tek("sargi", vv, ff, SARGI * (.55 + .12 * (i % 2))); SF.append(ff + sum(len(q) for q in SV)); SV.append(vv)
    Ys = K.Yuzey(np.concatenate(SV), np.concatenate(SF)); on_b = nrm((ON + np.array([y_ * .25, 0, 0]))[None])[0]; d2 = nrm(np.cross(-ek, on_b)[None])[0]
    s_ = np.linspace(0, 1, 26); ph = np.radians(np.linspace(-68, 68, 20)); G = np.zeros((len(s_), len(ph), 3)); RR = np.zeros((len(s_), len(ph))); ya, yb = ay + .080 * o, sb - .010 * o
    for i, q in enumerate(s_):
        yy = ya + (yb - ya) * q; t_ = (a[1] - yy) / (a[1] - b[1]); mer = a + (b - a) * t_; dirs = np.cos(ph)[:, None] * on_b + np.sin(ph)[:, None] * d2; qo, _ = At.at(Ys, np.tile(mer, (len(ph), 1)), dirs, .10)          # dıştan içe: sargının DIŞ yüzü (içten atınca sargı plakayı deliyordu)
        RR[i] = ((qo - mer) * dirs).sum(1)
    from scipy.ndimage import maximum_filter
    R_ = np.clip(RR, .02 * o, .075 * o); R_ = g1(g1(maximum_filter(R_, size=(7, 3), mode="nearest"), 1.5, axis=0, mode="nearest"), 1.5, axis=1, mode="nearest") + .0040 + .0060 * o * ss(.75, 1.0, s_)[:, None] * np.cos(ph)[None] ** 2          # sargı turları arası boşluğa inmesin: s boyunca zarf
    for i, q in enumerate(s_):
        yy = ya + (yb - ya) * q; t_ = (a[1] - yy) / (a[1] - b[1]); mer = a + (b - a) * t_; dirs = np.cos(ph)[:, None] * on_b + np.sin(ph)[:, None] * d2; G[i] = mer + dirs * R_[i][:, None]
    vg, fg = Y.levha(G, .0030, .6); Wg = np.zeros((len(vg), T.W.shape[1])); Wg[:, bi(sd + "LowerLeg")] = 1; tek("kaval", vg, fg, boya(vg, fg, MET, .5, .02, yum=4), Wg)
    Yu = K.Yuzey(np.r_[np.concatenate(SV), vg], np.r_[np.concatenate(SF), fg + sum(len(q) for q in SV)])
    for q in (.22, .78):
        yy = ya + (yb - ya) * q; t_ = (a[1] - yy) / (a[1] - b[1]); mer = a + (b - a) * t_; A = np.linspace(0, 2 * np.pi, 40, endpoint=False); dirs = np.cos(A)[:, None] * on_b + np.sin(A)[:, None] * d2; qq, _ = At.at(Yu, mer + dirs * 0, dirs, .12)
        qq = g1(qq, 1.0, axis=0, mode="wrap"); vv, ff, _ = Y.supur(qq + dirs * .0012, dirs, np.tile(-ek, (40, 1)), Y.yuvar(.0022, .0130 * o, .0010) - [.0008, .0065 * o], True); Wk = np.zeros((len(vv), T.W.shape[1])); Wk[:, bi(sd + "LowerLeg")] = 1; tek("kaval_kayis", vv, ff, KAYIS, Wk)
        i_ = int(np.argmax((dirs * on_b).sum(1) - 2 * (dirs * d2).sum(1) * y_ * 0)); nn_ = dirs[i_]; vv, ff = Y.kutu(qq[i_] + nn_ * .0042, nrm(np.cross(-ek, nn_)[None])[0], -ek, nn_, .0100 * o, .0085 * o, .0016, .0010); tek("kaval_toka", vv, ff, MET * 1.08, np.repeat(Wk[:1], len(vv), 0))

# ---- sağ uylukta siyah kunai kılıfı (iki kayış + dış yanda kutu)
a, b = j["RightUpperLeg"], j["RightLowerLeg"]; ek = nrm((b - a)[None])[0]; W1 = np.zeros((1, T.W.shape[1])); W1[0, bi("RightUpperLeg")] = 1
for t_ in (.42, .62): vv, ff, _, _, _ = Y.halka(T, Yk, a + (b - a) * t_, ek, .014 * o, .0030, na=44, ic=.003); tek("kilif_kayis", vv, ff, DERI, kopya(vv, pv, pW))
q, nq = At.at(Yk, (a + (b - a) * .52 + np.array([-.20, 0, .03]))[None], np.array([-1.0, 0, .15]), .3); Zk = disa(nq[0], np.array([-1.0, 0, .15]))[0]; Yv_ = -ek; Xk = nrm(np.cross(Yv_, Zk)[None])[0]; m0 = q[0] + Zk * .014 * o
for ad_, args, c_ in (("kilif", (m0, Xk, Yv_, Zk, .022 * o, .060 * o, .011 * o, .0045), DERI * 1.25), ("kilif_kapak", (m0 + Yv_ * .036 * o + Zk * .004, Xk, Yv_, Zk, .024 * o, .024 * o, .010 * o, .004), DERI * .9)):
    vv, ff = Y.kutu(*args); tek(ad_, vv, ff, c_, np.repeat(W1, len(vv), 0))
vv, ff = At.cit(m0 + Yv_ * .030 * o + Zk * (.014 * o + .002), Zk, .0040, .0026); tek("cit", vv, ff, MET, np.repeat(W1, len(vv), 0))

# ---- belde siyah kemer + sağ arkada çanta
yk_ = kalca + .022 * o; vv, ff, _, Pk, Nk = Y.halka(T, Yk, np.array([0, yk_, j["Hips"][2]]), UP, .030 * o, .0040, na=96, ic=.003); Wkm = kopya(vv, pv, pW); tek("kemer", vv, ff, DERI * 1.1, Wkm)
aci = np.radians(-145); dr = np.array([np.sin(aci), 0, np.cos(aci)]); q, nq = At.at(Yk, (np.array([0, yk_ - .010 * o, 0]) + dr * .14)[None], dr, .25); Zc = nrm((nq[0] * [1, 0, 1])[None])[0]; Xc = nrm(np.cross(UP, Zc)[None])[0]; mc = q[0] + Zc * .020 * o
W1 = np.zeros((1, T.W.shape[1])); W1[0, bi("Hips")] = 1
for ad_, args, c_ in (("canta", (mc, Xc, UP, Zc, .036 * o, .030 * o, .015 * o, .008), DERI * 1.3), ("canta_kapak", (mc + UP * .016 * o + Zc * .003, Xc, UP, Zc, .038 * o, .017 * o, .016 * o, .007), DERI * 1.05)):
    vv, ff = Y.kutu(*args); tek(ad_, vv, ff, c_, np.repeat(W1, len(vv), 0))

# ================================================================ 4) ÖNDE VE ARKADA AYRI İKİ METAL PLAKA
hw = T.W[:, bi("Head")] < .25; fb = T.f[hw[T.f].all(1)]; gv, gf, gk, gW = K.ayikla(T.v, fb, T.kolW[:, None], T.W.astype(float)); sec = [k for k, x in enumerate(AD) if x.startswith("J_Sec")]
gW = gW.copy(); gW[:, bi("UpperChest")] += gW[:, sec].sum(1); gW[:, sec] = 0; Yg = K.Yuzey(gv, gf); gk = gk[:, 0]
y0 = kalca + .040 * o
on_ = lambda A: ss(-.5, .5, np.cos(A))
pay = lambda y, A: (.0110 + (.002 + .004 * on_(A)) * ss(uc, y0 + .10, y) - .0040 * np.sin(A) ** 2 * ss(uc - .16, uc - .06, y)) * o
B = T.govde_boru(y0 - .03, uc + .03, pay, sark=.05)
def alan_z(p): d, fi, w = Yg.isaretli(p, 8); return Y.smin(d - (.0110 + .0030 * ss(y0 + .07 * o, y0, p[:, 1])) * o, T.boru_uzak(p, B), .010)          # alt kenarda üstün etek katları plakayı delmesin
v0, f0 = K.sdf_ag(alan_z, [-.34, y0 - .05, -.27], [.34, uc + .12 * o, .31], h=.0085, yum=1.6, duz=6); v0, f0 = K.en_buyuk(v0, f0); Y0 = K.Yuzey(v0, f0)
zs = float(np.median(v0[np.abs(v0[:, 1] - (uc - .06 * o)) < .01][:, 2])); GW = .036 * o
def plaka_kes(p):
    """üst: önde boyun altında yuvarlak oyuk, arkada sığ; omuz kayışının dışında kol oyuğuna iner. alt: önde ortada hafif sivri. yanda iki plaka arası boşluk"""
    x, y, z = p.T; ax = np.abs(x); on = ss(-.02, .02, z - zs)
    yt = (uc + .060 * o - .026 * o * np.exp(-(x / (.070 * o)) ** 2)) * (1 - on) + (uc + .050 * o - .044 * o * np.exp(-(x / (.060 * o)) ** 2)) * on; yt = yt - 1.5 * np.maximum(ax - .092 * o, 0)
    yb = y0 - .016 * o * np.exp(-(x / (.050 * o)) ** 2) * on
    return np.minimum(np.minimum(yt - y, y - yb), np.maximum(np.abs(z - zs) - GW / 2, .07 - ax))
v, f = K.kes(v0, f0, plaka_kes(v0)); v, f = K.kes(v, f, kol_oyuk(v, -.010 * o, .086 * o))
P2 = []
for sg in (1, -1):
    vq, fq = K.kes(v, f, sg * (v[:, 2] - zs)); vq, fq = K.en_buyuk(vq, fq); P2.append((vq, fq))
v = np.r_[P2[0][0], P2[1][0]]; f = np.r_[P2[0][1], P2[1][1] + len(P2[0][0])]; v = K.kenar_duz(v, f, sig=.010)
kol_l = [l for l in K.donguler(f) if np.abs(v[l][:, 0]).mean() > .09]; kolt = float(np.median([v[l][:, 1].max() for l in kol_l])) - .06 * o if kol_l else uc - .06
print("PLAKA köşe", len(v), "ön", len(P2[0][0]), "arka", len(P2[1][0]), "döngü", sorted([len(l) for l in K.donguler(f)])[::-1])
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
n = K.normaller(v, f); on = ss(-.02, .02, v[:, 2] - zs); v = K.duzle(v + n * (.0024 * o * np.exp(-(v[:, 0] / (.011 * o)) ** 2) * on * ss(y0, y0 + .04, v[:, 1]))[:, None], f, 1)          # önde orta sırt
Wv = al0(v); Yv = K.Yuzey(v, f)
V2, F2, src, ast = K.kenarla(v, f, .0046, .016, adim=4); c = boya(v, f, MET, .55, .02, yum=6)[src]; c = np.where(((ast > .2) & (ast < .6))[:, None], METK * 1.1, c); c = np.where((ast > .6)[:, None], METK * .6, c)
tek("plaka", V2, F2, c, Wv[src]); HED["plaka"] = 6000
# ---- üst kenar boyunca perçin (kenardan 1 cm içeride, ~3,4 cm arayla)
nv_ = K.normaller(v, f)
for l in K.donguler(f):
    P = v[l]; m = P[:, 1] > uc - .02 * o
    if m.sum() < 8: continue
    for seg in ([np.arange(len(l))] if m.all() else Y.bol_dongu(np.arange(len(l)), m)[0]):
        if len(seg) < 4: continue
        Q = Y.yeniden(P[seg], max(3, int(np.linalg.norm(np.diff(P[seg], axis=0), axis=1).sum() / (.034 * o)) + 1))
        for qp in Q[1:-1]:
            q, fi_, w_, _ = Yv.yakin((qp - UP * .010 * o)[None]); nn_ = nrm(Yv.al(nv_, fi_, w_))[0]; vv, ff = At.cit(q[0] + nn_ * .0008, nn_, .0034, .0022, 8); tek("percin", vv, ff, MET * 1.12, al0(vv))
# ---- omuzdan geçen kayış: x = ±8 cm düzleminde omzun çevresinden yay boyunca DIŞTAN ışın → en üst kat (öndeki ve arkadaki plakanın üstüne biner) + plakanın üst kenarında metal toka
Yust = K.Yuzey(np.r_[iv, v], np.r_[Yi_f, f + len(iv)])
def ytf(x, on): return (uc + .050 * o - .044 * o * np.exp(-(x / (.060 * o)) ** 2)) if on else (uc + .060 * o - .026 * o * np.exp(-(x / (.070 * o)) ** 2))
for sg in (1, -1):
    xk = sg * .080 * o; mer = np.array([xk, uc - .02 * o, zs]); th = np.radians(np.linspace(-62, 242, 140)); dirs = np.stack([0 * th, np.sin(th), np.cos(th)], 1)
    Pq, _ = At.at(Yust, np.tile(mer, (len(th), 1)), dirs, .30); Pq = Pq[Pq[:, 1] > ytf(xk, True) - .045 * o]
    vv, ff, _ = Y.serit(Yust, Pq, .022 * o, .0030, yuk=.0010, yum=2.0, adim=.006); tek("omuz_kayis", vv, ff, KAYIS, kopya(vv, np.r_[iv, v], np.r_[iW, Wv]))
    for on in (True, False):
        yy = ytf(xk, on) + .012 * o; k_ = (Pq[:, 2] > zs) if on else (Pq[:, 2] < zs); i_ = int(np.argmin(np.abs(Pq[:, 1] - yy) + 9 * ~k_)); qn = Yust.yakin(Pq[i_][None]); nn_ = nrm(Yust.al(Yust.n, qn[1], qn[2]))[0]
        tg = nrm((Pq[min(i_ + 1, len(Pq) - 1)] - Pq[max(i_ - 1, 0)])[None])[0]; Xb = nrm(np.cross(tg, nn_)[None])[0]
        vv, ff = Y.kutu(qn[0][0] + nn_ * .0045, Xb, tg, nn_, .0150 * o, .0100 * o, .0018, .0012); tek("toka", vv, ff, MET * 1.05, kopya(vv, np.r_[iv, v], np.r_[iW, Wv]))
        vv, ff = Y.kutu(qn[0][0] + nn_ * .0060, Xb, tg, nn_, .0090 * o, .0045 * o, .0012, .0008); tek("toka_ic", vv, ff, METK * .6, kopya(vv, np.r_[iv, v], np.r_[iW, Wv]))
# ---- yanda iki plaka arasını bağlayan ikişer kayış
for sg in (1, -1):
    for yy in (y0 + .060 * o, y0 + .130 * o):
        Zt = np.array([sg * 1.0, 0, 0]); Xt = nrm(np.cross(UP, Zt)[None])[0]; Yt_ = np.cross(Zt, Xt); tq = Y0.isin(np.array([[0, yy, zs]]), Zt[None], .4)[0][0]          # içten dışa: gövdenin yanı (dıştan atınca kola çarpıyordu)
        m0 = np.array([0, yy, zs]) + Zt * (tq + .0040)
        vv, ff = Y.kutu(m0, Xt, Yt_, Zt, GW / 2 + .016 * o, .0070 * o, .0018, .0012); tek("yan_kayis", vv, ff, DERI, al0(vv))
        vv, ff = Y.kutu(m0 + Zt * .0022, Xt, Yt_, Zt, .0065 * o, .0085 * o, .0014, .0010); tek("yan_toka", vv, ff, MET, al0(vv))

# ================================================================ 5) siyah kol ısıtıcı + üç parçalı metal önkolluk
T_ALT = 1.95
def alan_k(p):
    d, fi, w = T.Y.isaretli(p, 8); t = np.where(p[:, 0] > 0, T.kol_t(p, "Left")[0], T.kol_t(p, "Right")[0]); return d - (.0040 + .0014 * ss(1.0, 1.6, t) + .0008 * ss(T_ALT - .25, T_ALT, t)) * o
for sd, y_ in Y.YON.items():
    a, b, c = j[sd + "UpperArm"], j[sd + "LowerArm"], j[sd + "Hand"]; P_ = np.stack([a + (b - a) * T_UST, b, c]); lo = P_.min(0) - .09; hi = P_.max(0) + .09
    v, f = K.sdf_ag(alan_k, lo, hi, h=.0062, yum=1.1, duz=4); t, d = T.kol_t(v, sd); v, f = K.kes(v, f, np.where((v[:, 0] * y_ > .05) & (d < .10), np.minimum(t - T_UST, T_ALT - t) * .28, -1)); v, f = K.en_buyuk(v, f); v = K.kenar_duz(v, f, sig=.006)
    n = K.normaller(v, f); t, _ = T.kol_t(v, sd); ka = np.arctan2(v[:, 2] - b[2], (v[:, 0] - b[0]) * y_)
    v = K.duzle(v + n * (.0010 * o * (np.sin(t * 40 + 1.2 * np.sin(ka * 2)) * ss(T_ALT - .30, T_ALT - .08, t) + .8 * np.sin(t * 30 + ka) * np.exp(-((t - 1.0) / .10) ** 2)))[:, None], f, 1); W = K.agirlik(v, f, T.Y, T.W, 8)
    V2, F2, src, ast = K.kenarla(v, f, .0026, .008, adim=3); tek("kolluk", V2, F2, np.where((ast > .6)[:, None], SIYAH * .7, boya(v, f, SIYAH, .7, .015, yum=8)[src]), W[src]); HED["kolluk"] = 2200
    Yq = K.Yuzey(v, f); ef = nrm((c - b)[None])[0]; dd = dis_yon(sd, y_, ef); d2 = np.cross(ef, dd); Wg = np.zeros((1, T.W.shape[1])); Wg[0, bi(sd + "LowerArm")] = 1; LV, LF = [], []
    for k_, (s0, s1) in enumerate(((1.08, 1.38), (1.33, 1.63), (1.58, 1.90))):                    # üç lam: dirsekten bileğe, her biri bir öncekinin üstüne biner
        s_ = np.linspace(s0, s1, 12); ph = np.radians(np.linspace(-100, 100, 24)); G = np.zeros((len(s_), len(ph), 3))
        for i, ss_ in enumerate(s_):
            mer = b + (c - b) * (ss_ - 1); dirs = np.cos(ph)[:, None] * dd + np.sin(ph)[:, None] * d2; tq = Yq.isin(np.tile(mer, (len(ph), 1)), dirs, .2)[0]; rr = np.where(np.isfinite(tq), tq, np.nan)
            rr = np.where(np.isnan(rr), np.nanmedian(rr), rr); rr = g1(rr, 1.5, mode="nearest") + .0030 + .0028 * k_ + .0030 * o * ss(s0 + .08, s0, ss_); G[i] = mer + dirs * rr[:, None]
        vg, fg = Y.levha(G, .0028, .6); tek("bilek_lam", vg, fg, boya(vg, fg, MET * (1 - .04 * k_), .5, .02, yum=3), np.repeat(Wg, len(vg), 0)); LF.append(fg + sum(len(q) for q in LV)); LV.append(vg)
    Yu = K.Yuzey(np.r_[v, np.concatenate(LV)], np.r_[f, np.concatenate(LF) + len(v)])
    for ss_ in (1.22, 1.75):
        mer = b + (c - b) * (ss_ - 1); A = np.linspace(0, 2 * np.pi, 48, endpoint=False); dirs = np.cos(A)[:, None] * dd + np.sin(A)[:, None] * d2; q, _ = At.at(Yu, mer + dirs * 0, dirs, .10)
        q = g1(q, 1.0, axis=0, mode="wrap"); vv, ff, _ = Y.supur(q + dirs * .0012, dirs, np.tile(ef, (48, 1)), Y.yuvar(.0020, .0085 * o, .0009) - [.0008, .0042 * o], True); tek("kol_kayis", vv, ff, DERI, np.repeat(Wg, len(vv), 0))

ag = {}
for p in T.parca: ag[p["ad"]] = ag.get(p["ad"], 0) + len(p["f"])
print("üçgen", sum(ag.values()), sorted(ag.items(), key=lambda q: -q[1])[:18]); T.sade(HED)
os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); T.yaz("set_anbu_konoha_" + g, "ozgun"); print("BITTI set_anbu_konoha", g)
