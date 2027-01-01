"""set_chinoike: Chinoike Shōzoku — animeden (2026-12-28). Kaynak: Chinoike klanı (refs/kiyafet/chinoike/Chinoike_Clan.png: gri-zeytin yolcu tunikleri, bel bağı,
koyu bantlı baldır sargıları), Kagari (Kagari_Blazing.png: boynu ve çeneyi örten koyu boyunluk, bacak bandı).
  - koyu kömür uzun kollu içlik, yakası boynu çeneye kadar sarar (koyu boyunluk)
  - gri-zeytin KOLSUZ YOLCU TUNİĞİ: çapraz kapanır, uyluğun ortasına iner, yanlar yırtmaçlı (sallanır)
  - kan kırmızısı bel bağı: iki tur, yanda düğüm + sarkan iki uç
  - ön kolda açık sargı; koyu pantolon bedene oturur (dar.py); baldırın yarısına beyaz sargı + üstünde iki koyu bant
python y_chinoike.py <m|f>  → _tmp/kiyafet_bl/ozgun/set_chinoike_<g>.bin, sonra bitir.sh set_chinoike mf"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kanon_k import *
import dar

KOMUR = R(.205, .210, .225); GRI = R(.520, .540, .500); GRIK = R(.360, .380, .345); KAN = R(.560, .070, .090); PANT = R(.230, .230, .250); SARGI_ = R(.880, .875, .860)


def boyunluk(G):
    """boyna oturan kapalı koyu boyunluk: önde çene altında biter, arkada biraz yüksek (2026-12-29: eski yüksek yaka çenenin altından öne taşıyordu)"""
    o, T, j = G.o, G.T, G.j; nz = j["Neck"][2]; y0 = G.boyun - .022 * o
    tepe = lambda p: G.boyun + (.014 + .036 * ss(nz + .03 * o, nz - .03 * o, p[:, 2])) * o
    v, f = K.sdf_ag(lambda p: T.Y.isaretli(p, 8)[0] - .0085 * o, [-.16, y0 - .03, nz - .14], [.16, G.boyun + .10 * o, nz + .15], h=.0040, yum=1.3, duz=4)
    for s_ in (lambda v: tepe(v) - v[:, 1], lambda v: v[:, 1] - y0, lambda v: .060 * o - np.hypot(v[:, 0], v[:, 2] - nz)): v, f = K.kes(v, f, s_(v))
    v, f = K.en_buyuk(v, f); v = K.kenar_duz(v, f, sig=.004); v = G.it(v, .0055, 3); W = K.agirlik(v, f, T.Y, T.W, 16)
    V2, F2, src, ast = K.cift_yuz(v, f, .0040 * o, 1.5)
    T.ekle("boyunluk", V2, F2, G.boya(V2, F2, KOMUR * .92, .4, .008), W[src]); G.carp.append((v, f)); G.hedef["boyunluk"] = 1200


def set_chinoike(G):
    o, T, j = G.o, G.T, G.j
    dar.tak(G); pa = .46; G.alt(KOMUR, PANT, kol=1.88, sargi=SARGI_, pa=pa, bol=0, yaka=.022)
    for sd in ("Left", "Right"):                                                              # baldır sargısının üstünde iki koyu bant (sargının dışında)
        a, b = j[sd + "LowerLeg"], j[sd + "Foot"]; ek = nrm((b - a)[None])[0]; Yb = T.Y; e = G.kv, G.kW; G.kv, G.kW = T.v, T.W          # sargı ayakkabı adımında gelir: bant bedenden sargı kalınlığı kadar dışarıda
        yt = G.ay + pa * (G.diz - G.ay)
        for k, dy in enumerate((-.018, -.060)):
            c = a + (b - a) * ((a[1] - (yt + dy * o)) / (a[1] - b[1])); G.giy("bant", *Y.halka(G.T, Yb, c, ek, .016 * o, .0036, yuk=.0072, na=60, egim=(.03, -.02), ic=.003)[:2], KOMUR * .8)
        G.kv, G.kW = e
    G.kol_sargi(SARGI_, t0=1.36, t1=1.93, tur=7, pay=.0085)
    et = G.kalca - .190 * o; n0 = len(T.parca)
    G.ust("palto", GRI, GRIK, (G.kalca - et) / o, "capraz", kol=0, gen=.020, eri=GRIK, eri_en=.0120, vy=1.150, yirt=.11, bel=True, ucgen=6400)
    for p in T.parca[n0:]:
        if p["ad"] == "palto_on": p["ad"] = "serit"
    G.kusak(KAN, aci=-58, kat=2, uc=True)
    boyunluk(G)
    G.hedef.update({"serit": 1400, "bant": 300})


if __name__ == "__main__":
    g = sys.argv[1]; os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); G = Kn("set_chinoike", g); set_chinoike(G); G.yaz("set_chinoike", "ozgun"); print("BITTI set_chinoike", g)
