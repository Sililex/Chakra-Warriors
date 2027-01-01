# Fūton rehberi kart 058 · Fūton: Suiran Reppū — yeşil burgaçlar ve yaprak kesikleri (palet V, yeşim tonlu).
# Tek burgaç modeli (oyunda dört kez, farklı dönüş ve evreyle). Merkez = burgacın zemin noktası, +Z yukarı.
#   sutun : üç ince yeşim sarmal (r 0.45 → 1.5, 8 m, 2.4 tur), arası boş
#   kol   : alt kollar dışa (yere yakın), üst kollar yukarı-dışa açılan kıvrık şeritler
#   hilal : tepeden dışa fırlayan küçük yeşim kesik (tek parça, oyunda beş kopya)
#   yaprak: gerçek bitki varsa sarmalda dönen yaprak (iki tonlu sivri yaprak, orta damarlı)
import sys
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/futon/v2")
from f51_yardim import *   # noqa
import math
from mathutils import Vector

ID = "futon_suiran_reppu"
basla(58)

ss = []
for q in range(3):
    yol = []
    for i in range(60):
        u = i / 59
        a = q * math.tau / 3 + u * math.tau * 2.4
        r = 0.45 + 1.05 * u ** 1.2 + 0.08 * math.sin(u * 17 + q)
        yol.append(Vector((math.cos(a) * r, math.sin(a) * r, 0.1 + 8.0 * u)))
    ss.append(serit(yol, lambda u: 0.16 * (1.0 - 0.4 * u) + 0.03, yon=lambda i, u, t, yol=yol: Vector((0, 0, 1)) + Vector((yol[i].x, yol[i].y, 0)).normalized() * 0.3,
                    kal=0.02, G=1.0, B=q / 3, A=lambda u: 1.0 - 0.6 * u, tek=True, R=lambda u: 0.1 + 0.9 * u))
kur(birlestir(*ss), "sutun")

ks = []
for q in range(4):
    a0 = q * math.tau / 4 + 0.4
    alt = q % 2 == 0
    yol = []
    for i in range(24):
        u = i / 23
        a = a0 + u * 1.2
        if alt:
            r, z = 0.5 + 2.6 * u, 0.25 + 0.5 * math.sin(u * math.pi)
        else:
            r, z = 1.4 + 1.8 * u, 7.5 + 1.8 * u - 0.6 * u * u
        yol.append(Vector((math.cos(a) * r, math.sin(a) * r, z)))
    ks.append(serit(yol, lambda u: 0.22 * (1.0 - 0.7 * u) + 0.02, yon=lambda i, u, t: Vector((0, 0, 1)), kal=0.02, G=1.0, B=q / 4,
                    A=lambda u: 1.0 - 0.6 * u, tek=True))
kur(birlestir(*ks), "kol")

yol = []
for i in range(20):
    u = i / 19
    a = (u - 0.5) * 1.8
    yol.append(Vector((math.sin(a) * 0.55, math.cos(a) * 0.55 - 0.3, 0.0)))
kur(serit(yol, lambda u: 0.16 * math.sin(math.pi * u) ** 0.7 + 0.01, yon=lambda i, u, t: Vector((0, 1, 0)), kal=0.015, G=1.0, B=0.3,
          tek=True, R=lambda u: abs(2 * u - 1)), "hilal")

yol = [Vector((0, -0.09 + 0.18 * k / 10, 0.01 * math.sin(k / 10 * math.pi))) for k in range(11)]
kur(serit(yol, lambda u: 0.075 * math.sin(math.pi * u) ** 0.8 + 0.003, yon=lambda i, u, t: Vector((1, 0, 0)), kal=0.008, G=0.5, B=0.5,
          tek=False, R=lambda u: 0.0), "yaprak")

disa_aktar(ID)

if "--onizle" in sys.argv:
    J3 = ["2F6B55", "7FC79A", "D9F7DF"]
    bpy.data.objects["hilal"].location = (4, 0, 2)
    bpy.data.objects["yaprak"].location = (4, 0, 4)
    bpy.data.objects["yaprak"].scale = (5, 5, 5)
    onizle3(ID, {"sutun": J3, "kol": J3, "hilal": J3, "yaprak": ["3E5E22", "6E9A3C", "A8C860"]},
            [("capraz", (-10, -10, 7), (1, 0, 4), 12.0), ("ust", (1, 0, 25), (1, 0, 0), 10.0)], zemin=0.0)
