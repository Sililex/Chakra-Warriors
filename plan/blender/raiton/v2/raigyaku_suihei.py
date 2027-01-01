# 093 Raigyaku Suihei (Raiton rehberi, palet A): hat boyunca biçen yatay önkol (el bıçağı değil, önkolun tamamı).
# Önkol izi (dirsekten bileğe kalın kısa iz), 160° yatay biçme yayı (gövdeye yakın açık, dış kavis 5 m'de yoğun elektrik),
# hedefte kısa yatay kesik çizgileri. Çıkış: godot/data/fx_raigyaku_suihei.bin   Eksen: +Y ileri, +Z yukarı, R = yay boyunca soldan sağa.
import sys
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/katon/v2")
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/raiton/v2")
from v2_kit import *
from r91_yardim import *

basla(93)
A0, A1 = math.radians(170), math.radians(10)   # +X'ten ölçülen açı: sol (170°) → sağ (10°), +Y ortada (90°)


def yay_n(a, r, z=0.0):
    return Vector((math.cos(a) * r, math.sin(a) * r, z))


# ------------------------------------------------ 1) yay: dış kavis bandı (r 3.85 → 4.85) + dış kenarda iki kırık kanal + içe doğru
# kısalan lifler; uçlarda incelir. R = yay ilerleyişi (soldan sağa açılır)
random.seed(931)
y = Y2()
N = 44
yol = [yay_n(A0 + (A1 - A0) * i / (N - 1), 3.85, 0.0) for i in range(N)]
y.ekle(serit(yol, lambda u: 1.0 * math.sin(u * math.pi) ** 0.7 + 0.04, lambda i, u: (math.cos(A0 + (A1 - A0) * u), math.sin(A0 + (A1 - A0) * u), 0),
             g=1.0, af=lambda u: 0.5 + 0.5 * u))
for k in range(2):
    pts = []
    for i in range(34):
        u = i / 33
        a = A0 + (A1 - A0) * u
        pts.append(yay_n(a, 5.0 - 0.35 * k + random.uniform(-0.15, 0.15) * math.sin(u * math.pi), random.uniform(-0.12, 0.12)))
    y.ekle(kanal(pts, 0.16 - 0.06 * k, g=1.0 - 0.5 * k, faz=random.random(), uc=1.0, af=lambda u: 0.5 + 0.5 * u))
for k in range(10):   # dış kavisten geriye-içe kısa lifler
    u = 0.06 + 0.88 * k / 9
    a = A0 + (A1 - A0) * u
    p0 = yay_n(a, 5.0)
    p1 = yay_n(a + random.uniform(-0.12, 0.12), random.uniform(3.6, 4.3), random.uniform(-0.2, 0.2))
    y.ekle(kanal(kirik(p0, p1, 5, 0.12), 0.06, g=0.3, faz=random.random(), r0=u, r1=u, uc=0.15))
y.kur("yay", sert=True)

# ------------------------------------------------ 2) önkol izi: dirsekten (y=0) bileğe (y=1) kalın kısa yük; üç kanal + kenarda kısa dallar
random.seed(932)
k_ = Y2()
for k in range(3):
    a = k / 3 * math.tau
    pts = kirik(Vector((math.cos(a) * 0.07, 0.0, math.sin(a) * 0.07)), Vector((math.cos(a + 1.0) * 0.06, 1.1, math.sin(a + 1.0) * 0.06)), 8, 0.05)
    k_.ekle(kanal(pts, 0.07 if k == 0 else 0.04, g=1.0 if k == 0 else 0.45, faz=random.random()))
    k_.ekle(dallar(pts, 2, 0.25, 0.2, 0.03, g=0.2))
k_.kur("kol", sert=True)

# ------------------------------------------------ 3) hedefte kısa yatay kesik çizgileri (yaya teğet, +X boyunca)
random.seed(933)
ks = Y2()
for k in range(3):
    z = (k - 1) * 0.22 + random.uniform(-0.05, 0.05)
    L = random.uniform(0.7, 1.2)
    pts = kirik(Vector((-L / 2, 0, z)), Vector((L / 2, random.uniform(-0.05, 0.05), z + random.uniform(-0.1, 0.1))), 6, 0.04)
    ks.ekle(kanal(pts, 0.06 if k == 1 else 0.035, g=1.0 if k == 1 else 0.4, faz=random.random(), uc=0.2, kok=0.5))
ks.kur("kesik", sert=True)

disa_aktar("raigyaku_suihei")
if "--onizle" in sys.argv:
    A = ["224CB8", "4FAFFF", "CBF9FF"]
    onizle_r("raigyaku_suihei", {"*": (A, 'e')}, yerlesim={"kol": (-6, 0, 0), "kesik": (6, 0, 0)},
             acilar=[("ust", (0, 2, 14), (0, 2, 0), 14.0), ("yan", (0, -9, 3), (0, 2, 0), 14.0)])
