# Suiton: Suichū Hōgeki v2 (Suiton rehberi kart 008): sopa kancasıyla rakibi havaya kaldırır, dört yandan yerden fışkıran su kolları havadakini döver.
# serit: yerden (0,0,0) çıkıp öne-yukarı (0, 3.2, 3.0) noktasına kıvrılan kalın su kolu; ucu yumruk gibi şişkin, gövdesinde sarmal köpük
#   (A: kökten uca; oyunda kol ileri doğru büyür, kökten çözülür). patla: uç vuruşunda +Y yönüne açılan basık dilli patlama.
# kanca: sopa ucundan yukarı savuran dikey yay (önde aşağıdan yukarı, +Z). islak dokusu yok (kolların kökü ortak yer izi ile).
import sys, os, math, random
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/katon/v2")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from v2_kit import basla, disa_aktar
from s001_yardim import *
import bpy
from mathutils import Vector, noise

basla(88)
random.seed(8)

# serit
yol = cr([(0, 0, -0.3), (0, 0.1, 1.0), (0, 0.8, 2.2), (0, 2.0, 2.9), (0, 3.2, 3.0)], 36)
se = serit_tup(yol, lambda u: (0.38 + 0.12 * math.sin(u * math.pi * 3) * 0.3 + (0.28 * ((u - 0.82) / 0.18) ** 0.5 if u > 0.82 else 0.0),
                                0.38 + (0.28 * ((u - 0.82) / 0.18) ** 0.5 if u > 0.82 else 0.0)), m=12,
               kanal=lambda u, j, p: (u, 0.85 if ((j + int(u * 30)) % 12 in (0, 1)) or u > 0.93 else 0.05, u, 0.05 + 0.95 * u),
               yukari=Vector((1, 0, 0)))
for k in range(6):      # kökte yerden kopan dil halkası
    a = k / 6 * math.tau
    d = Vector((math.cos(a), math.sin(a), 0)); yan = Vector((-math.sin(a), math.cos(a), 0))
    se.ekle(yaprak(d * 0.4 + yan * 0.12, d * 0.4 - yan * 0.12, d * 0.95 + Vector((0, 0, 0.6)), kal=0.04, n=4, m=5, kivir=d * 0.15,
                   kanal=lambda u, v, p: (u, 0.8 if u > 0.5 else 0.2, 0.5, 0.02)))
se.kur("serit")

# patla
pt = Y2()
for k in range(10):
    a = k / 10 * math.tau + random.uniform(-0.2, 0.2)
    d = Vector((math.cos(a), 0, math.sin(a))); yan = Vector((-math.sin(a), 0, math.cos(a)))
    boy = random.uniform(0.6, 1.1)
    pt.ekle(yaprak(d * 0.15 + yan * 0.1, d * 0.15 - yan * 0.1, d * (0.9 * boy) + Vector((0, 0.45 * boy, 0)), kal=0.05, n=5, m=6, kivir=d * 0.2,
                   kanal=lambda u, v, p: (u, 0.85 if u > 0.55 else 0.2, 0.5, 1.0 - 0.8 * u)))
top = [[Vector((math.cos(i / 14 * math.tau) * 0.4 * math.sin(j / 8 * math.pi), -0.15 + 0.35 * (j / 8), math.sin(i / 14 * math.tau) * 0.4 * math.sin(j / 8 * math.pi)))
        for i in range(14)] for j in range(1, 8)]
pt.ekle(halkali(top, lambda i, j, p: (0.3, 0.7 if j > 4 else 0.1, 0.5, 0.95)))
pt.kur("patla")

# kanca: dikey yay (y ileri 1.3, aşağıdan yukarı)
yol = [Vector((0.0, 1.3 * math.cos(a), 1.3 + 1.3 * math.sin(a))) for a in [math.radians(-100 + 160 * u) for u in [i / 30 for i in range(31)]]]
kc = serit_tup(yol, lambda u: (0.32 * math.sin(u * math.pi) ** 0.5 + 0.03, 0.1 * math.sin(u * math.pi) ** 0.5 + 0.02), m=8,
               kanal=lambda u, j, p: (u, 0.85 if j in (0, 1, 7) else 0.1, u, 0.1 + 0.9 * u), yukari=Vector((1, 0, 0)))
kc.kur("kanca")
disa_aktar("suiton_suichu_hogeki", {})

if "--onizle" in sys.argv:
    sc = bpy.context.scene
    ob = {o.name: o for o in sc.objects}
    ob["patla"].location = (0, 3.4, 3.1); ob["patla"].rotation_euler = (math.radians(-60), 0, 0)
    ob["kanca"].location = (3.0, 0, 0)

    def poz(t):
        for o in sc.objects:
            if o.type == 'MESH' and o.data.materials:
                sonum_ayarla(o, 0.0)

    acilar = [("on", (0.5, 10.0, 3.0), (1, 1.5, 1.8), 40, None), ("yan", (10.0, 1.5, 2.5), (1, 1.5, 1.8), 40, None),
              ("omuz", (0.6, -7.0, 2.4), (1, 1.5, 1.8), 40, None), ("tepe", (1, 1.5, 14), (1, 1.5, 0), None, 9.0)]
    onizle_tam("suiton_suichu_hogeki", {"serit": "W", "patla": "W", "kanca": "W"}, acilar, poz=poz,
               seridler=[("dur", 0.0, ((8.0, -4.0, 4.0), (1, 1.5, 1.8), 40, None))], olcek=(-3.0, 0, 0))
