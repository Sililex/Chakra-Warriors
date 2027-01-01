# Fūton rehberi kart 054 · Shinkūken — çelikte biriken vakumdan uzun tek kesik (vakum palası: uçuk yeşil).
#   agiz    : kılıç ağzı boyunca toplanan üç ince hava çizgisi (+Y = kılıç boyu, 0 → 0.95 m; oyunda silah düğümüne 90° döndürülüp takılır)
#   yay     : TEK uzun ince yatay kesik düzlemi (önü dışbükey hilal, iki ucu incelir; merkezden uçlara açılır: R = |2u-1|).
#             1.0 ölçekte kiriş 5.6 m, derinlik ≤ 0.3 m; +Y uçuş yönü.
#   parilti : zırh / gövde temasında kısa metal parıltısı (dört uçlu ince yıldız, kameraya döner)
import sys
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/futon/v2")
from f51_yardim import *   # noqa
import math
from mathutils import Vector

ID = "shinkuken"
basla(54)

# agiz: kılıç boyunca, bıçağın iki yanından ağza kavuşan çizgiler
ag = []
for q, (s, z) in enumerate([(-1, 0.0), (1, 0.0), (0, 1)]):
    yol = []
    for i in range(18):
        u = i / 17
        yol.append(Vector((s * 0.12 * (1 - u) + 0.0, 0.05 + 0.95 * u, 0.1 * z * (1 - u) + 0.015 * math.sin(u * 9 + q))))
    ag.append(serit(yol, lambda u: 0.035 * (1.0 - 0.5 * u) + 0.008, yon=lambda i, u, t: Vector((0, 0, 1)) if q < 2 else Vector((1, 0, 0)),
                    kal=0.005, G=1.0, B=q / 3, tek=False))
kur(birlestir(*ag), "agiz")

# yay: tek hilal düzlem (XY), ön kenar dışbükey
yol = []
n = 60
for i in range(n):
    u = i / (n - 1)
    x = (u - 0.5) * 5.6
    yol.append(Vector((x, 0.55 * (1.0 - (2 * u - 1) ** 2), 0.04 * math.sin(u * math.pi * 3))))
yay = serit(yol, lambda u: 0.3 * (1.0 - abs(2 * u - 1)) ** 0.7 + 0.012, yon=lambda i, u, t: Vector((0, 1, 0)), kal=0.03, G=1.0, B=0.2,
            A=lambda u: 1.0 - 0.6 * abs(2 * u - 1), tek=True, R=lambda u: abs(2 * u - 1))
kur(yay, "yay")

# parilti: dört uçlu yıldız (XZ düzlemi = kameraya dönük quad gibi)
pp = []
for q in range(4):
    a = q * math.pi / 2 + 0.3
    d = Vector((math.cos(a), 0, math.sin(a)))
    yol = [d * (0.02 + (0.55 if q % 2 == 0 else 0.3) * k / 9) for k in range(10)]
    pp.append(serit(yol, lambda u: 0.09 * (1.0 - u) + 0.005, yon=lambda i, u, t, d=d: Vector((0, 1, 0)).cross(d), kal=0.0, G=1.0, B=0.9, tek=False))
kur(birlestir(*pp), "parilti")

disa_aktar(ID)

if "--onizle" in sys.argv:
    VK = ["4B8589", "B9EDB2", "F1FFF0"]
    bpy.data.objects["agiz"].location = (-4, 1.5, 0)
    bpy.data.objects["parilti"].location = (4, 2, 0.5)
    onizle3(ID, {"agiz": VK, "yay": VK, "parilti": ["8A8F7A", "E8F0D8", "FFFFFF"]},
            [("ust", (0, 1, 20), (0, 1, 0), 10.0), ("capraz", (-5, -7, 4), (0, 0.5, 0), 8.0), ("arka", (0, -8, 1.2), (0, 0.5, 0), 8.0)], zemin=-1.2)
