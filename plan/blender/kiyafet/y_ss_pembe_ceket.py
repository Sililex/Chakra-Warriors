"""ss_pembe_ceket: Momo Uwagi (yalnız kadın) — 2026-12-28. Kaynak: oyundaki tanım ("beyaz uzun kollu gömlek üstüne pembe kısa kapüşonlu
(ponponlu ipler, lavanta iç bant), kapaklı haki şort, mor açık burunlu diz çizmesi"); Hinata yüzü refs/anime/hinata.jpg.
  - BEYAZ UZUN KOLLU GÖMLEK
  - belde biten PEMBE KISA KAPÜŞONLU: dirsek üstü kol, kol ağzı ve etek ucunda LAVANTA BANT, boyunda PONPONLU İKİ İP, sırtta kapüşon
  - KAPAKLI HAKİ ŞORT (yanlarda kapaklı cep), MOR DİZ ÇİZMESİ
python y_ss_pembe_ceket.py f  → _tmp/kiyafet_bl/ozgun/ss_pembe_ceket_f.bin, sonra bitir.sh ss_pembe_ceket f"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kanon_k import *
import dar
from y_ss_kimono_etek import corap
from y_ss_esofman_yirtik import uzuv_halka
from y_ss_seytan import kapuson

BEYAZ_ = R(.930, .940, .960); PEMBE = R(.940, .600, .700); PEMBEK = R(.740, .400, .500); LAV = R(.700, .640, .860); HAKI = R(.600, .560, .400); HAKIK = R(.420, .390, .270)
MOR = R(.420, .260, .520)


def ss_pembe_ceket(G):
    o, T, j = G.o, G.T, G.j
    dar.tak(G); G.ic(BEYAZ_, kol=1.86, yaka=.024)
    hem = G.kalca - .100 * o; G.pantolon(HAKI, hem, 0, False, False)
    corap(G, MOR, G.ay - .005 * o, G.diz + .020 * o, pay=.0100); G.ten_bacak(G.diz + .010 * o, hem + .015 * o)
    for a in (-82, 82): G.cep(a, G.kalca - .050 * o, .056, .050, HAKI * .94, .008, True)               # kapaklı yan cep
    et = G.belY - .020 * o
    G.ust("hoodie", PEMBE, PEMBEK, (G.kalca - et) / o, "dik", kol=.86, kol_gen=.014, gen=.016, dik=.004, kat=.010, bel=False, ucgen=6400)
    W_k = [q for q in T.parca if q["ad"] == "hoodie"][-1]
    for sd in ("Left", "Right"): uzuv_halka(G, W_k, sd, "kol", .82, .026, LAV, kal=.0058, yuk=.0016)              # lavanta kol bandı
    G.yuzey(W_k["v"], W_k["f"], W_k["W"]); G.yz()
    G.halka("bant", et + .016 * o, .026, .0058, LAV)                                               # lavanta etek bandı
    G.dis(G.kalca - .25 * o, True); G._dn = None; G.yz()
    e = G.kv, G.kW; G.kv, G.kW = W_k["v"], W_k["W"]
    for sx in (-1, 1):                                                                             # ponponlu ipler
        yy = np.linspace(G.boyun - .016 * o, G.boyun - .130 * o, 10); P = G.cevre(np.radians(sx * (14.0 + 4.0 * np.linspace(0, 1, 10))), yy)   # ip kumaşın üstünden iner (göğüs içinde kalıyordu)
        if np.isfinite(P).all():
            P = P + nrm(np.c_[P[:, 0], 0 * P[:, 0], P[:, 2] - j["Neck"][2] * .5]) * .006 * o; G.tel(P, .0030 * o, BEYAZ_, ad="ip")
            r = .0125 * o; G.giy("ponpon", *Y.kutu(P[-1] + R(0, -r, .002 * o), R(1, 0, 0), UP, R(0, 0, 1), r, r, r, r * .98), BEYAZ_)
    G.kv, G.kW = e
    kapuson(G, W_k, PEMBE * .96)
    G.hedef.update({"hoodie": 5600, "ip": 260, "ponpon": 200})


if __name__ == "__main__":
    g = sys.argv[1]; os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); G = Kn("ss_pembe_ceket", g); ss_pembe_ceket(G); G.yaz("ss_pembe_ceket", "ozgun"); print("BITTI ss_pembe_ceket", g)
