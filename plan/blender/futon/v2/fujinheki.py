# Fūjinheki v2 (Fūton rehberi kart 029, palet V): düz, yükselen rüzgâr duvarı (oynanış alanı kullanıcının çevresinde 3 m: duvar
# o çemberin üstünde). Zemin çizgisinden yukarı akan DÜZ paralel şerit demetleri; demetler arasında açık görüş bantları; her
# demetin iki ucu belirgin (kalın kenar şeridi). Temas: akım yukarı çatallanır. Çıkış: godot/data/fx_fujinheki.bin
import sys, math, random
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/katon/v2")
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/futon/v2")
from v2_kit import basla, disa_aktar, Yap
from f21_30_yardim import *

basla(29)
X, Y, Z = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))
R0, H = 2.8, 3.0

# 1) perde: 6 demet × 4 düz dikey şerit (kök zeminde, uç yukarıda); demetler arası boşluk
y = Yap()
for k in range(6):
    a0 = k * math.tau / 6
    for j in range(4):
        a = a0 + (j - 1.5) * 0.11
        ucta = j in (0, 3)
        hh = H * (1.0 if ucta else random.uniform(0.75, 0.92))
        pts = [Vector((math.cos(a) * R0 * (1 - 0.06 * u), math.sin(a) * R0 * (1 - 0.06 * u), hh * u)) for u in [i / 15 for i in range(16)]]
        tang = Vector((-math.sin(a), math.cos(a), 0))
        y.ekle(serit(pts, (lambda u: 0.2 * (1 - u) ** 0.3 + 0.02) if ucta else (lambda u: 0.11 * (1 - u) ** 0.4 + 0.01),
                     yan=lambda i, u, t, tang=tang: tang, r=lambda u: u, g=0.95 if ucta else 0.35, kama=0.2, uv_boy=1.5, b=k / 6))
y.kur("perde")

# 2) zemin çizgisi: her demetin dibinde yerde yatan kısa yay (kalkanın sınırı)
y = Yap()
for k in range(6):
    a0 = k * math.tau / 6
    pts = yay((0, 0, 0.03), R0, a0 - 0.3, a0 + 0.3, 12, "z")
    y.ekle(serit(pts, lambda u: 0.22 * math.sin(math.pi * u) ** 0.5 + 0.02, yan=lambda i, u, t: t.cross(Z), r=lambda u: abs(2 * u - 1), g=0.6, kama=0.1))
y.kur("taban")

# 3) çatal: temasta akım yukarı ikiye ayrılır (kök altta orijinde, XZ düzlemi = duvar yüzeyi)
y = Yap()
gov = [Vector((0, 0, -0.6 + 0.8 * u)) for u in [i / 7 for i in range(8)]]
y.ekle(serit(gov, lambda u: 0.2, yan=lambda i, u, t: X, r=lambda u: u * 0.3, g=0.9, kama=0.15))
for s in (-1, 1):
    pts = [Vector((s * 0.9 * u ** 1.5, 0, 0.2 + 1.4 * u)) for u in [i / 11 for i in range(12)]]
    y.ekle(serit(pts, lambda u: 0.16 * (1 - u) ** 0.5 + 0.01, yan=lambda i, u, t: Y.cross(t).normalized(), r=lambda u: 0.3 + 0.7 * u, g=0.9, kama=0.15))
y.kur("catal")

disa_aktar("fujinheki")
if "--onizle" in sys.argv:
    onizle_f("fujinheki", "fV", yerlesim={"catal": (5, 0, 1.0)},
             acilar=[("yan", (0, -14, 1.5), (0, 0, 1.5), 9.0), ("capraz", (9, -9, 7), (0, 0, 1.0), 10.0)])
