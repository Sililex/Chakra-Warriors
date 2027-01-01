"""ss_karakasa: Karakasa (erkek + kadın) — 2026-12-29, sıfırdan, kendi tasarımımız. Referans kıyafet değil nesne: eski yağlı kâğıt şemsiye
  - sol omuzdan arkaya açılan yarım şemsiye: bambu teller kâğıdın dışına taşar, kâğıt teller arasında çöker, eteği yırtık, yamalı
  - şemsiyenin bütününe yayılan tek dev göz (ayrı damga değil, kâğıdın boyası); sağ omuz ve kol çıplak
  - gövdede çapraz kâğıt sargı, yalnız sol bacakta uzun yırtık kâğıt etek, dar koyu pantolon; kemer yok, bağ yerine burgulu ip
python y_ss_karakasa.py <m|f>"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kanon_k import *
import dar
from scipy.ndimage import gaussian_filter1d, gaussian_filter, zoom

H = K.hexc
KAG, KAG_A, KAG_G = H("B98A4E"), H("DDB878"), H("7A5228"); KIZ, KIZ_G = H("8E2F24"), H("571A17"); MUR = H("1E1A1C"); KEM = H("E4D3AE"); BAM, BAM_G, BOG = H("8A7A3E"), H("5C4E26"), H("C2AE6A"); GEC = H("1F2126"); IP = H("6B5A44"); SAF = H("D8941F")


def gurultu(rs, sekil, kaba):
    a = rs.random((max(2, int(sekil[0] / kaba[0]) + 2), max(2, int(sekil[1] / kaba[1]) + 2))); b = zoom(a, (sekil[0] / a.shape[0], sekil[1] / a.shape[1]), order=3)[:sekil[0], :sekil[1]]; return (b - b.min()) / np.ptp(b)


def kagit(rs, na, nr, tel):
    """yağlı kâğıt boyası (ızgara köşesi başına): lif, yağ lekesi, kat izi, kenar yanığı"""
    lif = gurultu(rs, (na, nr), (1.6, 9)); leke = gurultu(rs, (na, nr), (15, 11)); s = np.linspace(0, 1, nr)[None]; c = KAG + (KAG_A - KAG) * (.75 * lif[..., None])
    c = c + (KAG_G - c) * (.62 * ss(.60, .78, leke))[..., None]; halka = np.exp(-((leke - .60) / .025) ** 2); c = c + (KAG_G - c) * (.45 * halka)[..., None]           # lekenin koyu kıyısı
    c = c + (KAG_G * .8 - c) * (.55 * ss(.80, 1, s + .10 * lif))[..., None]; return c * (1 - .16 * np.abs(np.sin(tel * np.pi))[:, None, None] ** 6)


def levha_c(G, ad, P, D, kal, dis, ic, w):
    """köşe başına boyalı kâğıt levha; dış yüz `dis`, iç yüz `ic` renk dizisi"""
    na, nr = P.shape[:2]; m = na * nr; vv, ff = Y.levha(P, kal); s = ((vv[:m] - vv[m:2 * m]) * D).sum() > 0; i_ = np.arange(m).reshape(na, nr); L = np.concatenate([i_[:, 0], i_[-1, 1:], i_[-2::-1, -1], i_[0, -2:0:-1]]); d_, k_ = dis.reshape(-1, 3), ic.reshape(-1, 3); kenar = np.tile(KEM * .8, (len(vv) - 2 * m, 1))
    G.T.ekle(ad, vv, ff, np.r_[d_ if s else k_, k_ if s else d_, kenar], np.r_[w, w, w[np.resize(L, len(vv) - 2 * m)]]); return vv


def goz(u, w, C):
    """açık göz: üst kapak ağır, iris safran, dikey yırtık bebek, kapak altında kirpik yerine mürekkep akıntısı"""
    ust, altk = .60 * np.sqrt(np.clip(1 - u ** 2, 0, 1)) ** 1.5, -.42 * np.sqrt(np.clip(1 - u ** 2, 0, 1)) ** 1.3; ic = np.minimum(ust - w, w - altk); r = np.hypot(u - .02, w - .06); C = C.copy()
    ak = (np.abs(u) < 1.02) & (w < altk + .05) & (w > altk - .34 * np.clip(np.sin(u * 17 + 1) * .6 + .45, 0, 1)); C[ak] = MUR; C[(ic > -.11) & (np.abs(u) < 1.10)] = MUR; g = ic > 0; C[g] = KEM; C[g & (r < .46)] = MUR; q = g & (r < .40); C[q] = (SAF + (KIZ - SAF) * np.clip(r / .40 + .25 * np.sin(np.arctan2(w - .06, u - .02) * 15), 0, 1)[..., None])[q]
    C[g & (np.abs(u - .02) < .10 * np.sqrt(np.clip(1 - ((w - .06) / .34) ** 2, 0, 1)))] = MUR; C[g & (np.hypot(u + .13, w - .22) < .065)] = KEM; k = (np.abs(w - ust - .17 + .05 * u) < .055 * (1 - u ** 2).clip(0)) & (np.abs(u) < .95); C[k] = MUR; return C


def semsiye(G):
    o, T, j = G.o, G.T, G.j; rs = np.random.default_rng(7); NT, kb = 13, 14; na, nr = (NT - 1) * kb + 1, 84; A0 = R(.030 * o, G.boyun + .060 * o, j["Neck"][2] - .055 * o); w0 = Y.agirlik_kop(T, (j["Neck"] + R(.03 * o, -.12 * o, -.07 * o))[None], T.v, T.W)[0]
    tel = np.linspace(0, NT - 1, na); dg = np.radians(np.linspace(34, 204, na)); s = np.linspace(0, 1, nr); D = np.stack([np.sin(dg), 0 * dg, np.cos(dg)], 1); fr = tel - np.floor(tel); cok = np.sin(fr * np.pi)
    boyr = .47 + .055 * np.sin(np.linspace(0, np.pi, na)); yir = np.zeros(na); [yir.__setitem__(slice(None), np.maximum(yir, d * np.clip(1 - np.abs(tel - t) / g, 0, 1))) for t, d, g in ((1.55, .16, .30), (4.45, .30, .34), (7.62, .13, .25), (9.40, .36, .42), (11.5, .18, .30))]
    son = 1 - .075 * cok - yir - .018 * rs.random(na); S = son[:, None] * s; yat = boyr[:, None] * (np.sin(S * 1.32) / np.sin(1.32)) * .93; dus = .015 + .50 * S ** 2.1 + .10 * S - .030 * (cok * 1.0)[:, None] * np.sin(S * np.pi) * -1; P = A0 + D[:, None] * (yat * o)[..., None]; P[..., 1] = A0[1] - dus * o; P[..., 1] = P[..., 1] + (.05 * (1 - np.cos(dg - np.radians(100)))[:, None] * S * -1) * o
    N = nrm((np.repeat(D, nr, 0) * .7 + UP * .7)); C = kagit(rs, na, nr, tel); ya = lambda t0, t1, a, b, r: (tel[:, None] > t0) & (tel[:, None] < t1) & (S > a) & (S < b); 
    for t0, t1, a, b, r in ((2.1, 2.9, .55, .78, KIZ), (10.1, 10.9, .30, .52, KEM * .85), (5.1, 5.9, .84, .95, KIZ_G)):                               # yamalar: kenarında kaba dikiş
        m = ya(t0, t1, a, b, r); C[m] = C[m] * .25 + r * .75; k = m & ~ya(t0 + .10, t1 - .10, a + .025, b - .025, r) & (np.sin(tel[:, None] * 42 + S * 95) > 0); C[k] = MUR
    ku = (S < .13); C[ku] = KIZ; C[(S > .13) & (S < .15)] = MUR; C = goz((tel[:, None] - 7.9) / 3.3, -(S - .56) / .33, C); C = np.stack([gaussian_filter(C[..., q], .8) for q in range(3)], -1); ic = kagit(np.random.default_rng(3), na, nr, tel) * .62
    w = np.repeat(w0[None], na * nr, 0); levha_c(G, "semsiye", P, N, .0030 * o, C, ic, w); G.hedef["semsiye"] = 34000; th = np.linspace(0, 2 * np.pi, 7, endpoint=False)
    for k in range(NT):                                                                                                                            # bambu teller: boğumlu, ucu kâğıttan taşar
        i = k * kb; tas = .050 + .045 * rs.random(); q = P[i]; u = nrm((q[-1] - q[-6])[None])[0]; L = np.r_[q[::3], q[-1][None] + u * np.linspace(.3, 1, 4)[:, None] * tas * o]; L = L + (UP * .6 + D[i] * .5) * .0040 * o; t = np.gradient(L, axis=0); b = nrm(np.cross(t, np.tile(np.cross(UP, D[i]), (len(L), 1)))); a = np.tile(np.cross(UP, D[i]), (len(L), 1)); bog = (np.arange(len(L)) % 7 == 3); r = (.0050 + .0018 * bog) * o
        vv, ff, _ = Y.supur(L, b, a, np.array([np.c_[np.cos(th), np.sin(th)] * x for x in r]), False); c = np.repeat(np.where(bog[:, None], BOG, BAM + (BAM_G - BAM) * rs.random((len(L), 1))), 7, 0); c = np.r_[c, np.tile(BAM_G, (max(0, len(vv) - len(c)), 1))][:len(vv)]; G.T.ekle("tel", vv, ff, c, np.repeat(w0[None], len(vv), 0))
    b = Y.kutu(A0 + UP * .006 * o, X1, R(0, 0, 1), UP, .020 * o, .020 * o, .016 * o, .009 * o); G.T.ekle("tel", b[0], b[1], BAM_G, np.repeat(w0[None], len(b[0]), 0)); G.hedef["tel"] = 6000


def govde(G):
    """çapraz kâğıt sargı: sol omuzdan sağ koltuk altına iner, sağ omuz açık; katları gerçek basamak"""
    o, T, j = G.o, G.T, G.j; nz, ny = j["Neck"][2], G.boyun; alt = G.belY - .070 * o; B = T.govde_boru(alt - .05, G.belY + .16 * o, lambda y, A: .009 * o, sark=.06); rs = np.random.default_rng(5)
    v, f = K.sdf_ag(lambda p: Y.smin(T.Y.isaretli(p, 8)[0] - .0100 * o, T.boru_uzak(p, B), .010), [-.30, alt - .05, -.30], [.30, 1.46 * o, .34], h=.0070, yum=1.2, duz=4); v, f = K.kes(v, f, v[:, 1] - alt); v, f = K.kes(v, f, (ny - .150 * o + .62 * (v[:, 0] + .02 * o)) - v[:, 1]); v, f = K.kes(v, f, ny - .012 * o - .30 * (v[:, 2] - nz) - v[:, 1]); a = j["LeftUpperArm"]; v, f = K.kes(v, f, a[0] + .020 * o - v[:, 0])
    v, f = K.en_buyuk(v, f); v = K.kenar_duz(v, f, sig=.006); n = K.normaller(v, f); q = (v[:, 1] - .55 * v[:, 0] * np.sign(v[:, 2] - nz + .001)) / (.046 * o); fr = q - np.floor(q); v = v + n * ((.0062 * (1 - fr)) * o)[:, None]; W = K.agirlik(v, f, T.Y, T.W, 24); V2, F2, src, ast = K.cift_yuz(v, f, .0036 * o, 1.3)
    lif = .5 + .5 * np.sin(v[:, 0] * 300 + 9 * np.sin(v[:, 1] * 40)) * np.sin(v[:, 1] * 210 + v[:, 2] * 160); le = .5 + .5 * np.sin(v[:, 0] * 23 + 2 * np.sin(v[:, 1] * 19)) * np.sin(v[:, 1] * 27 + v[:, 2] * 21); c = KEM + (KAG_A - KEM) * (.55 * lif)[:, None]; c = c + (KAG - c) * (.8 * ss(.62, .85, le))[:, None]; c = c + (KAG_G - c) * (.75 * ss(.80, 1, fr))[:, None]; kz = (np.floor(q).astype(int) % 5 == 2); c[kz] = c[kz] * .30 + KIZ * .70
    G.T.ekle("sargi_govde", V2, F2, np.where((ast > .6)[:, None], KAG_G, c[src]), W[src]); G.hedef["sargi_govde"] = 8000; G.carp.append((v, f)); G.yuzey(v, f, W); G._kum = (v, f); return v, f, W


def etek(G):
    """yalnız sol bacakta: üst üste iki kat uzun yırtık kâğıt"""
    o, T, j = G.o, G.T, G.j; cz = j["Hips"][2]; Yp = K.Yuzey(G.pant[0], G.pant[3].f); ust = G.belY - .040 * o
    for kat, (g0, g1, b0, b1, ac) in enumerate(((18, 176, .52, .70, .010), (34, 128, .26, .40, .020))):
        rs = np.random.default_rng(20 + kat); na, nr = 120, 64; dg = np.linspace(g0, g1, na); a = np.radians(dg); s = np.linspace(0, 1, nr); D = np.stack([np.sin(a), 0 * a, np.cos(a)], 1); O = np.c_[0 * a, 0 * a, np.full(na, cz)]; boy = b0 + (b1 - b0) * np.linspace(0, 1, na) + .020 * np.sin(dg * .9) + .014 * rs.random(na)
        for x, d, g in ((g0 + (g1 - g0) * .30, .17, 7), (g0 + (g1 - g0) * .62, .24, 8), (g0 + (g1 - g0) * .86, .11, 5)): boy = boy - d * np.clip(1 - np.abs(dg - x) / g, 0, 1)
        y = ust - boy[:, None] * o * s; r = np.zeros((na, nr))
        for k in range(nr): t = Yp.isin(O + D * .5 + UP * y[:, k:k + 1], -D, .5)[0]; r[:, k] = np.where(np.isfinite(t), .5 - t, 0)
        r = np.maximum.accumulate(r, 1); r = gaussian_filter(np.maximum(r, gaussian_filter1d(r, 6, axis=0, mode="nearest")), (4, 2), mode="nearest") + (ac + .030 * s + .010 * np.abs(np.sin(np.radians(dg * 7)))[:, None] * s) * o; P = O[:, None] + D[:, None] * r[..., None]; P[..., 1] = y
        C = kagit(rs, na, nr, dg / 25.7); kv = (np.abs(np.sin(s * 11)) > .985)[None] & np.ones((na, 1), bool); C[kv] *= .72
        if kat == 0: m = (s[None] * boy[:, None] > (boy.min() * .72 + .03 * np.sin(dg * .35))[:, None]); C[m] = C[m] * .35 + KIZ_G * .65
        w = K.agirlik(P.reshape(-1, 3), K.izgara_yuz(na, nr), T.Y, T.W, 50); w[:, G.kolI] = 0; w = w / w.sum(1, keepdims=True); levha_c(G, "palto", P, np.repeat(D, nr, 0), .0030 * o, C, np.broadcast_to(KAG_G * .8, C.shape), w)
    G.hedef["palto"] = 11000


def ipler(G, v, f, W):
    """kemer yerine iki kez dolanmış, eğik duran burgulu ip"""
    o = G.o; G.yuzey(v, f, W); u4 = None
    for dy, eg in ((-.018, .10), (-.040, -.07)):
        P, N = G.halka("ipalt", G.belY + dy * o, .003, .0040 * o, IP); na = len(P); th = np.linspace(0, 2 * np.pi, 8, endpoint=False); pr = np.array([np.c_[np.cos(th), np.sin(th)] * (.0066 * o * (1 + .22 * np.cos(2 * th + x)))[:, None] for x in np.arange(na) * 2 * np.pi * max(1, na // 6) / na]); vv, ff, _ = Y.supur(P + N * .008 * o + UP * (eg * P[:, :1] * .35), N, np.tile(UP, (na, 1)), pr, True); G.giy("ip", vv, ff, IP)
    G.hedef.update(ip=3600, ipalt=200)


def ten(G):
    """çıplak kollar ve sağ omuz: içliğin yerine bedenin kendi yüzeyi"""
    T, o = G.T, G.o; T.parca[:] = [q for q in T.parca if not q["ad"].startswith("ic")]; t = np.where(T.v[:, 0] > 0, T.kol_t(T.v, "Left")[0], T.kol_t(T.v, "Right")[0]); y = T.v[:, 1]; v, f, W, n = K.kes(T.v, T.f, np.where(T.kolW > .5, (1.99 - t) * .2, np.minimum(G.boyun + .055 - y, y - G.belY - .04 * o)), T.W, T.n); T.ekle("ten", v + nrm(n) * .0004, f, TEN, W, nrm(n))


def ss_karakasa(G):
    dar.tak(G, pay=(.0070, .0110, .0110, .0095, .0080)); G.alt(TEN if G.g == "m" else GEC, GEC, kol=0 if G.g == "m" else 1.95, sargi=None, pa=.10, bol=.004, yaka=.004)
    if G.g == "m": ten(G)
    G.kol_sargi(KEM * .9, 1.05, 1.95, 10, ("Left",)); v, f, W = govde(G); etek(G); ipler(G, v, f, W); semsiye(G)


if __name__ == "__main__":
    g = sys.argv[1]; os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); G = Kn("ss_karakasa", g); G.g = g; ss_karakasa(G); G.yaz("ss_karakasa", "ozgun"); print("BITTI", g)
