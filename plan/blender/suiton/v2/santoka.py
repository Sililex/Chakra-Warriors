# Santōka v2 (Suiton rehberi kart 077): temas yüzeyinde köpüren aşındırıcı su. Palet Y + asit vurgusu #C5D77A.
# Parçalar (Blender +Y = Godot -Z = uçuş yönü):
#   jet       : basınçlı asit suyu gövdesi (öne dolgun, arkaya incelen, alt hattı düz; ön dudakta köpük)
#   cekirdek  : önde soluk sarı-yeşil basınç çekirdeği (tamamı köpük bandı = asit vurgusu)
#   buhar0..1 : jetten kopan küçük buhar parçası (opak, kesik kenarlı öbek)
#   leke      : temas yerinde mat yassı leke + kenarında küçük köpük kabarcıkları (yüzeye yapışır; +Y'ye bakan yüz)
import sys
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/suiton/v2")
from s71_80_yardim import *

basla(77)

# ---------------------------------------------------------------- jet
yol = catmull([Vector((0, 0.45, 0)), Vector((0, 0.1, 0)), Vector((0.02, -0.5, 0.03)), Vector((-0.02, -1.15, 0.06))], 18)


def jr(u, a):
    r = 0.2 * math.sin(min(1.0, u * 2.2 + 0.06) * math.pi * 0.5) ** 0.55 * (1 - 0.85 * max(0.0, u - 0.3) / 0.7)
    r *= 1.0 + 0.08 * math.sin(a * 3 + u * 11)
    if math.cos(a) < -0.3:     # alt hat düz (yüzey boyunca ilerler)
        r *= 0.8
    return (r * 0.85, r * 1.1)


boru(yol, jr, lambda u, a, p: (u, 0.72 if (u < 0.12 or (u > 0.55 and math.sin(a * 2 + u * 20) > 0.85)) else 0.0, 0.5, 1.0 - 0.6 * u), m=12, ref=(0, 0, 1)).kur("jet")
yol = catmull([Vector((0, 0.5, 0)), Vector((0, 0.3, 0)), Vector((0, 0.0, 0))], 9)
boru(yol, lambda u, a: 0.11 * math.sin(min(1.0, u * 2 + 0.1) * math.pi * 0.5) ** 0.5 * (1 - 0.5 * u), lambda u, a, p: (u, 1.0, 0.5, 1.0), m=10).kur("cekirdek")

# ---------------------------------------------------------------- buhar parçaları
for v in range(2):
    random.seed(20 + v)
    ev = random.random() * 9

    def bp(u, vv, ev=ev):
        th = u * math.pi; ph = vv * math.tau
        d = Vector((math.sin(th) * math.cos(ph), math.sin(th) * math.sin(ph), math.cos(th)))
        r = 0.12 * (1 + 0.35 * nz(d * 2.2, 1.0, ev) + 0.2 * max(0.0, math.sin(ph * 3 + ev)) * math.sin(th))
        return Vector((d.x * r * 1.3, d.y * r, d.z * r * 0.8 + 0.04))
    izgara(8, 14, bp, lambda u, vv, p: (0.5, 0.0, 0.5, 0.25 + 0.7 * (1 - u)), kapali_v=True).kur("buhar%d" % v)


# ---------------------------------------------------------------- leke + kenar kabarcıkları
lk = YapA()


def lk_p(u, v):
    a = v * math.tau
    rr = (0.3 + 0.025 * math.sin(a * 3 + 0.4) + 0.07 * nz((math.cos(a), math.sin(a), 3.0), 2.0)) * u
    return Vector((math.cos(a) * rr, 0.015 * math.cos(u * math.pi * 0.5), math.sin(a) * rr))


lk.ekle(izgara(5, 26, lk_p, lambda u, v, p: (u, 0.0, 0.4, 0.95 - 0.7 * u), kapali_v=True))
random.seed(5)
for k in range(9):
    a = k / 9 * math.tau + random.uniform(-0.2, 0.2)
    rb = random.uniform(0.025, 0.045)
    cx, cz = math.cos(a) * 0.3, math.sin(a) * 0.3

    def kb(u, vv, cx=cx, cz=cz, rb=rb):
        th = u * math.pi * 0.6; ph = vv * math.tau
        return Vector((cx + rb * math.sin(th) * math.cos(ph), 0.01 + rb * math.cos(th) * 0.9, cz + rb * math.sin(th) * math.sin(ph)))
    lk.ekle(izgara(3, 8, kb, lambda u, vv, p: (0.5, 0.8, 0.5, 0.6), kapali_v=True))
lk.kur("leke")

disa_aktar("santoka")

if "--onizle" in sys.argv:
    onizle("santoka", "sY", yerlesim={"jet": (0, 0, 1.2), "cekirdek": (0, 0, 1.2), "buhar0": (1.2, 0, 1.5), "buhar1": (1.6, 0, 1.3), "leke": (-1.2, 0, 1.0)},
           acilar=[("yan", (5, -6, 2), (0, 0, 1.2), 4.0)], renkler={"buhar0": "sK", "buhar1": "sK"})
