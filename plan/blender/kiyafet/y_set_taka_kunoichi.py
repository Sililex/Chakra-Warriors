"""set_taka_kunoichi: Hayabusa Shōzoku (yalnız kadın) — 2026-12-28. ÖZGÜN TASARIM: doğancı iz sürücü. Yapı: dik yakalı kısa ceket, kemer, koyu şort, diz üstü çorap.
  - düz yosun yeşili kısa ceket: kimono gibi çapraz siyah yaka, siyah obi + ince kordon, sırtta küçük tüy monu; SÜSLÜ BORDÜR YOK (kullanıcı kararı)
  - ninja takımı: sol kolda siyah tekkō, sağ kolda sargı, uylukta kunai kılıfı, obide kese, baldır sargısı, sandalet
python y_set_taka_kunoichi.py f"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kanon_k import *
import dar
from y_ss_kabuk_cocuk import ton
from y_set_shakunetsu import ekle_kat

H = K.hexc
YOSUN, YOSUN_A, YOSUN_G = H("46543F"), H("5C6B54"), H("2B352A"); KREM = H("E2D6B8"); TUY = H("8E6B3E"); DERI_, DERI_A, DERI_G = H("24252B"), H("3A3C45"), H("121317"); KOYU, KOYU_G = H("26272B"), H("141518"); SARGI_ = H("CFC8B8")


def mon(u, w):
    """tüy monu: ince halka içinde tek düz doğan tüyü"""
    r = np.hypot(u, w); halka = np.abs(r - .92) - .075; tuy = np.abs(u) - .27 * np.sqrt(np.clip(1 - ((w - .10) / .60) ** 2, 1e-4, 1)); sap = np.maximum(np.abs(u) - .04, np.abs(w + .55) - .16); kes = .045 - np.abs(w - .12 - .55 * np.abs(u)); return np.minimum(np.minimum(halka, np.maximum(tuy, kes)), sap)


def ceket(G):
    o, T, j = G.o, G.T, G.j; nz, cz, KOL = j["Neck"][2], j["Hips"][2], 1.12; et, yk, ky = G.kalca - .110 * o, G.boyun + .026 * o, G.belY - .045 * o
    kt = lambda p: np.where(p[:, 0] > 0, T.kol_t(p, "Left")[0], T.kol_t(p, "Right")[0]); kolda = lambda v: (np.abs(v[:, 0]) > .13 * o) & ((v[:, 1] > G.belY + .035 * o) | (np.abs(v[:, 0]) > .20 * o + .5 * np.maximum(G.belY - v[:, 1], 0)))
    B = T.govde_boru(et - .06, G.belY + .10 * o, lambda y, A: (.017 + .034 * ss(G.belY, et, y)) * o, sark=.05)
    def alan(p): t = kt(p); g = ss(.35, KOL, t) * (np.abs(p[:, 0]) > .12 * o) * (p[:, 1] > G.belY + .035 * o); y_ = ss(G.boyun - .03 * o, G.boyun + .015 * o, p[:, 1]); d = T.Y.isaretli(p, 8)[0] - (.0170 + .012 * g - .0060 * y_) * o; return Y.smin(np.where(p[:, 1] < G.kalca - .03 * o, np.maximum(d, .02), d), T.boru_uzak(p, B), .012)
    v, f = K.sdf_ag(alan, [-.62, et - .06, -.36], [.62, yk + .05, .38], h=.0090, yum=1.4, duz=5); v, f = K.kes(v, f, yk - v[:, 1] - .62 * (v[:, 2] - nz)); v, f = K.kes(v, f, np.where(kolda(v), KOL - kt(v), .5))
    alt = lambda v: np.where(np.abs(v[:, 0]) < .30 * o, v[:, 1] - et - .045 * o * ss(cz - .02, cz + .08, v[:, 2]), .05)                                                          # önü kısa, arkası uzun
    acik = lambda v: np.where(v[:, 1] < ky + .03, np.where(v[:, 2] > cz, np.abs(v[:, 0] - .040 * o) - .55 * np.maximum(ky - v[:, 1], -.02), np.abs(v[:, 0]) - .30 * np.maximum(G.kalca + .01 * o - v[:, 1], -.02)), .05)
    v, f = K.kes(v, f, alt(v)); v, f = K.kes(v, f, acik(v)); v, f = K.en_buyuk(v, f); v = K.kenar_duz(v, f, sig=.007); v = G.it(v, .0080, 3); n = K.normaller(v, f); kd = kolda(v); t = np.where(kd, kt(v), 0); a = np.arctan2(v[:, 0], v[:, 2] - cz)
    h = np.sin(t * 22 + 5 * v[:, 2] / o) * ss(.35, .6, t) + np.sin((v[:, 1] + .7 * v[:, 0]) / o * 100) * np.exp(-((v[:, 1] - G.belY - .06 * o) / (.04 * o)) ** 2) * ~kd + .8 * np.cos(a * 10) * ss(G.belY - .03 * o, et, v[:, 1]) * ~kd; v = v + n * (h * .0028 * o)[:, None]
    W = K.agirlik(v, f, T.Y, T.W, 30); V2, F2, src, ast = K.cift_yuz(v, f, .0048 * o, 1.35); c = [V2, F2, np.where((ast > .6)[:, None], TUY * .6, ton(h * .5, YOSUN, YOSUN_A, YOSUN_G)[src]), W[src]]; k = (v, f, W, n)
    u = np.where(kd, 9., alt(v)); on = (v[:, 2] > nz - .025 * o) & ~kd & (v[:, 1] > ky); ek = .50 * np.maximum(G.boyun - v[:, 1], 0); k1, k2 = v[:, 0] + .058 * o - ek, -v[:, 0] + .058 * o - ek; en = .0170 * o
    c = ekle_kat(c, [(k, .012 * o - u, .0020 * o, DERI_), (k, np.where((v[:, 2] > cz) | (v[:, 1] < G.kalca + .004 * o), .009 * o - acik(v), -.05), .0026 * o, DERI_), (k, np.where(kd, -.05, .020 * o - (yk - v[:, 1] - .62 * (v[:, 2] - nz))), .0034 * o, DERI_), (k, (np.where(on, np.minimum(en - k2, k1), -.05), en + k2), .0020 * o, DERI_), (k, (np.where(on, en - k1, -.05), en + k1), .0034 * o, DERI_),
                     (k, np.where(kd, .014 * o - (KOL - t) * .24 * o, -.05), .0020 * o, DERI_)])
    T.ekle("palto", *c); G.hedef["palto"] = 9500; G.carp.append((v, f)); G.yuzey(v, f, W)
    m = np.flatnonzero((v[:, 2] < nz) & (np.abs(v[:, 0]) < .012 * o) & (np.abs(v[:, 1] - G.boyun + .115 * o) < .012 * o)); G.desen(v[m[0]], .030, mon, KREM, ad="palto", yuzey=(v, f), pay=.0060, bol=3); G.hedef["palto"] = 9500


def uzun_corap(G):
    """diz üstüne çıkan koyu çorap, üstünde iki deri bant"""
    o, T = G.o, G.T; y0, y1 = G.ay + .47 * (G.diz - G.ay), G.diz + .095 * o; y = T.v[:, 1]; v, f, W, n = K.kes(T.v, T.f, np.where(T.kolW < .05, np.minimum(y - y0, y1 - y), -1), T.W, T.n); v = K.duzle(v + nrm(n) * .0050 * o, f, 5); n = K.normaller(v, f); V2, F2, src, ast = K.cift_yuz(v, f, .0034 * o, 1.3)
    c = [V2, F2, np.where((ast > .2)[:, None], KOYU_G, np.tile(KOYU, (len(V2), 1))), W[src]]; k = (v, f, W, n); b = lambda yy, e: (e * o - (v[:, 1] - yy), e * o + v[:, 1] - yy); T.ekle("corap", *ekle_kat(c, [(k, .016 * o - (y1 - v[:, 1]), .0020 * o, YOSUN_G)])); G.hedef["corap"] = 2600


def dogan_eldiveni(G):
    """sol kolda dirsek altından parmak dibine kalın deri doğancı eldiveni"""
    o, T = G.o, G.T; n = nrm(T.n); t0, t1 = 1.22, 1.96; t = T.kol_t(T.v, "Left")[0]; v, f, W, q, tt = K.kes(T.v, T.f, np.where((T.v[:, 0] > .05) & (T.kolW > .35), np.minimum(t - t0, t1 - t) * .25, -1), T.W, n, t[:, None]); tt = tt[:, 0]
    v = K.duzle(v + nrm(q) * ((.0075 + .010 * ss(1.50, t0, tt)) * o)[:, None], f, 4); n2 = K.normaller(v, f); V2, F2, src, ast = K.cift_yuz(v, f, .0050 * o, 1.3); h = np.sin(tt * 30); c = [V2, F2, np.where((ast > .2)[:, None], DERI_G, ton(h * .5, DERI_, DERI_A, DERI_G)[src]), W[src]]; k = (v, f, W, n2)
    b = lambda x, e: ((e - (tt - x)) * .25, (e + tt - x) * .25); T.ekle("eldiven", *ekle_kat(c, [(k, b(1.36, .022), .0030 * o, DERI_G), (k, b(1.52, .022), .0030 * o, DERI_G)])); G.hedef["eldiven"] = 2600


def set_taka_kunoichi(G):
    o, T, j = G.o, G.T, G.j; dar.tak(G); pa = G.kalca - .130 * o; G.ic(KOYU, kol=.36, yaka=.030); G.pantolon(KOYU, pa, 0, False, False); G.ten_bacak(G.diz + .085 * o, pa + .012 * o); G.ten_kol(1.02, 1.99); G.ten_bacak(G.ay + .02 * o, G.ay + .52 * (G.diz - G.ay)); uzun_corap(G)
    e = G.pant; G.pant = (T.v, T.f, T.W, K.Yuzey(T.v, T.f)); G.kilif(SARGI_, KOYU); G.pant = e; G.kol_sargi(SARGI_, 1.20, 1.93, 11, yanlar=("Right",)); dogan_eldiveni(G); G.baldir_sargi(SARGI_, G.ay + .44 * (G.diz - G.ay))
    G.dis(G.kalca - .25 * o, True); G._dn = None; G.yz(); ceket(G); G._dn = None; G.yz(); P, N = G.halka("kemer", G.belY + .002 * o, .062, .0080, DERI_); G.halka("kemeri", G.belY + .002 * o, .0080, .0110, H("8E2B22")); p, X_, Z_ = G._yer(P, N, 30); G.uclar(p + Z_ * .010 * o, X_, Z_, H("8E2B22"), boylar=((-1, .080, .08), (1, .110, .04)), en=.0075); G.bP, G.bN = P, N; G.kese(DERI_G * 1.6, 155)


if __name__ == "__main__":
    g = sys.argv[1]; os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); G = Kn("set_taka_kunoichi", g); set_taka_kunoichi(G); G.yaz("set_taka_kunoichi", "ozgun"); print("BITTI set_taka_kunoichi", g)
