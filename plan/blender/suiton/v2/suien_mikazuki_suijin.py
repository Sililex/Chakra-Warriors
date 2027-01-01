# Suien: Mikazuki Suijin v2 (Suiton rehberi kart 104): yelpaze halinde ayrılan oyuk yeşil hilaller. Palet G.
# Parçalar: hilal (yatay oyuk hilal bıçak, en ~2.6 m = mermi yarıçapı 1.25; iç kontur düzgün, dış kontur damlalı; uçlar geriye kıvrık),
# kuyruk (kısa, kesik iz: uçlardan ve ortadan 3 ince çizgi), sikis (ön kol boyunca sıkışan sarmal su), damla (temasta ayrılan ince damla),
# parilti (hedefte kısa ıslaklık parıltısı). Çıkış: godot/data/fx_suien_mikazuki_suijin.bin
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from s101_110_yardim import *

basla(104)
RH = 1.25          # iç kavis yarıçapı
TMAX = math.radians(72)


def hilal(u, v):
    th = (u * 2 - 1) * TMAX
    tap = math.cos((u * 2 - 1) * math.pi / 2) ** 0.8          # uçlara incelir
    w = 0.42 * tap + 0.01
    a = v * math.tau
    tarak = 0.05 * max(0.0, math.sin(th * 16)) * tap          # dış kontur damlalı
    r = RH + w * 0.5 + (w * 0.5 + tarak * max(0.0, math.cos(a))) * math.cos(a)
    z = 0.07 * tap * math.sin(a) * (1.0 - 0.4 * max(0.0, math.cos(a)))
    x = math.sin(th) * r
    y = math.cos(th) * r - RH - 0.25
    kp = 0.78 if math.cos(a) > 0.45 else 0.0                   # dış (ön) kenar kesik beyaz
    return (Vector((x, y, z)), abs(u * 2 - 1), kp, u, 1.0 - 0.75 * abs(u * 2 - 1))


yuzey(hilal, 30, 8, kapali_v=True).kur("hilal")

# ---- kuyruk: hilal arkasında 3 kısa kesik çizgi (uçlar + orta), 0.5-0.7 m
ky = YA()
for th in (-0.8, 0.0, 0.8):
    t = th * TMAX
    x0 = math.sin(t) * (RH + 0.1); y0 = math.cos(t) * (RH + 0.1) - RH - 0.25
    boy = 0.7 if th == 0.0 else 0.5
    pts = [Vector((x0 * (1 - 0.15 * i / 6), y0 - boy * i / 6, 0.01 * math.sin(i))) for i in range(7)]
    ky.ekle(cubuk(pts, lambda u: (0.05 * (1 - u) + 0.006, 0.025 * (1 - u) + 0.005), m=4, alfa=lambda u: 1.0 - 0.95 * u))
ky.kur("kuyruk")

# ---- sikis: ön kol boyunca (Y ekseni, 0.45 m) sıkışan iki sarmal şerit
sk = YA()
for f in (0.0, math.pi):
    pts = [Vector((math.cos(f + i * 0.9) * 0.1, -0.05 + 0.45 * i / 12, math.sin(f + i * 0.9) * 0.1)) for i in range(13)]
    sk.ekle(cubuk(pts, lambda u: (0.03 + 0.02 * math.sin(u * math.pi), 0.015 + 0.01 * math.sin(u * math.pi)), m=5,
                  foam=lambda u, a: 0.7 if u > 0.8 else 0.0, alfa=lambda u: 1.0 - 0.5 * u))
sk.kur("sikis")

# ---- damla: ince uzun damla (boy 0.3)
pts = [Vector((0, 0.15 - 0.3 * i / 7, 0)) for i in range(8)]
cubuk(pts, lambda u: ((0.05 * math.sin(min(1.0, u * 2.2) * math.pi / 2) * (1 - u) ** 0.6 + 0.004),) * 2, m=6,
      foam=lambda u, a: 0.7 if u < 0.25 and math.cos(a) > 0.3 else 0.0).kur("damla")

# ---- parilti: dört kollu düz ışık yıldızı (Ø 0.5), kalın merkez
pr = YA()
for k in range(4):
    a = k * math.pi / 2
    d = Vector((math.cos(a), 0, math.sin(a)))
    pr.ekle(cubuk([d * 0.02, d * 0.12, d * 0.25], lambda u: (0.035 * (1 - u) + 0.004, 0.012 * (1 - u) + 0.003), m=4, foam=lambda u, a: 0.9))
pr.kur("parilti")

disa_aktar("suien_mikazuki_suijin", seviye=1)

if "--onizle" in sys.argv:
    yer = {"sikis": (-2.6, 0, 0), "damla": (2.4, 0, 0.3), "parilti": (2.4, -1, 0.3)}
    for ad, p in yer.items():
        bpy.data.objects[ad].location = p
    goster("suien_mikazuki_suijin", "sG", acilar=[("ust", (0, -0.6, 8), (0, -0.59, 0), 6.0), ("capraz", (4, 4, 3), (0, -0.6, 0), 5.5), ("omuz", (0.6, -5, 0.8), (0, 0, 0), 4.0)])
