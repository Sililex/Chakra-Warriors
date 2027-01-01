"""ss_acik_ceket: Fuji Fūdo Kai (yalnız kadın) — 2026-12-28. Kaynak: oyundaki tanım ("file sütyen üstüne fermuarı açık lavanta-beyaz kapüşonlu ceket,
koyu mavi kemerli kot şort, lacivert diz çorabı ve sandalet"); Hinata yüzü refs/anime/hinata.jpg.
  - FİLE SÜTYEN (kısa file üst, altta koyu bant); karın açık
  - FERMUARI AÇIK KAPÜŞONLU CEKET: gövde lavanta, kollar beyaz, açık önün iki kenarında fermuar şeridi, sırtta kapüşon
  - KOYU MAVİ KOT ŞORT + kahve kemer, LACİVERT DİZ ÇORABI
python y_ss_acik_ceket.py f  → _tmp/kiyafet_bl/ozgun/ss_acik_ceket_f.bin, sonra bitir.sh ss_acik_ceket f"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kanon_k import *
import dar
import types
from y_ss_kimono_etek import corap
from y_shugonin import parca_kes
from y_ss_esofman_yirtik import uzuv_halka
from y_ss_seytan import kapuson

LAVANTA = R(.700, .640, .820); LAVK = R(.480, .420, .600); BEYAZ_ = R(.930, .935, .950); KOT = R(.200, .260, .420); KOTK = R(.165, .215, .350)
LAC = R(.140, .150, .240); KAHVE = R(.380, .260, .170); FILE_ = R(.300, .290, .310); FILEC = R(.110, .105, .115)


def ss_acik_ceket(G):
    o, T, j = G.o, G.T, G.j
    dar.tak(G); G.ten_gogus(G.kalca - .060 * o)
    n0 = len(T.parca); G.ic(FILE_, kol=0, yaka=.010)
    yb = G.belY + .125 * o; parca_kes(types.SimpleNamespace(parca=T.parca[n0:]), 0, lambda v: v[:, 1] - yb)   # kısa file üst
    W_i = [q for q in T.parca if q["ad"] == "ic"][-1]; Yz = K.Yuzey(W_i["v"] + nrm(K.normaller(W_i["v"], W_i["f"])) * .0012 * o, W_i["f"]); e = G.kv, G.kW; G.kv, G.kW = W_i["v"], W_i["W"]
    h0, h1 = j["Hips"], j["Neck"]; u = lambda y: (y - h0[1]) / (h1[1] - h0[1]); G._ag(h0, h1, u(yb + .004 * o), u(G.boyun + .010 * o), Yz, FILEC, 44, .30, .0011)
    G.kv, G.kW = e; G.yuzey(W_i["v"], W_i["f"], W_i["W"]); G.halka("sutyen", yb + .008 * o, .014, .0040, FILEC)
    hem = G.kalca - .090 * o; G.pantolon(KOT, hem, 0, False, False)
    G.cizgile(("pant",), KOTK, n=60, oran=.18)                                                     # kot dokusu
    corap(G, LAC, G.ay - .005 * o, G.diz - .010 * o, pay=.0060); G.ten_bacak(G.diz - .020 * o, hem + .015 * o)
    G.kemer(KAHVE, .022, -.035)
    et = G.kalca - .030 * o
    G.ust("ceket", LAVANTA, LAVK, (G.kalca - et) / o, "acik", kol=1.86, kol_gen=.018, gen=.020, ac=(.085, .095), eri=BEYAZ_, eri_en=.0080, biye_en=.0060, bel=False, ucgen=7000)
    G.renkle(("ceket", "ceket_on"), lambda v: np.where(np.max([G.kolda(v, sd) & (v[:, 0] * y_ > .15 * o) for sd, y_ in Y.YON.items()], 0), 1.0, -1.0), BEYAZ_)   # beyaz kollar
    W_k = [q for q in T.parca if q["ad"] == "ceket"][-1]
    for sd in ("Left", "Right"): uzuv_halka(G, W_k, sd, "kol", 1.84, .028, LAVANTA * .94, kal=.0060, yuk=.0016)       # lavanta kol ağzı
    kapuson(G, W_k, LAVANTA * .94)
    G.hedef.update({"ceket": 6800})


if __name__ == "__main__":
    g = sys.argv[1]; os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); G = Kn("ss_acik_ceket", g); ss_acik_ceket(G); G.yaz("ss_acik_ceket", "ozgun"); print("BITTI ss_acik_ceket", g)
