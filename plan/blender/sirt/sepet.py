"""Hasır sırt sepeti (tür: sepet). ÖZGÜN: iki-iki örgülü bambu gövde (oyuncu rengi), sırta yaslanan yüzü yassı, burma halat ağız, bambu dikme ve çemberler,
içinde çiçekli bohça, ot demeti ve bambu matara; örme saman askılar."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sirt_kit import *

E = Esya("sepet"); E.yerlestir()
g = E.o
O = V(0, 0, -0.128)
M = eksen(O, V(0, 1.0, -0.055))
A, B = 1.0, 0.76                                             # yan / derinlik oranı
yas = lambda a: 1 - 0.20 * max(0.0, math.cos(a)) ** 1.5      # sırta yaslanan yüz yassı
PR = [(0.118, -0.300), (0.134, -0.285), (0.145, -0.220), (0.155, -0.130), (0.163, -0.040), (0.168, 0.040), (0.170, 0.088)]
f = lambda i, a, r, y: (r * yas(a) * (1 + 0.010 * math.sin(a * 3 + y * 25)), y)
def rr(y):
    for p, q in zip(PR, PR[1:]):
        if p[1] <= y <= q[1]:
            return p[0] + (q[0] - p[0]) * (y - p[1]) / (q[1] - p[1])
    return PR[-1][0]
nk = lambda a, y, pay=0.0: M @ V(math.sin(a) * (rr(y) * yas(a) + pay) * A, y, math.cos(a) * (rr(y) * yas(a) + pay) * B)
# dış yüz, ağız ve karanlık iç yüz TEK yüzey: iç yüzler içeri bakar (sepetin içi delik görünmez)
IC = [(0.160, 0.090), (0.152, 0.040), (0.0, 0.036)]
bo = lambda q: sum(math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(q, q[1:]))
donel(g, PR + IC, 28, lambda i: "orgu" if i < len(PR) - 1 else "karanlik", M, sx=A, sy=B, rf=f, uc0=True, ucb="bambu", tt=4, s1=bo(PR + IC) / bo(PR), keskin=(len(PR) - 1,))
# çemberler, dikmeler, ağız
cember = lambda y, pay, n=26: [nk(2 * math.pi * q / n, y, pay) for q in range(n)]
for y, r in ((-0.286, 0.0085), (-0.070, 0.0052), (-0.056, 0.0052)):
    boru(g, cember(y, 0.003), r, "bambu", 5, kapali=True, boy=0.16)
for q in range(8):
    a = 2 * math.pi * (q + 0.5) / 8
    boru(g, [nk(a, y, 0.0045) for y in (-0.292, -0.180, -0.063, 0.080)], 0.0062, "bambu", 5, uc0=True, uc1=False, boy=0.16)
    d = nk(a, -0.063, 0.011)                                 # çemberi dikmeye bağlayan düğüm
    donel(g, [(0.0, 0.0125), (0.0095, 0.007), (0.0105, -0.004), (0.0, -0.0125)], 6, "halat", eksen(d, V(math.cos(a), 0.6, -math.sin(a))))
for st_ in range(2):                                         # burma halat ağız: iki kol
    n = 44
    pts = []
    for q in range(n):
        a = 2 * math.pi * q / n; b = a * 11 + st_ * math.pi
        p = nk(a, 0.088, 0.002); dis = (p - M @ V(0, 0.088, 0)).normalized()
        pts.append(p + dis * math.cos(b) * 0.0062 + V(0, 1, 0) * math.sin(b) * 0.0062)
    boru(g, pts, 0.0082, "halat", 5, kapali=True, boy=0.11)
# bohça: düğümlü çiçekli bez
bM = eksen(M @ V(-0.045, 0.072, 0.0), V(-0.05, 1, 0.02))
donel(g, [(0.050, -0.030), (0.093, 0.000), (0.098, 0.034), (0.074, 0.066), (0.036, 0.084), (0.017, 0.094)], 16, "bohca", bM, sy=0.86,
      rf=lambda i, a, r, y: (r * (1 + 0.05 * math.sin(a * 4 + i * 0.8) + 0.03 * math.sin(a * 9)), y), tt=2)
donel(g, [(0.0, 0.016), (0.016, 0.009), (0.019, -0.002), (0.013, -0.013)], 10, "bohca", bM @ Matrix.Translation(V(0, 0.103, 0)), s1=0.25)
for sx, dz in ((-1, -0.3), (1, 0.25)):
    ku = [bM @ V(0.006 * sx, 0.103, 0), bM @ V(0.030 * sx, 0.124, dz * 0.02), bM @ V(0.055 * sx, 0.122, dz * 0.05), bM @ V(0.076 * sx, 0.106, dz * 0.08)]
    serit(g, catmull(ku, 2), V(0, 0.35, 1), lambda t: 0.016 + 0.040 * math.sin(math.pi * min(1, t * 0.72 + 0.12)), 0.005, "bohca", nw=2, dis=V(0, 1, 0), s1=0.6, bom=0.003)
# ot demeti
for q in range(11):
    r = (q * 0.618) % 1.0; a = q * 2.4
    k0 = M @ V(0.088 + 0.012 * math.cos(a), 0.030, 0.012 * math.sin(a) - 0.012)
    eg = V(0.050 * math.cos(a) + 0.030, 0.0, 0.055 * math.sin(a) - 0.012); bo = 0.125 + 0.070 * r
    yl = [k0, k0 + V(eg.x * 0.25, bo * 0.45, eg.z * 0.25), k0 + V(eg.x * 0.65, bo * 0.85, eg.z * 0.65), k0 + V(eg.x * 1.25, bo * 1.02, eg.z * 1.25)]
    serit(g, yl, V(-math.sin(a), 0.05, math.cos(a)), lambda t, w=0.015 + 0.006 * r: w * (0.45 + 1.1 * t) * (1 - t ** 3 * 0.92), 0.0014, "ot", dis=V(math.cos(a), 0.4, math.sin(a)))
# bambu matara
mM = eksen(M @ V(0.052, 0.045, 0.052), V(0.16, 1, -0.05))
donel(g, [(0.023, -0.03), (0.024, 0.052), (0.0262, 0.056), (0.024, 0.060), (0.0235, 0.086), (0.018, 0.090)], 10, "bambu", mM, uc1=True, tt=1)
donel(g, [(0.011, 0.089), (0.012, 0.104), (0.0, 0.106)], 8, "mantar", mM)
sarkan_puskul(E, nk(math.pi * 1.22, -0.063, 0.013) + V(0, -0.010, 0), 0.150, 0.0115, "kordon", "puskul", "ahsap")
for c in "mf":
    askilar(E, c, (0.082, 0.070, -0.022), (0.098, -0.262, -0.040), en=0.040, bolge="hasir_serit", kal=0.0070, boy=0.20, nw=2)
E.cikar()
