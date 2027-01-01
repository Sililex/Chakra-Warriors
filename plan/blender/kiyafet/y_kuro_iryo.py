"""set_kuro_iryo: Kuro İryō Shōzoku (yalnız kadın) — animeden (2026-12-28). Kaynak: Shizune (refs/kiyafet/shizune/Shizune_full.png, Shizune_Infobox.png).
  - SİYAH KİMONO: çapraz yaka, bileğe inen geniş kimono kolu, baldıra iner, önde ve yanda derin yırtmaç (bacak görünür); sallanır
  - yaka boyunca BEYAZ KAT YAKA şeridi; altında koyu file içlik (boyunda görünür)
  - GENİŞ MOR KUŞAK, iki kat
  - altında koyu kısa şort, çıplak bacak
python y_kuro_iryo.py f  → _tmp/kiyafet_bl/ozgun/set_kuro_iryo_f.bin, sonra bitir.sh set_kuro_iryo f"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kanon_k import *
import dar

SIYAH = R(.175, .170, .190); SIYAHK = R(.100, .095, .110); KREM = R(.900, .880, .820); MOR = R(.640, .600, .760); FILE = R(.150, .150, .160)


def set_kuro_iryo(G):
    o, T, j = G.o, G.T, G.j
    G.ic(FILE, kol=0, yaka=.020)
    dar.tak(G); pa_s = G.kalca - .110 * o; G.pantolon(SIYAHK, pa_s, 0, False, False); G.ten_bacak(G.ay + .02 * o, pa_s + .010 * o)
    et = G.ay + .52 * (G.diz - G.ay)
    G.ust("kat1", KREM, KREM * .80, .040, "capraz", kol=0, gen=.004, eri=KREM, eri_en=.0150, vy=1.200, bel=True, ucgen=2600)      # beyaz kat yaka (V içinde düz şerit)
    G.ust("palto", SIYAH, SIYAHK, (G.kalca - et) / o, "capraz", kol=1.90, kol_gen=.040, gen=.046, eri=SIYAH * .85, eri_en=.0140, biye_en=.0070, vy=1.165, yirt=.36, bel=True, ucgen=7800)
    for p in T.parca:
        if p["ad"] == "palto_on": p["ad"] = "serit"
    for p in T.parca:                                                                         # kimononun her yönden örttüğü bacak derisi de silinsin (duruşta baldır kumaştan taşıyordu)
        if p["ad"] == "ten" and p["v"][:, 1].max() < G.kalca: p["ad"], p["_ten"] = "pant", True
    G.sirt_pant_sil(et)
    for p in T.parca:
        if p.pop("_ten", False): p["ad"] = "ten"
    G.kusak(MOR, aci=20, kat=2, uc=False)
    G.hedef.update({"serit": 1600, "palto": 5200, "kat1": 2600})


if __name__ == "__main__":
    g = sys.argv[1]; os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); G = Kn("set_kuro_iryo", g); set_kuro_iryo(G); G.yaz("set_kuro_iryo", "ozgun"); print("BITTI set_kuro_iryo", g)
