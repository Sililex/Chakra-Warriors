"""Sırt kunai kılıf seti (tür: kunai_kilif_seti). ÖZGÜN: sırta oturan üç dilli deri levha (oyuncu rengi), iki sıra eğik kılıfta altı kunai; kılıflar dönüşümlü iki boyda, sap sarımları iki renk; levhanın altında tel makarası, dört kollu koşum."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sirt_kit import *

E = Esya("kunai_kilif_seti"); E.yerlestir()
g = E.o
def yuz(u, v, q=0.0):                                                # sırtın yuvarlağına uyan levha (ortası omurga oluğu)
    return V(u, v, -0.012 + 0.018 * (u / 0.12) ** 2 - 0.004 * math.exp(-(u / 0.02) ** 2) + q)
o = [(0.0, 0.100), (0.036, 0.112), (0.074, 0.100), (0.108, 0.062), (0.118, 0.010), (0.102, -0.050), (0.086, -0.090), (0.060, -0.150), (0.030, -0.132), (0.0, -0.172), (-0.030, -0.132), (-0.060, -0.150), (-0.086, -0.090), (-0.102, -0.050), (-0.118, 0.010), (-0.108, 0.062), (-0.074, 0.100), (-0.036, 0.112)]
def levha(o, kal, bolge, dz, nv=5):                                  # eğri yüzeye uyan ince levha: dikey dilimlerle, kenar çizgisini aynen izler
    x1 = max(x for x, _ in o); X = sorted({round(x, 4) for x, _ in o} | {-0.018, 0.018}); X[0] += 0.0012; X[-1] -= 0.0012
    def arasi(x):
        ys = []
        for (xa, ya), (xb, yb) in zip(o, o[1:] + o[:1]):
            if min(xa, xb) - 1e-9 <= x <= max(xa, xb) + 1e-9 and abs(xb - xa) > 1e-9: ys.append(ya + (yb - ya) * (x - xa) / (xb - xa))
        return min(ys), max(ys)
    A = []; B = []
    for x in X:
        a, b = arasi(x); A.append([g.vert(yuz(x, a + (b - a) * j / nv, dz - kal)) for j in range(nv + 1)]); B.append([g.vert(yuz(x, a + (b - a) * j / nv, dz)) for j in range(nv + 1)])
    uv = lambda z: (0.5 + g.v[z][0] / (2.02 * x1), 0.5 + (g.v[z][1] + 0.03) / 0.29)
    def f(q, t, u=None): q = q if t else q[::-1]; g.face(q, u or [uv(z) for z in q], bolge)
    m = len(X)
    for i in range(m - 1):
        for j in range(nv):
            f([A[i][j], A[i][j + 1], A[i + 1][j + 1], A[i + 1][j]], 0); f([B[i][j], B[i][j + 1], B[i + 1][j + 1], B[i + 1][j]], 1)
        for j, t in ((0, 0), (nv, 1)):
            f([A[i][j], A[i + 1][j], B[i + 1][j], B[i][j]], t, [(0.5, 0.04)] * 4); g.mark_sharp(A[i][j], A[i + 1][j]); g.mark_sharp(B[i][j], B[i + 1][j])
    for i, t in ((0, 1), (m - 1, 0)):
        for j in range(nv): f([A[i][j], A[i][j + 1], B[i][j + 1], B[i][j]], t, [(0.5, 0.04)] * 4)
levha(o, 0.0090, "deri_ton", 0.0)
# kenar biyesi
b = [yuz(x * 0.985, y * 0.985, -0.0095) for x, y in o]
boru(g, catmull(b, 2, closed=True), 0.0038, "deri_kayis", 4, kapali=True, boy=0.55, t0=0.1, t1=0.3)
# kılıflar: üst sıra 3 (yelpaze), alt sıra 3 (daha kısa)
def kilif(u, v, eg, w, L, renk, sap, ab):
    p = yuz(u, v, -0.0105); M = cerceve(p, V(math.sin(eg), math.cos(eg), 0.0), (u * 1.6, 0, -1))
    prof = [(-L, 0.30, 0.45), (-L * 0.80, 0.62, 0.75), (-L * 0.40, 0.90, 0.95), (0.0, 1.0, 1.0)]
    kasa(g, M @ Matrix.Translation(V(0, 0, -0.0085)), dortgen(w, 0.0085, 0.0045), prof, renk, 0.05, 0.95, t0=0.0, kapak=(True, True))
    kusat(g, M @ Matrix.Translation(V(0, -0.012, -0.0085)), dortgen(w + 0.0008, 0.0093, 0.0045), 0.013, 0.0024, "deri_kayis", boy=None)
    donel(g, [(0.0052, 0.0), (0.0040, 0.0028), (0.0, 0.0036)], 7, "pirinc", eksen(M @ V(0, -0.012, -0.0205), M.to_3x3() @ V(0, 0, -1)))
    kunai(g, M @ Matrix.Translation(V(0, 0.002, -0.0085)), 0.060, sap, 0.016, (0, 0.25, 1))
for i, (u, eg) in enumerate(((-0.064, -0.34), (0.0, 0.0), (0.064, 0.34))):
    kilif(u, 0.058 if i == 1 else 0.044, eg, 0.0200, 0.092, "deri", "ito", 0)
for i, (u, eg) in enumerate(((-0.048, -0.22), (0.0, 0.0), (0.048, 0.22))):
    kilif(u, -0.068 if i != 1 else -0.078, eg, 0.0165, 0.066, "ahsap_koyu" if i == 1 else "deri", "kordon", 1)
for sx in (-1, 1):                                                   # yan perçin sıraları
    for v in (0.066, 0.030, -0.006): donel(g, [(0.0046, 0.0), (0.0036, 0.0026), (0.0, 0.0034)], 6, "demir", eksen(yuz(sx * 0.099, v, -0.0088), V(sx * 0.35, 0, -1)))
Mr = Matrix.Translation(yuz(0, -0.176, -0.018)) @ Matrix.Rotation(math.pi / 2, 4, 'Z')          # tel makarası
donel(g, [(0.0, -0.026), (0.0135, -0.026), (0.0135, -0.021), (0.0085, -0.019), (0.0095, 0.0), (0.0085, 0.019), (0.0135, 0.021), (0.0135, 0.026), (0.0, 0.026)], 9, "demir", Mr, keskin=(1, 2, 6, 7))
halka(g, yuz(0, -0.166, -0.012), V(1, 0, 0), 0.0100, 0.0024, "pirinc", 9, 4)
for c in "mf":
    kosum(E, c, 0.032, "deri_kayis", plaka=(0.092, -0.010, 0.060))
E.cikar()
