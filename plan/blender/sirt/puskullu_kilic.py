"""Püsküllü kılıç (tür: puskullu_kilic). ÖZGÜN: iki ağızlı doğru kılıç; kırmızı lake kın üç pirinç kuşaklı, kelebek kanadı siper, sarmal bez sap (oyuncu rengi), yassı diskli topuzdan çift katlı uzun püskül; örme hasır askı."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sirt_kit import *

E = Esya("puskullu_kilic"); E.yerlestir()
g = E.o
h = V(-0.52, 1.0, 0).normalized(); M = cerceve(V(-0.098, 0.150, -0.040), h); kM = lambda t: M @ Matrix.Translation(V(0, t, 0))
mercek = lambda i, a, r, y: (r * (1 - 0.10 * abs(math.sin(a * 2))), y)
donel(g, [(1.0, -0.004), (1.0, -0.14), (0.98, -0.28), (0.95, -0.42), (0.90, -0.560), (0.86, -0.640)], 12, "lake", M, sx=0.0265, sy=0.0150, rf=mercek, tt=1)
for y0, y1 in ((-0.002, -0.052), (-0.210, -0.252), (-0.400, -0.434)):            # pirinç kuşaklar: dalgalı alt kenar
    n = 14; A = []
    for y, k in ((y0, 1.02), (y0 - 0.002, 1.15), (y1, 1.13), (y1 - 0.002, 0.98)):
        A.append([g.vert(M @ V(math.sin(q) * 0.0265 * k, y + (0.007 * math.cos(q * 4) if y <= y1 else 0), math.cos(q) * 0.0162 * k)) for q in [2 * math.pi * j / n for j in range(n)]])
    for i in range(3):
        for j in range(n):
            k = (j + 1) % n; g.face([A[i][j], A[i][k], A[i + 1][k], A[i + 1][j]], [(i / 3, j / n), (i / 3, (j + 1) / n), ((i + 1) / 3, (j + 1) / n), ((i + 1) / 3, j / n)], "pirinc")
            if i == 1: g.mark_sharp(A[1][j], A[1][k]); g.mark_sharp(A[2][j], A[2][k])
donel(g, [(0.92, -0.612), (1.06, -0.616), (1.02, -0.655), (0.66, -0.690), (0.0, -0.704)], 12, "pirinc", M, sx=0.0245, sy=0.0155, keskin=(1,))
for y in (-0.120, -0.330):                                           # kına gömülü yeşim taşı: yuvası pirinç
    Mz = eksen(M @ V(0, y, -0.0135), M.to_3x3() @ V(0, 0, -1))
    donel(g, [(0.0135, -0.002), (0.0135, 0.0030), (0.0105, 0.0042)], 10, "pirinc", Mz); donel(g, [(0.0105, 0.0030), (0.0080, 0.0062), (0.0, 0.0078)], 10, "bohca", Mz)
# siper: aşağı dönük kelebek kanadı
kan = [(0.0, 0.020), (0.018, 0.017), (0.034, 0.024), (0.052, 0.022), (0.060, 0.008), (0.053, -0.006), (0.038, -0.004), (0.026, -0.014), (0.0, -0.020)]
o = kan + [(-x, y) for x, y in kan[-2:0:-1]]
goz = lambda sx: [(sx * 0.043 + math.cos(a) * 0.0068, 0.010 + math.sin(a) * 0.0056) for a in [2 * math.pi * q / 7 for q in range(7)]]
slab(g, o, [goz(1), goz(-1)], 0.026, lambda u, v, q: M @ V(u, v + 0.012, q), "pirinc", "pirinc", bevel=0.0018)
kabza(g, kM, 0.028, 0.196, "sargi", (0.0148, 0.0172), 6, 1.10)
for t in (0.036, 0.112, 0.188):
    donel(g, [(0.94, -0.0050), (1.10, -0.0030), (1.10, 0.0030), (0.94, 0.0050)], 10, "pirinc", kM(t), sx=0.0186, sy=0.0162)
# topuz: yassı çark disk
donel(g, [(0.96, 0.189), (1.06, 0.193), (0.90, 0.202), (0.0, 0.206)], 10, "pirinc", M, sx=0.0186, sy=0.0162)
disk = [(math.cos(a) * r, math.sin(a) * r) for a, r in [(2 * math.pi * q / 24, 0.027 if q % 3 else 0.0225) for q in range(24)]]
Md = kM(0.220); slab(g, disk, [[(math.cos(a) * 0.0085, math.sin(a) * 0.0085) for a in [2 * math.pi * q / 8 for q in range(8)]]], 0.0150, lambda u, v, q: Md @ V(u, v, q), "pirinc", "pirinc", bevel=0.0030)
ip(g, [Md @ V(0, 0.0, 0.004), Md @ V(0.002, 0.012, -0.013), Md @ V(0.004, 0.030, 0.0), Md @ V(0.002, 0.014, 0.012)], 0.0032, "kordon", 4, 0.09, kapali=True)
sarkan_puskul(E, Md @ V(0.003, 0.018, -0.0145), 0.30, 0.0145, "kordon", "puskul", "bohca", 0.0040, kat=3)
# askı: hasır örgü bant + kına bağlayan kordon sarımları
for t in (-0.165, -0.355):
    for q in (-1, 0, 1):
        Mq = kM(t + q * 0.0078); boru(g, [Mq @ V(x, 0, z) for x, z in daire(1.0, 12, 0.0285, 0.0180)], 0.0040, "kordon", 4, kapali=True, boy=0.09)
    p = kM(t) @ V(0, 0, 0.018); kutu(g, Matrix.Translation(p + V(0, 0, 0.0085)), 0.046, 0.030, 0.020, "deri", 0.005)
for c in "mf":
    ol = E.gv[c].olc; k = E.kay[c]
    P, N, Mt, i = capraz(E, c, 0.036, "hasir_serit", 1, 0.0050, 0.0010, 3, 0.30, tokali=False, oy=-0.030)
    k.tut(i); T = Mt @ Matrix.Diagonal((ol, ol, ol, 1))              # önde pirinç çift halka
    for sy in (-0.012, 0.012):
        halka(k, T @ V(0, sy, 0.0035), T.to_3x3().normalized() @ V(0, 0.45, 1), 0.0245 * ol, 0.0034 * ol, "pirinc", 14, 5)
    k.tut()
E.cikar()
