# Susanoo: Chidori v2 (Raiton rehberi kart 074, palet E) — YALNIZ MODEL (oyuna bağlanmadı: Susanoo gövdesi / pozu / el kemiği Susanoo
# sisteminde; tekniğin dosyası Mangekyō sanatlarının önüne geçip canlı Susanoo akışını değiştirirdi).
# Parçalar dev el ölçüsünde (avuç genişliği ~1.4 birim; oyunda Susanoo boyuna göre ölçeklenir): parmak aralarından geçen yaylar,
# önkolu saran sarmal yaylar, avuç temasında radyal kalın çatallar. Çıkış: godot/data/fx_susanoo_chidori.bin
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r71_80_yardim import *

basla(74)

# 1) parmak: dört parmak kökü arasında köprü yayları (avuç önü, +Y ileri), parmaklar arası boşluktan geçer
y = Y()
xs = [-0.6, -0.2, 0.2, 0.6]
for k in range(3):
    a = Vector((xs[k], 0.7, 0.1)); b = Vector((xs[k + 1], 0.7, 0.1))
    for j in range(2):
        pts = kirik(a + Vector((0, 0.1 * j, 0.05)), b + Vector((0, -0.05 * j, -0.05)), 4, 0.1)
        y.ekle(serit(pts, lambda u: 0.035 * (1 - abs(u - 0.5)) + 0.012, G=0.5, B=(k * 2 + j) / 6))
for k in range(4):   # parmak arasından öne / avuca dönen kısa diller
    p0 = Vector((xs[k], 0.75, 0.1))
    pts = kirik(p0, p0 + Vector((random.uniform(-0.2, 0.2), random.uniform(0.3, 0.6), random.uniform(-0.3, 0.1))), 3, 0.08)
    y.ekle(serit(pts, lambda u: 0.03 * (1 - u) + 0.008, G=0.2, B=k / 4))
y.kur("parmak")

# 2) sarmal: önkolu saran yaylar (bilek y=0 → dirsek y=-4, yarıçap ~0.75); R bilekten dirseğe (akım önkola tırmanır)
random.seed(741)
ana = []
y = Y()
for k in range(5):
    a0 = k / 5 * math.tau
    pts = []
    for i in range(14):
        u = i / 13
        a = a0 + u * random.uniform(3.5, 5.0) * (1 if k % 2 else -1)
        r = 0.75 + random.uniform(-0.08, 0.12)
        pts.append(Vector((math.cos(a) * r, -4.0 * u + random.uniform(-0.1, 0.1), math.sin(a) * r)))
    y.ekle(serit(pts, lambda u: 0.07 * (1 - u * 0.6) + 0.015, G=0.9 if k < 2 else 0.4, B=k / 5))
    dallar(y, pts, 1, 0.7, 0.025, G=0.1, ileri=0.4, n=3)
y.kur("sarmal")

# 3) avuc: avuç temasında radyal kalın çatallar (kök avuç merkezi, öne ve yanlara, 2.5-5 birim)
random.seed(742)
y = Y()
for k in range(10):
    a = k / 10 * math.tau + random.uniform(-0.2, 0.2)
    d = Vector((math.cos(a), random.uniform(0.3, 0.9), math.sin(a))).normalized()
    b = random.uniform(2.5, 5.0)
    pts = kirik((0, 0.8, 0), Vector((0, 0.8, 0)) + d * b, 6, b * 0.18)
    y.ekle(serit(pts, lambda u: 0.16 * (1 - u) ** 0.8 + 0.02, G=0.9 if k % 3 == 0 else 0.5, B=k / 10))
    dallar(y, pts, 2, b * 0.35, 0.04, G=0.15, ileri=0.6, n=3)
y.kur("avuc")

disa_aktar("susanoo_chidori", None, seviye=1)
if "--onizle" in sys.argv:
    bpy.data.objects["avuc"].location = (7, 0, 0)
    onizle_r("susanoo_chidori", {}, [("ust", (3, 0, 20), (3, 0, 0), 14.0), ("yan", (3, -14, 3), (3, 0, 0), 14.0)], varsayilan="E")
