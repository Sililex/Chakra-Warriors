"""Bel parşömenleri (tür: bel_parsomen). ÖZGÜN: arkada V gibi eğik duran iki farklı parşömen (örtüleri oyuncu rengi), deri beşiklerde; geniş dokuma kuşak, önde yana düşen düğüm, parşömen kordonlarından sarkan iki küçük püskül."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sirt_kit import *

E = Esya("bel_parsomen")
for c in "mf":
    g = E.belk[c]; ol = E.gv[c].olc
    K = Kemer(E, c, 0.058, 0.0050, "kusak", 0.052, 0.75, 4, 0.0030, tokali=False)
    for sx, eg, R, L, ortu, uc, mil in ((1, 0.24, 0.0310, 0.176, "parsomen_ortu", "rulo_kagit", "lake"), (-1, -0.34, 0.0270, 0.184, "ortu_dalga", "rulo_yatak", "ahsap_koyu")):
        M = K.yer(sx * 0.74, -0.030, 0.10) @ Matrix.Translation(V(0, -0.026, -R - 0.006)); Mr = M @ Matrix.Rotation(eg + math.pi / 2, 4, 'Z')
        rulo(g, Mr, R, L, ortu, 12, uc, mil, 0.32, 0.018, 1)
        for y in (-0.042, 0.042):                                    # beşik: parşömeni saran ve kuşağa çıkan deri dil
            boru(g, [Mr @ V(math.sin(a) * (R + 0.0022), y, math.cos(a) * (R + 0.0022)) for a in [2 * math.pi * j / 10 for j in range(10)]], 1.0, "deri", 4, kapali=True, yassi=(0.0026, 0.0100))
            q = Mr @ V(0, y, -(R + 0.0040)); donel(g, [(0.0058, 0.0), (0.0046, 0.0028), (0.0, 0.0036)], 6, "pirinc", eksen(q, M.to_3x3() @ V(0, 0, -1)))
            q2 = Mr @ V(0, y, 0); K.halkala(math.atan2(q2.x - K.o.x, -(q2.z - K.o.z)), 0.020, hedef=q2 + (M.to_3x3() @ V(0, R / ol * 0.85, -R / ol * 0.3)) * 1.0, bolge="deri"); K.yer(sx * 0.74, -0.030, 0.10)
        p = Mr @ V(0, (L / 2 - 0.030) * -sx, -(R + 0.002))
        boru(g, [Mr @ V(math.sin(a) * (R + 0.0012), (L / 2 - 0.030) * -sx, math.cos(a) * (R + 0.0012)) for a in [2 * math.pi * j / 9 for j in range(9)]], 0.0026, "kordon", 4, kapali=True, boy=0.09)
        puskul_as(E, c, p, 0.105, 0.0085, "kordon", "puskul", "pirinc", 0.0028, K.cy, K.cg, bel=True); K.birak()
    # önde yana kaymış düğüm + iki kısa kuşak ucu
    M = K.yer(math.pi - 0.42, 0.0, 0.0)
    donel(g, [(0.0, -0.030), (0.80, -0.024), (1.0, -0.007), (1.0, 0.007), (0.80, 0.024), (0.0, 0.030)], 10, "kusak", M @ Matrix.Translation(V(0, 0, -0.007)) @ Matrix.Rotation(0.18, 4, 'Z'), sx=0.021, sy=0.015); cy, cg = K.cy, K.cg; K.birak()
    for dx, b, yn in ((-0.012, 0.165, -0.14), (0.012, 0.125, 0.12)):
        serit_as(E, c, M @ V(dx, -0.018, -0.016), b * ol, 0.042 * ol, "kusak", M.to_3x3() @ V(1, 0, 0), (M.to_3x3() @ V(yn, -1, -0.10)), cy, cg, bel=True, s0=0.05, s1=0.30, tohum=dx * 90, n=4, dal=0.003)
E.cikar()
