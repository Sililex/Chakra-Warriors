# Mizuame Bakujō v2 (Suiton rehberi kart 074): ağızdan çıkan çok telli şurup ağı. Palet Y (yoğun sıvı).
# Parçalar (Blender +Y = Godot -Z):
#   dudak    : dudakta kalın damla, öne açılan birkaç ince köprü (0.3 m)
#   top      : uçan şurup topağı (öne basık baş, arkada incelen iplikli kuyruk)
#   ip       : ağızla topak arasındaki boncuklu tel (+Y boyunca 1 m; oyunda boya ölçeklenir, ortası sarkar)
#   ag       : hedefi saran çapraz teller (gövde silindiri r 0.5, boy 1.9): üstte gergin, altta sarkan ağır teller. A: üst düşük (önce kopar)
#   yapisma  : temas noktasındaki yassı şurup lekesi + aşağı akan dil (göğse yapışır)
#   sarkinti : alt tellerden sarkan, ucu damlalı iplik (0.6 m, aşağı)
#   erime    : ıskada yerde küçük loblu leke (göl değil, yarıçap 0.6)
import sys
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/suiton/v2")
from s71_80_yardim import *

basla(74)

# ---------------------------------------------------------------- dudak damlası + köprüler
dd = YapA()
yol = catmull([Vector((0, -0.05, 0)), Vector((0, 0.05, -0.02)), Vector((0, 0.14, -0.05))], 8)
dd.ekle(boru(yol, lambda u, a: 0.07 + 0.05 * math.sin(u * math.pi) + 0.012 * math.sin(a * 3), lambda u, a, p: (u, 0.0, 0.4, 1.0 - 0.3 * u), m=10))
for k in range(4):
    ac = (k - 1.5) * 0.45
    pts = catmull([Vector((0, 0.1, -0.04)), Vector((math.sin(ac) * 0.12, 0.25, -0.06 + 0.03 * k)), Vector((math.sin(ac) * 0.22, 0.42, -0.02 - 0.02 * k))], 9)
    dd.ekle(boru(pts, lambda u, a: 0.014 + 0.01 * math.exp(-((u - 0.5) / 0.12) ** 2), lambda u, a, p: (u, 0.0, 0.6, 1.0 - 0.8 * u), m=5))
dd.kur("dudak")

# ---------------------------------------------------------------- topak: öne basık, arkaya incelen, iki iplikli kuyruk
tp = YapA()
yol = catmull([Vector((0, 0.18, 0)), Vector((0, 0.02, 0)), Vector((0, -0.2, -0.02)), Vector((0, -0.45, -0.06))], 14)


def tp_r(u, a):
    r = 0.17 * math.sin(min(1.0, u * 1.6 + 0.05) * math.pi * 0.5) ** 0.6 * (1.0 - 0.75 * max(0.0, u - 0.35) / 0.65)
    return r * (1.0 + 0.08 * math.sin(a * 4 + u * 5))


tp.ekle(boru(yol, tp_r, lambda u, a, p: (u, 0.0, 0.4 + 0.2 * math.sin(a * 2), 1.0 - 0.5 * u), m=12))
for k in range(2):
    pts = catmull([Vector((0, -0.35, -0.04)), Vector(((k - 0.5) * 0.12, -0.65, -0.12)), Vector(((k - 0.5) * 0.18, -0.95, -0.22))], 9)
    tp.ekle(boru(pts, lambda u, a: 0.022 * (1 - u) + 0.006 + 0.012 * math.exp(-((u - 0.6) / 0.08) ** 2), lambda u, a, p: (u, 0.0, 0.5, 0.8 - 0.6 * u), m=5))
tp.kur("top")

# ---------------------------------------------------------------- boncuklu tel (düz; sarkma oyunda)
yol = [Vector((0, i / 30, 0)) for i in range(31)]
boru(yol, lambda u, a: 0.022 + 0.018 * max(0.0, math.sin(u * math.pi * 9)) ** 6 + 0.01 * (1 - u),
     lambda u, a, p: (u, 0.0, 0.5, 0.6 + 0.3 * math.sin(u * 7)), m=6).kur("ip")

# ---------------------------------------------------------------- gövde ağı
ag = YapA()
R = 0.5


