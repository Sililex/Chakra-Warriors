"""Bütün kıyafetler için toplu iyileştirme: parça numarası elle verilmez, her şey ağın kendisinden bulunur.
python toplu.py <liste.txt | set_m,set_f,...> [parça/toplam] [taze]
girdi _tmp/kiyafet_bl/ham/<ad>.bin → çıktı cik_t/<ad>.bin (elle yapılanlar cik/ içinde, onlar öncelikli) + rapor/<ad>.json (GECTI / KALDI sebep). elle.txt'teki setlere dokunmaz.
Adımlar: katman sırası → kenar düzeltme → fermuar doğrultma → sırt eğrisi → kol / paça kumaş benzetimi (Blender) → üstündekiler birlikte taşınır
→ üst üste gelen katman aynı kemiklere bağlanır → üç pozda geçme çözümü → boyalı ton → görüntü denetimi (eski ve yeni ağ parça numarasıyla çizilir: delik, dışa vuran astar, leke)"""
import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"): os.environ.setdefault(_k, "2")
import sys, json, time, hashlib, traceback, io, contextlib, copy; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, kit as K, ham, osahne as OS, duzen as DZ, gecme as GC, takim as TK, parca as PR
from ayir import parcala, kaynat
from kit import ss, nrm, TMP
import iyi
from scipy.spatial import cKDTree
KOL = ("UpperArm", "LowerArm", "Hand"); BAC = ("UpperLeg", "LowerLeg", "Foot", "Toes"); _P = {}
SIMK = os.path.join(TMP, "sim_on"); RAP = os.path.join(TMP, os.environ.get("RAPOR", "rapor")); os.makedirs(SIMK, exist_ok=True); os.makedirs(RAP, exist_ok=True)


def kisi(g):
    if g not in _P: _P[g] = P = OS.Kisi("set_chunin", g); P.poz3 = GC.pozlar(P)
    return _P[g]


