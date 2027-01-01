"""Köylü kıyafetleri SIFIRDAN: 120 kaydın hepsi (godot/scripts/core/village_wear.gd, "o" tarifi) giysi.py parçalarıyla. Tasarım oyundaki kendi hâli: kesim, katman, renk aynı.
Aynı kesimin modeli bir kez kurulur (renksiz, köşe başına renk yuvası), renkleri koylu_boya.py verir.
python y_koylu.py <kesim no> <m|f>  → _tmp/kiyafet_bl/koylu/k<no>_<g>.bin     python y_koylu.py liste"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import json
from giysi import *
G5 = R(.5, .5, .5); BICIM = ("len", "rope", "sleeve", "open", "haori"); KL = "koylu"


def kesimler():
    """[(biçim sözlüğü, [set adları])], sıra sabit. Biçimi aynı olanların yalnız rengi farklı"""
    O = json.load(open(ham.R + "koylu_o.json")); S = {}
    for a, o in O.items(): k = tuple(sorted((q, v if q in BICIM else (round(float(v), 3) if q == "obi_w" else 1)) for q, v in o.items() if q != "haori_c")); S.setdefault(k, []).append(a)
    return [(dict(k), l) for k, l in S.items()]


class Koylu(Giysi):
    def __init__(s, sid, g):
        super().__init__(sid, g); s.yuva, s.harita = "top", {}; s.kos_ek = None; asil = s.T.ekle; A = s.T.P.ad
        def ekle(ad, v, f, c, W=None, n=None, tur=10, golge=True):
            p = asil(ad, v, f, c, W, n, tur, golge); a = np.asarray(c, float); p["yuva"] = "ten" if ad == "ten" else "metal" if a.ndim == 1 and np.allclose(a[:3], METAL) else s.harita.get(ad, s.yuva); return p
        s.T.ekle = ekle; s.kolI = [i for i, a in enumerate(A) if any(q in a for q in ("UpperArm", "LowerArm", "Hand"))]; s.bi = A.index
    def ren(s, yuva, **h): s.yuva, s.harita = yuva, h; return s

    def etek_W(s, alt, leg=.62, diz_pay=.0):
        """uzun etek: kalçadan aşağı iki uyluğa, dizden aşağı biraz baldıra bağlanır (iki bacak arasında yumuşak geçiş)"""
        def fn(v, W):
            y = v[:, 1]; t = np.clip((s.kalca - y) / max(.05, s.kalca - alt), 0, 1); w = np.minimum(t * 1.6, 1) * (leg + (.97 - leg) * ss(.045, .115, np.abs(v[:, 0]))); sg = ss(-.075, .075, v[:, 0]); q = diz_pay * ss(s.diz + .06, s.diz - .22, y); H = np.zeros_like(W); H[:, s.bi("Hips")] = 1 - w
            for sd, k in (("Left", sg), ("Right", 1 - sg)): H[:, s.bi(sd + "UpperLeg")] = w * k * (1 - q); H[:, s.bi(sd + "LowerLeg")] = w * k * q
            m = (ss(s.kalca - .10, s.kalca - .30, y) * (1 - ss(.02, .2, W[:, s.kolI].sum(1))))[:, None]; return W * (1 - m) + H * m
        return fn

    # ------------------------------------------------------------ en dış yüzey (bütün katlar) ve oradan ölçü
    def dis(s, alt=None, kolsuz=True):
        v, f = s.kalin((s.kalca - .30 * s.o) if alt is None else alt, .0095); v = K.duzle(v - K.normaller(v, f) * .0062, f, 2)      # bedenden uzaktaki ince kumaş örgüden düşmesin diye kalın ölçülür, sonra geri çekilir
        if kolsuz: _, fi, w = s.T.Y.isaretli(v, 8); t = np.maximum(s.T.kol_t(v, "Left")[0] * (v[:, 0] > 0), s.T.kol_t(v, "Right")[0] * (v[:, 0] < 0)); v, f = K.kes(v, f, .10 - np.where((np.abs(v[:, 0]) > .10) & (s.T.Y.al(s.T.kolW, fi, w) > .35), t, -1)); v, f = K.en_buyuk(v, f)[:2]
        s.D = K.Yuzey(v, f); s.Dv, s.Df = v, f; return s.D
    def vur(s, O, d):
        """dışarıdan içeri ışın: en dıştaki yüzey noktası (boşa giden komşudan doldurulur) + dışa bakan yön"""
        O, d = np.asarray(O, float), nrm(np.asarray(d, float)); t = s.D.isin(O, d, 1.2)[0]; ok = np.isfinite(t); t = np.interp(np.arange(len(t)), np.flatnonzero(ok), t[ok]) if ok.any() else np.full(len(t), np.nan); return O + d * t[:, None]
    def cevre(s, a, y): """açı (0 ön, + karakterin solu) ve yükseklikte en dış nokta"""; a, y = np.broadcast_arrays(np.asarray(a, float), np.asarray(y, float)); d = np.stack([np.sin(a), 0 * a, np.cos(a)], 1); return s.vur(np.c_[d[:, 0] * .7, y, d[:, 2] * .7 + s.j["Neck"][2] * .5], -d)
    def govde_kop(s, v):
        """süs parçasının ağırlığı yalnız gövde kumaşından (kol kumaşına yapışmasın)"""
        m = s.kW[:, s.kolI].sum(1) < .35; return Y.agirlik_kop(s.T, v, s.kv[m], s.kW[m])
    def kayis(s, ad, P, en, kal, kapali=True, yum=4.0, W=None, n=140):
        """en dış yüzeye gergin oturan bant"""
        P = Y.yumusat(Y.yeniden(P, n, kapali), yum, kapali); q, fi, w, _ = s.D.yakin(P); N = nrm(s.D.al(s.D.n, fi, w)); N = nrm(g1(N, 3, axis=0, mode="wrap" if kapali else "nearest")); u = np.maximum(((P - q) * N).sum(1), 0); P = q + N * np.minimum(u, .012)[:, None]; T_ = nrm(np.roll(P, -1, 0) - np.roll(P, 1, 0)) if kapali else nrm(np.gradient(P, axis=0))
        B = nrm(np.cross(N, T_)); r = kal * .4; vv, ff, _ = Y.supur(P, N, B, [(-.003, -en / 2), (kal - r, -en / 2), (kal, -en / 2 + r), (kal, en / 2 - r), (kal - r, en / 2), (-.003, en / 2)], kapali); s.T.ekle(ad, vv, ff, G5, s.govde_kop(vv) if W is None else W(vv)); return P, N

    # ------------------------------------------------------------ katmanlar
    def onluk(s, alt, yari=.135):
        """bel önlüğü: kuşağın üstünden bağlanan tek parça bez, aşağı serbest düşer"""
        o = s.o; s.dis(min(alt, s.kalca - .2) - .04, True); nu, nv = 21, 34; ust = s.belY + .030 * o; y = np.linspace(ust, alt, nv); x = np.linspace(-1, 1, nu); G = np.zeros((nu, nv, 3)); mz = s.j["Neck"][2] * .5; ac_ = x * yari / .135 * .92; H = np.stack([s.cevre(a_, y) for a_ in ac_]); H[:, :, 2] -= mz; rr = np.hypot(H[:, :, 0], H[:, :, 2]); rr = np.where(np.isfinite(rr), rr, np.nanmax(rr)); rr = gaussian_filter(rr, (1.2, 2.0), mode="nearest"); dy = y[0] - y[1]
        for j in range(1, nv): rr[:, j] = np.maximum(rr[:, j], rr[:, j - 1] - .01 * dy)
        rr = gaussian_filter(rr, (1.5, 1.5), mode="nearest") + .0120; a = ss(ust, alt, y)[None]; rr = rr + .006 * o * a * np.cos(x[:, None] * 7.5 + .6); G[:, :, 0] = np.sin(ac_)[:, None] * rr; G[:, :, 1] = y; G[:, :, 2] = np.cos(ac_)[:, None] * rr + mz; v, f = Y.levha(G, .0032); W = (s.kos_ek or s.etek_W(alt, .74))(v, s.govde_kop(v)); c = np.tile(G5, (len(v), 1)); k = np.zeros((nu, nv)); k[:, -2:] = 1; k[[0, -1]] = 1; kk = np.r_[k.ravel(), k.ravel(), np.ones(len(v) - 2 * nu * nv)] > .5; c[kk] *= .72; s.T.ekle("onluk", v, f, c, W); s.carp.append((G.reshape(-1, 3), K.izgara_yuz(nu, nv)))
        a = np.linspace(0, 2 * np.pi, 110, endpoint=False); s.dis(); P, N = s.kayis("onlukbag", s.cevre(a, np.full(110, ust - .008 * o)), .016 * o, .0040, W=s.govde_kop); k = int(np.argmin(np.abs(a - np.pi))); k = int(np.argmin(P[:, 2])); Z_ = nrm((N[k] * [1, 0, 1])[None])[0]; X_ = np.cross(UP, Z_); D = P[k] + Z_ * .008; e = s.kv, s.kW
        m = s.kW[:, s.kolI].sum(1) < .35; s.kv, s.kW = s.kv[m], s.kW[m]; s.giy("dugum", *Y.kutu(D, X_, UP, Z_, .011 * o, .011 * o, .007, .0045), G5); s.uclar(D, X_, Z_, G5, ((-1, .11, .22), (1, .13, .16)), .0075); s.kv, s.kW = e

    def kapitone(s, ad, et, ust):
        """yatay dikişli dolgulu yelek: dikiş aralarında kumaş kabarır, çukurda koyu iplik"""
        o = s.o; p = next(q for q in s.T.parca if q["ad"] == ad); ar = .052 * o; h = lambda y: np.abs(np.sin(np.pi * (y - et) / ar)) ** .55; n = K.normaller(p["v"], p["f"]); Yz = K.Yuzey(s.v, s.f); q, fi, w, _ = Yz.yakin(p["v"]); kn = nrm(Yz.al(Yz.n, fi, w)); dis_ = (n * kn).sum(1) > .3; from_ = s.v; ku = K.sinir(s.f)
        from scipy.spatial import cKDTree
        kd = cKDTree(from_[np.unique(ku)]).query(p["v"])[0]; p["v"] = p["v"] + kn * (dis_ * .0075 * o * h(p["v"][:, 1]) * ss(.004, .022, kd))[:, None]; p["c"] = p["c"] * (1 - .20 * (1 - h(p["v"][:, 1])) * dis_)[:, None]; s.hedef[ad] = 7500; nk = K.normaller(s.v, s.f); s.carp[-1] = (s.v + nk * (.0075 * o * h(s.v[:, 1]))[:, None], s.f)
        for i in range(1, 14):
            y = et + ar * i
            if y > ust: break
            for q, kap in Y.kesit(s.v, s.f, s.v[:, 1] - y):
                if len(q) > 12: vv, ff, _ = Y.serit(s.Yt, q, .0036, .0034, kap, yum=2.0, adim=.011); s.giy("dikis", vv, ff, G5 * .5)

    def sal(s):
        """omuz şalı: boyundan omuzlara dökülen kalın bez, arkada uzun; boyunda gevşek rulo"""
        o, T = s.o, s.T; gg = s.j["Chest"][1] if "Chest" in s.j else s.kalca + .25 * o; on, ar = s.boyun - .175 * o, s.boyun - .300 * o; v, f = s.kalin(ar - .05); Yk = K.Yuzey(v, f); nz = s.j["Neck"][2]
        t_ = lambda p: np.where(p[:, 0] > 0, T.kol_t(p, "Left")[0], T.kol_t(p, "Right")[0]); alan = lambda p: Yk.isaretli(p, 6)[0] - (.021 + .012 * ss(s.boyun - .05, ar, p[:, 1])) * o
        v, f = K.sdf_ag(alan, [-.42, ar - .04, -.26], [.42, s.boyun + .07 * o, .28], h=.0100, yum=2.6, duz=10); v, f = K.kes(v, f, (s.boyun + .004 * o - v[:, 1]) - .35 * (v[:, 2] - nz)); a = np.arctan2(v[:, 0], v[:, 2] - nz); v, f = K.kes(v, f, v[:, 1] - (on + (ar - on) * (.5 - .5 * np.cos(a)) + .010 * o * np.sin(a * 5)) - .10 * o * np.sin(a) ** 2 * 0); v, f = K.kes(v, f, .46 - t_(v) * (np.abs(v[:, 0]) > .12)); v, f = K.en_buyuk(v, f); v = K.kenar_duz(v, f, sig=.010)
        d = np.linalg.norm(v[:, [0, 2]] - [0, nz], axis=1); rest = v.copy(); bol = 1 + .16 * ss(.06, .20, d); rest[:, [0, 2]] = (v[:, [0, 2]] - [0, nz]) * bol[:, None] + [0, nz]; rest[:, 1] -= .10 * np.maximum(s.boyun - .03 - v[:, 1], 0); pin = np.where(s.boyun - v[:, 1] - .35 * (v[:, 2] - nz) < .016, 1.0, .02); asil = T.v, T.f; T.v, T.f = s.kalin(ar - .08)
        w = T.sim("sal", v, f, rest, pin, (), kare=34, egil=.7, ger=18, mes=.005); T.v, T.f = asil; ky = np.linalg.norm(w - v, axis=1).max(); assert ky < .20, "şal patladı"; v = K.duzle(s.it(K.duzle(w, f, 4), .0105, 1), f, 2); once = list(T.parca); W = K.agirlik(v, f, T.Y, T.W, 60); V2, F2, src, ast = K.kenarla(v, f, .0055, .030); T.ekle("sal", V2, F2, np.where((ast > .6)[:, None], G5 * .62, s.boya(v, f, G5, .6, .014, 10)[src]), W[src]); s.hedef["sal"] = 5200; s.carp.append((v, f)); s.yuzey(v, f, W); s.gizle(v, f, once, .014, .020)
        L = max(K.donguler(f), key=lambda l: np.ptp(v[l][:, 0]) + .001 * len(l)); vv, ff, _ = Y.serit(s.Yt, v[L], .0100 * o, .0050, True, yum=2.0); s.giy("biye", vv, ff, G5 * .66); s.atki(G5 * .96, .0205, ((-1, .150, 14), (1, .115, 26)), dy=.010)

    def pelerin(s):
        """hasır yağmur pelerini (mino): sırtta iki sıra, omuzda kısa yaka; saman demetleri tek tek"""
        o = s.o; r = np.random.default_rng(7); s.dis(s.kalca - .32 * o, True); D0 = s.D; W1 = s.govde_kop; nz = s.j["Neck"][2]
        ust_pay = 0
        def yol(a, y0, boy, D, n=9, acil=.10):
            """a açısında y0'dan başlayıp yüzeyi izleyerek aşağı sarkan yol (boy: metre)"""
            s.D = D; y = np.linspace(y0, y0 - boy * 1.02, 40); d = np.array([np.sin(a), 0, np.cos(a)]); P = s.vur(np.c_[np.full(40, d[0] * .7), y, np.full(40, d[2] * .7 + nz * .5)], np.tile(-d, (40, 1))); q = (P - [0, 0, nz * .5]) @ d
            for i in range(1, 40): q[i] = max(q[i], q[i - 1] - .10 * (y[0] - y[1]))
            q = g1(q, 2.0, mode="nearest") + ust_pay * o * (1 - np.linspace(0, 1, 40)) + .007 * o + acil * o * np.linspace(0, 1, 40) ** 1.4 * .35; P = np.c_[d[0] * q, y, d[2] * q + nz * .5]; u = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; t = np.linspace(0, min(boy, u[-1]), n); return np.stack([np.interp(t, u, P[:, k]) for k in range(3)], 1), d
        V, F, C, M = [], [], [], 0
        def demet(P, d, en, kal, ton, buk):
            nonlocal M
            n = len(P); T_ = nrm(np.gradient(P, axis=0)); X_ = nrm(np.cross(T_, d)); N = nrm(np.cross(X_, T_)); N = N * np.sign((N @ d))[:, None]; t = np.linspace(0, 1, n); e = en * (1 - .15 * t - .70 * ss(.72, 1, t)); P = P + X_ * (buk * t ** 2)[:, None] + N * (kal * .6 * np.sin(t * np.pi))[:, None]
            G = np.stack([P - X_ * e[:, None] / 2, P + N * (kal * (1 - .6 * t))[:, None], P + X_ * e[:, None] / 2, P - N * .0006], 1).reshape(-1, 3); i = np.arange(n - 1); f = []
            for k in range(4): a, b = i * 4 + k, i * 4 + (k + 1) % 4; f += [np.stack([a, b, b + 4], 1), np.stack([a, b + 4, a + 4], 1)]
            f = np.concatenate(f + [np.array([[(n - 1) * 4, (n - 1) * 4 + 1, (n - 1) * 4 + 2], [(n - 1) * 4, (n - 1) * 4 + 2, (n - 1) * 4 + 3]])]); q = G - G.mean(0); f = f if np.einsum("ij,ij->i", q[f[:, 0]], np.cross(q[f[:, 1]], q[f[:, 2]])).sum() > 0 else f[:, ::-1]; V.append(G); F.append(f + M); M += len(G); C.append(np.repeat(ton * (.80 + .26 * np.sin(np.clip(t * 1.2, 0, 1) * np.pi / 2)), 4)[:, None] * np.tile([1, 1.06, 1, .7], n)[:, None])
        def sira(y0, boy, a0, a1, say, en, D, acil, taban=True):
            A = np.linspace(a0, a1, say)
            if taban:                                                                                 # demetlerin altındaki koyu dolu kat: arası görünmez
                G = np.stack([yol(a, y0, boy * .90, D, 12, acil)[0] for a in np.linspace(a0, a1, 40)]); G = gaussian_filter(G, (1.5, .8, 0), mode="nearest"); v, f = Y.levha(G, .0030); s.T.ekle("minoalt", v, f, G5 * .52, W1(v)); s.D = K.Yuzey(*[np.r_[x, y_] for x, y_ in ((s.Dv, G.reshape(-1, 3)), (s.Df, K.izgara_yuz(*G.shape[:2]) + len(s.Dv)))])
            D2 = D
            for kat in range(2):
                for a in A + (kat * .5) * (A[1] - A[0]):
                    P, d = yol(a + r.normal(0, .004), y0 - (.004 if kat else 0), boy * r.uniform(.90, 1.06), D2, 8, acil); Nk = nrm(np.cross(nrm(np.cross(nrm(np.gradient(P, axis=0)), d)), nrm(np.gradient(P, axis=0)))); Nk = Nk * np.sign(Nk @ (d + UP * .5))[:, None]; demet(P + Nk * (.0060 + .0045 * kat), d, en * r.uniform(.85, 1.2), .0050 * o, r.uniform(.80, 1.12), r.normal(0, .008))
        sb = s.boyun; sira(sb - .150 * o, s.belY - s.kalca + .150 * o + (sb - s.belY - .150 * o) + .02 * o, np.pi - 1.12, np.pi + 1.12, 38, .0165 * o, D0, .16); sira(sb - .045 * o, .250 * o, np.pi - 1.05, np.pi + 1.05, 36, .0150 * o, D0, .22)
        s.dis(s.kalca - .1, False); Dk = s.D; ust_pay = .009; sira(sb - .004 * o, .160 * o, .62, 2 * np.pi - .62, 58, .0140 * o, Dk, .16)
        v, f, c = np.concatenate(V), np.concatenate(F), np.concatenate(C) * G5; W = np.zeros((len(v), s.kW.shape[1])); W[:] = Y.agirlik_kop(s.T, v, s.kv, s.kW); arka = v[:, 1] < sb - .14 * o; W[arka] = W1(v[arka]); s.T.ekle("mino", v, f, c, W, K.normaller(v, f))
        s.dis(s.kalca, True); a = np.linspace(0, 2 * np.pi, 90, endpoint=False); P, N = s.kayis("minoip", s.cevre(a, sb - .012 * o - .030 * o * (.5 + .5 * np.cos(a))), .012 * o, .0085); k = int(np.argmax(P[:, 2])); Z_ = R(0, 0, 1); s.giy("dugum", *Y.kutu(P[k] + Z_ * .010, X1, UP, Z_, .009 * o, .009 * o, .006, .004), G5 * .7); s.uclar(P[k] + Z_ * .012, X1, Z_, G5 * .7, ((-1, .085, .3), (1, .100, .2)), .0045)

    def kurk(s):
        """kürk yaka: boynu saran kalın tüylü halka. Yüzeyi öbek öbek, tutamlar kökte halkaya gömülü, ucu sivri; dış kenarı testere gibi"""
        o = s.o; r = np.random.default_rng(3); s.dis(s.kalca, True); nz = s.j["Neck"][2]; n = 96; a = np.linspace(0, 2 * np.pi, n, endpoint=False); y = s.boyun + (.006 - .062 * (.5 + .5 * np.cos(a)) ** 1.6) * o; P = Y.yumusat(s.cevre(a, y), 3.5, True); d = np.stack([np.sin(a), 0 * a, np.cos(a)], 1); m = P + d * .017 * o; kal = .027 * o
        W_ = lambda v: .6 * Y.agirlik_kop(s.T, v, s.kv, s.kW) + .4 * s.govde_kop(v); q = np.linspace(0, 2 * np.pi, 14, endpoint=False); pr = np.stack([np.c_[np.cos(q), -np.sin(q) * 1.10] * (kal * (1 + .10 * np.sin(q * 4 + x * 21) * np.cos(x * 13 + q) + .05 * np.sin(x * 47 + q * 3)))[:, None] for x in a]); v, f, _ = Y.supur(m, d, np.tile(UP, (n, 1)), pr, True); s.T.ekle("kurk", v, f, G5 * .90, W_(v)); V, F, C, M = [], [], [], 0
        for sira, (fi, uz, say, en) in enumerate(((-82, .050, 40, .0125), (-50, .052, 44, .0130), (-18, .048, 44, .0125), (14, .044, 42, .0120), (46, .040, 36, .0115), (78, .034, 30, .0105))):
            for i in range(say):
                g_ = (i + .5 * (sira % 2) + r.normal(0, .15)) / say * n; i0 = int(g_) % n; i1 = (i0 + 1) % n; w = g_ - np.floor(g_); c0 = m[i0] * (1 - w) + m[i1] * w; dd = nrm((d[i0] * (1 - w) + d[i1] * w)[None])[0]; e = np.radians(fi + r.normal(0, 6)); yon = dd * np.cos(e) + UP * np.sin(e); T_ = np.cross(UP, dd); te = nrm((-UP * np.cos(e) + dd * np.sin(e))[None])[0]; L = uz * o * r.uniform(.85, 1.2)
                kok = c0 + yon * kal * .80 - te * L * .20; uc = kok + te * L + yon * L * .30 - UP * L * .12 + T_ * L * r.normal(0, .20); ort = kok * .55 + uc * .45 + yon * L * .13; ge = en * o * r.uniform(.85, 1.15)
                g = np.array([kok - T_ * ge * .8, kok + yon * ge * .55, kok + T_ * ge * .8, ort - T_ * ge * .75, ort + yon * ge * .45, ort + T_ * ge * .75, uc]); f = np.array([(0, 1, 4), (0, 4, 3), (1, 2, 5), (1, 5, 4), (3, 4, 6), (4, 5, 6), (2, 0, 3), (2, 3, 5), (5, 3, 6)]); q_ = g - g.mean(0); f = f if np.einsum("ij,ij->i", q_[f[:, 0]], np.cross(q_[f[:, 1]], q_[f[:, 2]])).sum() > 0 else f[:, ::-1]; V.append(g); F.append(f + M); M += 7; t = r.uniform(.94, 1.06); C.append(np.r_[np.full(3, .90), np.full(3, 1.0), 1.10] * t)
        v, f = np.concatenate(V), np.concatenate(F); nn = K.normaller(v, f); yq = K.Yuzey(*Y.supur(m, d, np.tile(UP, (n, 1)), [(np.cos(x) * kal, -np.sin(x) * kal * 1.1) for x in q], True)[:2]); _, fi_, w_, _ = yq.yakin(v); nn = nrm(nn * .45 + nrm(yq.al(yq.n, fi_, w_)) * .55); s.T.ekle("kurktuy", v, f, np.concatenate(C)[:, None] * G5, W_(v), nn)

    def capraz_kayis(s):
        """sol omuzdan sağ kalçaya çanta kayışı + kalçada bez torba"""
        o = s.o; s.dis(); a = R(.088 * o, s.boyun - .020 * o, 0); b = R(-.150 * o, s.belY - .045 * o, 0); d = nrm((b - a)[None])[0]; nn = R(d[1], -d[0], 0); L = Y.kesit(s.Dv, s.Df, (s.Dv - a) @ nn); P, N = s.kayis("kayis", max(L, key=lambda q: np.ptp(q[0][:, 1]))[0], .030 * o, .0085, yum=5, W=lambda v: Y.agirlik_kop(s.T, v, s.kv, s.kW)); k = int(np.argmin(np.abs(P[:, 0] - P[:, 0].min()) + .3 * np.abs(P[:, 2]))); Zk = nrm((N[k] * [1, 0, 1] + [-.6, 0, .1])[None])[0]; Xk = np.cross(UP, Zk); D = P[k] + Zk * .040 * o - UP * .075 * o
        nu, nv = 24, 11; A = np.linspace(0, 2 * np.pi, nu, endpoint=False); V = []
        for j in range(nv): t = j / (nv - 1); w = (.030 + .046 * np.sin(np.pi * min(t * .62 + .16, 1)) ** .8) * o * (1 if j < nv - 1 else .55); dr = w * (.52 + .06 * np.sin(A * 3 + 1)); V.append(D + Xk * (np.cos(A) * w)[:, None] + Zk * (np.sin(A) * dr)[:, None] + np.outer((.070 - t * .150) * o + .004 * np.sin(A * 4) * (j == 0), UP))
        V = np.concatenate(V); f = []
        i = np.arange(nu); i2 = (i + 1) % nu
        for j in range(nv - 1): f += [np.stack([j * nu + i, j * nu + i2, (j + 1) * nu + i2], 1), np.stack([j * nu + i, (j + 1) * nu + i2, (j + 1) * nu + i], 1)]
        V = np.r_[V, [V[:nu].mean(0) - UP * .004, V[-nu:].mean(0)]]; f += [np.stack([np.full(nu, nv * nu), i2, i], 1), np.stack([np.full(nu, nv * nu + 1), (nv - 1) * nu + i, (nv - 1) * nu + i2], 1)]; f = np.concatenate(f); q = V - V.mean(0); f = f if np.einsum("ij,ij->i", q[f[:, 0]], np.cross(q[f[:, 1]], q[f[:, 2]])).sum() > 0 else f[:, ::-1]; W = s.govde_kop(np.tile(P[k], (len(V), 1))); W[:] = 0; W[:, s.bi("Hips")] = 1; s.yuva = "torba"; s.T.ekle("torba", V, f, G5 * (1 - .18 * (np.linspace(0, 1, len(V))[:, None] ** 2)), W); m = D + UP * .052 * o; vv, ff, _ = Y.supur(m + Xk * np.cos(A)[:, None] * .050 * o + Zk * np.sin(A)[:, None] * .030 * o, nrm(Xk * np.cos(A)[:, None] + Zk * np.sin(A)[:, None]), np.tile(UP, (nu, 1)), [(np.cos(q) * .0045, -np.sin(q) * .0045) for q in np.linspace(0, 2 * np.pi, 6, endpoint=False)], True); W2 = np.zeros((len(vv), W.shape[1])); W2[:, s.bi("Hips")] = 1; s.T.ekle("torbaip", vv, ff, G5 * .55, W2)

    def tasuki(s):
        """kol bağı: iki omuzdan geçip sırtta çaprazlanan tek uzun bant"""
        o = s.o; s.dis(); sy = s.boyun - .030 * o; ky = s.boyun - .215 * o; P = []
        for sg in (1, -1):                                                                            # omuz üstü → sırtta karşı koltuk altı → yan → ön → karşı omuz üstü
            t = np.linspace(0, 1, 26); xs = abs(s.j["LeftUpperArm"][0]); x = sg * (.66 - 1.56 * t) * xs; y = sy - .012 * o + (ky - sy) * t; P.append(s.vur(np.c_[x, y, np.full(26, -.6)], np.tile([0, 0, 1.0], (26, 1)))); a = np.linspace(np.pi + 1.10, 2 * np.pi - 1.05, 16) if sg > 0 else np.linspace(np.pi - 1.10, 1.05, 16); P.append(s.cevre(a, np.full(16, ky)))
            t = np.linspace(0, 1, 20); P.append(s.vur(np.c_[-sg * (.84 - .18 * t) * xs, ky + (sy - ky) * t, np.full(20, .6)], np.tile([0, 0, -1.0], (20, 1)))); ust = P[-1][-1]
        L = np.concatenate(P); s.kayis("tasuki", L[np.isfinite(L).all(1)], .0175 * o, .0095, yum=3.0, n=300, W=lambda v: Y.agirlik_kop(s.T, v, s.kv, s.kW))

    def bel_kese(s):
        o = s.o; s.dis(); y = s.belY - .030 * o; a = np.linspace(0, 2 * np.pi, 110, endpoint=False); P, N = s.kayis("aletkemer", s.cevre(a, np.full(110, y)), .020 * o, .0055); s.bP, s.bN = P + N * .002, N; e = s.kv, s.kW; m = s.kW[:, s.kolI].sum(1) < .35; s.kv, s.kW = s.kv[m], s.kW[m]; [s.kese(G5, q, .88) for q in (42, -42, 150)]; s.kv, s.kW = e


