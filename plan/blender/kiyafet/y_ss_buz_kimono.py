"""ss_buz_kimono: Hyōsetsu Kimono — 2026-12-28. Kaynak: Haku (refs/anime/haku.jpg) + oyundaki tanım
("çizgili koyu dik yaka tulum üstüne beyaz yaka bandı ve kol ağzı olan mavi kısa kimono, kahve obi, çizgili koyu hakama, gri geta").
  - boyuna ÇİZGİLİ KOYU DİK YAKA TULUM (uzun kol, kimonodan görünür)
  - mavi-yeşil KISA KİMONO: dirseğe inen geniş kol, krem YAKA BANDI ve KOL AĞZI
  - geniş KAHVE OBİ, sırttan bileğe sarkan uzun kuşak ucu (püsküllü)
  - baldıra inen ÇİZGİLİ KOYU HAKAMA (önü çapraz, yanları yırtmaçlı)
kusak_kuyruk(): obiden sarkan uzun kuşak ucu; başka setler de kullanır.
python y_ss_buz_kimono.py <m|f>  → _tmp/kiyafet_bl/ozgun/ss_buz_kimono_<g>.bin, sonra bitir.sh ss_buz_kimono mf"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kanon_k import *
import dar
from y_kumo_kunoichi import kat_kes
from y_ss_esofman_yirtik import uzuv_halka
from y_shugonin import parca_kes
import types

KOYU = R(.250, .200, .150); KOYUC = R(.170, .130, .095); MAVI = R(.100, .420, .420); MAVIK = R(.060, .260, .270); KREM = R(.880, .850, .720)
KAHVE = R(.440, .380, .200); HAKAMA = R(.380, .360, .250); HAKAMAC = R(.270, .255, .175)


def kusak_kuyruk(G, P, N, aci, renk, boy=.70, en=.070, kal=.0040, n=34):
    """obinin aci açısından aşağı sarkan uzun kuşak ucu; ucu püsküllü"""
    o = G.o; p, X_, Z_ = G._yer(P, N, aci); u = np.linspace(0, 1, n)
    C = p + Z_[None] * (.012 + .030 * u)[:, None] * o - UP[None] * (u * boy * o)[:, None] + X_[None] * (.020 * np.sin(u * 2.2))[:, None] * o
    Gd = np.stack([C + X_[None] * (q * en * o * (1 - .15 * u))[:, None] for q in np.linspace(-.5, .5, 6)], 1); vv, ff = Y.levha(Gd, kal); G.giy("kuyruk", vv, ff, renk)
    for q in np.linspace(-.45, .45, 9):                                                         # püskül
        a = C[-1] + X_ * q * en * o * .85; b = a - UP * .050 * o + Z_ * .006 * o; G.tel(np.linspace(a, b, 6), .0018 * o, renk * .85, ad="puskul")


def ss_buz_kimono(G):
    o, T, j = G.o, G.T, G.j
    dar.tak(G); G.alt(KOYU, KOYU, kol=1.92, sargi=None, pa=.10, bol=.000, yaka=.052)
    G.cizgile(("ic",), KOYUC, n=44, oran=.34, kol_n=14, kol_oran=.34)
    et_h = G.ay + .300 * (G.diz - G.ay)
    hv, hf = kat_kes(G, lambda v: (G.belY + .010 * o) - v[:, 1], "hkm", HAKAMA, HAKAMA * .93, (G.kalca - et_h) / o, "capraz", kol=0, gen=.038, kat=.012, vy=G.belY + .020 * o, eri=HAKAMA * 1.08, eri_en=.010, yirt=.26, bel=True, ucgen=7600)
    yk = et_h + .34 * (G.belY - et_h)                                                         # yırtmacın üstünde hakama her yönden örter: oradaki pantolon silinir (koşarken leke gibi taşıyordu)
    parca_kes(types.SimpleNamespace(parca=[q for q in T.parca if q["ad"] == "pant"]), 0, lambda v: np.where((v[:, 1] > yk) & (v[:, 1] < G.belY - .030 * o), -1.0, 1.0))
    G.cizgile(("hkm",), HAKAMAC, n=22, oran=.16)
    et = G.kalca - .120 * o
    G.ust("kimono", MAVI, MAVIK, (G.kalca - et) / o, "capraz", kol=.86, kol_gen=.032, gen=.024, kat=.010, vy=G.boyun - .170 * o, eri=KREM, eri_en=.024, biye_en=.0070, bel=True, ucgen=6400)
    W_k = [q for q in T.parca if q["ad"] == "kimono"][-1]
    for sd in ("Left", "Right"): uzuv_halka(G, W_k, sd, "kol", .76, .034, KREM, kal=.0050, yuk=.0015)       # krem kol ağzı
    G.yuzey(W_k["v"], W_k["f"], W_k["W"]); G.kusak(KAHVE, aci=160, kat=3, uc=False)
    e = G.kv, G.kW; G.kv, G.kW = W_k["v"], W_k["W"]; kusak_kuyruk(G, G.bP, G.bN, 160, KAHVE * .94); G.kv, G.kW = e
    G.hedef.update({"kimono": 6400, "hkm": 7000, "kuyruk": 1000, "puskul": 300})


if __name__ == "__main__":
    g = sys.argv[1]; os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); G = Kn("ss_buz_kimono", g); ss_buz_kimono(G); G.yaz("ss_buz_kimono", "ozgun"); print("BITTI ss_buz_kimono", g)
