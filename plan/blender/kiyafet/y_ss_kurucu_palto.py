"""ss_kurucu_palto: Sōshi Gaitō — 2026-12-28. Kaynak: Nagato kurucu dönemi (refs/anime/nagato.jpg yüz) + oyundaki tanım ("baldıra inen dik yakalı siyah cübbe,
önden inen ince kızıl şerit, gri obi, bacak sargısı").
  - BALDIRA İNEN DİK YAKALI SİYAH CÜBBE: uzun kol, yanlarda yırtmaç, yüksek dik yaka
  - ÖNDEN İNEN İNCE KIZIL ŞERİT (önü kapatan kenar boyunca); GRİ OBİ
  - koyu pantolon + incikte BEYAZ BACAK SARGISI
python y_ss_kurucu_palto.py <m|f>  → _tmp/kiyafet_bl/ozgun/ss_kurucu_palto_<g>.bin, sonra bitir.sh ss_kurucu_palto mf"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kanon_k import *
import dar, yaka_k
from y_ss_kimono_etek import corap
from y_ss_esofman_yirtik import uzuv_halka

SIYAH = R(.085, .082, .095); SIYAHK = R(.050, .048, .058); KIZIL = R(.620, .120, .110); GRI = R(.470, .475, .500); SARGI_ = R(.900, .895, .880)


def ss_kurucu_palto(G):
    o, T, j = G.o, G.T, G.j
    dar.tak(G); G.ic(SIYAH, kol=1.86, yaka=.040)
    G.pantolon(SIYAH * 1.1, G.ay + .37 * (G.diz - G.ay), 0, False, False)
    corap(G, SARGI_, G.ay - .005 * o, G.ay + .48 * (G.diz - G.ay), pay=.0105)
    W_s = [q for q in T.parca if q["ad"] == "cizme"][-1]
    for sd in ("Left", "Right"):
        for t in (1.58, 1.70, 1.81, 1.91): uzuv_halka(G, W_s, sd, "bacak", t, .006, SARGI_ * .84, kal=.0022, yuk=.0008)
        uzuv_halka(G, W_s, sd, "bacak", 1.535, .016, SARGI_ * .96, kal=.0050, yuk=.0016)
    et = G.ay + .60 * (G.diz - G.ay)
    G.ust("cubbe", SIYAH, SIYAHK, (G.kalca - et) / o, "dik", kol=1.84, kol_gen=.020, gen=.036, dik=.020, ac=(.004, .016), eri=KIZIL, eri_en=.007, biye_en=.0035, yirt=.40, bel=False, ucgen=7600)
    G.sirt_pant_sil(et)
    yaka_k.yaka(G, SIYAH, SIYAHK, "yuksek", biye=KIZIL, h=.095, pay=.020, gap0=.10, gap1=.34, flare=.016)                       # dik yaka, kenarı kızıl
    W_c = [q for q in T.parca if q["ad"] == "cubbe"][-1]; G.yuzey(W_c["v"], W_c["f"], W_c["W"]); G.dis(G.ay - .010 * o, True); G._dn = (len(G.carp), id(G.carp[-1][0]))
    Yv = np.linspace(G.boyun - .020 * o, et + .045 * o, 70); O = np.c_[np.zeros(70), Yv, np.full(70, .7 + j["Neck"][2] * .5)]
    t = G.D.isin(O, np.tile(R(0, 0, -1), (70, 1)), 1.2)[0]; ok = np.isfinite(t) & ((O[:, 2] - t) > j["Hips"][2] + .030 * o)
    G.yuzey(W_c["v"], W_c["f"], W_c["W"]); G.dis(G.ay - .010 * o, True); G._dn = (len(G.carp), id(G.carp[-1][0])); G.cizgi(np.zeros(ok.sum()), Yv[ok], KIZIL, .010, .0028, "serit")   # önden inen ince kızıl şerit
    G.yuzey(W_c["v"], W_c["f"], W_c["W"]); G.dis(G.kalca - .25 * o, True); G._dn = None; G.yz()
    G.halka("kusak", G.belY - .020 * o, .058, .0090, GRI)                                            # gri obi
    for dy in (.010, -.050): G.halka("kusak", G.belY + dy * o, .005, .0102, GRI * .78)
    G.hedef.update({"cubbe": 6800})


if __name__ == "__main__":
    g = sys.argv[1]; os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); G = Kn("ss_kurucu_palto", g); ss_kurucu_palto(G); G.yaz("ss_kurucu_palto", "ozgun"); print("BITTI ss_kurucu_palto", g)
