"""Alet kemeri (tür: kemer). ÖZGÜN: kalın deri kemer ve beş ayrı kese (oyuncu rengi): düğmeli kare, iki kunaili dar, tokalı büyük, yuvarlak bozuk para kesesi; arkada parşömen yuvası. Çift dilli iri toka."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sirt_kit import *

E = Esya("kemer")
for c in "mf":
    g = E.belk[c]; ol = E.gv[c].olc
    K = Kemer(E, c, 0.042, 0.0062, "deri_ton", 0.048, 0.42, 3, 0.0012, metal="demir", tw=1.35, th=0.052)
    # sol arka: düğmeli kare kese
    M = K.yer(0.86, -0.018, 0.10); kese(g, M, 0.082, 0.082, 0.036, "deri_ton", "deri_ton", 0.50, seg=12); K.halkala(0.86, 0.026, 0.006)
    # sağ arka: tokalı büyük kese
    M = K.yer(-0.88, -0.018, 0.12); kese(g, M, 0.094, 0.100, 0.042, "deri_ton", "deri", 0.52, p=4.6, seg=12, kapan="toka", metal="demir"); K.halkala(-0.88, 0.030, 0.006)
    # sol yan: iki kunaili dar kılıf
    M = K.yer(1.50, -0.010, 0.12)
    kasa(g, M @ Matrix.Translation(V(0, 0, -0.0120)), dortgen(0.0290, 0.0105, 0.005), [(-0.108, 0.72, 0.60), (-0.096, 0.84, 0.78), (-0.050, 0.94, 0.95), (0.002, 1.0, 1.0)], "deri_ton", 0.05, 0.95, kapak=(True, True))
    kusat(g, M @ Matrix.Translation(V(0, -0.012, -0.0120)), dortgen(0.0300, 0.0115, 0.005), 0.016, 0.0024, "deri_kayis", boy=None)
    for sx in (-1, 1): kunai(g, M @ Matrix.Translation(V(sx * 0.0145, 0.002, -0.0120)), 0.040, "ito" if sx < 0 else "kordon", 0.012, (0, 0, 1))
    # sağ yan: büzgülü yuvarlak para kesesi
    M = K.yer(-1.52, -0.016, 0.08); C = M @ Matrix.Translation(V(0, 0, -0.026))
    donel(g, [(0.0, -0.070), (0.60, -0.066), (0.96, -0.048), (1.0, -0.030), (0.78, -0.010), (0.42, 0.002), (0.62, 0.016), (0.40, 0.013), (0.0, 0.008)], 12, "deri_ton", C, sx=0.034, sy=0.027, rf=lambda i, a, r, y: (r * (1 + 0.07 * math.sin(a * 6) * (1 if i >= 4 else 0.3)), y))
    boru(g, [C @ V(math.sin(a) * 0.0155, 0.001, math.cos(a) * 0.0125) for a in [2 * math.pi * j / 9 for j in range(9)]], 0.0026, "halat", 4, kapali=True, boy=0.08)
    K.halkala(-1.52, 0.022, 0.006)
    # arka orta: iki deri halkada yatay parşömen
    M = K.yer(0.0, -0.004, 0.08) @ Matrix.Translation(V(0, -0.030, -0.028)); R = 0.0225; Mr = M @ Matrix.Rotation(math.pi / 2 - 0.05, 4, 'Z')
    rulo(g, Mr, R, 0.126, "parsomen_orta", 11, "rulo_kagit", "ahsap_koyu", 0.32, 0.015, 1)
    for y in (-0.036, 0.036):
        boru(g, [Mr @ V(math.sin(a) * (R + 0.002), y, math.cos(a) * (R + 0.002)) for a in [2 * math.pi * j / 10 for j in range(10)]], 1.0, "deri_kayis", 4, kapali=True, yassi=(0.0024, 0.0085))
        K.halkala(-y / 0.13, 0.017, hedef=M @ V(-y, 0.018, 0.004)); K.yer(0.0, -0.004, 0.08)
    # öne yakın: metal halkalar ve sarkan zımba dizisi
    for a in (2.35, -2.35):
        M = K.yer(a, -0.018, 0.0); halka(g, M @ V(0, -0.010, -0.004), M.to_3x3() @ V(0, 0, 1), 0.0125 * ol, 0.0026, "demir", 10, 4); K.halkala(a, 0.016, 0.006)
    for a in (-2.62, -2.78, 1.95, -1.95):
        M = K.yer(a, 0.0, 0.0); donel(g, [(0.0052, 0.0), (0.0040, 0.0030), (0.0, 0.0040)], 6, "pirinc", eksen(M @ V(0, 0, -0.0008), M.to_3x3() @ V(0, 0, -1)))
    K.birak()
E.cikar()
