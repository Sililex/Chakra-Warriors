"""set_iwa_kunoichi: Iwa Kunoichi Shōzoku (yalnız kadın) — animeden (2026-12-28). Kaynak: Kurotsuchi (refs/kiyafet/kurotsuchi/Kurotsuchi_Part_II.png,
Kurotsuchi_Online.png).
  - KIZIL DİK YAKALI içlik, Iwa usulü TEK KOL (sol kol uzun, sağ kol çıplak)
  - KAHVE IWA YELEĞİ: önde fermuar, omuzlarda perçinli levha, altta kalın bant + yatay bel cebi
  - KIZIL ÖNLÜK (uyluk ortasına) + sağ yanda baldıra inen uzun kızıl bez, arkasında koyu çam yeşili bez (sallanır)
  - FİLE TAYT: çıplak bacak üstünde baklava örgülü koyu ip ağı (uyluk + baldır); önlüğün altında koyu kısa şort
python y_iwa_kunoichi.py f  → _tmp/kiyafet_bl/ozgun/set_iwa_kunoichi_f.bin, sonra bitir.sh set_iwa_kunoichi f"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kanon_k import *
from y_iwa_eski import tek_ten_kol
from y_kumo_kenshi import sarili_bez
import dar

KIZIL = R(.560, .180, .190); KAHVE = R(.420, .330, .220); KAHVEK = R(.280, .215, .140); CAM = R(.200, .270, .275); AG = R(.160, .160, .170); METAL_ = R(.700, .700, .720)


def set_iwa_kunoichi(G):
    o, T, j = G.o, G.T, G.j
    n0 = len(T.parca); G.ic(KIZIL, kol=1.88, yaka=.072)
    for p in T.parca[n0:]:                                                                    # sağ kol çıplak
        if p["ad"] not in ("ic", "icbiye"): continue
        v = p["v"]; t, d = T.kol_t(v, "Right"); _, fi, w = T.Y.isaretli(v, 8); kw = T.Y.al(T.kolW, fi, w); s_ = np.where((v[:, 0] < -.12) & (t > .20) & (kw > .80), -1.0, 1.0)
        m = (s_[p["f"]] > 0).all(1); u, inv = np.unique(p["f"][m], return_inverse=True)
        for k in ("v", "c", "W"): p[k] = p[k][u]
        if p.get("n") is not None: p["n"] = p["n"][u]
        p["f"] = inv.reshape(-1, 3)
    tek_ten_kol(G, "Right", .06, 1.99)
    # --- file tayt: çıplak bacak + baklava ip ağı (bedenden 1.6 mm dışarıda)
    dar.tak(G); pa_s = G.kalca - .120 * o; G.pantolon(KIZIL * .55, pa_s, 0, False, False)                 # önlüğün altında koyu kısa şort
    G.ten_bacak(G.ay + .02 * o, pa_s + .010 * o)
    Yz = K.Yuzey(T.v + nrm(T.n) * .0016 * o, T.f); e = G.kv, G.kW; G.kv, G.kW = T.v, T.W
    for sd in ("Left", "Right"):
        G._ag(j[sd + "UpperLeg"], j[sd + "LowerLeg"], .30, 1.0, Yz, AG, 11, 1.25, .0013)
        G._ag(j[sd + "LowerLeg"], j[sd + "Foot"], .0, .90, Yz, AG, 10, 1.45, .0013)
    G.kv, G.kW = e; G.hedef["file"] = 16000
    # --- kızıl önlük + sağ yanda uzun kızıl bez + arkasında koyu bez
    G.dis(G.kalca - .20 * o, True); G.yz()
    sarili_bez(G, "palto", np.radians(-178), np.radians(-112), G.belY - .040 * o, G.ay + .48 * (G.diz - G.ay), .016, CAM, kat=.0, dal=.0050, n=(22, 34))
    sarili_bez(G, "palto", np.radians(-128), np.radians(-62), G.belY - .040 * o, G.ay + .40 * (G.diz - G.ay), .022, KIZIL * .95, kat=.0, dal=.0050, n=(22, 34))
    sarili_bez(G, "palto", np.radians(-58), np.radians(58), G.belY - .040 * o, G.kalca - .170 * o, .018, KIZIL, kat=.0, dal=.0045, n=(40, 22))
    # --- kahve Iwa yeleği
    ety = G.belY - .055 * o
    G.ust("yelek", KAHVE, KAHVEK, (G.kalca - ety) / o, "dik", kol=0, gen=.010, dik=.004, kat=.008, bel=False, ucgen=5600)
    yy = np.linspace(ety + .01 * o, G.boyun + .00 * o, 40); G.cizgi(np.zeros(40), yy, KAHVEK * .8, .0050, .0026, "cizgi")
    G.halka("yelekalt", ety + .030 * o, .056, .0110, KAHVE * .92)
    G.omuzluk(KAHVE * .96, sekil="koseli", boy=.078, genis=.098, cik=.014, kenar=KAHVEK)
    for sx in (-1, 1): G.dugme(sx * 62, G.boyun - .015 * o, .0058 * o, METAL_, kal=.0060)
    G.cep(0, ety + .036 * o, .190 * o, .050 * o, KAHVE * .88, kal=.0150, kapak=True, kose=.18)
    G.hedef.update({"cizgi": 500, "yelekalt": 600, "cep": 800, "palto": 3400})


if __name__ == "__main__":
    g = sys.argv[1]; os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); G = Kn("set_iwa_kunoichi", g); set_iwa_kunoichi(G); G.yaz("set_iwa_kunoichi", "ozgun"); print("BITTI set_iwa_kunoichi", g)
