# Fūton rehberi kart 053 · Gufū Bōha — yaklaşanı uzaklaştıran hareketli kasırga perdesi (palet V).
# Merkez = atan kişinin ayağı, +Z yukarı. Çerçeve / iç akış / temas izleri ayrı nesne:
#   perde : çerçeve — üç yükseklikte, eğik sarmal geniş şeritler (r 2.5-2.9), birbirinin boşluğundan geçer; göz hizası (1.4-1.8 m) önde
#           açık kalır (orta şerit ince). A = yükseklikle azalır → oyunda süre sonunda üstten çözülür.
#   ic    : iç akış — ters yönde dönen dört kısa ince yay (r 2.0)
#   itis  : yakın itiş teması — dış kenarın dışa kabaran dikey hilali (yerel: +Y dışa)
#   sapma : mermi saptırma teması — mermiyle birlikte dışa kıvrılan iki ince çizgi (yerel: +Y mermi yönü)
import sys
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/futon/v2")
from f51_yardim import *   # noqa
import math
from mathutils import Vector

ID = "gufu_boha"
basla(53)

H = 3.0
ps = []
for q, (z0, z1, gen, tur, r0) in enumerate([(0.1, 1.25, 0.6, 0.85, 2.75), (0.85, 2.3, 0.2, 0.9, 2.5), (1.7, 3.0, 0.5, 0.8, 2.9)]):
    yol = []
    n = 64
    for i in range(n):
        u = i / (n - 1)
        a = q * 2.1 + u * math.tau * tur
        r = r0 + 0.12 * math.sin(u * 9 + q)
        yol.append(Vector((math.cos(a) * r, math.sin(a) * r, z0 + (z1 - z0) * u)))
    def yon(i, u, t, yol=yol):
        dis = Vector((yol[i].x, yol[i].y, 0)).normalized()
        return (Vector((0, 0, 1)) * 0.92 + dis * 0.38).normalized()
    ps.append(serit(yol, lambda u, g=gen: g * (0.2 + 0.8 * math.sin(math.pi * min(1.0, u * 1.08)) ** 0.6) * (0.8 + 0.2 * math.sin(u * 17.0)) + 0.03, yon=yon, kal=0.05, G=1.0,
                    B=q / 3, A=None, tek=True))
pd = birlestir(*ps)
pd.A = [max(0.05, 1.0 - 0.75 * (v.z / H)) for v in pd.V]
kur(pd, "perde")

ics = []
for q in range(4):
    yol = []
    for i in range(24):
        u = i / 23
        a = q * math.tau / 4 - u * 1.3
        yol.append(Vector((math.cos(a) * 2.0, math.sin(a) * 2.0, 0.4 + q * 0.55 + 0.35 * u)))
    ics.append(serit(yol, lambda u: 0.1 * (1.0 - 0.5 * u) + 0.02, yon=lambda i, u, t: Vector((0, 0, 1)), kal=0.015, G=0.8, B=q / 4, tek=False))
ic = birlestir(*ics)
ic.A = [max(0.05, 1.0 - 0.75 * (v.z / H)) for v in ic.V]
kur(ic, "ic")

# itis: dışa kabaran dikey hilal (yerel merkez dış kenarda, +Y dışa)
yol = []
for i in range(26):
    u = i / 25
    a = (u - 0.5) * 1.6
    yol.append(Vector((math.sin(a) * 1.6, 0.55 * math.cos(a * 1.2), 0.2 + 1.9 * u)))
kur(serit(yol, lambda u: 0.55 * math.sin(math.pi * u) ** 0.7 + 0.03, yon=lambda i, u, t: Vector((0, 1, 0)), kal=0.06, G=1.0, B=0.2,
          A=lambda u: 1.0 - 0.4 * u, tek=True), "itis")

# sapma: iki ince çizgi, kökten dışa kıvrılır
ss = []
for s in (-1, 1):
    yol = []
    for i in range(20):
        u = i / 19
        yol.append(Vector((s * (0.15 + 0.9 * u * u), 0.2 + 1.6 * u, s * 0.4 * math.sin(u * math.pi) + 0.3 * u)))
    ss.append(serit(yol, lambda u: 0.09 * (1.0 - 0.6 * u) + 0.015, yon=lambda i, u, t: Vector((0, 0, 1)), kal=0.01, G=1.0, B=0.5 + 0.3 * s, tek=False))
kur(birlestir(*ss), "sapma")

disa_aktar(ID)

if "--onizle" in sys.argv:
    V3 = ["4D727F", "94C3C4", "DBF4F1"]
    bpy.data.objects["itis"].location = (6, 0, 0)
    bpy.data.objects["sapma"].location = (6, -3, 0)
    onizle3(ID, {"perde": V3, "ic": V3, "itis": V3, "sapma": V3},
            [("ust", (2, 0, 20), (2, 0, 0), 13.0), ("capraz", (-8, -9, 6), (1.5, 0, 1.4), 11.0), ("yan", (0, -14, 1.5), (1.5, 0, 1.5), 11.0)], zemin=0.0)
