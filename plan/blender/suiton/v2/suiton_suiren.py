# Suiton: Suiren no Jutsu v2 (Suiton rehberi kart 099): kavranan kabzadan uzayan berrak su kılıcı. Palet J.
# Parçalar (Blender +Z = Godot +Y = el kemiği boyu): kabza (yumruğu saran su sargısı) · bicak (ince, keskin kenarlı yassı bıçak, 0.95 m;
# kesici kenarda beyaz çizgi, sırtı dalgalı) · hilal (uç yörüngesinde kalan ince parlak hilal, yarıçap 1) · damla (kopan damla).
# Çıkış: godot/data/fx_suiton_suiren.bin
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from s091_yardim import *

basla(99)

# kabza: el çevresinde dönen kalın su halkası (bilekten parmaklara)
kb = Su()
for k in range(3):
    z = 0.02 + k * 0.05
    pts = [Vector((math.cos(a) * 0.065, math.sin(a) * 0.055, z + 0.012 * math.sin(a * 2 + k))) for a in [i / 12 * math.tau for i in range(13)]]
    kb.ekle(boru(pts, lambda u: 0.018 + 0.006 * math.sin(u * math.tau * 2), nu=16, nv=6, uc=False, foam=lambda u, v: 0.7 if (u * 4) % 1.0 < 0.18 else 0.0, faz=k * 0.3))
kb.kur("kabza")


# bıçak: u 0 kök (z=0.12) → 1 uç (z=1.07); kesit ince elips, +X kesici kenar
def bicak(u, v):
    a = v * math.tau
    z = 0.12 + 0.95 * u
    w = 0.045 * (1 - u) ** 0.55 * (min(1.0, (u + 0.03) / 0.08) ** 0.4) + 0.003
    th = 0.012 * (1 - u) ** 0.5 + 0.002
    ca, sa = math.cos(a), math.sin(a)
    kenar = ca > 0
    x = ca * w * (1.25 if kenar else 1.0) - (0.006 * math.sin(u * 20) if not kenar else 0.0)
    y = sa * th
    g = 0.88 if (ca > 0.82) else (0.7 if u > 0.93 else 0.0)
    return Vector((x, y, z)), 0.0 if kenar else u, g, 0.4, 1.0 - 0.7 * u


yuzey(bicak, 24, 12, kapali=True, kutup=False).kur("bicak")

# hilal: 100° yay, ince yassı şerit (XY düzleminde, yarıçap 1), ortası kalın uçları sivri, beyaz
hl = boru([Vector((math.cos(math.radians(a)), math.sin(math.radians(a)), 0)) for a in range(-50, 51, 10)],
          lambda u: 0.035 * math.sin(math.pi * u) ** 0.7 + 0.002, nu=20, nv=5, bas=0.3, foam=lambda u, v: 0.9, alfa=lambda u, v: u, faz=0.9)
hl.kur("hilal")

dm = yuzey(lambda u, v: (Vector((math.cos(v * math.tau) * 0.035 * math.sin(math.pi * u), math.sin(v * math.tau) * 0.035 * math.sin(math.pi * u),
                                 0.05 * math.cos(math.pi * u) - 0.02 * u)), u, 0.7 if u < 0.25 else 0.0, 0.3, 1.0), 6, 8)
dm.kur("damla")

disa_aktar("suiton_suiren", {})
if "--onizle" in sys.argv:
    onizle_su("suiton_suiren", "sJ", yerlesim={"hilal": (0.6, 0, 0.6), "damla": (-0.3, 0, 0.5)},
              acilar=[("on", (0.2, -4, 0.6), (0.2, 0, 0.6), 1.5), ("yan", (4, 0.5, 0.6), (0, 0, 0.6), 1.5)])
