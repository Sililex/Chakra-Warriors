"""Ozgun üstüne ikinci parça takımı: cep, yama + dikiş, düğme, çizgi / tel, file örgü, kaplama (kumaş üstünde alan), manşet, uyluk bandı, kaval plakası, boncuk, kapitone kol."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ozgun import *
from ozgun import Ozgun as Oz1
ALTIN, KREM = R(.80, .62, .26), R(.84, .81, .73)
altigen = lambda r, n=6: [(np.cos(q) * r, -np.sin(q) * r) for q in np.linspace(0, 2 * np.pi, n, endpoint=False)]


class Ozgun(Oz1):
    def __init__(s, sid, g): super().__init__(sid, g); s.yuva = "diger"; s._dn = None; s.sid = sid; s.son_is = []
    # ------------------------------------------------------------ kumaşın kendisine işlenen renk: ağ sadeleştikten sonra tam renk sınırından kesilir (kıvrımda kopmaz, köşe rengi bulanmaz)
    def yaz(s, ad, klasor): s.T.sade(s.hedef); [h() for h in s.son_is]; s.son_is = []; s.hedef = {}; super().yaz(ad, klasor)
    def _bol(s, p, dilim):
        """dilim(v, f) → [(yüz maskesi, [alan...], renk|None)]: her dilim alanların hepsi > 0 olan parça; None = kumaşın rengi"""
        v, f, c, W = p["v"], p["f"], np.asarray(p["c"], float)[:, :3], p["W"]; n = K.normaller(v, f) if p["n"] is None else p["n"]; P = []; tab = np.median(c, 0).mean() + 1e-6
        for m, al, renk in dilim(v, f):
            if not m.any(): continue
            q = K.ayikla(v, f[m], c, W, n, np.stack(al, 1)); v_, f_, a_ = q[0], q[1], list(q[2:])
            for k in range(len(al)):
                if len(f_) == 0: break
                v_, f_, *a_ = K.kes(v_, f_, a_[3][:, k], *a_)
            if len(f_): P.append((v_, f_, a_[0] if renk is None else np.clip(np.asarray(renk, float) * np.clip(a_[0].mean(1, keepdims=True) / tab, .35, 1.25), 0, 1), a_[1], a_[2]))
        k = np.cumsum([0] + [len(q[0]) for q in P]); p.update(v=np.concatenate([q[0] for q in P]), f=np.concatenate([q[1] + a for q, a in zip(P, k)]), c=np.concatenate([q[2] for q in P]), W=np.concatenate([q[3] for q in P]), n=nrm(np.concatenate([q[4] for q in P])))
    def renkle(s, adlar, alan, renk):
        """alan(v) > 0 olan yer bu renk"""
        def is_():
            for p in s.T.parca:
                if p["ad"] in adlar: s._bol(p, lambda v, f: (lambda a: [(np.ones(len(f), bool), [a], renk), (np.ones(len(f), bool), [-a], None)])(alan(v)))
        s.son_is.append(is_)
    def pazu_sargi(s, renk=SARGI, t0=.40, t1=.92, tur=5, kal=.0032):
        """üst kolda düz bantlı sargı (ön koldaki kol_sargi'nin pazudaki eşi)"""
        renk = np.asarray(renk, float); e = s.kv, s.kW, s.Yt; s.kv, s.kW, s.Yt = s.T.v, s.T.W, s.T.Y; s.hedef["ksargi"] = 170
        for sd in Y.YON:
            a, b = s.j[sd + "UpperArm"], s.j[sd + "LowerArm"]; ek = nrm((b - a)[None])[0]; en = np.linalg.norm(b - a) * (t1 - t0) / tur * 1.32
            for i in range(tur): vv, ff, *_ = Y.halka(s.T, s.T.Y, a + (b - a) * (t0 + (t1 - t0) * (i + .5) / tur), ek, en, kal + .0007 * (i % 2), na=52, egim=(.10, .05 * (-1) ** i), ic=.002); s.giy("ksargi", vv, ff, renk * (1 - .05 * (i % 2)))
        s.kv, s.kW, s.Yt = e
    def kasuri(s, renk, ad="hakama", plise=11, adim=.072, en=.0185, boy=.0150):
        """dokuma benek (kasuri): her pilinin düz yüzünde, satırları şaşırtmalı altıgen; kumaştan tam kenarla kesilir, kabartma değil"""
        renk = np.asarray(renk, float); o = s.o; ek = lambda sd, y: np.array([np.interp(y, [s.j[sd + "Foot"][1], s.j[sd + "LowerLeg"][1], s.j[sd + "UpperLeg"][1]], [s.j[sd + k][i] for k in ("Foot", "LowerLeg", "UpperLeg")]) for i in (0, 2)])
        def is_():
            for p in s.T.parca:
                if p["ad"] != ad: continue
                v, f, c, W = p["v"], p["f"], np.asarray(p["c"], float)[:, :3], p["W"]; n = K.normaller(v, f) if p["n"] is None else p["n"]; tab = np.median(c, 0).mean() + 1e-6
                for sd, ba in Y.YON.items():
                    ys = np.arange(v[:, 1].min() + .030 * o, v[:, 1].max() - .02 * o, adim * o)
                    for r, y in enumerate(np.concatenate([ys, ys + adim * o / 2])):
                        for k in range(plise):
                            if (k + (r >= len(ys))) % 2: continue
                            a = (k + .47) / plise * 2 * np.pi - np.pi; d = np.array([ba * np.sin(a), 0, np.cos(a)]); t = np.array([ba * np.cos(a), 0, -np.sin(a)]); m = np.array([ek(sd, y)[0], y, ek(sd, y)[1]]); q = v - m; q_s, q_y, q_d = q @ t, q[:, 1], q @ d; F = f; e, b = en * o, boy * o
                            sec = (np.abs(q_s[F]).min(1) < e) & (np.abs(q_y[F]).min(1) < b + .02) & (q_d[F].min(1) > .02) & (v[F][:, :, 0].mean(1) * ba > 0) & (q_s[F].min(1) < e) & (q_s[F].max(1) > -e) & (q_y[F].min(1) < b) & (q_y[F].max(1) > -b)
                            if not sec.any(): continue
                            D = np.stack([b - q_y, b + q_y, e - q_s - .55 * q_y, e - q_s + .55 * q_y, e + q_s - .55 * q_y, e + q_s + .55 * q_y], 1); P = [(v, f[~sec], c, W, n)]; x = K.ayikla(v, f[sec], c, W, n, D); x = [x[0], x[1], *x[2:]]
                            for j in range(6):
                                dis = K.kes(x[0], x[1], -x[5][:, j], *x[2:]); P.append(tuple(dis[:5])) if len(dis[1]) else None; x = list(K.kes(x[0], x[1], x[5][:, j], *x[2:]))
                                if not len(x[1]): break
                            if len(x[1]): P.append((x[0], x[1], np.clip(renk * np.clip(x[2].mean(1, keepdims=True) / tab, .35, 1.25), 0, 1), x[3], x[4]))
                            P[0] = tuple(K.ayikla(*P[0])); z = np.cumsum([0] + [len(g[0]) for g in P]); v, f, c, W, n = np.concatenate([g[0] for g in P]), np.concatenate([g[1] + h for g, h in zip(P, z)]), np.concatenate([g[2] for g in P]), np.concatenate([g[3] for g in P]), nrm(np.concatenate([g[4] for g in P]))
                p.update(v=v, f=f, c=c, W=W, n=n)
        s.son_is.append(is_)
    def kol_bandi(s, adlar, t, renk): s.renkle(adlar, lambda v: np.maximum(*[np.where(s.kolda(v, sd) & (v[:, 0] * y_ > .1), s.T.kol_t(v, sd)[0] - t, -.2) for sd, y_ in Y.YON.items()]), renk)
    def cizgile(s, adlar, renk, n=30, oran=.30, kol_n=11, kol_oran=.30):
        """boyuna çizgili kumaş: gövde ve etekte beden ekseni, kolda kol ekseni çevresinde eşit aralık"""
        def dilim(v, f):
            L = []; kol = {sd: s.kolda(v, sd) & (v[:, 0] * y_ > .05) for sd, y_ in Y.YON.items()}; B = np.ones(len(f), bool); bol = [(None, n, oran)] + [(sd, kol_n, kol_oran) for sd in Y.YON]
            for sd, y_ in Y.YON.items(): B &= kol[sd][f].sum(1) < 2
            for sd, nn_, orn in bol:
                if sd is None: a = np.arctan2(v[:, 0], v[:, 2] - s.j["Neck"][2] * .5); m = B
                else: p0, p1 = s.j[sd + "UpperArm"], s.j[sd + "Hand"]; ek = nrm((p1 - p0)[None])[0]; X_ = nrm(np.cross(ek, UP)[None])[0]; d = v - p0; a = np.arctan2(d @ np.cross(ek, X_), d @ X_); m = kol[sd][f].sum(1) >= 2
                per = 2 * np.pi / nn_
                for k in range(nn_):
                    for o0, en, r in ((0, orn, renk), (orn, 1 - orn, None)): c = -np.pi + (k + o0 + en / 2 + .37) * per; d = np.mod(a - c + np.pi, 2 * np.pi) - np.pi; L.append((m & (np.abs(d)[f].max(1) < 1.4), [d + en * per / 2, en * per / 2 - d], r))
            return L
        s.son_is.append(lambda: [s._bol(p, dilim) for p in s.T.parca if p["ad"] in adlar])
    def ust(s, ad, renk, koyu, etek, *a, boyanir=True, **k):
        s.yuva, s.harita = ("top" if boyanir else "diger"), dict(eri="diger", capraz="diger"); sik = s.sik; s.agir_ek = None; alt = s.kalca - etek * s.o
        if etek > .24: s.sik = .0104 if etek < .5 else .0125; s.agir_ek = s.etek_W(alt, .72, .62 if etek > .5 else 0); s.kos_ek = s.agir_ek
        super().ust(ad, renk, koyu, etek, *a, **k); s.sik = sik; s.agir_ek = None; s.yuva, s.harita = "diger", {}; yk = a[0] if a else k.get("yaka", "capraz")
        if yk == "capraz" and getattr(s, "on", None) is not None: s.carp.append(s.on)
    def zirh(s, *a, **k): s.yuva = "top"; r = super().zirh(*a, **k); s.yuva = "diger"; s.yuzey(s.zv, s.zf, s.zW); return r
    def yz(s):
        """en dış yüzey (yalnız yeni kat gelince yeniden)"""
        k = len(s.carp), id(s.carp[-1][0])
        if s._dn != k: s.dis(s.kalca - .34 * s.o, True); s._dn = k
    def boya_son(s, n0, renk):
        for p in s.T.parca[n0:]: c = np.asarray(p["c"], float); p["c"] = np.clip((c[:, :3] if c.ndim > 1 else np.tile(c[:3], (len(p["v"]), 1))) / .5 * np.asarray(renk, float), 0, 1)
    def cevre(s, a, y): return super().cevre(np.atleast_1d(a), np.atleast_1d(y))
    def yon(s, a): a = np.radians(a); Z_ = R(np.sin(a), 0, np.cos(a)); return np.cross(UP, Z_), Z_
    def cizgi(s, A, Yy, renk, en=.006, kal=.0024, ad="cizgi", kapali=False, yum=1.5, n=None):
        """açı (derece) + yükseklik eğrisi boyunca kumaşa oturan şerit"""
        s.yz(); A, Yy = np.broadcast_arrays(np.asarray(A, float), np.asarray(Yy, float)); P = s.cevre(np.radians(A), Yy); P = P[np.isfinite(P).all(1)]; u = np.linalg.norm(np.diff(P, axis=0), axis=1).sum(); n0 = len(s.T.parca)
        if s.Yt is not None and len(P) > 3:
            q = s.Yt.yakin(P)[0]; h = np.linalg.norm(P - q, axis=1)
            if np.percentile(h, 85) < .011: vv, ff, _ = Y.serit(s.Yt, P, en * s.o, max(kal, .0022), kapali, yum=yum, adim=.011); s.giy(ad, vv, ff, np.asarray(renk, float)); return
        s.kayis(ad, P, en * s.o, kal, kapali, yum=yum, n=n or max(6, int(u / .011)), W=lambda v: Y.agirlik_kop(s.T, v, s.kv, s.kW)); s.boya_son(n0, renk)
    def tel(s, P, r, renk, ad="tel", kapali=False): P = np.asarray(P, float); T_ = nrm(np.gradient(P, axis=0)); N = nrm(np.cross(T_, UP + R(.01, 0, .02))); s.giy(ad, *Y.supur(P, N, nrm(np.cross(N, T_)), altigen(r), kapali)[:2], renk)

    # ------------------------------------------------------------ cep / yama / düğme
    def cep(s, aci, y, w, h, renk, kal=.0085, kapak=True, dugme=None, kose=.30, taban=.0015, ad="cep"):
        s.yz(); o = s.o; renk = np.asarray(renk, float); nz = s.j["Neck"][2] * .5; a0 = np.radians(aci); c = s.cevre(a0, y)[0]; r0 = np.hypot(c[0], c[2] - nz); U, V_ = np.meshgrid(np.linspace(-1, 1, 13), np.linspace(1, -1, 11), indexing="ij"); x = U * np.sqrt(1 - kose * V_ ** 2 / 2); yv = V_ * np.sqrt(1 - kose * U ** 2 / 2); A = a0 + x * w * .5 * o / r0; Yy = y + yv * h * .5 * o; P = s.cevre(A.ravel(), Yy.ravel()).reshape(13, 11, 3); rr = np.hypot(P[..., 0], P[..., 2] - nz); rr = np.where(np.isfinite(rr), rr, np.nanmedian(rr)); rr = gaussian_filter(rr, 1.3, mode="nearest"); m = np.maximum(np.abs(U), np.abs(V_)); rr = rr + (taban + kal * (1 - m ** 5)) * o
        G = np.stack([np.sin(A) * rr, Yy, np.cos(A) * rr + nz], 2); s.giy(ad, *Y.levha(G, .0034), renk); cev = np.concatenate([G[:, 0], G[-1, 1:], G[::-1, -1][1:], G[0, ::-1][1:-1]])
        c2 = Y.yeniden(cev, 44, True); Z2 = nrm(c2 * [1, 0, 1] - [0, 0, nz]); s.tel(c2 + Z2 * .0030, .0015, renk * .62, "cepk", True) if ad == "cep" else None
        if kapak: s.cep(aci, y + h * .30 * o, w * 1.07, h * .44, renk * .88, kal * .55, False, None, kose * 1.2, taban + kal * .95, ad)
        if dugme is not None: X_, Z_ = s.yon(aci); q = s.cevre(a0, y + h * .16 * o)[0]; s.giy("dugme", *Y.kutu(q + Z_ * (taban + kal * 1.7 + .003) * o, X_, UP, Z_, .0055, .0055, .0022, .0018), dugme)
        return cev
    def yama(s, aci, y, w, h, renk, iplik=KREM, adet=5):
        cev = s.cep(aci, y, w, h, renk, .0012, False, None, .10, .0010, "yama"); X_, Z_ = s.yon(aci); Q = Y.yeniden(cev, adet * 4, True); T_ = nrm(np.roll(Q, -1, 0) - np.roll(Q, 1, 0))
        for q, t in zip(Q, T_): b = nrm(np.cross(t, Z_)[None])[0]; Zk = nrm((q * [1, 0, 1] - [0, 0, s.j["Neck"][2] * .5])[None])[0]; s.giy("dikis", *Y.kutu(q + Zk * .0032, t, b, Zk, .0011, .0058, .0011, .0008), iplik)
    def dugme(s, aci, y, r, renk, kal=.0030, en=1.0): s.yz(); X_, Z_ = s.yon(aci); q = s.cevre(np.radians(aci), y)[0]; s.disk(q, X_, UP, Z_, r, kal * 1.7, renk, en)
    def disk(s, q, X_, Yy, Z_, r, kal, renk, en=1.0, ad="dugme", n=14):
        a = np.arange(n) * 2 * np.pi / n; H = [(1.0, -.003), (1.0, kal * .55), (.90, kal * .9), (.62, kal), (0, kal * .97)]; V = np.concatenate([q + np.outer(np.cos(a) * r * en * k, X_) + np.outer(np.sin(a) * r * k, Yy) + Z_ * h for k, h in H]); i = np.arange(n); j = (i + 1) % n; F = np.concatenate([np.r_[np.c_[i, j, j + n], np.c_[i, j + n, i + n]] + n * k for k in range(len(H) - 1)]); g_ = V - V.mean(0); F = F if np.einsum("ij,ij->i", g_[F[:, 0]], np.cross(g_[F[:, 1]], g_[F[:, 2]])).sum() > 0 else F[:, ::-1]; s.giy(ad, V, F, renk)
    def bagcik(s, aci, y0, y1, adet, renk, yari=5.0, r=.0021, halka=None):
        """iki sıra delikten çapraz geçen bağcık"""
        s.yz(); yy = np.linspace(y0, y1, adet); q = lambda a, y: s.cevre(np.radians(a), y)[0] + s.yon(a)[1] * .0035
        for i, y in enumerate(yy):
            for sg in (-1, 1):
                if halka is not None: s.dugme(aci + sg * yari, y, .0050, halka, .0022)
                if i + 1 < adet: t = np.linspace(0, 1, 6); s.tel(np.concatenate([q(aci + sg * yari * (1 - 2 * k), y + (yy[i + 1] - y) * k)[None] for k in t]), r, renk, "bagcik")

    # ------------------------------------------------------------ kumaş üstünde alan: fn(v) > 0 kalan yer kaplanır (omuz yakası, kesa, önü ayrı renk)
    def kaplama(s, ad, fn, renk, pay=.0035, kal=.0034, kenar=None, kenar_en=.0, boyanir=False):
        s.yz(); renk = np.asarray(renk, float); v, f = s.Dv, s.Df; v = v + K.normaller(v, f) * pay; v, f = K.kes(v, f, fn(v)); L = [x for x in s._adalar(f, len(v)) if len(x) > 60]; s.yuva = "top" if boyanir else "diger"
        for F_ in L:
            u, F2 = np.unique(F_, return_inverse=True); vv, ff = v[u], F2.reshape(-1, 3); vv = K.kenar_duz(vv, ff, sig=.008); W = Y.agirlik_kop(s.T, vv, s.kv, s.kW); V2, F3, src, ast = K.kenarla(vv, ff, kal, .012); s.T.ekle(ad, V2, F3, np.where((ast > .6)[:, None], renk * .7, s.boya(vv, ff, renk, .5, .010)[src]), W[src])
            if kenar is not None:
                Yq = K.Yuzey(vv, ff)
                for l in K.donguler(ff):
                    if len(l) > 14: q, g_, _ = Y.serit(Yq, vv[l], (kenar_en or .009) * s.o, .0052, True, yum=2.0); s.giy(ad + "k", q, g_, np.asarray(kenar, float))
            s.carp.append((vv, ff))
        s.yuva = "diger"; s.hedef[ad] = 2600

    # ------------------------------------------------------------ kol
    def manset(s, renk, t=1.80, en=.030, kal=.0050, tuy=0.0, yanlar=("Left", "Right"), ad="manset"):
        r = np.random.default_rng(2)
        for sd in yanlar:
            a, b = s.j[sd + "LowerArm"], s.j[sd + "Hand"]; ek = nrm((b - a)[None])[0]; tt, dd = s.T.kol_t(s.v, sd); kk = (tt > 1.15) & (dd < .16) & (s.v[:, 0] * Y.YON[sd] > .2); f_ = s.f[kk[s.f].all(1)]; uu, f2 = np.unique(f_, return_inverse=True); vk = s.v[uu]; yari = en * s.o / np.linalg.norm(b - a) / 2; t_ = min(t, np.percentile(tt[uu], 99) - yari - .03); m = s._orta(sd, vk, ek, t_); vv, ff, *_ = Y.halka(s.T, K.Yuzey(vk, f2.reshape(-1, 3)), m, ek, en * s.o, kal, na=64, egim=(.0, .0), ic=.003)
            if tuy: d = vv - m; d -= np.outer(d @ ek, ek); vv = vv + nrm(d) * (tuy * r.uniform(-.4, 1, len(vv)))[:, None]
            s.giy(ad, vv, ff, renk)
    def kolda(s, v, sd): _, fi, w = s.T.Y.isaretli(v, 8); return s.T.Y.al(s.T.kolW, fi, w) > .5
    def kol_renk(s, ad, renk0, renk):
        for p in s.T.parca:
            if p["ad"] != ad: continue
            m = np.zeros(len(p["v"]), bool)
            for sd, y_ in Y.YON.items(): a, ax = s.omuz_ek(sd); m |= (p["v"][:, 0] * y_ > .04) & ((p["v"] - a) @ ax > .006 * s.o) & s.kolda(p["v"], sd)
            p["c"] = np.array(p["c"], float); p["c"][m, :3] = np.clip(p["c"][m, :3] / np.asarray(renk0) * np.asarray(renk), 0, 1)
    def kapitone_kol(s, ad, et, ar=.052, sis=.0080):
        """gövdede yatay, kolda kola dik dolgu dilimleri"""
        o = s.o; ar *= o; Yz = K.Yuzey(s.v, s.f); ku = np.unique(K.sinir(s.f)); from scipy.spatial import cKDTree
        def faz(v):
            u = (v[:, 1] - et) / ar
            for sd, y_ in Y.YON.items(): a, ax = s.omuz_ek(sd); q = (v - a) @ ax; u = np.where((v[:, 0] * y_ > .04) & (q > .006 * o) & s.kolda(v, sd), q / ar, u)
            return np.abs(np.sin(np.pi * u)) ** .55
        for p in s.T.parca:
            if p["ad"] not in (ad, ad + "_on"): continue
            n = K.normaller(p["v"], p["f"]); _, fi, w, _ = Yz.yakin(p["v"]); kn = nrm(Yz.al(Yz.n, fi, w)); d = (n * kn).sum(1) > .3; h = faz(p["v"]); kd = cKDTree(s.v[ku]).query(p["v"])[0]; p["v"] = p["v"] + kn * (d * sis * o * h * ss(.004, .022, kd))[:, None]; p["c"] = np.array(p["c"], float); p["c"][:, :3] *= (1 - .24 * (1 - h) * d)[:, None]
        s.hedef[ad] = 11000; v2 = s.v + K.normaller(s.v, s.f) * (sis * o * faz(s.v))[:, None]; s.carp.append((v2, s.f)); s.yuzey(v2, s.f, s.kW) if len(s.kv) == len(v2) else None
    def file_kol(s, renk, t0=1.06, t1=1.66, n=5, tur=1.15, r=.0015):
        for sd in ("Left", "Right"):
            a, b = s.j[sd + "LowerArm"], s.j[sd + "Hand"]; vk, fk, Wk = s._kol_kabuk(sd, lambda t: .0062, t0 - .1, t1 + .1); e = s.kv, s.kW, s.Yt; s.yuzey(vk, fk, Wk); s._ag(a, b, t0 - 1, t1 - 1, s.Yt, renk, n, tur, r); s.kv, s.kW, s.Yt = e
    def file_bacak(s, renk, u0, u1, n=6, tur=1.0, r=.0017, uyluk=False):
        e = s.kv, s.kW; s.kv, s.kW = s.pant[0], s.pant[2]; [s._ag(s.j[sd + "UpperLeg"], s.j[sd + "LowerLeg"], .10, 1.0, s.pant[3], renk, n, tur, r) for sd in ("Left", "Right")] if uyluk else None; [s._ag(s.j[sd + "LowerLeg"], s.j[sd + "Foot"], u0, u1, s.pant[3], renk, n, tur, r) for sd in ("Left", "Right")]; s.kv, s.kW = e
    def _ag(s, a, b, u0, u1, Yz, renk, n, tur, r):
        ek = nrm((b - a)[None])[0]; X_ = nrm(np.cross(ek, R(0, .3, 1))[None])[0]; Z_ = np.cross(ek, X_); s.hedef["file"] = 9000
        for sg in (-1, 1):
            for k in range(n):
                u = np.linspace(u0, u1, 34); q = sg * 2 * np.pi * tur * (u - u0) / (u1 - u0) + 2 * np.pi * k / n; d = np.cos(q)[:, None] * X_ + np.sin(q)[:, None] * Z_; O = a + np.outer(u, b - a); t = Yz.isin(O, d, .16)[0]; ok = np.isfinite(t)
                if ok.sum() < 8: continue
                P = O + d * g1(np.interp(np.arange(34), np.flatnonzero(ok), t[ok]), .8)[:, None]; T_ = nrm(np.gradient(P, axis=0)); B = nrm(np.cross(d, T_)); s.giy("file", *Y.supur(P, d, B, [(-r * .4, -r * 1.2), (r, -r * .7), (r, r * .7), (-r * .4, r * 1.2)])[:2], renk)

    # ------------------------------------------------------------ bacak
    def bacak_yuz(s, sd): v, f = s.pant[0], s.pant[3].f; m = (v[:, 0] * Y.YON[sd] > .003)[f].all(1); u, F = np.unique(f[m], return_inverse=True); return K.Yuzey(v[u], F.reshape(-1, 3))
    def kilif(s, *a, **k): e = s.pant; s.pant = (*e[:3], s.bacak_yuz("Right")); super().kilif(*a, **k); s.pant = e
    def uyluk_bant(s, sd, ts, en, renk, kal=.0036, egim=.04):
        e = s.kv, s.kW; s.kv, s.kW = s.pant[0], s.pant[2]; a, b = s.j[sd + "UpperLeg"], s.j[sd + "LowerLeg"]; ek = nrm((b - a)[None])[0]
        Yb = s.bacak_yuz(sd)
        for i, t in enumerate(ts): s.giy("bant", *Y.halka(s.T, Yb, a + (b - a) * t, ek, en * s.o, kal, na=60, egim=(egim, egim * (-1) ** i), ic=.003)[:2], renk)
        s.kv, s.kW = e
    def kaval(s, renk, kenar=None, t0=.20, t1=.80, aci=1.15, pay=.0165, orta=None):
        """baldırın önünde sert plaka, sargının üstünde"""
        o = s.o; renk = np.asarray(renk, float); kenar = renk * .6 if kenar is None else np.asarray(kenar, float)
        for sd in ("Left", "Right"):
            a, b = s.j[sd + "LowerLeg"], s.j[sd + "Foot"]; ek = nrm((b - a)[None])[0]; Z_ = nrm((R(0, 0, 1) - ek * ek[2])[None])[0]; X_ = np.cross(UP, Z_); U = np.linspace(-1, 1, 15); T_ = np.linspace(0, 1, 13); uu, tt = np.meshgrid(U, T_, indexing="ij"); A = uu * aci * (1 - .22 * tt); t = t0 + tt * (t1 - t0) - .05 * (1 - uu ** 2) * (1 - tt) ** 3; O = a + t[..., None] * (b - a); d = np.cos(A)[..., None] * Z_ + np.sin(A)[..., None] * X_; q = s.T.Y.isin(O.reshape(-1, 3), d.reshape(-1, 3), .16)[0]; q = np.where(np.isfinite(q), q, np.nanmedian(np.where(np.isfinite(q), q, np.nan))).reshape(t.shape); q = gaussian_filter(q, 1.6, mode="nearest") + (pay + .005 * np.exp(-(uu / .22) ** 2)) * o; G = O + d * q[..., None]; W = np.zeros((1, s.T.W.shape[1])); W[0, s.bi(sd + "LowerLeg")] = 1; v, f = Y.levha(G, .0050); s.T.ekle("kaval", v, f, s.boya(v, f, renk, .4, .010), np.repeat(W, len(v), 0))
            cev = np.concatenate([G[:, 0], G[-1, 1:], G[::-1, -1][1:], G[0, ::-1][1:-1]]); D_ = np.concatenate([d[:, 0], d[-1, 1:], d[::-1, -1][1:], d[0, ::-1][1:-1]]); cev = Y.yeniden(cev + D_ * .0025, 80, True); D_ = nrm(Y.yeniden(D_, 80, True)); B = nrm(np.cross(D_, nrm(np.roll(cev, -1, 0) - np.roll(cev, 1, 0)))); vv, ff, _ = Y.supur(cev, D_, B, altigen(.0038 * o), True); s.T.ekle("kavalk", vv, ff, kenar, np.repeat(W, len(vv), 0))
            for t_ in (.30, .68): vv, ff, *_ = Y.halka(s.T, s.T.Y, a + (b - a) * t_, ek, .012 * o, .0120, na=44, ic=-.004); s.T.ekle("kavalb", vv, ff, kenar if orta is None else np.asarray(orta, float), np.repeat(W, len(vv), 0))

    def boncuk(s, P, r, n, renk, buyuk=()):
        P = Y.yeniden(np.asarray(P, float), n, True)
        for i, p in enumerate(P): q = r * (1.45 if i in buyuk else 1); s.giy("boncuk", *Y.kutu(p, R(1, 0, 0), UP, R(0, 0, 1), q, q, q, q * .80), np.asarray(renk, float) * (1.12 if i in buyuk else 1 - .08 * (i % 2)))
    def kurk_renk(s, renk): n0 = len(s.T.parca); s.kurk(); s.boya_son(n0, renk)
