"""Sargılı dev kılıç (tür: sargili_kilic). ÖZGÜN: ucu yuvarlak, gövdesi iki kez boğumlanan kalın kılıç, baştan sona bez şeritle sarılı (oyuncu rengi); boğumlarda halat, üstünde mühür etiketi; çözülmüş iki sargı ucu sallanır."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sirt_kit import *

E = Esya("sargili_kilic"); E.yerlestir()
g = E.o
h = V(-0.46, 1.0, 0).normalized(); M = cerceve(V(-0.070, 0.205, -0.062), h)
# gövde kesiti: yassı süper elips; en (x) ve kalınlık (z) boy boyunca değişir, sargı kabarıkları küçük basamak
prof = [(0.002, 0.050, 0.034), (-0.012, 0.062, 0.040), (-0.070, 0.074, 0.043), (-0.140, 0.084, 0.045), (-0.205, 0.076, 0.041), (-0.225, 0.071, 0.039), (-0.250, 0.078, 0.042), (-0.330, 0.095, 0.047),
        (-0.420, 0.101, 0.048), (-0.505, 0.094, 0.045), (-0.528, 0.088, 0.043), (-0.552, 0.096, 0.046), (-0.630, 0.103, 0.047), (-0.700, 0.098, 0.044), (-0.752, 0.078, 0.036), (-0.782, 0.046, 0.024), (-0.792, 0.0, 0.0)]
SEG = 22; H = []
for i, (y, a, b) in enumerate(prof):
    r = []
    for j in range(SEG):
        q = 2 * math.pi * j / SEG; k = se(q, 2.7); dy = 0.010 * math.sin(q + 0.6)     # sargı verevliği
        kb = 1 + 0.030 * (1 if i % 2 else -1) * (0.6 + 0.4 * math.sin(q * 3 + i))
        r.append(g.vert(M @ V(math.sin(q) * a * k * kb, y + (dy if a > 0.05 else 0), math.cos(q) * b * k * kb)))
    H.append(r)
L = [0.0]
for i in range(1, len(prof)): L.append(L[-1] + math.hypot(prof[i][0] - prof[i - 1][0], prof[i][1] - prof[i - 1][1]))
for i in range(len(prof) - 1):
    a, b = L[i] / 0.40, L[i + 1] / 0.40
    for j in range(SEG):
        k = (j + 1) % SEG; ta, tb = j / SEG, (j + 1) / SEG
        for lo, hi in ([(a, b)] if int(a) == int(b - 1e-6) else [(a, b)]):
            f0 = math.floor(a); s0, s1 = a - f0, min(b - f0, 1.0) if b - f0 <= 1.25 else 1.0
            g.face([H[i][j], H[i][k], H[i + 1][k], H[i + 1][j]], [(s0, ta), (s0, tb), (s1, tb), (s1, ta)], "sargi")
W.cap(g, H[0], "sargi", flip=False)
# sargı bantları: verev atılmış, gövdeden kabarık birkaç şerit
def kesit(y, pay=0.0):
    for (y0, a0, b0), (y1, a1, b1) in zip(prof, prof[1:]):
        if y0 >= y >= y1:
            u = (y0 - y) / (y0 - y1); return a0 + (a1 - a0) * u + pay, b0 + (b1 - b0) * u + pay
    return prof[-2][1] + pay, prof[-2][2] + pay
def verev(y, egim, en, faz=0.0, bolge="sargi", kal=0.0036, n=20, s=0.0):
    P = []
    for j in range(n):
        q = 2 * math.pi * j / n; yy = y + egim * math.sin(q + faz); a, b = kesit(yy, 0.0025); k = se(q, 2.7); P.append((V(math.sin(q) * a * k, yy, math.cos(q) * b * k), V(math.sin(q) * k, 0, math.cos(q) * k)))
    A = []
    for p, d in P:
        d = d.normalized(); A.append([g.vert(M @ (p + V(0, en / 2, 0) + d * 0.0005)), g.vert(M @ (p + V(0, en * 0.42, 0) + d * kal)), g.vert(M @ (p - V(0, en * 0.42, 0) + d * kal)), g.vert(M @ (p - V(0, en / 2, 0) + d * 0.0005))])
    for j in range(n):
        k = (j + 1) % n; s0, s1 = s + 0.30 * j / n, s + 0.30 * (j + 1) / n
        for q, (t0, t1) in enumerate(((0.12, 0.16), (0.16, 0.60), (0.60, 0.64))):
            g.face([A[j][q], A[j][q + 1], A[k][q + 1], A[k][q]], [(t0 / 11 * 1.0 + 0.0, s0), (t1 / 11, s0), (t1 / 11, s1), (t0 / 11, s1)], bolge)
for y, eg, en, fz in ((-0.100, 0.030, 0.034, 0.3), (-0.300, -0.036, 0.040, 0.9), (-0.655, -0.032, 0.040, 0.2)):
    verev(y, eg, en, fz)
# boğumlardaki halatlar
for y in (-0.216, -0.520):
    for q in (-1, 0, 1) if y > -0.4 else (-0.5, 0.5):
        a, b = kesit(y + q * 0.0125, 0.0035)
        boru(g, [M @ V(math.sin(t) * a * se(t, 2.7), y + q * 0.0125, math.cos(t) * b * se(t, 2.7)) for t in [2 * math.pi * j / 18 for j in range(18)]], 0.0066, "halat", 5, kapali=True, boy=0.12)
# mühür etiketi (dışa bakan yüz)
def yuz(x, y, pay=0.0):
    a, b = kesit(y); x = max(-a * 0.98, min(a * 0.98, x)); z = b * (1 - (abs(x) / a) ** 2.7) ** (1 / 2.7); return M @ V(x, y, -z - pay)
Y = [-0.340, -0.375, -0.410, -0.445, -0.480]; X = [-0.030, -0.015, 0.0, 0.015, 0.030]
A = [[g.vert(yuz(x + 0.010 + (y + 0.41) * 0.16, y, 0.0062)) for x in X] for y in Y]
for i in range(4):
    for j in range(4):
        g.face([A[i][j], A[i][j + 1], A[i + 1][j + 1], A[i + 1][j]], [(i / 4, j / 4), (i / 4, (j + 1) / 4), ((i + 1) / 4, (j + 1) / 4), ((i + 1) / 4, j / 4)], "etiket")
ken = [A[0][j] for j in range(5)] + [A[i][4] for i in range(1, 5)] + [A[4][j] for j in range(3, -1, -1)] + [A[i][0] for i in range(3, 0, -1)]
yk = [yuz(x + 0.010 + (y + 0.41) * 0.16, y, 0.0005) for x, y in [(x, Y[0]) for x in X] + [(X[4], y) for y in Y[1:]] + [(x, Y[4]) for x in X[3::-1]] + [(X[0], y) for y in Y[3:0:-1]]]
B = [g.vert(p) for p in yk]
for j in range(len(ken)):
    k = (j + 1) % len(ken); g.face([ken[j], B[j], B[k], ken[k]], [(0.02, 0.02)] * 4, "etiket")
# kabza: ağızda deri yaka, uzun halat sarımlı sap, ucunda çatal boynuz topuz
def boyun(i, a, r, y):                                               # yassı gövdeden yuvarlak sapa geçiş
    k = 1 / math.hypot(math.sin(a) / (0.0225 / 0.060), math.cos(a) / (0.0245 / 0.038)); return ((r, r * 0.55 + k * 0.42, k * 1.04, k * 0.97)[max(0, i - 2)] if i >= 2 else r, y)
donel(g, [(1.0, -0.016), (1.10, -0.010), (1.04, 0.018), (0.90, 0.038), (0.5, 0.058), (0.5, 0.070)], 14, "deri", M, sx=0.060, sy=0.038, rf=boyun, keskin=(1, 2, 4))
kM = lambda t: M @ Matrix.Translation(V(0, t, 0))
kabza(g, kM, 0.050, 0.262, "deri_ton", (0.0185, 0.0205), 6, 0.96, boy=0.14)
for q in range(9):                                                   # sap üstünde sarmal kaytan
    t = 0.080 + q * 0.0195; boru(g, [kM(t) @ V(math.sin(a) * 0.0208, 0.010 * a / (2 * math.pi), math.cos(a) * 0.0190) for a in [2 * math.pi * j / 9 for j in range(10)]], 0.0027, "kordon_koyu", 4, boy=0.09)
donel(g, [(1.0, 0.256), (1.24, 0.262), (1.26, 0.286), (1.0, 0.294), (0.0, 0.296)], 10, "demir", kM(0), sx=0.0215, sy=0.0195, keskin=(1, 2))
for sx in (-1, 1):
    boru(g, catmull([kM(0.284) @ V(0, 0, 0), kM(0.300) @ V(sx * 0.018, 0, 0), kM(0.322) @ V(sx * 0.027, 0, 0), kM(0.350) @ V(sx * 0.019, 0, 0)], 3), [0.0105, 0.0105, 0.0102, 0.0098, 0.0092, 0.0084, 0.0072, 0.0058, 0.0040, 0.0022], "kemik", 7)
# çözülmüş sargı uçları (sallanır)
for c in "mf":
    ol = E.gv[c].olc; T = E.yer[c]
    serit_as(E, c, T @ (M @ V(-0.070, -0.212, -0.016)), 0.270 * ol, 0.046 * ol, "kumas", (1, 0, 0.25), (0.05, -1, -0.10), s0=0.05, s1=0.9, tohum=2, n=6, dal=0.007)
    serit_as(E, c, T @ (M @ V(-0.084, -0.520, -0.016)), 0.180 * ol, 0.042 * ol, "kumas", (1, 0, -0.2), (-0.10, -1, -0.06), s0=0.05, s1=0.7, tohum=4, n=5, dal=0.005)
    capraz(E, c, 0.052, "kusak", 1, 0.0050, 0.004, 4, 0.75, tokali=False, kiv=0.0022, tohum=5, oy=-0.020)
E.cikar()
