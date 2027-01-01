"""Üçlü parşömen rafı (tür: uc_parsomen). ÖZGÜN: iki oymalı yan tahta ve sırt çıtalarından raf; üstte dalga desenli, ortada baklava desenli (ikisi oyuncu rengi), altta kalın bohça sarılı üç ayrı parşömen; urganla bağlı, yanında mühür etiketi sallanır."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sirt_kit import *

E = Esya("uc_parsomen"); E.yerlestir()
g = E.o
X90 = Matrix.Rotation(math.pi / 2, 4, 'Z')
YY = ((0.080, 0.0365, 0.330, -0.056), (-0.022, 0.0430, 0.370, -0.062), (-0.142, 0.0520, 0.350, -0.070))     # y, R, L, z
# yan tahtalar: arka kenar düz, dışa üç yuva
def yan(sx):
    o = [(-0.012, 0.150), (-0.030, 0.156), (-0.046, 0.146)]
    for y, R, L, z in YY:
        o += [(z - 0.006, y + R * 0.92), (z + R * 0.10, y + R * 0.70), (z + R * 0.62, y), (z + R * 0.10, y - R * 0.86), (z - 0.018, y - R * 1.04)]
    o += [(-0.078, -0.215), (-0.050, -0.232), (-0.012, -0.226)]
    slab(g, o, [], 0.0150, lambda u, v, q: V(sx * 0.112 + q, v, u), "ahsap", "ahsap_koyu", bevel=0.0026)
for sx in (-1, 1): yan(sx)
for y, w, m in ((0.128, 0.250, "ahsap_koyu"), (0.030, 0.236, "ahsap"), (-0.082, 0.236, "ahsap"), (-0.205, 0.256, "ahsap_koyu")):      # sırt çıtaları
    kutu(g, Matrix.Translation(V(0, y, -0.0140)), w, 0.030, 0.0145, m, 0.003)
for sx in (-1, 1):
    for y in (0.128, -0.205):
        donel(g, [(0.0075, 0.0), (0.0062, 0.0038), (0.0, 0.0050)], 7, "pirinc", eksen(V(sx * 0.1195, y, -0.026), V(sx, 0, 0)))
# parşömenler
for (y, R, L, z), ortu, uc, mil, tt in zip(YY, ("ortu_dalga", "parsomen_ortu", "bohca"), ("rulo_kagit", "rulo_kagit", "rulo_yatak"), ("lake", "ahsap_koyu", "pirinc"), (2, 1, 2)):
    M = Matrix.Translation(V(0, y, z)) @ X90
    rulo(g, M, R, L, ortu, 14, uc, mil, 0.30, 0.024, tt)
for y, R, L, z, xs, r, b in ((*YY[0], (-0.062, 0.062), 0.0046, "kordon"), (*YY[1], (-0.078, 0.078), 0.0052, "halat"), (*YY[2], (-0.050, 0.050), 0.0062, "halat")):
    for x in xs:                                                     # raf çıtasına bağlayan ipler
        n = 14; P = []
        for j in range(n):
            a = 2 * math.pi * j / n; q = V(x, y + math.sin(a) * (R + r * 0.7), z + math.cos(a) * (R + r * 0.7)); P.append(q)
        boru(g, P, r, b, 5, kapali=True, boy=0.11)
# ortadaki ipin düğümü ve iki kısa ucu
Mk = V(-0.078, YY[1][0] - 0.010, YY[1][3] - YY[1][1] - 0.007)
donel(g, [(0.0, -0.011), (0.0095, -0.006), (0.0095, 0.006), (0.0, 0.011)], 7, "halat", Matrix.Translation(Mk) @ X90)
for sx, b in ((-1, 0.042), (1, 0.030)): ip(g, [Mk, Mk + V(sx * 0.010, -b * 0.5, -0.004), Mk + V(sx * 0.014, -b, 0.004)], 0.0040, "halat", 5, 0.09, n_per=2)
# yanda sallanan mühür etiketi ve küçük püskül
for c in "mf":
    ol = E.gv[c].olc; p = E.yer[c] @ V(0.070, -0.214, -0.064)          # alt çıtadan sarkar
    s = Ag("e"); s.cy, s.cg = SIRT, 1.0; ip(s, [p + V(0, 0.014, 0.012), p + V(0, 0.004, 0), p + V(0, -0.030 * ol, 0)], 0.0028, "kordon", 4, 0.09, n_per=2)
    D = [(x * ol, y * ol) for x, y in ((-0.022, -0.048), (0.022, -0.048), (0.022, 0.040), (0.013, 0.048), (-0.013, 0.048), (-0.022, 0.040))]
    slab(s, D, [], 0.0070, lambda u, v, q: p + V(u, v - 0.076 * ol, q), "etiket", "ahsap", bevel=0.0014, flat_uv=lambda u, v: (0.5 - v / (0.100 * ol), 0.5 + u / (0.046 * ol)))
    E.sarkan(s, [p + V(0, 0.006, 0)] + [p + V(0, -0.124 * ol * j / 3, 0) for j in (1, 2, 3)], c)
    askilar(E, c, (0.090, 0.128, -0.020), (0.108, -0.200, -0.022), en=0.036, bolge="kusak", kal=0.0060, boy=0.75, tokab="demir")
E.cikar()
