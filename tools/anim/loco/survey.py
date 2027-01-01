"""Kayıt taraması: her 0.25 sn'de kalça yatay hızı (m/sn), kalça yüksekliği, ayak yükseklikleri; temas olayları.
python survey.py dosya.bvh [t0 t1]"""
import sys, numpy as np, bvhfk
J, D, ft = bvhfk.load(sys.argv[1])
t0 = float(sys.argv[2]) if len(sys.argv) > 2 else 0; t1 = float(sys.argv[3]) if len(sys.argv) > 3 else 1e9
step = max(1, int(round((1 / 60) / ft)))   # 60 fps örnekle
D = D[::step]; dt = ft * step
f0 = int(t0 / dt); f1 = min(len(D), int(t1 / dt))
P = bvhfk.fk(J, D[f0:f1])
h, lt, rt, la, ra, hd = (bvhfk.idx(J, n) for n in ('Hips', 'LeftToeBase', 'RightToeBase', 'LeftFoot', 'RightFoot', 'Head'))
# ölçek: bacak (kalça->bilek) 0.86 m kabul
leg = np.linalg.norm(P[0, bvhfk.idx(J, 'LeftUpLeg')] - P[0, la]) + 0
sc = 0.845 / leg
P = P * sc
floor = np.percentile(np.minimum(P[:, lt, 1], P[:, rt, 1]), 2)
P[:, :, 1] -= floor
print("kare", len(P), "dt", round(dt, 4), "olcek", round(sc, 4))
hv = np.linalg.norm(np.diff(P[:, h, [0, 2]], axis=0), axis=1) / dt
n = int(0.25 / dt)
for k in range(0, len(P) - n, n):
    print("%6.2f sn  hiz %4.2f  kalca %4.2f  Lparmak %4.2f Rparmak %4.2f  bas %4.2f" % (
        t0 + k * dt, hv[k:k + n].mean(), P[k, h, 1], P[k, lt, 1], P[k, rt, 1], P[k, hd, 1]))
# temas: parmak yüksekliği < 0.06 ve parmak hızı < 0.6
for nm, j in (('L', lt), ('R', rt)):
    v = np.r_[0, np.linalg.norm(np.diff(P[:, j, [0, 2]], axis=0), axis=1) / dt]
    c = (P[:, j, 1] < 0.07) & (v < 0.8)
    ev = [round(t0 + i * dt, 2) for i in range(1, len(c)) if c[i] and not c[i - 1]]
    print("basis", nm, ev[:40])
