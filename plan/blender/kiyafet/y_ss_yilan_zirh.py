"""ss_yilan_zirh: Hebi Yoroi (yalnız erkek) — 2026-12-28. Kaynak: Mitsuki savaş giysisi (refs/anime/mitsuki.jpg yüz) + oyundaki tanım ("koyu gri üniforma üstüne ayrı
açık gri plakalar: iki göğüs plakası, iki karın bandı, kasığa inen yuvarlak alt plaka, perçinli omuzluklar; koyu eldiven, diz botu"). Eldiven / bot oyunun sisteminden.
  - KOYU GRİ BOĞAZLI ÜNİFORMA (uzun kol, dar pantolon)
  - AYRI AÇIK GRİ PLAKALAR: iki GÖĞÜS PLAKASI, iki KARIN BANDI, kasığa inen YUVARLAK ALT PLAKA; PERÇİNLİ OMUZLUKLAR
python y_ss_yilan_zirh.py m  → _tmp/kiyafet_bl/ozgun/ss_yilan_zirh_m.bin, sonra bitir.sh ss_yilan_zirh m"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kanon_k import *
import dar

KGRI = R(.215, .225, .255); AGRI = R(.700, .715, .740); METAL_ = R(.560, .570, .600)


def kutu_sdf(w, h, r):
    """yuvarlatılmış dikdörtgen (birim boyda yarı genişlik w, yarı yükseklik h, köşe r)"""
    def f(u, v):
        qx, qy = np.abs(u) - (w - r), np.abs(v) - (h - r); return np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - r
    return f


def kalkan_sdf(u, v):
    """üstü düz, altı yuvarlak inen plaka"""
    ust = np.maximum(np.abs(u) - .95, v - .55); alt = np.hypot(u, v + .05) - .95
    return np.minimum(np.maximum(ust, -v - .05), np.maximum(alt, v - .55))


def ss_yilan_zirh(G):
    o, T, j = G.o, G.T, G.j
    dar.tak(G); G.ic(KGRI, kol=1.88, yaka=.050); G.pantolon(KGRI * .95, G.ay + .020 * o, 0, False, False)
    W_i = [q for q in T.parca if q["ad"] == "ic"][-1]; W_p = [q for q in T.parca if q["ad"] == "pant"][-1]
    G.yuzey(W_i["v"], W_i["f"], W_i["W"]); G.dis(G.kalca - .25 * o, True); G._dn = None; G.yz()
    def koy(a, y, boy, sdf, W, ad="plaka"):
        p = G.cevre(np.radians([a]), [y])[0]
        if np.isfinite(p).all():
            e = G.kv, G.kW; G.kv, G.kW = W["v"], W["W"]; G.desen(p, boy, sdf, AGRI, ad=ad, yuzey=(W["v"], W["f"]), pay=.0020, kal=.0055, bol=2); G.kv, G.kW = e
    for a in (-31, 31): koy(a, G.belY + .165 * o, .044, kutu_sdf(.85, .80, .30), W_i)              # iki göğüs plakası
    for y in (G.belY + .062 * o, G.belY + .012 * o): koy(0, y, .070, kutu_sdf(1.40, .26, .14), W_i)  # iki karın bandı
    koy(0, G.kalca - .030 * o, .050, kalkan_sdf, W_p)                                                # kasığa inen yuvarlak alt plaka
    G.omuzluk(AGRI, sekil="yuvarlak", kat=1, boy=.090, genis=.100, kenar=AGRI * .80, cik=.014)       # omuzluklar
    G.hedef.update({"plaka": 1800})


if __name__ == "__main__":
    g = sys.argv[1]; os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); G = Kn("ss_yilan_zirh", g); ss_yilan_zirh(G); G.yaz("ss_yilan_zirh", "ozgun"); print("BITTI ss_yilan_zirh", g)
