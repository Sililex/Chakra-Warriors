"""ss_maskeli_genc: Kamen Wakate — 2026-12-28. Kaynak: genç jōnin Kakashi (refs/anime/kakashi.jpg) + oyundaki tanım ("Konoha takımı, mavi eldiven ve maske").
Eldiven oyunun sargı sisteminden, yüz maskesi yüz eşyasından.
  - YÜKSEK BOĞAZLI KISA KOLLU LACİVERT ÜST, önkolda LACİVERT KOLLUK
  - kısa YEŞİL YELEK (genç beden): dik yaka, önde fermuar, göğüste iki kapaklı cep, sırtta küçük kırmızı girdap
  - LACİVERT PANTOLON, incikte BEYAZ SARGI, sağ uylukta kılıf
python y_ss_maskeli_genc.py <m|f>  → _tmp/kiyafet_bl/ozgun/ss_maskeli_genc_<g>.bin, sonra bitir.sh ss_maskeli_genc mf"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kanon_k import *
import dar
from y_sansho import sarmal_sdf
from y_ss_kimono_etek import corap
from y_ss_esofman_yirtik import uzuv_halka

LAC = R(.120, .150, .260); LACK = R(.070, .085, .160); KIRMIZI = R(.640, .150, .140); YESIL = R(.330, .420, .280); YESILK = R(.200, .270, .170)
SARGI_ = R(.900, .895, .880); KOMUR_ = R(.150, .150, .160)


def ss_maskeli_genc(G):
    o, T, j = G.o, G.T, G.j
    dar.tak(G); G.ten_kol(.40, 1.99); G.ic(LAC, kol=.48, yaka=.062)
    G.kolluk(LACK, 1.20, 1.92, (.35,), pay=.0045)
    G.pantolon(LAC, G.ay + .45 * (G.diz - G.ay), 0, False, False); G.kilif(SARGI_, KOMUR_)
    corap(G, SARGI_, G.ay - .005 * o, G.ay + .56 * (G.diz - G.ay), pay=.0105)
    W_c = [q for q in T.parca if q["ad"] == "cizme"][-1]
    for sd in ("Left", "Right"):
        for t in (1.50, 1.64, 1.78, 1.90): uzuv_halka(G, W_c, sd, "bacak", t, .006, SARGI_ * .84, kal=.0022, yuk=.0008)
        uzuv_halka(G, W_c, sd, "bacak", 1.455, .016, SARGI_ * .96, kal=.0050, yuk=.0016)
    G.ust("yelek", YESIL, YESILK, (G.kalca - (G.belY - .040 * o)) / o, "dik", kol=0, gen=.008, dik=.026, kat=.012, bel=True, ucgen=6000)
    W_y = [q for q in T.parca if q["ad"] == "yelek"][-1]; G.yuzey(W_y["v"], W_y["f"], W_y["W"]); G.yz()
    G.cizgi(np.zeros(26), np.linspace(G.boyun + .030 * o, G.belY - .030 * o, 26), YESILK, .0045, .0026, "fermuar")
    for a in (-30, 30): G.cep(a, G.belY + .140 * o, .056, .054, YESIL * .94, .009, True)
    G.yuzey(W_y["v"], W_y["f"], W_y["W"]); G.yz(); p = G.cevre(np.array([np.pi]), np.array([G.belY + .120 * o]))[0]
    G.desen(p, .045, sarmal_sdf(), KIRMIZI, ad="girdap", yuzey=(W_y["v"], W_y["f"]), pay=.0020)
    G.hedef.update({"yelek": 5600, "girdap": 600})


if __name__ == "__main__":
    g = sys.argv[1]; os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); G = Kn("ss_maskeli_genc", g); ss_maskeli_genc(G); G.yaz("ss_maskeli_genc", "ozgun"); print("BITTI ss_maskeli_genc", g)
