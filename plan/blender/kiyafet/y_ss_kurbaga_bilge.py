"""ss_kurbaga_bilge: Gama Sennin — 2026-12-28. Kaynak: Jiraiya (refs/anime/jiraiya.jpg: boyunda file, çapraz yakalı kısa kimono, haki kuşak sarkan uçlu,
koyu baldır sargısı, sandalet) + oyundaki tanım ("soluk yeşil kimono ve bol pantolon, dize inen önü açık kırmızı yelek (göğüste iki sarı yuvarlak), kırmızı geta").
  - boyunda görünen FİLE İÇLİK
  - SOLUK YEŞİL ÇAPRAZ YAKALI KİMONO (uyluk ortasına), koyu yeşil yaka; HAKİ KUŞAK önde sarkan uçlarla
  - dize inen ÖNÜ AÇIK KOLSUZ KIRMIZI YELEK, göğüste İKİ SARI YUVARLAK
  - koyu zeytin pantolon (hafif bol), baldırda KOYU SARGI; sırtta BÜYÜK PARŞÖMEN
python y_ss_kurbaga_bilge.py <m|f>  → _tmp/kiyafet_bl/ozgun/ss_kurbaga_bilge_<g>.bin, sonra bitir.sh ss_kurbaga_bilge mf"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kanon_k import *
import dar
from y_ss_kimono_etek import corap
from y_ss_orman_zirh import sirt_parsomen

YESIL = R(.560, .640, .520); YESILK = R(.300, .400, .280); KOYUY = R(.200, .300, .200); ZEYTIN = R(.250, .260, .200); HAKI = R(.560, .540, .360)
KIRMIZI = R(.620, .170, .150); KIRMIZIK = R(.400, .090, .080); SARI = R(.880, .760, .260); FILE_ = R(.300, .300, .310); FILEC = R(.070, .070, .080); SARGIK = R(.180, .180, .170)


def ss_kurbaga_bilge(G):
    o, T, j = G.o, G.T, G.j
    dar.tak(G); G.ic(FILE_, kol=1.86, yaka=.040)
    W_i = [q for q in T.parca if q["ad"] == "ic"][-1]; Yz = K.Yuzey(W_i["v"] + nrm(K.normaller(W_i["v"], W_i["f"])) * .0012 * o, W_i["f"]); e = G.kv, G.kW; G.kv, G.kW = W_i["v"], W_i["W"]
    h0, h1 = j["Hips"], j["Neck"]; u = lambda y: (y - h0[1]) / (h1[1] - h0[1]); G._ag(h0, h1, u(G.boyun - .160 * o), u(G.boyun + .045 * o), Yz, FILEC, 40, .30, .0011)
    G.kv, G.kW = e
    G.pantolon(ZEYTIN, G.ay + .020 * o, 0, False, False); corap(G, SARGIK, G.ay - .005 * o, G.ay + .50 * (G.diz - G.ay), pay=.0045)   # baldır sargısı
    et = G.kalca - .200 * o
    G.ust("kimono", YESIL, YESILK, (G.kalca - et) / o, "capraz", kol=1.80, kol_gen=.018, gen=.018, kat=.010, vy=G.boyun - .150 * o, eri=KOYUY, eri_en=.020, biye_en=.0050, yirt=.20, bel=True, ucgen=7000)
    W_k = [q for q in T.parca if q["ad"] == "kimono"][-1]; G.yuzey(W_k["v"], W_k["f"], W_k["W"]); G.kusak(HAKI, aci=-8, kat=2, uc=True)
    eh = G.diz + .010 * o
    G.ust("yelek", KIRMIZI, KIRMIZIK, (G.kalca - eh) / o, "acik", kol=0, gen=.030, kat=.012, ac=(.060, .090), eri=KIRMIZIK, eri_en=.014, biye_en=.0050, yirt=.40, bel=False, ucgen=8000)
    W_y = [q for q in T.parca if q["ad"] == "yelek"][-1]; G.yuzey(W_y["v"], W_y["f"], W_y["W"])
    for a in (-46, 46): G.dugme(a, G.belY + .175 * o, .036 * o, SARI, kal=.0030)                  # göğüste iki sarı yuvarlak
    G.dis(G.kalca - .25 * o, True); G._dn = None; G.yz(); sirt_parsomen(G, G.belY + .040 * o, aci=6, boy=.560, r=.062)
    G.hedef.update({"kimono": 6400, "yelek": 7400})


if __name__ == "__main__":
    g = sys.argv[1]; os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); G = Kn("ss_kurbaga_bilge", g); ss_kurbaga_bilge(G); G.yaz("ss_kurbaga_bilge", "ozgun"); print("BITTI ss_kurbaga_bilge", g)
