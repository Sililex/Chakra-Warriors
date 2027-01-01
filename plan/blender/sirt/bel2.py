"""Bele takılanlar, ikinci grup. Hepsi ÖZGÜN biçim. blender -b --python bel2.py -- <tür>..."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sirt_ek import *


def _her(ad, f):
    """iki gövde için aynı kurulum: f(E, c, g, ol)"""
    E = Esya(ad)
    for c in "mf": f(E, c, E.belk[c], E.gv[c].olc)
    E.cikar()


def salla(K, M):
    """kemerdeki yere asılı, kendi başına sallanan ağ"""
    s = Ag("s"); s.cy, s.cg = K.cy, K.cg; return s


def bel_zinciri(K, a0, a1, sark=0.0, dis=0.007, r=0.0030, L=0.0120, bolge="demir", dy=0.0, n=None):
    """Kemer boyunca giden, ortası sarkan zincir"""
    n = n or max(3, int(abs(a1 - a0) * 5.2)); Q = []
    for k in range(n + 1):
        t = k / n; P, N, u, i = K.nokta(a0 + (a1 - a0) * t); Q.append((P + N * (K.kal + dis * K.ol) + u * (dy - sark * math.sin(math.pi * t)) * K.ol + N * sark * 0.25 * math.sin(math.pi * t) * K.ol, i))
    for (p, i), (q, _) in zip(Q, Q[1:]): K.tut(i); zincir(K.g, [p, q], r * K.ol, L * K.ol, bolge)
    K.birak(); return Q[0][0], Q[-1][0]


def kama_biri(g, M, boy=0.25, sap_b="ahsap_koyu", agiz=1, sargi="sargi"):
    """Kısa orak: yerel +Y baş, bıçak +X yönüne kıvrılır (agiz işareti)"""
    sap(g, M, -boy, 0.030, (0.0105, 0.0115), sap_b, 8, 5, yassi=(0.85, 1.15)); sap(g, M, -boy + 0.020, -boy * 0.42, 0.0128, sargi, 8, 4, boy=0.16, yassi=(0.85, 1.12))
    for y in (-boy * 0.40, -0.020): yuzuk(g, M, y - 0.005, y + 0.005, 0.0138, "pirinc", 9)
    donel(g, [(0.0100, -boy + 0.004), (0.0155, -boy), (0.0150, -boy - 0.012), (0.0, -boy - 0.017)], 8, "demir", M, uc0=True, keskin=(1, 2))
    kutu(g, M @ T(0, 0.016, 0), 0.034, 0.026, 0.022, "demir", 0.005)
    yol = catmull([M @ V(agiz * 0.012, 0.018, 0), M @ V(agiz * 0.058, 0.030, 0), M @ V(agiz * 0.108, 0.014, 0), M @ V(agiz * 0.140, -0.034, 0)], 4)
    namlu(g, yol, M.to_3x3() @ V(-agiz * 0.35, -1, 0), lambda u: 0.0090 * (1 - 0.75 * u), lambda u: 0.0215 * (1 - u ** 2.2 * 0.96), lambda u: 0.0034 * (1 - 0.6 * u))


def e_kusarigama_bel():
    def f(E, c, g, ol):
        K = Kemer(E, c, 0.036, 0.0055, "deri_kayis", 0.050, 0.55, 2, 0.0010, metal="demir")
        M = K.yer(1.42, -0.004, 0.24, pay=0.004) @ T(0, 0.010, -0.022) @ D(-6); kama_biri(g, M, 0.245, "ahsap_koyu", -1)
        for y in (-0.050, -0.150): kusat(g, M @ T(0, y, 0), dortgen(0.0175, 0.0165, 0.008), 0.026, 0.0038, "deri", boy=None); serit(g, [M @ V(0, y + 0.020, 0.0150), M @ V(0, y - 0.020, 0.0150)], X_(M), 0.034, 0.012, "deri", dis=V(-1, 0, 0) @ Matrix.Identity(3) if 0 else -Z_(M) * -1)
        K.birak(); K.halkala(1.42, 0.030)
        # sapın dibinden kalkan zincir arkayı dolanıp sağ kalçada ağırlıkla biter
        for q, s in enumerate((0.030, 0.062)): bel_zinciri(K, 1.05 - q * 0.10, -1.05 + q * 0.12, s, 0.009, 0.0029, 0.0112, "demir")
        M = K.yer(-1.18, -0.010, 0.20); s = salla(K, M); K.birak(); zincir(s, [M @ V(0, 0.0, -0.010), M @ V(0, -0.062, -0.016), M @ V(0, -0.120, -0.018)], 0.0029 * ol, 0.0112 * ol, "demir")
        donel(s, [(0.0065, -0.118), (0.0120, -0.124), (0.0190, -0.150), (0.0200, -0.166), (0.0130, -0.184), (0.0, -0.188)], 6, "demir", M @ T(0, 0, -0.018), uc0=True, keskin=(1, 2, 3, 4)); E.sarkan(s, [M @ V(0, -0.046 * k, -0.012 - 0.0015 * k) for k in range(5)], c, bel=True)
        K.halkala(-1.18, 0.024); K.halkala(0.0, 0.020)
    _her("kusarigama_bel", f)


def e_kurbaga_cuzdan():
    def f(E, c, g, ol):
        K = Kemer(E, c, 0.030, 0.0050, "deri_ton", 0.052, 0.42, 2, 0.0010, metal="pirinc")
        A = K.yer(1.18, -0.012, 0.17); s = salla(K, A); K.birak(); B = A @ T(0, -0.098, -0.046)
        # tombul kurbağa kese: kilitli ağız, düğme gözler, yama göbek
        rf = lambda i, a, r, y: (r * (1 + 0.035 * math.sin(a * 2) + 0.020 * math.sin(a * 6 + y * 60) * (1 if y < 0.01 else 0.2)), y)
        donel(s, [(0.0, -0.058), (0.030, -0.055), (0.053, -0.034), (0.058, -0.008), (0.051, 0.018), (0.043, 0.030)], 20, "yesim", B, sy=0.74, rf=rf); donel(s, [(0.040, 0.034), (0.050, 0.044), (0.044, 0.060), (0.026, 0.071), (0.0, 0.074)], 20, "yesim", B, sy=0.72, rf=rf)
        boru(s, [B @ V(math.sin(t) * 0.0475, 0.0325, math.cos(t) * 0.0350) for t in [2 * math.pi * k / 20 for k in range(20)]], 0.0042, "altin", 5, kapali=True)
        for sx in (-1, 1):
            donel(s, [(0.0, -0.013), (0.0125, -0.007), (0.0150, 0.002), (0.0110, 0.011), (0.0, 0.014)], 12, "yesim", B @ T(sx * 0.024, 0.071, -0.010)); G = eksen(B @ V(sx * 0.026, 0.074, -0.0230), -Z_(B) + X_(B) * sx * 0.25)
            donel(s, [(0.0098, 0.0), (0.0098, 0.0028), (0.0, 0.0034)], 12, "beyaz", G, keskin=(1,)); yassi(s, cerceve(G.translation + Y_(G) * 0.0042 * ol, Y_(B), Y_(G)) @ Matrix.Diagonal((ol, ol, ol, 1)) if 0 else Matrix.Translation(Y_(G).normalized() * 0.0040 * ol) @ cerceve(G.translation, Y_(B), Y_(G)) @ Matrix.Diagonal((ol, ol, ol, 1)), [(-0.0070, -0.0018), (0.0070, -0.0018), (0.0070, 0.0018), (-0.0070, 0.0018)], 0.0022, "karanlik", (), 0.0005)
            boru(s, catmull([B @ V(sx * 0.046, -0.022, -0.022), B @ V(sx * 0.062, -0.040, -0.030), B @ V(sx * 0.050, -0.056, -0.040)], 3), [0.0105, 0.0110, 0.0108, 0.0100, 0.0090, 0.0078, 0.0060], "yesim", 7)
            donel(s, [(0.0056, -0.003), (0.0062, 0.003), (0.0, 0.0056)], 8, "altin", B @ T(sx * 0.0065, 0.0365, -0.0385) @ D(sx * -24))
        levha(s, lambda u, v: B @ V(math.sin((u - 0.5) * 1.5) * 0.0565 * (1 - 0.35 * (2 * v - 1) ** 2), 0.016 - 0.058 * v, -math.cos((u - 0.5) * 1.5) * (0.0445 - 0.010 * max(0, v - 0.45) * 1.8)), 6, 5, "beyaz", 0.0030)
        halka(s, B @ V(0, 0.080, 0.004), X_(B), 0.0085, 0.0024, "altin", 10, 4)
        for sx in (-1, 1): ip(s, [A @ V(sx * 0.010, 0.010, -0.004), A @ V(sx * 0.007, -0.008, -0.026), B @ V(0.0, 0.088, 0.004)], 0.0030, "kordon", 4, 0.09, n_per=2)
        E.sarkan(s, [A @ V(0, 0.004, -0.010)] + [A @ V(0, -0.040 * k, -0.034 - 0.004 * k) for k in range(1, 5)], c, bel=True); K.halkala(1.18, 0.034, bolge="deri_ton")
        for a, b in ((1.62, 0.10), (0.86, 0.075)): M = K.yer(a, -0.014, 0.12); kd = (K.cy, K.cg); K.birak(); puskul_as(E, c, M @ V(0, 0, -0.008), b, 0.0080, "kordon", "puskul", "altin", 0.0028, *kd, bel=True)
        M = K.yer(-1.25, -0.006, 0.12); kese(g, M, 0.082, 0.078, 0.036, "deri_ton", "deri_ton", 0.5, metal="altin"); K.birak(); K.halkala(-1.02, 0.016); K.halkala(-1.48, 0.016)
    _her("kurbaga_cuzdan", f)


def e_flut_kemer():
    def f(E, c, g, ol):
        K = Kemer(E, c, 0.054, 0.0048, "kumas", 0.052, 0.60, 4, 0.0030, tokali=False)
        # kuşağa sokulu uzun bambu flüt: sol arkadan yukarı bakar
        M = K.yer(1.06, 0.0, 0.10, pay=0.002) @ T(0, -0.010, -0.019) @ D(28); L = 0.235
        donel(g, [(0.0115, -L), (0.0130, -L + 0.004), (0.0122, -0.10), (0.0126, 0.02), (0.0122, 0.12), (0.0130, L - 0.004), (0.0115, L)], 12, "bambu", M, uc0=True, uc1=True, ucb="karanlik", keskin=(1, 5), tt=1)
        for y, b in ((-L + 0.018, "lake"), (-0.120, "kordon"), (-0.030, "kordon"), (0.070, "kordon"), (0.150, "kordon"), (L - 0.018, "lake")):
            if b == "lake": yuzuk(g, M, y - 0.011, y + 0.011, 0.0138, "lake", 12, 0.05)
            else:
                for q in (-1, 0, 1): halka(g, M @ V(0, y + q * 0.0038, 0), Y_(M), 0.0128, 0.0021, b, 11, 4, boy=0.09)
        for y in (0.178, 0.115, 0.095, 0.045, 0.022, 0.0, -0.060): donel(g, [(0.0040, 0.0), (0.0032, 0.0007), (0.0, 0.0008)], 8, "karanlik", eksen(M @ V(0, y, -0.0124), -Z_(M)))
        for a in (0.90, 1.24): K.halkala(a, 0.020, bolge="kordon_koyu", kal=0.0030, pay=0.024)
        kd = (K.cy, K.cg); K.birak(); puskul_as(E, c, M @ V(0.006, L - 0.030, -0.012), 0.19, 0.0110, "kordon", "puskul", "yesim", 0.0034, *kd, bel=True, kat=2)
        # önde düğüm ve iki uç
        N = K.yer(math.pi - 0.35, 0.0, 0.0); kd = (K.cy, K.cg); donel(g, [(0.0, -0.024), (0.8, -0.020), (1.0, 0.0), (0.8, 0.020), (0.0, 0.024)], 12, "kumas", N @ T(0, 0, -0.008), sx=0.022, sy=0.014); K.birak()
        for sx, b, eg in ((-1, 0.20, -0.12), (1, 0.15, 0.14)): serit_as(E, c, N @ V(sx * 0.008, -0.012, -0.013), b * ol, 0.042 * ol, "kumas", X_(N), (eg, -1, 0), *kd, bel=True, s1=0.7, tohum=sx + 4, n=5)
        M = K.yer(-1.30, -0.016, 0.16); rulo(g, M @ T(0, -0.036, -0.026) @ D(90), 0.0190, 0.110, "parsomen_ortu", 12, mu=0.012); K.birak(); K.halkala(-1.12, 0.014, 0.052, "kordon_koyu", 0.003); K.halkala(-1.48, 0.014, 0.052, "kordon_koyu", 0.003)
    _her("flut_kemer", f)


ETK = lambda b, e: (lambda u, v: (0.5 - v / b, 0.5 + u / e))


def e_etiket_kemeri():
    def f(E, c, g, ol):
        K = Kemer(E, c, 0.034, 0.0055, "deri_kayis", 0.050, 0.55, 2, 0.0010, metal="demir")
        for q, a in enumerate((-2.10, -1.55, -1.02, -0.50, 0.0, 0.50, 1.02, 1.55, 2.10)):     # tomar tomar patlayıcı etiketler
            M = K.yer(a, -0.018, 0.15); b = 0.104 - 0.008 * (q % 2); kd = (K.cy, K.cg)
            if q % 2 == 0:                                    # kalın deste, üstte demir mandal
                for k in range(3): yassi(g, M @ T(0.002 * (k - 1), -b * 0.5 - 0.006 - 0.003 * k, -0.0065 - 0.0032 * k) @ D(2.5 * (k - 1)), [(-0.0215, -b / 2), (0.0215, -b / 2), (0.0215, b / 2), (-0.0215, b / 2)], 0.0024, "etiket", (), 0.0006, uv=ETK(b, 0.043))
                kutu(g, M @ T(0, -0.010, -0.0125), 0.050, 0.014, 0.0150, "demir", 0.003); percin(g, M @ V(0, -0.010, -0.0205), -Z_(M), 0.0048); K.birak()
            else:                                             # tek yaprak, sallanır
                s = salla(K, M); K.birak(); levha(s, lambda u, v: M @ V((u - 0.5) * 0.043, -0.012 - b * v, -0.0085 - 0.006 * math.sin(v * 3)), 1, 5, "etiket", 0.0022, lambda u, v: (v, u)); ip(s, [M @ V(0, 0.012, -0.004), M @ V(0, 0.0, -0.0100), M @ V(0, -0.016, -0.0100)], 0.0024, "kordon", 4, 0.09, n_per=2); E.sarkan(s, [M @ V(0, 0.006 - 0.028 * k, -0.009) for k in range(5)], c, bel=True)
        for a in (-1.80, -0.76, 0.76, 1.80): K.halkala(a, 0.016)
        M = K.yer(2.52, -0.010, 0.12); kese(g, M, 0.062, 0.070, 0.030, "deri_ton", "deri_ton", 0.52, metal="demir"); K.birak()
    _her("etiket_kemeri", f)


def e_fener():
    def f(E, c, g, ol):
        K = Kemer(E, c, 0.032, 0.0055, "deri_ton", 0.052, 0.42, 2, 0.0010, metal="pirinc")
        # kemere takılı demir kol, ucunda kâğıt fener
        A = K.yer(-1.32, 0.0, 0.20); yassi(g, A @ T(0, -0.004, -0.0055), dortgen(0.022, 0.026, 0.008)[::-1], 0.0085, "demir", (), 0.0024); boru(g, catmull([A @ V(0, -0.010, -0.008), A @ V(0, 0.010, -0.034), A @ V(0, 0.016, -0.066), A @ V(0, 0.004, -0.084), A @ V(0, -0.008, -0.076)], 3), 0.0044, "demir", 6)
        s = salla(K, A); K.birak(); B = A @ T(0, -0.118, -0.077)
        PR = [(0.026, -0.066), (0.045, -0.050), (0.055, -0.022), (0.056, 0.012), (0.047, 0.042), (0.028, 0.060)]; KF = []
        for (r0, y0), (r1, y1) in zip(PR, PR[1:]): KF += [(r0, y0), ((r0 + r1) / 2 * 1.045, (y0 + y1) / 2)]
        donel(s, KF + [PR[-1]], 16, "isikli", B, tt=2)
        for r, y in PR[1:-1]: boru(s, [B @ V(math.sin(t) * r, y, math.cos(t) * r) for t in [2 * math.pi * k / 16 for k in range(16)]], 0.0017, "ahsap_koyu", 4, kapali=True)
        for y0, y1, r in ((-0.078, -0.064, 0.0300), (0.058, 0.074, 0.0310)): donel(s, [(r * 0.9, y0 - 0.001), (r, y0), (r, y1), (r * 0.9, y1 + 0.001)], 14, "cila", B, uc0=True, uc1=True, keskin=(1, 2))
        levha(s, lambda u, v: B @ V(math.sin((u - 0.5) * 0.95) * (0.0590 - 0.012 * (2 * v - 1) ** 2), 0.030 - 0.062 * v, -math.cos((u - 0.5) * 0.95) * (0.0590 - 0.012 * (2 * v - 1) ** 2)), 5, 5, "is", 0.0016) if 0 else None
        for q, (x, b) in enumerate(((-0.30, 0.044), (0.0, 0.060), (0.30, 0.036))): levha(s, lambda u, v, x=x, b=b: B @ V(math.sin(x + (u - 0.5) * 0.17) * (0.0580 - 0.40 * (0.5 - v) ** 2 * b * 2.0), b * (0.5 - v) - 0.004, -math.cos(x + (u - 0.5) * 0.17) * (0.0580 - 0.40 * (0.5 - v) ** 2 * b * 2.0)), 2, 5, "lake", 0.0016)
        boru(s, catmull([B @ V(-0.022, 0.074, 0), B @ V(-0.014, 0.100, 0), B @ V(0, 0.112, 0), B @ V(0.014, 0.100, 0), B @ V(0.022, 0.074, 0)], 3), 0.0024, "demir", 5); puskul(s, B @ V(0, -0.078, 0), V(0, -1, 0), 0.052 * ol, 0.0095 * ol, "puskul", "kordon", 8)
        E.sarkan(s, [A @ V(0, -0.006, -0.077)] + [A @ V(0, -0.006 - 0.055 * k, -0.077) for k in range(1, 5)], c, bel=True)
        M = K.yer(1.34, -0.010, 0.13); kese(g, M, 0.074, 0.086, 0.036, "deri_ton", "deri_ton", 0.55, kapan="toka"); K.birak()      # yedek mum kesesi
        for q, x in enumerate((-0.014, 0.004, 0.020)): 
            A = K.yer(0.86, -0.004, 0.10); donel(g, [(0.0065, -0.070), (0.0068, 0.016 + 0.006 * q), (0.0, 0.021 + 0.006 * q)], 8, "beyaz", A @ T(x * 0.95, 0.010, -0.012), uc0=True); sap(g, A @ T(x * 0.95, 0.010, -0.012), 0.018 + 0.006 * q, 0.030 + 0.006 * q, 0.0012, "karanlik", 4, 2); K.birak()
        K.halkala(0.86, 0.056, 0.0, "deri_ton", 0.0034, 0.0185)
    _her("fener", f)


def e_ikiz_tonfa():
    def f(E, c, g, ol):
        K = Kemer(E, c, 0.040, 0.0058, "deri_kayis", 0.050, 0.55, 2, 0.0010, metal="demir")
        for s in (-1, 1):
            M = K.yer(1.40 * s, -0.004, 0.26, pay=0.003) @ T(0, -0.004, -0.024) @ D(7 * s)
            kasa(g, M, dortgen(0.0155, 0.0155, 0.0060), [(-0.300, 0.72, 0.72), (-0.290, 0.96, 0.96), (-0.05, 1.0, 1.0), (0.118, 1.0, 1.0), (0.128, 0.72, 0.72)], "ahsap_koyu", kapak=(True, True), keskin=(1, 3), kose=True)
            for y in (-0.262, -0.205, 0.100): bilezik(g, M, 0.0175, 0.0175, y - 0.008, y + 0.008, "demir", 0.0065)
            H = eksen(M @ V(0, 0.050, -0.012), -Z_(M)); donel(g, [(0.0130, 0.0), (0.0150, 0.004), (0.0105, 0.012), (0.0122, 0.040), (0.0110, 0.068), (0.0160, 0.080), (0.0155, 0.092), (0.0, 0.097)], 10, lambda i: "sargi" if i in (2, 3) else "demir" if i < 2 else "ahsap_koyu", H, keskin=(1, 5, 6))
            for y in (-0.030, -0.130): kusat(g, M @ T(0, y, 0), dortgen(0.0175, 0.0175, 0.006), 0.030, 0.0042, "deri_ton", boy=None)
            serit(g, [M @ V(0, -0.015, 0.0175), M @ V(0, -0.080, 0.0185), M @ V(0, -0.148, 0.0175)], X_(M), 0.040, 0.006, "deri_ton", dis=Z_(M)); K.birak(); K.halkala(1.40 * s, 0.040, 0.0)
            kd = K.yer(1.40 * s, 0, 0.2); cy, cg = K.cy, K.cg; K.birak(); puskul_as(E, c, M @ V(0, -0.296, 0), 0.10, 0.0085, "kordon", "puskul", "pirinc", 0.0028, cy, cg, bel=True)
        M = K.yer(0.0, -0.008, 0.12); kese(g, M, 0.104, 0.074, 0.036, "deri", "deri_ton", 0.55, metal="demir"); K.birak()
        for a in (-0.62, 0.62): K.halkala(a, 0.018)
    _her("ikiz_tonfa", f)


def e_tessen_bel():
    def f(E, c, g, ol):
        K = Kemer(E, c, 0.050, 0.0050, "kusak", 0.052, 0.75, 4, 0.0030, tokali=False)
        # arkada yarı açık demir yelpaze: dilimler tek tek görünür
        M = K.yer(0.10, 0.0, 0.17, pay=0.003) @ T(0.0, -0.120, -0.015) @ D(8); n = 9; R0, R1 = 0.034, 0.205
        for q in range(n):
            a = 90 + 58 - 116 * q / (n - 1); A = M @ D(a - 90) @ T(0, 0, -0.0016 * q)
            yassi(g, A, [(-0.0050, 0.0), (0.0050, 0.0), (0.0092, 0.120), (0.0108, R1 - 0.012), (0.0, R1 + 0.012), (-0.0108, R1 - 0.012), (-0.0092, 0.120)], 0.0034, "demir" if q not in (0, n - 1) else "celik", (), 0.0010)
        def yp(u, v):
            a = math.radians(90 + 56 - 112 * u); r = 0.088 + 0.104 * v; return M @ V(math.cos(a) * r, math.sin(a) * r, -0.0020 - 0.0128 * u - 0.0050 * abs(math.sin(u * math.pi * (n - 1))))
        levha(g, yp, 32, 2, "cila", 0.0020); levha(g, lambda u, v: yp(u, 0.80 + 0.20 * v) + Z_(M) * -0.0014, 32, 1, "altin", 0.0022)
        levha(g, lambda u, v: yp(0.36 + 0.28 * u, 0.12 + 0.56 * v) + Z_(M) * -0.0016, 12, 4, "beyaz", 0.0018)
        donel(g, [(0.0095, 0.0040), (0.0105, -0.0010), (0.0105, -0.0210), (0.0075, -0.0240), (0.0, -0.0245)], 10, "altin", eksen(M.translation, Z_(M)), uc0=True, keskin=(1, 2)); kd = (K.cy, K.cg); K.birak()
        puskul_as(E, c, M @ V(0, -0.006, -0.016), 0.15, 0.0100, "kordon", "puskul", "altin", 0.0032, *kd, bel=True)
        for a in (-0.34, 0.54): K.halkala(a, 0.022, bolge="deri_kayis", pay=0.014)
        N = K.yer(math.pi - 0.45, 0.0, 0.0); kd = (K.cy, K.cg); donel(g, [(0.0, -0.022), (0.8, -0.018), (1.0, 0.0), (0.8, 0.018), (0.0, 0.022)], 12, "kusak", N @ T(0, 0, -0.008), sx=0.020, sy=0.013); K.birak()
        for sx, b, eg in ((-1, 0.17, -0.12), (1, 0.13, 0.14)): serit_as(E, c, N @ V(sx * 0.008, -0.012, -0.012), b * ol, 0.038 * ol, "kusak", X_(N), (eg, -1, 0), *kd, bel=True, s1=0.3, tohum=sx + 4, n=5)
        # ikinci, kapalı yelpaze: sol önde kuşağa sokulu
        M = K.yer(2.05, 0.0, 0.10, pay=0.002) @ T(0, 0.010, -0.017) @ D(-22); yassi(g, M, [(-0.012, -0.115), (0.012, -0.115), (0.0195, 0.130), (0.010, 0.142), (-0.010, 0.142), (-0.0195, 0.130)], 0.020, "demir", (), 0.0050); bilezik(g, M, 0.0170, 0.0115, 0.020, 0.036, "altin"); K.birak(); K.halkala(2.05, 0.030, bolge="deri_kayis", pay=0.026)
    _her("tessen_bel", f)


def e_manriki():
    def f(E, c, g, ol):
        K = Kemer(E, c, 0.036, 0.0055, "deri_kayis", 0.050, 0.55, 2, 0.0010, metal="celik")
        A = K.yer(-1.36, -0.004, 0.20); s = salla(K, A); K.birak()
        halka(g, A @ V(0, -0.022, -0.012), -Z_(A), 0.0190, 0.0046, "demir", 14, 5)      # askı halkası
        for q in range(4):                                    # dört kat toplanmış zincir ilmekleri
            w, h, z = 0.026 + 0.008 * (q % 2), 0.115 + 0.020 * q, -0.012 - 0.0085 * q; zincir(s, [A @ V(math.sin(t) * w * (0.35 + 0.65 * math.sin(t / 2) ** 0.8), -0.030 - h * (0.5 - 0.5 * math.cos(t)), z) for t in [2 * math.pi * k / 20 for k in range(21)]], 0.0030 * ol, 0.0118 * ol, "demir" if q % 2 else "celik")
        E.sarkan(s, [A @ V(0, -0.020 - 0.042 * k, -0.022) for k in range(5)], c, bel=True)
        for sx, b in ((-1, 0.215), (1, 0.180)):               # iki ucunda sekiz köşe ağırlık
            w = Ag("w"); w.cy, w.cg = s.cy, s.cg; P = A @ V(sx * 0.036, -0.026, -0.018); zincir(w, [P, P - V(0, b * 0.62 * ol, 0)], 0.0030 * ol, 0.0118 * ol, "demir"); B = Matrix.Translation(P - V(0, b * 0.62 * ol, 0)) @ Matrix.Diagonal((ol, ol, ol, 1))
            kasa(w, B, CEM(8, 1.0, math.pi / 8), [(0.002, 0.0075, 0.0075), (-0.006, 0.0130, 0.0130), (-0.050, 0.0165, 0.0165), (-0.060, 0.0110, 0.0110)], "demir", kapak=(True, True), keskin=(1, 2), kose=True); bilezik(w, B, 0.0172, 0.0172, -0.036, -0.024, "pirinc", 0.007); E.sarkan(w, [P - V(0, b * k / 4 * ol, 0) for k in range(5)], c, bel=True)
        K.halkala(-1.36, 0.030, 0.012); bel_zinciri(K, -0.95, 0.95, 0.034, 0.009, 0.0030, 0.0118, "celik"); K.halkala(0.95, 0.018); K.halkala(-0.95, 0.018)
        M = K.yer(1.38, -0.008, 0.13); kese(g, M, 0.080, 0.092, 0.038, "cadir", "deri_ton", 0.52, ucgen=0.6, metal="celik"); K.birak()
    _her("manriki", f)


def e_ikiz_kabak():
    def f(E, c, g, ol):
        K2 = Kemer(E, c, 0.0150, 0.0032, "halat", 0.040, 0.11, 3, 0.0058, tokali=False, n=34); K = Kemer(E, c, 0.0150, 0.0032, "halat", 0.056, 0.11, 3, 0.0058, tokali=False, n=34)
        for a, k, b in ((-0.98, 1.0, "su_kabagi"), (0.92, 0.84, "su_kabagi")):
            A = K.yer(a, -0.018, 0.22); s = salla(K, A); K.birak(); B = A @ T(0, -0.150 * k, -0.056 * k) @ D(6 if a < 0 else -5) @ Matrix.Diagonal((k, k, k, 1))
            rf = lambda i, t, r, y: (r * (1 + 0.020 * math.sin(t * 2 + 0.8) + 0.010 * math.sin(t * 5 + y * 40)), y); donel(s, [(max(p.x, 0), p.y) for p in catmull([V(0.0, -0.082, 0), V(0.036, -0.076, 0), V(0.058, -0.042, 0), V(0.056, -0.004, 0), V(0.034, 0.030, 0), V(0.024, 0.046, 0), V(0.031, 0.070, 0), V(0.029, 0.092, 0), V(0.016, 0.112, 0), V(0.011, 0.126, 0)], 2)], 18, b, B, rf=rf, tt=2)
            donel(s, [(0.0100, 0.120), (0.0135, 0.124), (0.0130, 0.132), (0.0095, 0.136), (0.0110, 0.150), (0.0, 0.153)], 9, "mantar", B, uc0=True, keskin=(1, 2))
            for q in range(4): boru(s, [B @ V(math.sin(t) * 0.0265, 0.036 + q * 0.0062, math.cos(t) * 0.0265) for t in [2 * math.pi * j / 12 for j in range(12)]], 0.0037, "kordon" if a < 0 else "kordon_koyu", 5, kapali=True, boy=0.09)
            levha(s, lambda u, v: B @ V(math.sin((u - 0.5) * 6.2) * 0.0595, -0.018 - 0.020 * v, math.cos((u - 0.5) * 6.2) * 0.0595), 18, 1, "deri_kayis", 0.0034)
            for sx in (-1, 1): ip(s, [A @ V(sx * 0.012, 0.012, -0.003), A @ V(sx * 0.012, -0.018, -0.030 * k), B @ V(sx * 0.022, 0.050, 0.012)], 0.0034, "halat", 4, 0.11, n_per=3)
            E.sarkan(s, [A @ V(0, 0.004, -0.008)] + [A @ V(0, -0.060 * q * k, -0.030 - 0.007 * q) for q in range(1, 5)], c, bel=True)
        for a, b in ((-0.10, 0.12), (0.10, 0.095)): M = K.yer(a, -0.014, 0.14); kd = (K.cy, K.cg); K.birak(); puskul_as(E, c, M @ V(0, 0.004, -0.008), b, 0.0088, "kordon", "puskul", "ahsap", 0.0030, *kd, bel=True)
        M = K.yer(math.pi - 0.25, -0.007, 0.0); kd = (K.cy, K.cg); donel(g, [(0.0, -0.016), (0.9, -0.012), (1.0, 0.0), (0.9, 0.012), (0.0, 0.016)], 10, "halat", M @ T(0, 0, -0.010), sx=0.016, sy=0.012, tt=2); K.birak()
        for sx, b in ((-1, 0.14), (1, 0.11)): puskul_as(E, c, M @ V(sx * 0.008, -0.010, -0.012), b, 0.0085, "halat", "puskul_koyu", "ahsap_koyu", 0.0036, *kd, bel=True)
    _her("ikiz_kabak", f)


def _can(g, B, r, bolge="altin"):
    """suzu: yarığı ve alt delikleri olan yuvarlak çan"""
    donel(g, [(0.0, -r), (r * 0.62, -r * 0.80), (r * 0.97, -r * 0.24), (r * 1.10, -r * 0.10), (r * 1.10, r * 0.10), (r * 0.97, r * 0.24), (r * 0.62, r * 0.80), (0.0, r)], 14, bolge, B, keskin=(3, 4)); halka(g, B @ V(0, r * 1.18, 0), X_(B), r * 0.28, r * 0.10, bolge, 9, 4)
    yassi(g, B @ T(0, -r * 0.52, -r * 0.80) @ D(0), [(-r * 0.09, -r * 0.36), (r * 0.09, -r * 0.36), (r * 0.09, r * 0.30), (-r * 0.09, r * 0.30)], r * 0.16, "karanlik", (), r * 0.03)
    for sx in (-1, 1): donel(g, [(r * 0.16, 0.0), (0.0, r * 0.07)], 8, "karanlik", eksen(B @ V(sx * r * 0.42, -r * 0.24, -r * 0.88), B.to_3x3() @ V(sx * 0.42, -0.2, -0.9)))


def e_can_kemeri():
    def f(E, c, g, ol):
        K = Kemer(E, c, 0.0165, 0.0034, "kordon", 0.056, 0.09, 3, 0.0070, tokali=False, n=36); K2 = Kemer(E, c, 0.0165, 0.0034, "kordon", 0.039, 0.09, 3, 0.0070, tokali=False, n=36)
        for q, a in enumerate((-2.0, -1.50, -1.0, -0.5, 0.0, 0.5, 1.0, 1.50, 2.0)):
            M = K.yer(a, -0.016, 0.10); r = (0.0155, 0.0195, 0.0155, 0.0195, 0.0250)[min(q, 8 - q)]; b = 0.030 + 0.012 * (q % 2)
            if q % 2 == 0: s = salla(K, M); K.birak()
            else: s = g
            ip(s, [M @ V(0, 0.010, -0.006), M @ V(0, -b * 0.5, -0.014), M @ V(0, -b, -0.010 - r * 0.7)], 0.0030, "kordon", 4, 0.09, n_per=2); donel(s, [(0.0, 0.007), (0.0068, 0.003), (0.0068, -0.003), (0.0, -0.007)], 8, "yesim", M @ T(0, -b * 0.62, -0.013)); _can(s, M @ T(0, -b - r * 1.2, -0.010 - r * 0.8), r)
            if q % 2 == 0: E.sarkan(s, [M @ V(0, 0.004 - (b + r * 2.4) * k / 4, -0.010 - r * 0.2 * k) for k in range(5)], c, bel=True)
            else: K.birak()
        for a in (-1.75, -1.25, -0.75, -0.25, 0.25, 0.75, 1.25, 1.75): K.halkala(a, 0.012, 0.018, "deri_ton", 0.0030, 0.002)
        M = K.yer(math.pi, -0.008, 0.0); kd = (K.cy, K.cg); donel(g, [(0.0, -0.019), (0.9, -0.014), (1.0, 0.0), (0.9, 0.014), (0.0, 0.019)], 10, "kordon", M @ T(0, 0, -0.011), sx=0.019, sy=0.013, tt=2); K.birak()
        for sx, b in ((-1, 0.17), (1, 0.17)): puskul_as(E, c, M @ V(sx * 0.009, -0.012, -0.013), b, 0.0105, "kordon", "puskul", "altin", 0.0036, *kd, bel=True)
    _her("can_kemeri", f)


def e_ikiz_kama():
    def f(E, c, g, ol):
        K = Kemer(E, c, 0.040, 0.0058, "deri_kayis", 0.050, 0.55, 2, 0.0010, metal="demir")
        P = K.yer(0.0, -0.006, 0.18, pay=0.002); yassi(g, P @ T(0, -0.055, -0.010), [(-0.070, 0.046), (0.070, 0.046), (0.084, 0.010), (0.050, -0.060), (0.0, -0.082), (-0.050, -0.060), (-0.084, 0.010)], 0.014, "deri_ton", (), 0.0042)
        for s in (-1, 1):                                     # belin arkasında çapraz, bıçaklar dışa
            M = P @ T(s * 0.052, 0.010, -0.0300 - 0.0130 * (s > 0)) @ D(-52 * s); kama_biri(g, M, 0.255, "ahsap" if s > 0 else "ahsap_koyu", s, "sargi")
            kusat(g, M @ T(0, -0.070, 0), dortgen(0.0165, 0.0165, 0.007), 0.024, 0.0036, "deri_kayis", boy=None)
        donel(g, [(0.0150, 0.0), (0.0150, 0.0050), (0.0100, 0.0080), (0.0, 0.0090)], 10, "pirinc", eksen(P @ V(0, -0.030, -0.0590), -Z_(P)), keskin=(1, 2)); boru(g, [P @ V(0, -0.030, -0.018), P @ V(0, -0.030, -0.0600)], 0.0062, "demir", 7); K.birak()
        for a in (-0.42, 0.42): K.halkala(a, 0.026)
        for s in (-1, 1): M = K.yer(1.40 * s, -0.008, 0.12); kese(g, M, 0.070, 0.080, 0.034, "deri", "deri_ton", 0.55, metal="demir"); K.birak()
    _her("ikiz_kama", f)


def e_tilki_maske_bel():
    def f(E, c, g, ol):
        K2 = Kemer(E, c, 0.0150, 0.0032, "kordon", 0.040, 0.09, 3, 0.0060, tokali=False, n=34); K = Kemer(E, c, 0.0150, 0.0032, "kordon", 0.056, 0.09, 3, 0.0060, tokali=False, n=34)
        A = K.yer(1.36, -0.020, 0.21, pay=0.002) @ T(0, -0.086, -0.012) @ D(-7)
        w = lambda v: float(np.interp(v, [0, 0.14, 0.34, 0.52, 0.72, 0.88, 1.0], [0.050, 0.064, 0.072, 0.066, 0.040, 0.024, 0.012]))
        z = lambda u, v: -(0.040 * (1 - abs(2 * u - 1) ** 2.4) * math.sin(math.pi * min(1, 0.22 + v * 0.72)) + 0.036 * math.exp(-(((2 * u - 1) * w(v) / 0.017) ** 2 + ((v - 0.80) / 0.17) ** 2)) - 0.010 * math.exp(-(((abs(2 * u - 1) * w(v) - 0.031) / 0.012) ** 2 + ((v - 0.40) / 0.09) ** 2)))
        F = lambda u, v: A @ V((2 * u - 1) * w(v), 0.076 - 0.168 * v, z(u, v)); levha(g, F, 18, 16, "beyaz", 0.0052)
        yz = lambda x, y, d=0.0: (lambda v: A @ V(x, y, z(0.5 + x / (2 * w(v)), v) - d))(min(1, max(0, (0.076 - y) / 0.168)))
        def boya(p0, p1, e0, e1, bolge, n=6, eg=0.0):         # maskenin yüzeyine yatan fırça izi
            def h(u, v):
                x = p0[0] + (p1[0] - p0[0]) * u + (p1[1] - p0[1]) * eg * math.sin(math.pi * u); y = p0[1] + (p1[1] - p0[1]) * u - (p1[0] - p0[0]) * eg * math.sin(math.pi * u); dx, dy = p1[0] - p0[0], p1[1] - p0[1]; L = math.hypot(dx, dy) or 1; e = (e0 + (e1 - e0) * u) * (0.35 + 0.65 * math.sin(math.pi * min(1, 0.18 + u * 0.80))); return yz(x - dy / L * e * (v - 0.5), y + dx / L * e * (v - 0.5), 0.0036)
            levha(g, h, n, 2, bolge, 0.0022)
        for s in (-1, 1):
            boya((s * 0.017, 0.001), (s * 0.052, 0.022), 0.0130, 0.0050, "karanlik", 6, 0.16 * s); boya((s * 0.020, 0.024), (s * 0.057, 0.043), 0.0070, 0.0030, "lake", 6, 0.18 * s); boya((s * 0.026, -0.028), (s * 0.057, -0.012), 0.0060, 0.0024, "lake", 5, -0.14 * s); boya((s * 0.022, -0.040), (s * 0.046, -0.030), 0.0052, 0.0020, "lake", 5, -0.14 * s)
            er = lambda u, v, s=s, k=1.0, d=0.0: A @ V(s * (0.040 + (0.026 * (2 * u - 1)) * (1 - v) * k + 0.018 * v), 0.052 + 0.076 * v * (0.86 + 0.14 * k), -0.018 - d - 0.012 * (1 - (2 * u - 1) ** 2) * (1 - v)); levha(g, er, 6, 5, "beyaz", 0.0058); levha(g, lambda u, v: er(0.22 + 0.56 * u, 0.10 + 0.66 * v, d=0.0052), 4, 4, "lake", 0.0026)
            donel(g, [(0.0062, 0.0), (0.0062, 0.0034), (0.0, 0.0050)], 8, "altin", eksen(yz(s * 0.060, 0.012, 0.0010), -Z_(A)))
        boya((0.0, 0.066), (0.0, 0.036), 0.0100, 0.0050, "altin", 4); donel(g, [(0.0, -0.006), (0.0074, 0.0), (0.0, 0.0056)], 9, "karanlik", eksen(yz(0.0, -0.060, 0.0020), -Z_(A)), sx=1.2)
        kd = (K.cy, K.cg); K.birak()
        for sx in (-1, 1): ip(g, [K.yer(1.36 + 0.10 * sx, 0.004, 0.0) @ V(0, 0, -0.004), A @ V(sx * 0.052, 0.050, 0.002), A @ V(sx * 0.060, 0.012, -0.004)], 0.0032, "kordon", 4, 0.09, n_per=3); K.birak()
        for s, b in ((-1, 0.17), (1, 0.13)): puskul_as(E, c, A @ V(s * 0.061, 0.010, -0.010), b, 0.0100, "kordon", "puskul", "altin", 0.0032, *kd, bel=True)
        M = K.yer(math.pi + 0.25, -0.007, 0.0); kd = (K.cy, K.cg); donel(g, [(0.0, -0.016), (0.9, -0.012), (1.0, 0.0), (0.9, 0.012), (0.0, 0.016)], 10, "kordon", M @ T(0, 0, -0.010), sx=0.016, sy=0.012, tt=2); K.birak()
        for sx, b in ((-1, 0.13), (1, 0.10)): puskul_as(E, c, M @ V(sx * 0.008, -0.010, -0.012), b, 0.0085, "kordon", "puskul", "altin", 0.0032, *kd, bel=True)
        M = K.yer(-1.28, -0.012, 0.13); kese(g, M, 0.078, 0.080, 0.034, "cadir", "cadir", 0.52, kapan="cubuk"); K.birak()
    _her("tilki_maske_bel", f)


def e_chakra_bicaklari():
    def f(E, c, g, ol):
        K = Kemer(E, c, 0.044, 0.0060, "deri_ton", 0.050, 0.42, 3, 0.0012, metal="celik", tw=1.35, th=0.046)
        for s in (-1, 1):
            M = K.yer(1.38 * s, 0.002, 0.24, pay=0.003) @ T(0, -0.012, -0.020) @ D(6 * s)
            # kın: köşeli, uçta demir; ağzından bıçağın kökü görünür
            kasa(g, M, dortgen(0.0270, 0.0120, 0.006), [(-0.205, 0.30, 0.55), (-0.190, 0.52, 0.80), (-0.10, 0.92, 1.0), (-0.012, 1.0, 1.0)], "deri", kapak=(True, True)); kasa(g, M, dortgen(0.0290, 0.0135, 0.006), [(-0.212, 0.24, 0.50), (-0.190, 0.52, 0.80), (-0.165, 0.68, 0.88)], "demir", kapak=(True, True), keskin=(2,)); bilezik(g, M, 0.0290, 0.0138, -0.022, -0.004, "celik")
            for y in (-0.060, -0.120): kusat(g, M @ T(0, y, 0), dortgen(0.0265 - 0.0025 * (y < -0.1), 0.0122, 0.006), 0.018, 0.0034, "deri_kayis", boy=None)
            yassi(g, M @ T(0, 0.010, 0), [(-0.017, -0.012), (0.017, -0.012), (0.021, 0.016), (-0.021, 0.016)], 0.0095, "celik", (), 0.0032)
            # yumruk siperli kabza: dört parmak halkası yerine tek kavisli yay, üstte kısa diken
            G = M @ T(0, 0.028, 0); sap(g, G @ D(90) @ T(0, 0, 0), -0.050, 0.050, 0.0098, "sargi", 9, 4, boy=0.16, yassi=(1.0, 1.15)) if 0 else None
            yay = catmull([G @ V(-0.040, 0.0, 0), G @ V(-0.052, 0.026, 0), G @ V(-0.040, 0.060, 0), G @ V(0.0, 0.070, 0), G @ V(0.040, 0.060, 0), G @ V(0.052, 0.026, 0), G @ V(0.040, 0.0, 0)], 3); boru(g, yay, 0.0066, "celik", 6); sap(g, G, -0.040 + 0.040, 0.0, 0.0001, "celik", 3, 2) if 0 else None
            boru(g, [G @ V(-0.044, 0.0, 0), G @ V(0.044, 0.0, 0)], 0.0082, "celik", 7); boru(g, [G @ V(-0.047, 0.038, 0), G @ V(-0.016, 0.037, 0), G @ V(0.016, 0.037, 0), G @ V(0.047, 0.038, 0)], [0.0095, 0.0112, 0.0112, 0.0095], "sargi", 9, boy=0.16)
            for x in (-0.028, 0.0, 0.028): diken(g, G @ V(x, 0.066 - abs(x) * 0.12, 0), Y_(G), 0.0066, 0.022, "celik", 4)
            donel(g, [(0.0090, 0.0), (0.0090, 0.0030), (0.0, 0.0048)], 10, "kristal", eksen(M @ V(0, -0.013, -0.0140), -Z_(M))); K.birak(); K.halkala(1.38 * s, 0.050, 0.0, "deri_ton", 0.0036, 0.004)
        M = K.yer(0.0, -0.006, 0.12); kese(g, M, 0.112, 0.070, 0.034, "deri_ton", "deri_ton", 0.58, kapan="toka", metal="celik"); K.birak()
    _her("chakra_bicaklari", f)


def e_zincir_bel():
    def f(E, c, g, ol):
        K0 = Kemer(E, c, 0.066, 0.0050, "cadir", 0.046, 0.60, 5, 0.0026, tokali=False)
        for q, dy in enumerate((0.0185, 0.0, -0.0185)):       # üç tur kalın zincir, her tur kendi kaymasıyla
            bel_zinciri(K0, -math.pi + 0.20 * q, math.pi + 0.20 * q - 0.02, 0.0, 0.0075, 0.0042, 0.0172, ("demir", "celik", "demir")[q], dy=dy + 0.0012 * math.sin(q * 2), n=16)
        M = K0.yer(2.62, 0.0, 0.0); kutu(g, M @ T(0, 0.0, -0.017), 0.046, 0.054, 0.024, "demir", 0.006); donel(g, [(0.0105, 0.0), (0.0105, 0.0030), (0.0, 0.0036)], 12, "pirinc", eksen(M @ V(0, 0.006, -0.0290), -Z_(M))); donel(g, [(0.0036, 0.0036), (0.0, 0.0044)], 7, "karanlik", eksen(M @ V(0, 0.006, -0.0290), -Z_(M)))
        boru(g, catmull([M @ V(-0.014, 0.026, -0.017), M @ V(-0.013, 0.050, -0.017), M @ V(0.0, 0.060, -0.017), M @ V(0.013, 0.050, -0.017), M @ V(0.014, 0.026, -0.017)], 3), 0.0048, "celik", 6); K0.birak()      # asma kilit
        for a, b, uc in ((2.40, 0.200, "kanca"), (-1.30, 0.150, "halka"), (-1.12, 0.110, "halka")):
            A = K0.yer(a, -0.026, 0.20); s = salla(K0, A); K0.birak(); zincir(s, [A @ V(0, 0.0, -0.013), A @ V(0, -b * 0.5, -0.018), A @ V(0, -b, -0.020)], 0.0034 * ol, 0.0130 * ol, "demir"); B = A @ T(0, -b, -0.020)
            if uc == "kanca": boru(s, catmull([B @ V(0, 0.006, 0), B @ V(0, -0.020, 0), B @ V(0.014, -0.044, 0), B @ V(0.034, -0.030, 0), B @ V(0.032, -0.008, 0)], 3), [0.0062, 0.0062, 0.0062, 0.0062, 0.0060, 0.0056, 0.0052, 0.0046, 0.0040, 0.0032, 0.0022, 0.0012, 0.0008], "celik", 6)
            else: halka(s, B @ V(0, -0.014, 0), Z_(B), 0.0140, 0.0040, "demir", 12, 5)
            E.sarkan(s, [A @ V(0, -(b + 0.03) * k / 4, -0.015 - 0.001 * k) for k in range(5)], c, bel=True)
    _her("zincir_bel", f)


if __name__ == "__main__": uret(globals())
