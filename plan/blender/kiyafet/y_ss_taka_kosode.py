"""ss_taka_kosode: Taka Kosode (yalnız erkek) — 2026-12-28. REFERANS: refs/kiyafet2/Sasuke.webp (Hebi / Taka takımı)
  - önü karna dek açık beyaz üst, dik yaka, bileğe yakın bol kol, sırtta yelpaze arma
  - dize inen arduvaz mavisi bel örtüsü (önü yırtmaç), kalın mor burgu ip, önde büyük ilmek ve sarkan uçlar
  - koyu bol pantolon, haki baldırlık, bilek kolçağı, açık sandalet
python y_ss_taka_kosode.py m"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kanon_k import *
import dar, json, ham
from y_ss_kabuk_cocuk import ton
from y_set_shakunetsu import ekle_kat

H = K.hexc
BEYAZ, BEYAZ_A, BEYAZ_G = H("D9D8DE"), H("ECEBF0"), H("A7A5B4"); MAVI, MAVI_A, MAVI_G = H("4A4F6B"), H("5E6482"), H("2D3045"); IP = H("7E6A93"); PANT = H("23232A"); HAKI, HAKI_G = H("4F5140"), H("33352A"); SARGI_ = H("CFC8B8")


def ust(G):
    o, T, j = G.o, G.T, G.j; nz, cz, KOL = j["Neck"][2], j["Hips"][2], 1.52; et, yk = G.belY - .075 * o, G.boyun + .048 * o
    kt = lambda p: np.where(p[:, 0] > 0, T.kol_t(p, "Left")[0], T.kol_t(p, "Right")[0]); kolda = lambda v: (np.abs(v[:, 0]) > .15 * o) & (v[:, 1] > G.belY + .045 * o)
    B = T.govde_boru(et - .05, G.belY + .14 * o, lambda y, A: .020 * o, sark=.06)
    def alan(p): t = kt(p); g = ss(.25, KOL, t) * (np.abs(p[:, 0]) > .13 * o) * (p[:, 1] > G.belY + .035 * o); d = T.Y.isaretli(p, 8)[0] - (.0150 + .030 * g) * o; return Y.smin(d, T.boru_uzak(p, B), .012)
    v, f = K.sdf_ag(alan, [-.70, et - .05, -.34], [.70, yk + .05, .36], h=.0090, yum=1.4, duz=6)
    def acik(v): return np.where((v[:, 2] > cz) & ~kolda(v), np.abs(v[:, 0]) - np.interp(v[:, 1], [G.belY - .02 * o, G.belY + .10 * o, G.boyun - .12 * o, yk], np.array([.004, .045, .080, .066]) * o), .05)
    for s in (lambda v: yk - v[:, 1] - .50 * (v[:, 2] - nz), lambda v: np.where(kolda(v), KOL - kt(v), .5), lambda v: np.where(kolda(v), .05, v[:, 1] - et), acik): v, f = K.kes(v, f, s(v))
    EL = [i for i, b in enumerate(json.load(open(ham.R + "kemik.json"))) if b.endswith("Hand") or any(q in b for q in ("Thumb", "Index", "Middle", "Ring", "Little"))]
    v, f = K.kes(v, f, .55 - K.agirlik(v, f, T.Y, T.W, 0)[:, EL].sum(1))                                                        # baş parmak kol boyunca geride kalıyor: el kumaşa girmesin
    for sd, sg in (("Left", 1), ("Right", -1)):                                                                                  # kol ağzı: ön kol eksenine dik düz kesim
        a_, b_ = j[sd + "LowerArm"], j[sd + "Hand"]; e_ = b_ - a_; v, f = K.kes(v, f, np.where(v[:, 0] * Y.YON[sd] > .25 * o, (KOL - 1.0) - (v - a_) @ e_ / (e_ @ e_), .5))
    v, f = K.en_buyuk(v, f); v = K.kenar_duz(v, f, sig=.007); v = G.it(v, .0072, 3); n = K.normaller(v, f); kd = kolda(v); t = np.where(kd, kt(v), 0)
    h = np.sin(t * 19 + 6 * v[:, 2] / o) * ss(.45, .9, t) + .8 * np.sin((v[:, 1] + .6 * np.abs(v[:, 0])) / o * 80) * np.exp(-((v[:, 1] - G.belY - .04 * o) / (.05 * o)) ** 2) * ~kd; v = v + n * (h * .0032 * o)[:, None]
    W = K.agirlik(v, f, T.Y, T.W, 30); V2, F2, src, ast = K.cift_yuz(v, f, .0048 * o, 1.35); c = [V2, F2, np.where((ast > .6)[:, None], BEYAZ_G, ton(h * .45, BEYAZ, BEYAZ_A, BEYAZ_G)[src]), W[src]]; k = (v, f, W, n)
    c = ekle_kat(c, [(k, np.where(acik(v) < .04, .0110 * o - acik(v), -.05), .0030 * o, BEYAZ_A), (k, np.where(kd, .012 * o - (KOL - t) * .24 * o, -.05), .0024 * o, BEYAZ_A), (k, .016 * o - (yk - v[:, 1] - .50 * (v[:, 2] - nz)), .0030 * o, BEYAZ_A)])
    T.ekle("ust", *c); G.hedef["ust"] = 9000; G.carp.append((v, f)); G.yuzey(v, f, W)
    m = np.flatnonzero((v[:, 2] < nz) & (np.abs(v[:, 0]) < .012 * o) & (np.abs(v[:, 1] - G.boyun + .125 * o) < .012 * o)); 
    p = v[m[0]]; G.desen(p, .050, UCHIHA_K, H("B22E2A"), ad="ust", yuzey=(v, f), pay=.0060, bol=3); G.desen(p, .050, UCHIHA_B, H("F4F2EC"), ad="ust", yuzey=(v, f), pay=.0062, bol=3); G.hedef["ust"] = 9500


def bel_ortusu(G):
    o, T, j = G.o, G.T, G.j; cz = j["Hips"][2]; et, ub, ky = G.diz + .035 * o, G.belY + .012 * o, G.kalca - .02 * o
    B = T.govde_boru(et - .05, ub + .04, lambda y, A: (.022 + .050 * ss(G.kalca + .02 * o, et, y) * (.75 + .25 * np.cos(A))) * o, sark=.05); v, f = K.sdf_ag(lambda p: T.boru_uzak(p, B), [-.38, et - .05, -.38], [.38, ub + .04, .40], h=.0092, yum=1.4, duz=5)
    yir = lambda v: np.where((v[:, 1] < ky) & (v[:, 2] > cz), np.abs(v[:, 0] - .030 * o) - .34 * np.maximum(ky - v[:, 1], -.02), .05)
    for s in (lambda v: ub - v[:, 1], lambda v: v[:, 1] - et - .030 * o * np.sin(np.arctan2(v[:, 0], v[:, 2] - cz) * 1.5) ** 2, yir): v, f = K.kes(v, f, s(v))
    v, f = K.en_buyuk(v, f); v = K.kenar_duz(v, f, sig=.007); v = G.it(v, .0082, 3); n = K.normaller(v, f); a = np.arctan2(v[:, 0], v[:, 2] - cz)
    h = np.cos(a * 9 + .8 * np.sin(a * 4)) * ss(G.belY - .03 * o, et, v[:, 1]); v = v + n * (h * .0052 * o)[:, None]; g = ss(G.kalca + .02 * o, G.kalca - .10 * o, v[:, 1])[:, None]; W = K.agirlik(v, f, T.Y, T.W, 30) * (1 - g) + K.agirlik(v, f, T.Y, T.W, 160) * g
    V2, F2, src, ast = K.cift_yuz(v, f, .0048 * o, 1.35); c = [V2, F2, np.where((ast > .6)[:, None], MAVI_G, ton(h * .5, MAVI, MAVI_A, MAVI_G)[src]), W[src]]; k = (v, f, W, n)
    c = ekle_kat(c, [(k, np.where(yir(v) < .04, .011 * o - yir(v), -.05), .0028 * o, MAVI_G), (k, .017 * o - (ub - v[:, 1]), .0030 * o, MAVI_A)])
    T.ekle("palto", *c); G.carp.append((v, f)); G.yuzey(v, f, W); G.hedef["palto"] = 8000


def kolcak(G):
    """bilekten dirseğe koyu haki kumaş kolçak, ağzında tek bant"""
    o, T = G.o, G.T; n = nrm(T.n); t0, t1 = 1.42, 1.98
    for sd in ("Left", "Right"):
        t = T.kol_t(T.v, sd)[0]; v, f, W, q, tt = K.kes(T.v, T.f, np.where((T.v[:, 0] * Y.YON[sd] > .05) & (T.kolW > .35), np.minimum(t - t0, t1 - t) * .25, -1), T.W, n, t[:, None]); tt = tt[:, 0]
        v = K.duzle(v + nrm(q) * .0070 * o, f, 5); v = K.kenar_duz(v, f, sig=.005); n2 = K.normaller(v, f); V2, F2, src, ast = K.cift_yuz(v, f, .0038 * o, 1.3); c = [V2, F2, np.where((ast > .2)[:, None], HAKI_G, np.tile(HAKI, (len(V2), 1))), W[src]]
        T.ekle("eldiven", *ekle_kat(c, [((v, f, W, n2), ((.022 - (tt - t0)) * .25, (.022 + tt - t0) * .25), .0022 * o, HAKI_G)]))
    G.hedef["eldiven"] = 2000


def baldirlik(G):
    """dizin altından ayağa haki kumaş baldırlık, iki bağ"""
    o, T, j = G.o, G.T, G.j; v = T.v; n = nrm(T.n); y0, y1 = G.ay - .004 * o, G.ay + .80 * (G.diz - G.ay)
    for sd, sg in (("Left", 1), ("Right", -1)):
        q, f, W, qn = K.kes(v, T.f, np.where((T.kolW < .05) & (v[:, 0] * sg > .005), np.minimum(v[:, 1] - y0, y1 - v[:, 1]), -1), T.W, n); q, f, W, qn = K.en_buyuk(q, f, W, qn)[:4]; q = K.duzle(q + nrm(qn) * .0100 * o, f, 8); q = K.kenar_duz(q, f, sig=.006); nn = K.normaller(q, f)
        V2, F2, src, ast = K.cift_yuz(q, f, .0044 * o, 1.3); T.ekle("kaval", V2, F2, np.where((ast > .2)[:, None], HAKI_G, np.tile(HAKI, (len(V2), 1))), W[src])
        e = G.kv, G.kW; G.kv, G.kW = q, W; Yq = K.Yuzey(q, f); a, b = j[sd + "LowerLeg"], j[sd + "Foot"]; ek = nrm((b - a)[None])[0]
        for t in (.30, .78): G.giy("kavalb", *Y.halka(T, Yq, a + (b - a) * t, ek, .0100 * o, .0040, na=44, ic=.002)[:2], HAKI_G)
        G.kv, G.kW = e
    G.hedef.update(kaval=1600, kavalb=140)


def ss_taka_kosode(G):
    o, T, j = G.o, G.T, G.j; dar.tak(G); pa = G.ay + .66 * (G.diz - G.ay); G.ten_gogus(G.belY - .03 * o); G.pantolon(PANT, pa, .022, False, False); G.ten_bacak(G.ay + .02 * o, pa + .012 * o); G.ten_kol(.95, 1.99); baldirlik(G); kolcak(G)
    G.dis(G.kalca - .25 * o, True); G._dn = None; G.yz(); ust(G); bel_ortusu(G); G._dn = None; G.yz(); G.halat(IP, r=.026, kat=2, fiyonk=True, y=G.belY - .012 * o, aci=.25)


if __name__ == "__main__":
    g = sys.argv[1]; os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); G = Kn("ss_taka_kosode", g); ss_taka_kosode(G); G.yaz("ss_taka_kosode", "ozgun"); print("BITTI ss_taka_kosode", g)
