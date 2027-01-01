"""Dev savaş yelpazesi, kapalı (tür: dev_yelpaze). ÖZGÜN: kiremit uçlu, rüzgâr çizgili kâğıt; cilalı kalın yan çubuklar (oyuncu rengi), demir pabuç ve uçlar,
iki deri kelepçeyle çapraz askıya bağlı; sap halkasında püskül."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sirt_kit import *

E = Esya("dev_yelpaze"); E.yerlestir()
g = E.o
T = 0.040                                                   # yarı kalınlık
AX = V(-0.50, 1.0, 0).normalized()
M = eksen(V(0.0, -0.045, -(T + 0.016)), AX)                 # yerel y: sap -> uç, x: en, z: derinlik (+ sırta)
Y0, Y1 = -0.49, 0.47
hw = lambda y: 0.026 + (y - Y0) / (Y1 - Y0) * 0.052         # katlı kâğıdın yarı eni
KAT = 7


def akordeon(y0, y1, dy, carp, bolge, tz, girinti, s0, s1, ucy=0.0):
    """Üst üste katlanmış yapraklar: iki yanı testere dişi kapalı kesit"""
    st = [y0 + (y1 - y0) * k / dy for k in range(dy + 1)]
    H = []
    for k, y in enumerate(st):
        w = hw(y) * carp; r = []
        z = [tz - 2 * tz * q / (2 * KAT) for q in range(2 * KAT + 1)]
        for q in range(2 * KAT + 1):
            r.append((w - (girinti if q % 2 else 0), z[q]))
        for q in range(2 * KAT, -1, -1):
            r.append((-w + (girinti if q % 2 else 0), z[q]))
        H.append([g.vert(M @ V(x, y + (ucy * (1 - (x / w) ** 2) if k == dy else 0), zz)) for x, zz in r])
    n = len(H[0]); m = 2 * KAT + 1
    for k in range(dy):
        a, b = s0 + (s1 - s0) * k / dy, s0 + (s1 - s0) * (k + 1) / dy
        for q in range(n):
            p = (q + 1) % n
            if q == m - 1 or q == n - 1: ta, tb = 0.02, 0.98               # geniş yüzler
            else:
                u = q % m; ta, tb = (0.30, 0.42) if u % 2 == 0 else (0.62, 0.50)
            g.face([H[k][q], H[k][p], H[k + 1][p], H[k + 1][q]], [(a, ta), (a, tb), (b, tb), (b, ta)], bolge, smooth=False)
    for h, e, ters in ((H[0], s0, True), (H[-1], s1, False)):
        for q in range(m - 1):
            f = [h[q], h[q + 1], h[n - 2 - q], h[n - 1 - q]]
            c = 0.25 if q % 2 else 0.75
            g.face(f[::-1] if ters else f, [(e, c)] * 4, bolge, smooth=False)


akordeon(-0.185, Y1 - 0.012, 5, 1.0, "yelpaze_kagit", T - 0.0085, 0.0065, 0.0, 1.0, 0.010)
akordeon(Y0 + 0.035, -0.180, 3, 0.80, "ahsap", T - 0.0085, 0.0045, 0.0, 1.0)
for sz in (-1, 1):                                          # kalın yan çubuklar
    z0 = sz * (T - 0.004)
    ol_ = [(-hw(Y0) * 0.70, Y0 + 0.012), (0.0, Y0), (hw(Y0) * 0.70, Y0 + 0.012), (0.024, -0.36), (0.030, -0.10), (0.041, 0.30), (0.044, Y1 - 0.010), (0.030, Y1 + 0.008), (-0.030, Y1 + 0.008), (-0.044, Y1 - 0.010), (-0.041, 0.30), (-0.030, -0.10), (-0.024, -0.36)]
    slab(g, ol_, [], 0.0115, lambda u, v, q: M @ V(u, v, z0 + q), "cila", "cila", bevel=0.0028, flat_uv=lambda u, v: ((v - Y0) / (Y1 - Y0) * 0.98, 0.5 + u * 8))
    f = lambda a, b, e0, e1: [(-e0, a), (e0, a), (e1, b - 0.006), (e1 * 0.86, b), (-e1 * 0.86, b), (-e1, b - 0.006)]
    slab(g, f(Y1 - 0.075, Y1 + 0.012, 0.0455, 0.0475), [], 0.0165, lambda u, v, q: M @ V(u, v, z0 + q), "demir", "demir", bevel=0.0022)
    slab(g, f(Y0 - 0.004, Y0 + 0.085, 0.0215, 0.0270), [], 0.0165, lambda u, v, q: M @ V(u, v, z0 + q), "demir", "demir", bevel=0.0022)
    if sz < 0:                                              # dış yüz: pirinç perçinler ve oyma damla
        for y, x in ((Y1 - 0.055, 0.030), (Y1 - 0.055, -0.030), (Y0 + 0.066, 0.0)):
            donel(g, [(0.0055, 0.0), (0.0046, 0.0028), (0.0, 0.0036)], 7, "pirinc", eksen(M @ V(x, y, z0 - 0.0082), V(0, 0, -1)))
        for q, y in enumerate((0.345, 0.315, 0.288)):       # üç kakma şerit
            slab(g, [(-0.026 + q * 0.005, y - 0.0045), (0.026 - q * 0.005, y - 0.0045), (0.030 - q * 0.005, y + 0.0045), (-0.030 + q * 0.005, y + 0.0045)], [], 0.0030, lambda u, v, w_: M @ V(u, v, z0 - 0.0062 + w_), "pirinc", "pirinc", bevel=0.0008)
# mil
pv = M @ V(0, Y0 + 0.030, 0)
donel(g, [(0.0, -T - 0.0105), (0.0085, -T - 0.0095), (0.0110, -T - 0.0050), (0.0085, -T - 0.0010), (0.0085, T + 0.001), (0.0110, T + 0.004), (0.0, T + 0.0065)], 10, "pirinc", eksen(pv, V(0, 0, 1)))
halka(g, M @ V(0, Y0 + 0.006, 0), V(0, 0, 1), 0.028, 0.0036, "demir", 14, 5)
sarkan_puskul(E, M @ V(0, Y0 - 0.021, 0), 0.170, 0.014, "kordon_koyu", "puskul_koyu", "pirinc")


def dortgen(w, d, r=0.009):
    o = []
    for cx, cz, a0 in ((w - r, d - r, 0), (w - r, -d + r, 90), (-w + r, -d + r, 180), (-w + r, d - r, 270)):
        for q in (0, 45, 90):
            a = math.radians(a0 + q); o.append((cx + math.sin(a) * r, cz + math.cos(a) * r))
    return o


for y in (0.150, -0.235):                                   # deri kelepçeler + toka
    w = hw(y) + 0.0015 if y > -0.18 else max(hw(y) * 0.80, 0.0265) + 0.0012      # altta yalnız dar ahşap sapı sarar
    kusat(g, M @ Matrix.Translation(V(0, y, 0)), dortgen(w, T + 0.0020), 0.040, 0.0046, "deri_kayis", boy=0.55)
    Mt = M @ Matrix.Translation(V(0.004, y, -T - 0.0072)) @ Matrix((( 0, -1, 0, 0), (-1, 0, 0, 0), (0, 0, -1, 0), (0, 0, 0, 1)))
    toka(g, Mt, 0.046, 0.032)
for c in "mf":                                              # çapraz askı: sağ omuz -> sol böğür, yelpazenin ekseninde
    gv = E.gv[c]; k = E.kay[c]; w = lambda x, y, z, ol=gv.olc, cy=gv.ch.y: V(x * ol, cy + y * ol, z * ol)
    eng = Engel(gv); o = w(0, -0.030, 0); d = V(-0.115, 0.170, 0).normalized(); n = d.cross(V(0, 0, 1)).normalized()
    yol = [o + (d * math.cos(a) * 0.25 + V(0, 0, 1) * math.sin(a) * 0.20) * gv.olc for a in [2 * math.pi * q / 14 for q in range(14)]]
    P = gergin(eng, yol, 48, kapali=True, pay=0.004, duzlem=(o, n))
    N, _ = bant(k, eng, P, 0.044 * gv.olc, 0.0048, "deri_kayis", kapali=True, boy=0.55, nw=3, bom=0.0008)
    i = min(range(len(P)), key=lambda q: abs(P[q].y - w(0, 0.03, 0).y) + (9 if P[q].z < 0 else 0))
    t = (P[i + 1] - P[i - 1]).normalized(); m = (N[i] - t * N[i].dot(t)).normalized(); k.tut(i)
    Mt = Matrix((t.cross(m), t, m)).transposed().to_4x4(); Mt.translation = P[i] + m * 0.0060
    toka(k, Mt, 0.054 * gv.olc, 0.036 * gv.olc); k.tut()
E.cikar()
