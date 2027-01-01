"""ss_hai_jaketto: Hai Jaketto (yalnız kadın) — 2026-12-28, BAŞTAN, ÖZGÜN TASARIM (eski çizim / eski model kullanılmaz).
  - kül grisi kısa ceket: sola çapraz kapanan tek kapak, düz siyah yaka bandı, bileğe yakın oturan kol, yanlarda kısa yırtmaç, temiz sırt
  - siyah obi + ince mor kordon; bedene oturan kömür pantolon, uylukta kunai kılıfı, baldır sargısı, sandalet
python y_ss_hai_jaketto.py f"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kanon_k import *
import dar
from y_ss_kabuk_cocuk import ton
from y_set_shakunetsu import ekle_kat

H = K.hexc
KUL, KUL_A, KUL_G = H("4C5262"), H("5D6476"), H("313644"); SIYAH, SIYAH_G = H("1D1E23"), H("111216"); KOMUR_, MOR = H("262932"), H("66517F"); SARGI_ = H("CFC8B8")


def ceket(G):
    o, T, j = G.o, G.T, G.j; nz, cz, KOL = j["Neck"][2], j["Hips"][2], 1.70; et, yk = G.kalca - .085 * o, G.boyun + .030 * o
    kt = lambda p: np.where(p[:, 0] > 0, T.kol_t(p, "Left")[0], T.kol_t(p, "Right")[0])
    kolda = lambda v: (np.abs(v[:, 0]) > .13 * o) & ((v[:, 1] > G.belY + .035 * o) | (np.abs(v[:, 0]) > .20 * o + .5 * np.maximum(G.belY - v[:, 1], 0)))
    B = T.govde_boru(et - .06, G.belY + .10 * o, lambda y, A: (.015 + .022 * ss(G.belY, et, y)) * o, sark=.05)
    def alan(p):
        g = ss(.40, KOL, kt(p)) * (np.abs(p[:, 0]) > .12 * o) * (p[:, 1] > G.belY + .035 * o); y_ = ss(G.boyun - .03 * o, G.boyun + .015 * o, p[:, 1])
        d = T.Y.isaretli(p, 8)[0] - (.0150 + .0075 * g - .0045 * y_) * o; return Y.smin(np.where(p[:, 1] < G.kalca - .03 * o, np.maximum(d, .02), d), T.boru_uzak(p, B), .012)
    v, f = K.sdf_ag(alan, [-.70, et - .06, -.36], [.70, yk + .05, .38], h=.0088, yum=1.4, duz=5)
    ust = lambda v: yk - v[:, 1] - .58 * (v[:, 2] - nz); alt = lambda v: np.where(kolda(v), .05, v[:, 1] - et)
    yan = lambda v: np.where((v[:, 1] < G.kalca + .03) & ~kolda(v), np.abs(v[:, 2] - cz) - .16 * np.maximum(G.kalca - .010 * o - v[:, 1], -.02), .05)      # yan yırtmaç
    for s in (ust, lambda v: np.where(kolda(v), KOL - kt(v), .5), alt, yan): v, f = K.kes(v, f, s(v))
    v, f = K.en_buyuk(v, f); v = K.kenar_duz(v, f, sig=.007); v = G.it(v, .0078, 3); n = K.normaller(v, f); kd = kolda(v); t = np.where(kd, kt(v), 0)
    h = np.sin(t * 20 + 5 * v[:, 2] / o) * ss(.55, .9, t) * ss(1.6, 1.2, t) + .7 * np.sin((v[:, 1] - .6 * v[:, 0]) / o * 95) * np.exp(-((v[:, 1] - G.belY - .055 * o) / (.035 * o)) ** 2) * ~kd
    v = v + n * (h * .0024 * o)[:, None]; W = K.agirlik(v, f, T.Y, T.W, 30); V2, F2, src, ast = K.cift_yuz(v, f, .0048 * o, 1.35)
    c = [V2, F2, np.where((ast > .6)[:, None], KUL_G, ton(h * .16, KUL, KUL_A, KUL_G)[src]), W[src]]; k = (v, f, W, n)
    # tek kapak: yaka çukurundan sol kalçaya inen düz çapraz hat; siyah bant boyunca iner
    hat = v[:, 0] - .150 * o * ss(G.boyun, et, v[:, 1]) - .012 * o; on = (v[:, 2] > nz - .020 * o) & ~kd & (v[:, 1] < G.boyun + .006 * o); en = .0125 * o
    c = ekle_kat(c, [(k, (np.where(on, en - hat, -.05), en + hat), .0036 * o, SIYAH),                       # kapak bandı
                     (k, np.where(kd, -.05, .017 * o - ust(v)), .0036 * o, SIYAH),                          # düz yaka
                     (k, np.where(kd, .016 * o - (KOL - t) * .24 * o, -.05), .0024 * o, SIYAH),             # kol ağzı
                     (k, np.where(kd, -.05, .008 * o - (v[:, 1] - et)), .0020 * o, KUL_G)])                 # etek ucu dikişi
    T.ekle("palto", *c); G.hedef["palto"] = 9500; G.carp.append((v, f)); G.yuzey(v, f, W)


def ss_hai_jaketto(G):
    o = G.o; dar.tak(G); pa = G.ay + .40 * (G.diz - G.ay); G.ic(SIYAH, kol=.36, yaka=.036); G.pantolon(KOMUR_, pa); G.ten_kol(1.55, 1.99); G.ten_bacak(G.ay + .02 * o, pa + .012 * o); G.kilif(SARGI_, SIYAH); G.kol_sargi(SARGI_, 1.62, 1.95, 7); G.baldir_sargi(SARGI_, pa + .03 * o)
    G.dis(G.kalca - .25 * o, True); G._dn = None; G.yz(); ceket(G); G._dn = None; G.yz()
    P, N = G.halka("kemer", G.belY + .002 * o, .042, .0056, SIYAH); G.halka("kemeri", G.belY + .002 * o, .0080, .0086, MOR); p, X_, Z_ = G._yer(P, N, -35); G.uclar(p + Z_ * .010 * o, X_, Z_, MOR, boylar=((-1, .075, .08), (1, .100, .04)), en=.0070); G.bP, G.bN = P, N; G.kese(SIYAH_G * 1.6, 155)


if __name__ == "__main__":
    g = sys.argv[1]; os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); G = Kn("ss_hai_jaketto", g); ss_hai_jaketto(G); G.yaz("ss_hai_jaketto", "ozgun"); print("BITTI ss_hai_jaketto", g)
