"""ss_kurucu_genc: Sōshi Wakate (yalnız erkek) — 2026-12-28. Kaynak: genç Nagato (refs/anime/nagato.jpg yüz) + oyundaki tanım ("file iç ve file kollar üstüne
geniş sarı çapraz yakalı, dirseğe geniş kollu siyah kısa kimono, açık mavi geniş obi, siyah kapri, siyah sandalet"). Ayakkabı oyunun sisteminden.
  - FİLE İÇLİK, kollar FİLE
  - SİYAH KISA KİMONO: GENİŞ SARI ÇAPRAZ YAKA, dirseğe inen GENİŞ KOLLAR
  - AÇIK MAVİ GENİŞ OBİ; SİYAH KAPRİ (baldır ortası, altı ten)
python y_ss_kurucu_genc.py m  → _tmp/kiyafet_bl/ozgun/ss_kurucu_genc_m.bin, sonra bitir.sh ss_kurucu_genc m"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kanon_k import *
import dar

FILE_ = R(.520, .430, .400); FILEC = R(.090, .085, .095); SIYAH = R(.100, .095, .110); SIYAHK = R(.060, .058, .066); SARI = R(.880, .740, .260); AMAVI = R(.540, .700, .850)


def ss_kurucu_genc(G):
    o, T, j = G.o, G.T, G.j
    dar.tak(G); G.ten_bacak(G.ay + .010 * o, G.diz - .060 * o); G.ic(FILE_, kol=1.86, yaka=.030)
    W_i = [q for q in T.parca if q["ad"] == "ic"][-1]; Yz = K.Yuzey(W_i["v"] + nrm(K.normaller(W_i["v"], W_i["f"])) * .0012 * o, W_i["f"]); e = G.kv, G.kW; G.kv, G.kW = W_i["v"], W_i["W"]
    for sd in ("Left", "Right"): G._ag(j[sd + "UpperArm"], j[sd + "LowerArm"], .30, 1.0, Yz, FILEC, 14, 1.1, .0010); G._ag(j[sd + "LowerArm"], j[sd + "Hand"], 0.0, .95, Yz, FILEC, 12, 1.0, .0010)
    h0, h1 = j["Hips"], j["Neck"]; u = lambda y: (y - h0[1]) / (h1[1] - h0[1]); G._ag(h0, h1, u(G.boyun - .160 * o), u(G.boyun + .020 * o), Yz, FILEC, 40, .30, .0011)
    G.kv, G.kW = e
    G.pantolon(SIYAH * 1.1, G.diz - .090 * o, 0, False, False)                                       # siyah kapri
    et = G.kalca - .100 * o
    G.ust("kimono", SIYAH, SIYAHK, (G.kalca - et) / o, "capraz", kol=1.05, kol_gen=.040, gen=.018, kat=.010, vy=G.boyun - .205 * o, eri=SARI, eri_en=.034, biye_en=.0050, yirt=.20, bel=True, ucgen=6600)
    W_k = [q for q in T.parca if q["ad"] == "kimono"][-1]; G.yuzey(W_k["v"], W_k["f"], W_k["W"])
    G.halka("kusak", G.belY - .020 * o, .066, .0100, AMAVI)                                          # açık mavi geniş obi
    for dy in (.014, -.054): G.halka("kusak", G.belY + dy * o, .005, .0114, AMAVI * .80)
    G.hedef.update({"kimono": 6000})


if __name__ == "__main__":
    g = sys.argv[1]; os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); G = Kn("ss_kurucu_genc", g); ss_kurucu_genc(G); G.yaz("ss_kurucu_genc", "ozgun"); print("BITTI ss_kurucu_genc", g)
