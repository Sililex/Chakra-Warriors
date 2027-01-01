"""set_kurama: Kurama Shōzoku — animeden (2026-12-28). Kaynak: Kurama Unkai (refs/kiyafet/kurama/Unkai_Kurama.png: açık gri-lavanta dış kimono,
yakada turuncu + yeşil-turkuaz + gri kat yakalar), Kurama Yakumo (Yakumo_Kurama.png: kat kat yaka, kimono).
  - üst üste giyilen kimonolar (kasane): en içte gri yüksek yaka, üstünde yeşil-turkuaz, onun üstünde turuncu kat; her iç kat bir öncekinden
    sığ V'de, dış kimononun yakasının içinde sırayla görünür (alttakilerin örtülen yeri silinir)
  - açık gri-lavanta dış kimono: çapraz yaka, bileğe inen geniş kol, dize iner (yanlar yırtmaçlı, sallanır)
  - belde koyu turkuaz geniş kuşak, önde turuncu kordon
  - koyu gri pantolon bedene oturur (dar.py), bilekte açık sargı
python y_kurama.py <m|f>  → _tmp/kiyafet_bl/ozgun/set_kurama_<g>.bin, sonra bitir.sh set_kurama mf"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kanon_k import *
import dar

DIS = R(.700, .690, .765); DISK = R(.520, .505, .580); TURUNCU = R(.860, .480, .170); TURKUAZ = R(.200, .470, .470); ICGRI = R(.760, .765, .780)
OBI = R(.180, .300, .320); PANT = R(.250, .250, .285); SARGI_ = R(.860, .855, .850)


def set_kurama(G):
    o, T, j = G.o, G.T, G.j
    dar.tak(G); G.alt(ICGRI, PANT, kol=0, sargi=SARGI_, pa=.26, bol=0, yaka=.050)
    G.ust("kat1", TURKUAZ, TURKUAZ * .75, .040, "capraz", kol=0, gen=.004, eri=TURKUAZ, eri_en=.0150, vy=1.205, bel=True, ucgen=2600)
    G.ust("kat2", TURUNCU, TURUNCU * .75, .050, "capraz", kol=0, gen=.006, eri=TURUNCU, eri_en=.0150, vy=1.182, bel=True, ucgen=2600)
    et = G.diz - .010 * o; n0 = len(T.parca)
    G.ust("palto", DIS, DISK, (G.kalca - et) / o, "capraz", kol=1.92, kol_gen=.030, gen=.026, eri=DIS * .92, eri_en=.0150, vy=1.150, yirt=.20, bel=True, ucgen=7600)
    for p in T.parca[n0:]:
        if p["ad"] == "palto_on": p["ad"] = "serit"                                           # çapraz üst kat cübbeyle birlikte sallansın
    G.kusak(OBI, kordon=TURUNCU, aci=40, kat=3, uc=False)
    G.hedef.update({"serit": 1400, "kat1": 2600, "kat2": 2600})


if __name__ == "__main__":
    g = sys.argv[1]; os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); G = Kn("set_kurama", g); set_kurama(G); G.yaz("set_kurama", "ozgun"); print("BITTI set_kurama", g)
