"""set_jinmon: Jinmon Butai Shōzoku — animeden (2026-12-28). Kaynak: Morino Ibiki (refs/kiyafet/jinmon/Ibiki_Blazing.png tam boy, Ibiki_Part_I.png yaka,
Ibiki_Confronts_Kisame.png). Sorgu ve İşkence Birliği üniforması:
  - arduvaz gri dik yakalı ceket: önde ortadan inen pat + 5 düğme, göğüste iki kapaklı düğmeli cep, kalçanın altına iner; uzun dar kol
  - siyah kemer + metal toka
  - gri pantolon bedene oturur (dar.py), bilekte beyaz sargı
  - üstte baldırın ortasına inen UZUN SİYAH PALTO: önü açık, geniş uzun kol, yüksek kalkık yaka; ön kenarda düğmeler
python y_jinmon.py <m|f>  → _tmp/kiyafet_bl/ozgun/set_jinmon_<g>.bin, sonra bitir.sh set_jinmon mf"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kanon_k import *
import dar, yaka_k

GRI = R(.360, .365, .410); GRIK = R(.240, .245, .280); SIYAH_ = R(.085, .085, .095); SIYAHK = R(.050, .050, .058); SARGI_ = R(.890, .885, .870); DUGME = R(.560, .565, .600)


def set_jinmon(G):
    o, T, j = G.o, G.T, G.j
    dar.tak(G); G.alt(GRI, GRI * .96, kol=0, sargi=SARGI_, pa=.26, bol=0, yaka=.030)
    G.ust("ceket", GRI, GRIK, .100, "dik", kol=1.90, kol_gen=.010, gen=.012, dik=.042, bel=True, ucgen=6400)
    yy = np.linspace(G.belY + .025 * o, G.boyun + .020 * o, 40); G.cizgi(np.zeros(40), yy, GRIK, .016, .0026, "cizgi")        # ön pat
    for y in np.linspace(G.belY + .045 * o, G.boyun - .010 * o, 5): G.dugme(0, y, .0068 * o, DUGME, kal=.0030)
    for sx in (-1, 1): G.cep(sx * 30, G.boyun - .175 * o, .060 * o, .070 * o, GRI * .97, kapak=True, dugme=DUGME)
    G.kemer(SIYAH_, .030)
    et = G.ay + .42 * (G.diz - G.ay)
    G.ust("palto", SIYAH_, SIYAHK, (G.kalca - et) / o, "acik", kol=1.94, kol_gen=.032, gen=.060, ac=(.150, .075), eri=SIYAH_ * 1.15, eri_en=.0140, biye_en=.0070, bel=False, ucgen=7600)
    yaka_k.yaka(G, SIYAH_, SIYAH_ * 1.25, "devrik", h=.052, pay=.020, flare=.062, flare_on=.5, egri=.9, gap0=.30, gap1=.90)   # trençkot: geniş yatık yaka (Ibiki_Blazing.png)
    G.sirt_pant_sil(et)
    for k, y in enumerate(np.linspace(G.belY - .02 * o, G.boyun - .12 * o, 4)): G.dugme(-24 - 4 * k, y, .0075 * o, SIYAHK * 1.6, kal=.0034)
    G.hedef.update({"cizgi": 600, "cep": 600})


if __name__ == "__main__":
    g = sys.argv[1]; os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); G = Kn("set_jinmon", g); set_jinmon(G); G.yaz("set_jinmon", "ozgun"); print("BITTI set_jinmon", g)
