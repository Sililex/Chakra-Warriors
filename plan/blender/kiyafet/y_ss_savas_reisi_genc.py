"""ss_savas_reisi_genc: Shura Wakate — 2026-12-28. Kaynak: genç Madara (refs/anime/madara.jpg: koyu arduvaz-mor çapraz yakalı kimono, geniş kollar, solda fiyonklu
leylak-gri obi) + oyundaki tanım ("baldıra inen mor cübbe, geniş gri obi, beyaz bacak sargısı").
  - BALDIRA İNEN KOYU MOR ÇAPRAZ YAKALI KİMONO, bileğe GENİŞ KOLLAR, boyunda ten (V)
  - GENİŞ LEYLAK-GRİ OBİ, önde solda FİYONK
  - koyu pantolon + incikte BEYAZ BACAK SARGISI
python y_ss_savas_reisi_genc.py <m|f>  → _tmp/kiyafet_bl/ozgun/ss_savas_reisi_genc_<g>.bin, sonra bitir.sh ss_savas_reisi_genc mf"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kanon_k import *
import dar
from y_ss_kimono_etek import corap, fiyonk
from y_ss_esofman_yirtik import uzuv_halka

MOR = R(.220, .200, .290); MORK = R(.130, .115, .180); OBI = R(.560, .520, .600); SARGI_ = R(.900, .895, .880)


def ss_savas_reisi_genc(G):
    o, T, j = G.o, G.T, G.j
    dar.tak(G); G.ten_gogus(G.boyun - (.190 if G.g == "m" else .145) * o)
    G.pantolon(MOR * .70, G.ay + .37 * (G.diz - G.ay), 0, False, False)
    corap(G, SARGI_, G.ay - .005 * o, G.ay + .48 * (G.diz - G.ay), pay=.0105)
    W_s = [q for q in T.parca if q["ad"] == "cizme"][-1]
    for sd in ("Left", "Right"):
        for t in (1.58, 1.70, 1.81, 1.91): uzuv_halka(G, W_s, sd, "bacak", t, .006, SARGI_ * .84, kal=.0022, yuk=.0008)
        uzuv_halka(G, W_s, sd, "bacak", 1.535, .016, SARGI_ * .96, kal=.0050, yuk=.0016)
    et = G.ay + .60 * (G.diz - G.ay)
    G.ust("kimono", MOR, MORK, (G.kalca - et) / o, "capraz", kol=1.78, kol_gen=.044, gen=.026, kat=.010, vy=G.boyun - (.190 if G.g == "m" else .145) * o, eri=MORK * 1.05, eri_en=.020, biye_en=.0050, yirt=.30, bel=True, ucgen=7600)
    G.sirt_pant_sil(et)
    W_k = [q for q in T.parca if q["ad"] == "kimono"][-1]; G.yuzey(W_k["v"], W_k["f"], W_k["W"])
    P, N = G.halka("kusak", G.belY - .010 * o, .062, .0110, OBI)                                     # geniş obi
    for dy in (.022, -.042): G.halka("kusak", G.belY + dy * o, .005, .0124, OBI * .82)
    p, X_, Z_ = G._yer(P, N, -28); e = G.kv, G.kW; G.kv, G.kW = W_k["v"], W_k["W"]
    fiyonk(G, p + Z_ * .010 * o, X_, Z_, OBI * .95, L=.110, en=.060, uc_boy=.120); G.kv, G.kW = e  # solda fiyonk
    G.hedef.update({"kimono": 6800})


if __name__ == "__main__":
    g = sys.argv[1]; os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); G = Kn("ss_savas_reisi_genc", g); ss_savas_reisi_genc(G); G.yaz("ss_savas_reisi_genc", "ozgun"); print("BITTI ss_savas_reisi_genc", g)
