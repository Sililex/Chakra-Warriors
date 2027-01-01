# Raiton: Rengō Raibakudan v2 (Raiton rehberi kart 089, palet E): beş yörünge küresinden birleşik yıldırım bombası.
# Parçalar: sayılabilir ışık düğümü (dugum: sıkı yumak + iki eğik halka, ~0.35 m), düğüm izi (iz, +Y birim, ince), birleşik bomba gövdesi
# (bomba: yarıçap 1 küre yüzeyini saran kırık kanallar + iç düğüm + dışa kısa dikenler), kopan kırık halka (halka: aralıklı yay parçaları, r 1),
# pahlı taşlar, krater çatlak dokusu.
# Çıkış: godot/data/fx_raiton_rengo_raibakudan.bin
import sys, math, random
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/raiton/v2")
from r81_90_yardim import *

basla(89)
rnd = random.Random(89)


def kure_yay(y, d0, d1, r, w, G, B, n=7):
    pts = []
    for i in range(n):
        u = i / (n - 1)
        p = d0 * (1 - u) + d1 * u
        p = p.normalized() if p.length > 1e-3 else d0
        pts.append(p * r * rnd.uniform(0.94, 1.06))
    y.ekle(kanal(y, pts, w, w * 0.6, G, B))


def rdir():
    return Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1))).normalized()


# 1) düğüm
y = Y2()
for k in range(6):
    kure_yay(y, rdir(), rdir(), 0.16, 0.08, 1.0, k / 6, n=6)
for k in range(2):
    M = Matrix.Rotation(math.radians(30 + k * 70), 3, 'X') @ Matrix.Rotation(math.radians(k * 50), 3, 'Z')
    pts = [M @ Vector((math.cos(i / 18 * math.tau) * 0.3, math.sin(i / 18 * math.tau) * 0.3, 0)) for i in range(19)]
    pts[-1] = pts[0]
    y.ekle(kanal(y, pts, 0.04, 0.04, 0.5, 0.5 + k * 0.2))
y.kur("dugum", sert=True)

# 2) düğüm izi: ince, iki kısa çatallı birim kanal
y = Y2()
simsek(y, (0, 0, 0), (0, 1.0, 0), 0.05, rnd, n=8, sapma=0.05, G=0.6, dal=2, dal_boy=0.12)
y.kur("iz", sert=True)

# 3) bomba: küre yüzeyini saran 18 kırık yay + iç düğüm + 12 kısa diken
y = Y2()
for k in range(18):
    kure_yay(y, rdir(), rdir(), 1.0, 0.13 if k % 3 == 0 else 0.08, 1.0 if k % 3 == 0 else 0.5, k / 18, n=9)
for k in range(8):
    kure_yay(y, rdir(), rdir(), 0.45, 0.14, 1.0, 0.3, n=6)
for k in range(12):
    d = rdir()
    simsek(y, d * 0.95, d * rnd.uniform(1.4, 1.8), 0.1, rnd, n=4, sapma=0.15, G=0.6, dal=0)
y.kur("bomba", sert=True)

# 4) kırık halka: 6 aralıklı yay parçası (r 1) + dışa kısa çatallar
y = Y2()
for k in range(6):
    a0 = k / 6 * math.tau + rnd.uniform(-0.1, 0.1)
    pts = [Vector((math.cos(a0 + i * 0.13) * rnd.uniform(0.95, 1.05), math.sin(a0 + i * 0.13) * rnd.uniform(0.95, 1.05), rnd.uniform(-0.04, 0.04))) for i in range(6)]
    y.ekle(kanal(y, pts, 0.1, 0.05, 1.0 if k % 2 == 0 else 0.6, k / 6))
    q = pts[3] * 1.25
    y.ekle(kanal(y, kirik(pts[3], q, 3, 0.2, rnd), 0.05, 0.01, 0.3, 0.5))
y.kur("halka", sert=True)

for k in range(3):
    tas("tas%d" % k, (0.3 - k * 0.06, 0.25 - k * 0.05, 0.2 - k * 0.04), rnd)

disa_aktar("raiton_rengo_raibakudan", {"krater": catlak_dokusu(192, 89, kol=10, leke=0.5, renk=(0.06, 0.07, 0.1))})
if "--onizle" in sys.argv:
    T3 = ["A39C92", "6B655F", "36322F"]
    onizle2("raiton_rengo_raibakudan", "E",
            yerlesim={"dugum": (-3, 0, 1), "iz": (-2, 0, 1), "bomba": (1, 0, 1), "halka": (4.5, 0, 1), "tas0": (7, 0, 0.2), "tas1": (7.6, 0, 0.2), "tas2": (8.1, 0, 0.2)},
            govde={"tas0": T3, "tas1": T3, "tas2": T3},
            acilar=[("yan", (2.5, -12, 1.5), (2.5, 0, 1.0), 12.5), ("capraz", (7, -6, 6), (2, 0, 0.8), 11.0)])
