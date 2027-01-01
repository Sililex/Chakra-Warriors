"""ss_fuji_obi: Fujikage Shōzoku (yalnız kadın) — 2026-12-28. ÖZGÜN TASARIM: alacakaranlık gözcüsü. Yapı aynı: kolsuz dik yakalı üst, geniş kuşak + düğüm, ayrı kolluk, diz altı pantolon.
  - patlıcan moru düz üst, omuzdan yana inen tek kapanış çizgisi, sırtta ince hilal monu; kül rengi geniş obi, koyu kordon; SÜS YOK
  - ninja takımı: kömür kolluk + bilek sargısı, uylukta kunai kılıfı, kese, baldır sargısı, sandalet
python y_ss_fuji_obi.py f"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kanon_k import *
import dar
from y_ss_kabuk_cocuk import ton
from y_set_shakunetsu import ekle_kat, omuz_ten
from scipy.ndimage import gaussian_filter

H = K.hexc
PAT, PAT_A, PAT_G = H("423C66"), H("5A5480"), H("26223E"); KUL, KUL_A, KUL_G = H("A9AABD"), H("C6C8D6"), H("74768A"); KOM, KOM_A, KOM_G = H("25272F"), H("3A3D48"), H("14151A"); SARGI_ = H("CFC8B8")


def hilal(u, w):
    """ince yatık hilal, altında tek çiy damlası"""
    d = np.maximum(np.hypot(u, w - .12) - .80, .70 - np.hypot(u - .16, w - .42)); return np.minimum(d, np.hypot(u - .06, w + .02) - .13)


def ust(G):
    """kolsuz dik yakalı üst; etek ucu obinin altından çıkar, yanları kısa yırtmaçlı"""
    o, T, j = G.o, G.T, G.j; nz, cz = j["Neck"][2], j["Hips"][2]; et, yk, ky = G.kalca - .085 * o, G.boyun + .046 * o, G.kalca - .005 * o
    B = T.govde_boru(et - .05, G.belY + .08 * o, lambda y, A: (.017 + .024 * ss(G.belY, et, y)) * o, sark=.05)
    def alan(p): y_ = ss(G.boyun - .03 * o, G.boyun + .02 * o, p[:, 1]); d = T.Y.isaretli(p, 8)[0] - (.0145 - .0030 * y_) * o; return Y.smin(np.where(p[:, 1] < G.kalca - .02 * o, np.maximum(d, .02), d), T.boru_uzak(p, B), .012)
    v, f = K.sdf_ag(alan, [-.32, et - .05, -.34], [.32, yk + .05, .36], h=.0086, yum=1.4, duz=5); yaka = lambda v: yk - v[:, 1] - .30 * (v[:, 2] - nz)
    kol = lambda v: np.where(v[:, 1] > G.belY + .03 * o, np.interp(v[:, 1], [G.boyun - .30 * o, G.boyun - .20 * o, G.boyun - .12 * o, G.boyun - .03 * o], np.array([.240, .172, .146, .150]) * o) - np.abs(v[:, 0]), .05); yir = lambda v: np.where(v[:, 1] < ky + .02, np.abs(v[:, 2] - cz) - .28 * np.maximum(ky - v[:, 1], -.02), .05)
    for s in (yaka, lambda v: v[:, 1] - et, kol, yir): v, f = K.kes(v, f, s(v))
    v, f = K.en_buyuk(v, f); v = K.kenar_duz(v, f, sig=.007); v = G.it(v, .0070, 3); n = K.normaller(v, f); a = np.arctan2(v[:, 0], v[:, 2] - cz)
    h = np.sin((v[:, 1] + .55 * np.abs(v[:, 0])) / o * 85) * np.exp(-((v[:, 1] - G.belY - .10 * o) / (.040 * o)) ** 2) + .7 * np.cos(a * 9) * ss(G.kalca, et, v[:, 1]); v = v + n * (h * .0024 * o)[:, None]; W = K.agirlik(v, f, T.Y, T.W, 28); V2, F2, src, ast = K.cift_yuz(v, f, .0046 * o, 1.35)
    c = [V2, F2, np.where((ast > .6)[:, None], PAT_G, ton(h * .5, PAT, PAT_A, PAT_G)[src]), W[src]]; k = (v, f, W, n)
    x_ = v[:, 0] - .020 * o - 1.05 * np.maximum(G.boyun + .010 * o - v[:, 1], 0); on = (v[:, 2] > nz - .01 * o) & (v[:, 1] > G.boyun - .150 * o)      # kapanış: boyundan sol yana inen tek çizgi
    c = ekle_kat(c, [(k, .0090 * o - yaka(v), .0022 * o, KOM), (k, np.where(v[:, 1] > G.belY + .035 * o, .0090 * o - kol(v), -.05), .0022 * o, KOM), (k, .0090 * o - (v[:, 1] - et), .0022 * o, KOM), (k, (np.where(on, .0055 * o - x_, -.05), .0055 * o + x_), .0034 * o, KOM)])
    T.ekle("palto", *c); G.carp.append((v, f)); G.yuzey(v, f, W); m = np.flatnonzero((v[:, 2] < nz) & (np.abs(v[:, 0]) < .012 * o) & (np.abs(v[:, 1] - G.boyun + .130 * o) < .012 * o)); G.desen(v[m[0]], .042, hilal, KUL_A, ad="palto", yuzey=(v, f), pay=.0060, bol=3); G.hedef["palto"] = 9000; return v


def obi(G, U_):
    """geniş düz obi: iki düz sarım, üst sarım çapraz biner; kenarı temiz"""
    o, T, j = G.o, G.T, G.j; cz = j["Hips"][2]; nu, nv = 144, 18; A = np.linspace(-np.pi, np.pi, nu, endpoint=False); s = np.linspace(0, 1, nv); ys = G.belY + (-.056 + .112 * s) * o; qa, qr = np.arctan2(U_[:, 0], U_[:, 2] - cz), np.hypot(U_[:, 0], U_[:, 2] - cz)
    r = np.array([[qr[(np.abs((qa - a + np.pi) % (2 * np.pi) - np.pi) < .08) & (np.abs(U_[:, 1] - y) < .012 * o)].max(initial=0) for y in ys] for a in A]); r = np.where(r > 0, r, np.nanmedian(np.where(r > 0, r, np.nan), 0)); r = gaussian_filter(r, (3, 3), mode=("wrap", "nearest"))
    U, S = np.meshgrid(A, s, indexing="ij"); d = S - .52 - .20 * np.sin(U + .5); bin_ = ss(-.05, .05, d); r = r + (.0062 + .0040 * bin_) * o; P = np.stack([np.sin(U) * r, np.tile(ys, (nu, 1)), cz + np.cos(U) * r], -1).reshape(-1, 3)
    f = K.izgara_yuz(nv, nu, True); f = (f % nu) * nv + f // nu; f = f if (K.normaller(P, f) * (P - R(0, 0, cz)) * R(1, 0, 1)).sum() > 0 else f[:, ::-1]; W = K.agirlik(P, f, T.Y, T.W, 40); V2, F2, src, ast = K.cift_yuz(P, f, .0046 * o, 1.3); golge = -.9 * np.exp(-((d + .07) / .05) ** 2) + .25 * bin_
    T.ekle("kusak", V2, F2, np.where((ast > .2)[:, None], KUL_G, ton(golge.ravel(), KUL, KUL_A, KUL_G)[src]), W[src]); G.hedef["kusak"] = 2800; G.carp.append((P, f)); G.yuzey(P, f, W)


def kol_kilifi(G):
    """omuz altından bileğe inen dar kolluk; üst ağzı bantlı, dirsekte hafif bol"""
    o, T = G.o, G.T; n = nrm(T.n); t0, t1 = .36, 1.63
    for sd in ("Left", "Right"):
        t = T.kol_t(T.v, sd)[0]; v, f, W, q, tt = K.kes(T.v, T.f, np.where((T.v[:, 0] * Y.YON[sd] > .05) & (T.kolW > .35), np.minimum(t - t0, t1 - t) * .25, -1), T.W, n, t[:, None]); tt = tt[:, 0]; v = K.duzle(v + nrm(q) * ((.0080 + .0070 * np.exp(-((tt - 1.0) / .32) ** 2)) * o)[:, None], f, 8); v = K.kenar_duz(v, f, sig=.006); n2 = K.normaller(v, f)
        h = np.sin(tt * 24 + 6 * v[:, 2] / o) * np.exp(-((tt - 1.0) / .28) ** 2); v = v + n2 * (h * .0024 * o)[:, None]; V2, F2, src, ast = K.cift_yuz(v, f, .0040 * o, 1.3); c = [V2, F2, np.where((ast > .6)[:, None], KOM_G, ton(h * .5, KOM, KOM_A, KOM_G)[src]), W[src]]; T.ekle("kolluk", *ekle_kat(c, [((v, f, W, n2), (.085 - (tt - t0)) * .25, .0022 * o, KUL_G)]))
    G.hedef["kolluk"] = 2000


def ss_fuji_obi(G):
    o, T, j = G.o, G.T, G.j; dar.tak(G); pa = G.ay + .60 * (G.diz - G.ay); G.pantolon(KOM, pa, .036, False, False); G.ten_bacak(G.ay + .02 * o, pa + .012 * o); omuz_ten(G); G.kilif(SARGI_, PAT_G); kol_kilifi(G); G.kol_sargi(SARGI_, 1.68, 1.94, 4); G.baldir_sargi(SARGI_, G.ay + .575 * (G.diz - G.ay))
    G.dis(G.kalca - .25 * o, True); G._dn = None; G.yz(); U_ = ust(G); obi(G, U_); G._dn = None; G.yz(); P, N = G.halka("kordon", G.belY - .004 * o, .0110, .0060, PAT_G); p, X_, Z_ = G._yer(P, N, 20); D = p + Z_ * .012 * o
    G.uclar(D, X_, Z_, KUL, boylar=((-1, .150, .16), (1, .195, .05)), en=.0200); vv, ff = Y.kutu(D + Z_ * .006, X_, UP, Z_, .0240 * o, .0200 * o, .0105, .0070); G.giy("dugum", vv, ff, KUL_A); G.bP, G.bN = P, N; G.kese(KOM_A, 150)


if __name__ == "__main__":
    g = sys.argv[1]; os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); G = Kn("ss_fuji_obi", g); ss_fuji_obi(G); G.yaz("ss_fuji_obi", "ozgun"); print("BITTI ss_fuji_obi", g)
