"""set_oto: Oto Shōzoku — SIFIRDAN (2026-12-28; başka setin hiçbir parçası kullanılmaz). Kaynak: Abumi Zaku (refs/kiyafet/oto/Zaku_Abumi.PNG, TeamDosu.png); renkler resimden.
  - açık kahve bol tunik: kısa geniş kol (dirseğin üstünde biter), uyluğun ortasına iner, belde siyah bantla büzülür; önde üst üste üç 死 (ikisi bandın üstünde, biri altında)
  - omuzdan bele inen iki siyah kayış (önde ve arkada)
  - boynu çeneye dek saran kalın gri-lila atkı, koyu benekli; önde hafif sarkar
  - gri-lila bol pantolon, koyu benekli; dizin altında siyah tozluğun içine girer, üstüne kabarır
  - ön kolda siyah kolluk
Yöntemler: pantolon = her yatay dilimde bedene elips uydurma (ortak değişinti) + süper elips alanı; tozluk / kolluk = deriden örneklenen noktalarla nokta bulutu yüzeyi;
tunik = Blender kumaş benzetimi (boyun + bel bandı sabit, gerisi yerçekimiyle sarkar); kemer = tuniğin kendi yüzeyinden kabuk; kayış = tunik ağında en kısa yol;
死 = tuniğin kendi üçgenleri inceltilip harf alanıyla kesilir; atkı = üst üste üç eğik elips simidin birleşimi
python y_oto.py <m|f>  → _tmp/kiyafet_bl/ozgun/set_oto_<g>.bin, sonra oz_bitir.py + ayak_bak.py"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, kit as K, yeni as Y, takim as TK
from kit import ss, nrm
from atolye import At
from scipy.spatial import cKDTree
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra
from scipy.ndimage import gaussian_filter1d as g1
from kanon_k import yazi_sdf

g = sys.argv[1] if len(sys.argv) > 1 else "m"; T = Y.Terzi("oto", g); o = T.o; j = T.j; AD = T.P.ad; bi = AD.index
UP, ON = np.array([0, 1.0, 0]), np.array([0, 0, 1.0])
TUNIK = np.array([.615, .515, .385]); BANT = np.array([.090, .085, .090]); MUREK = np.array([.430, .150, .115]); LILA = np.array([.560, .570, .680]); BENEK = np.array([.140, .125, .165])
TEN = np.array([.9, .72, .58]); TOZ = np.array([.105, .105, .120]); KOLL = np.array([.130, .125, .135]); KAYIS = np.array([.135, .125, .120])
boya = lambda v, f, c, cu=.8, le=.025, yum=8: TK.boya(v, f, c, cukur=cu, leke=le, olcek=.16, yum=yum, e0=.0016)[:, :3]
kalca = j["Hips"][1]; gog = j["Chest"][1]; ustg = j["UpperChest"][1]; ny = j["Neck"][1]; zh = j["Hips"][2]
diz = j["LeftLowerLeg"][1]; ay = j["LeftFoot"][1]; cat = j["LeftUpperLeg"][1] - .050 * o; HED = {}
YAN = {sd: float(np.sign(j[sd + "UpperLeg"][0])) for sd in ("Left", "Right")}
rng = np.random.default_rng(11)


def ornek(F, n):
    """yüzeyden alana göre düzgün dağılmış nokta + normal"""
    P = T.v[F]; A = np.linalg.norm(np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]), axis=1); i = rng.choice(len(F), n, p=A / A.sum()); s1 = np.sqrt(rng.random(n)); r2 = rng.random(n)
    b = np.c_[1 - s1, s1 * (1 - r2), s1 * r2]; return (P[i] * b[..., None]).sum(1), nrm((T.n[F[i]] * b[..., None]).sum(1))
def govde_ag(V, F, tur=12):
    W = K.agirlik(V, F, T.Y, T.W, tur); W[:, bi("Neck")] += W[:, bi("Head")]; W[:, bi("Head")] = 0; return W
def benek(V, tohum, olc):
    """koyu benek deseni: rastgele küreler (kapsama ~%35) + kenarı kıran dalga"""
    r = np.random.default_rng(tohum); lo, hi = V.min(0) - olc, V.max(0) + olc; n = int(.14 * np.prod(hi - lo) / olc ** 3) + 6
    C = lo + r.random((n, 3)) * (hi - lo); R = olc * (.6 + .8 * r.random(n)); dd, ii = cKDTree(C).query(V, 6); s = (dd / R[ii]).min(1)
    return s + .12 * np.sin(V @ np.array([31., 17., 43.]) / o) * np.sin(V @ np.array([-23., 41., 19.]) / o)
def benek_kes(V, F, kv, kW, tohum, olc, kal):
    """benekler ayrı ince parça: ana yüzeyin kendi üçgenleri benek sınırından kesilir, normal boyunca kal kadar dışarı (kenar keskin kalır)"""
    nn = K.normaller(V, F); Vk, Fk = K.kes(V + nn * kal, F, 1 - benek(V, tohum, olc)); kq_, inv = np.unique(Fk, return_inverse=True); Vk = Vk[kq_]; Fk = inv.reshape(-1, 3)
    T.ekle("arma", Vk, Fk, boya(Vk, Fk, BENEK, .6, .02, yum=3), Y.agirlik_kop(T, Vk, kv, kW))


# ================================================================ 1) PANTOLON: her yatay dilimde bacağa / leğene elips uydurulur (noktaların ortak değişintisi), boya göre bolluk verilip süper elips alanı olur
bel = kalca + .040 * o; pb = diz - .140 * o
Sb, Nb = ornek(T.f[(T.kolW[T.f].max(1) < .3) & (T.kafaW[T.f].max(1) < .5)], 300000)
def kov(Q, ys, w=.010, kapsa=-9.0):
    """dilim elipsi: noktaların ortak değişintisi; kapsa yüksekliğinin altında elips bütün noktaları içine alacak kadar büyütülür (en uzak Mahalanobis uzaklığı)"""
    D = []
    for y0 in ys:
        q = Q[np.abs(Q[:, 1] - y0) < w][:, [0, 2]]
        if len(q) < 40: D.append(D[-1] if D else [0, 0, 1e-3, 0, 1e-3]); continue
        c = q.mean(0); C_ = np.cov((q - c).T)
        if y0 < kapsa: e = q - c; C_ = C_ * max(np.percentile(np.einsum("ni,ij,nj->n", e, np.linalg.inv(2 * C_), e), 99.5), 1.0)
        D.append([c[0], c[1], C_[0, 0], C_[0, 1], C_[1, 1]])
    D = np.array(D)
    for i in np.nonzero(np.asarray(ys) < kapsa)[0][::-1]:                                                  # kapsanan bölgede (etek) aşağı doğru daralmaz: kumaş dökülür
        if i + 1 < len(D): D[i, 2] = max(D[i, 2], D[i + 1, 2]); D[i, 4] = max(D[i, 4], D[i + 1, 4])
    return np.asarray(ys), g1(D, 1.5, axis=0, mode="nearest")
def elips(p, ys, D, bag, us=2.3):
    i = np.clip((p[:, 1] - ys[0]) / (ys[1] - ys[0]), 0, len(ys) - 1.001); i0 = i.astype(int); t = (i - i0)[:, None]; cx, cz, xx, xz, zz = (D[i0] * (1 - t) + D[i0 + 1] * t).T
    h = np.sqrt((xx - zz) ** 2 / 4 + xz ** 2); l1 = (xx + zz) / 2 + h; l2 = np.maximum((xx + zz) / 2 - h, 1e-8)
    bos = np.abs(xz) < 1e-12; ex = np.where(bos, (xx >= zz) * 1.0, xz); ez = np.where(bos, (xx < zz) * 1.0, l1 - xx); nn = np.hypot(ex, ez) + 1e-12; ex, ez = ex / nn, ez / nn
    dx, dz = p[:, 0] - cx, p[:, 2] - cz; u = dx * ex + dz * ez; w = dz * ex - dx * ez; A = np.sqrt(2 * l1) + bag; B = np.sqrt(2 * l2) + bag
    return ((np.abs(u / A) ** us + np.abs(w / B) ** us) ** (1 / us) - 1) * np.minimum(A, B)
BL = {sd: kov(Sb[Sb[:, 0] * s_ > .010], np.arange(pb - .03, cat + .045 * o, .008)) for sd, s_ in YAN.items()}; BP = kov(Sb, np.arange(cat - .02 * o, bel + .04, .008))
bagP = lambda y: np.interp(y, [pb, diz - .112 * o, diz - .086 * o, diz - .050 * o, diz + .05 * o, cat - .05 * o, cat + .01 * o, kalca, bel], [.005, .007, .028, .036, .037, .034, .026, .014, .007]) * o
def alan_p(p):
    b = bagP(p[:, 1]); L = np.minimum(*[elips(p, *BL[sd], b) for sd in YAN]); Pl = elips(p, *BP, b, 2.2) + 2.5 * np.maximum(cat + .01 * o - p[:, 1], 0)
    d, fi, w = T.Y.isaretli(p, 6); kw = T.Y.al(T.kolW, fi, w); f_ = np.minimum(Y.smin(L, Pl, .014 * o), np.where(kw < .3, d - .0065 * o, 9.0))
    return np.maximum.reduce([f_, p[:, 1] - bel, pb - p[:, 1]])
v, f = K.sdf_ag(alan_p, [-.27, pb - .02, zh - .21], [.27, bel + .03, zh + .21], h=.0085, yum=1.2, duz=4); v, f = K.en_buyuk(v, f)
n = K.normaller(v, f); x, y, z = v.T; an = np.arctan2(np.abs(x) - .085 * o, z - zh); kab = np.exp(-((y - (diz - .075 * o)) / (.035 * o)) ** 2)
v = K.duzle(v + n * ((.0040 * kab * np.sin(an * 7 + 2.1 * np.sin(y * 60 / o)) + .0014 * ss(diz, cat, y) * np.sin(an * 5 + y * 25 / o)) * o)[:, None], f, 1)
Wp = govde_ag(v, f, 14); pv, pf, pW = v.copy(), f.copy(), Wp; Yp = K.Yuzey(v, f)
V2, F2, src, ast = K.kenarla(v, f, .0030, .010, adim=3); T.ekle("pant", V2, F2, np.where((ast > .6)[:, None], LILA * .7, boya(v, f, LILA, .8, .02, yum=10)[src]), Wp[src]); HED["pant"] = 3400
benek_kes(v, f, pv, pW, 3, .050 * o, .0010 * o)

# ================================================================ 2) TOZLUK: baldır derisinden örneklenen noktaların düzlemleriyle (yakın komşu ağırlıklı) kurulan yüzey, pay kadar dışarıda; üst ağzı hafif açık, bilekte kayış kabartısı
for sd, s_ in YAN.items():
    a_, b_ = j[sd + "LowerLeg"], j[sd + "Foot"]; cF = T.v[T.f].mean(1)
    Q, Nq = ornek(T.f[(cF[:, 1] > ay - .03) & (cF[:, 1] < diz + .02) & (cF[:, 0] * s_ > 0) & (T.kolW[T.f].max(1) < .3)], 70000); kd = cKDTree(Q)
    def alan_t(p, Q=Q, Nq=Nq, kd=kd, a_=a_, b_=b_):
        dd, ii = kd.query(p, 10); w = np.exp(-((dd - dd[:, :1]) / .005) ** 2); s = (((p[:, None] - Q[ii]) * Nq[ii]).sum(2) * w).sum(1) / w.sum(1)
        zc = b_[2] + (a_[2] - b_[2]) * np.clip((p[:, 1] - b_[1]) / (a_[1] - b_[1]), 0, 1); on_ = ss(-.03 * o, .03 * o, p[:, 2] - zc)
        off = (.0115 + .0045 * ss(diz - .115 * o, diz - .068 * o, p[:, 1])) * o; ust_ = diz - (.082 - .016 * on_) * o
        return np.maximum.reduce([s - off, (ay + .008 * o) - p[:, 1], p[:, 1] - ust_])
    c0 = (a_ + b_) / 2; v, f = K.sdf_ag(alan_t, [c0[0] - .11, ay - .02, c0[2] - .13], [c0[0] + .11, diz, c0[2] + .13], h=.0055, yum=1.0, duz=3); v, f = K.en_buyuk(v, f)
    n = K.normaller(v, f); y = v[:, 1]; kab = np.exp(-((y - (ay + .044 * o)) / (.0065 * o)) ** 6) + .6 * np.exp(-((y - (ay + .110 * o)) / (.005 * o)) ** 6)
    v = K.duzle(v + n * (.0022 * kab * o)[:, None], f, 1); W = govde_ag(v, f, 8)
    V2, F2, src, ast = K.kenarla(v, f, .0028, .008, adim=3); c = boya(v, f, TOZ, .7, .02, yum=4) * (1 - .18 * np.minimum(kab, 1))[:, None]
    T.ekle("ksargi", V2, F2, np.where((ast > .6)[:, None], TOZ * .7, c[src]), W[src])
HED["ksargi"] = 1100

# ================================================================ 3) KOLLUK: ön kol derisinden aynı nokta bulutu yüzeyi; dirseğin altından bileğe
for sd in ("Left", "Right"):
    L_ = np.linalg.norm(j[sd + "Hand"] - j[sd + "LowerArm"]); cF = T.v[T.f].mean(1); tF, dF = T.kol_t(cF, sd)
    Q, Nq = ornek(T.f[(T.kolW[T.f].min(1) > .5) & (tF > .95) & (tF < 2.05) & (dF < .09)], 50000); kd = cKDTree(Q)
    def alan_k(p, Q=Q, Nq=Nq, kd=kd, sd=sd, L_=L_):
        dd, ii = kd.query(p, 10); w = np.exp(-((dd - dd[:, :1]) / .004) ** 2); s = (((p[:, None] - Q[ii]) * Nq[ii]).sum(2) * w).sum(1) / w.sum(1); t, _ = T.kol_t(p, sd)
        return np.maximum.reduce([s - (.0042 + .0014 * ss(1.6, 1.15, t)) * o, (1.12 - t) * L_, (t - 1.93) * L_])
    A_ = np.array([j[sd + q] for q in ("LowerArm", "Hand")]); v, f = K.sdf_ag(alan_k, A_.min(0) - .07, A_.max(0) + .07, h=.0050, yum=1.0, duz=3); v, f = K.en_buyuk(v, f)
    W = govde_ag(v, f, 8); V2, F2, src, ast = K.kenarla(v, f, .0024, .007, adim=3)
    T.ekle("kolluk", V2, F2, np.where((ast > .6)[:, None], KOLL * .7, boya(v, f, KOLL, .7, .02, yum=4)[src]), W[src])
HED["kolluk"] = 800

for sd in ("Left", "Right"):
    t, _ = T.kol_t(T.v, sd); s_ = np.where((T.v[:, 0] * YAN[sd] > .05) & (T.kolW > .5), np.minimum(t - .62, 1.18 - t), -1.0)
    q, fq, Wq, nq = K.kes(T.v, T.f, s_, T.W, T.n); q, fq, Wq, nq = K.en_buyuk(q, fq, Wq, nq); T.ekle("ten", q + nrm(nq) * .0006, fq, TEN, Wq)

# ================================================================ 4) TUNİK: gövde dilim elipsleri + kol tüpü ile bol ilk biçim; Blender kumaşı boyun / omuz ve bel bandından tutturulup yerçekimiyle sarkıtılır (pantolona çarpar)
yb = kalca + .085 * o; hem = cat - .100 * o
BT = kov(Sb, np.arange(hem - .03, ny + .02 * o, .008), kapsa=cat + .02 * o)
nq = T.v[(np.abs(T.v[:, 1] - ny) < .012) & (T.kolW < .3)]; zk = nq[:, 2].mean(); rn = np.percentile(np.hypot(nq[:, 0], nq[:, 2] - zk), 70)
bagT = lambda y: np.interp(y, [hem, cat, yb - .035 * o, yb, yb + .035 * o, gog, ustg, ny], [.036, .030, .022, .009, .024, .025, .015, .010]) * o
RK = {}
for sd in ("Left", "Right"):
    cF = T.v[T.f].mean(1); Sa, _ = ornek(T.f[T.kolW[T.f].min(1) > .6], 60000); t, dk = T.kol_t(Sa, sd); m_ = (t > 0) & (t < 1.05) & (Sa[:, 0] * YAN[sd] > 0)
    tb = np.linspace(.05, 1.0, 12); RK[sd] = (tb, np.array([np.percentile(dk[m_ & (np.abs(t - q) < .06)], 85) if (m_ & (np.abs(t - q) < .06)).sum() > 20 else np.nan for q in tb]))
    ok = np.isfinite(RK[sd][1]); RK[sd] = (tb, np.interp(tb, tb[ok], RK[sd][1][ok]))
LU = {sd: np.linalg.norm(j[sd + "LowerArm"] - j[sd + "UpperArm"]) for sd in RK}
KU = .74                                                                                                # kol ağzı (0 omuz, 1 dirsek)
def kol_alan(p):
    out = []
    for sd in RK:
        t, dk = T.kol_t(p, sd); R = np.interp(t, *RK[sd]) + (.011 + .012 * np.clip(t, 0, 1)) * o
        out.append((np.maximum.reduce([dk - R, (t - KU - .07) * LU[sd], (-.06 - t) * LU[sd]]), t))
    return out
def alan_u(p):
    b = bagT(p[:, 1]); f_ = elips(p, *BT, b, 2.6); kolF = kol_alan(p)
    f_ = Y.smin(f_, np.minimum(kolF[0][0], kolF[1][0]), .018 * o)
    d, fi, w = T.Y.isaretli(p, 6); kw = T.Y.al(T.kolW, fi, w); el = (kolF[0][1] > KU + .07) | (kolF[1][1] > KU + .07)
    f_ = np.minimum(f_, np.where(((kw < .3) | ~el) & (p[:, 1] > cat + .01 * o), d - .010 * o, 9.0)); f_ = np.where(el & (kw > .5), np.maximum(f_, .004), f_)
    boyun = np.where(p[:, 1] > ny - .055 * o, (rn + .017 * o) - np.hypot(p[:, 0], p[:, 2] - zk), -9.0)
    return np.maximum.reduce([f_, boyun, p[:, 1] - (ny + .010 * o), (hem - .030 * o) - p[:, 1]])     # etek ucu / kol ağzı aşağıda düz düzlemle kesilir
xm = max(abs(j["LeftLowerArm"][0]), abs(j["RightLowerArm"][0])) + .09
v, f = K.sdf_ag(alan_u, [-xm, hem - .030 * o - .02, zh - .24], [xm, ny + .03 * o, zh + .24], h=.0100, yum=1.2, duz=4); v, f = K.en_buyuk(v, f)
cY = v[f].mean(1); nY = nrm(np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]))                               # kesme düzlemlerinin kapak yüzleri: düzlemde ve normali düzleme dik
rY = np.hypot(cY[:, 0], cY[:, 2] - zk); kap = ((cY[:, 1] > ny + .010 * o - .006) & (np.abs(nY[:, 1]) > .7) & (rY < rn + .050 * o)) | ((cY[:, 1] > ny - .061 * o) & (rY < rn + .023 * o))
v, f = K.en_buyuk(v, f[~kap])
kolF = kol_alan(v); bT = elips(v, *BT, bagT(v[:, 1]), 2.6); s_ = v[:, 1] - hem                         # etek ucu ve kol ağzı: köşesi yuvarlanmamış düz kesik
for k, sd in enumerate(RK): s_ = np.minimum(s_, np.where((kolF[k][0] < bT) & (v[:, 0] * YAN[sd] > .05), (KU - kolF[k][1]) * LU[sd], 9.0))
v, f = K.kes(v, f, s_); v, f = K.en_buyuk(v, f); v = K.kenar_duz(v, f, sig=.006); print("tunik açık kenar", len(K.donguler(f)) if hasattr(K, "donguler") else "?")
kolT = np.zeros(len(v))
for sd in RK: t, dk = T.kol_t(v, sd); kolT = np.maximum(kolT, ss(-.05, .15, t) * (dk < .11) * (v[:, 0] * YAN[sd] > .06))
pin = np.maximum.reduce([np.exp(-((v[:, 1] - yb) / (.013 * o)) ** 4), ss(ny - .075 * o, ny - .045 * o, v[:, 1]), .45 * kolT * ss(.0, .3, kolT), .30 * ss(gog, ny, v[:, 1])])
print("tunik ilk", len(v), "köşe; sabit", int((pin > .5).sum()))
w = v.copy() if os.environ.get("SIMYOK") else T.sim("tunik", v, f, v.copy(), pin, [(pv, pf)], kare=24, egil=4.0, ger=30, kay=10, mes=.004, kutle=.16)
db, fi, ww = T.Y.isaretli(w, 8); w = w + T.Y.al(T.Y.n, fi, ww) * np.maximum(.0045 * o - db, 0)[:, None]                               # benzetim sonrası bedene giren köşe dışarı
dp, fi, ww = Yp.isaretli(w, 8); w = w + Yp.al(Yp.n, fi, ww) * (np.maximum(.0035 * o - dp, 0) * (w[:, 1] < yb))[:, None]
print("tunik benzetim: bedende en derin mm", (db.min() * 1000).round(1), "pantolonda", (dp[w[:, 1] < yb].min() * 1000).round(1))
v = K.duzle(w, f, 1); Wu = govde_ag(v, f, 18); km = (.35 * ss(yb - .02 * o, hem, v[:, 1]))[:, None]; Hh = np.zeros_like(Wu); Hh[:, bi("Hips")] = 1; Wu = Wu * (1 - km) + Hh * km
uv_, uf, uW = v.copy(), f.copy(), Wu; Yu = K.Yuzey(v, f)
V2, F2, src, ast = K.kenarla(v, f, .0026, .008, rulo=1.0, adim=3); T.ekle("ust", V2, F2, np.where((ast > .6)[:, None], TUNIK * .78, boya(v, f, TUNIK, .85, .03, yum=12)[src]), Wu[src]); HED["ust"] = 5600

# ================================================================ 5) BEL BANDI: tuniğin kendi yüzeyinden (kol hariç) dışa doğru kalın kabuk, bel yüksekliğinde
kolF_ = np.zeros(len(uf), bool)
for sd in RK: t, dk = T.kol_t(uv_[uf].mean(1), sd); kolF_ |= (t > .02) & (dk < .11)
Yg = K.Yuzey(K.duzle(uv_.copy(), uf, 6), uf[~kolF_])
def alan_b(p):
    _, _, _, d = Yg.yakin(p, 8); return np.maximum(d - .0048 * o, np.abs(p[:, 1] - yb) - .0175 * o)
vb, fb = K.sdf_ag(alan_b, [-.28, yb - .03 * o, zh - .24], [.28, yb + .03 * o, zh + .24], h=.0038, yum=1.0, duz=3); vb, fb = K.en_buyuk(vb, fb)
T.ekle("kemer", vb, fb, boya(vb, fb, BANT, .6, .02, yum=3), Y.agirlik_kop(T, vb, uv_, uW)); HED["kemer"] = 1000

# ================================================================ 6) OMUZ KAYIŞLARI: tunik ağının kenar çizgesinde omuz üstünden bel bandına (önde ve arkada) en kısa yol, yumuşatılıp şerit olur
E_ = np.r_[uf[:, [0, 1]], uf[:, [1, 2]], uf[:, [2, 0]]]; Lk = np.linalg.norm(uv_[E_[:, 0]] - uv_[E_[:, 1]], axis=1)
G = coo_matrix((Lk, (E_[:, 0], E_[:, 1])), shape=(len(uv_), len(uv_))).tocsr(); G = G.maximum(G.T)
def en_yakin(P, m): i = np.nonzero(m)[0]; return i[np.argmin(np.linalg.norm(uv_[i] - P, axis=1))]
for sd, s_ in (("Left", 1.0), ("Right", -1.0)):
    s_ = YAN[sd]; bas = en_yakin(np.array([s_ * .080 * o, ny - .022 * o, zk]), np.ones(len(uv_), bool)); D_, onc = dijkstra(G, indices=bas, return_predecessors=True)
    for yz in (1, -1):
        hy = yb + .006 * o; son = en_yakin(np.array([s_ * .088 * o, hy, zh + yz * .3]), (np.abs(uv_[:, 1] - hy) < .008) & ((uv_[:, 2] - zh) * yz > 0) & (kolT < .1))
        yol = [son]
        while yol[-1] != bas and onc[yol[-1]] >= 0: yol.append(onc[yol[-1]])
        P = Y.yumusat(Y.yeniden(uv_[yol[::-1]], 60), 3.0); q, _, _, _ = Yu.yakin(P, 8)
        vv, ff, _ = Y.serit(Yu, q, .017 * o, .0026, yuk=.0018, yum=1.2, adim=.005); T.ekle("kayis", vv, ff, boya(vv, ff, KAYIS, .6, .02, yum=2), Y.agirlik_kop(T, vv, uv_, uW))
HED["kayis"] = 500

# ================================================================ 7) ÜÇ 死: tuniğin göğüs / etek önündeki kendi üçgenleri üç kez inceltilir, fırça izli harf alanıyla kesilip hafif dışarı alınır (basılı mürekkep)
SI = yazi_sdf("死", "C:/Windows/Fonts/YuGothB.ttc")
def firca(u, w): return SI(u + .12 * w, w * 1.04) - .035 + .025 * np.sin(u * 11 + w * 7) * np.sin(w * 13 - u * 5)
def incelt(V, F):
    E = np.sort(np.r_[F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]], 1); u, inv = np.unique(E, axis=0, return_inverse=True); m = len(V) + inv.ravel().reshape(3, -1).T
    a, b, c = F.T; ab, bc, ca = m.T; return np.r_[V, (V[u[:, 0]] + V[u[:, 1]]) / 2], np.r_[np.c_[a, ab, ca], np.c_[ab, b, bc], np.c_[ca, bc, c], np.c_[ab, bc, ca]]
cU = uv_[uf].mean(1); nU = nrm(np.cross(uv_[uf[:, 1]] - uv_[uf[:, 0]], uv_[uf[:, 2]] - uv_[uf[:, 0]]))
for yk in (yb + .176 * o, yb + .078 * o, yb - .092 * o):
    q0, n0 = At.at(Yu, np.array([[0, yk, zh]]), ON[None], .5); c0 = q0[0]; R = .040 * o
    sec = (np.linalg.norm(cU - c0, axis=1) < 1.7 * R) & ((nU @ ON) * np.sign((cU - np.array([0, 0, zh])) @ ON) > .15)
    uq, inv = np.unique(uf[sec], return_inverse=True); V, F = uv_[uq], inv.reshape(-1, 3)
    for _ in range(3): V, F = incelt(V, F)
    V, _, _, _ = Yu.yakin(V, 8); nn = K.normaller(V, F); nn = np.where(((nn @ ON) < 0)[:, None], -nn, nn); s = firca((V[:, 0] - c0[0]) / R, (V[:, 1] - c0[1]) / R)
    Vk, Fk = K.kes(V + nn * .0012 * o, F, -s); kq_, inv = np.unique(Fk, return_inverse=True); Vk = Vk[kq_]; Fk = inv.reshape(-1, 3)
    if (K.normaller(Vk, Fk) @ ON).mean() < 0: Fk = Fk[:, ::-1]
    T.ekle("arma", Vk, Fk, MUREK * (.92 + .16 * rng.random((len(Vk), 1))), Y.agirlik_kop(T, Vk, uv_, uW))
HED["arma"] = 2400

# ================================================================ 8) ATKI: boyun çevresinde üst üste üç eğik elips simit (önü aşağı), önde sarkan kıvrım; bedene giren iç yüzü oyulur
HAL = [(ny - .040 * o, rn + .044 * o, rn + .034 * o, .024 * o, .28), (ny - .006 * o, rn + .029 * o, rn + .024 * o, .022 * o, .20), (ny + .028 * o, rn + .019 * o, rn + .016 * o, .019 * o, .10)]
def simit(p, yc, Rx, Rz, r, eg):
    yy, zz = p[:, 1] - yc, p[:, 2] - zk; c_, s_ = np.cos(eg), np.sin(eg); y2 = c_ * yy + s_ * zz; z2 = c_ * zz - s_ * yy
    rh = np.hypot(p[:, 0], z2); e = np.hypot(p[:, 0] / Rx, z2 / Rz) + 1e-9; return np.hypot(rh - rh / e, y2) - r
def alan_a(p):
    f_ = simit(p, *HAL[0])
    for h_ in HAL[1:]: f_ = Y.smin(f_, simit(p, *h_), .010 * o)
    sark = np.linalg.norm((p - np.array([0, ny - .072 * o, zk + rn + .036 * o])) / (np.array([.040, .026, .017]) * o), axis=1) - 1
    f_ = Y.smin(f_, sark * .020 * o, .016 * o); d, _, _ = T.Y.isaretli(p, 6)
    pay_ = .004 * o + .024 * o * ss(rn + .012 * o, rn + .040 * o, np.hypot(p[:, 0], p[:, 2] - zk)) * (p[:, 1] < ny)                     # omuzda tuniğin üstüne oturur
    return np.maximum(f_, pay_ - d)
va, fa = K.sdf_ag(alan_a, [-.22, ny - .14 * o, zk - .20], [.22, ny + .08 * o, zk + .22], h=.0050, yum=1.0, duz=3); va, fa = K.en_buyuk(va, fa)
n = K.normaller(va, fa); th = np.arctan2(va[:, 0], va[:, 2] - zk); va = K.duzle(va + n * (.0024 * np.sin(th * 11 + va[:, 1] * 70 / o) * o)[:, None], fa, 1)
Wa = np.zeros((len(va), T.W.shape[1])); ka_ = ss(ny - .075 * o, ny + .020 * o, va[:, 1]); Wa[:, bi("Neck")] = .25 + .45 * ka_; Wa[:, bi("UpperChest")] = .75 - .45 * ka_
T.ekle("atki", va, fa, boya(va, fa, LILA * 1.02, .9, .02, yum=6), Wa); HED["atki"] = 3000; benek_kes(va, fa, va.copy(), Wa, 8, .040 * o, .0010 * o)

ag = {}
for p in T.parca:
    if not np.isfinite(p["v"]).all(): print("SONLU DEĞİL", p["ad"])
    ag[p["ad"]] = ag.get(p["ad"], 0) + len(p["f"])
print("set_oto üçgen", sum(ag.values()), sorted(ag.items(), key=lambda q: -q[1])); T.sade(HED)
os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); T.yaz("set_oto_" + g, "ozgun"); print("BITTI set_oto", g)
