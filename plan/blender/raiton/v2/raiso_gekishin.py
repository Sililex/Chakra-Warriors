# Raiso Gekishin v2 (Raiton rehberi kart 083, palet D): zemin altında koşan şimşek fareleri.
# Parçalar: fare gövdesi (kapalı koyu canlı formu: sivri burun, küçük kulaklar; +Y burun), fare damarı (omurga + ince kuyruk + bıyık kanalı),
# toprak çatlağı (yere yatık kırık çizgi, +Y 0..1), hedef altında dik küçük yıldız patlaması, çıkış çukuru dokusu.
# Çıkış: godot/data/fx_raiso_gekishin.bin
import sys, math, random
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/raiton/v2")
from r81_90_yardim import *

basla(83)
rnd = random.Random(83)

# 1) fare gövdesi: metatop elipsoidler (gövde, kalça, baş, burun, kulaklar, pati)
def renk(p, n):
    ust = max(0.0, n.z)
    sirt = 0.85 if (ust > 0.55 and p.z > 0.12) else 0.3
    r = 1.0 if p.z > 0.05 else 0.1
    return (r, sirt, 0.5, 1.0)

fare = metatop("fare", [
    ((0, -0.02, 0.1), (0.1, 0.17, 0.085), None),          # gövde
    ((0, -0.12, 0.095), (0.095, 0.1, 0.08), None),        # kalça
    ((0, 0.15, 0.12), (0.065, 0.085, 0.06), (-10, 0, 0)), # baş
    ((0, 0.24, 0.105), (0.03, 0.06, 0.03), (-14, 0, 0)),  # sivri burun
    ((0.05, 0.14, 0.185), (0.034, 0.012, 0.04), (0, 20, 0)),   # kulak
    ((-0.05, 0.14, 0.185), (0.034, 0.012, 0.04), (0, -20, 0)),
    ((0.05, 0.08, 0.03), (0.022, 0.035, 0.03), None),     # ön pati
    ((-0.05, 0.08, 0.03), (0.022, 0.035, 0.03), None),
    ((0.06, -0.14, 0.035), (0.026, 0.05, 0.03), None),    # arka pati
    ((-0.06, -0.14, 0.035), (0.026, 0.05, 0.03), None),
], cozunurluk=0.018, renk_fn=renk)

# 2) damar: sırt omurgası (baştan kuyruk köküne, gövde yüzeyinde) + ince uzun kuyruk + iki bıyık kanalı
y = Y2()
sirt = yuzey_yolu(fare, [Vector((0, 0.22 - i * 0.045, 0.3)) for i in range(9)], 0.008)
y.ekle(kanal(y, sirt, 0.035, 0.025, 1.0, 0.2, r0=0.0, r1=0.4))
kuy = [Vector((0.02 * math.sin(i * 1.3), -0.2 - i * 0.05, 0.09 - 0.008 * i + 0.02 * math.sin(i * 0.9))) for i in range(9)]
y.ekle(kanal(y, kuy, 0.03, 0.008, 0.8, 0.5, r0=0.4, r1=1.0))
for s in (-1, 1):
    b = [Vector((0.02 * s, 0.27, 0.11)), Vector((0.07 * s, 0.29, 0.12)), Vector((0.1 * s, 0.28, 0.1)), Vector((0.13 * s, 0.3, 0.11))]
    y.ekle(kanal(y, b, 0.015, 0.006, 0.2, 0.8, r0=0.0, r1=0.3))
for s in (-1, 1):   # yan damar (kaburga hizası)
    yan = yuzey_yolu(fare, [Vector((0.2 * s, 0.08 - i * 0.05, 0.12 + 0.02 * math.sin(i * 2))) for i in range(5)], 0.008)
    y.ekle(kanal(y, yan, 0.02, 0.01, 0.4, 0.6, r0=0.1, r1=0.4))
y.kur("damar", sert=True)

# 3) toprak çatlağı: yere yatık kırık çizgi (+Y 0..1) ve iki kısa yan kılcal
y = Y2()
pts = kirik((0, 0, 0.02), (0, 1.0, 0.02), 6, 0.12, rnd, yukari=(0, 0, 1))
pts = [Vector((p.x, p.y, 0.02)) for p in pts]
y.ekle(kanal(y, pts, 0.07, 0.05, 1.0, 0.3, yassi=Vector((0, 0, 1))))
for k in range(2):
    p0 = pts[2 + k * 2]
    q = p0 + Vector(((-1) ** k * rnd.uniform(0.12, 0.22), rnd.uniform(0.0, 0.12), 0))
    y.ekle(kanal(y, kirik(p0, q, 3, 0.25, rnd), 0.035, 0.01, 0.3, 0.5, yassi=Vector((0, 0, 1))))
y.kur("catlak", sert=True)

# 4) dik küçük yıldız: yerden yukarı 1.6 m ana ışın + 6 kısa eğik diken
y = Y2()
simsek(y, (0, 0, 0), (0, 0, 1.6), 0.12, rnd, n=7, sapma=0.08, G=1.0, dal=2, dal_boy=0.3)
for k in range(6):
    a = k / 6 * math.tau + rnd.uniform(-0.2, 0.2)
    q = Vector((math.cos(a) * rnd.uniform(0.35, 0.6), math.sin(a) * rnd.uniform(0.35, 0.6), rnd.uniform(0.25, 0.7)))
    simsek(y, (0, 0, 0.05), q, 0.07, rnd, n=3, sapma=0.15, G=0.5, dal=0)
y.kur("yildiz", sert=True)

disa_aktar("raiso_gekishin", {"cukur": catlak_dokusu(160, 83, kol=6, leke=0.38, renk=(0.06, 0.08, 0.12))})
if "--onizle" in sys.argv:
    G3 = ["3B8FD0", "1656A4", "0B2850"]
    onizle2("raiso_gekishin", "D",
            yerlesim={"fare": (0, 0, 0), "damar": (0, 0, 0), "catlak": (1.0, -0.5, 0), "yildiz": (2.2, 0, 0)},
            govde={"fare": G3},
            acilar=[("yan", (1.2, -6, 0.6), (1.2, 0, 0.5), 3.2), ("capraz", (-1.2, 1.0, 0.8), (0, 0, 0.1), 0.9)])
