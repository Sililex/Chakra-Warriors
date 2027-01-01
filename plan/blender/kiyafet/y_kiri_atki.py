"""set_kiri_atki: Kiri Atki Shōzoku — 2026-12-28. Kaynak: oyundaki tanım ("sade açık üst ve boyna sarılı kalın atkı, Kiri'nin genç ustaları") + eski oyun tasarımı
(zeytin katlı pelerin-atkı omuzdan göğse, gri kolsuz üst, yeşil ip kuşak, kahve baldırlık); Kiri renkleri refs/kiyafet/i_kiri.
  - AÇIK GRİ SADE KOLSUZ ÜST, çıplak kollar
  - boyunda KALIN ZEYTİN ATKI: iki kat sarım + omuzdan göğse dökülen kısa katlı örtü, önde iki sarkan uç
  - belde yeşil burgulu ip kuşak
  - koyu gri pantolon bedene oturur (dar.py), incikte kahve deri baldırlık
python y_kiri_atki.py <m|f>  → _tmp/kiyafet_bl/ozgun/set_kiri_atki_<g>.bin, sonra bitir.sh set_kiri_atki mf"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kanon_k import *
import dar
from y_kumo_kunoichi import konc
from y_kaguya import burgu

UST = R(.700, .720, .740); USTK = R(.500, .515, .540); ZEY = R(.400, .420, .260); YESIL = R(.230, .360, .230); PANT = R(.250, .255, .270); KAHVE = R(.400, .290, .200)


def set_kiri_atki(G):
    o, T, j = G.o, G.T, G.j
    pa = .40; dar.tak(G); G.alt(UST, PANT, kol=0, sargi=KAHVE, pa=pa, bol=0, yaka=.010); G.ayak = None
    konc(G, KAHVE, G.ay - .005 * o, G.ay + (pa + .03) * (G.diz - G.ay), centik=.020)
    G.ten_kol(.06, 1.99)
    G.ust("ust", UST, USTK, (G.kalca - (G.belY - .070 * o)) / o, "dik", kol=0, gen=.012, dik=-.010, bel=False, ucgen=5200)
    # --- yeşil ip kuşak
    G.yz(); r = .0110 * o; a = np.linspace(0, 2 * np.pi, 200, endpoint=False); P = Y.yumusat(G.cevre(a, np.full(200, G.belY - .030 * o)), 3, True)
    N = nrm(P * [1, 0, 1] - [0, 0, j["Neck"][2] * .5]); burgu(G, "halat", P + N * r * .9, r, YESIL, kapali=True, adim=2.0, W_=G.bel_kop); G.hedef["halat"] = 1600
    # --- kalın zeytin atkı: omuzdan göğse katlı örtü + iki kat sarım, önde sarkan uçlar
    G.omuz_ortu(ZEY * .96, on=.120, ark=.110, kol=.40, dalga=.014, kenar=ZEY * .78, rulo=False)
    G.atki(ZEY, kalin=.030, uc=(), dy=-.004); G.atki(ZEY * 1.04, kalin=.028, uc=((-1, .26, 18), (1, .20, 8)), dy=.022)


if __name__ == "__main__":
    g = sys.argv[1]; os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); G = Kn("set_kiri_atki", g); set_kiri_atki(G); G.yaz("set_kiri_atki", "ozgun"); print("BITTI set_kiri_atki", g)
