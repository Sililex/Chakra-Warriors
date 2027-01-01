"""set_taka_kunoichi: Taka Kunoichi Shōzoku (yalnız kadın) — animeden (2026-12-28). Kaynak: Karin (refs/kiyafet/karin/Karin_full.png, Karin3.png).
  - LAVANTA CEKET: uzun kollu, dik yaka, boydan fermuar, uyluk üstüne iner (kemerin altında hafif açılır)
  - belde geniş gri-yeşil kemer, önde iki tokalı bant
  - koyu kısa şort (bedene oturur, dar.py)
  - UYLUĞA ÇIKAN UZUN KOYU ÇORAP-ÇİZME; arada çıplak uyluk
python y_taka_kunoichi.py f  → _tmp/kiyafet_bl/ozgun/set_taka_kunoichi_f.bin, sonra bitir.sh set_taka_kunoichi f"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kanon_k import *
import dar

LAV = R(.570, .540, .690); LAVK = R(.390, .365, .490); KEMER = R(.560, .610, .530); SORT = R(.150, .160, .160); CORAP = R(.270, .250, .200); IC = R(.130, .130, .140)


def corap(G, renk, y0, y1):
    """bedenin bacak derisinden uyluğa çıkan uzun çorap-çizme, 5 mm dışarıda, üst ağız kenarlı"""
    o, T = G.o, G.T; y_ = T.v[:, 1]
    s_ = np.where((T.kolW < .05) & (y_ < y1 + .02 * o), np.minimum(y_ - y0, y1 - y_), -1); v, f, W, n = K.kes(T.v, T.f, s_, T.W, T.n); n = nrm(n)
    v = K.duzle(v + n * (.0052 * o), f, 6); V2, F2, src, ast = K.kenarla(v, f, .0030, .010, adim=3)
    G.T.ekle("cizme", V2, F2, np.where((ast > .6)[:, None], renk * .72, G.boya(v, f, renk)[src]), W[src]); G.carp.append((v, f)); G.hedef["cizme"] = 2200


def set_taka_kunoichi(G):
    o, T, j = G.o, G.T, G.j
    G.ic(IC, kol=0, yaka=.020)
    dar.tak(G); pa_s = G.kalca - .095 * o; G.pantolon(SORT, pa_s, 0, False, True)
    y_c = G.kalca - .175 * o; corap(G, CORAP, G.ay - .006 * o, y_c); G.ten_bacak(y_c - .010 * o, pa_s + .010 * o)
    et = G.kalca - .055 * o
    G.ust("ceket", LAV, LAVK, (G.kalca - et) / o, "dik", kol=1.92, kol_gen=.010, gen=.016, dik=.056, bel=False, ucgen=6400)
    W_c = [q for q in T.parca if q["ad"] == "ceket"][-1]; G.yuzey(W_c["v"], W_c["f"], W_c["W"])
    yy = np.linspace(et + .01 * o, G.boyun + .052 * o, 60); G.cizgi(np.zeros(60), yy, LAVK * .85, .0040, .0022, "cizgi")       # boydan fermuar
    G.halka("kemer", G.belY - .010 * o, .044, .0110, KEMER)
    for sx in (-1, 1): G.cep(sx * 16, G.belY - .010 * o, .016 * o, .048 * o, KEMER * .88, kal=.0130, kapak=False)              # kemer önünde iki bant
    G.hedef.update({"cizgi": 500, "kemer": 700, "ceket": 5600})


if __name__ == "__main__":
    g = sys.argv[1]; os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); G = Kn("set_taka_kunoichi", g); set_taka_kunoichi(G); G.yaz("set_taka_kunoichi", "ozgun"); print("BITTI set_taka_kunoichi", g)
