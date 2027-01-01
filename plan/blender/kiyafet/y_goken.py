"""set_goken: Gōken Shōzoku — animeden (2026-12-28). Kaynak: Lee (refs/kiyafet/n_lee/Lee_full.png, Rock_Lee_Part_I.png, Lee_timeskip.png) + oyundaki tanım
("yeşil kolsuz tulum, sargılı ön kollar, turuncu boyunluk, içi ağırlıklı turuncu tozluklar").
  - bedene oturan YEŞİL KOLSUZ TULUM, kollar açık
  - boyunda TURUNCU BOYUNLUK (yüksek, kalın)
  - ön kollarda beyaz SARGI; sol uylukta beyaz bant
  - dizin altına dek kalın TURUNCU TOZLUK, üstünde kıvrık manşet (içi ağırlıklı)
python y_goken.py <m|f>  → _tmp/kiyafet_bl/ozgun/set_goken_<g>.bin, sonra bitir.sh set_goken mf"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kanon_k import *
import dar
from y_kumo_kunoichi import konc

YESIL = R(.150, .400, .280); TURUNCU = R(.820, .450, .180); TURUNCUK = R(.640, .330, .120); BEYAZ_ = R(.900, .895, .880)


def set_goken(G):
    o, T, j = G.o, G.T, G.j
    G.evi = -.002; dar.tak(G); G.alt(YESIL, YESIL * .97, kol=0, sargi=TURUNCU, pa=.95, bol=0, yaka=.066); G.ayak = None
    konc(G, TURUNCU, G.ay - .005 * o, G.diz - .012 * o, centik=.0)
    e = G.kv, G.kW; G.kv, G.kW = T.v, T.W
    for sd in ("Left", "Right"):                                                              # tozluğun üstünde kıvrık manşet
        a_, b_ = j[sd + "LowerLeg"], j[sd + "Foot"]; t = (G.diz - .035 * o - a_[1]) / (b_[1] - a_[1])
        G.giy("bant", *Y.halka(G.T, T.Y, a_ + (b_ - a_) * t, nrm((b_ - a_)[None])[0], .030 * o, .0060, yuk=.0150, na=60, egim=(0, 0), ic=.003)[:2], TURUNCUK)
    G.kv, G.kW = e
    G.uyluk_bant("Left", (.42, .52), .028, BEYAZ_)
    G.ten_kol(.06, 1.99); G.kol_sargi(BEYAZ_, t0=1.06, t1=1.95, tur=8)
    G.yuzey(T.v, T.f, T.W); W_i = [q for q in T.parca if q["ad"] == "ic"][-1]; G.yuzey(W_i["v"], W_i["f"], W_i["W"]); G.yz()
    G.halka("yaka", G.boyun + .034 * o, .056, .0100, TURUNCU)                                 # turuncu boyunluk: yüksek yakanın üstüne sarılı
    G.halka("yaka", G.boyun + .004 * o, .012, .0120, TURUNCUK)
    G.hedef.update({"yaka": 900})


if __name__ == "__main__":
    g = sys.argv[1]; os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); G = Kn("set_goken", g); set_goken(G); G.yaz("set_goken", "ozgun"); print("BITTI set_goken", g)
