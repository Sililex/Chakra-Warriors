"""set_anbu_kasumi: ANBU Shōzoku: Kasumi, EN BAŞTAN (2026-12-27). Kaynak: oyundaki eski elle model (set_el_p.gd _kasumi) + gear.gd tarifi.
Tasarım: koyu mor kolsuz boğazlı üst; gri tek parça ANBU zırhı (sığ yaka oyuğu, kol altı açık, önde ortada ve yanlarda dikiş oluğu, altta iki katlı rulo),
geniş askı, askının ucunda önde ve arkada iki perçinli deri toka; çıplak omuz, sol omuzda kanon ANBU dövmesi; dirseği aşan mor kol ısıtıcı (üst ağzında
beyaz bant, dış önkolda gri plaka + üç koyu kayış, ağızları kıvrık); düz koyu pantolon, diz altından bileğe koyu sargı + beş kabarık boğum bandı;
belde koyu kuşak, kuşağın arkasından dize dek sarkan deniz yeşili peştamal (kumaş zinciri: parça adı "pelerin"); boyunda üç kalın tur deniz yeşili atkı,
önde düğüm, bir ucu sırtta zırhın üstüne yatar (zincir: "atki_uc"). Sandaleti ayak_bak takar. Eski ağdan köşe alınmaz.
python y_anbu_kasumi.py <m|f>  → _tmp/kiyafet_bl/ozgun/set_anbu_kasumi_<g>.bin   sonra oz_bitir.py + ayak_bak.py"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, kit as K, yeni as Y, takim as TK
from kit import ss, nrm
from atolye import At
from scipy.ndimage import gaussian_filter1d as g1
from scipy.spatial import cKDTree
g = sys.argv[1] if len(sys.argv) > 1 else "m"; T = Y.Terzi("anbu_kasumi", g); o = T.o; j = T.j; er = g == "m"; AD = T.P.ad; bi = AD.index
UP, ON = np.array([0, 1.0, 0]), np.array([0, 0, 1.0])
MOR = np.array([.130, .110, .180]); PANT = np.array([.160, .140, .220]); PL = np.array([.720, .700, .760]); PLK = PL * .62; TL = np.array([.200, .420, .450])
DERI = MOR + (1 - MOR) * .18; BEYAZ = np.array([.92, .92, .90]); KIR = np.array([.60, .075, .085]); TEN = np.array([.9, .72, .58]); KOYU = MOR * .62
boya = lambda v, f, c, cu=.9, le=.03, ol=.16, yum=8, e0=.0016: TK.boya(v, f, c, cukur=cu, leke=le, olcek=ol, yum=yum, e0=e0)[:, :3]
kalca = j["Hips"][1]; uc = j["UpperChest"][1]; ny = j["Neck"][1]; zn = j["Neck"][2]; diz = j["LeftLowerLeg"][1]; ay = j["LeftFoot"][1]; gy = j["Chest"][1]
HED = {}
XS, WS = (.094 if er else .088) * o, .056 * o                                                         # geniş askı: omzun ortasından geçer


def tek(ad, v, f, c, W=None, n=None): return T.ekle(ad, v, f, c, W, n)
def disa(n, ref): n = np.atleast_2d(n); return np.where(((n * ref).sum(1) < 0)[:, None], -n, n)
def kopya(vv, kv, kW): return Y.agirlik_kop(T, vv, kv, kW)
def smax(a, b, k=.006): return -Y.smin(-a, -b, k)
def tek_kemik(n, ad): W = np.zeros((n, T.W.shape[1])); W[:, bi(ad)] = 1; return W
def kol_oyuk(p, q0, r):
    """üst kol ekseni çevresinde, omuz ekleminden q0 ötede başlayan silindir: içi < 0"""
    k = np.full(len(p), 1.0)
    for sd, y_ in Y.YON.items():
        a, b = j[sd + "UpperArm"], j[sd + "LowerArm"]; e = nrm((b - a)[None])[0]; qq = (p - a) @ e; dik = np.linalg.norm(p - a - np.outer(qq, e), axis=1)
        k = np.minimum(k, np.where(p[:, 0] * y_ > .03, np.maximum(q0 - qq, dik - r), 1.0))
    return k
def omuz_agirligi(W, v, genis):
    """askının altındaki kumaş kolla değil köprücükle (Shoulder) döner"""
    W = W.copy()
    for sd, y_ in Y.YON.items():
        u, sh = bi(sd + "UpperArm"), bi(sd + "Shoulder"); m = (v[:, 0] * y_ > 0) * (1 - ss(genis - .010, genis + .030, np.abs(v[:, 0]))); tr = W[:, u] * m; W[:, u] -= tr; W[:, sh] += tr
    return W
def dis_yon(sd, y_, e):
    """A duruşunda kolun dış-üst yüzü (önkolda elin sırtı tarafı)"""
    return nrm((np.cross(e, ON) * -y_)[None])[0]
def ortulen_sil(adlar, Yo, pay_=.025 * o, menzil=.07):
    """Yo'nun HER ZAMAN örttüğü alt kat silinir (oyun duruşunda / koşuda içinden taşıyordu): beden normali boyunca dışarı ışın Yo'ya çarpıyorsa örtülü;
    örtülmeyen kenara pay_'dan yakın köşe kalır"""
    for p_ in T.parca:
        if p_["ad"] not in adlar: continue
        vq = p_["v"]; q, fi, w, _ = T.Y.yakin(vq); nb = nrm(T.Y.al(T.Y.n, fi, w)); t = Yo.isin(vq + nb * .0015, nb, menzil)[0]; cov = np.isfinite(t)
        if cov.all() or not cov.any(): continue
        d_ = cKDTree(vq[~cov]).query(vq[cov])[0]; ic_ = np.flatnonzero(cov); cov[ic_[d_ < pay_]] = False
        m = ~cov[p_["f"]].all(1); k = np.unique(p_["f"][m]); yy = np.full(len(vq), -1); yy[k] = np.arange(len(k)); n0 = len(vq)
        for c_ in ("v", "n", "c", "W"):
            if p_.get(c_) is not None and len(p_[c_]) == n0: p_[c_] = p_[c_][k]
        p_["f"] = yy[p_["f"][m]]; print("örtülen silindi", p_["ad"], int((~m).sum()))


