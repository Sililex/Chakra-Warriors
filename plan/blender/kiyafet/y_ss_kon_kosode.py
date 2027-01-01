"""ss_kon_kosode: Kon Kosode (yalnız erkek) — 2026-12-29, referans: dükkân fotoğrafı 323.
  - uyluğa inen lacivert kosode: sola bindirmeli koyu yaka, belden aşağı önü açık, bileğe genişleyen kol
  - kahve obi üstünde iki sıra krem ip, sağ önde sarkan uç; koyu mor-gri pantolon, beyaz baldır sargısı
python y_ss_kon_kosode.py m"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kanon_k import *
import dar
from y_ss_kabuk_cocuk import ton
from y_set_shakunetsu import ekle_kat

H = K.hexc
LAC, LAC_A, LAC_G = H("2B3350"), H("3A4466"), H("1A1F33"); YAKA = H("151824"); MOR = H("4A3C47"); KAHVE, IP, SARGI_ = H("6B4529"), H("D9CBA8"), H("DAD4C4")


def kosode(G):
    o, T, j = G.o, G.T, G.j; nz, cz, KOL = j["Neck"][2], j["Hips"][2], 1.84
    et, yk, bel = G.kalca - .150 * o, G.boyun + .024 * o, G.belY
    kt = lambda p: np.where(p[:, 0] > 0, T.kol_t(p, "Left")[0], T.kol_t(p, "Right")[0])
    kolda = lambda v: (np.abs(v[:, 0]) > .13 * o) & ((v[:, 1] > bel + .035 * o) | (np.abs(v[:, 0]) > .22 * o + .5 * np.maximum(bel - v[:, 1], 0)))
    # belde obiyle toplanan, altta yumuşak açılan gövde
    B = T.govde_boru(et - .05, bel + .10 * o, lambda y, A: (.012 + .040 * ss(bel - .02 * o, et, y)) * o, sark=.05)
    def alan(p):
        g = ss(.35, KOL, kt(p)) * (np.abs(p[:, 0]) > .12 * o) * (p[:, 1] > bel - .30 * o); y_ = ss(G.boyun - .03 * o, G.boyun + .015 * o, p[:, 1])
        return Y.smin(T.Y.isaretli(p, 8)[0] - (.0135 + .0270 * g - .0040 * y_) * o, T.boru_uzak(p, B), .012)
    v, f = K.sdf_ag(alan, [-.85, et - .05, -.36], [.85, yk + .05, .38], h=.0088, yum=1.4, duz=5)
    ust = lambda v: yk - v[:, 1] - .38 * (v[:, 2] - nz)
    ac = lambda v: np.where((v[:, 1] < bel - .030 * o) & (v[:, 2] > cz) & ~kolda(v), np.abs(v[:, 0] + .025 * o) - .34 * (bel - .030 * o - v[:, 1]), .05)
    for s in (ust, lambda v: np.where(kolda(v), KOL - kt(v), .5), lambda v: np.where(kolda(v), .05, v[:, 1] - et), ac): v, f = K.kes(v, f, s(v))
    v, f = K.en_buyuk(v, f); v = K.kenar_duz(v, f, sig=.007); v = G.it(v, .0076, 3); n = K.normaller(v, f); kd = kolda(v); t = np.where(kd, kt(v), 0)
    a = np.arctan2(v[:, 0], v[:, 2] - cz)
    h = np.sin(t * 15 + 3 * v[:, 2] / o) * ss(.5, .9, t) * ss(1.75, 1.2, t)                                      # dirsek kıvrımı
    h = h + np.where(kd, 0, 1.3 * np.cos(a * 7 + .8 * np.sin(a * 3)) * ss(bel - .02 * o, et, v[:, 1]))            # etek düşüşü
    h = h + np.where(kd, 0, .7 * np.cos(a * 11) * np.exp(-((v[:, 1] - bel - .055 * o) / (.030 * o)) ** 2))       # obi üstü toplanma
    v = v + n * (h * .0022 * o)[:, None]; W = K.agirlik(v, f, T.Y, T.W, 30)
    V2, F2, src, ast = K.cift_yuz(v, f, .0050 * o, 1.35)
    c = [V2, F2, np.where((ast > .6)[:, None], LAC_G, ton(h * .16, LAC, LAC_A, LAC_G)[src]), W[src]]; k = (v, f, W, n)
    on = (v[:, 2] > nz - .025 * o) & ~kd & (v[:, 1] > bel - .02 * o); ek = .42 * np.maximum(G.boyun - v[:, 1], 0); k1, k2 = v[:, 0] + .050 * o - ek, -v[:, 0] + .050 * o - ek; en = .0170 * o
    c = ekle_kat(c, [(k, np.where(kd, -.05, .013 * o - ust(v)), .0036 * o, YAKA),
                     (k, (np.where(on, np.minimum(en - k2, k1), -.05), en + k2), .0020 * o, YAKA),
                     (k, (np.where(on, en - k1, -.05), en + k1), .0036 * o, YAKA)])
    T.ekle("ust", *c); G.hedef["ust"] = 10000; G.carp.append((v, f)); G.yuzey(v, f, W)


def ss_kon_kosode(G):
    o = G.o; dar.tak(G); pa = G.ay + .42 * (G.diz - G.ay)
    G.ic(YAKA, kol=.36, yaka=.020); G.pantolon(MOR, pa, bol=.016); G.ten_bacak(G.ay + .02 * o, pa + .012 * o); G.baldir_sargi(SARGI_, pa + .03 * o)
    G.dis(G.kalca - .15 * o, True); G._dn = None; G.yz(); kosode(G); G._dn = None; G.yz()
    P, N = G.halka("kemer", G.belY + .006 * o, .058, .0062, KAHVE)
    for i, dy in enumerate((-.002, .018)): G.halka("kemeri%d" % i, G.belY + dy * o, .0075, .0135, IP)
    p, X_, Z_ = G._yer(P, N, -32); G.uclar(p + Z_ * .010 * o, X_, Z_, IP, boylar=((-1, .105, .06), (1, .080, .04)), en=.0065)


if __name__ == "__main__":
    g = sys.argv[1]; os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); G = Kn("ss_kon_kosode", g); ss_kon_kosode(G); G.yaz("ss_kon_kosode", "ozgun"); print("BITTI ss_kon_kosode", g)
