"""set_genso: Genso Shōzoku (yalnız kadın) — animeden (2026-12-28). Kaynak: Kurenai (refs/kiyafet/kurenai/Kurenai_full.png, Kurenai_Part_I.png).
  - KIRMIZI iç giysi: dirseğe dek geniş kollar, boyunda kırmızı yaka bandı, göğüste file
  - üstte SARGILARDAN ELBİSE: krem enli bantlar gövdeye çapraz sarılı, koyu kenar çizgileri; uyluğun üstüne iner, önde çapraz yaka
  - belde ince KIRMIZI BEL BANDI; altında sargı şort, bacaklar açık; ön kollar sargılı
python y_genso.py f  → _tmp/kiyafet_bl/ozgun/set_genso_f.bin, sonra bitir.sh set_genso f"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kanon_k import *
import dar
from scipy.spatial import cKDTree

KIRMIZI = R(.620, .150, .170); KIRMIZIK = R(.400, .080, .100); KREM = R(.860, .860, .850); KREMK = R(.660, .660, .660); CIZ = R(.300, .260, .300); FILE = R(.300, .200, .200); BEYAZ_ = R(.920, .915, .900)


def set_genso(G):
    o, T, j = G.o, G.T, G.j
    G.ic(KIRMIZI, kol=1.00, yaka=.030)
    W_i = [q for q in T.parca if q["ad"] == "ic"][-1]; G.yuzey(W_i["v"], W_i["f"], W_i["W"])        # göğüste file
    y0, y1 = G.boyun - .110 * o, G.boyun + .010 * o; yy = np.linspace(y0, y1, 24)
    for k in np.arange(-30, 31, 5.0):
        for s_ in (1, -1): G.cizgi(k + s_ * (yy - y0) / (y1 - y0) * 22, yy, FILE * .5, .0010, .0010, "desen")
    dar.tak(G); pa_s = G.kalca - .190 * o; G.pantolon(BEYAZ_, pa_s, 0, False, False)          # sargı şort
    W_p = [q for q in T.parca if q["ad"] == "pant"][-1]; G.yuzey(W_p["v"], W_p["f"], W_p["W"]); G.yz()
    for y in np.arange(pa_s + .014 * o, G.kalca - .060 * o, .020 * o):
        a = np.arange(-180, 180, 4.0); G.cizgi(a, np.full(len(a), y) + .006 * o * np.sin(np.radians(a) * 2), KREMK, .0014, .0012, "desen")
    G.ten_bacak(G.ay + .040 * o, pa_s + .010 * o)
    G.ten_kol(.95, 1.20); G.kol_sargi(BEYAZ_, t0=1.10, t1=1.95, tur=8)
    et = G.kalca - .120 * o
    G.ust("ust", KREM, KREMK, (G.kalca - et) / o, "capraz", kol=0, gen=.018, kat=.006, eri=KREM * .94, eri_en=.020, biye_en=.0070, vy=1.215, bel=False, ucgen=6400)
    yy = np.linspace(et + .006 * o, G.boyun - .020 * o, 70)                                   # çapraz sarılı bantların kenarları (gövde katı + öndeki bindirme katı)
    for ad in ("ust", "ust_on"):
        W_u = [q for q in T.parca if q["ad"] == ad][-1]; G.yuzey(W_u["v"], W_u["f"], W_u["W"]); G.yz(); kd = cKDTree(W_u["v"])
        for eg, adim in ((1, 28.0), (-1, 90.0)):                                              # ana sarım tek yönde, önde ters bindirme
            for k in np.arange(-180, 180, adim):
                A = k + eg * (yy - et) / (G.boyun - et) * 270; P = G.cevre(np.radians(A), yy); ok = np.isfinite(P).all(1) & (kd.query(np.nan_to_num(P))[0] < .012 * o)
                for r in np.split(np.arange(70), np.flatnonzero(np.diff(ok.astype(int)) != 0) + 1):
                    if ok[r[0]] and len(r) > 5: G.cizgi(A[r], yy[r], CIZ, .0026, .0014, "cizgi")
    G.halka("kusak", G.belY - .010 * o, .016, .0090, KIRMIZI)
    G.hedef.update({"desen": 3000, "cizgi": 3600, "ust": 6000})


if __name__ == "__main__":
    g = sys.argv[1]; os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); G = Kn("set_genso", g); set_genso(G); G.yaz("set_genso", "ozgun"); print("BITTI set_genso", g)
