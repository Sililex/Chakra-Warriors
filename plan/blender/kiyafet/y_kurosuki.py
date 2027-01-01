"""set_kurosuki: Kurokumo Shōzoku (erkek + kadın) — 2026-12-29 v2, ÖZGÜN TASARIM (fırtına shinobisi).
  - önü kısa, arkası iki sivri kuyruklu kolsuz yelek (kenarı ton sür ton), sırtta büyük bulut + şimşek
  - sol kolda omuzdan bileğe sargı, sağ ön kolda sargı, boyunda kalın atkı, bel arkasında büyük parşömen
  - koyu kolsuz kosode, kumaş obi, kunai kılıfı, dar pantolon, baldır sargısı (zırh yok)
python y_kurosuki.py <m|f>"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from y_koylu5 import *

LAC, PIR, KEMER, BUZ, CELIK, CELIK_G = uclu("202B42", "2E3D5A", "121A29"), H("B08A3E"), H("17191F"), H("9CC7D6"), H("55606E"), H("2B313B")


def simsek(u, w):
    """üç yuvarlaklı bulut, altından inen iri kırık şimşek"""
    b = np.minimum(np.minimum(np.hypot(u + .46, w - .52) - .30, np.hypot(u - .00, w - .66) - .34), np.hypot(u - .48, w - .52) - .28); b = np.maximum(np.minimum(b, np.maximum(np.abs(u) - .50, np.abs(w - .42) - .16)), .28 - w)
    s1 = np.maximum(np.abs(u - .06 - .55 * (w + .05)) - .15, np.abs(w + .10) - .28); s2 = np.maximum(np.abs(u + .02 - .55 * (w + .55)) - .15 * np.clip((w + 1.0) / .75, 0, 1), np.abs(w + .60) - .40); return np.minimum(b, np.minimum(s1, s2))


def parsomen(G, y, r, yari, egim):
    """belin arkasında yatık duran parşömen: gövde, iki uç topuzu, iki bağ"""
    o, cz = G.o, G.j["Hips"][2]; G.yz(); q = G.cevre(np.pi, y)[0]; C = np.array([0, y, q[2] - r * .86]); e = nrm(np.array([[np.cos(egim), np.sin(egim), 0]]))[0]; N, B = np.array([0, 0, -1.0]), np.cross(e, [0, 0, -1.0]); a = -np.linspace(0, 2 * np.pi, 18, endpoint=False)
    W0 = Y.agirlik_kop(G.T, (C + [0, 0, r])[None], G.kv, G.kW)[0]                                    # tek parça sert durur, kola bağlanmaz
    def silindir(ad, x0, x1, rr, renk):
        X = np.linspace(x0, x1, 7); P = C + np.outer(X, e); vv, ff, _ = Y.supur(P, np.tile(N, (7, 1)), np.tile(B, (7, 1)), np.c_[np.cos(a) * rr, np.sin(a) * rr]); G.T.ekle(ad, vv, ff, np.tile(renk, (len(vv), 1)), np.tile(W0, (len(vv), 1)))
    silindir("tomar", -yari, yari, r, H("D3C6A2"))
    for s in (-1, 1): silindir("tomar", min(s * yari, s * (yari + .016 * o)), max(s * yari, s * (yari + .016 * o)), r * 1.16, H("5A2F27")); silindir("tomar", s * yari * .52 - .009 * o, s * yari * .52 + .009 * o, r * 1.07, KEMER)
    G.hedef["tomar"] = 900


def set_kurosuki(G):
    o = G.o; cz = G.j["Hips"][2]; alt(G, H("2D3139"), .62, .34, ic=KEMER); G.kilif(SARGI_, KEMER); G.kol_sargi(SARGI_, 1.12, 1.95, 9); n0 = len(G.T.parca); G.pazu_sargi(SARGI_, .34, 1.08, 8)
    G.T.parca[n0:] = [q for q in G.T.parca[n0:] if np.mean(q["v"][:, 0]) * Y.YON["Left"] > 0]            # pazu sargısı yalnız sol kolda
    giysi(G, uclu("6B7380", "7D8693", "434954"), .0150, .002, .34, G.kalca - .060 * o, .020, bant=H("C9CCCB"), sik=.0092, hedef=5000)
    et, on_y, ya = G.diz - .040 * o, G.kalca - .085 * o, G.kalca - .060 * o
    def kesim(v):                                                                                    # ön kısa, yanlardan arkaya uzar; arkada iki sivri kuyruk
        x, y, z = np.abs(v[:, 0]), v[:, 1], v[:, 2] - cz; uc = et + .75 * np.abs(x - .085 * o); h = uc + (on_y - uc) * ss(-.075 * o, .050 * o, z)
        yar = np.where((z < 0) & (y < ya + .02), x - .24 * np.maximum(ya - y, -.02), .05); return np.where(y > G.belY, .05, np.minimum(y - h, yar))
    giysi(G, LAC, .0300, .002, .36, et - .010 * o, .060, on_ac=.064, bant=H("3A4A68"), sik=.0092, mon=simsek, mon_renk=BUZ, hedef=6500, kesim=kesim, mon_boy=.078, mon_y=.175)
    G.bP, G.bN = G.halka("kemer", G.belY + .004 * o, .066, .0070, H("3E5C6B")); p, X_, Z_ = G._yer(G.bP, G.bN, -32); G.uclar(p + Z_ * .008 * o, X_, Z_, H("3E5C6B"), boylar=((-1, .130, .08), (1, .175, .04)), en=.0140); G._dn = None; G.yz()
    parsomen(G, G.belY + .012 * o, .042 * o, .150 * o, .24)
    G.atki(H("3E5C6B"), kalin=.024, uc=(), dy=.026)


if __name__ == "__main__":
    g = sys.argv[1]; os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); G = Kn("set_kurosuki", g); set_kurosuki(G); G.yaz("set_kurosuki", "ozgun"); print("BITTI set_kurosuki", g)
