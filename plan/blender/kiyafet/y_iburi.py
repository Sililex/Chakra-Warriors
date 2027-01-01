"""set_iburi: Iburi Shōzoku — animeden (2026-12-28). Kaynak: Iburi klanı köylüleri (refs/kiyafet/iburi/Iburi_Ichizoku.png: sade kaba kumaş tunik,
önü yarıklı bağcıklı yaka, kısa kol), Sekiei (Sekiei.png: açık lavanta üst, V yaka).
  - zeytin-kahve kaba kısa kollu tunik: düşük yuvarlak yaka, önde yarık + çapraz bağcık; kalçanın altına iner
  - farklı tonlarda dikişli YAMALAR (göğüs, sırt, yan)
  - belde ince burgu ip kuşak, yanda düğüm + iki uç
  - kahve pantolon bedene oturur (dar.py), bilekte kirli krem sargı; kollar çıplak
python y_iburi.py <m|f>  → _tmp/kiyafet_bl/ozgun/set_iburi_<g>.bin, sonra bitir.sh set_iburi mf"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kanon_k import *
import dar

TUNIK = R(.450, .425, .345); TUNIKK = R(.310, .290, .230); PANT = R(.360, .300, .240); SARGI_ = R(.800, .760, .660); IP_ = R(.640, .560, .420)
YAMA1 = R(.520, .470, .380); YAMA2 = R(.380, .380, .330); YAMA3 = R(.560, .520, .450); IPLIK = R(.250, .220, .180)


def set_iburi(G):
    o, T, j = G.o, G.T, G.j
    dar.tak(G); G.alt(TUNIK * .9, PANT, kol=0, sargi=SARGI_, pa=.26, bol=0, yaka=.008)
    G.ten_kol(.44, 1.99)
    G.ust("tunik", TUNIK, TUNIKK, .120, "dik", kol=.56, kol_gen=.018, gen=.020, dik=.002, bel=True, ucgen=6400)
    yy = np.linspace(G.boyun - .135 * o, G.boyun + .004 * o, 24); G.cizgi(np.zeros(24), yy, TUNIKK * .7, .0055, .0024, "cizgi")   # ön yarık
    G.bagcik(0, G.boyun - .125 * o, G.boyun - .015 * o, 3, IPLIK * 1.4, yari=6.0)
    G.yama(-34, G.boyun - .230 * o, .060 * o, .052 * o, YAMA1, IPLIK, 5)
    G.yama(160, G.boyun - .160 * o, .075 * o, .060 * o, YAMA2, IPLIK, 6)
    G.yama(95, G.belY - .060 * o, .050 * o, .060 * o, YAMA3, IPLIK, 5)
    G.ip(IP_, aci=32)
    G.hedef.update({"cizgi": 400, "yama": 500})


if __name__ == "__main__":
    g = sys.argv[1]; os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); G = Kn("set_iburi", g); set_iburi(G); G.yaz("set_iburi", "ozgun"); print("BITTI set_iburi", g)