class Set(iyi.Is):
    def __init__(s, ad):
        g = ad[-1]; s.ad, s.sid, s.g = ad, ad[:-2], g; s.P = P = kisi(g); s.M = P.M("durus"); s.PZ = P.poz3; s.h = []; s.simg = {}; o = ham.oku(ad); s.nv0, s.nf0 = len(o["v"]), len(o["f"]); s.o = 1.0 if g == "m" else .9; s.not_ = []
        for p in parcala(dict(vd=o["v"], f=o["f"], c=o["c"], W=o["W"], nd=o["n"])):
            r, f, c, W, n = kaynat(p["v"], p["f"], p["c"], p["W"].astype(float), p["n"].astype(float))
            if not len(f): continue
            ters = (K.normaller(r, f) * n).sum() <= 0; f = f[:, ::-1] if ters else f; inv = np.unique(np.round(p["v"] / 2e-5).astype(np.int64), axis=0, return_inverse=True)[1].ravel(); v = K.lbs(r, W, s.M); d = np.ptp(r, axis=0)
            s.h.append(dict(v=v, v0=v.copy(), r0=r, f=f, f0=f, c=c, W=W, boy=float(np.linalg.norm(d)), d=d, nf=nrm(n) - K.normaller(r, f), c0=c.copy(), asil=(inv, p["f"][:, ::-1] if ters else p["f"], p["n"].astype(float), p["c"].astype(float))))          # nf: oyundaki yüzey yönü - ağdan hesaplanan; asil: kaynatılmamış köşe düzeni (keskin kenar, iki yarımın birleşme yeri)
        b = P.bod; s.bv, s.bn = K.lbs(b["vd"].astype(float), b["W"], s.M, b["nd"].astype(float)); s.Yb = K.Yuzey(s.bv, b["f"], s.bn); s.Yr = K.Yuzey(b["vd"].astype(float), b["f"], nrm(b["nd"].astype(float))); s.bas = np.einsum("bij,bj->bi", s.M, np.c_[P.bas, np.ones(len(P.bas))])[:, :3]
        s._gc = {}; s.eski = [dict(v=p["r0"], f=p["f"], W=p["W"], c=p["c"]) for p in s.h]; s.sinifla(); s.katman()

    # ------------------------------------------------------------ sınıflama
    def sinifla(s):
        P = s.P; ix = lambda L, sd="": [i for i, a in enumerate(P.ad) if any(a == sd + k for k in L)]; bas = P.bas; bi = lambda a: bas[P.i(a)]; yb = bi("Neck")[1]
        for p in s.h:
            r, W = p["r0"], p["W"]; m = W.mean(0); p["gov"] = DZ.govde_payi(P, dict(W=W)); p["tur"] = ""; p["sin"] = K.sinir(p["f"]); h, fb, wb = s.Yr.isaretli(r); p["acik"] = float(np.median(h)); p["yon"] = -1.0 if np.median((K.normaller(r, p["f"]) * nrm(s.Yr.al(s.Yr.n, fb, wb))).sum(1)) < -.25 else 1.0       # astar: yüzü içe bakar
            lo, hi = r.min(0), r.max(0)
            renk = p["c"] / np.maximum(p["c"].max(1, keepdims=True), .06); med = np.median(renk, 0); e = np.concatenate([p["f"][:, [0, 1]], p["f"][:, [1, 2]], p["f"][:, [2, 0]]]); fr = np.abs(p["c"][e[:, 0]] - p["c"][e[:, 1]]).max(1) > .10; p["des"] = np.zeros(len(r)); p["des"][np.unique(e[fr])] = 1
            for sd, y in (("Left", 1), ("Right", -1)):
                a = m[ix(KOL, sd)].sum(); b = m[ix(BAC, sd)].sum()
                if len(r) > 200 and a > .55 and p["acik"] > .0045:
                    q = s.kol_s(p["v"], sd)[0]; T = np.linalg.norm(s.b(sd + "LowerArm") - s.b(sd + "UpperArm")) + np.linalg.norm(s.b(sd + "Hand") - s.b(sd + "LowerArm")); q0, q1 = np.percentile(q, [2, 98]); hl = K.donguler(p["f"])
                    if q1 - q0 > .42 * T and q0 < .12 and 2 <= len(hl) <= 4 and p["d"].max() < .75: p["tur"] = "kol" + sd
                if len(r) > 300 and b > .38 and np.sign(r[:, 0].mean()) == y and abs(r[:, 0].mean()) > .035 and p["d"][1] > .34 and p["d"][0] < .34 and p["acik"] > .004 and hi[1] < bi("Spine")[1] + .08: p["tur"] = "bac" + sd
            on = r[:, 2].max() - r[:, 2].min()
            p["sus"] = p["tur"] == "" and (p["boy"] < .16 or len(r) < 90 or (np.sort(p["d"])[1] < .035 and p["d"].max() > .05))
            p["ana"] = not p["sus"] and p["tur"] == "" and p["gov"] > .55 and len(r) > 250 and p["d"][0] > .27 * s.o and on > .16 and p["d"][1] > .2 and lo[0] < -.1 and hi[0] > .1
            c = r.mean(0); p["yaka"] = not p["sus"] and not p["ana"] and len(r) > 100 and p["gov"] + m[P.i("Head")] > .5 and lo[1] > yb - .115 * s.o and hi[1] < yb + .16 and p["d"][1] < .22 and lo[0] < -.045 and hi[0] > .045 and lo[2] < bi("Neck")[2] - .035
            ser = p["d"]; p["serit"] = p["tur"] == "" and ser[1] > .16 and ser[0] < .05 and abs(c[0]) < .06 and c[2] > .04 and p["gov"] > .6 and 30 < len(r) < 700
            if p["serit"]: p["sus"] = True; p["ana"] = p["yaka"] = False
            if BORDUR and p["tur"] == "" and not p["sus"] and 60 < len(r) < 700 and p["boy"] > .16:      # kenar bordürü: ince uzun halka (alan / çevre 3 cm altı); ayrı kumaş değil, üstünde durduğu kumaşın kenarıdır
                t_ = r[p["f"]]; al_ = np.linalg.norm(np.cross(t_[:, 1] - t_[:, 0], t_[:, 2] - t_[:, 0]), axis=1).sum() / 2; cv_ = np.pi * np.sort(p["d"])[1:].sum() / 2; p["bordur"] = bool(np.sort(p["d"])[1] > .10 and al_ / cv_ < .03)
                if p["bordur"]: p["sus"] = True; p["ana"] = p["yaka"] = False

    # ------------------------------------------------------------ hangi parça üstte (ağdan)
    def katman(s):
        n = len(s.h); lo, hi = np.stack([p["r0"].min(0) for p in s.h]), np.stack([p["r0"].max(0) for p in s.h]); Y = [K.Yuzey(p["r0"], p["f"], K.normaller(p["r0"], p["f"]) * p["yon"]) for p in s.h]; N = [y.n for y in Y]; oy = {}; rs = np.random.RandomState(3)
        for a in range(n):
            I = np.arange(len(s.h[a]["r0"])); I = I if len(I) < 500 else rs.choice(I, 500, False); va, na = s.h[a]["r0"][I], N[a][I]
            for b in range(n):
                if a == b or (lo[a] > hi[b] + .02).any() or (lo[b] > hi[a] + .02).any(): continue
                m = ((va > lo[b] - .02) & (va < hi[b] + .02)).all(1)
                if m.sum() < 4: continue
                q, fi, w, d = Y[b].yakin(va[m], 6); nn = nrm(Y[b].al(Y[b].n, fi, w)); u = va[m] - q; h = (u * nn).sum(1); k = (np.linalg.norm(u - nn * h[:, None], axis=1) < .0015) & ((nn * na[m]).sum(1) > .4) & (np.abs(h) < .03) & (np.abs(h) > .0002)
                if k.any(): x = oy.setdefault((min(a, b), max(a, b)), [0, 0, 0.0]); u_ = int((h[k] > 0).sum()); x[0 if a < b else 1] += u_; x[1 if a < b else 0] += int(k.sum()) - u_; x[2] += float(np.abs(h[k]).sum())
        kn = []
        for (a, b), (x, y, _) in oy.items():                                     # x: a üstte oyu, y: b üstte oyu
            t = x + y
            if t >= 5 and max(x, y) >= (.66 if s.h[a]["sus"] or s.h[b]["sus"] else .84) * t: kn.append((max(x, y) / t * min(1, t / 40), (b, a) if x > y else (a, b)))
        ust = {i: set() for i in range(n)}                                       # ust[alt] = {üstekiler}

        def var(a, b, g):
            if a == b: return True
            g.add(a); return any(c not in g and var(c, b, g) for c in ust[a])
        for _, (alt, u) in sorted(kn, reverse=True):
            if not var(u, alt, set()): ust[alt].add(u)
        s.ust = ust; kat = {}

        def der(i): kat[i] = kat.get(i) or 1 + max((der(j) for j in range(n) if i in ust[j]), default=0); return kat[i]
        for i in range(n): s.h[i]["k"] = der(i)
        for i in range(n):
            U = [s.h[j] for j in ust[i] if not s.h[j]["sus"]]; p = s.h[i]; p["serbest"] = np.zeros(len(p["r0"]), bool)
            if not U or p["sus"]: continue
            Z = K.Yuzey(*PR.birlestir(*[(q["r0"], q["f"]) for q in U]), np.concatenate([K.normaller(q["r0"], q["f"]) * q["yon"] for q in U])); q, fi, w, dd = Z.yakin(p["r0"]); h = ((p["r0"] - q) * nrm(Z.al(Z.n, fi, w))).sum(1); p["serbest"] = (h > .0045) & (dd < .06)
        s.sira = sorted(range(n), key=lambda i: -s.h[i]["k"]); s.alt = {i: [j for j in range(n) if i in ust[j]] for i in range(n)}

    # ------------------------------------------------------------ düzeltmeler
    def kenarlar(s):
        if "yirtik" in s.sid: return
        bo = [q["v"] for q in s.h if q.get("bordur") or (q["sus"] and not q["serit"] and np.sort(q["d"])[1] > .10)]; bo = cKDTree(np.concatenate(bo)) if bo else None          # kenarı zaten şerit örtüyorsa kumaş kenarı oynamaz: şerit seyrek örgülü, birebir izleyemiyor ve altından / üstünden taşıyordu
        for no in s.sira:                                                        # dıştan içe: astar, üstündeki kumaşın düzeltilen kenarıyla aynı kadar kayar (yoksa etek ucunda astar görünür)
            p = s.h[no]
            if p["sus"] or p["tur"] or len(p["sin"]) < 24: continue
            L = [d for d in K.donguler(p["f"]) if len(d) >= 16]; uz = [np.linalg.norm(np.roll(p["v"][d], -1, 0) - p["v"][d], axis=1).sum() for d in L]
            if not L or max(uz) < .3: continue
            e = float(np.median(np.concatenate([np.linalg.norm(np.roll(p["v"][d], -1, 0) - p["v"][d], axis=1) for d in L]))); y = K.kenar_duz(p["v"], p["f"], sig=min(.011, max(.006, 1.1 * e))); d = np.linalg.norm(y - p["v"], axis=1); oy = d[d > 1e-4]; sn = .001 if len(oy) and np.percentile(oy, 95) > .008 else (.0035 if s.alt[no] else .012); k = np.minimum(1, sn / np.maximum(d, 1e-9))[:, None]; D = (y - p["v"]) * k;          # kaba küçük parça (omuz kapağı) büzülüp altındaki kolu açıyordu; altında kumaş olan kenar az oynar
            dk = _dikis(p["v"], p["f"], L) if DIKIS else p["v"][:0]
            if len(dk): D = D * ss(.004, .025, cKDTree(dk).query(p["v"], workers=1)[0])[:, None]          # kumaşın kendi dikişi (sırt ortası, omuz): iki kenar üst üste durur, etek ucu değildir; düzeltilince ayrılıp diş diş görünüyordu
            if bo is not None: D = D * ss(.012, .040, bo.query(p["v"], workers=1)[0])[:, None]
            U = [s.h[u] for u in s.ust[no] if not s.h[u]["sus"]]
            if U:
                uv, ud = np.concatenate([u["v0"] for u in U]), np.concatenate([u["v"] - u["v0"] for u in U]); q, w = cKDTree(uv).query(p["v"], k=3, workers=1); Yu = K.Yuzey(*PR.birlestir(*[(u["v0"], u["f0"]) for u in U]), np.concatenate([K.normaller(u["v0"], u["f0"]) * u["yon"] for u in U])); cu, fu, wu, du = Yu.yakin(p["v"]); ort = ((p["v"] - cu) * nrm(Yu.al(Yu.n, fu, wu))).sum(1) < -.0003; a = np.where(ort, ss(.075, .050, du), ss(.016, .008, q[:, 0]))[:, None]; g = 1 / np.maximum(q, 1e-5)          # kumaşın altında kalan kenar düzeltilmez: düzeltilince dışarı değip eteğe iz bırakıyordu; D = D * (1 - a) + (ud[w] * (g / g.sum(1, keepdims=True))[..., None]).sum(1) * a
            p["v"] = p["v"] + D

    def serit(s):
        """ön ortadaki fermuar / biye: kıvrıla kıvrıla inmez, tek düz eğri; üst üste duran şeritler birlikte kayar ve kumaşın üstünde kendi yüksekliğinde kalır"""
        L = sorted([p for p in s.h if p["serit"]], key=lambda p: -p["d"][1])
        if not L: return
        v = L[0]["v"]; y = v[:, 1]; t = np.linspace(y.min(), y.max(), 40); g = max(.012, (t[1] - t[0]) * 1.2); o = np.array([np.median(v[np.abs(y - a) < g, 0]) if (np.abs(y - a) < g).any() else np.nan for a in t]); k = np.isfinite(o)
        if k.sum() < 8: return
        c = np.polyval(np.polyfit(t[k], o[k], 2), t[k]); sp = np.abs(c - o[k]).max()
        if not .0012 < sp < .02: return
        A = [p for p in s.h if p["ana"]]; kx = lambda u: np.interp(u[:, 1], t[k], c - o[k]); Y = K.Yuzey(*PR.birlestir(*[(p["v"], p["f"]) for p in A])) if A else None
        for p in s.h:
            u = p["v"]
            if not (p["serit"] or (p["sus"] and p["boy"] < .1 and abs(np.interp(u[:, 1].mean(), t[k], o[k]) - u[:, 0].mean()) < .015 and u[:, 2].mean() > .03 and t[k][0] - .03 < u[:, 1].mean() < t[k][-1] + .03)): continue
            dx = kx(u) if p["serit"] else np.full(len(u), kx(u).mean()); w = u + np.c_[dx, dx * 0, dx * 0]
            if Y is not None:
                q0, _, _, _ = Y.yakin(u); q1, _, _, _ = Y.yakin(w); z = q1[:, 2] - q0[:, 2]; z = z if p["serit"] else np.full(len(z), z.mean()); G = K.komsu(p["f"], len(z))
                for _ in range(4): z = .5 * z + .5 * np.asarray(G @ z).ravel()
                w[:, 2] += np.clip(z, -.006, .006)
            p["v"] = w; p["kay"] = K.lbs(w, p["W"], s.M, None, True) - p["r0"]
        s.not_.append("fermuar %.1f mm düzeldi" % (sp * 1000))

    def sikistir(s, a, yaka, etek=.030, bel=.046, kurek=.0275, yaka_pay=.0085, yaka_egim=.33):
        """ölçü duzen.sirt ile aynı; farkı: beden ile en dıştaki kumaş arası ORANLI sıkışır (z sırası hiç değişmez), dışındaki her şey (kapüşon, çanta) aynı miktarda kayar"""
        from scipy.interpolate import PchipInterpolator as PI
        from scipy.ndimage import gaussian_filter as gf
        P = s.P; R = [K.lbs(p["v"], p["W"], s.M, None, True) for p in s.h]; L = [dict(r=r, f=p["f"], W=p["W"]) for r, p in zip(R, s.h)]
        yb = P.bas[P.i("Neck")][1]; om = abs(P.bas[P.i("LeftUpperArm")][0]); b = P.bod; bd_ = dict(r=b["vd"].astype(float), f=b["f"]); X = np.arange(-om * 1.15, om * 1.15 + .001, .01); va = np.concatenate([R[i] for i in s.olcu]); Y = np.arange(max(va[:, 1].min(), P.bas[P.i("Hips")][1] - .12) + .0031, min(va[:, 1].max(), yb + .10) - .003, .0101)
        A, B = DZ.izgara([L[i] for i in s.olcu], X, Y), DZ.izgara([bd_], X, Y); G = B - A; o = len(X) // 2; g0 = gf(np.median(G[o - 2:o + 3], 0), 1.0, mode="nearest"); yk = yb - .12 * om / .149; yl = Y[0] + .45 * (yk - Y[0]); H = PI([Y[0], yl, yk, yb + .005], [etek, bel, kurek, max(float(np.interp(yb, Y, g0)), kurek)])(np.clip(Y, Y[0], yb + .005))
        T_ = np.minimum(g0, H); T_[Y > yb - .03] = 9; T_ = np.minimum(H, (T_[None] + .27 * np.abs(Y[None] - Y[:, None])).min(1)); d0 = np.maximum(g0 - T_, 0); d0[Y > yb] = 0; d0 = gf(d0, 1.2, mode="nearest"); D = d0[None] * (1 - ss(.5 * om, 1.1 * om, np.abs(X)))[:, None]; D = gf(np.minimum(D, np.maximum(G - .012, 0)), (1, .8), mode="nearest")
        if D.max() > .062: s.not_.append("sırt kayması %.1f cm'den kısıldı" % (D.max() * 100)); D *= .062 / D.max()
        yh_ = P.bas[P.i("Hips")][1]                                             # kalçadan aşağısı (etek) kaymaz: beden biçimi eteğe çukur olarak basılıyordu
        def uy(v):
            zb, za, dd = DZ.alan(B, X, Y, v), DZ.alan(A, X, Y, v), DZ.alan(D, X, Y, v) * ss(yh_ - .03, yh_ + .11, v[:, 1]) * ss(yb + .06, yb + .01, v[:, 1]); ge = np.maximum(zb - za, dd + .008); return np.c_[dd * 0, dd * 0, dd * np.clip((zb - v[:, 2]) / ge, 0, 1)]
        kb = [i for i, a_ in enumerate(P.ad) if any(k in a_ for k in KOL)]
        for i, p in enumerate(s.h):
            if p["tur"][:3] != "kol": R[i] = R[i] + uy(R[i]) * ss(.5, .15, p["W"][:, kb].sum(1))[:, None]          # pantolon beli ve iç katlar da ceketle birlikte sıkışır; yalnız kol kaymaz
        if len(yaka):
            Yk = [dict(r=R[i], f=s.h[i]["f"]) for i in yaka]; vv, ff = PR.birlestir(*[(q["r"], q["f"]) for q in Yk]); Yy = np.arange(vv[:, 1].min() + .002, vv[:, 1].max() - .003, .0101)
            if len(Yy) > 3:
                C = np.stack([DZ.arka(vv, ff, x, Yy) for x in X]); alt = np.array([Yy[np.nonzero(np.isfinite(r))[0][0]] if np.isfinite(r).any() else np.nan for r in C])
                if np.isfinite(alt).sum() > 3:
                    alt = DZ.doldur(alt[None])[0]; C = DZ.doldur(C); E = DZ.izgara([dict(r=R[i], f=s.h[i]["f"]) for i in s.olcu], X, Y); E = np.stack([np.interp(Yy, Y, r) for r in E]); q_ = gf(np.clip(E - C - (yaka_pay + yaka_egim * np.maximum(Yy[None] - alt[:, None], 0)), 0, .045), (1, 1), mode="nearest"); om_ = np.stack([np.interp(Yy, Y, r) for r in B]) + .03
                    for i in yaka: v = R[i]; ob = DZ.alan(om_, X, Yy, v); fr = (ob - v[:, 2]) / np.maximum(ob - DZ.alan(C, X, Yy, v), .02); q = DZ.alan(q_, X, Yy, v) * ss(.15, .75, fr); R[i] = v + np.c_[q * 0, q * 0, q]
        for r, p in zip(R, s.h): p["v"] = K.lbs(r, p["W"], s.M); p["v0"] = p["v"].copy()

    def sirt_(s):
        """ölçü tek ana kumaştan (en geniş gövde örtüsü; kapüşon, çanta, üstteki pelerin ölçüyü bozmaz), aynı yerdeki bütün katmanlar aynı miktarda kayar"""
        A = [i for i, p in enumerate(s.h) if p["ana"]]
        if not A: s.not_.append("gövde örtüsü yok: sırt adımı atlandı"); return
        aln = lambda p: np.linalg.norm(np.cross(p["v0"][p["f0"][:, 1]] - p["v0"][p["f0"][:, 0]], p["v0"][p["f0"][:, 2]] - p["v0"][p["f0"][:, 0]]), axis=1).sum(); yb, yh = s.P.bas[s.P.i("Neck")][1], s.P.bas[s.P.i("Hips")][1]; Yg = np.arange(yh, yb - .02, .01); bz = DZ.arka(s.P.bod["vd"].astype(float), s.P.bod["f"], 0, Yg)

        def sirtta(p): z = DZ.arka(K.lbs(p["v"], p["W"], s.M, None, True), p["f"], 0, Yg); return float((bz - z > .002).mean())      # omurga boyunca sırtı ne kadar örtüyor
        oS = {i: sirtta(s.h[i]) for i in A}; B = [i for i in A if oS[i] > .6 * max(oS.values())] if max(oS.values()) > .3 else []
        if not B: s.not_.append("sırtı örten kumaş yok: sırt adımı atlandı"); return
        a = max(B, key=lambda i: aln(s.h[i]) * oS[i] * (1.0 if s.h[i]["yon"] > 0 else .8) * (.6 if s.h[i]["acik"] < .008 else 1)); s.anai = a; q = s.h[a]; kut = lambda p: np.r_[p["v0"][:, 1].min(), p["v0"][:, 1].max()]
        s.olcu = [a] + [i for i in A if i != a and .7 < aln(s.h[i]) / aln(q) < 1.4 and np.abs(kut(s.h[i]) - kut(q)).max() < .03 and np.abs(np.median(s.h[i]["c"], 0) - np.median(q["c"], 0)).max() < .08]      # iki yarımdan dikilen ceket
        yaka = [i for i, p in enumerate(s.h) if p["yaka"]]; once = [p["v"].copy() for p in s.h]; s.sikistir(a, yaka)
        en = max(float(np.linalg.norm(p["v"] - o, axis=1).max()) for p, o in zip(s.h, once))
        if en > .068:
            for p, o in zip(s.h, once): p["v"] = o + (p["v"] - o) * (.068 / en)
            s.not_.append("sırt kayması %.1f cm'den kısıldı" % (en * 100))

    def tupler(s):
        """kol ve paçalar: kumaş fazlasıyla benzetilir, oyun çokgenleri kaybolur; aynı kalıp önbellekten gelir"""
        G = {}; L = []; o = s.o
        for t in {p["tur"] for p in s.h if p["tur"]}:
            A = [i for i, p in enumerate(s.h) if p["tur"] == t]; e = max(A, key=lambda i: (len(s.alt[i]) and s.h[i]["acik"] + .002, s.h[i]["acik"])) if len(A) > 1 else A[0]; Y = K.Yuzey(s.h[e]["v0"], s.h[e]["f0"])
            for i in A: s.h[i]["ev"] = i == e; s.h[i]["ast"] = i != e and float(np.median(Y.yakin(s.h[i]["v0"])[3])) < .015
        An = [p for p in s.h if p["ana"] and not p["tur"]]; An = K.Yuzey(*PR.birlestir(*[(p["v"], p["f"]) for p in An])) if An else None
        for i, p in enumerate(s.h):
            if not p["tur"] or not p["ev"]: continue
            v, f, c, W, des, nf_ = K.bol(p["v"], p["f"], p["c"], p["W"], p["des"], p["nf"]); p["_nf"] = nf_; vh = v.copy(); v = K.duzle(v, f, 2); gen = float(ss(.004, .011, p["acik"])); kes = .35 + .65 * gen; bl = ss(.008, .034, An.yakin(vh)[3]) if An is not None else np.ones(len(v))
            if p["tur"][:3] == "kol":
                sd = p["tur"][3:]; q, a1, a2, Lu, T = s.kol_s(v, sd); q0, q1 = np.percentile(q, [.5, 99.5]); bl = bl * ss(max(q0, 0) + .015, max(q0, 0) + .07, q); u = min(1, (q1 - q0) / (T * .95)); pr = _bir([(q0, 0), (.10, .06), (Lu - .04, .17), (Lu + .03, .17), (T - .10, .13), (T - .03, .22), (T + .02, .05)])
                t = ss(Lu - .05, Lu + .05, q)[:, None]; r = v + (a1 * (1 - t) + a2 * t) * (pr(q) * kes)[:, None]; pin = np.maximum(ss(max(q0, 0) + .055, max(q0, 0) + .03, q), ss(q1 - .035, q1 - .012, q))
            else:
                y = v[:, 1]; y0, y1 = np.percentile(y, [.5, 99.5]); pr = _bir([(-1.05 * o, 0), (-.85 * o, .03), (-.62 * o, .10), (-.52 * o, .15), (-.44 * o, .12), (-.32 * o, .16), (-.25 * o, .20), (0, 0)]); r = v.copy(); r[:, 1] -= pr(-y) * kes; pin = np.maximum(ss(min(y1, .96 * o) - .10, min(y1, .96 * o) - .05, y), ss(y0 + .06, y0 + .025, y))
            _, fb, wb = s.Yb.isaretli(v); yn = (K.normaller(v, f) * nrm(s.Yb.al(s.Yb.n, fb, wb))).sum(1) * p["yon"]; I_ = np.nonzero(yn < -.1)[0]; dis = np.nonzero(yn > .25)[0]; J_, W_ = np.zeros((0, 6), int), np.zeros((0, 6))
            if len(I_) and len(dis) > 60: from scipy.spatial import cKDTree; dk, J_ = cKDTree(v[dis]).query(v[I_], 6); J_ = dis[J_]; W_ = 1 / (dk + .002); W_ /= W_.sum(1, keepdims=True)
            else: I_ = I_[:0]
            bl = bl * (.45 + .55 * gen); hs = s.halka(i)
            if len(hs): bl = bl * ss(.006, .045, cKDTree(hs).query(vh, workers=1)[0])          # sargı / kayış altında kumaş toplanır, kabarmaz: halkalar gömülmez, yamulmaz
            Lb = K.komsu(f, len(v))
            for _ in range(8): bl = .5 * bl + .5 * np.asarray(Lb @ bl).ravel()
            p.update(_i=(v, f, c, W, des, vh, bl)); hed = int(len(p["v"]) * 1.55); par = dict(buyu=.012 * kes, kare=36, egil=1.4, ger=20, hedef=hed); an = hashlib.sha1(np.round(v, 4).tobytes() + f.tobytes() + (des > .4).tobytes() + I_.tobytes() + json.dumps(par).encode() + s.g.encode()).hexdigest()[:20]; p["_an"] = an; L.append(i)
            if not os.path.exists(os.path.join(SIMK, an + ".npz")): k = "h%d" % i; G.update({k + "_v": v, k + "_f": f, k + "_pin": pin, k + "_rest": r, k + "_kor": np.clip(des, 0, 1), k + "_ic": I_, k + "_icj": J_, k + "_icw": W_, k + "_par": json.dumps(par)}); G.setdefault("l", []).append(k)
        if "l" in G:
            a, b = (os.path.join(TMP, "tup_%d_%s.npz" % (os.getpid(), x)) for x in "gc"); l = G.pop("l"); np.savez(a, adlar=np.array(l), govde_v=s.bv, govde_f=s.P.bod["f"], **G); TK.blender("tup.py", a, b); O = np.load(b)
            for k in l: g = os.path.join(SIMK, s.h[int(k[1:])]["_an"]); np.savez(g + "_%d.npz" % os.getpid(), s=O[k + "_s"].astype(np.float32), v=O[k + "_v"].astype(np.float32), f=O[k + "_f"]); os.replace(g + "_%d.npz" % os.getpid(), g + ".npz")
            O.close()
        for i in L:
            p = s.h[i]; O = np.load(os.path.join(SIMK, p["_an"] + ".npz")); v, f, c, W, des, vh, bl = p.pop("_i"); sv = O["s"].astype(float); ok = np.isfinite(sv).all() and np.linalg.norm(sv - v, axis=1).max() < .09
            if not ok: s.not_.append(p["tur"] + " benzetimi tutmadı, eski kalıp kaldı"); continue
            Y = K.Yuzey(sv, f); nv, nf = O["v"].astype(float), O["f"].astype(int); _, fi, w, _ = Y.yakin(nv, 14); dl = sv - vh; Lq = K.komsu(f, len(v))
            for _ in range(5): dl = .5 * dl + .5 * (Lq @ dl)          # 1 cm altı pütür (açık renk dar paçada topak topak gölge) süzülür, büyük kıvrım kalır
            dg = vh + dl * bl[:, None] - sv; c = TK.boya(sv + dg, f, c, cukur=.5, leke=.02, olcek=.17, yum=8, e0=.0012)[:, :3]; nv = nv + Y.al(dg, fi, w); sv = sv + dg; p["ev_v"] = sv[:len(p["v0"])]          # oyuk dikişinde / örtülü yerde oyundaki yüzey aynen kalır
            p["W0"] = p["W"]; p.update(v=nv, f=nf, c=np.clip(Y.al(c, fi, w), 0, 1), W=nrm1(Y.al(W, fi, w)), boyali=True, nf=Y.al(p.pop("_nf"), fi, w))

    def halka(s, i):
        """i numaralı kol / paçayı çepeçevre saran parçaların (sargı, kayış, manşet) köşeleri"""
        k = s.h[i]; sd = "Left" if k["tur"].endswith("Left") else "Right"; ax = nrm(s.b(sd + "LowerArm") - s.b(sd + "UpperArm")) if k["tur"][:3] == "kol" else np.array([0, 1.0, 0]); e1 = nrm(np.cross(ax, [0, 0, 1.0])); e2 = np.cross(ax, e1); Y = K.Yuzey(k["v0"], k["f0"], K.normaller(k["v0"], k["f0"]) * k["yon"]); O = []; lo, hi = k["v0"].min(0) - .03, k["v0"].max(0) + .03
        for p in s.h:
            if p is k or p["tur"] or p["ana"] or (p["v0"].min(0) > hi).any() or (p["v0"].max(0) < lo).any(): continue
            q, fi, w, dd = Y.yakin(p["v0"]); m = dd < .022; n = nrm(Y.al(Y.n, fi, w))
            if m.mean() < .6 or np.median(((p["v0"] - q) * n).sum(1)[m]) < .0004: continue
            a = np.floor(np.degrees(np.arctan2(n[m] @ e2, n[m] @ e1)) / 30).astype(int)
            if len(np.unique(a)) >= 9: O.append(p["v0"])
        return np.concatenate(O) if O else np.zeros((0, 3))

    def tasin(s):
        """kol / paça üstündeki her şey (manşet, sargı, kese, dizlik) kumaşla birlikte kayar"""
        T = [p for p in s.h if "ev_v" in p]
        if not T: return
        Ye = K.Yuzey(*PR.birlestir(*[(p["v0"], p["f0"]) for p in T])); D0 = np.concatenate([p["ev_v"] - p["v0"] for p in T]); Yy = K.Yuzey(*PR.birlestir(*[(p["ev_v"], p["f0"]) for p in T])); Ys = K.Yuzey(*PR.birlestir(*[(p["v"], p["f"]) for p in T])); ark = [i for i, a in enumerate(s.P.ad) if any(k in a for k in KOL + BAC)]
        for p in s.h:
            if "ev_v" in p or p["ana"] or (p["tur"] and not p["ast"]) or p["W"][:, ark].sum() / len(p["W"]) < .45: continue
            _, fi, w, d = Ye.yakin(p["v"]); t = ss(.03, .012, d); D = Ye.al(D0, fi, w) * t[:, None]; L = K.komsu(p["f"], len(D))
            if np.median(t) < .2: continue
            if p["sus"] and p["boy"] < .13: D[:] = D.mean(0)
            else:
                for _ in range(10): D = .4 * D + .6 * (L @ D)
            y = p["v"] + D
            if p["tur"] and p.get("ast"):                                              # astar: dış kumaşın yeni yüzeyine oyundaki derinliğiyle dizilir, delip çıkamaz
                N0, N1 = nrm(Ye.al(Ye.n, fi, w)), nrm(Ye.al(Yy.n, fi, w)); h = ((p["v"] - Ye.al(Ye.v, fi, w)) * N0).sum(1); g = Ye.al(Yy.v, fi, w) + N1 * np.where(np.abs(h) < .0012, np.sign(np.median(h)) * .0012, h)[:, None]; b_ = ss(.022, .010, d)[:, None]; y = b_ * g + (1 - b_) * y
            elif not p["tur"]:                                                   # kumaşın üstüne giyilen (sargı, manşet, kese): kabaran kumaşın içine gömülmez
                h0 = ((p["v"] - Ye.al(Ye.v, fi, w)) * nrm(Ye.al(Ye.n, fi, w))).sum(1); yk = d < .03
                if yk.sum() > 3 and np.median(h0[yk]) > .0006:
                    a_, fj, wj, _ = Ys.yakin(y); m_ = nrm(Ys.al(Ys.n, fj, wj)); e = np.where(yk, np.maximum(np.maximum(h0, .0012) - ((y - a_) * m_).sum(1), 0), 0); e = np.minimum(e, .03)
                    if p["sus"] and p["boy"] < .13: y = y + m_.mean(0) * np.percentile(e, 80)
                    else:
                        for _ in range(4): e = np.maximum(e, .92 * np.asarray(L @ e).ravel())
                        y = y + nrm(m_ + L @ m_) * e[:, None]
            p["v"] = y

    def kapak(s):
        """omuz kapağı: ucu kola batan / yırtık duran küre yerine kolun iyileşmiş yüzeyinden, aynı bitiş çizgisinde kesilmiş temiz dilim"""
        for sd in ("Left", "Right"):
            T = [p for p in s.h if p["tur"] == "kol" + sd and "ev_v" in p]
            if not T: continue
            k = T[0]; Y0 = K.Yuzey(k["v0"], k["f0"])
            for p in s.h:
                if p["tur"] or p["ana"] or p["yaka"] or not 150 < len(p["v0"]) < 900 or p["des"].mean() > .05 or np.ptp(np.median(p["c"], 0) - p["c"].mean(0)) > .06: continue
                if p["W"][:, [s.P.i(sd + "UpperArm"), s.P.i(sd + "Shoulder"), s.P.i(sd + "LowerArm")]].sum() / len(p["W"]) < .75: continue
                q = s.kol_s(p["v0"], sd)[0]; r, fi, w, dd = Y0.yakin(p["v0"]); L = [q[d] for d in K.donguler(p["f0"]) if len(d) > 11]
                if not L or np.percentile(q, 3) > .05 or not .05 < np.percentile(q, 97) < .2 or np.median(dd) > .022: continue
                a = _nokta(p["v0"], p["f0"], .004) - s.b(sd + "UpperArm"); ax = nrm(s.b(sd + "LowerArm") - s.b(sd + "UpperArm")); e1 = nrm(np.cross(ax, [0, 0, 1.0])); ac = (np.degrees(np.arctan2(a @ np.cross(ax, e1), a @ e1)) // 12).astype(int); bo_ = ((a @ ax) // .006).astype(int)
                if np.percentile(q, 97) < .05: continue
                m = (bo_ >= int(max(np.percentile(q, 3), .005) / .006)) & (bo_ <= int(np.percentile(q, 80) / .006)); ka = len(np.unique(ac[m])); dolu = len(np.unique(ac[m] * 1000 + bo_[m])) / max(1, ka * len(np.unique(bo_[m]))); s.not_.append("kapak adayı açı %d dolu %.2f" % (ka * 12, dolu))
                if ka * 12 < 170 or dolu < .8: continue                                # arma / şerit kapak değildir
                son = max(float(np.median(x)) for x in L); hh = ((p["v0"] - r) * nrm(Y0.al(Y0.n, fi, w))).sum(1); yk = float(np.clip(np.median(hh), .0035, .010)); qk = s.kol_s(k["v"], sd)[0]
                v, f, W = K.kes(k["v"], k["f"], son - qk, k["W"]); n = K.normaller(v, f); G = K.komsu(f, len(v)); qv = s.kol_s(v, sd)[0]; q0 = np.percentile(q, 2)
                if len(v) < 60: continue
                for _ in range(6): n = nrm(n + G @ n)
                v, f, src, ast = K.kenarla(K.duzle(v, f, 3) + n * (yk * ss(q0 - .005, q0 + .045, qv) - .001 * ss(q0 + .02, q0 - .01, qv))[:, None], f, .0035, .010); m = np.median(p["c"], 0); p.update(v=v, f=f, W=nrm1(W[src]), c=np.where((ast > .6)[:, None], m * .55, m), yeni=True, boyali=False); s.not_.append("omuz kapağı yenilendi")

    def bagla_sus(s):
        """süs (arma, fermuar, düğme, dikiş) oyundaki yerinde kumaşın hangi üçgenindeyse orada ve kendi yüksekliğinde kalır: ev sahibi nasıl eğilirse o da öyle eğilir, üst üste duran süslerin sırası bozulmaz"""
        for i in range(len(s.h)):
            p = s.h[i]
            if not p["sus"] or p.get("yeni"): continue
            A = [j for j in range(len(s.h)) if j != i and not s.h[j]["sus"] and not s.h[j].get("yeni")]; v0, en = p["v0"], (1e9, None); yk = (1e9, None)
            for j in A:
                q = s.h[j]; lo, hi = q["v0"].min(0) - .02, q["v0"].max(0) + .02
                if (v0.max(0) < lo).any() or (v0.min(0) > hi).any(): continue
                Y = q["_Y0"] = q.get("_Y0") or K.Yuzey(q["v0"], q["f0"], K.normaller(q["v0"], q["f0"]) * q["yon"]); r, fi, w, dd = Y.yakin(v0); n = nrm(Y.al(Y.n, fi, w)); h = ((v0 - r) * n).sum(1); puan = float(np.median(dd)) + (.004 if np.median(h) < -.0005 else 0)
                if puan < en[0]: en = (puan, j, fi, w, h, dd)
                if p["boy"] < .06 and dd.min() < yk[0]: yk = (float(dd.min()), j, fi, w, h, dd)
            if (en[1] is None or en[0] > .014) and yk[0] < .010: en = yk          # minik dikiş / düğüm: ortalaması kumaştan uzak dursa da değdiği kumaşa bağlıdır (atkı kayınca havada kalıyordu)
            elif en[1] is None or en[0] > .014: continue
            q = s.h[en[1]]; _, _, fi, w, h, dd = en; f0 = q["f0"]; p["ev_no"] = en[1]; p["_bg"] = (fi, w, h, dd)

    def yapistir(s):
        """bagla_sus'ta bulunan yere, ev sahibinin SON biçimi üstünde oturt (dinlenme uzayı)"""
        for i in range(len(s.h)):
            p = s.h[i]
            if "_bg" not in p: continue
            q = s.h[p["ev_no"]]; fi, w, h, dd = p["_bg"]; al = lambda A: (A[q["f0"][fi]] * w[..., None]).sum(1); n0 = K.normaller(q["r0"], q["f0"]) * q["yon"]
            if "ev_v" in q: rs = q["ev_v"]; Wq = q["W0"]; r1 = K.lbs(rs, Wq, s.M, None, True); n1 = K.normaller(r1, q["f0"]) * q["yon"]
            elif len(q["r"]) == len(q["r0"]): r1, Wq = q["r"], q["W"]; n1 = K.normaller(r1, q["f"]) * q["yon"]
            else: continue
            u = p["r0"] - al(q["r0"]); N0, N1 = nrm(al(n0)), nrm(al(n1)); hh = (u * N0).sum(1); T = K.komsu(p["f"], len(u)); D = al(r1) - al(q["r0"])
            tek = p["boy"] < .04 or (p["boy"] < .10 and p["d"].min() > .018 and len(u) < 400)       # ince arma kumaşla bükülür, tok parça (düğme, kese) bükülmez
            sabit = bool(p.get("bordur")) or np.linalg.norm(D, axis=1).max() < .0008          # kumaş orada oynamadıysa süs de oynamaz; seyrek örgülü kenar şeridi yalnız kumaşla birlikte kayar, en yakın yüzeye çekilmez
            if tek: D[:] = np.median(D, 0); N1[:] = nrm(N1.mean(0)); N0[:] = nrm(N0.mean(0))
            else:
                for _ in range(0 if np.percentile(dd, 90) < .003 else 3): D = .5 * D + .5 * (T @ D); N1 = nrm(N1 + T @ N1); N0 = nrm(N0 + T @ N0)
            r = p["r0"] + p.get("kay", 0) + D + (0 if sabit else (N1 - N0) * hh[:, None])
            if not tek and not sabit:                                                               # yumuşatmadan sonra oyundaki yüksekliğini geri ver
                Y = K.Yuzey(q["r"], q["f"], K.normaller(q["r"], q["f"]) * q["yon"]); a, fj, wj, _ = Y.yakin(r); m = nrm(Y.al(Y.n, fj, wj)); e = np.where(hh > -.0012, np.maximum(hh, .0009), hh) - ((r - a) * m).sum(1); e = np.where(np.abs(e) < .012, e, 0)       # kumaşın içinde kalmış parça oyundaki gibi içeride kalır
                for _ in range(2): e = .5 * e + .5 * np.asarray(T @ e).ravel()
                r = r + m * e[:, None]
            p["r"] = r; p.pop("_p", None); N = nrm1((Wq[q["f0"][fi]] * w[..., None]).sum(1))
            if "ev_v" in q or "_W0" not in q or np.abs(q["W"] - q["_W0"]).sum(1)[q["f0"][fi]].max() < .05: continue          # ev sahibinin kemik bağı değişmedi: süs de oyundaki bağında kalır (ortalama bağ küçük parçayı koşuda / duruşta kumaşa gömüyordu)
            if np.abs(N - p["W"]).sum(1).mean() < 1.2 and np.median(dd) < .010: p["W"] = np.tile(nrm1(N.mean(0)[None]), (len(N), 1)) if tek else N

    def havada(s, duzelt=False):
        """oyunda kumaşa değen (8 mm) süs parçalarından yeni biçimde 6 mm'den çok uzaklaşanlar: [(parça, mm)]"""
        O = []; Y1 = {}
        def yz(j):
            q = s.h[j]
            if j not in Y1 or Y1[j][0] is not q["r"]: Y1[j] = (q["r"], K.Yuzey(q["r"], q["f"]))
            return Y1[j][1]
        for i, p in enumerate(s.h):
            if not p["sus"] or p.get("yeni") or len(p["r"]) != len(p["r0"]): continue
            C = []
            for j, q in enumerate(s.h):
                if j == i or q["sus"] or q.get("yeni") or "r0" not in q or (p["r0"].min(0) > q["r0"].max(0) + .02).any() or (p["r0"].max(0) < q["r0"].min(0) - .02).any(): continue
                if ("Yr0", j) not in s._gc: s._gc["Yr0", j] = K.Yuzey(q["r0"], q["f0"])
                if ("hv", i, j) not in s._gc: s._gc["hv", i, j] = float(s._gc["Yr0", j].yakin(p["r0"])[3].min())
                e = s._gc["hv", i, j]
                if e < .008: C.append((e, j))
            if not C: continue
            y1 = min(float(yz(j).yakin(p["r"])[3].min()) for _, j in C)
            if y1 < min(C)[0] + .006: continue
            if duzelt:
                en = None
                for e, j in C:
                    q = s.h[j]
                    if len(q["r"]) != len(q["r0"]): continue
                    d, k = cKDTree(q["r0"]).query(p["r0"], workers=1)
                    m = d < d.min() + .012; r = p["r0"] + np.median((q["r"] - q["r0"])[k[m]], 0); u = float(yz(j).yakin(r)[3].min())
                    if en is None or u < en[0]: en = (u, r, j)
                if en: p["r"] = en[1]; p.pop("_p", None); p["ev_no"] = en[2]; y1 = en[0]
                if y1 < min(C)[0] + .006: continue
            O.append((i, round(y1 * 1000, 1)))
        return O

    def ciftler(s):
        """oyundaki ağda bir kumaşın ÜSTÜNDE duran süs / şerit / sargı noktaları: {(poz, i, j): (örnek no, yükseklik)}; örnek = (üçgen, ağırlık)"""
        if "cift" in s._gc: return s._gc["cift"]
        S, C, A = {}, {}, {}; rs = np.random.RandomState(11); aln = [float(np.linalg.norm(np.cross(q["r0"][q["f0"][:, 1]] - q["r0"][q["f0"][:, 0]], q["r0"][q["f0"][:, 2]] - q["r0"][q["f0"][:, 0]]), axis=1).sum()) for q in s.h]
        for i, p in enumerate(s.h):
            if p["tur"] or p["ana"]: continue
            fi, w = _ornek(p["r0"], p["f0"], .005); al = len(fi)
            if al > 1800: I = rs.permutation(al)[:1800]; fi, w = fi[I], w[I]
            S[i] = (fi, w)
        for k, M in s.PZ.items():
            V = [K.lbs(q["v"], q["W"], M) for q in s.eski]; N = [K.normaller(v, q["f"]) * p["yon"] for v, q, p in zip(V, s.eski, s.h)]; lo, hi = np.stack([v.min(0) for v in V]) - .012, np.stack([v.max(0) for v in V]) + .012; Y = {}
            for i, (fi, w) in S.items():
                q, nq = _al(V[i], N[i], s.eski[i]["f"], fi, w)
                for j in range(len(V)):
                    if j == i or j in s.ust[i] or aln[i] > .8 * aln[j] or (lo[i] > hi[j]).any() or (lo[j] > hi[i]).any(): continue
                    m = np.flatnonzero(((q > lo[j]) & (q < hi[j])).all(1))
                    if len(m) < 3: continue
                    if j not in Y: Y[j] = K.Yuzey(V[j], s.eski[j]["f"], N[j])
                    r, fj, wj, dd = Y[j].yakin(q[m], 6); nn = nrm(Y[j].al(N[j], fj, wj)); u = q[m] - r; h = (u * nn).sum(1); g = (h > .00005) & (h < .012) & (np.linalg.norm(u - nn * h[:, None], axis=1) < .002) & ((nn * nq[m]).sum(1) > .3)
                    if g.sum() >= 3: C[k, i, j] = (m[g], h[g], _ayri(_or(s.h[i], fi[m[g]]), _or(s.h[j], fj[g])))
                    g = (h < -.0002) & (h > -.010) & (np.linalg.norm(u - nn * h[:, None], axis=1) < .002) & ((nn * nq[m]).sum(1) > .3)
                    if s.h[i]["sus"] and g.sum() >= 3: A[k, i, j] = (m[g], h[g], _ayri(_or(s.h[i], fi[m[g]]), _or(s.h[j], fj[g])))          # oyunda kumaşın ALTINDA kalan süs kenarı (etek şeridinin üst kıyısı): dışarı taşmamalı
        s._gc["cift"] = (S, C, A); return s._gc["cift"]

    def cikar(s, tur=3):
        """oyunda kumaşın üstünde duran süs / şerit / sargı yeni biçimde kumaşın içine gömülmüşse, gömülen yeri kumaşın dışına alınır (üç poz)"""
        S, C, A = s.ciftler(); L = [(a, b, 1) for a, b in sorted(C.items(), key=lambda t: -s.h[t[0][1]]["k"])]; say = 0; once = {i: s.h[i]["r"].copy() for i in S}; h_ = {i for i, _ in s.havada()}
        for t in range(tur):
            Y = {}; n = 0
            for (k, i, j), (I, h0, _), yo in L:
                p, o = s.h[i], s.h[j]
                if p.get("yeni") or len(p["r"]) != len(p["r0"]): continue
                v, nv = s._poz(i, k); fi, w = S[i]; q, nq = _al(v, nv, p["f"], fi[I], w[I])
                if (j, k) not in Y or Y[j, k][0] is not s._poz(j, k)[0]: a, b = s._poz(j, k); Y[j, k] = (a, K.Yuzey(a, o["f"], b))
                Z = Y[j, k][1]; r, fj, wj, dd = Z.yakin(q, 8); nn = nrm(Z.al(Z.n, fj, wj)); u = q - r; h = (u * nn).sum(1); e = (np.minimum(h0, .0010) - h) if yo > 0 else h - np.maximum(h0, -.0008); g = (e > .0002) & (np.abs(h) < .012) & (np.linalg.norm(u - nn * h[:, None], axis=1) < .003) & ((nn * nq).sum(1) > .2)
                if not g.any(): continue
                E = np.zeros(len(v)); D = np.zeros((len(v), 3)); ks = p["f"][fi[I[g]]]; e = np.minimum(e[g] + .0002, .006)
                for a in range(3): np.maximum.at(E, ks[:, a], e); np.add.at(D, ks[:, a], nn[g] * yo)
                m = np.flatnonzero(E > 0); s._kay(p, m, nrm(D[m]) * E[m][:, None], s.PZ[k], tur=2, zar=.6, sbr=False); n += int(g.sum())
            say += n
            if n < 5: break
        for i, r in once.items():                                                 # iki kumaş arasında kalan küçük süs itile itile havaya kalkmasın: en çok 8 mm, havada kalan eski yerine döner
            p = s.h[i]; u = p["r"] - r; b = np.linalg.norm(u, axis=1).max()
            if b > .008: p["r"] = r + u * (.008 / b); p.pop("_p", None)
        for i, _ in s.havada():
            if i in once and i not in h_: s.h[i]["r"] = once[i]; s.h[i].pop("_p", None)
        if say: s.not_.append("gömük süs: %d nokta dışarı" % say)

    def gomuk(s):
        """oyunda görünen süs / şerit / sargı yüzeyinden, yeni biçimde altındaki başka renk kumaşın içine gömülen alan: [(cm2, görünen cm2, parça, poz)] büyükten küçüğe"""
        S, C, A = s.ciftler(); O = {}; Y = {}
        for yo, ((k, i, j), (I, h0, ay)) in [(1, x) for x in C.items()] + [(-1, x) for x in A.items()]:
            p, o = s.h[i], s.h[j]
            if k == "kol" or p.get("yeni") or len(p["r"]) != len(p["r0"]) or not ay.any(): continue
            fi, w = S[i]; V = [K.lbs(q["v"], q["W"], s.PZ[k]) for q in s.eski] if ("H", k) not in s._gc else None
            if V is not None: s._gc["H", k] = (V, K.Yuzey(*PR.birlestir(*[(v, q["f"]) for v, q in zip(V, s.eski)])))
            if yo > 0 and ("gor", k, i) not in s._gc: V, H = s._gc["H", k]; J = np.unique(np.concatenate([x[0][x[2]] for t_, x in C.items() if t_[:2] == (k, i)])); q, nq = _al(V[i], K.normaller(V[i], s.eski[i]["f"]) * p["yon"], s.eski[i]["f"], fi[J], w[J]); x = np.zeros(len(fi), bool); x[J] = ~np.isfinite(H.isin(q + nq * .0002, nq, .06)[0]); s._gc["gor", k, i] = x
            m = ay & s._gc["gor", k, i][I] if yo > 0 else ay
            if m.sum() < 2: continue
            I = I[m]; v, nv = s._poz(i, k); q, nq = _al(v, nv, p["f"], fi[I], w[I])
            if (j, k) not in Y: a, b = s._poz(j, k); Y[j, k] = K.Yuzey(a, o["f"], b)
            Z = Y[j, k]; r, fj, wj, dd = Z.yakin(q, 8); nn = nrm(Z.al(Z.n, fj, wj)); u = q - r; h = (u * nn).sum(1); g = (h * yo < -.0001) & (np.abs(h) < .012) & (np.linalg.norm(u - nn * h[:, None], axis=1) < .003) & ((nn * nq).sum(1) > .2)
            if yo < 0 and g.any():                                                    # altta kalması gereken: gerçekten dışarıdan görünüyor mu
                if ("H1", k) not in Y: V = [s._poz(x, k)[0] for x in range(len(s.h))]; Y["H1", k] = K.Yuzey(*PR.birlestir(*[(v_, x["f"]) for v_, x in zip(V, s.h)]))
                J = np.flatnonzero(g); g[J] = ~np.isfinite(Y["H1", k].isin(q[J] + nq[J] * .0002, nq[J], .06)[0])
            if g.any(): O.setdefault((k, i, yo), set()).update(I[g].tolist())
        R = []
        for (k, i, yo), g in O.items():
            fi, w = S[i]; p = s.h[i]; t = p["r"][p["f"]]; al = np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1) / 2; ys = al.sum() / len(fi) * 1e4; R.append((round(float(len(g) * ys), 2), round(float((s._gc["gor", k, i].sum() if yo > 0 else len(fi)) * ys), 2), i, k if yo > 0 else k + " taşan"))
        return sorted(R, reverse=True)

    def dinlen(s):
        for p in s.h: p["r"] = K.lbs(p["v"], p["W"], s.M, None, True)

    def es_kenar(s, i):
        """i parçasının, kendisiyle aynı renkte ve ne üstünde ne altında olan komşu kumaşa (öteki yarı) değdiği köşeler"""
        if ("es", i) in s._gc: return s._gc["es", i]
        p = s.h[i]; O = []; m0 = np.median(p["c"], 0); T = cKDTree(p["r0"])
        for j, q in enumerate(s.h):
            if j == i or q["sus"] or j in s.ust[i] or i in s.ust[j] or np.abs(np.median(q["c"], 0) - m0).max() > .08 or len(q["r0"]) < 60: continue
            k = np.unique(np.concatenate([np.asarray(x, int) for x in T.query_ball_point(q["r0"], .004)] or [np.zeros(0, int)]))
            if len(k) > 4: O.append(p["r0"][k])
        s._gc["es", i] = np.concatenate(O) if O else np.zeros((0, 3)); return s._gc["es", i]

    def bagla(s):
        """üst üste duran katman aynı kemikle oynar: aradaki kayma (koşuda alttakinin çıkması) baştan yok"""
        for i in s.sira:
            p = s.h[i]; U = [s.h[j] for j in s.ust[i] if not s.h[j]["sus"]]; A = [s.h[j] for j in s.alt[i] if not s.h[j]["sus"]]
            p["_W0"] = p["W"].copy()
            if p["sus"] and "_bg" in p: continue
            if p["sus"] and A:                                                   # süs: ev sahibinin ağırlığı; küçükse tek parça
                Y = _yz(A); W = np.concatenate([q["W"] for q in A]); _, fi, w, d = Y.yakin(p["r"])
                if np.median(d) > .009: continue
                N = nrm1(Y.al(W, fi, w)); fark = np.abs(N - p["W"]).sum(1).mean()
                if fark > 1.1: continue
                if p["boy"] < .09: N[:] = N.mean(0)
                else:
                    L = K.komsu(p["f"], len(N))
                    for _ in range(4): N = .5 * N + .5 * (L @ N)
                p["W"] = nrm1(N)
            elif U and not p["sus"]:
                Y = _yz(U); W = np.concatenate([q["W"] for q in U]); lo, hi = Y.v.min(0) - .02, Y.v.max(0) + .02; m = np.nonzero(((p["r"] > lo) & (p["r"] < hi)).all(1))[0]
                if not len(m): continue
                q, fi, w, d = Y.yakin(p["r"][m]); nn = nrm(Y.al(Y.n, fi, w)); u = p["r"][m] - q; h = (u * nn).sum(1); N = K.normaller(p["r"], p["f"])[m] * p["yon"]; Wq = nrm1(Y.al(W, fi, w)); f_ = np.abs(Wq - p["W"][m]).sum(1); k = (np.linalg.norm(u - nn * h[:, None], axis=1) < .003) & ((N * nn).sum(1) > .3)
                t = np.zeros(len(p["r"])); t[m] = np.where(k, ss(.013, .006, np.abs(h)) * ss(1.2, .8, f_), 0); H = p["W"].copy(); H[m] = Wq; L = K.komsu(p["f"], len(t))
                for _ in range(4): t = .5 * t + .5 * np.asarray(L @ t).ravel()
                es = s.es_kenar(i)
                if len(es): t = t * ss(.008, .050, cKDTree(es).query(p["r0"], workers=1)[0]) if len(t) == len(p["r0"]) else t          # iki yarımdan dikilen palto: birleşme yerinde iki yarım aynı bağda kalır, yoksa sırt ortası hareket edince açılır
                for _ in range(2): H = np.where((t < .02)[:, None], H, .5 * H + .5 * (L @ H))
                p["W"] = nrm1(p["W"] * (1 - t[:, None]) + H * t[:, None])
                s._bag_geri(p, U, L)

    def _bag_geri(s, p, U, L, pay=.0008):
        """yeni bağ koşuda astarı üstündeki kumaştan dışarı çıkarıyorsa (etek yırtmacı) o çevre oyundaki bağına döner; üç turda düzelmezse parça bütünüyle oyundaki bağında kalır"""
        E = p["_W0"]; PO = []; es = s.es_kenar(next(i for i, q in enumerate(s.h) if q is p))
        for k, M in s.PZ.items():
            if k == "durus": continue
            VV = [K.lbs(q["r"], q["W"], M) for q in U]; Y = K.Yuzey(*PR.birlestir(*[(v, q["f"]) for v, q in zip(VV, U)])); Y = K.Yuzey(Y.v, Y.f, np.concatenate([K.normaller(v, q["f"]) * q["yon"] for v, q in zip(VV, U)])); PO.append((M, Y))
        f = p["f"]
        def h_(W, M, Y):                                                          # köşe + üçgen ortası: astarın kumaştan ne kadar dışarıda olduğu
            v = K.lbs(p["r"], W, M); c = np.concatenate([v, v[f].mean(1)]); r, fi, w, d = Y.yakin(c); return np.where(d < .06, ((c - r) * nrm(Y.al(Y.n, fi, w))).sum(1), -1.)
        H0 = [h_(E, M, Y) for M, Y in PO]; n = len(p["r"]); g = np.zeros(n)
        for tur in range(3):
            y = np.zeros(n); W = nrm1(p["W"] * (1 - g[:, None]) + E * g[:, None])
            for (M, Y), h0 in zip(PO, H0):
                k = h_(W, M, Y) > np.maximum(h0, -.0006) + pay; y[k[:n]] = 1; y[f[k[n:]].ravel()] = 1
            if y.sum() < 3: break
            for _ in range(8 + 8 * tur): y = np.maximum(y, np.asarray(L @ y > .05).ravel())
            for _ in range(4): y = np.maximum(y * (y >= 1), .5 * y + .5 * np.asarray(L @ y).ravel())
            g = np.maximum(g, y)
        else: g[:] = 1
        if g.any(): p["W"] = nrm1(p["W"] * (1 - g[:, None]) + E * g[:, None]); p.pop("_p", None)
        for _ in range(3):                                                        # yine de taşan astar içeri çekilir (dıştan görünmeyen yüz; en çok 5 mm)
            e = np.zeros(n)
            for (M, Y), h0 in zip(PO, H0):
                h = h_(p["W"], M, Y); k = (h > np.maximum(h0, -.0006) + .0003) & (h0 < 0) & (h0 > -.02) & (h < .006); a = np.where(k, h + .0012, 0); np.maximum.at(e, np.arange(n), a[:n]); [np.maximum.at(e, f[:, q], a[n:]) for q in range(3)]
            if e.max() <= 0: break
            e = np.minimum(e, .003)
            for _ in range(3): e = np.maximum(e, np.asarray(L @ e).ravel())
            if len(p["serbest"]) == n: e[p["serbest"]] = 0
            if len(es) and len(p["r0"]) == n: e = e * ss(.008, .030, cKDTree(es).query(p["r0"], workers=1)[0])
            p["r"] = p["r"] - (K.normaller(p["r"], f) * p["yon"]) * e[:, None] * p.get("astar_yon", 1.); p.pop("_p", None)

    def _poz(s, i, k):
        p = s.h[i]; ck = p.setdefault("_p", {})
        if k not in ck: v = K.lbs(p["r"], p["W"], s.PZ[k]); ck[k] = (v, K.normaller(v, p["f"]) * p["yon"])
        return ck[k]

    def _topla(s, L, k, lo, hi):
        V, F, N, n = [], [], [], 0
        for j in L:
            a, b = s._poz(j, k)
            if (a.min(0) > hi).any() or (a.max(0) < lo).any(): continue
            f = s.h[j]["f"]; t = a[f]; m = ((t.min(1) < hi) & (t.max(1) > lo)).all(1)
            if m.any(): V.append(a); N.append(b); F.append(f[m] + n); n += len(a)
        return K.Yuzey(np.concatenate(V), np.concatenate(F), np.concatenate(N)) if F else None

    def _dis(s, p):
        """çift katlı kumaşta hangi köşe dış yüzde (gövdeden dışarı bakıyor), iç yüzdeki köşenin dış yüzdeki eşi (1,6 cm içinde yoksa -1)"""
        c = p.get("_ds")
        if c is None or c[0] is not p["f"]:
            r = p["r"]; q, fi, w, h = s.Yr.yakin(r); n = K.normaller(r, p["f"]) * p["yon"]; u = np.where((h > .012)[:, None], nrm(r - q), nrm(s.Yr.al(s.Yr.n, fi, w))); a = (n * u).sum(1) > 0; e = -np.ones(len(r), int)
            if a.any() and (~a).any(): x, j = cKDTree(r[a]).query(r[~a], workers=1); e[~a] = np.where(x < .016, np.flatnonzero(a)[j], -1)
            c = p["_ds"] = (p["f"], a, e)
        return c[1], c[2]

    def _kay(s, p, m, d, M, tur=7, zar=.87, sbr=True):
        A = np.einsum("nb,bij->nij", p["W"][m], M[:, :3, :3]); D = np.zeros_like(p["r"]); x = np.linalg.solve(A, d[..., None])[..., 0]; u = np.linalg.norm(x, axis=1); D[m] = x * np.minimum(1, (.012 if sbr else .026) / np.maximum(u, 1e-9))[:, None]; L = K.komsu(p["f"], len(D)); sb = p["serbest"] if len(p.get("serbest", ())) == len(D) else None
        if p["sus"] and p["boy"] < .13: D[:] = D[m][np.argsort(-np.linalg.norm(D[m], axis=1))[:max(1, len(m) // 4)]].mean(0)       # küçük parça biçimini korur, bütün kayar
        else:
            for _ in range(tur): D2 = zar * (L @ D); D = np.where((np.linalg.norm(D2, axis=1) > np.linalg.norm(D, axis=1))[:, None], D2, D)
            for _ in range(2): D = np.where((np.linalg.norm(D, axis=1) > 0)[:, None], .5 * D + .5 * (L @ D), D)
            if sb is not None and sbr: D[sb] = 0
            if not sbr: e = s._dis(p)[1]; k = np.flatnonzero(e >= 0); D[k] = D[e[k]]          # dış yüz içeri itilince iç yüz de aynı kadar gider: kat kalınlığı korunur
        p["r"] = p["r"] + D; p.pop("_p", None)

    def coz(s, tur=2, pay=.0014):
        """alttaki kumaşın üsttekini DELEN adası içeri itilir. Ada: kesişme çizgisi kapalı, üst kumaşın kenarına değmiyor; kenara değen kesişme gerçek bindirmedir (yaka, pelerin eteği), dokunulmaz"""
        from scipy.sparse import csr_matrix as csr; from scipy.sparse.csgraph import connected_components as cc; from scipy.spatial import cKDTree
        ken = lambda p: np.unique(np.concatenate(l)) if (l := K.donguler(p["f"])) else np.zeros(0, int); say = 0
        for t in range(tur):
            for k, M in s.PZ.items():
                for i in s.sira:                                                 # üstten alta
                    p = s.h[i]; U = [j for j in s.ust[i] if not s.h[j]["sus"] and s.h[j]["yon"] > 0]     # astar hiçbir zaman üst kumaş değildir
                    if not U or p["sus"] or p["yon"] < 0: continue
                    v, n = s._poz(i, k); Y = s._topla(U, k, v.min(0) - .02, v.max(0) + .02)
                    if Y is None: continue
                    m = np.nonzero(((v > Y.v[Y.f].min((0, 1)) - .015) & (v < Y.v[Y.f].max((0, 1)) + .015)).all(1))[0]
                    if not len(m): continue
                    q, fi, w, _ = Y.yakin(v[m]); nn = nrm(Y.al(Y.n, fi, w)); u = v[m] - q; h = (u * nn).sum(1); y = ((n[m] * nn).sum(1) > .3) & (np.linalg.norm(u - nn * h[:, None], axis=1) < .003) & (h > .0002) & (h < .010) & s._dis(p)[0][m]          # yalnız dış yüz: iç yüz üsttekinin altındadır, "taşmış" sayılıp dışarı itiliyordu (yaka dibinden çıkan astar)
                    if not y.any(): continue
                    B = np.concatenate([s._poz(j, k)[0][ken(s.h[j])] for j in U] or [np.zeros((0, 3))]); I = m[y]; q, nn, h = q[y], nn[y], h[y]; kn = cKDTree(B).query(q)[0] < .007 if len(B) else np.zeros(len(I), bool); mp = -np.ones(len(v), int); mp[I] = np.arange(len(I)); e = np.concatenate([p["f"][:, [0, 1]], p["f"][:, [1, 2]], p["f"][:, [2, 0]]]); e = mp[e]; e = e[(e >= 0).all(1)]
                    ns, et = cc(csr((np.ones(len(e)), (e[:, 0], e[:, 1])), shape=(len(I), len(I))), directed=False); kotu = np.bincount(et, kn, ns) > 0
                    boy_ = np.array([np.ptp(q[et == c], 0).max() if (et == c).sum() > 1 else 0 for c in range(ns)]); t_ = v[p["f"]]; al = np.zeros(len(v)); [np.add.at(al, p["f"][:, x_], np.linalg.norm(np.cross(t_[:, 1] - t_[:, 0], t_[:, 2] - t_[:, 0]), axis=1) / 6) for x_ in range(3)]; en_ = np.bincount(et, al[I], ns) / np.maximum(boy_, 1e-3); uzun = (boy_ > .09) & (en_ < .040) & (boy_ > 3 * en_)          # belde uzun ince yarık (etek ucu / kemer kenarı üstteki kumaşı kesiyor): görünen kumaş değil, hatadır
                    kotu |= ((np.bincount(et, minlength=ns) > .06 * len(v)) | (boy_ > .09)) & ~uzun      # büyük yüz zaten görünen kumaştır
                    g = ~kotu[et]
                    if g.any(): s._kay(p, I[g], -nn[g] * (h[g] + pay)[:, None], M, sbr=False); say += int(g.sum())
        if say: s.not_.append("delen ada: %d köşe içeri" % say)

    def boyat(s):
        for p in s.h:
            if p.get("boyali") or len(p["r"]) < 150: continue
            v = p["r"]; e = float(np.median(np.linalg.norm(v[p["f"][:, 0]] - v[p["f"][:, 1]], axis=1))); p["c_ham"] = p["c"].copy(); p["c"] = np.clip(TK.boya(v, p["f"], p["c"], cukur=.2, leke=.018, olcek=.17, yum=7, e0=max(.0009, .0011 * (e / .008) ** 1.5))[:, :3], 0, 1)

    # ------------------------------------------------------------ ölçüm
    def gecme(s, L):
        """GÖRÜNEN geçme: üstte olması gereken parçanın 1 mm'den fazla dışına çıkan ve önü kapalı olmayan köşe (üç poz toplamı, en derin mm)"""
        say, en = 0, 0.0
        for k, M in s.PZ.items():
            Q = [(lambda v: (v, K.normaller(v, p["f"])))(K.lbs(p["v"], p["W"], M)) for p in L]; H = K.Yuzey(*PR.birlestir(*[(a, p["f"]) for (a, _), p in zip(Q, L)]))
            for i in range(len(L)):
                U = [j for j in s.ust[i] if not s.h[j]["sus"]]
                if not U or s.h[i]["sus"]: continue
                v, n = Q[i]; Y = K.Yuzey(*PR.birlestir(*[(Q[j][0], L[j]["f"]) for j in U])); m = np.nonzero(((v > Y.v.min(0)) & (v < Y.v.max(0))).all(1))[0]
                if not len(m): continue
                q, fi, w, _ = Y.yakin(v[m]); nn = nrm(Y.al(Y.n, fi, w)); u = v[m] - q; h = (u * nn).sum(1); y = ((n[m] * nn).sum(1) > .4) & (np.linalg.norm(u - nn * h[:, None], axis=1) < .0015) & (h > .001) & (h < .03); m, h = m[y], h[y]
                if not len(m): continue
                t, _, _ = H.isin(v[m] + n[m] * .0015, n[m], .09); g = ~np.isfinite(t); say += int(g.sum()); en = max(en, float(h[g].max()) if g.any() else 0)
        return say, en * 1000

    def delme(s, L, px=.006):
        """altta kalması gereken kumaşın, üstündekini delip AYRI RENKTE göründüğü alan (cm2): {(poz, parça): alan}. goruntu 6 mm ile bakar, omuz kenarındaki ince tarağı kaçırıyordu"""
        O = {}; s._dy = {}
        for k in ("durus", "kosu"):
            M = s.PZ[k]; V = [K.lbs(p["v"], p["W"], M) for p in L]; H = K.Yuzey(*PR.birlestir(*[(v_, p["f"]) for v_, p in zip(V, L)]))
            for i in range(len(L)):
                U = [j for j in s.ust[i] if not s.h[j]["sus"]]
                if not U or s.h[i]["sus"]: continue
                v, n = PR.birlestir(*[(V[j], L[j]["f"]) for j in U]), np.concatenate([K.normaller(V[j], L[j]["f"]) * s.h[j]["yon"] for j in U]); Y = K.Yuzey(*v, n); c = np.concatenate([_ham(L[j])[:, :3] for j in U]); t = V[i][L[i]["f"]]; q = _nokta(None, None, px, t); nq = nrm(_nokta(None, None, px, t, np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]))) * s.h[i]["yon"]; cq = _nokta(None, None, px, t, _ham(L[i])[L[i]["f"]].mean(1)[:, :3])
                m = ((q > Y.v.min(0) - .01) & (q < Y.v.max(0) + .01)).all(1); q, nq, cq = q[m], nq[m], cq[m]
                if not len(q): continue
                d_, j_ = Y.t.query(q, k=1, distance_upper_bound=.03); m = np.isfinite(d_); m[m] = ((q[m] - Y.c[j_[m]]) * nrm(Y.n[Y.f[j_[m]]].mean(1))).sum(1) > -.003; q, nq, cq = q[m], nq[m], cq[m]          # üstündekinin açıkça altında kalan nokta delemez
                if not len(q): continue
                r, fi, w, d = Y.yakin(q, 6); nn = nrm(Y.al(Y.n, fi, w)); h = ((q - r) * nn).sum(1); g = (h > .0004) & (h < .012) & (np.linalg.norm(q - r - nn * h[:, None], axis=1) < .0015) & ((nn * nq).sum(1) > .3) & _ayri(cq, Y.al(c, fi, w))
                if g.any(): J = np.flatnonzero(g); _, tek = np.unique(np.floor(q[J] / px).astype(int), axis=0, return_index=True); J = J[tek]; kat = max(1.0, len(J) / 1200); J = J[np.random.RandomState(7).permutation(len(J))[:1200]]; T_, _, _ = H.isin(q[J] + nq[J] * .0012, nq[J], .06); g = np.zeros(len(q), bool); g[J[~np.isfinite(T_)]] = True          # yalnız dışarıdan görünen
                if g.any(): s._dy[k, i] = q[g].copy(); O[k, i] = len(np.unique(np.floor(q[g] / px).astype(int), axis=0)) * px * px * 1e4 * kat          # çok noktada örnekle ölçülür (ışın pahalı)
        return O

    def goruntu(s, L0, L1, px=.006):
        """iki ağ (gövdeyle) çepeçevre, iki pozda parça numarasıyla çizilir. Döner: yanlış görünen pay % (eskiden 3 cm çevresinde o parça görünmüyordu: delik, astar, alttan çıkan kumaş; en kötü görünüş) ve küçük leke sayıları (eski, yeni)"""
        from scipy.ndimage import binary_dilation as bd, binary_opening as bo, label, find_objects
        en, l0, l1 = 0.0, 0, 0; b = s.P.bod; g = (325, 345); yer = None; disk = np.hypot(*np.mgrid[-5:6, -5:6]) <= 5.2
        for k in ("durus", "kosu"):
            M = s.PZ[k]; B = _nokta(K.lbs(b["vd"].astype(float), b["W"], M[:b["W"].shape[1]]), b["f"], px); C = []
            for L in (L0, L1):
                if L is L0 and (k, "var") in s._gc: C.append(None); continue
                Q, Nq, Cq = [], [], [np.tile([.98, .80, .66], (len(B), 1))]
                for p in L: v = K.lbs(p["v"], p["W"], M); t = v[p["f"]]; Q.append(_nokta(v, p["f"], px)); Cq.append(_nokta(None, None, px, t, p["c"][p["f"]].mean(1)[:, :3]) if "c" in p else np.zeros((len(Q[-1]), 3))); Nq.append(_nokta(None, None, px, t, np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])))
                C.append((np.concatenate([B] + Q), np.concatenate([np.zeros(len(B), int)] + [np.full(len(q), i + 1) for i, q in enumerate(Q)]), np.concatenate([np.zeros((len(B), 3))] + Nq), np.concatenate(Cq)))
            for a in list(range(0, 360, 60 if k == "durus" else 90)) + ([1030, 1150, 1210, 1330] if k == "durus" else [1180]):          # 1000+: oyun kamerası gibi 28° yukarıdan (omuz üstü, yaka dibi yalnız buradan görünür)
                R = K.rot([1, 0, 0], 28) @ K.rot([0, 1, 0], a - 1000) if a >= 1000 else K.rot([0, 1, 0], a); E, Ar, Rk = [], [], []
                for sr, X_ in enumerate(C):
                    if X_ is None or (sr == 0 and (k, a) in s._gc): x0 = s._gc[k, a]; E.append(x0[0]); Ar.append(x0[1]); Rk.append(x0[2]); continue
                    q, no, nq, cq = X_
                    w = q @ R.T; ix = ((w[:, 0] + .96) / px).astype(int); iy = ((w[:, 1] + .1) / px).astype(int); o = (ix >= 0) & (iy >= 0) & (ix < g[0]) & (iy < g[1]); z = w[o, 2] - (no[o] == 0) * .0015; kod = no[o] * 2 + ((nq[o] @ R[2]) < 0)
                    T = np.zeros(g[0] * g[1], np.int64); np.maximum.at(T, ix[o] * g[1] + iy[o], ((z + 3) * 1e5).astype(np.int64) * (1 << 22) + np.arange(len(z)) + 1); T = T.reshape(g); sn = T % (1 << 22) - 1; kd = np.where(T > 0, kod[sn], -1); Rk.append(np.where((T > 0)[..., None], cq[o][sn], 0))
                    E.append(np.where(T > 0, kd // 2, -1)); Ar.append((T > 0) & (kd % 2 == 1))
                    if sr == 0: s._gc[k, a] = (E[0], Ar[0], Rk[0])
                kot = np.zeros(g, bool); K0, K1 = E[0] + 1, E[1] + 1; O0, O1 = find_objects(K0, len(L0) + 1), find_objects(K1, len(L0) + 1)
                for i in range(1, len(L0) + 2):
                    c1 = O1[i - 1] if i - 1 < len(O1) else None; c0 = O0[i - 1] if i - 1 < len(O0) else None
                    for z, (kk, c) in enumerate(((K0, c0), (K1, c1))):
                        if c is None: continue
                        lb, n = label(kk[c] == i)
                        if n > 1: u = int((np.bincount(lb.ravel())[1:] < 9).sum()); l0 += u * (z == 0); l1 += u * (z == 1)
                    if c1 is None: continue
                    c = tuple(slice(max(0, q.start - 9), q.stop + 9) for q in c1); kot[c] |= (K1[c] == i) & ~bd(K0[c] == i, disk) & (K0[c] > (0 if i == 1 else 1))
                fark = np.abs(Rk[1] - Rk[0]).max(2) > .11; ars = Ar[1] & ~bd(Ar[0], disk) & (K0 > 1); s.icy = max(getattr(s, "icy", 0), int(np.bincount(label(bo(Ar[1] & ~bd(Ar[0], np.ones((3, 3))) & (K0 > 1) & (K1 > 1), np.ones((2, 2))))[0].ravel())[1:].max(initial=0))); kot = bo((kot | ars) & fark); pay = 100.0 * kot.sum() / max(1, (E[0] > 0).sum()); ark = bo(ars & fark, np.ones((2, 2))); tk_ = [int(np.bincount(label(x)[0].ravel())[1:].max(initial=0)) for x in (kot, ark)]; s.tek = [max(a_, b_) for a_, b_ in zip(getattr(s, "tek", [0, 0]), tk_)]
                if os.environ.get("BAK"):
                    from PIL import Image
                    rr = np.random.RandomState(5).randint(60, 255, (400, 3)).astype(np.uint8); rr[0] = 0; rr[1] = (255, 220, 190); im = np.concatenate([rr[K0], rr[K1], np.where(kot[..., None], np.uint8([255, 0, 0]), rr[K1] // 3)]); Image.fromarray(np.ascontiguousarray(im.transpose(1, 0, 2)[::-1])).save(os.path.join(TMP, "gor", "et_%s_%s_%d.png" % (s.ad, k, a)))
                s._gc[k, "var"] = True
                if pay > en: en = pay; w = np.argwhere(kot); no, sy = np.unique(E[1][kot], return_counts=True); yer = [k, a, *[round(float(x), 2) for x in w.mean(0) * px - [.96, .1]], {int(x): int(y) for x, y in zip(no, sy) if y > 15}]
        return round(en, 2), l0, l1, yer

    def olc_sirt(s, L):
        """duruşta sırt boşluğu: (kürekte cm, belde en çok cm, 3 cm'de en çok değişim cm)"""
        M = s.PZ["durus"]; b = s.P.bod; bv = K.lbs(b["vd"].astype(float), b["W"], M[:b["W"].shape[1]]); I = [i for i, p in enumerate(s.h) if p["ana"]]
        if not I: return None
        I = s.olcu if hasattr(s, "olcu") else I
        v, f = PR.birlestir(*[(K.lbs(L[i]["v"], L[i]["W"], M), L[i]["f"]) for i in I]); y1 = s.b("Neck")[1]; Y = np.arange(max(v[:, 1].min(), s.b("Hips")[1]) + .01, y1 - .03, .0101); G = DZ.arka(bv, b["f"], 0, Y) - DZ.arka(v, f, 0, Y); G = G[np.isfinite(G)] * 100
        if len(G) < 8: return None
        return [round(float(np.interp(y1 - .12, Y[:len(G)], G)), 1), round(float(G.max()), 1), round(float(np.abs(G[3:] - G[:-3]).max()), 1)]

    def bitir(s, erken=False):
        yeni = [dict(v=p["r"], f=p["f"], W=nrm1(K.dort(p["W"])), c=p["c"], c_ham=p.get("c_ham")) for p in s.h]; R = dict(ad=s.ad, parca=len(s.h), kose=[s.nv0, sum(len(p["r"]) for p in s.h)], ucgen=[s.nf0, sum(len(p["f"]) for p in s.h)], tup=[p["tur"] for p in s.h if p["tur"]], sirt0=s.olc_sirt(s.eski), sirt1=s.olc_sirt(yeni))
        R["havada"] = s.havada()
        if "d0" not in s._gc: s._gc["d0"] = s.delme(s.eski); s._gc["d0y"] = s._dy
        s._d0 = s._gc["d0"]; d1 = s.delme(yeni); y0, yb = {}, (0.0, None)                   # oyunda hiç delinmeyen yerde (2,5 cm çevresi) yeni çıkan sızıntı: küçük de olsa göze batar
        for (k_, i_), q_ in s._gc["d0y"].items(): y0.setdefault(k_, []).append(q_)
        for (k_, i_), q_ in s._dy.items():
            u_ = cKDTree(np.concatenate(y0[k_])).query(q_)[0] > .025 if k_ in y0 else np.ones(len(q_), bool); u_ = len(np.unique(np.floor(q_[u_] / .006).astype(int), axis=0)) * .36
            if u_ > yb[0]: yb = (u_, (k_, i_))
        R["yeni_yer"] = [round(yb[0], 1), yb[1]]; YS = 5.0
        fk = {k_: d1[k_] - s._d0.get(k_, 0) for k_ in d1}; sn = {k_: max(15.0, .04 * s._d0.get(k_, 0)) for k_ in fk}; de = max(fk, key=lambda q: fk[q] / sn[q]) if fk else None; s._sn = sn[de] if de else 10.0; R["delme"] = [round(sum(s._d0.values()), 1), round(sum(d1.values()), 1), round(fk[de], 1) if de else 0, list(de) if de else None]
        gm = s.gomuk(); R["gomuk"] = [round(sum(x[0] for x in gm), 1), [list(x) for x in gm[:4]]]; GM = [x for x in gm if x[0] > (max(GY, .015 * x[1]) if "taşan" not in x[3] else max(2.5, .03 * x[1]))]
        if erken and GM: R.update(sonuc="KALDI süs gömülüyor %s" % (GM[:3],), yanlis=0, leke=[0, 0], yer=None, notlar=s.not_, kayma_cm=0); return R
        if erken and (R["delme"][2] > s._sn or yb[0] > YS): R.update(sonuc="KALDI alttaki kumaş deliyor %.1f cm2 %s, yeni yerde %.1f" % (R["delme"][2], de, yb[0]), yanlis=0, leke=[0, 0], yer=None, notlar=s.not_, kayma_cm=0); return R          # pahalı görüntü denetimine girmeden sıradaki biçim
        s.tek = [0, 0]; s.icy = 0; a = s.goruntu(s.eski, yeni); R["tek"] = s.tek; R["icy"] = s.icy; R["yanlis"], R["leke"], R["yer"], R["notlar"] = a[0], [a[1], a[2]], a[3], s.not_; k = []
        if R["yanlis"] > .36: k.append("yanlış görünen %.2f%% %s" % (R["yanlis"], R["yer"]))
        if s.tek[1] > 14 or s.tek[0] > 38: k.append("tek parça leke %d px, astar %d px" % tuple(s.tek))
        if s.icy > 7: k.append("kumaşın iç yüzü çıkmış %d px" % s.icy)          # oyunda görünmeyen iç yüz (yaka dibi, omuz üstü); eski çözücünün harika_m hatası 12, düzgünler 0-4
        if a[2] > a[1] * 1.15 + 14: k.append("leke %d→%d" % (a[1], a[2]))
        if R["sirt1"] and R["sirt0"] and R["sirt1"][2] > R["sirt0"][2] + .3: k.append("sırt basamağı %.1f→%.1f" % (R["sirt0"][2], R["sirt1"][2]))
        if yb[0] > YS: k.append("yeni yerde deliyor %.1f cm2 %s" % yb)
        if R["delme"][2] > s._sn: k.append("alttaki kumaş deliyor %.1f cm2 %s" % (R["delme"][2], de))
        if GM: k.append("süs gömülüyor %s" % (GM[:3],))
        if R["havada"]: k.append("havada süs %s" % R["havada"][:4])
        if R["ucgen"][1] > 1.35 * R["ucgen"][0]: k.append("üçgen fazla")
        kay = max(float(np.linalg.norm(p["r"] - p["r0"], axis=1).max()) if len(p["r"]) == len(p["r0"]) and not p.get("yeni") else 0 for p in s.h); R["kayma_cm"] = round(kay * 100, 1)
        if kay > .11: k.append("aşırı kayma %.1f cm" % (kay * 100))
        R["sonuc"] = "KALDI " + "; ".join(k) if k else "GECTI"
        V, N, C, W, F, n = [], [], [], [], [], 0
        for p in s.h:
            if len(p["r"]) == len(p["r0"]) and np.array_equal(p["f"], p["f0"]) and not p.get("yeni"):          # örgüsü değişmeyen parça oyundaki köşe düzeniyle yazılır: keskin kenar ve birleşme yerindeki ışık aynen kalır
                iv, fa, na, ca = p["asil"]; V.append(p["r"][iv]); N.append(nrm(na + (K.normaller(p["r"], p["f"]) - K.normaller(p["r0"], p["f0"]))[iv])); C.append(np.clip(ca + (p["c"][:, :3] - p["c0"])[iv], 0, 1)); W.append(p["W"][iv]); F.append(fa + n); n += len(iv); continue
            V.append(p["r"]); n_ = K.normaller(p["r"], p["f"]); N.append(nrm(n_ + p["nf"]) if len(p.get("nf", ())) == len(n_) and not p.get("yeni") else n_); C.append(np.clip(p["c"], 0, 1)); W.append(p["W"]); F.append(p["f"] + n); n += len(p["r"])
        ham.yaz(s.ad, *(np.concatenate(x) for x in (V, N, C, W, F)), klasor=os.environ.get("CIKTI", "cik_t")); return R


def _yz(L): return K.Yuzey(*PR.birlestir(*[(q["r"], q["f"]) for q in L]), np.concatenate([K.normaller(q["r"], q["f"]) * q["yon"] for q in L]))


def _ornek(r, f, px):
    """üçgen başına px aralıklı örnek noktalar: (üçgen no, köşe ağırlığı)"""
    t = r[f]; e = np.linalg.norm(t - np.roll(t, 1, 1), axis=2).max(1); n = np.clip(np.ceil(e / px).astype(int), 1, 10); F, B = [], []
    for k in np.unique(n):
        a, b = np.meshgrid(np.arange(k), np.arange(k), indexing="ij"); m = a + b < k; u = (np.stack([a[m], b[m]], 1) + 1 / 3) / k; w = np.c_[1 - u.sum(1), u]; I = np.flatnonzero(n == k); F.append(np.repeat(I, len(w))); B.append(np.tile(w, (len(I), 1)))
    return np.concatenate(F), np.concatenate(B)


def _dikis(v, f, L, yak=.005):
    """aynı parçanın üst üste / yan yana duran iki açık kenarı: birbirine yak'tan yakın, ama kenar boyunca birbirinden uzak köşeler"""
    b = np.concatenate(L); no = np.concatenate([np.full(len(d_), i) for i, d_ in enumerate(L)]); yr = []
    for d_ in L: u = np.linalg.norm(np.roll(v[d_], -1, 0) - v[d_], axis=1); yr.append(np.r_[0, np.cumsum(u)])
    al = np.concatenate([y[:-1] for y in yr]); top = np.array([y[-1] for y in yr]); P = cKDTree(v[b]).query_pairs(yak, output_type="ndarray")
    if not len(P): return v[:0]
    i, j = P.T; fr = np.abs(al[i] - al[j]); fr = np.minimum(fr, top[no[i]] - fr); m = (no[i] != no[j]) | (fr > .04); k = np.unique(P[m])
    return v[b[k]] if len(k) > 5 else v[:0]


def _or(p, fi): return p["c"][p["f"][fi]].mean(1)[:, :3]


def _al(v, n, f, fi, w): t = f[fi]; return (v[t] * w[..., None]).sum(1), nrm((n[t] * w[..., None]).sum(1))


def nrm1(W): W = np.maximum(W, 0); return W / np.maximum(W.sum(1, keepdims=True), 1e-9)


def _bf(L):
    F, n = [], 0
    for p in L: F.append(p["f"] + n); n += len(p["v"])
    return np.concatenate(F)


def _bir(nk, n=200):
    x0 = nk[0][0]; nk = [nk[0]] + [q for q in nk[1:] if q[0] > x0]; x = np.linspace(nk[0][0], nk[-1][0], n); y = np.interp(x, *zip(*nk)); c = np.r_[0, np.cumsum((y[1:] + y[:-1]) / 2 * np.diff(x))]; return lambda q: np.interp(q, x, c)


def _nokta(v, f, px, t=None, sabit=None):
    """üçgenleri px aralığında noktalarla doldurur"""
    t = v[f] if t is None else t; e = np.maximum(np.linalg.norm(t[:, 1] - t[:, 0], axis=1), np.linalg.norm(t[:, 2] - t[:, 0], axis=1)); e = np.maximum(e, np.linalg.norm(t[:, 2] - t[:, 1], axis=1)); n = np.clip(np.ceil(e / (px * .8)).astype(int), 1, 24); O = []
    for k in np.unique(n):
        a, b = np.meshgrid(np.arange(k + 1), np.arange(k + 1), indexing="ij"); m = a + b <= k; u = np.stack([a[m], b[m]], 1) / k; w = np.c_[1 - u.sum(1), u]; O.append(np.einsum("qk,nkj->nqj", w, t[n == k]).reshape(-1, 3) if sabit is None else np.repeat(sabit[n == k], len(w), 0))
    return np.concatenate(O)


REN = float(os.environ.get("REN", ".09"))          # koyu gri üstünde koyu kahverengi leke de sayılır (.25 kaçırıyordu: tüccar yeleği)
BORDUR = os.environ.get("BORDUR", "1") == "1"
DIKIS = os.environ.get("DIKIS", "1") == "1"
GY = .9          # bir süsün başka renk kumaş altında kalabileceği en çok alan (cm2), ya da görünen yüzeyinin %1.5'i (temizlerde 0-.8; kol çizgisi parçalanınca 1.2, etek şeridi 4.7)


def _ham(p):
    """boyama öncesi renk: kıvrım gölgesi iki kumaşı ayrı renk saydırıp yanlış alarm veriyordu"""
    c = p.get("c_ham"); return c if c is not None and len(c) == len(p["v"]) else p["c"]


def _ayri(a, b):
    """iki kumaş gözle ayrı renkte mi: aynı tonda (koyu gri üstünde kıvrım gölgeli koyu gri) fark ancak .16 üstünde sayılır, ton ayrıysa REN yeter"""
    f = np.abs(a - b).max(1); t = np.abs(a / (a.max(1, keepdims=True) + .02) - b / (b.max(1, keepdims=True) + .02)).max(1); return (f > REN) & ((t > .10) | (f > .16))
DENE = {"tam": (), "çözümsüz": ("coz",), "tüpsüz çözümlü": ("tupler", "tasin", "kapak"), "sırtsız çözümlü": ("sirt_", "tupler", "tasin", "kapak"), "tüpsüz": ("tupler", "tasin", "kapak", "coz"), "yalnız sırt": ("tupler", "tasin", "kapak", "kenarlar", "bagla", "coz"), "sırtsız": ("sirt_", "tupler", "tasin", "kapak", "coz")}


def kopya(s):
    n = copy.copy(s); n.h = [{k: (v.copy() if isinstance(v, np.ndarray) else v) for k, v in p.items()} for p in s.h]; n.simg, n.not_ = {}, []; [p.pop("_p", None) for p in n.h]; return n


def isle(ad):
    """tam hat denetimden geçmezse suçlu parçaya göre bir adım kapatılıp yeniden denenir; geçen ilk biçim yazılır"""
    t = time.time(); iz = []; ilk = Set(ad); L = ["tam"]; en = None
    while L:
        nm = L.pop(0); s = kopya(once) if nm == "çözümsüz" else kopya(ilk)              # çözümsüz: tam hattın coz öncesindeki hâlinden sürer
        for f in ("yapistir", "boyat") if nm == "çözümsüz" else ("kenarlar", "serit", "sirt_", "bagla_sus", "tupler", "tasin", "kapak", "dinlen", "bagla", "coz", "yapistir", "boyat"):
            if nm == "tam" and f == "coz": once = kopya(s); once.not_ = list(s.not_)
            if f not in DENE[nm] and f not in os.environ.get("ATLA", "").split(","): getattr(s, f)()
            if f == "yapistir": s.havada(True); s.cikar()
        R = s.bitir(nm != "sırtsız"); R["bicim"] = nm; iz.append("%s: %s" % (nm, R["sonuc"][:90])); R["denenen"] = iz; R["sure"] = round(time.time() - t, 1)
        if R["sonuc"] == "GECTI" or os.environ.get("TEK"): return R
        if nm == "tam":
            L = ([] if "deliyor" in R["sonuc"] else ["çözümsüz"]) + ["tüpsüz çözümlü", "tüpsüz", "yalnız sırt", "sırtsız çözümlü", "sırtsız"]
    return R


if __name__ == "__main__":
    a = sys.argv[1]; L = [x.strip() for x in open(a, encoding="utf8")] if a.endswith(".txt") else a.split(","); L = [x for x in L if x]; taze = "taze" in sys.argv
    if len(sys.argv) > 2 and "/" in sys.argv[2]: i, n = map(int, sys.argv[2].split("/")); L = L[i::n]
    for ad in L:
        e = os.path.join(TMP, "elle.txt"); elle = [x.strip() for x in open(e, encoding="utf8")] if os.path.exists(e) else []; y = os.path.join(RAP, ad + ".json")
        if (ad[:-2] in elle and "zorla" not in sys.argv) or (os.path.exists(y) and not taze): continue
        b = io.StringIO()
        try:
            with contextlib.redirect_stdout(b): R = isle(ad)
        except (Exception, SystemExit) as h: R = dict(ad=ad, sonuc="KALDI hata " + repr(h)[:150], iz=traceback.format_exc()[-900:])
        json.dump(R, open(y, "w", encoding="utf8"), ensure_ascii=False); print(ad, R["sonuc"], {k: R[k] for k in ("ucgen", "sirt0", "sirt1", "yanlis", "leke", "yer", "kayma_cm", "sure", "bicim", "denenen", "tup", "notlar") if k in R}, R.get("iz", ""), flush=True)
