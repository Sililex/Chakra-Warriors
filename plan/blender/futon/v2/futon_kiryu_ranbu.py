# Fūton rehberi kart 060 · Fūton: Kiryū Ranbu — bağımsız iz süren üç küçük hortum (palet V).
# Tek hortum modeli (oyunda üç kopya, ayrı evre / hız). Merkez = taban zemin noktası, +Z yukarı. Huni ikiye bölünür ki tepe tabandan
# gecikerek izlesin:
#   alt   : dört ince helis şeridin alt yarısı (r 0.22 → 0.6, 0-1.7 m) + yerde küçük taban kıvrımı
#   ust   : üst yarısı (r 0.6 → 1.2, 1.6-3.3 m), oyunda ayrı düğüm (gecikmeli yalpa)
#   kol   : temasta hunisinden dışa çıkan küçük kol (+Y = hedef yönü)
import sys
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/futon/v2")
from f51_yardim import *   # noqa
import math
from mathutils import Vector

ID = "futon_kiryu_ranbu"
basla(60)


def helis(z0, z1, u0, u1, q):
    yol = []
    for i in range(30):
        s = i / 29
        u = u0 + (u1 - u0) * s
        a = q * math.tau / 4 + u * math.tau * 1.9
        r = 0.22 + 0.98 * u ** 1.3
        yol.append(Vector((math.cos(a) * r, math.sin(a) * r, 0.05 + 3.25 * u)))
    return yol


al, us = [], []
for q in range(4):
    gen = lambda u, q=q: (0.09 + 0.05 * (q % 2)) * (0.8 + 0.2 * math.sin(u * 9 + q))
    yon = lambda i, u, t: Vector((0, 0, 1))
    al.append(serit(helis(0, 0, 0.0, 0.53, q), gen, yon=yon, kal=0.015, G=1.0, B=q / 4, R=lambda u: 0.05 + 0.4 * u, tek=True))
    us.append(serit(helis(0, 0, 0.5, 1.0, q), lambda u, q=q: gen(u) * (1.0 + 0.5 * u), yon=yon, kal=0.015, G=1.0, B=q / 4,
                    A=lambda u: 1.0 - 0.6 * u, R=lambda u: 0.45 + 0.55 * u, tek=True))
# taban kıvrımı
for q in range(2):
    yol = []
    for i in range(24):
        u = i / 23
        a = q * math.pi + u * 2.6
        r = 1.3 - 0.95 * u
        yol.append(Vector((math.cos(a) * r, math.sin(a) * r, 0.05 + 0.1 * u)))
    al.append(serit(yol, lambda u: 0.18 * math.sin(math.pi * min(1, u * 1.1)) + 0.02, yon=lambda i, u, t, yol=yol: Vector((yol[i].x, yol[i].y, 0)).normalized() * -1,
                    kal=0.015, G=0.8, B=0.5 + q * 0.2, A=lambda u: 0.6 + 0.4 * u, tek=True))
kur(birlestir(*al), "alt")
kur(birlestir(*us), "ust")

yol = []
for i in range(18):
    u = i / 17
    yol.append(Vector((0.3 * math.sin(u * 3), 0.6 + 1.6 * u, 1.4 + 0.5 * math.sin(u * math.pi) - 0.6 * u)))
kur(serit(yol, lambda u: 0.22 * (1.0 - 0.7 * u) + 0.02, yon=lambda i, u, t: Vector((0, 0, 1)), kal=0.02, G=1.0, B=0.4, tek=True), "kol")

disa_aktar(ID)

if "--onizle" in sys.argv:
    V3 = ["4D727F", "94C3C4", "DBF4F1"]
    bpy.data.objects["kol"].location = (3, 0, 0)
    onizle3(ID, {"alt": V3, "ust": V3, "kol": V3},
            [("capraz", (-5, -6, 3.5), (1, 0, 1.6), 5.5), ("ust", (1, 0, 20), (1, 0, 0), 6.0)], zemin=0.0)
