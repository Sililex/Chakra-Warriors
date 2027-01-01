"""ss_turuncu_esofman: Daidai Ressha (yalnız erkek) — 2026-12-28. Kaynak: Naruto (refs/anime/naruto.jpg: fermuarlı eşofman ceketi, dik yaka, omuzda girdaplı yama)
+ oyundaki tanım ("fermuarı kapalı turuncu-siyah eşofman ceketi (dik yaka, sırtta girdap, omuzda yama), turuncu eşofman altı, siyah bot, sağ bacakta kılıf").
Bot oyunun ayakkabı sisteminden.
  - FERMUARI KAPALI EŞOFMAN CEKETİ: alt gövde TURUNCU, omuzlar / göğüs üstü / üst kol SİYAH; SİYAH DİK YAKA; metal fermuar + beyaz halka çekeceği
  - SIRTTA kırmızı GİRDAP; sol omuzda girdaplı YAMA; kol ağzı siyah
  - TURUNCU EŞOFMAN ALTI (dar), sağ uylukta kılıf
python y_ss_turuncu_esofman.py m  → _tmp/kiyafet_bl/ozgun/ss_turuncu_esofman_m.bin, sonra bitir.sh ss_turuncu_esofman m"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kanon_k import *
import dar, yaka_k
from y_sansho import sarmal_sdf
from y_ss_esofman_yirtik import uzuv_halka

TURUNCU = R(.940, .470, .110); TURUNCUK = R(.700, .300, .060); SIYAH = R(.100, .100, .110); KIRMIZI = R(.720, .140, .110); METAL_ = R(.640, .650, .680)
BEYAZ_ = R(.900, .900, .890); SARGI_ = R(.900, .895, .880); KOMUR_ = R(.150, .150, .160)


def ss_turuncu_esofman(G):
    o, T, j = G.o, G.T, G.j
    dar.tak(G); G.pantolon(TURUNCU * .97, G.ay + .020 * o, 0, False, False); G.kilif(SARGI_, KOMUR_)
    W_p = [q for q in T.parca if q["ad"] == "pant"][-1]
    for sd in ("Left", "Right"): uzuv_halka(G, W_p, sd, "bacak", 1.93, .020, TURUNCUK, kal=.0045, yuk=.0014)   # paça lastiği
    et = G.kalca - .020 * o
    G.ust("ceket", TURUNCU, TURUNCUK, (G.kalca - et) / o, "dik", kol=1.86, kol_gen=.010, gen=.018, dik=.0, kat=.012, ac=(.002, .006), bel=False, ucgen=7000)
    G.renkle(("ceket", "ceket_on", "biye", "eri"), lambda v: v[:, 1] - (G.boyun - .120 * o), SIYAH)                # omuz / göğüs üstü siyah
    W_c = [q for q in T.parca if q["ad"] == "ceket"][-1]
    for sd in ("Left", "Right"): uzuv_halka(G, W_c, sd, "kol", 1.79, .026, SIYAH, kal=.0050, yuk=.0016)   # kol ağzı
    G.yuzey(W_c["v"], W_c["f"], W_c["W"]); G.dis(G.kalca - .25 * o, True); G._dn = None; G.yz()
    G.halka("bel", et + .018 * o, .032, .0050, TURUNCUK)                                              # bel lastiği
    yaka_k.yaka(G, SIYAH, SIYAH * .80, "esofman")                                # siyah dik yaka
    G.yuzey(W_c["v"], W_c["f"], W_c["W"]); G.dis(G.kalca - .25 * o, True); G._dn = None; G.yz()
    G.cizgi(np.zeros(30), np.linspace(G.boyun + .040 * o, et + .010 * o, 30), METAL_, .0065, .0028, "fermuar")   # fermuar
    p = G.cevre(np.radians([0.0]), [G.boyun - .030 * o])[0]
    if np.isfinite(p).all():
        X_, Z_ = G.yon(0.0); G.tel(np.array([p + Z_ * .010 * o + (X_ * np.cos(a) + UP * np.sin(a)) * .009 * o for a in np.linspace(0, 2 * np.pi, 20, endpoint=False)]), .0022 * o, BEYAZ_, "cekece", True)
    p = G.cevre(np.array([np.pi]), np.array([G.belY + .090 * o]))[0]
    if np.isfinite(p).all(): G.desen(p, .085, sarmal_sdf(), KIRMIZI, ad="girdap", yuzey=(W_c["v"], W_c["f"]), pay=.0020)   # sırtta girdap
    sL = Y.YON["Left"]; a_, b_ = j["LeftUpperArm"], j["LeftLowerArm"]; c = a_ + (b_ - a_) * .32; d = nrm(R(sL, .15, .10))
    t = K.Yuzey(W_c["v"], W_c["f"]).isin((c + d * .12 * o)[None], (-d)[None], .2)[0][0]
    if np.isfinite(t):
        q = c + d * (.12 * o - t); G.desen(q, .030, lambda u, w: np.hypot(u, w) - .95, BEYAZ_ * .92, ad="yama", yuzey=(W_c["v"], W_c["f"]), pay=.0018, kal=.0030)
        W_y = [x for x in T.parca if x["ad"] == "yama"]
        if W_y: G.desen(q + d * .003 * o, .022, sarmal_sdf(), KIRMIZI, ad="girdap", yuzey=(W_y[-1]["v"], W_y[-1]["f"]), pay=.0012)   # omuzda girdaplı yama
    G.hedef.update({"ceket": 6400, "girdap": 900})


if __name__ == "__main__":
    g = sys.argv[1]; os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); G = Kn("ss_turuncu_esofman", g); ss_turuncu_esofman(G); G.yaz("ss_turuncu_esofman", "ozgun"); print("BITTI ss_turuncu_esofman", g)
