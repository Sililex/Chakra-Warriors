"""set_kiri_kenshi: Kiri Kenshi Shōzoku — animeden (2026-12-28). Kaynak: Hōzuki Mangetsu (refs/kiyafet/mangetsu/Hozuki_Mangetsu.png, Mangetsu_killing.png)
ve Sis'in eski Yedi Kılıççısı (refs/kiyafet/fuguki/Previous_Swordsmen_of_the_Mist.png).
  - SİYAH KOLSUZ ÜST, kayık yaka; çıplak kollar
  - GRİ BOYUNLUK: boynu saran kalın gevşek atkı + omuza dökülen kısa yaka örtüsü
  - GENİŞ BEL BAĞI (koyu gri, iki kat, önde sarkan uçlar)
  - koyu pantolon bedene oturur (dar.py), baldırda gri sargı
python y_kiri_kenshi.py <m|f>  → _tmp/kiyafet_bl/ozgun/set_kiri_kenshi_<g>.bin, sonra bitir.sh set_kiri_kenshi mf"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kanon_k import *
import dar

SIYAH = R(.140, .140, .155); SIYAHK = R(.080, .080, .090); BOYUN = R(.700, .680, .640); KUSAK = R(.330, .335, .345); PANT = R(.200, .205, .220); SARGI_ = R(.640, .640, .630)


def set_kiri_kenshi(G):
    o, T, j = G.o, G.T, G.j
    dar.tak(G); G.alt(SIYAH, PANT, kol=0, sargi=SARGI_, pa=.40, bol=0, yaka=.010)
    G.ten_kol(.06, 1.99)
    G.ust("ust", SIYAH, SIYAHK, (G.kalca - (G.belY - .060 * o)) / o, "dik", kol=0, gen=.012, dik=-.012, bel=False, ucgen=5200)
    G.kusak(KUSAK, aci=25, kat=2, uc=True)
    G.omuz_ortu(BOYUN, on=.080, ark=.100, kol=.36, dalga=.014, kenar=BOYUN * .82, rulo=False)
    G.atki(BOYUN * 1.02, kalin=.030, uc=(), dy=.006)
    G.hedef.update({"ust": 4800})


if __name__ == "__main__":
    g = sys.argv[1]; os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); G = Kn("set_kiri_kenshi", g); set_kiri_kenshi(G); G.yaz("set_kiri_kenshi", "ozgun"); print("BITTI set_kiri_kenshi", g)
