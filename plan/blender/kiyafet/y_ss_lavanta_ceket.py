"""ss_lavanta_ceket: Fuji Fūdo (yalnız kadın) — 2026-12-28. Kaynak: Hinata (refs/anime/full/hinata/Hinata_p1_render_png.jpg: bol kapüşonlu ceket,
yüksek dolgun yaka, önde fermuar, kalın kol) + oyundaki tanım ("file atlet üstüne lavanta önlü, beyaz kollu bol kapüşonlu ceket (dolgun yaka),
lacivert ninja pantolonu, sargısız siyah sandalet").
  - BOL KAPÜŞONLU CEKET: gövde LAVANTA, kollar BEYAZ; yüksek DOLGUN YAKA (rulo), önde fermuar ve çekeceği, sırtta kapüşon
  - içte FİLE ATLET (yakada görünür)
  - baldırda biten LACİVERT NİNJA PANTOLONU, altı çıplak (sandalet)
python y_ss_lavanta_ceket.py f  → _tmp/kiyafet_bl/ozgun/ss_lavanta_ceket_f.bin, sonra bitir.sh ss_lavanta_ceket f"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kanon_k import *
import dar
from y_ss_esofman_yirtik import uzuv_halka
from y_ss_seytan import kapuson

LAVANTA = R(.700, .640, .820); LAVK = R(.480, .420, .600); BEYAZ_ = R(.920, .910, .900); LAC = R(.150, .160, .240); FILE_ = R(.300, .290, .310); FILEC = R(.120, .115, .125)
METAL_ = R(.640, .640, .670)


def ss_lavanta_ceket(G):
    o, T, j = G.o, G.T, G.j
    dar.tak(G); G.ic(FILE_, kol=0, yaka=.020)
    W_i = [q for q in T.parca if q["ad"] == "ic"][-1]; Yz = K.Yuzey(W_i["v"] + nrm(K.normaller(W_i["v"], W_i["f"])) * .0012 * o, W_i["f"]); e = G.kv, G.kW; G.kv, G.kW = W_i["v"], W_i["W"]
    h0, h1 = j["Hips"], j["Neck"]; u = lambda y: (y - h0[1]) / (h1[1] - h0[1]); G._ag(h0, h1, u(G.boyun - .120 * o), u(G.boyun + .020 * o), Yz, FILEC, 40, .30, .0011)   # file atlet
    G.kv, G.kW = e
    hem = G.ay + .30 * (G.diz - G.ay); G.pantolon(LAC, hem, 0, False, False); G.ten_bacak(G.ay + .020 * o, hem + .020 * o)
    et = G.kalca - .040 * o
    G.ust("ceket", LAVANTA, LAVK, (G.kalca - et) / o, "dik", kol=1.86, kol_gen=.020, gen=.020, dik=-.004, kat=.012, bel=False, ucgen=7000)
    G.renkle(("ceket", "ceket_on"), lambda v: np.where(np.max([G.kolda(v, sd) & (v[:, 0] * y_ > .15 * o) for sd, y_ in Y.YON.items()], 0), 1.0, -1.0), BEYAZ_)   # beyaz kollar
    W_k = [q for q in T.parca if q["ad"] == "ceket"][-1]
    for sd in ("Left", "Right"): uzuv_halka(G, W_k, sd, "kol", 1.84, .030, BEYAZ_ * .92, kal=.0062, yuk=.0018)         # kalın kol ağzı
    G.yuzey(W_k["v"], W_k["f"], W_k["W"]); G.yz()
    G.atki(LAVANTA * .96, .034, (), dy=.004)                                                     # dolgun rulo yaka
    G.cizgi(np.zeros(30), np.linspace(G.boyun - .030 * o, et + .010 * o, 30), LAVK, .0045, .0026, "fermuar")
    p = G.cevre(np.radians([0.0]), [G.boyun - .085 * o])[0]
    if np.isfinite(p).all():
        e = G.kv, G.kW; G.kv, G.kW = W_k["v"], W_k["W"]; G.giy("cekece", *Y.kutu(p + R(.012 * o, -.012 * o, .007 * o), R(1, 0, 0), UP, R(0, 0, 1), .010 * o, .006 * o, .005 * o, .003 * o), METAL_); G.kv, G.kW = e
    kapuson(G, W_k, LAVANTA * .94)
    G.hedef.update({"ceket": 6800})


if __name__ == "__main__":
    g = sys.argv[1]; os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); G = Kn("ss_lavanta_ceket", g); ss_lavanta_ceket(G); G.yaz("ss_lavanta_ceket", "ozgun"); print("BITTI ss_lavanta_ceket", g)
