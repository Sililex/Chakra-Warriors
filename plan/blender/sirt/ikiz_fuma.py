"""İkiz fūma shuriken (tür: ikiz_fuma). ÖZGÜN: farklı boyda iki dört kanatlı dev shuriken; kanatlar kavisli ve yarıklı, göbek halkası bez sarılı (oyuncu rengi); çapraz iki deri kuşak ve omurga yastığı."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sirt_kit import *

E = Esya("ikiz_fuma"); E.yerlestir()
g = E.o
def fuma(o, R, don, egx, kiv, hub):
    """R uç yarıçapı, don dönüş, kiv dönüş yönü (1 / -1: kanat aynalı)"""
    F = Matrix.Translation(o) @ Matrix.Rotation(egx, 4, 'X') @ Matrix.Rotation(don, 4, 'Z')
    k = R / 0.25
    for q in range(4):
        Q = F @ Matrix.Rotation(q * math.pi / 2, 4, 'Z') @ Matrix.Translation(V(0, 0, 0.0022 if q % 2 else -0.0022))
        # kanat: kökte dar, ortada karınlı, uçta kıvrık; +y dışarı
        sr = [(-0.020, 0.040), (-0.030, 0.085), (-0.034, 0.130), (-0.026, 0.180), (-0.004, 0.225), (0.032, 0.252)]
        ag = [(0.026, 0.222), (0.026, 0.180), (0.031, 0.140), (0.046, 0.108), (0.030, 0.085), (0.020, 0.040)]
        ol_ = [(x * k * kiv, y * k) for x, y in sr + ag]
        dl = [(x * k * kiv, y * k) for x, y in ((-0.012, 0.094), (-0.017, 0.130), (-0.010, 0.166), (0.000, 0.176), (0.000, 0.140), (0.004, 0.100))]
        slab(g, ol_, [dl], 0.0100, lambda u, v, w, Q=Q: Q @ V(u, v, w), "kilic_yuz", "celik", "celik", bevel=0.0016, edge_w=[0, 1, 1, 1, 1, 0.5, 0.6, 1, 1, 0.5, 0, 0], grind=0.0085,
             flat_uv=lambda u, v: (min(1, max(0, v / (0.255 * k))), min(0.62, max(0.03, 0.30 + u * kiv / (0.10 * k) * 0.55))))
        donel(g, [(0.0082, 0.0), (0.0074, 0.0040), (0.0, 0.0055)], 7, "pirinc", eksen(Q @ V(0, 0.052 * k, -0.0050), F.to_3x3() @ V(0, 0, -1)))
    r = hub * k                                                      # göbek: sarılı halka + iki metal plaka
    halka(g, F @ V(0, 0, 0), F.to_3x3() @ V(0, 0, 1), r, 0.0125 * k, "sargi", 18, 7, boy=0.28)
    for a in (0.4, 2.5, 4.6):
        p = F @ V(math.sin(a) * r, math.cos(a) * r, 0); t = F.to_3x3() @ V(math.cos(a), -math.sin(a), 0)
        boru(g, [p - t * 0.007 * k, p + t * 0.007 * k], 0.0142 * k, "deri", 8, uc0=True, uc1=True)
    return F
F2 = fuma(V(0.070, -0.135, -0.034), 0.225, 0.42, 0.05, -1.0, 0.040)
F1 = fuma(V(-0.062, 0.030, -0.066), 0.258, 0.12, 0.03, 1.0, 0.040)
# göbeklerden geçen kilit mili ve onları tutan deri dil
for F, d, m in ((F1, 0.058, "pirinc"), (F2, 0.026, "demir")):
    o = F.translation
    boru(g, [V(o.x, o.y, -0.006), V(o.x, o.y, o.z - 0.012)], 0.0130, "ahsap_koyu", 8)
    donel(g, [(0.0, 0.0), (0.0225, 0.0), (0.0225, 0.0045), (0.0150, 0.0085), (0.0, 0.0095)], 9, m, eksen(V(o.x, o.y, o.z - 0.0115), V(0, 0, -1)), keskin=(1, 2))
# omurga yastığı: iki göbeği birleştiren kemik biçimli deri
yst = [(-0.105, 0.052), (-0.080, 0.080), (-0.040, 0.076), (0.006, 0.020), (0.062, -0.070), (0.105, -0.098), (0.118, -0.140), (0.096, -0.178), (0.052, -0.184), (0.022, -0.150), (-0.030, -0.066), (-0.085, -0.012), (-0.110, 0.018)]
slab(g, yst, [], 0.0140, lambda u, v, w: V(u, v, -0.010 + w), "deri", "deri", bevel=0.0035)
for c in "mf":
    capraz(E, c, 0.046, "kusak", 1, 0.0052, 0.0030, 4, 0.75, tokali=False, kiv=0.0018, oy=-0.030)
    capraz(E, c, 0.046, "deri_kayis", -1, 0.0110, 0.0008, 3, 0.55, "demir", oy=-0.030)
E.cikar()
