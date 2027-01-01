"""ss_kokusa: Kokusa (erkek + kadın) — 2026-12-29, kaynak: kullanıcının kendi görseli (refs/kiyafet/ai/8e7f7f7e...), yalnız kıyafet
  - krem uzun ceket: açık dik geniş yaka, dirsek boyu bol kol, göğüste kısa yırtmaç, kısa sivri ön etek + baldıra inen sivri yan / arka paneller
  - sol omuzdan bele yelpaze gibi inen, taneli kara demir kumu çizgileri (etekte sürer); yakada BOŞ pirinç köy plakası (kural 29)
  - kat kat turkuaz kuşak, solda iki pirinç halka, iki uzun uç; koyu şalvar, koyu kol sargısı, krem baldır sargısı, koyu sandalet
python y_ss_kokusa.py <m|f>"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kanon_k import *
import dar
from scipy.ndimage import gaussian_filter1d as gf
from y_ss_nagisa import boru
from y_ss_karakurishi import onz, sandalet
from y_ss_yukemuri import kaplama, yumusak_w

H = K.hexc
KREM, KREM_A, KREM_G = H("B9B4AC"), H("CBC7C0"), H("88827B"); IC = H("232126"); SAL = H("2D2A2F"); TUR = H("1F5557"); TUR_G = H("123638"); KUM = H("26242A"); PIR = H("A8842F"); SARG = H("ABA08C"); KOL = H("29262C")
Z3 = R(0, 0, 1); X3 = R(1, 0, 0)
def ton(k): k = np.clip(k, -1, 1)[..., None]; return np.where(k > 0, KREM + (KREM_A - KREM) * k, KREM + (KREM_G - KREM) * -k)


def salvar(G):
    """koyu bol şalvar: diz altında büzülür, uzun sarkık kırışıklar"""
    o, T, j = G.o, G.T, G.j; pa = G.ay + .52 * (G.diz - G.ay); ust = G.kalca + .046 * o; cat = j["LeftUpperLeg"][1] - .055 * o; ys = np.linspace(pa - .03 * o, ust, 60); BC = []
    for sg in (1, -1): m = (T.kolW < .05) & (T.v[:, 0] * sg > .004); C = np.array([(lambda r: (r.max(0) + r.min(0)) / 2)(T.v[m & (np.abs(T.v[:, 1] - y) < .015 * o)]) for y in ys]); BC.append(gf(C[:, [0, 2]], 4, axis=0, mode="nearest"))
    yk = np.maximum.accumulate(np.array([pa - .03 * o, pa, pa + .025 * o, pa + .075 * o, G.diz + .02 * o, G.diz + .12 * o, cat, G.kalca, ust])) + np.arange(9) * 1e-5; rk = np.array([.056, .058, .072, .081, .083, .084, .082, .077, .072]) * o; rl = gf(np.interp(ys, yk, rk), 1.2, mode="nearest")
    def fonk(p):
        d = []; rr = np.interp(p[:, 1], ys, rl)
        for sg, C in zip((1, -1), BC): cx = np.interp(p[:, 1], ys, C[:, 0]) + sg * .008 * o; cz = np.interp(p[:, 1], ys, C[:, 1]); g = ss(cat - .01 * o, cat + .035 * o, p[:, 1]); d.append(np.maximum(np.hypot(p[:, 0] - cx, (p[:, 2] - cz) * .95) - rr, (.004 + .008 * ss(cat, G.diz, p[:, 1])) * o * (1 - g) - .05 * g - p[:, 0] * sg))
        kal = np.where(p[:, 1] > cat - .06 * o, T.Y.isaretli(p, 8)[0] - .010 * o, 9.); return Y.smin(np.minimum(*d) + .05 * ss(cat + .02 * o, ust - .01 * o, p[:, 1]), kal, .022)
    v, f = K.sdf_ag(fonk, [-.34 * o, pa - .035 * o, -.32], [.34 * o, ust + .035 * o, .34], h=.0068, yum=1.2, duz=4); v, f = K.kes(v, f, np.minimum(ust - v[:, 1], v[:, 1] - pa)); v, f = K.en_buyuk(v, f, en_az=.2); v = K.kenar_duz(v, f, sig=.007); n = K.normaller(v, f); x, y, z = v.T; sg = np.where(x > 0, 1, -1); cx = np.where(x > 0, np.interp(y, ys, BC[0][:, 0]), np.interp(y, ys, BC[1][:, 0])); cz = np.interp(y, ys, (BC[0][:, 1] + BC[1][:, 1]) / 2); an = np.arctan2((x - cx) * sg, z - cz); u = (y - pa) / o; uk = (G.diz + .16 * o - pa) / o; vd = np.zeros(len(v))
    for a0, u0, a1, u1, w0, kv in ((1.0, .95, .1, .45, .012, .10), (-.7, .80, .3, .30, .012, -.10), (1.6, .60, .6, .16, .012, .10), (-1.2, .42, -.2, .10, .011, -.08), (2.4, .85, 1.7, .30, .012, .1), (3.4, .75, 2.6, .22, .012, .1), (4.4, .85, 3.7, .28, .012, .1)):
        q = np.linspace(0, 1, 40); A_ = a0 + (a1 - a0) * q + kv * 2 * np.sin(np.pi * q); U_ = (u0 + (u1 - u0) * q) * uk
        for tam in (0, 2 * np.pi, -2 * np.pi): D2 = ((an[:, None] + tam - A_[None]) * .095) ** 2 + (u[:, None] - U_[None]) ** 2; m = D2.argmin(1); d = np.sqrt(D2[np.arange(len(v)), m]); w = w0 * (1 - q[m]) ** .7 * ss(0, .1, q[m]) + 1e-5; vd = np.maximum(vd, np.clip(1 - d / (w * 1.6), 0, 1) * ss(0, .004, w))
    buz = (1 - np.abs(np.sin(an * 5)) ** .55) * ss(.07, .01, u); g = ss(.004 * o, .03 * o, np.abs(x)); vd = vd * g; v = K.duzle(v - n * (.0100 * ss(0, .8, np.maximum(vd, buz)) * o)[:, None], f, 1); c = SAL * (1 - .36 * ss(.1, .55, vd) - .2 * ss(.3, .9, buz))[:, None]; W = K.agirlik(v, f, T.Y, T.W, 34); Hh = np.zeros_like(W); Hh[:, T.P.ad.index("Hips")] = 1; k_ = ss(G.kalca - .02 * o, ust, v[:, 1])[:, None]; W = W * (1 - k_) + Hh * k_
    T.parca[:] = [q for q in T.parca if q["ad"] not in ("pant", "yan")]; V2, F2, src, ast = K.kenarla(v, f, .0034, .012, adim=3); T.ekle("pant", V2, F2, np.where((ast > .6)[:, None], SAL * .5, c[src]), W[src]); G.carp.append((v, f)); G.hedef["pant"] = 9000; G.pant = (v, f, W, K.Yuzey(v, f))


def ceket(G):
    o, T, j = G.o, G.T, G.j; ny, nz = G.boyun, j["Neck"][2]; alt = G.belY - .035 * o; KOLL = [(j[s + "UpperArm"], j[s + "LowerArm"]) for s in ("Left", "Right")]
    def kol(p):
        r = np.full(len(p), 9.0)
        for a, e in KOLL: ek = nrm((e - a)[None])[0]; L_ = np.linalg.norm(e - a); t = (p - a) @ ek / L_; q = p - a - ek * ((p - a) @ ek)[:, None] - UP * (.010 * o) * np.clip(t, 0, 1.2)[:, None]; r = np.minimum(r, np.maximum(np.linalg.norm(q, axis=1) - (.056 + .024 * np.clip(t, 0, 1.2) ** 1.4) * o, (-.15 - t) * L_))
        return r
    def tt(p): return np.max([(p - a) @ nrm((e - a)[None])[0] / np.linalg.norm(e - a) for a, e in KOLL], 0)
    v, f = K.sdf_ag(lambda p: Y.smin(np.maximum(T.Y.isaretli(p, 8)[0] - .0150 * o, np.abs(p[:, 0]) - .28 * o), kol(p), .012), [-.62 * o, alt - .04, -.34], [.62 * o, 1.46 * o, .36], h=.0072, yum=1.5, duz=5); v, f = K.kes(v, f, (1.04 - tt(v)) * .2); v, f = K.kes(v, f, np.where(tt(v) < .10, v[:, 1] - alt, .05))
    v, f = K.kes(v, f, np.where(v[:, 2] > nz + .005, np.maximum(np.abs(v[:, 0]) - .021 * o * np.clip((v[:, 1] - ny + .135 * o) / (.10 * o), 0, 1), (ny - .135 * o) - v[:, 1]), .05)); v, f = K.kes(v, f, np.where(np.abs(v[:, 0]) < .09 * o, ny + .006 * o - .25 * (v[:, 2] - nz) - v[:, 1], .05)); v, f = K.en_buyuk(v, f, en_az=.3); v = K.kenar_duz(K.duzle(v, f, 3), f, sig=.012)
    n = K.normaller(v, f); t = tt(v); y = (v[:, 1] - G.belY) / o; an = np.arctan2(v[:, 2] - KOLL[0][0][2], v[:, 1] - KOLL[0][0][1]); k = ss(.15, .6, t) * np.sin(an * 5 + t * 4) + ss(-.05, -.2, t) * np.sin(np.arctan2(v[:, 0], v[:, 2] - nz) * 13 + 9 * y) * ss(.17, .03, y) + np.exp(-((t - .02) / .10) ** 2) * np.sin(an * 7); v = v + n * (k * .0036 * o)[:, None]; W = K.agirlik(v, f, T.Y, T.W, 80); V2, F2, src, ast = K.cift_yuz(v, f, .0044 * o, 1.3); T.ekle("ceket", V2, F2, np.where((ast > .6)[:, None], KREM_G * .8, ton(k * .6)[src]), W[src]); G.hedef["ceket"] = 10000; G.carp.append((v, f)); G.yuzey(v, f, W); G._kum = (v, f); Yv = K.Yuzey(v, f); WC = lambda p: Y.agirlik_kop(T, p, v, W)
    yy = np.linspace(ny - .138 * o, G.belY - .01 * o, 40); xx = np.full(40, .001 * o); z = gf(onz([Yv], xx, yy), 1.5, mode="nearest"); boru(G, "dikis", np.c_[xx, yy, z + .0004 * o], .0014 * o, KREM_G * .8, WC); G.hedef["dikis"] = 400
    for s_ in (-1, 1): yy = np.linspace(ny - .012 * o, ny - .134 * o, 26); xx = s_ * (.021 * np.clip((yy - ny + .135 * o) / (.10 * o), 0, 1) + .0035) * o; z = gf(onz([Yv], xx, yy), 1.5, mode="nearest"); boru(G, "dikis", np.c_[xx, yy, z + .0006 * o], .0018 * o, KREM_G, WC)
    return v, f, W, Yv, WC


def yaka(G, v, W, Yv):
    """dik duran, önü açık, dışa yatan geniş yaka; önde pirinç plaka"""
    o, T, j = G.o, G.T, G.j; ny, nz = G.boyun, j["Neck"][2]; na, nr = 150, 20; dg = np.linspace(17, 343, na); a = np.radians(dg); D = np.stack([np.sin(a), 0 * a, np.cos(a)], 1); on = .5 + .5 * np.cos(a); sv = np.minimum(dg, 360 - dg); alt = ny + (-.034 - .010 * on - .012 * ss(130, 180, sv) + .016 * np.exp(-((sv - 92) / 40) ** 2)) * o; boy = (.106 + .012 * ss(60, 17, sv) + .008 * ss(130, 180, sv)) * o; s = np.linspace(0, 1, nr); t = Yv.isin(np.c_[0 * a, alt, np.full(na, nz)] + D * .4, -D, .4)[0]; r0 = np.where(np.isfinite(t), .4 - t, np.nan); ok = np.isfinite(r0); r0 = np.interp(np.arange(na), np.where(ok)[0], r0[ok]); r0 = np.minimum(r0, .098 * o); r0 = gf(r0, 12, mode="nearest") + .005 * o
    r = r0[:, None] * (1 - .07 * np.sin(np.pi * np.minimum(s * 1.25, 1)))[None] + (.030 - .006 * on[:, None]) * o * s[None] ** 1.5; P = R(0, 0, nz) + D[:, None] * r[..., None]; P[..., 1] = alt[:, None] + boy[:, None] * s; WC = lambda p: (lambda w: w / np.maximum(w.sum(1, keepdims=True), 1e-6))(np.where(np.isin(np.arange(W.shape[1]), G.kolI)[None], 0, Y.agirlik_kop(T, p, v, W))); w0 = WC((P[0, 0] + P[-1, 0])[None] / 2); kaplama(G, "yaka", P, np.repeat(D, nr, 0), .0070 * o, KREM_A, KREM_G, WC); G.hedef["yaka"] = 4500
    p = (P[0, 5] + P[-1, 5]) / 2; p = R(0, ny - .026 * o, max(p[2], onz([Yv], np.array([.03 * o]), np.array([ny - .026 * o]))[0]) + .0060 * o); U_ = nrm(R(0, 1, -.30)[None])[0]; N = np.cross(X3, U_)
    for hx, hy, hz, of, c in ((.0380, .0165, .0030, 0, PIR), (.0350, .0138, .0012, .0034, PIR * 1.15)): b = Y.kutu(p + N * of * o, X3, U_, N, hx * o, hy * o, hz * o, .0024 * o); T.ekle("levha", b[0], b[1], c, np.repeat(w0, len(b[0]), 0))
    for sx in (-1, 1):
        for sy in (-1, 1): b = Y.kutu(p + (X3 * sx * .0310 + U_ * sy * .0100 + N * .0050) * o, X3, U_, N, .0018 * o, .0018 * o, .0012 * o, .001); T.ekle("civi", b[0], b[1], PIR * .5, np.repeat(w0, len(b[0]), 0))
    G.hedef.update(levha=700, civi=200)


def etek(G, v, f):
    """kısa sivri ön parça + iki yandan arkaya dolanan, baldıra inen sivri paneller"""
    o, T, j = G.o, G.T, G.j; cz = j["Hips"][2]; pv, pf = G.pant[0], G.pant[1]; Yp = G.pant[3]; Yc = K.Yuzey(v, f); ust = G.belY - .004 * o; Wp = G.pant[2]; ns = 44; O_ = []
    def Wf(vv): w = Y.agirlik_kop(T, vv, pv, Wp); w[:, G.kolI] = 0; return w / w.sum(1, keepdims=True)
    def pano(d0, d1, boyf, pay, na, ac, arka=0.0):
        dg = np.linspace(d0, d1, na); a = np.radians(dg); D = np.stack([np.sin(a), 0 * a, np.cos(a)], 1); O = np.c_[0 * a, 0 * a, np.full(na, cz)]; s = np.linspace(0, 1, ns); boy = boyf(dg) * o; yk = ust - boy[:, None] * s; tu = Yc.isin(O + UP * ust + D * .5, -D, .5)[0]; r0 = np.where(np.isfinite(tu), .5 - tu, np.nan); r0 = np.where(np.isfinite(r0) & (r0 < .24 * o), r0, np.nanmedian(r0)); r = np.zeros((na, ns))
        for k in range(ns): t = Yp.isin(O + D * .5 + UP * yk[:, k:k + 1], -D, .5)[0]; r[:, k] = np.where(np.isfinite(t), .5 - t, 0)
        r = np.maximum(r, r0[:, None] - .008 * o); r = np.maximum.accumulate(r, 1); r = np.maximum(r, gf(np.maximum(r, gf(r, 6, axis=0, mode="nearest")), 5, axis=0, mode="nearest")); r = gf(gf(r, 3, axis=0, mode="nearest"), 2.5, axis=1, mode="nearest"); kiv = np.sin(a * 9 + .6); r = r + (pay + ac * s ** 1.2 + .0085 * kiv[:, None] * s ** 1.1 + arka * np.exp(-((dg - 180) / 26) ** 2)[:, None] * ss(.05, .35, s)) * o; P = O[:, None] + D[:, None] * r[..., None]; P[..., 1] = yk
        kaplama(G, "palto", P, np.repeat(D, ns, 0), .0046 * o, ton(np.repeat((kiv * .6)[:, None], ns, 1) * s), KREM_G, yumusak_w(P, Wf, 11)); O_.append((P, dg)); w = yumusak_w(P, Wf, 11)(np.zeros((2 * na * ns, 3)))[:na * ns]; fq = K.izgara_yuz(na, ns); q = K.Yuzey(P.reshape(-1, 3), fq); q = q if (q.n * np.repeat(D, ns, 0)).sum() > 0 else K.Yuzey(P.reshape(-1, 3), fq[:, ::-1]); return P, dg, q, w
    dl = np.interp
    pano(44, 190, lambda g: dl(g, [44, 62, 105, 146, 171, 190], [.71, .61, .57, .60, .69, .60]), .011, 130, .078); pano(170, 316, lambda g: dl(g, [170, 189, 214, 255, 298, 316], [.60, .69, .60, .57, .61, .71]), .018, 130, .078)
    P, dg, Yg, w = pano(-46, 42, lambda g: dl(g, [-46, -30, 0, 26, 42], [.36, .345, .33, .37, .43]), .019, 90, .020); G.hedef["palto"] = 15000; return P, Yg, w


def kum(G, v, W, Yv, WC, P, Yg, w):
    """demir kumu: omuzdan bele yelpaze gibi inen incelen çizgiler + saçılmış taneler; ön etekte sürer"""
    o, T, j = G.o, G.T, G.j; ny = G.boyun; rng = np.random.default_rng(7); u = np.linspace(0, 1, 44); WE = lambda p: Y.agirlik_kop(T, p, P.reshape(-1, 3), w)
    def tane(C, N, r, WW):
        a = nrm(np.cross(N, UP + .01)); b = np.cross(N, a); r = r[:, None]; V = np.stack([C + a * r, C + b * r, C - a * r, C - b * r, C + N * r * .9], 1).reshape(-1, 3); i = np.arange(len(C))[:, None] * 5; F = (i[..., None] + np.array([[0, 1, 4], [1, 2, 4], [2, 3, 4], [3, 0, 4]])[None]).reshape(-1, 3); e = V[F]; F = F if np.einsum("ij,ij->i", np.cross(e[:, 1] - e[:, 0], e[:, 2] - e[:, 0]), np.repeat(N, 4, 0)).sum() > 0 else F[:, ::-1]; T.ekle("cizgi", V, F, KUM, WW(V))
    def ciz(x, y, rad, Ys, WW, sac, pay=0.0):
        z = gf(onz(Ys, x, y), 1.2, mode="nearest") + pay * o; L = np.c_[x, y, z]; boru(G, "cizgi", L + Z3 * .0002 * o, np.maximum(rad, .0004) * o * (1 + 1.1 * gf(rng.normal(0, 1, len(x)), 1.6)).clip(.35, 1.7), KUM, WW); m = 70; k = rng.integers(0, len(x), m); tg = nrm(np.gradient(L, axis=0))[k]; yn = nrm(np.cross(tg, Z3)); q = L[k] + yn * (rng.normal(0, sac, m) * o)[:, None]; q[:, 2] = onz(Ys, q[:, 0], q[:, 1]) + pay * o; tane(q + Z3 * .0004 * o, np.tile(Z3, (m, 1)), rng.uniform(.0008, .0019, m) * o, WW)
    x0 = j["LeftUpperArm"][0]; yb = G.belY + .040 * o
    for i in range(10):
        q = i / 9; xs = x0 * (.80 + .24 * q); ys_ = ny - (.040 + .105 * q) * o; xe = (-.085 + .160 * q) * o; ye = yb; x = xs + (xe - xs) * u ** (.95 + .15 * q); y = ys_ + (ye - ys_) * u ** (1.45 - .25 * q); ciz(x, y, .0031 * (1 - u) ** .6 * ss(-.05, .10, u) + .0007, [Yv], WC, .0045)
    for i in range(7): q = i / 6; x = (.070 - .012 * i + (-.055 - .035 * q) * u) * o + .014 * o * np.sin(np.pi * u); y = G.belY - (.058 + (.215 - .11 * q) * u ** .9) * o; ciz(x, y, .0028 * (1 - u) ** .6 + .0006, [Yg], WE, .0045, .0050)
    a, e = j["LeftUpperArm"], j["LeftLowerArm"]; ek = nrm((e - a)[None])[0]; L_ = np.linalg.norm(e - a); d = nrm((UP - ek * (UP @ ek))[None])[0]; x_ = np.cross(ek, d); sg = 1 if x_[2] > 0 else -1
    for i, q0 in enumerate((-.35, .0, .35, .7, 1.05, 1.4)):                                         # omuz başı + üst kol
        t = np.linspace(-.12 + .02 * i, .58 - .05 * abs(i - 2), 24); q = sg * (q0 + .35 * (t - .1)); D = np.cos(q)[:, None] * d + np.sin(q)[:, None] * x_; O = a + ek * (t * L_)[:, None]; z = Yv.isin(O + D * .3, -D, .3)[0]; ok = np.isfinite(z)
        if ok.sum() < 10: continue
        O, D, z, t = O[ok], D[ok], z[ok], t[ok]; L = O + D * (.3 - z + .0002 * o)[:, None]; boru(G, "cizgi", L, np.linspace(.0044, .0006, len(t)) * o, KUM, WC); m = 34; k = rng.integers(0, len(t), m); q2 = nrm(D[k] + np.cross(D[k], ek) * rng.normal(0, .16, m)[:, None]); z = Yv.isin(O[k] + q2 * .3, -q2, .3)[0]; ok = np.isfinite(z); tane((O[k] + q2 * (.3 - z + .0003 * o)[:, None])[ok], q2[ok], rng.uniform(.0012, .0027, m)[ok] * o, WC)
    G.hedef["cizgi"] = 9000


def kusak(G, Yv, Yg):
    """kat kat sarılı turkuaz kuşak, solda alt alta iki pirinç halka, iki uzun uç"""
    o, T = G.o, G.T; cz = G.j["Hips"][2]; hi = T.P.ad.index; na = 200; a = np.linspace(0, 2 * np.pi, na, endpoint=False); D = np.stack([np.sin(a), 0 * a, np.cos(a)], 1); nr = 40; s = np.linspace(0, 1, nr); r = np.zeros((na, nr)); y0 = G.belY - .008 * o; WB = np.zeros((1, T.W.shape[1])); WB[0, hi("Hips")] = .75; WB[0, hi("Spine")] = .25; WW = lambda p: np.repeat(WB, len(p), 0); S_ = [Yv] + [K.Yuzey(q["v"], q["f"]) for q in T.parca if q["ad"] == "palto"]
    for q in S_:
        for k in range(0, nr, 3): t = q.isin(np.c_[0 * a, np.full(na, y0 + (-.046 + .092 * s[k]) * o), np.full(na, cz)] + D * .5, -D, .5)[0]; z = np.where(np.isfinite(t), .5 - t, 0); r[:, k] = np.maximum(r[:, k], np.where(z < .20 * o, z, 0))
    for k in range(nr): r[:, k] = r[:, k - k % 3]
    r = np.where(r > .05 * o, r, np.median(r, 0)[None]); r = gf(np.maximum(r, gf(r, 5, axis=0, mode="wrap")), 3, axis=0, mode="wrap"); r = gf(r, 4, axis=1, mode="nearest") + .0080 * o; ph = s[None] * 4.4 + .45 * np.sin(a[:, None] + .6) + .16 * np.sin(a[:, None] * 3 + 1); b = np.abs(np.sin(np.pi * ph)) ** .6; aa = np.r_[np.arange(na), 0]; rr = r + (.0055 + .0085 * b * np.sin(np.pi * np.clip(s, .06, .94)) ** .4) * o; P = R(0, 0, cz) + D[aa][:, None] * rr[aa][..., None]; P[..., 1] = y0 + (-.046 + .092 * s) * o + .007 * o * np.sin(a[aa] + 2)[:, None]; vv, ff = Y.levha(P, .0050 * o); c = np.tile(TUR, (len(vv), 1)); m = (na + 1) * nr; c[:m] = (TUR_G + (TUR * 1.12 - TUR_G) * ss(.15, .7, b[aa].reshape(-1))[:, None]); T.ekle("kusak", vv, ff, c, WW(vv)); G.hedef["kusak"] = 6500
    i = int(round(34 / 360 * na)); dn = D[i]; X_ = np.cross(UP, dn); th = np.linspace(0, 2 * np.pi, 30, endpoint=False)
    for dy in (.0215, -.0215): boru(G, "halka", R(0, y0 + dy * o, cz) + dn * (r[i, 20] + .0195 * o) + (np.cos(th)[:, None] * X_ + np.sin(th)[:, None] * UP) * .0205 * o, .0036 * o, PIR, WW, True)
    G.hedef["halka"] = 900; PV = np.concatenate([q["v"] for q in T.parca if q["ad"] == "palto"]); PW = np.concatenate([q["W"] for q in T.parca if q["ad"] == "palto"]); S2 = S_ + [G.pant[3]]
    for g0, g1, L_, en, fz in ((52, 58, .42, .024, 0), (64, 76, .36, .022, 1.6)):
        nv, nw = 40, 9; q = np.linspace(0, 1, nv); w = np.linspace(-1, 1, nw); ga = np.radians(g0 + (g1 - g0) * q); Dq = np.stack([np.sin(ga), 0 * ga, np.cos(ga)], 1); yy = y0 - (.012 + L_ * q) * o; rq = np.zeros(nv)
        for S in S2:
            for dg in (-.16, 0, .16): Dd = np.stack([np.sin(ga + dg), 0 * ga, np.cos(ga + dg)], 1); t = S.isin(np.c_[0 * q, yy, np.full(nv, cz)] + Dd * .6, -Dd, .6)[0]; z = np.where(np.isfinite(t), .6 - t, 0); rq = np.maximum(rq, np.where(z < .34 * o, z, 0))
        rq = np.maximum(rq, (r[i, 8] + .016 * o) * ss(.16, .10, q)); rq = gf(rq, 1.5, mode="nearest") + (.0145 + .0010 * np.sin(q * 7 + fz)) * o; tn = np.cross(UP, Dq); gen = en * (.55 + .45 * ss(0, .35, q)) * o; P = np.stack([R(0, 0, cz) + Dq * (rq + .0035 * o * np.sin(k * 5 + q * 6 + fz))[:, None] + UP * yy[:, None] + tn * (k * gen)[:, None] - UP * (ss(.8, 1, q) * (k * .5 + .5) * .030 * o)[:, None] for k in w], 1); vv, ff = Y.levha(P, .0032 * o); ke = ss(y0 - .03 * o, y0 - .09 * o, vv[:, 1])[:, None]; T.ekle("serit", vv, ff, G.boya(vv, ff, TUR, .7, .010), WW(vv) * (1 - ke) + Y.agirlik_kop(T, vv, PV, PW) * ke)
    G.hedef["serit"] = 900


def ss_kokusa(G):
    dar.tak(G, pay=(.0080, .0140, .0150, .0130, .0080)); G.alt(IC, SAL, kol=0, sargi=SARG, pa=.56, bol=.0, yaka=.034); T = G.T; t = np.where(T.v[:, 0] > 0, T.kol_t(T.v, "Left")[0], T.kol_t(T.v, "Right")[0]); v, f, W, n = K.kes(T.v, T.f, np.where(T.kolW > .12, np.minimum(1.99 - t, T.kolW - .12) * .2, -.05), T.W, T.n); T.ekle("ten", v + nrm(n) * .0004, f, TEN, W, nrm(n)); G.kol_sargi(KOL, 1.36, 1.97, 7)
    salvar(G); sandalet(G, .0050); v, f, W, Yv, WC = ceket(G); yaka(G, v, W, Yv); P, Yg, w = etek(G, v, f); kum(G, v, W, Yv, WC, P, Yg, w); kusak(G, Yv, Yg)


if __name__ == "__main__":
    g = sys.argv[1]; os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); G = Kn("ss_kokusa", g); ss_kokusa(G); G.yaz("ss_kokusa", "ozgun"); print("BITTI", g)
