# Fūton rehberi kart 056 · Fūton: Ryū no Ōshigoto — uzun ince rüzgâr ejderi (palet D, biçimli akım; damla / köpük yok).
# +Y = burun yönü (oyunda merminin önü), +Z yukarı, baş merkezi orijinde. Gövde oyunda mermi izinden her kare kurulur (burada yok).
#   kas  : iki kıvrık kaş (gözün üstünden geriye kıvrılan sarmal) + geriye taranan dört bıyık — hazırlıkta önce bunlar çizilir
#   bas  : üst çene (uzun hilal, sivri burun) + alt çene (kısa hilal) + iki geriye kıvrık boynuz + ense yelesi
#   girdap : temasta boynun kendi üstüne sarılmasıyla doğan yerel girdap (alt geniş → üst dar, 1.5 tur, 6.5 m)
import sys
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/futon/v2")
from f51_yardim import *   # noqa
import math
from mathutils import Vector

ID = "futon_ryu_no_oshigoto"
basla(56)

ks = []
for s in (-1, 1):
    # kaş: göz üstünden yukarı-geri sarmal kıvrım
    yol = []
    for i in range(26):
        u = i / 25
        a = u * math.pi * 1.5
        yol.append(Vector((s * (0.32 + 0.25 * u), 0.35 - 1.1 * u + 0.18 * math.sin(a), 0.42 + 0.35 * math.sin(a) * (1 - 0.4 * u) + 0.2 * u)))
    ks.append(serit(yol, lambda u: 0.16 * (1.0 - 0.7 * u) + 0.02, yon=lambda i, u, t, s=s: Vector((s, 0, 0.4)), kal=0.02, G=1.0, B=0.2, tek=True))
    # bıyıklar: üst dudaktan geriye taranan uzun çizgiler
    for b in range(2):
        yol = []
        for i in range(30):
            u = i / 29
            yol.append(Vector((s * (0.22 + 0.4 * u + 0.25 * math.sin(u * 4.5 + b)), 1.05 - 3.4 * u, -0.12 - 0.35 * u * b + 0.3 * math.sin(u * 3.5 + b * 1.3) * u)))
        ks.append(serit(yol, lambda u: 0.07 * (1.0 - 0.6 * u) + 0.012, yon=lambda i, u, t: Vector((0, 0, 1)), kal=0.01, G=0.9, B=0.5 + 0.2 * b, tek=False))
kur(birlestir(*ks), "kas")

bs = []
# üst çene: yandan bakışta uzun hilal, sivri burun (+Y), iki yanda (ayna) + üst sırt
for s in (-1, 1):
    yol = []
    for i in range(28):
        u = i / 27
        yol.append(Vector((s * 0.34 * math.sin(math.pi * (0.2 + 0.8 * u)) ** 0.5 * (1 - u * 0.7), -0.7 + 2.0 * u, 0.12 + 0.22 * math.sin(math.pi * u) - 0.1 * u)))
    bs.append(serit(yol, lambda u: 0.42 * (1.0 - u) ** 0.6 + 0.02, yon=lambda i, u, t, s=s: Vector((s * 0.35, 0, 1)), kal=0.05, G=1.0, B=0.3,
                    tek=True, R=lambda u: 1.0 - u))
    # alt çene
    yol = []
    for i in range(22):
        u = i / 21
        yol.append(Vector((s * 0.26 * (1 - 0.6 * u), -0.45 + 1.45 * u, -0.28 - 0.16 * math.sin(math.pi * u))))
    bs.append(serit(yol, lambda u: 0.26 * (1.0 - u) ** 0.6 + 0.02, yon=lambda i, u, t, s=s: Vector((s * 0.4, 0, -1)), kal=0.04, G=0.8, B=0.6,
                    tek=True, R=lambda u: 1.0 - u))
    # boynuz: geriye kıvrık
    yol = []
    for i in range(20):
        u = i / 19
        yol.append(Vector((s * (0.25 + 0.3 * u), -0.3 - 1.6 * u, 0.55 + 0.7 * u - 0.5 * u * u)))
    bs.append(serit(yol, lambda u: 0.12 * (1.0 - 0.8 * u) + 0.015, yon=lambda i, u, t, s=s: Vector((s, 0, 0)), kal=0.03, G=1.0, B=0.1, tek=True))
# ense yelesi: sırttan geriye üç dişli şerit
yol = []
for i in range(30):
    u = i / 29
    yol.append(Vector((0.05 * math.sin(u * 7), -0.5 - 2.3 * u, 0.5 + 0.15 * math.sin(u * 8))))
bs.append(serit(yol, lambda u: 0.3 * (0.55 + 0.45 * abs(math.sin(u * math.pi * 4))) * (1 - 0.6 * u) + 0.02, yon=lambda i, u, t: Vector((0, 0.2, 1)),
                kal=0.02, G=1.0, B=0.4, tek=True))
kur(birlestir(*bs), "bas")

gd = []
for q in range(3):
    yol = []
    for i in range(48):
        u = i / 47
        a = q * math.tau / 3 + u * math.tau * 1.5
        r = 3.4 - 2.6 * u ** 0.8
        yol.append(Vector((math.cos(a) * r, math.sin(a) * r, 0.1 + 6.4 * u)))
    gd.append(serit(yol, lambda u: 0.6 * (1.0 - 0.6 * u) + 0.04, yon=lambda i, u, t, yol=yol: Vector((0, 0, 1)) + Vector((yol[i].x, yol[i].y, 0)).normalized() * 0.4,
                    kal=0.05, G=1.0, B=q / 3, A=lambda u: 1.0 - 0.6 * u, tek=True))
kur(birlestir(*gd), "girdap")

disa_aktar(ID)

if "--onizle" in sys.argv:
    D3 = ["4B8589", "A6DFCF", "E4FFF5"]
    bpy.data.objects["girdap"].location = (8, 0, -1.5)
    onizle3(ID, {"kas": D3, "bas": D3, "girdap": D3},
            [("yan", (-12, 0, 0.5), (0, -0.5, 0.2), 6.0), ("capraz", (-4, 5, 3), (0, 0, 0.1), 5.0), ("ust", (3, 0, 20), (3, 0, 0), 15.0)], zemin=-1.5)
