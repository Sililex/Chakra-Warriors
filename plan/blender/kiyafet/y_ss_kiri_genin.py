"""ss_kiri_genin: Kiri Shōzoku — 2026-12-28. Kaynak: oyundaki tanım ("uzun kollu lacivert tulum, omuzluklu mavimsi beyaz zırh yelek,
dirsekten bileğe ve dizden bileğe çizgili mavi koruyucular"); köyün kendi yeleğinden ayrı, dükkân seti.
  - UZUN KOLLU LACİVERT TULUM (bedene oturur)
  - MAVİMSİ BEYAZ ZIRH YELEK + yuvarlak OMUZLUKLAR
  - dirsekten bileğe ve dizden bileğe ÇİZGİLİ MAVİ KORUYUCULAR (yatay açık-koyu bantlar)
python y_ss_kiri_genin.py <m|f>  → _tmp/kiyafet_bl/ozgun/ss_kiri_genin_<g>.bin, sonra bitir.sh ss_kiri_genin mf"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kanon_k import *
import dar
from y_ss_kimono_etek import corap

LAC = R(.140, .150, .220); BMAVI = R(.700, .780, .880); BMAVIK = R(.440, .520, .640); MAVI = R(.260, .420, .640); MAVIC = R(.160, .260, .420)


def ss_kiri_genin(G):
    o, T, j = G.o, G.T, G.j
    dar.tak(G); G.alt(LAC, LAC, kol=1.86, sargi=None, pa=.10, bol=.004, yaka=.034)
    corap(G, MAVI, G.ay + .012 * o, G.diz - .006 * o, pay=.0120)                                   # baldır koruyucu
    G.renkle(("cizme",), lambda v: np.sin((v[:, 1] - G.ay) / o * 2 * np.pi / .070), MAVIC)        # yatay çizgiler
    G.kolluk(MAVI, 1.02, 1.92, ())
    tk = lambda v: np.where(v[:, 0] > 0, T.kol_t(v, "Left")[0], T.kol_t(v, "Right")[0])
    G.renkle(("kolluk",), lambda v: np.sin(tk(v) * 2 * np.pi / .30), MAVIC)
    G.zirh(BMAVI, ust=.080, alt=-.040, lam=2, kenar=BMAVIK)
    G.omuzluk(BMAVI * .97, sekil="yuvarlak", kat=1, boy=.095, genis=.100, kenar=BMAVIK, cik=.014)


if __name__ == "__main__":
    g = sys.argv[1]; os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); G = Kn("ss_kiri_genin", g); ss_kiri_genin(G); G.yaz("ss_kiri_genin", "ozgun"); print("BITTI ss_kiri_genin", g)