# ================================================================ 1) kolsuz boğazlı koyu mor üst (boğaz atkının altında kalır: kısa)
ic_alt = kalca - .020 * o; Q0, RK = -.004 * o, .080 * o
Bi = T.govde_boru(ic_alt - .03, uc, lambda y, A: .0048 * o, sark=.25)
HB = ny + np.arange(-.004, .0801, .008) * o; WHd = T.W[:, bi("Head")]
def boyun_olc(yy):
    m = (np.abs(T.v[:, 1] - yy) < .006) & (T.kolW < .1) & (np.abs(T.v[:, 0]) < .12) & (np.abs(T.v[:, 2] - zn) < .14); q = T.v[m & (WHd < .45)]; r = T.v[m & (np.abs(T.v[:, 0]) < .03) & (T.v[:, 2] < zn - .02)]
    return (np.abs(q[:, 0]).max() if len(q) > 3 else np.nan), (q[:, 2].max() if len(q) > 3 else np.nan), (r[:, 2].min() if len(r) else np.nan)
NO = np.array([boyun_olc(yy) for yy in HB])
for c in range(3): ok = np.isfinite(NO[:, c]); NO[:, c] = np.interp(HB, HB[ok], NO[ok, c])
NO[:, 0] = np.maximum(NO[:, 0], np.r_[NO[1:, 0], NO[-1, 0]]); NO[:, 1] = np.maximum.accumulate(NO[:, 1]); NO[:, 2] = np.minimum(NO[:, 2], np.r_[NO[1:, 2], NO[-1, 2]])
def boyun_tup(p):
    bx, zf, zb = (np.interp(p[:, 1], HB, NO[:, c]) for c in range(3)); ex = bx + .0060 * o; ef, eb = zf + .0060 * o, zb - .0060 * o; bc, ez = (ef + eb) / 2, (ef - eb) / 2
    return np.maximum((np.sqrt((p[:, 0] / ex) ** 2 + ((p[:, 2] - bc) / ez) ** 2) - 1) * np.minimum(ex, ez), (ny - .03 * o) - p[:, 1])
def alan_ic(p):
    d, fi, w = T.Y.isaretli(p, 8); a_ = Y.smin(d - .0046 * o, T.boru_uzak(p, Bi), .010) + .25 * ss(ny + .010 * o, ny + .034 * o, p[:, 1]); return Y.smin(a_, boyun_tup(p), .006)
v, f = K.sdf_ag(alan_ic, [-.40, ic_alt - .04, -.22], [.40, ny + .11 * o, .22], h=.0085, yum=1.3, duz=5)
bz = ny + .046 * o; bogaz = lambda p: bz - p[:, 1] - .38 * np.maximum(p[:, 2] - zn, 0)
v, f = K.kes(v, f, bogaz(v)); v, f = K.kes(v, f, v[:, 1] - ic_alt); v, f = K.kes(v, f, kol_oyuk(v, Q0, RK)); v, f = K.en_buyuk(v, f); v = K.kenar_duz(v, f, sig=.008)
Wi = omuz_agirligi(K.agirlik(v, f, T.Y, T.W, 10), v, XS + WS / 2); iv, iW, i_f = v.copy(), Wi, f.copy()
V2, F2, src, ast = K.kenarla(v, f, .0030, .010, adim=3); tek("ic", V2, F2, np.where((ast > .6)[:, None], MOR * .6, boya(v, f, MOR, .8, .02, yum=10)[src]), Wi[src]); HED["ic"] = 2400
L = [l for l in K.donguler(f) if v[l][:, 1].mean() > ny]
if L:
    P = Y.yumusat(Y.yeniden(v[max(L, key=len)], 56, True), 2, True); N = nrm((P - P.mean(0)) * [1, .15, 1])
    vv, ff, _ = Y.supur(P, N, np.tile(-UP, (56, 1)), Y.yuvar(.0055, .016 * o, .0024) - [.0022, .002], True); tek("ic_bogaz", vv, ff, MOR * 1.10, kopya(vv, iv, iW)); HED["ic_bogaz"] = 400

# ================================================================ 2) çıplak omuz + pazı, sol omuzda ANBU dövmesi
T_UST = .60                                                                                            # kol ısıtıcının üst ağzı: pazının ortası (eski tasarım)
tv, tf, tW = [], [], []
for sd, y_ in Y.YON.items():
    a, b = j[sd + "UpperArm"], j[sd + "LowerArm"]; e = nrm((b - a)[None])[0]; qq = (T.v - a) @ e; dik = np.linalg.norm(T.v - a - np.outer(qq, e), axis=1); t, _ = T.kol_t(T.v, sd)
    s_ = np.where(T.v[:, 0] * y_ > .03, np.minimum(np.minimum(qq - (Q0 - .016), (RK + .016) - dik), (T_UST + .07 - t) * .28), -1)
    q, fq, Wq, nq = K.kes(T.v, T.f, s_, T.W, T.n); q, fq, Wq, nq = K.en_buyuk(q, fq, Wq, nq); tv.append(q + nrm(nq) * .0006); tf.append(fq + sum(len(x) for x in tv[:-1])); tW.append(Wq)
tv, tf, tW = np.concatenate(tv), np.concatenate(tf), np.concatenate(tW); tek("ten", tv, tf, np.tile(TEN, (len(tv), 1)), tW); Yt = K.Yuzey(tv, tf)
def firca(Yz, P, w, kal=.0004):
    q, fi, w_, _ = Yz.yakin(P); N = nrm(Yz.al(Yz.n, fi, w_)); Tg = nrm(np.gradient(q, axis=0)); Bn = nrm(np.cross(N, Tg)); prof = np.stack([np.stack([np.full_like(w, -.0004), -w], 1), np.stack([np.full_like(w, kal), -w], 1), np.stack([np.full_like(w, kal), w], 1), np.stack([np.full_like(w, -.0004), w], 1)], 1)
    return Y.supur(q + N * .0003, N, Bn, prof)[:2]
