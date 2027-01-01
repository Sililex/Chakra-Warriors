"""ss_kagit_melek: Kami Kimono (yalnız kadın) — 2026-12-28. Kaynak: genç Konan (refs/anime/konan.jpg yüz/saç; Ame üçlüsü dönemi) + oyundaki tanım ("file iç ve
file kollar üstüne geniş sarı çapraz yakalı, dirseğe geniş kollu siyah kısa kimono ceket; 2026-12-28 BAŞTAN: kaynak _tmp/kiyafet_bl/kg_ref.jpg (bkz. işlev açıklaması), belde mor
çanta, siyah diz çorabı ve sandalet").
  - FİLE İÇLİK, kollar FİLE
  - SİYAH KISA KİMONO CEKET: GENİŞ SARI ÇAPRAZ YAKA, dirsekte biten GENİŞ KOLLAR
  - KOYU İÇ ETEK + önde ÇAPRAZLANAN AÇIK MAVİ SARGI ETEK; belde MOR ÇANTA; SİYAH DİZ ÇORABI
python y_ss_kagit_melek.py f  → _tmp/kiyafet_bl/ozgun/ss_kagit_melek_f.bin, sonra bitir.sh ss_kagit_melek f"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kanon_k import *
import dar
from y_ss_kimono_etek import corap

FILE_ = R(.520, .430, .400); FILEC = R(.090, .085, .095); SIYAH = R(.100, .095, .110); SIYAHK = R(.060, .058, .066); SARI = R(.700, .680, .250)
AMAVI = R(.560, .700, .860); KOYU = R(.160, .170, .220); MOR = R(.400, .240, .500)


def ss_kagit_melek(G):
    """2026-12-28 baştan, kaynak _tmp/kiyafet_bl/kg_ref.jpg: uyluğa inen siyah kimono, sarı-zeytin çapraz yaka eteğin ucuna dek, file içlik + file önkol,
    belde iki ayrı açık mavi bant, dizin altında biten siyah pantolon, açık baldır, baldır ortasından siyah çorap, sandalet"""
    o, T, j = G.o, G.T, G.j
    dar.tak(G); pa = G.diz - .065 * o; G.ten_bacak(G.ay + .020 * o, pa + .030 * o); G.ic(FILE_, kol=1.86, yaka=.030)
    W_i = [q for q in T.parca if q["ad"] == "ic"][-1]; Yz = K.Yuzey(W_i["v"] + nrm(K.normaller(W_i["v"], W_i["f"])) * .0012 * o, W_i["f"]); e = G.kv, G.kW; G.kv, G.kW = W_i["v"], W_i["W"]
    for sd in ("Left", "Right"): G._ag(j[sd + "UpperArm"], j[sd + "LowerArm"], .30, 1.0, Yz, FILEC, 14, 1.1, .0010); G._ag(j[sd + "LowerArm"], j[sd + "Hand"], 0.0, .95, Yz, FILEC, 12, 1.0, .0010)
    h0, h1 = j["Hips"], j["Neck"]; u = lambda y: (y - h0[1]) / (h1[1] - h0[1]); G._ag(h0, h1, u(G.boyun - .130 * o), u(G.boyun + .020 * o), Yz, FILEC, 40, .30, .0011)
    G.kv, G.kW = e
    corap(G, SIYAH, G.ay - .005 * o, G.ay + .55 * (pa - G.ay), pay=.0030)                     # baldır ortasına çıkan siyah çorap
    G.pantolon(SIYAH, pa, .012, True, True)                                                      # dizin altında biten siyah pantolon
    G.dis(G.kalca - .25 * o, True); G._dn = None; G.yz()
    G.ust("ceket", SIYAH, SIYAHK, .165, "capraz", kol=1.02, kol_gen=.042, gen=.022, kat=.012, vy=G.belY + .100 * o, eri=SARI, eri_en=.030, biye_en=.0045, bel=True, ucgen=6800)
    W_c = [q for q in T.parca if q["ad"] == "ceket"][-1]; G.yuzey(W_c["v"], W_c["f"], W_c["W"])
    vc, fc = (G.on if getattr(G, "on", None) is not None else (W_c["v"], W_c["f"])); et = G.kalca - .165 * o; y1 = G.belY - .030 * o; x0 = -.030 * o + .62 * (y1 - (G.belY + .100 * o))
    Q = [q[0] for q in Y.kesit(vc, fc, np.where((vc[:, 2] > 0) & (vc[:, 1] < y1 + .010) & (vc[:, 1] > et + .004), vc[:, 0] - x0, 1)) if np.ptp(q[0][:, 1]) > .05]   # sarı yaka kuşağın altında dik iner, etek ucuna dek
    if Q: vv, ff, _ = Y.serit(G.Yt, max(Q, key=len), .030 * o, .0106, yum=3.0); G.giy("capraz", vv, ff, SARI)
    else: print("ALT YAKA YOK")
    for dy in (.017, -.017): P, N = G.halka("kusak", G.belY + dy * o, .021, .0080, AMAVI * (1.0 if dy > 0 else .94), (.004, -.003))   # iki ayrı açık mavi bant, arası siyah
    G.bP, G.bN = P, N; G.hedef["kusak"] = 500
    G.dis(G.kalca - .25 * o, True); G._dn = None; G.yz(); G.kese(MOR, aci=150)
    G.hedef.update({"ceket": 6400})


if __name__ == "__main__":
    g = sys.argv[1]; os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); G = Kn("ss_kagit_melek", g); ss_kagit_melek(G); G.yaz("ss_kagit_melek", "ozgun"); print("BITTI ss_kagit_melek", g)
