"""set_yu_osa: Yu no Osa Haori (erkek + kadın) — 2026-12-28 BAŞTAN. ÖZGÜN TASARIM: kaplıca köyünün lideri.
  - diz altına inen, önü açık sedir rengi haori: krem düz yaka şeridi, göğüste örgü kordon, lacivert astar, sırtta kaplıca işareti; SÜS / PUANTİYE YOK
  - altında çapraz yakalı lacivert kısa kosode (krem iç yaka), çam yeşili obi + kordon, dar koyu pantolon
  - ninja takımı: ön kol sargısı, obide mühür tomarı + kese, baldır sargısı, sandalet
python y_set_yu_osa.py <m|f>"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kanon_k import *
import dar
from scipy.spatial import cKDTree
from y_ss_kabuk_cocuk import ton
from y_set_shakunetsu import ekle_kat

H = K.hexc
SED, SED_A, SED_G = H("644534"), H("7E5C48"), H("3E2A20"); LAC, LAC_A, LAC_G = H("27324E"), H("3A4868"), H("161D30"); KREM, KREM_G = H("DDD3BC"), H("A89D86"); CAM, CAM_G = H("4C7369"), H("2F4A43"); PANT = H("22242C"); SARGI_ = H("CFC8B8"); TAHTA = H("5A3B28")


def kaplica(u, w):
    """kaplıca işareti: üç buhar kıvrımı + altta açık çanak"""
    d = np.full(np.shape(u), 9.0)
    for x, a, b in ((-.42, -.18, .66), (0, -.26, .92), (.42, -.18, .66)): m, h = (a + b) / 2, (b - a) / 2; d = np.minimum(d, np.hypot(np.abs(u - x - .10 * np.sin((w - a) * 5.2)), np.maximum(np.abs(w - m) - h, 0)) - .078)
    r = np.hypot(u, (w + .12) * 1.25); return np.minimum(d, np.maximum(np.abs(r - .80) - .085, w + .30))


def ortak(G):
    o, T, j = G.o, G.T, G.j; kt = lambda p: np.where(p[:, 0] > 0, T.kol_t(p, "Left")[0], T.kol_t(p, "Right")[0])
    kolda = lambda v: (np.abs(v[:, 0]) > .13 * o) & ((v[:, 1] > G.belY + .035 * o) | (np.abs(v[:, 0]) > .22 * o + .5 * np.maximum(G.belY - v[:, 1], 0)))
    def agiz(v, KOL):                                                                                  # kol ağzı: ön kol eksenine dik düz kesim (baş parmak geride kaldığı için kol_t yetmiyor)
        s = np.full(len(v), .5)
        for sd in ("Left", "Right"): a, b = j[sd + "LowerArm"], j[sd + "Hand"]; e = b - a; s = np.where(v[:, 0] * Y.YON[sd] > .25 * o, (KOL - 1.0) - (v - a) @ e / (e @ e), s)
        return s
    return kt, kolda, agiz


def kosode(G):
    o, T, j = G.o, G.T, G.j; nz, cz = j["Neck"][2], j["Hips"][2]; et, ky = G.kalca - .120 * o, G.kalca - .015 * o; B = T.govde_boru(et - .05, G.belY + .10 * o, lambda y, A: (.010 + .008 * ss(G.belY, et, y)) * o, sark=.05)
    def alan(p): d = T.Y.isaretli(p, 8)[0] - .0115 * o; return Y.smin(np.where(p[:, 1] < G.kalca - .02 * o, np.maximum(d, .02), d), T.boru_uzak(p, B), .010)
    v, f = K.sdf_ag(alan, [-.30, et - .05, -.34], [.30, 1.47 * o, .36], h=.0086, yum=1.4, duz=5)
    for s in (lambda v: G.boyun + .014 * o - .46 * (v[:, 2] - nz) - v[:, 1], lambda v: v[:, 1] - et, lambda v: np.where(v[:, 1] > G.belY + .04 * o, .165 * o - np.abs(v[:, 0]), .05), lambda v: np.where((v[:, 1] < ky + .02) & (v[:, 2] > cz), np.abs(v[:, 0] - .035 * o) - .30 * np.maximum(ky - v[:, 1], -.02), .05)): v, f = K.kes(v, f, s(v))
    v, f = K.en_buyuk(v, f); v = K.kenar_duz(v, f, sig=.007); v = G.it(v, .0058, 3); n = K.normaller(v, f); g = ss(G.kalca + .02 * o, G.kalca - .10 * o, v[:, 1])[:, None]; W = K.agirlik(v, f, T.Y, T.W, 30) * (1 - g) + K.agirlik(v, f, T.Y, T.W, 160) * g; h = .7 * np.cos(np.arctan2(v[:, 0], v[:, 2] - cz) * 8) * ss(G.kalca, et, v[:, 1]); v = v + n * (h * .0020 * o)[:, None]
    V2, F2, src, ast = K.cift_yuz(v, f, .0040 * o, 1.35); c = [V2, F2, np.where((ast > .6)[:, None], LAC_G, ton(h * .5, LAC, LAC_A, LAC_G)[src]), W[src]]; k = (v, f, W, n); on = (v[:, 2] > nz - .025 * o) & (v[:, 1] > G.belY + .024 * o); ek = .46 * np.maximum(G.boyun - v[:, 1], 0); k1, k2 = v[:, 0] + .058 * o - ek, -v[:, 0] + .058 * o - ek
    bant = lambda d, a, b, m=9.: (np.where(on, np.minimum(b * o - d, m), -.05), d - a * o); T.ekle("palto", *ekle_kat(c, [(k, bant(k2, -.018, .018, k1), .0014 * o, KREM), (k, bant(k2, -.005, .019, k1), .0026 * o, LAC_A), (k, bant(k1, -.018, .018), .0038 * o, KREM), (k, bant(k1, -.005, .019), .0050 * o, LAC_A)])); G.carp.append((v, f)); G.yuzey(v, f, W)


def haori(G):
    o, T, j = G.o, G.T, G.j; nz, cz, KOL = j["Neck"][2], j["Hips"][2], 1.44; et = G.ay + .84 * (G.diz - G.ay); kt, kolda, agiz = ortak(G)
    B = T.govde_boru(et - .05, G.belY + .12 * o, lambda y, A: (.037 + (.046 + .012 * (np.cos(A) < 0)) * ss(G.kalca + .02 * o, et, y)) * o, sark=.05)
    def alan(p):
        t = kt(p); ko = (np.abs(p[:, 0]) > .12 * o) * ((p[:, 1] > G.belY + .035 * o) | (np.abs(p[:, 0]) > .22 * o)); g = ss(.35, KOL, t) * ko; d = T.Y.isaretli(p, 8)[0] - (.0270 + .044 * g) * o
        return Y.smin(np.where((p[:, 1] < G.kalca - .02 * o) & (np.abs(p[:, 0]) < .22 * o + .5 * np.maximum(G.belY - p[:, 1], 0)), np.maximum(d, .02), d), T.boru_uzak(p, B), .012)
    v, f = K.sdf_ag(alan, [-.72, et - .05, -.42], [.72, 1.48 * o, .44], h=.0098, yum=1.5, duz=6)
    acik = lambda v: np.where((v[:, 2] > nz - .01 * o) & ~kolda(v), np.abs(v[:, 0]) - (.052 + .020 * ss(G.boyun, G.belY, v[:, 1])) * o - .05 * np.maximum(G.belY - v[:, 1], 0), .20); boy = lambda v: G.boyun + .010 * o - .30 * (v[:, 2] - nz) - v[:, 1]
    for s in (boy, lambda v: np.where(kolda(v), agiz(v, KOL), .5), lambda v: np.where(kolda(v), .05, v[:, 1] - et), acik): v, f = K.kes(v, f, s(v))
    v, f = K.en_buyuk(v, f); v = K.kenar_duz(v, f, sig=.008); v = G.it(v, .0085, 3); n = K.normaller(v, f); kd = kolda(v); t = np.where(kd, kt(v), 0); a = np.arctan2(v[:, 0], v[:, 2] - cz)
    h = np.cos(a * 8 + .6 * np.sin(a * 3)) * ss(G.belY, et, v[:, 1]) * ~kd + .7 * np.sin(t * 15 + 5 * v[:, 2] / o) * ss(.4, .8, t); v = v + n * (h * .0034 * o)[:, None]; g = (ss(G.kalca + .02 * o, G.kalca - .10 * o, v[:, 1]) * ~kd)[:, None]; W = K.agirlik(v, f, T.Y, T.W, 30) * (1 - g) + K.agirlik(v, f, T.Y, T.W, 160) * g
    V2, F2, src, ast = K.cift_yuz(v, f, .0052 * o, 1.35); c = [V2, F2, np.where((ast > .6)[:, None], LAC, ton(h * .5, SED, SED_A, SED_G)[src]), W[src]]; k = (v, f, W, n); l = np.unique(np.concatenate([np.asarray(x) for x in K.donguler(f)])); l = l[~kolda(v[l]) & (v[l, 1] > et + .02 * o)]; q = cKDTree(v[l]).query(v)[0]; q = K.komsu(f, len(v)) @ q      # yaka şeridi: kenara gerçek uzaklık (omuzda yayılmasın)
    c = ekle_kat(c, [(k, np.where(kd, -.05, .012 * o - (v[:, 1] - et)), .0022 * o, SED_G), (k, np.where(kd & (t > .5), -.05, .025 * o - q), .0034 * o, KREM), (k, np.where(kd, .012 * o - agiz(v, KOL) * .24 * o, -.05), .0022 * o, SED_G)])
    T.ekle("palto", *c); G.carp.append((v, f)); G.yuzey(v, f, W); m = np.flatnonzero((v[:, 2] < nz) & (np.abs(v[:, 0]) < .013 * o) & (np.abs(v[:, 1] - G.boyun + .150 * o) < .013 * o)); G.desen(v[m[0]], .062, kaplica, KREM, ad="palto", yuzey=(v, f), pay=.0062, bol=3); G.hedef["palto"] = 15000; return v


def boru(Q, r, n=9):
    """eğri boyunca kapalı uçlu yuvarlak kordon"""
    Q = np.asarray(Q, float); t = nrm(np.gradient(Q, axis=0)); a = nrm(np.cross(t, R(.13, .21, 1.0) + 0 * t)); b = np.cross(t, a); th = np.linspace(0, 2 * np.pi, n)[:-1]; s = n - 1; Q = np.r_[Q[:1], Q, Q[-1:]]; a = np.r_[a[:1], a, a[-1:]]; b = np.r_[b[:1], b, b[-1:]]; rr = np.r_[1e-4, np.full(len(Q) - 2, r), 1e-4]
    V = np.concatenate([q + (np.outer(np.cos(th), x) + np.outer(np.sin(th), y)) * z for q, x, y, z in zip(Q, a, b, rr)]); f = np.array([k for i in range(len(Q) - 1) for m in range(s) for k in ((i * s + m, (i + 1) * s + m, i * s + (m + 1) % s), (i * s + (m + 1) % s, (i + 1) * s + m, (i + 1) * s + (m + 1) % s))])
    M = np.repeat(Q, s, 0); return V, f if ((V[f].mean(1) - M[f].mean(1)) * np.cross(V[f[:, 1]] - V[f[:, 0]], V[f[:, 2]] - V[f[:, 0]])).sum() > 0 else f[:, ::-1]


def gogus_kordon(G, v):
    """haoriyi göğüste tutan örgü kordon: iki yandan sarkıp ortada düğümlenir"""
    o = G.o; y = G.boyun - .175 * o; m = (np.abs(v[:, 1] - y) < .012 * o) & (v[:, 2] > 0) & (np.abs(v[:, 0]) < .13 * o); p = v[m]; L, S = p[p[:, 0] > 0], p[p[:, 0] < 0]; L, S = L[np.argmin(L[:, 0])] + R(.006, 0, .008) * o, S[np.argmax(S[:, 0])] + R(-.006, 0, .008) * o; z = max(L[2], S[2], G.kv[(np.abs(G.kv[:, 1] - y) < .03) & (np.abs(G.kv[:, 0]) < .02)][:, 2].max(initial=0)) + .010 * o; D = R(0, y - .022 * o, z)
    for A_ in (L, S): u = np.linspace(0, 1, 9)[:, None]; G.giy("kordon", *boru(A_ * (1 - u) + D * u - UP * .008 * o * np.sin(np.pi * u), .0042 * o), KREM)
    G.giy("dugum", *Y.kutu(D, R(1, 0, 0), UP, R(0, 0, 1), .0095 * o, .0085 * o, .0070 * o, .004), KREM)
    for sx, L_ in ((-1, .050), (1, .062)): u = np.linspace(0, 1, 7)[:, None]; G.giy("kordon", *boru(D - UP * L_ * o * u + R(sx * .010, 0, 0) * o * u, .0040 * o), KREM_G)
    G.hedef.update(kordon=150, dugum=120)


def set_yu_osa(G):
    o, T, j = G.o, G.T, G.j; dar.tak(G); pa = G.ay + .60 * (G.diz - G.ay); G.ic(LAC_G, kol=.36, yaka=.012); G.pantolon(PANT, pa, .008, False, False); G.ten_bacak(G.ay + .02 * o, pa + .012 * o); G.ten_kol(.95, 1.99); G.kol_sargi(SARGI_, 1.24, 1.93, 10); G.baldir_sargi(SARGI_, G.ay + .575 * (G.diz - G.ay))
    G.dis(G.kalca - .25 * o, True); G._dn = None; G.yz(); kosode(G); G._dn = None; G.yz(); G.halka("obi", G.belY + .002 * o, .078, .0080, CAM); P, N = G.halka("kemeri", G.belY + .002 * o, .0100, .0112, KREM_G); p, X_, Z_ = G._yer(P, N, -14); q = p + Z_ * .0120 * o + UP * .004 * o
    G.giy("tomar", *boru([q - UP * .034 * o + X_ * .006 * o, q, q + UP * .044 * o - X_ * .006 * o], .0105 * o, 13), KREM); G.giy("tomar", *boru([q - UP * .004 * o, q + UP * .004 * o], .0120 * o, 13), CAM_G); G.hedef["tomar"] = 200
    ic = np.concatenate([c[0] for c in G.carp[-3:]]); G._dn = None; G.yz(); G.kv0 = ic; v = haori(G); G._dn = None; G.yz(); gogus_kordon(G, v)


if __name__ == "__main__":
    g = sys.argv[1]; os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); G = Kn("set_yu_osa", g); set_yu_osa(G); G.yaz("set_yu_osa", "ozgun"); print("BITTI set_yu_osa", g)
