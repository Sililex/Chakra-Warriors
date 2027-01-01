"""set_kiri_kunoichi: Kiri Kunoichi Shōzoku (yalnız kadın) — animeden (2026-12-28). Kaynak: Ringo Ameyuri (refs/kiyafet/ameyuri/Ameyuri_ringo.png, Ameyuri.png).
  - DİKEY ÇİZGİLİ ZEYTİN TUNİK: uzun geniş kol, kalçanın altına iner
  - boyunda kat kat sarılı KREM YAKA atkısı
  - siyah pantolon (kaynakta bol: bedenden biraz pay, şalvar değil), incikte gri konç; bilekte gri kolluk
python y_kiri_kunoichi.py f  → _tmp/kiyafet_bl/ozgun/set_kiri_kunoichi_f.bin, sonra bitir.sh set_kiri_kunoichi f"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kanon_k import *
import dar
from scipy.spatial import cKDTree
from y_kumo_kunoichi import konc

ZEY = R(.450, .420, .250); ZEYK = R(.300, .275, .150); CIZ = R(.290, .265, .150); KREM = R(.900, .880, .780); PANT = R(.180, .185, .195); GRI = R(.560, .570, .590); IC = R(.180, .180, .190)


def set_kiri_kunoichi(G):
    o, T, j = G.o, G.T, G.j
    pa = .46; dar.tak(G); G.alt(IC, PANT, kol=0, sargi=GRI, pa=pa, bol=.008, yaka=.020); G.ayak = None
    konc(G, GRI, G.ay - .005 * o, G.ay + (pa - .02) * (G.diz - G.ay), centik=.030)
    et = G.kalca - .095 * o
    G.ust("tunik", ZEY, ZEYK, (G.kalca - et) / o, "dik", kol=1.90, kol_gen=.026, gen=.020, dik=-.014, bel=False, ucgen=6400)
    W_t = [q for q in T.parca if q["ad"] == "tunik"][-1]; G.yuzey(W_t["v"], W_t["f"], W_t["W"]); G.yz(); kd = cKDTree(W_t["v"])
    for a in np.arange(-180, 180, 8.0):                                                       # dikey çizgiler (tunik yüzeyinde)
        yy = np.linspace(et + .008 * o, G.boyun - .010 * o, 60); P = G.cevre(np.full(60, np.radians(a)), yy); ok = np.isfinite(P).all(1) & (kd.query(np.nan_to_num(P))[0] < .012 * o)
        for r in np.split(np.arange(60), np.flatnonzero(np.diff(ok.astype(int)) != 0) + 1):
            if ok[r[0]] and len(r) > 4: G.cizgi(np.full(len(r), a), yy[r], CIZ, .0016, .0012, "cizgi")
    G.kolluk(GRI, 1.80, 1.97, (), pay=.0095)
    G.atki(KREM * .96, kalin=.028, uc=(), dy=-.006); G.atki(KREM, kalin=.030, uc=(), dy=.018)
    G.hedef.update({"cizgi": 3600, "tunik": 6000})


if __name__ == "__main__":
    g = sys.argv[1]; os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); G = Kn("set_kiri_kunoichi", g); set_kiri_kunoichi(G); G.yaz("set_kiri_kunoichi", "ozgun"); print("BITTI set_kiri_kunoichi", g)
