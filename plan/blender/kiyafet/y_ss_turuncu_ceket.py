"""ss_turuncu_ceket: Daidai Uwagi (yalnız erkek) — 2026-12-28. Kaynak: yetişkin Naruto (refs/anime/naruto.jpg yüz) + oyundaki tanım ("fermuarı kapalı turuncu eşofman
ceketi (siyah dik yaka, etek ve manşette siyah şerit), siyah pantolon").
  - FERMUARI KAPALI TURUNCU CEKET: SİYAH DİK YAKA, metal fermuar; ETEK UCUNDA ve MANŞETTE SİYAH ŞERİT
  - SİYAH PANTOLON
python y_ss_turuncu_ceket.py m  → _tmp/kiyafet_bl/ozgun/ss_turuncu_ceket_m.bin, sonra bitir.sh ss_turuncu_ceket m"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kanon_k import *
import dar, yaka_k
from y_ss_esofman_yirtik import uzuv_halka

TURUNCU = R(.940, .470, .110); TURUNCUK = R(.700, .300, .060); SIYAH = R(.100, .100, .110); METAL_ = R(.640, .650, .680)


def ss_turuncu_ceket(G):
    o, T, j = G.o, G.T, G.j
    dar.tak(G); G.pantolon(SIYAH, G.ay + .020 * o, 0, False, False)
    et = G.kalca - .040 * o
    G.ust("ceket", TURUNCU, TURUNCUK, (G.kalca - et) / o, "dik", kol=1.86, kol_gen=.008, gen=.014, dik=.0, kat=.012, ac=(.002, .008), bel=False, ucgen=6600)
    G.renkle(("ceket", "ceket_on", "biye"), lambda v: (et + .034 * o) - v[:, 1], SIYAH)             # etek ucunda siyah şerit
    W_c = [q for q in T.parca if q["ad"] == "ceket"][-1]
    for sd in ("Left", "Right"): uzuv_halka(G, W_c, sd, "kol", 1.79, .036, SIYAH, kal=.0050, yuk=.0016)   # manşette siyah şerit
    G.yuzey(W_c["v"], W_c["f"], W_c["W"]); G.dis(G.kalca - .25 * o, True); G._dn = None; G.yz()
    yaka_k.yaka(G, SIYAH, SIYAH * .80, "esofman", h=.064, taban=-.006, dip=.008)                                # siyah dik yaka
    G.yuzey(W_c["v"], W_c["f"], W_c["W"]); G.dis(G.kalca - .25 * o, True); G._dn = None; G.yz()
    G.cizgi(np.zeros(30), np.linspace(G.boyun + .040 * o, et + .010 * o, 30), METAL_, .0060, .0028, "fermuar")
    G.hedef.update({"ceket": 6000})


if __name__ == "__main__":
    g = sys.argv[1]; os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); G = Kn("ss_turuncu_ceket", g); ss_turuncu_ceket(G); G.yaz("ss_turuncu_ceket", "ozgun"); print("BITTI ss_turuncu_ceket", g)
