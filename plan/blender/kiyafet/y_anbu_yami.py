"""set_anbu_yami (ANBU Shōzoku: Yami) EN BAŞTAN (2026-12-27). Tasarım oyundaki hâlinden (gear.gd tanımı + set_el_o.gd _yami; eski oyun görüntüsü
_tmp/kiyafet_bl/kiyas/set_anbu_yami_yeni.jpg tek sütunlar): kolsuz boğazlı siyah üst, ÖNDE VE ARKADA DÜZ GRİ PLAKA (yuvarlak köşeli dikdörtgen, kalın kıvrık kenar,
perçinsiz), omuzdan geçen koyu gri kayış + önde tek metal toka, yanda iki plakayı bağlayan ikişer ince kayış; DİRSEĞİ AŞAN siyah kol ısıtıcı (pazının ortasından
bileğe, ağzı kalın kıvrık, bilekte büzgü) + dış önkolda dört perçinli metal plaka; sol pazıda iki tur beyaz bant + dövme; dar siyah pantolon dizin altında
DİKEY FİTİLLİ siyah bacak ısıtıcısına girer (ağzı kıvrık, bilekte büzgü); SAĞ DİZDE dört tur beyaz sargı. Ortak ANBU temeli (üst, çıplak omuz, dövme)
kaynaktan: refs/kiyafet/anbu/Yamato_Anbu_Uniform.png, refs/anbu_s/Kakashi_ANBU_uniform.png, Konoha_Anbu.png; bacak / kol ısıtıcı refs/anbu_s/Itachi_ANBU_Online.png.
python y_anbu_yami.py <m|f>  → _tmp/kiyafet_bl/ozgun/set_anbu_yami_<g>.bin   sonra oz_bitir.py + ayak_bak.py"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, kit as K, yeni as Y, takim as TK
from kit import ss, nrm
from atolye import At
from scipy.ndimage import gaussian_filter1d as g1
g = sys.argv[1] if len(sys.argv) > 1 else "m"; T = Y.Terzi("anbu_yami", g); o = T.o; j = T.j; er = g == "m"; AD = T.P.ad; bi = AD.index
UP, ON = np.array([0, 1.0, 0]), np.array([0, 0, 1.0])
ICR = np.array([.070, .070, .080]); PL = np.array([.700, .680, .740]); PLK = PL * .62; MET = np.array([.580, .580, .560]); DERI = np.array([.055, .052, .058]); KAYIS = np.array([.200, .198, .215]); PANT = np.array([.120, .120, .133]); GRI = np.array([.545, .548, .610]); GRIK = GRI * .68; SIYAH = np.array([.062, .062, .070])
BEYAZ = np.array([.90, .89, .85]); SARGI = np.array([.165, .165, .175]); METAL = np.array([.56, .57, .60]); KIR = np.array([.60, .075, .085]); TEN = np.array([.9, .72, .58])
boya = lambda v, f, c, cu=.9, le=.03, ol=.16, yum=8, e0=.0016: TK.boya(v, f, c, cukur=cu, leke=le, olcek=ol, yum=yum, e0=e0)[:, :3]
kalca = j["Hips"][1]; uc = j["UpperChest"][1]; ny = j["Neck"][1]; zn = j["Neck"][2]; diz = j["LeftLowerLeg"][1]; ay = j["LeftFoot"][1]
HED = {}
XS, WS = .072 * o, .040 * o                                                                          # omuz kayışının geçtiği yer (omuz_agirligi için)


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
ic_alt = kalca + .028 * o; Q0, RK = -.004 * o, .080 * o                                                 # kol oyuğu: omuz başı çıplak (Kakashi, Yamato)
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
T_UST = .60                                                                                            # kol ısıtıcının üst ağzı: pazının ortası (dirseği aşan ısıtıcı)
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

# ---- sol pazıda iki tur beyaz bant (ısıtıcının hemen üstünde, dövmenin altında)
a, b = j["LeftUpperArm"], j["LeftLowerArm"]; e = nrm((b - a)[None])[0]
for i, t_ in enumerate((T_UST - .135, T_UST - .068)):
    vv, ff, _, _, _ = Y.halka(T, Yt, a + (b - a) * t_, e, .0125 * o, .0034, yuk=.0004, na=44, egim=((.05, -.04)[i], .02), ic=.0015); tek("pazi_bant", vv, ff, BEYAZ * (1 - .05 * i), kopya(vv, tv, tW))

# ================================================================ 3) dar siyah pantolon (dizin altında bacak ısıtıcısının içine girer)
bel = kalca + .052 * o; LW_UST = diz - .040 * o; LW_ALT = ay + .020 * o; sb = LW_UST - .022 * o
kb = T.govde_boru(j["LeftUpperLeg"][1] - .01, bel + .02, lambda y, A: .0080 * o, sark=.06)
def pay_p(y):
    bol = .0118 + .0042 * ss(bel - .06, bel - .22, y) + .0034 * np.exp(-((y - LW_UST - .018 * o) / (.020 * o)) ** 2); k = ss(sb + .020 * o, sb - .004, y); return (bol * (1 - k) + .0036 * k) * o
def alan_p(p): d, fi, w = T.Y.isaretli(p, 8); return Y.smin(d - pay_p(p[:, 1]), T.boru_uzak(p, kb), .008)
v, f = K.sdf_ag(alan_p, [-.30, sb - .03, -.22], [.30, bel + .03, .22], h=.0090, yum=1.3, duz=5); v, f = K.kes(v, f, bel - v[:, 1]); v, f = K.kes(v, f, v[:, 1] - (sb - .004)); v, f = K.en_buyuk(v, f); v = K.kenar_duz(v, f)
n = K.normaller(v, f); x, y, z = v.T; ba = np.where(x > 0, 1, -1); lx = x - ba * np.interp(y, [ay, diz, j["LeftUpperLeg"][1]], [abs(j["LeftFoot"][0]), abs(j["LeftLowerLeg"][0]), abs(j["LeftUpperLeg"][0])]); an = np.arctan2(lx * ba, z)
h = .0012 * ss(diz + .04, diz + .20, y) * ss(kalca - .10, kalca - .22, y) * np.sin(an * 5 + y * 30)                                               # uylukta ince uzun katlar
h += .0016 * np.exp(-((y - LW_UST - .016 * o) / .016) ** 2) * np.sin(y * 150 + 1.1 * np.sin(an * 2 + ba))                                       # ısıtıcı ağzının üstünde hafif kabarma
v = K.duzle(v + n * (h * o)[:, None], f, 1); Wp = K.agirlik(v, f, T.Y, T.W, 16); Wh = np.zeros_like(Wp); Wh[:, bi("Hips")] = 1; kb_ = ss(kalca - .035 * o, kalca + .025 * o, v[:, 1])[:, None]; Wp = Wp * (1 - kb_) + Wh * kb_
pv, pW = v.copy(), Wp; Yk = K.Yuzey(v, f); V2, F2, src, ast = K.kenarla(v, f, .0030, .010, adim=3); tek("pant", V2, F2, boya(v, f, PANT * .80, .8, .02, yum=12)[src], Wp[src]); HED["pant"] = 2800

# ---- sağ dizde dört tur beyaz sargı (dizin 4 cm üstünden 2 cm altına; ısıtıcının ağzına inmez)
ua, a, b = j["RightUpperLeg"], j["RightLowerLeg"], j["RightFoot"]
for i, yy in enumerate(np.linspace(diz - .020 * o, diz + .040 * o, 4)):
    if yy >= a[1]: mer = ua + (a - ua) * (ua[1] - yy) / (ua[1] - a[1]); ek = nrm((a - ua)[None])[0]
    else: mer = a + (b - a) * (a[1] - yy) / (a[1] - b[1]); ek = nrm((b - a)[None])[0]
    vv, ff, _, _, _ = Y.halka(T, Yk, mer, ek, .0158 * o, .0042, yuk=.0008, na=40, egim=((.10, -.08)[i % 2], .03), ic=.002); tek("diz_sargi", vv, ff, BEYAZ * (1 - .06 * (i % 2)), kopya(vv, pv, pW))

# ================================================================ 4) dikey fitilli siyah bacak ısıtıcısı (diz altından bileğe; ağzı kıvrık, bilekte büzgü)
def alan_l(p): d, fi, w = T.Y.isaretli(p, 8); y = p[:, 1]; return d - (.0098 + .0016 * ss(LW_UST - .05 * o, LW_UST, y) + .0012 * ss(LW_ALT + .04 * o, LW_ALT, y)) * o
for sd, y_ in Y.YON.items():
    lo = np.array([0 if y_ > 0 else -.32, LW_ALT - .03, -.22]); hi = np.array([.32 if y_ > 0 else 0, LW_UST + .03, .22])
    v, f = K.sdf_ag(alan_l, lo, hi, h=.0050, yum=1.2, duz=4); v, f = K.kes(v, f, LW_UST - v[:, 1]); v, f = K.kes(v, f, v[:, 1] - LW_ALT); v, f = K.en_buyuk(v, f); v = K.kenar_duz(v, f, sig=.006)
    a, b = j[sd + "LowerLeg"], j[sd + "Foot"]; ek = nrm((b - a)[None])[0]; r_ = v - a - np.outer((v - a) @ ek, ek); ang = np.arctan2(r_[:, 0] * y_, r_[:, 2]); y = v[:, 1]; n = K.normaller(v, f)
    fit = np.cos(ang * 14); h = .0015 * fit * ss(LW_ALT + .012, LW_ALT + .05, y) + .0020 * np.sin(y * 250 + ang) * ss(LW_ALT + .05 * o, LW_ALT + .012, y)
    v = v + n * (h * o)[:, None]; W = K.agirlik(v, f, T.Y, T.W, 8); lv, lW, lf = v.copy(), W, f
    c = boya(v, f, SIYAH, .7, .015, yum=8) * (.78 + .22 * (.5 + .5 * fit))[:, None]
    V2, F2, src, ast = K.kenarla(v, f, .0026, .008, adim=3); tek("bacaklik", V2, F2, np.where((ast > .6)[:, None], SIYAH * .7, c[src]), W[src]); HED["bacaklik"] = 3200
    for l in K.donguler(f):                                                                            # üst ağız: kalın kıvrık kenar
        P = v[l]
        if P[:, 1].mean() < LW_UST - .03 * o: continue
        P = Y.yumusat(Y.yeniden(P, 64, True), 1.5, True); N = P - a - np.outer((P - a) @ ek, ek); N = nrm(N)
        vv, ff, _ = Y.supur(P, N, np.tile(ek, (64, 1)), Y.yuvar(.0068, .018 * o, .0030) - [.0026, .004 * o], True); tek("bacaklik_agiz", vv, ff, SIYAH * 1.18, kopya(vv, lv, lW)); HED["bacaklik_agiz"] = 500

# ================================================================ 5) ÖNDE VE ARKADA DÜZ GRİ PLAKA (yuvarlak köşeli dikdörtgen, kalın kıvrık kenar)
hw = T.W[:, bi("Head")] < .25; fb = T.f[hw[T.f].all(1)]; gv, gf, gk, gW = K.ayikla(T.v, fb, T.kolW[:, None], T.W.astype(float)); sec = [k for k, x in enumerate(AD) if x.startswith("J_Sec")]
gW = gW.copy(); gW[:, bi("UpperChest")] += gW[:, sec].sum(1); gW[:, sec] = 0; Yg = K.Yuzey(gv, gf); gk = gk[:, 0]
y0 = kalca + .030 * o; ytop = ny - .072 * o; RC = .032 * o
on_ = lambda A: ss(-.5, .5, np.cos(A))
pay = lambda y, A: (.0110 + (.002 + .003 * on_(A)) * ss(uc, y0 + .10, y) - .0040 * np.sin(A) ** 2 * ss(uc - .16, uc - .06, y)) * o
B = T.govde_boru(y0 - .03, ytop + .03, pay, sark=.05)
def alan_z(p): d, fi, w = Yg.isaretli(p, 8); return Y.smin(d - (.0110 + .0030 * ss(y0 + .07 * o, y0, p[:, 1])) * o, T.boru_uzak(p, B), .010)
v0, f0 = K.sdf_ag(alan_z, [-.34, y0 - .05, -.27], [.34, ytop + .08 * o, .31], h=.0085, yum=1.6, duz=6); v0, f0 = K.en_buyuk(v0, f0); Y0 = K.Yuzey(v0, f0)
zs = float(np.median(v0[np.abs(v0[:, 1] - (uc - .06 * o)) < .01][:, 2]))
tm = (T.kolW < .1) & (T.kafaW < .1) & (T.bacW < .3); tg = (T.kolW < .5) & (T.kafaW < .1) & (T.bacW < .3); YS = np.linspace(y0 - .05, ytop + .05, 40)
HW = np.array([np.abs(T.v[tg & (np.abs(T.v[:, 1] - yy) < .012), 0]).max() if (tg & (np.abs(T.v[:, 1] - yy) < .012)).sum() > 3 else np.nan for yy in YS]); ok = np.isfinite(HW); HW = g1(np.interp(YS, YS[ok], HW[ok]), 2, mode="nearest")
xl = lambda y: 1.0 * np.interp(y, YS, HW)                                                            # plaka gövdenin önünü koltuk altına dek örter (oyundaki tasarım), yanlar açık
def plaka_kes(p):
    """yuvarlak köşeli dikdörtgen (önden bakışta x-y): içi > 0"""
    x, y, z = p.T; qx = np.abs(x) - xl(y) + RC; qy = np.maximum(y - ytop, y0 - y) + RC
    return -(np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - RC)
v, f = K.kes(v0, f0, plaka_kes(v0)); v, f = K.kes(v, f, kol_oyuk(v, -.010 * o, .086 * o))
P2 = []
for sg in (1, -1):
    vq, fq = K.kes(v, f, sg * (v[:, 2] - zs)); vq, fq = K.en_buyuk(vq, fq); P2.append((vq, fq))
v = np.r_[P2[0][0], P2[1][0]]; f = np.r_[P2[0][1], P2[1][1] + len(P2[0][0])]; v = K.kenar_duz(v, f, sig=.010)
kolt = uc - .06
print("PLAKA köşe", len(v), "ön", len(P2[0][0]), "arka", len(P2[1][0]), "döngü", sorted([len(l) for l in K.donguler(f)])[::-1], "yarı en (göğüs)", round(float(xl(uc - .05 * o)), 3))
def govde_agirligi(v, f, W, kolt, tur=560):
    """koltuk altından aşağıda kol etkisi yok; gövde yalnız bel-göğüs dörtlüsüne bağlanır"""
    W = W.copy(); on = [k for k, x in enumerate(AD) if any(q in x for q in ("LowerArm", "Hand", "Thumb", "Index", "Middle", "Ring", "Little"))]; us = [k for k, x in enumerate(AD) if "UpperArm" in x]
    W[:, on] = 0; W[:, us] *= ss(kolt - .03, kolt + .05, v[:, 1])[:, None]; W[W.sum(1) < .05, bi("Spine")] = 1; W /= W.sum(1, keepdims=True); Lm = K.komsu(f, len(v)); kt = kolt + .12 * ss(.13, .06, np.abs(v[:, 0])); m = (.6 * ss(kt + .02, kt - .07, v[:, 1]))[:, None]
    for _ in range(12): W = .5 * W + .5 * (Lm @ W)
    for _ in range(tur): W = W * (1 - m) + m * (Lm @ W)
    W = W / W.sum(1, keepdims=True); dort = [bi(x) for x in ("Hips", "Spine", "Chest", "UpperChest")]; dis = [k for k in range(len(AD)) if k not in dort]; m = ss(kolt - .01, kolt + .08, v[:, 1])[:, None]; W[:, dort[3]] += (W[:, dis] * (1 - m)).sum(1); W[:, dis] *= m; return W / W.sum(1, keepdims=True)
def halka_agirligi(v, W, kolt):
    """koltuk altından aşağıda her yükseklik gövdenin o yükseklikteki çevre ortalamasını alır: plaka omurgayla bükülür, kırılmaz"""
    dort = [bi(x) for x in ("Hips", "Spine", "Chest", "UpperChest")]
    Wt = T.W[:, dort].copy(); Wt[:, 3] += T.W[:, sec].sum(1); Wt = Wt / np.maximum(Wt.sum(1, keepdims=True), 1e-6); ys = np.linspace(v[:, 1].min() - .01, kolt + .08, 48); H = np.full((len(ys), 4), np.nan)
    for i, y in enumerate(ys):
        k = tm & (np.abs(T.v[:, 1] - y) < .018)
        if k.sum() > 5: H[i] = Wt[k].mean(0)
    ok = ~np.isnan(H[:, 0]); H = np.stack([np.interp(ys, ys[ok], H[ok, c]) for c in range(4)], 1); H = g1(H, 1.5, axis=0, mode="nearest")
    R = np.zeros_like(W); R[:, dort] = np.stack([np.interp(v[:, 1], ys, H[:, c]) for c in range(4)], 1); m = ss(kolt + .02, kolt - .06, v[:, 1])[:, None]; W = W * (1 - m) + R * m; return W / W.sum(1, keepdims=True)
W0 = omuz_agirligi(halka_agirligi(v0, govde_agirligi(v0, f0, K.agirlik(v0, f0, Yg, gW, 34), kolt), kolt), v0, 9.0); al0 = lambda q: (lambda r: Y0.al(W0, r[1], r[2]))(Y0.yakin(q))
Wv = al0(v); Yv = K.Yuzey(v, f); nv_ = K.normaller(v, f)
V2, F2, src, ast = K.kenarla(v, f, .0050, .014, adim=4); c = boya(v, f, PL, .55, .02, yum=6)[src]; c = np.where(((ast > .2) & (ast < .6))[:, None], PL * .86, c); c = np.where((ast > .6)[:, None], PLK, c)
tek("plaka", V2, F2, c, Wv[src]); HED["plaka"] = 5000
# ---- plakanın HER ZAMAN örttüğü boğazlı üst silinir (koşu pozunda plakanın ortasından çıkıyordu); kenardan 2,5 cm pay kalır, yanlar ve plakanın üstü durur
def plaka_alti_sil(pay_=.025 * o):
    sil = 0
    for p_ in T.parca:
        if p_["ad"] != "ic": continue
        ort = plaka_kes(p_["v"]) > pay_; m = ~ort[p_["f"]].all(1); sil += int((~m).sum()); k = np.unique(p_["f"][m]); yy = np.full(len(p_["v"]), -1); yy[k] = np.arange(len(k)); n0 = len(p_["v"])
        for q in ("v", "n", "c", "W"):
            if p_.get(q) is not None and len(p_[q]) == n0: p_[q] = p_[q][k]
        p_["f"] = yy[p_["f"][m]]
    print("plakanın altındaki üst silindi", sil)
plaka_alti_sil()
for l in K.donguler(f):                                                                                # kalın kıvrık kenar: plakanın çevresi boyunca yuvarlak fitil, kenardan biraz taşar
    if len(l) < 20: continue
    uz = np.linalg.norm(np.diff(v[l], axis=0), axis=1).sum(); P = Y.yumusat(Y.yeniden(v[l], max(60, int(uz / .005)), True), 1.5, True); q, fi_, w_, _ = Yv.yakin(P); N = nrm(Yv.al(nv_, fi_, w_))
    Tg = nrm(np.roll(q, -1, 0) - np.roll(q, 1, 0)); Bn = nrm(np.cross(N, Tg)); orta = v[l].mean(0)
    if ((orta - q) * Bn).sum() < 0: Bn = -Bn
    vv, ff, _ = Y.supur(q, N, Bn, Y.yuvar(.0050, .0135 * o, .0023) - [.0020, .0035 * o], True); tek("plaka_kenar", vv, ff, PL * .80, al0(vv)); HED["plaka_kenar"] = 900
# ---- omuzdan geçen koyu gri kayış (öndeki plakanın üst kenarından omzun üstünden arkadakine) + önde tek metal toka
Yust = K.Yuzey(np.r_[iv, v], np.r_[Yi_f, f + len(iv)]); uW = np.r_[iW, Wv]; uv = np.r_[iv, v]
for sg in (1, -1):
    xk = sg * XS; mer = np.array([xk, uc - .02 * o, zs]); th = np.radians(np.linspace(-62, 242, 140)); dirs = np.stack([0 * th, np.sin(th), np.cos(th)], 1)
    Pq, _ = At.at(Yust, np.tile(mer, (len(th), 1)), dirs, .30); Pq = Pq[Pq[:, 1] > ytop - .040 * o]
    vv, ff, _ = Y.serit(Yust, Pq, .024 * o, .0030, yuk=.0010, yum=2.0, adim=.006); tek("omuz_kayis", vv, ff, KAYIS, kopya(vv, uv, uW))
    k_ = Pq[:, 2] > zs; i_ = int(np.argmin(np.abs(Pq[:, 1] - (ny - .100 * o)) + 9 * ~k_)); qn = Yust.yakin(Pq[i_][None]); nn_ = nrm(Yust.al(Yust.n, qn[1], qn[2]))[0]
    tg = nrm((Pq[min(i_ + 1, len(Pq) - 1)] - Pq[max(i_ - 1, 0)])[None])[0]; Xb = nrm(np.cross(tg, nn_)[None])[0]
    vv, ff = Y.kutu(qn[0][0] + nn_ * .0046, Xb, tg, nn_, .0140 * o, .0110 * o, .0020, .0012); tek("toka", vv, ff, MET, kopya(vv, uv, uW))
    vv, ff = Y.kutu(qn[0][0] + nn_ * .0064, Xb, tg, nn_, .0080 * o, .0050 * o, .0012, .0008); tek("toka_ic", vv, ff, MET * .55, kopya(vv, uv, uW))
# ---- yanda iki plakayı bağlayan ikişer ince kayış (göğüs ve bel hizası): gövdenin yanına oturur, iki uçta plakaların üstüne biner
for sg in (1, -1):
    for yy in (uc - .070 * o, y0 + .050 * o):
        th = np.radians(np.linspace(12, 168, 90)); dirs = np.stack([sg * np.sin(th), 0 * th, np.cos(th)], 1); C0 = np.tile([0, yy, zs], (len(th), 1))
        q, _ = At.at(Yust, C0, dirs, .32); k_ = np.abs(q[:, 0]) > xl(yy) - .018 * o
        if k_.sum() < 6: print("YAN KAYIŞ YOK", sg, round(yy, 3)); continue
        vv, ff, _ = Y.serit(Yust, q[k_], .016 * o, .0026, yuk=.0012, yum=1.5, adim=.005); tek("yan_kayis", vv, ff, KAYIS, kopya(vv, uv, uW))

# ================================================================ 6) dirseği aşan siyah kol ısıtıcı (ağzı kalın kıvrık, bilekte büzgü) + dış önkolda dört perçinli metal plaka
T_ALT = 1.95
def alan_k(p):
    d, fi, w = T.Y.isaretli(p, 8); t = np.where(p[:, 0] > 0, T.kol_t(p, "Left")[0], T.kol_t(p, "Right")[0]); return d - (.0042 + .0012 * ss(.8, 1.4, t) + .0008 * ss(T_ALT - .25, T_ALT, t)) * o
for sd, y_ in Y.YON.items():
    a, b, c = j[sd + "UpperArm"], j[sd + "LowerArm"], j[sd + "Hand"]; P_ = np.stack([a + (b - a) * T_UST, b, c]); lo = P_.min(0) - .09; hi = P_.max(0) + .09
    v, f = K.sdf_ag(alan_k, lo, hi, h=.0062, yum=1.1, duz=4); t, d = T.kol_t(v, sd); v, f = K.kes(v, f, np.where((v[:, 0] * y_ > .05) & (d < .10), np.minimum(t - T_UST, T_ALT - t) * .28, -1)); v, f = K.en_buyuk(v, f); v = K.kenar_duz(v, f, sig=.006)
    n = K.normaller(v, f); t, _ = T.kol_t(v, sd); ka = np.arctan2(v[:, 2] - b[2], (v[:, 0] - b[0]) * y_)
    v = K.duzle(v + n * (.0010 * o * (np.sin(t * 40 + 1.2 * np.sin(ka * 2)) * ss(T_ALT - .30, T_ALT - .08, t) + 1.4 * np.sin(t * 30 + ka * 3) * np.exp(-((t - 1.0) / .09) ** 2)))[:, None], f, 1); W = K.agirlik(v, f, T.Y, T.W, 8)
    V2, F2, src, ast = K.kenarla(v, f, .0026, .008, adim=3); tek("kolluk", V2, F2, np.where((ast > .6)[:, None], SIYAH * .7, boya(v, f, SIYAH, .7, .015, yum=8)[src]), W[src]); HED["kolluk"] = 2200
    e = nrm((b - a)[None])[0]
    for l in K.donguler(f):                                                                            # üst ağız: kalın kıvrık kenar (oyundaki tasarım)
        P = v[l]; tl, _ = T.kol_t(P, sd)
        if tl.mean() > 1.0: continue
        P = Y.yumusat(Y.yeniden(P, 56, True), 1.5, True); N = nrm(P - a - np.outer((P - a) @ e, e))
        vv, ff, _ = Y.supur(P, N, np.tile(e, (56, 1)), Y.yuvar(.0070, .019 * o, .0030) - [.0026, .004 * o], True); tek("kolluk_agiz", vv, ff, SIYAH * 1.25, kopya(vv, v, W)); HED["kolluk_agiz"] = 450
    Yq = K.Yuzey(v, f); ef = nrm((c - b)[None])[0]; dd = dis_yon(sd, y_, ef); d2 = np.cross(ef, dd); Wg = np.zeros((1, T.W.shape[1])); Wg[0, bi(sd + "LowerArm")] = 1
    s0, s1 = 1.16, 1.80; s_ = np.linspace(s0, s1, 18); ph = np.radians(np.linspace(-38, 38, 15)); RR = np.zeros((len(s_), len(ph)))
    for i, ss_ in enumerate(s_):
        mer = b + (c - b) * (ss_ - 1); dirs = np.cos(ph)[:, None] * dd + np.sin(ph)[:, None] * d2; tq = Yq.isin(np.tile(mer, (len(ph), 1)), dirs, .2)[0]; rr = np.where(np.isfinite(tq), tq, np.nan); RR[i] = rr
    print("KOL PLAKA", sd, "ışın tutmayan", int(np.isnan(RR).sum()), "/", RR.size, "satır", np.flatnonzero(np.isnan(RR).all(1)).tolist())
    for k in range(RR.shape[1]):                                                                         # tutmayan ışın: aynı açıda komşu kesitlerden
        ok = np.isfinite(RR[:, k])
        if ok.sum() >= 2: RR[:, k] = np.interp(np.arange(len(s_)), np.flatnonzero(ok), RR[ok, k])
    RR = np.where(np.isfinite(RR), RR, np.nanmedian(RR))
    RR = g1(g1(RR, 2.0, axis=0, mode="nearest"), 1.2, axis=1, mode="nearest") + .0034; G = np.zeros((len(s_), len(ph), 3))
    for i, ss_ in enumerate(s_):
        mer = b + (c - b) * (ss_ - 1); dirs = np.cos(ph)[:, None] * dd + np.sin(ph)[:, None] * d2; G[i] = mer + dirs * RR[i][:, None]
    vg, fg = Y.levha(G, .0046, .6); tek("kol_plaka", vg, fg, boya(vg, fg, PL, .5, .02, yum=3), np.repeat(Wg, len(vg), 0))
    for i in (1, len(s_) - 2):                                                                          # dört köşede yuvarlak perçin
        for k in (2, len(ph) - 3):
            mer = b + (c - b) * (s_[i] - 1); nn_ = nrm((G[i, k] - mer - ef * ((G[i, k] - mer) @ ef))[None])[0]; vv, ff = At.cit(G[i, k] + nn_ * .0004, nn_, .0042, .0026, 10); tek("percin", vv, ff, PL * 1.12, np.repeat(Wg, len(vv), 0))

ag = {}
for p in T.parca:
    if not np.isfinite(p["v"]).all() or (p["n"] is not None and not np.isfinite(p["n"]).all()): print("SONLU DEĞİL", p["ad"], int((~np.isfinite(p["v"])).any(1).sum()))
for p in T.parca: ag[p["ad"]] = ag.get(p["ad"], 0) + len(p["f"])
print("üçgen", sum(ag.values()), sorted(ag.items(), key=lambda q: -q[1])[:18]); T.sade(HED)
KL = "ozgun"
if os.environ.get("DBG_RENK"):                                                                      # ölçüm: şüpheli parçalar ayrı renk, ayrı klasöre
    RENK = {"ic": [.1, .9, .1], "ic_bogaz": [.1, .9, .1], "pant": [.1, .3, .9], "yan_kayis": [.9, .1, .1], "omuz_kayis": [.95, .85, .1], "plaka_kenar": [.9, .2, .9], "ten": [.1, .8, .9]}
    for p_ in T.parca:
        if p_["ad"] in RENK: p_["c"] = np.tile(RENK[p_["ad"]], (len(p_["v"]), 1))
    KL = "yami_dbg"
os.makedirs(os.path.join(K.TMP, KL), exist_ok=True); T.yaz("set_anbu_yami_" + g, KL); print("BITTI set_anbu_yami", g)
