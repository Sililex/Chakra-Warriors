"""set_kusa_osa: Kusa no Osa Haori — 2026-12-29 sıfırdan (köy lideri; kendi tasarımımız).
  - dize inen yosun yeşili haori: düz kesim geniş kol, önü açık, boyundan eteğe tek parça koyu yaka şeridi, göğüste beyaz haori-himo (düğüm + iki uç)
  - sırtta ve iki göğüste kendi armamız: halka içinde üç ot yaprağı
  - krem kosode (çapraz yaka), geniş kahve obi + ince krem ip; koyu kurşuni dar nobakama, koyu kyahan sargı
python y_set_kusa_osa.py m|f"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kanon_k import *
import dar
from y_ss_kabuk_cocuk import ton
from y_set_shakunetsu import ekle_kat

H = K.hexc
YOS, YOS_A, YOS_G, ERI = H("3B5232"), H("4B6540"), H("25341F"), H("1B2517")
KREM, KREM_G, KURSUN, KYAHAN, OBI, IP = H("E6DFCB"), H("B9B29E"), H("3D3B37"), H("262822"), H("5A4330"), H("EFE9D8")


def kosode(G):
    """krem iç kimono: kalçaya iner, sola bindirmeli çapraz yaka, dar kol"""
    o, T, j = G.o, G.T, G.j; nz = j["Neck"][2]; et, yk = G.kalca + .01 * o, G.boyun + .020 * o
    kt = lambda p: np.where(p[:, 0] > 0, T.kol_t(p, "Left")[0], T.kol_t(p, "Right")[0])
    kolda = lambda v: (np.abs(v[:, 0]) > .13 * o) & ((v[:, 1] > G.belY + .035 * o) | (np.abs(v[:, 0]) > .22 * o))
    B = T.govde_boru(et - .05, G.belY + .10 * o, lambda y, A: .010 * o, sark=.05)
    def alan(p): return Y.smin(T.Y.isaretli(p, 8)[0] - .0100 * o, T.boru_uzak(p, B), .010)
    v, f = K.sdf_ag(alan, [-.75, et - .05, -.32], [.75, yk + .05, .34], h=.0085, yum=1.4, duz=5)
    ust = lambda v: yk - v[:, 1] - .36 * (v[:, 2] - nz)
    for s in (ust, lambda v: np.where(kolda(v), 1.66 - kt(v), .5), lambda v: np.where(kolda(v), .05, v[:, 1] - et)): v, f = K.kes(v, f, s(v))
    v, f = K.en_buyuk(v, f); v = K.kenar_duz(v, f, sig=.006); v = G.it(v, .0058, 3); n = K.normaller(v, f); kd = kolda(v)
    W = K.agirlik(v, f, T.Y, T.W, 30); V2, F2, src, ast = K.cift_yuz(v, f, .0038 * o, 1.3)
    c = [V2, F2, np.where((ast > .6)[:, None], KREM_G, KREM), W[src]]; k = (v, f, W, n)
    on = (v[:, 2] > nz - .025 * o) & ~kd & (v[:, 1] > G.belY - .02 * o); ek = .44 * np.maximum(G.boyun - v[:, 1], 0); k1, k2 = v[:, 0] + .046 * o - ek, -v[:, 0] + .046 * o - ek; en = .0150 * o
    c = ekle_kat(c, [(k, np.where(kd, -.05, .012 * o - ust(v)), .0030 * o, KREM * .93),
                     (k, (np.where(on, np.minimum(en - k2, k1), -.05), en + k2), .0018 * o, KREM * .90),
                     (k, (np.where(on, en - k1, -.05), en + k1), .0034 * o, KREM * .93)])
    T.ekle("ust", *c); G.hedef["ust"] = 6000; G.carp.append((v, f)); G.yuzey(v, f, W)


def haori(G):
    o, T, j = G.o, G.T, G.j; nz, cz = j["Neck"][2], j["Hips"][2]; et, yk = G.diz + .035 * o, G.boyun + .030 * o; KOL = 1.62
    B = T.govde_boru(et - .05, G.boyun - .12 * o, lambda y, A: (.030 + .030 * ss(G.belY, et, y)) * o, sark=.06, kol=.30)
    def kol(p, sd):
        """düz kesim kol: omuzdan bileğe doğru hafif genişleyen boru, alt yanı torba gibi aşağı sarkar"""
        t, d = T.kol_t(p, sd); r = (.050 + .030 * ss(.15, 1.45, t)) * o
        t2, d2 = T.kol_t(p + np.array([0, .055 * o, 0]), sd); d2 = np.where(t2 > .55, d2, 9.0)                  # sode torbası
        e = np.minimum(d - r, d2 - r * .82)
        return np.maximum(e, np.where(t > 1.9, .05, -.05))
    def alan(p):
        govde = Y.smin(T.Y.isaretli(p, 8)[0] - .0250 * o, T.boru_uzak(p, B), .016)
        a = np.where(p[:, 0] > .10 * o, kol(p, "Left"), 9.0); b = np.where(p[:, 0] < -.10 * o, kol(p, "Right"), 9.0)
        return Y.smin(govde, np.minimum(a, b), .012)
    v, f = K.sdf_ag(alan, [-.85, et - .05, -.40], [.85, yk + .05, .40], h=.0095, yum=1.5, duz=6)
    kt = lambda p: np.where(p[:, 0] > 0, T.kol_t(p, "Left")[0], T.kol_t(p, "Right")[0])
    def kolda(v): return (np.abs(v[:, 0]) > .15 * o) & (kt(v) > .15) & ((v[:, 1] > G.kalca + .02 * o) | (np.abs(v[:, 0]) > .30 * o))
    ara = lambda y: (.052 * o + .030 * o * ss(G.boyun - .10 * o, et, y) - .006 * o * ss(G.boyun - .06 * o, G.boyun, y))      # ön açıklığın yarısı
    acik = lambda v: np.where((v[:, 2] > nz - .012 * o) & ~kolda(v), np.abs(v[:, 0]) - ara(v[:, 1]), .05)
    ust = lambda v: yk - v[:, 1] - .30 * (v[:, 2] - nz)
    for s in (ust, acik, lambda v: np.where(kolda(v), KOL - kt(v), .5), lambda v: np.where(kolda(v), .05, v[:, 1] - et)): v, f = K.kes(v, f, s(v))
    v, f = K.en_buyuk(v, f); v = K.kenar_duz(v, f, sig=.008); v = G.it(v, .0105, 4); n = K.normaller(v, f); kd = kolda(v); t = np.where(kd, kt(v), 0)
    a = np.arctan2(v[:, 0], v[:, 2] - cz)
    h = np.where(kd, .5 * np.sin(t * 9 + 4 * v[:, 2] / o) * ss(.5, 1.0, t), np.cos(a * 9 + .6 * np.sin(a * 3)) * ss(G.belY - .02 * o, et, v[:, 1]))   # düz, geniş kıvrımlar
    v = v + n * (h * .0030 * o)[:, None]
    g = ss(G.kalca + .02 * o, G.kalca - .12 * o, v[:, 1])[:, None] * (~kd)[:, None]
    W = K.agirlik(v, f, T.Y, T.W, 30) * (1 - g) + K.agirlik(v, f, T.Y, T.W, 160) * g
    V2, F2, src, ast = K.cift_yuz(v, f, .0058 * o, 1.35)
    c = [V2, F2, np.where((ast > .6)[:, None], YOS_G, ton(h * .35, YOS, YOS_A, YOS_G)[src]), W[src]]; k = (v, f, W, n)
    on = (v[:, 2] > nz - .012 * o) & ~kd; en = .034 * o
    yaka_on = lambda s_: (np.where(on & (v[:, 0] * s_ > 0), ara(v[:, 1]) + en - np.abs(v[:, 0]), -.05))
    c = ekle_kat(c, [(k, yaka_on(1), .0042 * o, ERI), (k, yaka_on(-1), .0042 * o, ERI),
                     (k, np.where(~kd & (v[:, 2] <= nz - .002 * o), .034 * o - ust(v), -.05), .0040 * o, ERI),      # ense
                     (k, np.where(kd, .050 - (KOL - kt(v)), -.05), .0024 * o, ERI),                                   # kol ağzı
                     (k, np.where(~kd, .026 * o - (v[:, 1] - et), -.05), .0024 * o, ERI)])                            # etek
    T.ekle("palto", *c); G.hedef["palto"] = 11000; G.carp.append((v, f)); G.yuzey(v, f, W)
    return v, f, W, ara


def ot_arma(u, w):
    """halka içinde üç ot yaprağı (ortadaki dik, yandakiler dışa kıvrık); birim: yarıçap 1"""
    halka = np.abs(np.hypot(u, w) - .90) - .085
    def yaprak(x0, egri, boy, en):
        s = np.clip((w + .60) / boy, 0, 1); x = x0 * (1 - s) + egri * s ** 2.4
        return np.maximum(np.abs(u - x) - en * (1 - s ** 1.3) * (.55 + .9 * np.minimum(s * 3, 1) * .5), np.maximum(-.60 - w, w - (-.60 + boy)))
    return np.minimum.reduce([halka, yaprak(0, .14, 1.32, .13), yaprak(-.08, -.42, 1.14, .11), yaprak(.08, .52, 1.00, .11),
                              yaprak(-.14, -.68, .72, .095), yaprak(.14, .72, .60, .095)])


def himo(G, v_h, f_h, ara):
    """göğüste iki yakayı bağlayan beyaz ip: hafif sarkar, ortada düğüm, iki uç"""
    o = G.o; y0 = G.boyun - .205 * o; Yz = K.Yuzey(v_h, f_h); x0 = float(ara(np.array([y0]))[0]) + .006 * o
    uc = [Yz.isin(np.array([[s * x0, y0, .8]]), np.array([[0, 0, -1.]]), 1.6)[0][0] for s in (-1, 1)]
    z0, z1 = [.8 - t for t in uc]; on_z = max(z0, z1) + .012 * o
    s = np.linspace(0, 1, 24); P = np.stack([(-1 + 2 * s) * x0, y0 - .022 * o * np.sin(np.pi * s), z0 + (z1 - z0) * s + (on_z - (z0 + z1) / 2) * np.sin(np.pi * s)], 1)
    N = np.tile([0, 0, 1.], (24, 1)); Bn = nrm(np.cross(N, nrm(np.gradient(P, axis=0)))); r = .0055 * o
    prof = [(r * np.cos(q), r * np.sin(q)) for q in np.linspace(0, 2 * np.pi, 8, endpoint=False)]
    vv, ff, _ = Y.supur(P, N, Bn, prof, False); G.T.ekle("himo", vv, ff, IP, G.govde_kop(vv))
    m = P[12]; X_, Z_ = np.array([1., 0, 0]), np.array([0, 0, 1.])
    for i, dx in enumerate((-.011, .011)):
        a_ = m + np.array([dx * o, 0, .002]); Q = np.stack([a_ + np.array([dx * 1.3 * o * q, -.085 * o * q, .006 * o * np.sin(np.pi * q)]) for q in np.linspace(0, 1, 12)])
        NN = np.tile(Z_, (12, 1)); vv, ff, _ = Y.supur(Q, NN, nrm(np.cross(NN, nrm(np.gradient(Q, axis=0)))), [(a * .8, b * .8) for a, b in prof], False); G.T.ekle("himo", vv, ff, IP * .96, G.govde_kop(vv))
    vv, ff, _ = Y.supur(np.stack([m + np.array([0, q * o, .003]) for q in (.012, 0, -.012)]), np.tile(Z_, (3, 1)), np.tile(X_, (3, 1)), [(a * 2.0, b * 2.0) for a, b in prof], False)
    G.T.ekle("himo", vv, ff, IP, G.govde_kop(vv)); G.hedef["himo"] = 900


def set_kusa_osa(G):
    o, j = G.o, G.j; dar.tak(G); pa = G.ay + .50 * (G.diz - G.ay)
    G.ic(KREM, kol=.36, yaka=.020); G.pantolon(KURSUN, pa, bol=.014); G.ten_bacak(G.ay + .02 * o, pa + .012 * o); G.baldir_sargi(KYAHAN, pa + .03 * o)
    G.dis(G.kalca - .15 * o, True); G._dn = None; G.yz(); kosode(G); G._dn = None; G.yz()
    P, N = G.halka("kemer", G.belY + .008 * o, .085, .0060, OBI)
    G.halka("kemeri", G.belY + .010 * o, .0085, .0130, IP)
    p, X_, Z_ = G._yer(P, N, 20); G.uclar(p + Z_ * .010 * o, X_, Z_, IP, boylar=((-1, .130, .05), (1, .100, .03)), en=.0070)
    G.ten_kol(1.55, 1.99)
    G.dis(G.kalca - .25 * o, True); G._dn = None; G.yz()
    v_h, f_h, W_h, ara = haori(G); G._dn = None; G.yz()
    G.desen(R(0, G.boyun - .150 * o, -.45), .078, ot_arma, IP, ad="desen", yuzey=(v_h, f_h), pay=.0048, tum=True)
    for s in (-1, 1): G.desen(R(s * .185 * o, G.boyun - .125 * o, .20), .030, ot_arma, IP, ad="desen", yuzey=(v_h, f_h), pay=.0048)
    himo(G, v_h, f_h, ara)
    G.hedef.update({"desen": 2600})


if __name__ == "__main__":
    g = sys.argv[1]; os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); G = Kn("set_kusa_osa", g); set_kusa_osa(G); G.yaz("set_kusa_osa", "ozgun"); print("BITTI set_kusa_osa", g)
