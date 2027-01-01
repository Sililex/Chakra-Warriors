"""set_aogiri: Aogiri Shōzoku — animeden (2026-12-28). Kaynak: Ao (refs/kiyafet/ao/Ao's_Appearance.png, Ao.png, Ao_Part_III.png).
  - UZUN DENİZ YEŞİLİ PALTO: baldır ortasına iner, uzun kollu, önü açık; açıklık boyunca GENİŞ KREM ŞAL YAKA şeridi (ensede de döner), belde tek düğme; sallanır
  - koyu gri FİTİLLİ BOĞAZLI içlik (dikey fitiller)
  - koyu lacivert pantolon bedene oturur (dar.py)
python y_aogiri.py <m|f>  → _tmp/kiyafet_bl/ozgun/set_aogiri_<g>.bin, sonra bitir.sh set_aogiri mf"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kanon_k import *
import dar

TEAL = R(.080, .320, .385); TEALK = R(.045, .200, .245); KREM = R(.880, .850, .760); IC = R(.250, .245, .240); PANT = R(.150, .160, .220)


def set_aogiri(G):
    o, T, j = G.o, G.T, G.j
    dar.tak(G); G.alt(IC, PANT, kol=1.90, sargi=PANT * .92, pa=.20, bol=0, yaka=.080)
    W_i = [q for q in T.parca if q["ad"] == "ic"][-1]; G.yuzey(W_i["v"], W_i["f"], W_i["W"])
    for a in np.arange(-26, 27, 3.2):                                                         # boğazlı içlikte dikey fitiller
        yy = np.linspace(G.belY + .02 * o, G.boyun + .070 * o, 40); G.cizgi(np.full(40, a), yy, IC * .70, .0030, .0016, "fitil")
    et = G.ay + .50 * (G.diz - G.ay)
    G.ust("palto", TEAL, TEALK, (G.kalca - et) / o, "acik", kol=1.90, kol_gen=.018, gen=.030, ac=(.009, .088), eri=KREM, eri_en=.034, biye_en=.0080, yirt=.0, bel=False, ucgen=7800)
    G.sirt_pant_sil(et)
    W_p = [q for q in T.parca if q["ad"] == "palto"][-1]; G.yuzey(W_p["v"], W_p["f"], W_p["W"])
    G.dugme(-10, G.belY + .010 * o, .0085 * o, TEALK * .9, kal=.0060)
    G.hedef.update({"fitil": 900, "palto": 5200})


if __name__ == "__main__":
    g = sys.argv[1]; os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); G = Kn("set_aogiri", g); set_aogiri(G); G.yaz("set_aogiri", "ozgun"); print("BITTI set_aogiri", g)
