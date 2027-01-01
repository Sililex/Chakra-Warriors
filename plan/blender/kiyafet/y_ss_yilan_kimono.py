"""ss_yilan_kimono: Hebi Kimono (yalnız erkek) — 2026-12-28. Kaynak: Mitsuki (refs/anime/mitsuki.jpg: çapraz yakalı üst, sağ yarısı beyaz, sol yarısı mavi, beyaz yaka
bandı) + oyundaki tanım ("sağ yarısı beyaz iki tonlu mavi kimono üst (geniş kollar, beyaz yaka bandı), hilal plakalı kahve kuşak, lacivert pantolon, siyah bot,
parmaksız eldiven"). Bot / eldiven oyunun sisteminden.
  - ÇAPRAZ YAKALI KİMONO ÜST: SAĞ YARISI (kol dahil) BEYAZ, SOL YARISI MAVİ; GENİŞ KOLLAR; GENİŞ BEYAZ YAKA BANDI
  - KAHVE KUŞAK, önde METAL HİLAL PLAKA; LACİVERT PANTOLON
python y_ss_yilan_kimono.py m  → _tmp/kiyafet_bl/ozgun/ss_yilan_kimono_m.bin, sonra bitir.sh ss_yilan_kimono m"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kanon_k import *
import dar

MAVI = R(.200, .370, .600); MAVIK = R(.120, .230, .400); BEYAZ_ = R(.880, .900, .920); KAHVE = R(.330, .220, .140); LAC = R(.110, .130, .220); METAL_ = R(.640, .650, .680)


def hilal_sdf(u, v):
    return np.maximum(np.hypot(u, v) - .95, -(np.hypot(u - .42, v + .10) - .78))


def ss_yilan_kimono(G):
    o, T, j = G.o, G.T, G.j
    dar.tak(G); G.ten_gogus(G.boyun - .130 * o)
    G.pantolon(LAC, G.ay + .020 * o, 0, False, False)
    et = G.kalca - .110 * o
    G.ust("kimono", MAVI, MAVIK, (G.kalca - et) / o, "capraz", kol=1.70, kol_gen=.040, gen=.020, kat=.010, vy=G.boyun - .150 * o, eri=BEYAZ_, eri_en=.030, biye_en=.0050, yirt=.20, bel=True, ucgen=7000)
    sR = Y.YON["Right"]; vy = G.boyun - .150 * o
    def sag(v):                                                                                      # sağ yarı beyaz; önde sınır üst kanadın yaka kenarını izler
        xb = np.where(v[:, 1] < vy, (vy - v[:, 1]) / max(vy - G.belY, 1e-3) * .085 * o, 0.0) * sR * (v[:, 2] > 0)
        return (v[:, 0] - xb) * sR
    G.renkle(("kimono", "kimono_on"), sag, BEYAZ_)
    W_k = [q for q in T.parca if q["ad"] == "kimono"][-1]; G.yuzey(W_k["v"], W_k["f"], W_k["W"])
    P, N = G.halka("kusak", G.belY - .025 * o, .048, .0090, KAHVE)                                  # kahve kuşak
    p, X_, Z_ = G._yer(P, N, 0)
    W_u = [q for q in T.parca if q["ad"] == "kusak"][-1]; e = G.kv, G.kW; G.kv, G.kW = W_u["v"], W_u["W"]
    G.desen(p + Z_ * .012 * o, .030, hilal_sdf, METAL_, ad="hilal", yuzey=(W_u["v"], W_u["f"]), pay=.0020, kal=.0040, bol=3); G.kv, G.kW = e
    G.hedef.update({"kimono": 6600})


if __name__ == "__main__":
    g = sys.argv[1]; os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); G = Kn("ss_yilan_kimono", g); ss_yilan_kimono(G); G.yaz("ss_yilan_kimono", "ozgun"); print("BITTI ss_yilan_kimono", g)
