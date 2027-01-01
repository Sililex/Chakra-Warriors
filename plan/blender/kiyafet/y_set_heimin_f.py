"""set_heimin_f: Heimin Kimono (yalnız kadın) — 2026-12-28, BAŞTAN, ÖZGÜN TASARIM (eski model kullanılmaz). Köylü kadının gündelik kimonosu.
  - yosun yeşili, baldıra inen düz kimono: çapraz kapanan krem yaka, bileğe yakın düz kol, önde bindirmeli yürüyüş açıklığı
  - geniş erik obi + krem kordon, arkada küçük fiyonk, baldır sargısı, sandalet. Köy kalabalığı giyer: üçgen sayısı düşük
python y_set_heimin_f.py f"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kanon_k import *
import dar
from y_ss_kabuk_cocuk import ton
from y_set_shakunetsu import ekle_kat
from y_ss_kimono_etek import fiyonk

H = K.hexc
YOSUN, YOSUN_A, YOSUN_G = H("5E7458"), H("70876A"), H("39493A"); KREM = H("D9CFB6"); ERIK, ERIK_A = H("5E3546"), H("744659"); IC_ = H("3B3A38"); SARGI_ = H("CFC8B8")


def kimono(G):
    o, T, j = G.o, G.T, G.j; nz, cz, KOL = j["Neck"][2], j["Hips"][2], 1.58; et, yk, ky = G.ay + .66 * (G.diz - G.ay), G.boyun + .022 * o, G.kalca - .100 * o
    kt = lambda p: np.where(p[:, 0] > 0, T.kol_t(p, "Left")[0], T.kol_t(p, "Right")[0])
    kolda = lambda v: (np.abs(v[:, 0]) > .13 * o) & ((v[:, 1] > G.belY + .035 * o) | (np.abs(v[:, 0]) > .20 * o + .5 * np.maximum(G.belY - v[:, 1], 0)) & (v[:, 1] > G.kalca - .12 * o))
    B = T.govde_boru(et - .05, G.belY + .10 * o, lambda y, A: (.016 + .072 * ss(G.kalca + .02 * o, et, y) * (.80 + .20 * np.cos(A))) * o, sark=.05)
    def alan(p):
        g = ss(.35, KOL, kt(p)) * (np.abs(p[:, 0]) > .12 * o) * (p[:, 1] > G.belY + .035 * o); y_ = ss(G.boyun - .03 * o, G.boyun + .015 * o, p[:, 1])
        d = T.Y.isaretli(p, 8)[0] - (.0155 + .0200 * g - .0050 * y_) * o; return Y.smin(np.where(p[:, 1] < G.kalca - .02 * o, np.maximum(d, .02), d), T.boru_uzak(p, B), .012)
    v, f = K.sdf_ag(alan, [-.68, et - .05, -.42], [.68, yk + .05, .44], h=.0096, yum=1.4, duz=5); ust = lambda v: yk - v[:, 1] - .38 * (v[:, 2] - nz)
    ac = lambda v: np.where((v[:, 1] < ky) & (v[:, 2] > cz), np.abs(v[:, 0] - .055 * o) - .16 * np.maximum(ky - v[:, 1], -.02), .05)
    for s in (ust, lambda v: np.where(kolda(v), KOL - kt(v), .5), lambda v: np.where(kolda(v), .05, v[:, 1] - et), ac): v, f = K.kes(v, f, s(v))
    v, f = K.en_buyuk(v, f); v = K.kenar_duz(v, f, sig=.007); v = G.it(v, .0084, 3); n = K.normaller(v, f); kd = kolda(v); t = np.where(kd, kt(v), 0); a = np.arctan2(v[:, 0], v[:, 2] - cz)
    h = np.sin(t * 17 + 4 * v[:, 2] / o) * ss(.6, 1., t) + np.cos(a * 7 + .6 * np.sin(a * 3)) * ss(G.kalca, et, v[:, 1]) * ~kd; v = v + n * (h * .0028 * o)[:, None]
    g = (ss(G.kalca + .02 * o, G.kalca - .10 * o, v[:, 1]) * ~kd)[:, None]; W = K.agirlik(v, f, T.Y, T.W, 30) * (1 - g) + K.agirlik(v, f, T.Y, T.W, 160) * g; V2, F2, src, ast = K.cift_yuz(v, f, .0048 * o, 1.35)
    c = [V2, F2, np.where((ast > .6)[:, None], YOSUN_G, ton(h * .20, YOSUN, YOSUN_A, YOSUN_G)[src]), W[src]]; k = (v, f, W, n)
    on = (v[:, 2] > nz - .025 * o) & ~kd & (v[:, 1] > G.belY + .018 * o); ek = .42 * np.maximum(G.boyun - v[:, 1], 0); k1, k2 = v[:, 0] + .052 * o - ek, -v[:, 0] + .052 * o - ek; en = .0160 * o
    c = ekle_kat(c, [(k, np.where(kd, -.05, .012 * o - ust(v)), .0034 * o, KREM), (k, (np.where(on, np.minimum(en - k2, k1), -.05), en + k2), .0020 * o, KREM), (k, (np.where(on, en - k1, -.05), en + k1), .0034 * o, KREM),
                     (k, np.where(kd, .012 * o - (KOL - t) * .24 * o, -.05), .0020 * o, YOSUN_G), (k, np.where(kd, -.05, .012 * o - np.minimum(ac(v), v[:, 1] - et)), .0024 * o, YOSUN_G)])
    T.ekle("palto", *c); G.hedef["palto"] = 8000; G.carp.append((v, f)); G.yuzey(v, f, W)


def set_heimin_f(G):
    o = G.o; dar.tak(G); pa = G.ay + .52 * (G.diz - G.ay); G.ic(IC_, kol=.30, yaka=.020); G.pantolon(IC_, pa); G.ten_kol(1.42, 1.99); G.ten_bacak(G.ay + .02 * o, pa + .012 * o); G.baldir_sargi(SARGI_, pa + .008 * o)
    G.dis(G.kalca - .25 * o, True); G._dn = None; G.yz(); kimono(G); G._dn = None; G.yz()
    P, N = G.halka("kemer", G.belY + .012 * o, .066, .0068, ERIK); G.halka("kemeri", G.belY + .012 * o, .0090, .0098, KREM); p, X_, Z_ = G._yer(P, N, 180); fiyonk(G, p + Z_ * .010 * o, X_, Z_, ERIK_A, L=.062, en=.046, uc_boy=.090)


if __name__ == "__main__":
    g = sys.argv[1]; os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); G = Kn("set_heimin_f", g); set_heimin_f(G); G.yaz("set_heimin_f", "ozgun"); print("BITTI set_heimin_f", g)
