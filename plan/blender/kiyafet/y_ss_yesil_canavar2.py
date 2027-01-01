"""ss_yesil_canavar2: Midori Tsunagi Ni — 2026-12-28. Kaynak: Guy (refs/anime/guy.jpg) + oyundaki tanım
("koyu yeşil tulum, kırmızı kemerli yeşil yelek, turuncu tozluk").
  - KOYU YEŞİL TULUM, dize çıkan TURUNCU TOZLUK (30. maddenin tabanı)
  - önü FERMUARLI KAPALI YEŞİL YELEK: kalçaya iner, dik yaka, iki yanda parşömen cebi
  - yeleğin üstünden bele bağlı KIRMIZI KUMAŞ KEMER, solda düğüm ve iki sarkan uç
python y_ss_yesil_canavar2.py <m|f>  → _tmp/kiyafet_bl/ozgun/ss_yesil_canavar2_<g>.bin, sonra bitir.sh ss_yesil_canavar2 mf"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kanon_k import *
from y_ss_yesil_canavar import yesil_tulum, TURUNCU, KIRMIZI

YESILK_ = R(.110, .280, .140); YESIL2 = R(.300, .480, .250); YESIL2K = R(.190, .320, .160)


def ss_yesil_canavar2(G):
    o, T, j = G.o, G.T, G.j
    yesil_tulum(G, YESILK_, TURUNCU)
    et = G.kalca - .040 * o
    G.ust("yelek", YESIL2, YESIL2K, (G.kalca - et) / o, "dik", kol=0, gen=.020, dik=.030, kat=.010, bel=False, ucgen=5600)
    W_y = [q for q in T.parca if q["ad"] == "yelek"][-1]; G.yuzey(W_y["v"], W_y["f"], W_y["W"]); G.yz()
    yy = np.linspace(et + .010 * o, G.boyun + .050 * o, 34); G.cizgi(np.full(34, 0.0), yy, YESIL2K, .0045, .0024, "fermuar")
    for a in (-32, 32): G.cep(a, G.belY + .085 * o, .018 * o, .060 * o, YESIL2 * .94, kal=.0110, kapak=True, kose=.10)
    G.kusak(KIRMIZI, aci=38, kat=2, uc=True)
    G.hedef.update({"yelek": 5600, "fermuar": 300})


if __name__ == "__main__":
    g = sys.argv[1]; os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); G = Kn("ss_yesil_canavar2", g); ss_yesil_canavar2(G); G.yaz("ss_yesil_canavar2", "ozgun"); print("BITTI ss_yesil_canavar2", g)
