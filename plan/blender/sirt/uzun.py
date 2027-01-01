"""Uzun silahlar ve sancaklar (sırtta). Hepsi ÖZGÜN biçim. blender -b --python uzun.py -- <tür>..."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sirt_ek import *


def egik(o, x):
    """sağ omuza yatık eksen; o eşyanın orta noktası (sırt uzayı)"""
    return cerceve(V(*o), V(x, 1.0, 0))


def e_bo_asa():
    E = Esya("bo_asa"); E.yerlestir(); g = E.o; M = egik((0.0, -0.045, -0.044), -0.46)
    sap(g, M, -0.70, 0.70, (0.0150, 0.0150), "ahsap", 10, 9)
    for s in (-1, 1):                                          # iki uçta demir yüksük, üç boğum
        A = M if s > 0 else M @ D(180); donel(g, [(0.0165, 0.560), (0.0182, 0.563), (0.0176, 0.690), (0.0200, 0.697), (0.0200, 0.712), (0.0110, 0.722), (0.0, 0.724)], 10, "demir", A, uc0=True, keskin=(1, 3, 4))
        for y in (0.585, 0.625, 0.665): yuzuk(g, A, y - 0.004, y + 0.004, 0.0188, "pirinc")
    for a, b in ((-0.42, -0.26), (0.24, 0.44)):                # oyuncu renginde sargı, uçları kordonla bağlı
        sap(g, M, a, b, 0.0182, "sargi", 10, 5, boy=0.16)
        for y in (a, b):
            for q in (-1, 0, 1): halka(g, M @ V(0, y + q * 0.0052, 0), Y_(M), 0.0186, 0.0030, "kordon", 10, 4, boy=0.09)
    # sırt kılıfı: sapın ortasını tutan yarık deri boru
    donel(g, [(0.0225, -0.200), (0.0245, -0.196), (0.0238, -0.09), (0.0238, 0.05), (0.0245, 0.156), (0.0225, 0.160)], 12, "deri", M, keskin=(1, 4))
    for q in range(6):
        y = -0.170 + q * 0.056
        for s in (-1, 1): boru(g, [M @ V(0.010 * s, y, -0.0230), M @ V(-0.010 * s, y + 0.050, -0.0230)], 0.0022, "kordon_koyu", 4, boy=0.09)
    for y in (-0.150, 0.110): ilmek(g, M, y, 0.0275, 0.0260, 0.016)
    sarkan_puskul(E, M @ V(-0.004, 0.236, -0.022), 0.20, 0.011, "kordon", "puskul", "pirinc", 0.0036)
    for c in "mf": capraz(E, c, 0.044, "deri_kayis", 1, 0.0052, 0.0008, 3, 0.55, "demir", oy=-0.030)
    E.cikar()


def e_shakujo():
    E = Esya("shakujo"); E.yerlestir(); g = E.o; M = egik((0.012, -0.10, -0.044), -0.40)
    sap(g, M, -0.60, 0.50, (0.0138, 0.0150), "ahsap_koyu", 9, 8)
    donel(g, [(0.0, -0.700), (0.0070, -0.672), (0.0150, -0.640), (0.0172, -0.585), (0.0160, -0.580)], 8, "demir", M, uc1=True, keskin=(2,))
    for y in (-0.42, -0.10, 0.20): yuzuk(g, M, y - 0.010, y + 0.010, 0.0168, "pirinc")
    sap(g, M, 0.225, 0.395, 0.0172, "sargi", 9, 4, boy=0.16)
    # başlık: aşağıdan boğumlu yüksük, üstünde üç dilimli tunç çerçeve, içinde küçük kule
    donel(g, [(0.0165, 0.400), (0.0215, 0.404), (0.0180, 0.430), (0.0240, 0.452), (0.0180, 0.474), (0.0205, 0.498), (0.0130, 0.506), (0.0, 0.508)], 10, "pirinc", M, uc0=True, keskin=(1, 3, 5))
    B = M @ T(0, 0.500, 0); cz = catmull([V(0.0, 0.0, 0), V(0.034, 0.018, 0), V(0.076, 0.052, 0), V(0.072, 0.096, 0), V(0.047, 0.108, 0), V(0.058, 0.142, 0), V(0.040, 0.176, 0), V(0.016, 0.180, 0), V(0.0, 0.212, 0)], 3)
    for s in (-1, 1): boru(g, [B @ V(p.x * s, p.y, 0) for p in cz], [0.0068 - 0.0022 * i / (len(cz) - 1) for i in range(len(cz))], "pirinc", 6, uc0=False)
    diken(g, B @ V(0, 0.206, 0), Y_(M), 0.0080, 0.040, "pirinc", 8)
    donel(g, [(0.0130, 0.0), (0.0190, 0.012), (0.0070, 0.020), (0.0150, 0.034), (0.0060, 0.042), (0.0110, 0.054), (0.0045, 0.062), (0.0, 0.090)], 8, "altin", B, keskin=(1, 3, 5))
    for s in (-1, 1):                                          # her dilimde geçme halkalar
        for q, (x, y) in enumerate(((0.074, 0.060), (0.070, 0.092), (0.056, 0.140))):
            halka(g, B @ V(x * s + 0.010 * s, y - 0.024, 0), M.to_3x3() @ V(0.35 * s, 0.10, 1.0 if q % 2 else -1.0), 0.0265, 0.0030, "demir" if q == 1 else "pirinc", 14, 5)
    for y in (-0.170, 0.080): ilmek(g, M, y, 0.0215, 0.0205, 0.014)
    sarkan_puskul(E, M @ V(0.004, 0.395, -0.021), 0.21, 0.0115, "kordon", "puskul", "yesim", 0.0036, kat=2)
    for c in "mf": capraz(E, c, 0.046, "kusak", 1, 0.0050, 0.0030, 4, 0.75, tokali=False, kiv=0.0018, oy=-0.030)
    E.cikar()


def e_tetsubo():
    E = Esya("tetsubo"); E.yerlestir(); g = E.o; M = egik((0.030, -0.03, -0.062), -0.60); O8 = CEM(8, 1.0, math.pi / 8)
    KS = [(-0.300, 0.024), (-0.190, 0.026), (0.02, 0.031), (0.18, 0.037), (0.36, 0.0425), (0.395, 0.0430), (0.410, 0.036)]
    # sırtta baş aşağı taşınır: kalın uç sol kalçada
    A = M @ D(180, 'Z') @ T(0, -0.08, 0)
    kasa(g, A, O8, [(y, r, r) for y, r in KS], "demir", 0, 1, kapak=(True, True), keskin=(5,), kose=True)
    for s, (y, r) in enumerate(((-0.02, 0.0322), (0.165, 0.0380), (0.350, 0.0438))):
        kasa(g, A, O8, [(y - 0.011, r * 0.98, r * 0.98), (y - 0.009, r * 1.05, r * 1.05), (y + 0.009, r * 1.07, r * 1.07), (y + 0.011, r, r)], "pirinc", kapak=(True, True), keskin=(1, 2), kose=True)
    for q, y in enumerate((0.030, 0.075, 0.120, 0.212, 0.258, 0.304)):      # köşe yüzlerinde sıra sıra çiviler
        r = float(np.interp(y, [k[0] for k in KS], [k[1] for k in KS])) * math.cos(math.pi / 8)
        for k in range(8):
            if (k + q) % 2: continue
            a = math.pi / 4 * k; n = A.to_3x3() @ V(math.cos(a), 0, math.sin(a)); diken(g, A @ V(math.cos(a) * r, y, math.sin(a) * r), n, 0.0085, 0.0185, "celik", 4)
    sap(g, A, -0.50, -0.295, 0.0190, "ito", 9, 5, boy=None); yuzuk(g, A, -0.306, -0.286, 0.0235, "demir")
    donel(g, [(0.0200, -0.498), (0.0262, -0.503), (0.0262, -0.520), (0.0150, -0.530), (0.0, -0.531)], 8, "demir", A, uc0=True, keskin=(1, 2)); halka(g, A @ V(0, -0.545, 0), Z_(A), 0.0150, 0.0036, "demir", 12, 5)
    kusat(g, A @ T(0, -0.150, 0), CEM(8, 0.0285, math.pi / 8), 0.070, 0.0030, "kumas", boy=None)
    for y in (-0.235, -0.085): ilmek(g, A, y, 0.0335, 0.0320, 0.018, 0.036, ped=0.026)
    sarkan_puskul(E, A @ V(0, -0.560, 0), 0.17, 0.012, "kordon_koyu", "puskul_koyu", "ahsap_koyu", 0.0040)
    for c in "mf": capraz(E, c, 0.054, "deri_kayis", 1, 0.0058, 0.0008, 3, 0.55, "demir", oy=-0.030)
    E.cikar()


def e_savas_baltasi():
    E = Esya("savas_baltasi"); E.yerlestir(); g = E.o; M = egik((0.010, -0.08, -0.050), -0.44)
    sap(g, M, -0.56, 0.44, (0.0175, 0.0155), "ahsap", 8, 8, yassi=(0.82, 1.12)); B = M @ T(0, 0.335, 0)
    # tek ağızlı geniş balta: alt ucu sakal gibi iner, içinde pencere; karşıda kısa kanca
    ag = catmull([V(-0.045, 0.030, 0), V(-0.105, 0.075, 0), V(-0.165, 0.128, 0)], 3) + catmull([V(-0.190, 0.095, 0), V(-0.206, 0.030, 0), V(-0.202, -0.045, 0), V(-0.176, -0.120, 0), V(-0.140, -0.170, 0)], 3) + catmull([V(-0.128, -0.118, 0), V(-0.105, -0.070, 0), V(-0.045, -0.038, 0)], 3)
    kes = [1.0 if p.x < -0.135 and k not in (0,) else 0.0 for k, p in enumerate(ag)]
    dl = [(p.x, p.y) for p in catmull([V(-0.120, 0.020, 0), V(-0.098, 0.034, 0), V(-0.082, 0.006, 0), V(-0.100, -0.030, 0), V(-0.122, -0.020, 0)], 2, closed=True)]
    yassi(g, B, [(p.x, p.y) for p in ag], 0.0135, "kilic_yuz", [dl], 0.0022, uv=lambda u, v: (0.05 + (v + 0.18) * 2.8, min(1.0, 0.10 + (-u - 0.04) * 4.4)), agiz=kes, yan="demir", tas=0.020)
    kn = catmull([V(0.030, 0.026, 0), V(0.075, 0.034, 0), V(0.122, -0.012, 0)], 3) + catmull([V(0.118, -0.018, 0), V(0.072, -0.004, 0), V(0.030, -0.026, 0)], 3); yassi(g, B, [(p.x, p.y) for p in kn], 0.0150, "demir", (), 0.0030)
    kasa(g, B, dortgen(0.052, 0.0200, 0.010), [(-0.052, 0.80, 0.94), (-0.046, 0.92, 1.0), (0.0, 1.0, 1.12), (0.042, 0.92, 1.0), (0.048, 0.80, 0.94)], "demir", kapak=(True, True), keskin=(1, 3))
    for y in (-0.026, 0.024):
        for x in (-0.030, 0.030): percin(g, B @ V(x, y, -0.0205), -Z_(B), 0.0062)
    diken(g, B @ V(0, 0.105, 0), Y_(B), 0.0130, 0.060, "celik", 4)
    for s in (-1, 1): yassi(g, B @ T(0, -0.115, s * 0.0165), [(-0.009, 0.070), (0.009, 0.070), (0.009, -0.060), (0.0, -0.076), (-0.009, -0.060)], 0.0045, "demir")     # sapı koruyan demir diller
    sap(g, M, -0.50, -0.23, 0.0190, "sargi", 8, 6, boy=0.16, yassi=(0.86, 1.12)); yuzuk(g, M, -0.236, -0.224, 0.0205, "pirinc"); yuzuk(g, M, -0.512, -0.500, 0.0205, "pirinc")
    donel(g, [(0.0180, -0.560), (0.0225, -0.566), (0.0215, -0.590), (0.0, -0.600)], 8, "demir", M, uc0=True, keskin=(1, 2))
    for y in (-0.180, 0.060): ilmek(g, M, y, 0.0230, 0.0210, 0.014)
    sarkan_puskul(E, M @ V(0, -0.555, -0.020), 0.15, 0.0105, "kordon", "puskul", "pirinc", 0.0036)
    for c in "mf": capraz(E, c, 0.050, "deri_kayis", 1, 0.0055, 0.0008, 3, 0.55, "demir", oy=-0.030)
    E.cikar()


def e_savas_cekici():
    E = Esya("savas_cekici"); E.yerlestir(); g = E.o; M = egik((-0.010, -0.10, -0.072), -0.56)
    sap(g, M, -0.55, 0.36, (0.0180, 0.0165), "ahsap_koyu", 8, 8); B = M @ T(0, 0.330, 0) @ D(90)       # baş ekseni yana
    S = dortgen(0.054, 0.054, 0.016)
    kasa(g, B, S, [(-0.090, 0.86, 0.86), (-0.082, 1.0, 1.0), (0.045, 1.0, 1.0), (0.058, 0.86, 0.86), (0.082, 0.66, 0.66), (0.090, 0.72, 0.72), (0.112, 0.52, 0.52), (0.120, 0.40, 0.40)], "demir", kapak=(True, True), keskin=(1, 2, 4, 5), kose=True)
    for y in (-0.066, 0.030): kasa(g, B, S, [(y - 0.011, 1.0, 1.0), (y - 0.009, 1.06, 1.06), (y + 0.009, 1.06, 1.06), (y + 0.011, 1.0, 1.0)], "pirinc", kapak=(True, True), keskin=(1, 2), kose=True)
    for s in (-1, 1):                                          # yanaklarda oyma: iç içe eşkenar dörtgen
        N = B @ T(0, -0.018, s * 0.054); q = lambda r: [(0, r), (r * 0.8, 0), (0, -r), (-r * 0.8, 0)]
        yassi(g, N, q(0.034), 0.0075, "celik", [q(0.022)], 0.0018); yassi(g, N, q(0.013), 0.0085, "pirinc", (), 0.0016)
    kasa(g, M @ T(0, 0.330, 0), dortgen(0.028, 0.028, 0.008), [(-0.110, 0.72, 0.72), (-0.100, 0.90, 0.90), (-0.056, 1.0, 1.0)], "demir", kapak=(True, True), keskin=(1,), kose=True)
    kasa(g, M @ T(0, 0.330, 0), dortgen(0.026, 0.026, 0.008), [(0.050, 1.0, 1.0), (0.068, 1.0, 1.0), (0.080, 0.70, 0.70)], "pirinc", kapak=(True, True), keskin=(1,), kose=True)
    sap(g, M, -0.50, -0.20, 0.0205, "sargi", 9, 6, boy=0.16)
    for y in (-0.505, -0.350, -0.195): yuzuk(g, M, y - 0.007, y + 0.007, 0.0215, "demir")
    donel(g, [(0.0185, -0.550), (0.0250, -0.556), (0.0250, -0.578), (0.0140, -0.592), (0.0, -0.594)], 8, "demir", M, uc0=True, keskin=(1, 2)); halka(g, M @ V(0, -0.606, 0), X_(M), 0.0140, 0.0034, "demir", 12, 5)
    for y in (-0.150, 0.090): ilmek(g, M, y, 0.0245, 0.0240, 0.014, ped=0.040)
    for c in "mf": capraz(E, c, 0.054, "deri_kayis", 1, 0.0058, 0.0008, 3, 0.55, "demir", oy=-0.030)
    E.cikar()


def _bayrak_yuva(E, g, x, z, yy=(-0.16, 0.10)):
    """Direği tutan deri kaplı ahşap yuva + koşum"""
    P = T(x, -0.02, z); yassi(g, T(0, -0.020, -0.012), [(-0.062, 0.110), (0.062, 0.110), (0.078, 0.060), (0.070, -0.090), (0.0, -0.140), (-0.070, -0.090), (-0.078, 0.060)], 0.014, "deri", (), 0.0040)
    kasa(g, P, dortgen(0.030, 0.026, 0.008), [(yy[0], 0.80, 0.80), (yy[0] + 0.010, 1.0, 1.0), (yy[1] - 0.006, 1.0, 1.0), (yy[1], 0.92, 0.92)], "ahsap_koyu", kapak=(True, True), keskin=(1, 2), kose=True)
    for y in (yy[0] + 0.045, yy[1] - 0.045): kusat(g, P @ T(0, y, 0), dortgen(0.031, 0.027, 0.008), 0.024, 0.0040, "demir", boy=None)
    for sx in (-1, 1):
        for y in (0.070, -0.075): percin(g, V(sx * 0.052, y, -0.0195), V(0, 0, -1), 0.0068)
    for c in "mf": kosum(E, c, 0.034, "deri_kayis", plaka=(0.066, -0.015, 0.060))


def e_nobori():
    E = Esya("nobori"); E.yerlestir(); g = E.o; z = -0.046; _bayrak_yuva(E, g, 0.0, z); M = T(0, 0, z); UY = 0.98
    sap(g, M, -0.15, UY, (0.0125, 0.0095), "bambu", 8, 9, boy=0.34)
    donel(g, [(0.0105, UY - 0.012), (0.0150, UY - 0.008), (0.0150, UY + 0.006), (0.0080, UY + 0.012), (0.0135, UY + 0.030), (0.0085, UY + 0.050), (0.0, UY + 0.066)], 9, "altin", M, uc0=True, keskin=(1, 2))
    # dar uzun sancak: direğe ilmeklerle bağlı, üst kolda gergin; kumaş rüzgârla hafif dalgalı
    H0, H1, EN = 0.36, UY - 0.030, 0.205; boru(g, [M @ V(-0.012, H1 + 0.008, 0), M @ V(EN + 0.022, H1 + 0.008, 0)], 0.0066, "ahsap_koyu", 7)
    dal = lambda u, v: 0.016 * u * math.sin(v * 8.5 + u * 2.2) * (0.35 + 0.65 * v) + 0.007 * math.sin(u * 6 + v * 5) * u
    f = lambda u, v: M @ V(0.020 + u * EN, H1 - v * (H1 - H0) - 0.018 * u * v, dal(u, v)); levha(g, f, 6, 16, "kumas", 0.0032, lambda u, v: (v, u))
    ust = lambda a, b, c, d, bolge, k=0.0010: levha(g, lambda u, v: f(a + (b - a) * u, c + (d - c) * v), 5, 5, bolge, 0.0032 + 2 * k, lambda u, v: (v, u))
    ust(0.0, 1.0, 0.0, 0.055, "kordon_koyu"); ust(0.0, 1.0, 0.945, 1.0, "kordon_koyu"); ust(0.18, 0.82, 0.14, 0.40, "parsomen_orta", 0.0016)
    for q, (a, b) in enumerate(((0.28, 0.72), (0.20, 0.80), (0.34, 0.66))): ust(a, b, 0.50 + q * 0.105, 0.545 + q * 0.105, "is", 0.0016)
    for k in range(6):
        y = H1 - 0.030 - k * (H1 - H0 - 0.05) / 5; serit(g, [M @ V(0.026, y, 0.004), M @ V(0.0, y, 0.0135), M @ V(-0.0135, y, 0.0), M @ V(0.0, y, -0.0135), M @ V(0.026, y, -0.004)], V(0, 1, 0), 0.017, 0.0022, "kordon", dis=V(0, 0, -1) if 0 else None)
    sarkan_puskul(E, M @ V(EN + 0.018, H1 + 0.002, 0), 0.20, 0.011, "kordon", "puskul", "altin", 0.0034)
    E.cikar()


def e_sashimono():
    E = Esya("sashimono"); E.yerlestir(); g = E.o; z = -0.046; _bayrak_yuva(E, g, 0.0, z)
    for s in (-1, 1):                                          # iki ince direk V biçiminde, her birinde kırlangıç kuyruklu kısa bayrak
        M = T(s * 0.012, -0.02, z) @ D(-9 * s); UY = 0.72 if s > 0 else 0.62; EN = 0.23
        sap(g, M, -0.13, UY, (0.0098, 0.0075), "lake", 7, 7, boy=0.4); donel(g, [(0.0080, UY - 0.006), (0.0118, UY - 0.002), (0.0118, UY + 0.008), (0.0, UY + 0.040)], 7, "altin", M, uc0=True, keskin=(1, 2))
        H1 = UY - 0.016; B = 0.225
        f = lambda u, v, M=M, s=s, H1=H1: M @ V(s * (0.010 + u * EN * (1.0 - 0.34 * u * (1 - abs(2 * v - 1)))), H1 - v * B * (1 - 0.10 * u) - 0.030 * u, 0.014 * u * math.sin(u * 6.5 + v * 3 + s))
        levha(g, f, 9, 8, "kumas" if s > 0 else "bohca", 0.0032, lambda u, v: (u, v))
        for v0 in (0.0, 0.93): levha(g, lambda u, v: f(u, v0 + 0.07 * v), 9, 1, "kordon", 0.0056, lambda u, v: (u, v))
        if s > 0: levha(g, lambda u, v: f(0.20 + 0.42 * u, 0.24 + 0.52 * v), 5, 5, "parsomen_orta", 0.0064, lambda u, v: (0.28 + 0.44 * u, 0.24 + 0.50 * v))
        for k in range(4): halka(g, M @ V(0, H1 - 0.018 - k * B * 0.29, 0), V(0, 1, 0), 0.0112, 0.0026, "kordon_koyu", 9, 4)
        sarkan_puskul(E, M @ V(s * 0.003, H1 - B - 0.012, -0.010), 0.13, 0.0090, "kordon", "puskul", "altin", 0.0030)
    E.cikar()


def e_kin():
    E = Esya("kin"); E.yerlestir(); g = E.o; h = V(-0.62, 1.0, 0).normalized(); w = h.cross(V(0, 0, 1)).normalized(); C = V(0.020, 0.0, -0.040)
    yol = lambda t: C + h * (0.185 + t) + w * 0.040 * (((t + 0.33) / 0.40) ** 2 - 0.6); M_ = lambda t: cerceve(yol(t), yol(t + 0.01) - yol(t - 0.01)); ts = [0.0, -0.09, -0.18, -0.27, -0.36, -0.45, -0.54, -0.62, -0.685]
    boru(g, [yol(t) for t in ts], [1, 1, 1, 0.99, 0.98, 0.96, 0.94, 0.92, 0.90], "cila", 12, uc0=False, uc1=True, yassi=(0.0175, 0.0270), t0=0.25, t1=1.25)
    # boş ağız: boynuz halka, içi karanlık
    donel(g, [(0.72, -0.014), (0.72, 0.0085), (1.05, 0.0095), (1.16, 0.004), (1.16, -0.020), (1.0, -0.024)], 14, lambda i: "karanlik" if i == 0 else "pirinc", M_(0.0), sx=0.0272, sy=0.0180, uc0=True, ucb="karanlik", keskin=(1, 2, 3, 4))
    donel(g, [(0.0, -0.034), (0.55, -0.032), (0.98, -0.018), (1.10, 0.014), (1.10, 0.030), (0.95, 0.032)], 12, "pirinc", M_(-0.680), sx=0.0248, sy=0.0162, uc1=True, keskin=(3, 4))
    for t in (-0.235, -0.500): donel(g, [(0.96, -0.012), (1.09, -0.010), (1.12, 0.0), (1.09, 0.010), (0.96, 0.012)], 12, "demir", M_(t), sx=0.0266, sy=0.0172, uc0=True, uc1=True, keskin=(1, 3))
    for q in range(3):                                         # kına kakılı üç yaprak
        N = M_(-0.300 - q * 0.066) @ T(0, 0, -0.0168); yassi(g, N, [(0, 0.024), (0.0085, 0.008), (0.0070, -0.010), (0, -0.022), (-0.0070, -0.010), (-0.0085, 0.008)], 0.0036, "altin", (), 0.0011)
    kutu(g, M_(-0.085) @ T(0, 0, -0.0205), 0.016, 0.040, 0.012, "ahsap_koyu", 0.003)
    for q in range(5):                                         # sageo: kının üstünde sıkı sarım, ucu sarkık
        Mq = M_(-0.118 - q * 0.0092); boru(g, [Mq @ V(x, 0, zz) for x, zz in daire(1.0, 14, 0.0295, 0.0200)], 0.0046, "kordon", 5, kapali=True, boy=0.09)
    sarkan_puskul(E, M_(-0.160) @ V(-0.008, 0, -0.0245), 0.25, 0.0120, "kordon", "puskul", "altin", 0.0042, kat=2)
    for t in (-0.200, -0.440): ilmek(g, M_(t), 0, 0.0310, 0.0210, 0.013)
    for c in "mf": capraz(E, c, 0.040, "deri_kayis", 1, 0.0052, 0.0008, 3, 0.55, "pirinc", oy=-0.030)
    E.cikar()


if __name__ == "__main__": uret(globals())
