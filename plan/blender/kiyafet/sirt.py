"""sirt.py <set> [m|f|mf] : sırt boşluğu (kumaşın en dış yüzü - gövde) yükseklik boyunca, duruş pozunda; OYUN ağı ve BLENDER çıktısı yan yana.
3 cm'de 1 cm'den fazla değişen yer '!' ile işaretlenir."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, kit as K, osahne as OS


def arka(v, f, x0, Y):
    """x = x0 düzlem kesitinde her yükseklikte en arkadaki z (yoksa nan)"""
    t = v[f].astype(float); t = t[(t[:, :, 0].min(1) <= x0) & (t[:, :, 0].max(1) >= x0)]; A = []
    for a, b in ((0, 1), (1, 2), (2, 0)):
        d = t[:, b, 0] - t[:, a, 0]; s = (x0 - t[:, a, 0]) / np.where(np.abs(d) < 1e-9, np.nan, d); p = t[:, a] + (t[:, b] - t[:, a]) * s[:, None]; p[~((s >= 0) & (s <= 1))] = np.nan; A.append(p[:, 1:])
    A = np.stack(A, 1); lo, hi = np.nanmin(A[:, :, 0], 1), np.nanmax(A[:, :, 0], 1); R = np.full(len(Y), np.nan)
    for i, y in enumerate(Y):
        m = (lo <= y) & (hi >= y)
        if not m.any(): continue
        B = A[m]; k0, k1 = np.nanargmin(B[:, :, 0], 1), np.nanargmax(B[:, :, 0], 1); r = np.arange(len(B)); a, b = B[r, k0], B[r, k1]; R[i] = (a[:, 1] + (b[:, 1] - a[:, 1]) * (y - a[:, 0]) / np.maximum(b[:, 0] - a[:, 0], 1e-9)).min()
    return R


def olc_din(sid, g):
    """dinlenme duruşunda orta çizgi"""
    from duzen import arka as ar2
    P = OS.Kisi(sid, g); b = P.bod; yb = P.bas[P.i("Neck")][1]; Y = np.arange(P.bas[P.i("Hips")][1] - .01, yb + .03, .0101); B = ar2(b["vd"].astype(float), b["f"], 0.0, Y); e = P.ana; L = {"OYUN": (e["vd"].astype(float), e["f"])}; yol = os.path.join(K.TMP, "o_%s_%s_son.npz" % (sid, g))
    if os.path.exists(yol): T = np.load(yol); L["BLENDER"] = (T["v"], T["f"])
    for ad, (v, f) in L.items(): G = (B - ar2(v, f, 0.0, Y)) * 100; print("DİNLENME", sid, g, "%-7s" % ad, "kürek %.1f cm |" % np.interp(yb - .12, Y, G), " ".join("%.2f:%.1f" % (y, q) for y, q in list(zip(Y, G))[::2]))


def olc(sid, g):
    P = OS.Kisi(sid, g); M = P.M("durus"); nb = len(P.ad); b = P.bod; bv = K.lbs(b["vd"].astype(float), b["W"], M[:nb]); e = P.ana; L = {"OYUN": (K.lbs(e["vd"].astype(float), e["W"], M[:nb]), e["f"])}; yol = os.path.join(K.TMP, "o_%s_%s_son.npz" % (sid, g))
    if os.path.exists(yol): T = np.load(yol); Mt = np.concatenate([M, np.repeat(M[:1], T["W"].shape[1] - nb, 0)]) if T["W"].shape[1] > nb else M; L["BLENDER"] = (K.lbs(T["v"], T["W"], Mt), T["f"])
    bas = np.einsum("bij,bj->bi", M, np.c_[P.bas, np.ones(nb)])[:, :3]; y0, y1 = bas[P.i("Hips")][1] - .01, bas[P.i("Neck")][1] + .03; Y = np.arange(y0, y1, .01)
    for ad, (v, f) in L.items():
        for x0 in (0.0, .06, -.06):
            G = arka(bv, b["f"], x0, Y) - arka(v, f, x0, Y); s = []
            for i, y in enumerate(Y):
                if i % 2 and not (i >= 3 and abs(G[i] - G[i - 3]) > .01): continue
                s.append("%.2f:%.1f%s" % (y, G[i] * 100, "!" if i >= 3 and np.isfinite(G[i] - G[i - 3]) and abs(G[i] - G[i - 3]) > .01 else ""))
            k = np.abs(G[3:] - G[:-3]); print("%s %s %-7s x%+.2f  en çok 3cm sıçrama %.1f cm (y %.2f)  en açık %.1f cm | %s" % (sid, g, ad, x0, np.nanmax(k) * 100, Y[3 + int(np.nanargmax(k))], np.nanmax(G) * 100, " ".join(s) if x0 == 0 else ""))


if __name__ == "__main__":
    for g in (sys.argv[2] if len(sys.argv) > 2 else "mf"): olc_din(sys.argv[1], g); olc(sys.argv[1], g)
