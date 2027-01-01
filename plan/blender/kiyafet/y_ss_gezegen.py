"""ss_gezegen: Hoshi Sukāto v2 (yalnız kadın) — 2026-12-28. ÖZGÜN TASARIM: yıldız gözcüsü kunoichi (hava aynı: kabarık açık bluz + gökyüzü desenli koyu şort).
  - çapraz kapanan ay mavisi bluz, dirsek altında büzülen kabarık kollar, lacivert yaka bandı, yakada file içlik
  - gece laciverti yüksek bel şort, altın takımyıldız deseni
  - ninja takımı: ön kol sargısı, dar kuşak + altın kordon, arkada kese, uylukta kunai kılıfı, baldır sargısı, sandalet
python y_ss_gezegen.py f"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kanon_k import *
import dar
from y_ss_kabuk_cocuk import ton
from scipy.ndimage import gaussian_filter

H = K.hexc
AY, AY_A, AY_G = H("B9C6DC"), H("D3DCEA"), H("8492B0"); GECE, GECE_A, GECE_G = H("20254A"), H("333A68"), H("131730"); ALTIN = H("DDB04C"); SARGI_ = H("CFC8B8"); KOYU = H("1C1C24")


def takim(N, B, r=.135, k=.042):
    """takımyıldız: noktalar + aralarındaki ince çizgiler"""
    N = np.array(N, float)
    def f(u, w):
        d = np.min([np.hypot(u - x, w - y) - r * b for x, y, b in N], 0)
        for i, j in B:
            a, b = N[i, :2], N[j, :2]; e = b - a; t = np.clip(((u - a[0]) * e[0] + (w - a[1]) * e[1]) / (e @ e), 0, 1); d = np.minimum(d, np.hypot(u - a[0] - t * e[0], w - a[1] - t * e[1]) - k)
        return d
    return f


T1 = takim([(-.8, .5, 1.3), (-.35, .15, .9), (.1, .35, 1.5), (.45, -.1, .9), (.85, -.55, 1.2)], [(0, 1), (1, 2), (2, 3), (3, 4)])
T2 = takim([(-.6, -.6, 1.0), (-.1, -.1, 1.5), (-.4, .6, .9), (.6, .25, 1.2)], [(0, 1), (1, 2), (1, 3)])
T3 = takim([(-.75, 0, 1.1), (-.1, .45, 1.0), (.55, .1, 1.5), (.1, -.5, .9)], [(0, 1), (1, 2), (2, 3), (3, 0)])
def isik(u, w): return np.sqrt(np.abs(u) + 1e-4) + np.sqrt(np.abs(w) + 1e-4) - .92                       # dört uçlu ışıltı


def yer(v, cz, a, y, o):
    m = np.abs(v[:, 1] - y) < .010 * o; an = np.degrees(np.arctan2(v[:, 0], v[:, 2] - cz)); m &= np.abs((an - a + 180) % 360 - 180) < 7; i = np.flatnonzero(m); return v[i[np.argmax(np.hypot(v[i, 0], v[i, 2] - cz))]] if len(i) else None


def bluz(G):
    o, T, j = G.o, G.T, G.j; nz, cz, alt = j["Neck"][2], j["Hips"][2], G.belY - .002 * o; KOL = 1.42
    kt = lambda p: np.where(p[:, 0] > 0, T.kol_t(p, "Left")[0], T.kol_t(p, "Right")[0])
    def alan(p):
        t = kt(p); g = ss(.30, .85, t) * ss(KOL + .01, KOL - .26, t) * (np.abs(p[:, 0]) > .12 * o); b = np.exp(-((p[:, 1] - alt - .050 * o) / (.028 * o)) ** 2) * (np.abs(p[:, 0]) < .2 * o); return T.Y.isaretli(p, 8)[0] - (.0135 + .034 * g + .008 * b) * o
    v, f = K.sdf_ag(alan, [-.66, alt - .04, -.34], [.66, 1.45 * o, .36], h=.0092, yum=1.5, duz=6); v, f = K.kes(v, f, np.where(np.abs(v[:, 0]) > .13 * o, KOL - kt(v), .5))
    kap = lambda v: v[:, 0] - (-.020 * o + .42 * (G.boyun - v[:, 1])); V_ = G.boyun - .010 * o - .55 * np.maximum(v[:, 2] - nz, 0) - v[:, 1]; acf = lambda v: np.where(v[:, 2] > nz + .01, np.abs(v[:, 0]) * 1.15 - (v[:, 1] - (G.boyun - .105 * o)) * .62, .05)     # V yaka
    v, f = K.kes(v, f, np.minimum(V_, acf(v))); v, f = K.kes(v, f, np.where(np.abs(v[:, 0]) < .2 * o, v[:, 1] - alt, .05)); v, f = K.en_buyuk(v, f); v = K.kenar_duz(v, f, sig=.007); v = G.it(v, .0070, 3); t = np.where(np.abs(v[:, 0]) > .13 * o, kt(v), 0)
    an = np.arctan2(v[:, 1] - j["LeftLowerArm"][1], v[:, 2] - j["LeftLowerArm"][2]); a = np.arctan2(v[:, 0], v[:, 2] - cz)
    h = np.cos(an * 11) * ss(1.02, 1.32, t) + .7 * np.cos(an * 9 + 1) * ss(.60, .35, t) * ss(.15, .30, t) + np.sin(a * 17) * ss(alt + .085 * o, alt + .02 * o, v[:, 1]) * (t < .1); n = K.normaller(v, f); v = v + n * (h * .0040 * o)[:, None]
    W = K.agirlik(v, f, T.Y, T.W, 30); V2, F2, src, ast = K.cift_yuz(v, f, .0046 * o, 1.35); c = np.where((ast > .6)[:, None], AY_G, (K.komsu(f, len(v)) @ ton(h * .30, AY, AY_A, AY_G))[src]); Wp = W[src]
    on = (v[:, 2] > nz) & (t < .1); sinir_ = np.where(on, .019 * o - acf(v) / 1.3, -.05); s_ = sinir_
    q, qf, qW, qn = K.kes(v, f, s_, W, n); q, qf, qW, qn = K.en_buyuk(q, qf, qW, qn, en_az=.2)[:4]; k0 = len(V2); V2 = np.r_[V2, q + nrm(qn) * .0018 * o]; F2 = np.r_[F2, qf + k0]; c = np.r_[c, np.tile(GECE, (len(q), 1))]; Wp = np.r_[Wp, qW]
    T.ekle("bluz", V2, F2, c, Wp); G.carp.append((v, f)); G.yuzey(v, f, W); G.hedef["bluz"] = 9000


def kusak_(G):
    """bluzun ucunu ve şortun belini birlikte örten kuşak + altın kordon"""
    o, T, j = G.o, G.T, G.j; cz = j["Hips"][2]; nu, nv = 144, 12; A = np.linspace(-np.pi, np.pi, nu, endpoint=False); ys = np.linspace(G.belY - .034 * o, G.belY + .016 * o, nv); Q = np.concatenate([q["v"] for q in T.parca if q["ad"] in ("bluz", "pant")]); Q = Q[(np.abs(Q[:, 0]) < .2 * o) & (Q[:, 1] > ys[0] - .01) & (Q[:, 1] < ys[-1] + .008)]
    qa, qr = np.arctan2(Q[:, 0], Q[:, 2] - cz), np.hypot(Q[:, 0], Q[:, 2] - cz); r = np.array([[qr[(np.abs((qa - a + np.pi) % (2 * np.pi) - np.pi) < .07) & (np.abs(Q[:, 1] - y) < .010 * o)].max(initial=0) for y in ys] for a in A]); r = np.where(r > 0, r, np.nanmedian(np.where(r > 0, r, np.nan), 0)); r = np.maximum(r, r.max(1, keepdims=True) - .006 * o)
    r = gaussian_filter(r, (2.5, 2), mode=("wrap", "nearest")) + .0050 * o; U, V = np.meshgrid(A, ys, indexing="ij"); kat = np.sin(np.linspace(0, 12, nv))[None] * np.ones((nu, 1)); r = r + .0010 * o * kat; P = np.stack([np.sin(U) * r, V, cz + np.cos(U) * r], -1).reshape(-1, 3); f = K.izgara_yuz(nv, nu, True); f = (f % nu) * nv + f // nu
    f = f if (K.normaller(P, f) * (P - R(0, 0, cz)) * R(1, 0, 1)).sum() > 0 else f[:, ::-1]; W = K.agirlik(P, f, T.Y, T.W, 40); V2, F2, src, ast = K.cift_yuz(P, f, .0040 * o, 1.3); T.ekle("kusak", V2, F2, np.where((ast > .2)[:, None], GECE_G, ton(kat.ravel() * .7, GECE, GECE_A, GECE_G)[src]), W[src]); G.hedef["kusak"] = 1800
    G.yuzey(P, f, W); return G.halka("kordon", G.belY - .009 * o, .0085, .0040, ALTIN)


def ss_gezegen(G):
    o, T, j = G.o, G.T, G.j; dar.tak(G); cz = j["Hips"][2]; pa = G.kalca - .125 * o
    G.ic(KOYU, kol=0, yaka=.030); G.pantolon(GECE, pa, 0, False, False); sort = [q for q in T.parca if q["ad"] == "pant"][-1]; G.ten_bacak(G.ay + .02 * o, pa + .012 * o); G.ten_kol(1.30, 1.99)
    e = G.pant; G.pant = (T.v, T.f, T.W, K.Yuzey(T.v, T.f)); G.kilif(SARGI_, KOYU); G.pant = e
    for a, y, boy, sdf, aci in ((-26, G.belY - .085 * o, .052, T1, 0), (34, G.belY - .100 * o, .046, T2, 10), (80, G.kalca - .030 * o, .046, T3, -10), (-80, G.kalca - .035 * o, .046, T2, 20), (142, G.belY - .095 * o, .050, T1, 0), (-145, G.belY - .100 * o, .048, T3, 0),
                                (5, G.kalca - .040 * o, .024, isik, 0), (-52, G.kalca - .060 * o, .020, isik, 0), (56, G.kalca - .070 * o, .020, isik, 0), (160, G.kalca - .060 * o, .022, isik, 0), (-165, G.kalca - .050 * o, .020, isik, 0)):
        p = yer(sort["v"], cz, a, y, o)
        if p is not None: G.desen(p, boy, sdf, ALTIN, ad="baski", yuzey=(sort["v"], sort["f"]), pay=.0030, aci=aci, bol=3)
    G.kol_sargi(SARGI_, 1.36, 1.93, 9); G.dis(G.kalca - .25 * o, True); G._dn = None; G.yz(); bluz(G); G._dn = None; G.yz()
    P, N = kusak_(G); p, X_, Z_ = G._yer(P, N, -38); G.uclar(p + Z_ * .005 * o, X_, Z_, ALTIN, boylar=((-1, .085, .14), (1, .115, .06)), en=.0075); G.bP, G.bN = P, N; G.kese(KOYU * 1.5, 160)
    G.baldir_sargi(SARGI_, G.ay + .62 * (G.diz - G.ay)); G.hedef.update({"baski": 900})


if __name__ == "__main__":
    g = sys.argv[1]; os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); G = Kn("ss_gezegen", g); ss_gezegen(G); G.yaz("ss_gezegen", "ozgun"); print("BITTI ss_gezegen", g)
