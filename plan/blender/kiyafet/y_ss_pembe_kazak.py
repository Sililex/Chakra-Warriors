"""ss_pembe_kazak: Momo Sētā (yalnız kadın) — 2026-12-28. Kaynak: oyundaki tanım ("gri uzun kollu gömlek üstüne beyaz şeritli pembe kısa kollu kazak,
pembe çizgili gri uzun etek, koyu gri kapri, kahve sandalet"); Hinata yüzü refs/anime/hinata.jpg.
  - GRİ UZUN KOLLU GÖMLEK
  - PEMBE KISA KOLLU KAZAK: kol ağzında, etek ucunda ve göğüste BEYAZ ŞERİT
  - baldıra inen GRİ UZUN ETEK (yanlarda yırtmaç), uca yakın iki PEMBE ÇİZGİ; altında KOYU GRİ KAPRİ
python y_ss_pembe_kazak.py f  → _tmp/kiyafet_bl/ozgun/ss_pembe_kazak_f.bin, sonra bitir.sh ss_pembe_kazak f"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kanon_k import *
import dar
from y_kumo_kunoichi import kat_kes
from y_ss_esofman_yirtik import uzuv_halka

GRI = R(.540, .555, .610); GRIK = R(.280, .290, .330); ETEK = R(.590, .610, .680); ETEKK = R(.410, .430, .500); PEMBE = R(.930, .560, .660); PEMBEK = R(.720, .380, .470)
BEYAZ_ = R(.930, .935, .950)


def ss_pembe_kazak(G):
    o, T, j = G.o, G.T, G.j
    dar.tak(G); G.ic(GRI, kol=1.86, yaka=.022)
    kh = G.ay + .40 * (G.diz - G.ay); G.pantolon(GRIK, kh, 0, False, False); G.ten_bacak(G.ay + .020 * o, kh + .020 * o)
    eh = G.ay + .55 * (G.diz - G.ay)
    hv, hf = kat_kes(G, lambda v: (G.belY + .010 * o) - v[:, 1], "etek", ETEK, ETEKK, (G.kalca - eh) / o, "dik", kol=0, gen=.030, dik=.0, yirt=.36, bel=True, ucgen=7200)
    G.renkle(("etek", "etek_on"), lambda v: np.maximum(.008 * o - np.abs(v[:, 1] - (eh + .040 * o)), .006 * o - np.abs(v[:, 1] - (eh + .070 * o))), PEMBE)   # iki pembe çizgi
    G.v, G.f = hv, hf; G.sirt_pant_sil(eh + .020 * o, ust=G.belY - .020 * o)
    et = G.kalca - .010 * o
    G.ust("kazak", PEMBE, PEMBEK, (G.kalca - et) / o, "dik", kol=.48, kol_gen=.010, gen=.012, dik=.000, kat=.010, bel=False, ucgen=6400)
    G.renkle(("kazak", "kazak_on"), lambda v: np.where(G.kolda(v, "Left") | G.kolda(v, "Right"), -1.0, .016 * o - np.abs(v[:, 1] - (G.belY + .120 * o))), BEYAZ_)   # göğüs şeridi
    W_k = [q for q in T.parca if q["ad"] == "kazak"][-1]
    for sd in ("Left", "Right"): uzuv_halka(G, W_k, sd, "kol", .46, .022, BEYAZ_, kal=.0055, yuk=.0015)
    G.yuzey(W_k["v"], W_k["f"], W_k["W"]); G.halka("bant", et + .012 * o, .022, .0055, BEYAZ_)
    G.hedef.update({"kazak": 6000, "etek": 6400})


if __name__ == "__main__":
    g = sys.argv[1]; os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); G = Kn("ss_pembe_kazak", g); ss_pembe_kazak(G); G.yaz("ss_pembe_kazak", "ozgun"); print("BITTI ss_pembe_kazak", g)
