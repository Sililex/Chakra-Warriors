"""Bel çantası takımı (tür: kemer_canta). ÖZGÜN: bele iki kez dolanan kayış; solda iri kapaklı çanta (oyuncu rengi), arkada büzgü ağızlı torba, sağ kalçada bağlarıyla sallanan üçlü kunai kılıfı."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sirt_kit import *

E = Esya("kemer_canta")
for c in "mf":
    g = E.belk[c]; ol = E.gv[c].olc
    K2 = Kemer(E, c, 0.024, 0.0045, "deri_kayis", 0.030, 0.45, 2, 0.0006, tokali=False, egik=0.10 if c == "m" else 0.10)
    K = Kemer(E, c, 0.030, 0.0060, "deri_kayis", 0.062, 0.55, 2, 0.0008, metal="pirinc", tw=1.35, th=0.036)
    # sol yan: iri çanta, kapağı kumaş + deri köşe, iki toka dili
    M = K.yer(1.30, -0.004, 0.15); w, h, d = 0.128, 0.122, 0.052
    kese(g, M, w, h, d, "deri", "cadir", 0.66, p=5.0, seg=14, kapan="", sis=0.015, dip=0.94)
    for sx in (-1, 1):
        x = sx * w * 0.27; dz = -d - 0.0064
        serit(g, [M @ V(x, -h * 0.30, dz), M @ V(x, -h * 0.62, dz), M @ V(x, -h * 0.70, -d - 0.0028), M @ V(x, -h * 0.90, -d * 0.985)], M.to_3x3() @ V(1, 0, 0), 0.017 * ol, 0.0030, "deri_kayis", dis=M.to_3x3() @ V(0, 0, -1), s1=0.12)
        toka(g, cerceve(M @ V(x, -h * 0.56, dz - 0.0022), M.to_3x3() @ V(0, 1, 0), M.to_3x3() @ V(0, 0, 1)), 0.024 * ol, 0.018 * ol, "pirinc")
    for a in (1.10, 1.50): K.halkala(a, 0.020, 0.004)
    K.yer(1.30, -0.004, 0.15)                                        # yan cepte sarılı bandaj
    Mb = M @ Matrix.Translation(V(w * 0.5 + 0.010, -h * 0.55, -d * 0.50)); donel(g, [(0.0, -0.022), (0.0170, -0.021), (0.0180, 0.0), (0.0170, 0.021), (0.0, 0.022)], 9, "kagit", Mb)
    boru(g, [Mb @ V(math.sin(a) * 0.0190, 0.002, math.cos(a) * 0.0190) for a in [2 * math.pi * j / 8 for j in range(8)]], 1.0, "deri", 4, kapali=True, yassi=(0.0020, 0.0060))
    # arka: büzgülü torba (kemerden sarkık, yumuşak)
    Uk = K.yer(-0.12, 0.018, 0); M = K.yer(-0.12, -0.010, 0.13); C = M @ Matrix.Translation(V(0, 0, -0.036)); pli = lambda i, a, r, y: (r * (1 + (0.09 if i in (5, 6, 7, 8) else 0.03) * math.sin(a * 7 + i * 0.3)), y - 0.004 * math.sin(a + 1))
    donel(g, [(0.0, -0.128), (0.55, -0.124), (0.92, -0.104), (1.04, -0.074), (0.94, -0.042), (0.62, -0.018), (0.42, -0.008), (0.66, 0.012), (0.70, 0.018), (0.34, 0.006), (0.0, 0.004)], 14, "bohca", C, sx=0.052, sy=0.038, rf=pli)
    for q in (0, 1): boru(g, [C @ V(math.sin(a) * 0.0245, -0.0085 - q * 0.0052, math.cos(a) * 0.0185) for a in [2 * math.pi * j / 10 for j in range(10)]], 0.0029, "kordon", 4, kapali=True, boy=0.08)
    ip(g, [C @ V(-0.012, -0.008, 0.014), C @ V(-0.010, 0.014, 0.024), Uk @ V(-0.006, 0, -0.004)], 0.0034, "kordon", 4, 0.09, n_per=3)
    ip(g, [C @ V(0.012, -0.008, 0.014), C @ V(0.014, 0.014, 0.024), Uk @ V(0.012, 0, -0.004)], 0.0034, "kordon", 4, 0.09, n_per=3)
    for sx, b in ((-1, 0.046), (1, 0.034)):
        ip(g, [C @ V(sx * 0.006, -0.011, -0.0195), C @ V(sx * 0.012, -0.030, -0.034), C @ V(sx * 0.016, -0.012 - b, -0.040)], 0.0028, "kordon", 4, 0.09, n_per=2)
    # sağ yan: kayışlardan sallanan kunai kılıfı
    M = K.yer(-1.42, -0.018, 0.16); cy, cg = K.cy, K.cg; K.birak()
    s = Ag("k"); s.cy, s.cg = cy, cg; B = M @ Matrix.Translation(V(0, -0.050, -0.016))
    for sx in (-1, 1):
        serit(s, [M @ V(sx * 0.022, 0.004, -0.002), M @ V(sx * 0.023, -0.024, -0.011), B @ V(sx * 0.023, -0.024, -0.0125)], M.to_3x3() @ V(1, 0, 0), 0.013 * ol, 0.0032, "deri_kayis", dis=M.to_3x3() @ V(0, 0, -1), s1=0.12)
    kasa(s, B, dortgen(0.0365, 0.0110, 0.006), [(-0.120, 0.42, 0.62), (-0.104, 0.62, 0.80), (-0.050, 0.88, 0.95), (0.0, 1.0, 1.0)], "deri", 0.05, 0.95, kapak=(True, True))
    kusat(s, B @ Matrix.Translation(V(0, -0.040, 0)), dortgen(0.0345, 0.0113, 0.006), 0.018, 0.0022, "cadir", boy=None)
    for q, dx in enumerate((-0.0225, 0.0, 0.0225)): kunai(s, B @ Matrix.Translation(V(dx, 0.002, 0)) @ Matrix.Rotation(-dx * 5, 4, 'Z'), 0.030, "kordon_koyu", 0.012, (0, 0, 1))
    E.sarkan(s, [M @ V(0, 0.006, -0.002), M @ V(0, -0.050, -0.012), B @ V(0, -0.060, 0), B @ V(0, -0.120, 0)], c, bel=True)
E.cikar()
