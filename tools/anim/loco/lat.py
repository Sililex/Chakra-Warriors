"""ayak yan konumu: kalça sağ-sol eksenine göre (pozitif = kendi tarafında). python lat.py dosya t0 t1"""
import sys, numpy as np, bvhfk
J, D, ft = bvhfk.load(sys.argv[1]); t0, t1 = float(sys.argv[2]), float(sys.argv[3])
st = max(1, int(round((1 / 60) / ft))); D = D[::st]; dt = ft * st
P = bvhfk.fk(J, D[int(t0 / dt):int(t1 / dt)])
lu, ru, lf, rf = (bvhfk.idx(J, n) for n in ('LeftUpLeg', 'RightUpLeg', 'LeftFoot', 'RightFoot'))
sc = 0.845 / np.linalg.norm(P[0, lu] - P[0, lf]); P *= sc
for k in range(0, len(P), 4):
    c = (P[k, lu] + P[k, ru]) / 2; s = P[k, lu] - P[k, ru]; s[1] = 0; w = np.linalg.norm(s); s /= w
    print("%5.2f  kalca genisligi %.3f  sol ayak %+.3f  sag ayak %+.3f" % (t0 + k * dt, w, (P[k, lf] - c) @ s, -(P[k, rf] - c) @ s))
