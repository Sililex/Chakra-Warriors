"""ss_karga_tunik: Karasu Tunikku — 2026-12-28. Kaynak: genç Itachi (refs/anime/itachi.jpg: koyu boğazlı içlik, V yakalı kısa kollu lacivert-mavi tunik
uyluk ortasına iner, belde bağ, önkollarda beyaz sargı) + oyundaki tanım ("file iç üstüne V yakalı kısa kollu mavimsi tunik ve beyaz kuşak, mavimsi kapri, gri incikli bot").
  - BOĞAZLI FİLE İÇLİK (koyu, boyunda ağ)
  - V YAKALI KISA KOLLU MAVİMSİ TUNİK, uyluk ortasına iner; belde BEYAZ KUŞAK
  - MAVİMSİ KAPRİ, GRİ İNCİKLİK (bot oyundaki sargılı bot)
python y_ss_karga_tunik.py <m|f>  → _tmp/kiyafet_bl/ozgun/ss_karga_tunik_<g>.bin, sonra bitir.sh ss_karga_tunik mf"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kanon_k import *
import dar
from y_ss_kimono_etek import corap

MAVI = R(.250, .290, .420); MAVIK = R(.150, .175, .270); KAPRI = R(.230, .260, .350); KOYU = R(.120, .125, .150); FILEC = R(.050, .050, .060)
BEYAZ_ = R(.900, .900, .900); GRI = R(.470, .480, .510); GRIK = R(.300, .310, .340)


def ss_karga_tunik(G):
    o, T, j = G.o, G.T, G.j
    dar.tak(G); G.ten_kol(.40, 1.99); G.ic(KOYU, kol=.50, yaka=.050)
    W_i = [q for q in T.parca if q["ad"] == "ic"][-1]; Yz = K.Yuzey(W_i["v"] + nrm(K.normaller(W_i["v"], W_i["f"])) * .0012 * o, W_i["f"]); e = G.kv, G.kW; G.kv, G.kW = W_i["v"], W_i["W"]
    h0, h1 = j["Hips"], j["Neck"]; u = lambda y: (y - h0[1]) / (h1[1] - h0[1]); G._ag(h0, h1, u(G.boyun - .140 * o), u(G.boyun + .055 * o), Yz, FILEC, 40, .30, .0011)
    G.kv, G.kW = e
    hem = G.ay + .55 * (G.diz - G.ay); G.pantolon(KAPRI, hem, 0, False, False)
    corap(G, GRI, G.ay - .005 * o, hem - .010 * o, pay=.0040)                                      # gri inciklik
    W_c = [q for q in T.parca if q["ad"] == "cizme"][-1]
    et = G.kalca - .130 * o
    G.ust("tunik", MAVI, MAVIK, (G.kalca - et) / o, "capraz", kol=.46, kol_gen=.014, gen=.016, kat=.012, vy=G.boyun - .120 * o, eri=MAVI * .85, eri_en=.010, biye_en=.0050, yirt=.10, bel=True, ucgen=6400)
    W_t = [q for q in T.parca if q["ad"] == "tunik"][-1]; G.yuzey(W_t["v"], W_t["f"], W_t["W"]); G.kusak(BEYAZ_, aci=0, kat=2, uc=False)
    G.hedef.update({"tunik": 6000})


if __name__ == "__main__":
    g = sys.argv[1]; os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); G = Kn("ss_karga_tunik", g); ss_karga_tunik(G); G.yaz("ss_karga_tunik", "ozgun"); print("BITTI ss_karga_tunik", g)