a, b = j["LeftUpperArm"], j["LeftLowerArm"]; e = nrm((b - a)[None])[0]; n2 = nrm((dis_yon("Left", 1, e) + .55 * ON)[None])[0]; c0 = a + (b - a) * .25
q_, nq_ = At.at(Yt, (c0 + n2 * .12)[None], n2, .2); n2 = disa(nq_[0], n2)[0]; X2 = nrm(np.cross(-e, n2)[None])[0]; Y2 = np.cross(n2, X2); R = .0175 * o
th = np.linspace(0, 2 * np.pi * 1.05, 90); a0 = -np.pi / 2 - th[-1]; rr = R * (.10 + .82 * th / th[-1]); sp = np.stack([rr * np.cos(th + a0), rr * np.sin(th + a0)], 1)
kuy = np.array([[0, -.92], [.50, -1.05], [.72, -1.55], [.55, -2.25]]) * R; u = np.linspace(0, 1, 40); kq = np.stack([np.interp(u * 3, np.arange(4), kuy[:, i]) for i in (0, 1)], 1); kq = g1(kq, 3, axis=0, mode="nearest")
for P2, w in [(sp, np.full(len(sp), .155 * R) * np.minimum(1, th / 1.2 + .4)), (kq, .21 * R * (1 - u) ** .7 + .01 * R), (-kq, .21 * R * (1 - u) ** .7 + .01 * R)]:
    S = q_[0] + np.outer(P2[:, 0], X2) + np.outer(P2[:, 1], Y2); Sq, _ = At.at(Yt, S + n2 * .03, n2, .06); vv, ff = firca(Yt, Sq, w); tek("dovme", vv, ff, KIR, kopya(vv, tv, tW))

# ================================================================ 3) düz koyu pantolon (diz altında bacak sargısının içine girer) + belde kuşak
bel = kalca + .052 * o; LW_UST = diz - .046 * o; LW_ALT = ay + .020 * o; sb = LW_UST - .022 * o
kb = T.govde_boru(j["LeftUpperLeg"][1] - .01, bel + .02, lambda y, A: .0090 * o, sark=.06)
def pay_p(y):
    bol = .0110 + .0040 * ss(bel - .06, bel - .22, y) + .0020 * ss(diz + .10, diz - .02, y) + .0030 * np.exp(-((y - LW_UST - .016 * o) / (.020 * o)) ** 2); k = ss(sb + .020 * o, sb - .004, y); return (bol * (1 - k) + .0038 * k) * o
def alan_p(p): d, fi, w = T.Y.isaretli(p, 8); return Y.smin(d - pay_p(p[:, 1]), T.boru_uzak(p, kb), .008)
v, f = K.sdf_ag(alan_p, [-.30, sb - .03, -.22], [.30, bel + .03, .22], h=.0090, yum=1.3, duz=5); v, f = K.kes(v, f, bel - v[:, 1]); v, f = K.kes(v, f, v[:, 1] - (sb - .004)); v, f = K.en_buyuk(v, f); v = K.kenar_duz(v, f)
n = K.normaller(v, f); x, y, z = v.T; ba = np.where(x > 0, 1, -1); lx = x - ba * np.interp(y, [ay, diz, j["LeftUpperLeg"][1]], [abs(j["LeftFoot"][0]), abs(j["LeftLowerLeg"][0]), abs(j["LeftUpperLeg"][0])]); an = np.arctan2(lx * ba, z)
h = .0014 * ss(diz + .04, diz + .20, y) * ss(kalca - .10, kalca - .22, y) * np.sin(an * 5 + y * 30)                                               # uylukta düz uzun katlar
h += .0018 * np.exp(-((y - diz - .01) / .040) ** 2) * ss(.2, -.6, np.cos(an)) * np.sin((y - diz) * 80 + an * 1.4)                                 # diz arkası
h += .0016 * np.exp(-((y - LW_UST - .016 * o) / .016) ** 2) * np.sin(y * 150 + 1.1 * np.sin(an * 2 + ba))                                       # sargı ağzının üstünde kabarma
v = K.duzle(v + n * (h * o)[:, None], f, 1); Wp = K.agirlik(v, f, T.Y, T.W, 16); Wh = np.zeros_like(Wp); Wh[:, bi("Hips")] = 1; kb_ = ss(kalca - .035 * o, kalca + .025 * o, v[:, 1])[:, None]; Wp = Wp * (1 - kb_) + Wh * kb_
pv, pW = v.copy(), Wp; Yk = K.Yuzey(v, f); V2, F2, src, ast = K.kenarla(v, f, .0030, .010, adim=3); tek("pant", V2, F2, boya(v, f, PANT, .8, .025, yum=12)[src], Wp[src]); HED["pant"] = 2800
zk = float(np.median(pv[np.abs(pv[:, 1] - kalca) < .012][:, 2])); yk_ = kalca - .004 * o
kv_, kf_, _, Pk, Nk = Y.halka(T, Yk, np.array([0, yk_, zk]), UP, .022 * o, .0044, yuk=.0006, na=112, ic=.002); tek("kemer", kv_, kf_, boya(kv_, kf_, MOR * 1.30, .6, .02, yum=4), kopya(kv_, pv, pW))
for s_ in (1, -1):
    vv, ff = At.dikis(kv_, kf_, Pk + Nk * (.0006 + .0044 - .0006) + s_ * UP * (.011 * o - .0040), True, .0060, .0040, .0010, .0005); tek("dikis", vv, ff, MOR * .8, kopya(vv, pv, pW))

