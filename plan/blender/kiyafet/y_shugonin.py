"""set_shugonin: Shugonin Jūnishi Shōzoku — SIFIRDAN yeniden (2026-12-28 akşam; ilk sürüm reddedildi: kesa kenarı tırtıklı, buruşuk biye, önde açık dikiş, yarık etek).
Kaynak: Chiriku (refs/kiyafet/shugonin/Loyal_Guardian_Ninja.png soldan ikinci, refs/kiyafet/chiriku/Asuma_And_Chiriku.PNG, refs/kiyafet/shugonin/Chiriku.png)
+ On İki Muhafız'ın ortak işareti: belde gri kuşak, önden sarkan geniş üçgen, ortasında koyu daire içinde 火.
  - KREM KİMONO: boyna oturan dar V yaka (sol yaka bandı kesa kenarına bitişik, V içinde ten), bileğe inen geniş kollar; sağ omuz ve göğüs açıkta
  - KOYU ARDUVAZ KESA: SOL omuzu tümden örter, boynun solundan sağ bele DÜZ çapraz kenarla iner (önde ve arkada); kapalı tek kat, dikiş yok;
    kenarında kumaşın kendisinden kesilmiş koyu kenar bandı
  - KESA ile ETEK TEK CÜBBE: belden baldır ortasına iner, kapalı; önde üst üste binen katın dikey çizgisi
  - GRİ KUŞAK, üstünde siyah ince kemer çizgisi + önde sarkan geniş üçgen, ortasında koyu daire içinde açık 火
  - KREM DAR PANTOLON (şalvar değil), incikte beyaz sargı
python y_shugonin.py <m|f>  → _tmp/kiyafet_bl/ozgun/set_shugonin_<g>.bin, sonra bitir.sh set_shugonin mf
parca_kes() başka setlerce de kullanılır: imzası değişmez. Eski sürüm: _tmp/kiyafet_bl/y_shugonin_eski.py"""
import sys, os, types; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kanon_k import *
import dar

KREM = R(.905, .880, .815); KREMK = R(.760, .730, .660); KOYU = R(.205, .230, .270); KOYUK = R(.120, .135, .165)
GRI = R(.585, .585, .600); GRIK = R(.430, .430, .450); ARMA = R(.165, .165, .185); ARMAB = R(.880, .880, .870); SARGI_ = R(.930, .925, .905)


def parca_kes(T, n0, fn):
    """T.parca[n0:] içindeki her parçayı fn > 0 kalacak biçimde keser"""
    for p in T.parca[n0:]:
        s_ = fn(p["v"])
        if (s_ > 0).all(): continue
        at = [p["c"], p["W"]] + ([p["n"]] if p["n"] is not None else [])
        r = K.kes(p["v"], p["f"], s_, *at); v2, f2, rest = r[0], r[1], r[2:]
        if not len(f2): p["f"] = f2; continue
        u, inv = np.unique(f2, return_inverse=True); p["v"], p["f"], p["c"], p["W"] = v2[u], inv.reshape(-1, 3), rest[0][u], rest[1][u]
        if p["n"] is not None: p["n"] = nrm(rest[2][u])
    T.parca[:] = [p for p in T.parca if len(p["f"])]


def kenar_bandi(G, W, fn, en, renk, pay=.0016, ad="kesa_k"):
    """W parçasının fn = 0 kesik kenarı boyunca, kumaşın kendisinden kesilmiş en genişliğinde bant (kumaşla aynı yüzey, temiz iki kenar)"""
    o = G.o; v0, f0 = np.asarray(W["v"], float), np.asarray(W["f"]); d = fn(v0)
    fq = f0[(d < (en + .02) * o)[f0].any(1)]
    if not len(fq): print("KENAR YOK"); return
    uq, F0 = np.unique(fq, return_inverse=True); v, f1 = v0[uq], F0.reshape(-1, 3)
    for _ in range(2): v, f1 = K.bol(v, f1)
    vv, ff = K.kes(v, f1, en * o - fn(v))[:2]; L = [x for x in G._adalar(ff, len(vv)) if len(x) > 6]
    if not L: print("KENAR YOK"); return
    F_ = np.concatenate(L); uq, F2 = np.unique(F_, return_inverse=True); vv, ff = vv[uq], F2.reshape(-1, 3)
    vv = vv + K.normaller(vv, ff) * pay * o
    Wt = Y.agirlik_kop(G.T, vv, v0, W["W"]); V2, F3, src, ast = K.kenarla(vv, ff, .0014, .003)
    G.T.ekle(ad, V2, F3, np.where((ast > .6)[:, None], renk * .75, G.boya(vv, ff, renk, .4, .008)[src]), Wt[src]); G.hedef[ad] = 1200


