"""ss_gunebakan: Himawari Fūdo (yalnız kadın) — 2026-12-28. Kaynak: Himawari (refs/anime/himawari.jpg: soluk sarı kapüşonlu, açık mavi iç)
+ oyundaki tanım ("uyluğa inen bol sarı kapüşonlu (kanguru cebi, büzgü ipleri), mavi dişli ve pembe fırfırlı katlı kısa etek, diz üstü siyah çorap, koyu pembe bot").
  - UYLUĞA İNEN BOL SARI KAPÜŞONLU: kanguru cebi, boyunda iki büzgü ipi, sırtta kapüşon, ribanalı kol ağzı
  - KATLI KISA ETEK: üstte MAVİ DİŞLİ kat, altında PEMBE FIRFIR
  - DİZ ÜSTÜ SİYAH ÇORAP, altta siyah tayt
python y_ss_gunebakan.py f  → _tmp/kiyafet_bl/ozgun/ss_gunebakan_f.bin, sonra bitir.sh ss_gunebakan f"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kanon_k import *
import dar
import types
from y_ss_kimono_etek import corap
from y_kumo_kenshi import sarili_bez
from y_shugonin import parca_kes
from y_ss_esofman_yirtik import disli, uzuv_halka
from y_ss_seytan import kapuson

SARI = R(.960, .860, .520); SARIK = R(.780, .660, .340); MAVI = R(.330, .520, .820); PEMBE = R(.940, .560, .700); SIYAH = R(.100, .095, .105); IP = R(.940, .930, .900)


def ss_gunebakan(G):
    o, T, j = G.o, G.T, G.j
    dar.tak(G); G.pantolon(SIYAH, G.kalca - .060 * o, 0, False, False)
    corap(G, SIYAH, G.ay - .005 * o, G.diz + .085 * o); G.ten_bacak(G.diz + .070 * o, G.kalca - .045 * o)
    G.dis(G.kalca - .25 * o, True); G._dn = None; G.yz()
    sarili_bez(G, "firfir", np.radians(-195), np.radians(180), G.belY - .010 * o, G.kalca - .165 * o, .012, PEMBE, kat=.0045, dal=.0090, etek=.006, faz=np.radians(40), capraz=3.0)
    n0 = len(T.parca)
    sarili_bez(G, "etek", np.radians(-195), np.radians(180), G.belY + .000 * o, G.kalca - .134 * o, .024, MAVI, kat=.0050, dal=.0060, etek=.004, faz=np.radians(80), capraz=3.0)
    dl = disli(G, G.kalca - .140 * o, .030, 12, .25)                                               # mavi katın ucu dişli; kapüşonlunun örttüğü üst kısmı yok (içinden taşıyordu)
    parca_kes(types.SimpleNamespace(parca=T.parca[n0:]), 0, lambda v: np.minimum(dl(v), (G.kalca - .052 * o) - v[:, 1]))
    et = G.kalca - .040 * o
    G.ust("hoodie", SARI, SARIK, (G.kalca - et) / o, "dik", kol=1.84, kol_gen=.016, gen=.022, dik=.000, kat=.010, bel=False, ucgen=7000)
    W_k = [q for q in T.parca if q["ad"] == "hoodie"][-1]
    for sd in ("Left", "Right"): uzuv_halka(G, W_k, sd, "kol", 1.82, .032, SARI * .90, kal=.0060, yuk=.0016)       # ribanalı kol ağzı
    G.yuzey(W_k["v"], W_k["f"], W_k["W"]); G.yz()
    G.cep(0, G.belY - .030 * o, .150, .072, SARI * .95, .009, False)                                # kanguru cebi
    e = G.kv, G.kW; G.kv, G.kW = W_k["v"], W_k["W"]
    for sx in (-1, 1):                                                                             # büzgü ipleri
        p = G.cevre(np.radians([sx * 13.0]), [G.boyun - .018 * o])[0]
        if np.isfinite(p).all():
            P = np.array([p + R(0, -t * .095 * o, .007 * o + t * .004 * o) for t in np.linspace(0, 1, 8)]); G.tel(P, .0022 * o, IP, ad="ip")
            G.disk(P[-1] + R(0, -.004 * o, 0), R(1, 0, 0), R(0, 1, 0), R(0, 0, 1), .0048 * o, .0060, IP * .9, ad="ipuc") if hasattr(G, "disk") else None
    G.kv, G.kW = e
    kapuson(G, W_k, SARI * .96)
    G.hedef.update({"hoodie": 6800, "etek": 2600, "firfir": 2400, "ip": 300})


if __name__ == "__main__":
    g = sys.argv[1]; os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); G = Kn("ss_gunebakan", g); ss_gunebakan(G); G.yaz("ss_gunebakan", "ozgun"); print("BITTI ss_gunebakan", g)
