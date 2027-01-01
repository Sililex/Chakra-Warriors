# Fūton rehberi kart 051 · Nadeshiko-Ryū Kōha Senkai Giri — dönen tekmeden ayrılan yatay kesme halkası (palet B).
# Parçalar (Blender +Y = karakterin önü, +Z yukarı; merkez = karakterin bel hizası, oyunda tekme yüksekliği):
#   halka  : topuk izinden çıkan hilal; 380° hafif sarmal (r 2.0 → 2.6), üst kenarı dışa-yukarı kalkık, kökten uca incelir.
#            R = açılış sırası (oyunda yuru ile tekmenin dönüşü kadar sürede tamamlanır), ön kenar (açık) üst dış kenar.
#   ic     : içte, ters evrede ince ikinci çizgi (300°), halkadan ayrı boşlukla.
#   kivrim : gerçek temasta hedefin çevresinde yukarı kıvrılan hava (1.3 tur, daralan sarmal), hedefi takip eder.
import sys
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/futon/v2")
from f51_yardim import *   # noqa
import math
from mathutils import Vector

ID = "nadeshiko_senkai_giri"
basla(51)

# --- halka: arkadan (topuk, -Y) başlar, saat yönünün tersine (üstten) döner
n = 72
yol = []
for i in range(n):
    u = i / (n - 1)
    a = -math.pi / 2 + u * math.radians(380)
    r = 2.0 + 0.6 * u
    yol.append(Vector((math.cos(a) * r, math.sin(a) * r, 0.12 * math.sin(u * math.pi) - 0.05 * u)))
dis = lambda i, u, t: (Vector((yol[i].x, yol[i].y, 0)).normalized() * 0.55 + Vector((0, 0, 1)) * 0.83)
halka = serit(yol, lambda u: 0.07 + 0.72 * (1.0 - u) ** 1.25 * (0.88 + 0.12 * math.sin(u * 23.0)) * min(1.0, u * 12 + 0.35), yon=dis, kal=0.05, G=1.0, B=0.1,
              A=lambda u: 1.0 - 0.5 * u, tek=True)
kur(halka, "halka")

# --- ic: ince ikinci çizgi
yol2 = []
for i in range(54):
    u = i / 53
    a = math.pi / 2 + u * math.radians(300)
    r = 1.55 + 0.15 * math.sin(u * 3.0)
    yol2.append(Vector((math.cos(a) * r, math.sin(a) * r, 0.32 + 0.1 * u)))
ic = serit(yol2, lambda u: 0.16 * (1.0 - 0.6 * u) + 0.03, yon=lambda i, u, t: Vector((0, 0, 1)), kal=0.02, G=0.7, B=0.6,
           A=lambda u: 1.0 - 0.6 * u, tek=False)
kur(ic, "ic")

# --- kivrim: yukarı kıvrılan hava (yerel merkez = hedefin ayağı)
yol3 = []
for i in range(40):
    u = i / 39
    a = u * math.tau * 1.3
    r = 0.95 * (1.0 - 0.6 * u)
    yol3.append(Vector((math.cos(a) * r, math.sin(a) * r, 0.1 + 2.3 * u ** 0.9)))
kiv = serit(yol3, lambda u: 0.32 * (1.0 - 0.6 * u) + 0.04, yon=lambda i, u, t: Vector((yol3[i].x, yol3[i].y, 0.35)).normalized(),
            kal=0.03, G=1.0, B=0.3, A=lambda u: 1.0 - 0.7 * u, tek=True)
kur(kiv, "kivrim")

disa_aktar(ID)

if "--onizle" in sys.argv:
    bpy.data.objects["kivrim"].location = (4.5, 0, -0.9)
    onizle3(ID, {}, [("ust", (1, 0, 20), (1, 0, 0), 8.5), ("capraz", (-9, -9, 6), (1, 0, 0.2), 8.0),
                     ("yan", (0, -14, 0.6), (1, 0, 0.6), 8.0)], zemin=-0.95)
