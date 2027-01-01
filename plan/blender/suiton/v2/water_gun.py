# Suiton: Mizudeppō (Hōzuki, water_gun) — Suiton rehberi kart 114. Hōzuki parmağından çıkan tek sıkı su kurşunu.
# Parçalar (Blender +Y = ileri):
#   govde : önü basık, arkası uzamış su kurşunu (ön dudakta kesik köpük; ortası temiz), ~0.75 m
#   iz    : arkada kısa, ince, burgulu iki iplik (ayrı kök)
#   agiz  : parmak ucunda çıkış basınç halkası (dar, yassı)
#   bugu  : parmakta kalan minik buğu topağı (opak, kesik)
#   tac   : temas basınç tacı (yüzeye yayılan dar halka + kısa sivri dişler; +Y = yüzey normali)
import sys, math, random
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/katon/v2")
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/suiton/v2")
from v2_kit import basla, disa_aktar
from s111_114_yardim import *
from mathutils import Vector, noise

ID = "water_gun"
basla(114)

# ---- gövde: profil önden arkaya (y: +0.22 ön → -0.55 kuyruk)
pr = []
N = 16
for i in range(N):
    u = i / (N - 1)
    y = 0.22 - u * 0.77
    if u < 0.12:
        r = 0.115 * (u / 0.12) ** 0.35          # basık ön
    elif u < 0.3:
        r = 0.115 + 0.01 * math.sin((u - 0.12) / 0.18 * math.pi)
    else:
        r = 0.115 * (1 - ((u - 0.3) / 0.7) ** 1.35)
    r = max(r, 0.004)
    foam = 0.9 if u < 0.15 else (0.65 if u > 0.86 else 0.0)
    pr.append((y, r, (u, foam, 0.3, 1.0 - 0.9 * u)))


def gv(p, u, a):
    # ön dudakta kesik dalga, kuyrukta hafif burgu
    p.x += math.sin(a * 5 + u * 9) * 0.008 * (1 - u)
    p.z += math.cos(a * 3 + u * 14) * 0.012 * u
    return p


g = dondur(pr, m=12, fn=gv)
kur(g, "govde")

# ---- iz: iki ince burgulu iplik (gövdenin arkasından 1.1 m)
izler = []
for k in range(2):
    pts = []
    for i in range(12):
        u = i / 11
        a = u * 7.0 + k * math.pi
        pts.append(Vector((math.cos(a) * 0.05 * (1 - u * 0.5), -0.35 - u * 1.1, math.sin(a) * 0.05 * (1 - u * 0.5))))
    izler.append(serit(pts, lambda u: 0.05 * (1 - u) + 0.008, lambda u: 0.02 * (1 - u) + 0.004, 2,
                       lambda u, s: (u, 0.7 if abs(s) > 0.8 and u < 0.4 else 0.0, 0.5, 1.0 - u)))
kur(birles(*izler), "iz")

# ---- ağız halkası: dar yassı halka (yarıçap 0.12, +Y yönüne bakar)
ah = []
M = 14
for j in range(M + 1):
    a = j / M * math.tau * 0.82          # kesik halka (tam simit değil)
    rr = 0.12 * (1 + 0.12 * math.sin(a * 3))
    ah.append(Vector((math.cos(a) * rr, 0.01 * math.sin(a * 4), math.sin(a) * rr)))
h = serit(ah, lambda u: 0.04 * math.sin(math.pi * u) ** 0.5 + 0.005, lambda u: 0.012, 1, lambda u, s: (0.5, 0.9 if s > 0.3 else 0.2, 0.5, 0.3 + 0.7 * math.sin(math.pi * u)))
donustur(h, don=(0, 0, 0))
kur(h, "agiz")

# ---- buğu: minik topak (3 lob)
lob = []
for k in range(3):
    c = Vector((random.uniform(-0.03, 0.03), random.uniform(-0.02, 0.04), random.uniform(-0.02, 0.03)))
    rr = random.uniform(0.035, 0.05)
    lob.append(dondur([(-rr, 0.001, (0.5, 0, 0.5, 0.4)), (-rr * 0.6, rr * 0.8, (0.5, 0, 0.5, 0.6)), (0, rr, (0.5, 0, 0.5, 0.8)),
                       (rr * 0.6, rr * 0.8, (0.5, 0.3, 0.5, 0.6)), (rr, 0.001, (0.5, 0.5, 0.5, 0.4))], m=7, eks=(0, 0, 1),
                      fn=lambda p, u, a, c=c: p + c))
kur(birles(*lob), "bugu")

# ---- temas tacı: yüzeye yayılan dar halka + kısa sivri dişler (taban XZ düzlemi, +Y normal)
tac = []
# üç kopuk yay (kesik halka; tam simit değil), genişliği dalgalı
for k in range(3):
    a0 = k / 3 * math.tau + random.uniform(-0.2, 0.2)
    ring = []
    for j in range(9):
        a = a0 + j / 8 * math.tau / 3 * 0.8
        rr = 0.32 * (1 + 0.08 * math.sin(a * 5 + k))
        ring.append(Vector((math.cos(a) * rr, 0.03 + 0.02 * math.sin(a * 7), math.sin(a) * rr)))
    tac.append(serit(ring, lambda u: 0.11 * math.sin(math.pi * u) ** 0.6 + 0.01, lambda u: 0.035 * math.sin(math.pi * u) ** 0.5 + 0.006, 1,
                     lambda u, s: (0.5, 0.85 if s > 0.2 else 0.1, 0.4, 0.3 + 0.7 * math.sin(math.pi * u))))
for k in range(7):
    a = k / 9 * math.tau + random.uniform(-0.15, 0.15)
    d = Vector((math.cos(a), 0, math.sin(a)))
    boy = random.uniform(0.16, 0.26)
    pts = [d * 0.3 + Vector((0, 0.02, 0)), d * 0.36 + Vector((0, boy * 0.55, 0)), d * 0.44 + Vector((0, boy, 0))]
    pts = catmull(pts, 6)
    tac.append(serit(pts, lambda u: 0.06 * (1 - u) + 0.006, lambda u: 0.03 * (1 - u) + 0.004, 1,
                     lambda u, s: (u, 0.9 if u > 0.55 else 0.2, 0.6, 1.0 - 0.8 * u)))
kur(birles(*tac), "tac")

disa_aktar(ID, seviye=1)

if "--onizle" in sys.argv:
    import bpy
    bpy.data.objects["iz"].location = (0, 0, 0)
    bpy.data.objects["agiz"].location = (0.8, 0.3, 0.6)
    bpy.data.objects["bugu"].location = (0.8, 0.3, 1.0)
    bpy.data.objects["tac"].location = (-1.0, 0.2, 0.0)
    for ad in ("govde", "iz"):
        bpy.data.objects[ad].location.z += 0.6
    onizle_su(ID, "J", zemin=False, acilar=[
        ("yan", (0, -0.3, 6), (0, -0.3, 0.5), 2.6),
        ("capraz", (3.0, 2.5, 2.4), (0, -0.2, 0.4), 2.6),
        ("on", (0, 4, 0.7), (0, 0, 0.6), 1.4),
    ], renkler={"bugu": "K"})
