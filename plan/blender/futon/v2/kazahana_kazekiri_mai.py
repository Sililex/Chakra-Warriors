# Fūton: Kazekiri no Mai v2 (Fūton rehberi kart 038, palet B): dört çevresel kesiş dalgası.
# bicak: her mermide kısa, dönen rüzgâr bıçağı (hilal kama, 1.1 m açıklık, yatay; mermiyle döner)
# etek: dalga başına yerden yükseklikte açılan kesik ince halka (yarıçap 1; 8 bıçağın arasında açık sektörler kalır: kesik çizgi)
# Çıkış: godot/data/fx_kazahana_kazekiri_mai.bin
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from f31_40_yardim import *

basla(38)

n = 21
P = []
for i in range(n):
    u = i / (n - 1)
    a = (u - 0.5) * 2.4
    P.append(Vector((math.sin(a) * 0.55, math.cos(a) * 0.3 - 0.15, 0.0)))
yan = lambda u, i: Vector((math.sin((u - 0.5) * 2.4), math.cos((u - 0.5) * 2.4) * 0.3, 0)).normalized()
y = serit(P, lambda u: 0.07 * (1 - abs(2 * u - 1)) ** 0.8 + 0.004, yan, G=lambda u, v: v * (1 - abs(2 * u - 1)),
          A=lambda u: 1 - 0.5 * abs(2 * u - 1), kalin=0.3, nrm=lambda u, i: Vector((0, 0, 1)))
for k in range(len(y.R)):
    y.R[k] = abs(2 * y.R[k] - 1)
y.kur("bicak")

# etek: 8 ayrı kısa yay (her bıçak yönünde 24°), aralarında açık sektör
y = YapA()
for k in range(8):
    a0 = k * math.tau / 8 - math.radians(12)
    Q = yay_noktalari(1.0, a0, a0 + math.radians(24), 9)
    s = serit(Q, lambda u: 0.035 * (1 - abs(2 * u - 1)) ** 0.5 + 0.003, lambda u, i: (Vector((Q[i].x, Q[i].y, 0)).normalized() * 0.3 + Vector((0, 0, 1))).normalized(),
              G=lambda u, v: 0.6 * v, A=lambda u: 1 - 0.5 * abs(2 * u - 1), faz=k / 8)
    for j in range(len(s.R)):
        s.R[j] = abs(2 * s.R[j] - 1)
    y.ekle(s)
y.kur("etek")

disa_aktar("kazahana_kazekiri_mai")
if "--onizle" in sys.argv:
    bpy.data.objects["etek"].scale = (4, 4, 4)
    onizle2("kazahana_kazekiri_mai", "fB", yerlesim={"bicak": (0, 0, 1.1), "etek": (0, 0, 1.1)}, acilar=[
        ("ust", (0, 0, 12), (0, 0, 0), 9.5), ("capraz", (-5, -5, 4), (0, 0, 1.0), 9.0)])
