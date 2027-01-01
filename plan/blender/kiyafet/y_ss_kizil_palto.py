"""ss_kizil_palto: Akasuna Gaitō (yalnız erkek) — 2026-12-28. Kaynak: Gaara (refs/anime/full/gaara) + oyundaki tanım
("dik yakalı kızıl kruvaze palto (çift sıra siyah düğme, iki kahve kemer, siyah manşet şeridi), siyah pantolon, siyah sandalet").
  - KIZIL KRUVAZE PALTO: dizin altına iner, dik yaka, göğüs kapalı / belden aşağısı açık, kruvaze kat çizgisi, ÇİFT SIRA SİYAH DÜĞME
  - belde İKİ KAHVE KEMER (biri tokalı, biri eğik), kolda SİYAH MANŞET ŞERİDİ; siyah pantolon
palto_kizil(): 29. madde (Akasuna Gaitō Ni) aynı paltoyu zırhla giyer.
python y_ss_kizil_palto.py m  → _tmp/kiyafet_bl/ozgun/ss_kizil_palto_m.bin, sonra bitir.sh ss_kizil_palto m"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kanon_k import *
import dar
from y_ss_esofman_yirtik import uzuv_halka
from y_shugonin import parca_kes

KIZIL = R(.560, .200, .160); KIZILK = R(.360, .110, .090); SIYAH = R(.100, .095, .100); KAHVE = R(.360, .240, .150)


def palto_kizil(G, dugme=True):
    o, T, j = G.o, G.T, G.j
    et = G.diz - .060 * o
    n0 = len(T.parca)
    G.ust("palto", KIZIL, KIZILK, (G.kalca - et) / o, "dik", kol=1.90, kol_gen=.020, gen=.026, dik=.026, yirt=.30, bel=True, ucgen=7600)
    y1 = G.belY - .070 * o                                                                     # göğüs kapalı, kemerin altından etek önü açılır
    parca_kes(T, n0, lambda v: np.where((v[:, 2] > 0) & (v[:, 1] < y1), np.abs(v[:, 0] + .012 * o) - .060 * o * np.clip((y1 - v[:, 1]) / (y1 - et), 0, 1) ** .7, 1.0))
    W_c = [q for q in T.parca if q["ad"] == "palto"][-1]
    for sd in ("Left", "Right"): uzuv_halka(G, W_c, sd, "kol", 1.80, .022, SIYAH, kal=.0045)
    G.yuzey(W_c["v"], W_c["f"], W_c["W"]); G.yz()
    yy = np.linspace(G.belY + .010 * o, G.boyun - .040 * o, 30); G.cizgi(np.linspace(-6, -15, 30), yy, KIZILK, .0045, .0024, "cizgi")   # kruvaze kat
    if dugme:
        for k in range(4):
            y = G.belY + .030 * o + k * .048 * o
            for a in (-10, 10):
                if np.isfinite(G.cevre(np.radians(a), y)).all(): G.dugme(a, y, .0060 * o, SIYAH, kal=.0045)
    return W_c


def ss_kizil_palto(G):
    o, T, j = G.o, G.T, G.j
    dar.tak(G); G.alt(SIYAH, SIYAH, kol=0, sargi=None, pa=.08, bol=.007, yaka=.020)
    W_c = palto_kizil(G); G.yuzey(W_c["v"], W_c["f"], W_c["W"])
    G.kemer(KAHVE, en=.026, dy=-.010)
    G.halka("kemer", G.belY - .052 * o, .022, .0110, KAHVE * .90, egim=(.07, 0))
    G.hedef.update({"palto": 7600})


if __name__ == "__main__":
    g = sys.argv[1]; os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); G = Kn("ss_kizil_palto", g); ss_kizil_palto(G); G.yaz("ss_kizil_palto", "ozgun"); print("BITTI ss_kizil_palto", g)
