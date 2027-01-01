# Fūton rehberi kart 078 · Kaze Gaeshi (palet V): geleni içine çekip geri süren karşı kasırga.
# Blender +Y = ileri (Godot -Z), +Z = yukarı.
#   dinle   : gövdeyi saran ince dinleme halkası (yarıçap 1, yatay; üç kesik yay)
#   yakala  : yakalanan Fūton'un gövde önüne burularak çekildiği lif (y 0 → 1, yarıçap daralır; kök mermide R=0)
#   dugum   : gövde önünde sıkışan rüzgâr düğümü (Y ekseni etrafında sarılı 4 halka sargı; yarıçap 1)
#   ters    : salımda ileri doğru açılan kısa ters spiral (XZ düzleminde, eksen +Y)
#   kasirga : ileri uzanan tek kasırga: 4 aralıklı helis, kökte dar uçta geniş (boy 1, oyunda ~14 m'ye gerilir)
import sys, math, random
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/futon/v2")
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/katon/v2")
from v2_kit import basla, disa_aktar
from f71_yardim import *
from mathutils import Vector

ID = "kaze_gaeshi"
basla(78)
Z = Vector((0, 0, 1)); Y = Vector((0, 1, 0))

dn = []
for k in range(3):
    a0 = k * math.tau / 3
    pts = [Vector((math.cos(a0 + u * 1.7), math.sin(a0 + u * 1.7), 0.03 * math.sin(u * 9))) for u in [i / 19 for i in range(20)]]
    dn.append(serit(pts, lambda u: 0.018 * math.sin(math.pi * u) ** 0.5 + 0.003, lambda i, u, t: Z, kama=0.3, g=lambda u: 0.8, b=random.random(),
                    uv_boy=2.0, r=lambda u: 0.1 + 0.4 * abs(u * 2 - 1)))
kur(birlestir(*dn), "dinle")

yk = []
for q in range(2):
    pts = []
    for i in range(24):
        u = i / 23
        rr = 0.35 * (1.0 - u) + 0.03
        a = q * math.pi + u * math.tau * 1.6
        pts.append(Vector((math.cos(a) * rr, u, math.sin(a) * rr)))
    yk.append(serit(pts, lambda u: 0.05 * (1.0 - 0.6 * u) + 0.006, lambda i, u, t, P=pts: Vector((P[i].x, 0, P[i].z)).normalized() if Vector((P[i].x, 0, P[i].z)).length > 1e-4 else Z,
                    kama=0.3, g=lambda u: 0.4 + 0.6 * u, b=random.random(), uv_boy=2.0, r=lambda u: u))
kur(birlestir(*yk), "yakala")

dg = []
for k in range(4):
    eg = k * math.pi / 4
    pts = []
    for i in range(20):
        u = i / 19
        a = u * math.tau * 0.9 + k
        p = Vector((math.cos(a), 0.25 * math.sin(a * 2 + k), math.sin(a)))
        p.rotate(Matrix.Rotation(eg, 3, 'Y'))
        pts.append(p)
    dg.append(serit(pts, lambda u: 0.11 * math.sin(math.pi * u) ** 0.6 + 0.01, lambda i, u, t, P=pts: P[i].normalized(), kama=0.3,
                    g=lambda u: 0.9, b=random.random(), uv_boy=1.5, r=lambda u: 0.15 + 0.5 * abs(u * 2 - 1)))
kur(birlestir(*dg), "dugum")

tr = []
for k in range(5):
    a0 = k * math.tau / 5
    pts = []
    for i in range(16):
        u = i / 15
        rr = 0.08 + 0.92 * u ** 0.9
        a = a0 - u * 2.4          # ters yönde açılan kollar
        pts.append(Vector((math.cos(a) * rr, 0.15 * u, math.sin(a) * rr)))
    tr.append(serit(pts, lambda u: 0.07 * (1.0 - 0.7 * u) + 0.006, lambda i, u, t: Y, kama=0.35, g=lambda u: 1.0 - 0.4 * u, b=random.random(),
                    uv_boy=1.5, r=lambda u: u))
kur(birlestir(*tr), "ters")

ks = []
for k in range(4):
    a0 = k * math.tau / 4
    pts = []
    for i in range(40):
        u = i / 39
        rr = 0.05 + 0.17 * u
        a = a0 + u * math.tau * 2.6
        pts.append(Vector((math.cos(a) * rr, u, math.sin(a) * rr + 0.02 * math.sin(u * 7))))
    ks.append(serit(pts, lambda u: 0.012 + 0.012 * u, lambda i, u, t, P=pts: Vector((P[i].x, 0, P[i].z)).normalized(), kama=0.3,
                    g=lambda u: 0.9 - 0.3 * u, b=random.random(), uv_boy=6.0, r=lambda u: u))
kur(birlestir(*ks), "kasirga")

disa_aktar(ID)
if "--onizle" in sys.argv:
    bpy.data.objects["kasirga"].scale = (8, 8, 8)
    bpy.data.objects["kasirga"].location = (-4, -2, 0)
    bpy.data.objects["ters"].location.x += 2.5
    bpy.data.objects["dugum"].scale = (0.4, 0.4, 0.4)
    bpy.data.objects["dugum"].location.x -= 2.5
    bpy.data.objects["yakala"].location.x += 4.5
    onizle(ID, [("capraz", (-6, -8, 5), (0, 1, 0), 10.0), ("yan", (12, 2, 0.5), (0, 2, 0), 10.0)], varsayilan="V")