# ================================================================ kesim → model
def kur(no, g):
    b, L = kesimler()[no]; G = Koylu("koylu%d" % no, g); o = G.o; ln, acik, kisa, sar = b["len"], b.get("open"), b.get("sleeve") == "short", "wraps" in b; r = np.random.default_rng(no)
    pa = G.ay + (.40 * (G.diz - G.ay) if sar else .058 * o); alt = dict(hip=G.kalca - .200 * o, knee=G.diz + .015 * o, ankle=.135 * o)[ln]; G.ren("inner").ic(G5, kol=0 if (acik or not kisa) else 1.90, yaka=.036 if acik else .008, egim=.40 if acik else .62); G.ren("pants").pantolon(G5, pa, .012 if sar else .007 if ln == "hip" else .003, yig=sar, dikis=ln != "ankle")
    G.sik = dict(hip=.0094, knee=.0104, ankle=.0125)[ln]; G.agir_ek = G.etek_W(alt, .70 if ln == "hip" else .74, .62 if ln == "ankle" else 0) if ln != "hip" else None; kw = dict(kol=1.10, kol_gen=.026) if kisa else dict(kol=1.84, kol_gen=.040); G.ren("top", eri="col", capraz="col")
    G.ust("kosode", G5, G5 * .60, (G.kalca - alt) / o, "acik" if acik else "capraz", gen=dict(hip=.030, knee=.045, ankle=.070)[ln], eri=G5, eri_en=.030 if acik else .024, ac=(.040, .052), yirt=.0 if ln == "hip" else (.16 if ln == "knee" else .22), ucgen=dict(hip=6000, knee=6800, ankle=7600)[ln], **kw)
    if not acik: G.carp.append(G.on)
    kos_ek = G.agir_ek; G.ten_kol(1.66 if not kisa else 1.885, 1.99); G.ten_gogus(G.boyun - .004)
    G.ren("obi"); ark = ln == "ankle" and g == "f"
    if b.get("rope"): G.ip(G5, aci=int(r.integers(-30, 40)) if "apron" not in b else 100)
    else: G.kusak(G5, uc="apron" not in b, aci=118 if "apron" in b else 180 if ark else int(r.integers(-55, 60)), kat=3 if b.get("obi_w", 0) >= .04 or ln == "ankle" else 2)
    G.carp.append(kusak_carp(G)); G.sik = .0094; G.kos_ek = kos_ek
    if "apron" in b: G.ren("apron").onluk(alt + .03 * o if ln == "ankle" else G.diz - .02 * o, .118 if "haori" in b else .135)
    if "haori" in b:
        uz = b["haori"] == "long"; ha = (G.kalca - .120 * o) if not uz else G.diz + .045 * o; G.agir_ek = kos_ek; G.evi = .026; G.koltuk = .130; G.sik = .0104 if uz else .0094; G.ren("haori_c", eri="haori_c"); G.ust("haori", G5, G5 * .60, (G.kalca - ha) / o, "acik", kol=0, gen=.052 if uz else .034, kat=.0145, eri=G5 * .66, eri_en=.022, ac=(.080 if uz else .072, .062), bel=False, ucgen=6400 if uz else 5000)
        if "back" in b: G.ren("back").arma(G5, .044, halkalar=(1.0, .32), en=.0075)
    elif "back" in b and "vest" not in b and "mino" not in b and "shawl" not in b: G.ren("back").arma(G5, .062, halkalar=(1.0, .70, .22), en=.0085)
    G.agir_ek = kos_ek
    if "vest" in b:
        qu = "quilt" in b; ve = .100; G.evi = .028; G.koltuk = .130; G.sik = .0094; k_ = .0145 + (.0135 if "haori" in b else 0); G.ren("vest", eri="quilt" if qu else "vest"); G.ust("yelek", G5, G5 * .66, ve, "acik", kol=0, gen=.022, kat=k_, eri=G5 * (1.0 if qu else .70), eri_en=.022 if qu else .017, biye_en=.012 if qu else .0085, ac=(.052, .056), bel=False)
        if qu: G.harita = {}; G.kapitone("yelek", G.kalca - ve * o, G.boyun - .06 * o)
    G.agir_ek = None
    if "pouches" in b: G.ren("pouches").bel_kese()
    if "tasuki" in b: G.ren("tasuki").tasuki()
    if "sash" in b: G.ren("sash").capraz_kayis()
    if "mino" in b: G.ren("mino").pelerin()
    if "shawl" in b: G.ren("shawl").sal()
    if "fur" in b: G.ren("fur").kurk()
    if "tenugui" in b: G.ren("tenugui").atki(G5, .0125, ((-1, .185, 24), (1, .150, 20)), dy=.012 if "fur" in b else .004)
    if sar: G.baldir_sargi(G5, pa)
    return G, b


