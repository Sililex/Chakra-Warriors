"""ss_konoha_genin: Konoha Shōzoku — 2026-12-28. Kaynak: oyundaki tanım ("kolları ve paçaları kıvrık lacivert tulum, yeşil taktik yelek,
sağ bacakta beyaz sargı ve kılıf"); köyün kendi chūnin yeleğinden ayrı, dükkân yeleği.
  - LACİVERT TULUM: kollar dirsek altında KIVRIK, paçalar baldırda KIVRIK (dar)
  - YEŞİL TAKTİK YELEK: kısa dik yaka, önde fermuar, göğüste kapaklı iki cep + belde iki cep
  - sağ uylukta BEYAZ SARGI + KUNAİ KILIFI
python y_ss_konoha_genin.py <m|f>  → _tmp/kiyafet_bl/ozgun/ss_konoha_genin_<g>.bin, sonra bitir.sh ss_konoha_genin mf"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kanon_k import *
import dar
from y_ss_esofman_yirtik import uzuv_halka

LAC = R(.140, .150, .220); YESIL = R(.360, .440, .280); YESILK = R(.220, .280, .160); SARGI_ = R(.900, .895, .880); KOMUR_ = R(.150, .150, .160)


def ss_konoha_genin(G):
    o, T, j = G.o, G.T, G.j
    dar.tak(G); G.ic(LAC, kol=1.08, yaka=.030); G.ten_kol(1.04, 1.99)
    W_i = [q for q in T.parca if q["ad"] == "ic"][-1]
    for sd in ("Left", "Right"): uzuv_halka(G, W_i, sd, "kol", 1.04, .030, LAC * 1.10, kal=.0060, yuk=.0018)        # kıvrık kol
    hem = G.ay + .42 * (G.diz - G.ay); G.pantolon(LAC, hem, 0, False, False); G.ten_bacak(G.ay + .020 * o, hem + .020 * o)
    W_p = [q for q in T.parca if q["ad"] == "pant"][-1]
    for sd in ("Left", "Right"): uzuv_halka(G, W_p, sd, "bacak", 1.54, .032, LAC * 1.10, kal=.0068, yuk=.0020)     # kıvrık paça
    G.kilif(SARGI_, KOMUR_)
    G.ust("yelek", YESIL, YESILK, (G.kalca - (G.kalca - .030 * o)) / o, "dik", kol=0, gen=.008, dik=.030, kat=.012, bel=True, ucgen=6400)
    G.cizgi(np.zeros(30), np.linspace(G.boyun + .040 * o, G.kalca - .028 * o, 30), YESILK, .0045, .0026, "fermuar")
    for a in (-30, 30): G.cep(a, G.belY + .150 * o, .060, .058, YESIL * .94, .009, True); G.cep(a * 1.05, G.belY - .010 * o, .064, .052, YESIL * .94, .009, True)
    G.hedef.update({"yelek": 6000})


if __name__ == "__main__":
    g = sys.argv[1]; os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); G = Kn("ss_konoha_genin", g); ss_konoha_genin(G); G.yaz("ss_konoha_genin", "ozgun"); print("BITTI ss_konoha_genin", g)
