"""set_sansho: Sanshō Yoroi — animeden (2026-12-28). Kaynak: Hanzō (refs/kiyafet/hanzo/Hanzo_full_appearance.png, Hanzo_Mobile.png, Mifune_vs._Hanzo_past.png).
  - gri-mor KAPİTONE ZIRH YELEK: yüksek dik yaka, önde fermuar, göğsün iki yanında SARMAL İŞLEME, altta KALIN dolgulu bel bandı
  - koyu uzun kollu içlik (boyun koyu); ön kolda gri sargı
  - sırtta kalçaya inen kısa koyu pelerin (sallanır)
  - yanda bez kese; gri-zeytin pantolon bedene oturur (dar.py), incikte gri sargı
python y_sansho.py <m|f>  → _tmp/kiyafet_bl/ozgun/set_sansho_<g>.bin, sonra bitir.sh set_sansho mf"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kanon_k import *
import dar
from scipy.spatial import cKDTree

ZIRH = R(.520, .500, .545); ZIRHK = R(.350, .330, .370); IC = R(.230, .230, .250); PANT = R(.370, .380, .335); SARGI_ = R(.640, .640, .620)
PEL = R(.270, .280, .310); KESE = R(.520, .470, .370)


def sarmal_sdf(tur=1.85, kal=.11):
    th = np.linspace(.2, tur * 2 * np.pi, 900); r = .08 + .90 * (th - th[0]) / (th[-1] - th[0]); kd = cKDTree(np.c_[np.cos(th) * r, np.sin(th) * r])
    return lambda u, w: kd.query(np.c_[np.ravel(u), np.ravel(w)])[0].reshape(np.shape(u)) - kal


def set_sansho(G):
    o, T, j = G.o, G.T, G.j
    dar.tak(G); G.alt(IC, PANT, kol=1.88, sargi=SARGI_, pa=.38, bol=0, yaka=.070)
    G.kol_sargi(SARGI_, t0=1.12, t1=1.93, tur=8, pay=.0080)
    ety = G.kalca - .010 * o
    G.ust("yelek", ZIRH, ZIRHK, (G.kalca - ety) / o, "dik", kol=0, gen=.014, dik=.074, bel=False, ucgen=6000)
    G.kapitone("yelek", ety + .050 * o, G.boyun - .12 * o)
    yy = np.linspace(ety + .01 * o, G.boyun + .06 * o, 44); G.cizgi(np.zeros(44), yy, ZIRHK * .8, .0060, .0024, "cizgi")
    nz = j["Neck"][2]; W_y = [q for q in T.parca if q["ad"] == "yelek"][-1]; G.yuzey(W_y["v"], W_y["f"], W_y["W"])
    for sx in (-1, 1):
        q = G.cevre(np.array([np.radians(sx * 24)]), np.array([G.boyun - .135 * o]))[0]
        G.desen(q + R(0, 0, .02), .036, sarmal_sdf(), ZIRHK * .78, ad="desen", yuzey=(W_y["v"], W_y["f"]), pay=.0068, ayna=(sx < 0))
    G.halka("kusak", G.belY - .045 * o, .062, .0140, ZIRH * .88)
    G.kese(KESE, aci=-80)
    G.sirt_pelerin(PEL, G.kalca - .010 * o, aci=1.22, kenar=PEL * .7, bant=.010, dal=.010, ac=.36)
    G.hedef.update({"cizgi": 500, "desen": 900})


if __name__ == "__main__":
    g = sys.argv[1]; os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); G = Kn("set_sansho", g); set_sansho(G); G.yaz("set_sansho", "ozgun"); print("BITTI set_sansho", g)
