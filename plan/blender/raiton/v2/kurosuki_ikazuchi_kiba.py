# Raiton: Ikazuchi no Kiba v2 (Raiton rehberi kart 073, palet J): iki gerçek Kiba bıçağı yukarıda birleşir → kesişimden buluta akım tırmanır,
# üstte dallar farklı konumlara ayrılır → hedef çevresine inen beş darbe, her biri zeminde ayrı kök bırakır. İlk akış yukarı, takip edenler aşağı.
# Çıkış: godot/data/fx_kurosuki_ikazuchi_kiba.bin
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r71_80_yardim import *

basla(73)
UP = (0, 0, 1)

# 1) dugum: bıçakların kesiştiği yerde dişli düğüm (r ~0.3), çelik ışığı
y = Y()
for k in range(7):
    a = k / 7 * math.tau + random.uniform(-0.3, 0.3)
    d = Vector((math.cos(a), random.uniform(-0.3, 0.6), math.sin(a))).normalized()
    pts = kirik(d * 0.05, d * random.uniform(0.25, 0.42), 3, 0.06)
    y.ekle(serit(pts, lambda u: 0.035 * (1 - u) + 0.006, G=0.5 if k < 2 else 0.2, B=k / 7))
y.kur("dugum")

# 2) yuksel: kesişimden göğe tırmanan akım (10 m, +Y; oyunda gerçek boya ölçeklenir). Dallar yukarı (ileri) bakar.
random.seed(731)
ana = kirik((0, 0, 0), (0, 10, 0), 14, 0.45)
y = Y()
y.ekle(serit(ana, lambda u: 0.16 * (1 - u * 0.4) + 0.02, G=1.0, B=0.2))
dallar(y, ana, 6, 1.6, 0.05, G=0.3, ileri=0.75, n=4, sapma=0.3)
y.kur("yuksel")

# 3) tepe: üstte beş farklı yöne ayrılan dallar (kök tepede, yatay ve hafif aşağı, 2.5-4 m)
random.seed(732)
y = Y()
for k in range(5):
    a = k / 5 * math.tau + random.uniform(-0.3, 0.3)
    b = random.uniform(2.5, 4.0)
    pts = kirik((0, 0, 0), (math.cos(a) * b, math.sin(a) * b, -random.uniform(0.3, 1.2)), 6, 0.45)
    y.ekle(serit(pts, lambda u: 0.11 * (1 - u) + 0.02, G=0.8, B=k / 5))
    dallar(y, pts, 1, 0.9, 0.03, G=0.15, ileri=0.6, n=3)
y.kur("tepe")

# 4) inis0..2: gökten inen darbe (12 m; R 0 tepede → 1 yerde), dar ve kırık; üç çeşit
for v in range(3):
    random.seed(740 + v)
    ana = kirik((random.uniform(-1.2, 1.2), random.uniform(-1.2, 1.2), 12), (0, 0, 0), 12, 0.55)
    y = Y()
    y.ekle(serit(ana, lambda u: 0.12 + 0.04 * u, G=1.0, B=0.3 + v * 0.2))
    dallar(y, ana, 4, 1.8, 0.04, G=0.25, ileri=0.6, n=4, sapma=0.3)
    y.kur("inis%d" % v)

# 5) kok: her inişin zeminde bıraktığı ayrı kök (yere yatık, r ≤ 1.7; vuruş yarıçapı 2), R = yarıçap oranı
random.seed(750)
y = Y()
for k in range(6):
    a = k / 6 * math.tau + random.uniform(-0.3, 0.3)
    b = random.uniform(1.0, 1.7)
    pts = kirik((math.cos(a) * 0.15, math.sin(a) * 0.15, 0.03), (math.cos(a) * b, math.sin(a) * b, 0.03), 5, 0.22, yon_kisit=UP)
    y.ekle(serit(pts, lambda u: 0.06 * (1 - u) + 0.012, G=0.4, B=random.random(), R0=0.05, R1=b / 1.7, A=lambda u: 0.5 + 0.5 * u, yatik=UP))
y.kur("kok")

disa_aktar("kurosuki_ikazuchi_kiba", {"yanik": iz_dokusu(128, 73, 0.05, 7)}, seviye=1)
if "--onizle" in sys.argv:
    yer = {"dugum": (-4, 0, 1.6), "yuksel": (-4, 0, 1.6), "tepe": (0, 0, 13), "inis0": (0, 0, 0), "inis1": (2.5, 1, 0), "inis2": (-1.5, 2, 0), "kok": (0, 0, 0)}
    for ad, p in yer.items():
        bpy.data.objects[ad].location = p
    bpy.data.objects["yuksel"].rotation_euler = (math.radians(55), 0, 0)
    onizle_r("kurosuki_ikazuchi_kiba", {}, [("yan", (22, -6, 7), (0, 0, 6), 18.0), ("ust", (0, 0, 40), (0, 0, 0), 9.0)], varsayilan="J")
