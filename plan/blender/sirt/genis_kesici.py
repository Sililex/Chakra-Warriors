"""Geniş kesici kılıç (tür: genis_kesici). ÖZGÜN: satır siluetli yassı dev kılıç; sırtında üç basamak diş, gövdesinde boyu azalan üç yarık, verev kesik uç; bez sarılı kabza (oyuncu rengi)."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sirt_kit import *

E = Esya("genis_kesici"); E.yerlestir()
g = E.o
h = V(-0.50, 1.0, 0).normalized(); M = cerceve(V(-0.085, 0.215, -0.034), h)        # y: kabza +, uç -;  x: + ağız yanı
K = 0.0105
dis = [(-0.052, 0.0), (-0.088, -0.030), (-0.088, -0.110), (-0.072, -0.122), (-0.090, -0.190), (-0.074, -0.202), (-0.092, -0.270), (-0.078, -0.282), (-0.096, -0.400), (-0.098, -0.560), (-0.092, -0.690),
       (-0.060, -0.742), (0.020, -0.800), (0.086, -0.822), (0.104, -0.790), (0.112, -0.640), (0.108, -0.440), (0.098, -0.240), (0.082, -0.090), (0.056, -0.030), (0.040, 0.0)]
kes = [0] * 11 + [0.6, 1, 1, 1, 1, 1, 1, 1, 0.4, 0]
def yarik(x, y, w, b, eg=0.10):
    o = []
    for q in range(10):
        a = 2 * math.pi * q / 10; u, v = math.sin(a) * w, math.cos(a) * b
        o.append((x + u + v * eg, y + v))
    return o
slab(g, dis, [yarik(-0.030, -0.452, 0.0175, 0.062), yarik(-0.022, -0.585, 0.0150, 0.048), yarik(-0.014, -0.690, 0.0125, 0.034)], K * 2, lambda u, v, q: M @ V(u, v, q), "kilic_yuz", "celik", "celik", bevel=0.0022, edge_w=kes, grind=0.030,
     flat_uv=lambda u, v: (min(1, -v / 0.83), min(0.86, (u + 0.10) / 0.235)))
# siper bloğu ve perçinli bilezik
kutu(g, M @ Matrix.Translation(V(-0.006, 0.010, 0)), 0.128, 0.026, 0.040, "demir", 0.006)
for sx in (-1, 1):
    donel(g, [(0.013, -0.006), (0.0165, 0.0), (0.013, 0.010), (0.0, 0.013)], 8, "demir", M @ Matrix.Translation(V(-0.006 + sx * 0.064, 0.010, 0)) @ Matrix.Rotation(-sx * math.pi / 2, 4, 'Z'))
kM = lambda t: M @ Matrix.Translation(V(-0.006, t, 0))
donel(g, [(1.0, 0.018), (1.16, 0.022), (1.12, 0.050), (0.98, 0.053)], 10, "pirinc", kM(0), sx=0.0225, sy=0.0185, keskin=(1, 2))
kabza(g, kM, 0.048, 0.285, "sargi", (0.0180, 0.0218), 6, 0.95)
donel(g, [(1.0, 0.280), (1.20, 0.284), (1.18, 0.306), (0.80, 0.316), (0.0, 0.318)], 10, "demir", kM(0), sx=0.0215, sy=0.0182, keskin=(1, 2))
halka(g, kM(0.345).translation, V(0, 0, 1), 0.0270, 0.0056, "demir", 14, 6)
for c in "mf":                                                       # halkadan sarkan iki bez uç
    ol = E.gv[c].olc; p = E.yer[c] @ (kM(0.345) @ V(0.008, 0.024, 0))
    serit_as(E, c, p + V(0, 0, -0.004), 0.190 * ol, 0.034 * ol, "cadir", (1, 0, 0.2), (0.10, -1, -0.10), s1=0.5, tohum=1)
    serit_as(E, c, p + V(0.004, 0, 0.006), 0.140 * ol, 0.030 * ol, "cadir", (1, 0, -0.3), (-0.12, -1, -0.05), s0=0.3, s1=0.7, tohum=3)
# namluyu taşıyan iki kalın deri kuşak + toka
for y, x0, x1 in ((-0.165, -0.094, 0.094), (-0.345, -0.099, 0.108)):
    Mk = M @ Matrix.Translation(V((x0 + x1) / 2, y, 0)); wq = (x1 - x0) / 2
    kusat(g, Mk, dortgen(wq + 0.002, K + 0.0022, 0.006), 0.046, 0.0048, "deri_kayis", boy=0.55)
    toka(g, Mk @ Matrix.Translation(V(0.026, 0, -K - 0.0085)) @ Matrix((( 0, -1, 0, 0), (-1, 0, 0, 0), (0, 0, -1, 0), (0, 0, 0, 1))), 0.054, 0.040, "demir")
    serit(g, [Mk @ V(-0.040, 0.0, K + 0.004), Mk @ V(0, 0.0, K + 0.006), Mk @ V(0.040, 0.0, K + 0.004)], M.to_3x3() @ V(0, 1, 0), 0.058, 0.012, "deri", dis=V(0, 0, 1))
for c in "mf":
    P, N, Mt, i = capraz(E, c, 0.056, "deri_kayis", 1, 0.0055, 0.0008, 3, 0.55, "demir")
    k = E.kay[c]; ol = E.gv[c].olc                                   # tokanın altında ikinci sabit kayış köprüsü
    k.tut(i); kutu(k, Mt @ Matrix.Translation(V(0, -0.040 * ol, 0)), 0.062 * ol, 0.012 * ol, 0.006, "deri", 0.002); k.tut()
E.cikar()
