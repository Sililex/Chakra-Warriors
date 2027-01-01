"""set_taka_kenshi: Taka Kenshi Shōzoku — animeden (2026-12-28). Kaynak: Suigetsu (refs/kiyafet/suigetsu/Suigetsu_body.png, Suigetsu_Hōzuki.png).
  - MOR KOLSUZ BOĞAZLI ÜST; göğüste yatay kahve kılıç kayışı (önde düğmeli)
  - belde KAHVE KEMER (tokalı), kalçada eğik ikinci kemer + kese
  - kemerin arkasından dize sarkan BEJ ÖRTÜ (sallanır)
  - açık gri pantolon baldır ortasında biter (bedene oturur, dar.py); altında bileğe kahve deri konç; çıplak kollar
python y_taka_kenshi.py <m|f>  → _tmp/kiyafet_bl/ozgun/set_taka_kenshi_<g>.bin, sonra bitir.sh set_taka_kenshi mf"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kanon_k import *
import dar
from y_kumo_kunoichi import konc
from y_kumo_kenshi import sarili_bez

MOR = R(.560, .420, .600); MORK = R(.380, .270, .410); KAHVE = R(.420, .300, .210); PANT = R(.680, .715, .770); BEJ = R(.800, .770, .680); METAL_ = R(.700, .690, .660)


def set_taka_kenshi(G):
    o, T, j = G.o, G.T, G.j
    pa = .55; dar.tak(G); G.alt(MOR, PANT, kol=0, sargi=KAHVE, pa=pa, bol=0, yaka=.068); G.ayak = None
    konc(G, KAHVE, G.ay - .005 * o, G.ay + (pa + .03) * (G.diz - G.ay), centik=0.0)
    G.ten_kol(.06, 1.99)
    G.halka("kayis", G.boyun - .175 * o, .032, .0085, KAHVE); G.dugme(-28, G.boyun - .175 * o, .0080 * o, METAL_, kal=.0070)      # göğüs kayışı
    G.halka("kemer", G.belY - .030 * o, .036, .0100, KAHVE); G.cep(0, G.belY - .030 * o, .034 * o, .028 * o, METAL_ * .9, kal=.0130, kapak=False)
    G.halka("kemer2", G.kalca - .020 * o, .030, .0120, KAHVE * .92, egim=(.09, 0)); G.kese(KAHVE * .85, aci=-75)
    G.dis(G.kalca - .20 * o, True); G.yz()
    sarili_bez(G, "palto", np.radians(148), np.radians(214), G.belY - .045 * o, G.diz - .020 * o, .034, BEJ, kat=.0, dal=.0060, n=(20, 30), etek=.030, faz=np.radians(90))
    G.hedef.update({"kayis": 500, "kemer": 600, "kemer2": 600, "palto": 2000})


if __name__ == "__main__":
    g = sys.argv[1]; os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); G = Kn("set_taka_kenshi", g); set_taka_kenshi(G); G.yaz("set_taka_kenshi", "ozgun"); print("BITTI set_taka_kenshi", g)
