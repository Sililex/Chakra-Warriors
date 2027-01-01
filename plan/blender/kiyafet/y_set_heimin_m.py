"""set_heimin_m: Heimin Kosode (erkek + kadın bedeni) — 2026-12-28, BAŞTAN, ÖZGÜN TASARIM (eski model kullanılmaz). Köylü gündelik giysisi.
  - solgun çivit kalça boyu kosode: çapraz kapanan tek parça krem yaka, ön kol ortasında biten düz kol, yanlarda kısa yırtmaç
  - dar toprak rengi kuşak (yanda düğüm), dar koyu momohiki, baldır sargısı, sandalet. Köy kalabalığı giyer: üçgen sayısı düşük
python y_set_heimin_m.py <m|f>"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kanon_k import *
import dar
from y_ss_kabuk_cocuk import ton
from y_set_shakunetsu import ekle_kat

H = K.hexc
CIVIT, CIVIT_A, CIVIT_G = H("4A5F7C"), H("5D7391"), H("2E3D54"); KREM = H("D9CFB6"); TOPRAK = H("6E5238"); MOMO = H("302D2B"); IC_ = H("3A3F4A"); SARGI_ = H("CFC8B8")


def kosode(G):
    o, T, j = G.o, G.T, G.j; nz, cz, KOL = j["Neck"][2], j["Hips"][2], 1.42; et, yk = G.kalca - .120 * o, G.boyun + .022 * o
    kt = lambda p: np.where(p[:, 0] > 0, T.kol_t(p, "Left")[0], T.kol_t(p, "Right")[0])
    kolda = lambda v: (np.abs(v[:, 0]) > .13 * o) & ((v[:, 1] > G.belY + .035 * o) | (np.abs(v[:, 0]) > .20 * o + .5 * np.maximum(G.belY - v[:, 1], 0)))
    B = T.govde_boru(et - .06, G.belY + .10 * o, lambda y, A: (.015 + .024 * ss(G.belY, et, y)) * o, sark=.05)
    def alan(p):
        g = ss(.35, KOL, kt(p)) * (np.abs(p[:, 0]) > .12 * o) * (p[:, 1] > G.belY + .035 * o); y_ = ss(G.boyun - .03 * o, G.boyun + .015 * o, p[:, 1])
        d = T.Y.isaretli(p, 8)[0] - (.0155 + .0170 * g - .0050 * y_) * o; return Y.smin(np.where(p[:, 1] < G.kalca - .03 * o, np.maximum(d, .02), d), T.boru_uzak(p, B), .012)
    v, f = K.sdf_ag(alan, [-.68, et - .06, -.36], [.68, yk + .05, .38], h=.0092, yum=1.4, duz=5); ust = lambda v: yk - v[:, 1] - .38 * (v[:, 2] - nz)
    yan = lambda v: np.where((v[:, 1] < G.kalca + .03) & ~kolda(v), np.abs(v[:, 2] - cz) - .15 * np.maximum(G.kalca - .030 * o - v[:, 1], -.02), .05)
    for s in (ust, lambda v: np.where(kolda(v), KOL - kt(v), .5), lambda v: np.where(kolda(v), .05, v[:, 1] - et), yan): v, f = K.kes(v, f, s(v))
    v, f = K.en_buyuk(v, f); v = K.kenar_duz(v, f, sig=.007); v = G.it(v, .0078, 3); n = K.normaller(v, f); kd = kolda(v); t = np.where(kd, kt(v), 0)
    h = np.sin(t * 17 + 4 * v[:, 2] / o) * ss(.5, .9, t); v = v + n * (h * .0022 * o)[:, None]; W = K.agirlik(v, f, T.Y, T.W, 30); V2, F2, src, ast = K.cift_yuz(v, f, .0048 * o, 1.35)
    c = [V2, F2, np.where((ast > .6)[:, None], CIVIT_G, ton(h * .16, CIVIT, CIVIT_A, CIVIT_G)[src]), W[src]]; k = (v, f, W, n)
    on = (v[:, 2] > nz - .025 * o) & ~kd & (v[:, 1] > G.belY - .01 * o); ek = .42 * np.maximum(G.boyun - v[:, 1], 0); k1, k2 = v[:, 0] + .052 * o - ek, -v[:, 0] + .052 * o - ek; en = .0155 * o
    c = ekle_kat(c, [(k, np.where(kd, -.05, .012 * o - ust(v)), .0034 * o, KREM), (k, (np.where(on, np.minimum(en - k2, k1), -.05), en + k2), .0020 * o, KREM), (k, (np.where(on, en - k1, -.05), en + k1), .0034 * o, KREM),
                     (k, np.where(kd, .012 * o - (KOL - t) * .24 * o, -.05), .0020 * o, CIVIT_G), (k, np.where(kd, -.05, .009 * o - (v[:, 1] - et)), .0020 * o, CIVIT_G)])
    T.ekle("palto", *c); G.hedef["palto"] = 6000; G.carp.append((v, f)); G.yuzey(v, f, W)


def set_heimin_m(G):
    o = G.o; dar.tak(G); pa = G.ay + .62 * (G.diz - G.ay); G.ic(IC_, kol=.30, yaka=.020); G.pantolon(MOMO, pa); G.ten_kol(1.25, 1.99); G.ten_bacak(G.ay + .02 * o, pa + .012 * o); G.baldir_sargi(SARGI_, pa + .008 * o)
    G.dis(G.kalca - .25 * o, True); G._dn = None; G.yz(); kosode(G); G._dn = None; G.yz()
    P, N = G.halka("kemer", G.belY + .002 * o, .034, .0060, TOPRAK); p, X_, Z_ = G._yer(P, N, 38); G.uclar(p + Z_ * .008 * o, X_, Z_, TOPRAK, boylar=((-1, .060, .08), (1, .085, .04)), en=.0110)


if __name__ == "__main__":
    g = sys.argv[1]; os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); G = Kn("set_heimin_m", g); set_heimin_m(G); G.yaz("set_heimin_m", "ozgun"); print("BITTI set_heimin_m", g)
