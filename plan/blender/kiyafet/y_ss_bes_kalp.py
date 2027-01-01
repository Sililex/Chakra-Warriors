"""ss_bes_kalp: Itoguchi Shōzoku — 2026-12-28. Kaynak: Kakuzu cübbesiz hali (refs/anime/kakuzu.jpg: kollarda koyu bant, belde kuşak, sandalet) + oyundaki tanım
("kolsuz koyu lacivert üst, kalın gri boyunluk, geniş beyaz kuşak, mor-gri pantolon, beyaz bacak sargısı ve sandalet").
  - KOLSUZ KOYU LACİVERT ÜST, boyunda KALIN GRİ BOYUNLUK; önkolda koyu bant
  - GENİŞ BEYAZ KUŞAK (üç kat sargı)
  - MOR-GRİ PANTOLON paçası BEYAZ BACAK SARGISININ içinde
python y_ss_bes_kalp.py <m|f>  → _tmp/kiyafet_bl/ozgun/ss_bes_kalp_<g>.bin, sonra bitir.sh ss_bes_kalp mf"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kanon_k import *
import dar
from y_ss_kimono_etek import corap
from y_ss_esofman_yirtik import uzuv_halka

LACK = R(.090, .105, .180); GRI = R(.480, .490, .510); BEYAZ_ = R(.900, .895, .880); MORGRI = R(.330, .300, .380); KOYU = R(.100, .100, .110)


def ss_bes_kalp(G):
    o, T, j = G.o, G.T, G.j
    dar.tak(G); G.ten_kol(.04, 1.99); G.ic(LACK, kol=0, yaka=.030, alt=.010)
    for sd in ("Left", "Right"):                                                                   # önkolda koyu bant
        G.kolluk(KOYU, 1.30, 1.42, (), yanlar=(sd,), pay=.0030)
    G.pantolon(MORGRI, G.ay + .45 * (G.diz - G.ay), 0, False, False)
    corap(G, BEYAZ_, G.ay - .005 * o, G.ay + .56 * (G.diz - G.ay), pay=.0105)
    W_c = [q for q in T.parca if q["ad"] == "cizme"][-1]
    for sd in ("Left", "Right"):
        for t in (1.50, 1.64, 1.78, 1.90): uzuv_halka(G, W_c, sd, "bacak", t, .006, BEYAZ_ * .84, kal=.0022, yuk=.0008)
        uzuv_halka(G, W_c, sd, "bacak", 1.455, .016, BEYAZ_ * .96, kal=.0050, yuk=.0016)
    W_i = [q for q in T.parca if q["ad"] == "ic"][-1]; G.yuzey(W_i["v"], W_i["f"], W_i["W"]); G.kusak(BEYAZ_, aci=0, kat=3, uc=False)
    G.halka("kusak", G.belY + .046 * o, .012, .0130, BEYAZ_ * .94)
    G.dis(G.kalca - .25 * o, True); G._dn = None; G.yz(); G.atki(GRI, .052, (), dy=.012)          # kalın gri boyunluk
    G.hedef.update({})


if __name__ == "__main__":
    g = sys.argv[1]; os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); G = Kn("ss_bes_kalp", g); ss_bes_kalp(G); G.yaz("ss_bes_kalp", "ozgun"); print("BITTI ss_bes_kalp", g)
