"""set_nanao: Takigasumi (kadın) — 2026-12-29, sıfırdan, kendi tasarımımız (karakter kıyafeti / işaret yok)
  hafif Şelale kunoichisi: su yeşili çapraz kapanan kısa üst, belden üç kat dökülen dilli şelale eteği (koyu yeşilden köpüğe döner),
  ağaç kabuğu renginde örgülü kuşak + yanda ahşap damlalar, dirsekten başlayan ayrı geniş kollar, koyu dar şort
python y_set_nanao.py f"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kanon_k import *
import dar
from scipy.ndimage import gaussian_filter1d, gaussian_filter

H = K.hexc
SU, SU_A, SU_G = H("9CC4AE"), H("BCDCC6"), H("6A9682"); DER, ORT, KOP = H("1F4F4C"), H("4E9686"), H("DCEBDD"); KAB, KAB_G, KAB_A = H("6B4B35"), H("452E22"), H("8E6A4B"); KOY = H("1E3533"); AHS = H("B98B57")


def ust(G):
    o, T, j = G.o, G.T, G.j; nz, ny = j["Neck"][2], G.boyun; alt = G.belY - .050 * o; B = T.govde_boru(alt - .05, G.belY + .16 * o, lambda y, A: .009 * o, sark=.06); v, f = K.sdf_ag(lambda p: Y.smin(T.Y.isaretli(p, 8)[0] - .0125 * o, T.boru_uzak(p, B), .012), [-.50, alt - .05, -.30], [.50, 1.46 * o, .34], h=.0080, yum=1.4, duz=5); v, f = K.kes(v, f, v[:, 1] - alt)
    v, f = K.kes(v, f, ny - .002 * o - .30 * (v[:, 2] - nz) - v[:, 1]); on = ss(nz + .01, nz + .05, v[:, 2]); v, f = K.kes(v, f, (ny - .085 * o + 1.45 * np.abs(v[:, 0]) - v[:, 1]) * on + .05 * (1 - on))      # önde V yaka
    _, fi, w = T.Y.isaretli(v, 8); kw = T.Y.al(T.kolW, fi, w); t = np.where(v[:, 0] > 0, T.kol_t(v, "Left")[0], T.kol_t(v, "Right")[0]); v, f = K.kes(v, f, np.where(kw > .35, (.34 - t) * .25, .05)); v, f = K.en_buyuk(v, f); v = K.kenar_duz(v, f, sig=.008); n = K.normaller(v, f)
    k = np.sin((v[:, 1] - G.belY) / o * 48 + 30 * v[:, 0] / o) * ss(.15, .02, (v[:, 1] - G.belY) / o); v = v + n * (k * .0022 * o)[:, None]; W = K.agirlik(v, f, T.Y, T.W, 24); h = np.clip((v[:, 1] - alt) / (.36 * o), 0, 1); dok = .5 + .5 * np.sin(v[:, 0] * 260) * np.sin(v[:, 1] * 260); c = SU_G + (SU_A - SU_G) * np.clip(.25 + .75 * h + .18 * k, 0, 1)[:, None]; c = c * (1 - .07 * dok)[:, None]
    V2, F2, src, ast = K.cift_yuz(v, f, .0040 * o, 1.3); G.T.ekle("ust", V2, F2, np.where((ast > .6)[:, None], SU_G, c[src]), W[src]); G.hedef["ust"] = 8000; G.carp.append((v, f)); G.yuzey(v, f, W); G._kum = (v, f); Yt = K.Yuzey(v, f)
    def hat(q): t = Yt.isin(np.c_[q, np.full(len(q), .5)], np.tile([0, 0, -1.0], (len(q), 1)), .7)[0]; P = np.c_[q, .5 - t][np.isfinite(t)]; return P[P[:, 2] > nz + .01]
    y = np.linspace(0, 1, 40)
    for a, b, en in (((-.062, -.010), (.012, -.105), .0150), ((.062, -.010), (-.085, -.232), .0165)): q = np.c_[a[0] + (b[0] - a[0]) * y, a[1] + (b[1] - a[1]) * y] * o + [0, ny]; L = hat(q); G.giy("yaka", *Y.serit(Yt, L, en * o, .0050, False, yum=2)[:2], DER)
    G.hedef["yaka"] = 500; return v, f, W


def selale(G):
    """üç kat dil dil dökülen etek; boylar sol kalçada uzun, sağda kısa"""
    o, T, j = G.o, G.T, G.j; cz = j["Hips"][2]; Yp = K.Yuzey(G.pant[0], G.pant[3].f); ust_ = G.belY - .012 * o; nA, nY = 180, 40; A = np.linspace(0, 2 * np.pi, nA, endpoint=False); ys = np.linspace(ust_ + .01, ust_ - .52 * o, nY); D = np.stack([np.sin(A), 0 * A, np.cos(A)], 1); r = np.zeros((nA, nY))
    for k, y in enumerate(ys): t = Yp.isin(np.c_[0 * A, np.full(nA, y), np.full(nA, cz)] + D * .5, -D, .5)[0]; r[:, k] = np.where(np.isfinite(t), .5 - t, 0)
    r = np.maximum.accumulate(r, 1); r = np.maximum(r, gaussian_filter1d(r, 6, axis=0, mode="wrap")); r = gaussian_filter(r, (4, 1.5), mode=("wrap", "nearest")); rs = np.random.default_rng(4)
    def cap(a, y): i = np.mod(a, 2 * np.pi) / (2 * np.pi) * nA; k = np.clip((ys[0] - y) / (ys[0] - ys[-1]) * (nY - 1), 0, nY - 1.001); i0 = i.astype(int) % nA; i1 = (i0 + 1) % nA; k0 = k.astype(int); fi, fk = i - np.floor(i), k - k0; return (r[i0, k0] * (1 - fi) + r[i1, k0] * fi) * (1 - fk) + (r[i0, k0 + 1] * (1 - fi) + r[i1, k0 + 1] * fi) * fk
    for kat, (N, b, pay, ka) in enumerate(((20, .340, .010, 0), (19, .235, .019, .5), (17, .135, .028, .2))):
        for i in range(N):
            a0 = 2 * np.pi * (i + ka) / N; uz = b * (1 + .42 * np.cos(a0 - np.radians(75))) * rs.uniform(.90, 1.10); na, nr = 9, 26; x, s = np.linspace(-1, 1, na)[:, None], np.linspace(0, 1, nr)[None]; en = np.pi / N * 1.32 * np.where(s < .72, 1, np.sqrt(np.clip(1 - ((s - .72) / .30) ** 2, .02, 1))); a = a0 + x * en + .05 * np.sin(s * 3 + i) * s; y = ust_ - uz * o * (s - .035 * x ** 2 * s); R_ = cap(a, y) + (pay + (i % 2) * .0035 + .034 * s ** 1.4 + .006 * (1 - x ** 2) * s) * o; P = np.stack([np.sin(a) * R_, y + 0 * a, cz + np.cos(a) * R_], -1)
            m = na * nr; vv, ff = Y.levha(P, .0032 * o); Dn = np.stack([np.sin(a), 0 * a, np.cos(a)], -1).reshape(-1, 3); dis = ((vv[:m] - vv[m:2 * m]) * Dn).sum() > 0; g = np.clip(s + .10 * np.sin(x * 9 + i) * s, 0, 1) + 0 * x; C = np.where((g < .55)[..., None], DER + (ORT - DER) * (g / .55)[..., None], ORT + (KOP - ORT) * ((g - .55) / .45)[..., None] ** 1.2); C = C * (1 - .10 * (np.sin(x * 14 + 3 * np.sin(s * 5 + i)) > .75))[..., None]; C = C.reshape(-1, 3); I = C * .62
            w = K.agirlik(P.reshape(-1, 3), K.izgara_yuz(na, nr), T.Y, T.W, 20); w[:, G.kolI] = 0; w = w / np.maximum(w.sum(1, keepdims=True), 1e-9); Lk = np.arange(m).reshape(na, nr); Lk = np.concatenate([Lk[:, 0], Lk[-1, 1:], Lk[-2::-1, -1], Lk[0, -2:0:-1]]); q = len(vv) - 2 * m; ix = np.resize(Lk, q); G.T.ekle("palto", vv, ff, np.r_[C if dis else I, I if dis else C, C[ix]], np.r_[w, w, w[ix]])
    G.hedef["palto"] = 26000


def kusak(G, v, f, W):
    o = G.o; G.yuzey(v, f, W); G.halka("obi", G.belY + .002 * o, .058, .0070 * o, KAB); th = np.linspace(0, 2 * np.pi, 8, endpoint=False)
    for dy, fz in ((.024, 0), (.002, 1.6), (-.020, 3.1)): P, N = G.halka("obi", G.belY + dy * o, .004, .0074 * o, KAB_G); na = len(P); pr = np.array([np.c_[np.cos(th), np.sin(th)] * (.0060 * o * (1 + .22 * np.cos(2 * th + x + fz)))[:, None] for x in np.arange(na) * 2 * np.pi * max(1, na // 6) / na]); vv, ff, _ = Y.supur(P + N * .0085 * o, N, np.tile(UP, (na, 1)), pr, True); G.giy("orgu", vv, ff, KAB_A if fz else KAB)
    G.hedef.update(obi=600, orgu=5200); Yt = K.Yuzey(v, f); cz = G.j["Hips"][2]
    for k, (dg, L_) in enumerate(((44, .085), (50, .125), (56, .070))):                                     # kuşağın yanında ipe dizili ahşap damlalar
        a = np.radians(dg); d = R(np.sin(a), 0, np.cos(a)); y0 = G.belY - .022 * o; t = Yt.isin((R(0, y0, cz) + d * .5)[None], -d[None], .5)[0][0]; rr = (.5 - t if np.isfinite(t) else .13 * o) + .020 * o; w0 = Y.agirlik_kop(G.T, (R(0, y0, cz) + d * rr)[None], v, W)[0]; s = np.linspace(0, 1, 10); M = R(0, y0, cz) + d * (rr + .040 * o * s)[:, None] - UP * (L_ * o * s)[:, None]; X_ = np.cross(UP, d); vv, ff, _ = Y.supur(M, np.tile(d, (10, 1)), np.tile(X_, (10, 1)), np.array([np.c_[np.cos(th[::-1]), np.sin(th[::-1])] * .0022 * o] * 10), False); G.T.ekle("damla", vv, ff, KAB_G, np.repeat(w0[None], len(vv), 0))
        s = np.linspace(0, 1, 12); rd = .0125 * o * np.sqrt(np.clip(np.sin(np.pi * s ** .62), .004, 1)) * (.35 + .65 * s); M = M[-1] - UP * (.040 * o * s)[:, None]; vv, ff, _ = Y.supur(M, np.tile(d, (12, 1)), np.tile(X_, (12, 1)), np.array([np.c_[np.cos(th[::-1]), np.sin(th[::-1])] * q for q in rd]), False); G.T.ekle("damla", vv, ff, AHS, np.repeat(w0[None], len(vv), 0))
    G.hedef["damla"] = 900


def kollar(G):
    """dirsek üstünden başlayan ayrı kol: bileğe doğru açılır, ağzı köpük rengi"""
    o, T, j = G.o, G.T, G.j; th = np.linspace(0, 2 * np.pi, 41)
    for sd, y_ in Y.YON.items():
        a, b, c = j[sd + "UpperArm"], j[sd + "LowerArm"], j[sd + "Hand"]; u = np.linspace(0, 1, 30); L1, L2 = np.linalg.norm(b - a), np.linalg.norm(c - b); s = np.linspace(-.30 * L1, .97 * L2, 30); e1, e2 = nrm((b - a)[None])[0], nrm((c - b)[None])[0]; M = np.where((s < 0)[:, None], b + e1 * s[:, None], b + e2 * s[:, None]); M = gaussian_filter1d(M, 1.5, axis=0, mode="nearest"); tg = nrm(np.gradient(M, axis=0)); d = nrm(np.cross(tg, np.tile([0, 0, 1.0], (30, 1)))); X_ = np.cross(tg, d); V = T.v[(T.kolW > .5) & (T.v[:, 0] * y_ > 0)]; rr = []
        for k in range(30): q = V - M[k]; h = q @ tg[k]; l_ = np.linalg.norm(q - h[:, None] * tg[k], axis=1); l_ = l_[(np.abs(h) < .02) & (l_ < .075)]; rr.append(np.percentile(l_, 92) if len(l_) > 4 else np.nan)
        rr = np.array(rr); m = np.isfinite(rr); rr = gaussian_filter1d(np.interp(u, u[m], rr[m]), 2, mode="nearest") + (.0085 + .036 * ss(.35, 1, u) ** 1.4) * o; P = M[None] + (np.cos(th)[:, None, None] * d[None] + np.sin(th)[:, None, None] * X_[None]) * (rr[None] * (1 + .05 * np.sin(th * 7)[:, None] * u[None]))[..., None]; Dn = (np.cos(th)[:, None, None] * d[None] + np.sin(th)[:, None, None] * X_[None]).reshape(-1, 3)
        vv, ff = Y.levha(P, .0036 * o); m = len(th) * 30; dis = ((vv[:m] - vv[m:2 * m]) * Dn).sum() > 0; g = u[None] + .04 * np.sin(th * 7)[:, None]; C = np.where((g < .72)[..., None], SU + (SU_A - SU) * np.clip(g / .72, 0, 1)[..., None], SU_A + (KOP - SU_A) * np.clip((g - .72) / .2, 0, 1)[..., None]); C[:, :2] = DER; C[:, -2:] = ORT; C = C.reshape(-1, 3); G.T.ekle("kolluk", vv, ff, np.r_[C if dis else C * .6, C * .6 if dis else C, np.tile(ORT, (len(vv) - 2 * m, 1))], Y.agirlik_kop(T, vv, T.v, T.W))
    G.hedef["kolluk"] = 5000


def set_nanao(G):
    dar.tak(G, pay=(.0070, .0110, .0110, .0095, .0080)); G.alt(KOY, KOY, kol=1.05, sargi=KAB_A, pa=.62, bol=.006, yaka=.024); kollar(G); v, f, W = ust(G); selale(G); kusak(G, v, f, W)


if __name__ == "__main__":
    g = sys.argv[1]; os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); G = Kn("set_nanao", g); set_nanao(G); G.yaz("set_nanao", "ozgun"); print("BITTI set_nanao", g)
