"""Nodachi (tür: nodachi). ÖZGÜN: boy uzunluğunda kavisli kılıç; kının üstü cilalı (oyuncu rengi) ve rattan bileziklı, altı bağcıklı deri yağmurluk; damla delikli yuvarlak siper; çift örme ip askı."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sirt_kit import *

E = Esya("nodachi"); E.yerlestir()
g = E.o
h = V(-0.66, 1.0, 0).normalized(); w = h.cross(V(0, 0, 1)).normalized(); C = V(0.012, -0.010, -0.046)
def yol(t):
    k = (t + 0.26) / 0.58; return C + h * (0.235 + t) + w * 0.050 * (k * k - 0.25)
M_ = lambda t: cerceve(yol(t), yol(t + 0.01) - yol(t - 0.01))
# kın: üst cilalı, alt deri kılıf
ts = [-0.004, -0.08, -0.17, -0.26, -0.35, -0.44]
boru(g, [yol(t) for t in ts], 1.0, "cila", 10, uc0=False, uc1=False, yassi=(0.0170, 0.0265), t0=0.25, t1=1.25)
ts = [-0.415, -0.43, -0.52, -0.61, -0.70, -0.78, -0.855]
boru(g, [yol(t) for t in ts], [0.98, 1.10, 1.10, 1.07, 1.03, 0.98, 0.90], "deri", 10, uc0=False, uc1=False, yassi=(0.0180, 0.0275), t0=0.25, t1=1.25, boy=0.16)
donel(g, [(0.98, -0.020), (1.12, -0.018), (1.14, 0.0), (0.98, 0.002)], 10, "demir", M_(0), sx=0.0275, sy=0.0182, keskin=(1, 2))
donel(g, [(0.0, -0.040), (0.60, -0.036), (0.95, -0.016), (1.06, 0.016), (1.08, 0.036), (0.92, 0.038)], 10, "demir", M_(-0.850), sx=0.0245, sy=0.0162, keskin=(4,))
for t0 in (-0.105, -0.245, -0.385):                                  # üçlü rattan bilezikler
    for q in (-1, 0, 1):
        Mq = M_(t0 + q * 0.0085); boru(g, [Mq @ V(x, 0, z) for x, z in daire(1.0, 12, 0.0285, 0.0190)], 0.0043, "halat", 4, kapali=True, boy=0.11)
for q in range(6):                                                   # deri kılıfın çapraz bağcığı (dışa bakan yüz)
    a, b = M_(-0.452 - q * 0.058), M_(-0.452 - (q + 1) * 0.058)
    for sx in (-1, 1):
        boru(g, [a @ V(0.013 * sx, 0, -0.0190), b @ V(-0.013 * sx, 0, -0.0190)], 0.0022, "kordon_koyu", 4, uc0=False, uc1=False, boy=0.09)
    for sx in (-1, 1):
        donel(g, [(0.0042, 0.0), (0.0034, 0.0022), (0.0, 0.0028)], 6, "pirinc", eksen(a @ V(0.013 * sx, 0, -0.0186), V(0, 0, -1)))
# siper: yuvarlak, dört damla delik
Mt = M_(0.006)
def damla(a):
    c, s = math.cos(a), math.sin(a); o = []
    for x, y in ((0.041, 0.0), (0.036, 0.0062), (0.030, 0.0050), (0.0265, 0.0), (0.030, -0.0050), (0.036, -0.0062)):
        o.append((x * c - y * s, x * s + y * c))
    return o
slab(g, [(math.cos(a) * 0.052, math.sin(a) * 0.052) for a in [2 * math.pi * q / 24 for q in range(24)]], [damla(math.pi / 4 + q * math.pi / 2) for q in range(4)], 0.0070, lambda u, v, q: Mt @ V(u, q, v), "demir", "demir", bevel=0.0014)
donel(g, [(0.90, 0.001), (1.12, 0.003), (1.10, 0.024), (0.95, 0.026)], 10, "pirinc", M_(0.006), sx=0.0225, sy=0.0162, keskin=(1, 2))
# kabza: iki el boyu, oyuncu renginde sarmal bez; ortada deri bilezik
kabza(g, M_, 0.028, 0.345, "sargi", (0.0160, 0.0212), 6)
for t in (0.130, 0.245):
    donel(g, [(0.96, -0.008), (1.08, -0.007), (1.08, 0.007), (0.96, 0.008)], 10, "deri", M_(t), sx=0.0212, sy=0.0162, keskin=(1, 2))
donel(g, [(1.0, -0.008), (1.14, -0.006), (1.12, 0.014), (0.72, 0.024), (0.0, 0.026)], 10, "pirinc", M_(0.345), sx=0.0212, sy=0.0162, keskin=(1,))
halka(g, M_(0.345) @ V(0, 0.034, 0), V(0, 0, 1), 0.0115, 0.0030, "demir", 12, 5)
# ilmek + sageo püskülü
kutu(g, M_(-0.060) @ Matrix.Translation(V(0, 0, -0.0200)), 0.015, 0.036, 0.012, "ahsap_koyu", 0.003)
sarkan_puskul(E, M_(-0.060) @ V(-0.006, -0.016, -0.0265), 0.235, 0.0125, "kordon", "puskul", "pirinc", 0.0040, kat=2)
# askıya bağlayan deri ilmekler + sırt pedi
for t in (-0.170, -0.330):
    kusat(g, M_(t), dortgen(0.0305, 0.0215, 0.012), 0.034, 0.0042, "deri_kayis", boy=None)
    serit(g, [M_(t) @ V(0, 0.030, 0.026), M_(t) @ V(0, 0.0, 0.024), M_(t) @ V(0, -0.030, 0.026)], M_(t).to_3x3() @ V(1, 0, 0), 0.050, 0.018, "deri", dis=V(0, 0, 1))
for c in "mf":                                                       # yan yana iki örme ip
    for q in (0, 1):
        P, N, Mt, i = capraz(E, c, 0.0200, "kordon_koyu", 1, 0.0035, 0.0075, 4, 0.09, tokali=False, oy=-0.018 - 0.030 * q, egim=(0.125, 0.165), n=46)
    k = E.kay[c]; k.tut(i)                                           # önde ipleri tutan tahta sürgü
    ol = E.gv[c].olc; My = Mt @ Matrix.Translation(V(0.0115 * ol, 0, -0.002)) @ Matrix.Diagonal((ol, ol, ol, 1))
    donel(k, [(0.0, -0.020), (0.95, -0.017), (1.05, 0.0), (0.95, 0.017), (0.0, 0.020)], 12, "ahsap_koyu", My, sx=0.034, sy=0.013, tt=1); k.tut()
E.cikar()
