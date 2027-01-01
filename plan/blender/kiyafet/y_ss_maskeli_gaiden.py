"""ss_maskeli_gaiden: Kakashi Gaiden — 2026-12-28. Kaynak: genç Kakashi (Kakashi Gaiden; refs/anime/kakashi.jpg yüz) + oyundaki tanım ("maskeli kısa kollu
lacivert takım (omuzlarda gri şerit), göğüste çapraz kahve kılıç kayışı, açık kahve kemer, plakalı kolluklar, beyaz bacak sargısı").
Yüz maskesi oyunun yüz eşyası (kumaş maske) ile takılır; burada yüksek boğazlı yaka.
  - YÜKSEK BOĞAZLI KISA KOLLU LACİVERT ÜST, omuzlarda GRİ ŞERİT; LACİVERT PANTOLON
  - göğüste ÇAPRAZ KAHVE KILIÇ KAYIŞI (sağ omuz → sol kalça), sırtta çapraz KISA KILIÇ (beyaz kabzalı tantō)
  - AÇIK KAHVE KEMER + kese; önkolda PLAKALI KOLLUK; incikte BEYAZ BACAK SARGISI
python y_ss_maskeli_gaiden.py <m|f>  → _tmp/kiyafet_bl/ozgun/ss_maskeli_gaiden_<g>.bin, sonra bitir.sh ss_maskeli_gaiden mf"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kanon_k import *
import dar
import types
from y_shugonin import parca_kes
from y_ss_kimono_etek import corap
from y_detay import Esya
from y_ss_esofman_yirtik import uzuv_halka

LAC = R(.120, .150, .260); LACK = R(.070, .085, .160); GRI = R(.540, .550, .580); KAHVE = R(.380, .250, .150); AKAHVE = R(.620, .480, .320)
SARGI_ = R(.900, .895, .880); METAL_ = R(.640, .650, .680); KABZA = R(.880, .870, .840); KIN = R(.180, .170, .170)


def ss_maskeli_gaiden(G):
    o, T, j = G.o, G.T, G.j
    dar.tak(G); G.ten_kol(.40, 1.99); G.ic(LAC, kol=.48, yaka=.060)
    G.pantolon(LAC, G.ay + .45 * (G.diz - G.ay), 0, False, False)                                   # paça sargının içinde
    corap(G, SARGI_, G.ay - .005 * o, G.ay + .56 * (G.diz - G.ay), pay=.0105)                       # beyaz bacak sargısı
    W_c = [q for q in T.parca if q["ad"] == "cizme"][-1]
    for sd in ("Left", "Right"):
        for t in (1.50, 1.64, 1.78, 1.90): uzuv_halka(G, W_c, sd, "bacak", t, .006, SARGI_ * .84, kal=.0022, yuk=.0008)   # sargı kat izleri
        uzuv_halka(G, W_c, sd, "bacak", 1.455, .016, SARGI_ * .96, kal=.0050, yuk=.0016)                   # sargı ağzı (paçayı örter)
    G.kolluk(LACK, 1.22, 1.92, (), pay=.0040)
    for sd in ("Left", "Right"):                                                                   # kolluk plakası (üst yarı)
        n0 = len(T.parca); G.kolluk(METAL_, 1.36, 1.82, (), yanlar=(sd,), pay=.0075)
        a_, b_ = j[sd + "LowerArm"], j[sd + "Hand"]; ax = nrm(b_ - a_); up = nrm(UP - ax * (UP @ ax))
        parca_kes(types.SimpleNamespace(parca=T.parca[n0:]), 0, lambda v: ((v - a_) - np.outer((v - a_) @ ax, ax)) @ up - .006 * o)
        for q in T.parca[n0:]: q["ad"] = "plaka"
    G.omuzluk(GRI, sekil="yuvarlak", kat=1, boy=.085, genis=.095, kenar=GRI * .85, cik=.004)     # omuzlarda gri şerit (yumuşak yastık)
    G.dis(G.kalca - .25 * o, True); G._dn = None; G.yz(); G.kemer(AKAHVE, .030, -.030); G.kese(KAHVE, aci=200)
    A = np.r_[np.linspace(-38, 38, 14), np.linspace(142, 218, 14)]                                  # çapraz kılıç kayışı
    Yk = np.r_[np.linspace(G.boyun - .030 * o, G.belY - .010 * o, 14), np.linspace(G.belY - .010 * o, G.boyun - .030 * o, 14)]
    G.cizgi(A, Yk, KAHVE, .018, .0035, "kayis")
    G.yz(); p = G.cevre(np.array([np.pi]), np.array([G.belY + .120 * o]))[0]                         # sırtta çapraz tantō
    a = np.radians(-52); ek = np.array([np.cos(a), np.sin(a), 0.0]); q = p + np.array([0, 0, -.020 * o]); E = Esya(G)
    E.torna("esya", q - ek * .060 * o, ek, [(-.150 * o, .010 * o), (.060 * o, .012 * o), (.066 * o, .009 * o)], KIN, q, 14)            # kın
    E.torna("esya", q + ek * .006 * o, ek, [(0, .020 * o), (.005 * o, .020 * o), (.006 * o, .010 * o)], METAL_, q, 18)                # tsuba
    E.torna("esya", q + ek * .012 * o, ek, [(0, .0095 * o), (.085 * o, .0090 * o), (.090 * o, .0060 * o)], KABZA, q, 14)            # beyaz kabza
    G.hedef.update({"esya": 900, "kayis": 600})


if __name__ == "__main__":
    g = sys.argv[1]; os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); G = Kn("ss_maskeli_gaiden", g); ss_maskeli_gaiden(G); G.yaz("ss_maskeli_gaiden", "ozgun"); print("BITTI ss_maskeli_gaiden", g)
