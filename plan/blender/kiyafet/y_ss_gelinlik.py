"""ss_gelinlik: Kuro Hanayome (yalnız kadın) — 2026-12-28. Kaynak: oyundaki tanım ("boyundan bağlı kolsuz, belde fırfırlı, yere inen iki tonlu siyah gelinlik
(önde pli şeritler), uzun siyah eldiven"); Hinata yüzü refs/anime/hinata.jpg. Eldivenin el kısmı oyunun el kılıfından; burada dirsek üstüne çıkan kol kılıfı.
  - BOYUNDAN BAĞLI KOLSUZ KORSAJ (omuzlar açık, yüksek boyun bandı)
  - belde FIRFIR, YERE İNEN ETEK (koyu antrasit), önde PLİ ŞERİTLER (siyah), yanlarda kısa yırtmaç
  - dirsek üstüne çıkan UZUN SİYAH ELDİVEN kılıfı
python y_ss_gelinlik.py f  → _tmp/kiyafet_bl/ozgun/ss_gelinlik_f.bin, sonra bitir.sh ss_gelinlik f"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kanon_k import *
import dar
from y_kumo_kunoichi import kat_kes
from y_kumo_kenshi import sarili_bez
from y_ss_kimono_etek import corap

SIYAH = R(.085, .080, .090); ANTRASIT = R(.190, .180, .200); ANTRASITK = R(.120, .115, .130)


def ss_gelinlik(G):
    o, T, j = G.o, G.T, G.j
    dar.tak(G); G.ten_kol(.04, .96); corap(G, SIYAH * 1.25, G.ay - .005 * o, G.kalca - .040 * o, pay=.0030)      # etek altında siyah çorap (ten eteğin içinden taşıyordu)
    G.ic(SIYAH, yaka=.034, kol=0, alt=.010)                                                       # boyundan bağlı kolsuz korsaj
    G.kolluk(SIYAH, .92, 1.95, (), pay=.0040)                                                      # uzun eldiven kılıfı
    eh = G.ay - .020 * o
    kat_kes(G, lambda v: (G.belY + .010 * o) - v[:, 1], "etek", ANTRASIT, ANTRASITK, (G.kalca - eh) / o, "dik", kol=0, gen=.046, dik=.0, yirt=.18, bel=True, ucgen=8000)
    cz = j["Hips"][2]
    G.renkle(("etek", "etek_on"), lambda v: np.where(np.abs(np.degrees(np.arctan2(v[:, 0], v[:, 2] - cz))) < 34, np.sin(np.degrees(np.arctan2(v[:, 0], v[:, 2] - cz)) * np.pi / 10.0), -1.0), SIYAH)   # önde pli şeritler
    G.dis(G.kalca - .25 * o, True); G._dn = None; G.yz()
    sarili_bez(G, "firfir", np.radians(-195), np.radians(180), G.belY + .020 * o, G.belY - .085 * o, .030, SIYAH * 1.15, kat=.0045, dal=.0110, etek=.008, faz=np.radians(30), capraz=3.0)
    W_i = [q for q in T.parca if q["ad"] == "ic"][-1]; G.yuzey(W_i["v"], W_i["f"], W_i["W"]); G.halka("bel", G.belY + .026 * o, .016, .0050, ANTRASIT)
    G.hedef.update({"etek": 7200, "firfir": 3000})


if __name__ == "__main__":
    g = sys.argv[1]; os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); G = Kn("ss_gelinlik", g); ss_gelinlik(G); G.yaz("ss_gelinlik", "ozgun"); print("BITTI ss_gelinlik", g)