# ================================================================ 4) diz altından bileğe koyu sargı + beş kabarık boğum bandı
def alan_l(p): d, fi, w = T.Y.isaretli(p, 8); y = p[:, 1]; return d - (.0078 + .0014 * ss(LW_UST - .05 * o, LW_UST, y) + .0010 * ss(LW_ALT + .04 * o, LW_ALT, y)) * o
for sd, y_ in Y.YON.items():
    lo = np.array([0 if y_ > 0 else -.32, LW_ALT - .03, -.22]); hi = np.array([.32 if y_ > 0 else 0, LW_UST + .03, .22])
    v, f = K.sdf_ag(alan_l, lo, hi, h=.0050, yum=1.2, duz=4); v, f = K.kes(v, f, LW_UST - v[:, 1]); v, f = K.kes(v, f, v[:, 1] - LW_ALT); v, f = K.en_buyuk(v, f); v = K.kenar_duz(v, f, sig=.006)
    a, b = j[sd + "LowerLeg"], j[sd + "Foot"]; ek = nrm((b - a)[None])[0]; r_ = v - a - np.outer((v - a) @ ek, ek); ang = np.arctan2(r_[:, 0] * y_, r_[:, 2]); y = v[:, 1]; n = K.normaller(v, f)
    h = .0011 * np.sin((y - LW_ALT) / (.0150 * o) * 2 * np.pi + ang * .9)                               # çapraz yatan sargı turları
    v = v + n * (h * o)[:, None]; W = K.agirlik(v, f, T.Y, T.W, 8); lv, lW = v.copy(), W
    c = boya(v, f, MOR * .95, .8, .02, yum=8) * (.84 + .16 * (.5 + .5 * np.sin((y - LW_ALT) / (.0150 * o) * 2 * np.pi + ang * .9)))[:, None]
    V2, F2, src, ast = K.kenarla(v, f, .0026, .008, adim=3); tek("bacak_sargi", V2, F2, np.where((ast > .6)[:, None], MOR * .6, c[src]), W[src]); HED["bacak_sargi"] = 2600
    Yl = K.Yuzey(v, f)
    for i, yy in enumerate(np.linspace(LW_UST - .016 * o, LW_ALT + .040 * o, 5)):                      # kabarık boğum: yuvarlak kesitli kalın bant (eski tasarım: beş tur)
        mer = a + (b - a) * (a[1] - yy) / (a[1] - b[1]); _, _, _, Pq, Nq = Y.halka(T, Yl, mer, ek, .024 * o, .004, na=48, egim=((.06, -.05)[i % 2], .02), ic=.002)
        en_, kal_ = (.0235 - .0012 * i) * o, (.0098 - .0004 * i) * o; vv, ff, _ = Y.supur(Pq, Nq, np.tile(ek, (len(Pq), 1)), Y.yuvar(kal_, en_, kal_ * .48, 4) - [.0022, en_ / 2], True)
        tek("bogum", vv, ff, boya(vv, ff, MOR * 1.22 * (1 - .04 * (i % 2)), .7, .02, yum=4), kopya(vv, lv, lW)); HED["bogum"] = 2400

# ================================================================ 5) GRİ TEK PARÇA ZIRH (sığ yaka oyuğu, kol altı açık, dikiş olukları, iki katlı rulo)
hw = T.W[:, bi("Head")] < .25; fb = T.f[hw[T.f].all(1)]; gv, gf, gk, gW = K.ayikla(T.v, fb, T.kolW[:, None], T.W.astype(float)); sec = [k for k, x in enumerate(AD) if x.startswith("J_Sec")]
gW = gW.copy(); gW[:, bi("UpperChest")] += gW[:, sec].sum(1); gW[:, sec] = 0; Yg = K.Yuzey(gv, gf); gk = gk[:, 0]
y0 = kalca + .040 * o; bant = .026 * o; yv0 = y0 + .020 * o
on_ = lambda A: ss(-.5, .5, np.cos(A))
pay = lambda y, A: (.0165 + (.003 + .006 * on_(A)) * ss(uc, y0 + .10, y) - .0060 * np.sin(A) ** 2 * ss(uc - .16, uc - .06, y)) * o
B = T.govde_boru(y0 - .04, uc + .02, pay, sark=.05)
m_ = (np.abs(np.abs(T.v[:, 0]) - XS) < WS / 2 + .012) & (T.kolW < .3) & (T.kafaW < .3); cap = T.v[m_, 1].max() + .030 * o
def alan_y(p):
    d, fi, w = Yg.isaretli(p, 8); a_ = Yg.al(gk, fi, w); ofs = (.0165 - .0035 * ss(uc - .01, uc + .05 * o, p[:, 1])) * o
    return np.maximum(Y.smin(d - ofs * (1 - .05 * a_), T.boru_uzak(p, B), .012), p[:, 1] - cap)
v0, f0 = K.sdf_ag(alan_y, [-.34, y0 - .05, -.27], [.34, cap + .03, .31], h=.0090, yum=1.6, duz=6); v0, f0 = K.en_buyuk(v0, f0); Y0 = K.Yuzey(v0, f0)
yt_on, yt_ar = uc + .040 * o, uc + .048 * o
def ust_kenar(p):
    """askıların arasında sığ oyuklu üst kenar (önde 2 cm, arkada 1 cm); askının dışında kenar askının dış yanından kol oyuğuna iner: askı omuzdan tek bant geçer"""
    ax = np.abs(p[:, 0]); on = ss(-.03, .03, p[:, 2] - zn); yt = yt_ar + (yt_on - yt_ar) * on - (.020 * on + .010 * (1 - on)) * o * np.exp(-(p[:, 0] / (.052 * o)) ** 2)
    yt = yt - 1.4 * np.maximum(ax - (XS + WS / 2 - .004 * o), 0)
    return smax(yt - p[:, 1], WS / 2 - np.abs(ax - XS), .011)
