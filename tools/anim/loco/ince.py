"""ince tarama: her 2 karede kalca, iki parmak yuksekligi, kalca dikey hizi. python ince.py dosya t0 t1 [real60]"""
import sys, numpy as np, bvhfk
J, D, ft = bvhfk.load(sys.argv[1]); t0, t1 = float(sys.argv[2]), float(sys.argv[3])
if len(sys.argv) > 4: ft *= 2
P = bvhfk.fk(J, D[int(t0 / ft):int(t1 / ft)])
h, lt, rt, lu, lf = (bvhfk.idx(J, n) for n in ('Hips', 'LeftToeBase', 'RightToeBase', 'LeftUpLeg', 'LeftFoot'))
P *= 0.845 / np.linalg.norm(P[0, lu] - P[0, lf]); fl = np.percentile(np.minimum(P[:, lt, 1], P[:, rt, 1]), 2); P[:, :, 1] -= fl
st = max(1, int(round(0.033 / ft)))
for k in range(0, len(P), st):
    print("%.3f kalca %.2f L %.2f R %.2f" % (t0 + k * ft, P[k, h, 1], P[k, lt, 1], P[k, rt, 1]))
