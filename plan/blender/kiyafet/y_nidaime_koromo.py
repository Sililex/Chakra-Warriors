"""set_nidaime_koromo: Nidaime Koromo — animeden (2026-12-28). Kaynak: Nidaime Mizukage Gengetsu (refs/kiyafet/gengetsu/Second_Mizukage-Full.png,
Gengetsu_Hōzuki.png).
  - AÇIK GRİ İNCE ÇİZGİLİ UZUN CÜBBE: baldıra iner, bileğe geniş kol, belin altından önü kavisle açılır (içi ten rengi astar); sallanır
  - KOCAMAN DİK YAKA: başın arkasına yükselir, önü açık, içi ten rengi
  - belde geniş KOYU KUŞAK
  - koyu yeşil boğazlı içlik + pantolon (bedene oturur, dar.py), bileğe koyu kahve deri konç
python y_nidaime_koromo.py <m|f>  → _tmp/kiyafet_bl/ozgun/set_nidaime_koromo_<g>.bin, sonra bitir.sh set_nidaime_koromo mf"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kanon_k import *
import dar, yaka_k
from scipy.spatial import cKDTree
from y_kumo_kunoichi import konc, kat_kes

GRI = R(.660, .690, .740); CIZ = R(.380, .390, .410); ASTAR = R(.640, .520, .420); YESIL = R(.130, .220, .170); KOYU = R(.200, .205, .215); KAHVE = R(.290, .220, .170)


def set_nidaime_koromo(G):
    o, T, j = G.o, G.T, G.j; zc = j["Hips"][2]
    pa = .45; dar.tak(G); G.alt(YESIL, YESIL * .9, kol=1.88, sargi=KAHVE, pa=pa, bol=0, yaka=.070); G.ayak = None
    konc(G, KAHVE, G.ay - .005 * o, G.ay + (pa + .04) * (G.diz - G.ay), centik=0.0)
    et = G.ay + .40 * (G.diz - G.ay); b0 = G.belY - .030 * o
    def kavis(v):                                                                             # belin altında önü kavisle açılır: ön ortadan etek ucuna genişleyen yay
        w = .190 * o * np.clip((b0 - v[:, 1]) / (b0 - et), 0, 1) ** .75; return np.maximum(np.abs(v[:, 0]) - w, -(v[:, 2] - zc - .02 * o))
    pv, pf = kat_kes(G, kavis, "palto", GRI, ASTAR, (G.kalca - et) / o, "acik", kol=1.92, kol_gen=.040, gen=.034, ac=(.004, .060), eri=GRI * .92, eri_en=.0110, biye_en=.0070, bel=True, ucgen=8000)
    G.sirt_pant_sil(et)
    W_p = [q for q in T.parca if q["ad"] == "palto"][-1]; G.yuzey(W_p["v"], W_p["f"], W_p["W"]); Yp = K.Yuzey(pv, pf)
    for q, kap in Y.kesit(pv, pf, kavis(pv)):                                                 # kavisli ön kenara astar renginde kıvrık kenar
        if len(q) > 12 and np.ptp(q[:, 1]) > .05 * o: q = Y.yumusat(Y.yeniden(q, max(40, int(np.linalg.norm(np.diff(q, axis=0), axis=1).sum() / .006)), kap), 8, kap); vv, ff, _ = Y.serit(Yp, q, .0080 * o, .0070, kap, yum=3.0); G.giy("eri", vv, ff, ASTAR)
    kd = cKDTree(pv); G.yz()
    for a in np.arange(-180, 180, 9.0):                                                       # ince dikey çizgiler: yalnız cübbenin bulunduğu yerde (açıklıkta değil)
        yy = np.linspace(et + .010 * o, G.boyun - .010 * o, 70); P = G.cevre(np.full(70, np.radians(a)), yy); ok = np.isfinite(P).all(1) & (kd.query(np.nan_to_num(P))[0] < .012 * o) & (kavis(np.nan_to_num(P)) > .006 * o)
        for r in np.split(np.arange(70), np.flatnonzero(np.diff(ok.astype(int)) != 0) + 1):
            if ok[r[0]] and len(r) > 4: G.cizgi(np.full(len(r), a), yy[r], CIZ, .0016, .0012, "desen")
    yaka_k.yaka(G, GRI, ASTAR, "otsutsuki", h=.150, pay=.024, flare=.040, flare_on=.9, gap0=.28, gap1=.85, egim=-.012)   # Gengetsu: başın arkasına çıkan çok uzun yaka, önü açık
    G.halka("kusak", G.belY + .005 * o, .080, .0140, KOYU)
    G.hedef.update({"desen": 4000, "eri": 700, "palto": 7000})


if __name__ == "__main__":
    g = sys.argv[1]; os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); G = Kn("set_nidaime_koromo", g); set_nidaime_koromo(G); G.yaz("set_nidaime_koromo", "ozgun"); print("BITTI set_nidaime_koromo", g)
