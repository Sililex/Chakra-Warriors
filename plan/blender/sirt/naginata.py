"""Naginata (tür: naginata). ÖZGÜN: sırtta eğik uzun sap (oyuncu rengi, deri ve pirinç bilezikli), yukarıda geniş kavisli namlu; sırtında kanca, dibinde yaprak siper ve kırmızı at kılı püskül; altta sivri demir taban."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sirt_kit import *

E = Esya("naginata"); E.yerlestir()
g = E.o
h = V(-0.27, 1.0, 0).normalized(); M = cerceve(V(-0.060, 0.0, -0.040), h); kM = lambda t: M @ Matrix.Translation(V(0, t, 0)); w = M.to_3x3() @ V(1, 0, 0)
A0, A1 = -0.700, 0.420
boru(g, [kM(A0 + (A1 - A0) * i / 7).translation for i in range(8)], 0.0142, "cila", 9, uc0=False, uc1=False, boy=0.40)
for t, b, m in ((-0.560, 0.012, "pirinc"), (-0.532, 0.007, "pirinc"), (-0.030, 0.007, "pirinc"), (0.200, 0.007, "pirinc"), (0.352, 0.010, "pirinc"), (0.376, 0.006, "pirinc")):
    donel(g, [(0.0140, -b - 0.0015), (0.0172, -b), (0.0172, b), (0.0140, b + 0.0015)], 9, m, kM(t), keskin=(1, 2))
boru(g, [kM(t).translation for t in (-0.020, 0.085, 0.190)], 0.0162, "ito", 9, uc0=False, uc1=False, t0=0.25, t1=1.25, boy=0.21)          # tutma yeri örgüsü
# taban demiri
donel(g, [(0.0140, -0.690), (0.0185, -0.696), (0.0185, -0.722), (0.0130, -0.730), (0.0150, -0.745), (0.0, -0.812)], 8, "demir", M, keskin=(1, 2, 3))
# namlu: sırtı kancalı, karnı geniş
def ny(u):
    return kM(0.425).translation + (M.to_3x3() @ V(0, 1, 0)) * (0.440 * u) + w * (0.030 * u - 0.105 * u * u)
dn = [(-0.0150, 0.0), (-0.0165, 0.060), (-0.0150, 0.135), (-0.0060, 0.200), (0.0060, 0.262), (0.0290, 0.330), (0.0620, 0.392), (0.0980, 0.440), (0.0620, 0.425), (0.0340, 0.390), (0.0160, 0.345), (0.0040, 0.300), (0.030, 0.0)]
ag = [(0.016, 0.0), (0.021, 0.050), (0.0275, 0.110), (0.0310, 0.170), (0.0290, 0.232), (0.0190, 0.300), (-0.0020, 0.368), (-0.0360, 0.432), (-0.0700, 0.470)]
sr = [(-0.0530, 0.418), (-0.0350, 0.350), (-0.0250, 0.285), (-0.0190, 0.225), (-0.0370, 0.205), (-0.0420, 0.180), (-0.0215, 0.172), (-0.0150, 0.120), (-0.0145, 0.060), (-0.0160, 0.0)]
o = ag + sr
slab(g, o, [], 0.0110, lambda u, v, q: M @ V(u, 0.432 + v, q), "kilic_yuz", "celik", "celik", bevel=0.0016, edge_w=[0] + [1] * 8 + [0.3] + [0] * 9, grind=0.0095,
     flat_uv=lambda u, v: (min(1, max(0, v / 0.47)), min(0.84, max(0.02, 0.36 + (u + 0.30 * max(0, v - 0.20) ** 1.5) / 0.062))))
# kan oluğu yerine kakma şerit
boru(g, [M @ V(0.002, 0.462, -0.0056), M @ V(0.004, 0.560, -0.0058), M @ V(0.000, 0.630, -0.0057), M @ V(-0.012, 0.695, -0.0055)], [0.0022, 0.0026, 0.0022, 0.0010], "pirinc", 4)
# namlu dibi: yaprak siper + yaka
donel(g, [(0.0150, 0.398), (0.0215, 0.404), (0.0200, 0.428), (0.0225, 0.436), (0.0100, 0.446), (0.0, 0.447)], 9, "demir", M, keskin=(1, 3))
yap = [(0.0, 0.012), (0.018, 0.016), (0.040, 0.006), (0.056, -0.014), (0.034, -0.012), (0.018, -0.006), (0.0, -0.012)]
slab(g, yap + [(-x, y) for x, y in yap[-2:0:-1]], [], 0.0200, lambda u, v, q: M @ V(u, 0.420 + v, q), "pirinc", "pirinc", bevel=0.0024)
# at kılı püskül: yaka altında halka halka, sallanan üç tutam
donel(g, [(0.0150, 0.396), (0.0240, 0.390), (0.0260, 0.376), (0.0155, 0.366)], 10, "kordon", M)
for c in "mf":
    ol = E.gv[c].olc
    for q, (dx, b) in enumerate(((-0.017, 0.150), (0.017, 0.170), (0.0, 0.190))):
        s = Ag("k"); s.cy, s.cg = SIRT, 1.0; p = E.yer[c] @ (M @ V(dx, 0.386, -0.012 - 0.008 * (q == 2)))
        puskul(s, p, V(0, -1, 0), b * ol, 0.0135 * ol, "puskul", "kordon", 7); E.sarkan(s, [p + V(0, 0.002, 0)] + [p + V(0, -b * ol * j / 3, 0) for j in (1, 2, 3)], c)
# sırt yuvaları: deri köprü + iki ilmek
kutu(g, Matrix.Translation(V(-0.035, -0.018, -0.012)) @ Matrix.Rotation(0.262, 4, 'Z'), 0.086, 0.300, 0.0160, "deri", 0.005)
for t in (-0.125, 0.045):
    kusat(g, kM(t), dortgen(0.0195, 0.0190, 0.009), 0.034, 0.0045, "deri_kayis", boy=None)
    for sx in (-1, 1):
        q = kM(t) @ V(sx * 0.021, 0, 0.006); r = q + V(sx * 0.018, 0, 0.0125)
        serit(g, [q, q.lerp(r, 0.6) + V(0, 0, -0.003), r], h, 0.034, 0.0042, "deri_kayis", dis=V(0, 0, -1), s1=0.10)
        donel(g, [(0.0058, 0.0), (0.0048, 0.0030), (0.0, 0.0038)], 7, "pirinc", eksen(r + V(-sx * 0.004, 0, -0.0035), V(0, 0, -1)))
# iki kayış: çapraz + ters çapraz ince
for c in "mf":
    ol = E.gv[c].olc; k = E.kay[c]
    capraz(E, c, 0.040, "deri_kayis", 1, 0.0052, 0.0008, 3, 0.55, "pirinc", oy=-0.030)
    capraz(E, c, 0.026, "deri", -1, 0.0100, 0.0006, 2, 0.30, tokali=False, oy=-0.040, egim=(0.105, 0.175))
E.cikar()
