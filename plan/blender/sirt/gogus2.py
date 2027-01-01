"""Boyna ve göğse takılanlar. Hepsi ÖZGÜN biçim. blender -b --python gogus2.py -- <tür>..."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sirt_ek import *


def ip_boyun(g, gv, P, N, r, bolge, boy=0.09, seg=5):
    """Gövdeye oturan kapalı kordon: her kesit giysiyle birlikte kayar"""
    n0 = len(g.v); boru(g, P, r, bolge, seg, kapali=True, boy=boy)
    for i, (p, n) in enumerate(zip(P, N)):
        d, k = yonpay(gv, p, n)
        for q in range(seg): g.yon[n0 + i * seg + q] = d; g.guc[n0 + i * seg + q] = k


def boncuk(g, gv, p, n, t, r, bolge, seg=9, yas=1.0):
    g.cy, g.cg = yonpay(gv, p, n); M = eksen(p, t, n)
    donel(g, [(0.0, -r * yas), (r * 0.70, -r * 0.72 * yas), (r, -r * 0.05), (r * 0.72, r * 0.70 * yas), (0.0, r * yas)], seg, bolge, M); g.tut()


def tg(P, i): return (P[(i + 1) % len(P)] - P[i - 1]).normalized()


def asil(gv, P, N, i):
    """yolun i. noktasında aşağı sarkan süs için yer: -Z dışarı, +Y yukarı"""
    n = N[i]; d = V(n.x, 0, n.z).normalized(); M = cerceve(P[i], V(0, 1, 0) - d * 0.0, d); ol = gv.olc; return M @ Matrix.Diagonal((ol, ol, ol, 1))


def e_tespih():
    E = Esya("tespih")
    for c in "mf":
        gv = E.gv[c]; g = E.kay[c]; ol = gv.olc; r = 0.0235 * ol; P, N = boyun_yolu(gv, 34, on=-0.105, yan=0.112, pay=0.021, R=0.108); ip_boyun(g, gv, P, N, 0.0050 * ol, "kordon")
        for i in range(34):
            if i == 0: continue
            b = "cila" if i % 6 else "kemik"; boncuk(g, gv, P[i], N[i], tg(P, i), r * (1.0 if i % 6 else 0.80), b, 11)
        # ana boncuk, altında üç dizi püskül
        M = asil(gv, P, N, 0); g.cy, g.cg = yonpay(gv, P[0], N[0]); donel(g, [(0.0, -0.034), (0.022, -0.026), (0.034, 0.0), (0.024, 0.024), (0.0, 0.032)], 14, "altin", M); donel(g, [(0.008, 0.0), (0.012, 0.004), (0.006, 0.010), (0.0, 0.012)], 8, "yesim", eksen(M @ V(0, 0, -0.030), -Z_(M))); cy, cg = g.cy, g.cg; g.tut()
        for x, b in ((-0.012, 0.17), (0.012, 0.20)): puskul_as(E, c, M @ V(x, -0.026, -0.006), b, 0.0130, "kordon", "puskul", "cila", 0.0040, cy, cg, kat=2)
    E.cikar()


def e_dis_kolye():
    E = Esya("dis_kolye")
    for c in "mf":
        gv = E.gv[c]; g = E.kay[c]; ol = gv.olc; n = 44; P, N = boyun_yolu(gv, n, on=0.030, yan=0.088, pay=0.0065); ip_boyun(g, gv, P, N, 0.0036 * ol, "deri")
        for k in range(-7, 8):                                # ortada iri azılar, yanlara doğru küçülen dişler
            i = k % n; M = asil(gv, P, N, i); g.cy, g.cg = yonpay(gv, P[i], N[i]); b = (0.066, 0.040, 0.054, 0.034, 0.046, 0.030, 0.036, 0.024)[abs(k)]; w = 0.0082 * (0.62 + b * 7.0); eg = D(-k * 3.2)
            yol = catmull([M @ eg @ V(0, 0.004, -0.004), M @ eg @ V(0, -b * 0.45, -0.007), M @ eg @ V((1 if k >= 0 else -1) * -b * 0.10, -b, -0.002)], 3); boru(g, yol, [w * x for x in (0.90, 1.0, 0.96, 0.80, 0.55, 0.30, 0.05)], "beyaz" if k % 2 == 0 else "kemik", 7, yassi=(0.72, 1.0))
            donel(g, [(w * 0.92, -0.004), (w * 1.18, -0.001), (w * 1.18, 0.006), (w * 0.70, 0.010)], 8, "pirinc" if k % 2 == 0 else "deri", M @ T(0, 0.0, -0.004), uc0=True, uc1=True, keskin=(1, 2)); g.tut()
        for k in list(range(9, 14)) + list(range(-13, -8)): boncuk(g, gv, P[k % n], N[k % n], tg(P, k % n), 0.0072 * ol, "cila" if k % 2 else "kemik", 8)
        M = asil(gv, P, N, 0); g.cy, g.cg = yonpay(gv, P[0], N[0]); donel(g, [(0.0, -0.008), (0.0078, -0.003), (0.0078, 0.003), (0.0, 0.008)], 9, "cila", M @ T(0, 0.004, -0.0125)); g.tut()
    E.cikar()


def e_shodai_kubikazari():
    E = Esya("shodai_kubikazari")
    for c in "mf":
        gv = E.gv[c]; g = E.kay[c]; ol = gv.olc; n = 48; P, N = boyun_yolu(gv, n, on=0.012, yan=0.080, pay=0.0055); ip_boyun(g, gv, P, N, 0.0030 * ol, "deri")
        M = asil(gv, P, N, 0); g.cy, g.cg = yonpay(gv, P[0], N[0])
        # uzun altı yüzlü yeşim: pirinç yaprak yuvası içinde
        kasa(g, M @ T(0, -0.012, -0.009), CEM(6, 1.0, math.pi / 6), [(0.004, 0.0060, 0.0048), (-0.010, 0.0105, 0.0085), (-0.046, 0.0118, 0.0092), (-0.066, 0.0010, 0.0010)], "yesim", kapak=(True, True), keskin=(1, 2), kose=True); donel(g, [(0.0050, 0.012), (0.0085, 0.006), (0.0118, -0.010), (0.0100, -0.013)], 6, "altin", M @ T(0, -0.008, -0.009), uc0=True, keskin=(1, 2)); halka(g, M @ V(0, 0.006, -0.008), X_(M), 0.0060, 0.0016, "altin", 9, 4)
        g.tut()
        for s in (-1, 1):                                     # iki yanında yassı yeşim pul, ahşap ara boncuk, kısa çubuk
            for k, (b, r, y) in enumerate((("ahsap_koyu", 0.0062, 1.0), ("yesim", 0.0125, 0.42), ("altin", 0.0050, 0.8), ("ahsap_koyu", 0.0062, 1.0), ("yesim", 0.0085, 0.55))): i = (s * (k + 1)) % n; boncuk(g, gv, P[i], N[i], tg(P, i), r * ol, b, 9, y)
    E.cikar()


def _omuz(E, c, en=0.036, bolge="deri_kayis"):
    kosum(E, c, en, bolge, alt=-0.150, tokali=False)


def e_mugen_kogai():
    E = Esya("mugen_kogai")
    for c in "mf":
        gv = E.gv[c]; g = E.kay[c]; ol = gv.olc; _omuz(E, c, 0.040)
        # kabuk göğüslük: altıgen plakalar, çevresinde kalın demir kenar
        w = lambda v: float(np.interp(v, [0, 0.20, 0.55, 0.85, 1.0], [0.092, 0.138, 0.146, 0.110, 0.050])); cev = lambda u, v: ((2 * u - 1) * w(v), 0.095 - 0.265 * v)
        f = gogusluk(g, gv, cev, 14, 12, "deri", 0.010, 0.010, bom=0.012); us = lambda x, y, d: (lambda v: f(min(1, max(0, 0.5 + x / (2 * w(v)))), v) + V(0, 0, d * ol))(min(1, max(0, (0.095 - y) / 0.265)))
        ken = [(0.0, k / 12) for k in range(13)] + [(k / 10, 1.0) for k in range(1, 11)] + [(1.0, 1 - k / 12) for k in range(1, 13)] + [(1 - k / 10, 0.0) for k in range(1, 10)]; boru(g, [f(u, v) + V(0, 0, 0.004) for u, v in ken], 0.0092 * ol, "demir", 6, kapali=True, boy=0.2)
        ic = lambda x, y: abs(x) < w(min(1, max(0, (0.095 - y) / 0.265))) - 0.012 and -0.160 < y < 0.086
        for r in range(6):
            for k in range(-3, 4):
                x, y = (k + (0.5 if r % 2 else 0.0)) * 0.062, 0.062 - r * 0.0465
                P6 = [(x + math.cos(math.radians(a)) * 0.0330 * 1.0, y + math.sin(math.radians(a)) * 0.0300) for a in range(30, 390, 60)]; P6 = [(min(max(px, -w(min(1, max(0, (0.095 - py) / 0.265))) + 0.009), w(min(1, max(0, (0.095 - py) / 0.265))) - 0.009), max(-0.158, min(0.085, py))) for px, py in P6]
                if abs(x) > w(min(1, max(0, (0.095 - y) / 0.265))) + 0.004 or not -0.165 < y < 0.09: continue
                alan = abs(W._area(P6)); 
                if alan < 0.00055: continue
                mx, my = sum(p[0] for p in P6) / 6, sum(p[1] for p in P6) / 6; dis = [g.vert(us(px, py, 0.003)) for px, py in P6]; orta = [g.vert(us(mx + (px - mx) * 0.80, my + (py - my) * 0.80, 0.0135)) for px, py in P6]; tepe = g.vert(us(mx, my, 0.0195)); b = "cila"
                for q in range(6):
                    z = (q + 1) % 6; g.face([dis[q], dis[z], orta[z], orta[q]], [(q / 6, 0.05), ((q + 1) / 6, 0.05), ((q + 1) / 6, 0.45), (q / 6, 0.45)], b, False); g.face([orta[q], orta[z], tepe], [(q / 6, 0.45), ((q + 1) / 6, 0.45), (q / 6 + 0.08, 0.95)], b, False)
        for s in (-1, 1):                                     # üst kenardan çıkan iki kemik boynuz
            boru(g, catmull([us(s * 0.060, 0.078, 0.004), us(s * 0.084, 0.092, 0.022), us(s * 0.112, 0.094, 0.030) + V(s * 0.010, 0.030, 0.0) * ol], 3), [0.0125 * ol, 0.0120 * ol, 0.0110 * ol, 0.0095 * ol, 0.0074 * ol, 0.0045 * ol, 0.0008 * ol], "kemik", 7)
        M = Matrix.Translation(us(0.0, 0.040, 0.020)) @ Matrix.Diagonal((ol, ol, ol, 1)); donel(g, [(0.026, 0.0), (0.028, 0.006), (0.020, 0.012), (0.018, 0.010), (0.0, 0.018)], 14, lambda i: "altin" if i < 3 else "kehribar", eksen(M.translation, V(0, 0, 1)) @ Matrix.Diagonal((ol, ol, ol, 1)), keskin=(1, 2)); g.tut()
    E.cikar()


def e_chakura_yoroi():
    E = Esya("chakura_yoroi")
    for c in "mf":
        gv = E.gv[c]; g = E.kay[c]; ol = gv.olc; _omuz(E, c, 0.044)
        # kat kat plaka: üstte geniş yaka plakası, altta üç dar kuşak; ortada chakra çarkı
        for q, (y0, y1, w0, w1, b) in enumerate(((-0.165, -0.108, 0.082, 0.102, "demir"), (-0.118, -0.060, 0.100, 0.118, "cila"), (-0.070, -0.010, 0.116, 0.130, "demir"), (-0.022, 0.092, 0.132, 0.100, "cila"))):
            cev = lambda u, v, y0=y0, y1=y1, w0=w0, w1=w1: ((2 * u - 1) * (w1 + (w0 - w1) * v), y1 - (y1 - y0) * v - 0.016 * (1 - abs(2 * u - 1)) * v); f = gogusluk(g, gv, cev, 12, 4, b, 0.009, 0.010 + 0.0055 * q, bom=0.010); boru(g, [f(k / 12, 1.0) + V(0, 0, 0.003) for k in range(13)], 0.0046 * ol, "celik", 5)
            for s in (0.07, 0.93): percin(g, f(s, 0.5) + V(0, 0, 0.004), V((s - 0.5) * 0.7, 0, 1), 0.0062 * ol, "pirinc")
        T_ = f(0.5, 0.52); O = eksen(T_ + V(0, 0, 0.004), V(0, 0, 1)) @ Matrix.Diagonal((ol, ol, ol, 1))
        donel(g, [(0.058, 0.0), (0.060, 0.008), (0.052, 0.015), (0.044, 0.014), (0.042, 0.006), (0.0, 0.006)], 22, lambda i: "celik" if i < 4 else "is", O, keskin=(1, 2, 3))
        for k in range(6):                                    # kıvrık kanatlı çark
            a = math.radians(60 * k); H = O @ Matrix.Rotation(a, 4, 'Y'); boru(g, catmull([H @ V(0.010, 0.014, 0), H @ V(0.024, 0.018, 0.008), H @ V(0.040, 0.012, 0.004)], 3), [0.0050 * ol, 0.0070 * ol, 0.0080 * ol, 0.0080 * ol, 0.0070 * ol, 0.0052 * ol, 0.0020 * ol], "kristal", 6)
        donel(g, [(0.0140, 0.008), (0.0140, 0.020), (0.0095, 0.024), (0.0, 0.025)], 12, "altin", O, keskin=(1, 2))
        for s in (-1, 1):                                     # çarktan omuzlara giden iki boru
            boru(g, catmull([T_ + V(s * 0.050, 0.020, 0.008) * ol, T_ + V(s * 0.078, 0.036, 0.012) * ol, f(0.5 + s * 0.40, 0.08) + V(0, 0, 0.010) * ol], 4), 0.0068 * ol, "kordon_koyu", 7, boy=0.09); percin(g, f(0.5 + s * 0.40, 0.08) + V(0, 0, 0.006), V(s * 0.3, 0.2, 1), 0.0120 * ol, "celik", 9)
        g.tut()
    E.cikar()


if __name__ == "__main__": uret(globals())
