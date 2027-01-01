"""ss_orman_zirh: Mori Yoroi — 2026-12-28. Kaynak: Hashirama savaş zırhı (refs/anime/full/hashirama/Hashirama_Senju_full_body_png.jpg)
+ oyundaki tanım ("kısa kesim lacivert tulum, kızıl zırh ve kolluklar, sırta çapraz bağlı büyük parşömen, beyaz bacak sargısı, siyah sandalet").
  - koyu lacivert tulum (bedene oturur), bilekte beyaz bacak sargısı
  - KIZIL LAMLI GÖĞÜS ZIRHI (yatay levha dilimleri), KATLI BÜYÜK OMUZLUKLAR, iki yanda KALÇA LEVHALARI, kızıl kolluklar
  - sırtta çapraz bağlı BÜYÜK PARŞÖMEN, göğüsten geçen kayış
python y_ss_orman_zirh.py <m|f>  → _tmp/kiyafet_bl/ozgun/ss_orman_zirh_<g>.bin, sonra bitir.sh ss_orman_zirh mf"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kanon_k import *
import dar
from y_detay import Esya

LAC = R(.160, .170, .230); LACK = R(.100, .105, .150); KIZIL = R(.520, .170, .140); KIZILK = R(.300, .085, .075); SARGI_ = R(.900, .895, .880)
KAGIT_ = R(.880, .830, .700); BAG = R(.420, .110, .100); AHSAP_ = R(.360, .240, .150); KAYIS = R(.240, .160, .110)


def sirt_parsomen(G, y, aci=38, boy=.400, r=.044, kagit=KAGIT_, bag=BAG, kayis=KAYIS):
    """sırta çapraz yatırılmış büyük makimono + önden geçen kayış (sağ omuzdan sol kalçaya)"""
    o = G.o; G.yz(); p = G.cevre(np.array([np.pi]), np.array([y]))[0]; p = p if np.isfinite(p).all() else np.array([0, y, -.14])
    a = np.radians(aci); ek = np.array([np.cos(a), np.sin(a), 0.0]); r_ = r * o; q = p + np.array([0, 0, -(r_ + .006 * o)]); b = boy * o / 2; E = Esya(G); ad = "esya"
    E.torna(ad, q, ek, [(-b, r_ * .93), (-b + .003, r_), (b - .003, r_), (b, r_ * .93)], kagit, q, 28)
    for sg in (-1, 1):
        E.torna(ad, q + ek * sg * b, ek * sg, [(0, r_ * .52), (.016 * o, r_ * .52), (.019 * o, r_ * .70), (.030 * o, r_ * .70), (.034 * o, r_ * .46)], AHSAP_, q, 18)   # ağaç göbek
        E.torna(ad, q + ek * sg * b * .62, ek, [(-.012 * o, r_ * 1.05), (.012 * o, r_ * 1.05)], bag, q, 28)                                                # kızıl bağ
    A = np.r_[np.linspace(-35, 35, 12), np.linspace(145, 215, 12)]                                                    # kayış: önde sağ omuz → sol kalça, arkada parşömen altından
    Yk = np.r_[np.linspace(G.boyun - .030 * o, G.belY - .020 * o, 12), np.linspace(G.belY - .020 * o, G.boyun - .030 * o, 12)]
    G.cizgi(A, Yk, kayis, .020, .0030, "kayis")
    G.hedef.update({"esya": 2600, "kayis": 700})


def ss_orman_zirh(G):
    o, T, j = G.o, G.T, G.j
    dar.tak(G); G.alt(LAC, LAC, kol=1.62, sargi=SARGI_, pa=.40, bol=.006, yaka=.040)
    G.zirh(KIZIL, ust=.080, alt=-.025, lam=4, kenar=KIZILK); G.kemer(KIZIL * .80, .036, -.018)                       # zırhın alt bandı
    G.omuzluk(KIZIL * .96, sekil="koseli", kat=4, boy=.150, genis=.125, kenar=KIZILK, cik=.022)
    G.kalca_levha(KIZIL * .92, (-84, -58, 58, 84), .200, .060, lam=3, kenar=KIZILK, ust=G.belY - .040 * o)
    G.kolluk(KIZIL * .94, 1.22, 1.90, (), yanlar=("Left", "Right"))
    sirt_parsomen(G, G.belY + .170 * o)


if __name__ == "__main__":
    g = sys.argv[1]; os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); G = Kn("ss_orman_zirh", g); ss_orman_zirh(G); G.yaz("ss_orman_zirh", "ozgun"); print("BITTI ss_orman_zirh", g)
