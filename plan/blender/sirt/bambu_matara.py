"""Bambu matara (tür: bambu_matara). ÖZGÜN: iki boğumlu kalın bambu, üst boğumu yontulmuş ağız, tahta tıpa ipi, urgan file; yanında aynı ipten asılı bambu bardak. Bele bağlı bez kuşak ve askı bezi oyuncu renginde; matara sallanır."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sirt_kit import *

E = Esya("bambu_matara")
for c in "mf":
    g = E.belk[c]; ol = E.gv[c].olc
    K = Kemer(E, c, 0.052, 0.0046, "cadir", 0.050, 0.60, 4, 0.0036, tokali=False)
    # arkada fiyonk düğüm ve iki uç
    Mu = K.yer(-0.55, 0.0, 0.17); kd = (K.cy, K.cg); M = K.yer(-0.55, 0.0, 0.0)
    donel(g, [(0.0, -0.020), (0.85, -0.016), (1.0, 0.0), (0.85, 0.016), (0.0, 0.020)], 9, "cadir", M @ Matrix.Translation(V(0, 0, -0.008)), sx=0.017, sy=0.013)
    for sx in (-1, 1):                                               # fiyonk kulakları
        boru(g, catmull([M @ V(sx * 0.006, 0.0, -0.010), M @ V(sx * 0.034, 0.016, -0.014), M @ V(sx * 0.058, 0.004, -0.012), M @ V(sx * 0.036, -0.012, -0.010), M @ V(sx * 0.008, -0.002, -0.010)], 2), 1.0, "cadir", 5, uc0=False, uc1=False, yassi=(0.0032, 0.0110), boy=0.40)
    K.birak()
    for sx, b in ((-1, 0.150), (1, 0.118)):
        serit_as(E, c, M @ V(sx * 0.008, -0.012, -0.014), b * ol, 0.034 * ol, "cadir", Mu.to_3x3() @ V(1, 0, 0), Mu.to_3x3() @ V(sx * 0.16, -1, -0.10), *kd, bel=True, s1=0.5, tohum=sx + 3, n=4)
    # matara (sol ön yan): kuşaktan iki bez askıyla sallanır
    A = K.yer(2.22, -0.022, 0.20); cy, cg = K.cy, K.cg; K.birak()
    s = Ag("m"); s.cy, s.cg = cy, cg; B = A @ Matrix.Translation(V(0, -0.130, -0.040)); R = 0.0335
    prof = [(0.0, -0.100), (0.90, -0.100), (1.0, -0.094), (0.97, -0.060), (0.97, -0.016), (1.04, -0.006), (1.075, 0.0), (1.04, 0.006), (0.97, 0.016), (0.97, 0.060), (1.03, 0.072), (1.06, 0.078), (0.99, 0.084), (0.60, 0.086), (0.56, 0.104), (0.0, 0.104)]
    donel(s, [(r * R, y) for r, y in prof], 12, "bambu", B, tt=2, keskin=(1, 5, 7, 12, 14))
    donel(s, [(0.0160, 0.098), (0.0175, 0.110), (0.0150, 0.124), (0.0, 0.127)], 9, "ahsap_koyu", B)          # tıpa
    ip(s, [B @ V(0.0, 0.125, 0), B @ V(0.020, 0.138, -0.010), B @ V(0.040, 0.112, -0.016), B @ V(R * 0.95, 0.074, -0.014)], 0.0024, "kordon", 4, 0.09, n_per=2)
    for y in (-0.052, 0.040):                                        # urgan file: iki çember + çapraz ipler
        for q in (0, 1): boru(s, [B @ V(math.sin(t) * (R + 0.0022), y + q * 0.0070, math.cos(t) * (R + 0.0022)) for t in [2 * math.pi * j / 12 for j in range(12)]], 0.0040, "halat", 4, kapali=True, boy=0.10)
    for q in range(5):
        for e in (-1, 1):
            t0 = 2 * math.pi * q / 5; yl = [B @ V(math.sin(t0 + e * f * 0.63) * (R + 0.0052 if abs(f - 0.5) < 0.2 else R + 0.0020), 0.040 - 0.086 * f, math.cos(t0 + e * f * 0.63) * (R + 0.0052 if abs(f - 0.5) < 0.2 else R + 0.0020)) for f in (0.0, 0.33, 0.66, 1.0)]
            boru(s, yl, 0.0026, "halat", 3, uc0=False, uc1=False, boy=0.10)
    for sx in (-1, 1):                                               # bez askılar
        serit(s, [A @ V(sx * 0.026, 0.004, 0.000), A @ V(sx * 0.030, -0.014, -0.016), B @ V(sx * (R + 0.002), 0.060, -0.002), B @ V(sx * (R + 0.003), 0.036, -0.002)], A.to_3x3() @ V(0, 0, 1), 0.017 * ol, 0.0030, "cadir", dis=A.to_3x3() @ V(sx, 0, 0), s1=0.25)
    E.sarkan(s, [A @ V(0, 0.004, -0.004), A @ V(0, -0.030, -0.036), B @ V(0, 0.0, 0), B @ V(0, -0.100, 0)], c, bel=True)
    for a in (2.02, 2.42): K.halkala(a, 0.020, 0.006, "cadir")
    # yanındaki bambu bardak
    A = K.yer(0.98, -0.024, 0.10); cy, cg = K.cy, K.cg; K.birak(); s = Ag("b"); s.cy, s.cg = cy, cg; B = A @ Matrix.Translation(V(0, -0.070, -0.026)) @ Matrix.Rotation(0.25, 4, 'Z')
    donel(s, [(0.0, -0.030), (0.0195, -0.030), (0.0215, -0.024), (0.0210, 0.024), (0.0180, 0.025), (0.0170, -0.018), (0.0, -0.020)], 10, "bambu", B, tt=1, s0=0.1, s1=0.35, keskin=(1, 3, 4))
    ip(s, [A @ V(0, 0.006, -0.002), A @ V(0.002, -0.020, -0.014), B @ V(0.004, 0.028, 0.012), B @ V(0.0, 0.014, 0.0225)], 0.0026, "kordon", 4, 0.09, n_per=2)
    boru(s, [B @ V(math.sin(t) * 0.0225, 0.010, math.cos(t) * 0.0225) for t in [2 * math.pi * j / 10 for j in range(10)]], 0.0024, "kordon", 4, kapali=True, boy=0.09)
    E.sarkan(s, [A @ V(0, 0.006, -0.002), A @ V(0, -0.030, -0.016), B @ V(0, -0.030, 0)], c, bel=True); K.halkala(0.98, 0.012, 0.004, "deri")
E.cikar()
