"""set_hagoromo: Yotabi Shōzoku (erkek + kadın) — 2026-12-29, BAŞTAN, ÖZGÜN TASARIM (gece yolcusu).
  - gece morundan şafak turuncusuna geçen yolcu paltosu: önü açık, arkası dize iner; üstünde bele inen omuz katı, kenarlar şafak turuncusu, eteğin arkasında büyük tüy
  - boyunda kalın atkı, göğüste ip + kemik tutturma; fildişi kosode, altın kuşak, gül atkı
  - dar pantolon, yalnız sağ ön kolda ve sağ baldırda sargı
python y_hagoromo.py <m|f>"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from y_koylu5 import *

PEL, PEL2, KEH = uclu("3D2F72", "4D3D8C", "241A48"), uclu("47388A", "5A49A6", "2A1F55"), H("E58A5A")   # gece moru + şafak
GUL, SAFAK, SAFRAN, MERCAN = H("A8406F"), H("E8935C"), H("DDA437"), H("D2524A")


def tuy(u, w):
    """eğik tek tüy: yaprak biçimli gövde, sap ve iki yarık"""
    c, s = np.cos(.45), np.sin(.45); x, y = u * c - w * s, u * s + w * c
    en = .34 * np.sqrt(np.clip(1 - ((y - .18) / .80) ** 2, 0, 1)); d = np.where(np.abs(y - .18) < .80, np.abs(x) - en, .3)
    for y0, sg in ((.10, 1), (.42, -1)): d = np.maximum(d, .045 - np.abs(y - y0 - .7 * np.abs(x)) - np.where(x * sg > .05, 0, 1))
    d = np.maximum(d, .030 - np.abs(x)); return np.minimum(d, np.maximum(np.abs(x) - .045, np.abs(y + .72) - .26))


def gecis(G, et):
    """uzun kat: bel altından etek ucuna gece moru > gül > şafak turuncusu (kenar bandı ve iç yüz aynı kalır)"""
    q = max([x for x in G.T.parca if x["ad"] == "palto"][-2:], key=lambda x: len(x["v"])); c = np.array(q["c"], float); y = np.asarray(q["v"])[:, 1]; t = np.clip((G.kalca + .02 * G.o - y) / (G.kalca + .02 * G.o - et), 0, 1)[:, None]
    m = (np.linalg.norm(c[:, :3] - KEH, axis=1) > .10)[:, None]; isik = c[:, :3].mean(1, keepdims=True) / np.mean(PEL[0]); r = np.where(t < .55, PEL[0] + (GUL - PEL[0]) * ss(0, .55, t), GUL + (SAFAK - GUL) * ss(.55, 1.0, t))
    c[:, :3] = np.where(m & (t > 0), np.clip(r * np.clip(isik, .55, 1.25), 0, 1), c[:, :3]); q["c"] = c


def set_hagoromo(G):
    o = G.o; cz = G.j["Hips"][2]; alt(G, H("2A2350"), .55, 1.30); G.ayak_yan = ("Right",); G.kol_sargi(SARGI_, 1.30, 1.95, 7, ("Right",))
    giysi(G, uclu("CFC3AE", "DED4C1", "9A8D7C"), .0150, .010, 1.34, G.kalca - .090 * o, .020, bant=H("4D3D8C"), sik=.0092, hedef=5000)
    kusak(G, SAFRAN, .058, aci=-30)
    et, on_y = G.diz - .070 * o, G.kalca - .060 * o                                                   # uzun kat: önü çok açık, arkası dize iner
    def uzun(v): x, y, z = np.abs(v[:, 0]), v[:, 1], v[:, 2] - cz; return np.where(y > G.belY, .05, y - (et + .012 * o + (on_y - et) * ss(-.060 * o, .070 * o, z)))
    giysi(G, PEL, .0275, .002, .36, et, .070, on_ac=.098, bant=KEH, sik=.0096, hedef=6000, kesim=uzun, mon=tuy, mon_renk=H("F6E6B8"), mon_boy=.125, mon_y=(G.boyun - (G.kalca * .46 + et * .54)) / o); gecis(G, et)
    giysi(G, PEL2, .0520, .018, .98, G.belY - .028 * o, .014, on_ac=.084, bant=KEH, sik=.0096, hedef=7000)
    G._dn = None; G.yz(); y = G.boyun - .085 * o; A = np.linspace(-.62, .62, 30); P = G.cevre(A, np.full(30, y)); m = np.isfinite(P).all(1)      # göğüste ip + tahta tutturma
    if m.sum() > 8: P = Y.yumusat(P[m], 3); P = P + nrm(P * [1, 0, 1]) * .006 * o; G.tel(P, .0036 * o, KEH, "ipuc"); q = P[len(P) // 2]; G.giy("dugum", *Y.kutu(q + [0, 0, .004 * o], R(1.0, 0, 0), UP, R(0, 0, 1.0), .021 * o, .0062 * o, .0060 * o, .0030), H("CFC8B8"))
    G.atki(GUL, kalin=.024, uc=(), dy=.026)


if __name__ == "__main__":
    g = sys.argv[1]; os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); G = Kn("set_hagoromo", g); set_hagoromo(G); G.yaz("set_hagoromo", "ozgun"); print("BITTI set_hagoromo", g)
