# Katon: Enshōdan no Jutsu v2 (Katon rehberi kart 54): aynı çıkıştan yükselip hedefin üstüne kıvrılan kavisli atışlar.
# Parçalar: bas (burnu hız yönüne bakan sıkı alev başı, +Y önde), serit (arkada üç ince şerit, kök Y=0 uç Y=-1; oyunda yükselişte kısa,
# tepe noktasında ince, dalışta uzun), halka (dikey temasta dar halka + yukarı diller), iz (küçük yanık dokusu).
# Dört atış küçük bütçeyi paylaşır (atış başına ~650 üçgen). Çıkış: godot/data/fx_katon_enshodan.bin
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from v2_kit import *

basla(54)

# ---------------------------------------------------------------- 1) baş: önü sivri damla (burun +Y), iki yandan geriye yatan kısa kanat dili
b = Yap()
b.ekle(kutle("_", 0.32, -0.42, 0.2, 0.82, loblar=3, kivrim=5, lob_guc=0.22, kiv_guc=0.05, gurultu=0.03, basik=1.4, evre=0.15, m=10, n=7))
for s in (-1, 1):
    p0 = Vector((s * 0.14, 0.0, 0.03))
    yol = egri(p0, Vector((s * 0.55, -0.6, 0.15)).normalized(), 0.45, 1.8, n=6, dalga=0.2, evre=0.3 + s * 0.2)
    b.ekle(tup(yol, lambda u: (0.08 * (1 - u) ** 0.8 + 0.006, 0.08 * (1 - u) ** 0.8 + 0.006), m=5, bas=0.45, ton=0.55))
b.kur("bas")

# ---------------------------------------------------------------- 2) şerit: üç ince, dolanan şerit (kök Y=0 → uç Y=-1)
s_ = Yap()
for k in range(3):
    a0 = k / 3 * math.tau
    ev = random.random()
    pts = []
    for i in range(10):
        u = i / 9
        a = a0 + u * 2.6
        r = 0.1 * (1 - u) + 0.06 * math.sin(u * 7 + ev * 5)
        pts.append(Vector((math.cos(a) * r, -u, math.sin(a) * r)))
    s_.ekle(tup(pts, lambda u: (0.09 * (1 - u) ** 0.7 + 0.005, 0.09 * (1 - u) ** 0.7 + 0.005), m=4, bas=0.3, ton=0.6 - k * 0.07, evre=ev, dondur=1.0))
s_.kur("serit")

# ---------------------------------------------------------------- 3) halka: dar halka (yarıçap 0.5) + yukarı sıçrayan kısa diller (dikey temas)
random.seed(540)
h = Yap()
cember = [Vector((math.cos(i / 20 * math.tau) * 0.5, math.sin(i / 20 * math.tau) * 0.5, 0.04)) for i in range(22)]
h.ekle(tup(cember, lambda u: (0.1, 0.1), m=5, bas=0.5, ton=0.7))
for i in range(8):
    a = i / 8 * math.tau + random.uniform(-0.2, 0.2)
    dr = Vector((math.cos(a), math.sin(a), 0))
    boy = random.uniform(0.6, 1.0)
    pts = [dr * (0.5 + 0.18 * u) + Vector((0, 0, boy * u)) for u in [j / 6 for j in range(7)]]
    h.ekle(tup(pts, lambda u: (0.11 * (1 - u) ** 0.7 + 0.006, 0.11 * (1 - u) ** 0.7 + 0.006), m=5, bas=0.5, ton=0.6, evre=i / 8))
h.kur("halka")

# ---------------------------------------------------------------- yanık dokusu: küçük, dar halkalı leke (ortası açık kahve, halka koyu)
S = 128
px = [0.0] * (S * S * 4)
for yy in range(S):
    for xx in range(S):
        x = xx / S * 2 - 1; z = yy / S * 2 - 1
        r = math.hypot(x, z); a = math.atan2(z, x)
        sinir = 0.72 + 0.1 * noise.noise(Vector((math.cos(a) * 2, math.sin(a) * 2, 0.4))) + 0.05 * math.sin(a * 8)
        i = (yy * S + xx) * 4
        if r < sinir:
            k = r / sinir
            ton = 0.06 if 0.55 < k < 0.85 else 0.15
            px[i:i + 4] = [ton * 1.2, ton * 0.85, ton * 0.6, 0.9 if k < 0.9 else 0.55]
disa_aktar("katon_enshodan", {"iz": (S, px)})
if "--onizle" in sys.argv:
    onizle("katon_enshodan", "F", yerlesim={"bas": (0, 0, 0), "serit": (0, -0.3, 0), "halka": (2.2, 0, -0.3)},
           acilar=[("yan", (1, 0, 7), (1, -0.5, 0), 4.0), ("capraz", (-2.5, 2.5, 2.0), (1, -0.6, 0), 4.0)])
