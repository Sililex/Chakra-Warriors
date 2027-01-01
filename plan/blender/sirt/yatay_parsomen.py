"""Yatay çağırma parşömeni (tür: yatay_parsomen). ÖZGÜN: belin üstünde enine duran kalın parşömen; kıvrım desenli örtü (oyuncu rengi), ortasında lake mahfaza ve mühür tokası, uçlarında çivili pirinç başlık; iki omuzdan inen urgan, önde düğüm."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sirt_kit import *
from sirt_kit import _W as K_W

E = Esya("yatay_parsomen"); E.yerlestir()
g = E.o
Y0, R, L = -0.150, 0.070, 0.500
M = Matrix.Translation(V(0, Y0, -R - 0.012)) @ Matrix.Rotation(-0.10, 4, 'Z') @ Matrix.Rotation(math.pi / 2, 4, 'Z')
kat = lambda i, a, r, y: (r + (0.0045 if 2.3 < a < 5.4 else 0.0), y)
donel(g, [(R, -L / 2), (R * 1.012, -L * 0.33), (R * 1.006, -L * 0.12), (R * 1.006, L * 0.12), (R * 1.012, L * 0.33), (R, L / 2)], 20, "ortu_dalga", M, uc0=True, uc1=True, ucb="rulo_kagit", rf=kat, tt=2)
for sx in (-1, 1):
    # uç başlığı: pirinç halka + çiviler; ortası açık, kâğıt sarmalı görünür
    A = []; n = 18
    for y, r in ((L / 2 - 0.040, R + 0.0030), (L / 2 - 0.040, R + 0.0095), (L / 2 + 0.004, R + 0.0095), (L / 2 + 0.008, R + 0.0050), (L / 2 + 0.008, R - 0.010), (L / 2 - 0.001, R - 0.012)):
        A.append([g.vert(M @ V(math.sin(a) * r, sx * (y - (0.008 * abs(math.sin(a * 4.5)) if y < L / 2 - 0.03 else 0)), math.cos(a) * r)) for a in [2 * math.pi * j / n for j in range(n)]])
    for i in range(5):
        for j in range(n):
            k = (j + 1) % n; g.face([A[i][j], A[i][k], A[i + 1][k], A[i + 1][j]], [(i / 5, j / n), (i / 5, (j + 1) / n), ((i + 1) / 5, (j + 1) / n), ((i + 1) / 5, j / n)], "pirinc")
            if i in (1, 3): g.mark_sharp(A[i][j], A[i][k])
    for q in range(5):
        a = math.pi * (0.62 + 0.19 * q); donel(g, [(0.0052, 0.0), (0.0040, 0.0030), (0.0, 0.0040)], 6, "demir", eksen(M @ V(math.sin(a) * (R + 0.009), sx * (L / 2 - 0.014), math.cos(a) * (R + 0.009)), M.to_3x3() @ V(math.sin(a), 0, math.cos(a))))
    # mil: lake topuz
    donel(g, [(0.0160, sx * (L / 2 - 0.002)), (0.0185, sx * (L / 2 + 0.012)), (0.0130, sx * (L / 2 + 0.018)), (0.0215, sx * (L / 2 + 0.026)), (0.0215, sx * (L / 2 + 0.036)), (0.0120, sx * (L / 2 + 0.046)), (0.0, sx * (L / 2 + 0.048))], 10, "lake", M, keskin=(3, 4))
# ortadaki lake mahfaza + mühür tokası
donel(g, [(R + 0.002, -0.052), (R + 0.0105, -0.049), (R + 0.0120, 0.0), (R + 0.0105, 0.049), (R + 0.002, 0.052)], 20, "lake", M, keskin=(1, 3), tt=3)
for y in (-0.045, 0.045):
    boru(g, [M @ V(math.sin(a) * (R + 0.0115), y, math.cos(a) * (R + 0.0115)) for a in [2 * math.pi * j / 18 for j in range(18)]], 0.0038, "pirinc", 4, kapali=True)
Mt = M @ Matrix.Rotation(-0.25, 4, 'Y') @ Matrix.Translation(V(0, 0, -(R + 0.0110)))
disk = [(math.cos(a) * r, math.sin(a) * r) for a, r in [(2 * math.pi * q / 16, 0.031 if q % 2 else 0.0265) for q in range(16)]]
slab(g, disk, [], 0.0080, lambda u, v, q: Mt @ V(u, v, q - 0.003), "pirinc", "pirinc", bevel=0.0018)
halka(g, Mt @ V(0, 0, -0.0080), Mt.to_3x3() @ V(0, 0, 1), 0.0150, 0.0026, "demir", 12, 5)
donel(g, [(0.0075, 0.0), (0.0055, 0.0045), (0.0, 0.0060)], 8, "lake", eksen(Mt @ V(0, 0, -0.0068), Mt.to_3x3() @ V(0, 0, -1)))
# taşıyan urganlar: parşömeni saran üçer tur + sırta uzanan ip
for sx in (-1, 1):
    for q in (-1, 0, 1):
        boru(g, [M @ V(math.sin(a) * (R + 0.0085), sx * 0.128 + q * 0.0115, math.cos(a) * (R + 0.0085)) for a in [2 * math.pi * j / 18 for j in range(18)]], 0.0062, "halat", 5, kapali=True, boy=0.12)
    p = M @ V(R * 0.62 + 0.006, sx * 0.128, -R * 0.78 - 0.006)       # düğüm (üst dış yanda)
    donel(g, [(0.0, -0.014), (0.012, -0.007), (0.012, 0.007), (0.0, 0.014)], 7, "halat", Matrix.Translation(p) @ Matrix.Rotation(math.pi / 2, 4, 'Z'))
for c in "mf":
    ol = E.gv[c].olc; k = E.kay[c]; eng = Engel(E.gv[c]); w = K_W(E.gv[c]); Yy = E.yer[c]
    for sx in (-1, 1):                                               # omuzdan gelip karşı böğürden parşömene dönen urgan
        u = Yy @ (M @ V(R + 0.004, -sx * 0.128, 0.010)); a = Yy @ (M @ V(-R * 0.3, sx * 0.170, R * 0.95))
        yol = [u, w(sx * 0.078, 0.06, -0.125), w(sx * 0.098, 0.178, 0.0), w(sx * 0.070, 0.09, 0.11), w(0.0, -0.010, 0.140), w(-sx * 0.100, -0.105, 0.115), w(-sx * 0.165, -0.150, 0.0), w(-sx * 0.130, -0.165, -0.09), Yy @ (M @ V(-R * 0.3, sx * 0.170, R * 0.95))]
        P = gergin(eng, yol, 40, pay=0.004 + (0.010 if sx > 0 else 0.0), adim=120)
        N, _ = bant(k, eng, P, 0.0165 * ol, 0.0032, "halat", boy=0.12, nw=4, bom=0.0075, uc_esya=0.12)
    i = min(range(len(P)), key=lambda q: abs(P[q].x) + (9 if P[q].z < 0 else 0)); k.tut(i); o = P[i] + N[i] * 0.010
    for a in (0.5, -0.5):                                            # göğüsteki çapraz düğüm
        donel(k, [(0.0, -0.024 * ol), (0.0125 * ol, -0.014 * ol), (0.0125 * ol, 0.014 * ol), (0.0, 0.024 * ol)], 8, "halat", Matrix.Translation(o) @ Matrix.Rotation(a + math.pi / 2, 4, 'Z'), sy=0.8)
    cy, cg = k.cy, k.cg; k.tut()
    puskul_as(E, c, o + V(0.004, -0.012 * ol, 0.012), 0.130, 0.0100, "halat", "puskul_koyu", "pirinc", 0.0042, cy, cg)
E.cikar()
