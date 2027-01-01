"""set_yogan: Yōgan Shōzoku — animeden (2026-12-28). Kaynak: Rōshi (refs/kiyafet/roshi/Roshi_OL.png, Roshi_design.png, Roshi.png).
  - EFLATUN uzun kollu tunik, uyluğun ortasına iner; yakada koyu şerit, içte FİLE göğüs
  - göğüste zeytin-kahve DERİ ZIRH (ön + arka levha, omuz askılı)
  - belde KOYU KUŞAK; iki yanda sarkan KALIN DERİ KALÇA LEVHALARI (üç sıra, bağcıklı)
  - eflatun pantolon (yalnız hafif pay), dize dek koyu gri baldırlık; önkolda koyu gri kolluk
python y_yogan.py <m|f>  → _tmp/kiyafet_bl/ozgun/set_yogan_<g>.bin, sonra bitir.sh set_yogan mf"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kanon_k import *
import dar
from y_kumo_kunoichi import konc

EFL = R(.560, .220, .400); EFLK = R(.360, .120, .250); DERI = R(.400, .340, .210); DERIK = R(.260, .215, .130); KOYU = R(.200, .200, .215); FILE = R(.250, .240, .220); BAG = R(.560, .300, .330)


def set_yogan(G):
    o, T, j = G.o, G.T, G.j
    dar.tak(G); G.alt(FILE, EFL * .96, kol=0, sargi=KOYU, pa=.70, bol=.007, yaka=.030)
    G.ayak = None; konc(G, KOYU, G.ay - .005 * o, G.diz - .015 * o, centik=.024)
    W_i = [q for q in T.parca if q["ad"] == "ic"][-1]; G.yuzey(W_i["v"], W_i["f"], W_i["W"])        # file göğüs: çapraz ağ çizgileri
    y0, y1 = G.boyun - .085 * o, G.boyun + .040 * o; yy = np.linspace(y0, y1, 24)
    for k in np.arange(-36, 37, 6.0):
        for s_ in (1, -1): G.cizgi(k + s_ * (yy - y0) / (y1 - y0) * 26, yy, FILE * .45, .0010, .0010, "desen")
    et = G.kalca - .150 * o
    G.ust("ust", EFL, EFLK, (G.kalca - et) / o, "capraz", kol=1.92, kol_gen=.020, gen=.024, eri=KOYU, eri_en=.0150, biye_en=.0070, vy=1.270, bel=True, ucgen=6400)
    for p in T.parca:
        if p["ad"] == "palto_on": p["ad"] = "serit"
    G.zirh(DERI, ust=.16, alt=.010, lam=0, kenar=DERIK, yaka=.10)
    G.kusak(KOYU, aci=0, kat=2, uc=False)
    n0 = len(T.parca); G.kalca_levha(DERI, acilar=(-90, 90), boy=.250, en=.130, lam=3, kenar=DERIK, uc_renk=DERIK)
    for p in T.parca[n0:]:                                                                    # kalın deri: tunik eteğinin üstünde dursun (delmesin)
        d = p["v"] * [1, 0, 1] - [0, 0, j["Neck"][2] * .5]; d[:, 1] = 0; t_ = np.clip((G.belY - .030 * o - p["v"][:, 1]) / (.10 * o), 0, 1); p["v"] = p["v"] + nrm(d) * (.020 * o * t_)[:, None]
    G.kolluk(KOYU, 1.62, 1.95, (), pay=.0090)
    G.hedef.update({"desen": 2400, "serit": 1400})


if __name__ == "__main__":
    g = sys.argv[1]; os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); G = Kn("set_yogan", g); set_yogan(G); G.yaz("set_yogan", "ozgun"); print("BITTI set_yogan", g)
