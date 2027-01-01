"""yurume adaylari: ayak en dar yan konum (kendi tarafinda), kalca dikey salinimi, hiz. python walkscan.py dosya..."""
import sys, numpy as np, bvhfk
for f in sys.argv[1:]:
    try:
        J, D, ft = bvhfk.load(f)
    except Exception as e:
        print(f, 'HATA', e); continue
    st = max(1, int(round((1 / 60) / ft))); D = D[::st]; dt = ft * st
    if len(D) < 120: continue
    P = bvhfk.fk(J, D[:min(len(D), 900)])
    lu, ru, lf, rf, h = (bvhfk.idx(J, n) for n in ('LeftUpLeg', 'RightUpLeg', 'LeftFoot', 'RightFoot', 'Hips'))
    P *= 0.845 / np.linalg.norm(P[0, lu] - P[0, lf])
    hv = np.r_[0, np.linalg.norm(np.diff(P[:, h, [0, 2]], axis=0), axis=1) / dt]
    best = None
    for a in range(0, len(P) - 60, 15):   # 1 sn pencere, duz ve sabit hiz
        b = a + 60; v = hv[a + 1:b].mean()
        if not 1.0 < v < 2.2 or hv[a + 1:b].std() > .35: continue
        L = []
        for k in range(a, b, 2):
            c = (P[k, lu] + P[k, ru]) / 2; s = P[k, lu] - P[k, ru]; s[1] = 0; s /= np.linalg.norm(s)
            L.append(min((P[k, lf] - c) @ s, -(P[k, rf] - c) @ s))
        bob = np.ptp(P[a:b, h, 1])
        sc = min(L)
        if best is None or sc > best[1]: best = (a * dt, sc, bob, v)
    if best: print("%-12s t %5.2f  ayak min yan %+.3f  kalca salinim %.3f  hiz %.2f" % (f.split('/')[-1], *best))
