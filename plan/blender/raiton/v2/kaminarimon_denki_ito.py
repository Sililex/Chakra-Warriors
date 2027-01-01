# Raiton: Denki Ito Wana v2 (Raiton rehberi kart 067, palet J): yere saplı iki kunai arasına gerilen ince düz elektrik teli.
# sert_tel   : 1 m düz ince tel (Y 0 -> 1, oyunda iki uç arası boya ölçeklenir); ana tel + çok ince yoldaş lif
# sert_darbe : tel boyunca koşan kısa darbe (0.45 m, telin çevresinde kırık sarmal), Y ekseninde ortalı
# sert_dugum : kunai halkasındaki sabitleme düğümü (küçük kırık yıldız)
# sert_atla  : temas anında telden hedefe atlayan kanal (Y 0 -> 1)
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r61_70_yardim import *

ID = "kaminarimon_denki_ito"
basla(67)

y = Y()
serit(y, kirik((0, 0, 0), (0, 1, 0), 24, 0.004), 0.028, g=1.0, b=0.2, a=1.0, sivri=None)
serit(y, kirik((0.012, 0.02, 0.0), (0.012, 0.98, 0.0), 30, 0.01), 0.01, g=0.3, b=0.6, a=0.4, r0=0.02, r1=0.98, sivri=None)
y.kur("sert_tel")

y = Y()
pts = [Vector((0.04 * math.cos(u * 18), -0.22 + 0.44 * u, 0.04 * math.sin(u * 18))) for u in [j / 14 for j in range(15)]]
pts = [p + Vector((random.uniform(-1, 1), 0, random.uniform(-1, 1))) * 0.01 for p in pts]
serit(y, pts, lambda u: 0.05 * math.sin(math.pi * u) + 0.01, g=1.0, b=0.4, a=1.0, sivri=None)
for s in (-1, 1):
    p0 = Vector((0, 0.05 * s, 0))
    serit(y, kirik(p0, p0 + Vector((random.uniform(-0.1, 0.1), 0.06 * s, random.uniform(0.08, 0.14) * s)), 2, 0.02), 0.02, g=0.3, b=0.8, a=0.4, sivri=(0.8, 0.05))
y.kur("sert_darbe")

y = Y()
for i in range(5):
    d = Vector((random.uniform(-1, 1), random.uniform(-1, 1), random.uniform(-0.3, 1))).normalized()
    serit(y, kirik((0, 0, 0), d * random.uniform(0.1, 0.16), 2, 0.03), 0.03 if i < 2 else 0.016, g=1.0 if i < 2 else 0.35, b=random.random(), a=0.8, sivri=(0.7, 0.05))
y.kur("sert_dugum")

y = Y()
serit(y, kirik((0, 0, 0), (0, 1, 0), 6, 0.1), 0.05, g=1.0, b=0.3, a=1.0, sivri=(0.7, 0.3))
dal(y, kirik((0, 0, 0), (0, 1, 0), 6, 0.1), 2, 0.25, 0.02, g=0.25, a=0.3, parca=2)
y.kur("sert_atla")

disa_aktar(ID)

if "--onizle" in sys.argv:
    pal = ["335978", "6AD4FF", "EDFAFF"]
    bpy.data.objects["sert_tel"].scale = (1, 3, 1)
    bpy.data.objects["sert_darbe"].location = (0, 1.2, 0)
    bpy.data.objects["sert_dugum"].location = (0, 0, 0)
    bpy.data.objects["sert_atla"].location = (0.6, 1.8, 0)
    onizle3(ID, pal, acilar=[("yan", (3, 1.5, 0.8), (0, 1.5, 0), 3.5)])
