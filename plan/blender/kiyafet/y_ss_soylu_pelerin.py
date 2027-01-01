"""ss_soylu_pelerin: Kizoku Gaitō — 2026-12-28. Kaynak: Hiashi (refs/anime/hiashi.jpg: beyaz kimono derin V yaka, üstte koyu yeşil-gri haori)
+ oyundaki tanım ("bileğe inen beyaz kimono ve lacivert obi üstüne önü açık koyu yeşil uzun cübbe (geniş kollar), lacivert açık burunlu bot").
  - BİLEĞE İNEN BEYAZ KİMONO: derin V yaka (göğüs görünür), bileğe inen kol, yanları hafif yırtmaçlı; LACİVERT OBİ
  - üstte ÖNÜ AÇIK KOYU YEŞİL UZUN CÜBBE: baldıra iner, GENİŞ KOLLAR, koyu yaka bandı
python y_ss_soylu_pelerin.py <m|f>  → _tmp/kiyafet_bl/ozgun/ss_soylu_pelerin_<g>.bin, sonra bitir.sh ss_soylu_pelerin mf"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kanon_k import *
import dar

BEYAZ_ = R(.900, .900, .890); BEYAZK = R(.700, .700, .700); LAC = R(.150, .170, .300); YESIL = R(.280, .310, .250); YESILK = R(.160, .180, .140)


def ss_soylu_pelerin(G):
    o, T, j = G.o, G.T, G.j
    dar.tak(G); G.pantolon(BEYAZ_ * .96, G.ay + .020 * o, 0, False, False); G.ten_gogus(G.belY + .080 * o)
    et = G.ay + .060 * o
    G.ust("kimono", BEYAZ_, BEYAZK, (G.kalca - et) / o, "capraz", kol=1.84, kol_gen=.024, gen=.024, kat=.010, vy=G.boyun - .200 * o, eri=BEYAZ_ * .97, eri_en=.020, biye_en=.0050, yirt=.20, bel=True, ucgen=7600)
    G.sirt_pant_sil(et + .040 * o)
    W_k = [q for q in T.parca if q["ad"] == "kimono"][-1]; G.yuzey(W_k["v"], W_k["f"], W_k["W"]); G.kusak(LAC, aci=0, kat=3, uc=False)
    eh = G.ay + .300 * (G.diz - G.ay)
    G.ust("haori", YESIL, YESILK, (G.kalca - eh) / o, "acik", kol=1.80, kol_gen=.058, gen=.046, kat=.012, ac=(.100, .120), eri=YESILK, eri_en=.024, biye_en=.0060, yirt=.30, bel=False, ucgen=8000)
    G.hedef.update({"kimono": 7000, "haori": 7600})


if __name__ == "__main__":
    g = sys.argv[1]; os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); G = Kn("ss_soylu_pelerin", g); ss_soylu_pelerin(G); G.yaz("ss_soylu_pelerin", "ozgun"); print("BITTI ss_soylu_pelerin", g)
