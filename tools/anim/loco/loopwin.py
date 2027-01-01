"""Döngü aralığı seçici: t0 çevresinde (±0.15 sn) ve periyot P'nin 0.8-1.25 katında, baş/son pozu en yakın aralığı bulur.
Poz farkı = eklemlerin kalçaya göre konumu (kalça yönüne göre döndürülmüş), metre ortalaması. python loopwin.py dosya t0 P"""
import sys, numpy as np, bvhfk
J, D, ft = bvhfk.load(sys.argv[1]); t0 = float(sys.argv[2]); P = float(sys.argv[3])
step = max(1, int(round((1 / 60) / ft))); D = D[::step]; dt = ft * step
a = max(0, int((t0 - 0.2) / dt)); b = min(len(D), int((t0 + 1.3 * P + 0.25) / dt))
X = bvhfk.fk(J, D[a:b])
leg = np.linalg.norm(X[0, bvhfk.idx(J, 'LeftUpLeg')] - X[0, bvhfk.idx(J, 'LeftFoot')]); X = X * (0.845 / leg)
h = bvhfk.idx(J, 'Hips'); lu = bvhfk.idx(J, 'LeftUpLeg'); ru = bvhfk.idx(J, 'RightUpLeg')
names = ['LeftFoot', 'RightFoot', 'LeftToeBase', 'RightToeBase', 'LeftHand', 'RightHand', 'Head', 'LeftLeg', 'RightLeg', 'LeftForeArm', 'RightForeArm']
ids = [bvhfk.idx(J, n) for n in names]
def feat(f):
    r = X[f, ru] - X[f, lu]; ang = np.arctan2(r[2], r[0])
    c, s = np.cos(-ang), np.sin(-ang)
    Rm = np.array([[c, 0, -s], [0, 1, 0], [s, 0, c]])
    v = (X[f, ids] - X[f, h]) @ Rm.T
    return np.r_[v.ravel(), X[f, h, 1]]
best = None
for i in range(max(0, int((t0 - 0.15) / dt) - a), int((t0 + 0.15) / dt) - a):
    fi = feat(i)
    for j in range(i + int(0.8 * P / dt), min(len(X), i + int(1.25 * P / dt))):
        d = np.abs(feat(j) - fi).mean()
        if best is None or d < best[0]:
            best = (d, i, j)
d, i, j = best
print("ARALIK %.4f %.4f  sure %.3f  fark %.3f m" % ((a + i) * dt, (a + j) * dt, (j - i) * dt, d))
