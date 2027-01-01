"""ss_murekkep: Sumi Shōzoku (yalnız erkek) — 2026-12-28. Kaynak: Inojin (refs/anime/inojin.jpg) + oyundaki tanım ("gövdesi gri, kolları file uzun kollu
iç üstüne kırmızı kayışlı kısa kollu siyah kısa ceket, siyah pantolon, siyah bot, sağ bacakta kılıf").
  - UZUN KOLLU İÇLİK: gövde gri, kollar FİLE
  - belde biten KISA KOLLU SİYAH CEKET: önü açık, kenarlarında KIRMIZI BİYE, açıklığı göğüste iki KIRMIZI KAYIŞ bağlar
  - SİYAH PANTOLON, sağ uylukta KILIF
python y_ss_murekkep.py m  → _tmp/kiyafet_bl/ozgun/ss_murekkep_m.bin, sonra bitir.sh ss_murekkep m"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kanon_k import *
import dar

GRI = R(.500, .510, .540); FILE_ = R(.560, .470, .420); FILEC = R(.100, .095, .105); SIYAH = R(.110, .105, .120); SIYAHK = R(.060, .058, .066); KIRMIZI = R(.640, .140, .140)
SARGI_ = R(.880, .875, .860); KOMUR_ = R(.150, .150, .160)


def ss_murekkep(G):
    o, T, j = G.o, G.T, G.j
    dar.tak(G); G.ic(GRI, kol=1.86, yaka=.030)
    G.renkle(("ic",), lambda v: np.where(np.max([G.kolda(v, sd) & (v[:, 0] * y_ > .14 * o) for sd, y_ in Y.YON.items()], 0), 1.0, -1.0), FILE_)   # file kollar
    W_i = [q for q in T.parca if q["ad"] == "ic"][-1]; Yz = K.Yuzey(W_i["v"] + nrm(K.normaller(W_i["v"], W_i["f"])) * .0012 * o, W_i["f"]); e = G.kv, G.kW; G.kv, G.kW = W_i["v"], W_i["W"]
    for sd in ("Left", "Right"): G._ag(j[sd + "UpperArm"], j[sd + "LowerArm"], .30, 1.0, Yz, FILEC, 14, 1.1, .0010); G._ag(j[sd + "LowerArm"], j[sd + "Hand"], 0.0, .95, Yz, FILEC, 12, 1.0, .0010)
    G.kv, G.kW = e
    G.pantolon(SIYAH, G.ay + .020 * o, 0, False, False); G.kilif(SARGI_, KOMUR_)
    et = G.belY - .012 * o
    G.ust("ceket", SIYAH, SIYAHK, (G.kalca - et) / o, "acik", kol=.46, kol_gen=.012, gen=.014, ac=(.050, .070), eri=KIRMIZI, eri_en=.0070, biye_en=.0055, bel=False, ucgen=6000)
    G.dis(G.kalca - .25 * o, True); G._dn = None; G.yz()
    for y in (G.belY + .150 * o, G.belY + .080 * o):                                               # açıklığı bağlayan kırmızı kayışlar
        A = np.linspace(-26, 26, 14); ok = np.isfinite(G.cevre(np.radians(A), np.full(14, y))).all(1); G.cizgi(A[ok], np.full(ok.sum(), y), KIRMIZI, .014, .0040, "kayis")
    G.hedef.update({"ceket": 5600, "kayis": 300})


if __name__ == "__main__":
    g = sys.argv[1]; os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); G = Kn("ss_murekkep", g); ss_murekkep(G); G.yaz("ss_murekkep", "ozgun"); print("BITTI ss_murekkep", g)
