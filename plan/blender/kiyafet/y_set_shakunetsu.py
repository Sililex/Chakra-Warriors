"""set_shakunetsu: Shakunetsu Shōzoku v2 (yalnız kadın) — 2026-12-28. ÖZGÜN TASARIM: kızgın kum kunoichisi. Tarz aynı: boyundan bağlı koyu üst, ayrı kollar, geniş kuşak, diz boyu etek.
  - kum renginden kor kızılına dönen yırtmaçlı düz etek; önde koyu panelde güneş arması
  - ninja takımı: ön kol sargısı, uylukta kunai kılıfı (yırtmaçtan görünür), kuşakta kese, baldır sargısı, ninja sandaleti
python y_set_shakunetsu.py f"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kanon_k import *
import dar
from y_ss_kabuk_cocuk import ton
from scipy.ndimage import gaussian_filter

H = K.hexc
KOMUR, KOMUR_A, KOMUR_G = H("2B2730"), H("443D49"), H("17141B"); KUM, KUM_A, KUM_G = H("BFA27C"), H("D6BE9B"), H("8C7354"); KOR, KOR_G = H("A13E24"), H("6E2412"); KUSAK, KUSAK_A, KUSAK_G = H("7C2E1E"), H("9E4229"), H("4B1910"); ALTIN = H("E0AE48"); SARGI_ = H("CFC8B8")


def gunes(u, w):
    """dolu yuvarlak + dönen on kıvrık ışın"""
    r, a = np.hypot(u, w), np.arctan2(w, u); q = np.abs(((a + .55 * r) * 10 / (2 * np.pi)) % 1 - .5) * 2; isin = np.maximum(np.maximum(.52 - r, r - 1.0), (q - (1.02 - r) * 1.5) * .22 * r); return np.minimum(r - .40, isin)


def ekle_kat(c, L):
    """c: [V, F, renk, W] listesine ince üst katlar ekler"""
    for (v, f, W, n), s, d, r in L:
        if isinstance(s, tuple):                                                          # dar şerit: iki kenar ayrı kesilir (tek kesimde kesik kesik çıkar)
            q, qf, qW, qn, s2 = K.kes(v, f, s[0], W, n, s[1][:, None])
            if len(qf): q, qf, qW, qn = K.kes(q, qf, s2[:, 0], qW, qn)
        else: q, qf, qW, qn = K.kes(v, f, s, W, n)
        if len(qf): k = len(c[0]); c[0] = np.r_[c[0], q + nrm(qn) * d]; c[1] = np.r_[c[1], qf + k]; c[2] = np.r_[c[2], np.tile(r, (len(q), 1))]; c[3] = np.r_[c[3], qW]
    return c


def boyunluk_ust(G):
    """boyundan bağlı üst: dik yaka, omuzlar açık, koltuk altında gövdeyi sarar"""
    o, T, j = G.o, G.T, G.j; nz, y0, yk = j["Neck"][2], G.belY - .030 * o, G.boyun + .034 * o
    v, f = K.sdf_ag(lambda p: T.Y.isaretli(p, 8)[0] - .0085 * o, [-.30, y0 - .04, -.30], [.30, yk + .05, .32], h=.0080, yum=1.4, duz=5)
    sinir_ = lambda v: np.interp(v[:, 1], [G.boyun - .235 * o, G.boyun - .175 * o, G.boyun - .085 * o, G.boyun - .010 * o, yk], np.array([.215, .148, .100, .074, .080]) * o) - np.abs(v[:, 0])
    v, f = K.kes(v, f, yk - v[:, 1] - .25 * (v[:, 2] - nz)); v, f = K.kes(v, f, v[:, 1] - y0); v, f = K.kes(v, f, sinir_(v)); v, f = K.en_buyuk(v, f); v = K.kenar_duz(v, f, sig=.007); v = G.it(v, .0052, 3); n = K.normaller(v, f)
    h = np.sin((v[:, 1] + .6 * np.abs(v[:, 0])) / o * 105) * np.exp(-((v[:, 1] - G.belY - .07 * o) / (.040 * o)) ** 2); v = v + n * (h * .0020 * o)[:, None]; W = K.agirlik(v, f, T.Y, T.W, 24); V2, F2, src, ast = K.cift_yuz(v, f, .0042 * o, 1.3)
    c = [V2, F2, np.where((ast > .6)[:, None], KOMUR_G, ton(h * .5, KOMUR, KOMUR_A, KOMUR_G)[src]), W[src]]; a = (v, f, W, n); on = v[:, 2] > nz
    c = ekle_kat(c, [(a, np.where(v[:, 1] < yk - .03 * o, .0095 * o - sinir_(v), -.05), .0018 * o, KOR), (a, .0090 * o - (yk - v[:, 1] - .25 * (v[:, 2] - nz)), .0018 * o, KOR), (a, (np.where(on, .0032 * o - v[:, 0], -.05), .0032 * o + v[:, 0]), .0024 * o, ALTIN)]); T.ekle("ust", *c); G.hedef["ust"] = 5500; G.carp.append((v, f)); return v, f, W


def etek(G):
    o, T, j = G.o, G.T, G.j; cz = j["Hips"][2]; et, ub, ky = G.diz + .030 * o, G.belY + .012 * o, G.kalca - .045 * o; a0 = np.radians(-52)
    B = T.govde_boru(et - .05, ub + .04, lambda y, A: (.014 + .044 * ss(G.kalca + .02 * o, et, y) * (.75 + .25 * np.cos(A))) * o, sark=.05); v, f = K.sdf_ag(lambda p: T.boru_uzak(p, B), [-.36, et - .05, -.36], [.36, ub + .04, .38], h=.0090, yum=1.4, duz=5)
    aci = lambda v: np.arctan2(v[:, 0], v[:, 2] - cz); yir = lambda v: np.where(v[:, 1] < ky + .03, np.abs((aci(v) - a0 + np.pi) % (2 * np.pi) - np.pi) * np.hypot(v[:, 0], v[:, 2] - cz) - .30 * np.maximum(ky - v[:, 1], -.02), .05)
    v, f = K.kes(v, f, ub - v[:, 1]); v, f = K.kes(v, f, v[:, 1] - et); v, f = K.kes(v, f, yir(v)); v, f = K.en_buyuk(v, f); v = K.kenar_duz(v, f, sig=.007); v = G.it(v, .0080, 3); n = K.normaller(v, f); a = aci(v)
    h = np.cos(a * 13 + .7 * np.sin(a * 4)) * ss(G.belY, et, v[:, 1]); v = v + n * (h * .0036 * o)[:, None]; g = ss(G.kalca + .02 * o, G.kalca - .10 * o, v[:, 1])[:, None]; W = K.agirlik(v, f, T.Y, T.W, 30) * (1 - g) + K.agirlik(v, f, T.Y, T.W, 160) * g
    V2, F2, src, ast = K.cift_yuz(v, f, .0046 * o, 1.35); u = (v[:, 1] - et) / o; kz = ss(.20, .015, u)[:, None]; c = ton(h * .5, KUM, KUM_A, KUM_G) * (1 - kz) + KOR * (1 + .12 * h[:, None]) * kz; c = [V2, F2, np.where((ast > .6)[:, None], KOR_G, c[src]), W[src]]; k = (v, f, W, n)
    pn = np.where(v[:, 2] > cz, .058 * o + .10 * np.maximum(G.belY - v[:, 1], 0) - np.abs(v[:, 0] - .030 * o), -.05)
    c = ekle_kat(c, [(k, .017 * o - (v[:, 1] - et), .0024 * o, KOMUR), (k, .010 * o - yir(v), .0030 * o, KOMUR), (k, pn, .0052 * o, KOR), (k, pn - .0070 * o, .0074 * o, KOMUR)])
    T.ekle("palto", *c); G.carp.append((v, f)); G.yuzey(v, f, W); m = np.flatnonzero((v[:, 2] > cz) & (np.abs(v[:, 1] - et - .150 * o) < .014 * o) & (np.abs(v[:, 0] - .034 * o) < .014 * o)); G.desen(v[m[0]], .036, gunes, ALTIN, ad="palto", yuzey=(v, f), pay=.0105, bol=3); G.hedef["palto"] = 9000


def omuz_ten(G):
    """omuz + kol derisi tek parça (omuz dibinde boşluk kalmasın)"""
    T, v = G.T, G.T.v; t = np.where(v[:, 0] > 0, T.kol_t(v, "Left")[0], T.kol_t(v, "Right")[0]); kol = T.kolW > .5; s = np.where(kol, (1.99 - t) * .2, np.where(np.abs(v[:, 0]) < .24 * G.o, np.minimum(v[:, 1] - G.belY - .06 * G.o, G.boyun + .055 - v[:, 1]), -1))
    q, f, W, n = K.kes(v, T.f, s, T.W, T.n); q, f, W, n = K.en_buyuk(q, f, W, n)[:4]; T.ekle("ten", q + nrm(n) * .0006, f, Y.TEN if hasattr(Y, "TEN") else __import__("giysi").TEN, W, nrm(n))


def ayri_kol(G):
    """omuzun altından başlayan ayrı kol: pazıda bantlı, dirsekten sonra genişler"""
    o, T = G.o, G.T; n = nrm(T.n); t0, t1 = .44, 1.52
    for sd in ("Left", "Right"):
        t = T.kol_t(T.v, sd)[0]; s = np.where((T.v[:, 0] * Y.YON[sd] > .05) & (T.kolW > .35), np.minimum(t - t0, t1 - t) * .25, -1); v, f, W, q, tt = K.kes(T.v, T.f, s, T.W, n, t[:, None]); tt = tt[:, 0]
        v = K.duzle(v + nrm(q) * ((.0085 + .020 * ss(.75, t1, tt)) * o)[:, None], f, 10); v = K.kenar_duz(v, f, sig=.006); n2 = K.normaller(v, f); h = np.sin(tt * 26 + 5 * v[:, 2] / o) * ss(t0, .7, tt); v = v + n2 * (h * .0022 * o)[:, None]; V2, F2, src, ast = K.cift_yuz(v, f, .0042 * o, 1.3); kz = ss(1.05, t1, tt)[:, None]
        c = [V2, F2, np.where((ast > .6)[:, None], KOR_G, (ton(h * .5, KUM, KUM_A, KUM_G) * (1 - kz) + KOR * kz)[src]), W[src]]; k = (v, f, W, n2); c = ekle_kat(c, [(k, (.10 - (tt - t0)) * .25, .0022 * o, KOMUR), (k, (.075 - (t1 - tt)) * .25, .0022 * o, KOMUR)]); T.ekle("kolluk", *c)
    G.hedef["kolluk"] = 2000


def genis_kusak(G, U_):
    """üç kez sarılmış geniş kuşak; sarımlar arkaya doğru yükselir"""
    o, T, j = G.o, G.T, G.j; cz = j["Hips"][2]; nu, nv = 150, 20; A = np.linspace(-np.pi, np.pi, nu, endpoint=False); s = np.linspace(0, 1, nv); ys = G.belY + (-.042 + .092 * s) * o; Q = np.concatenate([U_, G.carp[-1][0]]); qa, qr = np.arctan2(Q[:, 0], Q[:, 2] - cz), np.hypot(Q[:, 0], Q[:, 2] - cz)
    r = np.array([[qr[(np.abs((qa - a + np.pi) % (2 * np.pi) - np.pi) < .07) & (np.abs(Q[:, 1] - y) < .010 * o)].max(initial=0) for y in ys] for a in A]); r = np.where(r > 0, r, np.nanmedian(np.where(r > 0, r, np.nan), 0)); r = gaussian_filter(r, (3, 2.5), mode=("wrap", "nearest")); U, S = np.meshgrid(A, s, indexing="ij")
    kat = np.abs(np.sin(np.pi * (S * 3 - .22 * np.cos(U)))) ** .6; r = r + (.0050 + .0048 * gaussian_filter(kat, (1, .7), mode=("wrap", "nearest"))) * o; P = np.stack([np.sin(U) * r, np.tile(ys, (nu, 1)), cz + np.cos(U) * r], -1).reshape(-1, 3); f = K.izgara_yuz(nv, nu, True); f = (f % nu) * nv + f // nu; f = f if (K.normaller(P, f) * (P - R(0, 0, cz)) * R(1, 0, 1)).sum() > 0 else f[:, ::-1]
    W = K.agirlik(P, f, T.Y, T.W, 40); V2, F2, src, ast = K.cift_yuz(P, f, .0046 * o, 1.3); T.ekle("kusak", V2, F2, np.where((ast > .2)[:, None], KUSAK_G, ton(kat.ravel() * 1.7 - .9, KUSAK, KUSAK_A, KUSAK_G)[src]), W[src]); G.hedef["kusak"] = 2800; G.yuzey(P, f, W)


def set_shakunetsu(G):
    o, T, j = G.o, G.T, G.j; dar.tak(G); pa = G.kalca - .16 * o
    G.pantolon(KOMUR, pa, 0, False, False); G.ten_bacak(G.ay + .02 * o, pa + .012 * o); omuz_ten(G); e = G.pant; G.pant = (T.v, T.f, T.W, K.Yuzey(T.v, T.f)); G.kilif(SARGI_, KOMUR_G); G.pant = e; G.kol_sargi(SARGI_, 1.40, 1.93, 8); G.baldir_sargi(SARGI_, G.ay + .66 * (G.diz - G.ay)); ayri_kol(G)
    G.dis(G.kalca - .25 * o, True); G._dn = None; G.yz(); U_, _, _ = boyunluk_ust(G); etek(G); genis_kusak(G, U_); G._dn = None; G.yz()
    P, N = G.halka("ip", G.belY + .004 * o, .0100, .0060, ALTIN * .95); p, X_, Z_ = G._yer(P, N, 34); G.uclar(p + Z_ * .005 * o, X_, Z_, ALTIN * .95, boylar=((-1, .120, .10), (1, .170, .05)), en=.0085); G.bP, G.bN = P, N; G.kese(KOMUR * 1.5, 160)


if __name__ == "__main__":
    g = sys.argv[1]; os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); G = Kn("set_shakunetsu", g); set_shakunetsu(G); G.yaz("set_shakunetsu", "ozgun"); print("BITTI set_shakunetsu", g)
