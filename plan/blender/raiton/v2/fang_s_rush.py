# Raiton kart 017 · Fang's Rush (palet J): ikiz kılıçla ileri delen hücum. Önce metal silüeti (oyundaki Kiba), sonra akım: kesici kenar ince,
# sırt tarafı kırık. Atılışta iki kesici kenar paralel iz bırakır, uçlar hedefte dar bir V oluşturur; temas eden ağızdan dışa kısa çentikler.
# Parçalar: akim (bıçak boyunca 0.9 m, +Y: ince düz kenar + kırık sırt yayları), iz (6 m ince düz kenar izi), isir (dar V, uç 0,0), centik (dışa çentik).
# Çıkış: godot/data/fx_fang_s_rush.bin
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r1120_yardim import *

basla(17)
rnd = random.Random(17)

# bıçak akımı: kesici kenarda (+X) ince düz hat, sırtta (-X) kırık kısa yaylar
y = YapA()
kenar = [Vector((0.018, 0.08 + i / 10 * 0.82, 0)) for i in range(11)]
kanal(y, kenar, lambda u: 0.012 * (1 - 0.5 * u), g=1.0, b=0.1, sivri=0.2)
for k in range(5):
    y0 = 0.12 + k * 0.15
    q = kirik_yol(Vector((-0.02, y0, 0)), Vector((-0.06 - rnd.uniform(0, 0.05), y0 + rnd.uniform(0.12, 0.2), rnd.uniform(-0.03, 0.03))), derin=2, sapma=0.35, rnd=rnd)
    kanal(y, q, 0.012, g=0.0, b=k / 5, r0=y0, r1=y0 + 0.2, sivri=0.5)
y.kur("akim")

# paralel iz: neredeyse düz, ince; birkaç sert kırık
y = YapA()
ana = kirik_yol(Vector((0, 0, 0)), Vector((0, 6.0, 0)), derin=4, sapma=0.012, rnd=rnd)
kanal(y, ana, lambda u: 0.012 + 0.02 * u, g=1.0, b=0.2, sivri=0.0)
y.kur("iz")

# ısırık: iki ağız öne doğru daralan V (kollar 0.9 m), uçlar tek noktada
y = YapA()
for s in (-1, 1):
    q = kirik_yol(Vector((s * 0.45, -0.9, rnd.uniform(-0.05, 0.05))), Vector((0, 0, 0)), derin=3, sapma=0.06, rnd=rnd)
    kanal(y, q, lambda u: 0.028 + 0.012 * u, g=1.0, b=0.3 if s < 0 else 0.6, sivri=0.0)
y.kur("isir")

# çentikler: temas noktasından dışa 7 kısa kırık
y = YapA()
for k in range(7):
    a = k * math.tau / 7 + rnd.uniform(-0.3, 0.3)
    uc = Vector((math.cos(a) * 0.45, rnd.uniform(0.0, 0.3), math.sin(a) * 0.45))
    kanal(y, kirik_yol(Vector((0, 0, 0)), uc, derin=2, sapma=0.3, rnd=rnd), 0.016, g=0.5, b=k / 7, sivri=0.6)
y.kur("centik")

disa_aktar("fang_s_rush")
if "--onizle" in sys.argv:
    bpy.data.objects["akim"].location = (-1.5, 0, 1.0)
    bpy.data.objects["akim"].scale = (2, 2, 2)
    bpy.data.objects["iz"].location = (0.4, -5, 1.1)
    kopya("iz", (-0.4, -5, 1.1))
    bpy.data.objects["isir"].location = (0, 1.9, 1.1)
    bpy.data.objects["centik"].location = (0, 1.9, 1.1)
    onizle_r("fang_s_rush", "J", acilar=[("capraz", (-5, -6, 4), (0, -1, 1), 7.0), ("ust", (0, -1, 15), (0, -1, 0), 8.0)])
