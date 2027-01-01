"""ss_denki: Denki Shōzoku (yalnız erkek) — 2026-12-28. Kaynak: Denki (refs/anime/denki.jpg) + oyundaki tanım
("kapaklı göğüs cepli kısa kollu mavi gömlek, açık mavi fular, siyah kemer, kıvrık paçalı mavi diz şortu, siyah eldiven, uzun lacivert çorap ve siyah bot").
  - KISA KOLLU MAVİ GÖMLEK: yakalı, önde düğme pati, göğüste iki KAPAKLI CEP
  - boyunda AÇIK MAVİ FULAR: sarılı, göğüste halkalı düğüm, iki sarkan uç
  - SİYAH KEMER, paçası KIVRIK MAVİ DİZ ŞORTU, dize inen LACİVERT ÇORAP (eldiven oyunun el sargısından)
python y_ss_denki.py m  → _tmp/kiyafet_bl/ozgun/ss_denki_m.bin, sonra bitir.sh ss_denki m"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kanon_k import *
import dar
from y_ss_kimono_etek import corap
from y_ss_esofman_yirtik import uzuv_halka

MAVI = R(.250, .380, .680); MAVIK = R(.150, .240, .460); ACIK = R(.620, .780, .900); LACI = R(.120, .140, .280); SIYAH = R(.090, .090, .100)


def ss_denki(G):
    o, T, j = G.o, G.T, G.j
    pa = 1.00; dar.tak(G); G.alt(MAVI, MAVI * .90, kol=.42, sargi=None, pa=pa, bol=.007, yaka=.032)
    G.ten_kol(.36, 1.99)
    W_p = [q for q in T.parca if q["ad"] == "pant"][-1]
    for sd in ("Left", "Right"): uzuv_halka(G, W_p, sd, "bacak", .92, .030, MAVI * .84, kal=.0070, yuk=.0020)     # kıvrık paça
    corap(G, LACI, G.ay - .005 * o, G.diz - .030 * o, pay=.0045)
    G.ten_bacak(G.diz - .050 * o, G.ay + (pa + .03) * (G.diz - G.ay))
    W_i = [q for q in T.parca if q["ad"] == "ic"][-1]; G.yuzey(W_i["v"], W_i["f"], W_i["W"]); G.yz()
    for a in (-30, 30): G.cep(a, G.belY + .105 * o, .032 * o, .042 * o, MAVI * .96, kal=.0080, kapak=True, kose=.08)
    yy = np.linspace(G.belY - .020 * o, G.boyun - .050 * o, 30); G.cizgi(np.full(30, 0.0), yy, MAVIK, .0090, .0020, "pati")
    for k in range(3):
        y = G.belY + .020 * o + k * .052 * o
        if np.isfinite(G.cevre(np.radians(0.0), y)).all(): G.dugme(0, y, .0048 * o, MAVIK, kal=.0035)
    G.kemer(SIYAH, en=.028, dy=-.040)
    G.atki(ACIK, kalin=.016, uc=((-1, .115, 10), (1, .125, 6)), dy=-.006)
    G.yz(); q = G.cevre(np.radians([0.0]), [G.boyun - .060 * o])[0]
    if np.isfinite(q).all():
        Z_ = nrm(((q - [0, q[1], j["Neck"][2]]) * [1, 0, 1])[None])[0]; X_ = np.cross(UP, Z_); G.disk(q + Z_ * .012 * o, X_, UP, Z_, .011 * o, .0090, ACIK * .88, en=1.15, ad="dugum")
    G.hedef.update({"pati": 300, "cep": 800})


if __name__ == "__main__":
    g = sys.argv[1]; os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); G = Kn("ss_denki", g); ss_denki(G); G.yaz("ss_denki", "ozgun"); print("BITTI ss_denki", g)
