"""ss_kizil_takim: Akagumi Ressha (yalnız erkek) — 2026-12-28. Kaynak: Naruto eşofman hali (refs/anime/naruto.jpg yüz) + oyundaki tanım ("beyaz iç üstüne fermuarlı
koyu kızıl eşofman ceketi, paçaları kıvrık kızıl eşofman altı, beyaz çorap, kırmızı-siyah spor ayakkabı"). Ayakkabı oyunun sisteminden.
  - BEYAZ İÇLİK (yakada görünür)
  - FERMUARLI KOYU KIZIL EŞOFMAN CEKETİ: dik yaka, metal fermuar, bel ve kol ağzı lastiği
  - KIZIL EŞOFMAN ALTI, paçalar KIVRIK; BEYAZ ÇORAP
python y_ss_kizil_takim.py m  → _tmp/kiyafet_bl/ozgun/ss_kizil_takim_m.bin, sonra bitir.sh ss_kizil_takim m"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kanon_k import *
import dar, yaka_k
from y_ss_kimono_etek import corap
from y_ss_esofman_yirtik import uzuv_halka

KIZIL = R(.380, .055, .070); KIZILK = R(.230, .030, .042); BEYAZ_ = R(.910, .910, .900); METAL_ = R(.640, .650, .680)


def ss_kizil_takim(G):
    o, T, j = G.o, G.T, G.j
    dar.tak(G); G.ic(BEYAZ_, kol=.30, yaka=.030)
    hem = G.ay + .30 * (G.diz - G.ay)
    corap(G, BEYAZ_, G.ay - .005 * o, hem + .030 * o, pay=.0030)                                     # beyaz çorap
    G.pantolon(KIZIL * .95, hem, 0, False, False)
    W_p = [q for q in T.parca if q["ad"] == "pant"][-1]
    for sd in ("Left", "Right"): uzuv_halka(G, W_p, sd, "bacak", 1.66, .030, KIZIL * 1.05, kal=.0070, yuk=.0020)   # kıvrık paça
    et = G.kalca - .030 * o
    G.ust("ceket", KIZIL, KIZILK, (G.kalca - et) / o, "dik", kol=1.86, kol_gen=.008, gen=.014, dik=.0, kat=.012, ac=(.002, .010), bel=False, ucgen=6600)
    W_c = [q for q in T.parca if q["ad"] == "ceket"][-1]
    for sd in ("Left", "Right"): uzuv_halka(G, W_c, sd, "kol", 1.80, .026, KIZILK, kal=.0050, yuk=.0016)   # kol ağzı lastiği
    G.yuzey(W_c["v"], W_c["f"], W_c["W"]); G.dis(G.kalca - .25 * o, True); G._dn = None; G.yz()
    G.halka("bel", et + .018 * o, .030, .0050, KIZILK)                                               # bel lastiği
    yaka_k.yaka(G, KIZIL, KIZILK, "esofman", h=.046, gap1=.22)                                     # dik yaka
    G.yuzey(W_c["v"], W_c["f"], W_c["W"]); G.dis(G.kalca - .25 * o, True); G._dn = None; G.yz()
    G.cizgi(np.zeros(30), np.linspace(G.boyun + .030 * o, et + .010 * o, 30), METAL_, .0060, .0028, "fermuar")
    G.hedef.update({"ceket": 6000})


if __name__ == "__main__":
    g = sys.argv[1]; os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); G = Kn("ss_kizil_takim", g); ss_kizil_takim(G); G.yaz("ss_kizil_takim", "ozgun"); print("BITTI ss_kizil_takim", g)