v, f = K.kes(v0, f0, ust_kenar(v0)); v, f = K.kes(v, f, v[:, 1] - yv0); v, f = K.kes(v, f, kol_oyuk(v, -.012 * o, .092 * o)); v, f = K.en_buyuk(v, f)
kol_l = [l for l in K.donguler(f) if np.abs(v[l][:, 0]).mean() > .09 and v[l][:, 1].mean() > y0 + .12]; kolt = float(min(v[l][:, 1].min() for l in kol_l)) if kol_l else uc - .06
zs = float(np.median(v0[np.abs(v0[:, 1] - (kolt - .05)) < .01][:, 2])); v = K.kenar_duz(v, f, sig=.011)
print("ZIRH köşe", len(v), "koltuk y %.3f" % kolt, "yan z %.3f" % zs, "döngü", sorted([len(l) for l in K.donguler(f)])[::-1], "boyun-göğüs %.3f" % (ny - uc))
def govde_agirligi(v, f, W, kolt, tur=560):
    W = W.copy(); on = [k for k, x in enumerate(AD) if any(q in x for q in ("LowerArm", "Hand", "Thumb", "Index", "Middle", "Ring", "Little"))]; us = [k for k, x in enumerate(AD) if "UpperArm" in x]
    W[:, on] = 0; W[:, us] *= ss(kolt - .03, kolt + .05, v[:, 1])[:, None]; W[W.sum(1) < .05, bi("Spine")] = 1; W /= W.sum(1, keepdims=True); Lm = K.komsu(f, len(v)); kt = kolt + .12 * ss(.13, .06, np.abs(v[:, 0])); m = (.6 * ss(kt + .02, kt - .07, v[:, 1]))[:, None]
    for _ in range(12): W = .5 * W + .5 * (Lm @ W)
    for _ in range(tur): W = W * (1 - m) + m * (Lm @ W)
    W = W / W.sum(1, keepdims=True); dort = [bi(x) for x in ("Hips", "Spine", "Chest", "UpperChest")]; dis = [k for k in range(len(AD)) if k not in dort]; m = ss(kolt - .01, kolt + .08, v[:, 1])[:, None]; W[:, dort[3]] += (W[:, dis] * (1 - m)).sum(1); W[:, dis] *= m; return W / W.sum(1, keepdims=True)
def halka_agirligi(v, W, kolt):
    dort = [bi(x) for x in ("Hips", "Spine", "Chest", "UpperChest")]; tm = (T.kolW < .1) & (T.kafaW < .1) & (T.bacW < .3)
    Wt = T.W[:, dort].copy(); Wt[:, 3] += T.W[:, sec].sum(1); Wt = Wt / np.maximum(Wt.sum(1, keepdims=True), 1e-6); ys = np.linspace(v[:, 1].min() - .01, kolt + .08, 48); H = np.full((len(ys), 4), np.nan)
    for i, y in enumerate(ys):
        k = tm & (np.abs(T.v[:, 1] - y) < .018)
        if k.sum() > 5: H[i] = Wt[k].mean(0)
    ok = ~np.isnan(H[:, 0]); H = np.stack([np.interp(ys, ys[ok], H[ok, c]) for c in range(4)], 1); H = g1(H, 1.5, axis=0, mode="nearest")
    R = np.zeros_like(W); R[:, dort] = np.stack([np.interp(v[:, 1], ys, H[:, c]) for c in range(4)], 1); m = ss(kolt + .02, kolt - .06, v[:, 1])[:, None]; W = W * (1 - m) + R * m; return W / W.sum(1, keepdims=True)
W0 = omuz_agirligi(halka_agirligi(v0, govde_agirligi(v0, f0, K.agirlik(v0, f0, Yg, gW, 34), kolt), kolt), v0, 9.0); al0 = lambda q: (lambda r: Y0.al(W0, r[1], r[2]))(Y0.yakin(q))
Wv = al0(v); Yv = K.Yuzey(v, f); zv, zf = v.copy(), f.copy()
V2, F2, src, ast = K.kenarla(v, f, .0070, .026, adim=3); tek("zirh", V2, F2, np.where((ast > .6)[:, None], PLK * .75, boya(v, f, PL, .9, .035)[src]), Wv[src]); HED["zirh"] = 6500
def oluk(P, yan):
    """dikiş oluğu: koyu ince şerit + iki yanında dikiş"""
    P = Y.yumusat(Y.yeniden(P, 90), 1.5); vv, ff, _ = Y.serit(Yv, P, .0046 * o, .0008, yuk=-.0004); tek("oluk", vv, ff, PLK * .62, al0(vv))
    for s_ in (1, -1): vv, ff = At.dikis(zv, zf, P + yan * s_ * .0062 * o, False, .0060, .0042, .0011, .0006); tek("dikis", vv, ff, PLK * .85, al0(vv))
yy_ = np.linspace(yv0 + .006 * o, yt_on - .024 * o, 40); q, _ = At.at(Yv, np.stack([0 * yy_, yy_, np.full(40, zn)], 1), ON, .40); oluk(q, np.array([1.0, 0, 0]))      # önde ortada
for sg in (1, -1):                                                                                     # yanlarda: rulodan koltuğa
    yy_ = np.linspace(yv0 + .006 * o, kolt - .012 * o, 34); q, _ = At.at(Yv, np.stack([0 * yy_, yy_, np.full(34, zs)], 1), np.array([sg * 1.0, 0, 0]), .40); oluk(q, ON)
# ---- iki katlı rulo: zırhın altında gövdeyi saran iki kalın dolgulu rulo, alttaki biraz dışarıda
zc = float(np.median(v0[np.abs(v0[:, 1] - y0) < .01][:, 2])); RV, RF = [], []
for i, (yc, kal_, ek_) in enumerate(((y0 + .015 * o, .0190 * o, .0), (y0 - .011 * o, .0210 * o, .0028 * o))):
    _, _, _, Pe, Ne = Y.halka(T, Y0, np.array([0, yc, zc]), UP, bant, .010, na=96, yum=2.5); Ne = nrm(Ne * [1, 0, 1])
    pr = Y.yuvar(kal_, bant, .0095, 4) - [.0060 - ek_, bant / 2]; ve, fe, _ = Y.supur(Pe, Ne, np.tile(UP, (len(Pe), 1)), pr, True); We = al0(Pe)[np.repeat(np.arange(len(Pe)), len(pr))]
    tek("rulo", ve, fe, boya(ve, fe, PL * (.96 - .05 * i), .7, .03, yum=6), We); RV.append(ve); RF.append(fe); HED["rulo"] = 3000
    for s_ in (1, -1):
        vv, ff = At.dikis(ve, fe, Pe + Ne * (kal_ - .0060 + ek_ - .0008) + s_ * UP * (bant * .5 - .007), True, .0065, .0045, .0012, .0006); tek("dikis", vv, ff, PLK, al0(vv))
