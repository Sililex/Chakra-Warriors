# Raiton: Shiden (Hatake) v2 (Raiton rehberi kart 063, palet V): dar, uzun, delici mor ışın.
# sert_isin  : 30 m (Y 0 -> 30) neredeyse düz soluk beyaz merkez + iki ince menekşe kenar hattı + kenar boyunca kısa TERS çatallar
# sert_topla : el kenarında sıkışan tek mor odak (küçük kıvrık lifler merkeze yürür; R dıştan merkeze)
# sert_centik: geçilen hedefte yerel çentik (V biçimli kırık + kısa lifler), ışın ekseni Y
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r61_70_yardim import *

ID = "hatake_shiden"
basla(63)
UZ = 30.0

y = Y()
ana = kirik((0, 0, 0), (0, UZ, 0), 70, 0.035)
serit(y, ana, lambda u: 0.15 * (1.0 - 0.35 * u), g=1.0, b=0.1, a=1.0, sivri=(0.5, 0.6))
for s in (-1, 1):
    kenar = kirik((0.06 * s, 0.3, 0.02 * s), (0.05 * s, UZ * 0.97, -0.02 * s), 90, 0.05)
    serit(y, kenar, 0.03, g=0.45, b=0.5 + 0.2 * s, a=0.55, r0=0.01, r1=0.97, sivri=(0.3, 0.3))
# kısa ters çatallar (geriye, köke doğru açılan), kenar boyunca seyrek
dal(y, ana, 34, 0.75, 0.045, g=0.3, a=0.35, ileri=0.75, acik=0.65, parca=3, genlik=0.3, aralik=(0.04, 0.97), geri=True)
y.kur("sert_isin")

y = Y()
for i in range(9):
    th = random.uniform(0, math.tau); ph = random.uniform(-1.2, 1.2)
    d = Vector((math.cos(th) * math.cos(ph), math.sin(th) * math.cos(ph), math.sin(ph)))
    p0 = d * random.uniform(0.16, 0.24)
    yan = d.cross(Vector((0, 0, 1))).normalized() if abs(d.z) < 0.9 else Vector((1, 0, 0))
    pts = [p0.lerp(Vector((0, 0, 0)), u) + yan * math.sin(u * math.pi) * 0.06 for u in [j / 4 for j in range(5)]]
    pts = [p + Vector((random.uniform(-1, 1), random.uniform(-1, 1), random.uniform(-1, 1))) * 0.012 for p in pts]
    serit(y, pts, 0.03 if i < 3 else 0.016, g=1.0 if i < 3 else 0.35, b=random.random(), a=0.8, sivri=(0.3, 0.6))
y.kur("sert_topla")

y = Y()
for s in (-1, 1):
    serit(y, kirik((0, -0.05, 0), (0.28 * s, -0.35, 0.12 * s), 3, 0.03), 0.06, g=1.0, b=0.3, a=0.9, sivri=(0.9, 0.1))
    serit(y, kirik((0, -0.05, 0), (0.12 * s, -0.3, -0.26 * s), 3, 0.03), 0.04, g=0.6, b=0.7, a=0.7, sivri=(0.9, 0.1))
for i in range(5):
    th = i / 5 * math.tau
    d = Vector((math.cos(th), 0.3, math.sin(th))).normalized()
    serit(y, kirik((0, 0, 0), d * random.uniform(0.25, 0.4), 3, 0.05), 0.018, g=0.25, b=random.random(), a=0.4, sivri=(0.7, 0.05))
y.kur("sert_centik")

disa_aktar(ID)

if "--onizle" in sys.argv:
    pal = ["482184", "AC61FF", "F5DFFF"]
    bpy.data.objects["sert_topla"].location = (0, -1.5, 0)
    bpy.data.objects["sert_topla"].scale = (3, 3, 3)
    bpy.data.objects["sert_centik"].location = (0, 3.0, 0)
    bpy.data.objects["sert_centik"].scale = (3, 3, 3)
    onizle3(ID, pal, acilar=[("yan", (5, 4, 0.5), (0, 4, 0), 10.0), ("uzun", (12, 15, 6), (0, 15, 0), 32.0)])
