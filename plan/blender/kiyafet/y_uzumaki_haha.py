"""set_uzumaki_haha: Uzumaki Haha Shōzoku (yalnız kadın) — animeden (2026-12-28). Kaynak: Kushina (refs/kiyafet/kushina/Kushina_Uzumaki_full.png, Kushina.png).
  - KREM-BEYAZ BLUZ: kısa kapak kol, dik yaka, yakada fermuar
  - ASKILI UZUN YEŞİL ÖNLÜK ELBİSE: kolsuz, geniş omuz askısı (bluz omuz ucunda görünür), A kesim, baldır ortasına iner; sallanır
  - sol bilekte koyu bileklik; çıplak kol ve bacak
python y_uzumaki_haha.py f  → _tmp/kiyafet_bl/ozgun/set_uzumaki_haha_f.bin, sonra bitir.sh set_uzumaki_haha f"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kanon_k import *

BLUZ = R(.930, .925, .900); BLUZK = R(.760, .760, .760); YESIL = R(.300, .370, .220); YESILK = R(.170, .210, .120); BILEK = R(.150, .220, .260); METAL_ = R(.700, .700, .720)


def set_uzumaki_haha(G):
    o, T, j = G.o, G.T, G.j
    G.ic(BLUZ, kol=.42, yaka=.058); G.ten_kol(.40, 1.99); G.ten_bacak(G.ay + .02 * o, G.kalca)
    W_i = [q for q in T.parca if q["ad"] == "ic"][-1]; G.yuzey(W_i["v"], W_i["f"], W_i["W"])
    yy = np.linspace(G.boyun - .010 * o, G.boyun + .056 * o, 16); G.cizgi(np.zeros(16), yy, BLUZK * .8, .0026, .0018, "cizgi")       # yaka fermuarı
    G.dugme(0, G.boyun + .006 * o, .0040 * o, METAL_, kal=.0030)
    G.kolluk(BILEK, 1.86, 1.93, (), yanlar=("Left",), pay=.0090)
    # --- askılı uzun önlük elbise: geniş askı, A kesim
    et = G.ay + .62 * (G.diz - G.ay); G.evi = -.012; G.koltuk = .095
    G.ust("palto", YESIL, YESILK, (G.kalca - et) / o, "dik", kol=0, gen=.060, dik=-.030, bel=False, ucgen=7600)
    for p in T.parca:                                                                         # elbisenin her yönden örttüğü bacak derisi silinsin
        if p["ad"] == "ten" and p["v"][:, 1].max() < G.kalca + .01 * o: p["ad"], p["_ten"] = "pant", True
    G.sirt_pant_sil(et)
    for p in T.parca:
        if p.pop("_ten", False): p["ad"] = "ten"
    G.hedef.update({"cizgi": 200, "palto": 5600})


if __name__ == "__main__":
    g = sys.argv[1]; os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); G = Kn("set_uzumaki_haha", g); set_uzumaki_haha(G); G.yaz("set_uzumaki_haha", "ozgun"); print("BITTI set_uzumaki_haha", g)
