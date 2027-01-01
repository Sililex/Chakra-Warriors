# Kugutsu Suiton: Yōame no Mai v2 (Suiton rehberi kart 096): göğe püsküren jet, tepede açılıp yassı bıçak damlalar halinde iner. Palet J.
# Parçalar: fiskin (yukarı jet: beyaz basınç başı + incelen gövde, +Y = Godot -Z ileri, kuyruk 3 m geride) · tepe (tepe noktasında açılan
# şemsiye gibi bıçak dilleri) · bicak (düşen yassı bıçak damla, Godot +Y boyunca) · cizik (yerde kısa çizik sıçrama) · ip (çakra ipi demeti, 1 m)
# · islak dokusu. Çıkış: godot/data/fx_kugutsu_suiton_yoame.bin
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from s091_yardim import *

basla(96)

# jet: baş (Y=0) beyaz yassı basınç cephesi, geriye 3 m incelen gövde, yüzeyde sarmal köpük şeritleri
fs = boru([Vector((0, 0.25, 0)), Vector((0, -0.5, 0)), Vector((0.05, -1.5, 0.03)), Vector((-0.04, -3.0, 0))],
          lambda u: 0.3 * (1 - u) ** 0.6 * (min(1.0, (u + 0.04) / 0.1) ** 0.5) + 0.02, nu=16, nv=10,
          foam=lambda u, v: 0.85 if u < 0.12 else (0.7 if ((v * 3 + u * 4) % 1.0) < 0.14 else 0.0), alfa=lambda u, v: 1.0 - 0.8 * u, faz=0.2)
fs.kur("fiskin")

# tepe: şemsiye gibi dışa ve aşağı açılan bıçak dilleri
tp = Su()
for k in range(12):
    a = k / 12 * math.tau + random.uniform(-0.15, 0.15)
    boy = random.uniform(1.4, 2.4)
    pts = [Vector((math.cos(a) * boy * t, math.sin(a) * boy * t, 0.3 * t - 0.9 * t * t)) for t in (0, 0.33, 0.66, 1.0)]
    tp.ekle(boru(pts, lambda u: 0.14 * (1 - u) ** 0.8 + 0.008, nu=8, nv=6, bas=0.35, foam=lambda u, v: 0.8 if u > 0.6 else 0.0,
                 alfa=lambda u, v: 1.0 - 0.8 * u, faz=random.random()))
tp.ekle(yuzey(lambda u, v: (Vector((math.cos(v * math.tau) * 0.35 * math.sin(math.pi * u), math.sin(v * math.tau) * 0.35 * math.sin(math.pi * u),
                                    0.2 * math.cos(math.pi * u))), 0.0, 0.8 if u < 0.4 else 0.0, 0.3, 1.0), 6, 10))
tp.kur("tepe")

# bıçak damla: yassı, iki ucu keskin (Blender Z = Godot +Y), alt uç beyaz kenarlı
bc = boru([Vector((0, 0, 0.28)), Vector((0, 0, 0.0)), Vector((0, 0, -0.28))], lambda u: 0.07 * math.sin(math.pi * u) ** 0.8 + 0.004,
          nu=6, nv=6, bas=0.22, foam=lambda u, v: 0.8 if u > 0.75 else 0.0, faz=0.5)
bc.kur("bicak")


# çizik: yerde +Y boyunca uzayan kısa sıçrama, ön dudağı kalkık
def cz(u, v):
    a = v * math.tau
    gen = 0.12 * math.sin(math.pi * u) ** 0.6
    x = math.cos(a) * gen
    z = max(0.0, math.sin(a)) * (0.05 + 0.25 * u ** 3) + 0.01
    return Vector((x, 0.9 * u, z)), u, 0.8 if u > 0.65 else 0.0, 0.6, 1.0 - 0.8 * u


yuzey(cz, 8, 8).kur("cizik")

# çakra ipi demeti: üç ince iplik, hafif sarmal (+Y boyunca 1 m; oyunda boyu uzatılır)
ip = Su()
for k in range(3):
    ip.ekle(boru([Vector((0.012 * math.cos(k * 2.1 + t * 9), t, 0.012 * math.sin(k * 2.1 + t * 9))) for t in (0, 0.25, 0.5, 0.75, 1.0)],
                 lambda u: 0.006, nu=10, nv=4, uc=False, foam=lambda u, v: 0.9 if (u * 7 + k * 0.3) % 1.0 < 0.3 else 0.0, faz=k * 0.3))
ip.kur("ip")

disa_aktar("kugutsu_suiton_yoame", {"islak": islak_doku(256, 5.7, golcuk=True)})
if "--onizle" in sys.argv:
    onizle_su("kugutsu_suiton_yoame", "sJ", yerlesim={"fiskin": (-3, 0, 1), "tepe": (1, 0, 1), "bicak": (4, 0, 1), "cizik": (5, 0, 0), "ip": (6, 0, 0)},
              acilar=[("yan", (1.5, -12, 2), (1.5, 0, 0.5), 11.0), ("capraz", (8, -8, 6), (1.5, 0, 0.5), 11.0)])
