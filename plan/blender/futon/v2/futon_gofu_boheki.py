# Fūton: Gōfū Bōheki v2 (Fūton rehberi kart 030, palet V): katmanlı dışbükey rüzgâr siperi (oynanış: 4 m önde, ±7.5 m yan, ±2 m derin).
# Planda dışbükey iki kavis katmanı (ön ve arka), her katman yatay ince çizgi sıraları; Godot'ta ters yönde akar. Çevre çerçevesi
# belirgin: taban çizgisi, üst kavis ve iki yan dikme. Darbe: yüzeyde açılıp çepere yayılan halka çukur. Fujinheki'nin düz dikey
# şeritlerinden ayrı: burada yatay, kavisli, katmanlı. Çıkış: godot/data/fx_futon_gofu_boheki.bin
import sys, math, random
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/katon/v2")
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/futon/v2")
from v2_kit import basla, disa_aktar, Yap
from f21_30_yardim import *

basla(30)
X, Y, Z = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))
W, H, B = 7.3, 4.2, 1.3     # yarı genişlik, yükseklik, dışbükeylik (merkez önde)


def kavis(x, z, geri):
    """dışbükey siper yüzeyi: merkez +Y'de; üst kısım hafif geriye yatık"""
    return Vector((x, B * (1 - (x / W) ** 2) - geri - 0.25 * (z / H) ** 2, z))


def katman(geri, kayma, ad, g):
    y = Yap()
    for k in range(7):
        z = 0.35 + k * (H - 0.7) / 6 + kayma
        yx = W * (0.97 - 0.12 * (z / H) ** 2)
        pts = [kavis(-yx + 2 * yx * u, z + 0.07 * math.sin(u * 7 + k), geri) for u in [i / 29 for i in range(30)]]
        y.ekle(serit(pts, lambda u: 0.13 * math.sin(math.pi * u) ** 0.3 + 0.012, yan=lambda i, u, t: Z, r=lambda u: u, g=g, kama=0.15, uv_boy=4.0, b=k / 7))
    y.kur(ad)


katman(0.0, 0.0, "kavis_on", 0.55)
katman(0.8, (H - 0.7) / 12, "kavis_arka", 0.25)

# çerçeve: taban (yerde), üst kavis, iki yan dikme
y = Yap()
for z, gen in ((0.06, 0.28), (H, 0.22)):
    yx = W * (0.97 - 0.12 * (z / H) ** 2) + 0.15
    pts = [kavis(-yx + 2 * yx * u, z, -0.05) for u in [i / 31 for i in range(32)]]
    y.ekle(serit(pts, lambda u, gen=gen: gen * (0.6 + 0.4 * math.sin(math.pi * u)), yan=(lambda i, u, t: t.cross(Z)) if z < 1 else (lambda i, u, t: Z),
                 r=lambda u: 0.15, g=0.95, kama=0.2, uv_boy=4.0))
for s in (-1, 1):
    pts = [kavis(s * (W * (0.97 - 0.12 * (z / H) ** 2) + 0.15), z, -0.05) for z in [H * i / 15 for i in range(16)]]
    y.ekle(serit(pts, lambda u: 0.26, yan=lambda i, u, t: Y, r=lambda u: 0.15, g=0.95, kama=0.2))
y.kur("cerceve")

# darbe çukuru: XZ düzleminde (yüzey) iç içe 3 kesik halka (Godot'ta çepere doğru büyür)
y = Yap()
for k in range(3):
    r = 0.4 + k * 0.45
    for q in range(3):
        a0 = q * math.tau / 3 + k * 0.5
        pts = yay((0, -0.12 * (2 - k), 0), r, a0, a0 + math.radians(95), 12, "y")
        y.ekle(serit(pts, lambda u: 0.12 * math.sin(math.pi * u) ** 0.5 + 0.01, yan=lambda i, u, t: Y.cross(t), r=lambda u: abs(2 * u - 1), g=0.8 - 0.25 * k, kama=0.15))
y.kur("cukur")

disa_aktar("futon_gofu_boheki")
if "--onizle" in sys.argv:
    onizle_f("futon_gofu_boheki", "fV", yerlesim={"cukur": (0, 4, 2)},
             acilar=[("on", (0, 16, 2.2), (0, 0, 2.2), 16.0), ("ust", (0, 0, 16), (0, 0.01, 0), 17.0), ("capraz", (10, 12, 8), (0, 0, 1.5), 17.0)])
