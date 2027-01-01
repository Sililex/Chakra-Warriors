# Raiton kart 016 · Erubō (palet A): dirsek ucunda sıkışan zırh darbesi. Işık yumrukta değil dirsekte toplanır.
# Parçalar: dirsek (dirsek ucundan geriye yatan yoğun kısa yaylar, 0.5 m, +Y = geriye), kol (ön kol boyunca ince örtü, 0.3 m),
# beden (atılışta sırt boyunca geriye akan 4 yay, 0.6 m), halka (dirseğe dik açılan basınç halkası, normal +Y, yarıçap 0.6).
# Çıkış: godot/data/fx_erubo.bin
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r1120_yardim import *

basla(16)
rnd = random.Random(16)

# dirsek: kökte sıkı düğüm (yarıçap 0.08 çevresinde 3 kısa sarmal) + geriye yatan 6 yay (koni ~25°)
y = YapA()
for k in range(6):
    a = k * math.tau / 6 + rnd.uniform(-0.3, 0.3)
    yan = Vector((math.cos(a), 0, math.sin(a))) * rnd.uniform(0.08, 0.17)
    uc = Vector((0, rnd.uniform(0.35, 0.55), 0)) + yan * 1.6
    q = kirik_yol(yan * 0.4, uc, derin=3, sapma=0.22, rnd=rnd)
    kanal(y, q, 0.03 if k % 2 == 0 else 0.018, g=1.0 if k % 2 == 0 else 0.0, b=k / 6, sivri=0.5)
for k in range(3):
    a0 = rnd.uniform(0, math.tau)
    pts = [Vector((math.cos(a0 + i * 0.5) * 0.085, (i / 8) * 0.12 - 0.04, math.sin(a0 + i * 0.5) * 0.085)) + Vector((rnd.uniform(-0.01, 0.01), 0, rnd.uniform(-0.01, 0.01))) for i in range(9)]
    kanal(y, pts, 0.022, g=1.0, b=0.3 + k * 0.2, r0=0.0, r1=0.3, sivri=0.3)
y.kur("dirsek")

# ön kol örtüsü: dirsekten bileğe 3 ince yay (oyunda kemikler arasına oturur)
y = YapA()
for k in range(3):
    a = k * math.tau / 3
    o = Vector((math.cos(a) * 0.05, 0, math.sin(a) * 0.05))
    kanal(y, kirik_yol(o, Vector((0, 0.3, 0)) + o * 0.6, derin=3, sapma=0.2, rnd=rnd), 0.014, g=0.0, b=k / 3, sivri=0.5)
y.kur("kol")

# beden: sırt boyunca (kalça → baş, 0.6 m) geriye akan yaylar
y = YapA()
for k in range(4):
    a = math.radians(-60 + k * 40)
    o = Vector((math.sin(a) * 0.17, 0, -math.cos(a) * 0.17))
    q = kirik_yol(o + Vector((0, 0.05, 0)), o * 1.6 + Vector((0, 0.65, -0.06)), derin=3, sapma=0.18, rnd=rnd)
    kanal(y, q, 0.022 if k % 2 == 0 else 0.014, g=1.0 if k % 2 == 0 else 0.0, b=k / 4, sivri=0.5)
y.kur("beden")

# basınç halkası: XZ düzleminde kırık halka + dışa 8 kısa diken (normal +Y = darbe yönü)
y = YapA()
n = 33
pts = []
for i in range(n):
    a = i / (n - 1) * math.tau
    rr = 0.6 * (1 + rnd.uniform(-0.08, 0.08))
    pts.append(Vector((math.cos(a) * rr, rnd.uniform(-0.03, 0.03), math.sin(a) * rr)))
pts[-1] = pts[0].copy()
kanal(y, pts, 0.035, g=1.0, b=0.2, sivri=0.0, capraz=True)
for k in range(8):
    a = k * math.tau / 8 + rnd.uniform(-0.2, 0.2)
    p0 = Vector((math.cos(a) * 0.6, 0, math.sin(a) * 0.6))
    kanal(y, kirik_yol(p0, p0 * 1.55 + Vector((0, rnd.uniform(0.0, 0.15), 0)), derin=2, sapma=0.2, rnd=rnd), 0.018, g=0.0, b=0.5 + k * 0.05, r0=0.5, r1=1.0, sivri=0.6)
y.kur("halka")

disa_aktar("erubo")
if "--onizle" in sys.argv:
    bpy.data.objects["dirsek"].location = (-1.5, 0, 1.2)
    bpy.data.objects["kol"].location = (-1.5, -0.3, 1.2)
    bpy.data.objects["beden"].location = (0, 0, 0.8)
    bpy.data.objects["beden"].rotation_euler = (math.radians(90), 0, 0)
    bpy.data.objects["halka"].location = (1.6, 0, 1.2)
    onizle_r("erubo", "A", acilar=[("yan", (0, -6, 1.2), (0, 0, 1.2), 4.5), ("capraz", (-4, -4, 3), (0, 0, 1.1), 4.5)])
