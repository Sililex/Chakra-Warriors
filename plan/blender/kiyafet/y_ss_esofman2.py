"""ss_esofman2: Kuro Ressha Ni — 2026-12-28. Kaynak: Boruto (refs/anime/boruto.jpg, ikinci kıyafeti) + oyundaki tanım
("uzun beyaz üst üstüne önü açık siyah eşofman ceketi (pembe kol şeritleri), siyah kapri").
  - uyluğa inen UZUN BEYAZ ÜST
  - önü açık SİYAH EŞOFMAN CEKETİ: belin altında biter, alçak dik yaka, kolun dış yanında PEMBE ŞERİT
  - baldırın ortasında biten SİYAH KAPRİ (hafif pay), altında açık baldır
python y_ss_esofman2.py <m|f>  → _tmp/kiyafet_bl/ozgun/ss_esofman2_<g>.bin, sonra bitir.sh ss_esofman2 mf"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kanon_k import *
import dar, yaka_k
from y_ss_esofman import kol_serit

SIYAH = R(.100, .100, .115); SIYAHK = R(.060, .060, .070); PEMBE = R(.860, .250, .470); BEYAZ_ = R(.880, .890, .910); BEYAZK = R(.660, .670, .700); GRI = R(.450, .450, .470)


def ss_esofman2(G):
    o, T, j = G.o, G.T, G.j
    G.ic(BEYAZ_, kol=0, yaka=.016)
    dar.tak(G); hem = G.ay + .46 * (G.diz - G.ay); G.pantolon(SIYAH * 1.05, hem, 0, False, False); G.ten_bacak(G.ay + .030 * o, hem + .010 * o)
    G.ust("tunik", BEYAZ_, BEYAZK, (G.kalca - (G.kalca - .120 * o)) / o, "dik", kol=.40, kol_gen=.010, gen=.014, dik=-.010, bel=False, ucgen=5600)
    et = G.belY - .060 * o
    G.ust("ceket", SIYAH, SIYAHK, (G.kalca - et) / o, "acik", kol=1.90, kol_gen=.016, gen=.024, ac=(.070, .080), eri=GRI, eri_en=.0070, biye_en=.0060, yirt=.0, bel=False, ucgen=6400)
    yaka_k.yaka(G, SIYAH, SIYAH * 1.3, "kisa_acik", h=.040)
    W_c = [q for q in T.parca if q["ad"] == "ceket"][-1]; kol_serit(G, W_c, PEMBE, en=.012)
    G.hedef.update({"serit": 1200, "ceket": 6000, "tunik": 4800})


if __name__ == "__main__":
    g = sys.argv[1]; os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); G = Kn("ss_esofman2", g); ss_esofman2(G); G.yaz("ss_esofman2", "ozgun"); print("BITTI ss_esofman2", g)
