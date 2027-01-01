"""ss_sumire_koshimaki: Sumire Koshimaki (yalnız kadın) — 2026-12-28, BAŞTAN, ÖZGÜN TASARIM (eski çizim / eski model kullanılmaz).
  - belde biten menekşe kısa ceket: çapraz düz siyah yaka, dirsek boyu kol; geniş siyah obi + leylak kordon
  - asimetrik sarma bel örtüsü: sol uyluktan açılır, önü kısa arkası uzun, tek düz koyu kenar
  - dar kömür pantolon, siyah kolluk, baldır sargısı, sandalet
python y_ss_sumire_koshimaki.py f"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kanon_k import *
import dar
from y_ss_kabuk_cocuk import ton
from y_set_shakunetsu import ekle_kat

H = K.hexc
MEN, MEN_A, MEN_G = H("4F4378"), H("62558E"), H("30294D"); SIYAH, SIYAH_G = H("1D1E23"), H("111216"); KOMUR_, LEYLAK = H("262932"), H("A99BC8"); SARGI_ = H("CFC8B8")


def ceket(G):
    o, T, j = G.o, G.T, G.j; nz, cz, KOL = j["Neck"][2], j["Hips"][2], 1.02; et, yk = G.belY - .020 * o, G.boyun + .024 * o
    kt = lambda p: np.where(p[:, 0] > 0, T.kol_t(p, "Left")[0], T.kol_t(p, "Right")[0]); kolda = lambda v: (np.abs(v[:, 0]) > .13 * o) & ((v[:, 1] > G.belY + .035 * o) | (np.abs(v[:, 0]) > .20 * o + .5 * np.maximum(G.belY - v[:, 1], 0)))
    B = T.govde_boru(et - .05, G.belY + .10 * o, lambda y, A: .014 * o, sark=.05)
    def alan(p):
        g = ss(.30, KOL, kt(p)) * (np.abs(p[:, 0]) > .12 * o) * (p[:, 1] > G.belY + .035 * o); y_ = ss(G.boyun - .03 * o, G.boyun + .015 * o, p[:, 1])
        return Y.smin(T.Y.isaretli(p, 8)[0] - (.0145 + .0140 * g - .0045 * y_) * o, T.boru_uzak(p, B), .012)
    v, f = K.sdf_ag(alan, [-.60, et - .05, -.34], [.60, yk + .05, .36], h=.0088, yum=1.4, duz=5); ust = lambda v: yk - v[:, 1] - .38 * (v[:, 2] - nz)
    for s in (ust, lambda v: np.where(kolda(v), KOL - kt(v), .5), lambda v: np.where(kolda(v), .05, v[:, 1] - et)): v, f = K.kes(v, f, s(v))
    v, f = K.en_buyuk(v, f); v = K.kenar_duz(v, f, sig=.007); v = G.it(v, .0076, 3); n = K.normaller(v, f); kd = kolda(v); t = np.where(kd, kt(v), 0)
    h = np.sin(t * 18 + 4 * v[:, 2] / o) * ss(.45, .8, t); v = v + n * (h * .0020 * o)[:, None]; W = K.agirlik(v, f, T.Y, T.W, 30); V2, F2, src, ast = K.cift_yuz(v, f, .0048 * o, 1.35)
    c = [V2, F2, np.where((ast > .6)[:, None], MEN_G, ton(h * .16, MEN, MEN_A, MEN_G)[src]), W[src]]; k = (v, f, W, n)
    on = (v[:, 2] > nz - .025 * o) & ~kd; ek = .42 * np.maximum(G.boyun - v[:, 1], 0); k1, k2 = v[:, 0] + .050 * o - ek, -v[:, 0] + .050 * o - ek; en = .0150 * o
    c = ekle_kat(c, [(k, np.where(kd, -.05, .012 * o - ust(v)), .0034 * o, SIYAH), (k, (np.where(on, np.minimum(en - k2, k1), -.05), en + k2), .0020 * o, SIYAH), (k, (np.where(on, en - k1, -.05), en + k1), .0034 * o, SIYAH), (k, np.where(kd, .018 * o - (KOL - t) * .24 * o, -.05), .0024 * o, SIYAH)])
    T.ekle("ust", *c); G.hedef["ust"] = 8000; G.carp.append((v, f)); G.yuzey(v, f, W)


def koshimaki(G):
    """sarma örtü: açıklık sol uylukta, kenar oradan geriye doğru uzar"""
    o, T, j = G.o, G.T, G.j; cz = j["Hips"][2]; ub, ky = G.belY + .010 * o, G.kalca - .030 * o; et = G.ay + .74 * (G.diz - G.ay)
    B = T.govde_boru(et - .05, ub + .04, lambda y, A: (.018 + .078 * ss(G.kalca + .02 * o, et, y) * (.80 + .20 * np.cos(A))) * o, sark=.05); v, f = K.sdf_ag(lambda p: T.boru_uzak(p, B), [-.42, et - .05, -.42], [.42, ub + .04, .44], h=.0094, yum=1.4, duz=5)
    alt = lambda v: v[:, 1] - et - (G.diz + .060 * o - et) * ss(-.10 * o, .16 * o, v[:, 2] - cz)                                    # önü diz üstü, arkası baldır
    ac = lambda v: np.where((v[:, 1] < ky) & (v[:, 2] > cz), np.abs(v[:, 0] - .070 * o) - .30 * np.maximum(ky - v[:, 1], -.02), .05)
    for s in (lambda v: ub - v[:, 1], alt, ac): v, f = K.kes(v, f, s(v))
    v, f = K.en_buyuk(v, f); v = K.kenar_duz(v, f, sig=.007); v = G.it(v, .0084, 3); n = K.normaller(v, f); a = np.arctan2(v[:, 0], v[:, 2] - cz)
    h = np.cos(a * 8 + .7 * np.sin(a * 3)) * ss(G.belY - .03 * o, et, v[:, 1]); v = v + n * (h * .0050 * o)[:, None]; g = ss(G.kalca + .02 * o, G.kalca - .10 * o, v[:, 1])[:, None]; W = K.agirlik(v, f, T.Y, T.W, 30) * (1 - g) + K.agirlik(v, f, T.Y, T.W, 160) * g
    V2, F2, src, ast = K.cift_yuz(v, f, .0048 * o, 1.35); c = [V2, F2, np.where((ast > .6)[:, None], MEN_G, ton(h * .35, MEN, MEN_A, MEN_G)[src]), W[src]]; k = (v, f, W, n)
    T.ekle("palto", *ekle_kat(c, [(k, .012 * o - np.minimum(ac(v), alt(v)), .0028 * o, MEN_G)])); G.carp.append((v, f)); G.yuzey(v, f, W); G.hedef["palto"] = 8500


def ss_sumire_koshimaki(G):
    o = G.o; dar.tak(G); pa = G.ay + .40 * (G.diz - G.ay); G.ic(SIYAH, kol=.36, yaka=.030); G.pantolon(KOMUR_, pa); G.ten_kol(.90, 1.99); G.ten_bacak(G.ay + .02 * o, pa + .012 * o); G.kolluk(SIYAH, 1.30, 1.93, (), ("Left", "Right")); G.baldir_sargi(SARGI_, pa + .03 * o)
    G.dis(G.kalca - .25 * o, True); G._dn = None; G.yz(); ceket(G); G._dn = None; G.yz(); koshimaki(G); G._dn = None; G.yz()
    P, N = G.halka("kemer", G.belY + .006 * o, .072, .0060, SIYAH); G.halka("kemeri", G.belY + .006 * o, .0085, .0090, LEYLAK); p, X_, Z_ = G._yer(P, N, 30); G.uclar(p + Z_ * .010 * o, X_, Z_, LEYLAK, boylar=((-1, .085, .08), (1, .115, .04)), en=.0070)


if __name__ == "__main__":
    g = sys.argv[1]; os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); G = Kn("ss_sumire_koshimaki", g); ss_sumire_koshimaki(G); G.yaz("ss_sumire_koshimaki", "ozgun"); print("BITTI ss_sumire_koshimaki", g)
