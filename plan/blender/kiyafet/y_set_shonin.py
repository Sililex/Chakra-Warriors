"""set_shonin: Shōnin Shōzoku (erkek + kadın) — 2026-12-28, BAŞTAN, ÖZGÜN TASARIM (eski model kullanılmaz). Gezgin tüccar.
  - hardal kosode (uyluk ortası, krem çapraz yaka), önünde kiremit önlük, dar kuşak, yanda para kesesi
  - önü açık koyu çivit kısa haori, sırtta sade terazi işareti (kendi çizimimiz); dar koyu pantolon, baldır sargısı, sandalet
python y_set_shonin.py <m|f>"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kanon_k import *
import dar
from scipy.spatial import cKDTree
from y_ss_kabuk_cocuk import ton
from y_set_shakunetsu import ekle_kat

H = K.hexc
HAR, HAR_A, HAR_G = H("8F7140"), H("A58552"), H("5E4826"); CIV, CIV_A, CIV_G = H("2F3B57"), H("3F4E70"), H("1C2438"); KIR, KIR_G = H("7C4030"), H("512719"); KREM = H("D9CFB6"); KOYU = H("2A2826"); SARGI_ = H("CFC8B8")


def terazi(u, w):
    """terazi: dik sap, yatay kol, iki yanda asılı kefe"""
    d = np.minimum(np.maximum(np.abs(u) - .06, np.abs(w) - .80), np.maximum(np.abs(w - .55) - .06, np.abs(u) - .82)); d = np.minimum(d, np.maximum(np.abs(w + .80) - .07, np.abs(u) - .34)); x = np.abs(u) - .70
    ip = np.maximum(np.abs(np.abs(x) - .26 * np.clip((.55 - w) / .65, 0, 1)) - .035, np.abs(w - .22) - .33); kefe = np.maximum(np.hypot(x, w + .10) - .30, w + .10); return np.minimum(d, np.minimum(ip, kefe))


def govde(G, ad, pay, kolpay, KOL, et, etek, h_, renk, on_ac=None, yan_ac=None, ek=()):
    """bedenden 'pay' uzakta tek parça üst giysi: kesilmiş ağ, ağırlık ve ölçüler"""
    o, T, j = G.o, G.T, G.j; nz, cz = j["Neck"][2], j["Hips"][2]; yk = G.boyun + (.012 if on_ac else .020) * o
    kt = lambda p: np.where(p[:, 0] > 0, T.kol_t(p, "Left")[0], T.kol_t(p, "Right")[0])
    kolda = lambda v: (np.abs(v[:, 0]) > .13 * o) & ((v[:, 1] > G.belY + .035 * o) | (np.abs(v[:, 0]) > (.27 if etek > .07 else .22) * o + .5 * np.maximum(G.belY - v[:, 1], 0)))
    B = T.govde_boru(et - .05, G.belY + .11 * o, lambda y, A: (pay + .001 + etek * ss(G.belY, et, y) * (1 + (.60 * np.maximum(-np.cos(A), 0) if etek > .07 else 0))) * o, sark=.05)
    def alan(p):
        g = ss(.35, max(KOL, .8), kt(p)) * kolda(p) * (ss(.165 * o, .225 * o, np.abs(p[:, 0])) if .5 < KOL < 1.1 else 1); d = T.Y.isaretli(p, 8)[0] - (pay + kolpay * g) * o
        return Y.smin(np.where((p[:, 1] < G.kalca - .02 * o) & ~kolda(p), np.maximum(d, .02), d), T.boru_uzak(p, B), .012)
    v, f = K.sdf_ag(alan, [-.70, et - .05, -.40], [.70, yk + .06, .42], h=h_, yum=1.4, duz=5); ust = lambda v: yk - v[:, 1] - .36 * (v[:, 2] - nz)
    L = [ust, lambda v: np.where(kolda(v) & (np.abs(v[:, 0]) > ((.250 if pay > .025 else .205) * o if .5 < KOL < 1.1 else .195 * o if KOL <= .5 and pay > .025 else 0)), KOL - kt(v), .5), lambda v: np.where(kolda(v), .05, v[:, 1] - et)]
    if on_ac: L.append(lambda v: np.where((v[:, 2] > nz - .01 * o) & ~kolda(v), np.abs(v[:, 0]) - on_ac * o - .05 * np.maximum(G.belY - v[:, 1], 0), .20))
    if yan_ac: L.append(lambda v: np.where((v[:, 1] < yan_ac + .03) & ~kolda(v), np.abs(v[:, 2] - cz) - .20 * np.maximum(yan_ac - v[:, 1], -.02), .05))
    for s in L + list(ek): v, f = K.kes(v, f, s(v))
    v, f = K.en_buyuk(v, f); v = K.kenar_duz(v, f, sig=.007); v = G.it(v, pay * .52, 3); n = K.normaller(v, f); kd = kolda(v); t = np.where(kd, kt(v), 0); a = np.arctan2(v[:, 0], v[:, 2] - cz)
    h = np.cos(a * 7 + .6 * np.sin(a * 3)) * ss(G.kalca, et, v[:, 1]) * ~kd + .7 * np.sin(t * 16 + 4 * v[:, 2] / o) * ss(.5, .9, t); v = v + n * (h * .0022 * o)[:, None]
    g = (ss(G.kalca + .02 * o, G.kalca - .10 * o, v[:, 1]) * ~kd)[:, None]; W = K.agirlik(v, f, T.Y, T.W, 30) * (1 - g) + K.agirlik(v, f, T.Y, T.W, 160) * g; V2, F2, src, ast = K.cift_yuz(v, f, .0046 * o, 1.35)
    c = [V2, F2, np.where((ast > .6)[:, None], renk[2], ton(h * .18, *renk)[src]), W[src]]; return c, (v, f, W, n), kd, t, ust


def kosode(G):
    o, j = G.o, G.j; nz = j["Neck"][2]; et = G.diz + .095 * o; c, k, kd, t, ust = govde(G, "palto", .0120, .002, .36, et, .034, .0092, (HAR, HAR_A, HAR_G), yan_ac=G.kalca - .035 * o); v, f, W, n = k
    on = (v[:, 2] > nz - .025 * o) & ~kd & (v[:, 1] > G.belY + .012 * o); ek = .42 * np.maximum(G.boyun - v[:, 1], 0); k1, k2 = v[:, 0] + .050 * o - ek, -v[:, 0] + .050 * o - ek; en = .0150 * o; cz = j["Hips"][2]
    onluk = np.where((v[:, 2] > cz) & (v[:, 1] < G.belY), np.minimum(.098 * o - np.abs(v[:, 0]), v[:, 1] - et - .030 * o), -.05)
    c = ekle_kat(c, [(k, np.where(kd, -.05, .011 * o - ust(v)), .0030 * o, KREM), (k, (np.where(on, np.minimum(en - k2, k1), -.05), en + k2), .0018 * o, KREM), (k, (np.where(on, en - k1, -.05), en + k1), .0032 * o, KREM), (k, np.where(kd, -.05, .009 * o - (v[:, 1] - et)), .0018 * o, HAR_G),
                     (k, onluk, .0040 * o, KIR), (k, np.where(onluk > 0, .008 * o - onluk, -.05), .0056 * o, KIR_G)])
    G.T.ekle("palto", *c); G.carp.append((v, f)); G.yuzey(v, f, W)


def haori(G):
    o, T, j = G.o, G.T, G.j; nz = j["Neck"][2]; et = G.kalca - .075 * o; c, k, kd, t, ust = govde(G, "palto", .0300, .020, 1.46, et, .026, .0096, (CIV, CIV_A, CIV_G), on_ac=.058); v, f, W, n = k
    l = np.unique(np.concatenate([np.asarray(x) for x in K.donguler(f)])); l = l[~kd[l] & (v[l, 1] > et + .02 * o)]; q = cKDTree(v[l]).query(v)[0]; q = K.komsu(f, len(v)) @ q                 # yaka bandı ön kenarı izler
    c = ekle_kat(c, [(k, np.where(kd, -.05, .010 * o - (v[:, 1] - et)), .0022 * o, CIV_G), (k, np.where(kd & (t > .5), -.05, .018 * o - q), .0034 * o, KOYU), (k, np.where(kd, .012 * o - (1.46 - t) * .24 * o, -.05), .0022 * o, CIV_G)])
    T.ekle("palto", *c); G.carp.append((v, f)); G.yuzey(v, f, W); m = np.flatnonzero((v[:, 2] < nz) & (np.abs(v[:, 0]) < .013 * o) & (np.abs(v[:, 1] - G.boyun + .135 * o) < .013 * o)); G.desen(v[m[0]], .044, terazi, KREM, ad="palto", yuzey=(v, f), pay=.0060, bol=2); G.hedef["palto"] = 4600


def set_shonin(G):
    o = G.o; dar.tak(G); pa = G.ay + .46 * (G.diz - G.ay); G.ic(KOYU, kol=.30, yaka=.018); G.pantolon(KOYU, pa); G.ten_kol(1.28, 1.99); G.ten_bacak(G.ay + .02 * o, pa + .012 * o); G.baldir_sargi(SARGI_, pa + .008 * o)
    G.dis(G.kalca - .25 * o, True); G._dn = None; G.yz(); kosode(G); G._dn = None; G.yz(); P, N = G.halka("kemer", G.belY + .004 * o, .036, .0060, KIR_G); G.bP, G.bN = P, N; G.kese(HAR_G, 9); haori(G)


if __name__ == "__main__":
    g = sys.argv[1]; os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); G = Kn("set_shonin", g); set_shonin(G); G.yaz("set_shonin", "ozgun"); print("BITTI set_shonin", g)
