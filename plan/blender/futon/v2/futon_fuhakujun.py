# Fūton: Fūhakujun v2 (Fūton rehberi kart 026, palet V): mermiyi yana büken ön kalkan.
# Çerçeve: iki yandan başlayıp üstte ve altta merkezde buluşan dört eğri akım (kalkanın sınırı, yandan da okunur).
# İç akış: hafif dışbükey yüzeyde bir kenardan diğerine akan yatay kesik çizgiler (ortası boş: arka plan görünür).
# Sapma: temas noktasından yeni teğete kıvrılan kısa hava yayı. Çıkış: godot/data/fx_futon_fuhakujun.bin
import sys, math, random
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/katon/v2")
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/futon/v2")
from v2_kit import basla, disa_aktar, Yap
from f21_30_yardim import *

basla(26)
X, Y, Z = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))
W, H, D = 1.6, 1.25, 0.45     # yarı genişlik, yarı yükseklik, dışbükeylik (merkez önde)


def yuzey(x, z):
    """kalkan yüzeyi: merkez +Y'de D kadar önde, kenarlar geride"""
    q = (x / W) ** 2 + (z / H) ** 2
    return Vector((x, D * (1 - min(1.0, q)), z))


# 1) çerçeve: 4 yay, kök yan ortada (x = ±W), uç üst / alt merkezde
y = Yap()
for sx in (-1, 1):
    for sz in (-1, 1):
        pts = []
        for i in range(20):
            u = i / 19
            a = u * math.pi / 2
            x = sx * W * math.cos(a) * 1.02
            z = sz * H * math.sin(a) * 1.02
            p = yuzey(x * 0.98, z * 0.98)
            pts.append(p)
        y.ekle(serit(pts, lambda u: 0.2 * (1 - u) ** 0.35 + 0.03, yan=lambda i, u, t: Vector((pts[i].x / W, 0, pts[i].z / H)).normalized(),
                     r=lambda u: u * 0.8, g=0.9, kama=0.25, uv_boy=1.5))
y.kur("cerceve")

# 2) iç akış: yüzeye oturan yatay kesik çizgiler (kök sol kenarda, uç sağ kenarda), satırlar arası boşluk
y = Yap()
for k in range(6):
    z = -H * 0.8 + k * (1.6 * H / 5)
    yx = W * math.sqrt(max(0.05, 1 - (z / H) ** 2)) * 0.92
    pts = [yuzey(-yx + 2 * yx * u, z + 0.06 * math.sin(u * 6 + k)) for u in [i / 21 for i in range(22)]]
    y.ekle(serit(pts, lambda u: 0.09 * math.sin(math.pi * u) ** 0.4 + 0.01, yan=lambda i, u, t: Z, r=lambda u: u, g=0.45, kama=0.15, uv_boy=2.0, b=k / 6))
y.kur("akis")

# 3) sapma yayı: kökü temas noktasında (orijin), önce ileri sonra yana (+X) kıvrılır
pts = yumusak([(0, 0, 0), (0.2, 0.6, 0.05), (0.9, 1.1, 0.1), (2.0, 1.2, 0.15), (3.0, 1.0, 0.2)], 22)
serit(pts, lambda u: 0.26 * (1 - u) ** 0.6 + 0.015, yan=lambda i, u, t: Z, r=lambda u: u, g=0.85, kama=0.2).kur("sav")

disa_aktar("futon_fuhakujun")
if "--onizle" in sys.argv:
    onizle_f("futon_fuhakujun", "fV", yerlesim={"sav": (3.5, 0, 0)},
             acilar=[("on", (0.5, 8, 0.3), (0.5, 0, 0), 5.0), ("yan", (8, 0.2, 0.3), (0, 0.2, 0), 4.0), ("capraz", (6, 6, 4), (0.8, 0, 0), 6.0)])
