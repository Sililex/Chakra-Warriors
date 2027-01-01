"""ss_goksel_beyaz: Ten no Koromo — 2026-12-28. Kaynak: Isshiki (refs/anime/isshiki.jpg: çok yüksek açılan kızıl yaka, önü açık beyaz palto, göğüste siyah
yuvarlak tokalı bant, göğüs ortasında siyah tomoe) + oyundaki tanım ("çıplak göğüste siyah tomoe dizisi; dize inen önü açık beyaz palto (yüksek kırmızı yaka,
kırmızı biye ve manşet), bol siyah pantolon").
  - ÇIPLAK GÖĞÜS, ortada aşağı inen SİYAH TOMOE DİZİSİ; palto kenarlarını bağlayan SİYAH BANT + YUVARLAK TOKA
  - dize inen ÖNÜ AÇIK BEYAZ PALTO: çok yüksek açılan KIRMIZI YAKA, önde KIRMIZI BİYE, KIRMIZI MANŞET
  - SİYAH PANTOLON (bedene yakın)
python y_ss_goksel_beyaz.py <m|f>  → _tmp/kiyafet_bl/ozgun/ss_goksel_beyaz_<g>.bin, sonra bitir.sh ss_goksel_beyaz mf"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kanon_k import *
import dar, yaka_k
from y_ss_mor_etek import ten_bel
from y_ss_alti_yol import tomoe_sdf
from y_ss_esofman_yirtik import uzuv_halka

BEYAZ_ = R(.900, .900, .910); BEYAZK = R(.700, .700, .730); KIRMIZI = R(.560, .160, .220); KIRMIZIK = R(.360, .080, .120); SIYAH = R(.090, .085, .095)


def ss_goksel_beyaz(G):
    o, T, j = G.o, G.T, G.j
    dar.tak(G); ten_bel(G, G.kalca - .060 * o, G.boyun + .030 * o)
    W_t = [q for q in T.parca if q["ad"] == "ten"][-1]
    G.pantolon(SIYAH, G.ay + .020 * o, 0, False, False)
    G.dis(G.kalca - .25 * o, True); G._dn = None; G.yz(); sdf = tomoe_sdf()
    for k, y in enumerate(np.linspace(G.belY + .150 * o, G.belY - .010 * o, 5)):                  # göğüs ortasında tomoe dizisi
        p = G.cevre(np.radians([0.0]), [y])[0]
        if np.isfinite(p).all(): G.desen(p, .020, sdf, SIYAH, ad="tomoe", yuzey=(W_t["v"], W_t["f"]), pay=.0012, aci=0, ayna=False)
    et = G.diz + .020 * o
    G.ust("palto", BEYAZ_, BEYAZK, (G.kalca - et) / o, "acik", kol=1.84, kol_gen=.020, gen=.030, ac=(.120, .130), eri=KIRMIZI, eri_en=.0120, biye_en=.0060, yirt=.25, bel=False, ucgen=8000)
    yaka_k.yaka(G, KIRMIZI, KIRMIZIK, "otsutsuki")                               # çok yüksek kızıl yaka
    W_p = [q for q in T.parca if q["ad"] == "palto"][-1]
    for sd in ("Left", "Right"): uzuv_halka(G, W_p, sd, "kol", 1.78, .046, KIRMIZI, kal=.0070, yuk=.0020)
    G.dis(G.kalca - .25 * o, True); G._dn = None; G.yz()
    yb = G.boyun - .085 * o; A = np.linspace(-34, 34, 18); ok = np.isfinite(G.cevre(np.radians(A), np.full(18, yb))).all(1)
    G.cizgi(A[ok], np.full(ok.sum(), yb), SIYAH, .020, .0045, "bant")
    p = G.cevre(np.radians([0.0]), [yb])[0]
    if np.isfinite(p).all(): G.disk(p + R(0, 0, .006 * o), R(1, 0, 0), UP, R(0, 0, 1), .026 * o, .0080, SIYAH * 1.2, ad="toka", n=28)
    G.hedef.update({"palto": 7600, "tomoe": 600, "bant": 300})


if __name__ == "__main__":
    g = sys.argv[1]; os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); G = Kn("ss_goksel_beyaz", g); ss_goksel_beyaz(G); G.yaz("ss_goksel_beyaz", "ozgun"); print("BITTI ss_goksel_beyaz", g)
