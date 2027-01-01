"""set_kuro_iryo: Yakusō Kimono (yalnız kadın) — 2026-12-28. ÖZGÜN TASARIM: sahra şifacısı. Yapı: uzun koyu kimono, geniş kol, geniş obi, önde yırtmaç.
  - mürekkep rengi düz kimono, krem iç kat (yakada ve yırtmaçta ince görünür), adaçayı yeşili düz obi + beyaz kordon, sırtta tek yaprak monu
  - ninja takımı: obinin arkasında tıp tomarı, ilaç kesesi, ön kol sargısı, uylukta kunai kılıfı, dar tayt, baldır sargısı, sandalet
python y_set_kuro_iryo.py f"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kanon_k import *
import dar
from y_ss_kabuk_cocuk import ton
from y_set_shakunetsu import ekle_kat

H = K.hexc
MUR, MUR_A, MUR_G = H("232A35"), H("36404F"), H("12161D"); KREM, KREM_G = H("DDD6C4"), H("A79F8C"); ADA, ADA_G = H("6E8A78"), H("40544A"); TAYT = H("1B1C21"); SARGI_ = H("CFC8B8"); TAHTA = H("6B4A32")


def yaprak(u, w):
    """tek dal üstünde üç şifalı yaprak"""
    d = np.maximum(np.abs(u) - .045, np.abs(w + .45) - .45)
    for a, x, y, L in ((0, 0, .42, .50), (.95, .38, -.02, .42), (-.95, -.38, -.02, .42)):
        c, s = np.cos(a), np.sin(a); p, q = (u - x) * c - (w - y) * s, (u - x) * s + (w - y) * c; d = np.minimum(d, np.abs(p) - .44 * L * np.clip(1 - (q / L) ** 2, 0, 1) + .10 * np.maximum(np.abs(q) - L, 0))
    return d


def kimono(G):
    o, T, j = G.o, G.T, G.j; nz, cz, KOL = j["Neck"][2], j["Hips"][2], 1.42; et, ky = G.ay + .66 * (G.diz - G.ay), G.kalca - .060 * o; x0 = .050 * o
    kt = lambda p: np.where(p[:, 0] > 0, T.kol_t(p, "Left")[0], T.kol_t(p, "Right")[0]); kolda = lambda v: (np.abs(v[:, 0]) > .13 * o) & ((v[:, 1] > G.belY + .035 * o) | (np.abs(v[:, 0]) > .20 * o + .5 * np.maximum(G.belY - v[:, 1], 0)))
    B = T.govde_boru(et - .05, G.belY + .10 * o, lambda y, A: (.016 + (.052 + .012 * (np.cos(A) < 0)) * ss(G.kalca + .02 * o, et, y)) * o, sark=.05)
    def alan(p): t = kt(p); g = ss(.35, KOL, t) * (np.abs(p[:, 0]) > .12 * o) * ((p[:, 1] > G.belY + .035 * o) | (np.abs(p[:, 0]) > .20 * o + .5 * np.maximum(G.belY - p[:, 1], 0))); d = T.Y.isaretli(p, 8)[0] - (.0170 + .040 * g) * o; return Y.smin(np.where((p[:, 1] < G.kalca - .02 * o) & (np.abs(p[:, 0]) < .20 * o + .5 * np.maximum(G.belY - p[:, 1], 0)), np.maximum(d, .02), d), T.boru_uzak(p, B), .012)
    v, f = K.sdf_ag(alan, [-.66, et - .05, -.38], [.66, 1.45 * o, .40], h=.0094, yum=1.5, duz=6); v, f = K.kes(v, f, G.boyun + .002 * o - .42 * (v[:, 2] - nz) - v[:, 1]); v, f = K.kes(v, f, np.where(kolda(v), KOL - kt(v), .5)); v, f = K.kes(v, f, np.where(kolda(v), .05, v[:, 1] - et))
    yir = lambda v: np.where((v[:, 2] > cz) & (v[:, 1] < ky + .03) & ~kolda(v), np.abs(v[:, 0] - x0) - .20 * np.maximum(ky - v[:, 1], -.02), .05); v, f = K.kes(v, f, yir(v)); v, f = K.en_buyuk(v, f); v = K.kenar_duz(v, f, sig=.007); v = G.it(v, .0080, 3); n = K.normaller(v, f)
    a = np.arctan2(v[:, 0], v[:, 2] - cz); kd = kolda(v); t = np.where(kd, kt(v), 0); h = np.cos(a * 9 + .6 * np.sin(a * 3)) * ss(G.kalca, et, v[:, 1]) * ~kd + .7 * np.sin(t * 15 + 5 * v[:, 2] / o) * ss(.4, .8, t); v = v + n * (h * .0036 * o)[:, None]
    g = (ss(G.kalca + .02 * o, G.kalca - .10 * o, v[:, 1]) * ~kd)[:, None]; W = K.agirlik(v, f, T.Y, T.W, 30) * (1 - g) + K.agirlik(v, f, T.Y, T.W, 160) * g; V2, F2, src, ast = K.cift_yuz(v, f, .0048 * o, 1.35)
    c = [V2, F2, np.where((ast > .6)[:, None], KREM_G, ton(h * .55, MUR, MUR_A, MUR_G)[src]), W[src]]; k = (v, f, W, n); on = (v[:, 2] > nz - .025 * o) & ~kd & (v[:, 1] > G.belY + .024 * o); ek = .48 * np.maximum(G.boyun - v[:, 1], 0); k1, k2 = v[:, 0] + .060 * o - ek, -v[:, 0] + .060 * o - ek
    bant = lambda d, e0, e1, m=9.: (np.where(on, np.minimum(e1 * o - d, m), -.05), d - e0 * o)                                                                                    # yaka: içte krem kat, dışta koyu eri
    c = ekle_kat(c, [(k, bant(k2, -.017, .020, k1), .0014 * o, KREM), (k, bant(k2, -.005, .021, k1), .0028 * o, MUR_A), (k, bant(k1, -.017, .020), .0042 * o, KREM), (k, bant(k1, -.005, .021), .0058 * o, MUR_A), (k, np.where((v[:, 2] > cz) & (v[:, 1] < ky + .02), .011 * o - yir(v), -.05), .0024 * o, KREM)])
    T.ekle("palto", *c); G.carp.append((v, f)); G.yuzey(v, f, W); m = np.flatnonzero((v[:, 2] < nz) & (np.abs(v[:, 0]) < .012 * o) & (np.abs(v[:, 1] - G.boyun + .125 * o) < .012 * o)); G.desen(v[m[0]], .034, yaprak, KREM, ad="palto", yuzey=(v, f), pay=.0060, bol=3); G.hedef["palto"] = 10000


def tomar(G, P, N):
    """obinin arkasında yatay duran tıp tomarı: krem kâğıt, tahta uçlar, yeşil bağ"""
    o = G.o; k = int(np.argmin(P[:, 2] + 2 * np.abs(P[:, 0]))); m = P[k] + R(0, .002, -.024) * o; X = R(1, 0, 0); Z = R(0, 0, -1)
    for x0, x1, r, renk in ((-.075, .075, .0200, KREM), (-.088, -.073, .0135, TAHTA), (.073, .088, .0135, TAHTA), (-.040, -.030, .0214, ADA_G), (.030, .040, .0214, ADA_G)):
        xs = np.r_[x0, x0, np.linspace(x0, x1, 5), x1, x1] * o; rr = np.r_[.0004, r * .9, np.full(5, r), r * .9, .0004] * o; th = np.linspace(0, 2 * np.pi, 15)[:-1]; V = np.concatenate([m + X * x + np.outer(np.cos(th), Z * q) + np.outer(np.sin(th), UP * q) for x, q in zip(xs, rr)]); f = K.izgara_yuz(14, len(xs), True) if False else np.array([t_ for i in range(len(xs) - 1) for s in range(14) for t_ in ((i * 14 + s, (i + 1) * 14 + s, i * 14 + (s + 1) % 14), (i * 14 + (s + 1) % 14, (i + 1) * 14 + s, (i + 1) * 14 + (s + 1) % 14))])
        f = f if ((V[f].mean(1) - m) * np.cross(V[f[:, 1]] - V[f[:, 0]], V[f[:, 2]] - V[f[:, 0]])).sum() > 0 else f[:, ::-1]; G.giy("tomar", V, f, renk)
    G.hedef["tomar"] = 260


def set_kuro_iryo(G):
    o, T, j = G.o, G.T, G.j; dar.tak(G); pa = G.ay + .74 * (G.diz - G.ay); G.ic(TAYT, kol=.36, yaka=.034); G.pantolon(TAYT, pa, 0, False, False); G.ten_bacak(G.ay + .02 * o, pa + .012 * o); G.ten_kol(1.10, 1.99); G.kilif(SARGI_, TAYT); G.kol_sargi(SARGI_, 1.20, 1.93, 11); G.baldir_sargi(SARGI_, G.ay + .56 * (G.diz - G.ay))
    G.dis(G.kalca - .25 * o, True); G._dn = None; G.yz(); kimono(G); G._dn = None; G.yz(); G.halka("obi", G.belY + .004 * o, .088, .0085, ADA); P, N = G.halka("kordon", G.belY + .004 * o, .0100, .0125, KREM); p, X_, Z_ = G._yer(P, N, 24); G.uclar(p + Z_ * .010 * o, X_, Z_, KREM, boylar=((-1, .090, .08), (1, .125, .04)), en=.0080); G.bP, G.bN = P, N; G.kese(TAHTA * .75, 128); tomar(G, P, N)


if __name__ == "__main__":
    g = sys.argv[1]; os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); G = Kn("set_kuro_iryo", g); set_kuro_iryo(G); G.yaz("set_kuro_iryo", "ozgun"); print("BITTI set_kuro_iryo", g)
