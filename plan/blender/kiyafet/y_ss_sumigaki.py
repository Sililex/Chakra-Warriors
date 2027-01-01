"""ss_sumigaki: Sumigaki (erkek + kadın) — 2026-12-29, sıfırdan. Kaynak: refs/kiyafet/ai/86b2a51d (kullanıcının ürettirdiği tasarım; girdap işaretleri ve uzayan kâğıt alınmadı)
  - sol ön kolda kat kat sarılı, kenarı yıpranmış yazılı parşömen + deri kayış; ucu parmak boyu
  - kolsuz krem yelek: dışa açılan sert omuzlar, dik yaka, dört koyu bağ; altında koyu içlik
  - petrol yeşili kuşak, sağda düğüm ve iki uç; önde deri askıda üç mürekkep şişesi; mürekkepli parmak uçları; sol dizde kızıl yama
python y_ss_sumigaki.py <m|f>"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kanon_k import *
import dar
from y_ss_yukemuri import kaplama, yumusak_w
from scipy.ndimage import gaussian_filter1d as gf

H = K.hexc
KRE, KRE_A, KRE_G = H("C9C0AE"), H("DFD8C8"), H("8A8272"); KAG, KAG_G = H("D6CBB0"), H("9C8C6C"); SIY, SIY_G = H("26242B"), H("151419"); PAN = H("322F39"); PET, PET_A, PET_G = H("23545A"), H("34707A"), H("123338"); DER, DER_G = H("6B3F28"), H("40241A"); KIZ = H("74302C"); MUR = H("17151A"); MAN = H("B08A5C"); CAM = H("D9D3C2"); PIR = H("A98A50"); TH = np.linspace(0, 2 * np.pi, 8, endpoint=False)


def boru(P, N, prof, kapali=False):
    tg = nrm(np.roll(P, -1, 0) - np.roll(P, 1, 0) if kapali else np.gradient(P, axis=0)); N = nrm(N - tg * (N * tg).sum(1, keepdims=True)); return Y.supur(P, N, np.cross(tg, N), np.asarray(prof), kapali)[:2]


def oval(a, b, n): return np.array([np.c_[np.cos(TH) * a, np.sin(TH) * b]] * n)


def yelek(G):
    o, T, j = G.o, G.T, G.j; nz, ny = j["Neck"][2], G.boyun; alt = G.belY + .062 * o; B = T.govde_boru(alt - .05, G.belY + .24 * o, lambda y, A: .0165 * o, sark=.05)
    def kol(p): return np.where(p[:, 0] > 0, T.kol_t(p, "Left")[0], T.kol_t(p, "Right")[0])
    def sdf(p): t = kol(p); d, fi, w = T.Y.isaretli(p, 8); kw = T.Y.al(T.kolW, fi, w); return Y.smin(d - (.0165 + .040 * ss(-.05, .30, t) * ss(.2, .6, kw)) * o, T.boru_uzak(p, B), .014)
    v, f = K.sdf_ag(sdf, [-.44, alt - .06, -.34], [.44, 1.46 * o, .38], h=.0085, yum=1.5, duz=5); v, f = K.kes(v, f, np.where(np.abs(v[:, 0]) < .20 * o, v[:, 1] - alt + .10 * (v[:, 0] + .02) * (v[:, 2] > nz), .05)); v, f = K.kes(v, f, ny + .004 * o - .30 * (v[:, 2] - nz) - v[:, 1]); _, fi, w = T.Y.isaretli(v, 8); kw = T.Y.al(T.kolW, fi, w); v, f = K.kes(v, f, np.where(kw > .10, (.26 - kol(v)) * .25, .05))
    for sd, y_ in Y.YON.items():                                                                                                 # koltuk altı oyuğu: omuz ucundan gövdeye düzgün iner
        a = j[sd + "UpperArm"]; dy = (a[1] + .010 * o - v[:, 1]) / (.125 * o); xs = np.abs(a[0]) + np.interp(dy, [0, .25, .6, 1.0, 1.3], [.075, .014, -.004, .010, .06]) * o; v, f = K.kes(v, f, np.where((v[:, 0] * y_ > 0) & (dy > 0) & (dy < 1.3), xs - np.abs(v[:, 0]), .05)); v, f = K.en_buyuk(v, f); v = K.kenar_duz(v, f, sig=.010)
    n = K.normaller(v, f); k = np.sin(v[:, 1] / o * 22 + 16 * np.abs(v[:, 0]) / o + 1.2 * np.sin(v[:, 2] * 20)); v = v + n * (k * .0017 * o)[:, None]; W = K.agirlik(v, f, T.Y, T.W, 24); az = ss(j["LeftUpperArm"][1] - .075 * o, j["LeftUpperArm"][1] - .005 * o, v[:, 1])[:, None]; W[:, G.kolI] *= az; W = W / W.sum(1, keepdims=True); s = np.clip(k * .4, -1, 1)[:, None]; dok = (.5 + .5 * np.sin(v[:, 0] * 420) * np.sin(v[:, 1] * 420))[:, None]; c = np.where(s > 0, KRE + (KRE_A - KRE) * s, KRE + (KRE_G - KRE) * -s) * (1 - .05 * dok); V2, F2, src, ast = K.cift_yuz(v, f, .0058 * o, 1.3)
    T.ekle("ceket", V2, F2, np.where((ast > .6)[:, None], KRE_G, c[src]), W[src]); G.hedef["ceket"] = 7000; G.carp.append((v, f)); G.yuzey(v, f, W); G._kum = (v, f); Yt = K.Yuzey(v, f)
    ys = np.linspace(ny - .025 * o, alt + .008 * o, 50); L = np.c_[np.full(50, -.012 * o), ys, np.full(50, .5)]; t = Yt.isin(L, np.tile([0, 0, -1.0], (50, 1)), .7)[0]; P = np.c_[L[:, :2], .5 - t][np.isfinite(t)]; G.giy("dikis", *Y.serit(Yt, P, .0050 * o, .0026, False, yum=2)[:2], SIY)
    for u in (.08, .34, .61, .88):                                                                                               # koyu bez bağlar
        y = P[int(u * (len(P) - 1)), 1]; L = np.c_[np.linspace(-.052, .030, 24) * o, np.full(24, y), np.full(24, .5)]; t = Yt.isin(L, np.tile([0, 0, -1.0], (24, 1)), .7)[0]; q = np.c_[L[:, :2], .5 - t]; vv, ff = boru(q + R(0, 0, .0034) * o, np.tile(R(0, 0, 1.0), (24, 1)), oval(.0030 * o, .0074 * o, 24)); T.ekle("bag", vv, ff, SIY, Y.agirlik_kop(T, vv, v, W))
        for x_, r in ((14, .0105), (1, .0085)): b = Y.kutu(q[x_] + R(0, 0, .0062) * o, X1, UP, R(0, 0, 1.0), .0052 * o, r * o, .0040 * o, .0028 * o); T.ekle("bag", b[0], b[1], SIY * 1.25, np.repeat(Y.agirlik_kop(T, q[x_][None], v, W), len(b[0]), 0))
    for L in K.donguler(f):                                                                                                      # kenar dikişi
        Q = v[L]; m_ = Q.mean(0)
        if len(L) > 40 and m_[1] < ny - .05 * o and Q[:, 1].max() < ny - .02 * o or abs(m_[0]) > .10 * o: G.giy("dikis", *Y.serit(Yt, Yt.yakin(Q + (UP * .012 * o if abs(m_[0]) < .10 * o else -np.sign(m_[0]) * X1 * .012 * o))[0], .0030 * o, .0014, True, yum=2.0)[:2], KRE_G)
    G.hedef.update(dikis=1400, bag=1800); return v, f, W


def yaka(G, v, W):
    o, T = G.o, G.T; nz, ny = G.j["Neck"][2], G.boyun; na, nr = 170, 9; dg = np.linspace(9, 346, na); a = np.radians(dg); D = np.stack([np.sin(a), 0 * a, np.cos(a)], 1); on = .5 + .5 * np.cos(a); q = T.Y.isin(np.c_[0 * a, np.full(na, ny), np.full(na, nz)], D, .3)[0]; r0 = gf(np.minimum(np.where(np.isfinite(q), q, .06), .085 * o), 12, mode="nearest"); s = np.linspace(0, 1, nr); r = r0[:, None] + (.018 + .009 * s + .003 * np.sin(s * np.pi)) * o; P = R(0, 0, nz) + D[:, None] * r[..., None]; P[..., 1] = ny + (-.034 - .024 * on[:, None] + s * (.082 - .004 * on[:, None])) * o
    Wf = lambda x: Y.agirlik_kop(T, x, v, W); kaplama(G, "yaka", P, np.repeat(D, nr, 0), .0068 * o, KRE, KRE_G, Wf); L = P[:, -2] + D * .0008 * o; vv, ff = boru(L, D, oval(.0010 * o, .0014 * o, na)); T.ekle("dikis2", vv, ff, KRE_G, Wf(vv)); G.hedef.update(yaka=1900, dikis2=900)


def kollar(G):
    """iki kol çıplak; solda ön kola kat kat sarılı yazılı parşömen"""
    o, T, j = G.o, G.T, G.j; t = np.where(T.v[:, 0] > 0, T.kol_t(T.v, "Left")[0], T.kol_t(T.v, "Right")[0]); v, f, W, n = K.kes(T.v, T.f, np.where(T.kolW > .10, np.minimum(1.99 - t, t + .25) * .2, -.05), T.W, T.n); T.ekle("ten", v + nrm(n) * .0004, f, TEN, W)
    for sd, y_ in Y.YON.items():                                                                                                 # mürekkepli parmak uçları
        el = j[sd + "Hand"]; ek = nrm((el - j[sd + "LowerArm"])[None])[0]; m = T.v[:, 0] * y_ > .03; u = np.where(m & (T.kolW > .5), (T.v - el) @ ek, -1); esik = np.percentile(u[u > .02], 74); v, f, W, n = K.kes(T.v, T.f, u - esik - .003 * np.sin(T.v[:, 2] * 900), T.W, T.n); T.ekle("murekkep", v + nrm(n) * .0011, f, MUR, W)
    G.hedef["murekkep"] = 3000; e, h = j["LeftLowerArm"], j["LeftHand"]; ek = nrm((h - e)[None])[0]; L2 = np.linalg.norm(h - e); d = nrm((R(.55, .1, .8) - ek * (R(.55, .1, .8) @ ek))[None])[0]; x = np.cross(ek, d); km = (T.kolW > .5) & (T.v[:, 0] > .03); Vk = T.v[km]; tk = (Vk - e) @ ek / L2; us = np.linspace(-.10, .97, 14); C = []
    for w_ in us: q_ = Vk[np.abs(tk - w_) < .05]; ax, bx = (q_ - e) @ d, (q_ - e) @ x; C.append([(np.percentile(ax, 3) + np.percentile(ax, 97)) / 2, (np.percentile(bx, 3) + np.percentile(bx, 97)) / 2])
    C = gf(np.array(C), 1.5, axis=0, mode="nearest"); Yk = K.Yuzey(T.v, T.f[km[T.f].all(1)]); Wf = lambda p: Y.agirlik_kop(T, p, T.v, T.W); mrk = lambda u: e + ek * (u * L2)[..., None] + d * np.interp(u, us, C[:, 0])[..., None] + x * np.interp(u, us, C[:, 1])[..., None]; ug = np.linspace(-.06, .95, 22); qg = np.linspace(0, 2 * np.pi, 73); Dg = np.cos(qg)[:, None] * d + np.sin(qg)[:, None] * x; rg = np.zeros((73, 22))
    for k in range(22): z = Yk.isin(mrk(np.array(ug[k])) + Dg * .11, -Dg, .11)[0]; rr = np.where(np.isfinite(z), .11 - z, np.nan); rr = np.interp(np.arange(73), np.where(np.isfinite(rr))[0], rr[np.isfinite(rr)]); rr = np.minimum(rr, np.median(rr) * 1.5); rg[:, k] = np.r_[gf(rr[:-1], 2, mode="wrap"), 0]; rg[-1, k] = rg[0, k]
    from scipy.interpolate import RegularGridInterpolator as RG
    rf = RG((qg, ug), gf(rg, 1.5, axis=1, mode="nearest"), bounds_error=False, fill_value=None); rs = np.random.default_rng(8)
    def yer(q, u, kalk): D = np.cos(q)[..., None] * d + np.sin(q)[..., None] * x; r = rf(np.stack([q % (2 * np.pi), u], -1)) + kalk; return mrk(u) + D * r[..., None], D
    TUR = 6; ADIM = .158; nq, ne = 110 * TUR, 10; qs = np.linspace(0, 2 * np.pi * TUR, nq); ic = np.linspace(0, 1, ne)                                    # tek uzun kâğıt şerit: her tur öncekinin üstüne biner
    yip = gf(rs.normal(0, 1, nq), 1.4) * .010 + gf(rs.normal(0, 1, nq), 9) * .020; yip2 = gf(rs.normal(0, 1, nq), 1.4) * .012; u0 = -.045 + ADIM * qs / 2 / np.pi - .080 + yip2 * .5; u1 = u0 + ADIM * 1.42 + yip; U = np.clip(u0[:, None] + (u1 - u0)[:, None] * ic, -.055, .945); Q = np.repeat(qs[:, None], ne, 1); kalk = (.0062 + .0052 * ic[None] + .0010 * np.sin(Q * 3 + 1)) * o; P, D = yer(Q, U, kalk)
    lek = np.clip(gf(gf(rs.normal(0, 1, (nq, ne)), 7, axis=0), 1.5, axis=1) * 5, -1, 1)[..., None]; C_ = KAG + (KAG_G - KAG) * np.clip(lek * .35 + .10, 0, 1); C_[:, -1] = KAG_G; C_[:, 0] = KAG_G * .8; kaplama(G, "parsomen", P, D.reshape(-1, 3), .0024 * o, C_, KAG_G, Wf); G.hedef["parsomen"] = 11000
    def fir(q, u, en, tur_q):                                                                                                    # fırça vuruşu: başı kalın, ucu ince
        k = np.clip((u - np.interp(q + tur_q, qs, u0)) / (ADIM * 1.42), 0, 1); p, D_ = yer(q, u, (.0062 + .0052 * k + .0014) * o); n_ = len(q); g = np.sin(np.linspace(.35, np.pi * .97, n_)) ** .7; vv, ff = boru(p, D_, np.array([np.c_[np.cos(TH) * .0008 * o, np.sin(TH) * en * g_ * o] for g_ in g])); T.ekle("yazi", vv, ff, MUR, Wf(vv))
    for k in range(TUR):
        for i in range(9):                                                                                                      # kendi uydurduğumuz imler: gerçek yazı değil
            q0 = 2 * np.pi * (i + .5 + .15 * rs.normal()) / 9; tq = 2 * np.pi * k; ub = np.interp(q0 + tq, qs, u0) + ADIM * .98
            if not -.02 < ub < .90 or .40 < ub < .55: continue
            for _ in range(rs.integers(3, 5)):
                dq, du = rs.uniform(-.12, .12), rs.uniform(-.034, .034); ac = rs.choice([0, np.pi / 2, .7, -.7]) + rs.normal(0, .2); s_ = np.linspace(-1, 1, 9); boy = rs.uniform(.55, 1.0); eg = rs.uniform(-.35, .35); a_ = s_ * np.cos(ac) - eg * s_ ** 2 * np.sin(ac); b_ = s_ * np.sin(ac) + eg * s_ ** 2 * np.cos(ac); fir(q0 + dq + a_ * .27 * boy, ub + du + b_ * .052 * boy, rs.uniform(.0011, .0021), tq)
    G.hedef["yazi"] = 15000; q = np.linspace(0, 2 * np.pi, 73); P = np.stack([yer(q, np.full(73, .475 + k), .0150 * o)[0] for k in np.linspace(-.036, .036, 5)], 1); kaplama(G, "kayis", P, np.repeat(Dg, 5, 0), .0036 * o, DER, DER_G, Wf)                              # deri kayış + toka + kısa uç
    p, D_ = yer(np.array([.25]), np.array([.475]), .0195 * o); p, D_ = p[0], D_[0]; X_ = np.cross(ek, D_); w0 = Wf(p[None])
    for ax, bx, cx, dx in ((0, .0125, .0125, .0024), (0, -.0125, .0125, .0024), (.0110, 0, .0024, .0130), (-.0110, 0, .0024, .0130), (.002, 0, .0095, .0018)): b = Y.kutu(p + (X_ * ax + ek * bx) * o, X_, ek, D_, cx * o, dx * o, .0022 * o, .0012 * o); T.ekle("toka", b[0], b[1], PIR, np.repeat(w0, len(b[0]), 0))
    s_ = np.linspace(0, 1, 16); p0 = p + X_ * .016 * o; as_ = nrm((-UP * .9 + D_ * .35)[None])[0]; L = p0 + (X_ * .012 * np.sin(s_ * 2)[:, None] + as_ * .060 * s_[:, None] + D_ * .006 * np.sin(s_ * 5)[:, None]) * o; vv, ff = boru(L, np.tile(D_, (16, 1)), oval(.0014 * o, .0058 * o, 16)); T.ekle("kayis", vv, ff, DER, np.repeat(w0, len(vv), 0))
    s_ = np.linspace(0, 1, 14); en = np.linspace(-1, 1, 7); p0, D0 = yer(np.array([-.9]), np.array([.93]), .0125 * o); p0, D0 = p0[0], D0[0]; X0 = np.cross(ek, D0); w1 = Wf(p0[None]); asg = nrm((ek * .75 + D0 * .55)[None])[0]; yon = nrm(np.cross(asg, X0)[None])[0]; P = p0 + (asg * (s_ * .034)[:, None, None] + yon * (.010 * np.sin(s_ * 2.8))[:, None, None] + X0 * (en[None] * (.015 * (1 - .45 * s_[:, None] ** 2)) + .0015 * np.sin(s_ * 31)[:, None])[..., None]) * o; kaplama(G, "kagituc", P, np.repeat(yon[None], 98, 0), .0020 * o, KAG, KAG_G, lambda q_: np.repeat(w1, len(q_), 0)); G.hedef.update(kayis=900, toka=600, kagituc=500)      # parmak boyu kâğıt ucu


def bel(G, v, f, W):
    """kuşak, düğüm ve iki uç; deri askıda üç mürekkep şişesi; kısa yelek eteği"""
    o, T, j = G.o, G.T, G.j; pv, pf = G.pant[0], G.pant[3].f; Wp = K.agirlik(pv, pf, T.Y, T.W, 10); ic = [q for q in T.parca if q["ad"].startswith("ic")][0]; V, F, Wb = np.r_[pv, ic["v"]], np.r_[pf, ic["f"] + len(pv)], np.r_[Wp, ic["W"]]; Wb = Wb.copy(); Wb[:, G.kolI] = 0; Wb /= np.maximum(Wb.sum(1, keepdims=True), 1e-6); Ya, Yp, cz = K.Yuzey(V, F), K.Yuzey(pv, pf), j["Hips"][2]; Wf = lambda p: Y.agirlik_kop(T, p, V, Wb)
    def Wq(p): w = Y.agirlik_kop(T, p, pv, Wp); w[:, G.kolI] = 0; return w / w.sum(1, keepdims=True)
    def cev(a, y): D = np.stack([np.sin(a), 0 * a, np.cos(a)], 1); z = Ya.isin(np.c_[0 * a, np.full(len(a), y), np.full(len(a), cz)] + D * .19 * o, -D, .19 * o)[0]; r = np.where(np.isfinite(z), .19 * o - z, np.nan); return np.interp(np.arange(len(a)), np.where(np.isfinite(r))[0], r[np.isfinite(r)])
    def pano(d0, d1, boyf, na, pay=.012):
        dg = np.linspace(d0, d1, na); a = np.radians(dg); D = np.stack([np.sin(a), 0 * a, np.cos(a)], 1); O = np.c_[0 * a, 0 * a, np.full(na, cz)]; s = np.linspace(0, 1, 22); ust = G.belY + .004 * o; yk = ust - boyf(dg)[:, None] * s * o; r = np.zeros((na, 22))
        for k in range(22): t = Yp.isin(O + D * .5 + UP * yk[:, k:k + 1], -D, .5)[0]; r[:, k] = np.where(np.isfinite(t), .5 - t, 0)
        r[:, 0] = np.maximum(r[:, 0], cev(a, ust)); r = np.maximum.accumulate(r, 1); r = np.maximum(gf(gf(r, 5, axis=0, mode="nearest"), 2, axis=1, mode="nearest"), r) + (pay + .016 * s + .003 * np.sin(a * 9)[:, None] * s) * o; P = O[:, None] + D[:, None] * r[..., None]; P[..., 1] = yk; kaplama(G, "palto", P, np.repeat(D, 22, 0), .0052 * o, KRE, KRE_G, yumusak_w(P, Wq, 9)); L = P[:, -3] + D * .0010 * o; vv, ff = boru(L, D, oval(.0010 * o, .0014 * o, na)); T.ekle("dikis2", vv, ff, KRE_G, Wq(vv))
    pano(4, 78, lambda g: np.interp(g, [4, 40, 78], [.155, .150, .135]), 60); pano(104, 256, lambda g: np.interp(g, [104, 180, 256], [.135, .150, .135]), 110); G.hedef["palto"] = 3600
    na = 145; a = np.linspace(0, 2 * np.pi, na); D = np.stack([np.sin(a), 0 * a, np.cos(a)], 1); nr = 13; s = np.linspace(-1, 1, nr); r = np.max([cev(a, G.belY + k * o) for k in (-.022, 0, .022)], 0); r = np.r_[gf(r[:-1], 3, mode="wrap"), 0]; r[-1] = r[0]; kat = np.sin(s[None] * 8 + .9 * np.sin(a * 2)[:, None]); P = np.stack([R(0, 0, cz) + UP * (G.belY + .031 * s_ * o) + D * (r + (.0165 + .0030 * (1 - s_ ** 2) + .0020 * kat[:, i]) * o)[:, None] for i, s_ in enumerate(s)], 1); k_ = np.clip(kat, -1, 1)[..., None]; kaplama(G, "obi", P, np.repeat(D, nr, 0), .0052 * o, np.where(k_ > 0, PET + (PET_A - PET) * k_ * .7, PET + (PET_G - PET) * -k_ * .8), PET_G, Wf); G.hedef["obi"] = 3400
    def nok(g, y0, kal): i = np.radians(g % 360); d_ = R(np.sin(i), 0, np.cos(i)); return R(0, G.belY + y0 * o, cz) + d_ * (np.interp(i, a, r) + kal * o), d_, np.cross(UP, d_)
    p, d_, X_ = nok(-52, 0, .030); w0 = Wf((p - d_ * .02 * o)[None])                                                                # düğüm
    th = np.linspace(0, 2 * np.pi, 22, endpoint=False); vv, ff = boru(p + (np.cos(th)[:, None] * UP * .0165 + np.sin(th)[:, None] * d_ * .0110 + X_ * (.004 * np.sin(2 * th))[:, None]) * o, np.cos(th)[:, None] * UP + np.sin(th)[:, None] * d_, oval(.0085 * o, .0135 * o, 22), True); T.ekle("dugum", vv, ff, PET_A, np.repeat(w0, len(vv), 0))
    for sx, tilt, k in ((1, .55, .80), (-1, .75, .75)): b = Y.kutu(p + X_ * sx * .024 * o - d_ * .008 * o, nrm((X_ + UP * tilt * .3 * sx)[None])[0], UP, d_, .018 * o, .017 * o * k, .0075 * o, .006 * o); T.ekle("dugum", b[0], b[1], PET, np.repeat(w0, len(b[0]), 0))
    for g0, g1, boy, en0, en1 in ((-56, -74, .300, .013, .030), (-49, -47, .235, .012, .026)):                                       # iki uç
        s_ = np.linspace(0, 1, 34); nw = 9; gg = np.radians(g0 + (g1 - g0) * s_ ** .8); yk = G.belY - .010 * o - boy * s_ * o; Dm = np.stack([np.sin(gg), 0 * gg, np.cos(gg)], 1); t = Yp.isin(np.c_[0 * gg, yk, np.full(34, cz)] + Dm * .5, -Dm, .5)[0]; rr = np.where(np.isfinite(t), .5 - t, .1 * o); rr = np.maximum(np.maximum.accumulate(rr), np.interp(np.radians(g0 % 360), a, r)); rr = gf(rr, 3, mode="nearest") + (.026 + .018 * s_) * o; X_t = np.cross(UP, Dm); e_ = np.linspace(-1, 1, nw); kv = (.0060 * np.sin(e_[None] * 4 + s_[:, None] * 7) * (.3 + s_[:, None])) * o; P = (np.c_[0 * gg, yk, np.full(34, cz)] + Dm * rr[:, None])[:, None] + X_t[:, None] * (e_[None] * (en0 + (en1 - en0) * s_[:, None]) * o)[..., None] + Dm[:, None] * kv[..., None]; P[..., 1] += (e_[None] * .020 * s_[:, None] ** 3) * o; ks = np.clip(np.sin(e_[None] * 4 + s_[:, None] * 7), -1, 1)[..., None]
        kaplama(G, "kusakuc", P, np.repeat(Dm, nw, 0), .0040 * o, np.where(ks > 0, PET + (PET_A - PET) * ks * .6, PET + (PET_G - PET) * -ks * .6), PET_G, yumusak_w(P, Wq, 6))
    G.hedef.update(dugum=700, kusakuc=2200)
    g_ = np.radians(np.linspace(1, 57, 40)); dd = np.stack([np.sin(g_), 0 * g_, np.cos(g_)], 1); rr = np.interp(g_, a, r); P = np.stack([R(0, G.belY + y0 * o, cz) + dd * (rr + .0265 * o)[:, None] for y0 in np.linspace(-.026, .002, 5)], 1); kaplama(G, "kayis2", P, np.repeat(dd, 5, 0), .0040 * o, DER, DER_G, Wf); th = np.linspace(0, 2 * np.pi, 18, endpoint=False)
    for g in (11, 29, 47):                                                                                                       # şişe: gövde, boyun, mantar tıpa, mürekkep izi, deri halka
        p, d_, X_ = nok(g, -.012, .0395); w0 = Wf((p - d_ * .03 * o)[None])
        for pr, c in (([(0, -.028), (.0125, -.028), (.0150, -.024), (.0150, .012), (.0125, .018), (.0088, .021), (.0088, .0255), (.0100, .0262), (.0100, .0290), (0, .0290)], CAM), ([(0, .028), (.0082, .028), (.0092, .031), (.0092, .0400), (.0080, .0420), (0, .0420)], MAN), ([(.0156, -.018), (.0172, -.016), (.0172, .000), (.0156, .002)], DER)):
            pr = np.array(pr); m = len(pr); vv = np.concatenate([p + (np.cos(th)[:, None] * X_ + np.sin(th)[:, None] * d_) * a_ * o + UP * b_ * o for a_, b_ in pr]); i = np.arange(18); i2 = (i + 1) % 18; ff = np.concatenate([np.concatenate([np.c_[k * 18 + i, (k + 1) * 18 + i, (k + 1) * 18 + i2], np.c_[k * 18 + i, (k + 1) * 18 + i2, k * 18 + i2]]) for k in range(m - 1)]); q0 = vv[ff[len(ff) // 2]]
            if np.cross(q0[1] - q0[0], q0[2] - q0[0]) @ (q0.mean(0) - p - UP * ((q0.mean(0) - p) @ UP)) < 0: ff = ff[:, ::-1]
            T.ekle("sise", vv, ff, c, np.repeat(w0, len(vv), 0))
        for ax, bx, ac, boy in ((-.002, .009, .5, .008), (.003, .006, .9, .0065), (.001, .012, -.2, .005)): s_ = np.linspace(-1, 1, 7); q = ax + s_ * np.cos(ac) * boy; L = p + X_ * q[:, None] * o + d_ * (np.sqrt(np.maximum(.0153 ** 2 - q ** 2, 1e-6)))[:, None] * o + UP * (bx + s_ * np.sin(ac) * boy)[:, None] * o; vv, ff = boru(L, nrm(d_ + X_ * q[:, None] * 50), np.array([np.c_[np.cos(TH) * .0005, np.sin(TH) * .0021 * np.sin(np.pi * (.15 + .75 * k / 6))] * o for k in range(7)])); T.ekle("sise", vv, ff, MUR, np.repeat(w0, len(vv), 0))
        b = Y.kutu(p + d_ * .0178 * o - UP * .008 * o, X_, UP, d_, .0026 * o, .0026 * o, .0014 * o, .0012 * o); T.ekle("sise", b[0], b[1], PIR, np.repeat(w0, len(b[0]), 0))
    G.hedef.update(kayis2=500, sise=5200); e = G.kv, G.kW, G.Yt; G.kv, G.kW = pv, Wp; p = R(j["LeftLowerLeg"][0] + .004, G.diz + .020 * o, .4); t = Yp.isin(p[None], np.array([[0, 0, -1.0]]), .6)[0][0]; hx = lambda u, w: np.maximum(np.maximum(np.abs(u) - .82, np.abs(w) - 1.0), np.abs(u) * .7 + np.abs(w) * .7 - 1.08)
    if np.isfinite(t): G.desen(p - R(0, 0, t), .070, hx, KIZ, ad="yama", yuzey=(pv, pf), pay=.0040, kal=.0030, bol=3); G.desen(p - R(0, 0, t), .070, lambda u, w: np.maximum(np.abs(hx(u, w) + .13) - .020, .25 - np.abs(((u * 1.0 + w * 1.0) * 6) % 1 - .5) - .12), KIZ * .5, ad="yamadikis", yuzey=(pv, pf), pay=.0064, kal=.0012, bol=3)
    G.kv, G.kW, G.Yt = e; G.hedef.update(yama=900, yamadikis=1200)


def ss_sumigaki(G):
    dar.tak(G, pay=(.0070, .0185, .0235, .0215, .0088)); G.alt(SIY, PAN, kol=0, sargi=H("2A272F"), pa=.70, bol=.034, yaka=.034); kollar(G); bel(G, None, None, None); v, f, W = yelek(G); yaka(G, v, W)


if __name__ == "__main__":
    g = sys.argv[1]; os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); G = Kn("ss_sumigaki", g); ss_sumigaki(G); G.yaz("ss_sumigaki", "ozgun"); print("BITTI", g)
