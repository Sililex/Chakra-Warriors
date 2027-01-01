# Suiton: Suiben (Hōzuki kırbacı) v2 (Suiton rehberi kart 067, palet J): avuçtan çıkan kalın, üç damarlı burgulu su halatı hedefin
# dış yanından dolanır; uç geri dönüp ilk sargının altına girer (gerilim); Raiton bilen yapanda halat boyunca ince kesikli şimşek damarı;
# bağ bitince gerilim çözülür, uçlardan damlalar kopar. Hedef yoksa önde yatay yay çizip yere şaklar.
# Nesneler: ip (yol gölgelendiricisiyle bükülen düz halat, Godot -Z 0..1), dolan (1.75 m beden için sarmal + altına giren uç),
# simsek (kesikli damar, düz; yol boyunca), sak (şaklama sıçraması). Çıkış: godot/data/fx_hozuki_mizu_muchi.bin
import sys
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/suiton/v2")
from s6170_yardim import *

basla(67)

# ---------------------------------------------------------------- 1) halat: kökte 9 cm, uçta 5 cm; üç damar burgusu (yuvarlak, köşesiz), uç topuzu
yol = [Vector((0, i / 23, 0)) for i in range(24)]


def k_ip(u, a):
    r = 0.09 - 0.04 * u
    r *= 1.0 + 0.13 * math.sin(a * 3 + u * 38)
    if u > 0.93:
        r *= 1.0 + 0.4 * math.sin((u - 0.93) / 0.07 * math.pi)
    return (math.cos(a) * r, math.sin(a) * r)


supur(yol, k_ip, m=9, renk=lambda u, a, p: (0.8 if (u > 0.93 or math.sin(a * 3 + u * 38) > 0.9) else 0.0, 1.0 - 0.3 * u), b=0.2).kur("ip")

# ---------------------------------------------------------------- 2) dolan: bedene 2.2 tur sarmal (z 0.72 → 1.38), ucu geri dönüp ilk sargının altına girer
pts = []
N = 40
for i in range(N):
    u = i / (N - 1)
    a = -0.6 + 2.2 * math.tau * u
    z = 0.72 + 0.66 * u
    r = 0.4 + 0.04 * math.sin(u * 9)
    pts.append(Vector((math.cos(a) * r, math.sin(a) * r, z)))
son = pts[-1]
for i in range(1, 7):   # uç geri dönüp aşağı, ilk sargının altına (içe) girer
    w = i / 6
    a = -0.6 + 2.2 * math.tau + 0.9 * w
    pts.append(Vector((math.cos(a) * (0.4 - 0.08 * w), math.sin(a) * (0.4 - 0.08 * w), 1.38 - 0.62 * w)))


def k_dolan(u, a):
    r = 0.062 * (1.0 + 0.12 * math.sin(a * 3 + u * 90))
    return (math.cos(a) * r * 0.75, math.sin(a) * r)


dl = supur(pts, k_dolan, m=8, nrm_fn=lambda u, p: Vector((p.x, p.y, 0)).normalized(),
           renk=lambda u, a, p: (0.85 if (u > 0.96 or math.sin(a * 3 + u * 90) > 0.92) else 0.0, 0.25 + 0.75 * abs(u - 0.5) * 2), b=0.4)
dl.kur("dolan")

# ---------------------------------------------------------------- 3) şimşek damarı: zikzak ince çizgi (kesik: A sırayla düşük / yüksek, Godot'ta sonum ile boşluk)
sp = []
random.seed(671)
for i in range(32):
    u = i / 31
    sp.append(Vector((random.uniform(-1, 1) * 0.035 * (i % 2 * 2 - 1), u, random.uniform(-1, 1) * 0.035)))
supur(sp, lambda u, a: (math.cos(a) * 0.014, math.sin(a) * 0.014), m=4,
      renk=lambda u, a, p: (0.9, 0.25 if math.sin(u * 70) > 0.35 else 1.0), b=0.9).kur("simsek")

# ---------------------------------------------------------------- 4) şaklama: yere vuran ucun çevresinde hilal sıçrama (yarıçap 1, ön = +Y)
sk = S()
for k in range(9):
    a = math.pi * (0.15 + 0.7 * k / 8) + random.uniform(-0.05, 0.05)
    yp = levha(0.22, 0.01, random.uniform(0.55, 0.95), 0.05, nu=4, nv=2, kivir=0.35, sivri=0.9,
               renk=lambda u, v, p: (0.85 if u > 0.5 else 0.0, 1.0 - 0.7 * u), b=random.random())
    yp.don(lambda q, a=a: Matrix.Rotation(a - math.pi / 2, 3, 'Z') @ (Matrix.Rotation(0.5, 3, 'X') @ q + Vector((0, 0.6, 0))))
    sk.ekle(yp)
sk.kur("sak")

disa_aktar("hozuki_mizu_muchi", {"islak": islak_doku(96, 7.7)})
if "--onizle" in sys.argv:
    onizle_su("hozuki_mizu_muchi", "sJ", yerlesim={"ip": (-1.5, -0.5, 1.0), "dolan": (0, 0, 0), "simsek": (-1.0, -0.5, 1.0), "sak": (1.6, 0, 0.1)},
              acilar=[("on", (0, -10, 1.0), (0.2, 0, 0.9), 3.4), ("capraz", (-5, -5, 3), (0.2, 0, 0.9), 3.4)])
