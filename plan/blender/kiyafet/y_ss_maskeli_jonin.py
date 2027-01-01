"""ss_maskeli_jonin: Kamen Jōnin — 2026-12-28. Kaynak: Kakashi jōnin hali (refs/anime/kakashi.jpg) + oyundaki tanım ("maskeli lacivert tulum, yeşil yelek,
sol kolda kırmızı bant, siyah eldiven, siyah diz çizmesi"). Eldiven oyunun sargı sisteminden, diz çizmesi ayakkabı sisteminden, yüz maskesi yüz eşyasından.
  - YÜKSEK BOĞAZLI LACİVERT TULUM, kol başında kırmızı girdap; SOL ÜST KOLDA KIRMIZI BANT
  - YEŞİL JŌNİN YELEĞİ: kalın yuvarlak yaka, önde fermuar, göğüste dört dikey PARŞÖMEN CEBİ, belde iki cep, sırtta KIRMIZI GİRDAP
python y_ss_maskeli_jonin.py <m|f>  → _tmp/kiyafet_bl/ozgun/ss_maskeli_jonin_<g>.bin, sonra bitir.sh ss_maskeli_jonin mf"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kanon_k import *
import dar
from y_sansho import sarmal_sdf
from y_ss_esofman_yirtik import uzuv_halka

LAC = R(.120, .150, .260); LACK = R(.070, .085, .160); KIRMIZI = R(.640, .150, .140); YESIL = R(.330, .420, .280); YESILK = R(.200, .270, .170)


def ss_maskeli_jonin(G):
    o, T, j = G.o, G.T, G.j
    dar.tak(G); G.ic(LAC, kol=1.88, yaka=.062)
    W_i = [q for q in T.parca if q["ad"] == "ic"][-1]
    for sd in ("Left", "Right"):
        a_, b_ = j[sd + "UpperArm"], j[sd + "LowerArm"]; p = a_ + (b_ - a_) * .30 + R(Y.YON[sd], .25, 0) * .060 * o
        G.desen(p, .030, sarmal_sdf(), KIRMIZI, ad="girdap", yuzey=(W_i["v"], W_i["f"]), pay=.0016, ayna=(sd == "Right"))
    uzuv_halka(G, W_i, "Left", "kol", .60, .034, KIRMIZI, kal=.0040, yuk=.0012)                    # sol kolda kırmızı bant
    G.pantolon(LAC, G.ay + .020 * o, 0, False, False)
    G.ust("yelek", YESIL, YESILK, (G.kalca - (G.kalca - .020 * o)) / o, "dik", kol=0, gen=.012, dik=.018, kat=.014, bel=True, ucgen=6400)
    W_y = [q for q in T.parca if q["ad"] == "yelek"][-1]; G.yuzey(W_y["v"], W_y["f"], W_y["W"]); G.yz()
    G.atki(YESIL * .96, .036, (), dy=.006)                                                          # kalın yuvarlak yaka
    G.cizgi(np.zeros(30), np.linspace(G.boyun - .020 * o, G.kalca - .018 * o, 30), YESILK, .0045, .0026, "fermuar")
    for a in (-17, -37, 17, 37): G.cep(a, G.belY + .140 * o, .036, .086, YESIL * .94, .010, True)   # parşömen cepleri
    for a in (-30, 30): G.cep(a, G.belY - .020 * o, .060, .046, YESIL * .94, .009, True)
    G.yuzey(W_y["v"], W_y["f"], W_y["W"]); G.yz(); p = G.cevre(np.array([np.pi]), np.array([G.belY + .130 * o]))[0]
    G.desen(p, .070, sarmal_sdf(), KIRMIZI, ad="girdap", yuzey=(W_y["v"], W_y["f"]), pay=.0020)      # sırtta kırmızı girdap
    G.hedef.update({"yelek": 6400, "girdap": 900})


if __name__ == "__main__":
    g = sys.argv[1]; os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); G = Kn("ss_maskeli_jonin", g); ss_maskeli_jonin(G); G.yaz("ss_maskeli_jonin", "ozgun"); print("BITTI ss_maskeli_jonin", g)
