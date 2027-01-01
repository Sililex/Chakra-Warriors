"""Kendi tasarımımız olan kıyafetler için ek parçalar (y_koylu.Koylu üstüne): zırh + lamlar, omuz levhası / pullar, sırt pelerini, kalça levhası, kalın burgu ip, indirilmiş başlık, hakama, çapraz bant, saçak.
Tasarımın kendisi oyundaki hâlden gelir (y_ozgun.py tarifleri)."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from giysi import *
from y_koylu import Koylu, kusak_carp
from scipy.ndimage import gaussian_filter, gaussian_filter1d as g1
from scipy.spatial import cKDTree


class Ozgun(Koylu):
    def __init__(s, sid, g): super().__init__(sid, g); s.kos_ek = None; s.duz = {}
    def renk(s, c): return np.asarray(c, float)
    def bel_kop(s, v):
        """bel parçalarının ağırlığı bedenin gövdesinden: son giyilen kat omuz örtüsüyse kuşak kollarla oynuyordu"""
        m = s.T.kolW < .3; return Y.agirlik_kop(s.T, v, s.T.v[m], s.T.W[m])

    def halka(s, ad, y, en, kal, renk, *a, **h):
        """kuşak / kemer: son katın bele inmediği kıyafette (kısa zırh, örtü) en dış yüzeye oturur"""
        A = np.arange(24) * np.pi / 12; ok = np.isfinite(s.Yt.isin(np.tile([0, y, 0.0], (24, 1)), np.c_[np.sin(A), 0 * A, np.cos(A)], .35)[0]).mean()
        if ok > .8: return super().halka(ad, y, en, kal, renk, *a, **h)
        e = s.Yt, s.kv, s.kW; m = s.T.kolW < .3; s.dis(s.kalca - .15, True); s.Yt = s.D; s.kv, s.kW = s.T.v[m], s.T.W[m]; r = super().halka(ad, y, en, kal, renk, *a, **h); s.Yt, s.kv, s.kW = e; return r

    # ------------------------------------------------------------ altlık: içlik + pantolon + baldır sargısı
    def alt(s, ic, pant, kol=0, sargi=SARGI, pa=.40, bol=.010, kilif=False, yaka=.036, hak=None):
        y = s.ay + pa * (s.diz - s.ay); s.ic(ic, kol=kol, yaka=yaka)
        if hak is None: s.pantolon(pant, y, bol)
        else: y = s.hakama(pant, bol=hak); sargi = None
        if kilif: s.kilif()
        if sargi is not None: s.baldir_sargi(sargi, y)
        s.pant_renk = np.asarray(pant, float); return y

    def hakama(s, renk, pa=None, bol=.040, plise=11):
        """geniş pilili pantolon: üst kısım kalçaya oturan pantolon, ağdan aşağısı bacak başına düzgün pilili boru (sütunlar pileyle hizalı: keskin, temiz kat)"""
        from scipy.spatial import cKDTree
        from scipy.ndimage import gaussian_filter1d as g1
        o = s.o; renk = np.asarray(renk, float); pa = s.ay + .060 * o if pa is None else pa; n0 = len(s.T.parca); hip = s.j["LeftUpperLeg"][1]; yc = hip - .135 * o; s.pantolon(renk, s.diz, .0, yig=False, dikis=False); p = next(q for q in s.T.parca[n0:] if q["ad"] == "pant")
        v, W0, F = s.pant[0], s.pant[2], s.pant[3].f; T = cKDTree(v); I = lambda y, i, m: np.interp(y, [s.ay, s.diz, hip], [m(s.j["LeftFoot"][i]), m(s.j["LeftLowerLeg"][i]), m(s.j["LeftUpperLeg"][i])]); NR = 26
        def agir(q, W):
            y = q[:, 1]; k = ss(hip - .03 * o, hip - .20 * o, y)[:, None]; alt = ss(s.diz + .17 * o, s.diz - .12 * o, y) * .86; A = np.zeros_like(W)
            for sd, y_ in Y.YON.items(): m = q[:, 0] * y_ > 0; A[m, s.T.P.ad.index(sd + "UpperLeg")] = (1 - alt)[m]; A[m, s.T.P.ad.index(sd + "LowerLeg")] = alt[m]
            return W * (1 - k) + A * k
        uu = np.array([0, .035, .14, .36, .62, .87, .945]); us = np.concatenate([(k + uu) / plise for k in range(plise)]); an = us * 2 * np.pi - np.pi; nk = len(an); fr = np.mod(us * plise, 1); h = np.where(fr < .88, (fr / .88) ** 1.25, (1 - fr) / .12); koy = np.exp(-(np.minimum(fr, 1 - fr) / .05) ** 2); PV, PF, PW, PC = [], [], [], []; TV = []
        for sd, ba in Y.YON.items():
            m = (np.abs(v[:, 1] - yc) < .014) & (v[:, 0] * ba > 0); d = np.c_[(v[m, 0] - ba * I(yc, 0, abs)) * ba, v[m, 2] - I(yc, 2, float)]; a = np.arctan2(d[:, 0], d[:, 1]); q = np.argsort(a); g = np.linspace(-np.pi, np.pi, 90, endpoint=False); r0 = g1(np.interp(g, a[q], np.linalg.norm(d, axis=1)[q], period=2 * np.pi), 2, mode="wrap"); r = np.interp(an, g, r0, period=2 * np.pi); R_ = []; C_ = []
            for k in range(-1, NR + 3):
                y = yc - (yc - pa) * k / NR if k <= NR else pa + .012 * (k - NR - 1) * o ; ic = max(0, k - NR); t = float(ss(yc + .01, pa, np.array(y))); ek = bol * o * t * (1 - .60 * ss(.15, 1, -np.sin(an))); pl = (h - .42) * (.017 * o * float(ss(yc, yc - .16 * o, np.array(y)))) * ss(-1.0, -.6, np.sin(an)); rr = r + .0012 + ek + pl - (.0045 * ic); x = ba * I(y, 0, abs) + ba * np.sin(an) * rr; x = ba * np.maximum(x * ba, .0055 + .002 * h); R_.append(np.c_[x, np.full(nk, y), I(y, 2, float) + np.cos(an) * rr]); C_.append(renk * ((1 - .46 * koy * float(ss(yc, yc - .10 * o, np.array(y)))) * (1 - .10 * h * 0) * (.55 if ic > 1 else .72 if ic == 1 else 1))[:, None])
            q = np.concatenate(R_); nr = len(R_); a_, b_ = np.meshgrid(np.arange(nr - 1), np.arange(nk), indexing="ij"); e = lambda i_, j_: i_ * nk + j_ % nk; f = np.concatenate([np.c_[e(a_, b_).ravel(), e(a_ + 1, b_).ravel(), e(a_ + 1, b_ + 1).ravel()], np.c_[e(a_, b_).ravel(), e(a_ + 1, b_ + 1).ravel(), e(a_, b_ + 1).ravel()]]); u = q[f]; ns = np.cross(u[:, 1] - u[:, 0], u[:, 2] - u[:, 0]); dis = u.mean(1) - np.c_[ba * I(u.mean(1)[:, 1], 0, abs), u.mean(1)[:, 1], I(u.mean(1)[:, 1], 2, float)]; f = f if np.einsum("ij,ij->i", ns, dis)[: len(f) // 2].sum() > 0 else f[:, ::-1]
            dd, ix = T.query(q, k=4); w = 1 / (dd + 1e-3); w /= w.sum(1, keepdims=True); W = agir(q, np.einsum("ij,ijk->ik", w, W0[ix])); s.T.ekle("hakama", q, f, np.concatenate(C_), W); PV.append(q); PF.append(f); PW.append(W)
        W1 = agir(p["v"], p["W"]); vv, ff, cc, ww = K.kes(p["v"], p["f"], p["v"][:, 1] - yc + .004, np.asarray(p["c"], float), W1); p.update(v=vv, f=ff, c=cc[:, :3], W=ww / ww.sum(1, keepdims=True), n=None)
        uv, uf, uw = K.kes(v, F, v[:, 1] - yc, agir(v, W0)); L = [(uv, uf, uw)] + list(zip(PV, PF, PW)); k = np.cumsum([0] + [len(q[0]) for q in L]); V = np.concatenate([q[0] for q in L]); F2 = np.concatenate([q[1] + a for q, a in zip(L, k)]); W2 = np.concatenate([q[2] for q in L]); W2 /= W2.sum(1, keepdims=True)
        for i, (cv, cf) in enumerate(s.carp):
            if cv is v or (len(cv) == len(v) and np.allclose(cv[:5], v[:5])): s.carp[i] = (V, F2)
        s.pant = (V, F2, W2, K.Yuzey(V, F2)); s.yuzey(V, F2, W2); return pa

    # ------------------------------------------------------------ sert zırh: gövdeyi saran levha; lam > 0: yatay dilimler alttan üste biner
    def zirh(s, renk, ust=.075, alt=.020, lam=0, pay=.011, kenar=None, ad="zirh", yaka=.42, askı=True, evi=.034, acik_yan=False, parlak=1.0):
        o = s.o; renk = np.asarray(renk, float); kenar = renk * .62 if kenar is None else np.asarray(kenar, float); y1, y0 = s.boyun - ust * .35 * o, s.belY + alt * o; v, f = s.kalin(y0 - .06, .0075); v = K.duzle(v, f, 26); n = K.normaller(v, f); v = v + n * pay * o; v = K.duzle(v, f, 10); _, fi, w = s.T.Y.isaretli(v, 8); t = np.maximum(s.T.kol_t(v, "Left")[0] * (v[:, 0] > 0), s.T.kol_t(v, "Right")[0] * (v[:, 0] < 0)); v, f = K.kes(v, f, .30 - np.where((np.abs(v[:, 0]) > .10) & (s.T.Y.al(s.T.kolW, fi, w) > .5), t, -1)); v, f = K.en_buyuk(v, f)[:2]; e = s.evi, s.koltuk; s.evi, s.koltuk = evi, .150
        nz = s.j["Neck"][2]; v, f = K.kes(v, f, (y1 - v[:, 1]) - yaka * (v[:, 2] - nz) * np.where(v[:, 2] > nz, 1, .25)); v, f = K.kes(v, f, v[:, 1] - y0)
        for sd, y_ in Y.YON.items(): v, f = K.kes(v, f, np.where(v[:, 0] * y_ > .05, s.kol_evi(v, sd), .05))
        s.evi, s.koltuk = e; v, f = K.en_buyuk(v, f)
        if acik_yan: v, f = K.kes(v, f, np.where(v[:, 1] < s.boyun - .16 * o, np.abs(v[:, 2] - .004) - .010 * o, .05))
        v = K.kenar_duz(v, f, sig=.007); s.carp.append((v + K.normaller(v, f) * (.0055 + (.0065 if lam else 0)), f)); W = K.agirlik(v, f, s.T.Y, s.T.W, 70); W[:, s.kolI] *= .35; W /= W.sum(1, keepdims=True); s.zv, s.zf, s.zW = v, f, W
        if not lam: L = [(v, f, W)]
        else:
            L = []; h = (s.boyun - .155 * o - y0) / lam; n = K.normaller(v, f)
            for k in range(lam + 1):
                a = y0 + k * h; b = a + h * 1.16 if k < lam else 9; q = np.minimum(v[:, 1] - a, b - v[:, 1]); vk, fk, nk, Wk = K.kes(v, f, q, n, W); t = np.clip((vk[:, 1] - a) / h, 0, 1.2); vk = vk + nrm(nk) * (.0072 * o * (1 - t))[:, None]; L.append((vk, fk, Wk))
        for vk, fk, Wk in L:
            for F_ in s._adalar(fk, len(vk)):
                u, F2 = np.unique(F_, return_inverse=True); vv, FF, ww = vk[u], F2.reshape(-1, 3), Wk[u]
                if len(FF) < 30: continue
                V2, F3, src, ast = K.kenarla(vv, FF, .0050, .016); c = s.boya(vv, FF, renk, .5, .010)[src]; s.T.ekle(ad, V2, F3, np.where((ast > .5)[:, None], kenar, c), ww[src]); Yz = K.Yuzey(vv, FF); ek = s.kv, s.kW; s.kv, s.kW = vv, ww
                for l in K.donguler(FF):
                    if len(l) > 14: q, g_, _ = Y.serit(Yz, vv[l], .0075 * o, .0062, True, yum=1.6); s.giy(ad + "k", q, g_, kenar)
                s.kv, s.kW = ek
        s.hedef.update({ad: 4200, ad + "k": 420}); s.zY = K.Yuzey(v, f); return v, f                       # kuşak / kemer alttaki kumaşa oturmaya devam eder

    def _adalar(s, f, n): m, l = K.bol_l(f, n) if hasattr(K, "bol_l") else _bil(f, n); return [f[l[f[:, 0]] == i] for i in np.unique(l[f[:, 0]])]

    # ------------------------------------------------------------ omuz levhası. sekil: yuvarlak | koseli | pul | yaprak. kat: alt alta binen dilim sayısı
    def omuzluk(s, renk, yan=("Left", "Right"), sekil="koseli", kat=1, boy=.120, genis=.105, kenar=None, uc_renk=None, kal=.0055, cik=.020, seritler=None, ad="omuz"):
        o = s.o; renk = np.asarray(renk, float); kenar = renk * .60 if kenar is None else np.asarray(kenar, float); s.dis(s.kalca, False); D = s.D
        for sd in yan:
            y_ = Y.YON[sd]; a, b = s.j[sd + "UpperArm"], s.j[sd + "LowerArm"]; ax = nrm((b - a)[None])[0]; ust = nrm((UP - ax * (UP @ ax))[None])[0]; yn = np.cross(ax, ust); yn = yn * np.sign(yn[2]); kok = a - ax * .028 * o + ust * .004
            def nokta(t, u):
                """t: koldan aşağı (m), u: açı (0 üst dış, + ön) → en dış kumaş + pay"""
                d = nrm(np.cos(u)[..., None] * ust + np.sin(u)[..., None] * yn); O = kok + ax * t[..., None]; P = O.reshape(-1, 3); dd = d.reshape(-1, 3); q = D.isin(P + dd * .22, -dd, .30)[0]; r = np.where(np.isfinite(q), .22 - q, .055); r = r.reshape(t.shape); return O, d, r
            adet = kat; bk = boy / (1 + .62 * (adet - 1))
            for k in range(adet):
                nu, nv = 23, 13; U = np.linspace(-1, 1, nu); T_ = np.linspace(0, 1, nv); uu, tt = np.meshgrid(U, T_, indexing="ij"); yk = genis / .060
                if sekil == "yuvarlak": e = np.sqrt(np.clip(1 - (np.abs(tt - .42) / .60) ** 2.4, .0, 1)); aci = uu * yk * .80 * np.maximum(e, .12)
                elif sekil == "yaprak": aci = uu * yk * .72 * np.maximum(np.sin(np.pi * np.clip(tt * .86 + .12, 0, 1)) ** .75, .04)
                elif sekil == "pul": aci = uu * yk * .74 * np.where(tt < .55, 1, np.sqrt(np.clip(1 - ((tt - .55) / .47) ** 2, .01, 1)))
                else: aci = uu * yk * .74 * (1 + .10 * tt)
                t0 = k * bk * .62; tm = (t0 + tt * bk) * o; O, d, r = nokta(tm, aci); r = gaussian_filter(np.maximum(r, np.median(r) * .8), (3.0, 2.0), mode="nearest"); kab = (.010 + cik * (tt ** 1.3) * .6 + .0065 * (adet - 1 - k) + (.012 * (1 - uu ** 2) * np.sin(np.pi * np.clip(tt, 0, 1)) if sekil == "yuvarlak" else 0)) * o; G = O + d * (r + kab)[..., None]
                v, f = Y.levha(G, kal); W = np.zeros((len(v), s.T.W.shape[1])); W[:, s.bi(sd + "UpperArm")] = .80; W[:, s.bi(sd + "Shoulder")] = .20; s.T.ekle(ad, v, f, s.boya(v, f, renk * (1 - .06 * (k % 2)), .4, .010), W)
                cev = np.concatenate([G[:, 0], G[-1, 1:], G[::-1, -1][1:], G[0, ::-1][1:-1]]); Dd = np.concatenate([d[:, 0], d[-1, 1:], d[::-1, -1][1:], d[0, ::-1][1:-1]]); cev = Y.yeniden(cev + Dd * kal * .5, 90, True); Nn = nrm(Y.yeniden(Dd, 90, True)); T2 = nrm(np.roll(cev, -1, 0) - np.roll(cev, 1, 0)); B2 = nrm(np.cross(Nn, T2)); rr = .0036 * o
                vv, ff, _ = Y.supur(cev, Nn, B2, [(np.cos(q) * rr, -np.sin(q) * rr) for q in np.linspace(0, 2 * np.pi, 7, endpoint=False)], True); s.T.ekle(ad + "k", vv, ff, kenar if uc_renk is None or k < adet - 1 else np.asarray(uc_renk, float), np.repeat(W[:1], len(vv), 0))
                for (pu, en, cr) in (seritler or ()):                                                       # levha üstünde şerit: pu(t) → u
                    q = np.linspace(.05, .95, 20); uq = np.clip(np.array([pu(x) for x in q]), -.96, .96); gi = np.stack([np.interp(uq * 0 + uq, U, U)], 0)[0]; i = (gi + 1) / 2 * (nu - 1); i0 = np.clip(i.astype(int), 0, nu - 2); w = (i - i0)[:, None]; jq = q * (nv - 1); j0 = np.clip(jq.astype(int), 0, nv - 2); wj = (jq - j0)[:, None]
                    al = lambda A: (A[i0, j0] * (1 - w) + A[i0 + 1, j0] * w) * (1 - wj) + (A[i0, j0 + 1] * (1 - w) + A[i0 + 1, j0 + 1] * w) * wj
                    P = al(G) + al(d) * kal * .9; N = nrm(al(d)); T2 = nrm(np.gradient(P, axis=0)); B2 = nrm(np.cross(N, T2)); vv, ff, _ = Y.supur(P, N, B2, [(-.002, -en * o / 2), (.0022, -en * o / 2), (.0022, en * o / 2), (-.002, en * o / 2)]); s.T.ekle(ad + "s", vv, ff, np.asarray(cr, float), np.repeat(W[:1], len(vv), 0))
            t = np.linspace(0, 2 * np.pi, 60, endpoint=False); O, d, r = nokta(np.full(60, .070 * o), t); P = O + d * (g1(r, 3, mode="wrap") + .001)[:, None]; T2 = nrm(np.roll(P, -1, 0) - np.roll(P, 1, 0)); B2 = nrm(np.cross(d, T2)); vv, ff, _ = Y.supur(P, d, B2, [(-.002, -.006 * o), (.0034, -.005 * o), (.0034, .005 * o), (-.002, .006 * o)], True); s.T.ekle(ad + "b", vv, ff, kenar * .8, np.repeat(W[:1], len(vv), 0))   # kola tutan kayış
        s.hedef[ad] = 520; s.hedef[ad + "k"] = 420

    # ------------------------------------------------------------ omuz örtüsü (kısa pelerin): kollar dirseğe kadar altta
    def omuz_ortu(s, renk, on=.185, ark=.300, kol=.48, dalga=.010, kenar=None, bant=None, acik=False, rulo=True, uc=None, sacak=False):
        """boyundan omuzlara dökülen örtü. on / ark: boyundan aşağı boy; acik: önü açık"""
        o, T = s.o, s.T; renk = np.asarray(renk, float); kenar = renk * .64 if kenar is None else np.asarray(kenar, float); nz = s.j["Neck"][2]; a_, b_ = s.boyun - on * o, s.boyun - ark * o; dip = min(a_, b_); v, f = s.kalin(dip - .05); Yk = K.Yuzey(v, f); t_ = lambda p: np.where(p[:, 0] > 0, T.kol_t(p, "Left")[0], T.kol_t(p, "Right")[0])
        v, f = K.sdf_ag(lambda p: Yk.isaretli(p, 6)[0] - (.022 + .014 * ss(s.boyun - .05, dip, p[:, 1])) * o, [-.46, dip - .04, -.28], [.46, s.boyun + .07 * o, .30], h=.0108, yum=2.6, duz=10); v, f = K.kes(v, f, (s.boyun + .004 * o - v[:, 1]) - .35 * (v[:, 2] - nz)); a = np.arctan2(v[:, 0], v[:, 2] - nz); v, f = K.kes(v, f, v[:, 1] - (a_ + (b_ - a_) * (.5 - .5 * np.cos(a)) + dalga * o * np.sin(a * 5))); v, f = K.kes(v, f, kol - t_(v) * (np.abs(v[:, 0]) > .12))
        if acik: v, f = K.kes(v, f, np.where(v[:, 2] > nz, np.abs(v[:, 0]) - (.018 + .10 * (s.boyun - v[:, 1])) * o, .05))
        v, f = K.en_buyuk(v, f)[:2]; v = K.kenar_duz(v, f, sig=.008); d = np.linalg.norm(v[:, [0, 2]] - [0, nz], axis=1); rest = v.copy(); bol = 1 + .16 * ss(.06, .20, d); rest[:, [0, 2]] = (v[:, [0, 2]] - [0, nz]) * bol[:, None] + [0, nz]; rest[:, 1] -= .10 * np.maximum(s.boyun - .03 - v[:, 1], 0); pin = np.where(s.boyun - v[:, 1] - .35 * (v[:, 2] - nz) < .016, 1.0, .03)
        asil = T.v, T.f; T.v, T.f = s.kalin(dip - .08); w = T.sim("ortu", v, f, rest, pin, (), kare=34, egil=.8, ger=18, mes=.005); T.v, T.f = asil; ky = np.linalg.norm(w - v, axis=1).max(); w = v if ky > .20 else w; print("örtü kayma cm %.1f" % (ky * 100)); v = K.duzle(s.it(K.duzle(w, f, 4), .0105, 1), f, 2); once = list(T.parca); W = K.agirlik(v, f, T.Y, T.W, 60)
        V2, F2, src, ast = K.kenarla(v, f, .0055, .030); T.ekle("ortu", V2, F2, np.where((ast > .6)[:, None], renk * .62, s.boya(v, f, renk, .6, .010)[src]), W[src]); s.gizle(v, f, once); s.carp.append((v, f)); s.yuzey(v, f, W); s.hedef["ortu"] = 5200
        for l in K.donguler(f):
            if len(l) > 24 and (v[l][:, 1].mean() < s.boyun - .06 * o or acik): vv, ff, _ = Y.serit(s.Yt, v[l], (.0100 if bant is None else bant) * o, .0052, True, yum=2.0); s.giy("biye", vv, ff, kenar)
        if rulo: s.atki(renk * .96, .0195, uc or (), dy=.010)
        return v, f

    # ------------------------------------------------------------ sırt pelerini: omuzlardan sarkan uzun parça, arkada; yirtik: etek ucu dişli
    def sirt_pelerin(s, renk, alt, aci=1.30, kenar=None, bant=.012, dal=.011, yirtik=0.0, ac=.34, ust=None, astar=None):
        o = s.o; renk = np.asarray(renk, float); kenar = renk * .64 if kenar is None else np.asarray(kenar, float); s.dis(min(alt - .04, s.kalca - .2), True); nz = s.j["Neck"][2] * .5; nu, nv = 57, 44; ust = s.boyun - .016 * o if ust is None else ust; y = ust + (alt - ust) * np.linspace(0, 1, nv) ** 1.35; A = np.linspace(np.pi - aci, np.pi + aci, nu); H = np.stack([s.cevre(a_, y) for a_ in A]); r = np.hypot(H[:, :, 0], H[:, :, 2] - nz); r = np.where(np.isfinite(r), r, np.nanmedian(r)); r = np.minimum(r, .30 * o); r = gaussian_filter(r, (2.5, 1.5), mode="nearest")
        for j in range(1, nv): r[:, j] = np.maximum(r[:, j], r[:, j - 1] - .004 * o / nv * 10 * 0 + ac * (y[j - 1] - y[j]) * .35)
        t = ((ust - y) / (ust - alt))[None]; r = gaussian_filter(r, (2.0, 1.5), mode="nearest") + (.012 + .010 * t) * o; u = np.linspace(-1, 1, nu)[:, None]; r = r + dal * o * (t ** .8) * (np.cos(u * 15.0) + .4 * np.cos(u * 27 + 1)); yy = np.tile(y, (nu, 1)); 
        if yirtik: rr = np.random.default_rng(4); dis = np.interp(np.linspace(0, 1, nu), np.linspace(0, 1, 15), rr.uniform(0, 1, 15) * np.where(np.arange(15) % 2, 1, .15)); yy = ust + (yy - ust) * (1 - yirtik * dis[:, None])
        G = np.stack([np.sin(A)[:, None] * r, yy, np.cos(A)[:, None] * r + nz], 2); v, f = Y.levha(G, .0050); W = s.govde_kop(v); W = (s.kos_ek or s.etek_W(alt, .55, .35))(v, W); c = s.boya(v, f, renk, .5, .012); s.T.ekle("pelerin", v, f, c, W); s.hedef["pelerin"] = 4200; Yz = K.Yuzey(G.reshape(-1, 3), K.izgara_yuz(nu, nv)); e = s.kv, s.kW, s.Yt; s.kv, s.kW = v, W
        cev = np.concatenate([G[0, :], G[1:, -1], G[-1, ::-1][1:]]); N = nrm(np.stack([cev[:, 0], 0 * cev[:, 0], cev[:, 2] - nz], 1)); T2 = nrm(np.gradient(cev, axis=0)); B = nrm(np.cross(N, T2)); en = min(bant, .011) * o
        if bant > .02: Tk = cKDTree(Y.yeniden(cev, 900)); s.renkle(("pelerin",), lambda v, w=bant * o: w - Tk.query(v)[0], kenar)      # geniş şerit kumaşın kendisinde: kıvrımda kopmaz
        vv, ff, _ = Y.supur(cev, N, B, [(-.0045, -en / 2), (.0045, -en / 2), (.0045, en / 2), (-.0045, en / 2)]); s.giy("pelkenar", vv, ff, kenar); s.kv, s.kW, s.Yt = e; s.carp.append((v, f)); return G

    # ------------------------------------------------------------ kalça levhaları: kemerden sarkan sert parçalar
    def kalca_levha(s, renk, acilar=(-62, 0, 62), boy=.150, en=.052, lam=1, kenar=None, uc_renk=None, ust=None, ad="kalca", bag=None, sivri=0.0):
        o = s.o; renk = np.asarray(renk, float); kenar = renk * .60 if kenar is None else np.asarray(kenar, float); s.dis(s.kalca - boy * o - .08, True); nz = s.j["Neck"][2] * .5; ust = s.belY - .020 * o if ust is None else ust
        for a in acilar:
            a = np.radians(a); lb = boy / (1 + .80 * (lam - 1)); W = None
            for k in range(lam):
                y = np.linspace(ust - k * lb * .80 * o, ust - (k * .80 + 1) * lb * o, 8); u = np.linspace(-1, 1, 11); aa = a + u[:, None] * np.arcsin(np.clip(en / .155, 0, .95)) * (1 + .06 * np.linspace(0, 1, 8)[None]); yy = np.tile(y, (11, 1)) + (sivri * o * (1 - np.abs(u[:, None])) * -(np.linspace(0, 1, 8)[None] ** 3)); P = s.cevre(aa.ravel(), np.maximum(yy.ravel(), y[-1])).reshape(11, 8, 3); r = np.hypot(P[..., 0], P[..., 2] - nz); r = np.where(np.isfinite(r), r, np.nanmedian(r))
                for j in range(1, 8): r[:, j] = np.maximum(r[:, j], r[:, j - 1])
                r = gaussian_filter(r, (2, 1.2), mode="nearest") + (.013 + .0055 * (lam - 1 - k) * -1 + .0075 * np.linspace(0, 1, 8)[None] + .004 * k) * o; G = np.stack([np.sin(aa) * r, yy, np.cos(aa) * r + nz], 2); v, f = Y.levha(G, .0052)
                if W is None: W = np.zeros((1, s.T.W.shape[1])); W[0, s.bi("Hips")] = .55; q = np.sin(a); W[0, s.bi("LeftUpperLeg")] = .45 * ss(-.35, .35, q); W[0, s.bi("RightUpperLeg")] = .45 * (1 - ss(-.35, .35, q))
                s.T.ekle(ad, v, f, s.boya(v, f, renk * (1 - .06 * (k % 2)), .4, .010), np.repeat(W, len(v), 0)); cev = np.concatenate([G[:, 0], G[-1, 1:], G[::-1, -1][1:], G[0, ::-1][1:-1]]); N = nrm(np.stack([cev[:, 0], 0 * cev[:, 0], cev[:, 2] - nz], 1)); cev = Y.yeniden(cev + N * .0026, 60, True); N = nrm(Y.yeniden(N, 60, True)); T2 = nrm(np.roll(cev, -1, 0) - np.roll(cev, 1, 0)); B = nrm(np.cross(N, T2)); rr = .0034 * o; vv, ff, _ = Y.supur(cev, N, B, [(np.cos(q) * rr, -np.sin(q) * rr) for q in np.linspace(0, 2 * np.pi, 6, endpoint=False)], True); s.T.ekle(ad + "k", vv, ff, kenar if uc_renk is None or k < lam - 1 else np.asarray(uc_renk, float), np.repeat(W, len(vv), 0))
        s.hedef[ad] = 260; s.hedef[ad + "k"] = 260

    # ------------------------------------------------------------ kalın burgu ip kuşak (+ arkada iri fiyonk)
    def halat(s, renk, r=.0135, kat=1, fiyonk=False, y=None, uc=True, aci=None):
        o = s.o; renk = np.asarray(renk, float); s.dis(s.kalca - .15, True); a = np.linspace(0, 2 * np.pi, 200, endpoint=False); s.hedef["halat"] = 2600; W_ = s.bel_kop
        for k in range(kat):
            yk = (s.belY if y is None else y) + (k - (kat - 1) / 2) * r * 2.0 * o; P = Y.yumusat(s.cevre(a, np.full(200, yk)), 3, True); P = np.where(np.isfinite(P), P, 0); N = nrm(P * [1, 0, 1] - [0, 0, s.j["Neck"][2] * .5]); M = P + N * r * .9 * o
            for fz in range(3): u = a * 26 + fz * 2 * np.pi / 3; Q = M + (N * np.cos(u)[:, None] + UP * np.sin(u)[:, None]) * r * .52 * o; vv, ff, _ = Y.supur(Q, N, np.tile(UP, (200, 1)), [(np.cos(q) * r * .56 * o, -np.sin(q) * r * .56 * o) for q in np.linspace(0, 2 * np.pi, 7, endpoint=False)], True); s.T.ekle("halat", vv, ff, renk * (1 - .10 * fz), W_(vv))
        i = int(np.argmin(np.abs(a - aci))) if aci is not None else int(np.argmin(M[:, 2])) if fiyonk else int(np.argmin(np.abs(a - .5))); Z_ = nrm((N[i] * [1, 0, 1])[None])[0]; X_ = np.cross(UP, Z_); D = M[i] + Z_ * r * 1.1 * o; e = s.kv, s.kW; m = s.T.kolW < .3; s.kv, s.kW = s.T.v[m], s.T.W[m]; s.giy("dugum", *Y.kutu(D, X_, UP, Z_, r * 1.35 * o, r * 1.45 * o, r * .95 * o, r * .6 * o), renk * .95); s.bP, s.bN = M, N
        def boru(Q, r_, c): T2 = nrm(np.gradient(Q, axis=0)); N2 = nrm(np.cross(T2, X_ * .3 + Z_)); B2 = nrm(np.cross(T2, N2)); u = np.linspace(0, len(Q) * 1.1, len(Q)); [s.giy("ipuc", *Y.supur(Q + (N2 * np.cos(u + z)[:, None] + B2 * np.sin(u + z)[:, None]) * r_ * .5, N2, B2, [(np.cos(q) * r_ * .62, np.sin(q) * r_ * .62) for q in np.linspace(0, 2 * np.pi, 6, endpoint=False)][::-1])[:2], c * (1 - .08 * (z > 1))) for z in (0, np.pi)]
        if fiyonk:
            for sx in (-1, 1): t = np.linspace(0, 1, 26); Q = D + X_ * (sx * .125 * o * np.sin(np.pi * t) ** .9 * (1 - .15 * t))[:, None] + UP * (.055 * o * np.sin(2 * np.pi * t) - .020 * o * np.sin(np.pi * t))[:, None] + Z_ * (.012 * np.sin(np.pi * t))[:, None]; boru(Q, r * .78 * o, renk)
        if uc:
            for sx, L_ in ((-1, .150), (1, .190)): t = np.linspace(0, 1, 18); Q = D - UP * (L_ * o * t)[:, None] + X_ * (sx * (.012 + .020 * t) * o)[:, None] + Z_ * (.006 * np.sin(t * 3))[:, None]; boru(Q, r * .62 * o, renk); vv, ff = Y.kutu(Q[-1] - UP * .012 * o, X_, UP, Z_, r * .75 * o, .016 * o, r * .7 * o, .004); s.giy("ipuc", vv, ff, renk * .82)
        s.kv, s.kW = e

    # ------------------------------------------------------------ omuzdan karşı kalçaya düz bant (çanta yok). ters: diğer omuz
    def capraz_bant(s, renk, en=.034, ters=False, kal=.0060, toka=False, ad="bantc"):
        o = s.o; renk = np.asarray(renk, float); s.dis(); g_ = -1 if ters else 1; a = R(g_ * .088 * o, s.boyun - .020 * o, 0); b = R(-g_ * .150 * o, s.belY - .030 * o, 0); d = nrm((b - a)[None])[0]; nn = R(d[1], -d[0], 0); L = Y.kesit(s.Dv, s.Df, (s.Dv - a) @ nn); n0 = len(s.T.parca); P, N = s.kayis(ad, max(L, key=lambda q: np.ptp(q[0][:, 1]))[0], en * o, kal, yum=5, W=lambda v: Y.agirlik_kop(s.T, v, s.kv, s.kW)); s.T.parca[-1]["c"] = np.tile(renk, (len(s.T.parca[-1]["v"]), 1)) if s.T.parca[-1]["c"].ndim > 1 else renk
        if toka: k = int(np.argmax(P[:, 2] - .3 * np.abs(P[:, 1] - (s.boyun - .17 * o)) * 3)); Z_ = N[k]; Tk = nrm((P[(k + 1) % len(P)] - P[k - 1])[None])[0]; X_ = np.cross(Tk, Z_); s.giy("toka", *Y.kutu(P[k] + Z_ * .006, X_, Tk, Z_, en * .62 * o, .013 * o, .0032, .0018), METAL)
        return P, N

    # ------------------------------------------------------------ sırta inmiş başlık: ensede kalın kıvrım + omuzlar arasında torba
    def baslik_inik(s, renk, ic=None, boy=.150):
        o = s.o; renk = np.asarray(renk, float); ic = renk * .55 if ic is None else np.asarray(ic, float); s.dis(s.kalca, True); nz = s.j["Neck"][2]; nu, nv = 41, 15; A = np.linspace(np.pi - 1.75, np.pi + 1.75, nu); T_ = np.linspace(0, 1, nv); e = np.sin(np.linspace(0, np.pi, nu)) ** .7; G = np.zeros((nu, nv, 3))
        for i, a in enumerate(A):
            y0 = s.boyun + (.030 * e[i] - .055 * (1 - e[i])) * o; L = boy * (.30 + .70 * e[i] ** 1.2) * o; ys = y0 - L * T_; P = s.cevre(np.full(nv, a), ys); d = np.array([np.sin(a), 0, np.cos(a)]); r = np.nan_to_num((P - [0, 0, nz * .5]) @ d, nan=.07); r = np.maximum.accumulate(g1(r, 1.0, mode="nearest")); kab = (.010 + .046 * e[i] * np.sin(np.pi * T_ ** .62) ** .8) * o; G[i] = d * (r + kab)[:, None] + UP * ys[:, None] + [0, 0, nz * .5]
        G = gaussian_filter(G, (1.4, .7, 0), mode="nearest"); v, f = Y.levha(G, .0070); W = Y.agirlik_kop(s.T, v, s.kv, s.kW); W[:, s.kolI] *= .2; W /= W.sum(1, keepdims=True); s.T.ekle("baslik", v, f, s.boya(v, f, renk, .5, .010), W); s.hedef["baslik"] = 1500; m = G[:, 0] + nrm(np.stack([np.sin(A), 0 * A, np.cos(A)], 1)) * .002; D = np.stack([np.sin(A), 0 * A, np.cos(A)], 1); rr = .0125 * o * (.55 + .45 * e); pr = np.stack([[(np.cos(q) * x, -np.sin(q) * x * 1.15) for q in np.linspace(0, 2 * np.pi, 9, endpoint=False)] for x in rr]); vv, ff, _ = Y.supur(m, D, np.tile(UP, (nu, 1)), pr); Wv = Y.agirlik_kop(s.T, vv, s.kv, s.kW); s.T.ekle("baslikr", vv, ff, renk * .92, Wv)


def _bil(f, n):
    import scipy.sparse as sp
    from scipy.sparse.csgraph import connected_components
    return connected_components(sp.csr_matrix((np.ones(2 * len(f)), (np.r_[f[:, 0], f[:, 1]], np.r_[f[:, 1], f[:, 2]])), (n, n)), False)
