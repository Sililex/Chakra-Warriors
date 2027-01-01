"""ss_mor_etek: Murasaki Kunoichi (yalnız kadın) — 2026-12-28. Kaynak: Ino (refs/anime/ino.jpg) + oyundaki tanım ("düğmeli kolsuz mor kısa üst,
önü yırtmaçlı mor etek (gri iç etek), file dirsek ve dizlik, gri açık burunlu bilek botu").
  - KOLSUZ MOR KISA ÜST: önde düğme sırası, kısa dik yaka; karın açık
  - GRİ İÇ ETEK (kısa) + üstünde ÖNÜ YIRTMAÇLI MOR ETEK (dize yakın, önü açık)
  - FİLE DİRSEKLİK ve DİZLİK
python y_ss_mor_etek.py f  → _tmp/kiyafet_bl/ozgun/ss_mor_etek_f.bin, sonra bitir.sh ss_mor_etek f"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kanon_k import *
import dar
import types
from y_shugonin import parca_kes
from y_kumo_kenshi import sarili_bez
from y_ss_kimono_etek import corap

MOR = R(.520, .300, .640); MORK = R(.350, .180, .450); GRI = R(.560, .560, .600); FILE_ = R(.700, .560, .480); FILEC = R(.130, .120, .135); DUGME = R(.300, .170, .380)


def ten_bel(G, y0, y1):
    """gövde teni y0..y1 (kısa üstün altında açık karın; ten_gogus yalnız ön şeridi veriyordu)"""
    T = G.T; m = np.minimum(T.v[:, 1] - y0, y1 - T.v[:, 1]); v, f, W, n = K.kes(T.v, T.f, np.where(T.kolW < .3, m, -1), T.W, T.n); T.ekle("ten", v + nrm(n) * .0006, f, TEN, W, nrm(n))


def ag_bant(G, W_p, yan, a_, b_, u0, u1, n=10):
    Yz = K.Yuzey(W_p["v"] + nrm(K.normaller(W_p["v"], W_p["f"])) * .0010 * G.o, W_p["f"]); e = G.kv, G.kW; G.kv, G.kW = W_p["v"], W_p["W"]
    G._ag(a_, b_, u0, u1, Yz, FILEC, n, .8, .0010); G.kv, G.kW = e


def ss_mor_etek(G):
    o, T, j = G.o, G.T, G.j
    dar.tak(G); G.ten_kol(.04, 1.99); ten_bel(G, G.kalca - .080 * o, G.belY + .110 * o)
    G.ten_bacak(G.ay + .010 * o, G.kalca - .060 * o)
    n0 = len(T.parca); G.ic(MOR, yaka=.026, kol=0, alt=.010)
    yb = G.belY + .085 * o; parca_kes(types.SimpleNamespace(parca=T.parca[n0:]), 0, lambda v: v[:, 1] - yb)        # kısa üst
    for k in range(4): G.dugme(0, G.boyun - .060 * o - k * .045 * o, .0055 * o, DUGME, kal=.0040)
    G.pantolon(GRI, G.kalca - .085 * o, 0, False, False)                                           # gri iç etek / şort
    G.dis(G.kalca - .25 * o, True); G._dn = None; G.yz()
    sarili_bez(G, "ietek", np.radians(-180), np.radians(180), G.belY - .040 * o, G.kalca - .110 * o, .010, GRI, kat=.0045, dal=.0060, etek=.004, capraz=0.0)
    sarili_bez(G, "etek", np.radians(28), np.radians(332), G.belY - .030 * o, G.diz + .070 * o, .020, MOR, kat=.0050, dal=.0070, etek=.006, faz=np.radians(180), capraz=0.0)   # önü açık mor etek
    G.halka("bel", G.belY - .034 * o, .018, .0060, MORK)
    for sd in ("Left", "Right"):                                                                   # file dirseklik
        G.kolluk(FILE_, .80, 1.22, (), yanlar=(sd,), pay=.0030); W_k = [q for q in T.parca if q["ad"] == "kolluk"][-1]
        ag_bant(G, W_k, sd, j[sd + "UpperArm"], j[sd + "LowerArm"], .75, 1.0); ag_bant(G, W_k, sd, j[sd + "LowerArm"], j[sd + "Hand"], 0.0, .25)
    corap(G, FILE_, G.diz - .050 * o, G.diz + .060 * o, pay=.0030); W_c = [q for q in T.parca if q["ad"] == "cizme"][-1]   # file dizlik
    for sd in ("Left", "Right"): ag_bant(G, W_c, sd, j[sd + "UpperLeg"], j[sd + "LowerLeg"], .82, 1.0); ag_bant(G, W_c, sd, j[sd + "LowerLeg"], j[sd + "Foot"], 0.0, .14)
    G.hedef.update({"etek": 3600, "ietek": 2400})


if __name__ == "__main__":
    g = sys.argv[1]; os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); G = Kn("ss_mor_etek", g); ss_mor_etek(G); G.yaz("ss_mor_etek", "ozgun"); print("BITTI ss_mor_etek", g)
