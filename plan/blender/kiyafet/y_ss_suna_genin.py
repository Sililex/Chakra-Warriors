"""ss_suna_genin: Suna Shōzoku — 2026-12-28. Kaynak: oyundaki tanım ("paçaları kıvrık kara-kahve tulum, omuzluklu kahve yelek,
sağ bacakta beyaz sargı ve kılıf"); köyün kendi yeleğinden ayrı, dükkân seti.
  - KARA-KAHVE TULUM: uzun kol, paçalar baldırda KIVRIK (dar)
  - KAHVE YELEK: köşeli OMUZLUKLAR, kısa dik yaka, belde koyu bant ve iki cep
  - sağ uylukta BEYAZ SARGI + KUNAİ KILIFI
python y_ss_suna_genin.py <m|f>  → _tmp/kiyafet_bl/ozgun/ss_suna_genin_<g>.bin, sonra bitir.sh ss_suna_genin mf"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kanon_k import *
import dar
from y_ss_esofman_yirtik import uzuv_halka

KARA = R(.200, .160, .130); KAHVE = R(.560, .420, .290); KAHVEK = R(.360, .260, .170); SARGI_ = R(.900, .895, .880); KOMUR_ = R(.150, .150, .160)


def ss_suna_genin(G):
    o, T, j = G.o, G.T, G.j
    dar.tak(G); G.ic(KARA, kol=1.86, yaka=.030)
    hem = G.ay + .42 * (G.diz - G.ay); G.pantolon(KARA, hem, 0, False, False); G.ten_bacak(G.ay + .020 * o, hem + .020 * o)
    W_p = [q for q in T.parca if q["ad"] == "pant"][-1]
    for sd in ("Left", "Right"): uzuv_halka(G, W_p, sd, "bacak", 1.54, .032, KARA * 1.15, kal=.0068, yuk=.0020)    # kıvrık paça
    G.kilif(SARGI_, KOMUR_)
    G.ust("yelek", KAHVE, KAHVEK, (G.kalca - (G.kalca - .020 * o)) / o, "dik", kol=0, gen=.008, dik=.024, kat=.012, bel=True, ucgen=6400)
    G.omuzluk(KAHVE * .96, sekil="koseli", kat=1, boy=.085, genis=.098, kenar=KAHVEK, cik=.012)
    G.kemer(KAHVEK, .030, -.020)
    for a in (-34, 34): G.cep(a, G.belY + .040 * o, .060, .050, KAHVE * .94, .009, True)
    G.hedef.update({"yelek": 6000})


if __name__ == "__main__":
    g = sys.argv[1]; os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); G = Kn("ss_suna_genin", g); ss_suna_genin(G); G.yaz("ss_suna_genin", "ozgun"); print("BITTI ss_suna_genin", g)
