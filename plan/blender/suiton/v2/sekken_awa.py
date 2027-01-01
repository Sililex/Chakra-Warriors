# 085 Sekken Awa: zemin boyunca kayan sabun köpüğü adaları (Suiton rehberi, palet B; köpük beyaz-mavi).
# Parçalar (yarıçap 1 = yavaşlama alanının sınırı; oyunda R ile ölçeklenir): film (ince kaygan film, kıyıda köpük, köpük adaları
# arasında temiz parlak koridorlar), kopuk (düzensiz köpük adaları; koridorlar boş), yigin (ayak geçince iki yana yığılan köpük çifti),
# kabarcik (alan biterken filmden ayrılan küçük kabarcık).
import sys, math, random
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/suiton/v2")
from s081_yardim import *

ID = "sekken_awa"
basla(85)


def koridor(x, y):
    """>0 köpük adası, <0 kaygan koridor"""
    return noise.noise(Vector((x * 2.6, y * 2.6, 0.7))) + 0.35 * noise.noise(Vector((x * 6.0, y * 6.0, 2.1))) - 0.05


kenar = lambda a: 1.0 + 0.05 * math.sin(a * 6 + 0.4) + 0.03 * math.sin(a * 13)
f = disk(1.0, halka=7, dilim=44, kenar=kenar, yuk=lambda x, y, rr: 0.012)
g_ver(f, lambda v, r: 0.9 if r > 0.9 else (0.65 if koridor(v.x, v.y) > 0.25 else 0.0))
a_ver(f, lambda v, r: 0.25 + 0.6 * (1.0 - r) + 0.25 * noise.noise(v * 5.0))
kur(f, "film")

# köpük adaları: koridor alanında olmayan noktalara basık, birbirine kaynamış tümsekler
y = Yap()
say = 0
deneme = 0
while say < 15 and deneme < 400:
    deneme += 1
    a = random.uniform(0, math.tau)
    r = math.sqrt(random.uniform(0.02, 0.85))
    x, yy = math.cos(a) * r, math.sin(a) * r
    if koridor(x, yy) < 0.25:
        continue
    for j in range(2):
        rr = random.uniform(0.06, 0.1)
        k = kure(rr, rr * random.uniform(0.8, 1.2), rr * 0.55, m=8, n=5, evre=random.random(),
                 sekil=lambda d, z01: 1.0 + 0.18 * noise.noise(d * 3.0) - 0.6 * max(0.0, -d.z))
        donustur(k, kay=(x + random.uniform(-0.05, 0.05), yy + random.uniform(-0.05, 0.05), 0.015))
        y.ekle(k)
    say += 1
g_ver(y, lambda v, r: 0.95 if v.z > 0.03 else 0.3)
a_ver(y, lambda v, r: 0.4 + 0.6 * noise.noise(v * 9.0 + Vector((5, 0, 0))) + 0.3)
kur(y, "kopuk")

# yigin: ayağın iki yanında yığılan köpük (yerel x ±)
y = Yap()
for s in (-1, 1):
    for j in range(3):
        rr = random.uniform(0.07, 0.11)
        k = kure(rr, rr * 1.4, rr * 0.7, m=8, n=5, evre=random.random(), sekil=lambda d, z01: 1.0 - 0.5 * max(0.0, -d.z))
        donustur(k, kay=(s * (0.2 + j * 0.04), random.uniform(-0.12, 0.12), 0.02))
        y.ekle(k)
g_ver(y, lambda v, r: 0.95 if v.z > 0.04 else 0.3)
y.A = [0.5 + 0.5 * noise.noise(v * 12) + 0.3 for v in y.V]
kur(y, "yigin")

k = kure(0.06, 0.06, 0.06, m=10, n=6, evre=0.2)
k.A = [1.0] * len(k.V)
kur(k, "kabarcik")

disa_aktar(ID)

if "--onizle" in sys.argv:
    for ad in ("film", "kopuk"):
        bpy.data.objects[ad].scale = (4.5, 4.5, 1)
    yer = {"yigin": (6, 0, 0), "kabarcik": (6, 0, 0.5)}
    manken(kay=(1.0, 0.5, 0))
    tur = {"film": ("su", "B"), "kopuk": ("su", "SAB"), "yigin": ("su", "SAB"), "kabarcik": ("zar", "B"), "manken": ("su", "GRI")}
    onizle(ID, tur, [("ust", (0.5, -8.0, 8.0), (0.5, 0, 0), 30), ("yan", (2.0, -9.0, 1.6), (1.5, 0, 0.3), 35)], yer)