def set_shugonin(G):
    from y_ss_kimono_etek import corap
    from y_ss_esofman_yirtik import uzuv_halka
    from y_kumo_kenshi import sarili_bez
    o, T, j = G.o, G.T, G.j; ny = j["Neck"][1]; sL = Y.YON["Left"]
    dar.tak(G)
    # 1) krem dar pantolon + incikte beyaz sargı
    G.pantolon(KREM * .97, G.ay + .37 * (G.diz - G.ay), 0, False, False)
    corap(G, SARGI_, G.ay - .005 * o, G.ay + .43 * (G.diz - G.ay), pay=.0105)                 # cübbe ucunun (0.52) altında kalsın
    W_s = [q for q in T.parca if q["ad"] == "cizme"][-1]
    for sd in ("Left", "Right"):
        for t in (1.64, 1.74, 1.83, 1.92): uzuv_halka(G, W_s, sd, "bacak", t, .006, SARGI_ * .84, kal=.0022, yuk=.0008)
        uzuv_halka(G, W_s, sd, "bacak", 1.585, .016, SARGI_ * .96, kal=.0050, yuk=.0016)
    # 2) krem kimono: kapalı gövde (yan ilmeği / dikiş boşluğu yok), bileğe inen geniş kollar; V yaka 3. adımda kesa çizgisine göre kesilir
    G.ust("kimono", KREM, KREM * .93, .070, "dik", kol=1.90, kol_gen=.034, gen=.016, kat=.010, dik=.010, biye_en=.0120, yirt=0.0, bel=True, ucgen=7000)
    # 3) kesa + etek tek kapalı cübbe (dikişsiz): baldır ortasına iner; belin üstü boynun solundan sağ bele düz çapraz kesilir
    eh = G.ay + .52 * (G.diz - G.ay)
    xa, ya = sL * .060 * o, ny                                                                       # boynun solu (üst uç)
    xb, yb = -sL * .175 * o, G.belY - .005 * o                                                         # sağ bel (alt uç)
    nx, nyv = -(yb - ya), (xb - xa); L_ = np.hypot(nx, nyv); nx, nyv = nx / L_, nyv / L_
    if nx * sL < 0: nx, nyv = -nx, -nyv                                                               # normal sol omuz tarafına baksın
    duz = lambda v: (v[:, 0] - xa) * nx + (v[:, 1] - ya) * nyv                                        # > 0: sol omuz tarafı
    yk = G.belY + .006 * o
    kesa = lambda v: np.maximum(duz(v), (yk - v[:, 1]) * 4.0)                                         # belin altı hep kalır
    # V yaka (kaynak: Chiriku.png): sol yaka bandı kesa kenarına bitişik, sağ yaka bandı boynun sağından kesişme noktasına; V içinde ten
    nz = j["Neck"][2]; en_y = .017 * o; yc = G.boyun - (.105 if G.g == "m" else .090) * o
    cx = xa + (-en_y - (yc - ya) * nyv) / nx                                                          # kesişme: sol V kenarı (duz = -en_y) üstünde
    p1 = np.array([-sL * .052 * o, G.boyun + .006 * o]); dv = np.array([cx, yc]) - p1; dv /= np.linalg.norm(dv); rn = np.array([dv[1], -dv[0]])
    if rn[0] * sL < 0: rn = -rn                                                                       # V içine (sola) baksın
    e_r = lambda v: (v[:, 0] - p1[0]) * rn[0] + (v[:, 1] - p1[1]) * rn[1]
    on = lambda v: v[:, 2] > nz - .010 * o
    V_ic = lambda v: np.where(on(v) & (v[:, 1] > yc - .030 * o), np.maximum(duz(v) + en_y, -e_r(v)), 1.0)   # < 0: V içi (açık)
    G.ten_gogus(yc - .030 * o)
    parca_kes(types.SimpleNamespace(parca=[q for q in T.parca if q["ad"] in ("kimono", "biye") and q["v"][:, 1].max() > yc]), 0, V_ic)
    W_m = [q for q in T.parca if q["ad"] == "kimono"][-1]
    Lr = np.hypot(cx - p1[0], yc - p1[1])
    sr = lambda v: (v[:, 0] - p1[0]) * dv[0] + (v[:, 1] - p1[1]) * dv[1]                              # sağ V kenarı boyunca konum
    bant_s = lambda v: np.where(on(v) & (np.abs(v[:, 0]) < .095 * o) & (e_r(v) < .002 * o) & (sr(v) > -.020 * o) & (sr(v) < Lr + .004 * o), -e_r(v), 1.0)
    bant_l = lambda v: np.where(on(v) & (np.abs(v[:, 0]) < .095 * o) & (duz(v) > -en_y - .002 * o) & (v[:, 1] > yc - .008 * o) & (v[:, 1] < G.boyun + .030 * o), duz(v) + en_y, 1.0)
    kenar_bandi(G, W_m, bant_s, .017, KREM * .95, pay=.0018, ad="yaka_s")                               # sağ yaka (alt kat)
    kenar_bandi(G, W_m, bant_l, .016, KREM * .97, pay=.0026, ad="yaka_l")                               # sol yaka (üst kat, kesa kenarına bitişik)
    eski = {id(q) for q in T.parca}
    gz = G.gizle; G.gizle = lambda v, f, once, *a, **kw: gz(*K.kes(v, f, kesa(v))[:2], once, *a, **kw)   # altta yalnız kesilmiş kesanın örttüğü gizlensin
    G.ust("kesa", KOYU, KOYUK, (G.kalca - eh) / o, "dik", kol=0, gen=.030, dik=.004, kat=.012, biye_en=.0050, yirt=0.0, bel=True, ucgen=8400)
    G.gizle = gz
    parca_kes(types.SimpleNamespace(parca=[q for q in T.parca if id(q) not in eski]), 0, kesa)   # alt kat silinince sıra kayar: kimlikle seç
    T.parca[:] = [q for q in T.parca if len(q["v"]) and len(q["f"])]
    W_k = [q for q in T.parca if q["ad"] == "kesa"][-1]; G.carp[-1] = (W_k["v"], W_k["f"])            # sonraki katlar kesilmiş kesaya göre otursun
    kenar_bandi(G, W_k, lambda v: np.where(v[:, 1] > yk + .004 * o, duz(v), 1.0), .013, KOYUK)        # çapraz kenarda koyu kenar bandı
    # 4) eteğin önünde üst üste binen katın dikey çizgisi: kumaşın kendisinden, yalnız önde
    x0 = sL * .030 * o
    kenar_bandi(G, W_k, lambda v: np.where((v[:, 2] > .040 * o) & (v[:, 1] < G.belY - .040 * o) & (v[:, 1] > eh + .010 * o), np.abs(v[:, 0] - x0), 1.0), .0024, KOYUK, pay=.0012, ad="kat_cizgi")
    # cübbe kapalı: örttüğü pantolon (gerçek uçtan 1.2 cm yukarısı) tümden silinir, pozda arkadan taşmasın
    hem = W_k["v"][:, 1].min(); parca_kes(types.SimpleNamespace(parca=[q for q in T.parca if q["ad"] == "pant"]), 0, lambda v: hem + .012 * o - v[:, 1])
    # 5) gri kuşak: belde geniş, hafif eğik; üstünde koyu ince bant
    G.dis(G.kalca - .25 * o, True); G._dn = None; G.yz()
    P, N = G.halka("kusak", G.belY - .012 * o, .064, .0110, GRI, (.022, .006)); G.halka("kusak", G.belY + .024 * o, .012, .0124, R(.105, .105, .115), (.022, .006))
    # 6) önde sarkan geniş üçgen: kuşağın altından uyluğa sivrilerek iner
    G.dis(G.kalca - .25 * o, True); G._dn = None; G.yz()
    ust, alt = G.belY - .036 * o, G.kalca - .190 * o; nu, nv = 21, 30; yy = np.linspace(ust, alt, nv); xs = np.linspace(-1, 1, nu); mz = j["Neck"][2] * .5
    GG = np.zeros((nu, nv, 3)); rr = np.zeros((nu, nv)); A = np.zeros((nu, nv)); a_c = -sL * .06
    for k, y in enumerate(yy):
        t = (y - ust) / (alt - ust); w = .66 * (1 - t) ** 1.10 + .030; a = a_c + xs * w; H = G.cevre(a, np.full(nu, y)); A[:, k] = a; rr[:, k] = np.hypot(H[:, 0], H[:, 2] - mz)
    rr = np.nan_to_num(rr, nan=np.nanmedian(rr))
    for k in range(1, nv): rr[:, k] = np.maximum(rr[:, k], rr[:, k - 1] - .012 * (yy[k - 1] - yy[k]))
    rr = gaussian_filter(rr, (1.2, 1.2), mode="nearest") + .0150
    GG[:, :, 0] = np.sin(A) * rr; GG[:, :, 1] = yy[None]; GG[:, :, 2] = np.cos(A) * rr + mz
    v, f = Y.levha(GG, .0034); c = G.boya(v, f, GRI, .5, .012); W_e = W_k
    e = G.kv, G.kW; G.kv, G.kW = W_e["v"], W_e["W"]; G.giy("ucgen", v, f, c); fv, ff_ = v, f; Yf = K.Yuzey(fv, ff_)
    for l in K.donguler(ff_):
        if len(l) > 20: vv, g_, _ = Y.serit(Yf, fv[l], .0055 * o, .0040, True, yum=1.5); G.giy("ucgen", vv, g_, GRIK)
    ym = ust + .36 * (alt - ust); pc = G.cevre(np.array([a_c]), np.array([ym]))[0] + R(0, 0, .09)                     # dışarıdan: üçgenin DIŞ yüzüne bassın (kadında iç yüze basıyordu)
    G.desen(pc, .038, daire(0, 0, 1.0), ARMA, ad="desen", yuzey=(fv, ff_), pay=.0040)
    G.kanji("火", pc, .024, ARMAB, ad="kanji", yuzey=(fv, ff_), pay=.0068, kalin=4)
    G.kv, G.kW = e
    G.hedef.update({"ucgen": 1400, "kusak": 900, "kesa": 7600, "kimono": 6400})


if __name__ == "__main__":
    g = sys.argv[1]; os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); G = Kn("set_shugonin", g); set_shugonin(G); G.yaz("set_shugonin", "ozgun"); print("BITTI set_shugonin", g)
