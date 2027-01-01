"""ss_kabuk_yirtik: Kara Ruro v4 — 2026-12-28, EN BAŞTAN. Kaynak: kullanıcının yazılı tarifi (özgün gezgin takımı; fotoğraf / hazır karakter kopyası değil).
  - CEKET ("palto"): kolsuz, önü açık, diz altına inen patlıcan moru; çift yüzlü kumaş (iç yüz açık), yan yırtmaç, ön etek kısa, gerçek yırtık uçlar, elle kıvrım
  - ATKI: birbirine çapraz binen 4 ayrı çökmüş kumaş katı, önde V
  - kirli krem atlet, aynı tonda pantolon, ince siyah kemer + eskitilmiş toka, sol önkolda sarılı bordo bant (krem kenar)
Etek salınımı: salla.py ("palto" adı → kalçadan aşağı kumaş zincirleri).
python y_ss_kabuk_yirtik.py <m|f>  → _tmp/kiyafet_bl/ozgun/ss_kabuk_yirtik_<g>.bin, sonra bitir.sh ss_kabuk_yirtik mf"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kanon_k import *
import dar
from y_ss_esofman_yirtik import uzuv_halka

H = K.hexc
KUMAS, KUMAS_A, KUMAS_G, IC_YUZ, DERIN = H("302338"), H("44334D"), H("211827"), H("514652"), H("17121D")
ATKI, ATKI_A, ATKI_G, ATKI_D = H("291D30"), H("3B2B43"), H("1B1321"), H("120E18")
KREM_, KREM_A, KREM_G = H("A6A3A2"), H("BFBAB4"), H("7F7977")          # tarif BAA99A: sahne ışığında tenle karışmasın diye bir tık gri
BORDO, KREM_S, SIYAH, TOKA = H("641A1E"), H("D8BF9E"), H("17161A"), H("6E6C70")
sar = lambda a: np.mod(a + np.pi, 2 * np.pi) - np.pi


def ton(h, orta, acik, koyu, derin=None):
    """kıvrım yüksekliğinden (h, -1..1) 3 ton: çukur koyu, sırt açık"""
    k, a = ss(-.15, -.55, h)[:, None], ss(.35, .75, h)[:, None]; c = orta * (1 - k) + koyu * k; c = c * (1 - a) + acik * a
    if derin is not None: d = ss(-.65, -.95, h)[:, None]; c = c * (1 - d) + derin * d
    return c


def kivrim(a, y, y0, y1, tohum):
    """uzun düşey kumaş kıvrımları (-1..1): y0'da başlar, y1'e doğru derinleşir, aşağı indikçe hafif kayar"""
    r = np.random.RandomState(tohum); g = ss(y0, y1, y); h = np.zeros(len(a))
    for c in np.linspace(-np.pi, np.pi, 15, endpoint=False):
        c = c + r.uniform(-.13, .13); en = r.uniform(.085, .15); bas = r.uniform(0, .45); kay = r.uniform(-.16, .16); d = sar(a - c - kay * g) / (en * (1 + .5 * g)); s_ = 1 if r.rand() < .62 else -1
        h += s_ * np.exp(-d * d) * ss(bas, bas + .4, g) * r.uniform(.6, 1.0)
    return np.clip(h, -1, 1)


def ceket(G):
    o, T, j = G.o, G.T, G.j; nz = j["Neck"][2]; cz = j["Hips"][2]; et = G.diz - .045 * o; bel = G.belY; kol = .27; r = np.random.RandomState(11)
    B = T.govde_boru(et - .05, 1.17 * o, lambda y, A: (.024 - .006 * np.exp(-((y - bel) / (.07 * o)) ** 2) + .034 * ss(bel - .02, et, y)) * o, sark=.13)
    def alan(p):
        d, fi, w = T.Y.isaretli(p, 8); kw = T.Y.al(T.kolW, fi, w); t = np.where(p[:, 0] > 0, T.kol_t(p, "Left")[0], T.kol_t(p, "Right")[0])
        pay = .0185 + .010 * np.exp(-((t - kol + .02) / .07) ** 2) * ss(.2, .6, kw)                    # omuz ucu dışa taşan kalın kıvrım
        return Y.smin(d - pay * o + .3 * kw * ss(kol + .10, kol + .20, t), T.boru_uzak(p, B), .016)
    v, f = K.sdf_ag(alan, [-.62, et - .06, -.36], [.62, 1.45 * o, .38], h=.0092, yum=1.5, duz=6)
    v, f = K.kes(v, f, (G.boyun + .004 * o - v[:, 1]) - .35 * (v[:, 2] - nz))                          # yaka ağzı (atkının altında)
    s0 = G.evi, G.koltuk; G.evi, G.koltuk = .034, (.100 if G.g == "m" else .074)
    for sd, y_ in Y.YON.items(): v, f = K.kes(v, f, np.where(v[:, 0] * y_ > .04, G.kol_evi(v, sd), .05))
    G.evi, G.koltuk = s0
    on = lambda y: np.interp(y, [et, G.kalca, bel, 1.24 * o, 1.36 * o], np.array([.112, .078, .066, .086, .092]) * (1 if G.g == "m" else .90) * o)
    v, f = K.kes(v, f, np.where(v[:, 2] > cz, np.abs(v[:, 0]) - on(v[:, 1]), .05))                      # açık ön: göğüste geniş, belde dar, etekte geniş
    yy = G.kalca - .015 * o
    v, f = K.kes(v, f, np.where((np.abs(v[:, 0]) > .07) & (v[:, 1] < yy), np.abs(v[:, 2] - cz - .012) - .003 * o - .075 * np.maximum(yy - v[:, 1], 0), .05))   # yan yırtmaç
    v, f = K.en_buyuk(v, f, en_az=.03) if False else K.en_buyuk(v, f); v = K.kenar_duz(v, f, sig=.008); v = G.it(v, .0090, 3)
    a = np.arctan2(v[:, 0], v[:, 2] - cz); h = kivrim(a, v[:, 1], 1.22 * o, et, 5); gb = ss(1.24 * o, bel, v[:, 1]); alt = ss(bel, et, v[:, 1])
    capraz = .55 * np.sin((v[:, 1] / o) * 58 + 2.2 * np.abs(a)) * np.exp(-((v[:, 1] - bel) / (.075 * o)) ** 2) * ss(.5, 1.1, np.abs(a))      # belde sıkışma kıvrımı
    n = K.normaller(v, f); v = v + n * ((h * (.0030 * gb + .0125 * alt) + capraz * .0035) * o)[:, None]; v = K.duzle(G.it(v, .0070, 2), f, 2)
    # etek ucu: ön kısa, düzensiz dalga + sivri yırtıklar (gerçek kesim)
    a = np.arctan2(v[:, 0], v[:, 2] - cz); uc = et + .050 * o * ss(-.2, .5, np.cos(a)) + .007 * o * np.sin(a * 5 + 1) + .005 * o * np.sin(a * 13)
    for c in np.linspace(-np.pi, np.pi, 24, endpoint=False):
        c = c + r.uniform(-.10, .10); en, d = r.uniform(.030, .080), r.uniform(.010, .036) * (2.0 if r.rand() < .16 else 1); q = sar(a - c) / en; uc = uc + d * o * np.maximum(1 - np.abs(q + .35 * np.sin(v[:, 1] * 90)), 0)
    v, f, h, capraz = K.kes(v, f, v[:, 1] - uc, h, capraz); m = K.en_buyuk(v, f, h, capraz); v, f, h, capraz = m[:4]
    W = K.agirlik(v, f, T.Y, T.W, 45); hp = np.zeros(W.shape[1]); hp[T.P.i("Hips")] = 1; a = np.arctan2(v[:, 0], v[:, 2] - cz)
    ob = (ss(G.kalca + .03 * o, G.kalca - .10 * o, v[:, 1]) * (.38 + .42 * np.exp(-(v[:, 0] / (.060 * o)) ** 2)) * np.where(np.cos(a) < 0, 1, .45))[:, None]; W = W * (1 - ob) + hp * ob   # arka etek bacağa yapışmaz
    V2, F2, src, ast = K.cift_yuz(v, f, .0052 * o, 1.35); c = ton(h * (.35 + .65 * ss(bel + .15, G.kalca, v[:, 1])) + .6 * capraz, KUMAS, KUMAS_A, KUMAS_G, DERIN); c = K.komsu(f, len(v)) @ c
    c = np.where((ast > .6)[:, None], IC_YUZ, np.where((ast > .2)[:, None], KUMAS_A, c[src]))
    T.ekle("palto", V2, F2, c, W[src]); G.carp.append((v, f)); G.yuzey(v, f, W); G.hedef["palto"] = 11000


def atki(G):
    """4 kat: her biri boynu dolanan, ağırlığıyla aşağı çökmüş kumaş şeridi. Kesit kapalı halka değil: içeriden çıkar, dışa devrilir, altına kıvrılır"""
    o, T, j = G.o, G.T, G.j; N = j["Neck"]; k = 1.0 if G.g == "m" else .93; nu, nv = 150, 26; u = np.linspace(0, 2 * np.pi, nu, endpoint=False); s = np.linspace(0, 1, nv); U, S = np.meshgrid(u, s, indexing="ij"); on = np.cos(U); gf = T.f[(T.kolW < .4)[T.f].all(1)]; T0 = K.Yuzey(T.v, gf)
    #        taban y,  yarıçap, en, taşma, eğim (yan), eğim yönü, V derinliği, tohum
    KAT = ((-.022, .092, .090, .044, .008, 1.9, .070, 3), (.004, .082, .076, .039, -.012, 1.2, .046, 8), (.026, .074, .064, .033, .011, 2.4, .032, 14), (.044, .066, .050, .025, -.008, 1.6, .026, 21))
    for i, (y0, r0, en, tas, eg, ey, V_, th) in enumerate(KAT):
        r = np.random.RandomState(th); dal = sum(r.uniform(.3, 1) * np.sin(q * U + r.uniform(0, 6)) for q in (2, 3, 5)) / 2
        sar_ = np.exp(-np.abs(sar(U)) / .55); arka = ss(-.1, -.9, on)
        cap = np.zeros_like(U)                                                                       # çapraz ilerleyen kırışıklar
        for q in range(9): c = r.uniform(0, 2 * np.pi); e_ = r.uniform(.8, 1.7) * (1 if r.rand() < .7 else -1); d = sar(U - c - e_ * (S - .5)) / r.uniform(.07, .13); cap += (1 if q % 3 else -1.2) * np.exp(-d * d) * r.uniform(.5, 1)
        cap = np.clip(cap, -1, 1) * np.sin(np.pi * np.clip(S * 1.05, 0, 1)) ** .6
        kab = np.sin(np.pi * S ** 1.45) ** .85                                                      # taşma en çok alt yarıda: kumaş çöker
        rr = r0 * (1 + .05 * dal) + tas * kab * (1 + .22 * dal + .22 * arka) - .014 * ss(.80, 1, S) + .0062 * cap
        yk = y0 + eg * np.cos(U - ey) * 1.6 + .006 * dal + en * (.50 - S) * (1 + .18 * arka) - .010 * kab - (0 if G.g == "m" else .010 + .016 * i / 3) - V_ * sar_ * (.35 + .65 * S) + .010 * arka + .0025 * cap
        P = np.stack([np.sin(U) * rr * 1.06 * k * o, N[1] + yk * o, N[2] + .004 + np.cos(U) * rr * (.98 + .10 * sar_) * k * o], -1).reshape(-1, 3)
        f = K.izgara_yuz(nv, nu, True); f = (f % nu) * nv + f // nu; n = K.normaller(P, f); d_ = P - N; d_[:, 1] = 0
        if (n * d_).sum() < 0: f = f[:, ::-1]
        for Yq, pay in ((T0, .008), (K.Yuzey(*G.cek), .009)):                                        # omza / cekete yaslanır, içine girmez
            for _ in range(3):
                q, fi, w, _u = Yq.yakin(P); n_ = nrm(Yq.al(Yq.n, fi, w)); sd = ((P - q) * n_).sum(1); it_ = np.maximum(pay * o - sd, 0) * (_u < .05); P = K.duzle(P + n_ * it_[:, None], f, 5)
        P = K.duzle(P, f, 4); W = K.agirlik(P, f, T.Y, T.W, 30); A = T.P; ek = np.zeros(W.shape[1]); ek[A.i("Neck")] = .45 + .10 * i; ek[A.i("UpperChest")] = 1 - ek[A.i("Neck")]; b = np.clip(.45 + .18 * i, 0, 1); W = W * (1 - b) + ek * b
        kol_ = [x for x, ad in enumerate(A.ad) if "Arm" in ad or "Hand" in ad]; W[:, kol_] *= .3; W /= W.sum(1, keepdims=True)
        sf = S.ravel(); h = cap.ravel() * .8 - .9 * ss(.86, 1, sf) - .7 * ss(.16, 0, sf); c = ton(h, ATKI, ATKI_A, ATKI_G, ATKI_D); V2, F2, src, ast = K.cift_yuz(P, f, .0050 * o, 1.4)
        T.ekle("atki", V2, F2, np.where((ast > .6)[:, None], ATKI_G, c[src]), W[src]); G.hedef["atki"] = 2600


def bacak_kivrim(G, p):
    """pantolon: kasıkta çapraz, dizde ön/arka kıvrım"""
    o, j = G.o, G.j; v = p["v"]; ba = np.where(v[:, 0] > 0, 1, -1); x = np.abs(v[:, 0]); y = v[:, 1]; ky = j["LeftUpperLeg"][1] - .03 * o; n = K.normaller(v, p["f"])
    ks = np.sin(((y - ky) * .85 + x * .75) / o * 105) * np.exp(-((y - ky) / (.055 * o)) ** 2) * ss(.015, .05, x); dz = np.sin((y - G.diz) / o * 92 + ba * 1.5 * v[:, 2] / o * 12) * np.exp(-((y - G.diz - .01) / (.050 * o)) ** 2); h = np.clip(ks + dz, -1, 1)
    p["v"] = v + n * (h * .0030 * o)[:, None]; p["c"] = ton(h * .9, np.asarray(p["c"], float), KREM_A, KREM_G)


def ss_kabuk_yirtik(G):
    o, T, j = G.o, G.T, G.j; son = lambda ad: [q for q in T.parca if q["ad"] == ad][-1]
    dar.tak(G); G.ten_kol(0.0, 2.0); G.ic(KREM_, kol=0, yaka=.012)
    p = son("ic"); v = p["v"]; a = np.abs(v[:, 0]); h = .8 * np.sin((v[:, 1] * .9 - a * .8) / o * 95) * np.exp(-(((v[:, 1] - 1.23 * o) / (.05 * o)) ** 2 + ((a - .115 * o) / (.035 * o)) ** 2)) + .7 * np.sin((v[:, 1] + .35 * a) / o * 70) * np.exp(-((v[:, 1] - G.belY - .045 * o) / (.035 * o)) ** 2)
    p["v"] = v + K.normaller(v, p["f"]) * (h * .0024 * o)[:, None]; p["c"] = ton(h, np.asarray(p["c"], float), KREM_A, KREM_G)        # koltuk altı + bel kıvrımı
    G.pantolon(KREM_ * .97, G.ay + .015 * o, .010, False, True); W_p = son("pant"); bacak_kivrim(G, W_p)
    G.yuzey(W_p["v"], W_p["f"], W_p["W"]); G.dis(G.kalca - .25 * o, True); G._dn = None; G.yz(); n0 = len(T.parca); G.kemer(SIYAH, .032, -.030)
    for q in T.parca[n0:]:
        if q["ad"] == "toka": q["c"] = np.tile(TOKA, (len(q["v"]), 1))
    ceket(G); G.cek = G.carp[-1]; atki(G)
    G.kolluk(BORDO * .8, 1.40, 1.80, (), yanlar=("Left",), pay=.0050); W_k = son("kolluk"); G.kol_sargi(BORDO, 1.42, 1.78, 4, yanlar=("Left",), pay=.0066)       # üst üste sarılı bordo bant
    for t in (1.415, 1.770): uzuv_halka(G, W_k, "Left", "kol", t, .0085, KREM_S, kal=.0060, yuk=.0075)


if __name__ == "__main__":
    g = sys.argv[1]; os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); G = Kn("ss_kabuk_yirtik", g); ss_kabuk_yirtik(G); G.yaz("ss_kabuk_yirtik", "ozgun"); print("BITTI ss_kabuk_yirtik", g)
