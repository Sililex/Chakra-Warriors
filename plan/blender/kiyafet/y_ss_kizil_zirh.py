"""ss_kizil_zirh: Shinku Yoroi — 2026-12-28. Kaynak: oyundaki tanım ("siyah dar üst, kızıl göğüs zırhı, kolluk ve kaval koruyucu, bol kızıl pantolon"); Kagemasa
(refs/anime/kagemasa.jpg yalnız yüz) sivil kıyafetli olduğundan zırh tanımdan, ninja zırhı dilinde (lamelli göğüslük, kayışlı kolluk).
  - SİYAH DAR UZUN KOLLU ÜST
  - KIZIL LAMELLİ GÖĞÜS ZIRHI, koyu kenarlı; kayışlı KIZIL KOLLUK
  - hafif bol KIZIL PANTOLON, dizden bileğe KIZIL KAVAL KORUYUCU (koyu kenar bantları)
python y_ss_kizil_zirh.py <m|f>  → _tmp/kiyafet_bl/ozgun/ss_kizil_zirh_<g>.bin, sonra bitir.sh ss_kizil_zirh mf"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kanon_k import *
import dar
from y_ss_kimono_etek import corap
from y_ss_esofman_yirtik import uzuv_halka

SIYAH = R(.100, .095, .110); KIZIL = R(.560, .110, .110); KIZILK = R(.300, .050, .060); PANT = R(.360, .070, .075)


def ss_kizil_zirh(G):
    o, T, j = G.o, G.T, G.j
    dar.tak(G); G.ic(SIYAH, kol=1.86, yaka=.040); G.pantolon(PANT, G.ay + .020 * o, 0, False, False)
    corap(G, KIZIL, G.ay + .010 * o, G.diz + .030 * o, pay=.0150)                                  # kaval koruyucu
    W_c = [q for q in T.parca if q["ad"] == "cizme"][-1]
    for sd in ("Left", "Right"):
        for t in (1.06, 1.93): uzuv_halka(G, W_c, sd, "bacak", t, .016, KIZILK, kal=.0040, yuk=.0012)
    G.zirh(KIZIL, ust=.080, alt=-.020, lam=4, kenar=KIZILK)
    G.kolluk(KIZIL, 1.20, 1.90, (.30, .70), pay=.0070)
    G.hedef.update({})


if __name__ == "__main__":
    g = sys.argv[1]; os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); G = Kn("ss_kizil_zirh", g); ss_kizil_zirh(G); G.yaz("ss_kizil_zirh", "ozgun"); print("BITTI ss_kizil_zirh", g)
