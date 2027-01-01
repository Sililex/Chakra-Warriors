"""set_sennin_shugyo: Sennin Shugyō Shōzoku — animeden (2026-12-28). Kaynak: Senjutsu ninjasının alev etekli haorisi (refs/kiyafet/n_sage/Naruto's_Sage_Mode.png, Sage_mode.png).
  - koyu UZUN KOLLU GÖMLEK, yüksek fermuarlı yaka
  - ninja pantolonu bedene oturur (dar.py), incikte beyaz sargı
  - KIZIL UZUN HAORİ: önü açık, dirseğe dek geniş kısa kollar, dizin altına iner; sallanır
  - haorinin eteğinde yukarı kalkan SİYAH ALEV dilleri (kumaşa kesilmiş desen)
python y_sennin_shugyo.py <m|f>  → _tmp/kiyafet_bl/ozgun/set_sennin_shugyo_<g>.bin, sonra bitir.sh set_sennin_shugyo mf"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kanon_k import *
import dar

SIYAH = R(.130, .130, .145); KIZIL = R(.720, .200, .130); KIZILK = R(.480, .110, .070); PANT = R(.230, .235, .260); METAL_ = R(.700, .700, .710); ALEV = R(.090, .085, .090); SARGI_ = R(.880, .875, .860)


def alev_sdf(boy_k=1.0, faz=0.0):
    """birim karede tek alev dili: tabanda geniş, uca doğru incelip hafif kıvrılır"""
    def f(u, w):
        u = np.asarray(u, float); w = np.asarray(w, float); k = np.clip((w + 1.6) / (2.6 * boy_k), 0, 1)   # 0 = etek, 1 = uç
        orta = .10 * np.sin(k * 3.0 + faz) * k                                               # uca doğru kıvrım
        yari = .50 * (1 - k) ** 1.25 + .015                                                   # dilin yarı eni
        return np.maximum(np.abs(u - orta) - yari, np.maximum(w - (-1.6 + 2.6 * boy_k), np.abs(u) - .52))
    return f


def set_sennin_shugyo(G):
    o, T, j = G.o, G.T, G.j
    dar.tak(G); G.alt(SIYAH, PANT, kol=1.90, sargi=SARGI_, pa=.30, bol=.006, yaka=.062)
    W_i = [q for q in T.parca if q["ad"] == "ic"][-1]; G.yuzey(W_i["v"], W_i["f"], W_i["W"])        # gömleğin fermuarı
    yy = np.linspace(G.belY - .040 * o, G.boyun + .060 * o, 30); G.cizgi(np.zeros(30), yy, METAL_, .0030, .0026, "cizgi")
    et = G.diz - .090 * o
    G.ust("palto", KIZIL, KIZILK, (G.kalca - et) / o, "acik", kol=1.05, kol_gen=.040, gen=.034, ac=(.120, .075), eri=KIZIL * .86, eri_en=.012, biye_en=.0070, yirt=.0, bel=False, ucgen=8000)
    for p in T.parca:                                                                         # uzun haorinin örttüğü bacak derisi kalmasın
        if p["ad"] == "ten" and p["v"][:, 1].max() < G.kalca: p["ad"], p["_ten"] = "pant", True
    G.sirt_pant_sil(et)
    for p in T.parca:
        if p.pop("_ten", False): p["ad"] = "ten"
    W_p = [q for q in T.parca if q["ad"] == "palto"][-1]; G.yuzey(W_p["v"], W_p["f"], W_p["W"]); G.dis(et - .030 * o, True); G.yz()
    rng = np.random.default_rng(7)
    for i, a in enumerate(np.arange(-180, 180, 21.0)):                                        # eteğin çevresinde alev dilleri
        V = W_p["v"]; yc = et + .085 * o; ar = np.radians(a + rng.uniform(-4, 4)); cz = j["Hips"][2]
        bant = np.abs(V[:, 1] - yc) < .012 * o; aci_v = np.arctan2(V[:, 0], V[:, 2] - cz); yak = bant & (np.abs(np.angle(np.exp(1j * (aci_v - ar)))) < np.radians(6))
        if not yak.any(): continue
        P0 = V[yak][np.argmax(np.hypot(V[yak, 0], V[yak, 2] - cz))]                            # o yöndeki en dış haori noktası
        G.desen(P0, .085, alev_sdf((.70, 1.0, .82)[i % 3] * rng.uniform(.9, 1.05), rng.uniform(-1, 1)), ALEV, ad="desen", yuzey=(W_p["v"], W_p["f"]), pay=.0050, aci=rng.uniform(-6, 6))
    G.hedef.update({"cizgi": 300, "desen": 4200, "palto": 7600})


if __name__ == "__main__":
    g = sys.argv[1]; os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); G = Kn("set_sennin_shugyo", g); set_sennin_shugyo(G); G.yaz("set_sennin_shugyo", "ozgun"); print("BITTI set_sennin_shugyo", g)
