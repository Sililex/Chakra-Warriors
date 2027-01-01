"""ss_su_elbise: Mizu Doresu — 2026-12-28. Kaynak: Mei (refs/anime/mei.jpg yüz/omuz) + oyundaki tanım ("boyuna kadar file iç üstüne omzu açık, sağ bacaktan
yırtmaçlı bileğe inen mavi elbise, çan kollar, ince sarı kemer").
  - BOYUNA KADAR FİLE İÇLİK (omuz ve göğüs üstü file görünür)
  - OMZU AÇIK, BİLEĞE İNEN LACİVERT-MAVİ ELBİSE: üst kenar göğüs/üst kol hizasında düz, ÇAN KOLLAR, SAĞ BACAKTA uyluğa çıkan YIRTMAÇ
  - İNCE SARI KEMER; altta koyu dar tayt
python y_ss_su_elbise.py <m|f>  → _tmp/kiyafet_bl/ozgun/ss_su_elbise_<g>.bin, sonra bitir.sh ss_su_elbise mf"""
import sys, os, types; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kanon_k import *
import dar
from y_shugonin import parca_kes

FILE_ = R(.200, .220, .300); FILEC = R(.060, .065, .090); MAVI = R(.150, .230, .480); MAVIK = R(.085, .130, .290); SARI = R(.900, .760, .260); KOYU = R(.090, .095, .130)


def ss_su_elbise(G):
    o, T, j = G.o, G.T, G.j
    dar.tak(G); G.ic(FILE_, kol=1.86, yaka=.040)
    W_i = [q for q in T.parca if q["ad"] == "ic"][-1]; Yz = K.Yuzey(W_i["v"] + nrm(K.normaller(W_i["v"], W_i["f"])) * .0012 * o, W_i["f"]); e = G.kv, G.kW; G.kv, G.kW = W_i["v"], W_i["W"]
    for sd in ("Left", "Right"): G._ag(j[sd + "UpperArm"], j[sd + "LowerArm"], 0.0, .55, Yz, FILEC, 14, 1.1, .0010)
    h0, h1 = j["Hips"], j["Neck"]; u = lambda y: (y - h0[1]) / (h1[1] - h0[1]); G._ag(h0, h1, u(G.boyun - .160 * o), u(G.boyun + .050 * o), Yz, FILEC, 40, .30, .0011)
    G.kv, G.kW = e
    G.pantolon(KOYU, G.ay + .020 * o, 0, False, False)
    et = G.ay + .070 * o; ust_y = G.boyun - (.100 if G.g == "m" else .115) * o
    n0 = len(T.parca)
    G.ust("elbise", MAVI, MAVIK, (G.kalca - et) / o, "dik", kol=1.84, kol_gen=.026, gen=.026, dik=.0, kat=.010, bel=True, yirt=.0, ucgen=8400)
    sR = Y.YON["Right"]
    def kes(v):
        a = np.degrees(np.arctan2(v[:, 0] * sR, v[:, 2]))                                              # sağ önde 0..90
        return np.minimum(ust_y - v[:, 1], np.where(v[:, 1] < G.diz + .120 * o, (np.abs(a - 45.0) - 5.0) * .002 * o, 1.0))   # üst kenar + sağ uyluğa çıkan yırtmaç
    parca_kes(types.SimpleNamespace(parca=T.parca[n0:]), 0, kes)
    T.parca[:] = [q for q in T.parca if len(q["v"]) and len(q["f"])]
    G.sirt_pant_sil(et)
    W_e = [q for q in T.parca if q["ad"] == "elbise"][-1]; G.yuzey(W_e["v"], W_e["f"], W_e["W"]); G.dis(G.kalca - .25 * o, True); G._dn = None; G.yz()
    G.halka("biye", ust_y - .007 * o, .010, .0050, MAVIK)                                             # üst kenar biyesi
    G.halka("kemer", G.belY - .020 * o, .010, .0070, SARI)                                            # ince sarı kemer
    G.hedef.update({"elbise": 7600})


if __name__ == "__main__":
    g = sys.argv[1]; os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); G = Kn("ss_su_elbise", g); ss_su_elbise(G); G.yaz("ss_su_elbise", "ozgun"); print("BITTI ss_su_elbise", g)
