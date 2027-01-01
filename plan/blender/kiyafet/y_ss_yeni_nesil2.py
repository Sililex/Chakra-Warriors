"""ss_yeni_nesil2: Shinsedai Haori — 2026-12-28. Kaynak: genç Konohamaru (refs/anime/konohamaru.jpg: boyunda kalın camgöbeği-mavi atkı) + oyundaki tanım
("ortası lacivert biyeli, etek ve kol ağzı lacivert gri-yeşil kutu ceket, boyunda kalın camgöbeği atkı (arkadan uzun sarkan uç), dizin altında biten gri-mor
pantolon, uylukta kılıf, lacivert bilek botu").
  - GRİ-YEŞİL KUTU CEKET: ortadan inen LACİVERT BİYE (fermuar hattı), etek ucu ve kol ağzında LACİVERT bant, uzun kol
  - boyunda KALIN CAMGÖBEĞİ ATKI, arkadan uzun sarkan uç
  - dizin altında biten GRİ-MOR PANTOLON, uylukta kılıf
python y_ss_yeni_nesil2.py <m|f>  → _tmp/kiyafet_bl/ozgun/ss_yeni_nesil2_<g>.bin, sonra bitir.sh ss_yeni_nesil2 mf"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kanon_k import *
import dar
from y_ss_esofman_yirtik import uzuv_halka

GRIYESIL = R(.470, .530, .450); GRIYESILK = R(.300, .350, .280); LAC = R(.120, .150, .260); CAMGOBEGI = R(.150, .560, .620); GRIMOR = R(.420, .390, .460)
SARGI_ = R(.900, .895, .880); KOMUR_ = R(.150, .150, .160)


def ss_yeni_nesil2(G):
    o, T, j = G.o, G.T, G.j
    dar.tak(G); G.ten_bacak(G.ay + .010 * o, G.diz - .040 * o); G.ic(LAC, kol=1.80, yaka=.020)
    G.pantolon(GRIMOR, G.diz - .080 * o, 0, False, False); G.kilif(SARGI_, KOMUR_)
    et = G.kalca - .080 * o
    G.ust("ceket", GRIYESIL, GRIYESILK, (G.kalca - et) / o, "dik", kol=1.86, kol_gen=.016, gen=.024, dik=.006, kat=.012, bel=False, ucgen=6400)
    W_c = [q for q in T.parca if q["ad"] == "ceket"][-1]
    for sd in ("Left", "Right"): uzuv_halka(G, W_c, sd, "kol", 1.83, .030, LAC, kal=.0040, yuk=.0012)   # kol ağzı lacivert
    G.yuzey(W_c["v"], W_c["f"], W_c["W"]); G.dis(G.ay - .010 * o, True); G._dn = (len(G.carp), id(G.carp[-1][0]))
    A = np.linspace(-180, 180, 181); G.cizgi(A, np.full(181, et + .018 * o), LAC, .032, .0035, "etek_bant", kapali=True)   # etek ucu lacivert
    G.yuzey(W_c["v"], W_c["f"], W_c["W"]); G.dis(G.kalca - .25 * o, True); G._dn = None; G.yz()
    G.cizgi(np.zeros(30), np.linspace(G.boyun - .010 * o, et + .034 * o, 30), LAC, .016, .0030, "biye")   # ortada lacivert biye
    G.atki(CAMGOBEGI, .046, ((-1, .10, 10), (1, .42, 22)), dy=.010)                                  # kalın atkı, uzun uç
    G.hedef.update({"ceket": 6000})


if __name__ == "__main__":
    g = sys.argv[1]; os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); G = Kn("ss_yeni_nesil2", g); ss_yeni_nesil2(G); G.yaz("ss_yeni_nesil2", "ozgun"); print("BITTI ss_yeni_nesil2", g)
