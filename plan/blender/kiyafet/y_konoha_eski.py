"""set_konoha_eski: Kyū Konoha Shōzoku — animeden (2026-12-28). Kaynak: eski tip Konoha yeleği (refs/kiyafet/eski/Konoha_flak_jacket-_older_version.png),
savaş dönemi zırhlı yelek (Wartime_flak_jacket.png: omuz yastıkları, altta kalın bant).
  - açık haki yelek: cepsiz, önde fermuar çizgisi, kısa dik yaka; ön panellerde BEYAZ KIVRIMLI ÇİZGİLER; altta kalın bant; omuzlarda yastıklı levha
  - koyu lacivert uzun kollu içlik, boynu saran yüksek yaka
  - koyu lacivert pantolon bedene oturur (dar.py), bilekte beyaz sargı
python y_konoha_eski.py <m|f>  → _tmp/kiyafet_bl/ozgun/set_konoha_eski_<g>.bin, sonra bitir.sh set_konoha_eski mf"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kanon_k import *
import dar

HAKI = R(.600, .635, .500); HAKIK = R(.420, .450, .340); LAC = R(.140, .150, .200); BEYAZ_ = R(.930, .930, .915); SARGI_ = R(.890, .885, .870)


def set_konoha_eski(G):
    o, T, j = G.o, G.T, G.j
    dar.tak(G); G.alt(LAC, LAC * .95, kol=1.88, sargi=SARGI_, pa=.26, bol=0, yaka=.058)
    ety = G.belY - .060 * o
    G.ust("yelek", HAKI, HAKIK, (G.kalca - ety) / o, "dik", kol=0, gen=.008, dik=.022, bel=False, ucgen=5600)
    yy = np.linspace(ety + .03 * o, G.boyun + .02 * o, 40); G.cizgi(np.zeros(40), yy, HAKIK * .8, .006, .0024, "cizgi")
    for sx in (-1, 1):                                                                         # ön panelde iki kıvrımlı beyaz çizgi
        y = np.linspace(ety + .050 * o, G.boyun - .085 * o, 60); u = (y - y[0]) / (y[-1] - y[0])
        G.cizgi(sx * (16 + 30 * u ** 1.4 + 6 * np.sin(u * 7.5)), y, BEYAZ_, .0042, .0022, "cizgi")
        y2 = np.linspace(ety + .030 * o, G.belY + .080 * o, 40); u2 = (y2 - y2[0]) / (y2[-1] - y2[0])
        G.cizgi(sx * (38 + 20 * u2 - 9 * np.sin(u2 * 5.0)), y2, BEYAZ_, .0042, .0022, "cizgi")
    G.halka("yelekalt", ety + .024 * o, .046, .0085, HAKI * .90)
    G.omuzluk(HAKI * .96, sekil="koseli", boy=.075, genis=.095, cik=.012, kenar=HAKIK)
    G.hedef.update({"cizgi": 700, "yelekalt": 600})


if __name__ == "__main__":
    g = sys.argv[1]; os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); G = Kn("set_konoha_eski", g); set_konoha_eski(G); G.yaz("set_konoha_eski", "ozgun"); print("BITTI set_konoha_eski", g)
