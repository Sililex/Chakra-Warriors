"""set_shakunetsu: Shakunetsu Shōzoku (yalnız kadın) — animeden (2026-12-28). Kaynak: Pakura (refs/kiyafet/pakura/Scorch_Release.png, ParukaAnime.png, Pakura2.png).
  - BOYUNDAN BAĞLI KOLSUZ KOYU ÜST: yüksek boyun, önde yaka yarığı, omuzlar açık
  - belde GENİŞ AÇIK GRİ KUŞAK, ortasında koyu şerit
  - belden dize inen LİLA ETEK panelleri, önü açık (altında koyu kısa şort); sallanır
  - pazudan bileğe LİLA KOL ÖRTÜSÜ; sağ uylukta beyaz bant; dizin altına siyah çizme
python y_shakunetsu.py f  → _tmp/kiyafet_bl/ozgun/set_shakunetsu_f.bin, sonra bitir.sh set_shakunetsu f"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kanon_k import *
import dar
from y_kumo_kunoichi import konc
from y_kumo_kenshi import sarili_bez

KOYU = R(.200, .200, .225); KOYUK = R(.120, .120, .140); LILA = R(.620, .560, .680); KUSAK = R(.800, .800, .810); BEYAZ_ = R(.900, .900, .900); SIYAH = R(.120, .120, .130)


def set_shakunetsu(G):
    o, T, j = G.o, G.T, G.j
    G.evi = .040; G.koltuk = .100; G.ic(KOYU, kol=0, yaka=.020)                              # boyundan bağlı: omuzlar açık
    dar.tak(G); G.pantolon(KOYUK, G.diz - .070 * o, 0, False, False)                          # koyu dar pantolon, çizmenin içine
    konc(G, SIYAH, G.ay - .005 * o, G.diz - .040 * o, centik=.030)
    G.uyluk_bant("Right", (.46, .58), .024, BEYAZ_)
    G.ten_kol(.06, .40); G.kolluk(LILA, .38, 1.94, (), pay=.0070)
    G.ust("ust", KOYU, KOYUK, (G.kalca - (G.belY - .040 * o)) / o, "dik", kol=0, gen=.012, dik=.058, bel=False, ucgen=5600)
    W_u = [q for q in T.parca if q["ad"] == "ust"][-1]; G.yuzey(W_u["v"], W_u["f"], W_u["W"])
    yy = np.linspace(G.boyun - .030 * o, G.boyun + .055 * o, 14); G.cizgi(np.zeros(14), yy, KOYUK * .6, .0030, .0030, "cizgi")       # yaka yarığı
    G.dis(G.kalca - .20 * o, True); G.yz()
    sarili_bez(G, "palto", np.radians(52), np.radians(308), G.belY - .040 * o, G.diz + .010 * o, .026, LILA, kat=.0, dal=.0070, n=(56, 26), etek=.020, faz=np.radians(180))
    G.halka("kusak", G.belY - .012 * o, .080, .0130, KUSAK); G.halka("kusak", G.belY - .012 * o, .014, .0150, KOYU)
    G.hedef.update({"cizgi": 200, "palto": 3200})


if __name__ == "__main__":
    g = sys.argv[1]; os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); G = Kn("set_shakunetsu", g); set_shakunetsu(G); G.yaz("set_shakunetsu", "ozgun"); print("BITTI set_shakunetsu", g)
