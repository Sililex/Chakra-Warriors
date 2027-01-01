"""Ok sadağı (tür: sadak). ÖZGÜN: yuvarlak deri sadak (oyuncu rengi), ağzı kürklü kapak gibi geriye katlanmış, önünde küçük kese ve yedek kiriş makarası, yanı bağcıklı; dokuz ok. Göğüste tek geniş askı."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sirt_kit import *

E = Esya("sadak"); E.yerlestir()
g = E.o
h = V(-0.40, 1.0, 0).normalized(); M = cerceve(V(-0.050, -0.005, -0.066), h)
oval = lambda i, a, r, y: (r * (1 + 0.012 * math.sin(a * 3 + y * 40)), y)
donel(g, [(1.0, 0.150), (0.99, 0.060), (0.96, -0.040), (0.92, -0.140), (0.86, -0.225), (0.80, -0.262), (0.60, -0.282), (0.0, -0.288)], 16, "deri_ton", M, sx=0.058, sy=0.047, rf=oval, tt=1)
donel(g, [(0.0, 0.080), (0.86, 0.082), (0.93, 0.152), (1.01, 0.152)], 16, "karanlik", M, sx=0.058, sy=0.047)
# geriye katlanmış ağız: dilimli deri yaka
n = 20; A = []
for y, k in ((0.151, 0.93), (0.1585, 1.03), (0.150, 1.13), (0.118, 1.115), (0.104, 1.09), (0.108, 1.03)):
    A.append([g.vert(M @ V(math.sin(q) * 0.058 * k, y + (-0.016 * abs(math.cos(q * 5)) if y < 0.115 else 0), math.cos(q) * 0.047 * k)) for q in [2 * math.pi * j / n for j in range(n)]])
for i in range(5):
    for j in range(n):
        k = (j + 1) % n; g.face([A[i][k], A[i][j], A[i + 1][j], A[i + 1][k]][::-1] if False else [A[i + 1][j], A[i][j], A[i][k], A[i + 1][k]][::-1], [((i + 1) / 5 * 0.9, j / n), (i / 5 * 0.9, j / n), (i / 5 * 0.9, (j + 1) / n), ((i + 1) / 5 * 0.9, (j + 1) / n)][::-1], "deri")
for y, k in ((0.020, 0.985), (-0.180, 0.905)):                       # taşıyıcı kuşaklar
    kusat(g, M @ Matrix.Translation(V(0, y, 0)), [(math.sin(q) * 0.058 * k * 1.01, math.cos(q) * 0.047 * k * 1.01) for q in [2 * math.pi * j / 16 for j in range(16)]], 0.026, 0.0040, "deri_kayis", boy=0.55)
for q in range(5):                                                   # yan bağcık
    y0, y1 = -0.010 - q * 0.030, -0.040 - q * 0.030; f = lambda y, s: M @ V(math.sin(math.pi + 0.95 + s * 0.17) * 0.0575 * (0.985 + (y - 0.02) * 0.36), y, math.cos(math.pi + 0.95 + s * 0.17) * 0.0465 * (0.985 + (y - 0.02) * 0.36))
    for s in (-1, 1): boru(g, [f(y0, s), f(y1, -s)], 0.0021, "kordon", 4, uc0=False, uc1=False, boy=0.09)
# ön kese + kiriş makarası
Mk = M @ Matrix.Translation(V(0.006, -0.024, -0.0435)) @ Matrix.Rotation(-0.03, 4, 'X')
kese(g, Mk, 0.062, 0.088, 0.026, "deri", "deri_ton", 0.55, seg=12, kapan="cubuk", ucgen=0.55)
Mr = M @ Matrix.Translation(V(0.0, -0.205, -0.0560)) @ Matrix.Rotation(math.pi / 2, 4, 'Z')
donel(g, [(0.0, -0.024), (0.0165, -0.024), (0.0165, -0.018), (0.0115, -0.015), (0.0115, 0.015), (0.0165, 0.018), (0.0165, 0.024), (0.0, 0.024)], 9, "ahsap", Mr, keskin=(1, 2, 5, 6))
donel(g, [(0.0140, -0.0150), (0.0152, 0.0), (0.0140, 0.0150)], 9, "ip" if "ip" in AR else "halat", Mr, tt=1)
# oklar
for i in range(9):
    a = i * 2.4; r = 0.034 * math.sqrt((i + 0.5) / 9); x, z = math.sin(a) * r * 1.15, math.cos(a) * r * 0.95
    ok(g, M @ V(x, 0.075, z), h + V(x * 1.5, 0, z * 1.6) + V(0.02 * math.sin(i * 5), 0, 0), 0.215 + 0.018 * ((i * 5) % 4), don=i, sap="ahsap" if i % 3 == 0 else "bambu", tb=0.062 + 0.008 * (i % 3))
kutu(g, Matrix.Translation(V(-0.050, -0.030, -0.012)) @ Matrix.Rotation(0.38, 4, 'Z'), 0.060, 0.170, 0.026, "deri", 0.006)
for c in "mf":
    ol = E.gv[c].olc; k = E.kay[c]
    P, N, Mt, i = capraz(E, c, 0.058, "deri_kayis", 1, 0.0058, 0.0010, 3, 0.55, "pirinc", oy=-0.030)
    m = len(P); T = Mt @ Matrix.Diagonal((ol, ol, ol, 1))            # askının önünde ok ucu cebi: üç yedek temren
    j = (i + 4) % m; k.tut(j); d = (P[(j + 1) % m] - P[j - 1]).normalized(); y = d if d.y > 0 else -d; nn = (N[j] - y * N[j].dot(y)).normalized()
    Mj = Matrix((y.cross(-nn), y, -nn)).transposed().to_4x4() @ Matrix.Diagonal((ol, ol, ol, 1)); Mj.translation = P[j] + nn * 0.0068
    kutu(k, Mj @ Matrix.Translation(V(0, -0.006, -0.006)), 0.050, 0.044, 0.011, "deri_ton", 0.003)
    for sx in (-1, 0, 1):
        donel(k, [(0.0040, 0.010), (0.0072, 0.018), (0.0052, 0.030), (0.0, 0.044)], 4, "celik", Mj @ Matrix.Translation(V(sx * 0.0145, 0, -0.006)), keskin=(0, 1, 2))
    k.tut()
E.cikar()
