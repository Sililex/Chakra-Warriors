"""ss_savas_reisi2: Shura Koromo — 2026-12-28. Kaynak: Madara On Kuyruk taşıyıcısı hali (refs/anime/madara.jpg yüz) + oyundaki tanım ("yüksek yakalı bileğe inen
beyaz cübbe (siyah magatama dizileri), siyah pantolon").
  - BİLEĞE İNEN BEYAZ CÜBBE, önde ince açıklık, uzun kol; ÇOK YÜKSEK YAKA (içi kızıl)
  - SİYAH MAGATAMA DİZİLERİ: yakanın altında omuzdan omuza dokuzlu dizi, etek ucunda çepeçevre dizi, kol ağzında halka dizi
  - SİYAH İÇLİK + SİYAH PANTOLON
python y_ss_savas_reisi2.py <m|f>  → _tmp/kiyafet_bl/ozgun/ss_savas_reisi2_<g>.bin, sonra bitir.sh ss_savas_reisi2 mf"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kanon_k import *
import dar, yaka_k
from y_ss_alti_yol import tomoe_sdf

BEYAZ_ = R(.880, .885, .900); BEYAZK = R(.680, .690, .720); SIYAH = R(.090, .088, .100); KIZIL = R(.520, .110, .110)


def ss_savas_reisi2(G):
    o, T, j = G.o, G.T, G.j
    dar.tak(G); G.ic(SIYAH, kol=1.86, yaka=.030); G.pantolon(SIYAH, G.ay + .020 * o, 0, False, False)
    et = G.ay + .060 * o
    G.ust("cubbe", BEYAZ_, BEYAZK, (G.kalca - et) / o, "dik", kol=1.84, kol_gen=.030, gen=.050, dik=.010, ac=(.003, .014), eri=BEYAZ_ * .94, eri_en=.008, biye_en=.0040, yirt=.0, bel=False, ucgen=8000)
    G.sirt_pant_sil(et)
    yaka_k.yaka(G, BEYAZ_, KIZIL, "acilan")                                  # yüksek yaka, içi kızıl
    W_c = [q for q in T.parca if q["ad"] == "cubbe"][-1]; sdf = tomoe_sdf()
    G.yuzey(W_c["v"], W_c["f"], W_c["W"]); G.dis(G.ay - .010 * o, True); G._dn = (len(G.carp), id(G.carp[-1][0]))
    for a in np.arange(-180, 180, 24.0):                                                             # etek ucunda çepeçevre dizi
        p = G.cevre(np.radians([a]), [et + .070 * o])[0]
        if np.isfinite(p).all(): G.desen(p, .025, sdf, SIYAH, ad="magatama", yuzey=(W_c["v"], W_c["f"]), pay=.0012, aci=0, ayna=False, bol=3)
    G.dis(G.kalca - .25 * o, True); G._dn = None; G.yz()
    for a in np.linspace(-84, 84, 9):                                                                 # yaka altında dokuzlu dizi
        p = G.cevre(np.radians([a]), [G.boyun - .085 * o - .012 * o * abs(a) / 84])[0]
        if np.isfinite(p).all(): G.desen(p, .020, sdf, SIYAH, ad="magatama", yuzey=(W_c["v"], W_c["f"]), pay=.0012, aci=0, ayna=False, bol=3)
    for sd in ("Left", "Right"):                                                                     # kol ağzında dizi
        a_, b_ = j[sd + "LowerArm"], j[sd + "Hand"]; c = a_ + (b_ - a_) * .72; ax = nrm(b_ - a_); up = nrm(UP - ax * (UP @ ax)); sg = np.cross(ax, up)
        for k in range(6):
            ang = k * np.pi / 3; d = up * np.cos(ang) + sg * np.sin(ang); t = K.Yuzey(W_c["v"], W_c["f"]).isin((c + d * .12 * o)[None], (-d)[None], .2)[0][0]
            if np.isfinite(t): G.desen(c + d * (.12 * o - t), .016, sdf, SIYAH, ad="magatama", yuzey=(W_c["v"], W_c["f"]), pay=.0012, aci=0, ayna=False)
    G.hedef.update({"cubbe": 7000})


if __name__ == "__main__":
    g = sys.argv[1]; os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); G = Kn("ss_savas_reisi2", g); ss_savas_reisi2(G); G.yaz("ss_savas_reisi2", "ozgun"); print("BITTI ss_savas_reisi2", g)
