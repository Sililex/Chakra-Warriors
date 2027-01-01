"""set_awa: Awa Shōzoku — animeden (2026-12-28). Kaynak: Utakata (refs/kiyafet/utakata/Utakata_full.png, Utakata.png, Kiri_Utakata.PNG).
  - AÇIK MAVİ UZUN GİYSİ: önü açık, bileğe dek geniş sarkık kollar, ayak bileğine iner; sallanır
  - bütün ön kenar boyunca ENLİ KOYU MAVİ (çivit) yaka şeridi
  - göğüs açık; altında koyu iç giysi (göğsün altından başlar) ve koyu pantolon, önde aralıkta görünür
  - belde TURUNCU ENLİ KUŞAK, yandan bağlı, uzun sarkan uçlar; kol ağzında turuncu bağ şeritleri
python y_awa.py <m|f>  → _tmp/kiyafet_bl/ozgun/set_awa_<g>.bin, sonra bitir.sh set_awa mf"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kanon_k import *
import dar
from scipy.spatial import cKDTree

MAVI = R(.470, .660, .830); MAVIK = R(.300, .430, .600); CIVIT = R(.200, .220, .480); SIYAH = R(.140, .140, .155); SIYAHK = R(.090, .090, .100); TURUNCU = R(.900, .420, .100)


def set_awa(G):
    o, T, j = G.o, G.T, G.j
    dar.tak(G); G.pantolon(SIYAH, G.ay + .004 * o, 0, False, False); G.ten_gogus(G.belY + .040 * o)       # açık göğüs derisi
    G.ust("kat1", SIYAH, SIYAHK, (G.kalca - (G.kalca - .080 * o)) / o, "acik", kol=0, gen=.004, ac=(.010, .046), bel=True, ucgen=3200)
    et = G.ay + .10 * (G.diz - G.ay)
    G.ust("palto", MAVI, MAVIK, (G.kalca - et) / o, "acik", kol=1.94, kol_gen=.058, gen=.034, ac=(.032, .060), eri=CIVIT, eri_en=.030, biye_en=.0080, yirt=.0, bel=True, ucgen=8800)
    for p in T.parca:                                                                         # uzun giysinin örttüğü bacak derisi kalmasın
        if p["ad"] == "ten" and p["v"][:, 1].max() < G.kalca: p["ad"], p["_ten"] = "pant", True
    G.sirt_pant_sil(et)
    for p in T.parca:
        if p.pop("_ten", False): p["ad"] = "ten"
    G.kusak(TURUNCU, aci=35, kat=2, uc=True)
    W_p = [q for q in T.parca if q["ad"] == "palto"][-1]; G.yuzey(W_p["v"], W_p["f"], W_p["W"])   # kol dikişinde turuncu bağ şeritleri
    for sd in ("Left", "Right"):
        a_, b_ = j[sd + "UpperArm"], j[sd + "Hand"]
        for t in (.40, .62, .84):
            c = a_ + (b_ - a_) * t; d = W_p["v"] - c; i = np.argmin(np.where(d[:, 1] > 0, np.inf, np.linalg.norm(d, axis=1) + 4 * np.abs(d[:, 2])))
            p0 = W_p["v"][i]; seg = np.array([p0 + (b_ - a_) * u * .045 / np.linalg.norm(b_ - a_) for u in np.linspace(-1, 1, 8)])
            n_ = np.array([0, -1, 0]); G.giy("serit", *Y.serit(K.Yuzey(W_p["v"], W_p["f"]), seg, .0055 * o, .0022, False, yum=1.0)[:2], TURUNCU)
    G.hedef.update({"serit": 900, "palto": 7000, "kat1": 2400})


if __name__ == "__main__":
    g = sys.argv[1]; os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); G = Kn("set_awa", g); set_awa(G); G.yaz("set_awa", "ozgun"); print("BITTI set_awa", g)
