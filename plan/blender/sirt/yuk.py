"""Sırtta taşınan yükler. Hepsi ÖZGÜN biçim. blender -b --python yuk.py -- <tür>..."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sirt_ek import *
from uzun import egik


def cokgen_kes(P, a, b):
    """dışbükey çokgenin x=a..b dilimi"""
    def yari(P, s, k):
        o = []
        for p, q in zip(P, P[1:] + P[:1]):
            dp, dq = s * (p[0] - k), s * (q[0] - k)
            if dp >= 0: o.append(p)
            if dp * dq < 0: t = dp / (dp - dq); o.append((p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t))
        return o
    return yari(yari(P, 1, a), -1, b)


def e_shuriken():
    E = Esya("shuriken"); E.yerlestir(); g = E.o; M = T(0.0, -0.060, -0.040) @ D(24)
    # dört geniş yaprak bıçak + bıçakları bağlayan ince çember
    for q in range(4):
        A = M @ D(90 * q) @ T(0, 0, 0.0045 * (1 if q % 2 else -1))
        c = [(-0.020, 0.050)] + [(p.x, p.y) for p in catmull([V(-0.046, 0.095, 0), V(-0.062, 0.160, 0), V(-0.040, 0.235, 0), V(0.012, 0.315, 0)], 3)] + [(p.x, p.y) for p in catmull([V(0.018, 0.262, 0), V(0.046, 0.205, 0), V(0.030, 0.150, 0), V(0.048, 0.112, 0), V(0.020, 0.050, 0)], 3)]
        yassi(g, A, c, 0.0095, "kilic_yuz", [[(p.x, p.y) for p in catmull([V(-0.018, 0.150, 0), V(-0.026, 0.180, 0), V(-0.008, 0.215, 0), V(0.004, 0.180, 0)], 2, closed=True)]], 0.0018,
              uv=lambda u, v: (0.05 + (v - 0.05) * 3.2, min(1, 0.35 + abs(u + 0.004) * 9)), agiz=[0.0] + [1.0] * 10 + [1.0] * (len(c) - 13) + [0.0, 0.0], yan="demir", tas=0.015)
        for y in (0.078, 0.102): percin(g, A @ V(-0.002, y, -0.0052), -Z_(A), 0.0062)
    boru(g, [M @ V(math.cos(a) * 0.128, math.sin(a) * 0.128, 0) for a in [2 * math.pi * k / 28 for k in range(28)]], 0.0062, "demir", 6, kapali=True, boy=0.2)
    donel(g, [(0.030, 0.0140), (0.044, 0.0160), (0.066, 0.0100), (0.066, -0.0100), (0.044, -0.0160), (0.030, -0.0140)], 16, "demir", eksen(M.translation, V(0, 0, -1)), keskin=(1, 2, 3, 4))
    donel(g, [(0.024, -0.0190), (0.033, -0.0190), (0.033, 0.0190), (0.024, 0.0190), (0.024, -0.0190)], 14, "cila", eksen(M.translation, V(0, 0, -1)), keskin=(0, 1, 2, 3))
    donel(g, [(0.024, 0.014), (0.0, 0.014)], 12, "deri", eksen(M.translation, V(0, 0, -1)))
    for a in (40, 130):                                       # göbekten geçen çapraz tutucu kayışlar
        A = M @ D(a); serit(g, [A @ V(0, -0.105, 0.012), A @ V(0, -0.060, -0.0145), A @ V(0, -0.034, -0.0200), A @ V(0, 0.034, -0.0200), A @ V(0, 0.060, -0.0145), A @ V(0, 0.105, 0.012)], X_(A), 0.024, 0.0040, "deri_kayis", boy=0.55, dis=V(0, 0, -1))
    percin(g, M @ V(0, 0, -0.0250), V(0, 0, -1), 0.0120, "pirinc", 10)
    yassi(g, T(0, -0.060, -0.012), [(x * 0.098, y * 0.098) for x, y in CEM(8, 1, math.pi / 8)], 0.016, "deri", (), 0.0045)
    for c in "mf": kosum(E, c, 0.034, "deri_kayis", plaka=(0.078, -0.045, 0.062))
    E.cikar()


def e_ip_kangal():
    E = Esya("ip_kangal"); E.yerlestir(); g = E.o; rs = np.random.default_rng(3); M = T(0.0, -0.075, -0.050) @ D(14)
    for q in range(8):                                        # her tur kendi salınımıyla: gerçek kangal
        a0, b0 = 0.125 + rs.uniform(-0.013, 0.013), 0.200 + rs.uniform(-0.016, 0.016); f = rs.uniform(0, 6.28, 3); zz = -0.014 - 0.0125 * (q % 4) + 0.024 * (q // 4 - 0.5) * 0.5
        boru(g, [M @ V(math.cos(t) * (a0 + 0.006 * math.sin(3 * t + f[0])), math.sin(t) * (b0 + 0.007 * math.sin(2 * t + f[1])), zz + 0.006 * math.sin(2 * t + f[2])) for t in [2 * math.pi * k / 26 for k in range(26)]], 0.0085, "halat", 6, kapali=True, boy=0.11)
    for a, n in ((90, 6), (-90, 5)):                          # üstte altta sıkı sarım
        A = M @ T(0, 0.200 * (1 if a > 0 else -1), -0.034)
        for k in range(n): boru(g, [A @ V((k - n / 2 + 0.5) * 0.0155, math.sin(t) * 0.036, math.cos(t) * 0.036) for t in [2 * math.pi * j / 12 for j in range(12)]], 0.0078, "halat", 5, kapali=True, boy=0.11)
    # üç kollu kanca: üstte asılı, gövdesi sarımın içinde
    B = M @ T(0.004, 0.255, -0.040); sap(g, B, -0.075, 0.045, 0.0090, "demir", 8, 3); halka(g, B @ V(0, -0.088, 0), Z_(B), 0.0145, 0.0042, "demir", 12, 5)
    for q in range(3):
        a = math.radians(90 + 120 * q); k = lambda r, y: B @ V(math.cos(a) * r, y, -math.sin(a) * r * 0.62)
        boru(g, catmull([k(0.0, 0.036), k(0.026, 0.070), k(0.062, 0.062), k(0.082, 0.022)], 3), [0.0085, 0.0085, 0.0082, 0.0080, 0.0076, 0.0070, 0.0062, 0.0050, 0.0036, 0.0012][:10], "demir", 6)
        p = k(0.074, 0.036); diken(g, p, (k(0.050, 0.020) - p), 0.0050, 0.020, "celik", 4)
    for s in (-1, 1):                                         # taşıyan iki deri kuşak
        A = M @ D(90 * s + 90 if 0 else 0) @ T(s * 0.118, 0.005, -0.032); kusat(g, A @ D(90, 'Z') @ D(90, 'Y') if 0 else A, dortgen(0.031, 0.036, 0.012), 0.030, 0.0042, "deri_kayis", boy=None)
        percin(g, A @ V(0, 0, -0.0405), V(0, 0, -1), 0.0066)
    yassi(g, T(0, -0.075, -0.009), [(-0.070, 0.090), (0.070, 0.090), (0.095, 0.0), (0.070, -0.090), (-0.070, -0.090), (-0.095, 0.0)], 0.013, "deri_ton", (), 0.0040)
    for c in "mf": capraz(E, c, 0.046, "halat", 1, 0.0080, 0.0030, 4, 0.16, tokali=False, oy=-0.030)
    E.cikar()


def _kapak(g, M, w, h, z, bolge, th=0.010, r=0.010, pah=0.0030):
    yassi(g, M @ T(0, 0, z), dortgen(w, h, r)[::-1], th, bolge, (), pah)


def e_ilac_kutusu():
    E = Esya("ilac_kutusu"); E.yerlestir(); g = E.o; M = T(0, -0.055, -0.094); W2, H2, D2 = 0.128, 0.170, 0.074; Y = dortgen(W2, D2, 0.010)
    kasa(g, M, Y, [(-H2, 0.97, 0.96), (-H2 + 0.006, 1, 1), (H2 - 0.004, 1, 1), (H2, 0.98, 0.97)], "ahsap", kapak=(True, True), keskin=(1, 2), kose=True)
    # eğimli çatı kapak: oyuncu renginde cila, ucu taşkın
    levha(g, lambda u, v: M @ V((u * 2 - 1) * (W2 + 0.016), H2 + 0.030 - 0.020 * abs(v * 2 - 1) ** 1.6 + 0.010 * abs(u * 2 - 1) ** 3, (v * 2 - 1) * (D2 + 0.014)), 8, 8, "cila", 0.014, lambda u, v: (v, u))
    boru(g, catmull([M @ V(-0.045, H2 + 0.034, -0.004), M @ V(-0.034, H2 + 0.066, -0.004), M @ V(0.034, H2 + 0.066, -0.004), M @ V(0.045, H2 + 0.034, -0.004)], 4), 0.0060, "demir", 6)
    for x in (-W2 + 0.004, W2 - 0.004):
        for z in (-D2 + 0.003, D2 - 0.003): kutu(g, M @ T(x, -0.004, z), 0.019, H2 * 2 + 0.018, 0.019, "ahsap_koyu", 0.004)
    for y in (-H2 + 0.004, H2 - 0.012): kasa(g, M, Y, [(y - 0.009, 1.02, 1.03), (y - 0.008, 1.05, 1.07), (y + 0.008, 1.05, 1.07), (y + 0.009, 1.02, 1.03)], "ahsap_koyu", kapak=(True, True), keskin=(1, 2), kose=True)
    zf = -D2 - 0.003
    for q, (x, y, w, h) in enumerate(((0.0, 0.092, 0.104, 0.046), (-0.054, -0.006, 0.049, 0.038), (0.054, -0.006, 0.049, 0.038), (-0.071, -0.098, 0.032, 0.042), (0.0, -0.098, 0.032, 0.042), (0.071, -0.098, 0.032, 0.042))):
        _kapak(g, M @ T(x, y, 0), w, h, zf, "ahsap", 0.012, 0.005)
        if q: halka(g, M @ V(x, y - 0.007, zf - 0.0115), V(0, 0.35, -1), 0.0088, 0.0021, "pirinc", 10, 4); percin(g, M @ V(x, y + 0.003, zf - 0.006), V(0, 0, -1), 0.0052)
    # üst kapakta şifa işareti: beyaz levhada üç yapraklı filiz
    _kapak(g, M @ T(0, 0.092, 0), 0.044, 0.036, zf - 0.007, "beyaz", 0.0050, 0.012, 0.0014); L = M @ T(0, 0.092, zf - 0.0100)
    yp = [(0, 0.0), (0.0070, 0.010), (0.0062, 0.020), (0, 0.031), (-0.0062, 0.020), (-0.0070, 0.010)]
    for a in (-62, 0, 62): yassi(g, L @ T(0, -0.009, 0) @ D(a), yp, 0.0046, "yesim", (), 0.0012)
    yassi(g, L, [(-0.0022, -0.030), (0.0022, -0.030), (0.0022, -0.006), (-0.0022, -0.006)], 0.0046, "yesim", (), 0.0010)
    for s in (-1, 1):                                         # yanlarda şişe gözleri
        A = M @ T(s * (W2 + 0.026), -0.090, -0.006); kasa(g, A, dortgen(0.024, 0.040, 0.010), [(-0.052, 0.82, 0.86), (-0.044, 1, 1), (0.030, 1.03, 1.03)], "deri", kapak=(True, False))
        for z, b in ((-0.018, "kehribar"), (0.018, "yesim" if s > 0 else "kristal")):
            donel(g, [(0.0145, -0.030), (0.0155, 0.036), (0.0135, 0.050), (0.0070, 0.058), (0.0070, 0.070)], 10, b, A @ T(0, 0, z)); donel(g, [(0.0062, 0.066), (0.0090, 0.069), (0.0084, 0.084), (0.0, 0.086)], 8, "mantar", A @ T(0, 0, z), uc0=True, keskin=(1, 2))
        kusat(g, A @ T(0, 0.012, 0), dortgen(0.0255, 0.0415, 0.010), 0.014, 0.0030, "deri_kayis", boy=None)
    for c in "mf": askilar(E, c, (0.080, 0.090, -0.016), (0.108, -0.190, -0.024), en=0.042, bolge="deri_kayis", kal=0.0080)
    sarkan_puskul(E, M @ V(0.0, H2 - 0.012, -D2 - 0.024), 0.0001 + 0.12, 0.0090, "kordon", "puskul", "yesim", 0.0030) if 0 else None
    E.cikar()


def e_hasir_rulo():
    E = Esya("hasir_rulo"); E.yerlestir(); g = E.o; R = 0.084; O = V(0, -0.155, -(R + 0.012)); M = eksen(O, V(-1.0, 0.05, 0)); L = 0.262
    kat = lambda i, a, r, y: (r + (0.0075 if a > math.pi * 1.10 else 0.0) + 0.0020 * math.sin(a * 5 + y * 20), y)
    for q in range(6):                                        # hasır örgüsü altı şerit
        a, b = -L + 2 * L * q / 6, -L + 2 * L * (q + 1) / 6; donel(g, [(R, a), (R * 1.008, (a + b) / 2), (R, b)], 20, "hasir_serit", M, rf=kat, tt=2, uc0=q == 0, uc1=q == 5, ucb="rulo_kagit")
    for s in (-1, 1):
        kusat(g, M @ T(0, s * (L - 0.010), 0), [(math.sin(t) * kat(0, t, R, 0)[0], math.cos(t) * kat(0, t, R, 0)[0]) for t in [2 * math.pi * k / 24 for k in range(24)]], 0.022, 0.0030, "kumas", boy=None)
        for d in (-0.007, 0.007): halka(g, M @ V(0, s * 0.150 + d, 0), Y_(M), R + 0.0090, 0.0060, "halat", 22, 5, boy=0.11)
    # üstüne katlanıp bağlanmış battaniye (oyuncu rengi)
    N = T(0, O.y + R + 0.030, O.z + 0.006)
    for q, (w, d) in enumerate(((0.178, 0.064), (0.172, 0.062), (0.174, 0.060))): kasa(g, N @ T(0, q * 0.0235 - 0.012, 0), dortgen(w, d, 0.0110), [(-0.0115, 0.985, 0.95), (-0.006, 1, 1), (0.006, 1, 1), (0.0115, 0.985, 0.95)], "cadir" if q != 1 else "kumas", kapak=(True, True))
    for s in (-1, 1): kusat(g, N @ T(s * 0.100, 0.0115, 0) @ D(90), dortgen(0.041, 0.0650, 0.012), 0.022, 0.0040, "deri_kayis", boy=None); toka(g, cerceve(N @ V(s * 0.100, 0.010, -0.0710), V(0, 1, 0)) @ D(180, 'Y'), 0.026, 0.022)
    # sırta dayanan kısa tahta + sallanan teneke bardak
    yassi(g, T(0, -0.085, -0.010), [(-0.105, 0.105), (0.105, 0.105), (0.120, 0.0), (0.105, -0.120), (-0.105, -0.120), (-0.120, 0.0)], 0.014, "ahsap_koyu", (), 0.004)
    for c in "mf":
        ol = E.gv[c].olc; p = E.yer[c] @ (M @ V(0, -L + 0.045, 0) + V(0, -R - 0.010, -0.022)); s = Ag("b"); C = Matrix.Translation(p) @ Matrix.Diagonal((ol, ol, ol, 1))
        ip(s, [C @ V(0, 0.014, 0), C @ V(0, -0.020, 0), C @ V(0, -0.034, 0)], 0.0030 * ol, "kordon_koyu", 4, 0.09, n_per=2); B = C @ T(0, -0.076, 0) @ D(12)
        donel(s, [(0.0, -0.034), (0.026, -0.033), (0.030, 0.0), (0.0335, 0.034), (0.0300, 0.033), (0.0265, 0.0), (0.0, -0.028)], 14, "celik", B, keskin=(1, 3, 4)); boru(s, [B @ V(0.031, 0.020, 0), B @ V(0.052, 0.018, 0), B @ V(0.050, -0.016, 0), B @ V(0.029, -0.018, 0)], 0.0030, "demir", 5)
        E.sarkan(s, [C @ V(0, 0.012 - 0.030 * k, 0) for k in range(5)], c)
        askilar(E, c, (0.088, 0.010, -0.018), (0.110, -0.185, -0.018), en=0.036, bolge="hasir_serit", kal=0.0062, boy=0.20)
    E.cikar()


def e_furoshiki():
    E = Esya("furoshiki"); E.yerlestir(); g = E.o; O = V(0.0, -0.085, -0.108)
    f = lambda i, a, r, y: (r * (1 + 0.055 * math.sin(a * 2 + 0.5) + 0.030 * math.sin(a * 5 + y * 22) + 0.018 * math.sin(a * 9 - y * 30)), y + 0.006 * math.sin(a * 3))
    donel(g, catmull([V(0.0, -0.150, 0), V(0.090, -0.142, 0), V(0.158, -0.090, 0), V(0.170, -0.020, 0), V(0.140, 0.050, 0), V(0.080, 0.096, 0), V(0.036, 0.120, 0)], 2) and [(max(0.0, p.x), p.y) for p in catmull([V(0.0, -0.150, 0), V(0.090, -0.142, 0), V(0.158, -0.090, 0), V(0.170, -0.020, 0), V(0.140, 0.050, 0), V(0.080, 0.096, 0), V(0.036, 0.120, 0)], 2)],
          26, "ortu_dalga", Matrix.Translation(O), sy=0.60, rf=f, tt=2)
    for q in range(4):                                        # düğüme toplanan kat çizgileri
        a = math.radians(45 + 90 * q); K = lambda y, r: O + V(math.sin(a) * r, y, math.cos(a) * r * 0.60)
        boru(g, catmull([K(0.112, 0.040), K(0.078, 0.108), K(0.030, 0.152), K(-0.030, 0.166)], 3), [0.0125, 0.0120, 0.0110, 0.0100, 0.0088, 0.0075, 0.0060, 0.0045, 0.0030, 0.0012], "kumas", 6)
    B = Matrix.Translation(O + V(0, 0.128, 0)); donel(g, [(0.0, -0.022), (0.022, -0.018), (0.030, 0.0), (0.022, 0.018), (0.0, 0.022)], 12, "kumas", B @ D(90), sy=0.9)
    for s, e in ((-1, 24), (1, 12)):                          # iki kulak: kıvrık kumaş uçları
        levha(g, lambda u, v, s=s, e=e: B @ D(e * s) @ V(s * (0.014 + 0.118 * u), 0.030 * math.sin(u * 2.6) + (v - 0.5) * (0.030 + 0.080 * math.sin(math.pi * min(1, u * 0.86 + 0.08))), 0.020 * math.sin(v * math.pi) * (1 - u) - 0.010 * u), 7, 5, "ortu_dalga", 0.0036, lambda u, v: (0.1 + u * 0.5, v))
    for c in "mf":                                            # aynı kumaştan çapraz kuşak, önde düğüm
        ol = E.gv[c].olc; k = E.kay[c]; P, N, Mt, i = capraz(E, c, 0.064, "kumas", 1, 0.0048, 0.0034, 5, 0.50, tokali=False, kiv=0.0036, tohum=6, oy=-0.012, egim=(0.130, 0.160)); k.tut(i); Q = Mt @ Matrix.Diagonal((ol, ol, ol, 1))
        donel(k, [(0.0, -0.021), (0.80, -0.018), (1.0, 0.0), (0.80, 0.018), (0.0, 0.021)], 12, "kumas", Q @ T(0, 0, 0.005), sx=0.036, sy=0.015); cy, cg = k.cy, k.cg; k.tut()
        for sx, b, eg in ((-1, 0.105, -0.3), (1, 0.080, 0.15)): serit_as(E, c, Q @ V(sx * 0.010, -0.010, 0.012), b * ol, 0.036 * ol, "ortu_dalga", (1, 0, 0), (eg, -1, 0.14), cy, cg, s1=0.4, tohum=sx + 3, n=4)
    E.cikar()


def e_harita_tupu():
    E = Esya("harita_tupu"); E.yerlestir(); g = E.o; M = egik((0.006, -0.045, -0.066), -0.50); R = 0.050
    donel(g, [(R * 0.98, -0.290), (R, -0.20), (R, 0.0), (R, 0.215)], 18, "deri_ton", M, tt=2)
    donel(g, [(0.0, -0.318), (R * 0.80, -0.316), (R * 1.10, -0.302), (R * 1.12, -0.262), (R * 0.99, -0.258)], 18, "demir", M, keskin=(2, 3)); donel(g, [(R * 0.98, 0.196), (R * 1.12, 0.200), (R * 1.14, 0.226), (R * 1.0, 0.230), (R * 0.90, 0.228), (R * 0.88, 0.170)], 18, lambda i: "karanlik" if i > 3 else "demir", M, keskin=(1, 2, 3), uc1=True, ucb="karanlik")
    for q, (x, z, r, y, b, a) in enumerate(((-0.017, 0.010, 0.0170, 0.128, "parsomen_orta", 4), (0.018, 0.012, 0.0150, 0.095, "kagit", -6), (0.002, -0.020, 0.0165, 0.156, "yelpaze_kagit", 2))):    # içinden çıkan rulolar
        A = M @ T(x, 0.200, z) @ D(a); donel(g, [(r, -0.02), (r, y)], 12, b, A, rf=lambda i, a, rr, yy, r=r: (rr + (0.0022 if a > 3.6 else 0), yy), uc1=True, ucb="rulo_kagit"); halka(g, A @ V(0, y * 0.52, 0), Y_(A), r + 0.0020, 0.0022, "kordon", 10, 4)
    for y in (-0.185, 0.130): kusat(g, M @ T(0, y, 0), daire(R + 0.0010, 18), 0.030, 0.0042, "deri_kayis", bom=0.0006)
    P = M @ T(0, -0.030, -R - 0.0010)                         # ön yüzde yön gülü
    donel(g, [(0.040, 0.0), (0.040, 0.0050), (0.034, 0.0065), (0.0, 0.0065)], 18, lambda i: "pirinc" if i < 2 else "beyaz", eksen(P.translation, -Z_(M)), keskin=(1, 2))
    for q in range(8): yassi(g, P @ T(0, 0, -0.0072) @ D(45 * q), [(-0.0045, 0.0), (0.0045, 0.0), (0.0, 0.031 if q % 2 == 0 else 0.018)], 0.0026, "lake" if q == 0 else "is", (), 0.0008)
    for y in (-0.120, 0.075): serit(g, [M @ V(0, y + 0.030, R + 0.012), M @ V(0, y, R + 0.010), M @ V(0, y - 0.030, R + 0.012)], X_(M), 0.050, 0.016, "deri", dis=V(0, 0, 1))
    sarkan_puskul(E, M @ V(-0.040, 0.214, -0.034), 0.19, 0.0105, "kordon", "puskul", "pirinc", 0.0034)
    for c in "mf": capraz(E, c, 0.046, "deri_kayis", 1, 0.0055, 0.0008, 3, 0.55, "pirinc", oy=-0.030)
    E.cikar()


def e_kus_kafesi():
    E = Esya("kus_kafesi"); E.yerlestir(); g = E.o; M = T(0, -0.060, -0.132); R = 0.112; H0, H1 = -0.150, 0.085; ku = 0.095
    donel(g, [(0.0, H0 - 0.030), (R * 0.95, H0 - 0.028), (R * 1.12, H0 - 0.022), (R * 1.12, H0 - 0.002), (R * 1.02, H0 + 0.004), (0.0, H0 + 0.005)], 20, "cila", M, keskin=(2, 3))
    for k in range(18):                                       # bambu teller kubbede tepede birleşir
        a = 2 * math.pi * k / 18; boru(g, [M @ V(math.sin(a) * r, y, math.cos(a) * r) for r, y in ((R, H0), (R, H1), (R * 0.93, H1 + ku * 0.38), (R * 0.70, H1 + ku * 0.72), (R * 0.36, H1 + ku * 0.94), (0.010, H1 + ku))], 0.0032, "bambu", 4, uc0=False, uc1=False, boy=0.25)
    for y, r in ((H0 + 0.075, R), (H1 - 0.075, R), (H1, R), (H1 + ku * 0.60, R * 0.80)): halka(g, M @ V(0, y, 0), V(0, 1, 0), r, 0.0044, "ahsap_koyu", 24, 5)
    donel(g, [(0.0, H1 + ku - 0.010), (0.022, H1 + ku - 0.004), (0.020, H1 + ku + 0.012), (0.008, H1 + ku + 0.018), (0.0, H1 + ku + 0.020)], 10, "cila", M, keskin=(1, 2)); halka(g, M @ V(0, H1 + ku + 0.034, 0), V(0, 0, 1), 0.0170, 0.0038, "demir", 14, 5)
    sap(g, M @ T(0, H0 + 0.080, 0) @ D(90), -R, R, 0.0050, "ahsap", 6, 2)      # tünek
    # haberci kuş: tünekte, başı yana dönük, göğsü açık, sırtı oyuncu renginde değil doğal
    K = M @ T(0.004, H0 + 0.128, -0.004) @ D(205, 'Y') @ D(-32, 'X')
    donel(g, [(0.0, -0.066), (0.014, -0.060), (0.033, -0.030), (0.038, 0.002), (0.029, 0.034), (0.018, 0.050)], 12, "beyaz", K, sy=0.92, uc1=True); C = M @ T(0.004, H0 + 0.184, -0.026)
    donel(g, [(0.0, -0.026), (0.018, -0.020), (0.0255, 0.0), (0.018, 0.019), (0.0, 0.025)], 12, "beyaz", C); diken(g, C @ V(-0.006, -0.003, -0.024), V(-0.25, -0.25, -1), 0.0058, 0.020, "pirinc", 5)
    for s in (-1, 1):
        donel(g, [(0.0036, 0.0), (0.0, 0.0024)], 6, "karanlik", eksen(C @ V(s * 0.0205, 0.005, -0.013), V(s, 0.1, -0.6)))
        kn = lambda u, v, s=s: K @ V(s * (0.036 + 0.004 * math.sin(math.pi * v)) * (1 - 0.35 * u ** 2), 0.030 - 0.130 * u, (v - 0.5) * 0.052 * (1 - 0.72 * u) - 0.008); levha(g, kn, 5, 3, "kemik", 0.0050)
    levha(g, lambda u, v: K @ V((v - 0.5) * (0.026 + 0.020 * u), -0.050 - 0.070 * u, 0.004), 3, 2, "kemik", 0.0045)
    # yan yemlik ve bağlı mektup ruloları
    A = M @ T(0.0, H0 + 0.028, -R - 0.004); kasa(g, A, dortgen(0.030, 0.016, 0.005), [(-0.020, 0.80, 0.72), (0.014, 1, 1), (0.016, 0.9, 0.86), (0.006, 0.86, 0.80)], "ahsap", kapak=(True, True), keskin=(1, 2)) 
    for s in (-1, 1): rulo(g, M @ T(s * 0.040, H0 - 0.050, -0.040) @ D(90, 'X'), 0.0170, 0.120, "kagit", 10, mu=0.012); halka(g, M @ V(s * 0.040, H0 - 0.050, -0.040), V(0, 0, 1), 0.0190, 0.0028, "kordon", 10, 4)
    yassi(g, T(0, -0.070, -0.012), dortgen(0.086, 0.165, 0.020)[::-1], 0.016, "ahsap_koyu", (), 0.0045)
    for y in (H0 - 0.014, H1 - 0.020): serit(g, [M @ V(-0.080, y, 0.080 if y > 0 else 0.092), M @ V(-0.066, y, 0.116), M @ V(0.066, y, 0.116), M @ V(0.080, y, 0.080 if y > 0 else 0.092)], V(0, 1, 0), 0.026, 0.0045, "deri_kayis", dis=V(0, 0, 1))
    sarkan_puskul(E, M @ V(0.0, H0 - 0.024, -R - 0.004), 0.17, 0.0105, "kordon", "puskul", "pirinc", 0.0032)
    for c in "mf": askilar(E, c, (0.072, 0.075, -0.012), (0.090, -0.200, -0.020), en=0.038, bolge="deri_kayis", kal=0.0070)
    E.cikar()


def e_kunai_yelpaze():
    E = Esya("kunai_yelpaze"); E.yerlestir(); g = E.o; O = T(0, -0.150, -0.030)
    yr = [(math.cos(math.radians(a)) * 0.186, math.sin(math.radians(a)) * 0.186) for a in range(8, 173, 12)]
    yassi(g, O, [(-0.060, -0.040), (0.0, -0.066), (0.060, -0.040)] + yr, 0.020, "deri_ton", (), 0.0045); yassi(g, O @ T(0, 0, -0.0125), [(-0.044, -0.024), (0.0, -0.044), (0.044, -0.024)] + [(math.cos(math.radians(a)) * 0.112, math.sin(math.radians(a)) * 0.112) for a in range(14, 168, 14)], 0.0090, "deri", (), 0.0030)
    for q in range(7):
        a = -66 + 22 * q; A = O @ D(-a) @ T(0, 0.150, -0.0195)
        # her kunainin kendi gözü: bıçağın yarısı görünür
        yassi(g, A, [(0.0, -0.098), (0.0205, -0.022), (0.0150, 0.034), (0.0060, 0.046), (-0.0060, 0.046), (-0.0150, 0.034), (-0.0205, -0.022)], 0.0110, "celik", (), 0.0042, agiz=[1, 1, 0.6, 0, 0, 0.6, 1], tas=0.012)
        boru(g, [A @ V(0, 0.040, 0), A @ V(0, 0.082, 0), A @ V(0, 0.124, 0)], [0.0074, 0.0082, 0.0072], "ito" if q % 2 else "sargi", 7); halka(g, A @ V(0, 0.139, 0), V(0, 0, 1), 0.0152, 0.0036, "demir", 12, 5)
        serit(g, [A @ V(-0.026, -0.036, 0.006), A @ V(-0.020, -0.036, -0.0085), A @ V(0.020, -0.036, -0.0085), A @ V(0.026, -0.036, 0.006)], Y_(A), 0.028, 0.0036, "deri_kayis", dis=V(0, 0, -1))
    donel(g, [(0.036, 0.0), (0.036, 0.0070), (0.026, 0.0110), (0.012, 0.0120), (0.0, 0.0165)], 14, lambda i: "pirinc" if i != 2 else "demir", eksen(O @ V(0, 0.004, -0.0165), V(0, 0, -1)), keskin=(1, 2, 3))
    for a in (20, 90, 160): percin(g, O @ V(math.cos(math.radians(a)) * 0.092, math.sin(math.radians(a)) * 0.092, -0.0165), V(0, 0, -1), 0.0055)
    sarkan_puskul(E, O @ V(0, -0.058, -0.012), 0.17, 0.0115, "kordon", "puskul", "pirinc", 0.0036)
    for c in "mf": kosum(E, c, 0.034, "deri_kayis", plaka=(0.090, -0.055, 0.050))
    E.cikar()


def e_sirt_plakasi():
    E = Esya("sirt_plakasi"); E.yerlestir(); g = E.o
    # üst üste binen beş kavisli lama + ortada omurga dikmesi
    for q, (y, w0, w1, h) in enumerate(((0.085, 0.172, 0.182, 0.118), (0.005, 0.180, 0.172, 0.108), (-0.068, 0.170, 0.156, 0.102), (-0.136, 0.154, 0.138, 0.098), (-0.202, 0.136, 0.104, 0.108))):
        z0 = -0.012 - 0.0052 * (4 - q)
        f = lambda u, v, y=y, w0=w0, w1=w1, h=h, z0=z0, q=q: V((u * 2 - 1) * (w0 + (w1 - w0) * v), y + h * 0.40 - h * v - (0.026 * (1 - abs(u * 2 - 1)) if q == 4 else 0.010 * (1 - (u * 2 - 1) ** 2)) * v, z0 - 0.030 * (1 - (u * 2 - 1) ** 2) - 0.007 * v)
        levha(g, f, 12, 4, "cila", 0.0085, lambda u, v: (u, v)); boru(g, [f(u / 12, 1.0) + V(0, 0, -0.0010) for u in range(13)], 0.0062, "demir", 5)
        for s in (0.09, 0.30, 0.70, 0.91): percin(g, f(s, 0.62) + V(0, 0, -0.004), V((s * 2 - 1) * 0.35, 0, -1), 0.0072)
    for q in range(6):
        y = 0.118 - q * 0.062; A = T(0, y, -0.0835 + 0.0052 * q); yassi(g, A, [(0, 0.036), (0.019, 0.016), (0.015, -0.024), (0, -0.036), (-0.015, -0.024), (-0.019, 0.016)], 0.017, "demir", (), 0.0060); percin(g, A @ V(0, 0.002, -0.0085), V(0, 0, -1), 0.0060)
    yassi(g, T(0, 0.150, -0.036), [(-0.150, 0.0), (-0.110, 0.030), (-0.040, 0.022), (0.040, 0.022), (0.110, 0.030), (0.150, 0.0), (0.110, -0.022), (-0.110, -0.022)], 0.020, "deri", (), 0.0050)
    for c in "mf": kosum(E, c, 0.040, "deri_kayis", plaka=(0.128, 0.0, 0.075))
    E.cikar()


def e_ahsap_kalkan():
    E = Esya("ahsap_kalkan"); E.yerlestir(); g = E.o; M = T(0, -0.060, -0.036) @ D(8); R = 0.232
    cev = [(x * R * (0.90 if abs(y) < 0.6 else 0.90), y * R * 1.08) for x, y in CEM(32)]; en = R * 0.90; n = 7
    for q in range(n):                                        # ayrı ayrı tahtalar, aralarında gerçek derz
        a, b = -en + 2 * en * q / n + 0.0016, -en + 2 * en * (q + 1) / n - 0.0016; P = cokgen_kes(cev, a, b); bz = -0.010 * (1 - ((a + b) / 2 / en) ** 2)
        yassi(g, M, P, 0.017, "ahsap" if q % 2 else "ahsap_koyu", (), 0.0030, z=bz, uv=lambda u, v, q=q: (0.5 + v * 1.9, ((u + en) * 2.2 + q * 0.23) % 0.8 + 0.1))
    yassi(g, M @ T(0, 0, 0.007), [(x * 0.985, y * 0.985) for x, y in cev], 0.006, "karanlik", (), 0.0015)
    boru(g, [M @ V(x * 1.005, y * 1.005, -0.002) for x, y in cev], 0.0125, "demir", 6, kapali=True, boy=0.3)
    for q in range(8): x, y = CEM(8, 1, 0.2)[q]; percin(g, M @ V(x * en * 1.005, y * R * 1.085, -0.0140), V(0, 0, -1), 0.0078)
    # oyuncu renginde boyalı çapraz kuşak ve ortada demir göbek
    for s in (0.090, -0.090): yassi(g, M @ D(-38) @ T(0, s, -0.0205), [(-0.172, -0.016), (0.172, -0.016), (0.172, 0.016), (-0.172, 0.016)], 0.0050, "cila", (), 0.0014)
    for s in (-1, 1): yassi(g, M @ T(0, s * 0.128, -0.021), [(-0.013, -0.070), (0.013, -0.070), (0.013, 0.070), (-0.013, 0.070)], 0.0080, "demir", (), 0.0024); percin(g, M @ V(0, s * 0.172, -0.0250), V(0, 0, -1), 0.0070)
    donel(g, [(0.072, 0.0), (0.072, 0.0060), (0.058, 0.0085), (0.050, 0.0220), (0.030, 0.0380), (0.010, 0.0430), (0.0, 0.0560)], 18, "demir", eksen(M @ V(0, 0, -0.018), V(0, 0, -1)), keskin=(1, 2, 5))
    for k in range(6): x, y = CEM(6, 0.0650, 0.3)[k]; percin(g, M @ V(x, y, -0.0245), V(0, 0, -1), 0.0060)
    yassi(g, T(0, -0.040, -0.011), dortgen(0.070, 0.090, 0.016)[::-1], 0.014, "deri", (), 0.004)
    for c in "mf": capraz(E, c, 0.050, "deri_kayis", 1, 0.0055, 0.0008, 3, 0.55, "demir", oy=-0.030)
    E.cikar()


def e_murekkep_kutusu():
    E = Esya("murekkep_kutusu"); E.yerlestir(); g = E.o; M = T(0.0, -0.075, -0.056) @ D(-7); W2, H2, D2 = 0.150, 0.098, 0.036; Y = dortgen(W2, D2, 0.012)
    kasa(g, M, Y, [(-H2, 0.97, 0.92), (-H2 + 0.008, 1, 1), (H2 - 0.008, 1, 1), (H2, 0.97, 0.92)], "lake", kapak=(True, True), kose=False); kasa(g, M, Y, [(0.0375, 1.0, 1.0), (0.039, 1.025, 1.08), (0.047, 1.025, 1.08), (0.0485, 1.0, 1.0)], "altin", kapak=(True, True), keskin=(1, 2))
    for sx in (-1, 1):
        for sy in (-1, 1): yassi(g, M @ T(sx * (W2 - 0.020), sy * (H2 - 0.018), -D2 - 0.0005), [(sx * 0.022, sy * 0.020), (-sx * 0.022, sy * 0.020), (-sx * 0.006, sy * 0.002), (sx * 0.004, -sy * 0.022), (sx * 0.022, -sy * 0.022)], 0.0050, "altin", (), 0.0014)
    # ön yüzde mürekkep damlasından çıkan üç fırça darbesi
    L = M @ T(-0.018, -0.020, -D2 - 0.0010); donel(g, [(0.0215, 0.0), (0.0200, 0.0030), (0.0, 0.0036)], 16, "beyaz", eksen(L @ V(-0.060, 0.004, 0), V(0, 0, -1)), keskin=(1,))
    for q, (y, b) in enumerate(((0.022, 0.110), (0.0, 0.140), (-0.022, 0.085))): yassi(g, L @ T(-0.028, y, 0), [(0.0, -0.0050), (b * 0.5, -0.0072), (b, 0.0), (b * 0.5, 0.0056), (0.0, 0.0045)], 0.0050, "beyaz", (), 0.0014)
    A = M @ T(W2 + 0.026, -0.010, -0.002); donel(g, [(0.0, -0.092), (0.026, -0.090), (0.0275, -0.030), (0.0265, 0.052), (0.0225, 0.050), (0.0, 0.040)], 12, lambda i: "karanlik" if i == 4 else "bambu", A, keskin=(1, 3)); 
    for y in (-0.070, 0.030): halka(g, A @ V(0, y, 0), Y_(A), 0.0280, 0.0036, "kordon_koyu", 14, 5)
    for q, (x, z, b, a) in enumerate(((-0.010, -0.008, 0.150, 6), (0.011, -0.006, 0.120, -9), (0.0, 0.010, 0.172, -1))):   # kılları yukarı bakan fırçalar
        F = A @ T(x, 0.030, z) @ D(a); sap(g, F, 0.0, b - 0.045, 0.0046, ("bambu", "ahsap_koyu", "lake")[q], 6, 2); donel(g, [(0.0056, b - 0.048), (0.0066, b - 0.036), (0.0100, b - 0.022), (0.0078, b - 0.004), (0.0, b + 0.018)], 8, lambda i: "pirinc" if i == 0 else ("beyaz" if i < 3 else "is"), F, uc0=True)
    rulo(g, M @ T(0, H2 + 0.030, -0.002) @ D(90), 0.0285, 0.225, "parsomen_ortu", 16, mu=0.020)
    for s in (-1, 1): kusat(g, M @ T(s * 0.076, 0.030, -0.001) @ D(90), dortgen(0.134, 0.0385, 0.012), 0.022, 0.0042, "deri_kayis", boy=0.55); toka(g, cerceve(M @ V(s * 0.076, 0.020, -0.0450), V(0, 1, 0)) @ D(180, 'Y'), 0.027, 0.022)
    serit(g, [T(0, -0.040, 0) @ V(0, 0.050, -0.012), V(0, -0.050, -0.010), V(0, -0.110, -0.012)], V(1, 0, 0), 0.180, 0.014, "deri", dis=V(0, 0, 1)) if 0 else yassi(g, T(0, -0.070, -0.012), dortgen(0.095, 0.075, 0.016)[::-1], 0.014, "deri", (), 0.004)
    sarkan_puskul(E, M @ V(-W2 + 0.012, -H2 + 0.004, -D2 + 0.004), 0.18, 0.0110, "kordon", "puskul", "yesim", 0.0034)
    for c in "mf": capraz(E, c, 0.046, "kusak", 1, 0.0050, 0.0030, 4, 0.75, tokali=False, kiv=0.0018, oy=-0.030)
    E.cikar()


def e_kristal_kure():
    E = Esya("kristal_kure"); E.yerlestir(); g = E.o; M = T(0, -0.060, -0.104); W2, H2, D2 = 0.122, 0.128, 0.086; R = 0.074
    for y, h in ((-H2, 0.013), (H2, 0.012)): kasa(g, M @ T(0, y, 0), dortgen(W2, D2, 0.014), [(-h, 0.95, 0.94), (-h + 0.004, 1, 1), (h - 0.004, 1, 1), (h, 0.95, 0.94)], "cila", kapak=(True, True))
    levha(g, lambda u, v: M @ V((u * 2 - 1) * (W2 + 0.006), H2 + 0.022 + 0.040 * (1 - abs(u * 2 - 1) ** 1.7) * (1 - 0.25 * (2 * v - 1) ** 2), (v * 2 - 1) * (D2 + 0.006)), 10, 4, "cila", 0.012, lambda u, v: (u, v)); donel(g, [(0.016, 0.060), (0.020, 0.066), (0.012, 0.074), (0.018, 0.086), (0.0, 0.106)], 10, "altin", M @ T(0, H2, 0), uc0=True, keskin=(1, 2))
    for x in (-1, 1):
        for z in (-1, 1): sap(g, M @ T(x * (W2 - 0.014), 0, z * (D2 - 0.014)), -H2, H2, 0.0085, "ahsap_koyu", 8, 2); yuzuk(g, M @ T(x * (W2 - 0.014), 0, z * (D2 - 0.014)), -H2 + 0.020, -H2 + 0.032, 0.0105, "altin", 8)
    levha(g, lambda u, v: M @ V((u * 2 - 1) * (W2 - 0.012), -H2 + (2 * H2) * v, D2 - 0.012), 1, 1, "ahsap", 0.010)
    # minder, altın halka ve küre
    donel(g, [(0.0, -H2 + 0.004), (0.070, -H2 + 0.012), (0.082, -H2 + 0.030), (0.066, -H2 + 0.050), (0.040, -H2 + 0.050), (0.0, -H2 + 0.030)], 20, "kumas", M, rf=lambda i, a, r, y: (r * (1 + 0.05 * abs(math.sin(a * 4))), y), sy=0.86); halka(g, M @ V(0, -H2 + 0.052, 0), V(0, 1, 0), 0.050, 0.0060, "altin", 20, 5)
    donel(g, [(R * math.sin(math.pi * k / 10), -R * math.cos(math.pi * k / 10)) for k in range(11)], 20, "kristal", M @ T(0, -H2 + 0.052 + R * 0.78, 0), tt=2)
    for s in (-1, 1):                                         # iki yana toplanmış perde
        f = lambda u, v, s=s: M @ V(s * (0.020 + (W2 - 0.032) * min(1.0, 0.25 + abs(v * 1.25 - 0.10) ** 1.2 * 0 + (0.75 if v > 0.52 else 0.75 * (v / 0.52) ** 0.7)) * 0 + s * 0 + s * 0) if 0 else V(s * ((W2 - 0.018) - (0.088 * (1 - min(1, v / 0.55)) ** 1.3 + 0.020 + 0.016 * max(0, v - 0.55)) * (1 - u)), H2 - 0.008 - v * (2 * H2 - 0.030), -D2 + 0.012 - 0.0060 * math.sin(u * 14 + v * 2)), 0) if 0 else M @ V(s * ((W2 - 0.018) - (0.088 * (1 - min(1, v / 0.55)) ** 1.3 + 0.022 + 0.030 * max(0, v - 0.55)) * (1 - u)), H2 - 0.008 - v * (2 * H2 - 0.030), -D2 + 0.012 - 0.0060 * math.sin(u * 14 + v * 2))
        levha(g, f, 8, 9, "kumas", 0.0034, lambda u, v: (v, u)); halka(g, f(0.5, 0.55), V(0, 1, 0), 0.0150, 0.0030, "altin", 10, 4)
    for q in range(5): percin(g, M @ V(-0.080 + 0.040 * q, -H2, -D2 - 0.0005), V(0, 0, -1), 0.0065, "altin")
    for s in (-1, 1): sarkan_puskul(E, M @ V(s * (W2 - 0.004), H2 - 0.004, -D2 - 0.006), 0.15, 0.0100, "kordon", "puskul", "altin", 0.0032)
    for c in "mf": askilar(E, c, (0.078, 0.056, -0.012), (0.100, -0.170, -0.018), en=0.040, bolge="deri_kayis", kal=0.0075)
    E.cikar()


def e_joki_ocak():
    E = Esya("joki_ocak"); E.yerlestir(); g = E.o; M = T(0, -0.060, -0.122); R = 0.106
    donel(g, [(0.0, -0.205), (R * 0.62, -0.200), (R * 0.96, -0.170), (R, -0.140), (R, 0.095), (R * 0.93, 0.130), (R * 0.70, 0.158), (0.0, 0.172)], 22, "cila", M, sy=0.86, keskin=(3, 4))
    for y in (-0.148, -0.030, 0.092): donel(g, [(R * 0.98, y - 0.013), (R * 1.055, y - 0.011), (R * 1.055, y + 0.011), (R * 0.98, y + 0.013)], 22, "demir", M, sy=0.86, uc0=False, keskin=(1, 2))
    for y in (-0.148, -0.030, 0.092):
        for k in range(12):
            a = 2 * math.pi * (k + 0.5) / 12
            if math.cos(a) < 0.35: percin(g, M @ V(math.sin(a) * R * 1.052, y, math.cos(a) * R * 1.052 * 0.86), V(math.sin(a), 0, math.cos(a)), 0.0066, "pirinc")
    # ateş kapağı: kemerli çerçeve, ızgaranın ardında köz ışığı
    F = M @ T(0, -0.090, -R * 0.86 - 0.004); kem = lambda w, h: [(-w, -h), (w, -h), (w, h * 0.30)] + [(math.cos(math.radians(a)) * w, h * 0.30 + math.sin(math.radians(a)) * w * 0.80) for a in range(20, 180, 20)] + [(-w, h * 0.30)]
    yassi(g, F, kem(0.052, 0.042), 0.024, "demir", [kem(0.037, 0.029)], 0.0040); yassi(g, F @ T(0, 0, 0.006), kem(0.040, 0.032), 0.006, "isikli")
    for x in (-0.022, 0.0, 0.022): sap(g, F @ T(x, 0.004, -0.006), -0.036, 0.046, 0.0042, "is", 6, 2)
    for y in (-0.020, 0.014): sap(g, F @ T(-0.058, y, -0.004), -0.009, 0.009, 0.0062, "pirinc", 7, 2)
    for s in (-1, 1):                                         # iki yana açılan kalın bacalar, ağızları genişler
        P = catmull([M @ V(s * 0.052, 0.120, 0.010), M @ V(s * 0.070, 0.190, 0.004), M @ V(s * 0.118, 0.250, -0.010), M @ V(s * 0.150, 0.345, -0.024)], 4); n = len(P); boru(g, P, [0.030 - 0.004 * i / (n - 1) for i in range(n)], "demir", 12, uc0=False, uc1=False)
        A = eksen(P[-1], P[-1] - P[-2]); donel(g, [(0.0255, -0.030), (0.0320, -0.026), (0.0330, 0.0), (0.0420, 0.024), (0.0425, 0.034), (0.0350, 0.034), (0.0240, -0.004)], 14, lambda i: "is" if i > 4 else "pirinc", A, uc1=True, ucb="karanlik", keskin=(1, 3, 4, 5))
        B = eksen(P[5], P[6] - P[4]); donel(g, [(0.0290, -0.009), (0.0345, -0.007), (0.0345, 0.007), (0.0290, 0.009)], 12, "pirinc", B, keskin=(1, 2))
        boru(g, catmull([M @ V(s * R * 0.90, 0.060, -0.030), M @ V(s * (R + 0.034), 0.050, -0.036), M @ V(s * (R + 0.040), -0.040, -0.036), M @ V(s * (R + 0.032), -0.110, -0.034), M @ V(s * R * 0.92, -0.122, -0.030)], 3), 0.0105, "pirinc", 8)
    # basınç vanası + gösterge
    A = M @ T(0.0, 0.040, -R * 0.86); sap(g, eksen(A.translation, V(0, 0, -1)), -0.01, 0.040, 0.0080, "demir", 8, 2); halka(g, A @ V(0, 0, -0.038), V(0, 0, -1), 0.034, 0.0050, "kordon", 18, 6)
    for a in (0, 60, 120): sap(g, A @ T(0, 0, -0.038) @ D(a), -0.034, 0.034, 0.0036, "demir", 5, 2)
    donel(g, [(0.022, 0.0), (0.022, 0.012), (0.0175, 0.014), (0.0, 0.014)], 14, lambda i: "pirinc" if i < 2 else "beyaz", eksen(M @ V(0.058, 0.034, -R * 0.68), V(0.55, 0, -1)), keskin=(1, 2))
    yassi(g, T(0, -0.060, -0.013), dortgen(0.094, 0.150, 0.022)[::-1], 0.018, "deri", (), 0.005)
    for c in "mf": askilar(E, c, (0.080, 0.075, -0.014), (0.100, -0.205, -0.018), en=0.046, bolge="deri_kayis", kal=0.0085, tokab="demir")
    E.cikar()


def _fileli(g, M, prof, seg, r, bolge, nk=8, yy=(), boy=0.09):
    """Kabı saran ip ağı: boyuna ipler + çemberler, profile oturur"""
    Y = [p[1] for p in prof]; R = [p[0] for p in prof]; ra = lambda y: float(np.interp(y, Y, R)) + r * 0.7
    for k in range(nk):
        a = 2 * math.pi * (k + 0.5) / nk; boru(g, [M @ V(math.sin(a) * ra(y), y, math.cos(a) * ra(y)) for y in np.linspace(yy[0], yy[-1], 9)], r, bolge, 5, uc0=False, uc1=False, boy=boy)
    for y in yy: boru(g, [M @ V(math.sin(a) * ra(y), y, math.cos(a) * ra(y)) for a in [2 * math.pi * q / 20 for q in range(20)]], r * 1.15, bolge, 5, kapali=True, boy=boy)


def e_kohaku():
    E = Esya("kohaku"); E.yerlestir(); g = E.o; M = eksen(V(0, -0.095, -0.152), V(0.05, 1, -0.05))
    PR = [(p.x, p.y) for p in catmull([V(0.050, -0.190, 0), V(0.100, -0.168, 0), V(0.136, -0.090, 0), V(0.140, -0.010, 0), V(0.112, 0.068, 0), V(0.074, 0.104, 0), V(0.066, 0.132, 0)], 2)]
    donel(g, [(0.0, -0.188)] + PR, 24, lambda i: "comlek", M, rf=lambda i, a, r, y: (r * (1 + 0.010 * math.sin(a * 2 + y * 15)), y), tt=1)
    ra = lambda y: float(np.interp(y, [p[1] for p in PR], [p[0] for p in PR]))
    # karnında üç yanda kehribar pencere: küpün içindeki ışık görünür
    for k in range(5):
        a = math.radians(180 + 72 * k); rr = ra(-0.045); n = V(math.sin(a), 0, math.cos(a)); A = cerceve(M @ (n * (rr - 0.004) + V(0, -0.045, 0)), Y_(M), -(M.to_3x3() @ n) * -1)
        q = [(p.x, p.y) for p in catmull([V(0, 0.050, 0), V(0.026, 0.014, 0), V(0.022, -0.026, 0), V(0, -0.044, 0), V(-0.022, -0.026, 0), V(-0.026, 0.014, 0)], 3, closed=True)]; yassi(g, A, q, 0.016, "demir", [[(x * 0.76, y * 0.80) for x, y in q]], 0.0036); yassi(g, A @ T(0, 0, -0.001), [(x * 0.82, y * 0.86) for x, y in q], 0.012, "kehribar", (), 0.0040)
    donel(g, [(0.066, 0.122), (0.082, 0.126), (0.086, 0.140), (0.076, 0.148), (0.060, 0.148)], 20, "demir", M, keskin=(1, 2)); donel(g, [(0.070, 0.146), (0.074, 0.152), (0.060, 0.178), (0.026, 0.190), (0.022, 0.198), (0.030, 0.212), (0.018, 0.226), (0.0, 0.228)], 18, "cila", M, uc0=True, keskin=(1, 4))
    for q in (0, 1, 2): halka(g, M @ V(0, 0.106 + q * 0.010, 0), Y_(M), 0.0745 - q * 0.002, 0.0056, "halat", 18, 5, boy=0.11)
    for a in (155, 205): ip(g, [M @ V(math.sin(math.radians(a)) * r, y, math.cos(math.radians(a)) * r) for r, y in ((0.078, 0.114), (0.090, 0.150), (0.060, 0.190), (0.026, 0.202))], 0.0048, "halat", 5, 0.11)
    A = cerceve(M @ V(0, 0.082, -0.106), Y_(M) + V(0, 0, -0.75)); yassi(g, A, [(-0.017, -0.040), (0.017, -0.040), (0.017, 0.032), (-0.017, 0.032)], 0.0030, "etiket", (), 0.0008, uv=lambda u, v: (0.5 - v * 11, 0.5 + u * 24))
    for y in (-0.110, 0.020): kusat(g, M @ T(0, y, 0), daire(ra(y) + 0.002, 24), 0.026, 0.0046, "deri_kayis", bom=0.0006)
    yassi(g, T(0, -0.085, -0.012), dortgen(0.088, 0.130, 0.020)[::-1], 0.016, "deri", (), 0.0045)
    sarkan_puskul(E, M @ V(0.030, 0.106, -0.080), 0.19, 0.0125, "kordon", "puskul", "kehribar", 0.0038)
    for c in "mf": askilar(E, c, (0.074, 0.040, -0.014), (0.096, -0.190, -0.020), en=0.042, bolge="deri_kayis", kal=0.0078)
    E.cikar()


def e_benihisago():
    E = Esya("benihisago"); E.yerlestir(); g = E.o; M = egik((0.022, -0.070, -0.100), -0.46)
    PR = [(max(p.x, 0), p.y) for p in catmull([V(0.0, -0.255, 0), V(0.060, -0.244, 0), V(0.092, -0.190, 0), V(0.090, -0.120, 0), V(0.058, -0.050, 0), V(0.041, 0.010, 0), V(0.050, 0.064, 0), V(0.053, 0.108, 0), V(0.036, 0.158, 0), V(0.021, 0.196, 0), V(0.018, 0.232, 0)], 2)]
    donel(g, PR, 24, "lake", M, rf=lambda i, a, r, y: (r * (1 - 0.045 * (1 - abs(math.sin(a * 4))) ** 2 * max(0, min(1, (-y - 0.02) * 9))), y), tt=2)
    # altın yaprak kakma: karında aşağı bakan alev yaprakları
    ra = lambda y: float(np.interp(y, [p[1] for p in PR], [p[0] for p in PR]))
    for k in range(8):
        a = math.radians(45 * k + 22); f = lambda u, v, a=a: M @ V(math.sin(a + (u - 0.5) * 0.44 * math.sin(math.pi * min(1, v * 0.8 + 0.12))) * (ra(-0.100 - 0.095 * v) + 0.0016), -0.100 - 0.095 * v, math.cos(a + (u - 0.5) * 0.44 * math.sin(math.pi * min(1, v * 0.8 + 0.12))) * (ra(-0.100 - 0.095 * v) + 0.0016)); levha(g, f, 2, 5, "altin", 0.0034, lambda u, v: (v, u))
    for y in (-0.088, 0.128): halka(g, M @ V(0, y, 0), Y_(M), ra(y) + 0.0010, 0.0046, "altin", 20, 5)
    donel(g, [(0.0200, 0.224), (0.0250, 0.228), (0.0250, 0.242), (0.0150, 0.248), (0.0170, 0.262), (0.0100, 0.276), (0.0, 0.278)], 12, "altin", M, uc0=True, keskin=(1, 2, 3))
    for q in range(4): halka(g, M @ V(0, -0.008 + q * 0.0095, 0), Y_(M), 0.0465, 0.0058, "kordon_koyu", 16, 5, boy=0.09)
    ilmek(g, M, 0.090, 0.0560, 0.0560, 0.050, 0.030, ped=0.050); kusat(g, M @ T(0, -0.152, 0), daire(0.0965, 22), 0.034, 0.0045, "deri_kayis", bom=0.0006)
    # bele kadar inen geniş bez: kabağın karnını arkadan tutar (oyuncu rengi)
    serit(g, [M @ V(0, -0.115, 0.088), M @ V(0, -0.155, 0.092), M @ V(0, -0.200, 0.084)], X_(M), 0.090, 0.012, "kumas", dis=V(0, 0, 1))
    sarkan_puskul(E, M @ V(0.020, -0.004, -0.046), 0.24, 0.0135, "kordon_koyu", "puskul", "altin", 0.0042, kat=2)
    for c in "mf": capraz(E, c, 0.060, "kumas", 1, 0.0050, 0.0034, 5, 0.50, tokali=False, kiv=0.0034, tohum=4, oy=-0.020)
    E.cikar()


def e_kokinjo():
    E = Esya("kokinjo"); E.yerlestir(); g = E.o; M = T(0, -0.070, -0.042) @ D(-18)
    # iki boynuzlu ahşap makaraya sekiz çizerek sarılı altın ip
    for s in (-1, 1):
        B = M @ T(0, s * 0.150, 0); boru(g, catmull([B @ V(-0.105, s * 0.060, -0.004), B @ V(-0.066, s * 0.010, 0), B @ V(0, 0, 0), B @ V(0.066, s * 0.010, 0), B @ V(0.105, s * 0.060, -0.004)], 4), [0.0090 + 0.0060 * math.sin(math.pi * i / 16) for i in range(17)], "ahsap_koyu", 8)
        for x in (-0.105, 0.105): donel(g, [(0.0086, -0.010), (0.0120, -0.006), (0.0120, 0.006), (0.0, 0.016)], 8, "altin", eksen(B @ V(x, s * 0.060, -0.004), M.to_3x3() @ V(x * 2, s, 0)), uc0=True, keskin=(1, 2))
    sap(g, M, -0.150, 0.150, 0.0130, "ahsap_koyu", 8, 3)
    for q in range(9):                                        # her tur bir öncekinin üstünde kayar
        d = (q - 4) * 0.0105; zz = 0.017 + 0.0030 * (4 - abs(q - 4)); P = []
        for k in range(24):
            t = 2 * math.pi * k / 24; P.append(M @ V(math.sin(2 * t) * 0.058 + d * math.cos(t), math.cos(t) * (0.142 - abs(d) * 0.25), -zz * (1 if math.sin(t) > 0 else -0.55) * (0.4 + 0.6 * abs(math.sin(t))) - 0.004))
        boru(g, P, 0.0060, "altin", 6, kapali=True, boy=0.075)
    for q in range(5): boru(g, [M @ V(math.sin(t) * 0.036, (q - 2) * 0.0115, math.cos(t) * 0.031 - 0.006) for t in [2 * math.pi * k / 14 for k in range(14)]], 0.0060, "altin", 6, kapali=True, boy=0.075)
    # iki ucunda ağırlık: sarkar
    for c in "mf":
        ol = E.gv[c].olc
        for x, b in ((-0.030, 0.150), (0.026, 0.205)):
            C = E.yer[c] @ M @ V(x, -0.020, -0.034); s = Ag("u"); d = V(0, -b * ol, -0.006); ip(s, [C + V(0, 0.010, 0), C + d * 0.35, C + d * 0.70, C + d], 0.0055 * ol, "altin", 6, 0.075, n_per=2)
            donel(s, [(0.0080, 0.004), (0.0140, 0.0), (0.0170, -0.022), (0.0100, -0.034), (0.0130, -0.040), (0.0, -0.066)], 6, "altin", Matrix.Translation(C + d) @ Matrix.Diagonal((ol, ol, ol, 1)), uc0=True, keskin=(1, 2, 3)); E.sarkan(s, [C + V(0, 0.008, 0)] + [C + d * (k / 4) * 1.3 for k in range(1, 5)], c)
        capraz(E, c, 0.044, "kordon", -1, 0.0052, 0.0030, 4, 0.09, tokali=False, oy=-0.030)
    yassi(g, T(0, -0.070, -0.011), [(-0.052, 0.120), (0.052, 0.120), (0.075, 0.0), (0.052, -0.120), (-0.052, -0.120), (-0.075, 0.0)], 0.014, "deri_ton", (), 0.0042)
    E.cikar()


def e_nuno_maki():
    E = Esya("nuno_maki"); E.yerlestir(); g = E.o
    # beli dolanan iki ince top kumaş; biri çözülmeye hazır, ucu sallanır
    for q, (y, z, r, L, b, ac) in enumerate(((-0.205, -0.062, 0.046, 0.190, "beyaz", 4), (-0.118, -0.052, 0.037, 0.165, "kumas", -3))):
        M = T(0, y, z) @ D(90 + ac); kat = lambda i, a, rr, yy, r=r: (rr + (0.0055 if 2.2 < a < 5.2 else 0.0) + 0.0016 * math.sin(a * 4 + yy * 30), yy)
        donel(g, [(r, -L), (r * 1.02, -L * 0.33), (r * 1.02, L * 0.33), (r, L)], 18, b, M, rf=kat, tt=2, uc0=True, uc1=True, ucb="rulo_kagit")
        for s in (-1, 1): donel(g, [(r * 0.34, s * (L - 0.004)), (r * 0.36, s * (L + 0.014)), (r * 0.56, s * (L + 0.018)), (r * 0.50, s * (L + 0.032)), (0.0, s * (L + 0.036))], 10, "ahsap_koyu", M, keskin=(1, 2, 3)); kusat(g, M @ T(0, s * L * 0.52, 0), [(math.sin(t) * (kat(0, t, r, 0)[0] + 0.0012), math.cos(t) * (kat(0, t, r, 0)[0] + 0.0012)) for t in [2 * math.pi * k / 20 for k in range(20)]], 0.030, 0.0034, "kordon_koyu", boy=0.09)
    for s in (-1, 1): serit(g, [V(s * 0.094, -0.050, -0.012), V(s * 0.094, -0.100, -0.012), V(s * 0.097, -0.180, -0.012), V(s * 0.097, -0.250, -0.014)], V(1, 0, 0), 0.034, 0.0060, "deri_kayis", dis=V(0, 0, -1))
    for c in "mf":
        ol = E.gv[c].olc; Y = E.yer[c]; serit_as(E, c, Y @ V(0.075, -0.244, -0.088), 0.46 * ol, 0.105 * ol, "beyaz", (1, 0, 0), (0.05, -1, -0.10), catal=0.18, s0=0.02, s1=0.98, tohum=2, n=8, dal=0.012); serit_as(E, c, Y @ V(-0.090, -0.150, -0.078), 0.22 * ol, 0.060 * ol, "kumas", (1, 0, 0), (-0.10, -1, -0.12), catal=0.30, s1=0.8, tohum=5, n=5, dal=0.008)
        P, N, Mt, i = capraz(E, c, 0.058, "beyaz", 1, 0.0046, 0.0030, 5, 0.22, tokali=False, kiv=0.0034, tohum=8, oy=-0.020); capraz(E, c, 0.030, "kumas", -1, 0.0100, 0.0020, 3, 0.50, tokali=False, kiv=0.0016, oy=-0.050, egim=(0.105, 0.175))
    E.cikar()


def e_kukla_bohca():
    E = Esya("kukla_bohca"); E.yerlestir(); g = E.o; M = eksen(V(0.0, -0.075, -0.128), V(-0.20, 1, -0.03))
    f = lambda i, a, r, y: (r * (1 + 0.07 * math.cos(2 * a) + 0.028 * math.sin(a * 3 + y * 16) + 0.014 * math.sin(a * 7 - y * 40)), y)
    PR = [(max(p.x, 0), p.y) for p in catmull([V(0.0, -0.345, 0), V(0.052, -0.330, 0), V(0.088, -0.250, 0), V(0.104, -0.130, 0), V(0.128, 0.010, 0), V(0.132, 0.090, 0), V(0.092, 0.165, 0), V(0.068, 0.200, 0)], 2)]; donel(g, PR, 22, "sargi", M, sy=0.78, rf=f, tt=2)
    ra = lambda y: float(np.interp(y, [p[1] for p in PR], [p[0] for p in PR]))
    # sargıdan dışarı taşan kukla: boyun mafsalı, yarısı sarılı yüz, saç demeti
    donel(g, [(0.030, 0.190), (0.034, 0.202), (0.022, 0.212), (0.030, 0.224), (0.020, 0.236)], 10, "ahsap_koyu", M, keskin=(1, 2, 3)); H = M @ T(0, 0.300, -0.002)
    donel(g, [(0.0, -0.074), (0.024, -0.066), (0.046, -0.034), (0.055, 0.008), (0.050, 0.044), (0.028, 0.068), (0.0, 0.076)], 16, "ahsap", H, sy=1.05, tt=1)
    for s in (-1, 1):
        A = eksen(H @ V(s * 0.021, 0.008, -0.0535), Z_(H) * -1 + X_(H) * s * 0.30); donel(g, [(0.0128, -0.004), (0.0128, 0.0030), (0.0088, 0.0036), (0.0, 0.0018)], 12, lambda i: "ahsap_koyu" if i < 2 else "karanlik", A, keskin=(1,)); donel(g, [(0.0042, 0.0020), (0.0, 0.0046)], 8, "lake", A)
        boru(g, [H @ V(s * 0.013, -0.024, -0.0490), H @ V(s * 0.012, -0.062, -0.0300)], 0.0016, "karanlik", 4)      # oynar çene çizgisi
    levha(g, lambda u, v: H @ V(math.sin((u - 0.5) * 5.6) * (0.0585 - 0.004 * v), 0.052 - 0.030 * v + 0.016 * (u - 0.5), -math.cos((u - 0.5) * 5.6) * (0.0605 - 0.004 * v)), 14, 2, "sargi", 0.0036, lambda u, v: (u, v))
    for k in range(9): a = 2 * math.pi * k / 9; boru(g, catmull([H @ V(math.sin(a) * 0.012, 0.070, math.cos(a) * 0.012), H @ V(math.sin(a) * 0.018, 0.100, math.cos(a) * 0.018), H @ V(math.sin(a) * 0.036, 0.142 - 0.014 * (k % 3), math.cos(a) * 0.036)], 2), [0.0085, 0.0095, 0.0090, 0.0060, 0.0008], "is", 5)
    halka(g, H @ V(0, 0.084, 0), Y_(H), 0.0165, 0.0050, "kordon", 12, 5)
    for y in (-0.225, -0.075, 0.075): kusat(g, M @ T(0, y, 0), [(math.sin(a) * f(0, a, ra(y), y)[0] * 1.0, math.cos(a) * f(0, a, ra(y), y)[0] * 0.78) for a in [2 * math.pi * k / 24 for k in range(24)]], 0.028, 0.0046, "deri_kayis", bom=0.0006)
    for s in (-1, 1): ip(g, [M @ V(s * 0.066, 0.075, -0.088), M @ V(-s * 0.020, 0.0, -0.106), M @ V(s * 0.052, -0.075, -0.080), M @ V(-s * 0.020, -0.150, -0.086), M @ V(s * 0.036, -0.225, -0.066)], 0.0056, "kordon", 5, 0.09)
    # ip tutacağı: sırtına iliştirilmiş ahşap artı
    A = M @ T(0.0, 0.010, -0.124) @ D(38); kutu(g, A, 0.150, 0.019, 0.013, "ahsap_koyu", 0.004); kutu(g, A @ T(0.018, 0, -0.012), 0.019, 0.112, 0.013, "ahsap_koyu", 0.004); percin(g, A @ V(0.018, 0, -0.0190), Z_(A) * -1, 0.0070)
    for c in "mf":                                            # sargıdan sarkan mafsallı ahşap kol
        ol = E.gv[c].olc; B = E.yer[c] @ (M @ T(0.128, 0.030, -0.020)); s = Ag("k"); p = B.translation; C = Matrix.Translation(p) @ Matrix.Diagonal((ol, ol, ol, 1))
        donel(s, [(0.0, 0.020), (0.018, 0.012), (0.020, 0.0), (0.012, -0.014), (0.0, -0.018)], 10, "ahsap_koyu", C); donel(s, [(0.010, -0.012), (0.0165, -0.024), (0.0145, -0.090), (0.0090, -0.104)], 9, "ahsap", C, uc0=True, uc1=True); donel(s, [(0.0, -0.098), (0.013, -0.106), (0.013, -0.118), (0.0, -0.126)], 9, "ahsap_koyu", C)
        donel(s, [(0.0090, -0.122), (0.0150, -0.134), (0.0105, -0.200), (0.0080, -0.208)], 9, "ahsap", C, uc0=True, uc1=True); kutu(s, C @ T(0, -0.228, 0), 0.034, 0.036, 0.015, "ahsap", 0.005)
        for q in range(4): x = -0.0125 + q * 0.0083; boru(s, [C @ V(x, -0.244, 0), C @ V(x * 1.15, -0.266, -0.004), C @ V(x * 1.2, -0.284 + 0.006 * (q in (0, 3)), 0.002)], [0.0042, 0.0040, 0.0028], "ahsap", 5)
        boru(s, [C @ V(-0.016, -0.226, 0), C @ V(-0.030, -0.240, -0.004), C @ V(-0.030, -0.256, -0.002)], [0.0046, 0.0042, 0.0030], "ahsap", 5); E.sarkan(s, [C @ V(0, -0.056 * k, 0) for k in range(6)], c)
        askilar(E, c, (0.080, 0.070, -0.020), (0.092, -0.215, -0.030), en=0.044, bolge="deri_kayis", kal=0.0080)
    yassi(g, T(0, -0.070, -0.014), dortgen(0.092, 0.170, 0.024)[::-1], 0.020, "deri", (), 0.005)
    E.cikar()


if __name__ == "__main__": uret(globals())
