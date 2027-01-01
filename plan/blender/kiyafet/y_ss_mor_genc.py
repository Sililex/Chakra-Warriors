"""ss_mor_genc: Murasaki Kodomo — 2026-12-28. Kaynak: genç Ino (refs/anime/ino.jpg) + oyundaki tanım ("boğazlı kolsuz kısa mor üst, karında beyaz sargı,
yaprak plakalı mavi kemer, önü bindirmeli kısa mor sargı etek, mor biyeli beyaz kolluk, lacivert sandalet").
  - BOĞAZLI KOLSUZ KISA MOR ÜST; altında karını saran BEYAZ SARGI
  - MAVİ KUMAŞ KEMER, önde METAL PLAKA (alın bandı gibi)
  - ÖNÜ BİNDİRMELİ KISA MOR SARGI ETEK
  - önkolda MOR BİYELİ BEYAZ KOLLUK
python y_ss_mor_genc.py <m|f>  → _tmp/kiyafet_bl/ozgun/ss_mor_genc_<g>.bin, sonra bitir.sh ss_mor_genc mf"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kanon_k import *
import dar
import types
from y_shugonin import parca_kes
from y_kumo_kenshi import sarili_bez
from y_ss_mor_etek import ten_bel
from y_ss_esofman_yirtik import uzuv_halka

MOR = R(.520, .300, .640); MORK = R(.350, .180, .450); SARGI_ = R(.910, .900, .880); MAVI = R(.200, .280, .520); METAL_ = R(.660, .670, .700); BEYAZ_ = R(.920, .925, .940)


def ss_mor_genc(G):
    o, T, j = G.o, G.T, G.j
    dar.tak(G); G.ten_kol(.04, 1.99); ten_bel(G, G.kalca - .080 * o, G.belY + .120 * o); G.ten_bacak(G.ay + .010 * o, G.kalca - .060 * o)
    n0 = len(T.parca); G.ic(SARGI_, kol=0, yaka=.0, alt=.010)                                      # karın sargısı
    parca_kes(types.SimpleNamespace(parca=T.parca[n0:]), 0, lambda v: np.minimum(v[:, 1] - (G.belY - .050 * o), (G.belY + .095 * o) - v[:, 1]))
    G.renkle(("ic",), lambda v: np.where(v[:, 1] < G.belY + .090 * o, np.sin((v[:, 1] + .18 * v[:, 0]) / o * 2 * np.pi / .036), -1.0), SARGI_ * .92)   # sargı katları
    n0 = len(T.parca); G.ic(MOR, yaka=.048, kol=0, alt=.010)                                       # boğazlı kısa üst
    yb = G.belY + .085 * o; parca_kes(types.SimpleNamespace(parca=T.parca[n0:]), 0, lambda v: v[:, 1] - yb)
    G.pantolon(MOR * .80, G.kalca - .085 * o, 0, False, False)                                     # etek altı şort
    G.dis(G.kalca - .25 * o, True); G._dn = None; G.yz()
    sarili_bez(G, "etek", np.radians(-200), np.radians(200), G.belY - .030 * o, G.kalca - .125 * o, .014, MOR, kat=.0050, dal=.0065, etek=.010, faz=np.radians(90), capraz=6.0)   # önü bindirmeli
    P, N = G.halka("kemer", G.belY - .030 * o, .030, .0060, MAVI)
    p, X_, Z_ = G._yer(P, N, 0); e = G.kv, G.kW; m = T.kolW < .3; G.kv, G.kW = T.v[m], T.W[m]
    G.giy("plaka", *Y.kutu(p + Z_ * .004 * o, X_, UP, Z_, .042 * o, .016 * o, .003 * o, .003 * o), METAL_); G.kv, G.kW = e
    for sd in ("Left", "Right"):
        G.kolluk(BEYAZ_, 1.22, 1.86, (), yanlar=(sd,), pay=.0060); W_k = [q for q in T.parca if q["ad"] == "kolluk"][-1]
        for t in (1.24, 1.84): uzuv_halka(G, W_k, sd, "kol", t, .014, MOR, kal=.0040, yuk=.0012)
    G.hedef.update({"etek": 3200, "plaka": 60})


if __name__ == "__main__":
    g = sys.argv[1]; os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); G = Kn("ss_mor_genc", g); ss_mor_genc(G); G.yaz("ss_mor_genc", "ozgun"); print("BITTI ss_mor_genc", g)
