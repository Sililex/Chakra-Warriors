"""ss_kodama: Kodama (erkek + kadın) — 2026-12-29, kaynak: kullanıcının kendi görseli (refs/kiyafet/ai/cddfe764...), yalnız kıyafet, logosuz
  - zeytin yeşili uzun yelek: krem biye, düğümlü kapanış, önde açılan sivri etek + altta üçgen ön parça; boyunda BOŞ plakalı koyu bant
  - sağ omuzda kat kat bordo tahta zırh (ip bağlı), sağ kol çıplak, sol kol uzun koyu; dokulu bordo kuşak, solda püsküllü uçlar; açık sandalet
python y_ss_kodama.py <m|f>"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kanon_k import *
import dar
from scipy.ndimage import gaussian_filter1d as gf

H = K.hexc
KIL, KIL_A, KIL_G = H("4C5742"), H("5D6950"), H("30382B"); YOS, YOS_A, YOS_G = H("652A2E"), H("783A3C"), H("41191D"); KAB, KAB_A, KAB_G = H("5E2E2A"), H("7A4640"), H("371A18"); KOY, KOY_G = H("2D2B33"), H("1B1A20"); PAN, PAN_A, PAN_G = H("37333A"), H("443F48"), H("211F24"); KRM = H("CDBB90"); SARG = H("463029"); DERI_ = H("5A3428"); MET = H("AEB2BA")
TH = np.linspace(0, 2 * np.pi, 8, endpoint=False)


def ip(G, L, N, en, kal, c, W, ad="biye", kapali=False):
    tg = nrm(np.gradient(L, axis=0)); N = nrm(N - tg * (N * tg).sum(1, keepdims=True)); vv, ff, _ = Y.supur(L, N, np.cross(tg, N), np.array([np.c_[np.cos(TH) * en, np.sin(TH) * kal] * G.o] * len(L)), kapali); G.T.ekle(ad, vv, ff, c, Y.agirlik_kop(G.T, vv, *W))


def kollar(G):
    T, o = G.T, G.o; t = np.where(T.v[:, 0] > 0, T.kol_t(T.v, "Left")[0], T.kol_t(T.v, "Right")[0]); sol = T.v[:, 0] < 0
    v, f, W, n = K.kes(T.v, T.f, np.where((T.kolW > .12) & sol, np.minimum(1.99 - t, T.kolW - .12) * .2, -.05), T.W, T.n); T.ekle("ten", v + nrm(n) * .0004, f, TEN, W, nrm(n))
    v, f, W, n = K.kes(T.v, T.f, np.where((T.kolW > .12) & ~sol, np.minimum(1.93 - t, T.kolW - .12) * .2, -.05), T.W, T.n); n = nrm(n); t = T.kol_t(v, "Left")[0]; k = np.exp(-((t - 1) / .17) ** 2) * np.sin(t * 56) + .7 * np.exp(-((t - 1.85) / .10) ** 2) * np.sin(t * 80); v = K.kenar_duz(K.duzle(v + n * ((.0055 + .0016 * k) * o)[:, None], f, 3), f, sig=.004); V2, F2, src, ast = K.kenarla(v, f, .0034, .008); T.ekle("kol", V2, F2, np.where((ast > .6)[:, None], KOY_G, G.boya(v, f, KOY)[src]), W[src]); G.hedef["kol"] = 2600


def yelek(G):
    o, T, j = G.o, G.T, G.j; nz, ny = j["Neck"][2], G.boyun; alt = G.belY - .310 * o; B = T.govde_boru(alt - .05, G.belY + .16 * o, lambda y, A: (.0100 + .054 * ss(G.belY - .01, alt, y)) * o, sark=.05)
    v, f = K.sdf_ag(lambda p: Y.smin(T.Y.isaretli(p, 8)[0] - .0140 * o, T.boru_uzak(p, B), .014), [-.40, alt - .06, -.42], [.40, 1.46 * o, .46], h=.0082, yum=1.5, duz=5); x = v[:, 0] / o; onde = ss(-.02, .06, v[:, 2] - G.j["Hips"][2]); hx = np.clip(np.abs(v[:, 0] + .018 * o) / (.150 * o), 0, 1); v, f = K.kes(v, f, v[:, 1] - (alt + .012 * o) - onde * (.200 * o) * (1 - hx ** .85) - (1 - onde) * .030 * o * np.clip(np.abs(v[:, 0]) / (.16 * o), 0, 1)); v, f = K.kes(v, f, ny + .006 * o - .30 * (v[:, 2] - nz) - v[:, 1])
    pass; _, fi, w = T.Y.isaretli(v, 8); kw = K.duzle(np.repeat(T.Y.al(T.kolW, fi, w)[:, None], 3, 1), f, 8)[:, 0]; v, f = K.kes(v, f, (.40 - kw) * .10); v, f = K.en_buyuk(v, f, en_az=.6); v = K.kenar_duz(v, f, sig=.010); n = K.normaller(v, f); y = (v[:, 1] - G.belY) / o
    k = np.sin(y * 60 + 20 * np.abs(v[:, 0]) / o) * np.exp(-((y - .06) / .035) ** 2) + .8 * np.sin(np.arctan2(v[:, 0], v[:, 2] - nz) * 10) * ss(-.02, -.10, y); v = v + n * (k * .0022 * o)[:, None]; kg = ss(.03, .10, y) * np.sin(y * 62 - 30 * v[:, 0] / o + 1.5 * np.sin(y * 21)) * (.30 + .70 * ss(.03, .10, np.abs(v[:, 0]) / o)); v = v + n * (kg * .0034 * o)[:, None]; k = k + kg * 1.1; W = K.agirlik(v, f, T.Y, T.W, 24); q = np.clip(k * .5, -1, 1)[:, None]; c = np.where(q > 0, KIL + (KIL_A - KIL) * q, KIL + (KIL_G - KIL) * -q); V2, F2, src, ast = K.cift_yuz(v, f, .0046 * o, 1.3); T.ekle("yelek", V2, F2, np.where((ast > .6)[:, None], KIL_G, c[src]), W[src]); G.hedef["yelek"] = 7500; G.carp.append((v, f)); G.yuzey(v, f, W); G._kum = (v, f); n = K.normaller(v, f); Yt = K.Yuzey(v, f)
    for l in K.donguler(f):
        if len(l) > 40: ip(G, gf(v[l], 1.5, axis=0, mode="wrap") + n[l] * .0006, n[l], .0050, .0030, KRM, (v, W), kapali=True)
    ys = np.linspace(ny - .008 * o, G.belY + .050 * o, 40); L = np.c_[np.full(40, -.082 * o) * ss(0, .35, np.linspace(0, 1, 40)), ys, np.full(40, .5)]; z = Yt.isin(L, np.tile([0, 0, -1.0], (40, 1)), .8)[0]; ok = np.isfinite(z); L[:, 2] -= np.where(ok, z, 0); L = gf(L[ok], 1.2, axis=0, mode="nearest"); N = nrm(Yt.al(n, *Yt.yakin(L)[1:3])); ip(G, L, N, .0030, .0024, KRM, (v, W))
    La = L.copy(); Na = N.copy()
    ya = np.linspace(G.belY - .036 * o, G.belY - .100 * o, 12); Lb = np.c_[np.linspace(-.040, -.018, 12) * o, ya, np.full(12, .5)]; zb = Yt.isin(Lb, np.tile([0, 0, -1.0], (12, 1)), .8)[0]; okb = np.isfinite(zb); Lb[:, 2] -= np.where(okb, zb, 0); Lb = Lb[okb]; Nb = nrm(Yt.al(n, *Yt.yakin(Lb)[1:3])); ip(G, Lb, Nb, .0030, .0024, KRM, (v, W)); L = np.r_[La, Lb]; N = np.r_[Na, Nb]; nb = len(La)
    for i in [*np.linspace(5, nb - 6, 5).astype(int), nb + len(Lb) // 2]: tg = nrm((L[i + 1] - L[i - 1])[None])[0]; X_ = np.cross(tg, N[i]); b = Y.kutu(L[i] + N[i] * .0040 * o, X_, tg, N[i], .0165 * o, .0046 * o, .0042 * o, .0026); T.ekle("dugme", b[0], b[1], KOY, Y.agirlik_kop(T, b[0], v, W))
    na, nr = 120, 8; a = np.radians(np.linspace(8, 352, na)); D = np.stack([np.sin(a), 0 * a, np.cos(a)], 1); on = .5 + .5 * np.cos(a); t = T.Y.isin(np.c_[0 * a, np.full(na, ny + .010 * o), np.full(na, nz)], D, .3)[0]; r0 = gf(np.minimum(np.where(np.isfinite(t), t, .06), .080 * o), 8, mode="nearest"); s = np.linspace(0, 1, nr); P = R(0, 0, nz) + D[:, None] * (r0[:, None] + .0100 * o)[..., None] * np.ones((1, nr, 1)); P[..., 1] = ny + (-.022 - .024 * on[:, None] + s * .056) * o; vv, ff = Y.levha(P, .0052 * o); T.ekle("yaka", vv, ff, KOY, Y.agirlik_kop(T, vv, v, W)); G.hedef.update(biye=2800, dugme=300, yaka=1200); return v, f, W


def kabuk(G, v, W):
    """sol omuzdan dirseğe yaklaşan dört kat kalın tahta levha: her kat geniş tahtalara bölünmüş, uçları kırık, iple bağlı"""
    o, T, j = G.o, G.T, G.j; a, e = j["RightUpperArm"], j["RightLowerArm"]; ek = nrm((e - a)[None])[0]; L_ = np.linalg.norm(e - a); d = nrm((UP - ek * (UP @ ek))[None])[0]; x = np.cross(ek, d); m = T.v[:, 0] < -.03; Yk = K.Yuzey(T.v, T.f[m[T.f].all(1)]); hi = T.P.ad.index; rs = np.random.default_rng(8)
    def yari(t):
        q = np.linspace(-1.2, 1.2, 9); D = np.cos(q)[:, None] * d + np.sin(q)[:, None] * x; z = Yk.isin(a + ek * t * L_ + D * .2, -D, .2)[0]; z = .2 - z[np.isfinite(z)]; z = z[z < .085 * o]; return np.median(z) if len(z) else .05 * o
    for kat, (t0, t1, bas, uc, aci) in enumerate(((.50, 1.02, .012, .050, 1.40), (.27, .78, .017, .055, 1.50), (.04, .54, .021, .058, 1.55), (-.18, .30, .023, .058, 1.50), (-.36, .07, .022, .050, 1.25))):
        r0, r1 = yari(max(t0, .02)) + bas * o, yari(t1) + uc * o; W_ = np.zeros((1, T.W.shape[1])); u = [.95, .86, .72, .52, .30][kat]; W_[0, hi("RightUpperArm")] = u; W_[0, hi("RightShoulder")] = 1 - u; kn = np.r_[-aci, np.sort(rs.uniform(-.10, .10, 4) + np.linspace(-aci, aci, 6)[1:-1]), aci]
        for i in range(5):
            q = np.linspace(kn[i] + .004, kn[i + 1] - .004, 25); t = np.linspace(0, 1, 13); boy = t1 + rs.uniform(-.05, .03) - t0; uu = np.linspace(-1, 1, 25); kir = gf(rs.uniform(-.05, .05, 25), 1.6) - .012 * np.abs(uu) ** 8; D = np.cos(q)[:, None] * d + np.sin(q)[:, None] * x; tt = t0 + (boy + kir[:, None] * t[None] ** 5) * t[None]; bom = .0016 * np.sqrt(np.clip(1 - uu ** 6, 0, 1))[:, None]; r = r0 + (r1 - r0) * t[None] ** 1.2 + (bom + .0024 * (i % 2)) * o; P = a + ek * (tt * L_)[..., None] + D[:, None] * (r * np.ones((25, 1)))[..., None]
            vv, ff = Y.levha(P, .0058 * o); iq = np.arctan2((vv - a) @ x, (vv - a) @ d); tq = ((vv - a) @ ek) / L_; dm = np.sin(iq * 44 + 1.6 * np.sin(tq * 7 + i * 2) + kat + i)[:, None]; T.ekle("kabuk", vv, ff, (KAB + (KAB_A - KAB) * np.clip(dm, 0, 1) * .6 + (KAB_G - KAB) * np.clip(-dm - .55, 0, 1) * 1.6) * rs.uniform(.90, 1.10), np.repeat(W_, len(vv), 0))
        for q0 in (-.62,):
            Dk = np.cos(q0) * d + np.sin(q0) * x; yn = -np.sin(q0) * d + np.cos(q0) * x; rk = lambda w: r0 + (r1 - r0) * w ** 1.2 + .0135 * o; w = np.linspace(.42, .98, 14); L = a + ek * ((t0 + w * (t1 - t0)) * L_)[:, None] + Dk * rk(w)[:, None]; tg = nrm(np.gradient(L, axis=0)); N = np.cross(np.tile(yn, (14, 1)), tg); N = N * np.sign((N @ Dk))[:, None]; WW = lambda q_: np.repeat(W_, len(q_), 0)
            vv, ff, _ = Y.supur(L, N, np.cross(tg, N), np.array([np.c_[np.cos(TH), np.sin(TH)] * .0030 * o] * 14), False); T.ekle("bag", vv, ff, KRM, WW(vv)); c = a + ek * ((t0 + .62 * (t1 - t0)) * L_) + Dk * (rk(.62) + .0020 * o); th = np.linspace(0, 2 * np.pi, 26, endpoint=False)
            for sg in (-1, 1): L = c + yn * (sg * .0130 * (1 - np.cos(th)) * o)[:, None] + ek * ((.0052 * np.sin(th) + .004 * (1 - np.cos(th)) / 2) * o)[:, None]; tg = nrm(np.roll(L, -1, 0) - np.roll(L, 1, 0)); N = np.tile(Dk, (26, 1)); N = nrm(N - tg * (N * tg).sum(1, keepdims=True)); vv, ff, _ = Y.supur(L, N, np.cross(tg, N), np.array([np.c_[np.cos(TH), np.sin(TH)] * .0026 * o] * 26), True); T.ekle("bag", vv, ff, KRM, WW(vv))
            b = Y.kutu(c + Dk * .0012 * o, yn, ek, Dk, .0050 * o, .0056 * o, .0042 * o, .0032); T.ekle("bag", b[0], b[1], KRM * .9, WW(b[0]))
    G.hedef.update(kabuk=12000, bag=5000)


def kusak(G, v, f, W):
    o, T = G.o, G.T; YS = [K.Yuzey(v, f), K.Yuzey(G.pant[0], G.pant[3].f)]; cz = G.j["Hips"][2]; na = 320; a = np.linspace(0, 2 * np.pi, na, endpoint=False); D = np.stack([np.sin(a), 0 * a, np.cos(a)], 1); r = np.zeros(na); hi = T.P.ad.index; WB = np.zeros((1, T.W.shape[1])); WB[0, hi("Hips")] = .6; WB[0, hi("Spine")] = .4
    for y in (-.03, 0, .03):
        for q in YS: t = q.isin(np.c_[0 * a, np.full(na, G.belY + y * o), np.full(na, cz)] + D * .5, -D, .5)[0]; z = np.where(np.isfinite(t), .5 - t, 0); r = np.maximum(r, np.where(z < .26 * o, z, 0))
    r = gf(np.maximum(gf(r, 5, mode="wrap"), r), 2, mode="wrap"); aa = np.r_[np.arange(na), 0]; s = np.linspace(-.5, .5, 25); P = R(0, 0, cz) + UP * (G.belY + s * .084 * o)[None, :, None] + D[aa][:, None] * (r[aa][:, None] + (.0075 + .0058 * np.abs(np.sin(np.pi * (s * 3 + 1.5 + .22 * np.sin(a[aa] + .6)[:, None]))) ** .6 + .0005 * np.sin(s * 24 + 2 * np.sin(a[aa] * 3)[:, None])) * o)[..., None]; vv, ff = Y.levha(P, .0050 * o); T.ekle("obi", vv, ff, (lambda u_, w_2: np.where((np.minimum(np.abs(np.sin(u_ + w_2)), np.abs(np.sin(u_ - w_2))) < .30)[:, None], YOS_G, YOS))(np.arctan2(vv[:, 0], vv[:, 2] - cz) * 26, (vv[:, 1] - G.belY) / o * 190), np.repeat(WB, len(vv), 0)); i = int(na * 38 / 360); dn = D[i]; X_ = np.cross(UP, dn); c = R(0, G.belY - .010 * o, cz) + dn * (r[i] + .014 * o); b = Y.kutu(c, X_, UP, dn, .017 * o, .020 * o, .010 * o, .008); T.ekle("dugum", b[0], b[1], YOS, np.repeat(WB, len(b[0]), 0))
    for sx, boy in ((-.014, .400), (.040, .330)):
        nv = 84; q = np.linspace(0, 1, nv); yy = c[1] - .012 * o - q * boy * o; O = np.c_[0 * q, yy, np.full(nv, cz)]; rr = np.max([np.where(np.isfinite(t_ := Y_.isin(O + dn * .5 + X_ * ((sx * (1 + q) + k_ * (.017 + .012 * q)) * o)[:, None], np.tile(-dn, (nv, 1)), .5)[0]), .5 - t_, 0) for Y_ in YS for k_ in (-1, -.5, 0, .5, 1)], 0); rr = gf(np.maximum.accumulate(np.maximum(rr + .013 * o, r[i] + .014 * o)), 7, mode="nearest"); w_ = np.linspace(-1, 1, 17); Q = (O + dn * rr[:, None] + X_ * sx * o * (1 + q)[:, None])[None] + (w_[:, None] * (.017 + .012 * q)[None] * o)[..., None] * X_ + (.0016 * np.cos(w_ * 7)[:, None] * ss(0, .2, q)[None] * o)[..., None] * dn; vv, ff = Y.levha(Q, .0036 * o); T.ekle("kusakbez", vv, ff, (lambda u_, w_2: np.where((np.minimum(np.abs(np.sin(u_ + w_2)), np.abs(np.sin(u_ - w_2))) < .30)[:, None], YOS_G, YOS))((vv @ X_) / o * 190, vv[:, 1] / o * 190), Y.agirlik_kop(T, vv, v, W)); [T.ekle("puskul", *(lambda b: (b[0], b[1], YOS_A if k_ % 2 else YOS, Y.agirlik_kop(T, b[0], v, W)))(Y.kutu(Q[k_, -1] - UP * (.013 + .004 * (k_ % 3)) * o, X_, UP, dn, .0011 * o, (.015 + .004 * (k_ % 3)) * o, .0016 * o, .0006))) for k_ in range(0, 17, 1)]
    G.hedef.update(obi=16000, dugum=200, kusakbez=11000, puskul=1600)


def boyun(G, v, W):
    """boyna oturan koyu bant, önünde işaretsiz metal plaka"""
    o, T, j = G.o, G.T, G.j; nz, ny = j["Neck"][2], G.boyun; na = 121; a = np.linspace(0, 2 * np.pi, na); D = np.stack([np.sin(a), 0 * a, np.cos(a)], 1); y = ny + np.linspace(.004, .050, 6) * o; WW = lambda q: Y.agirlik_kop(T, q, T.v, T.W); rr = []
    for yy in y: t = T.Y.isin(np.c_[0 * a, np.full(na, yy), np.full(na, nz)], D, .3)[0]; ok = np.isfinite(t) & (t < .085 * o); t = np.interp(np.arange(na), np.where(ok)[0], t[ok]) if ok.any() else np.full(na, .055 * o); rr.append(gf(t[:-1], 5, mode="wrap")[np.r_[np.arange(na - 1), 0]])
    r = np.max(rr, 0)[:, None] + np.linspace(.0075, .0050, 6)[None] * o; P = R(0, 0, nz) + D[:, None] * r[..., None]; P[..., 1] = y[None] + .004 * o * np.cos(a)[:, None] * -1; vv, ff = Y.levha(P, .0055 * o); T.ekle("bant", vv, ff, KOY, WW(vv))
    ia = np.linspace(-.62, .62, 25); Dp = np.stack([np.sin(ia), 0 * ia, np.cos(ia)], 1); rp = np.interp(ia % (2 * np.pi), a, r.max(1)) + .0062 * o; P = R(0, 0, nz) + Dp[:, None] * np.repeat(gf(rp, 3, mode="nearest")[:, None], 5, 1)[..., None]; P[..., 1] = ny + np.linspace(.015, .043, 5)[None] * o - .004 * o; vv, ff = Y.levha(P, .0036 * o); T.ekle("levha", vv, ff, MET, WW(vv))
    for ii in (1, 23):
        for q_ in (1, 3): b = Y.kutu(P[ii, q_] + Dp[ii] * .0030 * o, np.cross(UP, Dp[ii]), UP, Dp[ii], .0022 * o, .0022 * o, .0016 * o, .0016); T.ekle("civi", b[0], b[1], MET * .6, WW(b[0]))
    G.hedef.update(bant=1400, levha=600, civi=200)


def on_ucgen(G, v, f, W):
    """etek açıklığında alttan görünen, krem kenarlı sivri ön parça"""
    o, T = G.o, G.T; pv, pf = G.pant[0], G.pant[3].f; YS = [K.Yuzey(pv, pf), T.Y]; nu, nq = 25, 40; q = np.linspace(0, 1, nq); u = np.linspace(-1, 1, nu); y = G.belY - (.095 + .225 * q) * o; xc = (-.018 - .022 * q) * o; w = (.074 * (1 - q) ** .85 + .0015) * o; X = xc[None] + u[:, None] * w[None]; O = np.stack([X, np.tile(y, (nu, 1)), np.full((nu, nq), .5)], -1).reshape(-1, 3); z = np.min([np.where(np.isfinite(t := Y_.isin(O, np.tile([0, 0, -1.0], (len(O), 1)), .8)[0]), t, 9) for Y_ in YS], 0).reshape(nu, nq); z = .5 - np.where(z < .8, z, np.nan); m = np.nanmax(z, 0); m = np.maximum.accumulate(np.where(np.isfinite(m), m, 0)); z = gf(np.maximum(np.where(np.isfinite(z), z, 0), m[None] - .012 * o), 3, axis=0, mode="nearest"); z = gf(z, 6, axis=1, mode="nearest") + (.0030 + .0050 * ss(.05, .35, q)[None]) * o
    P = np.stack([X, np.tile(y, (nu, 1)), z], -1); vv, ff = Y.levha(P, .0036 * o); WW = lambda p: Y.agirlik_kop(T, p, v, W); T.ekle("onparca", vv, ff, G.boya(vv, ff, KIL * .93, .6, .01), WW(vv)); L = np.r_[P[0, 8:], P[-1, 8:][::-1][1:]] + [0, 0, .0020 * o]; L = gf(L, .8, axis=0, mode="nearest"); ip(G, L, np.tile([0, 0, 1.0], (len(L), 1)), .0058, .0026, KRM, (v, W)); G.hedef["onparca"] = 1600


def sandalet(G):
    """açık sandalet: çıplak ayak, bilekte bez sargının devamı, üstten geçen iki geniş deri kayış"""
    o, T, j = G.o, G.T, G.j; fz = j["LeftFoot"][2]; y, z = T.v[:, 1], T.v[:, 2]; govde = T.kolW < .05
    def kes(s_, ad, pay, c, kal=None):
        v, f, W, n = K.kes(T.v, T.f, np.where(govde, s_, -1), T.W, T.n); v = v + nrm(n) * (pay * o)
        if kal: v = K.kenar_duz(K.duzle(v, f, 3), f, sig=.007); v, f, src, ast = K.cift_yuz(v, f, kal * o, 1.2); W = W[src]
        T.ekle(ad, v, f, c, W)
    kes(np.minimum(G.ay + .07 * o - y, y + 1), "ayakten", .0040, TEN); kes(np.minimum(np.minimum(G.ay + .080 * o - y, fz + .030 * o - z + .55 * (y - .055 * o)), y - .012 * o), "ayaksargi", .0080, SARG)
    for z0, h in ((.058, .0165), (.104, .0135)): kes(np.minimum(np.minimum(h * o - np.abs(z - fz - z0 * o + .25 * (y - .05 * o)), y - .004 * o), G.ay + .012 * o - y), "kayis", .0090, DERI_ * .62, .0040)
    G.hedef.update(ayakten=2600, ayaksargi=1600, kayis=1600)


def ayrinti(G, v, f):
    """dizlerde dikişli yama, baldırda çapraz ip, sağ arkada belde deri parşömen kılıfı"""
    o, T, j = G.o, G.T, G.j; pv, pf, pW = G.pant[0], G.pant[3].f, G.pant[2]; e = (G.kv, G.kW, G.Yt); G.kv, G.kW = pv, pW; ds = K.duzle(pv, pf, 25); ku = lambda a, b: (lambda u, w: np.hypot(np.maximum(np.abs(u) - a + .15, 0), np.maximum(np.abs(w) - b + .15, 0)) - .15)
    kes_ = lambda a, b: (lambda u, w: np.maximum(np.abs(ku(a, b)(u, w)) - .030, np.where(np.abs(((u + w) * 4.2) % 1 - .5) < .30, -1, 1)))
    for sx, dy, b in ((-1, .045, .050), (1, .010, .043)):
        m = (pv[:, 0] * sx > .02) & (np.abs(pv[:, 1] - G.diz - dy * o) < .02 * o); r = pv[m]; p = r[np.argmax(r[:, 2])]; G.desen(p, b * o, ku(.80, .95), PAN_A, ad="yama", yuzey=(ds, pf), pay=.0055, kal=.0024, bol=2); G.desen(p, b * o, kes_(.66, .81), KRM * .72, ad="dikis", yuzey=(ds, pf), pay=.0076, kal=.0008, bol=3)
    G.kv, G.kW, G.Yt = e
    for sd, sx in (("Left", 1), ("Right", -1)):
        P0 = [q for q in T.parca if q["ad"] not in ("pant", "yan", "yelek", "kusakbez", "puskul", "kabuk")]; m = (T.v[:, 0] * sx > .01) & (T.v[:, 1] < G.diz); S_ = [(q["v"], q["f"][((q["v"][:, 0] * sx > .01) & (q["v"][:, 1] < G.diz + .02 * o))[q["f"]].all(1)]) for q in P0 if q["ad"] not in ("yama", "dikis", "ipbag", "biye")]; S_ = [(a_, b_) for a_, b_ in S_ if len(b_)] + [(T.v, T.f[m[T.f].all(1)])]; nk = np.cumsum([0] + [len(a_) for a_, _ in S_]); Yb = K.Yuzey(np.concatenate([a_ for a_, _ in S_]), np.concatenate([b_ + n_ for (_, b_), n_ in zip(S_, nk)])); y0, y1 = G.ay + .035 * o, G.ay + .50 * (G.diz - G.ay); ys = np.linspace(y0, y1, 60); C = np.array([(lambda r: (r.max(0) + r.min(0)) / 2)(T.v[m & (np.abs(T.v[:, 1] - y) < .015 * o)]) for y in ys]); C[:, 1] = ys; C = gf(C, 3, axis=0, mode="nearest")
        for yon in (1, -1):
            q = yon * np.linspace(0, 2.5 * np.pi, 60); D = np.stack([np.sin(q), 0 * q, np.cos(q)], 1); z = .14 - Yb.isin(C + D * .14, -D, .14)[0]; ok = np.isfinite(z); z = np.interp(np.arange(60), np.where(ok)[0], z[ok]); ip(G, C + D * (gf(z, 1.0, mode="nearest") + .0085 * o)[:, None], D, .0032, .0022, KRM, (T.v, T.W), "ipbag")
    Yc = K.Yuzey(v, f); cz = j["Hips"][2]; q0 = np.radians(-82); dn = R(np.sin(q0), 0, np.cos(q0)); X_ = np.cross(UP, dn); z = Yc.isin((R(0, G.belY - .058 * o, cz) + dn * .5)[None], -dn[None], .5)[0][0]; m = R(0, G.belY - .058 * o, cz) + dn * (.5 - z + .031 * o); ax = nrm((X_ + UP * .34)[None])[0]; b2 = np.cross(ax, dn); s = np.linspace(-1, 1, 12); WH = np.zeros((1, T.W.shape[1])); WH[0, T.P.ad.index("Hips")] = 1; th = np.linspace(0, 2 * np.pi, 16, endpoint=False)
    def boru(u0, u1, rr, c, ad="kilif"): u = np.linspace(u0, u1, 6); L = m + ax * (u * o)[:, None]; vv, ff, _ = Y.supur(L, np.tile(dn, (6, 1)), np.tile(b2, (6, 1)), np.array([np.c_[np.cos(th), np.sin(th)] * rr * o] * 6), False); T.ekle(ad, vv, ff, c, np.repeat(WH, len(vv), 0))
    boru(-.072, .072, .0225, DERI_); boru(-.079, -.068, .0250, DERI_ * .75); boru(.068, .079, .0250, DERI_ * .75); boru(-.040, -.031, .0242, KRM); boru(.031, .040, .0242, KRM); G.hedef.update(yama=900, dikis=2200, ipbag=2400, kilif=900)


def ss_kodama(G):
    dar.tak(G, pay=(.0070, .0160, .0215, .0180, .0088)); G.alt(KOY, PAN, kol=0, sargi=SARG, pa=.58, bol=.030, yaka=.004); kollar(G); v, f, W = yelek(G); kabuk(G, v, W); kusak(G, v, f, W); on_ucgen(G, v, f, W); boyun(G, v, W); ayrinti(G, v, f); sandalet(G)


if __name__ == "__main__":
    g = sys.argv[1]; os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); G = Kn("ss_kodama", g); ss_kodama(G); G.yaz("ss_kodama", "ozgun"); print("BITTI", g)
