# Raiton: Denji Kunai (Denji Hōkō) v2 (Raiton rehberi kart 070, palet J): iki elektromanyetik ray arasında hızlanan kunai.
# sert_ray   : kunai ekseninin iki yanında paralel iki ray (±0.14 m, Y -0.1 -> 2.6); A arkadan öne artar (arkadan söner)
# sert_halka : raylar arasında öne kayan enine halka (yarıçap 0.17, kırık); oyunda uca doğru sıklaşan birkaç kopya
# sert_isin  : 40 m (Y 0 -> 40) düz merkez ok + iki ince kesik çizgi; R ileri
# sert_cikis : namlu çıkışında öne açılan kısa yelpaze
# sert_kesik : hat üzerindeki gerçek temasta ince çapraz kesik
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r61_70_yardim import *

ID = "kaminarimon_denji_hoko"
basla(70)

y = Y()
for s in (-1, 1):
    pts = kirik((0.14 * s, -0.1, 0), (0.14 * s, 2.6, 0), 16, 0.006)
    serit(y, pts, 0.04, g=1.0, b=0.3 + 0.3 * s, a=lambda u: 0.2 + 0.8 * u, sivri=(0.6, 0.6))
    pts = kirik((0.14 * s, 0.0, 0.03), (0.14 * s, 2.5, -0.03), 22, 0.02)
    serit(y, pts, 0.014, g=0.3, b=0.5, a=lambda u: 0.1 + 0.6 * u, sivri=(0.5, 0.5))
y.kur("sert_ray")

y = Y()
pts = []
for j in range(21):
    a = j / 20 * math.tau
    r = 0.17 + random.uniform(-0.012, 0.012)
    pts.append(Vector((math.cos(a) * r, random.uniform(-0.02, 0.02), math.sin(a) * r)))
serit(y, pts, 0.03, g=1.0, b=0.4, a=0.9, sivri=None)
y.kur("sert_halka")

y = Y()
serit(y, kirik((0, 0, 0), (0, 40, 0), 40, 0.012), lambda u: 0.16 * (1.0 - 0.5 * u) + 0.02, g=1.0, b=0.2, a=1.0, sivri=(0.6, 0.4))
for s in (-1, 1):
    u = random.uniform(0.0, 0.05)
    while u < 0.95:
        u1 = min(1.0, u + random.uniform(0.04, 0.1))
        serit(y, kirik((0.13 * s, u * 40, 0.02 * s), (0.11 * s, u1 * 40, -0.02 * s), 3, 0.02), 0.022, g=0.35, b=random.random(), a=0.5, r0=u, r1=u1, sivri=(0.3, 0.2))
        u = u1 + random.uniform(0.02, 0.06)
y.kur("sert_isin")

y = Y()
for i in range(8):
    a = i / 8 * math.tau
    d = Vector((math.cos(a) * 0.5, 1.0, math.sin(a) * 0.5)).normalized()
    serit(y, kirik((0, 0, 0), d * random.uniform(0.35, 0.6), 3, 0.05), 0.05 if i % 2 == 0 else 0.025, g=1.0 if i % 2 == 0 else 0.4, b=random.random(), a=0.7, sivri=(0.9, 0.05))
y.kur("sert_cikis")

y = Y()
for s in (-1, 1):
    serit(y, [Vector((-0.3, 0.0, -0.3 * s)), Vector((0.0, 0.02, 0.0)), Vector((0.3, 0.0, 0.3 * s))], 0.03, g=1.0 if s > 0 else 0.6, b=0.5, a=0.8, sivri=(0.1, 0.1))
y.kur("sert_kesik")

disa_aktar(ID)

if "--onizle" in sys.argv:
    pal = ["335978", "6AD4FF", "EDFAFF"]
    for i, yy in enumerate([0.4, 1.2, 1.7, 2.0, 2.2]):
        o = bpy.data.objects["sert_halka"].copy(); o.data = bpy.data.objects["sert_halka"].data
        bpy.context.scene.collection.objects.link(o); o.location = (0, yy, 0)
    bpy.data.objects["sert_isin"].location = (0, 2.7, 0)
    bpy.data.objects["sert_cikis"].location = (0, 2.6, 0)
    bpy.data.objects["sert_kesik"].location = (0, 6, 0)
    onizle3(ID, pal, acilar=[("capraz", (2.5, -1.5, 1.5), (0, 2.5, 0), 6.0)])
