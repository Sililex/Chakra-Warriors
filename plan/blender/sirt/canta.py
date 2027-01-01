"""Sırt çantası (tür: canta). ÖZGÜN: kalın bez gövde ve kapak (oyuncu rengi), deri taban, iki tokalı kemer, yan ve ön cepler, üstte çizgili rulo yatak, ahşap uğur levhası."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sirt_kit import *

E = Esya("canta"); E.yerlestir()
g = E.o
D = 0.074; W2_ = 0.140
O = V(0, -0.085, -(D + 0.012))
M = eksen(O, V(0, 1, -0.02))
sis = lambda a, y: 1 + 0.022 * math.sin(a * 2 + y * 22) + 0.014 * math.sin(a * 5 - y * 31)          # dolu bezin yumruları
kes = lambda p: (lambda i, a, r, y: (r * se(a, p) * sis(a, y), y))
donel(g, [(0.90, -0.172), (0.985, -0.140), (1.0, -0.070), (1.015, 0.010), (0.995, 0.085), (0.92, 0.122), (0.70, 0.142), (0.0, 0.146)], 24, "cadir", M, sx=W2_, sy=D, rf=kes(3.6), tt=3)
donel(g, [(0.0, -0.188), (0.86, -0.186), (0.965, -0.176), (1.035, -0.150), (1.045, -0.112), (1.015, -0.108)], 24, "deri", M, sx=W2_, sy=D, rf=kes(3.6), tt=4, keskin=(4,))   # deri taban
# kapak: üstten arkaya iner, ucu kavisli
arka = lambda y: M @ V(0, y, -D * 1.045)
yol = [M @ V(0, 0.112, D * 0.86), M @ V(0, 0.147, D * 0.45), M @ V(0, 0.155, -D * 0.10), M @ V(0, 0.143, -D * 0.70), M @ V(0, 0.105, -D * 1.09), M @ V(0, 0.045, -D * 1.15), M @ V(0, -0.012, -D * 1.13), M @ V(0, -0.038, -D * 1.10)]
KG = (0.190, 0.246, 0.262, 0.268, 0.268, 0.268, 0.262, 0.200)                  # kapağın eni: gövdeden taşmaz, ucu kavisli
serit(g, yol, V(1, 0, 0), lambda t: KG[int(round(t * 7))], 0.0075, "cadir", nw=6, dis=V(0, 0.4, -1), bom=0.004, s0=0.02, s1=0.98)
dy = []                                                                      # kenarı dolanan deri biye
for i in range(1, 8):
    t = (yol[min(i + 1, 7)] - yol[i - 1]).normalized(); m = V(1, 0, 0).cross(t); m = -m if m.dot(V(0, 0.4, -1)) < 0 else m
    dy.append((yol[i] + m * 0.0042, KG[i] / 2))
kn = [p + V(-e, 0, 0) for p, e in dy] + [dy[-1][0] + V(x, -0.007, 0) for x in (-0.070, 0.0, 0.070)] + [p + V(e, 0, 0) for p, e in dy[::-1]]
boru(g, kn, 0.0056, "deri_kayis", 5, boy=0.55, t0=0.30, t1=0.70)
# iki kemer + toka
for sx in (-1, 1):
    x = 0.062 * sx
    P = []
    for i in range(2, len(yol)):                            # kapağın yüzünü 1 mm dışından izler
        t = (yol[min(i + 1, len(yol) - 1)] - yol[i - 1]).normalized(); P.append(yol[i] + V(x, 0, 0) + V(1, 0, 0).cross(t) * -(1 if V(1, 0, 0).cross(t).z > 0 else -1) * 0.0118)
    P += [M @ V(x, -0.060, -D * 1.17), M @ V(x, -0.092, -D * 1.09)]
    serit(g, P, V(1, 0, 0), 0.026, 0.0045, "deri_kayis", dis=V(0, 0, -1), boy=0.55)
    toka(g, eksen(M @ V(x, -0.016, -D * 1.13 - 0.0172), V(0, 1, 0), V(0, 0, -1)), 0.036, 0.030)
    # yan cep: gövde, kapak, düğme
    cM = M @ Matrix.Translation(V(sx * (W2_ + 0.016), -0.066, -0.002))
    donel(g, [(0.0, -0.070), (0.84, -0.066), (1.0, -0.045), (1.04, 0.0), (0.98, 0.050), (0.80, 0.058)], 14, "cadir", cM, sx=0.030, sy=0.052, rf=kes(3.2), tt=1, s1=0.45)
    donel(g, [(1.11, 0.018), (1.13, 0.024), (1.10, 0.054), (0.84, 0.069), (0.0, 0.072)], 14, "deri", cM, sx=0.030, sy=0.052, rf=lambda i, a, r, y: (r * se(a, 3.2), y - (0.012 * max(0, math.sin(a) * sx) if i < 2 else 0)), tt=2, keskin=(1,))
    donel(g, [(0.0075, 0.0), (0.0065, 0.0035), (0.0, 0.0045)], 8, "pirinc", eksen(cM @ V(sx * 0.0345, 0.018, 0), V(sx, 0, 0)))
# ön cep
kM = M @ Matrix.Translation(V(0, -0.115, -D * 1.02))
donel(g, [(0.0, -0.050), (0.88, -0.047), (1.0, -0.030), (1.0, 0.020), (0.90, 0.034), (0.0, 0.036)], 18, "cadir", kM, sx=0.084, sy=0.023, rf=lambda i, a, r, y: (r * se(a, 4.5), y), tt=2, s1=0.4)
serit(g, [kM @ V(0, 0.040, 0.004), kM @ V(0, 0.040, -0.014), kM @ V(0, 0.028, -0.0265), kM @ V(0, 0.004, -0.0275)], V(1, 0, 0), lambda t: 0.170 - 0.030 * max(0, t - 0.7) / 0.3, 0.0045, "deri", nw=2, dis=V(0, 0.3, -1))
donel(g, [(0.0075, 0.0), (0.0065, 0.0035), (0.0, 0.0045)], 8, "pirinc", eksen(kM @ V(0, 0.012, -0.0318), V(0, 0, -1)))
# rulo yatak
RY = M @ V(0, 0.206, -0.004); yM = eksen(RY, V(-1, 0, 0)); R = 0.050
donel(g, [(R * 0.97, -0.190), (R, -0.150), (R * 1.02, -0.02), (R * 0.985, 0.08), (R, 0.150), (R * 0.97, 0.190)], 18, "yatak", yM, rf=lambda i, a, r, y: (r * (1 + 0.02 * math.sin(a * 2 + y * 20)) + (0.004 if a > math.pi * 1.25 else 0), y), uc0=True, uc1=True, ucb="rulo_yatak", tt=2)
for sx in (-1, 1):
    kusat(g, yM @ Matrix.Translation(V(0, 0.062 * sx, 0)), daire(R * 1.05, 18), 0.024, 0.0042, "deri_kayis")
    toka(g, eksen(RY + V(-0.062 * sx, 0.018, -R * 1.02 - 0.0045), V(0, 1, -0.35), V(0, 0.35, -1)), 0.032, 0.024)
    serit(g, [RY + V(0.062 * sx, -R * 0.75, -R * 0.75), M @ V(0.062 * sx, 0.150, -D * 0.62), M @ V(0.062 * sx, 0.140, -D * 0.88)], V(1, 0, 0), 0.024, 0.0042, "deri_kayis", dis=V(0, 0, -1), s1=0.15)
# uğur levhası: sol yan cebin tokasından sarkar
for c in "mf":
    ol = E.gv[c].olc; p = E.yer[c] @ (M @ V(0.118, -0.018, -D * 1.02)); s = Ag("p")
    ip(s, [p + V(0, 0.004, 0), p + V(0, -0.020 * ol, -0.004), p + V(0, -0.040 * ol, -0.004)], 0.0032 * ol, "kordon", 4, 0.09, n_per=2)
    lv = p + V(0, -0.070 * ol, -0.004)
    slab(s, [(-0.015 * ol, -0.032 * ol), (0.015 * ol, -0.032 * ol), (0.015 * ol, 0.022 * ol), (0.008 * ol, 0.030 * ol), (-0.008 * ol, 0.030 * ol), (-0.015 * ol, 0.022 * ol)], [], 0.0065 * ol, lambda u, v, q: lv + V(u, v, q), "ahsap", "ahsap", bevel=0.0014)
    halka(s, lv + V(0, 0, -0.0036 * ol), V(0, 0, 1), 0.0075 * ol, 0.0014 * ol, "kordon", 10, 4)
    puskul(s, lv + V(0, -0.032 * ol, 0), V(0, -1, 0), 0.052 * ol, 0.0095 * ol, "puskul", "kordon", 7)
    E.sarkan(s, [p + V(0, -y * ol, -0.004) for y in (-0.002, 0.038, 0.102, 0.155)], c)
for c in "mf":
    askilar(E, c, (0.074, 0.036, -0.012), (0.108, -0.160, -0.030), en=0.046, bolge="deri_kayis", kal=0.0085)
E.cikar()
