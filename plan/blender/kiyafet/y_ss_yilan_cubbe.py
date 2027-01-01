"""ss_yilan_cubbe: Hebi Koromo — 2026-12-28. Kaynak: Kabuto savaş dönemi cübbesi + oyundaki tanım ("bileğe inen koyu kırmızı kapüşonlu cübbe (önde beyaz şerit,
gri-yeşil astarlı geniş kollar), koyu kırmızı pantolon ve bot").
  - BİLEĞE İNEN KOYU KIRMIZI CÜBBE, dik yaka, önü kapalı; ortadan inen BEYAZ ŞERİT; yanlarda yırtmaç
  - GENİŞ KOLLAR, kol ağzında görünen GRİ-YEŞİL ASTAR
  - sırtta KAPÜŞON (astarı gri-yeşil); KOYU KIRMIZI PANTOLON
python y_ss_yilan_cubbe.py <m|f>  → _tmp/kiyafet_bl/ozgun/ss_yilan_cubbe_<g>.bin, sonra bitir.sh ss_yilan_cubbe mf"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kanon_k import *
import dar
from y_ss_seytan import kapuson
from y_ss_esofman_yirtik import uzuv_halka

KIRMIZI = R(.330, .090, .110); KIRMIZIK = R(.200, .050, .065); BEYAZ_ = R(.880, .880, .880); GRIYESIL = R(.420, .470, .420)


def ss_yilan_cubbe(G):
    o, T, j = G.o, G.T, G.j
    dar.tak(G); G.ic(KIRMIZIK, kol=1.80, yaka=.030)
    G.pantolon(KIRMIZI * .90, G.ay + .020 * o, 0, False, False)
    et = G.ay + .060 * o
    G.ust("cubbe", KIRMIZI, KIRMIZIK, (G.kalca - et) / o, "dik", kol=1.82, kol_gen=.042, gen=.030, dik=.004, kat=.012, eri=KIRMIZI * 1.1, eri_en=.006, biye_en=.0050, yirt=.30, bel=False, ucgen=8600)
    G.sirt_pant_sil(et + .040 * o)
    W_c = [q for q in T.parca if q["ad"] == "cubbe"][-1]
    for sd in ("Left", "Right"): uzuv_halka(G, W_c, sd, "kol", 1.80, .030, GRIYESIL, kal=.0040, yuk=.0012)   # kol ağzı astarı
    G.dis(G.ay - .010 * o, True); G._dn = (len(G.carp), id(G.carp[-1][0]))
    Yv = np.linspace(G.boyun - .010 * o, et + .012 * o, 64); O = np.c_[np.zeros(64), Yv, np.full(64, .7 + j["Neck"][2] * .5)]; t = G.D.isin(O, np.tile(R(0, 0, -1), (64, 1)), 1.2)[0]
    ok = np.isfinite(t) & ((O[:, 2] - np.nan_to_num(t, nan=9)) > j["Hips"][2] + .030 * o)          # önde beyaz şerit: yakadan ön yırtmacın başına kadar kesintisiz
    dd = np.diff(np.r_[0, ok.astype(int), 0]); b0, b1 = np.where(dd == 1)[0], np.where(dd == -1)[0]; 
    G.yuzey(W_c["v"], W_c["f"], W_c["W"]); G.dis(G.ay - .010 * o, True); G._dn = (len(G.carp), id(G.carp[-1][0]))
    G.cizgi(np.zeros(ok.sum()), Yv[ok], BEYAZ_, .026, .0030, "serit")                               # arkaya düşen tek tük nokta atlanır, şerit tek parça
    G.yuzey(W_c["v"], W_c["f"], W_c["W"]); kapuson(G, W_c, KIRMIZI * .96)
    G.renkle(("kapuson",), lambda v: v[:, 1] - (G.boyun - .020 * o), GRIYESIL)
    G.hedef.update({"cubbe": 8000})


if __name__ == "__main__":
    g = sys.argv[1]; os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); G = Kn("ss_yilan_cubbe", g); ss_yilan_cubbe(G); G.yaz("ss_yilan_cubbe", "ozgun"); print("BITTI ss_yilan_cubbe", g)
