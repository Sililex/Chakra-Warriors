"""ss_altinci: Rokudaime Gaitō — 2026-12-28. Kaynak: Kakashi Hokage hali (refs/anime/kakashi.jpg) + oyundaki tanım ("bileğe inen önü kapalı kırık beyaz cübbe
(kalın sargı yaka, geniş kollar), lacivert takım, maske"). Yüz maskesi oyunun yüz eşyasından.
  - altta YÜKSEK BOĞAZLI LACİVERT TAKIM
  - BİLEĞE İNEN ÖNÜ KAPALI KIRIK BEYAZ CÜBBE: boynu saran KALIN SARGI YAKA, GENİŞ KOLLAR, yanlarda yırtmaç; belde ince kuşak
python y_ss_altinci.py <m|f>  → _tmp/kiyafet_bl/ozgun/ss_altinci_<g>.bin, sonra bitir.sh ss_altinci mf"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kanon_k import *
import dar

LAC = R(.120, .150, .260); KIRIK = R(.880, .860, .800); KIRIKK = R(.700, .680, .630)


def ss_altinci(G):
    o, T, j = G.o, G.T, G.j
    dar.tak(G); G.ic(LAC, kol=1.88, yaka=.062)
    G.pantolon(LAC, G.ay + .020 * o, 0, False, False)
    et = G.ay + .060 * o
    G.ust("cubbe", KIRIK, KIRIKK, (G.kalca - et) / o, "capraz", kol=1.82, kol_gen=.048, gen=.032, kat=.010, vy=G.boyun - .110 * o, eri=KIRIK * .97, eri_en=.022, biye_en=.0050, yirt=.30, bel=True, ucgen=8600)
    G.sirt_pant_sil(et + .040 * o)
    W_c = [q for q in T.parca if q["ad"] == "cubbe"][-1]; G.yuzey(W_c["v"], W_c["f"], W_c["W"]); G.yz()
    G.atki(KIRIK * .95, .052, (), dy=.010)                                                          # kalın sargı yaka
    G.yuzey(W_c["v"], W_c["f"], W_c["W"]); G.kusak(KIRIKK, aci=0, kat=1, uc=False)
    G.hedef.update({"cubbe": 8000})


if __name__ == "__main__":
    g = sys.argv[1]; os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); G = Kn("ss_altinci", g); ss_altinci(G); G.yaz("ss_altinci", "ozgun"); print("BITTI ss_altinci", g)