def kusak_carp(G):
    """kuşak da üst katların çarptığı yüzey"""
    L = [p for p in G.T.parca if p["ad"] in ("kusak", "ip")]; n = np.cumsum([0] + [len(p["v"]) for p in L]); return np.concatenate([p["v"] for p in L]), np.concatenate([p["f"] + k for p, k in zip(L, n)])


def yaz(G, no, b):
    import ayakkabi as AY_; T, g, ad = G.T, G.g, "k%d_%s" % (no, G.g); T.sade({k: v for k, v in G.hedef.items()}); T.yaz(ad, KL); P = [[p["ad"], len(p["v"]), p["yuva"]] for p in T.parca]; L = [ham.oku(ad, KL)]
    if G.ayak is not None: A = AY_.Ayak(g, sargi=G5); [A.sargi(sd, G.ayak[1] + .014) for sd in Y.YON]; A.T.yaz("s_" + ad, "ayak"); L.append(ham.oku("s_" + ad, "ayak")); P += [[p["ad"], len(p["v"]), "wraps"] for p in A.T.parca]
    n = np.cumsum([0] + [len(x["v"]) for x in L]); ham.yaz(ad, *(np.concatenate([x[k] for x in L]) for k in "vnc"), np.concatenate([x["W"] for x in L]), np.concatenate([x["f"] + k for x, k in zip(L, n)]), klasor=KL); json.dump(P, open(ham.R + KL + "/" + ad + ".parca.json", "w")); print("BITTI", ad, "köşe", n[-1], "üçgen", sum(len(x["f"]) for x in L))


from scipy.ndimage import gaussian_filter, gaussian_filter1d as g1
if __name__ == "__main__":
    if sys.argv[1] == "liste": [print(i, len(l), " ".join(k if v in (1, True) else "%s=%s" % (k, v) for k, v in b.items() if k not in ("top", "col", "obi", "pants")), "|", ",".join(x[6:] for x in l)) for i, (b, l) in enumerate(kesimler())]
    else: G, b = kur(int(sys.argv[1]), sys.argv[2]); yaz(G, int(sys.argv[1]), b)
