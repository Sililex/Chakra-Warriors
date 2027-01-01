"""ss_kizil_kayis: Akaobi Shōzoku (yalnız erkek) — 2026-12-28. Kaynak: Koji Kashin (refs/anime/koji_kashin.jpg: koyu dik yaka, altında kızıl) + oyundaki tanım
("bele inen kapalı bordo ceket (koyu dik yaka, yan kapanma, üç gümüş tokalı kayış, üst kolda üç gri bant), koyu gri kolluk; bordo kapri pantolon (kıvrık gri paça),
kahve kemer, sağ kalçadan sol uyluğa çapraz kemer, uyluk kayışı, yan kese; siyah çorap ve sandalet").
  - BELE İNEN KAPALI BORDO CEKET: KOYU DİK YAKA, göğüsten yana inen kapanma çizgisi, göğüste ÜÇ GÜMÜŞ TOKALI KAYIŞ, üst kolda ÜÇ GRİ BANT; KOYU GRİ KOLLUK
  - BORDO KAPRİ (KIVRIK GRİ PAÇA), SİYAH ÇORAP; KAHVE KEMER + sağ kalçadan sol uyluğa ÇAPRAZ KEMER, sol uylukta KAYIŞ, yanda KESE
python y_ss_kizil_kayis.py m  → _tmp/kiyafet_bl/ozgun/ss_kizil_kayis_m.bin, sonra bitir.sh ss_kizil_kayis m"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kanon_k import *
import dar
from y_ss_kimono_etek import corap
from y_ss_esofman_yirtik import uzuv_halka

BORDO = R(.330, .065, .090); BORDOK = R(.240, .050, .065); LACI = R(.130, .130, .210); GRI = R(.560, .560, .590); KGRI = R(.330, .320, .330)
GUMUS = R(.800, .800, .820); KAHVE = R(.520, .400, .310); KAHVEK = R(.420, .310, .230); SIYAH = R(.110, .110, .160)


def ss_kizil_kayis(G):
    """2026-12-28 BAŞTAN, kaynak _tmp/kiyafet_bl/kk_ref.jpg (kullanıcının oyun fotoğrafı): dar uzun kollu bordo üst, lacivert boğazlık, giyenin sağında
    dik lacivert kapanma + lacivert etek biyesi, kapanmadan sola giden üç açık kahve kayış + gümüş toka, dirsek üstünde gri bantlar, koyu gri önkolluk
    (bilekte bordo manşet görünür), açık kahve tokalı kemer, sol kalçadan sağ uyluğa çapraz kemer, sağ uylukta geniş sargı kayışı, solda kese,
    baldır ortasında biten bordo pantolon + kıvrık gri paça, lacivert çorap"""
    o, T, j = G.o, G.T, G.j
    dar.tak(G); G.ic(LACI, kol=1.86, yaka=.050)
    hem = G.ay + .52 * (G.diz - G.ay)
    corap(G, SIYAH, G.ay - .005 * o, hem + .020 * o, pay=.0030)                                   # lacivert çorap
    G.pantolon(BORDO * .95, hem, 0, False, True)
    W_p = [q for q in T.parca if q["ad"] == "pant"][-1]
    for sd in ("Left", "Right"): uzuv_halka(G, W_p, sd, "bacak", 1.47, .028, GRI, kal=.0065, yuk=.0020)   # kıvrık gri paça
    for t in (.30, .38, .46): uzuv_halka(G, W_p, "Right", "bacak", t, .017, KAHVE * (1 - .06 * (t > .35)), kal=.0042, yuk=.0014)   # sağ uylukta geniş sargı kayışı
    et = G.belY - .030 * o
    G.ust("ceket", BORDO, LACI, (G.kalca - et) / o, "dik", kol=1.90, kol_gen=.003, gen=.006, dik=.040, kat=.008, eri=LACI, eri_en=.012, biye_en=.0080, bel=True, ucgen=6400)
    W_c = [q for q in T.parca if q["ad"] == "ceket"][-1]
    for sd in ("Left", "Right"):
        for t in (.66, .74, .82): uzuv_halka(G, W_c, sd, "kol", t, .010, GRI, kal=.0032, yuk=.0010)   # dirsek üstünde gri bantlar
    G.renkle(("ceket",), lambda v: np.maximum(*[np.where(G.kolda(v, sd) & (v[:, 0] * y_ > .1), np.minimum(G.T.kol_t(v, sd)[0] - 1.08, 1.80 - G.T.kol_t(v, sd)[0]), -.2) for sd, y_ in Y.YON.items()]), KGRI)   # koyu gri önkolluk (kolun kendisi), bilekte bordo manşet
    G.yuzey(W_c["v"], W_c["f"], W_c["W"]); G.dis(G.kalca - .25 * o, True); G._dn = None; G.yz()
    G.cizgi(np.full(20, -32.0), np.linspace(G.boyun - .015 * o, et + .006 * o, 20), LACI, .010, .0032, "kapanma")   # giyenin sağında dik lacivert kapanma
    for y in (G.boyun - .085 * o, G.boyun - .150 * o, G.boyun - .215 * o):                       # üç açık kahve kayış + gümüş toka
        A = np.linspace(-32, 44, 16); G.cizgi(A, np.full(16, y), KAHVEK, .014, .0034, "kayis")
        p = G.cevre(np.radians([-6.0]), [y])[0]
        if np.isfinite(p).all():
            X_, Z_ = G.yon(-6.0); e = G.kv, G.kW; G.kv, G.kW = W_c["v"], W_c["W"]; G.giy("toka", *Y.kutu(p + Z_ * .006 * o, X_, UP, Z_, .016 * o, .011 * o, .004 * o, .002 * o), GUMUS); G.kv, G.kW = e
    G.dis(G.kalca - .25 * o, True); G._dn = None; G.yz(); G.kemer(KAHVE, .030, -.040)               # tokalı kemer, ceketin eteğinin üstünde
    G.yuzey(W_p["v"], W_p["f"], W_p["W"]); A = np.linspace(95, -62, 26); G.cizgi(A, np.interp(A, [-62, 95], [G.kalca - .130 * o, G.belY - .060 * o]), KAHVE, .026, .0042, "kemer2")   # sol kalçadan sağ uyluğa (önde)
    A = np.linspace(95, 265, 24); G.cizgi(A, np.interp(A, [95, 265], [G.belY - .060 * o, G.kalca - .130 * o]), KAHVE, .026, .0042, "kemer2")   # arkada
    G.yuzey(W_p["v"], W_p["f"], W_p["W"]); G.kese(KAHVEK, aci=100)
    G.hedef.update({"ceket": 6000, "kayis": 600, "kemer2": 500})


if __name__ == "__main__":
    g = sys.argv[1]; os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); G = Kn("ss_kizil_kayis", g); ss_kizil_kayis(G); G.yaz("ss_kizil_kayis", "ozgun"); print("BITTI ss_kizil_kayis", g)
