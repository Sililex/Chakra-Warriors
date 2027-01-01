"""toplanma olcusu: bas-diz uzakligi ve kalca yuksekligi. python tuck.py dosya t0 t1 [real60]"""
import sys, numpy as np, bvhfk
J, D, ft = bvhfk.load(sys.argv[1]); t0, t1 = float(sys.argv[2]), float(sys.argv[3])
if len(sys.argv) > 4: ft *= 2
P = bvhfk.fk(J, D[int(t0 / ft):int(t1 / ft)])
g = lambda n: bvhfk.idx(J, n)
P *= 0.845 / np.linalg.norm(P[0, g('LeftUpLeg')] - P[0, g('LeftFoot')])
P[:, :, 1] -= np.percentile(np.minimum(P[:, g('LeftToeBase'), 1], P[:, g('RightToeBase'), 1]), 2)
st = max(1, int(round(0.033 / ft)))
for k in range(0, len(P), st):
    hd = P[k, g('Head')]; kn = (P[k, g('LeftLeg')] + P[k, g('RightLeg')]) / 2; up = P[k, g('Head')] - P[k, g('Hips')]
    print("%.3f kalca %.2f bas-diz %.2f govde-dik %.2f el-y %.2f" % (t0 + k * ft, P[k, g('Hips'), 1], np.linalg.norm(hd - kn), up[1] / np.linalg.norm(up), (P[k, g('LeftHand'), 1] + P[k, g('RightHand'), 1]) / 2 - P[k, g('Hips'), 1]))
