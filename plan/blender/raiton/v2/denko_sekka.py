# Denkō Sekka v2 (Raiton rehberi kart 080, palet A): ayaklar arasında ince kıvılcım köprüsü → atılış yolunda geriye bölümlere ayrılmış
# hat (her bölüm dünya konumunda sabit) → temas eden bölüm yükselir, süre bitince yol geriden silinir; varışta kısa çatal.
# Çıkış: godot/data/fx_denko_sekka.bin
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r71_80_yardim import *

basla(80)

# 1) kopru: ayaklar arası köprü (X -0.2 → +0.2, alçak yay)
y = Y()
for j in range(2):
    pts = kirik((-0.2, 0, 0.03), (0.2, 0, 0.03), 5, 0.05)
    pts = [p + Vector((0, 0, 0.08 * math.sin(i / (len(pts) - 1) * math.pi) * (1 + j))) for i, p in enumerate(pts)]
    y.ekle(serit(pts, lambda u: 0.012 * (1 - abs(u - 0.5)) + 0.004, G=0.6 - j * 0.4, B=j * 0.5))
y.kur("kopru")

# 2) parca0..2: yol bölümü (1.5 m, +Y; R 0 → 1), kırık ana hat + yana kısa dişler; bölümler uç uca dizilir
for v in range(3):
    random.seed(800 + v)
    ana = kirik((0, 0, 0), (0, 1.5, 0), 6, 0.12)
    y = Y()
    y.ekle(serit(ana, lambda u: 0.05 * (1 - 0.3 * abs(u - 0.5)) + 0.01, G=1.0, B=v / 3))
    dallar(y, ana, 2, 0.35, 0.018, G=0.2, ileri=0.3, n=3, sapma=0.3)
    y.kur("parca%d" % v)

# 3) sicra: temas eden bölümden yükselen kısa kıvrık yaylar (kök 0, yukarı 0.9 m)
random.seed(810)
y = Y()
for k in range(3):
    p0 = Vector((0, random.uniform(0.2, 1.3), 0))
    pts = kirik(p0, p0 + Vector((random.uniform(-0.3, 0.3), random.uniform(-0.2, 0.2), random.uniform(0.6, 0.95))), 4, 0.12)
    y.ekle(serit(pts, lambda u: 0.03 * (1 - u) + 0.006, G=0.5, B=k / 3))
y.kur("sicra")

# 4) varis: varış noktasında kısa çatal (kök merkez; geriye ve yanlara, 0.5-0.9 m)
random.seed(811)
y = Y()
for k in range(7):
    a = k / 7 * math.tau + random.uniform(-0.2, 0.2)
    d = Vector((math.cos(a), -random.uniform(0.1, 0.6), math.sin(a) * 0.7)).normalized()
    b = random.uniform(0.5, 0.9)
    y.ekle(serit(kirik((0, 0, 0), d * b, 3, b * 0.2), lambda u: 0.03 * (1 - u) + 0.006, G=0.5 if k % 3 == 0 else 0.2, B=k / 7))
y.kur("varis")

disa_aktar("denko_sekka", None, seviye=1)
if "--onizle" in sys.argv:
    for k in range(3):
        bpy.data.objects["parca%d" % k].location = (0, 1.5 * k, 0)
    bpy.data.objects["sicra"].location = (0, 1.5, 0)
    bpy.data.objects["varis"].location = (0, 5, 0.9)
    bpy.data.objects["kopru"].location = (0, -0.5, 0)
    onizle_r("denko_sekka", {}, [("yan", (6, 2.5, 1.5), (0, 2.5, 0.4), 6.0), ("capraz", (4, -3, 3), (0, 2.5, 0.3), 6.0)], varsayilan="A")
