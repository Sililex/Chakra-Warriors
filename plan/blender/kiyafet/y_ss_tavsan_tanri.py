"""ss_tavsan_tanri: Megami Kimono (yalnız kadın) — 2026-12-28. Kaynak: Kaguya (refs/anime/kaguya.jpg: boyunda yüksek SİYAH yaka, üstünde çapraz MOR ve
katlı SARI bantlar, bembeyaz kimono) + oyundaki tanım ("yere inen çan etekli beyaz kimono; çapraz sarı-mor kuşak, siyah düğmeler, sarı-mor biyeli çan kollar").
  - boyunda YÜKSEK SİYAH YAKA, V'de SARI kat, kimono yakasında MOR bant
  - YERE İNEN ÇAN ETEKLİ BEYAZ KİMONO, GENİŞ ÇAN KOLLAR (kol ağzında mor + sarı biye)
  - MOR KUŞAK, iki yanında SARI şerit; yaka iki yanında SİYAH DÜĞMELER
python y_ss_tavsan_tanri.py f  → _tmp/kiyafet_bl/ozgun/ss_tavsan_tanri_f.bin, sonra bitir.sh ss_tavsan_tanri f"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kanon_k import *
import dar
from y_ss_esofman_yirtik import uzuv_halka

BEYAZ_ = R(.930, .930, .940); BEYAZK = R(.740, .740, .770); SIYAH = R(.070, .065, .075); MOR = R(.360, .200, .480); SARI = R(.900, .760, .250)


def ss_tavsan_tanri(G):
    o, T, j = G.o, G.T, G.j
    dar.tak(G); G.ic(SIYAH, yaka=.058, kol=0, alt=.010)
    G.renkle(("ic",), lambda v: (G.boyun - .020 * o) - v[:, 1], SARI)                            # yüksek siyah yaka, altında sarı kat
    G.pantolon(BEYAZ_ * .95, G.ay + .020 * o, 0, False, False)
    et = G.ay - .030 * o
    G.ust("kimono", BEYAZ_, BEYAZK, (G.kalca - et) / o, "capraz", kol=1.92, kol_gen=.070, gen=.056, kat=.010, vy=G.boyun - .150 * o, eri=MOR, eri_en=.024, biye_en=.0060, yirt=0.0, bel=True, ucgen=9000)
    G.sirt_pant_sil(et + .040 * o)
    W_k = [q for q in T.parca if q["ad"] == "kimono"][-1]
    for sd in ("Left", "Right"):
        uzuv_halka(G, W_k, sd, "kol", 1.885, .030, MOR, kal=.0040, yuk=.0012); uzuv_halka(G, W_k, sd, "kol", 1.835, .012, SARI, kal=.0040, yuk=.0012)
    G.yuzey(W_k["v"], W_k["f"], W_k["W"]); G.kusak(MOR, aci=0, kat=3, uc=False)
    for dy in (.046, -.050): G.halka("serit", G.belY + dy * o, .010, .0140, SARI)
    G.yuzey(W_k["v"], W_k["f"], W_k["W"])
    for a in (-30, 30):
        for k in range(3): G.dugme(a, G.belY + .190 * o - k * .045 * o, .0080 * o, SIYAH, kal=.0040)
    G.hedef.update({"kimono": 8800})


if __name__ == "__main__":
    g = sys.argv[1]; os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); G = Kn("ss_tavsan_tanri", g); ss_tavsan_tanri(G); G.yaz("ss_tavsan_tanri", "ozgun"); print("BITTI ss_tavsan_tanri", g)
