"""paca_astar: eski sargıdan paçanın içinde kalan krem parça (yeni sargının üstünde, paça kumaşına yapışık) → koşarken paçayı benek benek deler.
sok(v, f, c, sar) -> kalacak üçgen maskesi, atılan parça sayısı"""
import numpy as np, ayir, kit as K
def ton(c): return c / (np.linalg.norm(c, axis=1)[:, None] + 1e-9)
def sok(v, f, c, sar, diz, alt=.19):
    c = c[:, :3].astype(float); s = np.asarray(sar, float); s = s / np.linalg.norm(s); kal = np.ones(len(f), bool)
    ben = ((ton(c) * s).sum(1) > .995) & (np.linalg.norm(c, axis=1) > .45); y = v[:, 1]; a = ben[f].all(1) & (y[f].min(1) > alt - .02) & (y[f].max(1) < diz)
    if a.sum() < 40: return kal, 0
    _, inv = np.unique(np.round(v / 2e-5).astype(np.int64), axis=0, return_inverse=True); inv = inv.ravel(); fi = np.flatnonzero(a); n, l = ayir.bilesen(np.zeros((inv.max() + 1, 3)), inv[f[fi]]); lf = l[inv[f[fi, 0]]]
    dig = ~(ben[f].any(1)) & (y[f].max(1) > alt) & (y[f].min(1) < diz + .02)
    if dig.sum() < 60: return kal, 0
    say = 0
    for sd in (1, -1):
        g = f[dig & (v[f][:, :, 0].mean(1) * sd > 0)]
        if len(g) < 40: continue
        u, F = np.unique(g, return_inverse=True); Y = K.Yuzey(v[u], F.reshape(-1, 3))
        for k in np.unique(lf[v[f[fi, 0], 0] * sd > 0]):
            t = fi[lf == k]; i = np.unique(f[t]); p = v[i]
            if len(i) < 30 or np.ptp(p[:, 1]) > .075 or np.ptp(p[:, 0]) < .05 or p[:, 1].min() < alt: continue
            if len(i) == 308: continue                       # yeni sargının bir turu (44 x 7 köşe)
            q, yf = Y.yakin(p)[:2]; d = np.linalg.norm(q - p, axis=1)
            if (d < .007).mean() < .7: continue
            # paçayla aynı düzlemden kesilmiş olmalı: iki kumaşın alt kenarı aynı yükseklikte (yeni sargı paçadan aşağı sarkar, süs şeridi daha yukarıda durur)
            m = (np.abs(v[u][:, 0] - (p[:, 0].min() + p[:, 0].max()) / 2) < np.ptp(p[:, 0]) / 2 + .01) & (v[u][:, 1] > p[:, 1].min() - .03)
            if not m.any() or abs(np.percentile(v[u][m][:, 1], .5) - p[:, 1].min()) > .006: continue
            kal[t] = False; say += 1
    return kal, say
if __name__ == "__main__":                       # kuru tarama: hangi kıyafette var
    import sys, glob, os, json, ham, ayak_bak as B
    from collections import Counter
    i, n = int(sys.argv[1]), int(sys.argv[2])
    for p in sorted(glob.glob(ham.R + "ayakli/*.bin"))[i::n]:
        ad = os.path.basename(p)[:-4]; s = ad[:-2]
        if s not in B.SK or s in B.ASIL or os.path.exists(ham.R + "ozson/" + ad + ".bin") or not os.path.exists(ham.R + "yenile2/" + ad + ".bin"): continue
        o = ham.oku(ad, "ayakli"); k, m = sok(o["v"].astype(float), o["f"], o["c"], K.hexc(B.SK[s]["wraps"]), .47)
        if m: print("ASTAR", ad, m, int((~k).sum()), flush=True)
