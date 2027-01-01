# Jūha Reppūshō v2 (Fūton rehberi kart 044, palet B): iki avuçtan ileri itilen, iç içe mavi hilal rüzgâr dalgaları.
# hilal: üç iç içe hilal (öne dışbükey; ortası kalın, uçları incecik); aralarında geniş boşluk (parlamada kapanmaz).
#        alt hilal öne doğru yukarı kalkık (kaldırma), üst hilal kesik yönüne yatık (savrulma). Genişlik 4 m (oyunda tehlike konisine ölçeklenir).
# iz   : hilal uçlarından geriye kalan iki ince çizgi (artık iz)
# Eksen: +Y ileri, +Z yukarı. Çıkış: godot/data/fx_juha_reppusho.bin
import sys
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/futon/v2")
from f41_yardim import *

basla(44)
ID = "juha_reppusho"


def hilal(y, R, yari_aci, geri, z, kalin, egim_x=0.0, egim_y=0.0, B=0.3, n=30):
    """merkez arkada (0, geri - R); a = 90° öne bakan tepe. egim_x: öne doğru yukarı kalkış (rad), egim_y: yana yatma (rad)"""
    m = Vector((0, geri - R, z))
    pts = []
    for i in range(n):
        u = i / (n - 1)
        a = math.pi / 2 + (u - 0.5) * 2 * yari_aci
        p = m + Vector((math.cos(a) * R, math.sin(a) * R, 0))
        p.z += (p.y - geri) * math.tan(egim_x) + p.x * math.tan(egim_y)
        pts.append(p)
    serit(y, pts, lambda u: 0.02 + kalin * math.sin(u * math.pi) ** 1.6, lambda u, p, t: (0, -math.sin(egim_x), math.cos(egim_x)),
          G=lambda u, v: 0.3 + 0.7 * math.sin(u * math.pi) ** 2, B=B, sirt=0.14, kesit=5, r0=0.1, r1=0.1)


y = Yap()
hilal(y, 2.6, math.radians(52), 0.0, 0.0, 0.5, B=0.1)                                    # ön, en büyük (orta kat)
hilal(y, 2.1, math.radians(50), -0.6, -0.42, 0.32, egim_x=math.radians(14), B=0.45)      # alt: öne doğru kalkık
hilal(y, 2.0, math.radians(46), -0.75, 0.95, 0.28, egim_y=math.radians(9), B=0.8)        # üst: kesik yönüne yatık
EGIM = Matrix.Rotation(math.radians(34), 3, 'X')   # bütün dalga öne yatık: önden bakınca uçları aşağı inen dalga tepesi
for i, v in enumerate(y.V):
    y.V[i] = EGIM @ v
kur(y, "hilal")

y = Yap()
for s in (-1, 1):
    x0 = s * 2.6 * math.cos(math.pi / 2 - math.radians(52))
    y0 = 2.6 * math.sin(math.pi / 2 - math.radians(52)) - 2.6
    pts = [Vector((x0 * (1 - 0.1 * i / 13), y0 - 2.4 * i / 13, 0)) for i in range(14)]
    serit(y, pts, lambda u: 0.05 * (1 - u) + 0.008, lambda u, p, t: (0, 0, 1), G=lambda u, v: 0.5 * (1 - u), B=0.5, sirt=0.1, kesit=3)
for i, v in enumerate(y.V):
    y.V[i] = EGIM @ v
kur(y, "iz")

disa_aktar(ID)
if "--onizle" in sys.argv:
    onizle2(ID, "fB", acilar=[("on", (0, 9, 0.6), (0, 0, 0), 6.5), ("ust", (0, -1.5, 10), (0, -1.4, 0), 7.0), ("capraz", (-5, -5, 3), (0, -0.8, 0), 7.0)])
