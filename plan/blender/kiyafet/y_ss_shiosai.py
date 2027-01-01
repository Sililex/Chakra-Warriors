"""ss_shiosai: Shiosai (erkek + kadın) — 2026-12-29, sıfırdan. Kaynak: refs/kiyafet/ai/liman.png (kullanıcının ürettirdiği özgün tasarım)
  - omuzları örten koyu mavi kısa yağmur pelerini: turkuaz kenar, kiremit astar, sivri etek; dik geniş yaka, önünde işaretsiz levha
  - gri-mavi kolsuz uzun tunik: üç düğümlü bağ, örgü ip kuşak, sol önde dize inen sivri etek (kendi çizdiğimiz dalga deseni)
  - koyu uzun kollu içlik, ön kolda metal levha, sağ kalçada çanta, lacivert pantolon, koyu baldır sargısı
python y_ss_shiosai.py <m|f>"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kanon_k import *
import dar
from scipy.ndimage import gaussian_filter1d

H = K.hexc
MAV, MAV_G = H("233A5E"), H("13223A"); TUK = H("6FB3AC"); KIZ, KIZ_G = H("A23A32"), H("6E231F"); GRM, GRM_A, GRM_G = H("56708F"), H("6884A4"), H("384C64"); KOY = H("2B2832"); LACI = H("2B2D4A"); DAL = H("D3DAD8"); METAL2 = H("8E9BAF"); SARGI2 = H("4A454E")


def ton(h, orta, acik, golge):
    h = np.clip(h, -1, 1)[:, None]; return np.where(h > 0, orta + (acik - orta) * h, orta + (golge - orta) * -h)


def dalga(u, w):
    """dalga: üç kıvrık tepe + altlarında akan üç bant"""
    F = []
    for x, y, r in ((-.42, .30, .36), (.18, -.02, .30), (.62, -.36, .22)):
        d = np.hypot(u - x, w - y); a = np.arctan2(w - y, u - x); kal = .085 * np.clip((a + 1.2) / 2.4, .15, 1); F.append(np.where(a > -1.2, np.abs(d - r) - kal, 9)); d2 = np.hypot(u - x - .10 * r, w - y - .05); F.append(np.where(a > .2, np.abs(d2 - r * .50) - .045, 9))
    for k in range(3): F.append(np.maximum(np.abs(w + .30 + .27 * k + .42 * u + .10 * np.sin(4.5 * u + k)) - .060 + .025 * k, np.abs(u) - 1.05))
    return np.min(F, 0)


def sert(G, ad, b, c, w0): G.T.ekle(ad, b[0], b[1], c, np.repeat(w0[None], len(b[0]), 0))


def dis_yuz(g, gf, D):
    Yg = K.Yuzey(g, gf); return Yg if (Yg.n * D).sum() > 0 else K.Yuzey(g, gf[:, ::-1])


def levha2(G, ad, P, D, kal, dis, ic, W):
    """iki renkli levha: dış yüz ve astar ayrı renk. Döner: dış yüzün yüzeyi ve noktaları"""
    na, nr = P.shape[:2]; vv, ff = Y.levha(P, kal); m = na * nr; c = np.array(G.boya(vv, ff, dis, .5, .008)); s = ((vv[:m] - vv[m:2 * m]) * D).sum() > 0; c[m:2 * m if s else 0] = ic
    if s: c[m:2 * m] = ic
    else: c[:m] = ic
    W_ = np.array(W(vv, ff)); W_[:m] = W_[m:2 * m] = (W_[:m] + W_[m:2 * m]) / 2; i_ = np.arange(m).reshape(na, nr); L = np.concatenate([i_[:, 0], i_[-1, 1:], i_[-2::-1, -1], i_[0, -2:0:-1]]); W_[2 * m:] = W_[L]      # dış yüz, astar ve kenar birlikte oynar
    G.T.ekle(ad, vv, ff, c, W_); g = vv[:m] if s else vv[m:2 * m]; return dis_yuz(g, K.izgara_yuz(na, nr), D), g.reshape(na, nr, 3), vv, W_


def one(Yz, L):
    t = Yz.isin(np.c_[L, np.full(len(L), .5)], np.tile([0, 0, -1.0], (len(L), 1)), .7)[0]; Q = np.c_[L, .5 - t][np.isfinite(t)]; return Q[Q[:, 2] > 0.0]


def tunik(G):
    o, T, j = G.o, G.T, G.j; nz, ny = j["Neck"][2], G.boyun; alt = G.belY - .035 * o; B = T.govde_boru(alt - .05, G.belY + .16 * o, lambda y, A: .0115 * o, sark=.10); U = K.Yuzey(*G.carp[-1]) if G.carp else None
    v, f = K.sdf_ag(lambda p: Y.smin(T.Y.isaretli(p, 8)[0] - .0145 * o, T.boru_uzak(p, B), .012), [-.30, alt - .05, -.30], [.30, 1.46 * o, .34], h=.0085, yum=1.4, duz=5); v, f = K.kes(v, f, ny - .010 * o - .30 * (v[:, 2] - nz) - v[:, 1]); v, f = K.kes(v, f, v[:, 1] - alt)
    for sd, y_ in Y.YON.items():
        a, ax = G.omuz_ek(sd); e_ = nrm((j[sd + "LowerArm"] - a)[None])[0]; b_ = nrm((e_ - UP * 1.15)[None])[0]; m_ = R(-b_[1] * y_, b_[0] * y_, 0); P0 = a + R(-.014 * y_ * o, -.084 * o, 0); p_, q_ = (v - a) @ ax + .014 * o, (v - P0) @ m_; k = .030 * o; v, f = K.kes(v, f, np.where(v[:, 0] * y_ > .02, -.5 * (p_ + q_ - np.sqrt((p_ - q_) ** 2 + k * k)), .05))
    v, f = K.en_buyuk(v, f); v = K.kenar_duz(v, f, sig=.008); n = K.normaller(v, f); by = (v[:, 1] - G.belY) / o; k_ = np.sin(by * 60 + 22 * v[:, 0] / o) * ss(.14, .02, by); v = v + n * (k_ * .0024 * o)[:, None]; W = K.agirlik(v, f, T.Y, T.W, 26); V2, F2, src, ast = K.cift_yuz(v, f, .0042 * o, 1.3)
    T.ekle("tunik", V2, F2, np.where((ast > .6)[:, None], GRM_G, ton(k_ * .45, GRM, GRM_A, GRM_G)[src]), W[src]); G.hedef["tunik"] = 4600; G.carp.append((v, f)); G.yuzey(v, f, W); G._kum = (v, f); Yt = K.Yuzey(v, f)
    ys = np.linspace(ny - .05 * o, alt + .01 * o, 50); G.giy("dikis", *Y.serit(Yt, one(Yt, np.c_[np.full(50, -.014 * o), ys]), .0060 * o, .0028, False, yum=2)[:2], GRM_G)
    for y in (ny - .135 * o, ny - .200 * o, ny - .265 * o):                                  # düğümlü bağlar: kordon, ortada düğüm, iki ucu ilmek
        q = one(Yt, np.c_[np.linspace(-.050, .022, 24) * o, np.full(24, y)]); G.giy("bag", *Y.serit(Yt, q, .0070 * o, .0066, False, yum=1.5)[:2], KIZ)
        for i, r in ((12, .0085), (1, .0062), (-2, .0062)): c, fi, w, _ = Yt.yakin(q[i][None]); N = nrm(Yt.al(Yt.n, fi, w))[0]; X_ = nrm(np.cross(UP, N)[None])[0]; sert(G, "dugme", Y.kutu(c[0] + N * .0065 * o, X_, np.cross(N, X_), N, r * o, r * o, .0052 * o, r * .55 * o), KIZ * 1.1, Y.agirlik_kop(T, c, v, W)[0])
    G.hedef.update(dikis=260, bag=160, dugme=140); return v, f, W


def etek(G):
    o, T, j = G.o, G.T, G.j; cz = j["Hips"][2]; pv, pf = G.pant[0], G.pant[3].f; Yp = K.Yuzey(pv, pf); ust = G.belY - .012 * o; na, nr = 180, 46; dg = np.linspace(-10, 332, na); a = np.radians(dg); s = np.linspace(0, 1, nr); D = np.stack([np.sin(a), 0 * a, np.cos(a)], 1); O = np.c_[0 * a, 0 * a, np.full(na, cz)]
    boy = np.interp(dg, [-10, 8, 34, 62, 96, 134, 172, 222, 268, 306, 332], [.120, .330, .470, .350, .270, .430, .330, .440, .270, .235, .120]) * o; Yy = ust - boy[:, None] * s; r = np.zeros((na, nr))
    for k in range(nr): t = Yp.isin(O + D * .5 + UP * Yy[:, k:k + 1], -D, .5)[0]; r[:, k] = np.where(np.isfinite(t), .5 - t, 0)
    r = np.maximum.accumulate(r, 1); r = np.maximum(r, gaussian_filter1d(r, 6, axis=0, mode="nearest")); r = gaussian_filter1d(gaussian_filter1d(r, 5, axis=0, mode="nearest"), 2.5, axis=1, mode="nearest") + (.010 + .024 * s + .0045 * np.sin(a * 7)[:, None] * s ** 1.3) * o; P = O[:, None] + D[:, None] * r[:, :, None]; P[:, :, 1] = Yy
    def W(vv, ff): w = K.agirlik(vv, ff, T.Y, T.W, 50); w[:, G.kolI] = 0; return w / w.sum(1, keepdims=True)
    Yg, Q, vv, w = levha2(G, "palto", P, np.repeat(D, nr, 0), .0048 * o, GRM, KIZ, W); e = G.kv, G.kW, G.Yt; G.kv, G.kW = vv, w; G.giy("biye", *Y.serit(Yg, np.concatenate([Q[1, 2:-2], Q[2:-2, -2], Q[-2, -2:1:-1]]), .0050 * o, .0026, False, yum=.7)[:2], GRM_G); G.carp.append((Yg.v, Yg.f))
    i = int(np.argmin(np.abs(dg - 33))); G.desen(Q[i, int(nr * .66)], .105, dalga, DAL, ad="desen", yuzey=(Yg.v, Yg.f), pay=.0018, kal=.0011, bol=3); G.kv, G.kW, G.Yt = e; G.hedef.update(palto=4600, biye=700, desen=2200); return Q, dg, (vv, w), Yg


def kusak(G, v, f, W, E):
    o, T = G.o, G.T; Q, dg, EW, Yg = E; G.yuzey(v, f, W); G.halka("kemeralt", G.belY - .012 * o, .020, .0060 * o, GRM_G); P, N = G.halka("kemeralt", G.belY - .012 * o, .004, .0062 * o, GRM_G); na = len(P); P = P + N * .0105 * o
    th = np.linspace(0, 2 * np.pi, 10, endpoint=False); u = np.arange(4 * na) / 4; I = lambda A: np.stack([np.interp(u, np.arange(na + 1), np.r_[A[:, c], A[:1, c]]) for c in range(3)], 1); P2, N2 = I(P), nrm(I(N)); pr = np.array([np.c_[np.cos(th), np.sin(th)] * (.0078 * o * (1 + .16 * np.cos(2 * th + x * 1.4)))[:, None] for x in u * 2 * np.pi * round(na / 9) / na * 1.0])
    vv, ff, _ = Y.supur(P2, N2, np.tile(UP, (len(P2), 1)), pr, True); G.giy("ip", vv, ff, KIZ); G.hedef.update(ip=5200, kemeralt=300)                                             # burgulu ip
    p, X_, Z_ = G._yer(P, N, 30); w0 = Y.agirlik_kop(T, p[None], v, W)[0]; c = p + Z_ * .008 * o; q = np.linspace(0, 2 * np.pi, 22, endpoint=False)
    for sx, sy in ((1, .35), (-1, .35), (.55, -.55), (-.55, -.55)):                                                                    # dört ilmekli düğüm
        m = c + (X_ * sx * .0165 + UP * sy * .0165) * o; R_ = np.outer(np.cos(q), X_) + np.outer(np.sin(q), UP); sert(G, "dugum", Y.supur(m + R_ * .0100 * o, R_, np.tile(Z_, (22, 1)), [(np.cos(t) * .0042 * o, np.sin(t) * .0042 * o) for t in th[::-1]], True)[:2], KIZ * 1.06, w0)
    sert(G, "dugum", Y.kutu(c + Z_ * .003 * o, X_, UP, Z_, .0085 * o, .0085 * o, .0065 * o, .0055), KIZ * 1.12, w0); cz = G.j["Hips"][2]; an = np.arctan2(p[0], p[2] - cz); Yv = K.Yuzey(v, f)
    for da, L_ in ((-.07, .135), (.10, .155)):
        s = np.linspace(0, 1, 26); A = an + da * s ** .7; yy = c[1] - (.012 + L_ * s) * o; D = np.stack([np.sin(A), 0 * A, np.cos(A)], 1); O = np.c_[0 * A, yy, np.full(26, cz)]; r = np.zeros(26)
        for S in (Yg, Yv): t = S.isin(O + D * .5, -D, .5)[0]; r = np.maximum(r, np.where(np.isfinite(t), .5 - t, 0))
        r = gaussian_filter1d(np.maximum.accumulate(np.maximum(r, np.linalg.norm((p - R(0, 0, cz)) * [1, 0, 1]))), 2, mode="nearest") + .009 * o; M = O + D * r[:, None]; X2 = nrm(np.cross(np.tile(UP, (26, 1)), D)); kal = np.where(s < .76, .0050, .0050 + .0055 * np.clip((s - .76) / .08, 0, 1)) * o; kal = np.where((s > .74) & (s < .80), .0085 * o, kal)
        vv, ff, _ = Y.supur(M, D, X2, np.array([np.c_[np.cos(th[::-1]), np.sin(th[::-1])] * k for k in kal]), False); G.giy("uc", vv, ff, KIZ)
    G.hedef.update(dugum=300, uc=460); i = int(np.argmin(np.abs(dg - 296))); p = Q[i, 7]; Z_ = nrm(((p - R(0, 0, cz)) * [1, 0, 1])[None])[0]; X_ = np.cross(UP, Z_); w0 = Y.agirlik_kop(T, p[None], *EW)[0]; c = p + Z_ * .014 * o
    for b in ((c, .0350, .0400, .0150, .0060, 1.25), (c + UP * .018 * o + Z_ * .0035 * o, .0365, .0240, .0155, .0055, 1.5)): sert(G, "canta", Y.kutu(b[0], X_, UP, Z_, b[1] * o, b[2] * o, b[3] * o, b[4]), KOY * b[5], w0)
    sert(G, "canta", Y.kutu(c + UP * .003 * o + Z_ * .0195 * o, X_, UP, Z_, .0045 * o, .0045 * o, .0020 * o, .0015), METAL2, w0); G.hedef["canta"] = 200


def pelerin(G):
    """omuzlardan sarkan kısa pelerin: her yönde gövde + pazının dış çizgisini izler, eteği sivri uçlu"""
    o, T, j = G.o, G.T, G.j; nz, ny = j["Neck"][2], G.boyun; t = np.where(T.v[:, 0] > 0, T.kol_t(T.v, "Left")[0], T.kol_t(T.v, "Right")[0]); m = ((T.kolW < .5) | (t < 1.0)) & (T.v[:, 1] < ny + .03 * o); Yb = K.Yuzey(T.v, T.f[m[T.f].all(1)]); na, nr, ny_ = 168, 34, 70
    dg = np.linspace(9, 351, na); a = np.radians(dg); D = np.stack([np.sin(a), 0 * a, np.cos(a)], 1); boy = np.interp(dg, [9, 30, 62, 88, 118, 150, 180, 210, 242, 272, 298, 330, 351], [.120, .215, .330, .245, .345, .265, .375, .265, .345, .245, .330, .215, .120]) * o; ys = np.linspace(ny + .012 * o, ny - .40 * o, ny_); r = np.zeros((na, ny_)); C = np.c_[0 * a, 0 * a, np.full(na, nz - .012)]
    Yt = K.Yuzey(*G._kum)
    for k, y in enumerate(ys):
        for S_, ek in ((Yb, 0), (Yt, .004 * o)): q = S_.isin(C + D * .6 + UP * y, -D, .6)[0]; r[:, k] = np.maximum(r[:, k], np.where(np.isfinite(q), .6 - q + ek, 0))
    r = np.maximum.accumulate(r, 1); g = np.pad(r, ((12, 12), (0, 0)), mode="wrap"); g = np.maximum(g, gaussian_filter1d(g, 7, axis=0)); r = gaussian_filter1d(g, 5, axis=0)[12:-12]; r = np.minimum(gaussian_filter1d(r, 2.0, axis=1, mode="nearest"), .31 * o); u = np.linspace(0, 1, ny_); r = r + (.022 + .020 * u + .008 * np.sin(a * 9)[:, None] * u) * o
    P = np.zeros((na, nr, 3))
    for i in range(na):
        L = np.r_[0, np.cumsum(np.hypot(np.diff(r[i]), np.diff(ys)))]; e = np.interp(ny - boy[i], ys[::-1], L[::-1]); x = np.linspace(0, e, nr); rr, yy = np.interp(x, L, r[i]), np.interp(x, L, ys); P[i] = np.c_[np.sin(a[i]) * rr, yy + .012 * o * np.exp(-(x / (.16 * o)) ** 2), np.cos(a[i]) * rr + nz - .012]
    P[:, :, 0] = gaussian_filter1d(P[:, :, 0], 1.0, axis=1, mode="nearest"); Dn = np.repeat(D, nr, 0) + UP * .3
    def W(vv, ff): return K.agirlik(vv, ff, T.Y, T.W, 300)
    Yg, Q, vv, w = levha2(G, "pelerin", P, Dn, .0048 * o, MAV, KIZ, W); G.kv, G.kW = vv, w; G.giy("biye", *Y.serit(Yg, np.concatenate([Q[1, 1:-2], Q[2:-2, -2], Q[-2, -2:0:-1]]), .0085 * o, .0034, False, yum=.7)[:2], TUK); G.hedef["pelerin"] = 11000
    na, nr = 110, 14; a = np.radians(np.linspace(3, 357, na)); D = np.stack([np.sin(a), 0 * a, np.cos(a)], 1); on = .5 + .5 * np.cos(a); C = np.c_[0 * a, np.full(na, ny - .004 * o), np.full(na, nz)]; q = T.Y.isin(C, D, .3)[0]; r0 = gaussian_filter1d(np.minimum(np.where(np.isfinite(q), q, .06), .085 * o), 5, mode="wrap"); s = np.linspace(0, 1, nr)  # geniş dik yaka
    r = r0[:, None] + (.026 + .030 * s ** 1.5) * o; P = C[:, None] + D[:, None] * r[:, :, None]; P[:, :, 1] = ny + (-.022 - .026 * on[:, None] + s * (.098 - .012 * on[:, None])) * o; Yk, Qk, vv, w2 = levha2(G, "yaka", P, np.repeat(D, nr, 0), .0050 * o, MAV, KIZ, lambda x, y: Y.agirlik_kop(T, x, G.kv, G.kW))
    G.giy("biye", *Y.serit(Yk, np.concatenate([Qk[1, 1:-1], Qk[2:-2, -2], Qk[-2, -2:0:-1]]), .0070 * o, .0032, False, yum=.7)[:2], TUK); G.hedef["yaka"] = 2000; c = (Qk[0, 7] + Qk[-1, 7]) / 2; Z_ = nrm(R(0, -.25, 1)[None])[0]; Up = nrm((UP - Z_ * (UP @ Z_))[None])[0]; X_ = np.cross(Up, Z_); w0 = Y.agirlik_kop(T, c[None], G.kv, G.kW)[0]        # yakanın önünü tutan levha
    Rr = np.linalg.norm((c - R(0, 0, nz)) * [1, 0, 1]); A = np.linspace(-.44, .44, 15); S = np.stack([R(0, c[1], nz) + (np.sin(A)[:, None] * R(1, 0, 0) + np.cos(A)[:, None] * R(0, 0, 1)) * (Rr + .0230 * o + .10 * x) + UP * x for x in np.linspace(-.0200, .0200, 5) * o], 1); Ds = np.repeat(np.stack([np.sin(A), 0 * A, np.cos(A)], 1), 5, 0); Yl, Ql, _, _ = levha2(G, "levha", S, Ds, .0040 * o, METAL2, METAL2 * .7, lambda x, y: np.repeat(w0[None], len(x), 0))
    for i in (1, 13):
        for k in (1, 3): n = Ds[i * 5]; sert(G, "levha", Y.kutu(Ql[i, k] + n * .0010 * o, np.cross(UP, n), UP, n, .0022 * o, .0022 * o, .0014 * o, .0009), METAL2 * .6, w0)
    G.hedef["levha"] = 240


def on_kol(G):
    o, T, j = G.o, G.T, G.j; G.kolluk(KOY * 1.25, 1.30, 1.98, (), pay=.0085)
    for sd, y_ in Y.YON.items():
        b, c = j[sd + "LowerArm"], j[sd + "Hand"]; ek = nrm((c - b)[None])[0]; d = R(.85 * y_, .25, .35); d = nrm((d - ek * (d @ ek))[None])[0]; X_ = np.cross(ek, d); V = T.v[(T.kolW > .5) & (T.v[:, 0] * y_ > 0)]; h = (V - b) @ ek / np.linalg.norm(c - b); l_ = np.linalg.norm(V - b - ((V - b) @ ek)[:, None] * ek, axis=1); yon_ = (V - b) @ d; rr = [np.percentile(np.r_[l_[(np.abs(h - q) < .22) & (h < .95) & (l_ < .06) & (yon_ > .6 * l_)], .024 * o], 70) for q in (.35, .85)]; A = np.radians(np.linspace(-54, 54, 13)); U = np.linspace(.36, .90, 9)
        S = np.stack([b + (c - b) * u + (np.cos(A)[:, None] * d + np.sin(A)[:, None] * X_) * (np.interp(u, (.35, .85), rr) + .0105 * o) for u in U], 1); Ds = np.repeat(np.cos(A)[:, None] * d + np.sin(A)[:, None] * X_, 9, 0); w0 = Y.agirlik_kop(T, (b + (c - b) * .6)[None], T.v, T.W)[0]; Yl, Ql, _, _ = levha2(G, "zirh", S, Ds, .0045 * o, METAL2, METAL2 * .7, lambda x, y: np.repeat(w0[None], len(x), 0))
        for i in (2, 10):
            for k in (1, 7): n = Ds[i * 9]; sert(G, "zirh", Y.kutu(Ql[i, k] + n * .0010 * o, np.cross(ek, n), ek, n, .0026 * o, .0026 * o, .0015 * o, .0010), METAL2 * .6, w0)
    G.hedef["zirh"] = 320


def ss_shiosai(G):
    dar.tak(G, pay=(.0070, .0150, .0180, .0165, .0088)); G.alt(KOY, LACI, kol=1.95, sargi=SARGI2, pa=.60, bol=.024, yaka=.030); on_kol(G); v, f, W = tunik(G); E = etek(G); kusak(G, v, f, W, E); G.yuzey(v, f, W); pelerin(G)


if __name__ == "__main__":
    g = sys.argv[1]; os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); G = Kn("ss_shiosai", g); ss_shiosai(G); G.yaz("ss_shiosai", "ozgun"); print("BITTI", g)
