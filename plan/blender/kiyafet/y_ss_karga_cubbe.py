"""ss_karga_cubbe: Karasu Koromo — 2026-12-28. Kaynak: oyundaki tanım ("haki astarlı kapüşonlu, ortası fermuarlı, altta yırtmaçlı bordo cübbe; beyaz bacak
sargısı, siyah bot") — Itachi'nin gezgin dönemi kapüşonlu yol cübbesi.
  - BALDIRA İNEN BORDO CÜBBE: önü ortadan FERMUARLI (dik yaka), altta yanlarda YIRTMAÇ, kenarlarda ve yakada HAKİ astar biyesi
  - sırtta HAKİ ASTARLI KAPÜŞON
  - SİYAH PANTOLON, incikte BEYAZ BACAK SARGISI
python y_ss_karga_cubbe.py <m|f>  → _tmp/kiyafet_bl/ozgun/ss_karga_cubbe_<g>.bin, sonra bitir.sh ss_karga_cubbe mf"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kanon_k import *
import dar
from y_ss_seytan import kapuson
from y_ss_kimono_etek import corap
from y_ss_esofman_yirtik import uzuv_halka

BORDO = R(.300, .075, .095); BORDOK = R(.180, .040, .055); HAKI = R(.560, .520, .380); SIYAH = R(.110, .105, .120); SARGI_ = R(.900, .895, .880); METAL_ = R(.600, .610, .640)


def ss_karga_cubbe(G):
    o, T, j = G.o, G.T, G.j
    dar.tak(G); G.ic(SIYAH, kol=1.80, yaka=.030)
    G.pantolon(SIYAH, G.ay + .020 * o, 0, False, False)
    corap(G, SARGI_, G.ay - .005 * o, G.ay + .55 * (G.diz - G.ay), pay=.0040)                       # beyaz bacak sargısı
    G.renkle(("cizme",), lambda v: np.where(np.abs(np.sin((v[:, 1] - .30 * v[:, 2] - G.ay) / o * np.pi / .030)) < .14, 1.0, -1.0), SARGI_ * .80)   # sargı katları
    et = G.ay + .55 * (G.diz - G.ay)
    G.ust("cubbe", BORDO, BORDOK, (G.kalca - et) / o, "dik", kol=1.84, kol_gen=.016, gen=.030, dik=.006, kat=.012, eri=HAKI, eri_en=.0070, biye_en=.0050, yirt=.30, bel=False, ucgen=8600)
    W_k = [q for q in T.parca if q["ad"] == "cubbe"][-1]
    for sd in ("Left", "Right"): uzuv_halka(G, W_k, sd, "kol", 1.82, .018, HAKI, kal=.0050, yuk=.0016)
    G.yuzey(W_k["v"], W_k["f"], W_k["W"]); G.yz()
    G.cizgi(np.zeros(40), np.linspace(G.boyun - .010 * o, et + .015 * o, 40), METAL_ * .75, .0060, .0030, "fermuar")
    p = G.cevre(np.radians([0.0]), [G.boyun - .040 * o])[0]
    if np.isfinite(p).all():
        e = G.kv, G.kW; G.kv, G.kW = W_k["v"], W_k["W"]; G.giy("cekece", *Y.kutu(p + R(.010 * o, -.012 * o, .007 * o), R(1, 0, 0), UP, R(0, 0, 1), .010 * o, .006 * o, .005 * o, .003 * o), METAL_); G.kv, G.kW = e
    kapuson(G, W_k, BORDO * .95)
    G.renkle(("kapuson",), lambda v: (v[:, 1] - (G.boyun - .020 * o)) + .0 * v[:, 0], HAKI)          # kapüşon ağzında görünen haki astar
    G.hedef.update({"cubbe": 8000})


if __name__ == "__main__":
    g = sys.argv[1]; os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); G = Kn("ss_karga_cubbe", g); ss_karga_cubbe(G); G.yaz("ss_karga_cubbe", "ozgun"); print("BITTI ss_karga_cubbe", g)
