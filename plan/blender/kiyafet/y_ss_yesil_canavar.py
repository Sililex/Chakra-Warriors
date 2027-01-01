"""ss_yesil_canavar: Midori Tsunagi — 2026-12-28. Kaynak: Guy (refs/anime/guy.jpg) + oyundaki tanım
("yeşil tulum, fermuarı açık açık yeşil taktik yelek, yaprak plakalı kırmızı kemer, turuncu tozluk, lacivert bot").
  - YEŞİL TULUM (uzun kol, dar)
  - önü açık AÇIK YEŞİL TAKTİK YELEK: dik yaka, göğüste dört parşömen cebi, fermuar kenarları
  - YAPRAK PLAKALI KIRMIZI KEMER (alın bandı belde), dize çıkan TURUNCU TOZLUK (üstü kıvrık)
yesil_tulum(): 31. madde (Midori Tsunagi Ni) aynı tabanı kullanır.
python y_ss_yesil_canavar.py <m|f>  → _tmp/kiyafet_bl/ozgun/ss_yesil_canavar_<g>.bin, sonra bitir.sh ss_yesil_canavar mf"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kanon_k import *
import dar, yaka_k
from y_ss_kimono_etek import corap
from y_ss_esofman_yirtik import uzuv_halka

YESIL = R(.180, .420, .200); YESILA = R(.440, .500, .380); YESILAK = R(.300, .340, .250); KIRMIZI = R(.700, .130, .120); TURUNCU = R(.740, .470, .260)
METAL_ = R(.700, .710, .740)


def yesil_tulum(G, renk, tozluk):
    o, T, j = G.o, G.T, G.j
    dar.tak(G); G.alt(renk, renk, kol=1.90, sargi=None, pa=.80, bol=.006, yaka=.024)
    corap(G, tozluk, G.ay - .005 * o, G.diz - .020 * o, pay=.0130)
    W_t = [q for q in T.parca if q["ad"] == "cizme"][-1]
    for sd in ("Left", "Right"): uzuv_halka(G, W_t, sd, "bacak", 1.10, .026, tozluk * .90, kal=.0070, yuk=.0020)   # tozluk üstü kıvrık


def plakali_kemer(G, renk, y):
    o, T = G.o, G.T; P, N = G.halka("kemer", y, .034, .0100, renk); p, X_, Z_ = G._yer(P, N, 0); e = G.kv, G.kW
    W_k = [q for q in T.parca if q["ad"] == "kemer"][-1]; G.kv, G.kW = W_k["v"], W_k["W"]
    vv, ff = Y.kutu(p + Z_ * .0140, X_, UP, Z_, .040 * o, .019 * o, .0040, .0020); G.giy("plaka", vv, ff, METAL_)
    G.kv, G.kW = e                # plaka boş: işareti oyun giyenin köyüne göre koyar (plaka.py, kural 29)


def tozluk(G, renk):
    """bol turuncu tozluk (2026-12-29 baştan): dizin altından bileğe, aşağı doğru bollaşan düz kumaş; sargı / halka yok,
    yalnız 2-3 yumuşak yığılma; alt ağzı botun üstüne oturur"""
    o, T = G.o, G.T; y_ = T.v[:, 1]
    y1, y0 = G.diz + .030 * o, G.ay - .010 * o
    s_ = np.where(T.kolW < .05, np.minimum(y_ - y0, y1 - y_), -1); v, f, W, n = K.kes(T.v, T.f, s_, T.W, T.n); n = nrm(n)
    t = np.clip((y1 - v[:, 1]) / (y1 - y0), 0, 1); an = np.arctan2(v[:, 0], v[:, 2])
    pay = .014 + .012 * t ** 1.2 + .0030 * np.sin(an * 14) * (.4 + .6 * t) + .0025 * np.sin(t * np.pi * 2.2) * np.clip(t * 4, 0, 1)
    v = K.duzle(v + n * (pay * o)[:, None], f, 6); V2, F2, src, ast = K.kenarla(v, f, .0030, .012, adim=3)
    G.T.ekle("tozluk", V2, F2, np.where((ast > .6)[:, None], renk * .78, G.boya(v, f, renk)[src]), W[src]); G.carp.append((v, f)); G.hedef["tozluk"] = 2400


def sarmal_sdf(N=512):
    """sırt arması: dolu kırmızı daire içinde koyu sarmal (merkezden 2,2 tur). Döner (daire_sdf, sarmal_sdf), birim boy"""
    import cv2
    from PIL import Image as I_, ImageDraw as D_
    from scipy.ndimage import map_coordinates
    im = I_.new("L", (N, N), 0); dr = D_.Draw(im); c = N / 2; R_ = N * .46; w = int(N * .060)
    th = np.linspace(0, 2.2 * 2 * np.pi, 800); r = (R_ - w) * (th / th[-1]) ** .9; a = -th
    dr.line(list(zip(c + r * np.cos(a), c + r * np.sin(a))), fill=255, width=w, joint="curve")
    A = (np.array(im) > 127).astype(np.uint8); d = cv2.distanceTransform(1 - A, cv2.DIST_L2, 5) - cv2.distanceTransform(A, cv2.DIST_L2, 5); h = N / 2
    return (lambda u, ww: np.hypot(u, ww) - .92), (lambda u, ww: map_coordinates(d / h, [c - ww * h, c + u * h], order=1, mode="nearest"))


def ss_yesil_canavar(G):
    """Midori Tsunagi v4 (2026-12-29; kaynak: dükkân fotoğrafı 181 + Guy): koyu yeşil dar tulum; ÖNÜ KAPALI fermuarlı dolgun açık yeşil
    yelek (kalça boyu, dik yaka, dolgun omuz, iki yatay dikiş, alt cepler, sırtta kırmızı girdap + kemerde kese); yaprak plakalı kırmızı kemer;
    sağ uylukta beyaz bant + kunai kılıfı; bol turuncu tozluk (sargı yok); lacivert açık burunlu bot"""
    o, T, j = G.o, G.T, G.j
    TULUM = R(.105, .300, .240)
    dar.tak(G); G.alt(TULUM, TULUM, kol=1.90, sargi=None, pa=.80, bol=.006, yaka=.024)
    tozluk(G, TURUNCU)
    W_i = [q for q in T.parca if q["ad"] == "ic"][-1]; G.yuzey(W_i["v"], W_i["f"], W_i["W"])
    G.uyluk_bant("Left", (.40,), .040, R(.93, .92, .89), kal=.0045)
    plakali_kemer(G, KIRMIZI, G.belY - .045 * o)
    G.ust("yelek", YESILA, YESILAK, .010, "dik", kol=0, gen=.020, dik=.060, eri=YESILAK, eri_en=.0060, biye_en=.0070, kat=.016, bel=False, ucgen=7000)
    W_y = [q for q in T.parca if q["ad"] == "yelek"][-1]; Yy = (W_y["v"], W_y["f"]); G.yuzey(W_y["v"], W_y["f"], W_y["W"]); G.yz()
    on = lambda y: R(0, y, .30)
    G.desen(on(G.belY + .080 * o), .26, lambda u, w: np.abs(u) * 45 - 1, YESILAK * .70, yuzey=Yy, pay=.0030, ad="fermuar")          # ön fermuar şeridi
    for dy in (.000,):                                                                                                     # yatay dikişler
        G.desen(on(G.belY + dy * o), .30, lambda u, w: np.abs(w) * 60 - 1, YESILAK * .85, yuzey=Yy, pay=.0025, ad="dikis")
        G.desen(R(0, G.belY + dy * o, -.30), .30, lambda u, w: np.abs(w) * 60 - 1, YESILAK * .85, yuzey=Yy, pay=.0025, ad="dikis")
    Yc = K.Yuzey(*Yy); Ny = K.normaller(*Yy); W1 = np.zeros((1, T.W.shape[1])); W1[0, T.P.i("Chest") if "Chest" in T.P.ad else T.P.i("Spine")] = 1
    for x in (-.115, -.066, .066, .115):                                                     # göğüste ikişer dikey parşömen cebi (kapaklı)
        c, fi, w, _ = Yc.yakin(np.atleast_2d(R(x * o, G.belY + .150 * o, .30))); n = nrm(Yc.al(Ny, fi, w))[0]; X_ = nrm(np.cross(UP, n)[None])[0]; Up = np.cross(n, X_)
        D = c[0] + n * .009 * o
        for q, cc in ((Y.kutu(D, X_, Up, n, .021 * o, .058 * o, .0110 * o, .004), YESILA * .95), (Y.kutu(D + Up * .050 * o + n * .004 * o, X_, Up, n, .0225 * o, .014 * o, .0105 * o, .003), YESILA * .85)):
            T.ekle("cep", q[0], q[1], cc, np.repeat(W1, len(q[0]), 0))
    dai, sar = sarmal_sdf(); arka = R(0, G.belY + .190 * o, -.30)
    G.desen(arka, .060, dai, R(.900, .260, .150), yuzey=Yy, pay=.0040, ad="arma")
    G.desen(arka, .060, sar, R(.600, .080, .060), yuzey=Yy, pay=.0058, ad="arma")
    Yc = K.Yuzey(*Yy); pk = np.atleast_2d(R(0, G.belY - .010 * o, -.30)); c, fi, w, _ = Yc.yakin(pk); n = nrm(Yc.al(K.normaller(*Yy), fi, w))[0]
    X_ = nrm(np.cross(UP, n)[None])[0]; D = c[0] + n * .010 * o; W1 = np.zeros((1, T.W.shape[1])); W1[0, T.P.i("Hips")] = 1
    for q, cc in ((Y.kutu(D, X_, UP, n, .030 * o, .028 * o, .0130, .006), R(.330, .220, .150)), (Y.kutu(D + UP * .012 * o + n * .004, X_, UP, n, .031 * o, .016 * o, .0125, .005), R(.270, .180, .120))):
        T.ekle("kese", q[0], q[1], cc, np.repeat(W1, len(q[0]), 0))
    G.hedef.update({"yelek": 7000, "plaka": 200})


if __name__ == "__main__":
    g = sys.argv[1]; os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); G = Kn("ss_yesil_canavar", g); ss_yesil_canavar(G); G.yaz("ss_yesil_canavar", "ozgun"); print("BITTI ss_yesil_canavar", g)
