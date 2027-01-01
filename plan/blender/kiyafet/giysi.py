"""Giysi parça takımı (kaynak: onaylanan saha tuniği, y_saha_tunik.py): iç üst, pantolon, benzetimli üst (çapraz / açık / dik yaka), yaka bandı, kuşak, kolluk, kılıf, kese, arma, sargı.
Her kıyafet kendi kesimini bu parçalarla kurar (y_koylu.py, y_baslangic.py). Ölçüler metre, boy çarpanı s.o."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, kit as K, yeni as Y, takim as TK, ham
from kit import ss, nrm
UP, X1 = np.array([0, 1.0, 0]), np.array([1.0, 0, 0]); R = lambda *a: np.array(a, float)
TEN, METAL, SARGI, DERI, KOMUR = R(.9, .72, .58), R(.68, .69, .73), R(.83, .79, .70), R(.150, .145, .155), R(.12, .12, .135)
yatay = lambda a: np.array([np.sin(np.radians(a)), 0, np.cos(np.radians(a))])


class Giysi:
    def __init__(s, sid, g):
        s.sid, s.g = sid, g; s.T = Y.Terzi("g_" + sid, g); s.o, s.j = s.T.o, s.T.j; s.carp = []; s.kv = s.kW = s.Yt = None; s.hedef = {}; s.ayak = None; s.koltuk = .118; s.evi = -.004; s.sik = .0094; s.agir_ek = None
        s.diz, s.ay, s.kalca, s.boyun = s.j["LeftLowerLeg"][1], s.j["LeftFoot"][1], s.j["Hips"][1], s.j["Neck"][1]; s.belY = s.kalca + .085 * s.o

    def boya(s, v, f, c, cu=.35, le=.012, yum=12): return TK.boya(v, f, c, cukur=cu, leke=le, olcek=.16, yum=yum, e0=.0016)[:, :3]
    def giy(s, ad, vv, ff, cc): return s.T.ekle(ad, vv, ff, cc, Y.agirlik_kop(s.T, vv, s.kv, s.kW))
    def yuzey(s, v, f, W): s.kv, s.kW, s.Yt = v, W, K.Yuzey(v, f)
    def kol_uz(s, v): return np.minimum(*[np.where(v[:, 0] * y_ > .06, s.T.kol_t(v, sd)[1], 9) for sd, y_ in Y.YON.items()])
    def kol_kes(s, v, f, t0, t1):
        for sd, y_ in Y.YON.items(): t, d = s.T.kol_t(v, sd); _, fi, w = s.T.Y.isaretli(v, 8); v, f = K.kes(v, f, np.where((v[:, 0] * y_ > .1) & (d < .14) & (s.T.Y.al(s.T.kolW, fi, w) > (.4 if t1 > .6 else .08)), np.minimum(t1 - t, t - t0) * .2, .05))
        return v, f
    def omuz_ek(s, sd):
        a, b = s.j[sd + "UpperArm"], s.j[sd + "LowerArm"]; return a, nrm((nrm((b - a)[None])[0] * .75 + X1 * Y.YON[sd] * .65)[None])[0]

    def kol_evi(s, v, sd):
        """kolsuz giysinin kol kesiği: > 0 kumaş kalır. Omuzdan iner, koltuk altında yuvarlanır, altında gövde yanı bütün"""
        a, ax = s.omuz_ek(sd); p = -((v - a) @ ax) + s.evi * s.o; q = (a[1] - s.koltuk * s.o) - v[:, 1]; k = .030 * s.o; return .5 * (p + q + np.sqrt((p - q) ** 2 + k * k)) - .3 * k

    def it(s, v, pay, tur=2):
        """v köşelerini alttaki katların (s.carp) en az pay kadar dışına iter; yalnız 2,2 cm yakındakiler"""
        for q_ in s.carp:
            Yq = K.Yuzey(*q_)
            for _ in range(tur): q, fi, w_, _u = Yq.yakin(v); n_ = nrm(Yq.al(Yq.n, fi, w_)); sd_ = ((v - q) * n_).sum(1); v = v + n_ * (np.maximum(pay - sd_, 0) * (np.linalg.norm(v - q, axis=1) < .022))[:, None]
        return v

    def kalin(s, alt, kat=.0030):
        """kumaşın çarptığı gövde: beden ile alttaki katların (içlik, pantolon, kuşak) tek kapalı, pürüzsüz kabuğu. Köşeleri normal yönünde şişirmek kalça arasında yüzeyi iç içe geçiriyor, kumaşı içeri çekiyordu"""
        Q = [K.Yuzey(*q) for q in s.carp]
        def alan(p):
            d = s.T.Y.isaretli(p, 8)[0] - .0010
            for Yq in Q: d = np.minimum(d, Yq.yakin(p)[3] - kat)
            return d
        v, f = K.sdf_ag(alan, [-.62, alt, -.28], [.62, 1.50 * s.o, .28], h=.0115, yum=.9, duz=3); return K.en_buyuk(v, f)[:2]

    def gizle(s, v, f, once, pay=.030, tasma=.016):
        """üst katın (v, f) altında kalıp hiç görünmeyen yüzleri siler: once = üst kattan önceki parçalar. Üst katın açık kenarına pay kadar yakın yerler durur"""
        from scipy.spatial import cKDTree
        Yq = K.Yuzey(v, f); kn = cKDTree(v[np.unique(K.sinir(f))]); say = 0
        for p in once:
            if p["ad"] in ("ten", "pant", "yan", "kilif", "bant", "ksargi", "kolluk", "kayis"): continue
            q, fi, w_, D = Yq.yakin(p["v"]); n = nrm(Yq.al(Yq.n, fi, w_)); ic_ = (D < .045) & (((q - p["v"]) * n).sum(1) > -tasma) & (kn.query(q)[0] > pay); m = ~ic_[p["f"]].all(1); say += int((~m).sum()); k = np.unique(p["f"][m]); y = np.full(len(p["v"]), -1); y[k] = np.arange(len(k))
            for a in ("v", "n", "c", "W"):
                if p.get(a) is not None and len(p[a]) == len(y): p[a] = p[a][k]
            p["f"] = y[p["f"][m]]
        s.T.parca[:] = [p for p in s.T.parca if len(p["f"])]; print("gizli kalan %d yüz silindi" % say)

    # ------------------------------------------------------------ açıkta kalan ten (oyun kumaş altındaki teni gizliyor)
    def ten_kol(s, t0, t1):
        for sd, y_ in Y.YON.items(): t, d = s.T.kol_t(s.T.v, sd); v, f, W, n = K.kes(s.T.v, s.T.f, np.where((s.T.v[:, 0] * y_ > .1) & (s.T.kolW > .5), np.minimum(t - t0, t1 - t) * .2, -1), s.T.W, s.T.n); s.T.ekle("ten", v + nrm(n) * .0006, f, TEN, W, nrm(n))
    def ten_bacak(s, y0, y1): v, f, W, n = K.kes(s.T.v, s.T.f, np.where(s.T.kolW < .3, np.minimum(s.T.v[:, 1] - y0, y1 - s.T.v[:, 1]), -1), s.T.W, s.T.n); s.T.ekle("ten", v + nrm(n) * .0006, f, TEN, W, nrm(n))
    def ten_gogus(s, y0): m = np.minimum(np.minimum(s.T.v[:, 1] - y0, s.boyun + .055 - s.T.v[:, 1]), .10 - np.abs(s.T.v[:, 0])); v, f, W, n = K.kes(s.T.v, s.T.f, np.where(s.T.kolW < .3, m, -1), s.T.W, s.T.n); s.T.ekle("ten", v + nrm(n) * .0006, f, TEN, W, nrm(n))

    # ------------------------------------------------------------ iç üst (dar); kol: bittiği yer (0 = kolsuz, 1 dirsek, 2 bilek)
    def ic(s, renk, yaka=.036, kol=0.0, alt=.012, egim=.40):
        o = s.o; x = .60 if kol else .24
        def alan(p):
            d, fi, w = s.T.Y.isaretli(p, 8); kw = s.T.Y.al(s.T.kolW, fi, w); t = np.where(p[:, 0] > 0, s.T.kol_t(p, "Left")[0], s.T.kol_t(p, "Right")[0]); return d - (.0050 + .0016 * kw * np.cos(t * 26)) * o + .3 * kw * ss(max(kol, .3) + .12, max(kol, .3) + .22, t)
        v, f = K.sdf_ag(alan, [-x, s.kalca - .05, -.2], [x, 1.44 * o, .2], h=.0098, yum=1.1, duz=4); v, f = K.kes(v, f, s.boyun + yaka * o - v[:, 1] - egim * (v[:, 2] - s.j["Neck"][2])); v, f = K.kes(v, f, v[:, 1] - s.kalca - alt * o); v, f = s.kol_kes(v, f, -9, kol) if kol else K.kes(v, f, .125 * o - np.abs(v[:, 0]))
        v, f = K.en_buyuk(v, f); v = K.kenar_duz(v, f); W = K.agirlik(v, f, s.T.Y, s.T.W, 12); V2, F2, src, ast = K.kenarla(v, f, .0022, .008, adim=2); s.T.ekle("ic", V2, F2, np.where((ast > .5)[:, None], np.asarray(renk) * .75, s.boya(v, f, renk)[src]), W[src]); s.carp.append((v, f)); s.yuzey(v, f, W); s.hedef["ic"] = 2600 if kol else 900
        for l in K.donguler(f) if kol else ():
            if len(l) > 12 and np.abs(v[l][:, 0]).min() > .13: vv, ff, _ = Y.serit(s.Yt, v[l], .0080, .0032, True, yum=2.0); s.giy("icbiye", vv, ff, np.asarray(renk) * .8)

    # ------------------------------------------------------------ pantolon. pa: paça yüksekliği, bol: fazladan bolluk (m), yig: paçada toplanma
    def pantolon(s, renk, pa, bol=.0, yig=True, dikis=True):
        o, T, diz = s.o, s.T, s.diz; bel = s.kalca + .050 * o; kb = T.govde_boru(s.j["LeftUpperLeg"][1] - .01, bel + .02, lambda y, A: .0085 * o, sark=.07)
        def alan(p):
            d, fi, w = T.Y.isaretli(p, 8); y = p[:, 1]; b = .0100 + bol * ss(.82 * o, .60 * o, y); b = b + (.0075 * np.exp(-((y - pa - .034 * o) / (.028 * o)) ** 2) - (bol * .8 + .002) * ss(pa + .040 * o, pa, y) if yig else .003 * ss(pa + .1, pa, y)); return Y.smin(d - b * o, T.boru_uzak(p, kb), .010)
        v, f = K.sdf_ag(alan, [-.32, pa - .04, -.25], [.32, bel + .03, .25], h=.0098, yum=1.4, duz=5); v, f = K.kes(v, f, bel - v[:, 1]); v, f = K.kes(v, f, v[:, 1] - pa); v, f = K.en_buyuk(v, f); v = K.kenar_duz(v, f); n = K.normaller(v, f); x, y, z = v.T; ba = np.where(x > 0, 1, -1)
        bm = np.interp(y, [s.ay, diz, s.j["LeftUpperLeg"][1]], [abs(s.j["LeftFoot"][0]), abs(s.j["LeftLowerLeg"][0]), abs(s.j["LeftUpperLeg"][0])]); an = np.arctan2((x - ba * bm) * ba, z)
        h = .0026 * np.exp(-((y - diz) / .045) ** 2) * ss(.2, -.5, np.cos(an)) * np.sin((y - diz) * 80 + an * 1.6) + (.0030 * np.exp(-((y - pa - .042 * o) / .032) ** 2) * np.cos((y - pa) / o * 140 + 1.1 * np.sin(an * 2 + ba) + .6 * np.sin(an * 3 + 1)) if yig else 0) + .12 * bol * ss(.95 * o, .70 * o, y) * ss(pa + .06, pa + .14, y) * np.cos(an * 3 + 5 * (y - diz) / o)
        v = K.duzle(v + n * (h * o)[:, None], f, 2); kk = ss(.13 * o, .05 * o, np.hypot(v[:, 0], v[:, 1] - s.j["LeftUpperLeg"][1] + .045 * o))[:, None]; v = v * (1 - kk) + K.duzle(v, f, 45) * kk; W = K.agirlik(v, f, T.Y, T.W, 18); V2, F2, src, ast = K.kenarla(v, f, .0032, .012, adim=3); T.ekle("pant", V2, F2, np.where((ast > .5)[:, None], np.asarray(renk) * .7, (lambda kk: s.boya(v, f, renk) * (1 - kk) + s.boya(v, f, renk, .06, .006, 14) * kk)(ss(.17 * o, .07 * o, np.hypot(v[:, 0], v[:, 1] - s.j["LeftUpperLeg"][1] + .055 * o))[:, None])[src]), W[src]); s.carp.append((v, f)); s.yuzey(v, f, W); s.hedef.update(pant=3200, yan=200); s.pant = (v, f, W, s.Yt)
        for sg in (1, -1) if dikis else ():
            Q = [q[0] for q in Y.kesit(v, f, np.where(v[:, 0] * sg > .05, v[:, 2] + .004, -1)) if np.ptp(q[0][:, 1]) > .15]
            if Q: q = max(Q, key=lambda q: q[:, 0].mean() * sg); vv, ff, _ = Y.serit(s.Yt, q, .0032, .0011, yum=2.5, adim=.013); s.giy("yan", vv, ff, np.asarray(renk) * .62)

    # ------------------------------------------------------------ benzetimli üst
    def ust(s, ad, renk, koyu, etek, yaka="capraz", kol=1.1, kol_gen=.012, gen=.020, kat=0.0, eri=None, eri_en=.012, biye_en=.0065, vy=1.150, ac=(.030, .062), yirt=0.0, dik=.030, bel=True, ucgen=6000, kare=32):
        """yaka: capraz | acik | dik. kol 0 = kolsuz. etek: kalçadan aşağı m. kat: alttaki giysinin üstüne binen katın payı. ac: açık önün yarı aralığı (etek, göğüs). yirt: yan yırtmaç boyu"""
        once = list(s.T.parca) if any(k in s.hedef for k in ("eri",)) else []; o, T, j = s.o, s.T, s.j; renk, koyu = np.asarray(renk, float), np.asarray(koyu, float); eri = koyu if eri is None else np.asarray(eri, float); et = s.kalca - etek * o; belY = s.belY; kk = kol if kol else .10; vy = vy * o
        B = T.govde_boru(et - .03, 1.19 * o, lambda y, A: (.013 + kat + gen * ss(belY, et, y) - (.004 if bel else 0) * np.exp(-((y - belY) / (.030 * o)) ** 2)) * o, sark=.10)
        def alan(p):
            d, fi, w = T.Y.isaretli(p, 8); kw = T.Y.al(T.kolW, fi, w); t = np.where(p[:, 0] > 0, T.kol_t(p, "Left")[0], T.kol_t(p, "Right")[0]); return Y.smin(d - (.0105 + kat + kw * (.006 + kol_gen * ss(.25, max(kk, .6), t))) * o + .3 * kw * ss(kk + (.14 if kol else .03), kk + (.24 if kol else .12), t), T.boru_uzak(p, B), .012)      # son terim: el / kol ucu kumaş hesabına girmez
        ust_y = 1.42 * o if yaka != "dik" else s.boyun + (dik + .03) * o; v, f = K.sdf_ag(alan, [-.62, et - .05, -.30], [.62, max(1.42 * o, ust_y), .32], h=s.sik, yum=1.5, duz=6); yk = s.boyun - .006 * o; nz = j["Neck"][2]; capr = lambda p: p[:, 0] - (-.030 * o + .62 * (p[:, 1] - vy)); on_x = lambda y: np.interp(y, [et, belY, 1.36 * o], [ac[0] * o, ac[0] * o, ac[1] * o])
        def ya(p):
            q = (yk - p[:, 1]) - .35 * (p[:, 2] - nz)
            if yaka == "dik": return (s.boyun + dik * o - p[:, 1]) - .45 * (p[:, 2] - nz)
            if yaka == "acik": return q
            return np.minimum(q, np.where(p[:, 2] > nz - .02, np.maximum(np.abs(p[:, 0] + .030 * o * ss(1.30 * o, vy, p[:, 1])) - .62 * (p[:, 1] - vy), vy - p[:, 1]), .05))
        v, f = K.kes(v, f, ya(v)); v, f = K.kes(v, f, v[:, 1] - et)
        if kol: v, f = s.kol_kes(v, f, -9, kol)
        else:
            for sd, y_ in Y.YON.items(): a, ax = s.omuz_ek(sd); v, f = K.kes(v, f, np.where(v[:, 0] * y_ > .05, s.kol_evi(v, sd), .05))
        if yaka == "acik": v, f = K.kes(v, f, np.where(v[:, 2] > 0, np.abs(v[:, 0]) - on_x(v[:, 1]), .05))
        if yirt: v, f = K.kes(v, f, np.where((np.abs(v[:, 0]) > .06) & (v[:, 1] < et + yirt * o), np.abs(v[:, 2] - .004) - .006 * o - .10 * np.maximum(et + yirt * o - v[:, 1], 0), .05))
        v, f = K.en_buyuk(v, f); v = K.kenar_duz(v, f, sig=.008); gv = ss(.06, .10, s.kol_uz(v)) if kol else np.ones(len(v)); rest = v.copy(); rest[:, 1] -= .050 * np.maximum(1.10 * o - v[:, 1], 0) * gv
        if kol:
            for sd, y_ in Y.YON.items(): a, b, c = j[sd + "UpperArm"], j[sd + "LowerArm"], j[sd + "Hand"]; t, d = T.kol_t(v, sd); m = (v[:, 0] * y_ > .06) & (d < .14); L1 = np.linalg.norm(b - a); D = np.where((t < 1)[:, None], nrm((b - a)[None]), nrm((c - b)[None])); rest += np.where(m[:, None], D * (.11 * L1 * ss(.45, 1.1, t))[:, None], 0)
        pin = np.full(len(v), .15); pin[np.abs(ya(v)) < .012] = 1
        if bel: pin = np.maximum(pin, np.exp(-((v[:, 1] - belY) / (.018 * o)) ** 2) * gv)
        if yaka == "acik": pin = np.maximum(pin, .85 * ((v[:, 2] > 0) & (np.abs(v[:, 0]) - on_x(v[:, 1]) < .012)))
        if not kol: pin = np.maximum(pin, .9 * np.max([(v[:, 0] * y_ > .05) & (s.kol_evi(v, sd) < .014 * o) for sd, y_ in Y.YON.items()], 0))
        v0 = v.copy()
        v = s.it(v, .0070)                                                                            # alttaki her kattan en az 7 mm dışarıda başlar
        rest = rest + v - v0
        asil = T.v, T.f; T.v, T.f = s.kalin(et - .06)
        for dn, par in enumerate((dict(egil=.9, ger=22), dict(egil=1.6, ger=14, kalite=12), dict(egil=2.5, ger=9, kalite=10, kay=4))):
            w = T.sim(ad, v, f, rest, np.maximum(pin, .15 + .10 * dn), (), kare=kare, mes=.004, **par); ky = np.linalg.norm(w - v, axis=1).max()
            if .002 < ky < .16: break
            print("%s: kumaş patladı (%.0f cm), deneme %d" % (ad, ky * 100, dn + 1))
        T.v, T.f = asil
        if not .002 < ky < .16: w = v.copy(); print("%s BENZETİMSİZ kaldı (%.1f cm)" % (ad, ky * 100))
        print("%s benzetim: en çok kayma cm %.1f" % (ad, np.linalg.norm(w - v, axis=1).max() * 100)); ks = v.copy(); v = K.duzle(s.it(K.duzle(w, f, 7), .0038, 1), f, 2); W = K.agirlik(v, f, T.Y, T.W, 40); ob = (.70 * np.exp(-(v[:, 0] / (.055 * o)) ** 2) * ss(s.kalca + .02 * o, s.kalca - .07 * o, v[:, 1]))[:, None]; hp = np.zeros(W.shape[1]); hp[T.P.i("Hips")] = 1; W = W * (1 - ob) + hp * ob; W = s.agir_ek(v, W) if s.agir_ek else W; s.yuzey(v, f, W); s.ks, s.v, s.f = ks, v, f; s.gizle(v, f, once) if once else None
        V2, F2, src, ast = K.kenarla(v, f, .0042, .030); T.ekle(ad, V2, F2, np.where((ast > .6)[:, None], koyu, s.boya(v, f, renk)[src]), W[src]); s.carp.append((v, f)); s.hedef.update({ad: ucgen, "biye": 420, "eri": 520, "kolevi": 160, "capraz": 200, ad + "_on": 900})
        if yaka == "capraz":                                                                          # giyenin solu üstte: ikinci kat 5 mm dışarıda
            n = K.normaller(v, f); sn = np.where((v[:, 2] > 0) & (np.abs(v[:, 0]) < .125 * o), np.minimum(capr(ks), .12 * o - np.abs(ks[:, 0])), -1); po, fo, no, wo = K.kes(v, f, sn, n, W); po, fo, no, wo = K.en_buyuk(po, fo, no, wo); fd = ss(0, .045, .12 * o - np.abs(po[:, 0])) * ss(0, .03, po[:, 2]); po = K.kenar_duz(po + nrm(no) * (-.0050 + .0096 * fd)[:, None], fo); V2, F2, src, ast = K.kenarla(po, fo, .0030, .008); T.ekle(ad + "_on", V2, F2, np.where((ast > .6)[:, None], koyu, s.boya(po, fo, renk)[src]), wo[src])
            s.on = (po, fo)
        for l in K.donguler(f):
            if len(l) < 24: continue
            P, S0 = v[l], ks[l]; ydi = np.abs(ya(S0))
            if yaka == "acik" and (np.abs(S0[:, 1] - et) < .005).sum() > 8:                                             # yaka + iki ön kenar tek band, etek ucu ayrı biye
                e_ = np.abs(S0[:, 1] - et) < .005; q = max(Y.bol_dongu(l, ~e_)[0], key=len); vv, ff, _ = Y.serit(s.Yt, v[q], eri_en * o, .0092, yum=2.5); s.giy("eri", vv, ff, eri)
                for q in Y.bol_dongu(l, e_)[0]:
                    if len(q) > 16: vv, ff, _ = Y.serit(s.Yt, v[q], biye_en * o, .0046, yum=2.0); s.giy("biye", vv, ff, koyu)
            elif ydi.mean() < .006: vv, ff, _ = Y.serit(s.Yt, P, eri_en * o, .0098, True, yum=2.5); s.giy("eri", vv, ff, eri)
            else: et_ = yaka == "capraz" and np.abs(S0[:, 0]).min() < .10 and S0[:, 1].min() < et + .02; vv, ff, _ = Y.serit(s.Yt, P, (.0105 if et_ else max(biye_en, .0085)) * o, .0108 if et_ else .0060, True, yum=2.2); s.giy("biye", vv, ff, koyu)
        if yaka == "capraz":
            Q = [q[0] for q in Y.kesit(v, f, np.where((v[:, 2] > 0) & (ks[:, 1] < vy + .006) & ((s.kol_uz(ks) > .085) if kol else True) & (np.abs(ks[:, 0]) < .20 * o), capr(ks), 1)) if np.ptp(q[0][:, 1]) > .06]
            if Q: vv, ff, _ = Y.serit(s.Yt, max(Q, key=len), eri_en * o, .0106, yum=3.0); s.giy("capraz", vv, ff, eri)
        if kol:
            for sd, y_ in Y.YON.items():
                a, ax = s.omuz_ek(sd); q = [q for q in Y.kesit(v, f, np.where(v[:, 0] * y_ > .04, (v - a) @ ax - .006 * o, -1)) if q[1]]
                if q: vv, ff, _ = Y.serit(s.Yt, q[0][0], .0032, .0012, True, yum=2.5); s.giy("kolevi", vv, ff, renk * .62)

    # ------------------------------------------------------------ bel: bez kuşak / ip / kemer
    def _yer(s, P, N, aci): k = int(np.argmin(np.linalg.norm(nrm(P * [1, 0, 1]) - yatay(aci), axis=1))); Z_ = nrm((N[k] * [1, 0, 1])[None])[0]; return P[k], np.cross(UP, Z_), Z_
    def halka(s, ad, y, en, kal, renk, egim=(0, 0), ic=.004, na=88): vv, ff, _, P, N = Y.halka(s.T, s.Yt, np.array([0, y, 0]), UP, en * s.o, kal, na=na, egim=egim, ic=ic); s.giy(ad, vv, ff, renk); a_, b_ = P + N * kal + UP * (en * s.o / 2 + .004), P + N * kal - UP * (en * s.o / 2 + .004); i = np.arange(na); k = (i + 1) % na; F = np.r_[np.c_[i, i + na, k + na], np.c_[i, k + na, k]]; V = np.r_[a_, b_]; nn = K.normaller(V, F); s.carp.append((V, F if (nn[:na] * N).sum() > 0 else F[:, ::-1])); return P, N
    def uclar(s, D, X_, Z_, renk, boylar=((-1, .120, .16), (1, .150, .05)), en=.0095):
        for sx, L_, eg in boylar: u = np.linspace(0, 1, 14); M = D + np.outer(u, -UP * L_ * s.o) + X_ * (sx * .007 + sx * eg * .10 * u)[:, None] * s.o + Z_ * (.004 + .010 * np.sin(u * np.pi * .8))[:, None]; G = np.stack([M + X_ * q * en * s.o for q in (-1, -.35, .35, 1)], 1); vv, ff = Y.levha(G, .0030); s.giy("uc", vv, ff, renk)
    def kusak(s, renk, kordon=None, aci=48, kat=3, uc=True):
        renk = np.asarray(renk, float); o = s.o; s.hedef.update(kusak=360, kordon=260)
        for i, (dy, en, kal, eg) in enumerate(((.020, .030, .0112, (.012, .008)), (-.004, .031, .0128, (-.010, .012)), (-.026, .028, .0108, (.010, -.012)))[:kat]): P, N = s.halka("kusak", s.belY + dy * o, en, kal, renk * (1.0 - .12 * (i == 1)), eg)
        if kordon is not None: P, N = s.halka("kordon", s.belY - .002 * o, .0095, .0172, kordon, ic=.003)
        p, X_, Z_ = s._yer(P, N, aci); D = p + Z_ * .014; vv, ff = Y.kutu(D, X_, UP, Z_, .0125 * o, .0135 * o, .0085, .0055); s.giy("dugum", vv, ff, renk * 1.05); s.uclar(D, X_, Z_, renk) if uc else None; s.bP, s.bN = P, N
    def ip(s, renk, aci=12):
        renk = np.asarray(renk, float); o = s.o; s.hedef["ip"] = 900
        for k, dy in ((0, -.0052), (1, .0052)):
            _, _, _, P, N = Y.halka(s.T, s.Yt, np.array([0, s.belY + dy * o, 0]), UP, .008, .004, na=160); a = np.arange(160) * 2 * np.pi / 160
            for fz in (0, np.pi): r = .0032 * o; u = a * 34 + fz + k; Q = P + N * (.0056 + r * .8 * np.cos(u))[:, None] + UP * (r * .8 * np.sin(u))[:, None]; vv, ff, _ = Y.supur(Q, N, np.tile(UP, (160, 1)), [(np.cos(q) * r, -np.sin(q) * r) for q in np.linspace(0, 2 * np.pi, 5, endpoint=False)], True); s.giy("ip", vv, ff, renk * (1.0 if fz else .86))
        p, X_, Z_ = s._yer(P, N, aci); D = p + Z_ * .012; vv, ff = Y.kutu(D, X_, UP, Z_, .0085 * o, .0095 * o, .0070, .0045); s.giy("dugum", vv, ff, renk * .94); s.uclar(D, X_, Z_, renk * .9, ((-1, .105, .10), (1, .125, .06)), .0042); s.bP, s.bN = P, N
    def kemer(s, renk, en=.030, dy=0.0):
        renk = np.asarray(renk, float); o = s.o; P, N = s.halka("kemer", s.belY + dy * o, en, .0085, renk); s.hedef["kemer"] = 300; p, X_, Z_ = s._yer(P, N, 0); m = p + Z_ * .0105; s.bP, s.bN = P, N
        for dx, dy_, bx, by in ((0, .0150, .0215, .0024), (0, -.0150, .0215, .0024), (.0195, 0, .0024, .0150), (-.0195, 0, .0024, .0150), (0, 0, .0017, .0140)): vv, ff = Y.kutu(m + X_ * dx * o + UP * dy_ * o, X_, UP, Z_, bx * o, by * o, .0020, .0011); s.giy("toka", vv, ff, METAL)
    def kese(s, renk, aci=205, boy=1.0):
        renk = np.asarray(renk, float); o = s.o * boy; p, X_, Z_ = s._yer(s.bP, s.bN, aci); D = p + Z_ * .028 - UP * .030 * o
        for q, c in ((Y.kutu(D, X_, UP, Z_, .034 * o, .030 * o, .0165, .008), renk), (Y.kutu(D + UP * .014 * o + Z_ * .004, X_, UP, Z_, .0355 * o, .0185 * o, .0160, .007), renk * .82), (Y.kutu(D - UP * .004 * o + Z_ * .0200, X_, UP, Z_, .0050, .0050, .0022, .0014), METAL)): s.giy("kese", *q, c)

    # ------------------------------------------------------------ uzuv parçaları
    def kilif(s, sargi=SARGI, renk=KOMUR):
        T, o, j = s.T, s.o, s.j; Yp = s.pant[3]; e = s.kv, s.kW, s.Yt; s.kv, s.kW, s.Yt = s.pant[0], s.pant[2], Yp; a, b = j["RightUpperLeg"], j["RightLowerLeg"]; ek = nrm((b - a)[None])[0]; s.hedef["bant"] = 160
        for i, (t_, e1, e2) in enumerate(((.50, .05, .04), (.57, -.05, .02), (.64, .03, -.05))): vv, ff, _, P, N = Y.halka(T, Yp, a + (b - a) * t_, ek, .030 * o, .0032 + .0006 * i, na=60, egim=(e1, e2), ic=.003); s.giy("bant", vv, ff, sargi * (1 - .05 * (i % 2)))
        vv, ff, _, P, N = Y.halka(T, Yp, a + (b - a) * .57, ek, .013 * o, .0062, na=60, ic=.003); s.giy("bant", vv, ff, renk); k = int(np.argmin(P[:, 0] + .25 * np.abs(P[:, 2]))); Zk = nrm((N[k] * [1, 0, 1])[None])[0]; Yv = -ek; Xk = nrm(np.cross(Yv, Zk)[None])[0]; m0 = P[k] + Zk * .017; W1 = np.zeros((1, T.W.shape[1])); W1[0, T.P.i("RightUpperLeg")] = 1
        for q, cc in ((Y.kutu(m0, Xk, Yv, Zk, .0225 * o, .0480 * o, .0115 * o, .0045), renk * 1.25), (Y.kutu(m0 + Yv * .028 * o + Zk * .0040, Xk, Yv, Zk, .0240 * o, .0215 * o, .0108 * o, .0040), renk * .95), (Y.kutu(m0 + Yv * .012 * o + Zk * .0170 * o, Xk, Yv, Zk, .0045, .0045, .0018, .0012), METAL)): T.ekle("kilif", q[0], q[1], cc, np.repeat(W1, len(q[0]), 0))
        s.kv, s.kW, s.Yt = e
    def _kol_kabuk(s, sd, pay, t0, t1):
        T = s.T; a, b = s.j[sd + "LowerArm"], s.j[sd + "Hand"]; lo, hi = np.minimum(a, b) - .07, np.maximum(a, b) + .07; vk, fk = K.sdf_ag(lambda p: T.Y.isaretli(p, 8)[0] - pay(T.kol_t(p, sd)[0]) * s.o, lo, hi, h=.0070, yum=1.0, duz=3); t, d = T.kol_t(vk, sd); vk, fk = K.kes(vk, fk, np.where(d < .09, np.minimum(t - t0, t1 - t) * .2, -1)); vk, fk = K.en_buyuk(vk, fk); vk = K.kenar_duz(vk, fk); return vk, fk, K.agirlik(vk, fk, T.Y, T.W, 8)
    def _orta(s, sd, vk, ek, t_):
        """kolun kendi kesitinin ortası (bilek eklemi derinin dibinde, oradan ölçülen halka inceliyordu)"""
        t, d = s.T.kol_t(vk, sd); q = vk[np.abs(t - t_) < .05]; X = nrm(np.cross(ek, UP)[None])[0]; Z = np.cross(ek, X); a, b = s.j[sd + "LowerArm"], s.j[sd + "Hand"]; m = a + (b - a) * (t_ - 1); return m + sum(x * (((q - m) @ x).max() + ((q - m) @ x).min()) / 2 for x in (X, Z))
    def kolluk(s, renk=DERI, t0=1.26, t1=1.95, kayis=(.90,), yanlar=("Left", "Right"), pay=.0085):
        renk = np.asarray(renk, float); s.hedef.update(kolluk=900, kayis=130); e = s.kv, s.kW, s.Yt
        for sd in yanlar:
            a, b = s.j[sd + "LowerArm"], s.j[sd + "Hand"]; ek = nrm((b - a)[None])[0]; vk, fk, Wk = s._kol_kabuk(sd, lambda t: pay, t0, t1); V2, F2, src, ast = K.kenarla(vk, fk, .0030, .010); s.T.ekle("kolluk", V2, F2, np.where((ast > .5)[:, None], renk * .7, s.boya(vk, fk, renk)[src]), Wk[src]); s.yuzey(vk, fk, Wk)
            for t_ in kayis: vv, ff, _, P_, N_ = Y.halka(s.T, s.Yt, s._orta(sd, vk, ek, 1 + t_), ek, .0105 * s.o, .0036, na=44, ic=.002); s.giy("kayis", vv, ff, renk * .6); i = int(np.argmax((N_ * [Y.YON[sd], 0, .4]).sum(1))); vv, ff = Y.kutu(P_[i] + N_[i] * .0045, nrm(np.cross(ek, N_[i])[None])[0], ek, N_[i], .0062, .0075, .0016, .001); s.giy("toka", vv, ff, METAL)
        s.kv, s.kW, s.Yt = e
    def kol_sargi(s, renk=SARGI, t0=1.15, t1=1.97, tur=8, yanlar=("Left", "Right"), pay=.0052):
        """ön kola üst üste binen düz bantlar (baldır sargısıyla aynı işçilik)"""
        renk = np.asarray(renk, float); s.hedef["ksargi"] = 170; e = s.kv, s.kW, s.Yt
        for sd in yanlar:
            a, b = s.j[sd + "LowerArm"], s.j[sd + "Hand"]; ek = nrm((b - a)[None])[0]; vk, fk, Wk = s._kol_kabuk(sd, lambda t: pay, t0 - .08, t1 + .04); s.yuzey(vk, fk, Wk); L = np.linalg.norm(b - a) * (t1 - t0); en = L / tur * 1.32
            for i in range(tur): vv, ff, *_ = Y.halka(s.T, s.Yt, s._orta(sd, vk, ek, t0 + (t1 - t0) * (i + .5) / tur), ek, en, .0030 + .0007 * (i % 2), na=52, egim=(.10, .05 * (-1) ** i), ic=.003); s.giy("ksargi", vv, ff, renk * (1 - .05 * (i % 2)))
        s.kv, s.kW, s.Yt = e
    def baldir_sargi(s, renk, ust_y): s.ayak = (np.asarray(renk, float), ust_y)

    # ------------------------------------------------------------ sırt arması: halka(lar) + isteğe bağlı çizgiler (x, y) birim çember içinde
    def arma(s, renk, r=.060, y=None, halkalar=(1.0,), cizgi=(), en=.0062):
        renk = np.asarray(renk, float); y = 1.170 * s.o if y is None else y; s.hedef["arma"] = 360
        def vur(U): U = np.asarray(U, float) * r * s.o; O = np.c_[U[:, 0], U[:, 1] + y, np.full(len(U), -.45)]; t = s.Yt.isin(O, np.tile([0, 0, 1.0], (len(U), 1)), .6)[0]; t = Y.g1(np.where(np.isfinite(t), t, .33), 2.5, mode="wrap" if len(U) == 48 else "nearest"); return O + np.c_[np.zeros((len(U), 2)), np.where(np.isfinite(t), t, .33)]
        a = np.linspace(0, 2 * np.pi, 48, endpoint=False)
        for h in halkalar: vv, ff, _ = Y.serit(s.Yt, vur(np.c_[np.cos(a), np.sin(a)] * h), en * s.o, .0022, True, yuk=.0004, yum=1.0); s.giy("arma", vv, ff, renk)
        for c in cizgi: vv, ff, _ = Y.serit(s.Yt, vur(Y.yeniden(np.asarray(c, float), 24)), en * s.o, .0022, yuk=.0004, yum=.6); s.giy("arma", vv, ff, renk)

    # ------------------------------------------------------------ boyun bezi: boynu saran yumuşak rulo + sarkan uçlar
    def atki(s, renk, kalin=.017, uc=((-1, .20, 30), (1, .15, 18)), dy=.0):
        renk = np.asarray(renk, float); o = s.o; a = np.linspace(0, 2 * np.pi, 72, endpoint=False); mer = np.array([0, s.boyun + (.012 + dy) * o, s.j["Neck"][2]]); D = np.stack([np.sin(a), 0 * a, np.cos(a)], 1); s.hedef["atki"] = 700
        t = s.T.Y.isin(np.tile(mer, (72, 1)), D, .3)[0]; r = np.where(np.isfinite(t), t, .06); r = Y.g1(r, 3, mode="wrap"); P = mer + D * (r + kalin * .75 * o)[:, None] - UP * ((.012 + .020 * np.cos(a)) * o)[:, None]; pr = np.stack([[(np.cos(q) * kalin * o * (1 + .14 * np.sin(3 * x_ + q * 2)), -np.sin(q) * kalin * 1.25 * o * (1 + .10 * np.cos(5 * x_ + q))) for q in np.linspace(0, 2 * np.pi, 10, endpoint=False)] for x_ in a]); vv, ff, _ = Y.supur(P, D, np.tile(UP, (72, 1)), pr, True); s.giy("atki", vv, ff, s.boya(vv, ff, renk, .8))
        for sx, L_, ac in uc:
            u = np.linspace(0, 1, 18); k = int(np.argmin(np.abs(np.degrees(a) - (ac * sx) % 360))); q0 = P[k] + D[k] * .004; M = q0 - np.outer(u, UP * L_ * o) + np.outer(u, X1 * sx * .012 * o); Tt = np.min([np.nan_to_num(K.Yuzey(*q).isin(np.c_[M[:, :2], np.full(18, .45)], np.tile([0, 0, -1.0], (18, 1)), .7)[0], nan=9, posinf=9) for q in s.carp], 0); M[:, 2] = np.where(Tt < 9, .45 - Tt + .0185, M[:, 2]); M[0] = q0; M = Y.yumusat(M, 1.2); G = np.stack([M + X1 * q * .021 * o * (.75 + .25 * u)[:, None] for q in (-1, -.4, .4, 1)], 1); vv, ff = Y.levha(G, .0036); s.giy("atki_uc", vv, ff, renk * .96)

    # ------------------------------------------------------------ bitiş
    def yaz(s, ad, klasor):
        s.T.sade(s.hedef); s.T.yaz("%s_%s" % (ad, s.g), klasor)
        if s.ayak is not None:                                                                       # sargı düz bacak duruşunda kurulur, dinlenme duruşunda birleşir
            import ayakkabi as AY_; A = AY_.Ayak(s.g, sargi=s.ayak[0]); [A.sargi(sd, s.ayak[1] + .014) for sd in getattr(s, "ayak_yan", Y.YON)]; q = "s_%s_%s" % (ad, s.g); A.T.yaz(q, "ayak"); L = [ham.oku("%s_%s" % (ad, s.g), klasor), ham.oku(q, "ayak")]; ham.yaz("%s_%s" % (ad, s.g), *(np.concatenate([x[k] for x in L]) for k in "vnc"), np.concatenate([x["W"] for x in L]), np.r_[L[0]["f"], L[1]["f"] + len(L[0]["v"])], klasor=klasor)