# ---- askı tokası: askının levhaya indiği yerde deri dil + iki perçin (önde ve arkada)
for sg in (1, -1):
    for zy, yt in ((1, yt_on), (-1, yt_ar)):
        q, nq = At.at(Yv, np.array([[sg * XS, yt - .016 * o, zy * .3]]), np.array([0, 0, zy * 1.0]), .5); Zt = disa(nq[0], np.array([0, 0, zy * 1.0]))[0]; Xt = nrm(np.cross(UP, Zt)[None])[0]; Yt_ = np.cross(Zt, Xt)
        m0 = q[0] + Zt * .0040; vv, ff = Y.kutu(m0, Xt, Yt_, Zt, .0260 * o, .0115 * o, .0034, .0026); tek("toka", vv, ff, boya(vv, ff, DERI, .5, .01, yum=2), al0(vv))
        for dx in (-.0088, .0088): vv, ff = At.cit(m0 + Zt * .0034 + Xt * dx * o, Zt, .0036, .0024); tek("percin", vv, ff, PL * 1.12, al0(vv))
# ---- zırhın ve rulonun HER ZAMAN örttüğü üst ve pantolon silinir
Yo = K.Yuzey(np.concatenate([zv] + RV), np.concatenate([zf] + [RF[i] + len(zv) + sum(len(x) for x in RV[:i]) for i in range(len(RV))])); ortulen_sil(("ic", "pant"), Yo)

# ================================================================ 6) kuşağın arkasından dize dek sarkan deniz yeşili peştamal (kumaş zinciri kalçadan: parça adı "pelerin")
yp0, yp1 = kalca + .006 * o, diz + .030 * o; YY = np.linspace(yp0, yp1, 36); NA = 30; zh = j["Hips"][2]; RR = np.zeros((len(YY), NA)); AA = np.zeros((len(YY), NA))
for i, yy in enumerate(YY):
    t = (yp0 - yy) / (yp0 - yp1); w_ = .50 - .14 * t; A = np.pi + np.linspace(-w_, w_, NA); AA[i] = A
    dirs = np.stack([np.sin(A), 0 * A, np.cos(A)], 1); tq = Yk.isin(np.tile([0, yy, zh], (NA, 1)), dirs, .40)[0]; RR[i] = np.where(np.isfinite(tq), tq, 0)
RR = np.maximum.accumulate(RR, axis=0)                                                                 # yukarıdan aşağı en büyük: kalçadan düz sarkar, bacak arasına girmez
TT = ((yp0 - YY) / (yp0 - yp1))[:, None]; fold = TT ** .8 * (.0100 * np.sin(AA * 11 + .6) + .0040 * np.sin(AA * 19 + 1.7))
RR = g1(g1(RR, 1.5, axis=0, mode="nearest"), 1.2, axis=1, mode="nearest") + (.0030 + .0052 * ss(yp0, yp0 - .030 * o, YY)[:, None] + fold) * o   # üstü kuşağın altına girer
G = np.stack([np.sin(AA) * RR, np.broadcast_to(YY[:, None], RR.shape), zh + np.cos(AA) * RR], 2); vg, fg = Y.levha(G, .0036, .6)
tek("pelerin", vg, fg, boya(vg, fg, TL, .9, .03, yum=6), tek_kemik(len(vg), "Hips")); HED["pelerin"] = 1800
Yp = K.Yuzey(vg, fg); P = np.concatenate([G[1:, 0], G[-1, 1:-1], G[::-1, -1][:-1]]); P = Y.yumusat(Y.yeniden(P, 160), 1.0)
q, fi, w, _ = Yp.yakin(P); N = nrm(Yp.al(Yp.n, fi, w)); N = disa(N, nrm(np.c_[P[:, 0], 0 * P[:, 0], P[:, 2] - zh]))
Tg = nrm(np.gradient(P, axis=0)); Bn = nrm(np.cross(N, Tg)); vv, ff, _ = Y.supur(P, N, Bn, Y.yuvar(.0034, .0080 * o, .0015) - [.0024, .0040 * o])
tek("pelkenar", vv, ff, TL * .78, tek_kemik(len(vv), "Hips"))

# ================================================================ 7) boyunda üç kalın tur deniz yeşili atkı, önde düğüm; bir ucu sırtta zırhın üstüne yatar
def tur_c(yc, R, add, drop, ph, egik, n=180):
    a = np.linspace(0, 2 * np.pi, n, endpoint=False); bx, zf_, zb_ = (np.interp(yc, HB, NO[:, c]) for c in range(3)); k = .006 * o + R * .85 + add
    ex, ef, eb = bx + k, zf_ + k, zb_ - k; bc, ez = (ef + eb) / 2, (ef - eb) / 2
    C = np.stack([ex * np.sin(a), yc - drop * (.5 + .5 * np.cos(a)) + egik * np.sin(a) + .0020 * o * np.sin(a * 3 + ph), bc + ez * np.cos(a)], 1)
    return C, R * (1 + .06 * np.sin(a * 3 + ph) + .035 * np.sin(a * 7 + 2 * ph)), bc
def engel(p):
    """atkının giremeyeceği yer: beden / boğazlık / çene (8,5 mm pay) ve zırh askısı (3 mm pay); içi < 0"""
    db, _, _ = T.Y.isaretli(p, 8); return np.minimum(db - .0085 * o, np.maximum(alan_y(p), -ust_kenar(p)) - .0030 * o)
def engel_gr(p, e=.0015):
    G = np.stack([(engel(p + d) - engel(p - d)) / (2 * e) for d in np.eye(3) * e], 1); return nrm(G)
