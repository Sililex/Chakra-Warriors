"""Dev parşömen (tür: parsomen). ÖZGÜN: yaprak brokarı örtü (oyuncu rengi), ortada bu oyunun damla halkası mührü, yontma ahşap topuzlar, çift halat bağ, püskül."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sirt_kit import *

E = Esya("parsomen"); E.yerlestir()
g = E.o
R = 0.080
O = V(0, -0.030, -(R + 0.014)); AX = V(-1.0, 0.13, 0).normalized()
M = eksen(O, AX)
SEG = 24
kat = lambda i, a, r, y: (r + (0.0045 if a > math.pi * 1.17 else 0.0) + 0.0010 * math.sin(a * 3 + y * 30), y)     # açıkta kalan kâğıt kenarı
donel(g, [(R, -0.085), (R, 0.0), (R, 0.085)], SEG, "parsomen_orta", M, rf=kat, tt=3)
for sx in (-1, 1):
    pr = [(R - 0.004, 0.080), (R + 0.0085, 0.082), (R + 0.0095, 0.148), (R + 0.0085, 0.216), (R + 0.0045, 0.222), (R - 0.006, 0.220), (R - 0.009, 0.206)]
    donel(g, [(r, y * sx) for r, y in pr], SEG, lambda i: "parsomen_ortu", M, tt=3, keskin=(1, 3, 4))
    donel(g, [(R - 0.004, 0.195 * sx), (R - 0.004, 0.2125 * sx)], SEG, "kagit", M, uc0=sx < 0 and False, uc1=True, ucb="rulo_kagit")
    # ahşap mil ve topuz
    donel(g, [(r, y * sx) for r, y in ((0.026, 0.212), (0.028, 0.224), (0.037, 0.229), (0.038, 0.237), (0.027, 0.242), (0.023, 0.250), (0.032, 0.259), (0.035, 0.270), (0.028, 0.281), (0.0, 0.285))],
          12, "ahsap_koyu", M, keskin=(2, 3), tt=2)
    halka(g, M @ V(0, 0.2455 * sx, 0), AX, 0.0245, 0.0035, "pirinc", 12, 4)
    # halat bağ: iki tur + düğüm
    for dy in (-0.0065, 0.0065):
        halka(g, M @ V(0, (0.106 + dy) * sx, 0), AX, R + 0.0125, 0.0066, "halat", 22, 5, boy=0.11)
    a = math.pi * 0.86
    d = M @ V(math.sin(a) * (R + 0.019), 0.106 * sx, math.cos(a) * (R + 0.019))
    donel(g, [(0.0, 0.014), (0.012, 0.007), (0.0135, -0.002), (0.010, -0.010), (0.0, -0.014)], 8, "halat", eksen(d, AX))
    # taşıyan deri kemer + toka
    kusat(g, M @ Matrix.Translation(V(0, 0.176 * sx, 0)), daire(R + 0.0085, 22), 0.032, 0.0045, "deri_kayis", bom=0.0006)
    a = math.pi * 0.93; nn = (M.to_3x3() @ V(math.sin(a), 0, math.cos(a))).normalized()
    ty = nn.cross(AX).normalized(); Mt = Matrix((AX, ty, nn)).transposed().to_4x4()
    if Mt.determinant() < 0: Mt = Matrix((-AX, ty, nn)).transposed().to_4x4()
    Mt.translation = M @ V(math.sin(a) * (R + 0.0142), 0.176 * sx, math.cos(a) * (R + 0.0142)); toka(g, Mt, 0.040, 0.030)
    # kemeri koşuma bağlayan kısa kol (sırtla parşömen arasında)
    b = M @ V(0, 0.176 * sx, R + 0.006)
    serit(g, [b + V(0, 0.045, 0.004), b + V(0, 0.0, 0.002), b + V(0, -0.050, 0.008)], V(1, 0, 0), 0.030, 0.005, "deri_kayis", boy=0.55, dis=V(0, 0, 1))
a = math.pi * 0.80
sarkan_puskul(E, M @ V(math.sin(a) * (R + 0.020), 0.106, math.cos(a) * (R + 0.020)) + V(0, -0.012, 0), 0.19, 0.013, "kordon", "puskul")
sarkan_puskul(E, M @ V(math.sin(a) * (R + 0.020), -0.106, math.cos(a) * (R + 0.020)) + V(0, -0.012, 0), 0.16, 0.013, "kordon", "puskul")
for c in "mf":
    kosum(E, c)
E.cikar()
