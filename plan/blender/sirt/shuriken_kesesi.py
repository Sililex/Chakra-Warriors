"""Shuriken keseleri (tür: shuriken_kesesi). ÖZGÜN: ince çift kayışlı kemerde üç yarım ay biçimli sert deri göz (oyuncu rengi); ağızlarından üç ayrı shuriken görünür (dört kollu, altı kollu, halka), kenarları kemik dikişli."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sirt_kit import *

E = Esya("shuriken_kesesi")
def yildiz(n, R, r, b=0.0):                                          # n kollu yıldız, uçlar b kadar dönük
    o = []
    for q in range(n):
        a = 2 * math.pi * q / n; o += [(math.sin(a + b) * R, math.cos(a + b) * R), (math.sin(a + math.pi / n) * r, math.cos(a + math.pi / n) * r)]
    return o
dal = lambda r, n: [(math.cos(2 * math.pi * q / n) * r, math.sin(2 * math.pi * q / n) * r) for q in range(n)]
for c in "mf":
    g = E.belk[c]; ol = E.gv[c].olc
    K2 = Kemer(E, c, 0.0135, 0.0046, "deri_kayis", 0.036, 0.40, 1, 0.0006, tokali=False)
    K = Kemer(E, c, 0.0170, 0.0050, "deri_kayis", 0.062, 0.45, 1, 0.0006, metal="celik", tw=1.75, th=0.030)
    for a in (2.15, -2.15, 2.62, -1.75, 1.75):                       # iki kayışı bağlayan dikey köprüler
        P, N, u, i = K2.nokta(a); K2.yer(a, 0, 0); K.halkala(a, 0.015, kim=K2, hedef=P - u * 0.010 * ol + N * 0.0062, bolge="deri")
    for q, (a, R) in enumerate(((-0.78, 0.044), (0.0, 0.052), (0.78, 0.044))):
        M = K2.yer(a, 0.012, 0.08) @ Matrix.Translation(V(0, 0, -0.004)); d = 0.021
        # yarım ay göz: düz ağız üstte, altı yuvarlak
        n = 12; o = [(R, 0.0)] + [(math.cos(t) * R, -math.sin(t) * R * 1.12) for t in [math.pi * j / n for j in range(1, n)]] + [(-R, 0.0)]
        slab(g, o, [], d, lambda u, v, w, M=M, d=d: M @ V(u, v, -d / 2 + w), "deri_ton", "deri_ton", bevel=0.0048)
        # biye: kenar boyunca açık renk örgü + kemik düğmeli dil
        boru(g, [M @ V(x * 0.97, y * 0.97 - (0.002 if y == 0 else 0), -d + 0.0020) for x, y in o], 0.0026, "kordon_koyu" if q == 1 else "halat", 4, boy=0.09)
        # iç karanlık ağız
        kutu(g, M @ Matrix.Translation(V(0, 0.0004, -d / 2)), R * 1.72, 0.0012, d * 0.55, "karanlik", 0.0003)
        # ağızdan görünen shuriken
        Ms = M @ Matrix.Translation(V(0, 0.004, -d / 2)) @ Matrix.Rotation((0.35, 0.18, -0.30)[q], 4, 'Z')
        if q == 0: slab(g, yildiz(4, 0.036, 0.0125, 0.10), [dal(0.0055, 6)], 0.0044, lambda u, v, w: Ms @ V(u, v, w), "celik", "celik", bevel=0.0009)
        elif q == 1: slab(g, yildiz(6, 0.040, 0.0190), [dal(0.0075, 6)], 0.0046, lambda u, v, w: Ms @ V(u, v, w), "demir", "celik", bevel=0.0012)
        else:                                                        # çakra halkası: içi boş, dışı dişli
            slab(g, [(math.cos(t) * r, math.sin(t) * r) for t, r in [(2 * math.pi * j / 16, 0.036 if j % 2 else 0.031) for j in range(16)]], [dal(0.0200, 10)], 0.0046, lambda u, v, w: Ms @ V(u, v, w), "celik", "celik", bevel=0.0010)
        # kapama dili
        yl = [M @ V(0, 0.014, 0.001), M @ V(0, 0.012, -d * 0.6), M @ V(0, 0.0, -d - 0.0042), M @ V(0, -R * 0.42, -d - 0.0040), M @ V(0, -R * 0.58, -d - 0.0028)]
        if q != 1:
            serit(g, yl, M.to_3x3() @ V(1, 0, 0), 0.014 * ol, 0.0028, "deri", dis=M.to_3x3() @ V(0, 0, -1))
            donel(g, [(0.0062, 0.0), (0.0050, 0.0034), (0.0, 0.0044)], 7, "kemik", eksen(M @ V(0, -R * 0.45, -d - 0.0066), M.to_3x3() @ V(0, 0, -1)))
        else:                                                        # orta göz: kabartma damla
            slab(g, [(0.0, 0.016), (0.010, 0.0), (0.0085, -0.011), (0.0, -0.016), (-0.0085, -0.011), (-0.010, 0.0)], [], 0.0040, lambda u, v, w, M=M: M @ V(u, v - 0.028, -d - 0.0012 + w), "celik", "celik", bevel=0.0012)
        K.birak()
        for sx in (-1, 1):
            K.halkala(a + sx * R * 0.62 / 0.135, 0.015, kim=K2, hedef=M @ V(sx * R * 0.62, -0.006, 0.002), bolge="deri")
E.cikar()
