"""ss_hime_hakama: Hime Hakama (yalnız kadın) — 2026-12-28. Kaynak: oyundaki tanım (Hanabi; refs/anime/hanabi.jpg yalnız yüz)
("çok geniş kollu iki tonlu turuncu kimono, önde soluk sarı kuşak ve fiyonk, kırmızı hakama, kırmızı zōri").
  - İKİ TONLU TURUNCU KİMONO: gövde açık turuncu, ÇOK GENİŞ KOLLAR koyu turuncu, krem yaka
  - kimonoyu içine alan bileğe inen KIRMIZI HAKAMA (önü çapraz, yanları yırtmaçlı)
  - göğüs altında SOLUK SARI KUŞAK, önde FİYONK
python y_ss_hime_hakama.py f  → _tmp/kiyafet_bl/ozgun/ss_hime_hakama_f.bin, sonra bitir.sh ss_hime_hakama f"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kanon_k import *
import dar
from y_kumo_kunoichi import kat_kes
from y_ss_kimono_etek import fiyonk

TURUNCU = R(.960, .600, .300); TURUNCUK = R(.780, .400, .160); TURUNCU2 = R(.860, .380, .120); KREM = R(.940, .900, .800); KIRMIZI = R(.640, .110, .130); KIRMIZIK = R(.440, .070, .090)
SARI = R(.960, .900, .600); SIYAH = R(.120, .110, .120)


def ss_hime_hakama(G):
    o, T, j = G.o, G.T, G.j
    dar.tak(G); G.ten_bacak(G.ay + .020 * o, G.kalca - .060 * o); G.ten_kol(1.74, 1.99); G.ten_gogus(G.belY + .060 * o)
    et_k = G.kalca - .100 * o
    G.ust("kimono", TURUNCU, TURUNCUK, (G.kalca - et_k) / o, "capraz", kol=1.84, kol_gen=.062, gen=.020, kat=.010, vy=G.boyun - .160 * o, eri=KREM, eri_en=.020, biye_en=.0060, bel=True, ucgen=7000)
    G.renkle(("kimono", "kimono_on"), lambda v: np.where(np.max([G.kolda(v, sd) & (v[:, 0] * y_ > .15 * o) for sd, y_ in Y.YON.items()], 0), 1.0, -1.0), TURUNCU2)   # koyu turuncu kollar
    et_h = G.ay + .080 * (G.diz - G.ay)
    hv, hf = kat_kes(G, lambda v: (G.belY + .030 * o) - v[:, 1], "hkm", KIRMIZI, KIRMIZI * .93, (G.kalca - et_h) / o, "capraz", kol=0, gen=.036, kat=.012, vy=G.belY + .040 * o, eri=KIRMIZI * 1.10, eri_en=.010, yirt=.26, bel=True, ucgen=7600)
    for q in T.parca:                                                                          # hakamanın her yönden örttüğü bacak derisi silinir (dizin arkasından taşıyordu)
        if q["ad"] == "ten": q["ad"] = "pant"
    G.v, G.f = hv, hf; G.sirt_pant_sil(et_h + .020 * o, ust=G.kalca - .060 * o)
    for q in T.parca:
        if q["ad"] == "pant": q["ad"] = "ten"
    W_h = [q for q in T.parca if q["ad"] == "kimono"][-1]; G.yuzey(W_h["v"], W_h["f"], W_h["W"])                 # kuşak kimononun üstüne (hakamanın üst kenarının üstü)
    P, N = G.halka("kusak", G.belY + .045 * o, .046, .0110, SARI)
    p, X_, Z_ = G._yer(P, N, 0); e = G.kv, G.kW; G.kv, G.kW = W_h["v"], W_h["W"]
    fiyonk(G, p + Z_ * .008 * o, X_, Z_, SARI * .96, L=.070, en=.040, uc_boy=.090); G.kv, G.kW = e
    G.hedef.update({"kimono": 7000, "hkm": 7000, "fiyonk": 1400})


if __name__ == "__main__":
    g = sys.argv[1]; os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); G = Kn("ss_hime_hakama", g); ss_hime_hakama(G); G.yaz("ss_hime_hakama", "ozgun"); print("BITTI ss_hime_hakama", g)
