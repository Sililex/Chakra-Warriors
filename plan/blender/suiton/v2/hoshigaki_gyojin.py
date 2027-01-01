# Samehada Yūgō v2 (Suiton rehberi kart 068, palet D): kılıçla birleşen yüzgeçli avcı formu. YALNIZ MODEL + ÖNİZLEME:
# teknik karakter modelini değiştiren bir mod (ten rengi, kemik kalınlaştırma, kemiğe takılan parçalar, mod bekçisi) → brief gereği
# suiton_v2/hoshigaki_gyojin.gd YAZILMADI (canlı kod yerine geçerdi). Parçalar eski yuva adlarıyla (bas / sirt / kuyruk / kol) +
# dönüşüm sarmalı (sarmal) + emiş akışı (emis). Ön = Blender +Y. Çıkış: godot/data/fx_hoshigaki_gyojin_v2.bin (canlı dosyaya dokunmaz)
import sys
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/suiton/v2")
from s6170_yardim import *

basla(68)
koyu = lambda u, a, p: (0.0, 1.0)

# ---------------------------------------------------------------- bas: kafayı örten köpekbalığı başlığı (sivri burun öne, yanlarda solungaç yarıkları, alt çene ayrı dudak)
yol = [Vector((0, -0.16 + 0.42 * i / 9, 0.06 + 0.05 * math.sin(i / 9 * math.pi) - 0.04 * (i / 9) ** 2)) for i in range(10)]


def k_bas(u, a):
    r = 0.15 * math.sin(min(1.0, (u + 0.08) / 0.5) * math.pi / 2) * (1 - 0.85 * max(0.0, (u - 0.5) / 0.5) ** 1.4) + 0.01
    x = math.cos(a) * r * 1.05
    z = math.sin(a) * r * (0.95 if math.sin(a) > 0 else 0.55)   # üstü kubbe, altı basık
    return (z, x)


bs = supur(yol, k_bas, m=14, renk=lambda u, a, p: (0.8 if (u > 0.86) else 0.0, 1.0), b=0.2, ilk_nrm=(0, 0, 1))
for sx in (-1, 1):   # solungaç: üç ince kabarık sırt
    for k in range(3):
        pts = [Vector((sx * 0.14, -0.06 + 0.035 * k, 0.12 - 0.11 * w)) for w in [i / 4 for i in range(5)]]
        bs.ekle(supur(pts, lambda u, a: (math.cos(a) * 0.008, math.sin(a) * 0.006), m=4, renk=koyu, b=0.1))
bs.kur("bas")

# ---------------------------------------------------------------- sirt: kürek arasından yükselen geriye yatık sırt yüzgeci (kalın kök, sivri uç)
sf = levha(0.34, 0.01, 0.42, 0.06, nu=6, nv=2, kivir=0.0, sivri=1.1, renk=lambda u, v, p: (0.85 if (u > 0.8 and v > 0.0) else 0.0, 1.0 - 0.3 * u))
sf.don(lambda q: Matrix.Rotation(math.radians(90), 3, 'Y') @ q)            # dik
sf.don(lambda q: Vector((q.x, q.y - 0.55 * max(0.0, q.z) ** 1.2, q.z)))  # geriye yatık (ön kenar kavisli)
sf.kur("sirt")

# ---------------------------------------------------------------- kuyruk: kalçadan sarkan iki loblu kuyruk (üst lob uzun)
ky = S()
pts = [Vector((0, -0.05 - 0.35 * w, -0.05 - 0.25 * w)) for w in [i / 6 for i in range(7)]]
ky.ekle(supur(pts, lambda u, a: (math.cos(a) * (0.07 - 0.05 * u), math.sin(a) * (0.05 - 0.035 * u)), m=8, renk=koyu, b=0.4))
for lob, (yy, zz, boy) in enumerate([(-0.4, -0.3, 0.42), (-0.4, -0.3, 0.26)]):
    yp = levha(0.12, 0.01, boy, 0.035, nu=5, nv=2, kivir=0.0, sivri=1.0, renk=lambda u, v, p: (0.85 if u > 0.8 else 0.0, 1.0 - 0.3 * u))
    ang = math.radians(150 if lob == 0 else 215)
    yp.don(lambda q, ang=ang: Matrix.Rotation(math.radians(90), 3, 'Y') @ q)
    yp.don(lambda q, ang=ang: Matrix.Rotation(ang, 3, 'X') @ q + Vector((0, yy, zz)))
    ky.ekle(yp)
for i in range(len(ky.V)):
    ky.R[i] = min(1.0, max(0.0, -ky.V[i].y / 0.8))
ky.kur("kuyruk")

# ---------------------------------------------------------------- kol: ön kolun dışından yukarı-dışa kalkan dirsek yüzgeci
kl = levha(0.16, 0.008, 0.26, 0.03, nu=5, nv=2, kivir=0.06, sivri=1.0, renk=lambda u, v, p: (0.85 if u > 0.8 else 0.0, 1.0 - 0.3 * u))
kl.don(lambda q: Matrix.Rotation(math.radians(-35), 3, 'X') @ (Matrix.Rotation(math.radians(90), 3, 'Y') @ q))
kl.kur("kol")

# ---------------------------------------------------------------- sarmal: dönüşümde yerden yükselen su sarmalı (iki kol, 2 m)
sr = S()
for k in range(2):
    pts = []
    for i in range(30):
        u = i / 29
        a = k * math.pi + 2.6 * math.tau * u
        r = 0.75 - 0.25 * u
        pts.append(Vector((math.cos(a) * r, math.sin(a) * r, 2.1 * u)))
    sr.ekle(supur(pts, lambda u, a: (math.cos(a) * (0.12 - 0.07 * u), math.sin(a) * (0.05 + 0.08 * (1 - u))), m=6,
                  renk=lambda u, a, p: (0.85 if (u > 0.88 or math.sin(u * 31 + a) > 0.85) else 0.0, 1.0 - 0.5 * u), b=k * 0.5))
for i in range(len(sr.V)):
    sr.R[i] = min(1.0, sr.V[i].z / 2.1)
sr.kur("sarmal")

# ---------------------------------------------------------------- emiş: gerçek emişte hedeften kılıca kısa içe akış (üç ince akıntı, Y boyunca 0..1)
em = S()
for k in range(3):
    a0 = k / 3 * math.tau
    pts = [Vector((math.cos(a0 + u * 2) * 0.12 * (1 - u), u, math.sin(a0 + u * 2) * 0.12 * (1 - u))) for u in [i / 9 for i in range(10)]]
    em.ekle(supur(pts, lambda u, a: (math.cos(a) * (0.02 + 0.03 * u), math.sin(a) * (0.02 + 0.03 * u)), m=5,
                  renk=lambda u, a, p: (0.7 if u > 0.8 else 0.0, 1.0 - 0.6 * (1 - u)), b=k / 3))
em.kur("emis")

disa_aktar("hoshigaki_gyojin_v2")
if "--onizle" in sys.argv:
    onizle_su("hoshigaki_gyojin_v2", "sD", yerlesim={"bas": (0, 0, 1.7), "sirt": (0, 0, 1.0), "kuyruk": (0, 0, 0.6), "kol": (0.8, 0, 1.2), "sarmal": (-2.0, 0, 0), "emis": (1.4, 0, 0.6)},
              acilar=[("yan", (8, 0, 1.2), (0, 0, 1.1), 3.2), ("capraz", (5, 5, 2.5), (-0.4, 0, 1.0), 4.2)])
