# Suiton: Amearare v2 (Suiton rehberi kart 076): yukarı atılıp sert damlalara ayrılan su dolusu. Palet J. Künt, yuvarlak alınlı damlalar
# (kesici iğne değil). Parçalar:
#   yay     : yukarı fırlayan su kütlesi (+Y boyunca = uçuş yönü); tepeye yakın alt yüzü boncuklanmış, arkası incelen
#   boncuk  : tepede kütlenin ayrıldığı boncuk kümesi (14 damla, r 1 disk)
#   dolu    : tek dolu tanesi: altta yuvarlak parlak alın (köpük bandı), üstte çok kısa iz (oyunda çoklu örnek)
#   sicra   : yere çarpınca minik sıçrama tacı (r 0.25)
#   halka   : ince zemin halkası (r 1)
#   islak   : (doku) alan ıslak lekesi
import sys
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/suiton/v2")
from s71_80_yardim import *

basla(76)

# ---------------------------------------------------------------- yay: baş +Y'de
y = YapA()
yol = catmull([Vector((0, -1.6, 0)), Vector((0.05, -0.9, 0.02)), Vector((0, -0.2, 0)), Vector((0, 0.35, 0))], 18)


def yr(u, a):
    r = 0.06 + 0.34 * u ** 1.4
    if u > 0.9:
        r *= math.sqrt(max(0.0, 1 - ((u - 0.9) / 0.1) ** 2)) * 0.6 + 0.4 * (1 - (u - 0.9) / 0.1)
    # alt yüzde (a ~ π) boncuklanma: tepeye yakın
    bon = max(0.0, -math.cos(a)) * max(0.0, math.sin(u * math.pi * 7)) ** 4 * max(0.0, u - 0.5)
    return r * (1.0 + 0.5 * bon)


y.ekle(boru(yol, yr, lambda u, a, p: (1 - u, 0.75 if (u > 0.93 or (-math.cos(a) > 0.7 and u > 0.6 and math.sin(u * math.pi * 7) > 0.8)) else 0.0, 0.4, 0.3 + 0.7 * u), m=12))
y.kur("yay")


# ---------------------------------------------------------------- tek damla (aşağı düşer: alın -Z)
def damla_yap(r0=0.09, iz=0.2):
    yol = [Vector((0, 0, -r0 + (iz + r0) * (0.5 - 0.5 * math.cos(math.pi * i / 10)))) for i in range(11)]

    def rr(u, a):
        s = u * (iz + r0)
        if s < r0:
            return r0 * math.sqrt(max(0.0, 1 - ((s - r0) / r0) ** 2))
        if s < r0 * 1.5:
            return r0 * (1 - 0.12 * (s - r0) / (0.5 * r0))
        return r0 * 0.88 * max(0.0, 1 - (s - r0 * 1.5) / (iz + r0 - r0 * 1.5)) ** 0.7 + 0.004
    return boru(yol, rr, lambda u, a, p: (u, 0.8 if u < 0.1 else 0.0, 0.5, 1.0 - 0.8 * u), m=9, ref=(1, 0, 0))


damla_yap().kur("dolu", sert=True)   # çoklu örnek: bölünmez, az üçgen

# ---------------------------------------------------------------- boncuk kümesi
bk = YapA()
random.seed(9)
for k in range(14):
    a = random.uniform(0, math.tau); r = random.uniform(0.1, 1.0)
    d = damla_yap(random.uniform(0.08, 0.13), random.uniform(0.12, 0.2))
    d.donustur((1, 1, 1), (random.uniform(-25, 25), random.uniform(-25, 25), 0), (math.cos(a) * r, math.sin(a) * r, random.uniform(-0.3, 0.3)))
    bk.ekle(d)
bk.kur("boncuk", sert=True)


# ---------------------------------------------------------------- sıçrama tacı
def sc_p(u, v):
    a = v * math.tau
    lip = 0.6 + 0.4 * max(0.0, math.sin(a * 5 + 0.3))
    r = 0.12 + 0.13 * u
    return Vector((math.cos(a) * r, math.sin(a) * r, 0.22 * lip * math.sin(u * math.pi * 0.85)))


izgara(5, 20, sc_p, lambda u, v, p: (u, 0.8 if u > 0.6 else 0.0, 0.4, 1.0 - 0.5 * u), kapali_v=True).kur("sicra")


# ---------------------------------------------------------------- ince halka
def hl_p(u, v):
    a = v * math.tau
    r = 0.88 + 0.12 * u
    return Vector((math.cos(a) * r, math.sin(a) * r, 0.03 * math.sin(u * math.pi)))


izgara(3, 32, hl_p, lambda u, v, p: (u, 0.7 if 0.3 < u < 0.7 else 0.0, 0.4, 1.0), kapali_v=True).kur("halka")

S = 128
px = [0.0] * (S * S * 4)
random.seed(3)
for yy_ in range(S):
    for xx in range(S):
        x = xx / S * 2 - 1; z = yy_ / S * 2 - 1
        r = math.hypot(x, z)
        n2 = noise.noise(Vector((x * 9, z * 9, 0.4)))
        i = (yy_ * S + xx) * 4
        if r < 0.85 + 0.1 * noise.noise(Vector((x * 2, z * 2, 5.0))) and n2 > -0.25 + 0.5 * r:
            px[i:i + 4] = [0.05, 0.09, 0.12, 0.45]
disa_aktar("suiton_amearare", {"islak": (S, px)})

if "--onizle" in sys.argv:
    onizle("suiton_amearare", "sJ", yerlesim={"yay": (0, 0, 2.0), "boncuk": (2.5, 0, 2.5), "dolu": (-1.5, 0, 1.0), "sicra": (-1.5, 0, 0), "halka": (2.5, 0, 0.01)},
           acilar=[("yan", (0, -8, 2), (0.5, 0, 1.5), 6.5)])
