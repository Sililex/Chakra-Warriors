"""set_uzushio_hime: Uzushio Hime Shōzoku (yalnız kadın) — animeden (2026-12-28). Kaynak: Mito Uzumaki (refs/kiyafet/mito/Mito.png, Mito_Uzumaki.png, Mito_and_Kyubi.png).
  - BEYAZ UZUN KİMONO: çapraz yaka, bileği aşan geniş kimono kolu, bileğe iner; sallanır
  - yakada DENİZ YEŞİLİ KAT YAKA (V içinde düz şerit)
  - GENİŞ KUŞAK (koyu deniz yeşili), üç kat
python y_uzushio_hime.py f  → _tmp/kiyafet_bl/ozgun/set_uzushio_hime_f.bin, sonra bitir.sh set_uzushio_hime f"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kanon_k import *

BEYAZ_ = R(.920, .920, .925); BEYAZK = R(.760, .770, .790); TEAL = R(.250, .560, .520); OBI = R(.180, .380, .360)


def set_uzushio_hime(G):
    o, T, j = G.o, G.T, G.j
    G.ic(BEYAZ_, kol=0, yaka=.020); G.ten_bacak(G.ay + .02 * o, G.kalca)
    G.ust("kat1", TEAL, TEAL * .75, .040, "capraz", kol=0, gen=.004, eri=TEAL, eri_en=.0160, vy=1.205, bel=True, ucgen=2600)
    et = G.ay + .26 * (G.diz - G.ay)
    G.ust("palto", BEYAZ_, BEYAZK, (G.kalca - et) / o, "capraz", kol=1.95, kol_gen=.048, gen=.034, eri=BEYAZ_ * .95, eri_en=.0140, biye_en=.0070, vy=1.178, yirt=.10, bel=True, ucgen=8000)
    for p in T.parca:
        if p["ad"] == "palto_on": p["ad"] = "serit"
        if p["ad"] == "ten" and p["v"][:, 1].max() < G.kalca + .01 * o: p["ad"], p["_ten"] = "pant", True      # kimononun örttüğü bacak derisi silinsin
    G.sirt_pant_sil(et)
    for p in T.parca:
        if p.pop("_ten", False): p["ad"] = "ten"
    G.kusak(OBI, aci=15, kat=3, uc=False)
    G.hedef.update({"serit": 1800, "palto": 6000, "kat1": 2600})


if __name__ == "__main__":
    g = sys.argv[1]; os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); G = Kn("set_uzushio_hime", g); set_uzushio_hime(G); G.yaz("set_uzushio_hime", "ozgun"); print("BITTI set_uzushio_hime", g)
