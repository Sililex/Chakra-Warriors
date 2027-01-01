# Raiton: Raijin no Tate v2 (Raiton rehberi kart 066, palet E): önde dönen elektrik kalkanı (dikey düzlem, yarıçap 1 m, Y = ön).
# sert_cember : çeper: üç kırık yay (aralarında boşluk, dönüş okunur) + altı yük düğümü (oyundaki altı nokta, yarıçap 1)
# sert_isin   : merkezden çepere seyrek kırık ışınlar (orta yüz seyrek kalır), R merkezden dışa
# sert_yak    : düğümden mermiye atlayan kısa kanal (Y 0 -> 1, oyunda boya ölçeklenir)
# sert_yanik  : engellenen atışın sektöründe kısa yanma (çeper üstünde küçük kırık yelpaze)
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r61_70_yardim import *

ID = "kaminarimon_raijin_tate"
basla(66)


def P(a, r, y=0.0):
    return Vector((math.cos(a) * r, y, math.sin(a) * r))


y = Y()
for k in range(3):
    a0 = k / 3 * math.tau + 0.2
    pts = [P(a0 + j / 12 * math.radians(100), 1.04 + random.uniform(-0.05, 0.05), random.uniform(-0.04, 0.04)) for j in range(13)]
    serit(y, pts, 0.09, g=1.0, b=k / 3, a=1.0, r0=0.7, r1=1.0, sivri=(0.3, 0.2))
    pts = [P(a0 + 0.15 + j / 10 * math.radians(80), 1.15 + random.uniform(-0.04, 0.04), random.uniform(-0.05, 0.05)) for j in range(11)]
    serit(y, pts, 0.03, g=0.35, b=k / 3 + 0.1, a=0.5, r0=0.75, r1=1.0, sivri=(0.3, 0.1))
for i in range(6):   # altı yük düğümü: küçük kırık yıldız
    c = P(i * math.tau / 6, 1.0)
    for j in range(4):
        d = Vector((random.uniform(-1, 1), random.uniform(-0.3, 0.5), random.uniform(-1, 1))).normalized()
        serit(y, kirik(c, c + d * random.uniform(0.1, 0.18), 2, 0.03), 0.035, g=0.8, b=i / 6, a=0.9, r0=0.95, r1=1.0, sivri=(0.6, 0.05))
y.kur("sert_cember")

y = Y()
for i in range(5):
    a = i / 5 * math.tau + random.uniform(-0.3, 0.3)
    pts = kirik(P(a, 0.08), P(a + random.uniform(-0.3, 0.3), 0.98), 6, 0.08)
    serit(y, pts, 0.045 if i % 2 == 0 else 0.025, g=0.9 if i % 2 == 0 else 0.4, b=random.random(), a=0.7, sivri=(0.7, 0.3))
y.kur("sert_isin")

y = Y()
serit(y, kirik((0, 0, 0), (0, 1, 0), 6, 0.08), 0.05, g=1.0, b=0.3, a=1.0, sivri=(0.6, 0.2))
serit(y, kirik((0, 0, 0), (0.05, 0.9, 0.04), 5, 0.1), 0.02, g=0.3, b=0.7, a=0.4, sivri=(0.6, 0.2))
y.kur("sert_yak")

y = Y()
for i in range(6):
    a = math.radians(-50 + 20 * i)
    d = Vector((math.cos(a) * 0.4, random.uniform(0.2, 0.9), math.sin(a) * 0.4 + 0.5)).normalized()
    serit(y, kirik((0, 0, 0), d * random.uniform(0.2, 0.38), 3, 0.05), 0.04 if i % 2 else 0.022, g=0.9 if i % 2 else 0.3, b=random.random(), a=0.6, sivri=(0.9, 0.05))
y.kur("sert_yanik")

disa_aktar(ID)

if "--onizle" in sys.argv:
    pal = ["225BD7", "64CFFF", "E8FCFF"]
    bpy.data.objects["sert_yak"].location = (2.0, 0, 0)
    bpy.data.objects["sert_yanik"].location = (-2.0, 0, 0)
    onizle3(ID, pal, acilar=[("on", (0, -6, 0), (0, 0, 0), 5.5), ("capraz", (4, -4, 2), (0, 0, 0), 5.5)])
