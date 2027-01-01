# Suien: Midori Uzu v2 (Suiton rehberi kart 107): merkezi çökük yeşil çekim hunisi. Palet G.
# Yarıçap 1 birim (oyunda X/Z 10 ile ölçeklenir), yükseklikler metre. Parçalar: dis (ağır dönen dış hat: kıyıda 0.9 m dudak, içe iner;
# sarmal kesik köpük kolları), bogaz (hızlı dönen iç huni, sıkı sarmal), goz (merkezde koyu çukur), kanal (hazırlıkta kenardan içeri
# dönen küçük kanallar), kopuk (merkeze sürüklenip batan köpük parçası), serpinti (kıyıda kalkıp içe kıvrılan sıçrama).
# Çıkış: godot/data/fx_suien_midori_uzu.bin
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from s101_110_yardim import *

basla(107)


def dis(u, v):
    r = 1.0 - 0.55 * u                                # u: kıyı -> içe
    a = v * math.tau
    z = 0.25 + 0.65 * (1 - u) ** 2 - 0.12 * (1 - u) ** 6
    z += 0.04 * gn((math.cos(a) * 3, math.sin(a) * 3, u * 2), 1.0, 1)
    kol = math.sin(a * 4 + u * 7.0 + 0.6 * gn((math.cos(a), math.sin(a), u), 1.0, 2))
    kp = max(0.6 + (kol - 0.72) * 1.6, 0.6 + (0.05 - u) * 4.0)
    return (Vector((math.cos(a) * r, math.sin(a) * r, z)), u, kp, (v * 4) % 1.0, 1.0)
yuzey(dis, 12, 64, kapali_v=True).kur("dis")


def bogaz(u, v):
    r = 0.45 - 0.39 * u
    a = v * math.tau
    z = 0.25 - 0.23 * u ** 0.7
    kol = math.sin(a * 5 + u * 14.0)
    kp = 0.6 + (kol - 0.6) * 1.2
    return (Vector((math.cos(a) * r, math.sin(a) * r, z)), u, kp, (v * 5) % 1.0, 1.0)
yuzey(bogaz, 10, 48, kapali_v=True).kur("bogaz")

yuzey(lambda u, v: (Vector((math.cos(v * math.tau) * 0.065 * u, math.sin(v * math.tau) * 0.065 * u, 0.015)), u, 0.0, v, 1.0), 2, 16, kapali_v=True).kur("goz")

# kanal: kıyıdan içe dönen 4 alçak sarmal kanal (zemin üstü 0.1 m), A dışta yüksek -> içe doğru açılır
kn = YA()
for k in range(4):
    a0 = k * math.tau / 4
    pts = []
    for i in range(14):
        t = i / 13
        r = 1.05 - 0.75 * t
        a = a0 + t * 2.2
        pts.append(Vector((math.cos(a) * r, math.sin(a) * r, 0.06 + 0.04 * math.sin(t * 9))))
    p = cubuk(pts, lambda u: (0.045 * (1 - 0.6 * u) + 0.01, 0.05), m=5, foam=lambda u, a: 0.7 if math.sin(a) > 0.5 else 0.0, alfa=lambda u: 1.0 - u)
    kn.ekle(p)
kn.kur("kanal")

# kopuk: küçük düz köpük parçası (Ø 0.25 m metre ölçüsünde; oyunda ayrı ölçeklenir)
def kp_(u, v):
    a = v * math.tau
    r = 0.12 * u * (1 + 0.25 * math.sin(a * 3 + 1))
    return (Vector((math.cos(a) * r, math.sin(a) * r, 0.03 * (1 - u))), u, 0.85, v, 1.0)
yuzey(kp_, 2, 12, kapali_v=True).kur("kopuk")

# serpinti: kıyıda kalkan, içe (-X) kıvrılan sıçrama tabakası (en 1.6 m, boy 1.4 m)
def serp(u, v):
    x = (v - 0.5) * 1.6
    kav = 1 - (2 * v - 1) ** 2
    a = u * math.pi * 0.95
    r = 0.7 * kav + 0.15
    return (Vector((-math.sin(a) * r * 0.8 + 0.1 * u, x, (1 - math.cos(a)) * 0 + math.sin(a * 0.9) * r * 1.6)), u,
            0.8 if u > 0.6 else 0.0, v, 1.0 - 0.7 * u)
yuzey(serp, 8, 10).kur("serpinti")

disa_aktar("suien_midori_uzu", seviye=1)

if "--onizle" in sys.argv:
    for ad in ("dis", "bogaz", "goz", "kanal"):
        bpy.data.objects[ad].scale = (4, 4, 1)
    bpy.data.objects["kanal"].location = (9, 0, 0)
    bpy.data.objects["kopuk"].location = (2.0, -1.5, 0.5)
    bpy.data.objects["serpinti"].location = (4.3, 0, 0)
    goster("suien_midori_uzu", "sG", renkler={"goz": ["27BC8A", "085F55", "031F1C"]},
           acilar=[("capraz", (6, -8, 6), (2, 0, 0), 12.0), ("yan", (0.5, -10, 1.2), (0.5, 0, 0.4), 9.0), ("ust", (2, -0.01, 12), (2, 0, 0), 14.0)])
