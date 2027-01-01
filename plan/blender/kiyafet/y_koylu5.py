"""Beş gündelik kıyafet (erkek + kadın) — 2026-12-28, BAŞTAN, ÖZGÜN TASARIM (eski modeller kullanılmaz):
set_hyakusho çiftçi, set_rodosha işçi, set_kodomo çocuk, set_rojin yaşlı, set_kizoku soylu. Köy kalabalığı giyer: detay düşük tutulur.
python y_koylu5.py <set> <m|f>"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kanon_k import *
import dar
from scipy.spatial import cKDTree
from y_set_shonin import govde
from y_set_shakunetsu import ekle_kat

H = K.hexc; KREM, KOYU, SARGI_ = H("D9CFB6"), H("2A2826"), H("CFC8B8")
def uclu(a, b, c): return H(a), H(b), H(c)


def cekic(u, w): return np.minimum(np.maximum(np.abs(u) - .10, np.abs(w + .16) - .74), np.maximum(np.abs(u - .06) - .52, np.abs(w - .58) - .24))
def firildak(u, w):
    r, a = np.hypot(u, w), np.arctan2(w, u); b = (a % (np.pi / 2)) / (np.pi / 2); return np.minimum(np.maximum(r - .92 * (1 - .62 * b), .10 - b * r), r - .13)
def hilal(u, w):
    ay = np.maximum(np.hypot(u, w - .18) - .66, .56 - np.hypot(u - .20, w - .34)); return np.minimum(ay, np.maximum(np.abs(w + .72 - .09 * np.sin(u * 7)) - .06, np.abs(u) - .82))


def giysi(G, renk, pay, kolpay, KOL, et, etek, on_ac=None, yan_ac=None, yirt=None, bant=KREM, sik=.0094, mon=None, mon_renk=KREM, hedef=5000, kesim=None, mon_boy=.042, mon_y=.135):
    """bir kat üst giysi: yirt = (x, başlangıç yüksekliği, açılma) önde yürüyüş açıklığı; bant = yaka rengi"""
    o, T, j = G.o, G.T, G.j; nz, cz = j["Neck"][2], j["Hips"][2]; ac = None
    if yirt: ac = lambda v: np.where((v[:, 1] < yirt[1]) & (v[:, 2] > cz), np.abs(v[:, 0] - yirt[0] * o) - yirt[2] * np.maximum(yirt[1] - v[:, 1], -.02), .05)
    c, k, kd, t, ust = govde(G, "palto", pay, kolpay, KOL, et, etek, sik, renk, on_ac=on_ac, yan_ac=yan_ac, ek=tuple(x for x in (ac, kesim) if x)); v, f, W, n = k; G_ = renk[2]
    L = [(k, np.where(kd, -.05, .010 * o - (v[:, 1] - et)), .0020 * o, G_), (k, np.where(kd & (np.abs(v[:, 0]) > ((.250 if pay > .025 else .205) * o if .5 < KOL < 1.1 else .195 * o if KOL <= .5 and pay > .025 else 0)), .012 * o - (KOL - t) * .24 * o, -.05), .0022 * o, G_)]
    if ac: L.append((k, np.where(kd, -.05, .011 * o - ac(v)), .0024 * o, G_))
    if on_ac:                                                                                       # açık ön: bant kumaş kenarını izler
        l = np.unique(np.concatenate([np.asarray(x) for x in K.donguler(f)])); l = l[~kd[l] & (v[l, 1] > et + .02 * o)]; q = cKDTree(v[l]).query(v)[0]; q = K.komsu(f, len(v)) @ q; L.append((k, np.where(kd & (t > .5), -.05, .019 * o - q), .0034 * o, bant))
    else:
        on = (v[:, 2] > nz - .025 * o) & ~kd & (v[:, 1] > G.belY + .014 * o); e = .42 * np.maximum(G.boyun - v[:, 1], 0); k1, k2 = v[:, 0] + .051 * o - e, -v[:, 0] + .051 * o - e; en = .0152 * o
        L += [(k, np.where(kd, -.05, .011 * o - ust(v)), .0032 * o, bant), (k, (np.where(on, np.minimum(en - k2, k1), -.05), en + k2), .0018 * o, bant), (k, (np.where(on, en - k1, -.05), en + k1), .0033 * o, bant)]
    T.ekle("palto", *ekle_kat(c, L)); G.carp.append((v, f)); G.yuzey(v, f, W); G.hedef["palto"] = hedef
    if mon: m = np.flatnonzero((v[:, 2] < nz) & (np.abs(v[:, 0]) < .013 * o) & (np.abs(v[:, 1] - G.boyun + mon_y * o) < .013 * o)); G.desen(v[m[0]], mon_boy, mon, mon_renk, ad="palto", yuzey=(v, f), pay=.0060, bol=2); G.hedef["palto"] = hedef
    G._dn = None; G.yz()


def alt(G, pant, paca, kol, sargi=True, ic=KOYU):
    o = G.o; dar.tak(G); pa = G.ay + paca * (G.diz - G.ay); G.ic(ic, kol=.30, yaka=.018); G.pantolon(pant, pa); G.ten_kol(kol, 1.99); G.ten_bacak(G.ay + .02 * o, pa + .012 * o)
    if sargi: G.baldir_sargi(SARGI_, pa + .004 * o)
    G.dis(G.kalca - .25 * o, True); G._dn = None; G.yz()


def kusak(G, renk, en, kordon=None, aci=None, dy=.004):
    o = G.o; P, N = G.halka("kemer", G.belY + dy * o, en, .0062, renk)
    if kordon is not None: G.halka("kemeri", G.belY + dy * o, .0085, .0092, kordon)
    if aci is not None: p, X_, Z_ = G._yer(P, N, aci); G.uclar(p + Z_ * .008 * o, X_, Z_, renk, boylar=((-1, .060, .08), (1, .085, .04)), en=.0105)


def set_hyakusho(G):
    o = G.o; alt(G, H("2F3A50"), .66, .82); giysi(G, uclu("9A8B69", "AD9E7C", "6B5F45"), .0150, .013, .98, G.kalca - .120 * o, .024, yan_ac=G.kalca - .030 * o, bant=H("4A5670"), hedef=6000); G.halat(H("B79A62"), r=.0085, y=G.belY + .004 * o, aci=25)


def set_rodosha(G):
    o = G.o; alt(G, H("26282E"), .30, 1.22, ic=H("23262E")); giysi(G, uclu("8A4B35", "A05E45", "57291B"), .0165, .016, 1.38, G.kalca - .105 * o, .024, on_ac=.040, bant=KOYU, mon=cekic, hedef=5000); kusak(G, H("3A3F4A"), .038, aci=-32)


def set_kodomo(G):
    o = G.o; alt(G, H("3A3D47"), .92, .62); giysi(G, uclu("4C8580", "5F9A94", "2E5653"), .0150, .013, .80, G.kalca - .085 * o, .024, yan_ac=G.kalca - .025 * o, mon=firildak, hedef=4600); kusak(G, H("8C5A3C"), .034, aci=30)


def set_rojin(G):
    o = G.o; et = G.ay + (.90 if G._g == "m" else .68) * (G.diz - G.ay); alt(G, H("2C2C30"), .52, 1.34); giysi(G, uclu("6C6F78", "7E818B", "474A52"), .0155, .010, 1.50, et, .074, yirt=(.045, G.kalca - .110 * o, .17), sik=.0098, hedef=5600)
    kusak(G, H("3B2F2A"), .044); giysi(G, uclu("4B3D30", "5C4C3D", "2E241B"), .0330, .022, .96, G.kalca - .060 * o, .032, on_ac=.060, bant=H("231C17"), sik=.0098, hedef=4600)


def set_kizoku(G):
    o = G.o; et = G.ay + .68 * (G.diz - G.ay); alt(G, H("22302D"), .52, 1.20); giysi(G, uclu("27493F", "345C50", "162C26"), .0155, .002, .36, et, .074, yirt=(.045, G.kalca - .110 * o, .17), sik=.0098, bant=H("E6DDC8"), hedef=5600)
    kusak(G, H("9A6238"), .062, kordon=H("E6DDC8")); giysi(G, uclu("CFC5AE", "DDD5C2", "9C9179"), .0320, .026, 1.42, G.diz + .060 * o, .064, on_ac=.060, bant=H("27493F"), sik=.0100, mon=hilal, mon_renk=H("27493F"), hedef=5600)


if __name__ == "__main__":
    s, g = sys.argv[1:3]; os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); G = Kn(s, g); globals()[s](G); G.yaz(s, "ozgun"); print("BITTI", s, g)
