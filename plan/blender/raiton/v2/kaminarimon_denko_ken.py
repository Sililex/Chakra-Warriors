# Raiton: Denkō Ken v2 (Raiton rehberi kart 065, palet A): boğumda dönen şok halkası.
# sert_halka : parmak eklemlerini saran dar halka (yarıçap 0.1, Y = yumruk yönü); üç kırık tur + dışa kısa dikenler, R halka boyunca
# sert_on    : vuruşta boğum önünde yassılaşan halkanın açtığı kısa ileri dişler (düz disk değil, kırık ışınlar), R merkezden dışa
# sert_kivilcim : hedefin omzunda tutulan kısa çift kıvılcım
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r61_70_yardim import *

ID = "kaminarimon_denko_ken"
basla(65)

y = Y()
for k in range(3):
    rr = 0.1 + 0.012 * k
    a0 = random.uniform(0, math.tau)
    pts = []
    for j in range(17):
        a = a0 + j / 16 * math.tau * 1.05
        r = rr + random.uniform(-0.012, 0.012)
        pts.append(Vector((math.cos(a) * r, random.uniform(-0.018, 0.018), math.sin(a) * r)))
    serit(y, pts, 0.03 if k == 0 else 0.016, g=1.0 if k == 0 else 0.45, b=random.random(), a=0.9 if k == 0 else 0.5, sivri=(0.5, 0.5))
for i in range(7):
    a = i / 7 * math.tau + random.uniform(-0.2, 0.2)
    d = Vector((math.cos(a), random.uniform(-0.2, 0.5), math.sin(a))).normalized()
    p0 = Vector((math.cos(a) * 0.105, 0, math.sin(a) * 0.105))
    serit(y, kirik(p0, p0 + d * random.uniform(0.06, 0.12), 2, 0.015), 0.014, g=0.25, b=random.random(), a=0.35, r0=i / 7, r1=i / 7 + 0.05, sivri=(0.8, 0.05))
y.kur("sert_halka")

y = Y()
for i in range(10):
    a = i / 10 * math.tau + random.uniform(-0.15, 0.15)
    d = Vector((math.cos(a) * 0.8, 0.6, math.sin(a) * 0.8)).normalized()
    p0 = Vector((math.cos(a) * 0.1, 0.02, math.sin(a) * 0.1))
    boy = random.uniform(0.25, 0.45)
    serit(y, kirik(p0, p0 + d * boy, 3, 0.05), 0.05 if i % 2 == 0 else 0.025, g=1.0 if i % 2 == 0 else 0.4, b=random.random(), a=0.7, sivri=(0.9, 0.05))
y.kur("sert_on")

y = Y()
for s in (-1, 1):
    p0 = Vector((0, 0, 0))
    serit(y, kirik(p0, Vector((0.12 * s, 0.05, 0.22)), 3, 0.04), 0.035, g=1.0, b=0.3 + 0.4 * s, a=0.8, sivri=(0.8, 0.05))
    serit(y, kirik(p0, Vector((0.18 * s, -0.08, 0.08)), 2, 0.03), 0.02, g=0.3, b=0.6, a=0.4, sivri=(0.8, 0.05))
y.kur("sert_kivilcim")

disa_aktar(ID)

if "--onizle" in sys.argv:
    pal = ["224CB8", "4FAFFF", "CBF9FF"]
    bpy.data.objects["sert_on"].location = (0.8, 0, 0)
    bpy.data.objects["sert_kivilcim"].location = (-0.8, 0, 0)
    onizle3(ID, pal, acilar=[("on", (0, -4, 0.5), (0, 0, 0), 2.2), ("yan", (4, -1, 1.5), (0, 0, 0), 2.2)])