def sarmal(z0, z1, a0, tur, kal, sark=0.0, ev=0.0):
    pts = []
    for i in range(17):
        u = i / 16
        a = a0 + tur * math.tau * u
        z = z0 + (z1 - z0) * u - sark * math.sin(u * math.pi * 3) ** 2
        rr = R + 0.02 * math.sin(u * 13 + ev)
        pts.append(Vector((math.cos(a) * rr, math.sin(a) * rr, z)))
    return pts


def ag_c(u, a, p):
    zz = p.z / 1.9
    return (0.2, 0.0, 0.3 + 0.3 * math.sin(u * 9), 0.1 + 0.8 * (1 - zz))   # üst tel önce kopar


for k in range(4):   # çapraz gergin teller (iki yönde)
    ag.ekle(boru(sarmal(1.75, 0.55, k * math.pi / 2, 0.6, 0.04, ev=k), lambda u, a: (0.055, 0.03), ag_c, m=5, kapa_bas=True))
    ag.ekle(boru(sarmal(1.7, 0.5, k * math.pi / 2 + 0.6, -0.6, 0.04, ev=k + 4), lambda u, a: (0.055, 0.03), ag_c, m=5))
for k, z in enumerate((0.95, 0.6, 0.3)):   # alt yatay, ağırlıkla sarkan kalın teller
    pts = []
    for i in range(22):
        u = i / 21
        a = u * math.tau + k
        sk = 0.1 * (1 + k * 0.4) * max(0.0, math.sin(a * 2 + k)) ** 2
        pts.append(Vector((math.cos(a) * (R + 0.04), math.sin(a) * (R + 0.04), z - sk)))
    ag.ekle(boru(pts, lambda u, a, k=k: (0.07 + 0.012 * k, 0.04 + 0.01 * k), ag_c, m=5, kapa_bas=False, kapa_son=False))
ag.kur("ag")

# ---------------------------------------------------------------- yapışma lekesi (+Y'ye bakan yüze yassı yapışır; dil aşağı akar)
yp = YapA()


def yp_p(u, v):
    a = v * math.tau
    rr = (0.3 + 0.06 * math.sin(a * 5 + 1) + 0.05 * nz((math.cos(a), math.sin(a), 2.0), 2.0)) * u
    if math.sin(a) < -0.6:
        rr *= 1.0 + 1.2 * (-math.sin(a) - 0.6)      # aşağı uzayan dil
    x = math.cos(a) * rr
    z = math.sin(a) * rr
    yy = -0.07 * math.cos(u * math.pi * 0.5) + 0.02
    return Vector((x, yy, z))


yp.ekle(izgara(5, 28, yp_p, lambda u, v, p: (u, 0.0, 0.4, 1.0 - 0.5 * u), kapali_v=True))
yp.kur("yapisma")

# ---------------------------------------------------------------- sarkıntı
yol = catmull([Vector((0, 0, 0)), Vector((0.02, 0, -0.25)), Vector((-0.01, 0, -0.5)), Vector((0, 0, -0.6))], 12)
boru(yol, lambda u, a: 0.025 * (1 - 0.4 * u) + 0.045 * math.exp(-((u - 0.93) / 0.06) ** 2), lambda u, a, p: (u, 0.0, 0.5, 1.0 - 0.7 * u), m=6).kur("sarkinti")


# ---------------------------------------------------------------- erime (küçük loblu leke)
def er_p(u, v):
    a = v * math.tau
    rr = (0.55 + 0.12 * math.sin(a * 4 + 0.5) + 0.08 * nz((math.cos(a) * 2, math.sin(a) * 2, 7.0))) * u
    z = 0.09 * math.cos(u * math.pi * 0.5) ** 0.7
    return Vector((math.cos(a) * rr, math.sin(a) * rr, z))


izgara(5, 30, er_p, lambda u, v, p: (u, 0.0, 0.4, 1.0 - 0.6 * u), kapali_v=True).kur("erime")

disa_aktar("mizuame_bakujo")

if "--onizle" in sys.argv:
    onizle("mizuame_bakujo", "sY", yerlesim={"dudak": (-1.5, 0, 1.6), "top": (-1.5, 0, 1.0), "ip": (-2.5, -0.5, 1.3), "yapisma": (0, -0.56, 1.3),
                                              "sarkinti": (0.3, -0.5, 0.6), "erime": (1.8, 0, 0)},
           acilar=[("on", (0, -6, 1.2), (0, 0, 1.0), 4.5), ("omuz", (-2.5, -5, 3), (0, 0, 0.9), 4.5)])
