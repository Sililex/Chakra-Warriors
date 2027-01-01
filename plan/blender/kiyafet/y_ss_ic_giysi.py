"""ss_ic_giysi: Shitagi Shōzoku — 2026-12-28. Kaynak: Kakashi yeleksiz hali (refs/anime/kakashi.jpg) + oyundaki tanım ("yeleksiz lacivert ninja iç giysisi, maske").
Konoha iç giysisi: yüksek boğazlı uzun kollu lacivert üst, kol başlarında KIRMIZI GİRDAP arması, lacivert pantolon, sağ uylukta sargılı kılıf.
Yüz maskesi oyunun yüz eşyası (kumaş maske) ile takılır.
python y_ss_ic_giysi.py <m|f>  → _tmp/kiyafet_bl/ozgun/ss_ic_giysi_<g>.bin, sonra bitir.sh ss_ic_giysi mf"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kanon_k import *
import dar
from y_sansho import sarmal_sdf
from y_ss_esofman_yirtik import uzuv_halka

LAC = R(.120, .150, .260); LACK = R(.070, .085, .160); KIRMIZI = R(.640, .150, .140); SARGI_ = R(.900, .895, .880); KOMUR_ = R(.150, .150, .160)


def ss_ic_giysi(G):
    o, T, j = G.o, G.T, G.j
    dar.tak(G); G.ic(LAC, kol=1.88, yaka=.062)
    W_i = [q for q in T.parca if q["ad"] == "ic"][-1]
    for sd in ("Left", "Right"):                                                                   # kol başında kırmızı girdap
        a_, b_ = j[sd + "UpperArm"], j[sd + "LowerArm"]; p = a_ + (b_ - a_) * .30 + R(Y.YON[sd], .25, 0) * .060 * o
        G.desen(p, .030, sarmal_sdf(), KIRMIZI, ad="girdap", yuzey=(W_i["v"], W_i["f"]), pay=.0016, ayna=(sd == "Right"))
    for sd in ("Left", "Right"): uzuv_halka(G, W_i, sd, "kol", 1.86, .016, LACK, kal=.0030, yuk=.0010)   # kol ağzı
    G.pantolon(LAC, G.ay + .020 * o, 0, False, False); G.kilif(SARGI_, KOMUR_)
    G.hedef.update({"girdap": 500})


if __name__ == "__main__":
    g = sys.argv[1]; os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); G = Kn("ss_ic_giysi", g); ss_ic_giysi(G); G.yaz("ss_ic_giysi", "ozgun"); print("BITTI ss_ic_giysi", g)
