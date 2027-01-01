"""ss_alti_yol: Rokudō Koromo — 2026-12-28. Kaynak: Asura (refs/anime/asura.jpg) + oyundaki tanım
("yüksek yakalı bileğe inen beyaz cübbe (göğüste 6, sırtta 9 tomoe, geniş lacivert obi, çok geniş kollar), siyah pantolon, siyah bot").
  - BİLEĞE İNEN BEYAZ CÜBBE: çapraz kapanış, çok geniş kollar, yüksek dik yaka; sallanır
  - göğüste iki sütun hâlinde 6, sırtta yay hâlinde 9 siyah TOMOE (kumaşa kesilmiş)
  - GENİŞ LACİVERT OBİ; altında siyah pantolon
python y_ss_alti_yol.py <m|f>  → _tmp/kiyafet_bl/ozgun/ss_alti_yol_<g>.bin, sonra bitir.sh ss_alti_yol mf"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kanon_k import *
import dar, yaka_k
from scipy.spatial import cKDTree

BEYAZ_ = R(.860, .880, .920); BEYAZK = R(.660, .680, .730); LACI = R(.140, .160, .300); SIYAH = R(.100, .100, .110)


def tomoe_sdf():
    """virgül biçimi: yuvarlak baş + incelerek kıvrılan kuyruk (birim karede)"""
    t = np.linspace(0, 1, 40); bx, by = -.30 + .62 * t ** .9, .05 - .95 * t + .25 * t ** 2   # kuyruk ekseni
    C = np.r_[[[0.0, .30]], np.c_[bx, by]]; Rr = np.r_[.48, .34 * (1 - t) ** 1.1 + .03]
    return lambda u, w: (np.sqrt((np.ravel(u)[:, None] - C[None, :, 0]) ** 2 + (np.ravel(w)[:, None] - C[None, :, 1]) ** 2) - Rr[None]).min(1).reshape(np.shape(u))


def ss_alti_yol(G):
    o, T, j = G.o, G.T, G.j
    dar.tak(G); G.alt(SIYAH, SIYAH, kol=0, sargi=None, pa=.10, bol=.006, yaka=.020)
    et = G.ay + .12 * (G.diz - G.ay)
    G.ust("palto", BEYAZ_, BEYAZK, (G.kalca - et) / o, "capraz", kol=1.92, kol_gen=.066, gen=.030, eri=BEYAZ_ * .92, eri_en=.016, biye_en=.0070, vy=1.200, yirt=.30, bel=True, ucgen=8800)
    for p in T.parca:
        if p["ad"] == "palto_on": p["ad"] = "serit"
    G.sirt_pant_sil(et)
    yaka_k.yaka(G, BEYAZ_, BEYAZK, "acilan", h=.100, flare=.028, flare_on=.8, gap0=.14, gap1=.70)   # Asura cübbesi: yüksek, önde hafif devrik
    G.kusak(LACI, aci=0, kat=3, uc=False)
    sdf = tomoe_sdf(); n0 = len(T.parca)
    for ad in ("palto", "serit"):                                                             # tomoe: hangi katın üstündeyse ona kesilir
        W_p = [q for q in T.parca[:n0] if q["ad"] == ad][-1]; G.yuzey(W_p["v"], W_p["f"], W_p["W"]); G.yz(); kd = cKDTree(W_p["v"])
        yer = [(s_ * 31, G.boyun - (.090 + .078 * k) * o, s_) for s_ in (-1, 1) for k in range(3)] + [(180 + a, G.boyun - .150 * o - .050 * o * (1 - np.cos(np.radians(a * 1.4))), 1) for a in np.linspace(-64, 64, 9)]
        for a, y, s_ in yer:
            P = G.cevre(np.radians([a]), [y])
            if not np.isfinite(P).all() or kd.query(P[0])[0] > .010 * o: continue
            G.desen(P[0], .036, sdf, SIYAH, ad="desen", yuzey=(W_p["v"], W_p["f"]), pay=.0040, aci=20 * s_, ayna=(s_ < 0))
    G.hedef.update({"desen": 2400, "serit": 2000, "palto": 8000})


if __name__ == "__main__":
    g = sys.argv[1]; os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); G = Kn("ss_alti_yol", g); ss_alti_yol(G); G.yaz("ss_alti_yol", "ozgun"); print("BITTI ss_alti_yol", g)
