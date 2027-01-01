# Raigeki no Yoroi v2 (Raiton rehberi kart 076, palet A): önce göğüs ve sırtı kapatan yatık şeritler örülür → bedene yakın yaylar, omuz ve
# önkol dış kenarları daha kalın → yakın saldırının geldiği tarafta akım saldırgana geri yürür. Ölçü 1.75 m beden.
# Çıkış: godot/data/fx_raigeki_no_yoroi.bin
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r71_80_yardim import *

basla(76)

# 1) serit: gövdeyi çapraz saran yatık şeritler (göğüs merkezine göre z -0.5 → +0.18; elips 0.2 x 0.14), iki yönde örülür.
#    R = şerit boyunca (örülme), A: üstteki önce söner
y = Y()
for k in range(7):
    yon = 1 if k % 2 == 0 else -1
    a0 = k / 7 * math.tau + random.uniform(-0.4, 0.4)
    bas = random.uniform(0.0, 0.25); son = random.uniform(0.65, 1.0)
    pts = []
    for i in range(10):
        u = bas + (son - bas) * i / 9
        a = a0 + yon * u * 2.3 + (0.12 if i % 2 else -0.12) * random.uniform(0.3, 1.0)
        z = -0.5 + 0.68 * u
        r = 1.0 + random.uniform(-0.06, 0.1)
        pts.append(Vector((math.cos(a) * 0.205 * r, math.sin(a) * 0.15 * r, z + random.uniform(-0.03, 0.03))))
    y.ekle(serit(pts, lambda u: 0.018 + 0.008 * math.sin(u * 5 + k), G=0.7 if k < 4 else 0.35, B=k / 7, A=lambda u: 1.0 - 0.4 * u))
y.kur("serit")

# 2) yay: gövdeye yakın kısa kırık yaylar (r ≤ 0.24; çarpışma alanından geniş değil)
random.seed(761)
y = Y()
for k in range(14):
    a0 = random.uniform(0, math.tau)
    z0 = random.uniform(-0.48, 0.15)
    pts = []
    for i in range(5):
        u = i / 4
        a = a0 + 0.9 * u
        r = 0.225 + (0.02 if i % 2 else -0.01)
        pts.append(Vector((math.cos(a) * r, math.sin(a) * r * 0.72, z0 + 0.05 * (1 if i % 2 else -1))))
    y.ekle(serit(pts, lambda u: 0.012 * (1 - abs(u - 0.5)) + 0.004, G=0.2, B=random.random(), A=lambda u: 0.6))
y.kur("yay")

# 3) kol: önkol dış kenarında kalın kırık hat (kök dirsek, +Y bileğe 1 birim; oyunda önkol boyuna ölçeklenir; +X dış yan)
random.seed(762)
y = Y()
ana = kirik((0.055, 0, 0), (0.05, 1.0, 0), 6, 0.025)
y.ekle(serit(ana, lambda u: 0.03 * (1 - u * 0.3) + 0.006, G=1.0, B=0.3))
for k in range(4):   # dış kenardan kısa dişler
    u = (k + 0.5) / 4
    p0 = ana[0].lerp(ana[-1], u)
    pts = kirik(p0, p0 + Vector((0.06, random.uniform(-0.08, 0.05), random.uniform(-0.04, 0.04))), 2, 0.01)
    y.ekle(serit(pts, lambda q: 0.012 * (1 - q) + 0.003, G=0.2, B=k / 4))
y.kur("kol")

# 4) omuz: omzun dış kenarını kapatan kalın yay (kök omuz eklemi; +X dış, yarım halka r 0.1)
random.seed(763)
y = Y()
for j in range(2):
    pts = []
    for i in range(8):
        u = i / 7
        a = math.pi * (0.1 + 0.8 * u)
        r = 0.1 + 0.015 * j + (0.01 if i % 2 else -0.008)
        pts.append(Vector((math.sin(a) * r * 0.5 + 0.04, math.cos(a) * r, math.sin(a) * r)))
    y.ekle(serit(pts, lambda u: 0.024 * (1 - abs(u - 0.5)) + 0.008, G=0.9 - j * 0.4, B=j * 0.5))
y.kur("omuz")

# 5) geri: saldırgana geri yürüyen akım (1 m, +Y), kalın ve çatallı uç
random.seed(764)
ana = kirik((0, 0, 0), (0, 1, 0), 8, 0.09)
y = Y()
y.ekle(serit(ana, lambda u: 0.03 * (1 - u * 0.2) + 0.008, G=1.0, B=0.5))
for k in range(3):
    p0 = ana[-2]
    d = Vector((random.uniform(-1, 1), 1.0, random.uniform(-1, 1))).normalized()
    y.ekle(serit(kirik(p0, p0 + d * 0.22, 2, 0.04), lambda q: 0.014 * (1 - q) + 0.003, G=0.3, B=k / 3, R0=0.85, R1=1.0))
y.kur("geri")

disa_aktar("raigeki_no_yoroi", None, seviye=1)
if "--onizle" in sys.argv:
    yer = {"serit": (0, 0, 1.3), "yay": (0, 0, 1.3), "kol": (0.5, 0, 1.0), "omuz": (0.25, 0, 1.45), "geri": (-0.8, 0, 1.0)}
    for ad, p in yer.items():
        bpy.data.objects[ad].location = p
    bpy.data.objects["kol"].scale = (1, 0.26, 1)
    onizle_r("raigeki_no_yoroi", {}, [("on", (0, -6, 1.2), (0, 0, 1.2), 2.0), ("ust", (0, 0, 8), (0, 0, 1.2), 1.6)], varsayilan="A")
