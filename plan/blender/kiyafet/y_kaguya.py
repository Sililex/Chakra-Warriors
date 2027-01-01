"""set_kaguya: Kaguya Shōzoku — animeden (2026-12-28). Kaynak: Kaguya klanı savaşçıları (refs/kiyafet/kaguya/Kaguya_Men.png) + Kimimaro (Kimimaro_full.png).
  - açık gri kimono: derin çapraz yaka, yakada açık gri geniş şerit; bileğe inen kol; uyluğun ortasına iner, altında koyu iç kat
  - kalın MOR BURGU İP: belde üç kollu burgulu halat, arkada iki ilmekli düğüm, düğümden dizin arkasına sarkan iki kalın uç (sallanır)
  - koyu kömür pantolon bedene oturur (dar.py), baldırın yarısından bileğe beyaz sargı
python y_kaguya.py <m|f>  → _tmp/kiyafet_bl/ozgun/set_kaguya_<g>.bin, sonra bitir.sh set_kaguya mf"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kanon_k import *
import dar

GRI = R(.600, .615, .660); GRIK = R(.440, .450, .490); YAKA = R(.820, .825, .850); IC = R(.300, .300, .330)
PANT = R(.180, .180, .205); SARGI_ = R(.880, .875, .860); MOR = R(.470, .370, .580)


def burgu(G, ad, Q, r, renk, kollar=3, adim=1.0, kapali=False, W_=None):
    """Q yolu boyunca kalın burgulu ip: her kol ayrı yuvarlak boru, yol boyunca döner (bükümlü halat)"""
    Q = np.asarray(Q, float); T_ = nrm(np.gradient(Q, axis=0)); ref = np.where(np.abs(T_[:, 1:2]) > .9, R(1.0, 0, 0)[None], UP[None])
    N_ = nrm(np.cross(T_, ref)); B_ = nrm(np.cross(T_, N_)); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]
    pr = [(np.cos(q) * r * .56, -np.sin(q) * r * .56) for q in np.linspace(0, 2 * np.pi, 8, endpoint=False)]
    for k in range(kollar):
        u = L / (r * 3.1) * adim + k * 2 * np.pi / kollar; M = Q + (N_ * np.cos(u)[:, None] + B_ * np.sin(u)[:, None]) * r * .50
        vv, ff, _ = Y.supur(M, N_, B_, pr, kapali)
        c = np.tile(renk * (1 - .09 * k), (len(vv), 1))
        if W_ is None: G.giy(ad, vv, ff, c)
        else: G.T.ekle(ad, vv, ff, c, W_(vv))


def set_kaguya(G):
    o, T, j = G.o, G.T, G.j
    dar.tak(G); G.alt(IC, PANT, kol=0, sargi=SARGI_, pa=.52, bol=0, yaka=.020)
    G.ust("kimono", GRI, GRIK, .170, "capraz", kol=1.90, kol_gen=.022, gen=.016, eri=YAKA, eri_en=.0165, vy=1.120, bel=True, ucgen=6800)
    # --- belde burgulu halat (kimononun dış yüzeyine oturur)
    G.yz(); r = .0260 * o; a = np.linspace(0, 2 * np.pi, 240, endpoint=False); yb = G.belY - .012 * o
    P = Y.yumusat(G.cevre(a, np.full(240, yb)), 3, True); N = nrm(P * [1, 0, 1] - [0, 0, j["Neck"][2] * .5]); M = P + N * r * .95
    burgu(G, "halat", M, r, MOR, kapali=True, W_=G.bel_kop); G.hedef["halat"] = 3200
    # --- arkada düğüm: iki yana açılan iki ilmek + ortada sarılı göbek
    i = int(np.argmin(M[:, 2])); Z_ = nrm((N[i] * [1, 0, 1])[None])[0]; X_ = np.cross(UP, Z_); D = M[i] + Z_ * r * 1.0
    e = G.kv, G.kW; m = T.kolW < .3; G.kv, G.kW = T.v[m], T.W[m]
    for sx in (-1, 1):
        t = np.linspace(0, 1, 40); aa = t * 2 * np.pi
        Q = D + X_ * (sx * (.058 * o) * (1 - np.cos(aa)) * .5 * (1 + .25 * np.sin(aa)))[:, None] + UP * (.034 * o * np.sin(aa))[:, None] + Z_ * (r * .6 * np.sin(aa / 2))[:, None]
        burgu(G, "dugum", Q, r * .82, MOR * .97)
    for k in range(4):                                                                         # göbek: ilmeklerin ortasına sarılı kısa turlar
        t = np.linspace(0, 1, 30); aa = t * 2 * np.pi; Q = D + X_ * ((k - 1.5) * r * .55) + UP * (np.sin(aa) * r * 1.15)[:, None] + Z_ * (np.cos(aa) * r * 1.0 + r * .5)[:, None]
        burgu(G, "dugum", Q, r * .70, MOR * .92, kapali=True)
    G.hedef["dugum"] = 2400
    # --- sarkan iki kalın uç: düğümden dizin arkasına, biraz ayrık; ucu çözük püskül
    for sx, L_ in ((-1, .36), (1, .42)):
        t = np.linspace(0, 1, 46); Q = D - UP * (L_ * o * t)[:, None] + X_ * (sx * (.016 + .030 * t) * o)[:, None] + Z_ * ((.010 + .030 * t * (1 - t)) * o)[:, None]
        burgu(G, "ipuc", Q, r * .86, MOR * .99)
        for q in range(7):                                                                    # çözük uç: ince lifler
            aq = q * 2 * np.pi / 7; t2 = np.linspace(0, 1, 8); B = Q[-1] + (X_ * np.cos(aq) + Z_ * np.sin(aq)) * r * .30
            P2 = B - UP * (.040 * o * t2)[:, None] + (X_ * np.cos(aq) + Z_ * np.sin(aq)) * (r * .35 * t2)[:, None]; G.tel(P2, r * .16, MOR * .88, "ipuc")
    G.kv, G.kW = e; G.hedef["ipuc"] = 2600


if __name__ == "__main__":
    g = sys.argv[1]; os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); G = Kn("set_kaguya", g); set_kaguya(G); G.yaz("set_kaguya", "ozgun"); print("BITTI set_kaguya", g)
