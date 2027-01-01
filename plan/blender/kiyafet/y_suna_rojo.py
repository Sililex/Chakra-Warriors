"""set_suna_rojo: Suna Rōjo Shōzoku (yalnız kadın) — animeden (2026-12-28). Kaynak: Chiyo (refs/kiyafet/chiyo/Chiyo.png, Chiyo_as_a_young_woman.PNG).
  - UZUN GRİ GİYSİ: çapraz yaka, bileğe geniş kol, baldıra iner, yanda yırtmaç; sallanır
  - boynu ve omuzları saran KALIN KREM ÖRTÜ: iki kat kalın sarım + omuzlara dökülen kıvrımlı örtü
  - koyu gri-mavi kuşak; altında koyu pantolon (bedene oturur, dar.py), bilekte sargı
python y_suna_rojo.py f  → _tmp/kiyafet_bl/ozgun/set_suna_rojo_f.bin, sonra bitir.sh set_suna_rojo f"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kanon_k import *
import dar

GRI = R(.520, .520, .560); GRIK = R(.340, .340, .380); KREM = R(.880, .860, .820); KUSAK = R(.260, .280, .340); PANT = R(.220, .220, .240); SARGI_ = R(.820, .815, .800)


def set_suna_rojo(G):
    o, T, j = G.o, G.T, G.j
    dar.tak(G); G.alt(GRIK, PANT, kol=0, sargi=SARGI_, pa=.26, bol=0, yaka=.020)
    et = G.ay + .45 * (G.diz - G.ay)
    G.ust("palto", GRI, GRIK, (G.kalca - et) / o, "capraz", kol=1.90, kol_gen=.040, gen=.030, eri=GRI * .90, eri_en=.0130, biye_en=.0070, vy=1.170, yirt=.30, bel=True, ucgen=7600)
    for p in T.parca:
        if p["ad"] == "palto_on": p["ad"] = "serit"
    G.sirt_pant_sil(et)
    G.kusak(KUSAK, aci=20, kat=2, uc=False)
    G.omuz_ortu(KREM * .97, on=.130, ark=.150, kol=.44, dalga=.018, kenar=KREM * .84, rulo=False)
    G.atki(KREM * .95, kalin=.034, uc=(), dy=-.012); G.atki(KREM, kalin=.036, uc=(), dy=.016)
    G.hedef.update({"serit": 1600, "palto": 5600})


if __name__ == "__main__":
    g = sys.argv[1]; os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); G = Kn("set_suna_rojo", g); set_suna_rojo(G); G.yaz("set_suna_rojo", "ozgun"); print("BITTI set_suna_rojo", g)
