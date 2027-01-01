"""ss_savas_reisi: Shura Yoroi — 2026-12-28. Kaynak: Madara savaş hali (refs/anime/madara.jpg yüz) + oyundaki tanım ("baldıra inen koyu mor savaş cübbesi üstüne
kızıl lamel zırh, siyah eldiven, bacak sargısı"). Eldiven oyunun sargı sisteminden.
  - YÜKSEK YAKALI KOYU MOR GÖVDE + baldıra inen yırtmaçlı KOYU MOR CÜBBE ETEĞİ
  - KIZIL LAMELLİ GÖĞÜS ZIRHI, katlı KIZIL OMUZLUKLAR, yanlarda KIZIL KALÇA LEVHALARI, koyu kemer
  - incikte BEYAZ BACAK SARGISI
python y_ss_savas_reisi.py <m|f>  → _tmp/kiyafet_bl/ozgun/ss_savas_reisi_<g>.bin, sonra bitir.sh ss_savas_reisi mf"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kanon_k import *
import dar
from y_kumo_kunoichi import kat_kes
from y_ss_kimono_etek import corap
from y_ss_esofman_yirtik import uzuv_halka

KMOR = R(.170, .130, .220); KMORK = R(.100, .075, .135); KIZIL = R(.560, .110, .110); KIZILK = R(.300, .050, .060); SARGI_ = R(.900, .895, .880)


def ss_savas_reisi(G):
    o, T, j = G.o, G.T, G.j
    dar.tak(G); G.ic(KMOR, kol=1.86, yaka=.064)
    G.pantolon(KMOR * .95, G.ay + .37 * (G.diz - G.ay), 0, False, False)
    corap(G, SARGI_, G.ay - .005 * o, G.ay + .48 * (G.diz - G.ay), pay=.0105)
    W_c = [q for q in T.parca if q["ad"] == "cizme"][-1]
    for sd in ("Left", "Right"):
        for t in (1.58, 1.70, 1.81, 1.91): uzuv_halka(G, W_c, sd, "bacak", t, .006, SARGI_ * .84, kal=.0022, yuk=.0008)
        uzuv_halka(G, W_c, sd, "bacak", 1.535, .016, SARGI_ * .96, kal=.0050, yuk=.0016)
    eh = G.ay + .55 * (G.diz - G.ay)
    kat_kes(G, lambda v: (G.belY + .010 * o) - v[:, 1], "cubbe", KMOR, KMORK, (G.kalca - eh) / o, "dik", kol=0, gen=.030, dik=.0, yirt=.40, bel=True, ucgen=7000)   # cübbe eteği
    G.zirh(KIZIL, ust=.080, alt=-.025, lam=5, kenar=KIZILK)
    G.kemer(KIZILK, .030, -.020)
    G.omuzluk(KIZIL * .96, sekil="koseli", kat=4, boy=.160, genis=.130, kenar=KIZILK, cik=.024)
    G.kalca_levha(KIZIL * .92, (-86, -60, 60, 86), .210, .062, lam=4, kenar=KIZILK, ust=G.belY - .040 * o)
    G.hedef.update({"cubbe": 6600})


if __name__ == "__main__":
    g = sys.argv[1]; os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); G = Kn("ss_savas_reisi", g); ss_savas_reisi(G); G.yaz("ss_savas_reisi", "ozgun"); print("BITTI ss_savas_reisi", g)
