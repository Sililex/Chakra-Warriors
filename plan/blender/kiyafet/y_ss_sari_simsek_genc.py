"""ss_sari_simsek_genc: Kōsen Wakate — 2026-12-28. Kaynak: genin Minato (refs/anime/minato.jpg yüz/renk) + oyundaki tanım ("file iç üstüne dik yakalı önü açık
beyaz kısa ceket, bol mavi pantolon, uzun bot"). Bot oyunun ayakkabı sisteminden; pantolon kurala göre dar (6-10 mm).
  - FİLE İÇLİK (açık önden görünen göğüs file)
  - BELE İNEN ÖNÜ AÇIK BEYAZ KISA CEKET: DİK YAKA (içi açık mavi), uzun kol, kol ağzında mavi bant
  - MAVİ PANTOLON
python y_ss_sari_simsek_genc.py <m|f>  → _tmp/kiyafet_bl/ozgun/ss_sari_simsek_genc_<g>.bin, sonra bitir.sh ss_sari_simsek_genc mf"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kanon_k import *
import dar, yaka_k
from y_ss_esofman_yirtik import uzuv_halka

FILE_ = R(.520, .430, .400); FILEC = R(.090, .090, .110); BEYAZ_ = R(.900, .900, .890); BEYAZK = R(.690, .700, .710); MAVI = R(.160, .300, .460); AMAVI = R(.520, .680, .820)


def ss_sari_simsek_genc(G):
    o, T, j = G.o, G.T, G.j
    dar.tak(G); G.ic(FILE_, kol=1.40, yaka=.030)
    W_i = [q for q in T.parca if q["ad"] == "ic"][-1]; Yz = K.Yuzey(W_i["v"] + nrm(K.normaller(W_i["v"], W_i["f"])) * .0012 * o, W_i["f"]); e = G.kv, G.kW; G.kv, G.kW = W_i["v"], W_i["W"]
    h0, h1 = j["Hips"], j["Neck"]; u = lambda y: (y - h0[1]) / (h1[1] - h0[1]); G._ag(h0, h1, u(G.belY + .010 * o), u(G.boyun + .030 * o), Yz, FILEC, 40, .30, .0011)
    G.kv, G.kW = e
    G.pantolon(MAVI, G.ay + .020 * o, 0, False, False)
    et = G.belY - .040 * o
    G.ust("ceket", BEYAZ_, BEYAZK, (G.kalca - et) / o, "acik", kol=1.82, kol_gen=.012, gen=.016, kat=.012, ac=(.080, .060), eri=BEYAZ_ * .96, eri_en=.012, biye_en=.0045, bel=False, ucgen=6400)
    W_c = [q for q in T.parca if q["ad"] == "ceket"][-1]
    for sd in ("Left", "Right"): uzuv_halka(G, W_c, sd, "kol", 1.76, .028, MAVI, kal=.0040, yuk=.0012)   # kol ağzı mavi bant
    G.yuzey(W_c["v"], W_c["f"], W_c["W"]); G.dis(G.kalca - .25 * o, True); G._dn = None; G.yz()
    yaka_k.yaka(G, BEYAZ_, AMAVI, "kisa_acik")                                  # dik yaka, içi açık mavi
    G.hedef.update({"ceket": 6000})


if __name__ == "__main__":
    g = sys.argv[1]; os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); G = Kn("ss_sari_simsek_genc", g); ss_sari_simsek_genc(G); G.yaz("ss_sari_simsek_genc", "ozgun"); print("BITTI ss_sari_simsek_genc", g)
