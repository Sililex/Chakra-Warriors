# 096 Chidori Kōken (Raiton rehberi, palet J): Kusanagi ucundan uzayan ışık bıçağı.
# 1) tel: kabzadan uca çeliği saran kısa Chidori telleri (birim boy = gerçek çelik boyu, Godot ölçekler; çelik görünür kalır)
# 2) uzanti: çelik bittiği yerden AYNI eksende devam eden ince ışık bıçağı (kesici ağız ince, sırt tarafı kırık), sivri uç
# 3) yay: ucun çizdiği 120° geniş kesik (4.5 m sınırda ince parlak hat + içte soluk bant); temas düzleminde bir an parlar
# Çıkış: godot/data/fx_chidori_koken.bin   Eksen: +Y ileri (kılıç ekseni / yay ortası), +Z yukarı.
import sys
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/katon/v2")
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/raiton/v2")
from v2_kit import *
from r91_yardim import *

basla(96)

# ------------------------------------------------ 1) teller: çeliğin çevresinde sarmal-kırık, kökten uca (R) yürür
t = Y2()
for k in range(4):
    a0 = k / 4 * math.tau
    pts = []
    for i in range(16):
        u = i / 15
        a = a0 + u * 2.2
        r = 0.035 + 0.025 * random.random()
        pts.append(Vector((math.cos(a) * r, u, math.sin(a) * r * 1.6)))
    t.ekle(kanal(pts, 0.022 if k < 2 else 0.012, g=0.8 if k < 2 else 0.2, faz=random.random(), uc=0.6))
t.ekle(dallar([Vector((0, u / 10, 0)) for u in range(11)], 5, 0.12, 0.3, 0.012, g=0.1))
t.kur("tel", sert=True)

# ------------------------------------------------ 2) uzantı: düz ince ağız (yatay serit, kesit ortası beyaz) + sırtta kırık kanal
u_ = Y2()
N = 30
yol = [Vector((0, u, 0)) for u in [i / (N - 1) for i in range(N)]]
u_.ekle(serit([Vector((-0.04 * (1 - u) - 0.005, u, 0)) for u in [i / (N - 1) for i in range(N)]],
              lambda u: 0.09 * (1 - u) ** 0.8 + 0.004, lambda i, u: (1, 0, 0), g=1.0))
u_.ekle(serit([Vector((0, u, -0.03 * (1 - u))) for u in [i / (N - 1) for i in range(N)]],
              lambda u: 0.06 * (1 - u) ** 0.8 + 0.003, lambda i, u: (0, 0, 1), g=1.0))
sirt = kirik(Vector((-0.06, 0.0, 0)), Vector((-0.01, 0.92, 0)), 14, 0.03)
u_.ekle(kanal(sirt, 0.025, g=0.4, faz=0.4, uc=0.3))
u_.ekle(dallar(sirt, 4, 0.18, 0.3, 0.012, g=0.1, u0=0.05, u1=0.8))
u_.kur("uzanti", sert=True)

# ------------------------------------------------ 3) yay: 120° (sağdan sola savrulur: R=0 sağ +X, 1 sol), r 4.5'te ince parlak hat,
# içte (r 3.6-4.4) incelen soluk bant
A0, A1 = math.radians(30), math.radians(150)
y = Y2()
M = 48
ic = [Vector((math.cos(A0 + (A1 - A0) * i / (M - 1)) * 3.7, math.sin(A0 + (A1 - A0) * i / (M - 1)) * 3.7, 0)) for i in range(M)]
y.ekle(serit(ic, lambda u: 0.65 * math.sin(u * math.pi) ** 0.6 + 0.02, lambda i, u: (math.cos(A0 + (A1 - A0) * u), math.sin(A0 + (A1 - A0) * u), 0),
             g=0.6, af=lambda u: 0.3 + 0.4 * u))
dis = [Vector((math.cos(A0 + (A1 - A0) * i / (M - 1)) * 4.5, math.sin(A0 + (A1 - A0) * i / (M - 1)) * 4.5, 0.0)) for i in range(M)]
y.ekle(kanal(dis, 0.09, g=1.0, faz=0.2, uc=0.4, kok=0.6, af=lambda u: 0.6 + 0.4 * u))
for k in range(7):
    u = 0.1 + 0.8 * k / 6
    a = A0 + (A1 - A0) * u
    p0 = Vector((math.cos(a) * 4.5, math.sin(a) * 4.5, 0))
    p1 = Vector((math.cos(a - 0.08) * 4.9, math.sin(a - 0.08) * 4.9, random.uniform(-0.25, 0.25)))
    y.ekle(kanal(kirik(p0, p1, 4, 0.08), 0.03, g=0.2, faz=random.random(), r0=u, r1=u, uc=0.2))
y.kur("yay", sert=True)

disa_aktar("chidori_koken")
if "--onizle" in sys.argv:
    J = ["335978", "6AD4FF", "EDFAFF"]
    onizle_r("chidori_koken", {"*": (J, 'e')}, yerlesim={"tel": (-6, 0, 1), "uzanti": (-5.5, 0, 1)},
             acilar=[("ust", (-1, 2.5, 12), (-1, 2.5, 0), 12.0), ("tel", (-8, 0.5, 2), (-5.8, 0.5, 1), 1.6)])
