"""ss_kaya_paltosu: Iwa Sodenashi (yalnız erkek) — 2026-12-28. Kaynak: Iwabe (Boruto genin dönemi) + oyundaki tanım ("gri atlet üstüne baldıra inen önü açık
kolsuz lacivert trençkot, kahve kemer, kol sargıları, lacivert pantolon, siyah terlik"). Kol sargıları oyunun sargı sisteminden (beyaz).
  - GRİ ATLET (kolsuz, omuzlar açık)
  - baldıra inen ÖNÜ AÇIK KOLSUZ LACİVERT TRENÇKOT, açık yakalı, kol oyukları geniş, arkada yırtmaç
  - LACİVERT PANTOLON, KAHVE KEMER
python y_ss_kaya_paltosu.py m  → _tmp/kiyafet_bl/ozgun/ss_kaya_paltosu_m.bin, sonra bitir.sh ss_kaya_paltosu m"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kanon_k import *
import dar

GRI = R(.450, .475, .530); LAC = R(.150, .180, .300); LACK = R(.085, .100, .180); PANT = R(.160, .185, .290); KAHVE = R(.360, .230, .140); METAL_ = R(.620, .630, .660)


def ss_kaya_paltosu(G):
    o, T, j = G.o, G.T, G.j
    dar.tak(G); G.ten_kol(.04, 1.99); G.ic(GRI, kol=0, yaka=.040, alt=.010)
    G.pantolon(PANT, G.ay + .020 * o, 0, False, False)
    G.dis(G.kalca - .25 * o, True); G._dn = None; G.yz(); G.kemer(KAHVE, .034, -.020)
    et = G.ay + .62 * (G.diz - G.ay)
    G.ust("palto", LAC, LACK, (G.kalca - et) / o, "acik", kol=0, gen=.026, kat=.012, ac=(.090, .150), eri=LAC * 1.15, eri_en=.020, biye_en=.0050, yirt=.40, bel=False, ucgen=8000)
    G.hedef.update({"palto": 7600})


if __name__ == "__main__":
    g = sys.argv[1]; os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); G = Kn("ss_kaya_paltosu", g); ss_kaya_paltosu(G); G.yaz("ss_kaya_paltosu", "ozgun"); print("BITTI ss_kaya_paltosu", g)
