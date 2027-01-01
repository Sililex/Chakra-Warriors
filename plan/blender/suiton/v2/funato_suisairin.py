# Suiton: Suisairin v2 (Suiton rehberi kart 065, palet J): Shiomaneki kıskacı açılırken iki çene arasına ince oval su pulları dizilir;
# kapanışta pullar dışa farklı açılarla çıkar, yalnız öndeki (yön değiştiren) kenar parlar; hedefte düz kenar iki ince parçaya bölünür.
# Nesneler: pul (tek oval plaka, ön kenar Blender +Y), dizi (çeneler arasında üst üste binmiş yelpaze), iz (kısa yassı şerit), kesik
# (temasta iki yana açılan ince su yarımları). Çıkış: godot/data/fx_funato_suisairin.bin
import sys
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/suiton/v2")
from s6170_yardim import *

basla(65)


def pul_yap(b=0.3, olc=1.0):
    # mercek kesitli oval plaka (kenar keskin, ortası 2.4 cm kalın), hafif çanak; ön kenar köpük
    y = donel([(0.0, 0.012), (0.6, 0.009), (1.0, 0.0), (0.6, -0.009), (0.0, -0.012)],
              m=10, renk=lambda w, a, p: (0.0, 0.85 if (math.sin(a) > 0.55 and 0.25 < w < 0.75) else 0.0, 1.0), b=b, kapa_ust=True, kapa_alt=True)
    y.don(lambda p: Vector((p.x * 0.09 * olc, p.y * 0.15 * olc, p.z + 0.025 * (p.x * p.x + p.y * p.y))))
    return y


pul_yap().kur("pul")

# çeneler arasında üst üste binmiş yelpaze (6 pul; Godot'ta kıskaç ağzına)
dz = S()
for k in range(6):
    a = (k - 2.5) * 0.28
    p = pul_yap(b=k / 6, olc=random.uniform(0.85, 1.1))
    p.don(lambda q, a=a, k=k: Matrix.Rotation(a, 3, 'Z') @ (q + Vector((0, 0.12, 0.012 * k))))
    dz.ekle(p)
dz.kur("dizi")

# iz: pulun arkasında kısa, yassı, incelen şerit
pts = [Vector((0.006 * math.sin(i), -0.12 - 0.55 * i / 6, 0)) for i in range(7)]
supur(pts, lambda u, a: (math.cos(a) * 0.06 * (1 - u) ** 0.9 + 0.002, math.sin(a) * 0.008 * (1 - u) + 0.001), m=6,
      renk=lambda u, a, p: (0.7 if u < 0.2 else 0.0, 1.0 - 0.8 * u), b=0.6).kur("iz")

# kesik: iki yana açılan ince su yarımları (temas noktasında, kökler merkezde) + ortada kısa sıçrama dili
ks = S()
for sx in (-1, 1):
    yp = levha(0.11, 0.006, 0.42, 0.02, nu=5, nv=2, kivir=0.05, sivri=1.0, renk=lambda u, v, p: (0.85 if (u > 0.6 or v > 0.6) else 0.0, 1.0 - 0.7 * u), b=0.4 + 0.2 * sx)
    yp.don(lambda q, sx=sx: Matrix.Rotation(sx * 0.62, 3, 'Z') @ Vector((q.x, q.y, q.z)))
    ks.ekle(yp)
yp = levha(0.06, 0.004, 0.25, 0.02, nu=4, nv=2, kivir=0.08, renk=lambda u, v, p: (0.8 if u > 0.5 else 0.0, 1.0 - 0.7 * u), b=0.9)
yp.don(lambda q: Matrix.Rotation(1.2, 3, 'X') @ q)
ks.ekle(yp)
ks.kur("kesik")

disa_aktar("funato_suisairin")
if "--onizle" in sys.argv:
    onizle_su("funato_suisairin", "sJ", yerlesim={"pul": (-0.8, 0, 1), "dizi": (0, 0, 1), "iz": (-0.8, 0, 1), "kesik": (0.9, 0, 1)},
              acilar=[("ust", (0, -0.3, 8), (0, 0, 1), 2.6), ("capraz", (-3, -4, 3.5), (0, 0, 1), 2.6)])
