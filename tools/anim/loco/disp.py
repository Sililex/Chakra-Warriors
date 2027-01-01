"""t_a -> t_b arası kalça yer değişimi, gövde yönüne göre (ileri / yan). python disp.py dosya ta tb"""
import sys, numpy as np, bvhfk
J, D, ft = bvhfk.load(sys.argv[1]); ta, tb = float(sys.argv[2]), float(sys.argv[3])
fa, fb = int(ta / ft), int(tb / ft)
P = bvhfk.fk(J, D[[fa, fb]])
leg = np.linalg.norm(P[0, bvhfk.idx(J, 'LeftUpLeg')] - P[0, bvhfk.idx(J, 'LeftFoot')]); P *= 0.845 / leg
h, lu, ru = bvhfk.idx(J, 'Hips'), bvhfk.idx(J, 'LeftUpLeg'), bvhfk.idx(J, 'RightUpLeg')
r = P[0, ru] - P[0, lu]; r[1] = 0; r /= np.linalg.norm(r)
fw = np.cross(r, [0, 1, 0])   # BVH Y yukarı: ileri = sağ x yukarı
d = P[1, h] - P[0, h]
print("ileri %.2f  sag %.2f  (m)" % (d @ fw, d @ r))
