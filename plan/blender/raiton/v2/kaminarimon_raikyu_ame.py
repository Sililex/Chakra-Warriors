# Raiton: Raikyū no Ame v2 (Raiton rehberi kart 069, palet G): gökten inen ayrı yıldırım küreleri.
# sert_dugum : alan üstünde ön uyarı düğümü (küçük, seyrek kırık yıldız)
# sert_top   : düşen küre: kesişen kırık halkalardan yumak (yarıçap 0.45), alt yarısı basık; çekirdek ana omurga
# sert_kuyruk: kürenin üstünde kalan kısa tel kuyruk (Z 0 -> 1.2 m), R aşağıdan yukarı
# sert_dis   : inişte tabandan çevreye açılan kırık dişler (yerde, R merkezden dışa)
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r61_70_yardim import *

ID = "kaminarimon_raikyu_ame"
basla(69)

y = Y()
for i in range(6):
    d = Vector((random.uniform(-1, 1), random.uniform(-1, 1), random.uniform(-1, 1))).normalized()
    serit(y, kirik((0, 0, 0), d * random.uniform(0.18, 0.3), 2, 0.04), 0.03 if i < 2 else 0.016, g=0.9 if i < 2 else 0.3, b=random.random(), a=0.7, sivri=(0.6, 0.05))
y.kur("sert_dugum")

y = Y()
for k in range(6):
    ax = Vector((random.uniform(-1, 1), random.uniform(-1, 1), random.uniform(-1, 1))).normalized()
    ref = ax.orthogonal().normalized()
    ref2 = ax.cross(ref)
    pts = []
    for j in range(15):
        a = j / 14 * math.tau * random.uniform(0.75, 0.95)
        r = 0.45 + random.uniform(-0.06, 0.06)
        p = (ref * math.cos(a) + ref2 * math.sin(a)) * r
        if p.z < 0:
            p.z *= 0.65   # alt yarı sıkışır
        pts.append(p)
    serit(y, pts, 0.06 if k < 2 else 0.03, g=1.0 if k < 2 else 0.45, b=random.random(), a=0.9 if k < 2 else 0.5, r0=0.0, r1=1.0, sivri=(0.4, 0.4))
for i in range(5):   # çekirdek: merkezden kısa kırıklar
    d = Vector((random.uniform(-1, 1), random.uniform(-1, 1), random.uniform(-0.6, 1))).normalized()
    serit(y, kirik((0, 0, 0), d * 0.3, 3, 0.05), 0.07, g=1.0, b=random.random(), a=1.0, sivri=(1.0, 0.2))
y.kur("sert_top")

y = Y()
for k in range(3):
    pts = kirik((random.uniform(-0.1, 0.1), random.uniform(-0.1, 0.1), 0.2), (random.uniform(-0.15, 0.15), random.uniform(-0.15, 0.15), 1.2 - 0.2 * k), 6, 0.06)
    serit(y, pts, 0.045 if k == 0 else 0.022, g=1.0 if k == 0 else 0.35, b=random.random(), a=0.8, sivri=(0.8, 0.05))
y.kur("sert_kuyruk")

y = Y()
for i in range(10):
    a = i / 10 * math.tau + random.uniform(-0.2, 0.2)
    d = Vector((math.cos(a), math.sin(a), 0))
    p0 = d * 0.25 + Vector((0, 0, 0.05))
    p1 = d * random.uniform(1.1, 1.7) + Vector((0, 0, random.uniform(0.15, 0.5)))
    pts = kirik(p0, p1, 4, 0.1)
    serit(y, pts, 0.08 if i % 2 == 0 else 0.04, g=1.0 if i % 2 == 0 else 0.4, b=random.random(), a=0.4 + 0.5 * (i % 2 == 0), sivri=(0.9, 0.05))
y.kur("sert_dis")

disa_aktar(ID)

if "--onizle" in sys.argv:
    pal = ["263C67", "559CED", "D9F5FF"]
    bpy.data.objects["sert_top"].location = (0, 0, 1.6)
    bpy.data.objects["sert_kuyruk"].location = (0, 0, 1.6)
    bpy.data.objects["sert_dugum"].location = (-2.0, 0, 2.5)
    onizle3(ID, pal, acilar=[("yan", (6, -3, 1.6), (0, 0, 1.2), 5.0), ("ust", (0, 0, 8), (0, 0, 0), 4.5)])
