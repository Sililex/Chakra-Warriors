# Raiton: Daburu Rariatto v2 (Raiton rehberi kart 061, palet A): iki kişilik makas.
# omuz  : kolun üst yarısını saran, omza doğru toplanan kısa yaylar (Y = kol ekseni, 0 dirsek -> 0.5 omuz)
# iz    : atılış izi, 1 m (Godot'ta yol boyuna ölçeklenir): ana kırık hat + iki ince yan hat, arkası kesik
# yay   : boyun hizasında yatay hilal (lariat süpürmesi), R süpürme yönünde; ikisi zıt yönde döndürülür, ortası boş
# sok   : hedefin boyun / omuzlarında kısa çatallar
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r61_70_yardim import *

ID = "raiton_daburu_rariatto"
basla(61)

# ---- omuz yükü: 7 kısa yay kol çevresinde sarmal, omuz ucunda yoğunlaşır
y = Y()
for i in range(7):
    th0 = i / 7 * math.tau + random.uniform(-0.3, 0.3)
    y0 = random.uniform(0.0, 0.28)
    pts = []
    for j in range(6):
        u = j / 5
        th = th0 + u * random.uniform(0.9, 1.6)
        rr = 0.11 + 0.035 * math.sin(u * math.pi) + random.uniform(-0.012, 0.012)
        pts.append(Vector((math.cos(th) * rr, y0 + u * random.uniform(0.18, 0.26), math.sin(th) * rr)))
    g = 1.0 if i < 3 else 0.45
    serit(y, pts, 0.03 if g > 0.9 else 0.015, g=g, b=random.random(), a=0.6 + 0.4 * g, r0=y0 / 0.5, r1=min(1.0, y0 / 0.5 + 0.45), sivri=(0.5, 0.1))
# omuz düğümü: birkaç kısa lif omuz başında toplanır
for i in range(5):
    th = random.uniform(0, math.tau)
    p0 = Vector((math.cos(th) * 0.12, 0.42, math.sin(th) * 0.12))
    serit(y, kirik(p0, p0 + Vector((math.cos(th) * 0.1, 0.12, math.sin(th) * 0.1)), 3, 0.025), 0.012, g=0.2, b=random.random(), a=0.35, r0=0.85, r1=1.0)
y.kur("sert_omuz")

# ---- iz: 1 m boyunca ana kırık hat + iki ince hat (Y 0 = başlangıç, 1 = varış); R ileri
y = Y()
ana = kirik((0, 0, 0), (0, 1, 0), 9, 0.035)
serit(y, ana, 0.07, g=1.0, b=0.3, a=1.0, sivri=(0.15, 0.5))
for s in (-1, 1):
    yan = kirik((0.09 * s, 0.05, 0.05 * s), (0.06 * s, 0.95, -0.03 * s), 7, 0.03)
    serit(y, yan, 0.025, g=0.3, b=0.6 + 0.2 * s, a=0.45, sivri=(0.1, 0.3))
y.kur("sert_iz")

# ---- yay: boyun hizasında yatay hilal, yarıçap 0.75 m, 150 derece; ortada (merkezde) boşluk kalır
y = Y()
def yay_nokta(u, rr, z=0.0):
    a = math.radians(-75 + 150 * u)
    return Vector((math.sin(a) * rr, math.cos(a) * rr - 0.75, z))
ana = [yay_nokta(j / 10, 0.75 + (random.uniform(-0.09, 0.09) if 0 < j < 10 else 0), random.uniform(-0.06, 0.06)) for j in range(11)]
serit(y, ana, lambda u: 0.16 * math.sin(math.pi * min(1.0, u * 1.15)) + 0.02, g=1.0, b=0.2, a=1.0, kat=2, sivri=None)
# dış lifler (süpürmenin arkasında kalan kısa izler) ve içe bakan kısa kancalar
for k in range(3):
    rr = 0.84 + 0.06 * k
    pts = [yay_nokta(0.08 + 0.75 * j / 9, rr + random.uniform(-0.025, 0.025), random.uniform(-0.05, 0.05)) for j in range(10)]
    serit(y, pts, 0.03 - 0.007 * k, g=0.35, b=0.4 + 0.15 * k, a=0.45, r0=0.05, r1=0.85, sivri=(0.2, 0.1))
dal(y, ana, 7, 0.3, 0.035, g=0.4, a=0.5, ileri=-0.7, acik=0.8, aralik=(0.2, 0.9), parca=3)
y.kur("sert_yay")

# ---- sok: boyun çevresinde 6 kısa çatal (temas)
y = Y()
for i in range(6):
    th = i / 6 * math.tau + random.uniform(-0.25, 0.25)
    d = Vector((math.cos(th), math.sin(th) * 0.6, random.uniform(-0.5, 0.6))).normalized()
    p0 = d * 0.12
    serit(y, kirik(p0, p0 + d * random.uniform(0.3, 0.5), 4, 0.06), 0.04 if i % 2 == 0 else 0.02, g=1.0 if i % 2 == 0 else 0.4,
          b=random.random(), a=0.7, sivri=(0.7, 0.05))
y.kur("sert_sok")

disa_aktar(ID)

if "--onizle" in sys.argv:
    pal = ["224CB8", "4FAFFF", "CBF9FF"]
    bpy.data.objects["sert_omuz"].location = (-1.5, 0, 0)
    bpy.data.objects["sert_iz"].scale = (1, 3, 1)
    bpy.data.objects["sert_iz"].location = (0, -1.5, -0.6)
    bpy.data.objects["sert_sok"].location = (1.6, 0, 0)
    onizle3(ID, pal, acilar=[("ust", (0, -0.5, 8), (0, -0.5, 0), 4.5), ("yan", (6, -3, 1.5), (0, -0.4, 0), 4.5)])
