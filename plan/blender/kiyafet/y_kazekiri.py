"""set_kazekiri: Kazekiri Shōzoku — animeden (2026-12-28). Kaynak: Baki (refs/kiyafet/baki/Baki_Naruto_Mobile.png, Baki_Infobox.png, Hayate_vs_Baki.png).
  - koyu zeytin-kahve uzun kollu takım
  - AÇIK ZEYTİN Suna yeleği: YÜKSEK DİK YAKA, omuzları örten geniş yuvarlak levhalar, belde bir sıra kapaklı küçük cep, göğüste toka
  - sağ uylukta beyaz SARGI; pantolon bedene oturur (dar.py), incikte beyaz sargı
python y_kazekiri.py <m|f>  → _tmp/kiyafet_bl/ozgun/set_kazekiri_<g>.bin, sonra bitir.sh set_kazekiri mf"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kanon_k import *
import dar

TAKIM = R(.300, .270, .200); HAKI = R(.560, .560, .400); HAKIK = R(.380, .380, .260); SARGI_ = R(.900, .895, .880); METAL_ = R(.720, .720, .730)


def set_kazekiri(G):
    o, T, j = G.o, G.T, G.j
    dar.tak(G); G.alt(TAKIM, TAKIM * .95, kol=1.88, sargi=SARGI_, pa=.32, bol=0, yaka=.020)
    G.uyluk_bant("Right", (.36, .46, .56), .030, SARGI_)
    ety = G.belY - .050 * o
    G.ust("yelek", HAKI, HAKIK, (G.kalca - ety) / o, "dik", kol=0, gen=.014, dik=.064, kat=.006, bel=False, ucgen=5600)
    G.omuzluk(HAKI * .97, sekil="yuvarlak", boy=.110, genis=.125, cik=.016, kenar=HAKIK)
    for a in np.arange(-56, 57, 16): G.cep(a, ety + .040 * o, .030 * o, .040 * o, HAKI * .92, kal=.0140, kapak=True, kose=.15)
    G.cep(-8, G.boyun - .080 * o, .030 * o, .012 * o, METAL_, kal=.0110, kapak=False)
    G.hedef.update({"cep": 1600})


if __name__ == "__main__":
    g = sys.argv[1]; os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); G = Kn("set_kazekiri", g); set_kazekiri(G); G.yaz("set_kazekiri", "ozgun"); print("BITTI set_kazekiri", g)
