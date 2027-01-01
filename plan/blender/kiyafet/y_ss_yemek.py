"""ss_yemek: Shoku Haori (yalnız erkek) — 2026-12-28. Kaynak: Chōji (refs/anime/choji.jpg) + oyundaki tanım
("食 amblemli kırık beyaz tişört üstüne geniş kollu kısa yeşil ceket, gümüş plakalı kırmızı kemer, koyu kırmızı kapri, siyah açık burunlu bot").
  - göğsünde kırmızı 食 yazılı KIRIK BEYAZ TİŞÖRT
  - önü açık KISA YEŞİL CEKET: belde biter, geniş üç çeyrek kol; boyunda BEYAZ ATKI (kaynaktaki gibi)
  - GÜMÜŞ PLAKALI KIRMIZI KEMER; baldır ortasında biten KOYU KIRMIZI KAPRİ, altında açık baldır
python y_ss_yemek.py m  → _tmp/kiyafet_bl/ozgun/ss_yemek_m.bin, sonra bitir.sh ss_yemek m"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kanon_k import *
import dar

KREM = R(.880, .850, .760); YESIL = R(.260, .420, .330); YESILK = R(.160, .280, .210); KIZIL = R(.700, .140, .130); BORDO = R(.360, .110, .110)
GUMUS = R(.600, .615, .650); BEYAZ_ = R(.900, .900, .920)


def ss_yemek(G):
    o, T, j = G.o, G.T, G.j
    dar.tak(G); pa = .42; G.alt(KREM, BORDO, kol=.40, sargi=None, pa=pa, bol=.007, yaka=.016)
    G.ten_bacak(G.ay + .030 * o, G.ay + (pa + .03) * (G.diz - G.ay))
    W_i = [q for q in T.parca if q["ad"] == "ic"][-1]; G.yuzey(W_i["v"], W_i["f"], W_i["W"]); G.yz()
    G.kanji("食", G.cevre(np.radians([0.0]), [G.belY + .072 * o])[0], .078, KIZIL, yuzey=(W_i["v"], W_i["f"]), pay=.0035)
    P, N = G.halka("kemer", G.belY - .040 * o, .036, .0100, KIZIL)                            # gümüş plakalı kırmızı kemer
    e = G.kv, G.kW; G.kv, G.kW = W_i["v"], W_i["W"]
    for a in (-135, -90, -45, 0, 45, 90, 135, 180):
        p, X_, Z_ = G._yer(P, N, a); vv, ff = Y.kutu(p + Z_ * .0110, X_, UP, Z_, .015 * o, .013 * o, .0040, .0016); G.giy("plaka", vv, ff, GUMUS)
    G.kv, G.kW = e
    et = G.belY - .012 * o
    G.ust("ceket", YESIL, YESILK, (G.kalca - et) / o, "acik", kol=1.38, kol_gen=.046, gen=.026, ac=(.100, .105), eri=YESIL * .88, eri_en=.014, biye_en=.0060, yirt=.0, bel=False, ucgen=6400)
    G.atki(BEYAZ_ * .96, kalin=.026, uc=(), dy=-.004); G.atki(BEYAZ_, kalin=.026, uc=((-1, .20, 48), (1, .15, 34)), dy=.020)
    G.hedef.update({"plaka": 600, "ceket": 6400, "kanji": 900})


if __name__ == "__main__":
    g = sys.argv[1]; os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); G = Kn("ss_yemek", g); ss_yemek(G); G.yaz("ss_yemek", "ozgun"); print("BITTI ss_yemek", g)
