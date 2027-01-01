# Raiton: Gian v2 (Raiton rehberi kart 079, palet E): çene hedefe, ağız önünde kısa parlak boğaz → ana kama 32 m ileri uzar, ondan ayrılan
# çapraz kollar ileriye dönük (ilk çatal ağızdan ~1.5 m'de, omuz kamerasında seçilsin) → delinen noktalarda ince yan teller açılır.
# Kolların yanal açılımı gerçek 10 m genişlikle sınırlı (±4.6 m). Çıkış: godot/data/fx_raiton_gian.bin
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r71_80_yardim import *

basla(79)

# 1) bogaz: ağız önünde kısa parlak boğaz (ileri +Y 0 → 0.7 m; dar demet)
y = Y()
for k in range(6):
    a = k / 6 * math.tau
    p0 = Vector((math.cos(a) * 0.05, 0, math.sin(a) * 0.05))
    p1 = Vector((math.cos(a) * 0.14, random.uniform(0.45, 0.7), math.sin(a) * 0.14))
    y.ekle(serit(kirik(p0, p1, 3, 0.04), lambda u: 0.03 * (1 - u * 0.5) + 0.008, G=0.8 if k < 2 else 0.3, B=k / 6))
y.kur("bogaz")

# 2) mizrak: 32 m kalın ana kama + ileri dönük çapraz kollar (yanal ±4.6 m içinde)
random.seed(791)
ana = kirik((0, 0, 0), (0, 32, 0), 30, 0.35)
y = Y()
y.ekle(serit(ana, lambda u: 0.12 + 0.32 * min(1.0, u * 8) * (1 - 0.35 * u), G=1.0, B=0.3))
yerler = [1.5, 4.5, 8, 11.5, 15, 19, 23, 27]
for k, yy in enumerate(yerler):
    for yan in ([1, -1] if k % 2 == 0 else [(-1) ** k]):
        i = min(29, int(yy / 32 * 30))
        p0 = ana[i]
        genis = min(4.4, 1.2 + yy * 0.18) * random.uniform(0.75, 1.0)
        uc = p0 + Vector((yan * genis, genis * random.uniform(0.9, 1.4), random.uniform(-0.8, 0.8)))
        pts = kirik(p0, uc, 5, 0.3)
        u0 = yy / 32
        y.ekle(serit(pts, lambda u: (0.13 if k == 0 else 0.1) * (1 - u) ** 0.8 + 0.015, G=0.55, B=random.random(), R0=u0, R1=min(1.0, u0 + genis / 32 + 0.03)))
        q = pts[3]   # kolun ucundan ileri kısa alt dal
        y.ekle(serit(kirik(q, q + Vector((yan * 0.4, 1.0, 0.2)), 2, 0.1), lambda u: 0.035 * (1 - u) + 0.006, G=0.15, B=random.random(),
                     R0=u0 + 0.05, R1=u0 + 0.09))
y.kur("mizrak")

# 3) tel: delinen noktada açılan ince yan teller (kök merkez, yanlara ve ileri; r ≤ 1.1)
random.seed(792)
y = Y()
for k in range(7):
    a = k / 7 * math.tau + random.uniform(-0.2, 0.2)
    d = Vector((math.cos(a), random.uniform(0.3, 0.8), math.sin(a))).normalized()
    b = random.uniform(0.6, 1.1)
    y.ekle(serit(kirik((0, 0, 0), d * b, 4, b * 0.2), lambda u: 0.022 * (1 - u) + 0.005, G=0.15, B=k / 7))
y.kur("tel")

# 4) uc: ucun ileri yelpazesi (kök merkez, +Y yönünde açılır, 2-3.5 m)
random.seed(793)
y = Y()
for k in range(6):
    a = k / 6 * math.tau + random.uniform(-0.3, 0.3)
    d = Vector((math.cos(a) * 0.8, 1.0, math.sin(a) * 0.8)).normalized()
    b = random.uniform(2.0, 3.5)
    pts = kirik((0, 0, 0), d * b, 5, b * 0.2)
    y.ekle(serit(pts, lambda u: 0.11 * (1 - u) + 0.015, G=0.6, B=k / 6))
    dallar(y, pts, 1, 0.8, 0.03, G=0.15, ileri=0.6, n=3)
y.kur("uc")

disa_aktar("raiton_gian", None, seviye=1)
if "--onizle" in sys.argv:
    bpy.data.objects["uc"].location = (0, 32, 0)
    bpy.data.objects["tel"].location = (0, 14, 0)
    bpy.data.objects["bogaz"].location = (0, -1, 0)
    onizle_r("raiton_gian", {}, [("ust", (0, 16, 40), (0, 16, 0), 36.0), ("omuz", (1.2, -4, 1.2), (0, 6, 0), 10.0)], varsayilan="E")
