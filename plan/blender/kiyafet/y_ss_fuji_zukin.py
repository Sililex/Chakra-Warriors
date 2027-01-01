"""ss_fuji_zukin: Kasumi Zukin (yalnız kadın) — 2026-12-28. ÖZGÜN TASARIM: sis habercisi. Yapı aynı: kapüşonu sırtta kısa ceket (göğüsten aşağı açık), dirsek boyu bol kol, düz iç üst, diz altı pantolon.
  - sis grisi-mavisi düz ceket, koyu petrol astar ve ince kenar, göğüste tek ahşap düğmeli kordon, sırtta üç sis çizgisi monu; SÜS YOK
  - ninja takımı: ön kol sargısı, belde kemer + mektup tomarı + kese, uylukta kunai kılıfı, baldır sargısı, sandalet
python y_ss_fuji_zukin.py f"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kanon_k import *
import dar
from y_ss_kabuk_cocuk import ton
from y_set_shakunetsu import ekle_kat

H = K.hexc
SIS, SIS_A, SIS_G = H("6F8CA8"), H("93ABC2"), H("48627C"); PET, PET_A, PET_G = H("22363D"), H("33505A"), H("121E23"); OKRA = H("B98A45"); TAHTA = H("6B4A32"); DERI_ = H("3A2E28"); SARGI_ = H("CFC8B8"); KREM = H("DDD6C4")


def sis_mon(u, w):
    """üst üste kayan üç yatık sis çizgisi (uçları yuvarlak)"""
    d = np.full(np.shape(u), 9.0)
    for x, y, L in ((.14, .46, .58), (-.12, .0, .78), (.20, -.46, .46)): d = np.minimum(d, np.hypot(np.maximum(np.abs(u - x) - L, 0), w - y) - .115)
    return d


def ceket(G):
    o, T, j = G.o, G.T, G.j; nz, cz, KOL = j["Neck"][2], j["Hips"][2], 1.16; et, gy = G.kalca - .105 * o, G.boyun - .110 * o
    kt = lambda p: np.where(p[:, 0] > 0, T.kol_t(p, "Left")[0], T.kol_t(p, "Right")[0]); kolda = lambda v: (np.abs(v[:, 0]) > .13 * o) & ((v[:, 1] > G.belY + .035 * o) | (np.abs(v[:, 0]) > .22 * o + .5 * np.maximum(G.belY - v[:, 1], 0)))
    B = T.govde_boru(et - .05, G.belY + .12 * o, lambda y, A: (.022 + .026 * ss(G.belY + .02 * o, et, y)) * o, sark=.08)
    def alan(p): t = kt(p); g = ss(.35, KOL, t) * (np.abs(p[:, 0]) > .12 * o) * ((p[:, 1] > G.belY + .035 * o) | (np.abs(p[:, 0]) > .22 * o)); d = T.Y.isaretli(p, 8)[0] - (.0200 + .030 * g) * o; return Y.smin(np.where((p[:, 1] < G.kalca - .02 * o) & (np.abs(p[:, 0]) < .22 * o), np.maximum(d, .02), d), T.boru_uzak(p, B), .012)
    v, f = K.sdf_ag(alan, [-.64, et - .05, -.36], [.64, 1.45 * o, .38], h=.0090, yum=1.5, duz=6); on = lambda v: np.where((v[:, 2] > cz) & ~kolda(v), np.abs(v[:, 0]) - .013 * o - .16 * np.maximum(gy - v[:, 1], -.02), .05)
    for s in (lambda v: G.boyun + .002 * o - .40 * (v[:, 2] - nz) - v[:, 1], lambda v: np.where(kolda(v), KOL - kt(v), .5), lambda v: np.where(kolda(v), .05, v[:, 1] - et), on): v, f = K.kes(v, f, s(v))
    v, f = K.en_buyuk(v, f); v = K.kenar_duz(v, f, sig=.007); v = G.it(v, .0090, 3); n = K.normaller(v, f); kd = kolda(v); t = np.where(kd, kt(v), 0); a = np.arctan2(v[:, 0], v[:, 2] - cz)
    h = .8 * np.sin(t * 17 + 5 * v[:, 2] / o) * ss(.35, .7, t) + .8 * np.cos(a * 8 + .5) * ss(G.belY, et, v[:, 1]) * ~kd; v = v + n * (h * .0030 * o)[:, None]; W = K.agirlik(v, f, T.Y, T.W, 34); V2, F2, src, ast = K.cift_yuz(v, f, .0050 * o, 1.35)
    c = [V2, F2, np.where((ast > .6)[:, None], PET, ton(h * .5, SIS, SIS_A, SIS_G)[src]), W[src]]; k = (v, f, W, n)
    c = ekle_kat(c, [(k, np.where(kd, -.05, .0100 * o - (v[:, 1] - et)), .0022 * o, PET), (k, np.where(on(v) < .04, .0100 * o - on(v), -.05), .0030 * o, PET), (k, np.where(kd, .0110 * o - (KOL - t) * .24 * o, -.05), .0022 * o, PET)])
    T.ekle("palto", *c); G.carp.append((v, f)); G.yuzey(v, f, W); m = np.flatnonzero((v[:, 2] < nz) & (np.abs(v[:, 0]) < .012 * o) & (np.abs(v[:, 1] - G.belY - .070 * o) < .012 * o)); G.desen(v[m[0]], .044, sis_mon, KREM, ad="palto", yuzey=(v, f), pay=.0060, bol=3); G.hedef["palto"] = 9500; return v, f, W


def silindir(m, X, U_, Z, x0, x1, r, n=15):
    """uçları kapalı kısa silindir"""
    xs = np.r_[x0, x0, x1, x1]; rr = np.r_[.0004, r, r, .0004]; th = np.linspace(0, 2 * np.pi, n)[:-1]; V = np.concatenate([m + X * x + np.outer(np.cos(th), Z * q) + np.outer(np.sin(th), U_ * q) for x, q in zip(xs, rr)]); s = n - 1
    f = np.array([q for i in range(3) for k in range(s) for q in ((i * s + k, (i + 1) * s + k, i * s + (k + 1) % s), (i * s + (k + 1) % s, (i + 1) * s + k, (i + 1) * s + (k + 1) % s))]); return V, f if ((V[f].mean(1) - m) * np.cross(V[f[:, 1]] - V[f[:, 0]], V[f[:, 2]] - V[f[:, 0]])).sum() > 0 else f[:, ::-1]


def dugme(G, v):
    """göğüste ceketi tutan tek kordon + ahşap çubuk düğme"""
    o = G.o; y = G.boyun - .125 * o; m = (np.abs(v[:, 1] - y) < .014 * o) & (np.abs(v[:, 0]) < .03 * o) & (v[:, 2] > 0); p = R(0, y, v[m][:, 2].max() + .0060 * o); X, Z = R(1, 0, 0), R(0, 0, 1)
    for dy in (-.0055, .0055): G.giy("dugum", *silindir(p + UP * dy * o, X, UP, Z, -.034 * o, .034 * o, .0030 * o, 9), OKRA)
    G.giy("dugum", *silindir(p + Z * .0050 * o, UP, X, Z, -.0170 * o, .0170 * o, .0062 * o, 11), TAHTA); G.hedef["dugum"] = 260


def ss_fuji_zukin(G):
    o, T, j = G.o, G.T, G.j; dar.tak(G); pa = G.ay + .60 * (G.diz - G.ay); G.ic(PET, kol=.36, yaka=.034); G.pantolon(PET_G * 1.5, pa, .026, False, False); G.ten_bacak(G.ay + .02 * o, pa + .012 * o); G.ten_kol(1.02, 1.99); G.kilif(SARGI_, DERI_); G.kol_sargi(SARGI_, 1.30, 1.93, 9); G.baldir_sargi(SARGI_, G.ay + .575 * (G.diz - G.ay))
    G._dn = None; G.yz(); P, N = G.halka("kemer", G.kalca + .030 * o, .0240, .0060, DERI_); G.bP, G.bN = P, N; p, X_, Z_ = G._yer(P, N, 0); q = p + Z_ * .0170 * o - UP * .010 * o
    for x0, x1, r, c in ((-.030, .030, .0115, KREM), (-.036, -.029, .0085, TAHTA), (.029, .036, .0085, TAHTA), (-.006, .006, .0135, OKRA)): G.giy("tomar", *silindir(q, X_, UP, Z_, x0 * o, x1 * o, r * o), c)
    G.hedef["tomar"] = 220; G.dis(G.kalca - .25 * o, True); G._dn = None; G.yz(); v, f, W = ceket(G); G.kv, G.kW, G.Yt = v, W, K.Yuzey(v, f); G.baslik_inik(SIS, PET, boy=.150); dugme(G, v)


if __name__ == "__main__":
    g = sys.argv[1]; os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); G = Kn("ss_fuji_zukin", g); ss_fuji_zukin(G); G.yaz("ss_fuji_zukin", "ozgun"); print("BITTI ss_fuji_zukin", g)
