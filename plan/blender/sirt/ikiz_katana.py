"""Çapraz ikiz katana (tür: ikiz_katana). ÖZGÜN: hafif kavisli cilalı kınlar (oyuncu rengi), dört yapraklı delikli siperler, deri sırt plakası, sarkan sageo uçları."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sirt_kit import *

E = Esya("ikiz_katana"); E.yerlestir()
g = E.o
Z = V(0, 0, 1)
for no, sx in enumerate((1, -1)):
    h = V(0.42 * sx, 1.0, 0).normalized(); w = h.cross(Z).normalized() * -sx           # w: kavisin dışı
    C = V(0, 0.005, -0.026 - 0.044 * no)
    def yol(t, C=C, h=h, w=w):                                                        # t: 0 siper; + kabza, - kın ucu (metre)
        k = (t + 0.20) / 0.45
        return C + h * (0.235 + t) - w * 0.016 * (k * k - 0.2)
    def M_(t):
        d = (yol(t + 0.01) - yol(t - 0.01)).normalized(); return eksen(yol(t), d, Z)
    # kın
    ts = [-0.006, -0.03, -0.12, -0.22, -0.32, -0.42, -0.52, -0.605]
    boru(g, [yol(t) for t in ts], [1.05, 1.0, 1.0, 0.98, 0.96, 0.92, 0.87, 0.82], "cila", 10, uc0=False, uc1=False, yassi=(0.0155, 0.0235), t0=0.25, t1=1.25)
    donel(g, [(1.0, -0.022), (1.13, -0.020), (1.15, 0.0000), (0.98, 0.0020)], 10, "demir", M_(0), sx=0.0245, sy=0.0168, keskin=(1, 2))              # ağız bileziği
    donel(g, [(0.0, -0.034), (0.55, -0.030), (0.88, -0.014), (1.02, 0.010), (1.04, 0.040), (0.94, 0.042)], 10, "demir", M_(-0.600), sx=0.0205, sy=0.0140, keskin=(4,))   # uç demiri
    for t in (-0.165, -0.375):
        donel(g, [(0.98, -0.011), (1.10, -0.009), (1.10, 0.009), (0.98, 0.011)], 10, "pirinc", M_(t), sx=0.0235, sy=0.0158, keskin=(1, 2))
    kutu(g, M_(-0.105) @ Matrix.Translation(V(0, 0, -0.0185)), 0.014, 0.034, 0.012, "ahsap_koyu", 0.003)                                          # kurikata
    for t in (-0.085, -0.098, -0.112, -0.125):                                                                                                # sageo sargısı
        Mq = M_(t); boru(g, [Mq @ V(x * 1.0, 0.0025 * math.sin(q), z) for q, (x, z) in enumerate(daire(1.0, 12, 0.0268, 0.0188))], 0.0038, "kordon_koyu", 4, kapali=True, boy=0.09)
    # siper: dört yaprak, iki hilal delik
    Mt = M_(0.004)
    dis = [((0.041 + 0.0042 * math.cos(4 * a)) * math.cos(a), (0.041 + 0.0042 * math.cos(4 * a)) * math.sin(a)) for a in [2 * math.pi * q / 28 for q in range(28)]]
    def hilal(s):
        o = [(s * 0.0305 + 0.0052 * math.cos(b) * s, 0.0125 * math.sin(b)) for b in [math.pi * (-0.5 + q / 4) for q in range(5)]]
        return o + [(s * 0.0290 + 0.0008 * math.cos(b) * s, 0.0095 * math.sin(b)) for b in (math.pi * 0.25, 0, -math.pi * 0.25)]
    slab(g, dis, [hilal(1), hilal(-1)], 0.0065, lambda u, v, q: Mt @ V(u, q, v), "demir", "demir", bevel=0.0013)
    donel(g, [(0.90, 0.0010), (1.12, 0.0030), (1.10, 0.022), (0.95, 0.0235)], 10, "pirinc", M_(0.004), sx=0.0215, sy=0.0152, keskin=(1, 2))        # fuchi
    ks = [0.022, 0.07, 0.13, 0.19, 0.236]
    boru(g, [yol(t) for t in ks], [1.0, 0.95, 0.92, 0.95, 1.02], "ito", 10, uc0=False, uc1=False, yassi=(0.0150, 0.0205), t0=0.25, t1=1.25)
    donel(g, [(1.0, -0.006), (1.12, -0.004), (1.10, 0.010), (0.70, 0.018), (0.0, 0.020)], 10, "demir", M_(0.236), sx=0.0205, sy=0.0152, keskin=(1,))  # kashira
    for s_, t in ((-1, 0.095), (1, 0.155)):                                                                                                   # menuki
        donel(g, [(0.0, 0.013), (0.0042, 0.007), (0.0045, -0.006), (0.0, -0.013)], 6, "pirinc", M_(t) @ Matrix.Translation(V(0.002 * s_, 0, -0.0145)))
    # kını plakaya bağlayan deri ilmek
    for t in (-0.285, -0.182) if no else (-0.300, -0.170):
        kusat(g, M_(t), daire(1.0, 14, 0.0252, 0.0172), 0.026, 0.0038, "deri_kayis", boy=None)
    sarkan_puskul(E, M_(-0.105) @ V(0.004, -0.012, -0.0235), 0.150, 0.0085, "kordon_koyu", "puskul_koyu", "pirinc", 0.0036)
# sırt plakası: iki kat deri, dikişli kenar, ortada demir halka
pl = [(math.cos(a) * (0.066 + 0.012 * math.cos(4 * a)), math.sin(a) * (0.066 + 0.012 * math.cos(4 * a))) for a in [math.pi / 4 + 2 * math.pi * q / 24 for q in range(24)]]
slab(g, pl, [], 0.009, lambda u, v, q: V(u, 0.005 + v, -0.0065 + q), "deri", "deri", bevel=0.002)
C2 = V(0, 0.005, -0.092)
slab(g, [(x * 0.62, y * 0.62) for x, y in pl], [], 0.007, lambda u, v, q: C2 + V(u, v, q), "deri", "deri", bevel=0.002)
halka(g, C2 + V(0, 0, -0.005), V(0, 0, 1), 0.020, 0.0036, "demir", 16, 5)
for q in range(4):
    a = math.pi / 4 + q * math.pi / 2; d = V(math.cos(a), math.sin(a), 0)
    donel(g, [(0.0055, 0.0), (0.0048, 0.0028), (0.0, 0.0038)], 7, "pirinc", eksen(C2 + d * 0.038 + V(0, 0, -0.003), V(0, 0, -1)))
    yn = d.cross(Z)
    serit(g, [C2 + d * 0.030 + V(0, 0, 0.001), C2 + d * 0.052 + V(0, 0, 0.012), C2 + d * 0.066 + V(0, 0, 0.045), C2 + d * 0.062 + V(0, 0, 0.082)], yn, 0.026, 0.004, "deri_kayis", dis=d - Z, s1=0.2)
for c in "mf":
    kosum(E, c, plaka=(0.040, 0.005, 0.045))
E.cikar()
