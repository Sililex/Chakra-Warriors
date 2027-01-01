"""ss_orman_zirh_genc: Mori Yoroi Wakate — 2026-12-28. Kaynak: genç Hashirama savaş dönemi zırhı (oyundaki tanım:
"lacivert kimono üstüne zeytin yeşili zırh ve omuzluklar, belden dize zırh önlüğü, bej ip kuşak, file çoraplı lacivert pantolon, siyah sandalet").
  - LACİVERT KİMONO (çapraz yaka zırhın üstünden görünür, bileğe inen kol)
  - ZEYTİN YEŞİLİ LAMLI GÖĞÜS ZIRHI + KATLI OMUZLUKLAR, belden dize inen ZIRH ÖNLÜĞÜ (önde dört levha, lamlı)
  - zırhın altında BEJ İP KUŞAK; baldırda biten lacivert pantolon, altında FİLE ÇORAP
python y_ss_orman_zirh_genc.py <m|f>  → _tmp/kiyafet_bl/ozgun/ss_orman_zirh_genc_<g>.bin, sonra bitir.sh ss_orman_zirh_genc mf"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kanon_k import *
import dar
from y_ss_kimono_etek import corap

LAC = R(.150, .160, .230); LACK = R(.090, .095, .140); ZEYTIN = R(.380, .400, .250); ZEYTINK = R(.220, .235, .140); BEJ = R(.800, .720, .560)
FILE_ = R(.440, .400, .390); FILEC = R(.160, .150, .160)


def onluk_levha(G, renk, acilar, ust, alt, en, lam, kenar, ad="onluk"):
    """dize inen zırh önlüğü (kusazuri): levhalar bacağı izlemez, kalçanın en geniş yerinden düz sarkar; bacak arasında kopmaz
    (kalca_levha uzun boyda bacak arası boşlukta geçersiz köşe veriyordu)"""
    o, T = G.o, G.T; renk = np.asarray(renk, float); kenar = np.asarray(kenar, float); G.dis(alt - .08 * o, True); nz = G.j["Neck"][2] * .5
    lb = (ust - alt) / (1 + .80 * (lam - 1)); ys = np.linspace(ust, alt, 48)
    for a in acilar:
        a = np.radians(a); u = np.linspace(-1, 1, 11); au = a + u * np.arcsin(np.clip(en / .155, 0, .95))
        P = G.cevre(np.repeat(au, 48), np.tile(ys, 11)).reshape(11, 48, 3); Rr = np.fmax.accumulate(np.hypot(P[..., 0], P[..., 2] - nz), axis=1)
        Rr = gaussian_filter(np.where(np.isfinite(Rr), Rr, np.nanmedian(Rr)), (2, 2), mode="nearest")
        q = np.sin(a); W = np.zeros((1, T.W.shape[1])); W[0, G.bi("Hips")] = .55; W[0, G.bi("LeftUpperLeg")] = .45 * ss(-.35, .35, q); W[0, G.bi("RightUpperLeg")] = .45 * (1 - ss(-.35, .35, q))
        for k in range(lam):
            y = np.linspace(ust - k * lb * .80, ust - (k * .80 + 1) * lb, 8); aa = np.tile(au[:, None], (1, 8)); yy = np.tile(y, (11, 1))
            r = np.stack([np.interp(-y, -ys, Rr[i]) for i in range(11)]) + (.026 - .0055 * (lam - 1 - k) + .0075 * np.linspace(0, 1, 8)[None] + .004 * k) * o
            Gd = np.stack([np.sin(aa) * r, yy, np.cos(aa) * r + nz], 2); v, f = Y.levha(Gd, .0052)
            T.ekle(ad, v, f, G.boya(v, f, renk * (1 - .06 * (k % 2)), .4, .010), np.repeat(W, len(v), 0))
            cev = np.concatenate([Gd[:, 0], Gd[-1, 1:], Gd[::-1, -1][1:], Gd[0, ::-1][1:-1]]); N = nrm(np.stack([cev[:, 0], 0 * cev[:, 0], cev[:, 2] - nz], 1)); cev = Y.yeniden(cev + N * .0026, 60, True); N = nrm(Y.yeniden(N, 60, True))
            T2 = nrm(np.roll(cev, -1, 0) - np.roll(cev, 1, 0)); B = nrm(np.cross(N, T2)); rr = .0034 * o
            vv, ff, _ = Y.supur(cev, N, B, [(np.cos(t) * rr, -np.sin(t) * rr) for t in np.linspace(0, 2 * np.pi, 6, endpoint=False)], True); T.ekle(ad + "k", vv, ff, kenar, np.repeat(W, len(vv), 0))
    G.hedef[ad] = 260; G.hedef[ad + "k"] = 260


def ss_orman_zirh_genc(G):
    o, T, j = G.o, G.T, G.j
    dar.tak(G); hem = G.ay + .45 * (G.diz - G.ay)
    G.pantolon(LAC, hem, 0, False, False)
    corap(G, FILE_, G.ay - .005 * o, hem + .030 * o, pay=.0030)                                   # file çorap: tenin üstünde ağ
    W_c = [q for q in T.parca if q["ad"] == "cizme"][-1]; Yz = K.Yuzey(W_c["v"] + nrm(K.normaller(W_c["v"], W_c["f"])) * .0010 * o, W_c["f"]); e = G.kv, G.kW; G.kv, G.kW = W_c["v"], W_c["W"]
    for sd in ("Left", "Right"):
        a, b = j[sd + "LowerLeg"], j[sd + "Foot"]; u = lambda y: (a[1] - y) / (a[1] - b[1]); G._ag(a, b, u(hem + .020 * o), u(G.ay + .005 * o), Yz, FILEC, 9, .9, .0011)
    G.kv, G.kW = e
    G.ic(LAC, yaka=.030, kol=1.80)                                                               # kimono gövdesi dar (geniş kesim zırhın arkasından taşıyordu)
    for sg in (1, -1): G.cizgi(np.linspace(38 * sg, -6 * sg, 16), np.linspace(G.boyun + .006 * o, G.boyun - .110 * o, 16), LAC * 1.40, .020, .0034, "eri")   # çapraz yaka
    G.zirh(ZEYTIN, ust=.095, alt=-.010, lam=3, kenar=ZEYTINK)
    G.omuzluk(ZEYTIN * .96, sekil="koseli", kat=3, boy=.130, genis=.115, kenar=ZEYTINK, cik=.020)
    G.halat(BEJ, r=.0105, y=G.belY - .022 * o)
    onluk_levha(G, ZEYTIN * .93, (-54, -18, 18, 54, 86, -86), G.belY - .040 * o, G.diz + .010 * o, .072, 4, ZEYTINK)


if __name__ == "__main__":
    g = sys.argv[1]; os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); G = Kn("ss_orman_zirh_genc", g); ss_orman_zirh_genc(G); G.yaz("ss_orman_zirh_genc", "ozgun"); print("BITTI ss_orman_zirh_genc", g)
