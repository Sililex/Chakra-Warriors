# Fūton: Senpūken v2 (Fūton rehberi kart 027, palet H): boğumlara sarılmış rüzgâr yumruğu.
# Sargı: ön kolda dar girdap, üç sarmal şerit; dirsek tarafında geniş, yumruğun önünde sıkışır (+Y = yumruğun önü).
# Helezon: boğum hizasında kısa, öne açılan iki kollu sarmal (temas anı, tozu öne iter). Çıkış: godot/data/fx_futon_senpuken.bin
import sys, math, random
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/katon/v2")
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/futon/v2")
from v2_kit import basla, disa_aktar, Yap
from f21_30_yardim import *

basla(27)
X, Y, Z = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))

# 1) sargı: y -0.4 (dirsek yanı, kök) → +0.22 (yumruğun önü, uç); yarıçap 0.21 → 0.07, 1.6 tur
y = Yap()
for k in range(3):
    pts = []
    for i in range(26):
        u = i / 25
        a = k * math.tau / 3 + u * 1.6 * math.tau
        r = 0.21 - 0.14 * u ** 1.3
        pts.append(Vector((math.cos(a) * r, -0.4 + 0.62 * u, math.sin(a) * r)))
    y.ekle(serit(pts, lambda u: 0.06 * (1 - u) ** 0.4 + 0.008, yan=lambda i, u, t: Y, r=lambda u: u, g=0.6 if k == 0 else 0.3, kama=0.15, uv_boy=2.0))
y.kur("sargi")

# 2) helezon: boğumdan öne açılan iki kollu kısa sarmal (yarıçap 0.12 → 0.95, boy 1.3)
y = Yap()
for k in range(2):
    pts = []
    for i in range(24):
        u = i / 23
        a = k * math.pi + u * 1.3 * math.tau
        r = 0.12 + 0.83 * u ** 0.8
        pts.append(Vector((math.cos(a) * r, 1.3 * u ** 1.2, math.sin(a) * r)))
    y.ekle(serit(pts, lambda u: 0.22 * (1 - u) ** 0.5 + 0.015, yan=lambda i, u, t: Y, r=lambda u: u, g=0.9, kama=0.2))
# önde yassı basınç yayı (helezonun ucunda, yarım halka)
pts = yay((0, 1.25, 0), 0.9, math.radians(-150), math.radians(150), 24, "y")
y.ekle(serit(pts, lambda u: 0.18 * math.sin(math.pi * u) ** 0.6 + 0.01, yan=lambda i, u, t: Y, r=lambda u: abs(2 * u - 1), g=1.0, kama=0.15))
y.kur("helezon")

disa_aktar("futon_senpuken")
if "--onizle" in sys.argv:
    onizle_f("futon_senpuken", "fH", yerlesim={"helezon": (2.0, 0, 0)},
             acilar=[("yan", (1, -0.2, 6), (1, -0.19, 0), 3.5), ("capraz", (4, -3, 2), (1, 0.4, 0), 3.5)])
