"""ss_kurbaga_bilge2: Gama Sennin Kai — 2026-12-28. Kaynak: Jiraiya Sennin Modu dövüş hali (refs/anime/jiraiya.jpg) + oyundaki tanım
("soluk yeşil kimono ve bol pantolon, dize inen kırmızı yelek (göğüste sarı yuvarlaklar), file kolluk").
  - SOLUK YEŞİL KİMONO, kollar dirsekte biter (kıvrık kol ağzı); HAKİ KUŞAK
  - önkolda METAL PLAKALI FİLE KOLLUK
  - dize inen ÖNÜ AÇIK KIRMIZI YELEK, göğüste İKİ SARI YUVARLAK; sırtta parşömen yok (dövüş hali)
  - koyu zeytin pantolon, baldırda koyu sargı
python y_ss_kurbaga_bilge2.py <m|f>  → _tmp/kiyafet_bl/ozgun/ss_kurbaga_bilge2_<g>.bin, sonra bitir.sh ss_kurbaga_bilge2 mf"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kanon_k import *
import dar
import types
from y_shugonin import parca_kes
from y_ss_kimono_etek import corap
from y_ss_esofman_yirtik import uzuv_halka
from y_ss_kurbaga_bilge import YESIL, YESILK, KOYUY, ZEYTIN, HAKI, KIRMIZI, KIRMIZIK, SARI, FILE_, FILEC, SARGIK

METAL_ = R(.600, .610, .640)


def ss_kurbaga_bilge2(G):
    o, T, j = G.o, G.T, G.j
    dar.tak(G); G.ten_kol(1.00, 1.99); G.ic(FILE_, kol=1.10, yaka=.040)
    W_i = [q for q in T.parca if q["ad"] == "ic"][-1]; Yz = K.Yuzey(W_i["v"] + nrm(K.normaller(W_i["v"], W_i["f"])) * .0012 * o, W_i["f"]); e = G.kv, G.kW; G.kv, G.kW = W_i["v"], W_i["W"]
    h0, h1 = j["Hips"], j["Neck"]; u = lambda y: (y - h0[1]) / (h1[1] - h0[1]); G._ag(h0, h1, u(G.boyun - .160 * o), u(G.boyun + .045 * o), Yz, FILEC, 40, .30, .0011)
    G.kv, G.kW = e
    for sd in ("Left", "Right"):                                                                   # file kolluk + metal plaka
        G.kolluk(FILE_, 1.18, 1.92, (), yanlar=(sd,), pay=.0030); W_k = [q for q in T.parca if q["ad"] == "kolluk"][-1]
        Yk = K.Yuzey(W_k["v"] + nrm(K.normaller(W_k["v"], W_k["f"])) * .0010 * o, W_k["f"]); e = G.kv, G.kW; G.kv, G.kW = W_k["v"], W_k["W"]
        G._ag(j[sd + "LowerArm"], j[sd + "Hand"], .18, .92, Yk, FILEC, 12, 1.0, .0010); G.kv, G.kW = e
    for sd in ("Left", "Right"):                                                                   # önkolun üstünde metal plaka (tüpün üst yarısı)
        n0 = len(T.parca); G.kolluk(METAL_, 1.32, 1.80, (), yanlar=(sd,), pay=.0075)
        a_, b_ = j[sd + "LowerArm"], j[sd + "Hand"]; ax = nrm(b_ - a_); up = nrm(UP - ax * (UP @ ax))
        parca_kes(types.SimpleNamespace(parca=T.parca[n0:]), 0, lambda v: ((v - a_) - np.outer((v - a_) @ ax, ax)) @ up - .006 * o)
        for q in T.parca[n0:]: q["ad"] = "plaka"
    G.pantolon(ZEYTIN, G.ay + .020 * o, 0, False, False); corap(G, SARGIK, G.ay - .005 * o, G.ay + .50 * (G.diz - G.ay), pay=.0045)
    et = G.kalca - .200 * o
    G.ust("kimono", YESIL, YESILK, (G.kalca - et) / o, "capraz", kol=1.06, kol_gen=.016, gen=.018, kat=.010, vy=G.boyun - .150 * o, eri=KOYUY, eri_en=.020, biye_en=.0050, yirt=.20, bel=True, ucgen=7000)
    W_k = [q for q in T.parca if q["ad"] == "kimono"][-1]
    for sd in ("Left", "Right"): uzuv_halka(G, W_k, sd, "kol", 1.02, .024, YESIL * .92, kal=.0060, yuk=.0018)   # kıvrık kol ağzı
    G.yuzey(W_k["v"], W_k["f"], W_k["W"]); G.kusak(HAKI, aci=-8, kat=2, uc=True)
    eh = G.diz + .010 * o
    G.ust("yelek", KIRMIZI, KIRMIZIK, (G.kalca - eh) / o, "acik", kol=0, gen=.030, kat=.012, ac=(.060, .090), eri=KIRMIZIK, eri_en=.014, biye_en=.0050, yirt=.40, bel=False, ucgen=8000)
    for a in (-58, 58): G.dugme(a, G.belY + .170 * o, .032 * o, SARI, kal=.0030)
    G.hedef.update({"kimono": 6400, "yelek": 7400})


if __name__ == "__main__":
    g = sys.argv[1]; os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); G = Kn("ss_kurbaga_bilge2", g); ss_kurbaga_bilge2(G); G.yaz("ss_kurbaga_bilge2", "ozgun"); print("BITTI ss_kurbaga_bilge2", g)