TUR = [(ny + .004 * o, .026 * o, .003 * o, .026 * o, .4, .007 * o), (ny + .033 * o, .022 * o, 0., .010 * o, 2.1, -.009 * o), (ny + .058 * o, .018 * o, -.002 * o, .002 * o, 3.7, .004 * o)]
AV, AF, AW = [], [], []
for ti, tt in enumerate(TUR):                                                                         # her tur kendi tüpü: aralarında doğal kat çizgisi kalır
    C, Rr, bc_ = tur_c(*tt)
    for it in range(10):                                                                               # engele giren tur, engelin yüzeyine dik dışarı itilir
        need = Rr * .80 - engel(C)
        if (need <= 0).all(): break
        C = C + engel_gr(C) * np.maximum(need, 0)[:, None] * .9
    C = g1(C, 2.0, axis=0, mode="wrap"); Tg = nrm(np.roll(C, -1, 0) - np.roll(C, 1, 0)); Nr = np.c_[C[:, 0], 0 * C[:, 0], C[:, 2] - bc_]; Nr = nrm(Nr - Tg * (Nr * Tg).sum(1, keepdims=True)); Bn = np.cross(Tg, Nr)
    u = np.linspace(0, 2 * np.pi, 20, endpoint=False); s_ = np.linspace(0, 1, len(C), endpoint=False)
    kr = 1 + .040 * np.sin(s_[:, None] * 2 * np.pi * 9 + u[None] * 2 + ti) + .025 * np.sin(s_[:, None] * 2 * np.pi * 17 - u[None] * 3)   # kumaş buruşukluğu
    pr = np.stack([np.cos(u)[None] * (Rr * .86)[:, None] * kr, np.sin(u)[None] * (Rr * 1.12)[:, None] * kr], 2)
    v, f, _ = Y.supur(C, Nr, Bn, pr, True); wn = .55 * ss(ny - .02 * o, ny + .06 * o, v[:, 1]); W = np.zeros((len(v), T.W.shape[1])); W[:, bi("Neck")] = wn; W[:, bi("UpperChest")] = 1 - wn
    bk = (ss(.050 * o, .080 * o, np.abs(v[:, 0])) * ss(ny + .012 * o, ny - .018 * o, v[:, 1]))[:, None]; W = W * (1 - bk) + al0(v) * bk     # askının üstüne oturan yer askıyla (köprücük) döner
    tek("atki", v, f, boya(v, f, TL * (1 - .04 * ti), 1.0, .03, yum=4), W); AV.append(v); AF.append(f); AW.append(W)
HED["atki"] = 3600
# ---- önde düğüm: turların önde toplandığı yassı yumru
C0 = tur_c(*TUR[0])[0][0]; DUG = C0 + np.array([-.016, -.008, .016]) * o; DR = np.array([.030, .024, .018]) * o
def alan_d(p): return np.maximum(Y.smin((np.linalg.norm((p - DUG) / DR, axis=1) - 1) * DR.min(), (np.linalg.norm((p - DUG - np.array([.020, .010, -.004]) * o) / (DR * .7), axis=1) - 1) * DR.min() * .7, .006), -engel(p))
v, f = K.sdf_ag(alan_d, DUG - .06, DUG + .06, h=.0040, yum=1.2, duz=3); v, f = K.en_buyuk(v, f); n = K.normaller(v, f)
v = v + n * (.0012 * o * np.sin((v[:, 0] - DUG[0]) * 900 + (v[:, 1] - DUG[1]) * 500))[:, None]; W = np.zeros((len(v), T.W.shape[1])); W[:, bi("Neck")] = .15; W[:, bi("UpperChest")] = .85
tek("atki_dugum", v, f, boya(v, f, TL * .97, 1.0, .03, yum=4), W); AV.append(v); AF.append(f); AW.append(W); HED["atki_dugum"] = 700
av = np.concatenate(AV); aW = np.concatenate(AW)
print("ATKI köşe", len(av), "y %.3f..%.3f (boyun %.3f)" % (av[:, 1].min(), av[:, 1].max(), ny))
# ---- sarkan uç: arkadaki turun ALTINDAN çıkar, sırtta zırhın üstüne yatar, ucuna doğru incelir
Ys = K.Yuzey(np.r_[zv, iv], np.r_[zf, i_f + len(zv)]); uv_ = np.r_[zv, iv, av]; uW_ = np.r_[Wv, iW, aW]
na_ = 46; uu = np.linspace(0, 1, na_); yb_ = TUR[0][0] - .004 * o; yy_ = yb_ + (gy - .045 * o - yb_) * uu; xx_ = -(.030 + .020 * uu) * o
q, _ = At.at(Ys, np.stack([xx_, yy_, np.full(na_, zn)], 1), -ON, .45); q = Y.yumusat(q, 2.0); qn = Ys.yakin(q); N = nrm(Ys.al(Ys.n, qn[1], qn[2])); N = disa(N, -ON)
Tg = nrm(np.gradient(q, axis=0)); Bn = nrm(np.cross(N, Tg)); w_ = .021 * o * (1 - .30 * ss(.78, 1.0, uu)); k_ = .0048
pr = np.stack([np.stack([np.zeros(na_), -w_], 1), np.stack([np.full(na_, k_ * .7), -w_], 1), np.stack([np.full(na_, k_), -w_ * .7], 1), np.stack([np.full(na_, k_), w_ * .7], 1), np.stack([np.full(na_, k_ * .7), w_], 1), np.stack([np.zeros(na_), w_], 1)], 1)
vv, ff, _ = Y.supur(q + N * .0020, N, Bn, pr); tek("atki_uc", vv, ff, boya(vv, ff, TL * .96, .8, .03, yum=4), kopya(vv, uv_, uW_))

# ================================================================ 8) dirseği aşan mor kol ısıtıcı (ağızları kıvrık) + beyaz bant + dış önkolda gri plaka ve üç koyu kayış
T_ALT = 1.95
def alan_k(p):
    d, fi, w = T.Y.isaretli(p, 8); t = np.where(p[:, 0] > 0, T.kol_t(p, "Left")[0], T.kol_t(p, "Right")[0]); return d - (.0042 + .0012 * ss(.8, 1.4, t) + .0008 * ss(T_ALT - .25, T_ALT, t)) * o
