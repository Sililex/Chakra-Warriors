"""İkiz su matarası (tür: ikiz_matara). ÖZGÜN: arkada iki yassı yuvarlak metal matara; biri dikişli kumaş kılıflı, öteki örgü kılıflı (ikisi oyuncu rengi), farklı boyda; vidalı pirinç kapak, zincir, çapraz deri koşum; hasır örgü kemer."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sirt_kit import *

E = Esya("ikiz_matara")
for c in "mf":
    g = E.belk[c]; ol = E.gv[c].olc
    K = Kemer(E, c, 0.034, 0.0055, "hasir_serit", 0.052, 0.22, 2, 0.0010, metal="pirinc", tw=1.3, th=0.036)
    for a, R, d, eg, ortu in ((0.56, 0.056, 0.036, 0.10, "cadir"), (-0.58, 0.050, 0.040, -0.14, "orgu")):
        M = K.yer(a, -0.022, 0.13) @ Matrix.Translation(V(0, -R - 0.004, -d / 2 - 0.003)) @ Matrix.Rotation(eg, 4, 'Z'); X = M @ Matrix.Rotation(-math.pi / 2, 4, 'X')      # X: yerel +Y dışa (-Z)
        # gövde: ön yüzü bombeli disk, kenarda metal kuşak
        donel(g, [(0.0, -d * 0.50), (0.55, -d * 0.50), (0.88, -d * 0.36), (0.975, -d * 0.17)], 16, ortu, X, sx=R, sy=R, s0=0.0, s1=0.42, tt=2 if ortu == "orgu" else 1)
        donel(g, [(0.975, -d * 0.17), (1.02, -d * 0.12), (1.02, d * 0.12), (0.975, d * 0.17)], 16, "demir", X, sx=R, sy=R, keskin=(1, 2), tt=2)
        # ön yüz düz izdüşümle kaplanır: dikiş ve örgü bozulmaz
        n = 16; hal = [(1.0, 0.975, 0.17), (0.0, 0.88, 0.36), (0.0, 0.55, 0.49), (0.0, 0.26, 0.525)]; A = []
        for _, r, z in hal: A.append([g.vert(M @ V(math.sin(t) * R * r, math.cos(t) * R * r, -d * z)) for t in [2 * math.pi * j / n for j in range(n)]])
        uv = lambda i, j: (0.5 + 0.40 * hal[i][1] * math.sin(2 * math.pi * j / n), 0.5 + 0.44 * hal[i][1] * math.cos(2 * math.pi * j / n))
        for i in range(3):
            for j in range(n):
                k = j + 1; g.face([A[i][j], A[i][k % n], A[i + 1][k % n], A[i + 1][j]], [uv(i, j), uv(i, k), uv(i + 1, k), uv(i + 1, j)], ortu)
        o = g.vert(M @ V(0, 0, -d * 0.53))
        for j in range(n): g.face([A[3][j], A[3][(j + 1) % n], o], [uv(3, j), uv(3, j + 1), (0.5, 0.5)], ortu)
        # biye ve ortada metal göbek
        boru(g, [M @ V(math.sin(t) * R * 0.90, math.cos(t) * R * 0.90, -d * 0.35 - 0.0006) for t in [2 * math.pi * j / 16 for j in range(16)]], 0.0024, "deri_kayis" if ortu == "cadir" else "halat", 4, kapali=True, boy=0.12)
        if ortu == "cadir": donel(g, [(0.0145, 0.0), (0.0145, 0.0030), (0.0105, 0.0048), (0.0, 0.0052)], 10, "pirinc", eksen(M @ V(0, 0, -d * 0.525), M.to_3x3() @ V(0, 0, -1)), keskin=(1,))
        else: slab(g, [(0.0, 0.016), (0.012, 0.0), (0.0, -0.016), (-0.012, 0.0)], [], 0.0046, lambda u, v, w: M @ V(u, v, -d * 0.53 - 0.0010 + w), "demir", "demir", bevel=0.0014)
        # boyun, vidalı kapak, zincir
        By = M @ Matrix.Translation(V(0, R * 0.97, 0))
        donel(g, [(0.0150, -0.004), (0.0125, 0.004), (0.0120, 0.013)], 9, "demir", By)
        donel(g, [(0.0145, 0.010), (0.0155, 0.012), (0.0155, 0.024), (0.0125, 0.028), (0.0, 0.029)], 9, "pirinc", By, uc0=True, keskin=(1, 2, 3))
        p0, p1 = By @ V(0.0150, 0.020, -0.003), M @ V(R * 0.72, R * 0.62, -d * 0.22)
        boru(g, catmull([p0, (p0 + p1) / 2 + M.to_3x3() @ V(0.012, 0.004, -0.004), p1], 3), 0.0019, "celik", 4, boy=0.03)
        # çapraz deri koşum: iki yandan kemere çıkan kollar
        for sx in (-1, 1):
            q = M @ V(sx * R * 0.74, R * 0.60, -d * 0.24); r = M @ V(sx * R * 0.94, -R * 0.05, -d * 0.20)
            K.halkala(a + sx * R * 0.72 / 0.135, 0.016, hedef=q, bolge="deri_kayis"); K.yer(a, -0.022, 0.13)
            boru(g, [M @ V(math.sin(t) * R * 1.035, math.cos(t) * R * 1.035, 0) for t in [sx * (0.80 + 0.26 * j) for j in range(6)]], 1.0, "deri_kayis", 4, yassi=(d * 0.20 if False else 0.0062, 0.0030))
    # sarkan yedek halat kangalı (sağ yan)
    A = K.yer(-1.50, -0.018, 0.10); cy, cg = K.cy, K.cg; K.birak(); s = Ag("h"); s.cy, s.cg = cy, cg
    for q in range(3):
        boru(s, [A @ V(math.sin(t) * (0.026 + 0.002 * q), -0.044 + math.cos(t) * (0.044 - 0.003 * q), -0.0080 - 0.0062 * abs(q - 1) + (q - 1) * 0.0085 * 0.6) for t in [2 * math.pi * j / 14 for j in range(14)]], 0.0044, "halat", 4, kapali=True, boy=0.10)
    boru(s, [A @ V(math.sin(t) * 0.0145, -0.012 + 0.0, -0.010 + math.cos(t) * 0.0125) for t in [2 * math.pi * j / 8 for j in range(8)]], 1.0, "deri", 4, kapali=True, yassi=(0.0022, 0.0075))
    E.sarkan(s, [A @ V(0, 0.002, -0.002), A @ V(0, -0.045, -0.010), A @ V(0, -0.092, -0.010)], c, bel=True); K.halkala(-1.50, 0.016, 0.006, "deri")
E.cikar()
