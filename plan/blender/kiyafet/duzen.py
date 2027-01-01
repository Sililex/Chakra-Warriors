"""Parça numarasından bağımsız düzeltmeler (tek tek betikler de toplu hat da bunu kullanır).
Parça: dict(ad, r = dinlenme konumu, f, c, W, k = katman no, sus = süs / toka / şerit mi)"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, kit as K, parca as PR
from kit import nrm, ss
from scipy.ndimage import gaussian_filter as gf
GOVDE = ("Hips", "Spine", "Chest", "UpperChest", "Neck")


def arka(v, f, x0, Y, yon=-1):
    """x = x0 kesitinde her yükseklikte en arkadaki (yon -1) / öndeki (+1) z; yoksa nan"""
    x0 = x0 + 1.7e-4; t = v[f].astype(float) * [1, 1, -yon]; t = t[(t[:, :, 0].min(1) <= x0) & (t[:, :, 0].max(1) >= x0)]; R = np.full(len(Y), np.nan)
    if not len(t): return R
    A = []
    for a, b in ((0, 1), (1, 2), (2, 0)):
        d = t[:, b, 0] - t[:, a, 0]; s = (x0 - t[:, a, 0]) / np.where(np.abs(d) < 1e-9, np.nan, d); p = t[:, a] + (t[:, b] - t[:, a]) * s[:, None]; p[~((s >= 0) & (s <= 1))] = np.nan; A.append(p[:, 1:])
    A = np.stack(A, 1); A = A[np.isfinite(A[:, :, 0]).sum(1) >= 2]
    if not len(A): return R
    lo, hi = np.nanmin(A[:, :, 0], 1), np.nanmax(A[:, :, 0], 1)
    for i, y in enumerate(Y):
        m = (lo <= y) & (hi >= y)
        if m.any(): B = A[m]; k0, k1 = np.nanargmin(B[:, :, 0], 1), np.nanargmax(B[:, :, 0], 1); j = np.arange(len(B)); a, b = B[j, k0], B[j, k1]; R[i] = (a[:, 1] + (b[:, 1] - a[:, 1]) * (y - a[:, 0]) / np.maximum(b[:, 0] - a[:, 0], 1e-9)).min()
    return R * -yon


def doldur(Z):
    Z = Z.copy()
    for A in (Z.T, Z):
        for r in A:
            m = np.isfinite(r)
            if m.any(): r[~m] = np.interp(np.nonzero(~m)[0], np.nonzero(m)[0], r[m])
    return Z


def alan(Z, X, Y, v):
    from scipy.interpolate import RegularGridInterpolator as RG
    return RG((X, Y), Z)(np.c_[np.clip(v[:, 0], X[0], X[-1]), np.clip(v[:, 1], Y[0], Y[-1])])


def izgara(L, X, Y, yon=-1): v, f = PR.birlestir(*[(p["r"], p["f"]) for p in L]); return doldur(np.stack([arka(v, f, x, Y, yon) for x in X]))


def govde_payi(P, p): k = [i for i, a in enumerate(P.ad) if a in GOVDE or "Bust" in a]; return p["W"][:, k].sum() / max(len(p["W"]), 1)


def sirt(P, L, ana, yaka=(), kese=(), kese_ev=(), haric=(), etek=.030, bel=.046, kurek=.0275, yaka_pay=.0085, yaka_egim=.33, uzun=False):
    """dinlenme duruşunda sırt boşluğu etekte 3, bel çukurunda < 5, kürekte 2,75 cm; ölçü bedenin KENDİ gövdesinden. Aynı yükseklikteki bütün katmanlar aynı miktarda kayar, ön yüz değişmez."""
    from scipy.interpolate import PchipInterpolator as PI
    yb = P.bas[P.i("Neck")][1]; om = abs(P.bas[P.i("LeftUpperArm")][0]); b = P.bod; bd = dict(r=b["vd"].astype(float), f=b["f"]); X = np.arange(-om * 1.15, om * 1.15 + .001, .01); va = np.concatenate([L[i]["r"] for i in ana]); Y = np.arange(max(va[:, 1].min(), P.bas[P.i("Hips")][1] - .12) + .0031, min(va[:, 1].max(), yb + .10) - .003, .0101)
    A, F, B = izgara([L[i] for i in ana], X, Y), izgara([L[i] for i in ana], X, Y, 1), izgara([bd], X, Y); G = B - A; o = len(X) // 2; g0 = gf(np.median(G[o - 2:o + 3], 0), 1.0, mode="nearest"); yk = yb - .12 * om / .149; yl = Y[0] + .45 * (yk - Y[0]); al_ = max(float(g0[0]), .03) if uzun else min(etek, .03); H = PI([Y[0], yl, yk, yb + .005], [al_, bel, kurek, max(float(np.interp(yb, Y, g0)), kurek)])(np.clip(Y, Y[0], yb + .005))
    T_ = np.minimum(g0, H); T_[Y > yb - .03] = 9; T_ = np.minimum(H, (T_[None] + .27 * np.abs(Y[None] - Y[:, None])).min(1)); 
    if uzun:                                   # pelerin asılı kumaştır: kürekten kalçaya düz düşer, bele yapışmaz; kalçadan aşağısı (etek açılımı) aynen kalır
        bz, az = (gf(np.median(q[o - 2:o + 3], 0), 1.0, mode="nearest") for q in (B, A)); yh = P.bas[P.i("Hips")][1] - .02; zk = float(np.interp(yk, Y, bz)) - max(kurek, min(float(np.interp(yk, Y, g0)), .03)); T_ = np.where(Y < yk, bz - np.interp(Y, [yh, yk], [float(np.interp(yh, Y, az)), zk]), np.maximum(H, kurek)); T_ = np.where(Y < yh, g0, np.minimum(g0, T_))
    d0 = np.maximum(g0 - T_, 0); d0[Y > yb] = 0; d0 = gf(d0, 1.2, mode="nearest"); D = d0[None] * (1 - ss(.5 * om, 1.1 * om, np.abs(X)))[:, None]; D = gf(np.minimum(D, np.maximum(G - .012, 0)), (1, .8), mode="nearest"); ot = (A + F) / 2; say = []
    for i, p in enumerate(L):
        if i in kese or i in haric or (govde_payi(P, p) < .6 and not (uzun and i in ana)): continue
        v = p["r"]; o_ = alan(ot, X, Y, v); fr = (o_ - v[:, 2]) / np.maximum(o_ - alan(A, X, Y, v), .02); d = alan(D, X, Y, v) * ss(.1, .7, fr) * ss(Y[0] - (.40 if uzun else .07), Y[0] - .005, v[:, 1]); d = np.where(fr > .1, np.minimum(d, np.maximum(alan(B, X, Y, v) - v[:, 2] - .007, 0)), d); p["r"] = v + np.c_[d * 0, d * 0, d]; say.append(i)
    print("sırt: en çok %.1f cm içeri; kayan parça" % (D.max() * 100), say)
    if len(yaka):
        ev = L[ana[0]]; Yk = [L[i] for i in yaka]; vy = np.concatenate([p["r"] for p in Yk]); Yy = np.arange(vy[:, 1].min() + .002, vy[:, 1].max() - .003, .0101); vv, ff = PR.birlestir(*[(p["r"], p["f"]) for p in Yk]); C = np.stack([arka(vv, ff, x, Yy) for x in X]); alt = np.array([Yy[np.nonzero(np.isfinite(r))[0][0]] if np.isfinite(r).any() else np.nan for r in C]); alt = doldur(alt[None])[0]; C = doldur(C); E = izgara([ev], X, Y); E = np.stack([np.interp(Yy, Y, r) for r in E]); d = gf(np.maximum(E - C - (yaka_pay + yaka_egim * np.maximum(Yy[None] - alt[:, None], 0)), 0), (1, 1), mode="nearest")
        for p in Yk: v = p["r"]; o_ = alan(ot, X, Y, v); fr = (o_ - v[:, 2]) / np.maximum(o_ - alan(C, X, Yy, v), .02); q = alan(d, X, Yy, v) * ss(.15, .75, fr); p["r"] = v + np.c_[q * 0, q * 0, q]
        print("yaka alt kenarı en çok %.1f cm içeri" % (d.max() * 100))
    if len(kese):
        v = np.concatenate([L[i]["r"] for i in kese]); X2, Y2 = np.linspace(v[:, 0].min(), v[:, 0].max(), 7), np.linspace(v[:, 1].min(), v[:, 1].max(), 7); e = izgara([L[i] for i in kese_ev], X2, Y2); bos = float(np.nanmin(e) - v[:, 2].max()) if np.isfinite(e).any() else 0.0; print("kese ev sahibinden %.1f cm açıktı, oturdu" % (bos * 100))
        for i in kese: L[i]["r"] = L[i]["r"] + [0, 0, bos + .001]


def oyuk(P, M, p, k, sd, dis=.010, pay=.0035):
    """arkada kol oyuğu: gövde kumaşı omuz başına kadar kolun üstüne oturur, orada tek temiz eğriyle biter (yalnız arka yarı). p, k: duruş pozunda v taşıyan parçalar"""
    y = 1 if sd == "Left" else -1; o = (M[P.i(sd + "UpperArm")] @ np.r_[P.bas[P.i(sd + "UpperArm")], 1])[:3]; Y = K.Yuzey(k["v"], k["f"]); L = K.komsu(p["f"], len(p["v"])); sx = lambda v: v[:, 0] * y - (o[0] * y + dis - .035 * ss(o[1] - .02, o[1] - .11, v[:, 1])); ar = lambda v: ss(o[2] + .015, o[2] - .02, v[:, 2])
    v = p["v"]; X = np.arange(.02, abs(o[0]) + .05, .008); Yg = np.arange(o[1] - .16, o[1] + .09, .008); ks = k["v"] * [y, 1, 1]; Z = np.stack([arka(ks, k["f"], x, Yg) for x in X]); Zs = np.where(np.isfinite(Z), Z, 1.0)
    m = (v[:, 0] * y > .03) & (v[:, 1] > Yg[0]) & (v[:, 1] < Yg[-1]); t = np.zeros(len(v)); t[m] = np.clip(v[m, 2] - (alan(Zs, X, Yg, v[m] * [y, 1, 1]) - pay), 0, .09) * ar(v[m]) * ss(.02, .004, sx(v[m])); t0 = t.copy()
    for _ in range(14): t = np.maximum(t0, .5 * t + .5 * np.asarray(L @ t).ravel())
    v = v - np.c_[t * 0, t * 0, t]; g_ = t > 1e-4; print("oyuk", sd, "en çok %.1f cm dışa" % (t.max() * 100))
    for _ in range(4): v = np.where(g_[:, None], .5 * v + .5 * (L @ v), v)
    p["v"] = v; h = np.full(len(v), .05); I = np.nonzero((np.linalg.norm(v - o, axis=1) < .22) & (v[:, 0] * y > .04))[0]; h[I] = Y.isaretli(v[I])[0]; a, f, c, W = K.kes(v, p["f"], np.maximum(h + .004, -sx(v)), p["c"], p["W"]); p.update(v=a, f=f, c=c, W=W / W.sum(1, keepdims=True)); print("oyuk", sd, len(v), "→", len(a), "kenar", [len(x) for x in K.donguler(f)])


def temizle(P, L, hv, PZ, pay=.0012, bant=.022, tur=3, at=("c", "W", "r"), sil=True, uzak=.02):
    """1) üstteki kumaşın bütün pozlarda örttüğü alt yüzler silinir (kenarda bant kadar kalır) 2) hâlâ giren köşe: alttaki içeri, süs ise dışarı"""
    def cz(p, M): v = K.lbs(p["r"], p["W"], M); return v, K.normaller(v, p["f"])
    kap = lambda p: [q for q in L if q["k"] > p["k"] and not q["sus"] and len(q["r"]) > 60 and not hv(p["ad"], q["ad"])]; sl = 0
    for p in L if sil else ():
        if p["sus"] or not kap(p): continue
        ort = np.ones(len(p["r"]), bool); Lp = K.komsu(p["f"], len(p["r"]))
        for M in PZ.values():
            v, n = cz(p, M); o_ = np.zeros(len(v), bool)
            for _ in range(3): n = nrm(n + Lp @ n)
            for q in kap(p):
                a, b = cz(q, M); lo, hi = a.min(0) - .02, a.max(0) + .02; m = np.nonzero(((v > lo) & (v < hi)).all(1) & ort & ~o_)[0]
                if len(m): Y = K.Yuzey(a, q["f"], b); t, fi, w = Y.isin(v[m] - n[m] * .008, n[m], .008 + p.get("uzak", uzak)); o_[m[np.isfinite(t) & ((Y.al(Y.n, fi, w) * n[m]).sum(1) > .2)]] = True
            ort &= o_
        e = np.linalg.norm(p["r"][p["f"][:, 0]] - p["r"][p["f"][:, 1]], axis=1).mean(); A = (Lp > 0).astype(float)
        for _ in range(int(np.ceil(bant / max(e, .002)))): ort &= ~((A @ (~ort).astype(float)) > 0)
        gz = ort[p["f"]].all(1)
        if gz.any() and (~gz).any(): u = np.unique(p["f"][~gz]); mp = -np.ones(len(ort), int); mp[u] = np.arange(len(u)); sl += int(gz.sum()); p["f"] = mp[p["f"][~gz]]; p.update({k: p[k][u] for k in at if k in p})
    if sil: print("örtülü yüz silindi:", sl)
    for t in range(tur):
        for p in L:
            for q in L:
                if q["k"] <= p["k"] or hv(p["ad"], q["ad"]) or (p["r"].min(0) > q["r"].max(0) + .02).any() or (q["r"].min(0) > p["r"].max(0) + .02).any(): continue
                for M in PZ.values(): it(p, q, cz, M, pay)


def kay(p, m, d, M, tur=7, zar=.88):
    """pozda istenen kaymayı dinlenmeye çevirip yayarak uygular"""
    A = np.einsum("nb,bij->nij", p["W"][m], M[:, :3, :3]); D = np.zeros_like(p["r"]); D[m] = np.linalg.solve(A, d[..., None])[..., 0]; L = K.komsu(p["f"], len(D))
    for _ in range(tur): D2 = zar * (L @ D); D = np.where((np.linalg.norm(D2, axis=1) > np.linalg.norm(D, axis=1))[:, None], D2, D)
    p["r"] = p["r"] + D


def it(p, q, cz, M, pay):
    """p altta, q üstte. Kumaşta alttaki köşe içeri girer; süs / toka / şeritte üstteki köşe dışarı çıkar"""
    X, Z = (q, p) if q["sus"] else (p, q); v, n = cz(X, M); a, b = cz(Z, M); lo, hi = a.min(0) - .015, a.max(0) + .015; m = np.nonzero(((v > lo) & (v < hi)).all(1))[0]
    if not len(m): return
    Y = K.Yuzey(a, Z["f"], b); r, fi, w, _ = Y.yakin(v[m]); nn = nrm(Y.al(Y.n, fi, w)); u = v[m] - r; h = (u * nn).sum(1); y = ((n[m] * nn).sum(1) > .3) & (np.linalg.norm(u - nn * h[:, None], axis=1) < .003)
    if q["sus"]:
        k = y & (h < -.0006) & (h > -.015)
        if k.any(): kay(X, m[k], nn[k] * (-h[k] - .0003)[:, None], M, 8, .92)
    else:
        pp = pay + q.get("kal", 0); k = y & (h > -pp) & (h < .015)
        if k.any(): kay(X, m[k], -nn[k] * (h[k] + pp)[:, None], M)
