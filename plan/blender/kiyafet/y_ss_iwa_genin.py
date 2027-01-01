"""ss_iwa_genin: Iwa Shōzoku — 2026-12-28. Kaynak: oyundaki tanım ("kırmızı tulum, sırtı çantalı kahve ceket, sağ omuzda kırmızı kuşak");
köyün kendi setinden ayrı, dükkân seti.
  - KIRMIZI TULUM (uzun kol, bedene oturur)
  - KAHVE KISA KOLLU CEKET: kısa dik yaka, önde iki cep; sırtında kapaklı ÇANTA
  - SAĞ OMUZDAN SOL KALÇAYA çapraz KIRMIZI KUŞAK
python y_ss_iwa_genin.py <m|f>  → _tmp/kiyafet_bl/ozgun/ss_iwa_genin_<g>.bin, sonra bitir.sh ss_iwa_genin mf"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kanon_k import *
import dar

KIRMIZI = R(.600, .150, .140); KIRMIZIK = R(.400, .090, .090); KAHVE = R(.470, .340, .230); KAHVEK = R(.300, .210, .140); METAL_ = R(.600, .600, .620)


def sirt_canta(G, renk, koyu):
    """sırtta kapaklı kutu çanta: gövdenin sırt yüzüne oturur, kapak üstte"""
    o, T = G.o, G.T; y = G.belY + .120 * o; G.yz(); p = G.cevre(np.array([np.pi]), np.array([y]))[0]; p = p if np.isfinite(p).all() else np.array([0, y, -.14])
    Z_ = np.array([0, 0, -1.0]); X_ = np.cross(UP, Z_); bx, by, bz = .085 * o, .070 * o, .030 * o; c = p + Z_ * (bz + .004 * o)
    m = T.kolW < .3; e = G.kv, G.kW; G.kv, G.kW = T.v[m], T.W[m]
    G.giy("canta", *Y.kutu(c, X_, UP, Z_, bx, by, bz, .010 * o), renk)
    G.giy("canta", *Y.kutu(c + UP * (by * .55) + Z_ * (bz + .002 * o), X_, UP, Z_, bx * 1.02, by * .48, .006 * o, .004 * o), koyu)             # kapak
    G.giy("canta", *Y.kutu(c + UP * (by * .10) + Z_ * (bz + .009 * o), X_, UP, Z_, .010 * o, .008 * o, .003 * o, .002 * o), METAL_)           # toka
    G.kv, G.kW = e; G.hedef["canta"] = 900


def ss_iwa_genin(G):
    o, T, j = G.o, G.T, G.j
    dar.tak(G); G.alt(KIRMIZI, KIRMIZI, kol=1.86, sargi=None, pa=.10, bol=.004, yaka=.032)
    G.ust("ceket", KAHVE, KAHVEK, (G.kalca - (G.kalca - .010 * o)) / o, "dik", kol=.36, kol_gen=.010, gen=.008, dik=.022, kat=.012, bel=True, ucgen=6400)
    for a in (-30, 30): G.cep(a, G.belY + .020 * o, .058, .050, KAHVE * .94, .009, True)
    G.dis(G.kalca - .25 * o, True); G._dn = None; G.yz()                                          # dış yüzey ceketle yenilenir (yoksa kuşak ceketin altına gömülüyordu)
    A = np.r_[np.linspace(46, -52, 26), np.linspace(-58, -122, 10), np.linspace(-128, -226, 26), np.linspace(-232, -308, 10)]   # sol kalça → sağ omuz → sırt → sol kalça
    Yk = np.r_[np.linspace(G.belY - .070 * o, G.boyun - .040 * o, 26), np.full(10, G.boyun - .020 * o), np.linspace(G.boyun - .040 * o, G.belY - .070 * o, 26), np.full(10, G.belY - .075 * o)]
    ok = np.isfinite(G.cevre(np.radians(A), Yk)).all(1); G.cizgi(A[ok], Yk[ok], KIRMIZI * 1.05, .042, .0046, "kusak2")
    sirt_canta(G, KAHVE * .90, KAHVEK)
    G.hedef.update({"ceket": 6000, "kusak2": 900})


if __name__ == "__main__":
    g = sys.argv[1]; os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); G = Kn("ss_iwa_genin", g); ss_iwa_genin(G); G.yaz("ss_iwa_genin", "ozgun"); print("BITTI ss_iwa_genin", g)
