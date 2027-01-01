"""ucus parabolunden yercekimi: dogru fps mi? python grav.py dosya t0 t1 (yalniz ucus araligi)"""
import sys, numpy as np, bvhfk
J, D, ft = bvhfk.load(sys.argv[1]); t0, t1 = float(sys.argv[2]), float(sys.argv[3])
P = bvhfk.fk(J, D[int(t0 / ft):int(t1 / ft)]); h = bvhfk.idx(J, 'Hips'); lu, lf = bvhfk.idx(J, 'LeftUpLeg'), bvhfk.idx(J, 'LeftFoot')
P *= 0.845 / np.linalg.norm(P[0, lu] - P[0, lf])
# kutle merkezi ~ tum eklemlerin ortalamasi
c = P[:, :, 1].mean(1); t = np.arange(len(c)) * ft
a = np.polyfit(t, c, 2)[0] * 2
print("g = %.1f m/s2 (dogru: -9.8; -2.45 ise kayit 2 kat yavas)" % a)
