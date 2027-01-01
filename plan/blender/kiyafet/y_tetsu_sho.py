"""set_tetsu_sho: Tetsu Shō Yoroi — animeden (2026-12-28). Kaynak: Mifune (refs/kiyafet/mifune/Mifune_full.png, Mifune.png, Mifune_vs._Hanzo_past.png).
  - KOYU YEŞİL ZIRH: omuzlarda dört kat büyük sode levhası, belden üç yönde üç katlı kalça levhaları (kusazuri); her katta dikey KIZIL BAĞ,
    en alt katın kenarı KIZIL
  - siyah kolsuz çapraz üst, altında geniş kollu gri kosode; yakada BEYAZ KAT YAKA
  - BEYAZ KUŞAK, önde düğüm + sarkan uçlar
  - gri pantolon bedene oturur (dar.py), dizin altından bileğe beyaz sargı
python y_tetsu_sho.py <m|f>  → _tmp/kiyafet_bl/ozgun/set_tetsu_sho_<g>.bin, sonra bitir.sh set_tetsu_sho mf"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kanon_k import *
import dar

YESIL = R(.150, .245, .175); YESILK = R(.080, .140, .095); KIZIL = R(.560, .120, .140); SIYAH = R(.140, .140, .155); GRI = R(.400, .410, .410)
BEYAZ_ = R(.920, .920, .910); SARGI_ = R(.900, .900, .895)
BAG = [(lambda t, u=u: u + 0 * t, .0060, KIZIL) for u in (-.55, 0.0, .55)]


def set_tetsu_sho(G):
    o, T, j = G.o, G.T, G.j
    dar.tak(G); G.alt(GRI, GRI * .95, kol=0, sargi=SARGI_, pa=.62, bol=0, yaka=.020)
    G.ust("kat1", BEYAZ_, BEYAZ_ * .80, .040, "capraz", kol=0, gen=.004, eri=BEYAZ_, eri_en=.0150, vy=1.205, bel=True, ucgen=2600)
    G.ust("kosode", GRI, GRI * .7, .090, "capraz", kol=1.86, kol_gen=.030, gen=.012, eri=GRI * .9, eri_en=.0130, vy=1.190, bel=True, ucgen=6000)    # geniş kollu gri kosode
    G.ust("kimono", SIYAH, SIYAH * .7, .110, "capraz", kol=0, gen=.016, eri=SIYAH * .85, eri_en=.0140, vy=1.175, bel=True, ucgen=6000)
    G.kusak(BEYAZ_, aci=20, kat=2, uc=True)
    G.kalca_levha(YESIL, acilar=(-78, -30, 30, 78), boy=.255, en=.098, lam=3, kenar=YESILK, uc_renk=KIZIL)
    G.omuzluk(YESIL, sekil="koseli", kat=4, boy=.225, genis=.150, kenar=YESILK, uc_renk=KIZIL, cik=.030, seritler=BAG)
    G.hedef.update({"kat1": 2600, "kosode": 5200})


if __name__ == "__main__":
    g = sys.argv[1]; os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); G = Kn("set_tetsu_sho", g); set_tetsu_sho(G); G.yaz("set_tetsu_sho", "ozgun"); print("BITTI set_tetsu_sho", g)
