# Suien: Ryūsō v2 (Suiton rehberi kart 103): topuk altından ileri atan yeşil su kızağı. Palet G.
# Kök = ayak altı (Blender +Y = gidiş yönü). Parçalar: yay (arka ayak altında sıkışan zümrüt yay), jet (ayaklardan geriye kama açan dar jet:
# iki yana ayrılan yassı tabaka + ortada yükselen ince kuyruk; A = arkaya doğru düşer), perde (durma anında öndeki ayağın kısa su perdesi),
# sacil (yan temasta dışa saçılan yelpaze), islak (ıslak leke dokusu). Çıkış: godot/data/fx_suien_ryuso.bin
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from s101_110_yardim import *

basla(103)

# ---- yay: arka ayak altında, yere yatık C kıvrımı (Ø ~0.9), dış kenarı köpüklü
pts = []
for i in range(12):
    t = i / 11
    a = math.radians(200 - 260 * t)
    r = 0.42 - 0.12 * t
    pts.append(Vector((math.cos(a) * r, -0.35 + math.sin(a) * r, 0.08 + 0.18 * t * (1 - t) * 4 * 0.5)))
cubuk(pts, lambda u: (0.13 * (1 - 0.6 * u) + 0.03, 0.08 * (1 - 0.5 * u) + 0.02), m=7,
      foam=lambda u, a: 0.75 if math.cos(a) > 0.55 or u > 0.85 else 0.0, alfa=lambda u: 1.0 - 0.6 * u).kur("yay")

# ---- jet: ayaklardan geriye 3.6 m; iki yassı kanat (V kama) + ortada yükselen kuyruk
jet = YA()
for s in (-1, 1):
    def kanat(u, v, s=s):
        y = -0.2 - 3.6 * u
        ac = 0.12 + 0.55 * u                       # kama açısı arkaya doğru açılır
        x = s * (0.08 + abs(y) * ac * (0.35 + 0.65 * v))
        z = 0.05 + 0.5 * v * u * (1 - 0.3 * u) + 0.05 * gn((u * 6, v * 3, s), 1.0, 1)
        kp = 0.78 if v > 0.82 else (0.62 if (u > 0.55 and gn((u * 9, v * 4, 0), 1.0, 2) > 0.25) else 0.0)
        return (Vector((x, y, z)), u, kp, (u * 2) % 1.0, 1.0 - u)
    w = yuzey(kanat, 14, 4)
    if s < 0:
        w.F = [tuple(reversed(f)) for f in w.F]
    jet.ekle(w)
kuyruk = [Vector((0.02 * math.sin(i * 1.3), -0.3 - 3.2 * i / 10, 0.1 + 1.3 * (i / 10) ** 1.6)) for i in range(11)]
jet.ekle(cubuk(kuyruk, lambda u: (0.11 * (1 - u) + 0.03 + 0.12 * u * (1 - u), 0.07 * (1 - u) + 0.03), m=7,
               foam=lambda u, a: 0.7 if u > 0.65 else (0.62 if math.sin(a) > 0.6 else 0.0), alfa=lambda u: 1.0 - 0.95 * u))
jet.kur("jet")

# ---- perde: öndeki ayağın önünde kavisli kısa perde (en 2.0, boy 1.1), tepe dudağı köpük, dişli
def perde(u, v):
    x = (v - 0.5) * 2.0
    kav = 1 - x * x
    z = u * 1.1 * (0.6 + 0.4 * kav) * (1.0 + 0.12 * math.sin(x * 9) * u)
    y = 0.35 * kav + 0.25 * u * u * kav
    return (Vector((x, y, z)), u, 0.78 if u > 0.78 else 0.0, v, 1.0 - 0.8 * u)
yuzey(perde, 8, 14).kur("perde")

# ---- sacil: yan temasta dışa (+X) saçılan 4 dikenli yelpaze (Ø ~1)
sc = YA()
for k in range(4):
    a = math.radians(-35 + k * 23 + random.uniform(-6, 6))
    d = Vector((math.cos(a), math.sin(a) * 0.4, 0))
    boy = random.uniform(0.6, 0.95)
    pts = [d * (0.1 + boy * t) + Vector((0, 0, boy * 0.7 * math.sin(t * 2.3))) for t in [i / 4 for i in range(5)]]
    sc.ekle(cubuk(pts, lambda u: (0.09 * (1 - u) + 0.015, 0.06 * (1 - u) + 0.012), m=4, foam=lambda u, a: 0.75 if u > 0.55 else 0.0, alfa=lambda u: 1.0 - 0.6 * u))
sc.kur("sacil")

disa_aktar("suien_ryuso", dokular={"islak": islak_doku(48, 3.1, uzun=1.25, ton=(0.1, 0.17, 0.14), alfa=0.5)}, seviye=1)

if "--onizle" in sys.argv:
    yer = {"yay": (-3, 1, 0), "perde": (0, 1.0, 0), "sacil": (2.5, -1, 0)}
    for ad, p in yer.items():
        bpy.data.objects[ad].location = p
    goster("suien_ryuso", "sG", acilar=[("capraz", (6, -7, 5), (0, -1.5, 0.3), 8.5), ("yan", (9, -1.5, 0.6), (0, -1.5, 0.6), 7.0), ("arka", (0.5, -9, 2.5), (0, -1, 0.4), 6.0)])
