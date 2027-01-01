"""ss_kumo_genin: Kumo Shōzoku — 2026-12-28. Kaynak: Kumo yeleği (tek omuz askılı) + oyundaki tanım ("kısa kollu lacivert tulum, tek omzu askılı beyaz-gri ceket").
  - KISA KOLLU LACİVERT TULUM (bedene oturur)
  - TEK OMUZ ASKILI BEYAZ-GRİ YELEK: sağ omuz açık, üst kenar sağ koltuk altından sol omza çapraz çıkar; önde iki cep, koyu kenar
python y_ss_kumo_genin.py <m|f>  → _tmp/kiyafet_bl/ozgun/ss_kumo_genin_<g>.bin, sonra bitir.sh ss_kumo_genin mf"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kanon_k import *
import dar
from y_kumo_kunoichi import kat_kes

LAC = R(.140, .150, .220); GRI = R(.770, .790, .830); GRIK = R(.520, .540, .590)


def ss_kumo_genin(G):
    o, T, j = G.o, G.T, G.j
    dar.tak(G); G.alt(LAC, LAC, kol=.52, sargi=None, pa=.10, bol=.004, yaka=.030); G.ten_kol(.48, 1.99)
    tek = lambda v: (G.boyun - .170 * o + (v[:, 0] + .150 * o) * 1.05) - v[:, 1]                  # üst kenar sağ koltuk altından sol boyun dibine tek çapraz; sol omuz kalır
    kat_kes(G, tek, "yelek", GRI, GRIK, (G.kalca - (G.belY - .060 * o)) / o, "dik", kol=0, gen=.012, dik=-.014, kat=.010, bel=True, ucgen=6000)
    for a in (-24, 24): G.cep(a, G.belY - .010 * o, .056, .050, GRI * .94, .008, True)
    G.hedef.update({"yelek": 5200})


if __name__ == "__main__":
    g = sys.argv[1]; os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); G = Kn("ss_kumo_genin", g); ss_kumo_genin(G); G.yaz("ss_kumo_genin", "ozgun"); print("BITTI ss_kumo_genin", g)
