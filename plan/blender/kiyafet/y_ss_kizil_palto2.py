"""ss_kizil_palto2: Akasuna Gaitō Ni — 2026-12-28. Kaynak: Gaara Part II (refs/anime/full/gaara/Gaara_full_body_png) + oyundaki tanım
("dik yakalı kızıl kruvaze palto üstüne gri kemerli gövde zırhı, siyah pantolon").
  - 27. maddedeki KIZIL PALTO (göğüs kapalı, belden aşağısı açık, siyah manşet şeridi; düğmeler zırhın altında kaldığı için yok)
  - üstünde kolsuz GRİ GÖVDE ZIRHI, belde GRİ TOKALI KEMER ve altında ikinci gri bant; siyah pantolon
python y_ss_kizil_palto2.py <m|f>  → _tmp/kiyafet_bl/ozgun/ss_kizil_palto2_<g>.bin, sonra bitir.sh ss_kizil_palto2 mf"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kanon_k import *
import dar
from y_ss_kizil_palto import palto_kizil, SIYAH

GRI = R(.560, .570, .600); GRIK = R(.360, .370, .400)


def ss_kizil_palto2(G):
    o, T, j = G.o, G.T, G.j
    dar.tak(G); G.alt(SIYAH, SIYAH, kol=0, sargi=None, pa=.08, bol=.007, yaka=.020)
    palto_kizil(G, dugme=False)
    ety = G.belY - .030 * o                                                                   # gövde zırhı: kolsuz, sert, paltonun üstünde
    G.ust("zirh", GRI, GRIK, (G.kalca - ety) / o, "dik", kol=0, gen=.020, dik=-.014, kat=.010, bel=False, ucgen=5200)
    G.kemer(GRI * .92, en=.030, dy=-.030)
    G.halka("kemer", G.belY - .075 * o, .030, .0100, GRI * .86, egim=(-.04, 0))
    G.hedef.update({"palto": 7600})


if __name__ == "__main__":
    g = sys.argv[1]; os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); G = Kn("ss_kizil_palto2", g); ss_kizil_palto2(G); G.yaz("ss_kizil_palto2", "ozgun"); print("BITTI ss_kizil_palto2", g)
