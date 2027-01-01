"""Dik ninjatō (tür: ninjato). ÖZGÜN: neredeyse dik taşınan düz kılıç; dört yanı çentikli kare siper, burgu kın, kının ucunda sivri demir; iki yatay deri köprüyle sırt plakasına bağlı, oyuncu renginde göğüs kuşağı."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sirt_kit import *

E = Esya("ninjato"); E.yerlestir()
g = E.o
h = V(-0.16, 1.0, 0).normalized(); M = cerceve(V(-0.072, 0.150, -0.042), h)
kM = lambda t: M @ Matrix.Translation(V(0, t, 0))
kare = lambda a, b, r=0.005: [(x, z) for x, z in dortgen(a, b, r)]
# kın: köşeli kesit, dışında üç boyuna oluk, oyuncu renginde cila
KS = [(-0.0185, 0.013), (-0.0130, 0.0165), (0.0130, 0.0165), (0.0185, 0.013), (0.0185, -0.013), (0.0120, -0.0165), (0.0075, -0.0165), (0.0055, -0.0140), (0.0025, -0.0165), (-0.0025, -0.0165), (-0.0055, -0.0140), (-0.0075, -0.0165), (-0.0120, -0.0165), (-0.0185, -0.013)]
kasa(g, M, KS[::-1] if W._area(KS) > 0 else KS, [(y, 1 - 0.10 * i / 5, 1 - 0.08 * i / 5) for i, y in enumerate((-0.004, -0.12, -0.24, -0.36, -0.48, -0.560))], "cila")
dilim = lambda y0, y1, a, b, bolge, s=1.0: bilezik(g, M, a, b, y0, y1, bolge, daral=s)
dilim(-0.030, -0.004, 0.0205, 0.0185, "demir")
dilim(-0.300, -0.290, 0.0190, 0.0175, "pirinc"); dilim(-0.318, -0.308, 0.0188, 0.0173, "pirinc")
# kın ucu: sivri demir çatal
dilim(-0.548, -0.590, 0.0185, 0.0168, "demir", s=0.86)
donel(g, [(0.0135, -0.588), (0.0110, -0.606), (0.0045, -0.640), (0.0, -0.652)], 4, "celik", M, uc0=True, keskin=(0, 1, 2))
# siper: köşeleri çentikli kare + dört kare delik
def cent(a=0.040, c=0.010):
    o = []
    for q in range(4):
        r = math.radians(90 * q); R = lambda x, y: (x * math.cos(r) - y * math.sin(r), x * math.sin(r) + y * math.cos(r))
        o += [R(a, -a + c), R(a, -0.006), R(a - 0.0045, 0.0), R(a, 0.006), R(a, a - c), R(a - c, a - c)]
    return o
dl = [[(x + sx * 0.0255, y + sy * 0.0255) for x, y in ((-0.0042, -0.0042), (0.0042, -0.0042), (0.0042, 0.0042), (-0.0042, 0.0042))] for sx in (-1, 1) for sy in (-1, 1)]
Mt = M @ Matrix.Translation(V(0, 0.004, 0))
slab(g, cent(), dl, 0.0080, lambda u, v, q: Mt @ V(u, q, v), "demir", "demir", bevel=0.0014)
dilim(0.008, 0.026, 0.0188, 0.0165, "pirinc")
# kabza: köşeli, örgü sarım + renkli iki bilezik
kasa(g, M, dortgen(0.0172, 0.0150, 0.006), [(0.027 + 0.195 * i / 5, 1 - 0.07 * math.sin(math.pi * i / 5), 1 - 0.07 * math.sin(math.pi * i / 5)) for i in range(6)], "ito", 0.0, 0.8, t0=0.25)
dilim(0.108, 0.122, 0.0182, 0.0162, "kumas")
dilim(0.220, 0.240, 0.0190, 0.0168, "demir"); donel(g, [(0.0185, 0.241), (0.0120, 0.249), (0.0, 0.251)], 4, "demir", M @ Matrix.Rotation(math.pi / 4, 4, 'Y'), keskin=(0, 1))
# sırt plakası: iki kollu deri + yatay köprüler (kını saran)
Mp = Matrix.Translation(V(-0.018, 0.020, -0.012))
slab(g, [(-0.075, 0.118), (-0.020, 0.105), (0.042, 0.062), (0.074, 0.0), (0.060, -0.070), (0.020, -0.128), (-0.030, -0.150), (-0.066, -0.120), (-0.080, -0.030), (-0.090, 0.050)], [], 0.0120, lambda u, v, q: Mp @ V(u, v, q), "deri", "deri", bevel=0.0030)
for y in (-0.095, -0.215):
    kusat(g, M @ Matrix.Translation(V(0, y, 0)), dortgen(0.0222, 0.0202, 0.007), 0.030, 0.0042, "deri_kayis", boy=None)
    for sx in (-1, 1):
        q = M @ V(sx * 0.024, y, 0.004); r = q + V(sx * 0.026, 0, 0.0135)
        serit(g, [q, q.lerp(r, 0.55) + V(0, 0, -0.004), r], V(0, 1, 0), 0.030, 0.0042, "deri_kayis", dis=V(0, 0, -1), s1=0.12)
        donel(g, [(0.0062, 0.0), (0.0050, 0.0030), (0.0, 0.0040)], 8, "pirinc", eksen(r + V(-sx * 0.006, 0, -0.0035), V(0, 0, -1)))
# göğüste geniş kumaş kuşak (oyuncu rengi), önde düğüm; ucunda iki kısa kuyruk
for c in "mf":
    ol = E.gv[c].olc; k = E.kay[c]
    P, N, Mt, i = capraz(E, c, 0.066, "kumas", 1, 0.0048, 0.0030, 5, 0.50, tokali=False, kiv=0.0035, tohum=3, oy=-0.010, egim=(0.130, 0.160))
    k.tut(i); T = Mt @ Matrix.Diagonal((ol, ol, ol, 1))
    donel(k, [(0.0, -0.022), (0.80, -0.019), (1.0, -0.006), (1.0, 0.006), (0.80, 0.019), (0.0, 0.022)], 12, "kumas", T @ Matrix.Translation(V(0, 0, 0.004)), sx=0.040, sy=0.015); cy, cg = k.cy, k.cg; k.tut()
    for sx, b, eg in ((-1, 0.120, -0.22), (1, 0.090, 0.12)):
        serit_as(E, c, T @ V(sx * 0.010, -0.010, 0.013), b * ol, 0.034 * ol, "kumas", (1, 0, 0), (eg, -1, 0.16), cy, cg, s1=0.5, tohum=sx + 2, n=4)
# sageo: kın halkasından sarkan kordon
halka(g, M @ V(0, -0.052, -0.0215), M.to_3x3() @ V(0, 1, 0), 0.0072, 0.0022, "demir", 10, 4)
sarkan_puskul(E, M @ V(0.0, -0.058, -0.0270), 0.200, 0.0105, "kordon_koyu", "puskul_koyu", "pirinc", 0.0036)
E.cikar()