for sd, y_ in Y.YON.items():
    a, b, c = j[sd + "UpperArm"], j[sd + "LowerArm"], j[sd + "Hand"]; P_ = np.stack([a + (b - a) * T_UST, b, c]); lo = P_.min(0) - .09; hi = P_.max(0) + .09
    v, f = K.sdf_ag(alan_k, lo, hi, h=.0062, yum=1.1, duz=4); t, d = T.kol_t(v, sd); v, f = K.kes(v, f, np.where((v[:, 0] * y_ > .05) & (d < .10), np.minimum(t - T_UST, T_ALT - t) * .28, -1)); v, f = K.en_buyuk(v, f); v = K.kenar_duz(v, f, sig=.006)
    n = K.normaller(v, f); t, _ = T.kol_t(v, sd); ka = np.arctan2(v[:, 2] - b[2], (v[:, 0] - b[0]) * y_)
    v = K.duzle(v + n * (.0010 * o * (np.sin(t * 40 + 1.2 * np.sin(ka * 2)) * ss(T_ALT - .30, T_ALT - .08, t) + 1.4 * np.sin(t * 30 + ka * 3) * np.exp(-((t - 1.0) / .09) ** 2)))[:, None], f, 1); W = K.agirlik(v, f, T.Y, T.W, 8)
    V2, F2, src, ast = K.kenarla(v, f, .0026, .008, adim=3); tek("kolluk", V2, F2, np.where((ast > .6)[:, None], MOR * .6, boya(v, f, MOR * 1.12, .7, .015, yum=8)[src]), W[src]); HED["kolluk"] = 2200
    e = nrm((b - a)[None])[0]; ef = nrm((c - b)[None])[0]
    for l in K.donguler(f):                                                                            # iki ağız da kalın kıvrık (üstteki daha kalın)
        P = v[l]; tl, _ = T.kol_t(P, sd); ust = tl.mean() < 1.0; ex_ = e if ust else ef; mr = a if ust else b
        P = Y.yumusat(Y.yeniden(P, 56, True), 1.5, True); N = nrm(P - mr - np.outer((P - mr) @ ex_, ex_)); pr = Y.yuvar(.0066, .018 * o, .0030) - [.0024, .004 * o] if ust else Y.yuvar(.0050, .013 * o, .0023) - [.0020, .009 * o]
        vv, ff, _ = Y.supur(P, N, np.tile(ex_, (56, 1)), pr, True); tek("kolluk_agiz", vv, ff, MOR * 1.30, kopya(vv, v, W)); HED["kolluk_agiz"] = 700
    Yq = K.Yuzey(v, f)
    vv, ff, _, _, _ = Y.halka(T, Yq, a + (b - a) * (T_UST + .10), e, .0160 * o, .0032, yuk=.0006, na=44, egim=(.04, .02), ic=.0015); tek("kol_bant", vv, ff, BEYAZ, kopya(vv, v, W))
    dd = dis_yon(sd, y_, ef); d2 = np.cross(ef, dd); Wg = tek_kemik(1, sd + "LowerArm")
    s0, s1 = 1.08, 1.86; s_ = np.linspace(s0, s1, 20); ph = np.radians(np.linspace(-56, 56, 19)); RR = np.zeros((len(s_), len(ph)))
    for i, ss_ in enumerate(s_):
        mer = b + (c - b) * (ss_ - 1); dirs = np.cos(ph)[:, None] * dd + np.sin(ph)[:, None] * d2; tq = Yq.isin(np.tile(mer, (len(ph), 1)), dirs, .2)[0]; RR[i] = np.where(np.isfinite(tq), tq, np.nan)
    print("KOL PLAKA", sd, "ışın tutmayan", int(np.isnan(RR).sum()), "/", RR.size)
    for k in range(RR.shape[1]):
        ok = np.isfinite(RR[:, k])
        if ok.sum() >= 2: RR[:, k] = np.interp(np.arange(len(s_)), np.flatnonzero(ok), RR[ok, k])
    RR = np.where(np.isfinite(RR), RR, np.nanmedian(RR)); RR = g1(g1(RR, 2.0, axis=0, mode="nearest"), 1.2, axis=1, mode="nearest") + .0032 + .0030 * o * ss(1.30, 1.08, s_)[:, None] * np.cos(ph)[None] ** 2
    G = np.stack([b + (c - b) * (ss_ - 1) + (np.cos(ph)[:, None] * dd + np.sin(ph)[:, None] * d2) * RR[i][:, None] for i, ss_ in enumerate(s_)])
    vg, fg = Y.levha(G, .0048, .6); tek("kol_plaka", vg, fg, boya(vg, fg, PL, .5, .02, yum=3), np.repeat(Wg, len(vg), 0)); Yu = K.Yuzey(np.r_[v, vg], np.r_[f, fg + len(v)])
    for ss_ in (1.20, 1.50, 1.79):                                                                      # üç koyu kayış: plakanın ve ısıtıcının üstünden
        mer = b + (c - b) * (ss_ - 1); A = np.linspace(0, 2 * np.pi, 48, endpoint=False); dirs = np.cos(A)[:, None] * dd + np.sin(A)[:, None] * d2; q, _ = At.at(Yu, mer + dirs * 0, dirs, .10)
        q = g1(q, 1.0, axis=0, mode="wrap"); vv, ff, _ = Y.supur(q + dirs * .0004, dirs, np.tile(ef, (48, 1)), Y.yuvar(.0024, .0105 * o, .0010) - [.0008, .0052 * o], True); tek("kol_kayis", vv, ff, KOYU, np.repeat(Wg, len(vv), 0))

ag = {}
for p in T.parca:
    if not np.isfinite(p["v"]).all() or (p["n"] is not None and not np.isfinite(p["n"]).all()): print("SONLU DEĞİL", p["ad"], int((~np.isfinite(p["v"])).any(1).sum()))
for p in T.parca: ag[p["ad"]] = ag.get(p["ad"], 0) + len(p["f"])
print("üçgen", sum(ag.values()), sorted(ag.items(), key=lambda q: -q[1])[:20]); T.sade(HED)
KL = "ozgun"
if os.environ.get("DBG_RENK"):                                                                      # ölçüm: şüpheli parçalar ayrı renk, ayrı klasöre
    RENK = {"ic": [.1, .9, .1], "ic_bogaz": [.1, .9, .1], "pant": [.1, .3, .9], "atki": [.95, .85, .1], "atki_dugum": [.6, .9, .2], "atki_uc": [.9, .1, .1], "pelerin": [.9, .2, .9], "ten": [.1, .8, .9], "kemer": [1, .5, 0]}
    for p_ in T.parca:
        if p_["ad"] in RENK: p_["c"] = np.tile(RENK[p_["ad"]], (len(p_["v"]), 1))
    KL = "kasumi_dbg"
os.makedirs(os.path.join(K.TMP, KL), exist_ok=True); T.yaz("set_anbu_kasumi_" + g, KL); print("BITTI set_anbu_kasumi", g)
