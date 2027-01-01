"""ss_ates_pelerin: Hi no Gaitō — 2026-12-28. Kaynak: Hiruzen savaş kıyafeti (refs/anime/hiruzen.jpg yüz) + oyundaki tanım
("file kollu siyah gi üstü ve tulum, gri omuzluk, sağ kolda zırhlı kolluk, file incik, siyah sandalet").
  - FİLE UZUN KOLLU İÇLİK (kollarda ağ), üstünde KISA KOLLU SİYAH Gİ (çapraz yaka), koyu gri kuşak
  - SİYAH PANTOLON baldırda biter, altında FİLE İNCİK
  - SOL OMUZDA GRİ OMUZLUK, SAĞ KOLDA ZIRHLI KOLLUK (kayışlı)
python y_ss_ates_pelerin.py <m|f>  → _tmp/kiyafet_bl/ozgun/ss_ates_pelerin_<g>.bin, sonra bitir.sh ss_ates_pelerin mf"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kanon_k import *
import dar
from y_ss_kimono_etek import corap

SIYAH = R(.110, .105, .120); SIYAHK = R(.060, .058, .066); GRI = R(.520, .530, .560); GRIK = R(.330, .340, .370); FILE_ = R(.400, .370, .360); FILEC = R(.090, .085, .095)


def ss_ates_pelerin(G):
    o, T, j = G.o, G.T, G.j
    dar.tak(G); G.ic(FILE_, kol=1.86, yaka=.020)
    W_i = [q for q in T.parca if q["ad"] == "ic"][-1]; Yz = K.Yuzey(W_i["v"] + nrm(K.normaller(W_i["v"], W_i["f"])) * .0012 * o, W_i["f"]); e = G.kv, G.kW; G.kv, G.kW = W_i["v"], W_i["W"]
    for sd in ("Left", "Right"): G._ag(j[sd + "UpperArm"], j[sd + "LowerArm"], .30, 1.0, Yz, FILEC, 14, 1.1, .0010); G._ag(j[sd + "LowerArm"], j[sd + "Hand"], 0.0, .95, Yz, FILEC, 12, 1.0, .0010)
    h0, h1 = j["Hips"], j["Neck"]; u = lambda y: (y - h0[1]) / (h1[1] - h0[1]); G._ag(h0, h1, u(G.boyun - .110 * o), u(G.boyun + .010 * o), Yz, FILEC, 40, .30, .0011)
    G.kv, G.kW = e
    hem = G.ay + .45 * (G.diz - G.ay); G.pantolon(SIYAH, hem, 0, False, False)
    corap(G, FILE_, G.ay - .005 * o, hem + .030 * o, pay=.0030)                                    # file incik
    W_c = [q for q in T.parca if q["ad"] == "cizme"][-1]; Yc = K.Yuzey(W_c["v"] + nrm(K.normaller(W_c["v"], W_c["f"])) * .0010 * o, W_c["f"]); e = G.kv, G.kW; G.kv, G.kW = W_c["v"], W_c["W"]
    for sd in ("Left", "Right"):
        a, b = j[sd + "LowerLeg"], j[sd + "Foot"]; uu = lambda y: (a[1] - y) / (a[1] - b[1]); G._ag(a, b, uu(hem + .020 * o), uu(G.ay + .005 * o), Yc, FILEC, 9, .9, .0011)
    G.kv, G.kW = e
    G.ust("gi", SIYAH, SIYAHK, (G.kalca - (G.kalca - .060 * o)) / o, "capraz", kol=.42, kol_gen=.014, gen=.014, kat=.010, vy=G.boyun - .140 * o, eri=SIYAH * 1.30, eri_en=.016, biye_en=.0050, bel=True, ucgen=6400)
    W_g = [q for q in T.parca if q["ad"] == "gi"][-1]; G.yuzey(W_g["v"], W_g["f"], W_g["W"]); G.kusak(GRIK, aci=0, kat=2, uc=False)
    G.omuzluk(GRI, yan=("Left",), sekil="koseli", kat=2, boy=.110, genis=.110, kenar=GRIK, cik=.016)
    G.kolluk(GRI, 1.12, 1.92, (.25, .65), yanlar=("Right",), pay=.0090)
    G.hedef.update({"gi": 6000})


if __name__ == "__main__":
    g = sys.argv[1]; os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); G = Kn("ss_ates_pelerin", g); ss_ates_pelerin(G); G.yaz("ss_ates_pelerin", "ozgun"); print("BITTI ss_ates_pelerin", g)
