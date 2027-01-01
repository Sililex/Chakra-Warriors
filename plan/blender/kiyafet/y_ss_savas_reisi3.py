"""ss_savas_reisi3: Shura Gunpuku — 2026-12-28. Kaynak: Madara savaş giysisi (refs/anime/madara.jpg yüz) + oyundaki tanım ("baldıra inen dik yakalı lacivert savaş
cübbesi, çapraz kayış, siyah eldiven"). Eldiven oyunun sargı sisteminden.
  - BALDIRA İNEN DİK YAKALI LACİVERT SAVAŞ CÜBBESİ: uzun kol, yanlarda yırtmaç, yüksek dik yaka
  - sağ omuzdan sol kalçaya ÇAPRAZ KAYIŞ (önde + arkada), tokası önde
  - koyu pantolon + incikte BEYAZ BACAK SARGISI
python y_ss_savas_reisi3.py <m|f>  → _tmp/kiyafet_bl/ozgun/ss_savas_reisi3_<g>.bin, sonra bitir.sh ss_savas_reisi3 mf"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kanon_k import *
import dar, yaka_k
from y_ss_kimono_etek import corap
from y_ss_esofman_yirtik import uzuv_halka

LAC = R(.110, .125, .210); LACK = R(.060, .070, .125); KAYIS_ = R(.300, .250, .220); METAL_ = R(.600, .610, .640); SARGI_ = R(.900, .895, .880)


def ss_savas_reisi3(G):
    o, T, j = G.o, G.T, G.j
    dar.tak(G); G.ic(LAC * .9, kol=1.86, yaka=.040)
    G.pantolon(LAC * .85, G.ay + .37 * (G.diz - G.ay), 0, False, False)
    corap(G, SARGI_, G.ay - .005 * o, G.ay + .48 * (G.diz - G.ay), pay=.0105)
    W_s = [q for q in T.parca if q["ad"] == "cizme"][-1]
    for sd in ("Left", "Right"):
        for t in (1.58, 1.70, 1.81, 1.91): uzuv_halka(G, W_s, sd, "bacak", t, .006, SARGI_ * .84, kal=.0022, yuk=.0008)
        uzuv_halka(G, W_s, sd, "bacak", 1.535, .016, SARGI_ * .96, kal=.0050, yuk=.0016)
    et = G.ay + .58 * (G.diz - G.ay)
    G.ust("cubbe", LAC, LACK, (G.kalca - et) / o, "dik", kol=1.84, kol_gen=.018, gen=.040, dik=.020, ac=(.004, .020), eri=LAC * 1.12, eri_en=.008, biye_en=.0040, yirt=.42, bel=False, ucgen=7600)
    G.sirt_pant_sil(et)
    yaka_k.yaka(G, LAC, LACK, "yuksek")                                       # dik yaka
    W_c = [q for q in T.parca if q["ad"] == "cubbe"][-1]; G.yuzey(W_c["v"], W_c["f"], W_c["W"]); G.dis(G.kalca - .25 * o, True); G._dn = None; G.yz()
    A = np.linspace(-58, 54, 30); G.cizgi(A, np.interp(A, [-58, 54], [G.boyun - .035 * o, G.belY - .095 * o]), KAYIS_, .032, .0045, "kayis")   # önde çapraz kayış
    A = np.linspace(126, 238, 30); G.cizgi(A, np.interp(A, [126, 238], [G.belY - .095 * o, G.boyun - .035 * o]), KAYIS_, .032, .0045, "kayis")  # arkada
    p = G.cevre(np.radians([2.0]), [G.belY + .085 * o])[0]
    if np.isfinite(p).all():
        X_, Z_ = G.yon(2.0); e = G.kv, G.kW; G.kv, G.kW = W_c["v"], W_c["W"]; G.giy("toka", *Y.kutu(p + Z_ * .007 * o, X_, UP, Z_, .026 * o, .030 * o, .005 * o, .003 * o), METAL_); G.kv, G.kW = e
    G.hedef.update({"cubbe": 6800, "kayis": 700})


if __name__ == "__main__":
    g = sys.argv[1]; os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); G = Kn("ss_savas_reisi3", g); ss_savas_reisi3(G); G.yaz("ss_savas_reisi3", "ozgun"); print("BITTI ss_savas_reisi3", g)
