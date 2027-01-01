# Iryō Suiton: Mizukurage v2 (Suiton rehberi kart 079): müttefikleri örten yumuşak şifa denizanası. Palet D (canlı form).
# Parçalar (Blender Z yukarı):
#   can     : başın üstünde nefes alan çan (r 0.47, 8 dilimli fistolu kenar köpüklü; kalın, kapalı gövde)
#   etek    : çanın altından sarkan 4 dalgalı ağız kolu (0.55 m)
#   lif     : uygun hedefe uzanan ince dokungaç (+Y boyunca 1 m; oyunda boya ölçeklenir)
#   isik    : her iyileşmede liften gövdeye yürüyen şifa tanesi (tamamı açık bant)
#   halka   : geri kazanılan noktada kısa genişleme halkası (r 0.3)
import sys
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/suiton/v2")
from s71_80_yardim import *

basla(79)

PROF = [(0.0, 0.36), (0.2, 0.34), (0.36, 0.25), (0.45, 0.11), (0.48, 0.0), (0.44, -0.02), (0.38, 0.04), (0.28, 0.13), (0.14, 0.19), (0.0, 0.21)]


def cn_p(u, v):
    k = u * (len(PROF) - 1)
    i = min(int(k), len(PROF) - 2)
    f = k - i
    r = PROF[i][0] * (1 - f) + PROF[i + 1][0] * f
    z = PROF[i][1] * (1 - f) + PROF[i + 1][1] * f
    a = v * math.tau
    kenar = max(0.0, 1 - abs(u - 4 / 9) * 4.5)        # kenara yakın fisto
    r *= 1.0 + 0.09 * kenar * math.cos(a * 8)
    z -= 0.04 * kenar * max(0.0, -math.cos(a * 8))
    return Vector((math.cos(a) * r, math.sin(a) * r, z))


def cn_c(u, v, p):
    kenar = max(0.0, 1 - abs(u - 4 / 9) * 4.5)
    return (kenar, 0.75 if kenar > 0.6 else 0.0, 0.4 + 0.2 * math.sin(v * math.tau * 8), 0.95 - 0.5 * (1 - u) * (u < 0.45))


izgara(12, 32, cn_p, cn_c, kapali_v=True).kur("can")

# ---------------------------------------------------------------- ağız kolları
et = YapA()
for k in range(4):
    a = k / 4 * math.tau + 0.4
    pts = []
    for i in range(12):
        u = i / 11
        pts.append(Vector((math.cos(a) * (0.08 + 0.06 * u) + 0.05 * math.sin(u * 9 + k), math.sin(a) * (0.08 + 0.06 * u) + 0.05 * math.cos(u * 8 + k), 0.02 - 0.55 * u)))
    et.ekle(boru(pts, lambda u, aa: (0.05 * (1 - 0.6 * u) * (1 + 0.35 * math.sin(u * 20 + aa * 2)), 0.02 + 0.01 * (1 - u)),
                 lambda u, aa, p: (u, 0.0, 0.5, 0.9 - 0.6 * u), m=6, ref=(math.cos(a), math.sin(a), 0)))
et.kur("etek")

# ---------------------------------------------------------------- dokungaç (+Y boyunca 1 m)
pts = [Vector((0.02 * math.sin(i * 0.9), i / 20, 0.02 * math.cos(i * 0.7))) for i in range(21)]
boru(pts, lambda u, a: 0.016 * (1 - 0.5 * u) + 0.004, lambda u, a, p: (u, 0.0, 0.5, 1.0 - 0.6 * u), m=5).kur("lif")


# ---------------------------------------------------------------- şifa tanesi
def is_p(u, v):
    th = u * math.pi; ph = v * math.tau
    return Vector((0.05 * math.sin(th) * math.cos(ph), 0.08 * math.cos(th), 0.05 * math.sin(th) * math.sin(ph)))


izgara(6, 10, is_p, lambda u, v, p: (0.0, 1.0, 0.5, 1.0), kapali_v=True).kur("isik")


# ---------------------------------------------------------------- genişleme halkası (dik, +Y'ye bakar)
def hl_p(u, v):
    a = v * math.tau
    r = 0.26 + 0.06 * u
    return Vector((math.cos(a) * r, 0.015 * math.sin(u * math.pi), math.sin(a) * r))


izgara(3, 28, hl_p, lambda u, v, p: (0.0, 0.8, 0.5, 1.0), kapali_v=True).kur("halka")

disa_aktar("iryo_suiton_mizukurage")

if "--onizle" in sys.argv:
    bpy.data.objects["lif"].rotation_euler = (math.radians(-110), 0, 0.3)
    onizle("iryo_suiton_mizukurage", "sD", yerlesim={"can": (0, 0, 2.2), "etek": (0, 0, 2.2), "lif": (0.3, 0, 2.15), "isik": (0.3, -0.1, 1.8), "halka": (0.9, 0, 1.4)},
           acilar=[("yan", (0, -5, 2.3), (0, 0, 1.9), 2.4), ("ust", (1.5, -3, 3.5), (0, 0, 2.0), 2.4)])
