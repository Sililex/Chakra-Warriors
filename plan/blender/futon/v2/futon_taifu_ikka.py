# Fūton rehberi kart 055 · Fūton: Taifū Ikka — dev yürüyen tayfun (palet V).
# Yerel merkez = tayfun gözünün zemindeki noktası, +Z yukarı, +Y yürüyüş yönü.
#   taban : dış çevreden merkeze sürükleyen altı yassı sarmal kol (r 6.5 → 1.3, yere yakın) — içe çekiş
#   govde : beş aralıklı helis şerit (r 1.2 alt → 4.6 üst, 9 m), aralarından içerisi görünür (dolgu yok)
#   ust   : üst katman: tepede geniş eğik sarmal saçak (oyunda ileri yatırılır → yürüyüş yönü okunur)
#   kol   : yakalanan hedefte tepeden dışa açılan uzun kol (fırlatma yönünde)
import sys
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/futon/v2")
from f51_yardim import *   # noqa
import math
from mathutils import Vector

ID = "futon_taifu_ikka"
basla(55)

tb = []
for q in range(6):
    yol = []
    for i in range(36):
        u = i / 35
        a = q * math.tau / 6 + u * 2.4
        r = 6.5 - 5.2 * u ** 0.85
        yol.append(Vector((math.cos(a) * r, math.sin(a) * r, 0.08 + 0.5 * u * u)))
    tb.append(serit(yol, lambda u: 0.55 * (0.35 + 0.65 * math.sin(math.pi * min(1, u * 1.1))) + 0.04,
                    yon=lambda i, u, t, yol=yol: Vector((yol[i].x, yol[i].y, 0)).normalized() * -1 + Vector((0, 0, 0.25)),
                    kal=0.04, G=0.9, B=q / 6, A=lambda u: 0.6 + 0.4 * u, tek=True))
kur(birlestir(*tb), "taban")

gv = []
H = 9.0
for q in range(4):
    yol = []
    for i in range(52):
        u = i / 51
        a = q * math.tau / 4 + u * math.tau * 1.05
        z = 0.3 + H * u
        r = 1.2 + 3.4 * u ** 1.4 + 0.15 * math.sin(u * 11 + q)
        yol.append(Vector((math.cos(a) * r, math.sin(a) * r, z)))
    gv.append(serit(yol, lambda u, q=q: (0.3 + 0.6 * u) * (0.75 + 0.25 * math.sin(u * 13 + q)) + 0.04,
                    yon=lambda i, u, t, yol=yol: (Vector((0, 0, 1)) * 0.85 + Vector((yol[i].x, yol[i].y, 0)).normalized() * 0.5),
                    kal=0.06, G=1.0, B=q / 4, A=lambda u: 1.0 - 0.55 * u, tek=True, R=lambda u: 0.15 + 0.85 * u))
kur(birlestir(*gv), "govde")

us = []
for q in range(3):
    yol = []
    for i in range(40):
        u = i / 39
        a = q * math.tau / 3 + u * math.tau * 0.7
        r = 4.4 + 1.4 * u
        yol.append(Vector((math.cos(a) * r, math.sin(a) * r, H + 0.2 + 0.6 * math.sin(u * math.pi))))
    us.append(serit(yol, lambda u: 0.9 * math.sin(math.pi * min(1, u * 1.05)) ** 0.7 + 0.04,
                    yon=lambda i, u, t, yol=yol: Vector((yol[i].x, yol[i].y, 0)).normalized() + Vector((0, 0, 0.5)),
                    kal=0.06, G=1.0, B=0.3 + q * 0.2, A=lambda u: 1.0 - 0.5 * u, tek=True))
kur(birlestir(*us), "ust")

yol = []
for i in range(36):
    u = i / 35
    yol.append(Vector((0.6 * math.sin(u * 4), 4.4 + 6.5 * u, H - 0.5 + 1.8 * math.sin(u * 2.2) - 3.5 * u * u)))
kur(serit(yol, lambda u: 0.75 * (1.0 - u) ** 0.8 + 0.05, yon=lambda i, u, t: Vector((1, 0, 0.3)), kal=0.05, G=1.0, B=0.5,
          A=lambda u: 1.0 - 0.5 * u, tek=True), "kol")

disa_aktar(ID)

if "--onizle" in sys.argv:
    V3 = ["4D727F", "94C3C4", "DBF4F1"]
    onizle3(ID, {"taban": V3, "govde": V3, "ust": V3, "kol": V3},
            [("ust", (0, 2, 40), (0, 2, 0), 22.0), ("capraz", (-18, -18, 10), (0, 2, 4.5), 20.0), ("yan", (-26, 0, 4.5), (0, 2, 4.5), 20.0)], zemin=0.0)
